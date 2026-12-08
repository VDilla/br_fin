"""Shared secrets helper for the three deployment values."""
import os

def secret(name: str, default: str = "") -> str:
    """Environment variable first, then Streamlit Secrets, then default. Never raises."""
    value = os.getenv(name)
    if value:
        return value
    try:
        import streamlit as st
        return str(st.secrets.get(name, default))
    except Exception:
        return default

class Settings:
    gemini_api_key = secret("GEMINI_API_KEY")
    gemini_model = secret("GEMINI_MODEL", "gemini-3.5-flash-lite")

settings = Settings()
