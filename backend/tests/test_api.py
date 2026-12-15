"""Pruebas integradas y unitarias para el Incremento 1 de TurnoFlow."""

from collections.abc import Generator
from pathlib import Path
import re

from fastapi.testclient import TestClient
import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import DEFAULT_SQLITE_URL, normalize_database_url
from app.core.security import hash_password, verify_password
from app.domain.enums import RolUsuario
from app.domain.models import Servicio, Usuario
from app.infrastructure.database import Base, get_db
from app.main import app


@pytest.fixture()
def db_session(tmp_path: Path) -> Generator[Session, None, None]:
    """Crea una base SQLite aislada por prueba con llaves extranjeras activas."""
    db_file = tmp_path / "test_turnoflow.db"
    engine = create_engine(
        f"sqlite:///{db_file}",
        connect_args={"check_same_thread": False},
        future=True,
    )

    @event.listens_for(engine, "connect")
    def _set_fk_pragma(dbapi_connection, _connection_record) -> None:
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    Base.metadata.create_all(bind=engine)
    testing_session_local = sessionmaker(
        bind=engine,
        autocommit=False,
        autoflush=False,
        expire_on_commit=False,
    )
    session = testing_session_local()
    try:
        yield session
    finally:
        session.close()
        engine.dispose()


@pytest.fixture()
def client(db_session: Session) -> Generator[TestClient, None, None]:
    """Retorna un TestClient con la sesión de BD sobreescrita y datos base."""
    admin = Usuario(
        nombre_completo="Admin Prueba",
        documento_identidad="9000000001",
        correo="admin@turnoflow.co",
        telefono="+57 3000000001",
        password_hash=hash_password("Admin123!"),
        rol=RolUsuario.ADMIN,
        activo=True,
    )
    operador = Usuario(
        nombre_completo="Operador Prueba",
        documento_identidad="9000000002",
        correo="operador@turnoflow.co",
        telefono="+57 3000000002",
        password_hash=hash_password("Operador123!"),
        rol=RolUsuario.OPERADOR,
        activo=True,
    )
    servicio_atn = Servicio(
        codigo="ATN",
        nombre="Atención General",
        descripcion="Orientación general en sede Bogotá.",
        duracion_estimada_min=15,
        modulo_atencion="Módulo 1",
        activo=True,
    )
    servicio_caj = Servicio(
        codigo="CAJ",
        nombre="Pagos y Facturación",
        descripcion="Recaudo y validación de comprobantes.",
        duracion_estimada_min=10,
        modulo_atencion="Módulo 2",
        activo=True,
    )
    db_session.add_all([admin, operador, servicio_atn, servicio_caj])
    db_session.commit()

    def _override_get_db() -> Generator[Session, None, None]:
        yield db_session

    app.dependency_overrides[get_db] = _override_get_db
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()


def _login(client: TestClient, correo: str, password: str) -> dict:
    response = client.post(
        "/api/v1/auth/login",
        json={"correo": correo, "password": password},
    )
    assert response.status_code == 200, response.text
    return response.json()


