"""Briefly Streamlit frontend. Run from repo root: streamlit run frontend/streamlit_app/app.py"""
from __future__ import annotations
import sys
from pathlib import Path
import streamlit as st

ROOT = Path(__file__).resolve().parents[2]
for entry in (ROOT, ROOT / "backend"):
    if str(entry) not in sys.path:
        sys.path.insert(0, str(entry))

from briefly_ui.embedded import database_problem, embedded_client
from briefly_ui.api import ApiClient, ApiError
from briefly_ui.voice import dictation
from briefly_ui.bridge import token_storage, voice_language_storage
from briefly_ui.pdf import plan_pdf

st.set_page_config(page_title="Briefly", page_icon="🧭", layout="wide", initial_sidebar_state="collapsed")
st.markdown("""
<style>
.stApp { background:#f4f5fc; color:#1c283f; }
.block-container { max-width:1240px; padding-top:2rem; }
h1,h2,h3 { color:#1c283f; letter-spacing:-.02em; }
.stButton>button,.stFormSubmitButton>button { border-radius:999px; border:0; background:#6b72e0; color:white; font-weight:650; }
.stButton>button:hover,.stFormSubmitButton>button:hover { background:#535bc8; color:white; }
[data-testid="stSidebar"] { background:#202b47; }
[data-testid="stSidebar"] * { color:#f5f6ff; }
</style>
""", unsafe_allow_html=True)

st.session_state.setdefault("token", None)
st.session_state.setdefault("active_assignment", None)
st.session_state.setdefault("analysis", {})
st.session_state.setdefault("voice_lang", "en-GB")
persisted = token_storage("load", key="briefly_token_load")
persisted_voice = voice_language_storage("load", key="briefly_voice_load")
if persisted_voice and persisted_voice.get("event") == "loaded" and persisted_voice.get("value") in {"en-GB", "en-US", "si-LK", "ta-LK"}:
    st.session_state.voice_lang = persisted_voice["value"]
if not st.session_state.token and persisted and persisted.get("event") == "loaded" and persisted.get("token"):
    st.session_state.token = persisted["token"]
    st.rerun()

problem = database_problem()
if problem:
    st.title("Briefly")
    st.subheader("Briefly is not connected to its database yet")
    st.warning(problem)
    st.caption("For local development, set DATABASE_URL to a SQLite URL in .streamlit/secrets.toml.")
    st.stop()

try:
    transport = embedded_client()
    api = ApiClient(transport, st.session_state.token)
except Exception as exc:
    st.error("Briefly could not connect to its database. Check the app's Secrets.")
    st.caption(str(exc))
    st.stop()

def logout():
    token_storage("clear", key="briefly_token_clear")
    st.session_state.token = None
    st.session_state.active_assignment = None
    st.rerun()

def login_view():
    st.title("Briefly")
    st.write("Understand the task. Know what earns marks. Plan your own work.")
    st.info("GUIDE, NOT GENERATE — Briefly supports your learning; it does not write your assignment.")
    login_tab, register_tab = st.tabs(["Sign in", "Create account"])
    with login_tab:
        with st.form("login_form"):
            email = st.text_input("Email")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Sign in", use_container_width=True)
        if submitted:
            try:
                result = api.request("POST", "/api/v1/auth/login", json={"email": email, "password": password})
                if result.get("user", {}).get("settings", {}).get("ask_pw", False):
                    token_storage("clear", key="briefly_token_login_clear")
                else:
                    token_storage("save", result["token"], key="briefly_token_login_save")
                st.session_state.token = result["token"]
                st.rerun()
            except ApiError as error:
                st.error(error.message)
    with register_tab:
        with st.form("register_form"):
            name = st.text_input("Your name")
            course = st.text_input("Course")
            new_email = st.text_input("Email address")
            new_password = st.text_input("Password (8–128 characters)", type="password")
            create = st.form_submit_button("Create account", use_container_width=True)
        if create:
            try:
                api.request("POST", "/api/v1/auth/register",
                    json={"name": name, "course": course, "email": new_email, "password": new_password})
                st.success("Account created. Please sign in.")
            except ApiError as error:
                st.error(error.message)

if not st.session_state.token:
    login_view()
    st.stop()

api.token = st.session_state.token
try:
    profile = api.request("GET", "/api/v1/auth/me")
except ApiError:
    st.session_state.token = None
    st.warning("Your session has expired. Please sign in again.")
    st.rerun()

