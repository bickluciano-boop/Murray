# aplicar-foto-audio-silencioso-propios-panel.ps1 - Ojo Guard MS (panel, sin build de la app): el aviso de "Foto y audio" a TUS telefonos deja de sonar y de decir que van a sacar una captura.
# Por que (pedido de Luciano, 23-24/12/2026): si le roban el telefono, un aviso con ruido y con el texto "Abre Ojo Guard para realizar la captura autorizada" delata la captura y el ladron lo apaga.
# Ahora, para tus equipos propios, el aviso dice solo "Ojo Guard / Actualizando app", sin sonido y, en iPhone, en modo pasivo (queda en la lista de avisos, no prende la pantalla). Es el mismo aviso que Ubicar ahora.
# NO cambian: las personas de tu Familia (su aviso de Foto y audio sigue sonando), Hacer sonar, Modo perdido, SOS, Seguir en vivo ni el aviso silencioso que despierta la app.
# Ojo: en iPhone la camara solo arranca con Ojo Guard abierta; un aviso silencioso no hace que la foto se saque sola. Con la app cerrada la orden espera hasta que alguien abra Ojo Guard (vence a la hora).
# Necesita el arreglo de Ubicar ahora (aplicar-ubicar-actualizando-app-panel.ps1, ya publicado): si no esta, no toca nada.
# Cambia SOLO src\index.ts (respaldo .bak-24dic2026-foto). No toca el mapa ni la base de datos. Va en la carpeta del PANEL (la que tiene wrangler.toml).
# Si la publicacion falla, devuelve el archivo a como estaba. Para volver atras despues de publicar: copiar src\index.ts.bak-24dic2026-foto sobre src\index.ts y correr npx.cmd wrangler deploy.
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

function ShaTexto([string]$t) {
    $bytes = [System.Text.Encoding]::UTF8.GetBytes(($t -replace "`r`n", "`n"))
    $hash = [System.Security.Cryptography.SHA256]::Create().ComputeHash($bytes)
    return (($hash | ForEach-Object { $_.ToString("x2") }) -join "")
}
if (-not (Test-Path (Join-Path $raiz "wrangler.toml"))) { Mal "Abri PowerShell en la carpeta del PANEL (la que tiene wrangler.toml), no la de la app."; return }
Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "src\index.ts"))) { Mal "No encuentro src\index.ts en esta carpeta."; return }
$indexTexto = (Leer (Join-Path $raiz "src\index.ts")).texto
if ((Contar $indexTexto 'if (type === "capture-evidence" && !aviso) aviso = {') -ne 0) { Avi "Esto ya estaba aplicado. No toco nada."; return }
if ((Contar $indexTexto 'if (type === "locate") aviso = {') -ne 1) { Mal "Falta el arreglo de Ubicar ahora (aplicar-ubicar-actualizando-app-panel.ps1). No toco nada. Mandame esta pantalla."; return }
Ok "El arreglo de Ubicar ahora esta aplicado"
$cambios = @(
    @('src\index.ts', 'foto y audio (telefono propio): aviso corto y sin sonido', '  if (type === "locate") aviso = { title: "Ojo Guard", body: "Actualizando app", silencioso: true };
', '  if (type === "locate") aviso = { title: "Ojo Guard", body: "Actualizando app", silencioso: true };
  // 24/12/2026 (pedido de Luciano): el aviso de "Foto y audio" a un telefono propio no debe sonar ni decir que van a sacar una captura (si el telefono lo tiene un ladron, lo apagaria).
  // Sale igual que "Ubicar ahora": corto, sin sonido y en iPhone en modo pasivo. Las personas de Familia traen su propio aviso (familyMinorNotice) y no cambian.
  if (type === "capture-evidence" && !aviso) aviso = { title: "Ojo Guard", body: "Actualizando app", silencioso: true };
'),
    @('src\index.ts', 'foto y audio (telefono propio): modo pasivo en iPhone', '      ...(type === "locate" ? { interruptionLevel: "passive" } : {}),
', '      // "Foto y audio" a un telefono propio: tambien pasivo (el aviso silencioso de arriba).
      ...((type === "locate" || (type === "capture-evidence" && aviso?.silencioso)) ? { interruptionLevel: "passive" } : {}),
')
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
    if (Test-Path ($ruta + ".bak-24dic2026-foto")) { Mal ("Ya existe " + $t + ".bak-24dic2026-foto. No toco nada."); foreach ($x in $descargas) { $y = (Join-Path $raiz $x[1]) + ".descarga"; if (Test-Path $y) { Remove-Item -LiteralPath $y -Force } }; return }
}
$respaldados = @()
foreach ($t in $tocados) {
    $ruta = Join-Path $raiz $t
    if (Test-Path $ruta) { Copy-Item -LiteralPath $ruta -Destination ($ruta + ".bak-24dic2026-foto"); $respaldados += $t }
}
Ok ("Respaldos creados (.bak-24dic2026-foto): " + ($respaldados -join ", "))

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

# --- Comprobar que el aviso silencioso quedo una sola vez y que el de Ubicar ahora sigue ---
$despues = (Leer (Join-Path $raiz "src\index.ts")).texto
Chk "src\index.ts: Foto y audio (telefono propio) con aviso silencioso: 1" ((Contar $despues 'if (type === "capture-evidence" && !aviso) aviso = {') -eq 1)
Chk "src\index.ts: Ubicar ahora sigue igual: 1" ((Contar $despues 'if (type === "locate") aviso = {') -eq 1)

if (-not $todoBien) {
    Mal "Algo no salio bien. Restauro todo desde los respaldos."
    foreach ($t in $tocados) {
        $ruta = Join-Path $raiz $t
        if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-24dic2026-foto") -Destination $ruta -Force }
        elseif (Test-Path $ruta) { Remove-Item -LiteralPath $ruta -Force }
    }
    Mal "Restaurado. Mandame esta pantalla."
    return
}
Write-Host ""
Ok "Archivos listos. Ahora publico el panel..."
& npx.cmd wrangler deploy
if ($LASTEXITCODE -ne 0) {
    Mal "No se pudo publicar el panel. Devuelvo el archivo a como estaba."
    foreach ($t in $tocados) { $ruta = Join-Path $raiz $t; if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-24dic2026-foto") -Destination $ruta -Force } }
    Mal "Restaurado. Mandame esta pantalla."
    return
}
Write-Host ""
Ok "LISTO: el aviso de Foto y audio a tus telefonos ahora dice solo Actualizando app, sin sonido y en modo pasivo (panel publicado). Las personas de la familia no cambian."
Write-Host "Si hiciera falta volver atras: copiar src\index.ts.bak-24dic2026-foto sobre src\index.ts y correr npx.cmd wrangler deploy." -ForegroundColor Yellow
Write-Host ""
