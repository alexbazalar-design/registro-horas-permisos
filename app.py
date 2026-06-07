"""
Página principal de la aplicación Streamlit.
Muestra un selector de intervalo y tablas resumen de saldo de horas
y permisos no justificados.
"""

import streamlit as st
from datetime import date, timedelta
from typing import Dict, List, Any

import storage
import calculos


def _obtener_rango() -> tuple:
    """
    Muestra el selector de intervalo y devuelve (fecha_ini, fecha_fin)
    como cadenas 'YYYY-MM-DD'.
    """
    opciones = {
        "Esta semana": "semana",
        "Este mes": "mes",
        "Rango personalizado": "personalizado",
    }
    seleccion = st.selectbox(
        "Selecciona un intervalo",
        list(opciones.keys()),
        index=0,
    )

    hoy = date.today()

    if opciones[seleccion] == "semana":
        # Lunes de la semana actual
        inicio = hoy - timedelta(days=hoy.weekday())
        fin = hoy
    elif opciones[seleccion] == "mes":
        inicio = hoy.replace(day=1)
        fin = hoy
    else:
        # Rango personalizado
        col1, col2 = st.columns(2)
        with col1:
            inicio = st.date_input("Fecha inicio", value=hoy - timedelta(days=30))
        with col2:
            fin = st.date_input("Fecha fin", value=hoy)
        if inicio > fin:
            st.error("La fecha de inicio no puede ser posterior a la fecha de fin.")
            st.stop()

    return inicio.isoformat(), fin.isoformat()


def _tabla_saldos(data: Dict[str, Any], fecha_ini: str, fecha_fin: str) -> None:
    """
    Muestra una tabla con el saldo neto de horas por operario.
    """
    saldos = calculos.saldo_horas_por_operario(data, fecha_ini, fecha_fin)
    if not saldos:
        st.info("No hay registros de horas en el intervalo seleccionado.")
        return

    operarios = storage.listar_operarios(solo_activos=True)
    mapa_nombres: Dict[str, str] = {op["id"]: op["nombre"] for op in operarios}

    filas = []
    for op_id, total_min in saldos.items():
        nombre = mapa_nombres.get(op_id, op_id)
        filas.append({
            "Operario": nombre,
            "Saldo neto": calculos.min_a_hhmm(total_min),
        })

    st.subheader("Saldo neto de horas")
    st.dataframe(filas, use_container_width=True)


def _tabla_permisos_no_justificados(
    data: Dict[str, Any], fecha_ini: str, fecha_fin: str
) -> None:
    """
    Muestra una tabla con los permisos no justificados en el intervalo.
    """
    permisos = calculos.permisos_no_justificados(data, fecha_ini, fecha_fin)
    if not permisos:
        st.info("No hay permisos no justificados en el intervalo seleccionado.")
        return

    operarios = storage.listar_operarios(solo_activos=True)
    mapa_nombres: Dict[str, str] = {op["id"]: op["nombre"] for op in operarios}

    filas = []
    for p in permisos:
        nombre = mapa_nombres.get(p.get("operario_id", ""), p.get("operario_id", ""))
        filas.append({
            "Operario": nombre,
            "Fecha": p.get("fecha", ""),
            "Tipo de permiso": p.get("tipo_permiso", ""),
        })

    st.subheader("Permisos no justificados")
    st.dataframe(filas, use_container_width=True)


def main() -> None:
    st.set_page_config(
        page_title="Registro Horas Extra y Permisos",
        page_icon=":clock1:",
        layout="centered",
    )

    st.title("Registro Horas Extra y Permisos")

    # Cargar datos una sola vez
    data = storage.cargar()

    fecha_ini, fecha_fin = _obtener_rango()

    _tabla_saldos(data, fecha_ini, fecha_fin)
    _tabla_permisos_no_justificados(data, fecha_ini, fecha_fin)


if __name__ == "__main__":
    main()
