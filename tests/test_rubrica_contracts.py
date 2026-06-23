import pytest
from pydantic import ValidationError

from app.schemas.sch_cliente import LoginClienteIn, OperacionIn
from app.schemas.sch_solicitudes import SolicitudIn
from app.services.svc_casos_credito import CASOS, cuota_francesa
from app.services.svc_tarifario import producto, validar_credito, validar_transferencia_app
from decimal import Decimal


def test_login_cliente_requiere_dni_de_8_digitos():
    with pytest.raises(ValidationError):
        LoginClienteIn(numero_documento="123", password="1234")


def test_operacion_cliente_requiere_monto_positivo_y_tipo_permitido():
    op = OperacionIn(
        cod_cuenta_origen="0011-0235-0201436719",
        cod_cuenta_destino="0011-demo",
        tipo="transferencia",
        monto=10,
    )
    assert op.moneda == "PEN"
    with pytest.raises(ValidationError):
        OperacionIn(
            cod_cuenta_origen="0011-0235-0201436719",
            tipo="retiro_libre",
            monto=-1,
        )


def test_solicitud_credito_valida_monto_plazo_y_dni():
    solicitud = SolicitudIn(
        numero_documento="12345678",
        monto_solicitado=5000,
        plazo_meses=12,
    )
    assert solicitud.moneda == "PEN"
    with pytest.raises(ValidationError):
        SolicitudIn(numero_documento="ABC", monto_solicitado=0, plazo_meses=120)


def test_30_casos_tienen_resumen_de_decisiones_esperado():
    decisiones = [c.decision for c in CASOS.values()]
    assert len(CASOS) == 30
    assert decisiones.count("APROBADO") == 24
    assert decisiones.count("CONDICIONADO") == 3
    assert decisiones.count("RECHAZADO") == 3


def test_cuota_francesa_coincide_con_caso_1():
    cuota = cuota_francesa(Decimal("1000"), 12, Decimal("43.92"))
    assert cuota == Decimal("100.95")


def test_tarifario_v222_capital_trabajo_oficial():
    p = producto("CAPITAL_TRABAJO")
    assert p.tea_min == Decimal("16.49")
    assert p.tea_max == Decimal("114.13")
    assert p.monto_min == Decimal("300.00")
    assert p.plazo_max_meses == 24
    validar_credito("CAPITAL_TRABAJO", Decimal("1000"), 12, Decimal("43.92"))


def test_tarifario_rechaza_monto_bajo_y_transferencia_sobre_limite():
    with pytest.raises(ValueError):
        validar_credito("CAPITAL_TRABAJO", Decimal("100"), 12, Decimal("43.92"))
    with pytest.raises(ValueError):
        validar_transferencia_app(Decimal("15000.01"))
