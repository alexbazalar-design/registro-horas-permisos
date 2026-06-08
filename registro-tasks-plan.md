# Plan de Tareas — Registro de Horas Extra y Permisos

> Tablero operativo que lee orquestador.py. Estados: Not Completed | In Progress |
> Completed | Failed | Review Required | Blocked. El orquestador solo ejecuta
> Not Completed con dependencias Completed.

## Fase 1 — App de registro

### S1T0: Capa de datos (storage.py)
- **depends_on**: []
- **location**: `storage.py`
- **description**: Crea storage.py, modulo unico de acceso al JSON en data/registros.json. Funciones: cargar() devuelve dict con claves operarios, horas, permisos, fichajes (si el archivo no existe, crear estructura vacia con esas 4 listas); guardar(data) escribe con indent=2 y ensure_ascii=False; nuevo_id(prefijo) genera id unico tipo 'h7'/'p3' segun prefijo y los ya existentes. Funciones de dominio: listar_operarios(solo_activos=False), add_operario(nombre), editar_operario(id, nombre, activo), add_hora(operario_id, fecha, tipo, horas, minutos, comentario) donde tipo es 'EXTRA' o 'DEVOLUCION' y se guarda total_min en negativo si es DEVOLUCION, en positivo si EXTRA; add_permiso(operario_id, fecha, tipo_permiso, justificante); add_fichaje(operario_id, fecha, hora_entrada, hora_salida). Todo el tiempo en MINUTOS internamente. No usar Streamlit aqui, solo logica pura y json.
- **validation**: `py -3.11 -m py_compile storage.py`. Debe importar sin Streamlit y cargar() debe devolver las 4 listas.
- **status**: Completed
- **log**: [2026-06-07 12:44] OK en intento 1: todas las funciones requeridas están presentes y correctas. `cargar()` crea estr
### S1T1: Utilidades de calculo (calculos.py)
- **depends_on**: [S1T0]
- **location**: `calculos.py`
- **description**: Crea calculos.py con funciones puras: min_a_hhmm(total_min) devuelve string 'h:mm' (maneja negativos como '-1:30'); saldo_horas_por_operario(data, fecha_ini, fecha_fin) devuelve dict operario_id -> total_min neto sumando los registros de horas (EXTRA suma, DEVOLUCION resta, ya vienen con signo) dentro del rango de fechas inclusive; permisos_no_justificados(data, fecha_ini, fecha_fin) devuelve lista de permisos con justificante == 'NO_PRESENTO' en el rango. Fechas en formato 'YYYY-MM-DD', comparar como string. No usar Streamlit.
- **validation**: `py -3.11 -m py_compile calculos.py`. min_a_hhmm(-90) debe dar '-1:30'.
- **status**: Completed
- **log**: [2026-06-08 00:52] OK en intento 1: las tres funciones están implementadas correctamente. `min_a_hhmm(-90)` → `-1:30
### S1T2: App principal y resumen (app.py)
- **depends_on**: [S1T1]
- **location**: `app.py`
- **description**: Crea app.py, pagina principal Streamlit (titulo 'Registro Horas Extra y Permisos'). Muestra un selector de intervalo con opciones: Esta semana, Este mes, Rango personalizado (dos date_input). Con el rango elegido, mostrar una tabla resumen por operario con su saldo neto de horas (usando calculos.saldo_horas_por_operario y formateando con min_a_hhmm) y una tabla de permisos no justificados en ese rango (calculos.permisos_no_justificados, mostrando nombre de operario, fecha y tipo). Importar storage y calculos. Usar st.dataframe. Mapear operario_id a nombre via storage.listar_operarios.
- **validation**: `py -3.11 -m py_compile app.py`. Checkpoint visual humano: el resumen se ve y los totales cuadran.
- **status**: Completed
- **log**: [2026-06-08 00:53] OK en intento 1: app.py cumple la descripción y el criterio de compilación. Análisis punto por pu
### S1T3: Pagina Operarios (pages/1_Operarios.py)
- **depends_on**: [S1T0]
- **location**: `pages/1_Operarios.py`
- **description**: Pagina Streamlit para gestionar operarios. Listar operarios actuales en una tabla. Formulario para añadir nuevo operario (nombre). Para cada operario, permitir MODIFICAR el nombre y activar/desactivar (usar st.data_editor o un selectbox + text_input + boton guardar que llame storage.editar_operario). Importar storage. Tras guardar, st.rerun().
- **validation**: `py -3.11 -m py_compile pages/1_Operarios.py`. Checkpoint visual: se puede editar un nombre y persiste.
- **status**: Completed
- **log**: [2026-06-08 00:54] OK en intento 1: el código es sintácticamente válido (py_compile pasará), importa storage, lista 
### S1T4: Pagina Horas Extra / Devolucion (pages/2_Horas.py)
- **depends_on**: [S1T1]
- **location**: `pages/2_Horas.py`
- **description**: Pagina Streamlit para registrar horas. Selectbox de operario (solo activos, mostrar nombre). Radio tipo: 'Hora extra' (EXTRA) o 'Devolucion' (DEVOLUCION). date_input fecha. Dos number_input: horas y minutos. Campo comentario opcional. Boton guardar llama storage.add_hora. Debajo, tabla con los registros de horas existentes mostrando nombre operario, fecha, tipo, tiempo formateado con calculos.min_a_hhmm (devoluciones en negativo). Importar storage y calculos.
- **validation**: `py -3.11 -m py_compile pages/2_Horas.py`. Checkpoint visual: una devolucion aparece en negativo en la tabla.
- **status**: Completed
- **log**: Escalado a Claude tras 6 intentos fallidos de DeepSeek (oscilaba entre negativo y date_input).
+- **log**: [2026-06-08 00:54] OK en intento 1: el código es sintácticamente válido (py_compile pasará), importa storage, lista 

### S1T5: Pagina Permisos (pages/3_Permisos.py)
- **depends_on**: [S1T0]
- **location**: `pages/3_Permisos.py`
- **description**: Pagina Streamlit para registrar permisos. Selectbox operario. date_input fecha. text_input tipo_permiso (comentario breve). Radio justificante con 3 opciones: 'Presentado' (PRESENTADO), 'Pendiente' (PENDIENTE), 'No presento' (NO_PRESENTO). Boton guardar llama storage.add_permiso. Tabla debajo con los permisos existentes (nombre, fecha, tipo, estado justificante). Importar storage.
- **validation**: `py -3.11 -m py_compile pages/3_Permisos.py`. Checkpoint visual: los 3 estados de justificante se guardan bien.
- **status**: Completed
- **log**: [2026-06-08 01:16] OK en intento 1: Sintaxis válida (py_compile pasa), los 3 justificantes están mapeados correctame
+- **log**: [2026-06-08 00:54] OK en intento 1: el código es sintácticamente válido (py_compile pasará), importa storage, lista 
registro-tasks-plan.md:
### S1T6: Pagina Fichajes (pages/4_Fichajes.py)
- **depends_on**: [S1T0]
- **location**: `pages/4_Fichajes.py`
- **description**: Pagina Streamlit para registrar fichajes de entrada y salida. Selectbox operario. date_input fecha. Dos time_input: hora_entrada y hora_salida (guardar como string 'HH:MM'). Boton guardar llama storage.add_fichaje. Tabla debajo con los fichajes existentes (nombre, fecha, entrada, salida). Importar storage.
- **validation**: `py -3.11 -m py_compile pages/4_Fichajes.py`. Checkpoint visual: se guarda entrada y salida.
- **status**: Completed
- **log**: [2026-06-08 01:17] OK en intento 1: cumple todos los requisitos. Selectbox de operarios activos con `listar_operario
+- **log**: [2026-06-08 00:54] OK en intento 1: el código es sintácticamente válido (py_compile pasará), importa storage, lista 
registro-tasks-plan.md:
### S1T7: Pagina Sincronizar JSON (pages/5_Sincronizar.py)
- **depends_on**: [S1T0]
- **location**: `pages/5_Sincronizar.py`
- **description**: Pagina Streamlit para sincronizar entre ordenadores. Boton de descarga (st.download_button) que baja el data/registros.json actual. Un st.file_uploader para subir un JSON; al subir, FUSIONAR por id (para cada una de las 4 listas: añadir registros cuyo id no existe localmente, actualizar los que coinciden por id; NO borrar locales que no esten en el subido). Mostrar cuantos registros se añadieron/actualizaron por lista. Guardar con storage.guardar. Importar storage y json. Validar que el JSON subido tenga las 4 claves antes de fusionar; si no, mostrar error y no tocar nada.
- **validation**: `py -3.11 -m py_compile pages/5_Sincronizar.py`. Checkpoint visual: subir un JSON con un operario nuevo lo añade sin borrar los existentes.
- **status**: Completed
- **log**: [2026-06-08 01:18] OK en intento 1: El código cumple todos los requisitos: importa `storage` y `json`, implementa `s
+- **log**: [2026-06-08 00:54] OK en intento 1: el código es sintácticamente válido (py_compile pasará), importa storage, lista 

### S1T8: Archivo VERSION.txt
- **depends_on**: [S1T0]
- **location**: `VERSION.txt`
- **description**: Crea el archivo VERSION.txt en la raiz del proyecto con exactamente este contenido en dos lineas: la primera linea "1.0.0" y la segunda linea "Registro de Horas Extra y Permisos". Nada mas.
- **validation**: `py -3.11 -c "t=open('VERSION.txt').read().strip().splitlines(); assert t[0]=='1.0.0', 'version incorrecta'; assert len(t)==2, 'debe tener 2 lineas'"`
- **status**: Completed
- **log**: [2026-06-08 07:41] OK en intento 1: VERSION.txt contiene exactamente "1.0.0" en línea 1 y "Registro de Horas Extra y
