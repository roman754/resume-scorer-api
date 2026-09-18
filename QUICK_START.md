# Quick Start Guide

Get the Resume Scorer running in under 5 minutes!

## Prerequisites

- Python 3.9 or higher
- OpenAI API key ([Get one here](https://platform.openai.com/api-keys))
- Internet connection

## Installation (2 minutes)

### Step 1: Clone and Navigate

```bash
git clone <your-repo-url>
cd resume-scorer
```

### Step 2: Create Virtual Environment

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure API Key

```bash
# Copy example environment file
cp .env.example .env

# Edit .env and add your OpenAI API key
# OPENAI_API_KEY=sk-your-key-here
```

**Windows users:** Use `copy .env.example .env`

### Step 5: Verify Setup

```bash
python setup.py
```

You should see all checks pass ✓

## Run the Application (1 minute)

### Start the Server

```bash
python run.py
```

You should see:
```
INFO: Uvicorn running on http://0.0.0.0:8000
INFO: Resume Scorer API v1.0.0 starting up
```

### Test It Works

Open your browser and visit:
- API Docs: http://localhost:8000/docs
- Health Check: http://localhost:8000/health

## Try It Out (2 minutes)

### Option 1: Interactive API Docs

1. Go to http://localhost:8000/docs
2. Click on `POST /score`
3. Click "Try it out"
4. Enter sample job description and resume
5. Click "Execute"
6. See your results!

### Option 2: Run Example Script

In a **new terminal** (keep the server running):

```bash
python example_usage.py
```

This will:
- Check API health
- Score a sample resume with text input
- Score a sample resume with file upload
- Show you the complete output format

### Option 3: Run Calibration Test

```bash
python tests/test_calibration.py
```

This validates that similar resumes score consistently (within 15 points).

## Common Issues

### "ModuleNotFoundError: No module named 'fastapi'"
→ Activate your virtual environment and reinstall dependencies

### "OpenAI API key not found"
→ Check that `.env` file exists and contains `OPENAI_API_KEY=sk-...`

### "Connection refused" on http://localhost:8000
→ Make sure the server is running with `python run.py`

### "PDF parsing failed"
→ Ensure PDF has text content (not a scanned image)

## Next Steps

- ✅ Read the full [README.md](README.md) for detailed usage
- ✅ Check [EXPLANATION.md](EXPLANATION.md) for design decisions
- ✅ Review [WALKTHROUGH.md](WALKTHROUGH.md) for demo preparation
- ✅ Explore the code starting from `app/main.py`

## Configuration

Edit `config.yaml` to customize:
- **Scoring weights** by category
- **Calibration** settings
- **LLM** parameters (temperature, max tokens)

## File Structure

```
resume-scorer/
├── app/                    # Application code
│   ├── api/               # FastAPI endpoints
│   ├── core/              # Config and logging
│   ├── models/            # Pydantic schemas
│   └── services/          # Business logic
├── sample_data/           # Test files
├── tests/                 # Test scripts
├── config.yaml            # Configuration
├── run.py                 # Start server
└── example_usage.py       # Usage examples
```

## Getting Help

- Check [README.md](README.md) for comprehensive documentation
- Review [CONTRIBUTING.md](CONTRIBUTING.md) for development guidelines
- Open an issue on GitHub for bugs or questions

---

**That's it! You're ready to score resumes with AI. 🚀**
