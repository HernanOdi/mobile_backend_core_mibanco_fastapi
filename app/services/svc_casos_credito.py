from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from math import pow


@dataclass(frozen=True)
class CasoCredito:
    caso: int
    dni: str
    nombres: str
    apellidos: str
    telefono: str
    negocio: str
    tipo_negocio: str
    antiguedad_meses: int
    ingresos: Decimal
    gastos: Decimal
    monto: Decimal
    plazo: int
    tea: Decimal
    garantia: str
    destino: str
    cuota_referencia: Decimal
    prioridad: str
    lat: Decimal
    lng: Decimal
    decision: str
    monto_aprobado: Decimal
    desembolso: date | None
    dia_pago: int | None
    motivo: str | None = None


Q = Decimal("0.01")


CASOS: dict[str, CasoCredito] = {
    c.dni: c
    for c in [
        CasoCredito(1, "40118120", "Anaximandro", "Quispe", "964110201", "Bodega Don Anaxi", "bodega", 48, Decimal("2200"), Decimal("900"), Decimal("1000"), 12, Decimal("43.92"), "sin_garantia", "Capital de trabajo: compra de mercaderia", Decimal("100.95"), "normal", Decimal("-12.0581"), Decimal("-75.2027"), "APROBADO", Decimal("1000"), date(2026, 2, 2), 3),
        CasoCredito(2, "41223341", "Eulalia", "Mamani", "964110202", "Picanteria La Eulalia", "restaurante", 36, Decimal("3000"), Decimal("1400"), Decimal("3000"), 12, Decimal("40.92"), "sin_garantia", "Compra de cocina industrial", Decimal("299.59"), "media", Decimal("-12.0921"), Decimal("-75.2105"), "APROBADO", Decimal("3000"), date(2026, 2, 5), 5),
        CasoCredito(3, "42330336", "Teofilo", "Huaman", "964110203", "Maderas Huaman", "carpinteria", 60, Decimal("4200"), Decimal("1800"), Decimal("5000"), 18, Decimal("43.92"), "sin_garantia", "Maquinaria: sierra y cepillo", Decimal("366.02"), "media", Decimal("-12.0496"), Decimal("-75.2486"), "APROBADO", Decimal("5000"), date(2026, 2, 10), 10),
        CasoCredito(4, "43440349", "Casandra", "Flores", "964110204", "Distribuidora Casandra", "abarrotes", 84, Decimal("7000"), Decimal("2600"), Decimal("8000"), 6, Decimal("43.92"), "sin_garantia", "Reposicion de stock por campana", Decimal("1480.73"), "alta", Decimal("-12.0651"), Decimal("-75.2049"), "APROBADO", Decimal("8000"), date(2026, 2, 15), 15),
        CasoCredito(5, "40556071", "Demostenes", "Rojas", "964110205", "Ferreteria El Constructor", "ferreteria", 30, Decimal("5200"), Decimal("2100"), Decimal("10000"), 12, Decimal("43.92"), "hipotecaria", "Ampliacion de local", Decimal("1009.46"), "alta", Decimal("-12.0188"), Decimal("-75.2271"), "APROBADO", Decimal("10000"), date(2026, 3, 1), 3),
        CasoCredito(6, "41669066", "Hipatia", "Condori", "964110206", "Confecciones Hipatia", "textil", 54, Decimal("6800"), Decimal("2900"), Decimal("12000"), 24, Decimal("40.92"), "hipotecaria", "Compra de maquinas remalladoras", Decimal("700.94"), "media", Decimal("-12.0612"), Decimal("-75.2118"), "APROBADO", Decimal("12000"), date(2026, 3, 5), 5),
        CasoCredito(7, "43773379", "Anibal", "Vargas", "964110207", "Transportes Anibal", "transporte", 42, Decimal("9500"), Decimal("4200"), Decimal("15000"), 18, Decimal("43.92"), "vehicular", "Cuota inicial de vehiculo de carga", Decimal("1098.07"), "alta", Decimal("-11.9182"), Decimal("-75.3142"), "APROBADO", Decimal("15000"), date(2026, 3, 10), 10),
        CasoCredito(8, "40886086", "Penelope", "Apaza", "964110208", "Granja Penelope", "avicola", 72, Decimal("8800"), Decimal("3600"), Decimal("18000"), 24, Decimal("43.92"), "hipotecaria", "Ampliacion de galpon", Decimal("1072.10"), "alta", Decimal("-12.1581"), Decimal("-75.1762"), "APROBADO", Decimal("18000"), date(2026, 3, 15), 15),
        CasoCredito(9, "41990091", "Heraclito", "Ccahua", "964110209", "Importaciones Heraclito", "comercio", 96, Decimal("12000"), Decimal("5000"), Decimal("20000"), 36, Decimal("43.92"), "hipotecaria", "Capital para nueva sucursal", Decimal("927.12"), "alta", Decimal("-12.0668"), Decimal("-75.2103"), "APROBADO", Decimal("20000"), date(2026, 4, 2), 3),
        CasoCredito(10, "43003039", "Cleopatra", "Soto", "964110210", "Botica Cleopatra", "farmacia", 66, Decimal("11000"), Decimal("4400"), Decimal("25000"), 24, Decimal("40.92"), "hipotecaria", "Equipamiento y stock farmaceutico", Decimal("1460.29"), "alta", Decimal("-12.0560"), Decimal("-75.2870"), "APROBADO", Decimal("25000"), date(2026, 4, 5), 5),
        CasoCredito(11, "40110010", "Esquilo", "Ramos", "964110211", "Minimarket Esquilo", "bodega", 24, Decimal("1900"), Decimal("800"), Decimal("2000"), 12, Decimal("43.92"), "sin_garantia", "Compra de congeladora", Decimal("201.89"), "normal", Decimal("-12.1339"), Decimal("-75.2090"), "APROBADO", Decimal("2000"), date(2026, 4, 10), 10),
        CasoCredito(12, "41226021", "Ariadna", "Quispe", "964110212", "Estilos Ariadna", "peluqueria", 40, Decimal("3300"), Decimal("1300"), Decimal("4000"), 18, Decimal("43.92"), "sin_garantia", "Mobiliario y equipos de salon", Decimal("292.82"), "media", Decimal("-12.0573"), Decimal("-75.2161"), "APROBADO", Decimal("4000"), date(2026, 4, 15), 15),
        CasoCredito(13, "43336033", "Sofocles", "Huanca", "964110213", "Panaderia Sofocles", "panaderia", 58, Decimal("5600"), Decimal("2300"), Decimal("6000"), 12, Decimal("40.92"), "sin_garantia", "Horno rotativo", Decimal("599.17"), "media", Decimal("-12.0228"), Decimal("-75.3134"), "APROBADO", Decimal("6000"), date(2026, 5, 2), 3),
        CasoCredito(14, "40550055", "Casiopea", "Torres", "964110214", "Taller Casiopea", "mecanica", 50, Decimal("7400"), Decimal("3000"), Decimal("7500"), 6, Decimal("43.92"), "sin_garantia", "Herramienta neumatica", Decimal("1388.18"), "media", Decimal("-12.0512"), Decimal("-75.2451"), "APROBADO", Decimal("7500"), date(2026, 5, 5), 5),
        CasoCredito(15, "41669166", "Aristofanes", "Cruz", "964110215", "Insumos Aristofanes", "agropecuario", 78, Decimal("8200"), Decimal("3300"), Decimal("9000"), 24, Decimal("43.92"), "hipotecaria", "Capital para campana agricola", Decimal("536.05"), "alta", Decimal("-11.9760"), Decimal("-75.3361"), "APROBADO", Decimal("9000"), date(2026, 5, 10), 10),
        CasoCredito(16, "43880088", "Calipso", "Mendoza", "964110216", "Calzados Calipso", "calzado", 62, Decimal("7900"), Decimal("3100"), Decimal("11000"), 18, Decimal("40.92"), "hipotecaria", "Compra de cuero y maquinaria", Decimal("793.03"), "media", Decimal("-12.0689"), Decimal("-75.2055"), "APROBADO", Decimal("11000"), date(2026, 5, 15), 15),
        CasoCredito(17, "40119019", "Demetrio", "Quispe", "964110217", "Mayorista Demetrio", "comercio", 90, Decimal("11500"), Decimal("4700"), Decimal("13500"), 12, Decimal("43.92"), "hipotecaria", "Reposicion de inventario mayorista", Decimal("1362.77"), "alta", Decimal("-11.7752"), Decimal("-75.4995"), "APROBADO", Decimal("13500"), date(2026, 6, 2), 3),
        CasoCredito(18, "41226126", "Antigona", "Flores", "964110218", "Recreo Antigona", "restaurante", 70, Decimal("9200"), Decimal("3900"), Decimal("16000"), 36, Decimal("43.92"), "hipotecaria", "Ampliacion y remodelacion", Decimal("741.70"), "alta", Decimal("-11.9201"), Decimal("-75.3110"), "APROBADO", Decimal("16000"), date(2026, 6, 5), 5),
        CasoCredito(19, "43339033", "Pitagoras", "Rojas", "964110219", "Ferreteria Pitagoras", "ferreteria", 100, Decimal("13000"), Decimal("5200"), Decimal("17000"), 24, Decimal("40.92"), "hipotecaria", "Compra de stock estructural", Decimal("993.00"), "alta", Decimal("-12.0599"), Decimal("-75.2143"), "APROBADO", Decimal("17000"), date(2026, 6, 10), 10),
        CasoCredito(20, "40556056", "Berenice", "Apaza", "964110220", "Tejidos Berenice", "textil", 46, Decimal("8600"), Decimal("3500"), Decimal("19000"), 18, Decimal("43.92"), "hipotecaria", "Maquinaria de tejido plano", Decimal("1390.89"), "alta", Decimal("-11.9871"), Decimal("-75.2899"), "APROBADO", Decimal("19000"), date(2026, 6, 15), 15),
        CasoCredito(21, "43889089", "Anaxagoras", "Huaman", "964110221", "Carga Anaxagoras", "transporte", 84, Decimal("14000"), Decimal("5800"), Decimal("22000"), 36, Decimal("43.92"), "vehicular", "Cuota inicial de camion", Decimal("1019.83"), "alta", Decimal("-12.0644"), Decimal("-75.2088"), "APROBADO", Decimal("22000"), date(2026, 7, 2), 3),
        CasoCredito(22, "41003001", "Climene", "Vargas", "964110222", "Avicola Climene", "avicola", 76, Decimal("13500"), Decimal("5500"), Decimal("24000"), 24, Decimal("40.92"), "hipotecaria", "Equipamiento de planta", Decimal("1401.88"), "alta", Decimal("-12.1560"), Decimal("-75.1790"), "APROBADO", Decimal("24000"), date(2026, 7, 5), 5),
        CasoCredito(23, "40115011", "Epaminondas", "Soto", "964110223", "Bodega Epaminondas", "bodega", 28, Decimal("2600"), Decimal("1000"), Decimal("1500"), 6, Decimal("43.92"), "sin_garantia", "Compra de vitrinas", Decimal("277.64"), "normal", Decimal("-12.1701"), Decimal("-75.1611"), "APROBADO", Decimal("1500"), date(2026, 7, 10), 10),
        CasoCredito(24, "41336036", "Lisistrata", "Ramos", "964110224", "Variedades Lisistrata", "comercio", 52, Decimal("4100"), Decimal("1700"), Decimal("3500"), 12, Decimal("43.92"), "sin_garantia", "Capital de trabajo", Decimal("353.31"), "media", Decimal("-12.0633"), Decimal("-75.2071"), "APROBADO", Decimal("3500"), date(2026, 7, 15), 15),
        CasoCredito(25, "41552052", "Filoctetes", "Cruz", "964110225", "Cevicheria Filoctetes", "restaurante", 18, Decimal("3800"), Decimal("2200"), Decimal("11000"), 18, Decimal("40.92"), "sin_garantia", "Ampliacion de local nuevo", Decimal("793.03"), "media", Decimal("-12.0930"), Decimal("-75.2090"), "CONDICIONADO", Decimal("7000"), date(2026, 8, 2), 3, "Antiguedad del negocio menor a 24 meses y carga de gastos alta."),
        CasoCredito(26, "41888088", "Calirroe", "Mendoza", "964110226", "Calzados Calirroe", "calzado", 34, Decimal("5000"), Decimal("2600"), Decimal("16000"), 24, Decimal("43.92"), "hipotecaria", "Maquinaria de mayor capacidad", Decimal("952.98"), "media", Decimal("-12.0588"), Decimal("-75.2129"), "CONDICIONADO", Decimal("10000"), date(2026, 8, 5), 5, "Calificacion CPP con mora reciente: monto reducido con seguimiento."),
        CasoCredito(27, "42220022", "Tucidides", "Quispe", "964110227", "Ferreteria Tucidides", "ferreteria", 40, Decimal("6200"), Decimal("2900"), Decimal("20000"), 24, Decimal("40.92"), "hipotecaria", "Compra de stock y montacarga", Decimal("1168.23"), "alta", Decimal("-11.9176"), Decimal("-75.3155"), "CONDICIONADO", Decimal("14000"), date(2026, 8, 10), 10, "Endeudamiento externo y relacion monto/ingreso ajustada."),
        CasoCredito(28, "43337037", "Aquiles", "Mamani", "964110228", "Comercial Aquiles", "comercio", 60, Decimal("9000"), Decimal("3600"), Decimal("15000"), 24, Decimal("43.92"), "hipotecaria", "Capital de trabajo", Decimal("893.42"), "alta", Decimal("-12.0657"), Decimal("-75.2099"), "RECHAZADO", Decimal("0"), None, None, "Registrado en lista de inhabilitados del sistema financiero."),
        CasoCredito(29, "41884084", "Medea", "Apaza", "964110229", "Bodega Medea", "bodega", 22, Decimal("1800"), Decimal("1100"), Decimal("14000"), 18, Decimal("43.92"), "sin_garantia", "Compra de camioneta para reparto", Decimal("1024.87"), "media", Decimal("-12.0489"), Decimal("-75.2470"), "RECHAZADO", Decimal("0"), None, None, "El monto solicitado supera ampliamente la capacidad de pago estimada."),
        CasoCredito(30, "43334034", "Esquines", "Rojas", "964110230", "Fletes Esquines", "transporte", 30, Decimal("7000"), Decimal("3200"), Decimal("30000"), 24, Decimal("43.92"), "vehicular", "Compra de unidad de transporte", Decimal("1786.83"), "alta", Decimal("-11.7740"), Decimal("-75.5010"), "RECHAZADO", Decimal("0"), None, None, "Calificacion SBS DUDOSO con 95 dias de mora vigente."),
    ]
}


