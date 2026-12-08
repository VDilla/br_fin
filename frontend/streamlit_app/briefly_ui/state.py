"""Streamlit job and toast helpers."""
import streamlit as st

JOBS = {}

def init():
    st.session_state.setdefault("queued_jobs", [])
    st.session_state.setdefault("toasts", [])

def queue(name, callback, *args, **kwargs):
    st.session_state.queued_jobs.append((name, callback, args, kwargs))

def run_job():
    pending = st.session_state.get("queued_jobs", [])
    if pending:
        name, callback, args, kwargs = pending.pop(0)
        with st.spinner(name):
            callback(*args, **kwargs)

def flush_toasts():
    for message in st.session_state.pop("toasts", []):
        st.toast(message)
