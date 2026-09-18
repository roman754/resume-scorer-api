"""
FastAPI endpoints for the resume scoring API.
"""

import time
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, UploadFile, File, Form, HTTPException, status
from fastapi.responses import JSONResponse

from app.core.logging import get_logger
from app.models.schemas import (
    ScoreRequest,
    ScoreResponse,
    ScoringResult,
    HealthResponse
)
from app.services.document_parser import document_parser, DocumentParseError
from app.services.scoring_engine import scoring_engine, ScoringEngineError
from app import __version__

logger = get_logger(__name__)

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    return HealthResponse(
        status="healthy",
        version=__version__,
        timestamp=datetime.utcnow().isoformat()
    )


@router.post("/score", response_model=ScoreResponse)
async def score_resume_text(request: ScoreRequest):
    """
    Score a resume against a job description (text input).
    
    Args:
        request: ScoreRequest with job_description and resume text
    
    Returns:
        ScoreResponse with scoring results
    """
    start_time = time.time()
    
    try:
        logger.info("Received text-based scoring request")
        
        # Validate inputs
        if len(request.job_description.strip()) < 50:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Job description is too short (minimum 50 characters)"
            )
        
        if len(request.resume.strip()) < 50:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Resume is too short (minimum 50 characters)"
            )
        
        # Score the resume
        result, metadata = scoring_engine.score_resume(
            request.job_description,
            request.resume
        )
        
        elapsed = time.time() - start_time
        metadata['api_elapsed_seconds'] = round(elapsed, 2)
        
        logger.info(f"Scoring completed successfully in {elapsed:.2f}s")
        
        return ScoreResponse(
            success=True,
            result=result,
            metadata=metadata
        )
        
    except ScoringEngineError as e:
        logger.error(f"Scoring engine error: {e}")
        return ScoreResponse(
            success=False,
            error=f"Scoring failed: {str(e)}",
            metadata={'error_type': 'ScoringEngineError'}
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error in score_resume_text: {e}", exc_info=True)
        return ScoreResponse(
            success=False,
            error=f"Internal server error: {str(e)}",
            metadata={'error_type': type(e).__name__}
        )


@router.post("/score/upload", response_model=ScoreResponse)
async def score_resume_upload(
    job_description: UploadFile = File(..., description="Job description file (PDF or TXT)"),
    resume: UploadFile = File(..., description="Resume file (PDF or TXT)")
):
    """
    Score a resume against a job description (file upload).
    
    Args:
        job_description: Job description file
        resume: Resume file
    
    Returns:
        ScoreResponse with scoring results
    """
    start_time = time.time()
    
    try:
        logger.info(
            f"Received file upload scoring request: "
            f"JD={job_description.filename}, Resume={resume.filename}"
        )
        
        # Parse job description
        logger.info("Parsing job description file")
        jd_content = await job_description.read()
        
        try:
            document_parser.validate_file_size(jd_content)
            jd_text, jd_metadata = document_parser.parse_file(
                jd_content,
                job_description.filename
            )
        except DocumentParseError as e:
            logger.error(f"Failed to parse job description: {e}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Job description parsing failed: {str(e)}"
            )
        
        # Parse resume
        logger.info("Parsing resume file")
        resume_content = await resume.read()
        
        try:
            document_parser.validate_file_size(resume_content)
            resume_text, resume_metadata = document_parser.parse_file(
                resume_content,
                resume.filename
            )
        except DocumentParseError as e:
            logger.error(f"Failed to parse resume: {e}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Resume parsing failed: {str(e)}"
            )
        
        # Score the resume
        logger.info("Starting scoring process")
        result, metadata = scoring_engine.score_resume(jd_text, resume_text)
        
        elapsed = time.time() - start_time
        metadata.update({
            'api_elapsed_seconds': round(elapsed, 2),
            'job_description_metadata': jd_metadata,
            'resume_metadata': resume_metadata
        })
        
        logger.info(f"Scoring completed successfully in {elapsed:.2f}s")
        
        return ScoreResponse(
            success=True,
            result=result,
            metadata=metadata
        )
        
    except HTTPException:
        raise
    except ScoringEngineError as e:
        logger.error(f"Scoring engine error: {e}")
        return ScoreResponse(
            success=False,
            error=f"Scoring failed: {str(e)}",
            metadata={'error_type': 'ScoringEngineError'}
        )
    except Exception as e:
        logger.error(f"Unexpected error in score_resume_upload: {e}", exc_info=True)
        return ScoreResponse(
            success=False,
            error=f"Internal server error: {str(e)}",
            metadata={'error_type': type(e).__name__}
        )


@router.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "name": "Resume to Job-Description Fit Scorer",
        "version": __version__,
        "status": "operational",
        "endpoints": {
            "health": "GET /health - Health check",
            "score_text": "POST /score - Score with text input",
            "score_upload": "POST /score/upload - Score with file upload"
        },
        "documentation": "/docs"
    }
