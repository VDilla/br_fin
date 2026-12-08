"""HTML helpers. Always escape content coming from a student or document."""
from .logic import esc

def pill(text):
    return f'<span class="briefly-pill">{esc(text)}</span>'

def card(title, body):
    return f'<section class="briefly-card"><h3>{esc(title)}</h3><p>{esc(body)}</p></section>'
