"""MVP Configuration Settings"""

import os
from pathlib import Path
from pydantic_settings import BaseSettings
from typing import Optional

# Get the MVP root directory
MVP_ROOT = Path(__file__).parent.parent


class Settings(BaseSettings):
    """MVP Settings"""

    # API Keys
    google_api_key: str

    # Model Configuration
    summarization_model: str = "gemini-2.5-flash"
    frontend_model: str = "gemini-3-pro-preview"

    # Output Directories
    output_dir: Path = MVP_ROOT / "output"
    papers_dir: Path = MVP_ROOT / "output" / "papers"
    processed_dir: Path = MVP_ROOT / "output" / "processed"
    frontend_dir: Path = MVP_ROOT / "output" / "frontend"
    logs_dir: Path = MVP_ROOT / "logs"

    # Logging
    log_level: str = "INFO"

    # Processing Options
    max_chunks_per_paper: int = 10
    chunk_max_words: int = 500
    summary_max_words: int = 150

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


# Create singleton instance
settings = Settings()

# Ensure directories exist
settings.papers_dir.mkdir(parents=True, exist_ok=True)
settings.processed_dir.mkdir(parents=True, exist_ok=True)
settings.frontend_dir.mkdir(parents=True, exist_ok=True)
settings.logs_dir.mkdir(parents=True, exist_ok=True)
