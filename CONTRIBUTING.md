# Contributing to Resume Scorer

Thank you for your interest in contributing! This document provides guidelines for contributing to the project.

## Development Setup

1. Fork the repository
2. Clone your fork: `git clone <your-fork-url>`
3. Create a virtual environment: `python -m venv venv`
4. Activate it: `venv\Scripts\activate` (Windows) or `source venv/bin/activate` (macOS/Linux)
5. Install dependencies: `pip install -r requirements.txt`
6. Copy `.env.example` to `.env` and add your OpenAI API key
7. Run setup verification: `python setup.py`

## Code Style

- Follow PEP 8 guidelines
- Use type hints where appropriate
- Add docstrings to all public functions and classes
- Keep functions focused and under 50 lines when possible
- Use descriptive variable names

### Example

```python
def calculate_score(
    criterion_scores: List[CriterionScore],
    weights: Dict[str, float]
) -> float:
    """
    Calculate weighted overall score.
    
    Args:
        criterion_scores: Individual criterion scores
        weights: Category weights for aggregation
    
    Returns:
        Overall score (0-100)
    """
    # Implementation here
```

## Testing

Before submitting a PR:

1. Run API tests: `python tests/test_api.py`
2. Run calibration tests: `python tests/test_calibration.py`
3. Run error handling tests: `python tests/test_error_handling.py`
4. Test manually with sample data: `python example_usage.py`

## Pull Request Process

1. Create a feature branch: `git checkout -b feature/your-feature-name`
2. Make your changes with clear, atomic commits
3. Update documentation if needed (README.md, docstrings)
4. Test your changes thoroughly
5. Push to your fork: `git push origin feature/your-feature-name`
6. Open a Pull Request with:
   - Clear title describing the change
   - Description of what changed and why
   - Test results or screenshots if applicable

## Commit Message Guidelines

Format: `<type>: <description>`

Types:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

Examples:
- `feat: add batch scoring endpoint`
- `fix: handle empty PDF parsing gracefully`
- `docs: update README with OCR instructions`

## Areas for Contribution

### High Priority
- [ ] OCR support for image-only PDFs (Tesseract or cloud service)
- [ ] Criterion caching with Redis
- [ ] Batch scoring endpoint
- [ ] Expanded calibration test suite

### Medium Priority
- [ ] Multi-language resume support
- [ ] Custom LLM provider support (beyond OpenAI)
- [ ] Database integration for result persistence
- [ ] Authentication and rate limiting

### Low Priority
- [ ] Web UI dashboard
- [ ] Export results to PDF/Excel
- [ ] Integration with ATS systems
- [ ] A/B testing framework for prompt variations

## Questions?

Open an issue for:
- Bug reports
- Feature requests
- Questions about the codebase
- Suggestions for improvements

## Code of Conduct

Be respectful, constructive, and professional. We're all here to learn and build better software.
