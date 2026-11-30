# Guía de sustentación — Reservas Hotel API

Esta guía le ayuda a grabar el video, preparar el PDF de una página y presentar el examen final sin contratiempos.

---

## 1. Antes de grabar: lista de verificación

Marque cada punto antes de iniciar la grabación.

### Backend funcionando

- [ ] El backend responde en `/health` con `{"status":"ok"}`.
- [ ] Swagger abre en `/docs/swagger`.
- [ ] El login del administrador devuelve un `access_token`.
- [ ] El login de un usuario común devuelve un `access_token`.
- [ ] El usuario común recibe **403** al intentar listar usuarios.
- [ ] El CRUD de usuarios funciona con el token de administrador.
- [ ] El CRUD de reservas funciona con el token de usuario común.
- [ ] Las contraseñas **no** aparecen en ninguna respuesta.
- [ ] Las pruebas automáticas pasan (`pytest`).

### Evidencias listas

- [ ] Repositorio de GitHub público o accesible para el docente.
- [ ] Backend desplegado y accesible por URL pública (Render, Railway, etc.).
- [ ] Colección Postman exportada en `postman/ReservasHotel.postman_collection.json`.
- [ ] Variables de Postman configuradas (`baseUrl`, `adminEmail`, `adminPassword`).
- [ ] Video grabado y subido a YouTube (público o no listado) o Google Drive institucional.
- [ ] Enlace del video probado en una ventana de incógnito.
- [ ] PDF de una página con todos los enlaces.

> Si algún enlace no abre en incógnito, esa evidencia recibe **0.0**. Verifique cada enlace antes de entregar.

---

## 2. Guion del video (10 minutos)

Guion sugerido. Ajústelo a su forma de hablar, pero mantenga el orden y los tiempos.

### Minuto 0:00–1:00 — Presentación

- Salude y diga su nombre completo y código.
- Mencione la asignatura, el semestre y el grupo.
- Indique el framework elegido: **Litestar (Python)**.
- Indique la entidad asignada: **ReservaHotel**.
- Mencione la arquitectura: **hexagonal**.
- Anuncie lo que mostrará: login con JWT, roles, CRUD, Swagger, pruebas y despliegue.

### Minuto 1:00–3:00 — Arquitectura y código

Muestre la estructura de carpetas y explique el flujo:

```
HTTP → Controller → Caso de uso (Service) → Dominio → Puerto → Adaptador SQL → BD
```

Puntos a mencionar:

- `domain/`: reglas puras, sin framework ni base de datos.
- `application/`: casos de uso (`AuthService`, `UserService`, `ReservationService`).
- `adapters/output/persistence/`: adaptadores SQLAlchemy que implementan los puertos.
- `entrypoints/rest/v1/`: controladores, DTOs y dependencias.
- `common/`: configuración, seguridad JWT, hash Argon2 y manejo de errores.

Abra un archivo clave (por ejemplo `app/domain/models.py` o `app/application/services/reservation_service.py`) y explique **una** regla de negocio en el código.

### Minuto 3:00–4:00 — Ejecución local o desplegada

- Muestre que el backend está corriendo.
- Abra `/health` en el navegador.
- Muestre la URL base que usará en Postman.

### Minuto 4:00–5:30 — Login y JWT

- Abra Postman.
- Ejecute **01 - Login administrador**.
- Señale el `access_token` en la respuesta.
- Explique que el token se envía como `Authorization: Bearer <token>`.
- Ejecute **02 - Perfil administrador** y muestre el rol `admin`.
- Muestre que la respuesta **no** incluye contraseña ni `password_hash`.

### Minuto 5:30–7:00 — Usuarios y roles

- Ejecute **03 - Crear usuario de prueba** (rol `user`).
- Ejecute **04 - Listar usuarios** con el token de administrador.
- Ejecute **07 - Login usuario común**.
- Ejecute **08 - Listar usuarios como usuario común** y muestre el **403**.
- Explique la diferencia de permisos entre `admin` y `user`.

### Minuto 7:00–8:30 — CRUD de reservas

- Ejecute **09 - Crear reserva** con el token del usuario común.
- Ejecute **10 - Listar reservas del usuario**.
- Ejecute **11 - Consultar reserva**.
- Ejecute **12 - Actualizar reserva** (cambie el valor o la descripción).
- Ejecute **13 - Eliminar reserva**.
- Mencione las validaciones: fechas coherentes, valor no negativo y sin solapamiento de habitación en el mismo hotel.

### Minuto 8:30–9:15 — Swagger

- Abra `/docs/swagger`.
- Pulse **Authorize** y pegue el token.
- Muestre los grupos: Autenticación, Usuarios y Reservas de hotel.
- Ejecute un endpoint desde Swagger (por ejemplo `/api/v1/auth/me`).