def _auth_header(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def test_normalize_database_url() -> None:
    assert normalize_database_url(None) == DEFAULT_SQLITE_URL
    assert normalize_database_url("   ") == DEFAULT_SQLITE_URL
    assert (
        normalize_database_url("postgres://user:pass@host:5432/db")
        == "postgresql+psycopg://user:pass@host:5432/db"
    )
    assert (
        normalize_database_url("postgresql://user:pass@host:5432/db")
        == "postgresql+psycopg://user:pass@host:5432/db"
    )
    assert (
        normalize_database_url("postgresql+psycopg://user:pass@host:5432/db")
        == "postgresql+psycopg://user:pass@host:5432/db"
    )


def test_password_hashing_and_seed_sql_hashes() -> None:
    hashed = hash_password("MiClaveSegura2026!")
    assert hashed.startswith("pbkdf2_sha256$260000$")
    assert verify_password("MiClaveSegura2026!", hashed) is True
    assert verify_password("ClaveIncorrecta", hashed) is False
    assert verify_password("MiClaveSegura2026!", "formato-invalido") is False

    seed_path = Path(__file__).resolve().parents[2] / "database" / "seed.sql"
    seed_sql = seed_path.read_text(encoding="utf-8")
    hashes = re.findall(r"pbkdf2_sha256\$\d+\$[0-9a-f]+\$[0-9a-f]+", seed_sql)
    assert len(hashes) == 4
    assert verify_password("Admin123!", hashes[0]) is True
    assert verify_password("Operador123!", hashes[1]) is True
    assert verify_password("Cliente123!", hashes[2]) is True
    assert verify_password("Cliente123!", hashes[3]) is True


def test_health_endpoints(client: TestClient) -> None:
    for path in ("/health", "/api/v1/health"):
        resp = client.get(path)
        assert resp.status_code == 200
        body = resp.json()
        assert body["status"] == "ok"
        assert body["database"] == "ok"


def test_auth_register_duplicate_login_and_me(client: TestClient) -> None:
    reg_payload = {
        "nombre_completo": "Camila Andrea Torres",
        "documento_identidad": "1099887766",
        "correo": "camila.torres@turnoflow.co",
        "telefono": "+57 3154445566",
        "password": "Password123!",
    }
    resp = client.post("/api/v1/auth/register", json=reg_payload)
    assert resp.status_code == 201
    data = resp.json()
    assert data["token_type"] == "bearer"
    assert data["usuario"]["rol"] == "cliente"
    assert "password_hash" not in data["usuario"]

    dup_resp = client.post("/api/v1/auth/register", json=reg_payload)
    assert dup_resp.status_code == 409

    bad_login = client.post(
        "/api/v1/auth/login",
        json={"correo": "camila.torres@turnoflow.co", "password": "Incorrecta"},
    )
    assert bad_login.status_code == 401

    login_data = _login(client, "camila.torres@turnoflow.co", "Password123!")
    me_resp = client.get("/api/v1/auth/me", headers=_auth_header(login_data["access_token"]))
    assert me_resp.status_code == 200
    assert me_resp.json()["correo"] == "camila.torres@turnoflow.co"


def test_rbac_usuarios_y_servicios(client: TestClient) -> None:
    reg = client.post(
        "/api/v1/auth/register",
        json={
            "nombre_completo": "Cliente RBAC",
            "documento_identidad": "1055667788",
            "correo": "rbac.cliente@turnoflow.co",
            "password": "Password123!",
        },
    ).json()
    cliente_headers = _auth_header(reg["access_token"])

    admin_login = _login(client, "admin@turnoflow.co", "Admin123!")
    admin_headers = _auth_header(admin_login["access_token"])

    assert client.get("/api/v1/usuarios", headers=cliente_headers).status_code == 403
    assert (
        client.post(
            "/api/v1/servicios",
            headers=cliente_headers,
            json={"codigo": "NEW", "nombre": "Nuevo Servicio"},
        ).status_code
        == 403
    )

    users_resp = client.get("/api/v1/usuarios", headers=admin_headers)
    assert users_resp.status_code == 200
    assert len(users_resp.json()) >= 3

    create_srv = client.post(
        "/api/v1/servicios",
        headers=admin_headers,
        json={
            "codigo": "pqr",
            "nombre": "Peticiones y Quejas",
            "descripcion": "Atención formal PQRSD",
            "duracion_estimada_min": 20,
            "modulo_atencion": "Módulo 5",
        },
    )
    assert create_srv.status_code == 201
    srv = create_srv.json()
    assert srv["codigo"] == "PQR"

    patch_srv = client.patch(
        f"/api/v1/servicios/{srv['id']}",
        headers=admin_headers,
        json={"modulo_atencion": "Módulo 6"},
    )
    assert patch_srv.status_code == 200
    assert patch_srv.json()["modulo_atencion"] == "Módulo 6"

    del_srv = client.delete(f"/api/v1/servicios/{srv['id']}", headers=admin_headers)
    assert del_srv.status_code == 200
    assert del_srv.json()["activo"] is False


def test_turnos_prioridad_cola_transiciones_y_permisos(client: TestClient) -> None:
    c1 = client.post(
        "/api/v1/auth/register",
        json={
            "nombre_completo": "Cliente Uno",
            "documento_identidad": "1011111111",
            "correo": "cliente1@turnoflow.co",
            "password": "Password123!",
        },
    ).json()
    c2 = client.post(
        "/api/v1/auth/register",
        json={
            "nombre_completo": "Cliente Dos",
            "documento_identidad": "1022222222",
            "correo": "cliente2@turnoflow.co",
            "password": "Password123!",
        },
    ).json()
    c3 = client.post(
        "/api/v1/auth/register",
        json={
            "nombre_completo": "Cliente Tres",
            "documento_identidad": "1033333333",
            "correo": "cliente3@turnoflow.co",
            "password": "Password123!",
        },
    ).json()

    c1_headers = _auth_header(c1["access_token"])
    c2_headers = _auth_header(c2["access_token"])
    c3_headers = _auth_header(c3["access_token"])
    op_headers = _auth_header(_login(client, "operador@turnoflow.co", "Operador123!")["access_token"])

    servicios = client.get("/api/v1/servicios?solo_activos=true").json()
    atn_id = next(s["id"] for s in servicios if s["codigo"] == "ATN")
    caj_id = next(s["id"] for s in servicios if s["codigo"] == "CAJ")

    t1 = client.post(
        "/api/v1/turnos",
        headers=c1_headers,
        json={"servicio_id": atn_id, "prioridad": "normal"},
    )
    assert t1.status_code == 201
    t1_body = t1.json()
    assert t1_body["codigo_turno"] == "ATN-001"

    dup_active = client.post(
        "/api/v1/turnos",
        headers=c1_headers,
        json={"servicio_id": atn_id, "prioridad": "normal"},
    )
    assert dup_active.status_code == 409

    t2 = client.post(
        "/api/v1/turnos",
        headers=c2_headers,
        json={"servicio_id": atn_id, "prioridad": "urgente"},
    )
    assert t2.status_code == 201
    t2_body = t2.json()
    assert t2_body["codigo_turno"] == "ATN-002"

    t3 = client.post(
        "/api/v1/turnos",
        headers=c3_headers,
        json={"servicio_id": caj_id, "prioridad": "preferencial"},
    )
    assert t3.status_code == 201
    t3_body = t3.json()
    assert t3_body["codigo_turno"] == "CAJ-001"

    # El tablero público no debe exponer PII (usuario_id, usuario_nombre, correo)
    cola_resp = client.get("/api/v1/turnos/cola")
    assert cola_resp.status_code == 200
    cola = cola_resp.json()
    assert len(cola) == 3
    assert "usuario_nombre" not in cola[0]
    assert "usuario_id" not in cola[0]

    # El operador llama al siguiente: debe salir ATN-002 (urgente) primero
    llamado = client.post("/api/v1/turnos/llamar-siguiente", headers=op_headers)
    assert llamado.status_code == 200
    assert llamado.json()["codigo_turno"] == "ATN-002"
    assert llamado.json()["estado"] == "en_atencion"

    # Operador finaliza ATN-002 -> atendido
    atendido = client.patch(
        f"/api/v1/turnos/{t2_body['id']}/estado",
        headers=op_headers,
        json={"estado": "atendido", "observaciones": "Trámite completado."},
    )
    assert atendido.status_code == 200
    assert atendido.json()["estado"] == "atendido"
    assert atendido.json()["finalizado_en"] is not None

    # No se permite transicionar desde un estado terminal
    invalid_trans = client.patch(
        f"/api/v1/turnos/{t2_body['id']}/estado",
        headers=op_headers,
        json={"estado": "pendiente"},
    )
    assert invalid_trans.status_code == 400

    # Cliente 1 no puede ver turno ajeno (Cliente 3)
    forbidden_view = client.get(f"/api/v1/turnos/{t3_body['id']}", headers=c1_headers)
    assert forbidden_view.status_code == 403

    # Cliente 1 cancela su propio turno pendiente
    cancel_own = client.patch(
        f"/api/v1/turnos/{t1_body['id']}/estado",
        headers=c1_headers,
        json={"estado": "cancelado"},
    )
    assert cancel_own.status_code == 200
    assert cancel_own.json()["estado"] == "cancelado"
