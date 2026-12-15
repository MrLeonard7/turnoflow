"""Modelos ORM SQLAlchemy 2.0 alineados con database/schema.sql."""

from datetime import datetime, timezone

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    Enum as SAEnum,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.domain.enums import EstadoTurno, PrioridadTurno, RolUsuario
from app.infrastructure.database import Base


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _enum_values(enum_cls: type[RolUsuario | EstadoTurno | PrioridadTurno]) -> list[str]:
    return [member.value for member in enum_cls]


class Usuario(Base):
    """Representa clientes, operarios de módulo y administradores."""

    __tablename__ = "usuarios"
    __table_args__ = (
        Index("idx_usuarios_rol", "rol"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    nombre_completo: Mapped[str] = mapped_column(String(120), nullable=False)
    documento_identidad: Mapped[str | None] = mapped_column(String(30), unique=True, nullable=True)
    correo: Mapped[str] = mapped_column(String(150), unique=True, nullable=False)
    telefono: Mapped[str | None] = mapped_column(String(30), nullable=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    rol: Mapped[RolUsuario] = mapped_column(
        SAEnum(RolUsuario, native_enum=False, values_callable=_enum_values, length=20),
        nullable=False,
        default=RolUsuario.CLIENTE,
    )
    activo: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    creado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_utc_now
    )
    actualizado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_utc_now, onupdate=_utc_now
    )

    turnos_solicitados: Mapped[list["Turno"]] = relationship(
        "Turno",
        back_populates="usuario",
        foreign_keys="Turno.usuario_id",
    )
    turnos_atendidos: Mapped[list["Turno"]] = relationship(
        "Turno",
        back_populates="operario",
        foreign_keys="Turno.operario_id",
    )


class Servicio(Base):
    """Catálogo de servicios disponibles en el centro de atención."""

    __tablename__ = "servicios"
    __table_args__ = (
        CheckConstraint("duracion_estimada_min > 0", name="ck_servicios_duracion_positiva"),
        Index("idx_servicios_activo", "activo"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    codigo: Mapped[str] = mapped_column(String(10), unique=True, nullable=False)
    nombre: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    descripcion: Mapped[str | None] = mapped_column(Text, nullable=True)
    duracion_estimada_min: Mapped[int] = mapped_column(Integer, nullable=False, default=15)
    modulo_atencion: Mapped[str | None] = mapped_column(String(50), nullable=True)
    activo: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    creado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_utc_now
    )
    actualizado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_utc_now, onupdate=_utc_now
    )

    turnos: Mapped[list["Turno"]] = relationship("Turno", back_populates="servicio")


class Turno(Base):
    """Turno o cita solicitada por un usuario para un servicio específico."""

    __tablename__ = "turnos"
    __table_args__ = (
        Index("idx_turnos_cola", "estado", "prioridad", "fecha_programada"),
        Index("idx_turnos_usuario_id", "usuario_id"),
        Index("idx_turnos_servicio_id", "servicio_id"),
        Index("idx_turnos_operario_id", "operario_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    codigo_turno: Mapped[str] = mapped_column(String(20), unique=True, nullable=False)
    usuario_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("usuarios.id", ondelete="RESTRICT"), nullable=False
    )
    servicio_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("servicios.id", ondelete="RESTRICT"), nullable=False
    )
    operario_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("usuarios.id", ondelete="SET NULL"), nullable=True
    )
    estado: Mapped[EstadoTurno] = mapped_column(
        SAEnum(EstadoTurno, native_enum=False, values_callable=_enum_values, length=20),
        nullable=False,
        default=EstadoTurno.PENDIENTE,
    )
    prioridad: Mapped[PrioridadTurno] = mapped_column(
        SAEnum(PrioridadTurno, native_enum=False, values_callable=_enum_values, length=20),
        nullable=False,
        default=PrioridadTurno.NORMAL,
    )
    fecha_programada: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_utc_now
    )
    llamado_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    finalizado_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    observaciones: Mapped[str | None] = mapped_column(Text, nullable=True)
    creado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_utc_now
    )
    actualizado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_utc_now, onupdate=_utc_now
    )

    usuario: Mapped["Usuario"] = relationship(
        "Usuario",
        back_populates="turnos_solicitados",
        foreign_keys=[usuario_id],
    )
    servicio: Mapped["Servicio"] = relationship("Servicio", back_populates="turnos")
    operario: Mapped["Usuario | None"] = relationship(
        "Usuario",
        back_populates="turnos_atendidos",
        foreign_keys=[operario_id],
    )

    @property
    def servicio_codigo(self) -> str | None:
        return self.servicio.codigo if self.servicio else None

    @property
    def servicio_nombre(self) -> str | None:
        return self.servicio.nombre if self.servicio else None

    @property
    def modulo_atencion(self) -> str | None:
        return self.servicio.modulo_atencion if self.servicio else None

    @property
    def cliente_nombre(self) -> str | None:
        return self.usuario.nombre_completo if self.usuario else None

    @property
    def operario_nombre(self) -> str | None:
        return self.operario.nombre_completo if self.operario else None
