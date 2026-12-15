# Contrato de API REST — TurnoFlow (v1.0 — Incremento 1)

- **Base URL local:** `http://127.0.0.1:8000`
- **Formato:** `application/json` (UTF-8)
- **Autenticación:** `Authorization: Bearer <access_token>` (JWT HS256)

---

## 1. Matriz de Roles y Permisos

| Endpoint | Público | `cliente` | `operario` | `admin` |
| --- | :---: | :---: | :---: | :---: |
| `GET /health`, `GET /api/v1/health` | Si | Si | Si | Si |
| `POST /api/v1/auth/register` | Si | Si | Si | Si |
| `POST /api/v1/auth/login` | Si | Si | Si | Si |
| `GET /api/v1/auth/me` | No | Si | Si | Si |
| `GET /api/v1/usuarios` | No | No | Si | Si |
| `GET /api/v1/usuarios/operarios` | No | Si | Si | Si |
| `POST /api/v1/usuarios` | No | No | No | Si |
| `GET /api/v1/usuarios/{id}` | No | Solo propio | Si | Si |
| `PATCH /api/v1/usuarios/{id}` | No | No | No | Si |
| `GET /api/v1/servicios`, `GET /api/v1/servicios/{id}` | Si | Si | Si | Si |
| `POST /api/v1/servicios`, `PATCH`, `DELETE` | No | No | No | Si |
| `GET /api/v1/turnos/cola` | Si | Si | Si | Si |
| `POST /api/v1/turnos` | No | Propio | Propio o tercero | Propio o tercero |
| `GET /api/v1/turnos` | No | Solo propios | Todos | Todos |
| `GET /api/v1/turnos/{id}` | No | Solo propio | Todos | Todos |
| `POST /api/v1/turnos/llamar-siguiente` | No | No | Si | Si |
| `PATCH /api/v1/turnos/{id}/estado` | No | Solo `cancelado` en propio `pendiente` | Transiciones válidas | Transiciones válidas |

---

## 2. Máquina de Estados de Turnos

| Estado actual | Transiciones válidas |
| --- | --- |
| `pendiente` | `en_atencion`, `cancelado`, `no_presentado` |
| `en_atencion` | `atendido`, `cancelado`, `no_presentado` |
| `atendido` (terminal) | Ninguna |
| `cancelado` (terminal) | Ninguna |
| `no_presentado` (terminal) | Ninguna |

**Orden de prioridad en cola:** `urgente` > `preferencial` > `normal`, y dentro del mismo nivel por `fecha_programada ASC`, `id ASC`.

---

## 3. Códigos de Error Estándar

- `400 Bad Request`: regla de negocio incumplida (transición inválida, servicio inactivo).
- `401 Unauthorized`: credenciales incorrectas, token ausente, expirado o inválido.
- `403 Forbidden`: rol insuficiente o intento de acceso a recurso de otro usuario.
- `404 Not Found`: recurso inexistente o cola sin turnos pendientes.
- `409 Conflict`: correo, documento o código duplicado, turno activo duplicado para el mismo usuario y servicio, o conflicto de horario para el mismo operario y fecha/hora (`operario_id` + `fecha_programada`).
- `422 Unprocessable Entity`: error de validación de esquema Pydantic.

Formato de respuesta de error:

```json
{
  "detail": "Descripción clara del error."
}
```

---

## 4. Endpoints Detallados

### 4.1 Salud del Servicio

#### `GET /health` y `GET /api/v1/health`

**Respuesta `200 OK`:**

```json
{
  "status": "ok",
  "service": "TurnoFlow API",
  "version": "0.1.0",
  "environment": "development",
  "database": "ok"
}
```

---

### 4.2 Autenticación (`/api/v1/auth`)

#### `POST /api/v1/auth/register`

Registra un usuario con rol `cliente` y devuelve su JWT inicial.

**Request (`201 Created`):**

```json
{
  "nombre_completo": "Camila Andrea Torres",
  "documento_identidad": "1099887766",
  "correo": "camila.torres@turnoflow.co",
  "telefono": "+57 3154445566",
  "password": "Password123!"
}
```

**Response `201 Created`:**

```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer",
  "expires_in": 3600,
  "usuario": {
    "id": 5,
    "nombre_completo": "Camila Andrea Torres",
    "documento_identidad": "1099887766",
    "correo": "camila.torres@turnoflow.co",
    "telefono": "+57 3154445566",
    "rol": "cliente",
    "activo": true,
    "creado_en": "2026-12-15T15:30:00Z",
    "actualizado_en": "2026-12-15T15:30:00Z"
  }
}
```

