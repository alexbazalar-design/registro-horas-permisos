"""Pagina: registro de horas extra y devoluciones."""
import datetime

import pandas as pd
import streamlit as st

import storage
import calculos

st.title("Horas extra / Devolucion")

operarios = storage.listar_operarios(solo_activos=True)
if not operarios:
    st.warning("No hay operarios activos. Crea alguno en la pagina Operarios.")
    st.stop()

nombres = {op["id"]: op["nombre"] for op in operarios}

with st.form("form_hora", clear_on_submit=True):
    operario_id = st.selectbox(
        "Operario", options=list(nombres.keys()), format_func=lambda i: nombres[i]
    )
    tipo_label = st.radio("Tipo", ["Hora extra", "Devolucion"], horizontal=True)
    fecha = st.date_input("Fecha", value=datetime.date.today())
    col_h, col_m = st.columns(2)
    horas = col_h.number_input("Horas", min_value=0, max_value=24, step=1, value=0)
    minutos = col_m.number_input("Minutos", min_value=0, max_value=59, step=5, value=0)
    comentario = st.text_input("Comentario (opcional)")
    enviar = st.form_submit_button("Guardar")

if enviar:
    tipo = "EXTRA" if tipo_label == "Hora extra" else "DEVOLUCION"
    if horas == 0 and minutos == 0:
        st.error("Indica al menos horas o minutos.")
    else:
        storage.add_hora(operario_id, fecha.isoformat(), tipo, int(horas), int(minutos), comentario)
        st.success(f"Registro guardado para {nombres[operario_id]}.")

st.divider()
st.subheader("Registros de horas")

registros = storage.cargar().get("horas", [])
if not registros:
    st.info("Aun no hay registros de horas.")
else:
    todos = {op["id"]: op["nombre"] for op in storage.listar_operarios()}
    filas = []
    for r in registros:
        filas.append({
            "Operario": todos.get(r["operario_id"], r["operario_id"]),
            "Fecha": r["fecha"],
            "Tipo": r["tipo"],
            # total_min YA viene negativo para DEVOLUCION -> se muestra en negativo.
            "Tiempo": calculos.min_a_hhmm(r["total_min"]),
            "Comentario": r.get("comentario", ""),
        })
    st.dataframe(pd.DataFrame(filas), use_container_width=True, hide_index=True)
