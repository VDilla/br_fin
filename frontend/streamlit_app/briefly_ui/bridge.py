"""Streamlit component wrappers for browser speech and local preferences."""
from pathlib import Path
import streamlit.components.v1 as components

_COMPONENT_DIR = Path(__file__).resolve().parents[1] / "components" / "browser_bridge"
_bridge = components.declare_component("briefly_browser_bridge", path=str(_COMPONENT_DIR))

def dictate(target: str, lang: str = "en-GB", label: str = "🎤 Dictate", key: str | None = None):
    return _bridge(mode="dictate", target=target, lang=lang, label=label, key=key, default=None)

def browser_storage(action: str, storage_key: str, value: str = "", key: str | None = None):
    return _bridge(mode="storage", action=action, storage_key=storage_key,
                   value=value, key=key, default=None)

def token_storage(action: str, token: str = "", key: str = "briefly_token"):
    """Load, save or clear the seven-day sign-in token."""
    return browser_storage(action, "briefly-token", token, key)

def voice_language_storage(action: str, language: str = "en-GB", key: str = "briefly_voice_lang"):
    """Remember the selected dictation language in this browser."""
    return browser_storage(action, "briefly-voice-lang", language, key)
