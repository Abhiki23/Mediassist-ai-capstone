"""Authentication & User Registration module (SQLite + PBKDF2 + HMAC signed tokens).

Uses SQLite in ./data/users.db so registration works even when the institute's PostgreSQL DB is read-only.
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import secrets
import sqlite3
import time
from pathlib import Path
from typing import Any, Dict, Optional

DB_PATH = Path("./data/users.db")
TOKEN_SECRET = os.getenv("AUTH_SECRET_KEY", "mediassist-capstone-dev-secret-change-in-prod").encode("utf-8")
TOKEN_TTL_SECONDS = 60 * 60 * 24  # 24 hours

VALID_ROLES = [
    "Doctor",
    "Hospital Administrator",
    "Front Desk Staff",
    "Insurance Team",
    "Clinical Operations Team",
]


def _get_conn() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            role TEXT NOT NULL,
            password_hash TEXT NOT NULL,
            created_at INTEGER NOT NULL
        )
        """
    )
    conn.commit()
    return conn


def _hash_password(password: str, salt: Optional[str] = None) -> str:
    salt_val = salt or secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt_val.encode("utf-8"), 120_000)
    return f"{salt_val}${dk.hex()}"


def _verify_password(password: str, stored_hash: str) -> bool:
    try:
        salt_val, hex_digest = stored_hash.split("$", 1)
        expected = _hash_password(password, salt_val).split("$", 1)[1]
        return hmac.compare_digest(hex_digest, expected)
    except Exception:
        return False


def _create_token(payload: Dict[str, Any]) -> str:
    data = {**payload, "exp": int(time.time()) + TOKEN_TTL_SECONDS}
    b64_payload = base64.urlsafe_b64encode(json.dumps(data).encode("utf-8")).decode("ascii")
    sig = hmac.new(TOKEN_SECRET, b64_payload.encode("ascii"), hashlib.sha256).hexdigest()
    return f"{b64_payload}.{sig}"


def verify_token(token: str) -> Optional[Dict[str, Any]]:
    try:
        b64_payload, sig = token.split(".", 1)
        expected_sig = hmac.new(TOKEN_SECRET, b64_payload.encode("ascii"), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(sig, expected_sig):
            return None
        data = json.loads(base64.urlsafe_b64decode(b64_payload.encode("ascii")).decode("utf-8"))
        if int(data.get("exp", 0)) < int(time.time()):
            return None
        return data
    except Exception:
        return None


def register_user(full_name: str, email: str, password: str, role: str) -> Dict[str, Any]:
    clean_email = email.strip().lower()
    if not clean_email or "@" not in clean_email:
        raise ValueError("Please enter a valid email address.")
    if len(password) < 6:
        raise ValueError("Password must be at least 6 characters.")
    chosen_role = role if role in VALID_ROLES else "Doctor"

    conn = _get_conn()
    try:
        existing = conn.execute("SELECT id FROM users WHERE email = ?", (clean_email,)).fetchone()
        if existing:
            raise ValueError("An account with this email already exists.")
        pw_hash = _hash_password(password)
        conn.execute(
            "INSERT INTO users (full_name, email, role, password_hash, created_at) VALUES (?, ?, ?, ?, ?)",
            (full_name.strip(), clean_email, chosen_role, pw_hash, int(time.time())),
        )
        conn.commit()
        user = {"full_name": full_name.strip(), "email": clean_email, "role": chosen_role}
        return {"user": user, "token": _create_token(user)}
    finally:
        conn.close()


def authenticate_user(email: str, password: str) -> Dict[str, Any]:
    clean_email = email.strip().lower()
    conn = _get_conn()
    try:
        row = conn.execute("SELECT * FROM users WHERE email = ?", (clean_email,)).fetchone()
        if not row or not _verify_password(password, row["password_hash"]):
            raise ValueError("Invalid email or password.")
        user = {"full_name": row["full_name"], "email": row["email"], "role": row["role"]}
        return {"user": user, "token": _create_token(user)}
    finally:
        conn.close()
