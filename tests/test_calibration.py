"""
Test script for validating score calibration across similar resumes.
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.services.calibration import calibration_tester
from app.core.logging import setup_logging, get_logger

setup_logging(log_level="INFO")
logger = get_logger(__name__)


def load_sample_data():
    """Load sample job description and resumes."""
    sample_dir = Path(__file__).parent.parent / "sample_data"
    
    # Load job description
    jd_path = sample_dir / "job_description_python.txt"
    with open(jd_path, 'r', encoding='utf-8') as f:
        job_description = f.read()
    
    # Load three similar resumes
    resumes = []
    for candidate in ['a', 'b', 'c']:
        resume_path = sample_dir / f"resume_candidate_{candidate}.txt"
        with open(resume_path, 'r', encoding='utf-8') as f:
            resumes.append({
                'label': f"Candidate {candidate.upper()}",
                'text': f.read()
            })
    
    return job_description, resumes


def main():
    """Run calibration test."""
    logger.info("Starting calibration test")
    logger.info("=" * 60)
    
    # Load data
    job_description, resumes = load_sample_data()
    
    logger.info(f"Loaded job description: {len(job_description)} chars")
    logger.info(f"Loaded {len(resumes)} similar resumes for comparison")
    logger.info("")
    
    # Run calibration test
    report = calibration_tester.test_calibration(
        job_description=job_description,
        resumes=resumes,
        max_variance=15.0
    )
    
    # Display results
    print("\n")
    print(report)
    print("\n")
    
    # Check calibration
    if report.is_calibrated():
        logger.info("✓ Calibration test PASSED")
        logger.info(f"  Score range: {report.range:.2f} (within 15 point threshold)")
        return 0
    else:
        logger.error("✗ Calibration test FAILED")
        logger.error(f"  Score range: {report.range:.2f} (exceeds 15 point threshold)")
        return 1


if __name__ == "__main__":
    exit(main())
