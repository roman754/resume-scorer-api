"""
Pydantic models for request/response validation and structured LLM outputs.
"""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field, field_validator


class Criterion(BaseModel):
    """A single evaluation criterion extracted from job description."""
    
    category: str = Field(
        ...,
        description="Category: technical_skills, experience, education, soft_skills, or achievements"
    )
    name: str = Field(..., description="Name of the criterion")
    description: str = Field(..., description="Detailed description of what's required")
    importance: str = Field(
        ...,
        description="Importance level: required, preferred, or nice_to_have"
    )
    
    @field_validator('category')
    @classmethod
    def validate_category(cls, v):
        valid_categories = {
            'technical_skills', 'experience', 'education', 
            'soft_skills', 'achievements'
        }
        if v not in valid_categories:
            raise ValueError(f"Category must be one of {valid_categories}")
        return v


class CriterionScore(BaseModel):
    """Score for a single criterion."""
    
    criterion_name: str = Field(..., description="Name of the criterion being scored")
    score: float = Field(..., ge=0, le=10, description="Score from 0-10")
    reasoning: str = Field(..., description="Explanation for the score")
    evidence: Optional[str] = Field(
        None,
        description="Specific evidence from resume supporting the score"
    )


class JobCriteria(BaseModel):
    """Extracted criteria from a job description."""
    
    criteria: List[Criterion] = Field(..., description="List of evaluation criteria")
    job_title: Optional[str] = Field(None, description="Extracted job title")
    summary: Optional[str] = Field(None, description="Brief job summary")


class ScoringResult(BaseModel):
    """Complete scoring result for a resume."""
    
    overall_score: float = Field(..., ge=0, le=100, description="Overall fit score (0-100)")
    criterion_scores: List[CriterionScore] = Field(
        ...,
        description="Individual scores for each criterion"
    )
    category_scores: Dict[str, float] = Field(
        ...,
        description="Aggregated scores by category"
    )
    strengths: List[str] = Field(..., description="Key strengths identified")
    gaps: List[str] = Field(..., description="Key gaps or missing qualifications")
    recommendation: str = Field(..., description="Overall recommendation")
    
    @field_validator('overall_score')
    @classmethod
    def validate_overall_score(cls, v):
        if not (0 <= v <= 100):
            raise ValueError("Overall score must be between 0 and 100")
        return round(v, 2)


class ScoreRequest(BaseModel):
    """API request for scoring a resume."""
    
    job_description: str = Field(..., min_length=50, description="Job description text")
    resume: str = Field(..., min_length=50, description="Resume text")


class ScoreResponse(BaseModel):
    """API response containing scoring results."""
    
    success: bool = Field(..., description="Whether scoring was successful")
    result: Optional[ScoringResult] = Field(None, description="Scoring results if successful")
    error: Optional[str] = Field(None, description="Error message if failed")
    metadata: Dict[str, Any] = Field(
        default_factory=dict,
        description="Additional metadata (timing, token usage, etc.)"
    )


class HealthResponse(BaseModel):
    """Health check response."""
    
    status: str
    version: str
    timestamp: str
