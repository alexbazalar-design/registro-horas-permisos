# iniciar.ps1 — Prepara el entorno y abre Claude Code en la raiz del proyecto.
# La skill sustituye los {{...}} al generar este archivo.
# Uso:  powershell -ExecutionPolicy Bypass -File .\iniciar.ps1

$ErrorActionPreference = "Stop"

# --- 1. Ir a la raiz del proyecto ---
$ProjectRoot = "C:\Claude Code\registro-horas-permisos"
Set-Location $ProjectRoot
Write-Host "[iniciar] Proyecto: $ProjectRoot"

# --- 2. PATH: Claude Code y Python/Aider ---
$ClaudeBin = "C:\Users\AlexisIvanBazalarAnt\AppData\Roaming\npm"
$PythonBin = "C:\Users\AlexisIvanBazalarAnt\AppData\Local\Programs\Python\Python311"
foreach ($p in @($ClaudeBin, $PythonBin)) {
    if ($p -and (Test-Path $p) -and ($env:Path -notlike "*$p*")) {
        $env:Path = "$p;$env:Path"
    }
}

# --- 3. Cargar DEEPSEEK_API_KEY desde .env (nunca hardcodear la clave) ---
$envFile = Join-Path $ProjectRoot ".env"
if (Test-Path $envFile) {
    Get-Content $envFile | ForEach-Object {
        if ($_ -match "^\s*DEEPSEEK_API_KEY\s*=\s*(.+)\s*$") {
            $env:DEEPSEEK_API_KEY = $matches[1].Trim().Trim('"')
        }
    }
}
if (-not $env:DEEPSEEK_API_KEY) {
    Write-Host "[iniciar] AVISO: DEEPSEEK_API_KEY no encontrada en .env" -ForegroundColor Yellow
} else {
    Write-Host "[iniciar] DEEPSEEK_API_KEY cargada (oculta)."
}

# --- 4. Chequeo pre-vuelo rapido ---
Write-Host "[iniciar] Pre-vuelo:"
try { py -3.11 -m aider --version 2>$null | Select-Object -First 1 | ForEach-Object { Write-Host "  aider: $_" } } catch { Write-Host "  aider: NO DISPONIBLE" -ForegroundColor Yellow }
try { claude --version 2>$null | Select-Object -First 1 | ForEach-Object { Write-Host "  claude: $_" } } catch { Write-Host "  claude: NO DISPONIBLE" -ForegroundColor Yellow }

Write-Host ""
Write-Host "[iniciar] Listo. Comandos utiles:" -ForegroundColor Green
Write-Host "  py -3.11 orquestador.py --dry-run        # ver tareas listas"
Write-Host "  py -3.11 orquestador.py --sprint N       # ejecutar una fase"
Write-Host "  Get-Content .\orquestador.log -Wait      # seguir el log en vivo"
Write-Host ""

# --- 5. Abrir Claude Code (opcional; comenta si solo quieres el orquestador) ---
# claude
