"""
Example usage of the Resume Scorer API.
Demonstrates both text-based and file-based scoring.
"""

import requests
from pathlib import Path

# API base URL
BASE_URL = "http://localhost:8000"


def example_text_scoring():
    """Example: Score resume using text input."""
    print("=" * 60)
    print("Example 1: Text-Based Scoring")
    print("=" * 60)
    
    job_description = """
    Senior Python Engineer
    
    Requirements:
    - 5+ years of Python development experience
    - Experience with Django or Flask
    - Strong understanding of RESTful APIs
    - Experience with PostgreSQL
    - AWS cloud experience
    - Bachelor's degree in Computer Science
    """
    
    resume = """
    John Doe
    Senior Software Engineer
    
    Experience:
    - 6 years of Python development
    - Built RESTful APIs using Django REST Framework
    - Worked extensively with PostgreSQL databases
    - Deployed applications on AWS (EC2, RDS, S3)
    - Led team of 3 junior developers
    
    Education:
    - B.S. Computer Science, Stanford University
    
    Skills: Python, Django, Flask, PostgreSQL, AWS, Docker
    """
    
    response = requests.post(
        f"{BASE_URL}/score",
        json={
            "job_description": job_description,
            "resume": resume
        }
    )
    
    if response.status_code == 200:
        result = response.json()
        if result['success']:
            print(f"\n✓ Scoring Successful!")
            print(f"Overall Score: {result['result']['overall_score']}/100")
            print(f"Recommendation: {result['result']['recommendation']}")
            print(f"\nTime taken: {result['metadata']['elapsed_seconds']}s")
            print(f"\nTop Strengths:")
            for strength in result['result']['strengths'][:3]:
                print(f"  • {strength}")
        else:
            print(f"\n✗ Scoring Failed: {result['error']}")
    else:
        print(f"\n✗ HTTP Error {response.status_code}")


def example_file_scoring():
    """Example: Score resume using file upload."""
    print("\n\n" + "=" * 60)
    print("Example 2: File-Based Scoring")
    print("=" * 60)
    
    sample_dir = Path("sample_data")
    jd_file = sample_dir / "job_description_python.txt"
    resume_file = sample_dir / "resume_candidate_a.txt"
    
    if not jd_file.exists() or not resume_file.exists():
        print("\n⚠ Sample files not found. Skipping file upload example.")
        return
    
    with open(jd_file, 'rb') as jd, open(resume_file, 'rb') as resume:
        response = requests.post(
            f"{BASE_URL}/score/upload",
            files={
                'job_description': ('job_description.txt', jd, 'text/plain'),
                'resume': ('resume.txt', resume, 'text/plain')
            }
        )
    
    if response.status_code == 200:
        result = response.json()
        if result['success']:
            print(f"\n✓ Scoring Successful!")
            print(f"Overall Score: {result['result']['overall_score']}/100")
            print(f"\nCategory Scores:")
            for category, score in result['result']['category_scores'].items():
                print(f"  • {category}: {score}/10")
            print(f"\nGaps to Address:")
            for gap in result['result']['gaps'][:3]:
                print(f"  • {gap}")
        else:
            print(f"\n✗ Scoring Failed: {result['error']}")
    else:
        print(f"\n✗ HTTP Error {response.status_code}")


def check_health():
    """Check API health status."""
    print("=" * 60)
    print("Checking API Health...")
    print("=" * 60)
    
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        if response.status_code == 200:
            health = response.json()
            print(f"✓ API is healthy")
            print(f"  Version: {health['version']}")
            print(f"  Status: {health['status']}")
            return True
        else:
            print(f"✗ API returned status {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("✗ Cannot connect to API. Is it running?")
        print("  Run: python run.py")
        return False


def main():
    """Run all examples."""
    print("\n")
    print("╔════════════════════════════════════════════════════════════╗")
    print("║        Resume Scorer API - Example Usage                  ║")
    print("╚════════════════════════════════════════════════════════════╝")
    print()
    
    # Check if API is running
    if not check_health():
        return
    
    # Run examples
    try:
        example_text_scoring()
        example_file_scoring()
        
        print("\n\n" + "=" * 60)
        print("Examples completed! Check http://localhost:8000/docs for API documentation.")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n✗ Error: {e}")


if __name__ == "__main__":
    main()
