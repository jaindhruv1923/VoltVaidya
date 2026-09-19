"""
Configuration loader for VoltVaidya.
Loads environment variables and exposes model and endpoint settings.
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load key-value pairs from local .env file relative to this config file
ENV_PATH = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=ENV_PATH)

# Model and host endpoint configurations for local Ollama instance
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen3:4b")
OLLAMA_API_BASE = os.getenv("OLLAMA_API_BASE", "http://localhost:11434")

# Ensure LiteLLM detects the base URL across environment lookups
os.environ["OLLAMA_API_BASE"] = OLLAMA_API_BASE
