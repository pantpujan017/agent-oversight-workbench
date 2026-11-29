
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import jwt
import pytest

import auth
import main

from cryptography.hazmat.primitives.asymmetric import ec
from fastapi.testclient import TestClient


USER_A = "11111111-1111-4111-8111-111111111111"
USER_B = "22222222-2222-4222-8222-222222222222"

SUPABASE_URL = "https://example.supabase.co"


@pytest.fixture
def api_environment(tmp_path, monkeypatch):
    """Configure isolated database and test authentication."""

    private_key = ec.generate_private_key(ec.SECP256R1())
    public_key = private_key.public_key()

    # Configure the real authentication dependency with test keys.
    monkeypatch.setattr(auth, "SUPABASE_URL", SUPABASE_URL)
    monkeypatch.setattr(
        auth,
        "SUPABASE_PUBLISHABLE_KEY",
        "test-publishable-key",
    )
    monkeypatch.setattr(
        auth,
        "SUPABASE_ISSUER",
        f"{SUPABASE_URL}/auth/v1",
    )

    monkeypatch.setattr(
        auth,
        "jwks_client",
        SimpleNamespace(
            get_signing_key_from_jwt=lambda token:
                SimpleNamespace(key=public_key)
        ),
    )

    # Give this test a separate SQLite database.
    monkeypatch.setattr(
        main,
        "DB_PATH",
        tmp_path / "http_security_test.db",
    )

    main.initialize_database()

    # Give each test user a separate workspace.
    workspace_root = tmp_path / "user_workspaces"

    def get_test_workspace(user_id):
        user_workspace = workspace_root / user_id
        user_workspace.mkdir(parents=True, exist_ok=True)
        return user_workspace

    monkeypatch.setattr(
        main,
        "get_user_workspace_root",
        get_test_workspace,
    )

    with TestClient(main.app) as client:
        yield client, private_key


def make_token(private_key, user_id):
    """Create a valid ES256 Supabase-style test token."""

    return jwt.encode(
        {
            "sub": user_id,
            "email": f"{user_id[:8]}@example.com",
            "iss": f"{SUPABASE_URL}/auth/v1",
            "aud": "authenticated",
            "role": "authenticated",
            "exp": datetime.now(timezone.utc)
            + timedelta(minutes=30),
        },
        private_key,
        algorithm="ES256",
    )


def auth_headers(private_key, user_id):
    return {
        "Authorization": f"Bearer {make_token(private_key, user_id)}"
    }


def insert_action(
    user_id,
    status="pending",
    execution_status="not_started",
):
    """Create an action owned by the specified user."""

    with main.get_db_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO actions (
                user_id,
                title,
                description,
                tool,
                target,
                status,
                execution_status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                user_id,
                "HTTP isolation test",
                "Testing user ownership through HTTP.",
                "copy_file",
                "project/plan.txt → review/result.txt",
                status,
                execution_status,
            ),
        )

        return cursor.lastrowid


@pytest.mark.parametrize(
    "endpoint",
    [
        "/actions",
        "/audit-log",
        "/execution-log",
    ],
)
def test_protected_endpoints_reject_missing_tokens(
    api_environment,
    endpoint,
):
    """Protected endpoints must reject unauthenticated requests."""

    client, _ = api_environment

    response = client.get(endpoint)

    assert response.status_code == 401


def test_http_actions_are_isolated_between_users(
    api_environment,
):
    """Each user should only receive their own actions."""

    client, private_key = api_environment

    action_a = insert_action(USER_A)
    action_b = insert_action(USER_B)

    response_a = client.get(
        "/actions",
        headers=auth_headers(private_key, USER_A),
    )

    response_b = client.get(
        "/actions",
        headers=auth_headers(private_key, USER_B),
    )

    assert response_a.status_code == 200
    assert response_b.status_code == 200

    actions_a = response_a.json()
    actions_b = response_b.json()

    ids_a = {action["id"] for action in actions_a}
    ids_b = {action["id"] for action in actions_b}

    assert action_a in ids_a
    assert action_b not in ids_a

    assert action_b in ids_b
    assert action_a not in ids_b


