import streamlit as st
import pandas as pd
from datetime import date

import storage
import calculos

st.set_page_config(page_title="Registro de Horas", layout="wide")
st.title("Registro de Horas Extra / Devolución")

# ---------------------------------------------------------------------------
# Formulario de registro
# ---------------------------------------------------------------------------
with st.form("form_horas"):
    # Selector de operario (solo activos)
    operarios = storage.listar_operarios(solo_activos=True)
    if not operarios:
        st.warning("No hay operarios activos. Registre un operario primero.")
        st.stop()

    opciones = {op["nombre"]: op["id"] for op in operarios}
    nombre_seleccionado = st.selectbox(
        "Operario",
        options=list(opciones.keys()),
        key="sel_operario",
    )
    operario_id = opciones[nombre_seleccionado]

    # Tipo de hora
    tipo = st.radio(
        "Tipo",
        options=["Hora extra", "Devolución"],
        horizontal=True,
        key="tipo_hora",
    )
    tipo_storage = "EXTRA" if tipo == "Hora extra" else "DEVOLUCION"

    # Fecha
    fecha = st.date_input("Fecha", value=date.today(), key="fecha_hora")

    # Horas y minutos
    col1, col2 = st.columns(2)
    with col1:
        horas = st.number_input(
            "Horas",
            min_value=0,
            max_value=23,
            value=0,
            step=1,
            key="horas_input",
        )
    with col2:
        minutos = st.number_input(
            "Minutos",
            min_value=0,
            max_value=59,
            value=0,
            step=1,
            key="minutos_input",
        )

    # Comentario opcional
    comentario = st.text_input("Comentario (opcional)", key="comentario_hora")

    # Botón guardar
    guardar = st.form_submit_button("Guardar")

    if guardar:
        if horas == 0 and minutos == 0:
            st.error("Debe indicar al menos 1 minuto.")
        else:
            try:
                registro = storage.add_hora(
                    operario_id=operario_id,
                    fecha=fecha,
                    tipo=tipo_storage,
                    horas=horas,
                    minutos=minutos,
                    comentario=comentario,
                )
                st.success(
                    f"Hora registrada correctamente (ID: {registro['id']})"
                )
            except Exception as e:
                st.error(f"Error al guardar: {e}")

# ---------------------------------------------------------------------------
# Tabla de registros existentes
# ---------------------------------------------------------------------------
st.subheader("Registros existentes")

data = storage.cargar()
horas = data.get("horas", [])

if not horas:
    st.info("No hay registros de horas todavía.")
else:
    # Construir lista de dicts para DataFrame
    filas = []
    for h in horas:
        # Buscar nombre del operario
        nombre_op = h.get("operario_id", "")
        for op in data.get("operarios", []):
            if op["id"] == h.get("operario_id"):
                nombre_op = op["nombre"]
                break

        # Formatear tiempo
        total_min = h.get("total_min", 0)
        tiempo_str = calculos.min_a_hhmm(total_min)

        filas.append(
            {
                "ID": h.get("id", ""),
                "Operario": nombre_op,
                "Fecha": h.get("fecha", ""),
                "Tipo": h.get("tipo", ""),
                "Tiempo": tiempo_str,
                "Comentario": h.get("comentario", ""),
            }
        )

    df = pd.DataFrame(filas)
    # Ordenar por fecha descendente
    df = df.sort_values("Fecha", ascending=False).reset_index(drop=True)

    st.dataframe(df, use_container_width=True)
