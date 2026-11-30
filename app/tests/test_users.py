from app.tests.conftest import auth_headers, create_user


def test_admin_user_crud(client):
    admin_headers = auth_headers(client)

    created = create_user(
        client,
        name="Usuario Uno",
        email="usuario1@test.local",
        headers=admin_headers,
    )
    assert created["email"] == "usuario1@test.local"
    assert created["role"] == "user"
    assert "password" not in created
    assert "password_hash" not in created

    duplicate = client.post(
        "/api/v1/users",
        json={
            "name": "Duplicado",
            "email": "usuario1@test.local",
            "password": "Usuario1234!",
            "role": "user",
        },
        headers=admin_headers,
    )
    assert duplicate.status_code == 409

    listed = client.get("/api/v1/users", headers=admin_headers)
    assert listed.status_code == 200
    assert any(user["email"] == "usuario1@test.local" for user in listed.json())

    fetched = client.get(f"/api/v1/users/{created['id']}", headers=admin_headers)
    assert fetched.status_code == 200
    assert fetched.json()["name"] == "Usuario Uno"

    updated = client.put(
        f"/api/v1/users/{created['id']}",
        json={"name": "Usuario Uno Actualizado"},
        headers=admin_headers,
    )
    assert updated.status_code == 200
    assert updated.json()["name"] == "Usuario Uno Actualizado"

    removed = client.delete(f"/api/v1/users/{created['id']}", headers=admin_headers)
    assert removed.status_code == 204

    missing = client.get(f"/api/v1/users/{created['id']}", headers=admin_headers)
    assert missing.status_code == 404


def test_common_user_has_limited_permissions(client):
    user = create_user(
        client,
        name="Usuario Común",
        email="comun@test.local",
    )
    other = create_user(
        client,
        name="Otro Usuario",
        email="otro@test.local",
    )
    user_headers = auth_headers(client, "comun@test.local", "Usuario1234!")

    forbidden_list = client.get("/api/v1/users", headers=user_headers)
    assert forbidden_list.status_code == 403

    forbidden_create = client.post(
        "/api/v1/users",
        json={
            "name": "No permitido",
            "email": "nopermitido@test.local",
            "password": "Usuario1234!",
            "role": "admin",
        },
        headers=user_headers,
    )
    assert forbidden_create.status_code == 403

    own_profile = client.get(f"/api/v1/users/{user['id']}", headers=user_headers)
    assert own_profile.status_code == 200

    other_profile = client.get(f"/api/v1/users/{other['id']}", headers=user_headers)
    assert other_profile.status_code == 403

    role_change = client.put(
        f"/api/v1/users/{user['id']}",
        json={"role": "admin"},
        headers=user_headers,
    )
    assert role_change.status_code == 403

    cannot_delete = client.delete(f"/api/v1/users/{other['id']}", headers=user_headers)
    assert cannot_delete.status_code == 403


def test_admin_cannot_delete_self_or_last_admin(client):
    admin_headers = auth_headers(client)
    me = client.get("/api/v1/auth/me", headers=admin_headers).json()

    response = client.delete(f"/api/v1/users/{me['id']}", headers=admin_headers)
    assert response.status_code == 409
