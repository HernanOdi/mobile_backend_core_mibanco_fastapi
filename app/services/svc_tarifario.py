from __future__ import annotations

from dataclasses import asdict, dataclass
from decimal import Decimal


VERSION = "Tarifario General V222"
FECHA_ACTUALIZACION = "2026-06-07"
ITF = Decimal("0.005")  # porcentaje
MORA_TNAM_MN = Decimal("15.9069668")
APP_TRANSFER_TERCEROS_MN_MAX = Decimal("15000.00")
APP_TRANSFER_DIFERIDA_MN_MAX = Decimal("10000.00")


@dataclass(frozen=True)
class ProductoTarifario:
    codigo: str
    nombre: str
    moneda: str
    tea_min: Decimal
    tea_max: Decimal
    monto_min: Decimal
    monto_max: Decimal | None
    plazo_min_meses: int
    plazo_max_meses: int
    destino: str
    vigencia: str


PRODUCTOS_NEGOCIO: dict[str, ProductoTarifario] = {
    "CAPITAL_TRABAJO": ProductoTarifario(
        "CAPITAL_TRABAJO",
        "Capital de trabajo",
        "PEN",
        Decimal("16.49"),
        Decimal("114.13"),
        Decimal("300.00"),
        None,
        1,
        24,
        "Capital de trabajo / Activo fijo o local",
        "2026-06-06",
    ),
    "MAQUINAS_EQUIPOS": ProductoTarifario(
        "MAQUINAS_EQUIPOS",
        "Maquinas y equipos",
        "PEN",
        Decimal("16.21"),
        Decimal("114.13"),
        Decimal("300.00"),
        None,
        3,
        60,
        "Compra y/o reparacion de maquinaria",
        "2026-06-06",
    ),
    "LOCALES_COMERCIALES": ProductoTarifario(
        "LOCALES_COMERCIALES",
        "Locales comerciales",
        "PEN",
        Decimal("16.21"),
        Decimal("114.13"),
        Decimal("1000.00"),
        None,
        3,
        180,
        "Construccion / Remodelacion / Compra-venta de inmueble",
        "2026-06-06",
    ),
    "COMPRA_DEUDA": ProductoTarifario(
        "COMPRA_DEUDA",
        "Compra de deuda",
        "PEN",
        Decimal("17.74"),
        Decimal("114.13"),
        Decimal("300.00"),
        Decimal("120000.00"),
        1,
        48,
        "Mismo destino del credito a trasladar",
        "2026-05-13",
    ),
    "EFECTIVO_ALTOQUE": ProductoTarifario(
        "EFECTIVO_ALTOQUE",
        "Linea de credito efectivo altoque",
        "PEN",
        Decimal("16.21"),
        Decimal("114.13"),
        Decimal("500.00"),
        Decimal("300000.00"),
        3,
        24,
        "Capital de trabajo / Activo fijo / Compra de deuda / Disposiciones mixtas",
        "2026-06-06",
    ),
    "INDEPENDIENTE_SIN_SEGURO": ProductoTarifario(
        "INDEPENDIENTE_SIN_SEGURO",
        "Credito independiente sin seguro de desgravamen",
        "PEN",
        Decimal("25.05"),
        Decimal("114.13"),
        Decimal("300.00"),
        Decimal("100000.00"),
        3,
        36,
        "Capital de trabajo / Activo fijo / Construccion-remodelacion de vivienda",
        "2026-05-01",
    ),
}


def seguro_desgravamen_tasa(plazo_meses: int) -> Decimal:
    tramos = [
        (6, "0.4800000"),
        (12, "0.8115200"),
        (18, "1.0914650"),
        (24, "1.4252530"),
        (30, "1.7512300"),
        (36, "2.1257850"),
        (42, "2.4146700"),
        (48, "2.7894380"),
        (60, "3.2433090"),
        (72, "3.9602790"),
        (84, "4.5702450"),
        (96, "5.1733100"),
        (120, "6.3593550"),
        (144, "7.5193410"),
        (168, "8.6541950"),
        (180, "9.2123520"),
    ]
    for max_plazo, tasa in tramos:
        if plazo_meses <= max_plazo:
            return Decimal(tasa)
    return Decimal("9.2123520")


def tarifario_publico() -> dict:
    return {
        "version": VERSION,
        "fecha_actualizacion": FECHA_ACTUALIZACION,
        "base_calculo_dias": 360,
        "itf_porcentaje": float(ITF),
        "mora_tnam_mn": float(MORA_TNAM_MN),
        "limites_app": {
            "transferencia_terceros_mn_max": float(APP_TRANSFER_TERCEROS_MN_MAX),
            "transferencia_diferida_mn_max": float(APP_TRANSFER_DIFERIDA_MN_MAX),
            "transferencias_app_costo": "Sin costo",
        },
        "productos_negocio": [
            _producto_dict(p) for p in PRODUCTOS_NEGOCIO.values()
        ],
    }


def producto(codigo: str | None) -> ProductoTarifario:
    return PRODUCTOS_NEGOCIO.get(codigo or "CAPITAL_TRABAJO", PRODUCTOS_NEGOCIO["CAPITAL_TRABAJO"])


def validar_credito(codigo_producto: str | None, monto: Decimal, plazo_meses: int, tea: Decimal) -> None:
    p = producto(codigo_producto)
    errores: list[str] = []
    if monto < p.monto_min:
        errores.append(f"Monto minimo para {p.nombre}: S/ {p.monto_min}")
    if p.monto_max is not None and monto > p.monto_max:
        errores.append(f"Monto maximo para {p.nombre}: S/ {p.monto_max}")
    if plazo_meses < p.plazo_min_meses or plazo_meses > p.plazo_max_meses:
        errores.append(f"Plazo permitido para {p.nombre}: {p.plazo_min_meses}-{p.plazo_max_meses} meses")
    if tea < p.tea_min or tea > p.tea_max:
        errores.append(f"TEA permitida para {p.nombre}: {p.tea_min}% - {p.tea_max}%")
    if errores:
        raise ValueError("; ".join(errores))


def validar_transferencia_app(monto: Decimal) -> None:
    if monto > APP_TRANSFER_TERCEROS_MN_MAX:
        raise ValueError(f"Limite por transferencia en App Mibanco Movil: S/ {APP_TRANSFER_TERCEROS_MN_MAX}")


def _producto_dict(p: ProductoTarifario) -> dict:
    d = asdict(p)
    for key in ("tea_min", "tea_max", "monto_min", "monto_max"):
        if d[key] is not None:
            d[key] = float(d[key])
    return d
