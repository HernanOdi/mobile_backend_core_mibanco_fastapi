# Integracion Tarifario General V222

Fuente: `Tarifario General V222 - Final.pdf` actualizado al `07/06/2026`.

## Reglas Integradas

- Base de calculo de intereses: 360 dias.
- ITF: `0.005%` para pagos, retiros, transferencias y abonos.
- Mora TNAM para creditos pequena y microempresa: `15.9069668%` MN.
- Limite App Mibanco Movil para transferencias a terceros: `S/ 15,000.00`.
- Transferencias por App Mibanco Movil: sin costo, segun tarifario.

## Productos De Credito Negocio Integrados

- Capital de trabajo: TEA MN `16.49% - 114.13%`, monto minimo `S/ 300`, plazo `1-24` meses.
- Maquinas y equipos: TEA MN `16.21% - 114.13%`, monto minimo `S/ 300`, plazo `3-60` meses.
- Locales comerciales: TEA MN `16.21% - 114.13%`, monto minimo `S/ 1,000`, plazo `3-180` meses.
- Compra de deuda: TEA MN `17.74% - 114.13%`, monto `S/ 300 - S/ 120,000`, plazo `1-48` meses.
- Linea de credito efectivo altoque: TEA MN `16.21% - 114.13%`, monto `S/ 500 - S/ 300,000`, plazo `3-24` meses.
- Credito independiente sin seguro de desgravamen: TEA MN `25.05% - 114.13%`, monto `S/ 300 - S/ 100,000`, plazo `3-36` meses.

## Cambios En Sistema

- Backend expone `GET /tarifario`.
- Backend valida solicitudes contra producto, monto, plazo y TEA oficiales.
- Backend valida transferencias App Clientes contra limite oficial de `S/ 15,000`.
- App Clientes consulta `/tarifario`, muestra producto/rangos oficiales y envia `producto_tarifario`.
- FVentas usa tope visual `S/ 300,000` y TEA referencial `43.92%`, dentro de los rangos oficiales.

## Compatibilidad Con Los 30 Casos

Las TEA de los casos (`40.92%` y `43.92%`) se mantienen porque estan dentro de los rangos oficiales del tarifario para creditos negocio. El flujo de casos sigue validando aprobado, condicionado y rechazado.
