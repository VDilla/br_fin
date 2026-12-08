from pathlib import Path

def build_css(dark=False, device="Desktop", step=1, unread=0):
    background = "#10182b" if dark else "#f4f5fc"
    foreground = "#f5f6ff" if dark else "#1c283f"
    return f"<style>.stApp{{background:{background};color:{foreground};}}.block-container{{max-width:1240px;padding-top:2rem;}}</style>"

def logo_path(dark=False):
    return str(Path(__file__).resolve().parents[1] / "assets" / ("logo_dark.svg" if dark else "logo_light.svg"))
