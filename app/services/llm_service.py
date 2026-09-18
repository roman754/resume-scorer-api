"""
LLM service for interacting with OpenAI API.
Includes structured prompting, error handling, and retry logic.
"""

import json
import time
from typing import List, Dict, Any, Optional
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type
)

import openai
from openai import OpenAI, OpenAIError

from app.core.config import config_manager
from app.core.logging import get_logger
from app.models.schemas import Criterion, CriterionScore, JobCriteria

logger = get_logger(__name__)


class LLMServiceError(Exception):
    """Raised when LLM service encounters an error."""
    pass


class LLMService:
    """
    Service for interacting with OpenAI's LLM API.
    Handles criterion extraction and resume scoring with structured outputs.
    """
    
    def __init__(self):
        self.settings = config_manager.settings
        self.llm_config = config_manager.get_llm_config()
        self.client = OpenAI(api_key=self.settings.openai_api_key)
        
        logger.info(f"Initialized LLM service with model: {self.llm_config['model']}")
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type((OpenAIError, LLMServiceError)),
        reraise=True
    )
    def extract_criteria(self, job_description: str) -> JobCriteria:
        """
        Extract evaluation criteria from a job description.
        
        Args:
            job_description: The job description text
        
        Returns:
            JobCriteria object with extracted criteria
        
        Raises:
            LLMServiceError: If extraction fails
        """
        logger.info("Extracting criteria from job description")
        start_time = time.time()
        
        prompt = self._build_extraction_prompt(job_description)
        
        try:
            response = self.client.chat.completions.create(
                model=self.llm_config['model'],
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert recruiter and HR analyst. Extract evaluation criteria from job descriptions with precision and structure."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=self.llm_config['extraction_temperature'],
                max_tokens=self.llm_config['max_tokens'],
                response_format={"type": "json_object"}
            )
            
            elapsed = time.time() - start_time
            
            result_text = response.choices[0].message.content
            result_json = json.loads(result_text)
            
            # Parse and validate with Pydantic
            criteria_data = result_json.get('criteria', [])
            job_criteria = JobCriteria(
                criteria=[Criterion(**c) for c in criteria_data],
                job_title=result_json.get('job_title'),
                summary=result_json.get('summary')
            )
            
            logger.info(
                f"Extracted {len(criteria_data)} criteria in {elapsed:.2f}s "
                f"(tokens: {response.usage.total_tokens})"
            )
            
            return criteria_data
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse LLM response as JSON: {e}")
            raise LLMServiceError("LLM returned invalid JSON")
        except Exception as e:
            logger.error(f"Error extracting criteria: {e}", exc_info=True)
            raise LLMServiceError(f"Failed to extract criteria: {str(e)}")
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type((OpenAIError, LLMServiceError)),
        reraise=True
    )
    def score_resume(
        self,
        resume: str,
        criteria: List[Dict[str, Any]]
    ) -> List[CriterionScore]:
        """
        Score a resume against extracted criteria.
        
        Args:
            resume: The resume text
            criteria: List of criteria to evaluate against
        
        Returns:
            List of CriterionScore objects
        
        Raises:
            LLMServiceError: If scoring fails
        """
        logger.info(f"Scoring resume against {len(criteria)} criteria")
        start_time = time.time()
        
        prompt = self._build_scoring_prompt(resume, criteria)
        
        try:
            response = self.client.chat.completions.create(
                model=self.llm_config['model'],
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are an expert technical recruiter with deep experience in resume evaluation. "
                            "Score candidates fairly and consistently, providing evidence-based reasoning. "
                            "Be calibrated: similar qualifications should receive similar scores."
                        )
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=self.llm_config['scoring_temperature'],
                max_tokens=self.llm_config['max_tokens'],
                response_format={"type": "json_object"}
            )
            
            elapsed = time.time() - start_time
            
            result_text = response.choices[0].message.content
            result_json = json.loads(result_text)
            
            # Parse scores
            scores_data = result_json.get('scores', [])
            criterion_scores = [CriterionScore(**s) for s in scores_data]
            
            logger.info(
                f"Scored {len(criterion_scores)} criteria in {elapsed:.2f}s "
                f"(tokens: {response.usage.total_tokens})"
            )
            
            return criterion_scores
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse LLM response as JSON: {e}")
            raise LLMServiceError("LLM returned invalid JSON")
        except Exception as e:
            logger.error(f"Error scoring resume: {e}", exc_info=True)
            raise LLMServiceError(f"Failed to score resume: {str(e)}")
    
    def _build_extraction_prompt(self, job_description: str) -> str:
        """Build prompt for criterion extraction."""
        return f"""Analyze this job description and extract ALL evaluation criteria.

Job Description:
{job_description}

Extract criteria in these categories:
- technical_skills: Specific technologies, tools, programming languages, frameworks
- experience: Years of experience, industry experience, role-specific experience
- education: Degrees, certifications, educational requirements
- soft_skills: Communication, leadership, teamwork, problem-solving abilities
- achievements: Projects, accomplishments, measurable outcomes

For each criterion, specify:
- category: One of the 5 categories above
- name: Brief name (e.g., "Python Programming", "5+ years experience")
- description: Detailed description of what's required
- importance: "required" (must-have), "preferred" (strong plus), or "nice_to_have" (bonus)

Return a JSON object with this structure:
{{
    "job_title": "extracted job title",
    "summary": "brief 1-2 sentence summary of the role",
    "criteria": [
        {{
            "category": "technical_skills",
            "name": "Python",
            "description": "Strong Python programming skills for backend development",
            "importance": "required"
        }},
        ...
    ]
}}

Extract comprehensively - include both explicit and implicit requirements."""
    
    def _build_scoring_prompt(
        self,
        resume: str,
        criteria: List[Dict[str, Any]]
    ) -> str:
        """Build prompt for resume scoring."""
        criteria_text = "\n".join([
            f"{i+1}. [{c['category']}] {c['name']}: {c['description']} (Importance: {c['importance']})"
            for i, c in enumerate(criteria)
        ])
        
        return f"""Score this resume against the specified criteria. Be consistent and calibrated.

Resume:
{resume}

Evaluation Criteria:
{criteria_text}

Scoring Guidelines:
- Use a 0-10 scale for each criterion
- 0-2: No evidence or completely missing
- 3-4: Minimal evidence, well below requirements
- 5-6: Some evidence, partially meets requirements
- 7-8: Good evidence, meets requirements
- 9-10: Excellent evidence, exceeds requirements

Important: Be CALIBRATED and CONSISTENT
- Similar qualifications should get similar scores
- Don't over-penalize for minor differences
- Weight "required" criteria more heavily than "preferred" or "nice_to_have"

For each criterion, provide:
- criterion_name: The name of the criterion (must match exactly)
- score: Numeric score 0-10
- reasoning: Why you gave this score (2-3 sentences)
- evidence: Specific text from resume supporting your score (or "None found" if missing)

Return JSON in this format:
{{
    "scores": [
        {{
            "criterion_name": "criterion name here",
            "score": 7.5,
            "reasoning": "Candidate demonstrates...",
            "evidence": "Specific resume excerpt..."
        }},
        ...
    ]
}}

Score all {len(criteria)} criteria."""


# Global LLM service instance
llm_service = LLMService()
