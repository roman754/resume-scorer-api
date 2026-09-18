"""
Convenience script to run the application.
Usage: python run.py
"""

import uvicorn
from app.core.config import config_manager

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=config_manager.settings.app_env == "development",
        log_level=config_manager.settings.log_level.lower()
    )
