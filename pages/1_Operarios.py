# pages/1_Operarios.py
import streamlit as st
import storage

st.set_page_config(page_title="Gestión de Operarios", page_icon="👷")
st.title("Gestión de Operarios")

# ---------------------------------------------------------------------------
# Sección: Añadir nuevo operario
# ---------------------------------------------------------------------------
st.subheader("Añadir nuevo operario")
with st.form("form_nuevo_operario", clear_on_submit=True):
    nombre_nuevo = st.text_input("Nombre del operario")
    submitted = st.form_submit_button("Añadir")
    if submitted:
        if nombre_nuevo.strip():
            storage.add_operario(nombre_nuevo.strip())
            st.success(f"Operario '{nombre_nuevo.strip()}' añadido correctamente.")
            st.rerun()
        else:
            st.error("El nombre no puede estar vacío.")

# ---------------------------------------------------------------------------
# Sección: Listar y editar operarios existentes
# ---------------------------------------------------------------------------
st.subheader("Operarios existentes")

operarios = storage.listar_operarios(solo_activos=False)

if not operarios:
    st.info("No hay operarios registrados.")
else:
    # Mostrar tabla con datos actuales
    st.dataframe(
        [
            {
                "ID": op["id"],
                "Nombre": op["nombre"],
                "Activo": "✅" if op["activo"] else "❌",
            }
            for op in operarios
        ],
        use_container_width=True,
        hide_index=True,
    )

    st.markdown("---")
    st.subheader("Editar operario")

    # Seleccionar operario a editar
    opciones = {f"{op['nombre']} ({op['id']})": op for op in operarios}
    seleccion = st.selectbox(
        "Selecciona un operario para editar",
        options=list(opciones.keys()),
        key="select_editar",
    )

    if seleccion:
        op = opciones[seleccion]
        with st.form("form_editar_operario"):
            nuevo_nombre = st.text_input(
                "Nombre",
                value=op["nombre"],
                key="edit_nombre",
            )
            nuevo_activo = st.checkbox(
                "Activo",
                value=op["activo"],
                key="edit_activo",
            )
            guardar = st.form_submit_button("Guardar cambios")
            if guardar:
                if nuevo_nombre.strip():
                    storage.editar_operario(
                        op["id"],
                        nombre=nuevo_nombre.strip(),
                        activo=nuevo_activo,
                    )
                    st.success("Cambios guardados correctamente.")
                    st.rerun()
                else:
                    st.error("El nombre no puede estar vacío.")
