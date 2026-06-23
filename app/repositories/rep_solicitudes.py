import json
import uuid
from datetime import date, datetime, timezone
from decimal import Decimal
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.core.cfg_security import hash_password
from app.services.svc_casos_credito import get_caso, cuota_francesa
from app.services.svc_tarifario import validar_credito


def _upsert_cliente(db: Session, d: dict) -> str:
    """Devuelve el cliente_id; lo crea si no existe (por numero_documento)."""
    caso = get_caso(d.get("numero_documento"))
    row = db.execute(
        text("SELECT id FROM clientes WHERE numero_documento = :doc"),
        {"doc": d["numero_documento"]},
    ).first()
    if row:
        db.execute(
            text(
                """
                UPDATE clientes
                SET nombres=COALESCE(:nom, nombres),
                    apellidos=COALESCE(:ape, apellidos),
                    telefono=COALESCE(:tel, telefono),
                    tipo_negocio=COALESCE(:tn, tipo_negocio),
                    nombre_negocio=COALESCE(:nn, nombre_negocio),
                    antiguedad_negocio_meses=COALESCE(:ant, antiguedad_negocio_meses),
                    ingresos_estimados=COALESCE(:ing, ingresos_estimados),
                    lat=COALESCE(:lat, lat),
                    lng=COALESCE(:lng, lng),
                    updated_at=now()
                WHERE id=:id
                """
            ),
            {
                "id": row[0],
                "nom": d.get("nombres") or (caso.nombres if caso else None),
                "ape": d.get("apellidos") or (caso.apellidos if caso else None),
                "tel": d.get("telefono") or (caso.telefono if caso else None),
                "tn": d.get("tipo_negocio") or (caso.tipo_negocio if caso else None),
                "nn": d.get("nombre_negocio") or (caso.negocio if caso else None),
                "ant": d.get("antiguedad_negocio_meses") or (caso.antiguedad_meses if caso else None),
                "ing": d.get("ingresos_estimados") or (caso.ingresos if caso else None),
                "lat": d.get("lat") or (caso.lat if caso else None),
                "lng": d.get("lng") or (caso.lng if caso else None),
            },
        )
        return str(row[0])
    cid = str(uuid.uuid4())
    db.execute(
        text(
            """INSERT INTO clientes (id, numero_documento, nombres, apellidos,
                   telefono, tipo_negocio, nombre_negocio, antiguedad_negocio_meses,
                   ingresos_estimados, lat, lng, es_prospecto)
               VALUES (:id,:doc,:nom,:ape,:tel,:tn,:nn,:ant,:ing,:lat,:lng,TRUE)"""
        ),
        {
            "id": cid,
            "doc": d["numero_documento"],
            "nom": d.get("nombres") or (caso.nombres if caso else ""),
            "ape": d.get("apellidos") or (caso.apellidos if caso else ""),
            "tel": d.get("telefono") or (caso.telefono if caso else None),
            "tn": d.get("tipo_negocio") or (caso.tipo_negocio if caso else None),
            "nn": d.get("nombre_negocio") or (caso.negocio if caso else None),
            "ant": d.get("antiguedad_negocio_meses") or (caso.antiguedad_meses if caso else None),
            "ing": d.get("ingresos_estimados") or (caso.ingresos if caso else None),
            "lat": d.get("lat") or (caso.lat if caso else None),
            "lng": d.get("lng") or (caso.lng if caso else None),
        },
    )
    return cid


def _ensure_usuario_cliente(db: Session, cliente_id: str, numero_documento: str) -> None:
    exists = db.execute(
        text("SELECT 1 FROM usuarios_cliente WHERE cliente_id=:cid OR username=:dni"),
        {"cid": cliente_id, "dni": numero_documento},
    ).first()
    if exists:
        return
    db.execute(
        text(
            """INSERT INTO usuarios_cliente (cliente_id, username, password_hash, activo)
               VALUES (:cid, :dni, :hash, TRUE)"""
        ),
        {"cid": cliente_id, "dni": numero_documento, "hash": hash_password("1234")},
    )


def crear(db: Session, asesor_id: str, agencia_id: str | None, d: dict) -> dict:
    """Crea una solicitud de credito (M5 / HU-17)."""
    return _crear_solicitud(db, asesor_id, agencia_id, d, canal="asesor")