#### `POST /api/v1/auth/login`

**Request (`200 OK`):**

```json
{
  "correo": "maria.gomez@turnoflow.co",
  "password": "TurnoFlow123*"
}
```

**Response `200 OK`:** mismo esquema `TokenResponse` que `/register`.

#### `GET /api/v1/auth/me`

Requiere Bearer token. Retorna `UsuarioResponse` (`200 OK`).

---

### 4.3 Usuarios (`/api/v1/usuarios`)

- `GET /api/v1/usuarios?rol=cliente&activo=true` (`operario` / `admin`): lista de `UsuarioResponse`.
- `GET /api/v1/usuarios/operarios` (autenticado): lista de operarios activos disponibles (`rol=operario`, `activo=true`).
- `POST /api/v1/usuarios` (`admin`, `201 Created`): crea cuenta con campo adicional `"rol": "operario" | "admin" | "cliente"` y `"activo": true`.
- `GET /api/v1/usuarios/{usuario_id}` (propio usuario, `operario` o `admin`): retorna `UsuarioResponse`.
- `PATCH /api/v1/usuarios/{usuario_id}` (`admin`): actualiza `nombre_completo`, `documento_identidad`, `telefono`, `rol` o `activo`.

---

### 4.4 Servicios (`/api/v1/servicios`)

- `GET /api/v1/servicios?solo_activos=true` (público): lista catálogo de servicios.
- `GET /api/v1/servicios/{servicio_id}` (público): detalle de servicio.
- `POST /api/v1/servicios` (`admin`, `201 Created`):

```json
{
  "codigo": "ATN",
  "nombre": "Atención General",
  "descripcion": "Orientación ciudadana y radicación básica.",
  "duracion_estimada_min": 15,
  "modulo_atencion": "Módulo 1",
  "activo": true
}
```

- `PATCH /api/v1/servicios/{servicio_id}` (`admin`): actualiza campos editables del servicio.
- `DELETE /api/v1/servicios/{servicio_id}` (`admin`): desactivación lógica (`activo = false`).

---

### 4.5 Turnos y Cola (`/api/v1/turnos`)

#### `GET /api/v1/turnos/cola?servicio_id=1` (Público, sin PII)

**Response `200 OK`:**

```json
[
  {
    "id": 1,
    "codigo_turno": "ATN-001",
    "servicio_codigo": "ATN",
    "servicio_nombre": "Atención General",
    "modulo_atencion": "Módulo 1",
    "estado": "en_atencion",
    "prioridad": "urgente",
    "llamado_en": "2026-12-15T15:40:00Z",
    "fecha_programada": "2026-12-15T15:35:00Z"
  }
]
```

#### `POST /api/v1/turnos` (Autenticado, `201 Created`)

```json
{
  "servicio_id": 1,
  "operario_id": 2,
  "prioridad": "normal",
  "fecha_programada": "2026-12-20T15:00:00Z",
  "observaciones": "Consulta de trámite."
}
```

**Response `201 Created`:**

```json
{
  "id": 4,
  "codigo_turno": "ATN-002",
  "usuario_id": 4,
  "servicio_id": 1,
  "operario_id": 2,
  "estado": "pendiente",
  "prioridad": "normal",
  "fecha_programada": "2026-12-20T15:00:00Z",
  "llamado_en": null,
  "finalizado_en": null,
  "observaciones": "Consulta de trámite.",
  "creado_en": "2026-12-15T15:42:00Z",
  "actualizado_en": "2026-12-15T15:42:00Z",
  "servicio_codigo": "ATN",
  "servicio_nombre": "Atención General",
  "modulo_atencion": "Módulo 1",
  "cliente_nombre": "Maria Fernanda Gomez",
  "operario_nombre": "Andres Castaneda"
}
```

#### `GET /api/v1/turnos?servicio_id=1&estado=pendiente` (Autenticado)

Retorna lista de `TurnoResponse` (el `cliente` solo visualiza sus propios turnos).

#### `GET /api/v1/turnos/{turno_id}` (Autenticado)

Retorna `TurnoResponse` del turno consultado (validando propiedad para `cliente`).

#### `POST /api/v1/turnos/llamar-siguiente` (`operario` / `admin`)

Body opcional:

```json
{
  "servicio_id": 1,
  "observaciones": "Llamado en Módulo 1."
}
```

Retorna `TurnoResponse` en estado `en_atencion`, o `404` si no hay turnos pendientes.

#### `PATCH /api/v1/turnos/{turno_id}/estado` (Autenticado)

```json
{
  "estado": "atendido",
  "observaciones": "Atención finalizada satisfactoriamente."
}
```
