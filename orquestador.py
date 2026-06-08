"""
ORQUESTADOR Registro Horas Extra y Permisos
============================
Claude = arquitecto/revisor (NUNCA escribe codigo de producto).
DeepSeek via Aider = unico codificador.

Este script es un PROCESO INDEPENDIENTE del chat interactivo de Claude.
Una vez lanzado, corre solo: llama a Aider (DeepSeek), pide revision a
claude.cmd --print, valida, y commitea. Puedes cerrar el chat y sigue.

Flujo por tarea:
  1. Lee el plan y selecciona la siguiente tarea lista (dependencias OK)
  2. Genera el prompt y Aider codifica con DeepSeek
  3. claude.cmd --print revisa y decide: OK | RETRY | FAIL
  4. Si OK -> valida -> guard de seguridad -> commit
  5. Si RETRY -> reintenta con prompt corregido (max MAX_REINTENTOS)
  6. Si FAIL -> marca Failed y continua con otras tareas
  7. Si la revision no da veredicto valido -> Review Required (NO commit)

Uso:
  py -3.11 orquestador.py                 # todas las tareas pendientes
  py -3.11 orquestador.py --sprint 2      # solo un sprint/fase
  py -3.11 orquestador.py --tarea S2T0    # solo una tarea
  py -3.11 orquestador.py --dry-run       # ver que esta listo sin ejecutar
  py -3.11 orquestador.py --max-tareas 5  # tope de tareas por tanda (modo noche)
"""

import argparse
import os
import re
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# ============================================================
# CONFIG  (la skill sustituye los {{...}} al generar el archivo)
# ============================================================

BASE_DIR = Path(__file__).parent
PLAN_FILE = BASE_DIR / "registro-tasks-plan.md"
LOG_FILE = BASE_DIR / "orquestador.log"
AIDER_LOG_FILE = BASE_DIR / "aider.log"
AIDER_MODEL = "deepseek/deepseek-coder"
MAX_REINTENTOS = 3          # reintentos de Aider por tarea
MAX_REINTENTOS_REVISION = 3 # reintentos de la REVISION de Claude
TIMEOUT_AIDER = 300         # segundos por tarea
TIMEOUT_CLAUDE = 120
TIMEOUT_VALIDACION = 120

PYTHON_311 = r"C:\Users\AlexisIvanBazalarAnt\AppData\Local\Programs\Python\Python311\python.exe"
CLAUDE_CMD = r"C:\Users\AlexisIvanBazalarAnt\AppData\Roaming\npm\claude.cmd"

# Prefijo de ID de tarea: matchea S2T0, F6T1, P1T2, etc.
TASK_ID_PATTERN = r"[A-Z]\d+T\d+"

# Patrones que, si aparecen en el diff, DETIENEN el commit (seguridad).
PATRONES_PELIGROSOS = [
    r"sk-[A-Za-z0-9]{16,}",        # claves API estilo OpenAI/DeepSeek
    r"AKIA[0-9A-Z]{16}",            # AWS access key
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    r"_API_KEY\s*=\s*['\"]?[A-Za-z0-9_\-]{12,}",
    r"PASSWORD\s*=\s*['\"]?\S{6,}",
    r"<<<<<<<|>>>>>>>|=======",     # marcadores de conflicto de merge
    r"DROP\s+TABLE|TRUNCATE\s+TABLE|DROP\s+DATABASE",  # SQL destructivo
]

# ============================================================
# CONTEXTO DEL PROYECTO  (inyectado al inicio de cada prompt de Aider)
# ============================================================

