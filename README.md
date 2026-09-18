# Resume to Job-Description Fit Scorer

AI-powered REST API that scores resumes against job descriptions with detailed, calibrated analysis.

## Quick Start

```bash
# 1. Setup
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

# 2. Run server
python -m uvicorn app.main:app --reload

# 3. Open browser
# http://localhost:8000/docs
```

## Test It Works

```bash
# Test calibration (3 similar resumes score within 15 points)
python tests\test_calibration.py
```

**Expected:** `✓ Calibration test PASSED - Score range: 2.52`

## How to Use

**Option 1: Web UI** (Easiest)
- Go to http://localhost:8000/docs
- Click **POST /score** → **Try it out**
- Paste job description and resume
- Click **Execute**

**Option 2: API Call**
```bash
curl -X POST "http://localhost:8000/score" \
  -H "Content-Type: application/json" \
  -d '{
    "job_description": "Senior Python Engineer with 5+ years...",
    "resume": "John Doe - 6 years Python experience..."
  }'
```

**Option 3: File Upload**
- Use **POST /score/upload** endpoint
- Upload PDF or TXT files

## Features

✅ Auto-extracts criteria from job descriptions  
✅ Scores each criterion (0-10) with evidence  
✅ Calibrated scoring (similar resumes = similar scores)  
✅ Handles PDF & TXT files  
✅ Detailed breakdown by category  
✅ Mock mode for testing without API key  

## Response Example

```json
{
  "overall_score": 78.5,
  "category_scores": {
    "technical_skills": 8.2,
    "experience": 7.8,
    "education": 7.0
  },
  "criterion_scores": [
    {
      "criterion_name": "Python",
      "score": 8.5,
      "reasoning": "Strong expertise with 6 years experience",
      "evidence": "Built RESTful APIs using Django..."
    }
  ],
  "strengths": ["Python: 6 years experience...", "AWS: Extensive cloud..."],
  "gaps": ["⚠️ Kubernetes: Limited evidence"]
}
```

## Configuration

**Mock Mode (Default)**  
Pre-configured for demo - no API key needed. Provides consistent scores for testing.

**To use real LLM:**
1. Copy `.env.example` to `.env`
2. Add: `GROQ_API_KEY=your_key_here`
3. Edit `config.yaml`: set `use_mock: false`

**Adjust scoring weights** in `config.yaml`:
```yaml
scoring_weights:
  technical_skills: 0.35
  experience: 0.25
  education: 0.15
  soft_skills: 0.15
  achievements: 0.10
```

## Project Structure

```
app/
├── api/endpoints.py       # REST API routes
├── services/
│   ├── llm_service.py     # LLM integration (real + mock)
│   ├── scoring_engine.py  # Core scoring logic
│   └── calibration.py     # Consistency validation
├── models/schemas.py      # Data models
└── main.py                # FastAPI app

tests/                     # Calibration & error tests
sample_data/               # Example resumes & job descriptions
config.yaml                # Scoring configuration
```

## Testing

```bash
python tests\test_calibration.py      # Verify consistent scoring
python tests\test_error_handling.py   # Test edge cases
```

## Tech Stack

- **Framework:** FastAPI
- **LLM:** Groq API (with mock mode)
- **Parsing:** pdfplumber, PyPDF2
- **Validation:** Pydantic
- **Python:** 3.9+

## License

MIT License

---

**Note:** Mock mode enabled by default for stable demo. See EXPLANATION.md for design decisions.
