
# app/crud/auth.py
# Operaciones de base de datos relacionadas con autenticación y registro de usuarios denunciantes

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, insert
from app.models import Account, RefreshToken, DenuncianteProfile, AccountRol
from app.config import settings
from datetime import datetime, timezone, date
import secrets
import hashlib
import bcrypt as _bcrypt
from typing import Any

# Límite de longitud para contraseñas en bcrypt (72 bytes)
_BCRYPT_MAX_BYTES = 72

#  Normaliza y trunca la contraseña para asegurar compatibilidad con bcrypt
def _normalize_and_truncate_password(password) -> str:
    if password is None:
        raise ValueError("password is None")

    if isinstance(password, (bytes, bytearray)):
        pw_bytes = bytes(password)
    else:
        pw_bytes = str(password).encode("utf-8")

    if len(pw_bytes) > _BCRYPT_MAX_BYTES:
        pw_bytes = pw_bytes[:_BCRYPT_MAX_BYTES]

    return pw_bytes.decode("utf-8", errors="ignore")

# Convierte la contraseña a bytes truncados (para hashing y verificación)
def _to_truncated_bytes(password: Any) -> bytes:
    if password is None:
        raise ValueError("password is None")

    if isinstance(password, (bytes, bytearray)):
        pw_bytes = bytes(password)
    else:
        pw_bytes = str(password).encode("utf-8")

    if len(pw_bytes) > _BCRYPT_MAX_BYTES:
        pw_bytes = pw_bytes[:_BCRYPT_MAX_BYTES]

    return pw_bytes

# Hashea la contraseña usando bcrypt
def hash_password(password: Any) -> str:
    pw_bytes = _to_truncated_bytes(password)
    hashed = _bcrypt.hashpw(pw_bytes, _bcrypt.gensalt())
    return hashed.decode("utf-8")  # bcrypt devuelve bytes, convertimos a str para guardar en DB

# Verifica si la contraseña ingresada coincide con el hash almacenado
def verify_password(plain: Any, hashed: str) -> bool:
    if hashed is None:
        return False

    pw_bytes = _to_truncated_bytes(plain)
    hashed_bytes = hashed.encode("utf-8") if isinstance(hashed, str) else bytes(hashed)

    return _bcrypt.checkpw(pw_bytes, hashed_bytes)

# Busca una cuenta por id
async def get_account_by_id(db: AsyncSession, account_id: int):
    q = select(Account).where(Account.account_id == account_id)
    res = await db.execute(q)
    return res.scalars().first()

# Busca una cuenta por correo electrónico
async def get_account_by_email(db: AsyncSession, email: str):
    q = select(Account).where(Account.email == email)
    res = await db.execute(q)
    return res.scalars().first()

# 🆕 Crea una nueva cuenta en la tabla "account"
async def create_account(db: AsyncSession, email: str, password_hash: str, name_account: str):
    new = Account(email=email, password_hash=password_hash, name_account=name_account)
    db.add(new)
    await db.flush()       # reserva el ID para relaciones posteriores
    await db.commit()
    await db.refresh(new)  # actualiza el objeto con datos persistidos
    return new

# Registra un refresh token en la tabla "refresh_token"
async def create_refresh_token_record(db: AsyncSession, account_id: int, jti: str, expires_at: datetime):
    jti_hash = hashlib.sha256(jti.encode()).hexdigest()  # no guardamos el token en claro
    new = RefreshToken(account_id=account_id, jti_hash=jti_hash, expires_at=expires_at)
    db.add(new)
    await db.flush()
    await db.commit()
    await db.refresh(new)
    return new



# Asigna el rol de usuario (rol_id=1) a la cuenta recién creada
async def assign_user_role(db: AsyncSession, account_id: int, rol_id: int = 1):
    stmt = insert(AccountRol).values(account_id=account_id, rol_id=rol_id)
    await db.execute(stmt)
    await db.commit()
async def update_password(db: AsyncSession, account_id: int, new_password: str):
    """Actualiza la contraseña de un usuario dado su account_id."""
    from app.models import Account

    # Hashear la nueva contraseña
    new_hash = hash_password(new_password)

    # Buscar la cuenta
    q = select(Account).where(Account.account_id == account_id)
    res = await db.execute(q)
    account = res.scalars().first()

    if not account:
        return None

    # Actualizar el hash
    account.password_hash = new_hash
    account.token_version += 1  # invalida tokens anteriores
    await db.commit()
    await db.refresh(account)
    return account