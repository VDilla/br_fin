import os
from ai.config import settings
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "gemini" if settings.gemini_api_key else "none")
RETRIEVAL_THRESHOLD = 0.15
MIN_TERM_COVERAGE = 0.7
RELATIVE_CUTOFF = 0.5
TOP_K = 4
