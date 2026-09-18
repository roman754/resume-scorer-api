# Submission Checklist

Use this checklist before submitting your project to ensure everything is ready.

## ✅ Core Requirements

### Functional Requirements
- [ ] System accepts job description and resume (both text and file upload)
- [ ] Extracts required criteria from job description
- [ ] Scores resume against each criterion separately
- [ ] Returns overall score with per-criterion reasoning
- [ ] Scoring weights are configurable (not hardcoded)

### Edge Case Handling
- [ ] Three similar resumes tested (calibration < 15 points variance)
- [ ] Unparseable resume handled gracefully with clear error message

### Technical Requirements
- [ ] Built with Python using FastAPI or Flask
- [ ] Request validation using Pydantic
- [ ] At least one LLM call with error handling
- [ ] README covers setup, usage, and limitations

## 📄 Required Deliverables

### 1. GitHub Repository
- [ ] Repository is **public**
- [ ] Has **real commit history** (not single commit)
- [ ] Test URL in **incognito/private window** to verify it's accessible
- [ ] Repository URL ready to submit: `________________________`

### 2. README Documentation
- [ ] Installation instructions (clear, step-by-step)
- [ ] Usage examples (API, CLI, or code samples)
- [ ] "What Works" section
- [ ] "What Doesn't Work" / Limitations section
- [ ] Located at root of repository

### 3. Explanation Document (ONE PAGE)
- [ ] **Point 1**: Named one design parameter with justification
  - Parameter: `_________________________`
  - Why this value: `_________________________`

- [ ] **Point 2**: Described one actual failure observed
  - What happened: `_________________________`
  - Root cause: `_________________________`
  - How solved: `_________________________`

- [ ] **Point 3**: Named one metric tracked
  - Metric: `_________________________`
  - What it told you: `_________________________`

- [ ] **Point 4**: What's not finished and next steps
  - Not finished: `_________________________`
  - Would do next: `_________________________`

- [ ] Document is **one page total** (all four points on single page)
- [ ] In-repo (as Markdown) or uploaded as PDF
- [ ] Link/path ready: `________________________`

### 4. Walkthrough Video (3-5 minutes)
- [ ] Video recorded and uploaded to **Google Drive**
- [ ] Link sharing set to **"Anyone with the link"**
- [ ] Tested URL in **incognito/private window**
- [ ] Video shows:
  - [ ] System running on **unseen input** (not sample data)
  - [ ] Walk through **one part of code**
  - [ ] Explain **one prompt** used
- [ ] Video length: 3-5 minutes
- [ ] Google Drive link ready: `________________________`

### 5. Hours Spent
- [ ] Tracked honestly
- [ ] Ready to report: `______ hours`

## 🔍 Pre-Submission Verification

### Test the System
- [ ] Run `python setup.py` - all checks pass
- [ ] Run `python run.py` - server starts without errors
- [ ] Test scoring with sample data - works correctly
- [ ] Run `python tests/test_calibration.py` - calibration passes
- [ ] Run `python tests/test_error_handling.py` - error handling works

### Test Documentation
- [ ] README instructions work on a fresh machine/environment
- [ ] All code examples in README are accurate
- [ ] Links in documentation work

### Test Public Access
1. [ ] Open repository URL in incognito window
   - Can view code without login
   - README is visible and readable
   
2. [ ] Open video link in incognito window
   - Video plays without requesting access
   - No "Request access" or login prompt

3. [ ] If explanation is external PDF, test link in incognito

### Code Quality
- [ ] No API keys committed to repository (checked `.env`, not `.env.example`)
- [ ] No large binary files committed
- [ ] Code has reasonable comments
- [ ] No obvious security issues

### Git Repository
- [ ] Check commit history: `git log --oneline`
  - [ ] Multiple commits (not single giant commit)
  - [ ] Commit messages are descriptive
  - [ ] Shows development progression

- [ ] Check what's committed: `git ls-files`
  - [ ] All necessary files included
  - [ ] No `venv/` or `__pycache__/` directories
  - [ ] No `.env` file (only `.env.example`)

## 📋 Submission Form Preparation

Have these ready before filling the form:

1. **GitHub Repository URL**: 
   ```
   https://github.com/your-username/resume-scorer
   ```

2. **Explanation Document**:
   - [ ] In-repo: `Link to file in repository`
   - [ ] PDF Upload: `Have PDF file ready`

3. **Walkthrough Video Link**:
   ```
   https://drive.google.com/file/d/YOUR_FILE_ID/view?usp=sharing
   ```

4. **Hours Spent**: `______ hours`

## ⚠️ Common Mistakes to Avoid

1. **Private Repository**: Most common rejection reason. Must be PUBLIC.

2. **Restricted Video**: "Request access" screens reject you immediately.

3. **Single Commit**: Shows no development process. Need multiple commits.

4. **Missing .env Setup**: Reviewers can't run it without API key instructions.

5. **Broken README Instructions**: Test on fresh environment.

6. **Explanation Too Long**: Must be ONE PAGE covering all four points.

7. **Video Too Long/Short**: Must be 3-5 minutes.

8. **No Real Failure**: Point 2 needs an ACTUAL failure you observed, not hypothetical.

## ✨ Quality Signals

These aren't required but significantly improve your evaluation:

- [ ] Clear, professional README with sections and formatting
- [ ] Meaningful commit messages following convention (feat:, fix:, docs:, etc.)
- [ ] Error messages are actionable (tell user what to do)
- [ ] Code comments explain "why", not just "what"
- [ ] Configuration is externalized (not hardcoded)
- [ ] Test scripts demonstrate calibration and edge cases
- [ ] Documentation acknowledges limitations honestly

## 🎯 Final Check

Before clicking submit:

1. [ ] Repository URL works in incognito mode
2. [ ] Video URL works in incognito mode  
3. [ ] Explanation document is accessible (in-repo or as file)
4. [ ] All four sections of this checklist are complete
5. [ ] Recorded hours are honest

---

## 📧 Extension Request (If Needed)

**Remember**: Email **before** your deadline if you need the 48-hour extension.

Email to: `atslite@interviewgod.ai`

Don't go silent - they explicitly say this in the requirements.

---

**Good luck! You've built something solid. Ship it with confidence.** 🚀
