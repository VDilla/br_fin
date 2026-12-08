"""Pure frontend helpers, with no Streamlit dependency."""
import html
import re

def esc(value):
    return html.escape(str(value or ""), quote=True)

def append_transcript(current, transcript):
    text = (transcript or "").strip()
    return (f"{current or ''} {text}").strip() if text else (current or "")

def device_width(device):
    return {"Phone": 390, "Tablet": 768, "Desktop": 1280}.get(device, 1280)

def safe_key(value):
    return re.sub(r"[^a-zA-Z0-9_-]", "_", value)
