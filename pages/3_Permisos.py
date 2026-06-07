import streamlit as st
import pandas as pd
from typing import Dict, Any, List

import storage
import calculos

# ---------------------------------------------------------------------------
# Página: Registro de Permisos
# ---------------------------------------------------------------------------

st.set_page_config(page_title="Registro de Permisos", layout="wide")
st.title("📋 Registro de Permisos")

# ---------------------------------------------------------------------------
# Cargar datos necesarios
# ---------------------------------------------------------------------------
data: Dict[str, Any] = storage.cargar()
operarios = storage.listar_operarios(solo_activos=True)

# Mapa id -> nombre para mostrar
id_a_nombre: Dict[str, str] = {op["id"]: op["nombre"] for op in operarios}

# ---------------------------------------------------------------------------
# Formulario de nuevo permiso
# ---------------------------------------------------------------------------
st.subheader("➕ Nuevo permiso")

with st.form("form_permiso", clear_on_submit=True):
    # Selección de operario
    opciones = [(op["id"], op["nombre"]) for op in operarios]
    if not opciones:
        st.warning("No hay operarios activos. Crea uno primero en la página de Operarios.")
        st.stop()

    operario_id = st.selectbox(
        "Operario",
        options=[op_id for op_id, _ in opciones],
        format_func=lambda x: id_a_nombre.get(x, x),
    )

    fecha = st.date_input("Fecha", value=None)

    tipo_permiso = st.text_input(
        "Tipo de permiso (ej. 'Médico', 'Personal', 'Asuntos propios')",
        placeholder="Describa brevemente el tipo",
    )

    justificante_opcion = st.radio(
        "Justificante",
        options=["Presentado", "Pendiente", "No presento"],
        index=0,
        horizontal=True,
    )

    # Mapeo a valores internos
    mapa_justificante = {
        "Presentado": "PRESENTADO",
        "Pendiente": "PENDIENTE",
        "No presento": "NO_PRESENTO",
    }
    justificante = mapa_justificante[justificante_opcion]

    submitted = st.form_submit_button("💾 Guardar permiso")

    if submitted:
        if not operario_id:
            st.error("Selecciona un operario.")
        elif not fecha:
            st.error("Selecciona una fecha.")
        elif not tipo_permiso.strip():
            st.error("Escribe el tipo de permiso.")
        else:
            try:
                storage.add_permiso(
                    operario_id=operario_id,
                    fecha=fecha,
                    tipo_permiso=tipo_permiso.strip(),
                    justificante=justificante,
                )
                st.success("✅ Permiso registrado correctamente.")
            except Exception as e:
                st.error(f"Error al guardar: {e}")

# ---------------------------------------------------------------------------
# Tabla de permisos existentes
# ---------------------------------------------------------------------------
st.subheader("📄 Permisos registrados")

# Recargar datos para reflejar cambios
data = storage.cargar()
permisos: List[Dict[str, Any]] = data.get("permisos", [])

if not permisos:
    st.info("No hay permisos registrados todavía.")
else:
    # Preparar filas para la tabla
    filas = []
    for p in permisos:
        nombre_op = id_a_nombre.get(p.get("operario_id", ""), p.get("operario_id", ""))
        filas.append(
            {
                "Operario": nombre_op,
                "Fecha": p.get("fecha", ""),
                "Tipo": p.get("tipo_permiso", ""),
                "Justificante": p.get("justificante", ""),
            }
        )

    df = pd.DataFrame(filas)
    # Ordenar por fecha descendente
    if not df.empty:
        df = df.sort_values("Fecha", ascending=False).reset_index(drop=True)

    st.dataframe(df, use_container_width=True, hide_index=True)
