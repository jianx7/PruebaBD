# app/services/jwt.py
# Servicio para crear, decodificar y validar JWTs. Se usa PyJWT para firmar tokens.

import jwt  # Librería PyJWT para codificar/decodificar tokens
import secrets
from datetime import datetime, timedelta, timezone
from typing import Dict, Any

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, APIKeyHeader
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.crud import auth as crud_auth
from app.loaders.database import AsyncSessionLocal
 #Header llamado Authorization, obligatorio
api_key_scheme = APIKeyHeader(name="Authorization", auto_error=True)
# ==========================
# Creación de Access Token
# ==========================
def create_access_token(subject: str | int, name: str, expires_delta: timedelta | None = None) -> str:
    """
    Crea un JWT de acceso con los claims básicos:
    - sub: ID del usuario
    - name: nombre o email del usuario
    - iat: fecha de emisión
    - exp: fecha de expiración
    """
    now = datetime.now(timezone.utc)
    exp = now + (expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES))

    payload: Dict[str, Any] = {
        "sub": str(subject),
        "name": name,
        "iat": int(now.timestamp()),
        "exp": int(exp.timestamp()),
    }

    token = jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
    return token

# ==========================
# Creación de Refresh Token
# ==========================
def generate_refresh_jti() -> str:
    """
    Genera un identificador único (JTI) para el refresh token.
    Este JTI se guarda en la BD con hash y se devuelve al cliente.
    """
    return secrets.token_urlsafe(32)

# ==========================
# Decodificación de JWT
# ==========================
def decode_token(token: str) -> Dict[str, Any]:
    """
    Decodifica y valida un JWT usando la clave secreta.
    Lanza excepciones si el token es inválido o expirado.
    """
    return jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])

# ==========================
# Seguridad con FastAPI
# ==========================

# Configuración para leer el token del header Authorization
# El cliente debe enviar: Authorization: Bearer <token>
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

# Dependencia para obtener sesión de BD
async def get_db():
    async with AsyncSessionLocal() as session:
        yield session

# ==========================
# Obtener usuario actual
# ==========================
async def get_current_user(
    token: str = Depends(api_key_scheme),
    db: AsyncSession = Depends(get_db)
):
    if token.startswith("Bearer "):
        token = token[7:]
    """
    Decodifica el JWT y devuelve el usuario actual desde la BD.
    - Verifica que el token sea válido
    - Busca el usuario en la tabla account
    - Devuelve un dict con datos básicos del usuario
    """
    try:
        payload = decode_token(token)
        account_id: str = payload.get("sub")
        if account_id is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token inválido")
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token expirado")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token inválido")
    
    # Buscar usuario en la BD
    account = await crud_auth.get_account_by_id(db, int(jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])["sub"]))
    if not account:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Usuario no encontrado")

    return account

