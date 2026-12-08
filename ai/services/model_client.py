"""Gemini structured generation adapter. It is optional and never required for the base app."""
from ai.config import settings

class ModelConfigurationError(RuntimeError): pass
class ModelUnavailableError(RuntimeError): pass
class ModelRateLimitError(RuntimeError): pass
class ModelResponseError(RuntimeError): pass

def generate_structured(prompt: str, schema: dict):
    if not settings.gemini_api_key:
        raise ModelConfigurationError("Gemini is not configured. Add GEMINI_API_KEY to the app's Secrets.")
    if len(prompt) > 60000:
        raise ModelResponseError("The request is too large to send to Gemini.")
    try:
        from google import genai
        from google.genai import types
        client = genai.Client(api_key=settings.gemini_api_key)
        response = client.models.generate_content(model=settings.gemini_model, contents=prompt,
            config=types.GenerateContentConfig(response_mime_type="application/json", response_schema=schema))
        if not response.text:
            raise ModelResponseError("The model returned an empty response.")
        return response.text
    except ModelConfigurationError:
        raise
    except ModelResponseError:
        raise
    except Exception as exc:
        raise ModelUnavailableError("Gemini is temporarily unavailable.") from exc

def check_connection():
    return bool(settings.gemini_api_key)
