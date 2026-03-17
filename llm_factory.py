from typing import Optional

import google.generativeai as genai

from config import get_google_api_key, get_hf_api_token


def _configure_gemini() -> None:
    api_key = get_google_api_key()
    genai.configure(api_key=api_key)


def get_gemini_model(model: str = "gemini-2.5-pro"):
    """
    Central place to create the Gemini generative model.
    Uses the official google-generativeai client, no LangChain,
    to keep dependencies simpler and more compatible.
    """
    _configure_gemini()
    return genai.GenerativeModel(model)


def generate_gemini_response(prompt: str, model: str = "gemini-2.5-pro") -> str:
    try:
        _configure_gemini()
        m = genai.GenerativeModel(model)
        resp = m.generate_content(prompt)
        try:
            return resp.text  # type: ignore[attr-defined]
        except Exception:
            return str(resp)
    except Exception as e:
        # Fall back so pipeline keeps working even if Gemini fails
        return f"Gemini API error: {e}"


def get_hf_api_token_safe() -> Optional[str]:
    """
    Kept only so we can later integrate HF models if desired.
    Currently unused in the pipeline.
    """
    return get_hf_api_token()

