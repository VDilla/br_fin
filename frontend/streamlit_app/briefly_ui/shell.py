"""Shared layout shell elements."""
import streamlit as st
from .content import FOOTER

def header(title="Briefly"):
    st.title(title)
    st.caption("GUIDE, NOT GENERATE — your work stays yours.")

def footer():
    st.divider()
    st.caption(FOOTER)
