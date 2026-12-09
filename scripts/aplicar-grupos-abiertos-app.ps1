# aplicar-grupos-abiertos-app.ps1 - App (PROXIMA build, Android e iPhone). Luciano (09/12/2026): "pasa en todas: primero se ve muerta (todo cerrado) y lo importante queda abajo".
# Siete cambios de texto (respaldo .bak-09dic2026-grupos): Preferencias y Modo perdido con titulo corto; "Apariencia", "Modo perdido - mensaje de recuperacion" y "Datos del telefono" abiertos al entrar a su pantalla; y los dos textos largos de privacidad solo en el primer arranque. Requiere aplicar-claves-limpio-app.ps1. Va en la carpeta de la APP (la que tiene app.json). Si la revision de tipos falla, deja todo como estaba.
$ErrorActionPreference = "Continue"
function Ok($t)  { Write-Host ("OK    " + $t) -ForegroundColor Green }
function Mal($t) { Write-Host ("MAL   " + $t) -ForegroundColor Red }
function Avi($t) { Write-Host ("AVISO " + $t) -ForegroundColor Yellow }
$raiz = (Get-Location).Path
function Contar([string]$donde, [string]$que) {
    if ([string]::IsNullOrEmpty($que)) { return 0 }
    $n = 0; $i = 0
    while ($true) { $i = $donde.IndexOf($que, $i, [System.StringComparison]::Ordinal); if ($i -lt 0) { break }; $n = $n + 1; $i = $i + $que.Length }
    return $n
}
function Leer([string]$ruta) {
    $bytes = [System.IO.File]::ReadAllBytes($ruta)
    $bom = ($bytes.Length -ge 3 -and $bytes[0] -eq 0xEF -and $bytes[1] -eq 0xBB -and $bytes[2] -eq 0xBF)
    $texto = [System.IO.File]::ReadAllText($ruta, [System.Text.Encoding]::UTF8)
    return @{ texto = $texto; bom = $bom; crlf = $texto.Contains("`r`n") }
}
function Ajustar([string]$t, [bool]$crlf) { $x = ($t -replace "`r`n", "`n"); if ($crlf) { $x = $x -replace "`n", "`r`n" }; return $x }
function Sha([string]$ruta) { return (Get-FileHash -Algorithm SHA256 -LiteralPath $ruta).Hash.ToLower() }

