"""Safe backend defaults; only the three root values are configured in Cloud Secrets."""
from ai.config import secret
SESSION_TTL_HOURS = 168
IDLE_LOCK_MINUTES = 10
MAX_UPLOAD_MB = 10
AI_ENABLED = True
DATABASE_URL = secret("DATABASE_URL")
