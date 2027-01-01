
from datetime import datetime, timedelta, timezone

from jose import jwt

from app.config import SECRET_KEY, ALGORITHM


def test_access_protected_route_without_token(client):
    response = client.get("/users/me")

    assert response.status_code == 401


def test_access_protected_route_with_invalid_token(client):
    response = client.get(
        "/users/me",
        headers={"Authorization": "Bearer invalid.token.value"}
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "invalid token"


def test_access_protected_route_with_expired_token(client):
    expired_token = jwt.encode(
        {
            "sub": "1",
            "exp": datetime.now(timezone.utc) - timedelta(minutes=5)
        },
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    response = client.get(
        "/users/me",
        headers={"Authorization": f"Bearer {expired_token}"}
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "invalid token"


def test_access_protected_route_without_subject(client):
    token = jwt.encode(
        {"role": "Admin"},
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    response = client.get(
        "/users/me",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "invalid token"


def test_access_protected_route_with_invalid_subject(client):
    token = jwt.encode(
        {"sub": "not-an-integer"},
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    response = client.get(
        "/users/me",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "invalid token"
