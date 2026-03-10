"""
Application Configuration

Centralised settings loaded from environment variables with sensible defaults.
"""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

# Load .env from the backend/ directory regardless of working directory
_BACKEND_DIR = Path(__file__).resolve().parent
load_dotenv(_BACKEND_DIR / ".env")

APP_NAME: str = os.getenv("APP_NAME", "Agentic SDLC")
APP_ENV: str = os.getenv("APP_ENV", "dev")
LLM_PROVIDER: str = os.getenv("LLM_PROVIDER", "openai")
LLM_MODEL: str = os.getenv("LLM_MODEL", "gpt-4o-mini")
LLM_API_KEY: str = os.getenv("LLM_API_KEY", "")
OUTPUT_DIR: str = os.getenv("OUTPUT_DIR", "./backend/output")
