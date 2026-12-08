"""Voice-to-text controls. Place each dictation control before its text widget."""
import hashlib
import streamlit as st
from .bridge import dictate
from .logic import append_transcript

def dictation(key: str, target_state_key: str, label: str = "🎤 Dictate",
              lang: str = "en-GB", api=None) -> None:
    result = dictate(target=target_state_key, lang=lang, label=label, key=key)
    if result:
        seen_key = f"voice_seen_{target_state_key}"
        if result.get("id") != st.session_state.get(seen_key):
            st.session_state[seen_key] = result.get("id")
            if result.get("event") == "final" and result.get("text", "").strip():
                st.session_state[target_state_key] = append_transcript(
                    st.session_state.get(target_state_key, ""), result["text"])
                st.rerun()
            elif result.get("event") == "unsupported":
                st.session_state.voice_fallback = True
                st.info("Browser dictation is unsupported here. Use the audio recorder below.")
    if st.session_state.get("voice_fallback", False):
        recording = st.audio_input("Record a short voice note", key=f"audio_{key}")
        if recording is not None and api is not None:
            audio = recording.getvalue()
            if len(audio) > 2 * 1024 * 1024:
                st.error("Audio must be 2 MB or smaller.")
            else:
                digest = hashlib.sha256(audio).hexdigest()
                marker = f"audio_seen_{target_state_key}"
                if digest != st.session_state.get(marker):
                    st.session_state[marker] = digest
                    try:
                        result = api.request("POST", "/api/v1/voice/transcribe",
                            data={"lang": lang},
                            files={"file": ("recording.wav", audio, "audio/wav")})
                        st.session_state[target_state_key] = append_transcript(
                            st.session_state.get(target_state_key, ""), result.get("text", ""))
                        st.rerun()
                    except Exception as exc:
                        st.error(str(getattr(exc, "message", exc)))