def get_caso(dni: str | None) -> CasoCredito | None:
    return CASOS.get(dni or "")


def cuota_francesa(monto: Decimal, plazo: int, tea: Decimal) -> Decimal:
    tem = Decimal(str(pow(1 + (float(tea) / 100), 1 / 12) - 1))
    cuota = monto * (tem * ((1 + tem) ** plazo)) / (((1 + tem) ** plazo) - 1)
    return cuota.quantize(Q, rounding=ROUND_HALF_UP)


def cronograma_frances(monto: Decimal, plazo: int, tea: Decimal, desembolso: date, dia_pago: int) -> list[dict]:
    tem = Decimal(str(pow(1 + (float(tea) / 100), 1 / 12) - 1))
    cuota = cuota_francesa(monto, plazo, tea)
    saldo = monto
    rows = []
    month = desembolso.month
    year = desembolso.year
    for nro in range(1, plazo + 1):
        month += 1
        if month > 12:
            month = 1
            year += 1
        interes = (saldo * tem).quantize(Q, rounding=ROUND_HALF_UP)
        capital = (cuota - interes).quantize(Q, rounding=ROUND_HALF_UP)
        if nro == plazo:
            capital = saldo
            cuota_final = (capital + interes).quantize(Q, rounding=ROUND_HALF_UP)
            saldo = Decimal("0.00")
        else:
            cuota_final = cuota
            saldo = (saldo - capital).quantize(Q, rounding=ROUND_HALF_UP)
        rows.append(
            {
                "nro": nro,
                "fecha": date(year, month, dia_pago),
                "cuota": cuota_final,
                "capital": capital,
                "interes": interes,
                "saldo": saldo,
            }
        )
    return rows
