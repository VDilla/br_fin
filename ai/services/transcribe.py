"""Optional short-audio transcription with the configured Gemini model."""
from ai.config import settings
from .model_client import ModelConfigurationError, ModelUnavailableError, ModelResponseError

def transcribe(audio: bytes, mime: str, lang: str) -> str:
    if len(audio) > 2 * 1024 * 1024:
        raise ValueError("Audio must be 2 MB or smaller.")
    if not settings.gemini_api_key:
        raise ModelConfigurationError("Voice transcription is not available because Gemini is not configured.")
    try:
        from google import genai
        from google.genai import types
        client = genai.Client(api_key=settings.gemini_api_key)
        part = types.Part.from_bytes(data=audio, mime_type=mime)
        response = client.models.generate_content(
            model=settings.gemini_model,
            contents=[f"Transcribe this audio exactly in {lang}. Return only the words spoken.", part])
        text = (response.text or "").strip()
        if not text:
            raise ModelResponseError("No speech could be transcribed.")
        return text
    except (ModelConfigurationError, ModelResponseError):
        raise
    except Exception as exc:
        raise ModelUnavailableError("Voice transcription is temporarily unavailable.") from exc
