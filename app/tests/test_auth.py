from app.tests.conftest import ADMIN_EMAIL, ADMIN_PASSWORD, auth_headers, login


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_login_and_me(client):
    response = login(client)
    body = response.json()

    assert body["token_type"] == "bearer"
    assert body["access_token"]
    assert body["user"]["email"] == ADMIN_EMAIL
    assert body["user"]["role"] == "admin"
    assert "password" not in body["user"]
    assert "password_hash" not in body["user"]

    me = client.get("/api/v1/auth/me", headers=auth_headers(client))
    assert me.status_code == 200
    assert me.json()["email"] == ADMIN_EMAIL


def test_login_with_wrong_password(client):
    response = client.post(
        "/api/v1/auth/login",
        json={"email": ADMIN_EMAIL, "password": "incorrecta"},
    )
    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"


def test_protected_route_without_token(client):
    response = client.get("/api/v1/auth/me")
    assert response.status_code == 401


def test_protected_route_with_invalid_token(client):
    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": "Bearer token-invalido"},
    )
    assert response.status_code == 401


def test_openapi_available(client):
    schema = client.get("/docs/openapi.json")
    assert schema.status_code == 200
    data = schema.json()
    assert data["info"]["title"] == "Reservas Hotel API"
    assert "BearerAuth" in data["components"]["securitySchemes"]