def crear_desde_cliente(db: Session, cliente_id: str, d: dict) -> dict:
    asesor = db.execute(
        text(
            """SELECT id, agencia_id FROM asesores
               WHERE activo IS TRUE
               ORDER BY CASE WHEN codigo_empleado='0001' THEN 0 ELSE 1 END, codigo_empleado
               LIMIT 1"""
        )
    ).mappings().first()
    if not asesor:
        raise RuntimeError("No hay asesores activos para asignar la solicitud")
    d = dict(d)
    cliente = db.execute(
        text("SELECT numero_documento, nombres, apellidos, telefono FROM clientes WHERE id=:id"),
        {"id": cliente_id},
    ).mappings().first()
    if not cliente:
        raise RuntimeError("Cliente no encontrado")
    d.setdefault("numero_documento", cliente["numero_documento"])
    d.setdefault("nombres", cliente["nombres"])
    d.setdefault("apellidos", cliente["apellidos"])
    d.setdefault("telefono", cliente["telefono"])
    caso = get_caso(d["numero_documento"])
    if caso:
        d.setdefault("tipo_negocio", caso.tipo_negocio)
        d.setdefault("nombre_negocio", caso.negocio)
        d.setdefault("ingresos_estimados", float(caso.ingresos))
        d.setdefault("gastos_mensuales", float(caso.gastos))
        d.setdefault("antiguedad_negocio_meses", caso.antiguedad_meses)
        d.setdefault("lat", float(caso.lat))
        d.setdefault("lng", float(caso.lng))
    return _crear_solicitud(db, str(asesor["id"]), str(asesor["agencia_id"]), d, canal="cliente")


def _crear_solicitud(db: Session, asesor_id: str, agencia_id: str | None, d: dict, canal: str) -> dict:
    """Crea una solicitud de credito y la asigna al flujo movil."""
    cliente_id = _upsert_cliente(db, d)
    _ensure_usuario_cliente(db, cliente_id, d["numero_documento"])
    caso = get_caso(d["numero_documento"])
    sol_id = str(uuid.uuid4())
    expediente = "EXP-" + sol_id.replace("-", "")[:8].upper()
    tea = d.get("tea_referencial") or (float(caso.tea) if caso else 43.92)
    validar_credito(
        d.get("producto_tarifario"),
        Decimal(str(d["monto_solicitado"])),
        int(d["plazo_meses"]),
        Decimal(str(tea)),
    )
    cuota = d.get("cuota_estimada")
    if cuota is None:
        cuota = float(cuota_francesa(
            monto=Decimal(str(d["monto_solicitado"])),
            plazo=int(d["plazo_meses"]),
            tea=Decimal(str(tea)),
        ))
    db.execute(
        text(
            """INSERT INTO solicitudes_credito
                 (id, numero_expediente, asesor_id, cliente_id, agencia_id,
                  canal, tipo_negocio, nombre_negocio, ingresos_estimados,
                  gastos_mensuales, antiguedad_negocio_meses,
                  monto_solicitado, plazo_meses, moneda, tipo_cuota, garantia,
                  destino_credito, cuota_estimada, tea_referencial,
                  firma_cliente_base64, estado)
               VALUES
                 (:id,:exp,:asesor,:cli,:ag,:canal,:tn,:nn,:ing,:gastos,:ant,
                  :monto,:plazo,:mon,:tc,:gar,:dest,:cuota,:tea,:firma,'enviado')"""
        ),
        {
            "id": sol_id,
            "exp": expediente,
            "asesor": asesor_id,
            "cli": cliente_id,
            "ag": agencia_id,
            "canal": canal,
            "tn": d.get("tipo_negocio"),
            "nn": d.get("nombre_negocio"),
            "ing": d.get("ingresos_estimados"),
            "gastos": d.get("gastos_mensuales"),
            "ant": d.get("antiguedad_negocio_meses"),
            "monto": d["monto_solicitado"],
            "plazo": d["plazo_meses"],
            "mon": d.get("moneda", "PEN"),
            "tc": d.get("tipo_cuota", "mensual"),
            "gar": d.get("garantia", "sin_garantia"),
            "dest": d.get("destino_credito"),
            "cuota": cuota,
            "tea": tea,
            "firma": d.get("firma_cliente_base64"),
        },
    )

    if canal == "cliente":
        _asignar_cartera_cliente(db, asesor_id, agencia_id, cliente_id, d, caso)

    # Encola para promover al nucleo bancario (puente sync_outbox -> core).
    payload = {
        "numero_documento": d["numero_documento"],
        "nombres": d.get("nombres", ""),
        "apellidos": d.get("apellidos", ""),
        "monto_solicitado": float(d["monto_solicitado"]),
        "plazo_meses": int(d["plazo_meses"]),
        "numero_expediente": expediente,
    }
    db.execute(
        text(
            """INSERT INTO sync_outbox (id, entidad, entidad_id, operacion, payload, estado)
               VALUES (:id, 'solicitudes_credito', :eid, 'create', CAST(:payload AS jsonb), 'pendiente')"""
        ),
        {
            "id": str(uuid.uuid4()),
            "eid": sol_id,
            "payload": json.dumps(payload),
        },
    )
    db.commit()
    return {"id": sol_id, "numero_expediente": expediente, "estado": "enviado"}