if (-not (Test-Path (Join-Path $raiz "app.json")) -or (Test-Path (Join-Path $raiz "wrangler.toml"))) { Mal "Abri PowerShell en la carpeta de la APP (la que tiene app.json), no la del panel."; return }
Ok "Carpeta correcta"
foreach ($f in @("App.tsx", "src\GruposConfiguracion.tsx")) { if (-not (Test-Path (Join-Path $raiz $f))) { Mal ("No encuentro " + $f + " en esta carpeta."); return } }
if ((Contar (Leer (Join-Path $raiz "App.tsx")).texto 'defaultOpen={grupoActual === "preferencias"}') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
if ((Contar (Leer (Join-Path $raiz "App.tsx")).texto '"fotos", "claves"].includes') -eq 0) { Mal "Falta aplicar primero aplicar-claves-limpio-app.ps1. No toco nada."; return }
$cambios = @(
    @('src\GruposConfiguracion.tsx', 'preferencias: titulo corto (entra en un renglon) y descripcion corta', 'preferencias: { titulo: "Preferencias y apariencia", resumen: "Modo noche, fondo de pantalla, teclado, modo preventivo, pantalla OLED y lo que falta enviar." },', 'preferencias: { titulo: "Preferencias", resumen: "Modo noche, fondo, teclado y modo preventivo." },'),
    @('src\GruposConfiguracion.tsx', 'perdido: titulo corto (entra en un renglon)', 'perdido: { titulo: "Modo Perdido y Cercanía",', 'perdido: { titulo: "Modo perdido",'),
    @('App.tsx', 'preferencias: "Apariencia" viene abierta al entrar al grupo', '<CollapsibleSection grupo="preferencias" title="Apariencia" subtitle="Modo noche, fondo de pantalla y teclado">', '<CollapsibleSection grupo="preferencias" title="Apariencia" subtitle="Modo noche, fondo de pantalla y teclado" defaultOpen={grupoActual === "preferencias"}>'),
    @('App.tsx', 'perdido: el mensaje de recuperacion viene abierto al entrar al grupo', '<CollapsibleSection grupo="perdido" title="Modo perdido — mensaje de recuperación">', '<CollapsibleSection grupo="perdido" title="Modo perdido — mensaje de recuperación" defaultOpen={grupoActual === "perdido"}>'),
    @('App.tsx', 'dispositivo: "Datos del telefono" viene abierto al entrar al grupo', '<CollapsibleSection grupo="permisos" title="Datos del teléfono">', '<CollapsibleSection grupo="permisos" title="Datos del teléfono" defaultOpen={grupoActual === "permisos"}>'),
    @('App.tsx', 'todas las pantallas de Ajustes: se oculta el texto de camara y ubicacion (queda solo en el primer arranque)', '{["configuracion", "perfil", "fotos", "claves"].includes(grupoActual ?? "") ? null : (', '{grupoActual !== "todo" ? null : ('),
    @('App.tsx', 'todas las pantallas de Ajustes: se oculta el texto de la clave de administrador (queda solo en el primer arranque)', '{!firstRun && !["configuracion", "perfil", "fotos", "claves"].includes(grupoActual ?? "") ? (', '{!firstRun && grupoActual === "todo" ? (')
)
$descargas = @()

# --- Revisar que todas las anclas esten exactamente una vez, en todos los archivos ---
$archivos = @{}
foreach ($c in $cambios) {
    $ruta = Join-Path $raiz $c[0]
    if (-not (Test-Path $ruta)) { Mal ("No encuentro " + $c[0]); return }
    if (-not $archivos.ContainsKey($c[0])) { $archivos[$c[0]] = Leer $ruta }
}
$ok = $true
foreach ($c in $cambios) {
    $f = $archivos[$c[0]]
    $ancla = Ajustar $c[2] $f.crlf
    $cuantos = Contar $f.texto $ancla
    if ($cuantos -eq 1) { Ok ($c[0] + ": " + $c[1] + ": 1") } else { Mal ($c[0] + ": " + $c[1] + ": " + $cuantos + " (esperaba 1)"); $ok = $false }
}
if (-not $ok) { Mal "Alguna ancla no coincide. No toco nada. Mandame esta pantalla."; return }

# --- Descargar archivos nuevos y verificar que llegaron completos ---
foreach ($d in $descargas) {
    $tmp = (Join-Path $raiz $d[1]) + ".descarga"
    try { Invoke-WebRequest -UseBasicParsing $d[0] -OutFile $tmp } catch { }
    if (-not (Test-Path $tmp) -or (Sha $tmp) -ne $d[2]) {
        foreach ($x in $descargas) { $y = (Join-Path $raiz $x[1]) + ".descarga"; if (Test-Path $y) { Remove-Item -LiteralPath $y -Force } }
        Mal ("No se pudo descargar bien " + $d[1] + ". No toque nada."); return
    }
    Ok ("Descargado y verificado: " + $d[1])
}

# --- Respaldos ---
$tocados = @($archivos.Keys) + @($descargas | ForEach-Object { $_[1] })
foreach ($t in $tocados) {
    $ruta = Join-Path $raiz $t
    if (Test-Path ($ruta + ".bak-09dic2026-grupos")) { Mal ("Ya existe " + $t + ".bak-09dic2026-grupos. No toco nada."); foreach ($x in $descargas) { $y = (Join-Path $raiz $x[1]) + ".descarga"; if (Test-Path $y) { Remove-Item -LiteralPath $y -Force } }; return }
}
$respaldados = @()
foreach ($t in $tocados) {
    $ruta = Join-Path $raiz $t
    if (Test-Path $ruta) { Copy-Item -LiteralPath $ruta -Destination ($ruta + ".bak-09dic2026-grupos"); $respaldados += $t }
}
Ok ("Respaldos creados (.bak-09dic2026-grupos): " + ($respaldados -join ", "))

# --- Aplicar ---
$esperado = @{}
foreach ($k in $archivos.Keys) { $esperado[$k] = $archivos[$k].texto.Length }
$nuevos = @{}
foreach ($k in $archivos.Keys) { $nuevos[$k] = $archivos[$k].texto }
foreach ($c in $cambios) {
    $f = $archivos[$c[0]]
    $ancla = Ajustar $c[2] $f.crlf; $reemplazo = Ajustar $c[3] $f.crlf
    $nuevos[$c[0]] = $nuevos[$c[0]].Replace($ancla, $reemplazo)
    $esperado[$c[0]] = $esperado[$c[0]] + ($reemplazo.Length - $ancla.Length)
}
foreach ($k in $archivos.Keys) { [System.IO.File]::WriteAllText((Join-Path $raiz $k), $nuevos[$k], (New-Object System.Text.UTF8Encoding($archivos[$k].bom))) }
foreach ($d in $descargas) { Move-Item -LiteralPath ((Join-Path $raiz $d[1]) + ".descarga") -Destination (Join-Path $raiz $d[1]) -Force }

# --- Verificar ---
$todoBien = $true
function Chk([string]$que, [bool]$cond) { if ($cond) { Ok $que } else { Mal $que; $script:todoBien = $false } }
foreach ($c in $cambios) {
    $v = (Leer (Join-Path $raiz $c[0]))
    Chk ($c[0] + ": " + $c[1] + " aplicado") ((Contar $v.texto (Ajustar $c[3] $v.crlf)) -eq 1)
}
foreach ($k in $archivos.Keys) {
    $largo = (Leer (Join-Path $raiz $k)).texto.Length
    Chk ($k + ": largo " + $largo + " (esperado " + $esperado[$k] + ")") ($largo -eq $esperado[$k])
}
foreach ($d in $descargas) { Chk ($d[1] + ": verificado") ((Sha (Join-Path $raiz $d[1])) -eq $d[2]) }

if (-not $todoBien) {
    Mal "Algo no salio bien. Restauro todo desde los respaldos."
    foreach ($t in $tocados) {
        $ruta = Join-Path $raiz $t
        if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-09dic2026-grupos") -Destination $ruta -Force }
        elseif (Test-Path $ruta) { Remove-Item -LiteralPath $ruta -Force }
    }
    Mal "Restaurado. Mandame esta pantalla."
    return
}
Write-Host ""
Ok "Archivos listos. Reviso que la app compile (puede tardar un minuto)..."
& npx.cmd tsc --noEmit
if ($LASTEXITCODE -ne 0) {
    Mal "La revision de tipos encontro errores (arriba). Dejo todo como estaba."
    foreach ($t in $tocados) { $ruta = Join-Path $raiz $t; if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-09dic2026-grupos") -Destination $ruta -Force } }
    Mal "Restaurado. Mandame esta pantalla."
    return
}
Write-Host ""
Ok "LISTO: la app compila bien. Cada pantalla de Ajustes abre con lo principal a la vista y sin los textos largos (sale en la PROXIMA build, Android e iPhone)."
Write-Host ""
