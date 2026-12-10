"""Authentication and permissions (FR01, FR06, NFR01)."""

import hashlib
import hmac
import secrets

ITERATIONS = 100_000

PERMISSIONS = {
    "admin": {"manage_students", "view_students", "generate_report"},
    "lecturer": {"record_grade", "view_students", "generate_report"},
    "student": {"view_own_results"},
}


class AuthError(Exception):
    """Raised for failed logins and permission problems."""


def hash_password(password, salt=None):
    """Return (hash, salt) using salted PBKDF2-SHA256 - passwords are never stored as text."""
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), ITERATIONS)
    return digest.hex(), salt


def create_user(conn, username, password, role):
    if role not in PERMISSIONS:
        raise ValueError(f"Unknown role: {role}")
    pw_hash, salt = hash_password(password)
    conn.execute("INSERT INTO users (username, password_hash, salt, role) VALUES (?, ?, ?, ?)",
                 (username, pw_hash, salt, role))
    conn.commit()


def login(conn, username, password):
    """Check the credentials and return the user."""
    row = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
    if row is None:
        raise AuthError("Invalid username or password")
    pw_hash, _ = hash_password(password, row["salt"])
    if not hmac.compare_digest(pw_hash, row["password_hash"]):
        raise AuthError("Invalid username or password")
    return {"username": row["username"], "role": row["role"]}


def require(user, action):
    """Stop the action if the user's role does not allow it."""
    if action not in PERMISSIONS.get(user["role"], set()):
        raise AuthError(f"Permission denied: a {user['role']} cannot {action.replace('_', ' ')}")
