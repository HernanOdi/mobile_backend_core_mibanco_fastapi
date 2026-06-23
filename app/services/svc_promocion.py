"""
Puente bd_core_mobile -> bd_core_financiero (nucleo bancario).

Lee la cola sync_outbox (solicitudes creadas en campo) y las PROMUEVE al core:
crea/ubica dcliente y registra dsolicitud (estado "En Evaluacion"). Reutiliza
valores de FK validos del core para no romper la integridad referencial.
"""
from datetime import date, datetime, timezone
from decimal import Decimal
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.cfg_database import SessionLocalCore
from app.services.svc_casos_credito import get_caso, cronograma_frances

# FKs de referencia (existentes en bd_core_financiero):
_PK_CLASE_PERSONA = 3            # Persona Natural con Negocio
_COD_CLASE = "03"
_DES_CLASE = "Persona Natural con Negocio"
_PK_TIPO_DOC = 1                 # DNI
_COD_TIPO_DOC = "01"
_DES_TIPO_DOC = "DNI"
_PK_ESTADO_EVALUACION = 1        # En Evaluacion
_PK_MONEDA = 1                   # PEN
_PK_PRODUCTO = 1
_PK_AGENCIA = 64
_PK_ASESOR = 70


def _upsert_dcliente(core: Session, p: dict) -> int:
    doc = p["numero_documento"]
    row = core.execute(
        text("SELECT pkcliente FROM dcliente WHERE numerodocumentoidentidad = :d"),
        {"d": doc},
    ).first()
    if row:
        return int(row[0])

    nombre = f"{p.get('nombres', '')} {p.get('apellidos', '')}".strip()[:100]
    pk = core.execute(
        text(
            """
            INSERT INTO dcliente
              (codcliente, nomcliente, pkclasepersona, codclasepersona,
               desclasepersona, fechaingresocaja, pktipodocumentoidentidad,
               codtipodocumentoidentidad, destipodocumentoidentidad,
               numerodocumentoidentidad)
            VALUES
              (:cod, :nom, :pkclase, :codclase, :desclase, :fec, :pktipo,
               :codtipo, :destipo, :doc)
            RETURNING pkcliente
            """
        ),
        {
            "cod": ("MOB" + doc)[:12],
            "nom": nombre or "Cliente Movil",
            "pkclase": _PK_CLASE_PERSONA,
            "codclase": _COD_CLASE,
            "desclase": _DES_CLASE,
            "fec": date.today(),
            "pktipo": _PK_TIPO_DOC,
            "codtipo": _COD_TIPO_DOC,
            "destipo": _DES_TIPO_DOC,
            "doc": doc,
        },
    ).scalar()
    return int(pk)


def _insert_dsolicitud(core: Session, pkcliente: int, p: dict, entidad_id: str) -> str:
    cod = ("SOLM" + entidad_id.replace("-", "")[:8]).upper()[:20]
    plazo = int(p.get("plazo_meses", 12))
    core.execute(
        text(
            """
            INSERT INTO dsolicitud
              (codsolicitud, pkcliente, pksolicitudestado, pkmoneda, pkproducto,
               montosolicitudcredito, nrocuotasolicitud, plazosolicitudcredito,
               fechasolicitudcredito, pkagencia, pkasesor)
            VALUES
              (:cod, :cli, :estado, :moneda, :producto, :monto, :cuotas,
               :plazo, :fecha, :agencia, :asesor)
            """
        ),
        {
            "cod": cod,
            "cli": pkcliente,
            "estado": _PK_ESTADO_EVALUACION,
            "moneda": _PK_MONEDA,
            "producto": _PK_PRODUCTO,
            "monto": float(p.get("monto_solicitado", 0)),
            "cuotas": plazo,
            "plazo": plazo,
            "fecha": date.today(),
            "agencia": _PK_AGENCIA,
            "asesor": _PK_ASESOR,
        },
    )
    return cod


