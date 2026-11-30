from app.tests.conftest import (
    auth_headers,
    create_user,
    login,
    reservation_payload,
)


def _user_headers(client, email: str) -> dict[str, str]:
    return auth_headers(client, email, "Usuario1234!")


def test_reservation_crud_and_ownership(client):
    owner = create_user(
        client,
        name="Dueño Reserva",
        email="duenio@test.local",
    )
    other = create_user(
        client,
        name="Otro Usuario",
        email="otro-reserva@test.local",
    )
    admin_headers = auth_headers(client)
    owner_headers = _user_headers(client, "duenio@test.local")
    other_headers = _user_headers(client, "otro-reserva@test.local")

    created = client.post(
        "/api/v1/reservations",
        json=reservation_payload(),
        headers=owner_headers,
    )
    assert created.status_code == 201, created.text
    reservation = created.json()
    assert reservation["created_by_id"] == owner["id"]
    assert reservation["hotel"] == "Hotel Caribe"

    owner_list = client.get("/api/v1/reservations", headers=owner_headers)
    assert owner_list.status_code == 200
    assert len(owner_list.json()) == 1

    admin_list = client.get("/api/v1/reservations", headers=admin_headers)
    assert admin_list.status_code == 200
    assert len(admin_list.json()) == 1

    fetched = client.get(
        f"/api/v1/reservations/{reservation['id']}",
        headers=owner_headers,
    )
    assert fetched.status_code == 200

    forbidden = client.get(
        f"/api/v1/reservations/{reservation['id']}",
        headers=other_headers,
    )
    assert forbidden.status_code == 403
    assert other["id"] != owner["id"]

    forbidden_update = client.put(
        f"/api/v1/reservations/{reservation['id']}",
        json=reservation_payload(valor=999),
        headers=other_headers,
    )
    assert forbidden_update.status_code == 403

    updated_payload = reservation_payload(
        valor=1500000,
        descripcion="Reserva actualizada",
    )
    updated = client.put(
        f"/api/v1/reservations/{reservation['id']}",
        json=updated_payload,
        headers=owner_headers,
    )
    assert updated.status_code == 200, updated.text
    assert float(updated.json()["valor"]) == 1500000.0
    assert updated.json()["descripcion"] == "Reserva actualizada"

    removed = client.delete(
        f"/api/v1/reservations/{reservation['id']}",
        headers=owner_headers,
    )
    assert removed.status_code == 204

    missing = client.get(
        f"/api/v1/reservations/{reservation['id']}",
        headers=owner_headers,
    )
    assert missing.status_code == 404


def test_overlapping_reservation_is_rejected(client):
    create_user(client, name="Huésped", email="huesped@test.local")
    headers = _user_headers(client, "huesped@test.local")

    first = client.post(
        "/api/v1/reservations",
        json=reservation_payload(),
        headers=headers,
    )
    assert first.status_code == 201, first.text

    overlap = client.post(
        "/api/v1/reservations",
        json=reservation_payload(
            huesped="Otro Huésped",
            fecha_inicio="2027-01-12",
            fecha_fin="2027-01-20",
        ),
        headers=headers,
    )
    assert overlap.status_code == 409

    # La misma habitación en otro hotel sí se permite.
    other_hotel = client.post(
        "/api/v1/reservations",
        json=reservation_payload(hotel="Hotel Azul"),
        headers=headers,
    )
    assert other_hotel.status_code == 201


def test_invalid_reservation_dates_are_rejected(client):
    create_user(client, name="Huésped", email="fechas@test.local")
    headers = _user_headers(client, "fechas@test.local")

    response = client.post(
        "/api/v1/reservations",
        json=reservation_payload(
            fecha_inicio="2027-02-10",
            fecha_fin="2027-02-01",
        ),
        headers=headers,
    )
    assert response.status_code == 400
    assert response.json()["field"] == "fecha_fin"


def test_reservations_require_authentication(client):
    response = client.get("/api/v1/reservations")
    assert response.status_code == 401

    response = client.post("/api/v1/reservations", json=reservation_payload())
    assert response.status_code == 401


def test_admin_can_manage_any_reservation(client):
    create_user(client, name="Dueño", email="duenio2@test.local")
    owner_headers = _user_headers(client, "duenio2@test.local")
    admin_headers = auth_headers(client)

    created = client.post(
        "/api/v1/reservations",
        json=reservation_payload(habitacion="B-101"),
        headers=owner_headers,
    )
    assert created.status_code == 201, created.text
    reservation = created.json()

    admin_get = client.get(
        f"/api/v1/reservations/{reservation['id']}",
        headers=admin_headers,
    )
    assert admin_get.status_code == 200

    admin_delete = client.delete(
        f"/api/v1/reservations/{reservation['id']}",
        headers=admin_headers,
    )
    assert admin_delete.status_code == 204
    assert login(client).status_code == 200
