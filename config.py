"""Sozlamalar. Barcha maxfiy ma'lumotlar .env fayldan o'qiladi."""
import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "").strip()
ANTHROPIC_MODEL = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-5").strip()
AI_PROVIDER = os.getenv("AI_PROVIDER", "anthropic").strip().lower()
LOCAL_AI_URL = os.getenv("LOCAL_AI_URL", "").strip().rstrip("/")
LOCAL_AI_MODEL = os.getenv("LOCAL_AI_MODEL", "talabaai").strip()
LOCAL_AI_API_KEY = os.getenv("LOCAL_AI_API_KEY", "").strip()

DB_PATH = str(BASE_DIR / os.getenv("DB_PATH", "talabaai.db"))
MAX_HISTORY = int(os.getenv("MAX_HISTORY", "16"))
RATE_LIMIT_PER_HOUR = int(os.getenv("RATE_LIMIT_PER_HOUR", "40"))
RESTART_DELAY = float(os.getenv("RESTART_DELAY", "5"))

# Render 24/7 keepalive
PORT = int(os.getenv("PORT", "10000"))
RENDER_EXTERNAL_URL = os.getenv("RENDER_EXTERNAL_URL", "").strip().rstrip("/")
RENDER_INTERNAL_HOSTNAME = os.getenv("RENDER_INTERNAL_HOSTNAME", "").strip().rstrip("/")
KEEPALIVE_INTERVAL = float(os.getenv("KEEPALIVE_INTERVAL", "600"))  # 10 min
KEEPALIVE_ENABLED = os.getenv("KEEPALIVE_ENABLED", "1").strip() not in ("0", "false", "no")
