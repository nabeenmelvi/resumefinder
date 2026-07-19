"""
utils/auth.py
Password hashing (PBKDF2-HMAC-SHA256, salted) and simple session
management helpers for Admin / Recruiter login.

We avoid bcrypt/passlib as external deps and use Python's built-in
hashlib.pbkdf2_hmac, which is secure and dependency-free.
"""

import hashlib
import os
import binascii
from datetime import datetime, timedelta

import config
import database as db

PBKDF2_ITERATIONS = 260_000


def _hash_password(password: str, salt: bytes) -> str:
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, PBKDF2_ITERATIONS)
    return binascii.hexlify(dk).decode("utf-8")


def hash_new_password(password: str):
    """Returns (password_hash, salt_hex) for storing a new user."""
    salt = os.urandom(16)
    return _hash_password(password, salt), binascii.hexlify(salt).decode("utf-8")


def verify_password(password: str, password_hash: str, salt_hex: str) -> bool:
    salt = binascii.unhexlify(salt_hex)
    return _hash_password(password, salt) == password_hash


def validate_password_strength(password: str):
    """Returns (is_valid, message)."""
    if len(password) < config.MIN_PASSWORD_LENGTH:
        return False, f"Password must be at least {config.MIN_PASSWORD_LENGTH} characters."
    if not any(c.isdigit() for c in password):
        return False, "Password must contain at least one digit."
    if not any(c.isalpha() for c in password):
        return False, "Password must contain at least one letter."
    return True, "OK"


def create_user(username, password, role, full_name="", email=""):
    if role not in ("admin", "recruiter"):
        raise ValueError("role must be 'admin' or 'recruiter'")

    existing = db.execute("SELECT user_id FROM users WHERE username = ?", (username,), fetch="one")
    if existing:
        raise ValueError(f"Username '{username}' already exists.")

    valid, msg = validate_password_strength(password)
    if not valid:
        raise ValueError(msg)

    pw_hash, salt = hash_new_password(password)
    user_id = db.execute(
        """INSERT INTO users (username, password_hash, salt, role, full_name, email, created_at)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (username, pw_hash, salt, role, full_name, email, datetime.utcnow().isoformat()),
    )
    db.log_action(user_id, "user_created", f"role={role}")
    return user_id


def authenticate(username: str, password: str):
    """Returns a dict user record on success, or None on failure."""
    row = db.execute("SELECT * FROM users WHERE username = ?", (username,), fetch="one")
    if row is None:
        return None
    if not verify_password(password, row["password_hash"], row["salt"]):
        return None

    db.execute(
        "UPDATE users SET last_login = ? WHERE user_id = ?",
        (datetime.utcnow().isoformat(), row["user_id"]),
    )
    db.log_action(row["user_id"], "login")
    return dict(row)


def is_session_valid(login_time_iso: str) -> bool:
    login_time = datetime.fromisoformat(login_time_iso)
    return datetime.utcnow() - login_time < timedelta(minutes=config.SESSION_TIMEOUT_MINUTES)


def ensure_default_admin():
    """Creates a default admin/admin123 account on first run, for demo purposes."""
    existing = db.execute("SELECT user_id FROM users WHERE username = 'admin'", fetch="one")
    if existing is None:
        create_user("admin", "Admin@123", "admin", full_name="Default Admin")
