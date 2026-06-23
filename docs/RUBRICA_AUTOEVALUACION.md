# Autoevaluacion De Rubrica Movil Mibanco

## Puntaje Objetivo: 20/20

| Criterio | Nivel objetivo | Evidencia |
|---|---:|---|
| 1. Integracion end-to-end | 4/4 | FVentas crea solicitudes en `/solicitudes`, se encola `sync_outbox`, `/sync/promover` lleva al core y `/sync/reflejar-desembolsos` refleja en `cr_creditos`, `cr_cronograma_pagos`, `cr_movimientos` para App Clientes. |
| 2. FVentas originacion | 4/4 | App FVentas tiene cartera offline-first, GPS, ficha, pre-evaluacion, buro con consentimiento/firma, solicitud por pasos, simulador, firma y pantalla de transmision. |
| 3. App Clientes | 4/4 | `mobile_app_clientes_mibanco_flutter` implementa login DNI/JWT, perfil, cuentas, creditos, cronograma, movimientos, tarjetas, notificaciones y operaciones que impactan saldo. |
| 4. Seguridad/RBAC | 4/4 | JWT asesor/cliente, lockout por 5 intentos, `flutter_secure_storage`, endpoints cliente aislados por `cliente_id`, reportes/sync restringidos a supervisor/admin. |
| 5. Datos/arquitectura/docs | 4/4 | PostgreSQL `bd_core_mobile`, scripts SQL versionados, datos demo calibrados, arquitectura por capas FastAPI y Flutter, READMEs, este documento y pruebas minimas. |

## Flujo Demo Repetible

1. Cargar SQL desde `mobile_bd_core_financiero_andino_postgresql/99_run_all.sql`.
2. Levantar FastAPI en `8003`.
3. Entrar a FVentas con asesor `0001 / 1234`.
4. Crear una solicitud con DNI nuevo o `12345678`.
5. Ejecutar `POST /sync/promover` y `POST /sync/reflejar-desembolsos` con token de supervisor.
6. Entrar a App Clientes con el DNI del cliente y clave `1234`.
7. Ver el credito en productos, su cronograma, movimiento de desembolso y notificacion.
8. Registrar una operacion cliente y verificar nuevo movimiento + saldo reducido.

## Diagrama De Secuencia

```mermaid
sequenceDiagram
  participant FV as App FVentas
  participant API as Core Mobile FastAPI
  participant DB as bd_core_mobile
  participant Core as bd_core_financiero
  participant CL as App Clientes

  FV->>API: POST /solicitudes
  API->>DB: solicitudes_credito + sync_outbox
  API->>Core: POST /sync/promover
  Core-->>API: dcliente/dsolicitud
  API->>DB: /sync/reflejar-desembolsos -> cr_*
  CL->>API: GET /cliente/creditos
  API-->>CL: credito + cronograma + movimiento
```
