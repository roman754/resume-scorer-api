"""
Test error handling for unparseable documents and edge cases.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.services.document_parser import document_parser, DocumentParseError
from app.core.logging import setup_logging, get_logger

setup_logging(log_level="INFO")
logger = get_logger(__name__)


def test_unparseable_document():
    """Test handling of document that's too short to parse."""
    logger.info("Testing unparseable document handling")
    
    sample_dir = Path(__file__).parent.parent / "sample_data"
    corrupted_path = sample_dir / "corrupted_resume.txt"
    
    try:
        with open(corrupted_path, 'rb') as f:
            content = f.read()
        
        text, metadata = document_parser.parse_file(content, "corrupted_resume.txt")
        logger.error("Expected DocumentParseError but parsing succeeded!")
        return False
        
    except DocumentParseError as e:
        logger.info(f"✓ Correctly caught DocumentParseError: {e}")
        logger.info("  Error message is clear and actionable")
        return True
    except Exception as e:
        logger.error(f"✗ Unexpected exception type: {type(e).__name__}: {e}")
        return False


def test_file_size_validation():
    """Test file size validation."""
    logger.info("Testing file size validation")
    
    # Create oversized content (11 MB)
    oversized_content = b"X" * (11 * 1024 * 1024)
    
    try:
        document_parser.validate_file_size(oversized_content, max_size_mb=10)
        logger.error("Expected DocumentParseError for oversized file!")
        return False
    except DocumentParseError as e:
        logger.info(f"✓ Correctly rejected oversized file: {e}")
        return True
    except Exception as e:
        logger.error(f"✗ Unexpected exception: {e}")
        return False


def main():
    """Run error handling tests."""
    logger.info("=" * 60)
    logger.info("Error Handling Tests")
    logger.info("=" * 60)
    
    tests = [
        ("Unparseable Document", test_unparseable_document),
        ("File Size Validation", test_file_size_validation)
    ]
    
    results = []
    for name, test_func in tests:
        logger.info(f"\nRunning: {name}")
        logger.info("-" * 60)
        passed = test_func()
        results.append((name, passed))
        logger.info("")
    
    # Summary
    logger.info("=" * 60)
    logger.info("Test Summary")
    logger.info("=" * 60)
    for name, passed in results:
        status = "✓ PASS" if passed else "✗ FAIL"
        logger.info(f"{status} | {name}")
    
    passed_count = sum(1 for _, passed in results if passed)
    total_count = len(results)
    logger.info(f"\nPassed: {passed_count}/{total_count}")
    
    return 0 if passed_count == total_count else 1


if __name__ == "__main__":
    exit(main())
