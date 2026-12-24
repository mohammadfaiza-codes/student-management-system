"""Login security: lockout, unlocking and not leaking usernames (NFR01)."""

import time

import pytest

from sms.auth import AuthError, login, unlock_account, list_locked_accounts


def fail_login(conn, username, times):
    for _ in range(times):
        with pytest.raises(AuthError):
            login(conn, username, "wrong-password")


def test_two_failures_do_not_lock(conn):                       # boundary
    fail_login(conn, "s001", 2)
    assert login(conn, "s001", "Study@123")["role"] == "student"


def test_third_failure_locks_the_account(conn):                # boundary
    fail_login(conn, "s001", 3)
    with pytest.raises(AuthError, match="locked"):
        login(conn, "s001", "Study@123")


def test_success_resets_the_failure_counter(conn):
    fail_login(conn, "s001", 2)
    login(conn, "s001", "Study@123")
    fail_login(conn, "s001", 2)                    # 2 more: still not locked
    assert login(conn, "s001", "Study@123")["username"] == "s001"


def test_unknown_and_known_users_get_the_same_message(conn):
    messages = []
    for username in ("ghost", "lecturer1"):
        with pytest.raises(AuthError) as err:
            login(conn, username, "wrong-password")
        messages.append(str(err.value))
    assert messages[0] == messages[1]


def test_unknown_user_takes_as_long_as_a_known_user(conn, admin):
    def fastest(username, runs=5):
        """Best of several runs: the minimum is the least noisy timing."""
        times = []
        for _ in range(runs):
            start = time.perf_counter()
            with pytest.raises(AuthError):
                login(conn, username, "wrong-password")
            times.append(time.perf_counter() - start)
            unlock_account(conn, admin, "admin")   # stop it locking
        return min(times)
    unknown, known = fastest("ghost"), fastest("admin")
    assert unknown > known / 3     # was ~250x faster before the fix


def test_admin_can_list_and_unlock_a_locked_account(conn, admin):
    fail_login(conn, "s002", 3)
    assert list_locked_accounts(conn, admin) == ["s002"]
    unlock_account(conn, admin, "s002")
    assert list_locked_accounts(conn, admin) == []
    assert login(conn, "s002", "Study@123")["username"] == "s002"


def test_unlock_resets_the_failure_counter(conn, admin):
    fail_login(conn, "s002", 3)
    unlock_account(conn, admin, "s002")
    fail_login(conn, "s002", 2)
    assert login(conn, "s002", "Study@123")["username"] == "s002"


def test_only_admins_can_unlock(conn, lecturer):
    with pytest.raises(AuthError, match="Permission denied"):
        unlock_account(conn, lecturer, "s002")


def test_unlocking_an_unknown_account_is_an_error(conn, admin):
    with pytest.raises(ValueError, match="No account"):
        unlock_account(conn, admin, "ghost")
