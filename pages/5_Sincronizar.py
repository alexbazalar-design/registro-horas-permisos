import json
import streamlit as st
import storage

st.set_page_config(page_title="Sincronizar", page_icon="🔄")
st.title("🔄 Sincronizar datos entre ordenadores")

# ---------------------------------------------------------------------------
# Descargar el JSON actual
# ---------------------------------------------------------------------------
st.subheader("Descargar datos actuales")
data_actual = storage.cargar()
json_str = json.dumps(data_actual, indent=2, ensure_ascii=False)

st.download_button(
    label="📥 Descargar registros.json",
    data=json_str,
    file_name="registros.json",
    mime="application/json",
    help="Descarga el archivo JSON con todos los datos actuales.",
)

st.divider()

# ---------------------------------------------------------------------------
# Subir un JSON para fusionar
# ---------------------------------------------------------------------------
st.subheader("Subir datos de otro ordenador")
uploaded_file = st.file_uploader(
    "Selecciona un archivo JSON (registros.json)",
    type=["json"],
    help="Sube el archivo descargado desde otro ordenador para fusionar los datos.",
)

if uploaded_file is not None:
    try:
        uploaded_data = json.load(uploaded_file)
    except Exception:
        st.error("El archivo subido no es un JSON válido. No se realizó ningún cambio.")
        st.stop()

    # Validar que tenga las 4 claves
    required_keys = {"operarios", "horas", "permisos", "fichajes"}
    if not required_keys.issubset(uploaded_data.keys()):
        st.error(
            "El JSON subido no contiene las claves necesarias "
            "(operarios, horas, permisos, fichajes). No se realizó ningún cambio."
        )
        st.stop()

    # Cargar datos locales actuales
    local_data = storage.cargar()

    # Fusionar cada lista
    total_agregados = 0
    total_actualizados = 0
    resumen = {}

    for key in required_keys:
        local_list = local_data.get(key, [])
        uploaded_list = uploaded_data.get(key, [])

        # Construir índice local por id
        local_by_id = {item["id"]: item for item in local_list if "id" in item}

        agregados = 0
        actualizados = 0

        for item in uploaded_list:
            item_id = item.get("id")
            if not item_id:
                continue  # saltar registros sin id
            if item_id in local_by_id:
                # Actualizar campos del registro local
                local_by_id[item_id].update(item)
                actualizados += 1
            else:
                # Añadir nuevo registro
                local_list.append(item)
                agregados += 1

        # Reemplazar la lista local con la fusionada
        local_data[key] = local_list
        total_agregados += agregados
        total_actualizados += actualizados
        resumen[key] = (agregados, actualizados)

    # Guardar datos fusionados
    storage.guardar(local_data)

    # Mostrar resumen
    st.success("✅ Fusión completada correctamente.")
    st.info(f"Total agregados: {total_agregados} | Total actualizados: {total_actualizados}")

    for key, (agr, act) in resumen.items():
        st.write(f"**{key.capitalize()}**: {agr} agregados, {act} actualizados")
