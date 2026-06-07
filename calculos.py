"""
Módulo de cálculos puros (sin dependencias de Streamlit ni de almacenamiento).
Todas las funciones son deterministas y reciben los datos ya cargados.
"""

from typing import Any, Dict, List


def min_a_hhmm(total_min: int) -> str:
    """
    Convierte un total de minutos (positivo o negativo) a formato 'h:mm'.
    Ejemplos:
        90  -> '1:30'
        -90 -> '-1:30'
        0   -> '0:00'
    """
    if total_min < 0:
        signo = "-"
        total_min = -total_min
    else:
        signo = ""

    horas = total_min // 60
    minutos = total_min % 60
    return f"{signo}{horas}:{minutos:02d}"


def saldo_horas_por_operario(
    data: Dict[str, Any],
    fecha_ini: str,
    fecha_fin: str,
) -> Dict[str, int]:
    """
    Calcula el saldo neto en minutos para cada operario, sumando los registros
    de horas (EXTRA suma, DEVOLUCION resta) que estén dentro del rango
    [fecha_ini, fecha_fin] (inclusive). Las fechas se comparan como cadenas
    en formato 'YYYY-MM-DD'.

    Devuelve un dict: {operario_id: total_minutos}
    """
    saldos: Dict[str, int] = {}

    for registro in data.get("horas", []):
        fecha_reg = registro.get("fecha", "")
        if fecha_ini <= fecha_reg <= fecha_fin:
            operario_id = registro.get("operario_id", "")
            total_min = registro.get("total_min", 0)
            saldos[operario_id] = saldos.get(operario_id, 0) + total_min

    return saldos


def permisos_no_justificados(
    data: Dict[str, Any],
    fecha_ini: str,
    fecha_fin: str,
) -> List[Dict[str, Any]]:
    """
    Devuelve una lista con los permisos cuyo justificante es 'NO_PRESENTO'
    y cuya fecha está dentro del rango [fecha_ini, fecha_fin] (inclusive).
    Las fechas se comparan como cadenas en formato 'YYYY-MM-DD'.
    """
    resultado: List[Dict[str, Any]] = []

    for permiso in data.get("permisos", []):
        fecha_perm = permiso.get("fecha", "")
        if fecha_ini <= fecha_perm <= fecha_fin:
            if permiso.get("justificante") == "NO_PRESENTO":
                resultado.append(permiso)

    return resultado
