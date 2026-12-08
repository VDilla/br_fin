"""Reusable Streamlit page fragments."""
import streamlit as st
from .voice import dictation

def setup_problem_page(message):
    st.title("Briefly is not connected to its database yet")
    st.warning(message)

def retry_page():
    st.info("The database may be waking up. This can take a few seconds.")

def paste_box(label, which, assignment_id, api=None, lang="en-GB"):
    key = f"{which}_{assignment_id}"
    dictation(f"mic_{key}", key, lang=lang, api=api)
    return st.text_area(label, key=key)
