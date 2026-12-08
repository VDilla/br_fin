from ai.config import settings

def status():
    configured = bool(settings.gemini_api_key)
    return {"configured": configured,
        "model": settings.gemini_model if configured else None,
        "message": "AI explanations are available." if configured else "AI not switched on. Rule-based results are still available."}
