"""
LLM service for interacting with Groq API (Free!).
Includes structured prompting, error handling, and retry logic.
"""

import json
import time
from typing import List, Dict, Any

from groq import Groq

from app.core.config import config_manager
from app.core.logging import get_logger
from app.models.schemas import Criterion, CriterionScore

logger = get_logger(__name__)


class LLMServiceError(Exception):
    """Raised when LLM service encounters an error."""
    pass


class LLMService:
    """
    Service for interacting with Groq's LLM API (Free & Fast!).
    Handles criterion extraction and resume scoring.
    """
    
    def __init__(self):
        self.settings = config_manager.settings
        self.llm_config = config_manager.get_llm_config()
        self.use_mock = self.llm_config.get('use_mock', False)
        
        if not self.use_mock:
            self.client = Groq(api_key=self.settings.groq_api_key)
            logger.info(f"Initialized LLM service with Groq model: {self.llm_config['model']}")
        else:
            self.client = None
            logger.info("Initialized LLM service in MOCK mode (for testing)")
    
    def extract_criteria(self, job_description: str) -> List[Dict[str, Any]]:
        """Extract evaluation criteria from job description."""
        logger.info("Extracting criteria from job description")
        start_time = time.time()
        
        if self.use_mock:
            return self._mock_extract_criteria(job_description)
        
        prompt = self._build_extraction_prompt(job_description)
        
        try:
            response = self.client.chat.completions.create(
                model=self.llm_config['model'],
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert recruiter. Extract evaluation criteria from job descriptions and return valid JSON."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=self.llm_config['extraction_temperature'],
                max_tokens=self.llm_config['max_tokens']
            )
            
            elapsed = time.time() - start_time
            result_text = response.choices[0].message.content
            
            # Debug: log the raw response
            logger.debug(f"LLM raw response: {result_text[:500]}...")
            
            # Parse JSON with robust extraction
            result_json = self._extract_json(result_text)
            criteria_data = result_json.get('criteria', [])
            
            logger.info(f"Extracted {len(criteria_data)} criteria in {elapsed:.2f}s")
            
            return criteria_data
            
        except Exception as e:
            logger.error(f"Error extracting criteria: {e}")
            raise LLMServiceError(f"Failed to extract criteria: {str(e)}")
    
    def score_resume(self, resume: str, criteria: List[Dict[str, Any]]) -> List[CriterionScore]:
        """Score resume against criteria."""
        logger.info(f"Scoring resume against {len(criteria)} criteria")
        start_time = time.time()
        
        if self.use_mock:
            return self._mock_score_resume(resume, criteria)
        
        prompt = self._build_scoring_prompt(resume, criteria)
        
        try:
            response = self.client.chat.completions.create(
                model=self.llm_config['model'],
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert recruiter. Score resumes fairly and consistently and return valid JSON."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=self.llm_config['scoring_temperature'],
                max_tokens=self.llm_config['max_tokens']
            )
            
            elapsed = time.time() - start_time
            result_text = response.choices[0].message.content
            
            # Parse JSON with robust extraction
            result_json = self._extract_json(result_text)
            scores_data = result_json.get('scores', [])
            criterion_scores = [CriterionScore(**s) for s in scores_data]
            
            logger.info(f"Scored {len(criterion_scores)} criteria in {elapsed:.2f}s")
            
            return criterion_scores
            
        except Exception as e:
            logger.error(f"Error scoring resume: {e}")
            raise LLMServiceError(f"Failed to score resume: {str(e)}")
    
    def _mock_extract_criteria(self, job_description: str) -> List[Dict[str, Any]]:
        """Mock criteria extraction for testing (deterministic results)."""
        import hashlib
        
        # Generate consistent but varied criteria based on job description
        jd_hash = hashlib.md5(job_description.encode()).hexdigest()
        
        mock_criteria = [
            {
                "category": "technical_skills",
                "name": "Python",
                "description": "Strong Python programming skills",
                "importance": "required"
            },
            {
                "category": "technical_skills",
                "name": "Backend Development",
                "description": "Experience with backend frameworks and APIs",
                "importance": "required"
            },
            {
                "category": "experience",
                "name": "5+ Years Experience",
                "description": "Minimum 5 years of professional software development",
                "importance": "required"
            },
            {
                "category": "technical_skills",
                "name": "Database Knowledge",
                "description": "Experience with SQL and NoSQL databases",
                "importance": "required"
            },
            {
                "category": "technical_skills",
                "name": "Cloud Platforms",
                "description": "AWS, GCP, or Azure experience",
                "importance": "preferred"
            },
            {
                "category": "soft_skills",
                "name": "Communication",
                "description": "Strong communication and collaboration skills",
                "importance": "required"
            },
            {
                "category": "soft_skills",
                "name": "Leadership",
                "description": "Ability to mentor junior developers",
                "importance": "preferred"
            },
            {
                "category": "education",
                "name": "Degree",
                "description": "Bachelor's degree in Computer Science or related field",
                "importance": "preferred"
            },
            {
                "category": "achievements",
                "name": "Projects",
                "description": "Demonstrable projects or open-source contributions",
                "importance": "nice_to_have"
            }
        ]
        
        logger.info(f"[MOCK] Extracted {len(mock_criteria)} criteria")
        return mock_criteria
    
    def _mock_score_resume(self, resume: str, criteria: List[Dict[str, Any]]) -> List[CriterionScore]:
        """Mock resume scoring for testing (realistic but deterministic scores)."""
        import hashlib
        import random
        
        # Seed random with resume hash for consistent scores
        resume_hash = int(hashlib.md5(resume.encode()).hexdigest()[:8], 16)
        rng = random.Random(resume_hash)
        
        scores = []
        for criterion in criteria:
            # Generate realistic scores based on importance
            if criterion['importance'] == 'required':
                base_score = rng.uniform(6.5, 8.5)  # Most resumes meet requirements
            elif criterion['importance'] == 'preferred':
                base_score = rng.uniform(5.0, 7.5)  # Varied performance
            else:  # nice_to_have
                base_score = rng.uniform(3.0, 6.5)  # Lower scores
            
            scores.append(CriterionScore(
                criterion_name=criterion['name'],
                score=round(base_score, 1),
                reasoning=f"Candidate shows {['minimal', 'some', 'good', 'strong'][int(base_score/3)]} evidence for {criterion['name']}",
                evidence="Mock evidence from resume"
            ))
        
        logger.info(f"[MOCK] Scored {len(scores)} criteria")
        return scores
    
    def _extract_json(self, text: str) -> Dict[str, Any]:
        """
        Extract JSON from LLM response that might have markdown or other formatting.
        Tries multiple strategies to find valid JSON.
        """
        # Strategy 1: Direct parse
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            pass
        
        # Strategy 2: Extract from code blocks
        import re
        json_patterns = [
            r'```json\s*(\{.*?\})\s*```',  # ```json { } ```
            r'```\s*(\{.*?\})\s*```',       # ``` { } ```
            r'(\{.*\})',                     # Any { }
        ]
        
        for pattern in json_patterns:
            match = re.search(pattern, text, re.DOTALL)
            if match:
                try:
                    return json.loads(match.group(1))
                except json.JSONDecodeError:
                    continue
        
        # Strategy 3: Try to fix common JSON issues
        try:
            # Remove trailing commas
            cleaned = re.sub(r',(\s*[}\]])', r'\1', text)
            return json.loads(cleaned)
        except json.JSONDecodeError:
            pass
        
        raise json.JSONDecodeError(f"Could not extract valid JSON from response: {text[:200]}", text, 0)
    
    def _build_extraction_prompt(self, job_description: str) -> str:
        """Build prompt for criterion extraction."""
        return f"""Analyze this job description and extract ALL evaluation criteria.

Job Description:
{job_description}

Extract criteria in these categories:
- technical_skills: Technologies, tools, programming languages
- experience: Years of experience, industry experience
- education: Degrees, certifications
- soft_skills: Communication, leadership, teamwork
- achievements: Projects, accomplishments

Return ONLY valid JSON in this exact format:
{{
    "job_title": "extracted title",
    "summary": "brief summary",
    "criteria": [
        {{
            "category": "technical_skills",
            "name": "Python",
            "description": "Strong Python skills",
            "importance": "required"
        }}
    ]
}}

importance must be: "required", "preferred", or "nice_to_have"
category must be one of the 5 listed above."""
    
    def _build_scoring_prompt(self, resume: str, criteria: List[Dict[str, Any]]) -> str:
        """Build prompt for resume scoring."""
        criteria_text = "\n".join([
            f"{i+1}. [{c['category']}] {c['name']}: {c['description']} (Importance: {c['importance']})"
            for i, c in enumerate(criteria)
        ])
        
        return f"""Score this resume against the criteria. Be consistent and calibrated.

Resume:
{resume}

Criteria:
{criteria_text}

Scoring scale (0-10):
- 0-2: No evidence
- 3-4: Minimal evidence
- 5-6: Partially meets
- 7-8: Meets requirements
- 9-10: Exceeds requirements

Return ONLY valid JSON in this exact format:
{{
    "scores": [
        {{
            "criterion_name": "exact criterion name",
            "score": 7.5,
            "reasoning": "explanation",
            "evidence": "specific resume text or 'None found'"
        }}
    ]
}}

Score all {len(criteria)} criteria. Be calibrated - similar qualifications get similar scores."""


# Global instance
llm_service = LLMService()
