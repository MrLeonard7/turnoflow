# Guía de Contribución — TurnoFlow

Lineamientos de trabajo colaborativo para el equipo de 4 integrantes de **TurnoFlow**.

---

## 1. Flujo de Ramas Git

- `main`: rama protegida y estable. Solo recibe cambios mediante Pull Request aprobado.
- `develop` (opcional si el equipo la usa como integración previa a `main`).
- Ramas de trabajo por integrante o módulo:
  - `feat/<modulo-o-funcionalidad>` (ej. `feat/backend-turnos`, `feat/web-cola`)
  - `fix/<descripcion-corta>` (ej. `fix/validacion-prioridad`)
  - `docs/<descripcion-corta>` (ej. `docs/contrato-api`)

> Nunca realice `push` directo a `main` ni incluya archivos `.env`, credenciales reales o bases de datos `.db` locales.

---

## 2. Convención de Commits (Conventional Commits)

Utilice mensajes cortos, descriptivos y en español neutro o inglés técnico consistente:

- `feat(turnos): agregar filtro por servicio en tablero público`
- `fix(auth): normalizar correo a minúsculas al iniciar sesión`
- `docs(api): actualizar ejemplos de respuesta en contrato v1`
- `test(servicios): cubrir desactivación lógica por administrador`
- `chore(deps): fijar versión mínima de PyJWT`

---

## 3. Reglas de Arquitectura por Capas (Backend)

Todo código nuevo en `backend/app/` debe respetar estrictamente las 4 capas:

1. **`presentation/`**: solo routers FastAPI, validación de cabeceras HTTP, dependencias (`get_current_user`, `require_roles`) y códigos HTTP. Sin consultas SQL ni lógica de negocio.
2. **`application/`**: servicios con reglas de negocio, máquina de estados y excepciones (`AppError` y subclases). Sin importar `fastapi`.
3. **`domain/`**: entidades ORM SQLAlchemy 2.0 (`models.py`), `enums.py` y esquemas Pydantic v2 (`schemas.py`).
4. **`infrastructure/`**: motor/sesión de base de datos y repositorios (`repositories/`). Sin reglas de negocio de usuario ni códigos HTTP.

---

## 4. Checklist antes de abrir un Pull Request

- [ ] El código respeta la separación de capas y no introduce dependencias frágiles (`passlib` / `bcrypt` están prohibidos).
- [ ] Si se modificaron endpoints o esquemas, se actualizó `docs/api_contract.md` y `docs/turnoflow_postman_collection.json`.
- [ ] Si se modificó el modelo relacional, `database/schema.sql` y `database/seed.sql` permanecen sincronizados e idempotentes.
- [ ] Todas las pruebas automatizadas pasan localmente (`cd backend && pytest -v`).
- [ ] `git status` no muestra archivos `.env` ni `.db` sin ignorar.