### Minuto 9:15–10:00 — Pruebas, despliegue y cierre

- Ejecute `pytest` y muestre el resultado.
- Muestre la URL del backend desplegado.
- Mencione el repositorio de GitHub y la colección Postman.
- Cierre indicando que el PDF de una página contiene todos los enlaces.

> Consejo: grabe primero un ensayo completo y luego la versión final. Hable despacio y evite leer el guion textualmente.

---

## 3. PDF de una página

El PDF debe caber en **una sola página** y contener:

| Campo | Ejemplo |
|---|---|
| Universidad | Nombre de la universidad |
| Carrera | Ingeniería de Software |
| Semestre / Grupo | 2026-2 / Grupo X |
| Asignatura | Desarrollo Web |
| Código y nombre | 000000 / Nombre completo |
| Entidad asignada | ReservaHotel |
| Framework | Litestar (Python) |
| URL del video | `https://youtu.be/...` |
| Repositorio GitHub | `https://github.com/usuario/reservas-hotel-backend` |
| Backend desplegado | `https://reservas-hotel-api.onrender.com` |
| Swagger | `https://reservas-hotel-api.onrender.com/docs/swagger` |
| Usuario administrador de prueba | `admin@SU-DOMINIO.com` (el configurado en el despliegue) |
| Contraseña de prueba | La definida en `ADMIN_PASSWORD` del despliegue |
| Colección Postman | Enlace o ruta en el repositorio |

> Las credenciales de prueba del PDF deben ser las del backend **desplegado** (las que configuró en `ADMIN_EMAIL`/`ADMIN_PASSWORD`), nunca las locales de desarrollo.

Consejos de formato:

- Fuente legible (11–12 pt).
- Use una tabla o lista con etiqueta y enlace.
- Verifique que los enlaces sean clicables.
- Exporte a PDF y revise que todo quede en una página.

---

## 4. Preguntas frecuentes del jurado

Prepare respuestas breves para estas preguntas:

1. **¿Por qué arquitectura hexagonal?**
   Porque separa el dominio de los detalles de infraestructura. Las reglas de negocio no dependen de Litestar ni de SQLAlchemy; se puede cambiar la base de datos o el framework reemplazando adaptadores.

2. **¿Dónde se aplican las reglas de negocio?**
   En `domain/models.py` y en los servicios de `application/services/`. Los controladores solo traducen HTTP.

3. **¿Cómo protege las contraseñas?**
   Se hashean con Argon2 mediante `pwdlib`. Nunca se devuelven en las respuestas ni se guardan en texto plano.

4. **¿Cómo funciona el JWT?**
   El login valida las credenciales y genera un token firmado con el usuario y su rol. En cada petición protegida se valida el token y se recupera el usuario.

5. **¿Cómo controla los permisos?**
   Con políticas en `domain/policies.py`: el administrador gestiona todo; el usuario común solo su perfil y sus reservas.

6. **¿Qué pasa si dos reservas coinciden en hotel, habitación y fechas?**
   El repositorio detecta el solapamiento y el servicio responde con **409 Conflict**.

7. **¿Cómo probó la aplicación?**
   Con pruebas de integración en Pytest que cubren login, JWT, permisos, CRUD y validaciones, más la colección Postman contra el backend desplegado.

8. **¿Cómo desplegó el backend?**
   Con `render.yaml` (Render Blueprint) y PostgreSQL gestionado, o con el `Dockerfile` incluido.

---

## 5. Solución de problemas durante la grabación

| Síntoma | Causa probable | Solución |
|---|---|---|
| `401 Unauthorized` | Token ausente, vencido o mal copiado | Vuelva a hacer login y copie el token completo |
| `403 Forbidden` | El usuario no tiene el rol necesario | Use el token de administrador para esa operación |
| `409 Conflict` en usuarios | Correo ya registrado | Use otro correo o elimine el usuario de prueba |
| `409 Conflict` en reservas | Habitación ocupada en esas fechas | Cambie habitación, hotel o fechas |
| `400 Bad Request` | Fechas o datos inválidos | Revise `fecha_inicio <= fecha_fin` y `fecha <= fecha_inicio` |
| Swagger no autoriza | Token pegado con `Bearer` incluido | Pegue **solo** el `access_token` |
| El backend no arranca en producción | Falta `JWT_SECRET` | Configure el secreto en el panel del proveedor |

---

## 6. Entrega final

1. Suba el video y copie el enlace.
2. Verifique que el repositorio no contenga `.env` ni archivos `*.db`.
3. Abra cada enlace en una ventana de incógnito.
4. Exporte el PDF de una página.
5. Entregue el PDF por el medio indicado por el docente antes de la fecha límite.