def test_http_user_cannot_approve_another_users_action(
    api_environment,
):
    """User B must not approve User A's action through the API."""

    client, private_key = api_environment

    action_id = insert_action(
        USER_A,
        status="pending",
    )

    response = client.post(
        f"/actions/{action_id}/decision",
        headers=auth_headers(private_key, USER_B),
        json={"decision": "approved"},
    )

    assert response.status_code == 404

    with main.get_db_connection() as connection:
        action = connection.execute(
            """
            SELECT status
            FROM actions
            WHERE id = ?
            """,
            (action_id,),
        ).fetchone()

        audit_count = connection.execute(
            """
            SELECT COUNT(*)
            FROM audit_log
            WHERE action_id = ?
            """,
            (action_id,),
        ).fetchone()[0]

    assert action["status"] == "pending"
    assert audit_count == 0


def test_http_user_cannot_execute_another_users_action(
    api_environment,
    monkeypatch,
):
    """User B must not execute User A's approved action."""

    client, private_key = api_environment

    action_id = insert_action(
        USER_A,
        status="approved",
        execution_status="not_started",
    )

    def executor_must_not_run(*args, **kwargs):
        pytest.fail(
            "Executor was called for another user's action."
        )

    monkeypatch.setattr(
        main,
        "execute_file_action",
        executor_must_not_run,
    )

    response = client.post(
        f"/actions/{action_id}/execute",
        headers=auth_headers(private_key, USER_B),
    )

    assert response.status_code == 404

    with main.get_db_connection() as connection:
        action = connection.execute(
            """
            SELECT status, execution_status
            FROM actions
            WHERE id = ?
            """,
            (action_id,),
        ).fetchone()

        execution_count = connection.execute(
            """
            SELECT COUNT(*)
            FROM execution_log
            WHERE action_id = ?
            """,
            (action_id,),
        ).fetchone()[0]

    assert action["status"] == "approved"
    assert action["execution_status"] == "not_started"
    assert execution_count == 0


def test_http_audit_history_is_isolated_between_users(
    api_environment,
):
    """User B must not see User A's decision history."""

    client, private_key = api_environment

    action_id = insert_action(USER_A)

    with main.get_db_connection() as connection:
        connection.execute(
            """
            INSERT INTO audit_log (
                action_id,
                decision,
                decided_at
            )
            VALUES (?, 'approved', ?)
            """,
            (
                action_id,
                datetime.now(timezone.utc).isoformat(),
            ),
        )

    response_a = client.get(
        "/audit-log",
        headers=auth_headers(private_key, USER_A),
    )

    response_b = client.get(
        "/audit-log",
        headers=auth_headers(private_key, USER_B),
    )

    assert response_a.status_code == 200
    assert response_b.status_code == 200

    assert any(
        item["action_id"] == action_id
        for item in response_a.json()
    )

    assert not any(
        item["action_id"] == action_id
        for item in response_b.json()
    )


def test_http_execution_history_is_isolated_between_users(
    api_environment,
):
    """User B must not see User A's execution history."""

    client, private_key = api_environment

    action_id = insert_action(
        USER_A,
        status="approved",
        execution_status="completed",
    )

    with main.get_db_connection() as connection:
        connection.execute(
            """
            INSERT INTO execution_log (
                action_id,
                tool,
                target,
                status,
                message,
                executed_at
            )
            VALUES (?, ?, ?, 'completed', ?, ?)
            """,
            (
                action_id,
                "copy_file",
                "project/plan.txt → review/result.txt",
                "Execution successful.",
                datetime.now(timezone.utc).isoformat(),
            ),
        )

    response_a = client.get(
        "/execution-log",
        headers=auth_headers(private_key, USER_A),
    )

    response_b = client.get(
        "/execution-log",
        headers=auth_headers(private_key, USER_B),
    )

    assert response_a.status_code == 200
    assert response_b.status_code == 200

    assert any(
        item["action_id"] == action_id
        for item in response_a.json()
    )

    assert not any(
        item["action_id"] == action_id
        for item in response_b.json()
    )
