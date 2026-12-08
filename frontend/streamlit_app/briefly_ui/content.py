"""Fixed wording, palette and setting defaults used by the UI."""
DEFAULT_SETTINGS = {"lock": True, "remind": True, "plan": True, "review": True, "ask_pw": False}
SECURITY_SWITCHES = [
    ("ask_pw", "Ask for my password every time", "Off: this browser stays signed in. On: type your password again after every refresh or return visit"),
    ("lock", "Lock after 10 minutes idle", "Ask to sign in again after a break"),
]
BLOBS = {
    1: ("#dfe4ff", "#d8f6ef"), 2: ("#e6e3ff", "#d9f3ee"),
    3: ("#dce9ff", "#e4e1ff"), 4: ("#d9f4ef", "#dfe4ff"),
    5: ("#e5e8ff", "#d7f3ec"),
}
FOOTER = "© 2026 Code Masters. All rights reserved."
NOT_FOUND = "This is not in your uploaded documents. Please ask your lecturer."
