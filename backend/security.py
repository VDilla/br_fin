"""Password hashing, session tokens and a small per-email login throttle."""
from __future__ import annotations
import hashlib
import secrets
import hmac
import threading
import time

_lock = threading.Lock()
_failures: dict[str, tuple[int, float]] = {}
LOCKOUT_SECONDS = 15 * 60
MAX_FAILURES = 5

def hash_password(password: str) -> str:
    if not 8 <= len(password) <= 128:
        raise ValueError("Password must contain 8 to 128 characters.")
    salt = secrets.token_bytes(16)
    digest = hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1)
    return "scrypt$" + salt.hex() + "$" + digest.hex()

def verify_password(password: str, encoded: str) -> bool:
    try:
        scheme, salt_hex, digest_hex = encoded.split("$", 2)
        if scheme != "scrypt":
            return False
        actual = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt_hex), n=2**14, r=8, p=1)
        return hmac.compare_digest(actual.hex(), digest_hex)
    except Exception:
        return False

DUMMY_PASSWORD_HASH = hash_password("dummy-password-value")

def login_locked(email: str) -> bool:
    now = time.monotonic()
    with _lock:
        count, locked_until = _failures.get(email, (0, 0.0))
        if locked_until and locked_until > now:
            return True
        if locked_until and locked_until <= now:
            _failures.pop(email, None)
        return False

def record_login_failure(email: str) -> None:
    now = time.monotonic()
    with _lock:
        count, locked_until = _failures.get(email, (0, 0.0))
        count += 1
        _failures[email] = (count, now + LOCKOUT_SECONDS if count >= MAX_FAILURES else 0.0)

def clear_login_failures(email: str) -> None:
    with _lock:
        _failures.pop(email, None)

def new_token() -> str:
    return secrets.token_urlsafe(32)

def token_hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()
