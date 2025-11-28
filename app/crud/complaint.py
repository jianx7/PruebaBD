
#app/crud/complaint.py
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, insert
from app.models import Account, RefreshToken, DenuncianteProfile, AccountRol
from app.config import settings
from datetime import datetime, timezone, date
from app.crud.auth import get_account_by_email


# Crea el perfil del denunciante en la tabla "denunciante_profile"
async def create_denunciante_profile(
    db: AsyncSession,
    denunciante_id: int,
    account_id: int,
    nombre: str,
    apellido_paterno: str,
    apellido_materno: str,
    fecha_nacimiento: date,
    curp: str,
):
    profile = DenuncianteProfile(
        account_id=account_id,
        denunciante_id=denunciante_id,
        nombre=nombre,
        primer_apellido=apellido_paterno,
        segundo_apellido=apellido_materno,
        fecha_nacimiento=fecha_nacimiento,
        curp=curp,
    )
    db.add(profile)
    await db.flush()
    await db.commit()
    await db.refresh(profile)
    return profile

# Obtiene el perfil del denunciante asociado a una cuenta
async def get_denunciante_profile(db: AsyncSession, account_id: int):
    """
    Obtiene el perfil del denunciante asociado a una cuenta.
    Retorna un objeto DenuncianteProfile o None si no existe.
    """
    result = await db.execute(
        select(DenuncianteProfile).where(DenuncianteProfile.account_id == account_id)
    )
    profile = result.scalar_one_or_none()  # Retorna un solo objeto o None
    return profile