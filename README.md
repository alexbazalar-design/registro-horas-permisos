# Registro de Horas Extra y Permisos

App Streamlit para registrar horas extra, devoluciones, permisos y fichajes de los
operarios del almacen, con resumenes por intervalo y sincronizacion via JSON.

## Stack
- Python + Streamlit
- Almacen: un unico JSON (`data/registros.json`) — es la base de datos portable

## Arrancar
```powershell
pip install -r requirements.txt
streamlit run app.py
```

## Modelo de datos (JSON)
- `operarios`: id, nombre, activo
- `horas`: id, operario_id, fecha, tipo(EXTRA|DEVOLUCION), horas, minutos, comentario
- `permisos`: id, operario_id, fecha, tipo_permiso, justificante(PRESENTADO|PENDIENTE|NO_PRESENTO)
- `fichajes`: id, operario_id, fecha, hora_entrada, hora_salida

## Reglas
- Todo el tiempo se calcula en MINUTOS internamente; se muestra como h:mm.
- DEVOLUCION se guarda en negativo; el saldo neto por operario suma EXTRA(+) y DEVOLUCION(-).
- Sincronizacion JSON: fusion por `id` (anade nuevos, actualiza coincidentes, no borra locales).
- IDs unicos. UI en espanol.

## Construido con la metodologia Claude + DeepSeek
Claude = arquitecto/revisor. DeepSeek (via Aider) = codificador. Ver `orquestador.py`.