CONTEXTO_PROYECTO = r"""
Proyecto: Registro de Horas Extra y Permisos — app Streamlit para los operarios del almacen.
Stack: Python 3.11, Streamlit, pandas. Almacen: un unico JSON en data/registros.json (NO SQLite).
Carpeta raiz: C:\Claude Code\registro-horas-permisos\
Modulo de datos compartido: storage.py (unico acceso al JSON). Calculos puros: calculos.py.
Reglas CRITICAS:
- Todo el tiempo se calcula en MINUTOS internamente; se muestra como h:mm (negativos como -1:30).
- tipo de hora: 'EXTRA' suma (+), 'DEVOLUCION' resta (-); el saldo neto por operario los suma.
- justificante de permiso: 'PRESENTADO' | 'PENDIENTE' | 'NO_PRESENTO'.
- Sincronizacion JSON: FUSION por id (anadir nuevos, actualizar coincidentes, NUNCA borrar locales).
- IDs unicos generados por storage.nuevo_id(prefijo). UI en espanol.
- Solo storage.py toca el archivo JSON; las paginas importan storage y calculos, no leen el json directo.
- Las paginas Streamlit van en pages/ con el prefijo numerico del nombre indicado en cada tarea.
- No romper data/registros.json existente ni sus 5 operarios semilla.
"""

# Prompts especificos por tarea (override de description). Opcional.
PROMPTS_TAREA: dict[str, str] = {
    "S1T4": (
        "Crea pages/2_Horas.py (Streamlit) para registrar horas extra y devoluciones.\n"
        "- Selectbox de operario: usa storage.listar_operarios(solo_activos=True), muestra el nombre.\n"
        "- Radio tipo: 'Hora extra' -> 'EXTRA', 'Devolucion' -> 'DEVOLUCION'.\n"
        "- date_input fecha (guardar como 'YYYY-MM-DD'), number_input horas y minutos, text_input comentario.\n"
        "- Boton guardar: storage.add_hora(operario_id, fecha, tipo, horas, minutos, comentario).\n"
        "- TABLA de registros existentes (storage.cargar()['horas']). CRITICO para la columna 'Tiempo':\n"
        "  usa EXACTAMENTE calculos.min_a_hhmm(registro['total_min']). El campo 'total_min' YA viene\n"
        "  NEGATIVO para las DEVOLUCION, asi que las devoluciones se mostraran en negativo (ej -1:30)\n"
        "  automaticamente. NO recalcules desde horas/minutos (esos son siempre positivos y perderian el signo).\n"
        "- Mapea operario_id a nombre con storage.listar_operarios(). Importa storage y calculos."
    ),
}


# ============================================================
# LOGGING
# ============================================================

def log(msg: str, nivel: str = "INFO"):
    ts = datetime.now().strftime("%H:%M:%S")
    linea = f"[{ts}] [{nivel}] {msg}"
    print(linea)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(linea + "\n")


# ============================================================
# PLAN — LEER, PARSEAR Y ACTUALIZAR
# ============================================================

def leer_plan() -> str:
    return PLAN_FILE.read_text(encoding="utf-8")


def guardar_plan(contenido: str):
    PLAN_FILE.write_text(contenido, encoding="utf-8")


def extraer_tareas(plan: str) -> list[dict]:
    """Parsea el plan markdown y extrae todas las tareas con sus metadatos."""
    tareas = []
    bloques = re.split(rf"\n### ({TASK_ID_PATTERN}):", plan)

    for i in range(1, len(bloques), 2):
        id_tarea = bloques[i].strip()
        cuerpo = bloques[i + 1] if i + 1 < len(bloques) else ""

        def extraer(campo):
            m = re.search(rf"\*\*{campo}\*\*:\s*(.+)", cuerpo)
            return m.group(1).strip() if m else ""

        depends_raw = extraer("depends_on")
        if depends_raw.strip() in ("[]", ""):
            depends = []
        else:
            depends = re.findall(TASK_ID_PATTERN, depends_raw)

        tareas.append({
            "id": id_tarea,
            "depends_on": depends,
            "status": extraer("status"),
            "description": extraer("description"),
            "location": extraer("location"),
            "validation": extraer("validation"),
        })

    return tareas


def tareas_listas(tareas: list[dict]) -> list[dict]:
    """Tareas 'Not Completed' cuyas dependencias estan TODAS Completed.
    'Review Required', 'Failed' y 'Blocked' NO se re-ejecutan: quedan para humano."""
    completadas = {t["id"] for t in tareas if t["status"] == "Completed"}
    return [
        t for t in tareas
        if t["status"] == "Not Completed"
        and all(dep in completadas for dep in t["depends_on"])
    ]


