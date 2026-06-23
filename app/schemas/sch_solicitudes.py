from pydantic import BaseModel, Field, field_validator
from typing import Optional


class SolicitudIn(BaseModel):
    # Solicitante / negocio
    numero_documento: str = Field(min_length=8, max_length=8)
    nombres: str = ""
    apellidos: str = ""
    telefono: Optional[str] = None
    tipo_negocio: Optional[str] = None
    nombre_negocio: Optional[str] = None
    ingresos_estimados: Optional[float] = Field(default=None, ge=0)
    # Condiciones
    monto_solicitado: float = Field(gt=0, le=300000)
    plazo_meses: int = Field(ge=1, le=72)
    moneda: str = Field(default="PEN", pattern="^PEN$")
    tipo_cuota: str = Field(default="mensual", pattern="^(mensual|quincenal|semanal)$")
    garantia: str = Field(default="sin_garantia", max_length=40)
    destino_credito: Optional[str] = None
    cuota_estimada: Optional[float] = Field(default=None, ge=0)
    tea_referencial: Optional[float] = Field(default=None, ge=0, le=200)
    firma_cliente_base64: Optional[str] = None

    @field_validator("numero_documento")
    @classmethod
    def dni_valido(cls, value: str) -> str:
        if not value.isdigit():
            raise ValueError("El DNI debe tener 8 digitos")
        return value


class SolicitudCreada(BaseModel):
    id: str
    numero_expediente: str
    estado: str


class SolicitudResumen(BaseModel):
    id: str
    numero_expediente: str
    cliente_nombre: str
    monto_solicitado: float
    monto_aprobado: float
    estado: str
    created_at: Optional[str] = None