def _asignar_cartera_cliente(db: Session, asesor_id: str, agencia_id: str | None, cliente_id: str, d: dict, caso) -> None:
    prioridad = (caso.prioridad if caso else d.get("prioridad", "media")) or "media"
    score = {"alta": 90, "media": 70, "normal": 50}.get(prioridad, 50)
    db.execute(
        text(
            """
            INSERT INTO cartera_diaria (
                asesor_id, cliente_id, agencia_id, fecha_asignacion, tipo_gestion,
                prioridad, score_prioridad, monto_credito, estado_visita
            )
            VALUES (
                :asesor, :cliente, :agencia, :fecha, 'NUEVA_SOLICITUD',
                :prioridad, :score, :monto, 'pendiente'
            )
            ON CONFLICT (asesor_id, cliente_id, fecha_asignacion)
            DO UPDATE SET tipo_gestion='NUEVA_SOLICITUD',
                          prioridad=EXCLUDED.prioridad,
                          score_prioridad=EXCLUDED.score_prioridad,
                          monto_credito=EXCLUDED.monto_credito
            """
        ),
        {
            "asesor": asesor_id,
            "cliente": cliente_id,
            "agencia": agencia_id,
            "fecha": date.today(),
            "prioridad": prioridad,
            "score": score,
            "monto": d["monto_solicitado"],
        },
    )


def agregar_nota(db: Session, solicitud_id: str, asesor_id: str, contenido: str) -> dict:
    """Agrega una nota interna a una solicitud (RF-72)."""
    nid = str(uuid.uuid4())
    db.execute(
        text(
            """INSERT INTO solicitudes_notas_internas
                 (id, solicitud_id, asesor_id, contenido)
               VALUES (:id,:sol,:asesor,:cont)"""
        ),
        {"id": nid, "sol": solicitud_id, "asesor": asesor_id, "cont": contenido[:500]},
    )
    db.commit()
    return {"id": nid}


def listar_notas(db: Session, solicitud_id: str) -> list[dict]:
    """Notas internas de una solicitud, recientes primero (RF-72)."""
    rows = db.execute(
        text(
            """SELECT contenido, created_at
               FROM solicitudes_notas_internas
               WHERE solicitud_id = :sol
               ORDER BY created_at DESC"""
        ),
        {"sol": solicitud_id},
    ).mappings().all()
    return [
        {
            "contenido": r["contenido"],
            "created_at": r["created_at"].isoformat() if r["created_at"] else None,
        }
        for r in rows
    ]


def listar(db: Session, asesor_id: str) -> list[dict]:
    """Solicitudes del asesor en el mes actual (HU-20), recientes primero."""
    rows = db.execute(
        text(
            """
            SELECT s.id, s.numero_expediente, s.monto_solicitado, s.monto_aprobado,
                   s.estado, s.created_at, c.nombres, c.apellidos
            FROM solicitudes_credito s
            JOIN clientes c ON c.id = s.cliente_id
            WHERE s.asesor_id = :asesor
              AND date_trunc('month', s.created_at) = date_trunc('month', now())
            ORDER BY s.created_at DESC
            """
        ),
        {"asesor": asesor_id},
    ).mappings().all()
    return [
        {
            "id": str(r["id"]),
            "numero_expediente": r["numero_expediente"],
            "cliente_nombre": f"{r['nombres']} {r['apellidos']}",
            "monto_solicitado": float(r["monto_solicitado"] or 0),
            "monto_aprobado": float(r["monto_aprobado"] or 0),
            "estado": r["estado"],
            "created_at": r["created_at"].isoformat() if r["created_at"] else None,
        }
        for r in rows
    ]
