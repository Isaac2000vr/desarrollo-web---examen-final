from collections.abc import Iterator

import pytest
from litestar.testing import TestClient

from app.bootstrap import create_app
from app.common.config import Settings

ADMIN_EMAIL = "admin@test.local"
ADMIN_PASSWORD = "Admin1234!"
ADMIN_NAME = "Administrador de Prueba"


@pytest.fixture
def app(tmp_path):
    settings = Settings(
        _env_file=None,
        environment="test",
        debug=False,
        database_url=f"sqlite:///{(tmp_path / 'test.db').as_posix()}",
        jwt_secret="test-secret-suficientemente-largo-para-pruebas",
        jwt_algorithm="HS256",
        jwt_expire_minutes=30,
        admin_email=ADMIN_EMAIL,
        admin_password=ADMIN_PASSWORD,
        admin_name=ADMIN_NAME,
        cors_origins="*",
    )
    application = create_app(settings)
    yield application
    application.state.db.dispose()


@pytest.fixture
def client(app) -> Iterator[TestClient]:
    with TestClient(app) as test_client:
        yield test_client


def login(client: TestClient, email: str = ADMIN_EMAIL, password: str = ADMIN_PASSWORD) -> dict:
    response = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
    )
    assert response.status_code == 200, response.text
    return response


def auth_headers(
    client: TestClient,
    email: str = ADMIN_EMAIL,
    password: str = ADMIN_PASSWORD,
) -> dict[str, str]:
    response = login(client, email, password)
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def create_user(
    client: TestClient,
    *,
    name: str,
    email: str,
    password: str = "Usuario1234!",
    role: str = "user",
    headers: dict[str, str] | None = None,
) -> dict:
    response = client.post(
        "/api/v1/users",
        json={"name": name, "email": email, "password": password, "role": role},
        headers=headers or auth_headers(client),
    )
    assert response.status_code == 201, response.text
    return response.json()


def reservation_payload(**overrides) -> dict:
    payload = {
        "fecha": "2026-11-30",
        "hotel": "Hotel Caribe",
        "huesped": "María Pérez",
        "fecha_inicio": "2027-01-10",
        "fecha_fin": "2027-01-15",
        "valor": 1250000.50,
        "habitacion": "A-302",
        "num_acompanantes": 2,
        "pais": "Colombia",
        "departamento": "Bolívar",
        "ciudad": "Cartagena",
        "hora_checkin": "15:00:00",
        "hora_checkout": "11:00:00",
        "empleado_atiende": "Carlos Gómez",
        "empleado_despide": "Laura Díaz",
        "descripcion": "Reserva con vista al mar",
    }
    payload.update(overrides)
    return payload
