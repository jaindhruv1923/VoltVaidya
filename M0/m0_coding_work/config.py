"""
Configuration loader for VoltVaidya.
Loads environment variables and exposes model and endpoint settings.
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load key-value pairs from local .env file relative to this config file
ENV_PATH: Path = Path(__file__).resolve().parent / ".env"
if ENV_PATH.is_file():
    try:
        load_dotenv(dotenv_path=ENV_PATH, encoding="utf-8", override=False)
    except OSError:
        pass

# Model and host endpoint configurations for local Ollama instance
OLLAMA_MODEL: str = (os.getenv("OLLAMA_MODEL") or "").strip() or "qwen3:4b"
OLLAMA_API_BASE: str = ((os.getenv("OLLAMA_API_BASE") or "").strip() or "http://localhost:11434").rstrip("/")

# Ensure LiteLLM detects model and base URL settings across environment lookups
os.environ["OLLAMA_API_BASE"] = OLLAMA_API_BASE
os.environ["OLLAMA_MODEL"] = OLLAMA_MODEL