def marcar_tarea(plan: str, id_tarea: str, nuevo_status: str, log_msg: str = "") -> str:
    """Actualiza el status y el log de una tarea en el markdown del plan."""
    plan = re.sub(
        rf"(### {id_tarea}:.*?\*\*status\*\*:)\s*[^\n]+",
        rf"\1 {nuevo_status}",
        plan, flags=re.DOTALL, count=1,
    )
    if log_msg:
        ts = datetime.now().strftime("%Y-%m-%d %H:%M")
        # rstrip evita whitespace final que romperia 'git diff --check'.
        linea_log = f"\\1 [{ts}] {log_msg}".rstrip()
        plan = re.sub(
            rf"(### {id_tarea}:.*?\*\*log\*\*:)\s*\n",
            linea_log + "\n",
            plan, flags=re.DOTALL, count=1,
        )
    return plan


ANTI_CHARLA = (
    "\n\nIMPORTANTE: Edita SOLO los archivos indicados. NO crees archivos nuevos "
    "fuera de los pedidos. NO incluyas texto explicativo, planes ni frases como "
    "'Let's craft...' antes del codigo: responde unicamente con el contenido del archivo."
)


def generar_prompt_aider(tarea: dict) -> str:
    prompt_especifico = PROMPTS_TAREA.get(tarea["id"], tarea["description"])
    return f"{CONTEXTO_PROYECTO}\n\nTAREA: {tarea['id']}\n{prompt_especifico}{ANTI_CHARLA}"


def limpiar_basura() -> list[str]:
    """Elimina archivos/carpetas basura que DeepSeek+Aider crean cuando el modelo
    mete prosa antes del nombre de archivo (ej: 'Lets craft the block.storage.py').
    Firma del bug: el nombre contiene espacios. Ningun archivo legitimo del
    proyecto tiene espacios, asi que es seguro borrarlos. Problema conocido."""
    eliminados = []
    for p in BASE_DIR.iterdir():
        if p.name in (".git", ".aider.tags.cache.v4"):
            continue
        # Firmas de basura: nombre con espacio (prosa "Let's craft...") o
        # DIRECTORIO con punto en el nombre (prosa "Procedo.pages"); los
        # directorios legitimos del proyecto (pages, data, docs) no tienen puntos.
        es_basura = " " in p.name or (p.is_dir() and "." in p.name and not p.name.startswith("."))
        if es_basura:
            try:
                if p.is_dir():
                    import shutil
                    shutil.rmtree(p, ignore_errors=True)
                else:
                    p.unlink()
                eliminados.append(p.name)
            except Exception:
                pass
    if eliminados:
        log(f"Basura eliminada (nombres con espacios): {eliminados}", "WARN")
    return eliminados


def archivos_de_tarea(tarea: dict) -> list[str]:
    """Extrae las rutas de 'location' para pasarlas a Aider como --file.
    CRITICO: sin esto, Aider con formato diff entra en bucles de reintento
    y agota el timeout sin crear el archivo (descubierto en pruebas)."""
    archivos = []
    for ruta in tarea["location"].split(","):
        ruta = ruta.strip().strip("`")
        if ruta:
            archivos.append(ruta.replace("\\", "/"))
    return archivos


# ============================================================
# EJECUTAR AIDER (DeepSeek)
# ============================================================

