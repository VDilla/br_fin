"""Streamlit component wrapper for browser speech recognition and token storage."""
from pathlib import Path
import streamlit.components.v1 as components

_COMPONENT_DIR = Path(__file__).resolve().parents[1] / "components" / "browser_bridge"
_bridge = components.declare_component("briefly_browser_bridge", path=str(_COMPONENT_DIR))

def dictate(target: str, lang: str = "en-GB", label: str = "🎤 Dictate", key: str | None = None):
    return _bridge(mode="dictate", target=target, lang=lang, label=label, key=key, default=None)

def token_storage(action: str, token: str = "", key: str = "briefly_token"):
    """Load, save or clear the signed-in token in this browser's localStorage."""
    return _bridge(mode="storage", action=action, token=token, key=key, default=None)
