"""
Calibration utilities for ensuring score consistency.
Tests scoring variance across similar resumes.
"""

import statistics
from typing import List, Dict, Any, Tuple

from app.core.logging import get_logger
from app.services.scoring_engine import scoring_engine

logger = get_logger(__name__)


class CalibrationReport:
    """Report on scoring calibration across multiple resumes."""
    
    def __init__(
        self,
        job_description: str,
        resumes: List[Dict[str, str]],
        scores: List[float],
        results: List[Any]
    ):
        self.job_description = job_description
        self.resumes = resumes
        self.scores = scores
        self.results = results
        self.mean = statistics.mean(scores) if scores else 0
        self.std_dev = statistics.stdev(scores) if len(scores) > 1 else 0
        self.variance = self.std_dev ** 2 if len(scores) > 1 else 0
        self.min_score = min(scores) if scores else 0
        self.max_score = max(scores) if scores else 0
        self.range = self.max_score - self.min_score
    
    def is_calibrated(self, max_variance: float = 15.0) -> bool:
        """
        Check if scores are within acceptable variance.
        
        Args:
            max_variance: Maximum acceptable score range
        
        Returns:
            True if calibrated, False otherwise
        """
        return self.range <= max_variance
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert report to dictionary."""
        return {
            'num_resumes': len(self.resumes),
            'scores': self.scores,
            'mean': round(self.mean, 2),
            'std_dev': round(self.std_dev, 2),
            'variance': round(self.variance, 2),
            'min_score': round(self.min_score, 2),
            'max_score': round(self.max_score, 2),
            'range': round(self.range, 2),
            'is_calibrated': self.is_calibrated(),
            'resume_labels': [r.get('label', f"Resume {i+1}") for i, r in enumerate(self.resumes)]
        }
    
    def __str__(self) -> str:
        """String representation of calibration report."""
        status = "✓ CALIBRATED" if self.is_calibrated() else "✗ NOT CALIBRATED"
        
        lines = [
            "=" * 60,
            f"Calibration Report: {status}",
            "=" * 60,
            f"Number of resumes: {len(self.resumes)}",
            f"Score range: {self.min_score:.2f} - {self.max_score:.2f} (Δ = {self.range:.2f})",
            f"Mean score: {self.mean:.2f}",
            f"Std deviation: {self.std_dev:.2f}",
            "",
            "Individual Scores:"
        ]
        
        for i, (resume, score) in enumerate(zip(self.resumes, self.scores)):
            label = resume.get('label', f"Resume {i+1}")
            lines.append(f"  {label}: {score:.2f}")
        
        lines.append("=" * 60)
        return "\n".join(lines)


class CalibrationTester:
    """
    Tests scoring calibration across similar resumes.
    Ensures consistent scoring for similar qualifications.
    """
    
    def __init__(self):
        self.engine = scoring_engine
    
    def test_calibration(
        self,
        job_description: str,
        resumes: List[Dict[str, str]],
        max_variance: float = 15.0
    ) -> CalibrationReport:
        """
        Test scoring calibration across multiple similar resumes.
        
        Args:
            job_description: Job description text
            resumes: List of resume dicts with 'text' and optional 'label'
            max_variance: Maximum acceptable score range
        
        Returns:
            CalibrationReport with detailed analysis
        """
        logger.info(f"Testing calibration across {len(resumes)} resumes")
        
        scores = []
        results = []
        
        for i, resume in enumerate(resumes):
            label = resume.get('label', f"Resume {i+1}")
            logger.info(f"Scoring {label}")
            
            try:
                result, metadata = self.engine.score_resume(
                    job_description,
                    resume['text']
                )
                scores.append(result.overall_score)
                results.append(result)
                logger.info(f"{label}: {result.overall_score:.2f}")
            except Exception as e:
                logger.error(f"Failed to score {label}: {e}")
                scores.append(0.0)
                results.append(None)
        
        report = CalibrationReport(
            job_description,
            resumes,
            scores,
            results
        )
        
        logger.info(f"\n{report}")
        
        if not report.is_calibrated(max_variance):
            logger.warning(
                f"Calibration check FAILED: range {report.range:.2f} "
                f"exceeds threshold {max_variance}"
            )
        else:
            logger.info(
                f"Calibration check PASSED: range {report.range:.2f} "
                f"within threshold {max_variance}"
            )
        
        return report
    
    def compare_two_resumes(
        self,
        job_description: str,
        resume1: str,
        resume2: str,
        label1: str = "Resume 1",
        label2: str = "Resume 2"
    ) -> Tuple[float, float, float]:
        """
        Compare two resumes and return their scores and difference.
        
        Args:
            job_description: Job description text
            resume1: First resume text
            resume2: Second resume text
            label1: Label for first resume
            label2: Label for second resume
        
        Returns:
            Tuple of (score1, score2, difference)
        """
        logger.info(f"Comparing {label1} vs {label2}")
        
        result1, _ = self.engine.score_resume(job_description, resume1)
        result2, _ = self.engine.score_resume(job_description, resume2)
        
        score1 = result1.overall_score
        score2 = result2.overall_score
        diff = abs(score1 - score2)
        
        logger.info(f"{label1}: {score1:.2f}")
        logger.info(f"{label2}: {score2:.2f}")
        logger.info(f"Difference: {diff:.2f}")
        
        return score1, score2, diff


# Global calibration tester instance
calibration_tester = CalibrationTester()