def ejecutar_aider(prompt: str, archivos: list[str] = None) -> tuple[bool, str]:
    api_key = os.environ.get("DEEPSEEK_API_KEY", "")
    if not api_key:
        log("ERROR: DEEPSEEK_API_KEY no configurada", "ERROR")
        return False, "API key no configurada"

    # Invocacion base de python (ruta .exe absoluta, o "py -3.11")
    base = [PYTHON_311] if PYTHON_311.lower().endswith(".exe") else [PYTHON_311, "-3.11"]
    cmd = base + [
        "-m", "aider",
        "--model", AIDER_MODEL,
        "--no-auto-commits",
        "--yes",
        # CRITICO en Windows: sin --no-pretty/--no-stream, aider intenta pintar
        # spinners/barras Unicode (caracter U+2588) en consola cp1252 y CRASHEA
        # (UnicodeEncodeError) o se cuelga bajo subprocess sin TTY.
        "--no-pretty",
        "--no-stream",
        # 'whole' es mucho mas fiable que 'diff' para CREAR archivos con DeepSeek
        # (el formato diff falla cuando el modelo mete prosa antes del nombre).
        "--edit-format", "whole",
        "--message", prompt,
    ]
    for f in (archivos or []):
        cmd.extend(["--file", f])

    # Forzar UTF-8 en el proceso hijo para evitar el crash de codificacion en Windows.
    env = {**os.environ, "DEEPSEEK_API_KEY": api_key,
           "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"}

    log(f"Ejecutando Aider (timeout={TIMEOUT_AIDER}s) sobre: {archivos or '(sin archivo explicito)'}")
    try:
        result = subprocess.run(
            cmd, capture_output=True, text=True,
            timeout=TIMEOUT_AIDER, cwd=str(BASE_DIR),
            env=env, stdin=subprocess.DEVNULL,
            encoding="utf-8", errors="replace",
        )
        output_completo = (result.stdout or "") + "\n" + (result.stderr or "")
        ts = datetime.now().strftime("%H:%M:%S")
        with open(AIDER_LOG_FILE, "a", encoding="utf-8") as f:
            f.write(f"\n{'='*60}\n[{ts}] Aider — archivos: {archivos}\n{'='*60}\n")
            f.write(output_completo)
        return result.returncode == 0, output_completo
    except subprocess.TimeoutExpired:
        return False, f"Timeout despues de {TIMEOUT_AIDER}s"
    except Exception as e:
        return False, f"Error ejecutando Aider: {e}"


# ============================================================
# CLAUDE REVISA — via claude.cmd --print por stdin (fix critico)
# ============================================================

def claude_revisa(tarea: dict, output_aider: str) -> tuple[str, str]:
    """
    Claude revisa y decide: OK | RETRY | FAIL | REVIEW_REQUIRED.

    FIX DE SEGURIDAD (vs orquestador Shinestar original):
    si Claude da formato inesperado o no esta disponible, NO se aprueba.
    Se reintenta la revision hasta MAX_REINTENTOS_REVISION; si sigue sin
    veredicto valido, devuelve REVIEW_REQUIRED para que decida un humano.
    """
    archivos_revisados = []
    for ruta in tarea["location"].split(","):
        ruta = ruta.strip().strip("`")
        if not ruta:
            continue
        path = BASE_DIR / ruta.replace("\\", "/")
        if path.exists():
            try:
                contenido = path.read_text(encoding="utf-8", errors="replace")[:12000]
                archivos_revisados.append(f"=== {ruta} ===\n{contenido}\n")
            except Exception:
                pass
    contexto_archivos = "\n".join(archivos_revisados) or "(archivos no encontrados)"

    prompt_revision = f"""Eres el arquitecto del proyecto. Acaba de ejecutarse la tarea {tarea['id']}.

DESCRIPCION DE LA TAREA:
{tarea['description']}

CRITERIO DE VALIDACION:
{tarea['validation']}

OUTPUT DE AIDER:
{output_aider[:2000]}

CODIGO GENERADO/MODIFICADO:
{contexto_archivos}

Revisa, SOLO leyendo el codigo que te paso arriba, si cumple la descripcion y el
criterio de validacion sin romper compatibilidad. NO ejecutes nada, NO uses
herramientas, NO pidas permisos: tu unico trabajo es emitir un veredicto.

REGLA DE FORMATO ESTRICTA: tu PRIMERA linea debe empezar EXACTAMENTE por una de
estas palabras clave (sin texto previo, sin asteriscos, sin preambulo):
OK: [razon breve de por que esta correcto]
RETRY: [que falta o esta mal, instruccion concreta para corregir]
FAIL: [por que no se puede completar esta tarea]"""

    for intento in range(1, MAX_REINTENTOS_REVISION + 1):
        try:
            result = subprocess.run(
                [CLAUDE_CMD, "--print"],
                input=prompt_revision, capture_output=True,
                text=True, timeout=TIMEOUT_CLAUDE, cwd=str(BASE_DIR),
                encoding="utf-8", errors="replace",
            )
            respuesta = (result.stdout or "").strip()
            # Parser tolerante: busca la PRIMERA linea que empiece por un veredicto,
            # aunque Claude haya metido preambulo antes. Si no hay ninguna,
            # NO se aprueba (cae a REVIEW_REQUIRED). Nunca se asume OK.
            m = re.search(r"(?im)^\s*(OK|RETRY|FAIL)\s*:\s*(.*)$", respuesta)
            if m:
                decision = m.group(1).upper()
                return decision, m.group(2).strip()
            log(f"Revision {intento}/{MAX_REINTENTOS_REVISION}: sin veredicto valido: {respuesta[:120]}", "WARN")
        except Exception as e:
            log(f"Revision {intento}/{MAX_REINTENTOS_REVISION}: Claude no disponible: {e}", "WARN")
        time.sleep(3)

    # Tras agotar los reintentos: NUNCA aprobar a ciegas.
    return "REVIEW_REQUIRED", "Claude no dio veredicto valido tras 3 intentos de revision"


