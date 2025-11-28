# app/routers/auth.py
# Rutas relacionadas con autenticación: registro de cuentas, login y registro de denunciantes

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timedelta, timezone
import logging
from app.config import settings
from app.schemas.auth import (
    RegisterAccount, RegisterAccountOut,
    LoginIn, TokenResponse,ChangePasswordIn, ChangePasswordOut, 
)
from app.crud import auth as crud_auth
from app.services import jwt as jwt_service
from app.loaders.database import AsyncSessionLocal

router = APIRouter(prefix="/auth", tags=["auth"])
logger = logging.getLogger(__name__)

# Dependencia para obtener una sesión de base de datos por petición
async def get_db():
    async with AsyncSessionLocal() as session:
        yield session

# Login de cuenta con generación de tokens
@router.post("/login", response_model=TokenResponse)
async def login(payload: LoginIn, db: AsyncSession = Depends(get_db)):
    """
    Login:
    - Verifica credenciales
    - Genera access token (JWT) y refresh token (JTI opaco)
    - Guarda el hash del refresh token en la base de datos
    """
    account = await crud_auth.get_account_by_email(db, payload.correo_electronico)
    if not account or not crud_auth.verify_password(payload.contrasena, account.password_hash):
        raise HTTPException(status_code=401, detail="Credenciales inválidas.")
    #Expiracion del token de acceso
    access_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = jwt_service.create_access_token(
        subject=account.account_id,
        name=payload.correo_electronico,
        expires_delta=access_expires
    )
    # Generación y almacenamiento del refresh token
    jti = jwt_service.generate_refresh_jti()
    refresh_expires = datetime.now(timezone.utc) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    await crud_auth.create_refresh_token_record(
        db, account_id=account.account_id, jti=jti, expires_at=refresh_expires
    )
    # Retorna tokens con información de expiración
    return TokenResponse(
        access_token=access_token,
        expires_in=int(access_expires.total_seconds()),
        refresh_token=jti
    )

# 🧍 Registro completo de usuario denunciante (cuenta + perfil + rol)
@router.post("/register/denunciante", response_model=RegisterAccountOut, status_code=status.HTTP_201_CREATED)
async def register_denunciante(payload: RegisterAccount, db: AsyncSession = Depends(get_db)):
    """
    Registro de cuenta:
    - Verifica contraseñas
    - Verifica que el correo no esté registrado
    - Crea cuenta, perfil de denunciante y asigna rol de usuario
    """
    # Valida que las contreseñas coincidan
    if payload.contrasena != payload.confirmar_contrasena:
        raise HTTPException(status_code=400, detail="Las contraseñas no coinciden.")
    # Verifica que el correo no esté registrado
    existing = await crud_auth.get_account_by_email(db, payload.correo_electronico)
    if existing:
        raise HTTPException(status_code=400, detail="El correo ya está registrado.")

    pwd_hash = crud_auth.hash_password(payload.contrasena)
    new_account = await crud_auth.create_account(
        db, email=payload.correo_electronico, password_hash=pwd_hash, name_account=payload.nombre,
    )

    await crud_auth.assign_user_role(db, account_id=new_account.account_id)

    return RegisterAccountOut(
        account_id=new_account.account_id,
        email=new_account.email,
    )

@router.post("/change-password", response_model=ChangePasswordOut)
async def change_password(payload: ChangePasswordIn, db: AsyncSession = Depends(get_db), user=Depends(jwt_service.get_current_user)):
    """
    Cambia la contraseña del usuario autenticado:
    - Verifica contraseña actual
    - Verifica coincidencia de nueva contraseña y confirmación
    - Actualiza en la base de datos
    """
    account = await crud_auth.get_account_by_email(db, user.email)
    if not account:
        raise HTTPException(status_code=404, detail="Cuenta no encontrada.")

    # Verificar contraseña actual
    if not crud_auth.verify_password(payload.contrasena_actual, account.password_hash):
        raise HTTPException(status_code=400, detail="La contraseña actual es incorrecta.")

    # Verificar coincidencia nueva contraseña
    if payload.nueva_contrasena != payload.confirmar_contrasena:
        raise HTTPException(status_code=400, detail="Las contraseñas nuevas no coinciden.")

    # Validar seguridad de la nueva contraseña (ejemplo: mayúscula y carácter especial)
    import re
    if not re.search(r"[A-Z]", payload.nueva_contrasena) or not re.search(r"[@_]", payload.nueva_contrasena):
        raise HTTPException(status_code=400, detail="La nueva contraseña no cumple con los requisitos de seguridad.")

    # Actualizar contraseña
    updated = await crud_auth.update_password(db, account.account_id, payload.nueva_contrasena)
    if not updated:
        raise HTTPException(status_code=500, detail="Error al actualizar la contraseña.")

    return ChangePasswordOut(message="Contraseña actualizada correctamente.")

