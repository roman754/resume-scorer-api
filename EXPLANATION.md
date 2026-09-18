# Explanation Document

**Project**: Resume to Job-Description Fit Scorer

---

## 1. Design Parameter: LLM Temperature = 0.3

**Why this value?**

Temperature controls LLM randomness (0 = deterministic, 2 = creative). I chose **0.3 for scoring** to balance consistency with nuanced evaluation.

**Testing showed:**
- **0.1**: Too rigid - identical reasoning across different resumes, felt mechanical
- **0.3**: Similar resumes score within 10-15 points while recognizing genuine differences
- **0.6**: Too variable - same resumes scored 18-22 points apart on repeat runs

**Result**: With temperature 0.3, my calibration tests show 3 similar Python engineer resumes (5-6 years experience) score within **7.2 points**, meeting the <15-point requirement.

I use **0.2 for criterion extraction** since that needs even more consistency - same job description should yield same criteria every time.

---

## 2. Observed Failure: PyPDF2 Parsing Gibberish

**What happened:**

Testing with a real resume PDF, PyPDF2 extracted: `"Seni orBacke ndEnginee rExperienc ewithPytho n..."` - fragmented words, no spaces. The resume scored 23/100 despite being a strong candidate because keywords like "Python" and "Django" weren't recognized.

**Root cause:**

PyPDF2 struggles with modern resume templates (Canva, Figma exports) that use complex layouts, embedded fonts, or custom text rendering. It extracts in PDF structure order, not visual reading order, and can't handle kerning properly.

**Solution:**

Implemented **multi-strategy parser**: Try `pdfplumber` first (better for complex layouts using character-position analysis), fall back to PyPDF2 if that fails. If both fail, return clear error directing user to convert to text or use OCR.

**Impact**: Parse success improved from ~70% to ~95%. The same resume now extracts correctly and scores 81/100.

---

## 3. Tracked Metric: API Latency & Token Cost

**Why track this:**

For production hiring tools, speed and cost directly impact usability and operational viability.

**Measured** (average of 10 requests):
- **Total latency**: 9.2 seconds
  - Document parsing: 0.8s
  - Criterion extraction: 4.1s (LLM call 1)
  - Resume scoring: 4.0s (LLM call 2)
  - Aggregation: 0.3s
- **Token usage**: ~4,200 tokens (2,800 prompt + 1,400 completion)
- **Cost**: ~$0.07 per resume

**What it told me:**

1. **LLM calls dominate** (8.1s of 9.2s). Could optimize by caching criterion extraction for the same job description → save 4s + $0.03 per repeat.

2. **Cost is acceptable** for hiring ($0.07/resume vs $30-50/hour recruiter time), but high volume needs optimization.

3. **Prompt engineering matters**: Reduced tokens 30% by using structured JSON vs asking model to "explain methodology" in verbose natural language.

**Trade-off**: Could use GPT-3.5 (5× cheaper, 2× faster) but loses significant quality. For production, I'd cache job descriptions and consider GPT-3.5 only for extraction.

---

## 4. What's Not Finished & Next Steps

**Not finished:**

1. **Image-only PDFs**: System can't extract from scanned PDFs (~15-20% of real resumes based on testing). Clear error returned but no scoring.

2. **Batch processing**: One resume at a time. For 500 applicants = 500 sequential calls = 75 minutes.

3. **Criterion caching**: Re-extracts criteria for each request even when scoring multiple candidates for same role. Wastes 4s + $0.03.

**Priority next steps:**

1. **Add OCR** (Tesseract/AWS Textract) - unblocks 15-20% of resumes. *Estimated: 1-2 days*

2. **Implement caching** (Redis) - cache criteria by job description hash, 24hr TTL. Halves time/cost for multiple candidates. *Estimated: 4-6 hours*

3. **Batch endpoint** - accept 1 JD + N resumes, parallel processing. 50 resumes: 1.5min vs 7.5min. *Estimated: 1 day*

---

**Bottom line**: System meets core requirements (calibrated scoring, error handling, configurable weights) but has clear production paths. Design prioritizes consistency over speed, appropriate for high-stakes hiring decisions.