# ============================================================
# VALIDACION REAL  (antes de commitear)
# ============================================================

def ejecutar_validacion(tarea: dict) -> tuple[bool, str]:
    """Compila los .py tocados y, si la validacion es un comando reconocido,
    lo ejecuta. Sintaxis OK no es suficiente por si sola, pero es el piso minimo."""
    # 1) py_compile de cada .py en location
    for ruta in tarea["location"].split(","):
        ruta = ruta.strip().strip("`")
        if ruta.endswith(".py"):
            path = BASE_DIR / ruta.replace("\\", "/")
            if path.exists():
                r = subprocess.run(
                    [PYTHON_311 if PYTHON_311.lower().endswith(".exe") else "py",
                     "-m", "py_compile", str(path)],
                    capture_output=True, text=True, cwd=str(BASE_DIR),
                    encoding="utf-8", errors="replace",
                )
                if r.returncode != 0:
                    return False, f"py_compile fallo en {ruta}: {(r.stderr or '')[:200]}"

    # 2) git diff --check SOLO sobre los archivos de la tarea (conflictos / whitespace).
    #    CRITICO: sin acotar a los archivos de la tarea, el propio plan (que el
    #    orquestador modifica) introduce whitespace y bloquea tareas no relacionadas.
    archivos = archivos_de_tarea(tarea)
    if archivos:
        r = subprocess.run(["git", "diff", "--check", "--"] + archivos, capture_output=True,
                           text=True, cwd=str(BASE_DIR), encoding="utf-8", errors="replace")
        if r.returncode != 0 and (r.stdout or "").strip():
            return False, f"git diff --check: {(r.stdout or '')[:200]}"

    # 3) Si la validacion declarada es un comando ejecutable, correrlo
    val = (tarea["validation"] or "").strip()
    comandos = re.findall(r"`([^`]+)`", val) or ([val] if re.match(r"^(py|python|pytest)\b", val) else [])
    for cmd_str in comandos:
        cmd_str = cmd_str.strip()
        if not re.match(r"^(py|python|pytest)\b", cmd_str):
            continue
        try:
            r = subprocess.run(cmd_str, shell=True, capture_output=True, text=True,
                               timeout=TIMEOUT_VALIDACION, cwd=str(BASE_DIR),
                               encoding="utf-8", errors="replace")
            if r.returncode != 0:
                return False, f"validacion '{cmd_str}' fallo: {((r.stdout or '')+(r.stderr or ''))[:200]}"
        except subprocess.TimeoutExpired:
            return False, f"validacion '{cmd_str}' timeout"
        except Exception as e:
            return False, f"validacion '{cmd_str}' error: {e}"

    return True, "validacion OK"