with st.sidebar:
    st.title("Briefly")
    page = st.radio("Navigate", ["Assignments", "Progress", "Settings", "Help"])
    st.divider()
    st.caption(f"Signed in as {profile.get('name') or profile.get('email')}")
    if st.button("Sign out", use_container_width=True):
        logout()

if page == "Assignments":
    st.title("My assignments")
    st.write("Start with your assignment brief. You stay in control of the work.")
    dictation("mic_new_assignment", "assignment_name", lang=st.session_state.voice_lang, api=api)
    with st.form("new_assignment_form"):
        name = st.text_input("Assignment name", key="assignment_name", placeholder="e.g. Cloud Computing Report")
        create = st.form_submit_button("Create assignment")
    if create and name.strip():
        try:
            item = api.request("POST", "/api/v1/assignments", json={"name": name.strip()})
            st.session_state.active_assignment = item["id"]
            st.rerun()
        except ApiError as error:
            st.error(error.message)
    try:
        assignments = api.request("GET", "/api/v1/assignments")
    except ApiError as error:
        st.error(error.message)
        assignments = []
    if not assignments:
        st.info("You have no assignments yet. Create one above.")
    for item in assignments:
        with st.container(border=True):
            left, right = st.columns([4,1])
            left.subheader(item["name"])
            left.caption(f"{len(item.get('documents', []))} document(s) uploaded")
            if right.button("Open", key=f"open_{item['id']}"):
                st.session_state.active_assignment = item["id"]
    selected = st.session_state.active_assignment
    if selected:
        try:
            assignment = api.request("GET", f"/api/v1/assignments/{selected}")
            st.divider()
            st.header(assignment["name"])
            read, marking, plan, ask, review = st.tabs(["1 · Read", "2 · Marking", "3 · Plan", "4 · Ask", "5 · Review"])
            with read:
                st.write("Upload a brief. PDF, DOCX, PPTX and TXT are supported; maximum 10 MB.")
                brief = st.file_uploader("Assignment brief", type=["pdf","docx","pptx","txt"], key=f"brief_{selected}")
                if brief and st.button("Upload brief", key=f"upload_brief_{selected}"):
                    try:
                        api.request("POST", f"/api/v1/assignments/{selected}/documents",
                            data={"role":"brief"}, files={"file":(brief.name, brief.getvalue(), brief.type)})
                        st.success("Brief uploaded and text extracted.")
                        st.rerun()
                    except ApiError as error:
                        st.error(error.message)
                dictation(f"mic_brief_{selected}", f"paste_brief_{selected}", lang=st.session_state.voice_lang, api=api)
                pasted = st.text_area("Or paste your assignment text here", key=f"paste_brief_{selected}")
                if st.button("Save pasted brief", key=f"save_brief_{selected}") and pasted.strip():
                    try:
                        api.request("POST",f"/api/v1/assignments/{selected}/documents/text",
                            json={"text":pasted,"role":"brief"})
                        st.success("Brief text saved.")
                        st.rerun()
                    except ApiError as error:
                        st.error(error.message)
                if st.button("Break down my brief", key=f"analyse_{selected}"):
                    try:
                        st.session_state.analysis[selected] = api.request("POST",f"/api/v1/assignments/{selected}/brief/analyze")
                    except ApiError as error:
                        st.error(error.message)
                if selected in st.session_state.analysis:
                    st.json(st.session_state.analysis[selected])
                for doc in assignment.get("documents",[]):
                    st.caption(f"{doc['file_name']} · {doc['document_category']} · {doc['page_count']} page(s)")
            with marking:
                st.write("Upload your marking guide separately.")
                rubric = st.file_uploader("Marking guide", type=["pdf","docx","pptx","txt"], key=f"rubric_{selected}")
                if rubric and st.button("Upload marking guide", key=f"upload_rubric_{selected}"):
                    try:
                        api.request("POST",f"/api/v1/assignments/{selected}/documents",
                            data={"role":"rubric"},files={"file":(rubric.name,rubric.getvalue(),rubric.type)})
                        st.success("Marking guide uploaded.")
                        st.rerun()
                    except ApiError as error:
                        st.error(error.message)
                dictation(f"mic_rubric_{selected}", f"paste_rubric_{selected}", lang=st.session_state.voice_lang, api=api)
                rubric_text = st.text_area("Or paste your marking guide here", key=f"paste_rubric_{selected}")
                if st.button("Save marking guide text", key=f"save_rubric_{selected}") and rubric_text.strip():
                    api.request("POST",f"/api/v1/assignments/{selected}/documents/text",json={"text":rubric_text,"role":"rubric"})
                    st.success("Marking guide text saved.")
                if st.button("Translate rubric", key=f"rubric_analyse_{selected}"):
                    try:
                        st.json(api.request("POST",f"/api/v1/assignments/{selected}/rubric/analyze"))
                    except ApiError as error:
                        st.error(error.message)
            with plan:
                due = st.date_input("Due date", key=f"due_{selected}")
                hours = st.number_input("Hours available per week",min_value=1,max_value=80,value=6,key=f"hours_{selected}")
                size = st.selectbox("Task size",["Small","Medium","Big"],key=f"size_{selected}")
                if st.button("Create my plan",key=f"create_plan_{selected}"):
                    try:
                        result=api.request("PUT",f"/api/v1/assignments/{selected}/plan",
                            json={"due_date":due.isoformat(),"hours_per_week":hours,"size":size})
                        st.session_state[f"plan_{selected}"]=result
                    except ApiError as error:
                        st.error(error.message)
                current_plan=st.session_state.get(f"plan_{selected}") or assignment.get("plan")
                if current_plan:
                    for stage in current_plan.get("bars",[]):
                        st.write(f"**{stage['name']}** · {stage['start']} – {stage['end']} · {stage['hours']} hours")
                    st.download_button("Download plan PDF", plan_pdf(assignment["name"], current_plan.get("bars", [])),
                        file_name="briefly-plan.pdf", mime="application/pdf", key=f"download_plan_{selected}")
            with ask:
                st.write("Answers are drawn only from documents uploaded to this assignment.")
                dictation(f"mic_question_{selected}", f"question_{selected}", lang=st.session_state.voice_lang, api=api)
                question=st.text_area("Ask a question",max_chars=1000,key=f"question_{selected}")
                if st.button("Ask Briefly",key=f"ask_{selected}"):
                    try:
                        result=api.request("POST",f"/api/v1/assignments/{selected}/ask",json={"question":question})
                        st.write(result["answer"])
                        for citation in result.get("citations",[]):
                            st.caption(f"Source: {citation.get('file')} · page {citation.get('page')}")
                    except ApiError as error:
                        st.error(error.message)
            with review:
                st.write("Review is a self-check, not a grade. Briefly will not rewrite your draft.")
                dictation(f"mic_draft_{selected}", f"draft_{selected}", lang=st.session_state.voice_lang, api=api)
                draft=st.text_area("Paste your final text here",key=f"draft_{selected}")
                if st.button("Check my work",key=f"review_{selected}"):
                    try:
                        st.json(api.request("POST",f"/api/v1/assignments/{selected}/review/text",json={"text":draft}))
                    except ApiError as error:
                        st.error(error.message)
        except ApiError as error:
            st.error(error.message)
