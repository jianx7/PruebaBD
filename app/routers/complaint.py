#app/routers/complaint.py
# Rutas relacionadas con el registro de denuncias por parte de usuarios autenticados

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models import Denuncias, Municipios, TipoViolencia
import logging
from app.crud import complaint as crud_complaint
#from app.services import jwt as jwt_service
from app.services.jwt import oauth2_scheme, get_current_user
from app.schemas.complaint import (RegisterDenuncia, RegisterDenunciaOut)
from app.loaders.database import AsyncSessionLocal


router = APIRouter(prefix="/pre-complaint", tags=["pre-complaint"])
logger = logging.getLogger(__name__)

async def get_db():
    async with AsyncSessionLocal() as session:
        yield session

@router.post("/register/predenuncia", response_model=RegisterDenunciaOut, status_code=status.HTTP_201_CREATED)
async def register_denuncia(
    payload: RegisterDenuncia,
    db: AsyncSession = Depends(get_db),
    user: str = Depends(get_current_user)# FastAPI recibe el token automáticamente
):
    account = await crud_complaint.get_account_by_email(db, user.email)
    if not account:
        raise HTTPException(status_code=404, detail="Cuenta no encontrada")
    """
    1.- Registro de predenuncia:
    2.- Registra el perfil del denunciante si no existe
    3.- Obtiene IDs de municipio y tipo de violencia
    4.- Genera un folio único
    5.- Inserta la denuncia en la tabla `denuncia_new`
    6.- Retorna el folio asignado
    """

    # --- Crear perfil de denunciante si no existe ---
    denunciante_profile = await crud_complaint.get_denunciante_profile(db, account.account_id)
    if not denunciante_profile:
        denunciante_profile = await crud_complaint.create_denunciante_profile(
            db=db,
            denunciante_id=None,  # SQLAlchemy generará automáticamente el PK
            account_id=account.account_id,
            nombre=payload.nombre,
            apellido_paterno=payload.apellido_paterno,
            apellido_materno=payload.apellido_materno,
            fecha_nacimiento=payload.fecha_nacimiento,
            curp=payload.curp
        )

    # --- Obtener municipio_id ---
    result_municipio = await db.execute(
        select(Municipios).where(Municipios.municipio == payload.municipio)
    )
    municipio = result_municipio.scalar_one_or_none()
    if not municipio:
        raise HTTPException(status_code=404, detail="Municipio no encontrado")

    # --- Obtener tipo_id ---
    result_tipo = await db.execute(
        select(TipoViolencia).where(TipoViolencia.descripcion == payload.tipo_violencia)
    )
    tipo = result_tipo.scalar_one_or_none()
    if not tipo:
        raise HTTPException(status_code=404, detail="Tipo de violencia no encontrado")

    # --- Generar folio único (ej: 5 dígitos numéricos) ---
    from random import randint
    folio = str(randint(10000, 99999))

    # --- Crear denuncia ---
    nueva_denuncia = Denuncias(
        folio=folio,
        municipio_id=municipio.municipio_id,
        descripcion_hechos=payload.descripcion_hechos,
        fecha_hechos=payload.fecha_hechos,
        status_id=1,  # Puedes poner el status inicial (ej: "pendiente")
        asignado_a=account.account_id,  # Se puede asignar a sí mismo o a un staff por default
        denunciante_id=denunciante_profile.denunciante_id,
        tipo_id=tipo.tipo_id
    )
    db.add(nueva_denuncia)
    await db.flush()
    await db.commit()
    await db.refresh(nueva_denuncia)

    return RegisterDenunciaOut(folio=folio)
