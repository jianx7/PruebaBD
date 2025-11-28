# app/schemas/auth.py
# Esquemas Pydantic para validar inputs/outputs de los endpoints de autenticación y registro de denunciantes

from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import date

# Esquema de entrada para el registro de un usuario denunciante antes: RegisterDenuncianteIn
class RegisterAccount(BaseModel):
    nombre: str = Field(..., max_length=200, description="Nombre de la cuenta")
    correo_electronico: EmailStr = Field(..., description="Correo electrónico válido")
    contrasena: str = Field(
        ..., 
        min_length=9, 
        description="Contraseña con mínimo 9 caracteres, una mayúscula y un carácter especial"
    )
    confirmar_contrasena: str = Field(
        ..., 
        min_length=9, 
        description="Confirmación de la contraseña"
    )

# Esquema de salida tras el registro exitoso
class RegisterAccountOut(BaseModel):
    account_id: int = Field(..., description="ID de la cuenta creada")
    email: EmailStr = Field(..., description="Correo electrónico registrado")

#  Esquema de entrada para login
class LoginIn(BaseModel):
    correo_electronico: EmailStr = Field(..., description="Correo electrónico del usuario")
    contrasena: str = Field(..., description="Contraseña del usuario")

#  Esquema de salida con tokens tras login exitoso
class TokenResponse(BaseModel):
    access_token: str = Field(..., description="JWT de acceso")
    token_type: str = Field(default="bearer", description="Tipo de token (Bearer)")
    expires_in: int = Field(..., description="Duración del token en segundos")
    refresh_token: str = Field(..., description="Token de refresco (JTI opaco)")

# Esquema de entrada para cambio de contraseña
class ChangePasswordIn(BaseModel):
    contrasena_actual: str = Field(..., description="Contraseña actual del usuario")
    nueva_contrasena: str = Field(..., min_length=9, description="Nueva contraseña")
    confirmar_contrasena: str = Field(..., min_length=9, description="Confirmación de la nueva contraseña")

# Esquema de salida para cambio de contraseña
class ChangePasswordOut(BaseModel):
    message: str = Field(..., description="Mensaje de confirmación")

