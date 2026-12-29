# TurnoFlow

**Sistema Multiplataforma de Gestión de Turnos y Citas** para un centro de servicios en Bogotá.

TurnoFlow centraliza la solicitud de turnos, la prioridad de atención (`normal`, `preferencial`, `urgente`), el llamado en módulos y el tablero público en sala desde una única API REST compartida por clientes Web, Escritorio y Móvil.

---

## Arquitectura del Sistema

### 1. Arquitectura Macro (Cliente–Servidor en 3 capas)

1. **Capa de Clientes (Presentación multiplataforma):**
   - `web/`: **Portal Cliente** (`HTML5`, `CSS3` y `JavaScript` puro — registro, inicio de sesión, reserva y cancelación de turnos).
   - `desktop/`: **Panel de Recepción/Admin** (`Python` + `Tkinter`, compilable a `.exe` con `PyInstaller`, sin Electron).
   - `mobile/`: **App Operario** (`Kotlin` + `Jetpack Compose`, compilable a `.apk` — agenda de turnos, gestión de estados y observaciones).
2. **Capa de Lógica y API REST (`backend/`):**
   - Servicio central en **FastAPI** con arquitectura interna en 4 capas, autenticación JWT (`PyJWT`) y hashing estándar `PBKDF2-HMAC-SHA256`, desplegado en **Render** (`https://turnoflow-api-ie33.onrender.com`).
3. **Capa de Datos (`database/`):**
   - Base de datos relacional única **PostgreSQL 15+** en **Neon**, con fallback automático a SQLite (`turnoflow_local.db`) para pruebas locales y CI cuando `DATABASE_URL` no está definida.

### 2. Arquitectura Interna del Backend (4 capas limpias)

```text
backend/app/
├── presentation/      # Routers FastAPI, dependencias HTTP Bearer y códigos de estado
├── application/       # Servicios de negocio, máquina de estados y excepciones de dominio
├── domain/            # Entidades ORM SQLAlchemy 2.0, Enums y esquemas Pydantic v2
├── infrastructure/    # Motor SQLAlchemy, sesiones, repositorios de datos
└── core/              # Configuración (.env), normalización de BD, PBKDF2 y JWT
```

---

## Estructura del Monorrepositorio

```text
/
├── .gitignore
├── README.md
├── CONTRIBUTING.md
├── database/
│   ├── schema.sql
│   └── seed.sql
├── backend/
│   ├── .env.example
│   ├── requirements.txt
│   ├── render.yaml
│   ├── app/
│   │   ├── main.py
│   │   ├── core/
│   │   ├── domain/
│   │   ├── infrastructure/
│   │   ├── application/
│   │   └── presentation/
│   └── tests/
│       └── test_api.py
├── web/               # Portal Cliente (HTML5/CSS3/JS puro)
├── desktop/           # Panel Recepción/Admin (Python Tkinter + PyInstaller)
├── mobile/            # App Operario (Kotlin + Jetpack Compose)
└── docs/
    ├── api_contract.md
    ├── cap2_arquitectura_david.md
    ├── turnoflow_postman_collection.json
    └── diagramas/
        ├── 01_c4_contenedores_componentes.mmd
        ├── 02_despliegue.mmd
        └── 03_secuencia_turno_e2e.mmd
```

---

## Configuración de Base de Datos (PostgreSQL 15+ en Neon)

1. Cree un proyecto en **Neon** (o utilice PostgreSQL 15+ local).
2. Ejecute en el editor SQL en este orden:
   - `database/schema.sql` (tablas `usuarios`, `servicios`, `turnos`, índices y triggers `actualizado_en`).
   - `database/seed.sql` (cuentas iniciales, 4 servicios de Bogotá y 3 turnos de ejemplo).
3. Ambos scripts son idempotentes y pueden re-ejecutarse de forma segura.

### Credenciales iniciales (`seed.sql` y `seed_db.py`)

Contraseña común para todas las cuentas de prueba: `TurnoFlow123*`

| Correo | Contraseña | Rol |
| --- | --- | --- |
| `recepcion@turnoflow.co` | `TurnoFlow123*` | `admin` |
| `operario1@turnoflow.co` | `TurnoFlow123*` | `operario` |
| `operario2@turnoflow.co` | `TurnoFlow123*` | `operario` |
| `maria.gomez@turnoflow.co` | `TurnoFlow123*` | `cliente` |
| `carlos.rojas@turnoflow.co` | `TurnoFlow123*` | `cliente` |

---

## Ejecución Local del Backend

```bash
cd backend
python -m venv .venv
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

- **Documentación interactiva Swagger UI:** `http://127.0.0.1:8000/docs`
- **Healthcheck:** `http://127.0.0.1:8000/health`
- Si `DATABASE_URL` está vacía en `.env`, FastAPI inicializará automáticamente `backend/turnoflow_local.db` (SQLite).
- Para poblar datos iniciales en local, ejecute `python -m app.infrastructure.seed_db` desde `backend/`.
- Si `DATABASE_URL` usa el esquema `postgres://` o `postgresql://`, el backend lo normaliza automáticamente a `postgresql+psycopg://`.

---

## Pruebas Automatizadas

Desde la carpeta `backend/`:

```bash
pytest -v
```

La suite valida endpoints de salud, normalización de `DATABASE_URL`, hashing PBKDF2-SHA256 (incluyendo los hashes de `database/seed.sql`), registro/login JWT, control de acceso por rol (RBAC), prioridad de cola y máquina de estados de turnos usando SQLite aislado por prueba.

---

## Arranque de Clientes y Documentación

- **Web (Portal Cliente):** ver `web/README.md` (`python -m http.server 5500` dentro de `web/`).
- **Escritorio (Panel Recepción/Admin — Tkinter/PyInstaller):** ver `desktop/README.md`.
- **Móvil (App Operario — Kotlin + Jetpack Compose `.apk`):** ver `mobile/README.md`.
- **Contrato API, diagramas y Postman:** consultar `docs/api_contract.md`, `docs/diagramas/`, `docs/cap2_arquitectura_david.md` e importar `docs/turnoflow_postman_collection.json`.

---

## Despliegue en Render

El archivo `backend/render.yaml` define el servicio web Python desplegado en **`https://turnoflow-api-ie33.onrender.com`** con `rootDir: backend` y `healthCheckPath: /health`. Configure en Render la variable secreta `DATABASE_URL` con la cadena de conexión de la instancia única **PostgreSQL** en **Neon**.