def promover(db: Session) -> dict:
    """Procesa la cola sync_outbox pendiente. Devuelve conteos."""
    pendientes = db.execute(
        text(
            """SELECT id, entidad_id, payload FROM sync_outbox
               WHERE estado = 'pendiente' AND entidad = 'solicitudes_credito'
               ORDER BY created_at"""
        )
    ).mappings().all()

    aplicados, errores = 0, 0
    core = SessionLocalCore()
    try:
        for o in pendientes:
            p = o["payload"]  # JSONB -> dict
            try:
                pkcliente = _upsert_dcliente(core, p)
                cod = _insert_dsolicitud(core, pkcliente, p, str(o["entidad_id"]))
                core.commit()
                db.execute(
                    text(
                        """UPDATE sync_outbox SET estado='aplicado', core_ref=:ref,
                           procesado_at=:ts WHERE id=:id"""
                    ),
                    {"ref": cod, "ts": datetime.now(timezone.utc), "id": o["id"]},
                )
                db.execute(
                    text(
                        "UPDATE solicitudes_credito SET cod_solicitud_core=:ref "
                        "WHERE id=:eid"
                    ),
                    {"ref": cod, "eid": o["entidad_id"]},
                )
                db.execute(
                    text(
                        """INSERT INTO sync_log (id, direccion, entidad, referencia, resultado, detalle)
                           VALUES (gen_random_uuid(),'mobile_a_core','solicitudes_credito',:ref,'ok','Promovida al core')"""
                    ),
                    {"ref": cod},
                )
                db.commit()
                aplicados += 1
            except Exception as e:  # noqa: BLE001
                core.rollback()
                db.execute(
                    text(
                        """UPDATE sync_outbox SET estado='error', intentos=intentos+1,
                           ultimo_error=:err WHERE id=:id"""
                    ),
                    {"err": str(e)[:500], "id": o["id"]},
                )
                db.execute(
                    text(
                        """INSERT INTO sync_log (id, direccion, entidad, referencia, resultado, detalle)
                           VALUES (gen_random_uuid(),'mobile_a_core','solicitudes_credito',NULL,'error',:err)"""
                    ),
                    {"err": str(e)[:500]},
                )
                db.commit()
                errores += 1
    finally:
        core.close()
    return {"aplicados": aplicados, "errores": errores, "total": len(pendientes)}


