"""
Setup script for Resume Scorer project.
Helps users get started quickly.
"""

import os
import sys
from pathlib import Path


def check_python_version():
    """Check if Python version is 3.9+."""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 9):
        print("✗ Python 3.9+ required")
        print(f"  Current version: {version.major}.{version.minor}.{version.micro}")
        return False
    print(f"✓ Python version: {version.major}.{version.minor}.{version.micro}")
    return True


def check_env_file():
    """Check if .env file exists."""
    env_file = Path(".env")
    if not env_file.exists():
        print("✗ .env file not found")
        print("  Creating from .env.example...")
        
        example_file = Path(".env.example")
        if example_file.exists():
            with open(example_file) as src, open(env_file, 'w') as dst:
                dst.write(src.read())
            print("✓ Created .env file")
            print("  ⚠ Remember to add your OPENAI_API_KEY!")
            return False
        else:
            print("  ✗ .env.example not found")
            return False
    
    # Check if API key is set
    with open(env_file) as f:
        content = f.read()
        if "your-openai-api-key-here" in content or "OPENAI_API_KEY=" not in content:
            print("⚠ .env file exists but OPENAI_API_KEY not set")
            return False
    
    print("✓ .env file configured")
    return True


def check_dependencies():
    """Check if dependencies are installed."""
    try:
        import fastapi
        import openai
        import pydantic
        print("✓ Core dependencies installed")
        return True
    except ImportError as e:
        print(f"✗ Missing dependencies: {e.name}")
        print("  Run: pip install -r requirements.txt")
        return False


def check_directory_structure():
    """Verify project structure."""
    required_dirs = ["app", "tests", "sample_data"]
    missing = [d for d in required_dirs if not Path(d).exists()]
    
    if missing:
        print(f"✗ Missing directories: {', '.join(missing)}")
        return False
    
    print("✓ Directory structure valid")
    return True


def main():
    """Run all setup checks."""
    print("=" * 60)
    print("Resume Scorer - Setup Verification")
    print("=" * 60)
    print()
    
    checks = [
        ("Python Version", check_python_version),
        ("Directory Structure", check_directory_structure),
        ("Dependencies", check_dependencies),
        ("Environment Configuration", check_env_file),
    ]
    
    results = []
    for name, check_func in checks:
        print(f"Checking {name}...")
        result = check_func()
        results.append((name, result))
        print()
    
    # Summary
    print("=" * 60)
    print("Setup Summary")
    print("=" * 60)
    
    all_passed = all(result for _, result in results)
    
    for name, passed in results:
        status = "✓" if passed else "✗"
        print(f"{status} {name}")
    
    print()
    
    if all_passed:
        print("✓ All checks passed! You're ready to go.")
        print()
        print("Next steps:")
        print("  1. Run the server: python run.py")
        print("  2. Visit: http://localhost:8000/docs")
        print("  3. Try example: python example_usage.py")
    else:
        print("⚠ Some checks failed. Please fix the issues above.")
        print()
        print("Quick fix:")
        print("  1. Install dependencies: pip install -r requirements.txt")
        print("  2. Add your OpenAI API key to .env file")
        print("  3. Run this script again: python setup.py")
    
    print()


if __name__ == "__main__":
    main()