# ============================================================
# GUARD DE SEGURIDAD  (antes de commitear)
# ============================================================

def guard_pre_commit(archivos: list[str] = None) -> tuple[bool, str]:
    """Inspecciona el diff de los archivos de la tarea. Para si hay credenciales,
    conflictos o SQL destructivo. Devuelve (seguro, motivo)."""
    cmd = ["git", "diff", "--unified=0"]
    if archivos:
        cmd += ["--"] + archivos
    r = subprocess.run(cmd, capture_output=True,
                       text=True, cwd=str(BASE_DIR), encoding="utf-8", errors="replace")
    diff = (r.stdout or "")
    # Solo mirar lineas anadidas
    anadidas = "\n".join(l for l in diff.splitlines() if l.startswith("+") and not l.startswith("+++"))
    for patron in PATRONES_PELIGROSOS:
        if re.search(patron, anadidas, re.IGNORECASE):
            return False, f"Patron peligroso en el diff: /{patron}/ — requiere revision humana"
    return True, "diff seguro"


# ============================================================
# GIT COMMIT  (por tarea, nunca push)
# ============================================================

def revertir_archivos(archivos: list[str]):
    """Tras una tarea Failed, devuelve sus archivos al estado committeado para no
    dejar codigo rechazado en el arbol: restaura los trackeados y borra los nuevos."""
    for f in (archivos or []):
        subprocess.run(["git", "checkout", "HEAD", "--", f],
                       cwd=str(BASE_DIR), capture_output=True)
        subprocess.run(["git", "clean", "-f", "--", f],
                       cwd=str(BASE_DIR), capture_output=True)
    if archivos:
        log(f"Archivos revertidos tras Failed: {archivos}", "WARN")


def git_commit(id_tarea: str, descripcion: str, archivos: list[str] = None) -> bool:
    try:
        # CRITICO: stagear SOLO los archivos de la tarea, NUNCA 'git add -A'.
        # Con -A, el output rechazado de una tarea Failed se cuela en el commit
        # de la siguiente tarea exitosa (bug real observado en pruebas).
        add_cmd = ["git", "add", "--"] + archivos if archivos else ["git", "add", "-A"]
        subprocess.run(add_cmd, cwd=str(BASE_DIR), check=True, capture_output=True)
        msg = f"feat({id_tarea}): {descripcion[:60]}\n\nCo-Authored-By: Claude + DeepSeek"
        subprocess.run(["git", "commit", "-m", msg], cwd=str(BASE_DIR), check=True, capture_output=True)
        log(f"Git commit OK: {id_tarea}")
        return True
    except subprocess.CalledProcessError as e:
        log(f"Git commit no realizado (posiblemente sin cambios): {e}", "WARN")
        return False


# ============================================================
# EJECUTAR UNA TAREA
# ============================================================

def ejecutar_tarea(tarea: dict) -> tuple[str, str]:
    log("=" * 50)
    log(f"TAREA: {tarea['id']}")
    log(f"DESC:  {tarea['description'][:80]}")
    log("=" * 50)

    prompt_base = generar_prompt_aider(tarea)
    archivos = archivos_de_tarea(tarea)
    razon_retry = ""

    for intento in range(1, MAX_REINTENTOS + 1):
        log(f"Intento {intento}/{MAX_REINTENTOS}...")
        prompt_actual = prompt_base
        if intento > 1 and razon_retry:
            prompt_actual = f"{prompt_base}\n\nCORRECCION REQUERIDA (intento {intento}):\n{razon_retry}"

        exito_aider, output_aider = ejecutar_aider(prompt_actual, archivos)
        limpiar_basura()
        if not exito_aider and "error" in output_aider.lower():
            log(f"Aider fallo en intento {intento}: {output_aider[:200]}", "WARN")
            razon_retry = f"Aider reporto error: {output_aider[:500]}"
            time.sleep(5)
            continue

        log("Aider completo. Claude revisando...")
        decision, razon = claude_revisa(tarea, output_aider)
        log(f"Decision Claude: {decision} — {razon[:100]}")

        if decision == "OK":
            ok_val, val_msg = ejecutar_validacion(tarea)
            if not ok_val:
                log(f"Validacion fallo: {val_msg}", "WARN")
                return "Review Required", f"Claude aprobo pero validacion fallo: {val_msg}"
            seguro, motivo = guard_pre_commit(archivos)
            if not seguro:
                log(f"GUARD: {motivo}", "WARN")
                return "Review Required", f"Bloqueado por seguridad: {motivo}"
            git_commit(tarea["id"], tarea["description"], archivos)
            return "Completed", f"OK en intento {intento}: {razon[:80]}"

        if decision == "RETRY":
            razon_retry = razon
            log(f"RETRY solicitado: {razon[:100]}", "WARN")
            time.sleep(3)
            continue

        if decision == "REVIEW_REQUIRED":
            return "Review Required", razon

        # FAIL
        revertir_archivos(archivos)
        return "Failed", f"FAIL: {razon[:200]}"

    revertir_archivos(archivos)
    return "Failed", f"Maximo de reintentos ({MAX_REINTENTOS}) alcanzado"


