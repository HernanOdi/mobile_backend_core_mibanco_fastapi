"""Schemas Pydantic del lado app de clientes."""
from datetime import date, datetime
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field, field_validator


# ── Autenticación ──────────────────────────────────────────────
class LoginClienteIn(BaseModel):
    numero_documento: str = Field(min_length=8, max_length=8)   # DNI (= usuarios_cliente.username)
    password: str = Field(min_length=4, max_length=64)

    @field_validator("numero_documento")
    @classmethod
    def dni_valido(cls, value: str) -> str:
        if not value.isdigit():
            raise ValueError("El DNI debe tener 8 digitos")
        return value


class ClienteOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    cod_cliente: str | None = None
    numero_documento: str
    nombres: str
    apellidos: str
    email: str | None = None
    telefono: str | None = None


class TokenClienteOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    cliente: ClienteOut


# ── Productos ──────────────────────────────────────────────────
class CuentaAhorroOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    cod_cuenta_ahorro: str
    tipo_cuenta: str | None = None
    moneda: str | None = None
    saldo_capital: float | None = None
    saldo_interes: float | None = None
    tea: float | None = None
    estado: str | None = None


class CreditoOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    cod_cuenta_credito: str
    producto: str | None = None
    monto_desembolsado: float | None = None
    saldo_capital: float | None = None
    saldo_total: float | None = None
    dias_mora: int = 0
    calificacion_interna: str | None = None
    estado: str | None = None
    fecha_desembolso: date | None = None
    tea: float | None = None
    cuotas_total: int | None = None
    cuotas_pagadas: int | None = None


class CuotaOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    cod_cuenta_credito: str
    nro_cuota: int
    fecha_vencimiento: date
    monto_cuota: float | None = None
    monto_capital: float | None = None
    monto_interes: float | None = None
    saldo: float | None = None
    estado_cuota: str | None = None
    fecha_pago: date | None = None


class MovimientoOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    cod_operacion: str
    cod_cuenta: str | None = None
    tipo: str | None = None      # DEB / CRE / TRF
    concepto: str | None = None
    canal: str | None = None
    monto: float
    moneda: str | None = None
    fecha_operacion: datetime


class TarjetaOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    numero_enmascarado: str
    marca: str | None = None
    linea_credito: float | None = None
    saldo_utilizado: float | None = None
    fecha_corte: date | None = None
    fecha_pago: date | None = None
    estado: str | None = None


class NotificacionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    titulo: str
    cuerpo: str | None = None
    tipo: str | None = None
    leida: bool = False
    created_at: datetime


# ── Originacion desde App Clientes ─────────────────────────────
class SolicitudClienteIn(BaseModel):
    producto_tarifario: str = Field(default="CAPITAL_TRABAJO", max_length=40)
    monto_solicitado: float = Field(gt=0, le=300000)
    plazo_meses: int = Field(ge=1, le=72)
    tea_referencial: float = Field(default=43.92, ge=0, le=200)
    con_seguro_desgravamen: bool = False
    garantia: str = Field(default="sin_garantia", max_length=40)
    destino_credito: str = Field(min_length=3, max_length=200)
    tipo_negocio: str | None = None
    nombre_negocio: str | None = None
    ingresos_estimados: float | None = Field(default=None, ge=0)
    gastos_mensuales: float | None = Field(default=None, ge=0)
    antiguedad_negocio_meses: int | None = Field(default=None, ge=0)


class SolicitudClienteOut(BaseModel):
    id: str
    numero_expediente: str
    estado: str


# ── Operaciones iniciadas por el cliente ───────────────────────
class OperacionIn(BaseModel):
    cod_cuenta_origen: str = Field(min_length=6, max_length=30)
    cod_cuenta_destino: str | None = None
    tipo: str = Field(pattern="^(pago_cuota|transferencia|recarga)$")
    monto: float = Field(gt=0, le=50000)
    moneda: str = Field(default="PEN", pattern="^PEN$")


class OperacionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    cod_cuenta_origen: str | None = None
    cod_cuenta_destino: str | None = None
    tipo: str | None = None
    monto: float
    moneda: str | None = None
    estado: str
    created_at: datetime
