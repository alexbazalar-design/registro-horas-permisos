import json
import os
from datetime import date, datetime
from typing import Any, Dict, List, Optional, Union

# Ruta al archivo JSON (relativa a la raíz del proyecto)
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
DATA_FILE = os.path.join(DATA_DIR, "registros.json")


# ---------------------------------------------------------------------------
# Funciones básicas de acceso al archivo
# ---------------------------------------------------------------------------

def _ensure_data_dir() -> None:
    """Crea el directorio data si no existe."""
    os.makedirs(DATA_DIR, exist_ok=True)


def cargar() -> Dict[str, Any]:
    """
    Devuelve el contenido completo del JSON como dict.
    Si el archivo no existe, crea la estructura vacía con las 4 listas
    (operarios, horas, permisos, fichajes) y la guarda.
    """
    _ensure_data_dir()
    if not os.path.exists(DATA_FILE):
        estructura = {
            "operarios": [],
            "horas": [],
            "permisos": [],
            "fichajes": [],
        }
        guardar(estructura)
        return estructura

    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    # Asegurar que existan las 4 claves (por si el JSON está corrupto o es antiguo)
    for key in ("operarios", "horas", "permisos", "fichajes"):
        if key not in data:
            data[key] = []

    return data


def guardar(data: Dict[str, Any]) -> None:
    """Escribe el dict en el archivo JSON con indent=2 y ensure_ascii=False."""
    _ensure_data_dir()
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


# ---------------------------------------------------------------------------
# Generación de IDs únicos
# ---------------------------------------------------------------------------

def nuevo_id(prefijo: str) -> str:
    """
    Genera un ID único del tipo '<prefijo><número>' (ej. 'h7', 'p3').
    El prefijo debe ser una letra (o cadena corta). Se busca el máximo número
    existente entre los IDs que comienzan con ese prefijo en todas las listas
    (horas, permisos, fichajes, operarios) y se incrementa en 1.
    """
    data = cargar()
    max_num = 0

    # Recorremos todas las listas que puedan contener IDs
    for lista_key in ("operarios", "horas", "permisos", "fichajes"):
        for item in data.get(lista_key, []):
            item_id: str = item.get("id", "")
            if item_id.startswith(prefijo):
                # Extraer la parte numérica después del prefijo
                num_str = item_id[len(prefijo):]
                if num_str.isdigit():
                    num = int(num_str)
                    if num > max_num:
                        max_num = num

    nuevo_num = max_num + 1
    return f"{prefijo}{nuevo_num}"


# ---------------------------------------------------------------------------
# Funciones de dominio: Operarios
# ---------------------------------------------------------------------------

def listar_operarios(solo_activos: bool = False) -> List[Dict[str, Any]]:
    """
    Devuelve la lista de operarios. Si solo_activos=True, filtra aquellos
    con activo=True.
    """
    data = cargar()
    operarios = data.get("operarios", [])
    if solo_activos:
        operarios = [op for op in operarios if op.get("activo", False)]
    return operarios


def add_operario(nombre: str) -> Dict[str, Any]:
    """
    Añade un nuevo operario con el nombre dado y activo=True.
    Genera un ID único con prefijo 'op'.
    Devuelve el diccionario del operario creado.
    """
    data = cargar()
    nuevo_id_op = nuevo_id("op")
    operario = {
        "id": nuevo_id_op,
        "nombre": nombre,
        "activo": True,
    }
    data["operarios"].append(operario)
    guardar(data)
    return operario


def editar_operario(
    id_operario: str,
    nombre: Optional[str] = None,
    activo: Optional[bool] = None,
) -> bool:
    """
    Edita un operario existente. Si nombre no es None, actualiza el nombre.
    Si activo no es None, actualiza el estado activo.
    Devuelve True si se encontró y actualizó, False si no existe.
    """
    data = cargar()
    for op in data["operarios"]:
        if op["id"] == id_operario:
            if nombre is not None:
                op["nombre"] = nombre
            if activo is not None:
                op["activo"] = activo
            guardar(data)
            return True
    return False