# ============================================================
# MAIN
# ============================================================

def main():
    parser = argparse.ArgumentParser(description="Orquestador Claude + DeepSeek")
    parser.add_argument("--sprint", type=int, help="Ejecutar solo este sprint/fase")
    parser.add_argument("--tarea", type=str, help="Ejecutar solo esta tarea (ej: S2T0)")
    parser.add_argument("--dry-run", action="store_true", help="Ver tareas listas sin ejecutar")
    parser.add_argument("--max-tareas", type=int, default=0, help="Tope de tareas por tanda (0 = sin tope)")
    args = parser.parse_args()

    log("=" * 60)
    log("ORQUESTADOR — Claude + DeepSeek")
    log("=" * 60)

    if not os.environ.get("DEEPSEEK_API_KEY") and not args.dry_run:
        log("ERROR: configura DEEPSEEK_API_KEY en .env o como variable de entorno", "ERROR")
        sys.exit(1)

    def filtrar(t: dict) -> bool:
        if args.tarea:
            return t["id"] == args.tarea
        if args.sprint:
            return re.match(rf"[A-Z]{args.sprint}T\d+", t["id"]) is not None
        return True

    if args.dry_run:
        tareas = extraer_tareas(leer_plan())
        log("--- TAREAS LISTAS PARA EJECUTAR (dry-run) ---")
        for t in tareas_listas(tareas):
            if filtrar(t):
                log(f"  {t['id']}: {t['description'][:70]}")
        return

    ejecutadas = 0
    for _ in range(200):
        plan = leer_plan()
        tareas = extraer_tareas(plan)
        listas = [t for t in tareas_listas(tareas) if filtrar(t)]

        if not listas:
            pendientes = [t for t in tareas if t["status"] == "Not Completed" and filtrar(t)]
            revisar = [t for t in tareas if t["status"] == "Review Required" and filtrar(t)]
            if pendientes:
                log("Tareas bloqueadas por dependencias no completadas:", "WARN")
                for t in pendientes:
                    log(f"  {t['id']} → depends_on {t['depends_on']}", "WARN")
            if revisar:
                log(f"Tareas en Review Required (esperan a un humano): {[t['id'] for t in revisar]}", "WARN")
            if not pendientes and not revisar:
                log("✅ TODAS LAS TAREAS COMPLETADAS")
            break

        if args.max_tareas and ejecutadas >= args.max_tareas:
            log(f"Tope de --max-tareas ({args.max_tareas}) alcanzado. Parando tanda.")
            break

        tarea = listas[0]
        nuevo_status, log_msg = ejecutar_tarea(tarea)
        plan = leer_plan()
        plan = marcar_tarea(plan, tarea["id"], nuevo_status, log_msg)
        guardar_plan(plan)
        log(f"Tarea {tarea['id']} → {nuevo_status}: {log_msg[:80]}")
        ejecutadas += 1
        time.sleep(2)

    log("Orquestador finalizado.")


if __name__ == "__main__":
    main()
