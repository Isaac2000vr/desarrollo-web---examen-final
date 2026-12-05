# Reservas Hotel API

Backend web para la gestión de **usuarios** y **reservas de hotel**, desarrollado con **Litestar (Python)** y **arquitectura hexagonal**. Incluye autenticación con **JWT**, autorización por roles, persistencia SQL, documentación **Swagger/OpenAPI** y despliegue preparado para **Render** o **Docker**.

## Stack

- Python 3.12+
- Litestar 2.x
- SQLAlchemy 2.x
- SQLite como respaldo local / PostgreSQL en producción y en Docker
- JWT con PyJWT
- Hash de contraseñas con Argon2 (`pwdlib`)
- Pydantic v2 para validación y OpenAPI
- Pytest para pruebas automáticas

## Arquitectura hexagonal

```
app/
├── domain/                         # Núcleo: no depende de framework ni BD
│   ├── models.py                   # User, Reservation y reglas
│   ├── value_objects.py            # Email, Password, DateRange, Money, GuestCount
│   ├── constants.py                # Role
│   ├── exceptions.py               # Excepciones del dominio
│   ├── policies.py                 # Permisos por rol/propiedad
│   └── ports/                      # Puertos de salida (contratos)
│       ├── user_repository.py
│       └── reservation_repository.py
│
├── application/                    # Casos de uso
│   ├── dtos/
│   │   ├── commands.py             # CreateUserCommand, CreateReservationCommand...
│   │   ├── queries.py              # GetUserQuery, ListReservationsQuery...
│   │   ├── requests.py             # DTO de request con validación Pydantic
│   │   └── responses.py            # UserDto, ReservationDto, AuthDto
│   ├── mappers.py                  # Dominio -> DTO
│   ├── ports/
│   │   ├── use_cases.py            # Puertos de entrada
│   │   └── security.py             # PasswordHasherPort, TokenProviderPort
│   └── services/                   # AuthService, UserService, ReservationService
│
├── adapters/                       # Implementaciones concretas
│   └── output/persistence/
│       ├── database.py             # Motor y sesiones SQLAlchemy
│       ├── orm_models.py           # Modelos ORM
│       ├── mappers.py              # ORM <-> Dominio
│       ├── user_repository.py      # Adaptador que implementa el puerto
│       ├── reservation_repository.py
│       └── seed.py                 # Administrador inicial
│
├── entrypoints/rest/v1/            # Puntos de entrada
│   ├── dto/request.py              # DTO de entrada
│   ├── dto/response.py             # DTO de salida
│   ├── mappers.py                  # Request -> Command / DTO -> Response
│   ├── dependencies.py             # Inyección de dependencias, JWT y sesión
│   ├── controllers.py              # Auth, Users, Reservations
│   └── router.py
│
├── common/                         # Configuración, seguridad, errores
├── tests/                          # Pruebas de integración
├── bootstrap.py                    # create_app()
└── main.py                         # app para Uvicorn
```

Flujo de una petición:

```
HTTP -> Controller -> Caso de uso (Service) -> Dominio -> Puerto de salida -> Adaptador SQL -> BD
```

## Reglas de negocio

- Un usuario tiene nombre, correo único, contraseña hasheada, rol (`admin`/`user`) y estado activo.
- El correo se normaliza a minúsculas y no se puede repetir.
- La contraseña debe tener al menos 8 caracteres y **nunca** se devuelve en las respuestas.
- Solo un administrador puede crear, listar y eliminar usuarios, cambiar roles o activar/desactivar cuentas.
- Un usuario común solo puede consultar y actualizar su propio perfil (sin cambiar rol ni estado).
- No se puede eliminar el propio usuario ni al último administrador.
- Cualquier usuario autenticado puede crear reservas; la reserva queda asociada a su usuario.
- Un usuario común solo consulta/edita/elimina sus reservas; un administrador gestiona todas.
- `fecha_fin` no puede ser anterior a `fecha_inicio`.
- `fecha` (registro) no puede ser posterior a `fecha_inicio`.
- `valor` y `num_acompanantes` no pueden ser negativos.
- No se permite otra reserva para el **mismo hotel y habitación** con fechas superpuestas.

## Roles y permisos

| Operación | Usuario común | Administrador |
|---|---|---|
| Login y `/auth/me` | Sí | Sí |
| Crear/listar/eliminar usuarios | No (403) | Sí |
| Consultar/actualizar usuario | Solo el propio | Cualquiera |
| Cambiar rol o estado | No (403) | Sí |
| CRUD de reservas | Solo las propias | Todas |

## Endpoints

| Método | Ruta | Auth | Descripción |
|---|---|---|---|
| GET | `/health` | No | Estado del servicio |
| POST | `/api/v1/auth/login` | No | Login; devuelve JWT |
| GET | `/api/v1/auth/me` | JWT | Perfil del usuario autenticado |
| POST | `/api/v1/users` | JWT admin | Crear usuario |
| GET | `/api/v1/users` | JWT admin | Listar usuarios |
| GET | `/api/v1/users/{id}` | JWT | Consultar usuario (propio o admin) |
| PUT | `/api/v1/users/{id}` | JWT | Actualizar usuario (propio o admin) |
| DELETE | `/api/v1/users/{id}` | JWT admin | Eliminar usuario |
| POST | `/api/v1/reservations` | JWT | Crear reserva |
| GET | `/api/v1/reservations` | JWT | Listar reservas (propias o todas si admin) |
| GET | `/api/v1/reservations/{id}` | JWT | Consultar reserva (propia o admin) |
| PUT | `/api/v1/reservations/{id}` | JWT | Actualizar reserva (propia o admin) |
| DELETE | `/api/v1/reservations/{id}` | JWT | Eliminar reserva (propia o admin) |

