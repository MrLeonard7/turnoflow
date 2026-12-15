"""Poblado idempotente de base de datos inicial para desarrollo y pruebas locales."""

from datetime import datetime, timedelta, timezone

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.domain.enums import EstadoTurno, PrioridadTurno, RolUsuario
from app.domain.models import Servicio, Turno, Usuario
from app.infrastructure.database import SessionLocal, init_db

DEFAULT_SEED_PASSWORD = "TurnoFlow123*"


def _get_seed_users() -> list[dict]:
    return [
        {
            "nombre_completo": "Recepcion TurnoFlow",
            "documento_identidad": "1010100001",
            "correo": "recepcion@turnoflow.co",
            "telefono": "+57 3001000001",
            "rol": RolUsuario.ADMIN,
        },
        {
            "nombre_completo": "Andres Castaneda",
            "documento_identidad": "1010100002",
            "correo": "operario1@turnoflow.co",
            "telefono": "+57 3001000002",
            "rol": RolUsuario.OPERARIO,
        },
        {
            "nombre_completo": "Juliana Morales",
            "documento_identidad": "1010100003",
            "correo": "operario2@turnoflow.co",
            "telefono": "+57 3001000003",
            "rol": RolUsuario.OPERARIO,
        },
        {
            "nombre_completo": "Maria Fernanda Gomez",
            "documento_identidad": "1020304050",
            "correo": "maria.gomez@turnoflow.co",
            "telefono": "+57 3102003040",
            "rol": RolUsuario.CLIENTE,
        },
        {
            "nombre_completo": "Carlos Eduardo Rojas",
            "documento_identidad": "1030405060",
            "correo": "carlos.rojas@turnoflow.co",
            "telefono": "+57 3113004050",
            "rol": RolUsuario.CLIENTE,
        },
    ]


def _get_seed_services() -> list[dict]:
    return [
        {
            "codigo": "ATN",
            "nombre": "Atención General",
            "descripcion": "Orientación ciudadana, información de trámites y radicación básica en sede Bogotá.",
            "duracion_estimada_min": 15,
            "modulo_atencion": "Módulo 1",
        },
        {
            "codigo": "CAJ",
            "nombre": "Pagos y Facturación",
            "descripcion": "Recaudo en caja, validación de comprobantes y acuerdos de pago.",
            "duracion_estimada_min": 10,
            "modulo_atencion": "Módulo 2",
        },
        {
            "codigo": "DOC",
            "nombre": "Radicación de Documentos",
            "descripcion": "Recepción, digitalización y entrega de certificados y expedientes.",
            "duracion_estimada_min": 20,
            "modulo_atencion": "Módulo 3",
        },
        {
            "codigo": "SOP",
            "nombre": "Soporte Técnico Presencial",
            "descripcion": "Revisión técnica de equipos, activación de credenciales y asistencia especializada.",
            "duracion_estimada_min": 25,
            "modulo_atencion": "Módulo 4",
        },
    ]


