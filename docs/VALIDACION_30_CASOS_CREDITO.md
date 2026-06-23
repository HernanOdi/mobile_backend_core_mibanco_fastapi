# Validacion 30 Casos De Credito Movil

Documento base: `ENUNCIADOS_30_CASOS_CREDITO_FLUJO_MOVIL.pdf`.

## Alcance Implementado

- Los 30 clientes del documento quedan sembrados con acceso a App Clientes.
- Clave demo para todos: `1234`.
- La solicitud nace desde `POST /cliente/solicitudes` con `canal='cliente'` y estado `enviado`.
- El backend asigna automaticamente la solicitud a un asesor activo y la publica en `cartera_diaria` como `NUEVA_SOLICITUD`.
- El tarifario usa credito microempresa con TEA `40.92%` si tiene seguro de desgravamen y `43.92%` si no tiene seguro.
- La cuota se calcula con amortizacion francesa: `TEM = (1 + TEA)^(1/12) - 1`.
- `/sync/reflejar-desembolsos` aplica la decision esperada del caso:
  - 24 aprobados.
  - 3 condicionados con monto reducido.
  - 3 rechazados sin cronograma.

## Smoke Ejecutado

Casos validados:

- Caso 1, DNI `40118120`: aprobado, monto `S/ 1,000.00`, cuota 1 `S/ 100.95`, capital `S/ 70.14`, interes `S/ 30.81`, saldo `S/ 929.86`.
- Caso 25, DNI `41552052`: condicionado, solicitado `S/ 11,000.00`, aprobado `S/ 7,000.00`, cuota 1 `S/ 504.66`.
- Caso 28, DNI `43337037`: rechazado por lista de inhabilitados, sin credito ni cronograma.

Resultado tecnico:

- `pytest`: 5 pruebas OK.
- App Clientes: `flutter analyze` sin issues y `flutter test` OK.
- Base recargada con 30 clientes `CASO01..CASO30`.
