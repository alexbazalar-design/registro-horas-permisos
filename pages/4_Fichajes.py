import streamlit as st
import pandas as pd
from datetime import date, datetime, time

import storage

st.set_page_config(page_title="Fichajes", page_icon="🕒")
st.title("Registro de Fichajes (Entrada / Salida)")

# ---------------------------------------------------------------------------
# Cargar operarios activos
# ---------------------------------------------------------------------------
operarios = storage.listar_operarios(solo_activos=True)
if not operarios:
    st.warning("No hay operarios activos. Cree al menos un operario en la página de Operarios.")
    st.stop()

# Mapa id -> nombre
op_dict = {op["id"]: op["nombre"] for op in operarios}

# ---------------------------------------------------------------------------
# Formulario
# ---------------------------------------------------------------------------
with st.form("form_fichaje"):
    col1, col2 = st.columns(2)

    with col1:
        # Selector de operario
        opciones = [f"{op['nombre']} ({op['id']})" for op in operarios]
        seleccion = st.selectbox("Operario", options=opciones)
        # Extraer id del texto seleccionado
        operario_id = seleccion.split("(")[-1].rstrip(")")

        fecha = st.date_input("Fecha", value=date.today())

    with col2:
        hora_entrada = st.time_input("Hora de entrada", value=time(8, 0))
        hora_salida = st.time_input("Hora de salida", value=time(17, 0))

    submitted = st.form_submit_button("Guardar fichaje")

if submitted:
    # Validar que la hora de salida sea posterior a la de entrada
    if hora_salida <= hora_entrada:
        st.error("La hora de salida debe ser posterior a la hora de entrada.")
    else:
        # Convertir a string HH:MM
        entrada_str = hora_entrada.strftime("%H:%M")
        salida_str = hora_salida.strftime("%H:%M")

        try:
            storage.add_fichaje(
                operario_id=operario_id,
                fecha=fecha,
                hora_entrada=entrada_str,
                hora_salida=salida_str,
            )
            st.success("Fichaje registrado correctamente.")
        except Exception as e:
            st.error(f"Error al guardar el fichaje: {e}")

# ---------------------------------------------------------------------------
# Mostrar fichajes existentes
# ---------------------------------------------------------------------------
st.subheader("Fichajes registrados")

data = storage.cargar()
fichajes = data.get("fichajes", [])

if not fichajes:
    st.info("No hay fichajes registrados aún.")
else:
    # Construir lista de dicts para el DataFrame
    filas = []
    for f in fichajes:
        nombre = op_dict.get(f.get("operario_id", ""), "Desconocido")
        filas.append(
            {
                "Nombre": nombre,
                "Fecha": f.get("fecha", ""),
                "Entrada": f.get("hora_entrada", ""),
                "Salida": f.get("hora_salida", ""),
            }
        )

    df = pd.DataFrame(filas)
    # Ordenar por fecha descendente
    df["Fecha"] = pd.to_datetime(df["Fecha"])
    df = df.sort_values("Fecha", ascending=False)
    df["Fecha"] = df["Fecha"].dt.strftime("%Y-%m-%d")

    st.dataframe(df, use_container_width=True, hide_index=True)
