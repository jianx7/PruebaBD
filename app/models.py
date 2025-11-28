# app/models.py
# Definición de modelos ORM usando SQLAlchemy.

from sqlalchemy import (
    Column, Integer, SmallInteger, String, Text, Boolean, TIMESTAMP, ForeignKey, UniqueConstraint, Date
)
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship   # ⚠️ Import necesario para definir relaciones
from sqlalchemy.ext.declarative import declarative_base

# Base declarativa para los modelos
Base = declarative_base()

# 🧑‍💻 Representación de la tabla "account"
class Account(Base):
    __tablename__ = "account"

    # Campos principales de la cuenta
    account_id = Column(Integer, primary_key=True, nullable=False)  # PK autoincremental en PostgreSQL
    email = Column(String(255), nullable=False, unique=True)        # Correo único
    password_hash = Column(Text, nullable=False)                    # Hash de la contraseña
    is_active = Column(Boolean, nullable=False, default=True)       # Estado activo/inactivo
    email_verified = Column(Boolean, nullable=False, default=False) # Verificación de correo
    failed_attempts = Column(SmallInteger, nullable=False, default=0) # Intentos fallidos de login
    locked_until = Column(TIMESTAMP(timezone=True), nullable=True)  # Fecha hasta la que la cuenta está bloqueada
    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now()) # Fecha de creación
    last_login = Column(TIMESTAMP(timezone=True), nullable=True)    # Último login
    token_version = Column(Integer, nullable=False, default=0)      # Versión de token (para invalidar sesiones)
    name_account = Column(String(200), nullable=True)              # Nombre de la cuenta
    # Relación con perfiles de denunciante (uno a uno)
    denunciante_profile = relationship("DenuncianteProfile", back_populates="account", uselist=False)

    # Relación con refresh tokens (uno a muchos)
    refresh_tokens = relationship("RefreshToken", back_populates="account", cascade="all, delete-orphan")

# Representación de la tabla "account_rol"
class AccountRol(Base):
    __tablename__ = "account_rol"

    # Clave primaria compuesta (account_id + rol_id)
    account_id = Column(Integer, ForeignKey("account.account_id", ondelete="CASCADE"), primary_key=True)
    rol_id = Column(SmallInteger, ForeignKey("rol.rol_id", ondelete="CASCADE"), primary_key=True)
    asignado_en = Column(TIMESTAMP(timezone=True), server_default=func.now())

    # Relaciones
    account = relationship("Account", backref="roles")

# 🔑 Representación de la tabla "refresh_token"
class RefreshToken(Base):
    __tablename__ = "refresh_token"
    __table_args__ = (
        UniqueConstraint("account_id", "jti_hash", name="uniq_account_jti"), # Evita duplicados de JTI por cuenta
    )

    id = Column(Integer, primary_key=True, nullable=False)  # PK autoincremental
    account_id = Column(Integer, ForeignKey("account.account_id", ondelete="CASCADE"), nullable=False)
    jti_hash = Column(Text, nullable=False)                 # Hash del identificador del refresh token
    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now()) # Fecha de creación
    expires_at = Column(TIMESTAMP(timezone=True), nullable=True)             # Fecha de expiración
    revoked = Column(Boolean, nullable=False, default=False) # Estado de revocación
    replaced_by = Column(Integer, nullable=True)             # ID de token que lo reemplazó (rotación)

    # Relación inversa con Account
    account = relationship("Account", back_populates="refresh_tokens")

# 👤 Representación de la tabla "denunciante_profile"
class DenuncianteProfile(Base):
    __tablename__ = "denunciante_profile"

    denunciante_id = Column(Integer, primary_key=True, nullable=False) # PK autoincremental
    account_id = Column(Integer, ForeignKey("account.account_id", ondelete="CASCADE"), nullable=False, unique=True)
    nombre = Column(String(200), nullable=False)
    primer_apellido = Column(String(200), nullable=False)
    segundo_apellido = Column(String(200), nullable=True)
    fecha_nacimiento = Column(Date, nullable=True)
    curp = Column(String(18), nullable=True, unique=True)

    # Relación inversa con Account (uno a uno)
    account = relationship("Account", back_populates="denunciante_profile")

class Municipios(Base):
    __tablename__ = "municipios_qr"

    municipio_id = Column(Integer, primary_key=True, nullable=False)  # PK autoincremental
    municipio = Column(String(100), nullable=False, unique=True)          # Nombre del municipio

class TipoViolencia(Base):
    __tablename__ = "tipo_denuncia"

    tipo_id = Column(Integer, primary_key=True, nullable=False)  # PK autoincremental
    descripcion = Column(String(100), nullable=False, unique=True)       # Descripción del tipo de violencia

class Denuncias(Base):
    __tablename__ = "denuncia_new"

    denuncia_id = Column(Integer, primary_key=True, nullable=False)  # PK autoincremental
    folio = Column(String(5), nullable=False, unique=True)            # Folio único de la denuncia
    municipio_id = Column(Integer, ForeignKey("municipios_qr.municipio_id", ondelete="SET NULL"), nullable=False) # Municipio de Quintana Roo
    descripcion_hechos = Column(Text, nullable=False)                 # Descripción detallada de los hechos
    fecha_hechos = Column(Date, nullable=False)                       # Fecha de los hechos denunciados
    status_id= Column(SmallInteger, ForeignKey("status.status_id", ondelete="NO ACTION"), nullable=True)
    asignado_a = Column(Integer, ForeignKey("account.account_id", ondelete="SET NULL"), nullable=False)
    denunciante_id = Column(Integer, ForeignKey("denunciante_profile.denunciante_id", ondelete="RESTRICT"), nullable=False)
    tipo_denuncia_id = Column(Integer, ForeignKey("tipo_denuncia.tipo_id", ondelete="SET NULL"), nullable=False)
    fecha_registro = Column(TIMESTAMP(timezone=True), server_default=func.now()) # Fecha de registro de la denuncia 
class Status(Base):
    __tablename__ = "status"
    status_id = Column(Integer, primary_key=True)
    nombre = Column(String(50))
    