# ---------------------------------------------------------------------------
# Funciones de dominio: Horas (EXTRA / DEVOLUCIÓN)
# ---------------------------------------------------------------------------

def add_hora(
    operario_id: str,
    fecha: Union[str, date],
    tipo: str,  # 'EXTRA' o 'DEVOLUCION'
    horas: int,
    minutos: int,
    comentario: str = "",
) -> Dict[str, Any]:
    """
    Añade un registro de hora.
    - tipo: 'EXTRA' (suma) o 'DEVOLUCION' (resta).
    - horas, minutos: cantidad de tiempo (siempre positivos).
    - Se guarda total_min: positivo si EXTRA, negativo si DEVOLUCION.
    - Genera ID único con prefijo 'h'.
    Devuelve el diccionario del registro creado.
    """
    if tipo not in ("EXTRA", "DEVOLUCION"):
        raise ValueError(f"Tipo de hora inválido: {tipo}. Debe ser 'EXTRA' o 'DEVOLUCION'.")

    total_min = horas * 60 + minutos
    if tipo == "DEVOLUCION":
        total_min = -total_min

    if isinstance(fecha, date):
        fecha_str = fecha.isoformat()
    else:
        fecha_str = fecha

    data = cargar()
    nuevo_id_h = nuevo_id("h")
    registro = {
        "id": nuevo_id_h,
        "operario_id": operario_id,
        "fecha": fecha_str,
        "tipo": tipo,
        "horas": horas,
        "minutos": minutos,
        "total_min": total_min,
        "comentario": comentario,
    }
    data["horas"].append(registro)
    guardar(data)
    return registro


# ---------------------------------------------------------------------------
# Funciones de dominio: Permisos
# ---------------------------------------------------------------------------

def add_permiso(
    operario_id: str,
    fecha: Union[str, date],
    tipo_permiso: str,
    justificante: str,  # 'PRESENTADO' | 'PENDIENTE' | 'NO_PRESENTO'
) -> Dict[str, Any]:
    """
    Añade un registro de permiso.
    - justificante debe ser uno de los valores permitidos.
    - Genera ID único con prefijo 'p'.
    Devuelve el diccionario del permiso creado.
    """
    if justificante not in ("PRESENTADO", "PENDIENTE", "NO_PRESENTO"):
        raise ValueError(
            f"Justificante inválido: {justificante}. "
            "Debe ser 'PRESENTADO', 'PENDIENTE' o 'NO_PRESENTO'."
        )

    if isinstance(fecha, date):
        fecha_str = fecha.isoformat()
    else:
        fecha_str = fecha

    data = cargar()
    nuevo_id_p = nuevo_id("p")
    registro = {
        "id": nuevo_id_p,
        "operario_id": operario_id,
        "fecha": fecha_str,
        "tipo_permiso": tipo_permiso,
        "justificante": justificante,
    }
    data["permisos"].append(registro)
    guardar(data)
    return registro


# ---------------------------------------------------------------------------
# Funciones de dominio: Fichajes
# ---------------------------------------------------------------------------

def add_fichaje(
    operario_id: str,
    fecha: Union[str, date],
    hora_entrada: str,
    hora_salida: str,
) -> Dict[str, Any]:
    """
    Añade un registro de fichaje (entrada/salida).
    - hora_entrada y hora_salida se almacenan como cadenas (formato HH:MM).
    - Genera ID único con prefijo 'f'.
    Devuelve el diccionario del fichaje creado.
    """
    if isinstance(fecha, date):
        fecha_str = fecha.isoformat()
    else:
        fecha_str = fecha

    data = cargar()
    nuevo_id_f = nuevo_id("f")
    registro = {
        "id": nuevo_id_f,
        "operario_id": operario_id,
        "fecha": fecha_str,
        "hora_entrada": hora_entrada,
        "hora_salida": hora_salida,
    }
    data["fichajes"].append(registro)
    guardar(data)
    return registro
