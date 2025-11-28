
#app/schemas/complaint.py
# Esquemas Pydantic para validar inputs/outputs de los endpoints de denuncias
from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import date
# Esquema de entrada de registro del denununciante después de rellenar el formulario
class RegisterDenuncia(BaseModel):
    correo_electronico: EmailStr = Field(..., description="Correo electrónico válido")
    nombre: str = Field(..., max_length=200, description="Nombre del denunciante")
    apellido_paterno: str = Field(..., max_length=100, description="Apellido paterno del denunciante")
    apellido_materno: Optional[str] = Field(None, max_length=100, description="Apellido materno del denunciante")
    curp: str = Field(..., max_length=18, description="CURP del denunciante")
    fecha_nacimiento: date = Field(..., description="Fecha de nacimiento del denunciante")
    municipio: str = Field(..., max_length=100, description="Municipio de Quintana Roo")
    fecha_hechos: date = Field(..., description="Fecha de los hechos denunciados")
    tipo_violencia: str = Field(..., max_length=100, description="Tipo de violencia denunciada")
    descripcion_hechos: str = Field(..., description="Descripción detallada de los hechos")

class RegisterDenunciaOut(BaseModel):
    folio: str = Field(..., max_length=5, description="Folio asignado al denunciante")