def reflejar_desembolsos(db: Session) -> dict:
    """
    Simula/ejecuta el tramo core -> mobile para la demo end-to-end:
    una solicitud capturada en FVentas se marca desembolsada y se refleja en cr_*.
    """
    rows = db.execute(
        text(
            """
            SELECT s.id, s.numero_expediente, s.cod_solicitud_core, s.cliente_id,
                   s.monto_solicitado, s.plazo_meses, s.tea_referencial,
                   c.numero_documento
            FROM solicitudes_credito s
            JOIN clientes c ON c.id = s.cliente_id
            WHERE s.estado IN ('enviado','en_evaluacion','aprobado')
              AND NOT EXISTS (
                SELECT 1 FROM cr_creditos c
                WHERE c.cod_cuenta_credito = 'CR-' || replace(s.numero_expediente, 'EXP-', '')
              )
            ORDER BY s.created_at
            LIMIT 20
            """
        )
    ).mappings().all()

    reflejados = 0
    rechazados = 0
    for s in rows:
        caso = get_caso(s["numero_documento"])
        if caso and caso.decision == "RECHAZADO":
            db.execute(
                text(
                    """
                    UPDATE solicitudes_credito
                    SET estado='rechazado', motivo_rechazo=:motivo,
                        monto_aprobado=0, updated_at=now()
                    WHERE id=:id
                    """
                ),
                {"id": s["id"], "motivo": caso.motivo},
            )
            db.execute(
                text(
                    """
                    INSERT INTO notificaciones
                      (destinatario_tipo, cliente_id, titulo, cuerpo, tipo)
                    VALUES
                      ('cliente', :cliente, 'Solicitud rechazada', :cuerpo, 'rechazado')
                    """
                ),
                {"cliente": s["cliente_id"], "cuerpo": caso.motivo or "Solicitud no aprobada por comite."},
            )
            rechazados += 1
            continue

        monto = caso.monto_aprobado if caso else Decimal(str(s["monto_solicitado"] or 0))
        plazo = int(s["plazo_meses"] or 12)
        tea = caso.tea if caso else Decimal(str(s["tea_referencial"] or 43.92))
        desembolso = caso.desembolso if caso and caso.desembolso else date.today()
        dia_pago = caso.dia_pago if caso and caso.dia_pago else desembolso.day
        cod_credito = "CR-" + str(s["numero_expediente"]).replace("EXP-", "")
        db.execute(
            text(
                """
                INSERT INTO cr_creditos
                  (cod_cuenta_credito, cliente_id, producto, monto_desembolsado,
                   saldo_capital, saldo_total, dias_mora, calificacion_interna,
                   estado, fecha_desembolso, tea, cuotas_total, cuotas_pagadas)
                VALUES
                  (:cod, :cliente, 'Credito Negocio Mibanco', :monto, :monto,
                   :monto, 0, 'normal', 'vigente', :desembolso, :tea, :plazo, 0)
                """
            ),
            {
                "cod": cod_credito,
                "cliente": s["cliente_id"],
                "monto": monto,
                "tea": tea,
                "plazo": plazo,
                "desembolso": desembolso,
            },
        )
        for row in cronograma_frances(monto, plazo, tea, desembolso, dia_pago):
            db.execute(
                text(
                    """
                    INSERT INTO cr_cronograma_pagos
                      (cod_cuenta_credito, nro_cuota, fecha_vencimiento, monto_cuota,
                       monto_capital, monto_interes, saldo, estado_cuota)
                    VALUES
                      (:cod, :nro, :vence, :cuota, :capital, :interes, :saldo, 'pendiente')
                    """
                ),
                {
                    "cod": cod_credito,
                    "nro": row["nro"],
                    "vence": row["fecha"],
                    "cuota": row["cuota"],
                    "capital": row["capital"],
                    "interes": row["interes"],
                    "saldo": row["saldo"],
                },
            )
        cod_mov = "DES-" + cod_credito.replace("CR-", "")
        db.execute(
            text(
                """
                INSERT INTO cr_movimientos
                  (cod_operacion, cliente_id, cod_cuenta, tipo, concepto, canal,
                   monto, moneda, fecha_operacion)
                VALUES
                  (:mov, :cliente, :cod, 'CRE', :concepto,
                   'CORE_SYNC', :monto, 'PEN', :fecha)
                """
            ),
            {
                "mov": cod_mov,
                "cliente": s["cliente_id"],
                "cod": cod_credito,
                "monto": monto,
                "concepto": "Desembolso Mibanco desde caso movil",
                "fecha": desembolso,
            },
        )
        db.execute(
            text(
                """
                INSERT INTO notificaciones
                  (destinatario_tipo, cliente_id, titulo, cuerpo, tipo)
                VALUES
                  ('cliente', :cliente, 'Credito desembolsado',
                   :cuerpo, :tipo)
                """
            ),
            {
                "cliente": s["cliente_id"],
                "cuerpo": f"Tu credito {cod_credito} por S/ {monto} ya esta disponible en Mibanco.",
                "tipo": "condicionado" if caso and caso.decision == "CONDICIONADO" else "desembolso",
            },
        )
        db.execute(
            text(
                """
                UPDATE solicitudes_credito
                SET estado='desembolsado', monto_aprobado=:monto,
                    condicion_adicional=:condicion, updated_at=now()
                WHERE id=:id
                """
            ),
            {"monto": monto, "id": s["id"], "condicion": caso.motivo if caso and caso.decision == "CONDICIONADO" else None},
        )
        db.execute(
            text(
                """INSERT INTO sync_log (id, direccion, entidad, referencia, resultado, detalle)
                   VALUES (gen_random_uuid(),'core_a_mobile','cr_creditos',:ref,'ok','Desembolso reflejado en cr_*')"""
            ),
            {"ref": cod_credito},
        )
        reflejados += 1

    db.commit()
    return {"reflejados": reflejados, "rechazados": rechazados, "total": len(rows)}
