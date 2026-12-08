"""Dictation control. Call before creating the associated text widget."""
import streamlit as st
from .bridge import dictate
from .logic import append_transcript

def dictation(key: str, target_state_key: str, label: str = "🎤 Dictate", lang: str = "en-GB") -> None:
    result = dictate(target=target_state_key, lang=lang, label=label, key=key)
    if not result:
        return
    seen_key = f"voice_seen_{target_state_key}"
    if result.get("id") == st.session_state.get(seen_key):
        return
    st.session_state[seen_key] = result.get("id")
    if result.get("event") == "final" and result.get("text", "").strip():
        st.session_state[target_state_key] = append_transcript(
            st.session_state.get(target_state_key, ""), result["text"])
        st.rerun()
    elif result.get("event") == "unsupported":
        st.info("Voice input is not supported in this browser. You can type in the text box instead.")
