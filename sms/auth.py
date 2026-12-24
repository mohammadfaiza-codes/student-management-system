"""Authentication, account lockout and role permissions.

Implements FR01 (login), FR06 (role-based access) and NFR01 (salted
password hashes and lockout after repeated failed logins).

Security notes:
    * Passwords are never stored; only a PBKDF2-SHA256 hash and a random
      salt are saved.
    * A failed login gives the same message, and takes about the same
      time, whether or not the username exists, so usernames cannot be
      discovered by trying them.
"""

import hashlib
import hmac
import secrets

MAX_ATTEMPTS = 3          # failed logins before an account is locked
ITERATIONS = 100_000      # PBKDF2 work factor; higher is slower to attack
INVALID_LOGIN = "Invalid username or password"
LOCKED = ("Account locked after too many failed attempts - "
          "contact an administrator")

PERMISSIONS = {
    "admin": {"manage_students", "view_students", "generate_report",
              "unlock_accounts"},
    "lecturer": {"record_grade", "view_students", "generate_report"},
    "student": {"view_own_results"},
}

# A fixed salt used only to spend the same hashing time on unknown users.
_DUMMY_SALT = "00" * 16


class AuthError(Exception):
    """Raised for failed logins and for actions a role is not allowed."""


def hash_password(password, salt=None):
    """Hash a password with salted PBKDF2-SHA256.

    Args:
        password (str): The plain-text password.
        salt (str, optional): Hex salt. A new random 16-byte salt is made
            if it is not given.

    Returns:
        tuple[str, str]: ``(hash_hex, salt_hex)``.
    """
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(),
                                 bytes.fromhex(salt), ITERATIONS)
    return digest.hex(), salt


def create_user(conn, username, password, role):
    """Create a login account.

    Args:
        conn (sqlite3.Connection): Open database connection.
        username (str): Unique login name.
        password (str): Plain-text password (only its hash is stored).
        role (str): ``"admin"``, ``"lecturer"`` or ``"student"``.

    Raises:
        ValueError: If the role is not one of the known roles.
    """
    if role not in PERMISSIONS:
        raise ValueError(f"Unknown role: {role}")
    pw_hash, salt = hash_password(password)
    conn.execute("INSERT INTO users (username, password_hash, salt, role) "
                 "VALUES (?, ?, ?, ?)", (username, pw_hash, salt, role))
    conn.commit()


def login(conn, username, password):
    """Check a username and password and return the logged-in user.

    Each wrong password adds one to the account's failure counter; the
    account is locked when it reaches ``MAX_ATTEMPTS``. A correct login
    resets the counter to zero.

    Args:
        conn (sqlite3.Connection): Open database connection.
        username (str): The login name typed by the user.
        password (str): The password typed by the user.

    Returns:
        dict: ``{"username": ..., "role": ...}``.

    Raises:
        AuthError: If the details are wrong or the account is locked.
    """
    row = conn.execute("SELECT * FROM users WHERE username = ?",
                       (username,)).fetchone()
    if row is None:
        hash_password(password, _DUMMY_SALT)   # same cost as a real check
        raise AuthError(INVALID_LOGIN)
    if row["locked"]:
        raise AuthError(LOCKED)
    pw_hash, _ = hash_password(password, row["salt"])
    if not hmac.compare_digest(pw_hash, row["password_hash"]):
        attempts = row["failed_attempts"] + 1
        locked = int(attempts >= MAX_ATTEMPTS)
        conn.execute("UPDATE users SET failed_attempts = ?, locked = ? "
                     "WHERE username = ?", (attempts, locked, username))
        conn.commit()
        raise AuthError(LOCKED if locked else INVALID_LOGIN)
    conn.execute("UPDATE users SET failed_attempts = 0 WHERE username = ?",
                 (username,))
    conn.commit()
    return {"username": row["username"], "role": row["role"]}


def require(user, action):
    """Stop an action if the user's role does not allow it (FR06).

    Args:
        user (dict): The logged-in user from :func:`login`.
        action (str): A permission name, e.g. ``"record_grade"``.

    Raises:
        AuthError: If the role does not have the permission.
    """
    if action not in PERMISSIONS.get(user["role"], set()):
        raise AuthError(f"Permission denied: a {user['role']} cannot "
                        f"{action.replace('_', ' ')}")


def list_locked_accounts(conn, user):
    """Return the usernames of all locked accounts (administrators only).

    Args:
        conn (sqlite3.Connection): Open database connection.
        user (dict): The logged-in user.

    Returns:
        list[str]: Locked usernames in alphabetical order.

    Raises:
        AuthError: If the user is not an administrator.
    """
    require(user, "unlock_accounts")
    rows = conn.execute("SELECT username FROM users WHERE locked = 1 "
                        "ORDER BY username")
    return [row["username"] for row in rows]


def unlock_account(conn, user, username):
    """Unlock an account and reset its failure counter (administrators).

    Args:
        conn (sqlite3.Connection): Open database connection.
        user (dict): The logged-in user.
        username (str): The account to unlock.

    Raises:
        AuthError: If the user is not an administrator.
        ValueError: If no account has that username.
    """
    require(user, "unlock_accounts")
    cursor = conn.execute("UPDATE users SET locked = 0, failed_attempts = 0 "
                          "WHERE username = ?", (username,))
    conn.commit()
    if cursor.rowcount == 0:
        raise ValueError(f"No account called {username}")