def seed_database(db: Session | None = None) -> dict[str, int]:
    """Inserta datos semilla de manera idempotente y retorna los totales actuales."""
    init_db()
    owns_session = db is None
    session = db if db is not None else SessionLocal()

    try:
        users_by_email: dict[str, Usuario] = {}
        for user_data in _get_seed_users():
            existing = session.execute(
                select(Usuario).where(Usuario.correo == user_data["correo"])
            ).scalar_one_or_none()
            if existing is None:
                existing = Usuario(
                    nombre_completo=user_data["nombre_completo"],
                    documento_identidad=user_data["documento_identidad"],
                    correo=user_data["correo"],
                    telefono=user_data["telefono"],
                    password_hash=hash_password(DEFAULT_SEED_PASSWORD),
                    rol=user_data["rol"],
                    activo=True,
                )
                session.add(existing)
                session.flush()
            users_by_email[user_data["correo"]] = existing

        services_by_code: dict[str, Servicio] = {}
        for srv_data in _get_seed_services():
            existing_srv = session.execute(
                select(Servicio).where(Servicio.codigo == srv_data["codigo"])
            ).scalar_one_or_none()
            if existing_srv is None:
                existing_srv = Servicio(
                    codigo=srv_data["codigo"],
                    nombre=srv_data["nombre"],
                    descripcion=srv_data["descripcion"],
                    duracion_estimada_min=srv_data["duracion_estimada_min"],
                    modulo_atencion=srv_data["modulo_atencion"],
                    activo=True,
                )
                session.add(existing_srv)
                session.flush()
            services_by_code[srv_data["codigo"]] = existing_srv

        base_time = datetime(2026, 12, 15, 14, 0, 0, tzinfo=timezone.utc)
        seed_turns = [
            {
                "codigo_turno": "ATN-001",
                "usuario_correo": "maria.gomez@turnoflow.co",
                "servicio_codigo": "ATN",
                "operario_correo": "operario1@turnoflow.co",
                "estado": EstadoTurno.EN_ATENCION,
                "prioridad": PrioridadTurno.NORMAL,
                "fecha_programada": base_time,
                "llamado_en": base_time + timedelta(minutes=5),
                "finalizado_en": None,
                "observaciones": "Consulta general de requisitos de trámite.",
            },
            {
                "codigo_turno": "CAJ-001",
                "usuario_correo": "carlos.rojas@turnoflow.co",
                "servicio_codigo": "CAJ",
                "operario_correo": "operario2@turnoflow.co",
                "estado": EstadoTurno.PENDIENTE,
                "prioridad": PrioridadTurno.PREFERENCIAL,
                "fecha_programada": base_time + timedelta(minutes=15),
                "llamado_en": None,
                "finalizado_en": None,
                "observaciones": "Pago de factura mensual con atención preferencial.",
            },
            {
                "codigo_turno": "DOC-001",
                "usuario_correo": "carlos.rojas@turnoflow.co",
                "servicio_codigo": "DOC",
                "operario_correo": "operario1@turnoflow.co",
                "estado": EstadoTurno.ATENDIDO,
                "prioridad": PrioridadTurno.NORMAL,
                "fecha_programada": base_time - timedelta(hours=1),
                "llamado_en": base_time - timedelta(minutes=50),
                "finalizado_en": base_time - timedelta(minutes=35),
                "observaciones": "Entrega de certificado radicado.",
            },
        ]

        for turno_data in seed_turns:
            existing_turno = session.execute(
                select(Turno).where(Turno.codigo_turno == turno_data["codigo_turno"])
            ).scalar_one_or_none()
            if existing_turno is None:
                turno = Turno(
                    codigo_turno=turno_data["codigo_turno"],
                    usuario_id=users_by_email[turno_data["usuario_correo"]].id,
                    servicio_id=services_by_code[turno_data["servicio_codigo"]].id,
                    operario_id=users_by_email[turno_data["operario_correo"]].id,
                    estado=turno_data["estado"],
                    prioridad=turno_data["prioridad"],
                    fecha_programada=turno_data["fecha_programada"],
                    llamado_en=turno_data["llamado_en"],
                    finalizado_en=turno_data["finalizado_en"],
                    observaciones=turno_data["observaciones"],
                )
                session.add(turno)

        session.commit()

        return {
            "usuarios": session.execute(select(func.count(Usuario.id))).scalar_one(),
            "servicios": session.execute(select(func.count(Servicio.id))).scalar_one(),
            "turnos": session.execute(select(func.count(Turno.id))).scalar_one(),
        }
    finally:
        if owns_session:
            session.close()


if __name__ == "__main__":
    counts = seed_database()
    print(
        f"Seed completado -> usuarios={counts['usuarios']}, "
        f"servicios={counts['servicios']}, turnos={counts['turnos']}"
    )