El JWT se envía así:

```http
Authorization: Bearer <access_token>
```

## Ejecución local

```powershell
cd C:\Users\vasqu\reservas-hotel-backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edite `.env` y configure al menos:

```env
JWT_SECRET=un-secreto-largo-y-aleatorio
ADMIN_EMAIL=admin@ejemplo.com
ADMIN_PASSWORD=UnaClaveSegura123!
ADMIN_NAME=Administrador
```

> El archivo `.env` está en `.gitignore`. No lo suba al repositorio ni publique las credenciales en el video o la documentación.

Ejecute (desde la raíz del proyecto):

```powershell
python -m uvicorn app.main:app --reload
```

También puede usar:

```powershell
python -m app.main
```

> No ejecute `python app/main.py` directamente: Python no encuentra el paquete `app` porque toma `app/` como raíz. Use siempre `-m` desde la raíz del proyecto o el botón **F5** de VS Code.

- API: `http://127.0.0.1:8000`
- Swagger UI: `http://127.0.0.1:8000/docs/swagger`
- OpenAPI JSON: `http://127.0.0.1:8000/docs/openapi.json`

Si `ADMIN_EMAIL` o `ADMIN_PASSWORD` están vacíos, el backend arranca pero **no crea administrador**. Para crearlo, configure ambas variables y reinicie.

## Base de datos

El motor se elige con `DATABASE_URL`; no hay que cambiar código:

- **SQLite** (por defecto): `sqlite:///./reservas_hotel.db`. Útil para arrancar rápido sin servidor.
- **PostgreSQL local** (recomendado para probar lo mismo que producción):

  ```powershell
  docker compose up -d db
  ```

  y en `.env`:

  ```env
  DATABASE_URL=postgresql+psycopg://reservas:reservas@localhost:5432/reservas_hotel
  ```

- **PostgreSQL en producción**: Render lo configura solo con `render.yaml` (ver más abajo).

## Pruebas

```powershell
pip install -r requirements-dev.txt
pytest
```

Cubren login, JWT inválido/ausente, CRUD de usuarios, permisos por rol, CRUD de reservas, propiedad de recursos, validaciones y solapamiento de habitaciones.

## Postman

Importe `postman/ReservasHotel.postman_collection.json`. La colección ya apunta al backend desplegado. Configure:

- `baseUrl`: URL del backend desplegado (sin `/` final).
- `adminEmail` y `adminPassword`: credenciales del administrador de prueba.
- `userEmail` y `userPassword`: usuario común que crea la propia colección.
- `token`, `userToken`, `userId`, `reservationId`: se llenan automáticamente con los scripts de las peticiones.

La colección incluye login, CRUD de usuarios, un caso **403** con usuario común y CRUD de reservas.

## Backend desplegado

- URL: `https://reservas-hotel-api.onrender.com`
- Swagger UI: `https://reservas-hotel-api.onrender.com/docs/swagger`
- OpenAPI JSON: `https://reservas-hotel-api.onrender.com/docs/openapi.json`
- Salud: `https://reservas-hotel-api.onrender.com/health`
- Base de datos: PostgreSQL administrado por Render.

> La instancia gratuita de Render se suspende por inactividad; la primera petición puede tardar alrededor de 50 segundos.

## Despliegue en Render

1. Cree un repositorio en GitHub y suba el proyecto (sin `.env` ni `*.db`).
2. En Render, cree un **Blueprint** y conecte el repositorio; se usará `render.yaml`.
3. Configure en el panel de Render:
   - `ADMIN_EMAIL`
   - `ADMIN_PASSWORD`
   - `ADMIN_NAME`
   - `JWT_SECRET` (Render puede generarlo)
4. Render crea la base PostgreSQL y pasa `DATABASE_URL` automáticamente.
5. Cuando termine el despliegue, verifique:
   - `https://reservas-hotel-api.onrender.com/health`
   - `https://reservas-hotel-api.onrender.com/docs/swagger`
6. El administrador se crea en el primer arranque si las variables están definidas. Si ya existía, no se modifica su contraseña.

También puede ejecutar todo con Docker Compose, que levanta **PostgreSQL** y la API juntos:

```powershell
docker compose up --build
```

- API: `http://127.0.0.1:8000/docs/swagger`
- PostgreSQL: `localhost:5432` (base `reservas_hotel`, usuario `reservas`).
- Los datos quedan en el volumen `reservas_db`, así que sobreviven a reinicios.

Para construir y ejecutar solo la imagen de la API contra otra base:

```powershell
docker build -t reservas-hotel-api .
docker run -p 8000:8000 --env-file .env reservas-hotel-api
```

## Estructura de evidencias para el PDF

- Universidad, carrera, semestre, asignatura y grupo.
- Código y nombre completo.
- Enlace al video (YouTube o Google Drive institucional).
- Enlace al repositorio de GitHub.
- URL del backend desplegado.
- Usuario/correo y contraseña del administrador de prueba.
- Enlace a Swagger/OpenAPI.
- Enlace a la colección Postman exportada.

Revise cada enlace y pruebe el login antes de subir el PDF. Si un enlace no es accesible, esa evidencia recibe 0.0.
