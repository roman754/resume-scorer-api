"""
API endpoint tests.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health_endpoint():
    """Test health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "version" in data
    print("✓ Health endpoint test passed")


def test_root_endpoint():
    """Test root endpoint."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "name" in data
    assert "endpoints" in data
    print("✓ Root endpoint test passed")


def test_score_endpoint_validation():
    """Test request validation on score endpoint."""
    # Test with missing resume
    response = client.post("/score", json={"job_description": "Test JD"})
    assert response.status_code == 422  # Validation error
    
    # Test with too short resume
    response = client.post("/score", json={
        "job_description": "Senior Python Engineer with 5+ years experience",
        "resume": "Short"
    })
    assert response.status_code == 400
    
    print("✓ Validation tests passed")


if __name__ == "__main__":
    test_health_endpoint()
    test_root_endpoint()
    test_score_endpoint_validation()
    print("\n✓ All API tests passed!")
