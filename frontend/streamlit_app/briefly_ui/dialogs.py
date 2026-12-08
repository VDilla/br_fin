"""Small confirmation-dialog helpers."""
import streamlit as st

def confirm_delete(label, key="confirm_delete"):
    return st.checkbox(f"I understand. Delete {label}.", key=key)