elif page == "Progress":
    st.title("Progress")
    try:
        for item in api.request("GET","/api/v1/assignments"):
            st.write(f"**{item['name']}**")
            st.progress(0.2)
    except ApiError as error:
        st.error(error.message)
elif page == "Settings":
    st.title("Settings · Security")
    voice_options = {"English (UK)": "en-GB", "English (US)": "en-US", "Sinhala": "si-LK", "Tamil": "ta-LK"}
    current_voice = next((label for label, code in voice_options.items() if code == st.session_state.voice_lang), "English (UK)")
    selected_voice = st.selectbox("Voice language", list(voice_options), index=list(voice_options).index(current_voice))
    st.session_state.voice_lang = voice_options[selected_voice]
    voice_language_storage("save", st.session_state.voice_lang, key="briefly_voice_save")
    current=profile.get("settings",{})
    ask_pw=st.toggle("Ask for my password every time",value=bool(current.get("ask_pw",False)),
        help="Sign-in always needs email and password. When on, the browser should not remember your sign-in.")
    lock=st.toggle("Lock after 10 minutes idle",value=bool(current.get("lock",True)))
    if st.button("Save settings"):
        try:
            api.request("PUT","/api/v1/auth/settings",json={"ask_pw":ask_pw,"lock":lock})
            if ask_pw:
                token_storage("clear", key="briefly_token_settings_clear")
            else:
                token_storage("save", st.session_state.token or "", key="briefly_token_settings_save")
            st.success("Settings saved.")
        except ApiError as error:
            st.error(error.message)
elif page == "Help":
    st.title("Help and FAQ")
    st.markdown("**Does Briefly write my assignment?** No. It guides your own work.\n\n**What if an answer is not in my documents?** Briefly tells you to ask your lecturer.\n\n**Does Gemini have to be enabled?** No. Rule-based analysis remains available.")
st.divider()
st.caption("© 2026 Code Masters. All rights reserved.")
