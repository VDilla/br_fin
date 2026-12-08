"""Small session helpers. Persisted data remains owned by the backend API."""
import streamlit as st

def start_session(body):
    st.session_state.token = body.get("token")
    profile = body.get("user", {})
    st.session_state.profile = profile
    ask_password = (profile.get("settings") or {}).get("ask_pw", False)
    st.session_state.save_token = None if ask_password else body.get("token")

def restore_session(token):
    if (st.session_state.get("profile") or {}).get("settings", {}).get("ask_pw", False):
        st.session_state.token = None
        st.session_state.save_token = ""
        st.session_state.notice = "Please type your password to continue."
        return False
    st.session_state.token = token
    return bool(token)

def end_session():
    st.session_state.token = None
    st.session_state.profile = None
    st.session_state.save_token = ""
