# aplicar-mapa-lote1a-panel.ps1 - Ojo Guard MS: textos del mapa (lista de cambios del 16/12/2026, lote 1a, sin build de la app): "Foto del intruso", "Precision: N metros", "Cerca de vos", "Elegir dia", aviso de "Ubicar ahora" y entrada sin "MS".
# Cambia SOLO textos de src\panel-mapa.txt y src\panel-app.txt (el mapa no se mueve). Respaldo .bak-16dic2026-lote1a. Va en la carpeta del PANEL. Al final publica el panel solo.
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

if (-not (Test-Path (Join-Path $raiz "wrangler.toml"))) { Mal "Abri PowerShell en la carpeta del PANEL (la que tiene wrangler.toml), no la de la app."; return }
Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "src\panel-mapa.txt"))) { Mal "No encuentro src\panel-mapa.txt en esta carpeta."; return }
if (-not (Test-Path (Join-Path $raiz "src\panel-app.txt"))) { Mal "No encuentro src\panel-app.txt en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "src\panel-mapa.txt")).texto 'Foto del intruso') -ne 0) { Avi "Esto ya estaba aplicado. No toco nada."; return }
$cambios = @(
    @('src\panel-mapa.txt', 'aviso: donde esta el boton Ubicar ahora', 'aviso("Todavía no hay ubicaciones. Toca «Ubicar ahora» para pedir la primera.");', 'aviso("Todavía no hay ubicaciones. Tocá un dispositivo y después «Ubicar ahora».");'),
    @('src\panel-mapa.txt', 'boton Evidencia: Foto del intruso / Foto y audio', 'baldosa("capture-evidence", ICONO_EVIDENCIA, "Evidencia", e.tipo === "persona"', 'baldosa("capture-evidence", ICONO_EVIDENCIA, e.tipo === "persona" ? "Foto y audio" : "Foto del intruso", e.tipo === "persona"'),
    @('src\panel-mapa.txt', 'tarjeta de la app: Precision', '`Margen de error ±${Math.round(e.precision)} m`', '`Precisión: ${Math.round(e.precision)} metros`'),
    @('src\panel-mapa.txt', 'tarjeta de la compu: Precision', '<em>Margen de error</em>${elegido.precision === null ? "—" : `±${Math.round(elegido.precision)} m`}', '<em>Precisión</em>${elegido.precision === null ? "—" : `${Math.round(elegido.precision)} metros`}'),
    @('src\panel-mapa.txt', 'Cerca de vos', 'return "Cerca";', 'return "Cerca de vos";'),
    @('src\panel-mapa.txt', 'Un dia -> Elegir dia', '<button type="button" data-rango="dia">Un día</button>', '<button type="button" data-rango="dia">Elegir día</button>'),
    @('src\panel-mapa.txt', 'tarjeta de la app: sin ubicacion no se repite', '(e.lat !== null ? `${e.lat.toFixed(5)}, ${e.lng.toFixed(5)}` : "Todavía sin ubicación"))}</small></div>', '(e.lat !== null ? `${e.lat.toFixed(5)}, ${e.lng.toFixed(5)}` : (puedeOrdenar(e) ? "Tocá «Ubicar ahora» para pedir su ubicación." : "Todavía no mandó su ubicación.")))}</small></div>'),
    @('src\panel-app.txt', 'entrada: sin el nombre interno (1)', '"Acceso confirmado. Abriendo Ojo Guard MS…"', '"Acceso confirmado. Abriendo Ojo Guard…"'),
    @('src\panel-app.txt', 'entrada: sin el nombre interno (2)', '"Acceso seguro creado. Abriendo Ojo Guard MS…"', '"Acceso seguro creado. Abriendo Ojo Guard…"'),
    @('src\panel-app.txt', 'entrada: sin el nombre interno (3)', 'message.textContent = "Código aceptado. Abriendo Ojo Guard MS…"', 'message.textContent = "Código aceptado. Abriendo Ojo Guard…"'),
    @('src\panel-app.txt', 'entrada: sin el nombre interno (4)', '"Código de verificación creado. Abriendo Ojo Guard MS…"', '"Código de verificación creado. Abriendo Ojo Guard…"'),
    @('src\panel-app.txt', 'entrada: sin el nombre interno (5)', ': "Código aceptado. Abriendo Ojo Guard MS…"', ': "Código aceptado. Abriendo Ojo Guard…"')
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
    if (Test-Path ($ruta + ".bak-16dic2026-lote1a")) { Mal ("Ya existe " + $t + ".bak-16dic2026-lote1a. No toco nada."); foreach ($x in $descargas) { $y = (Join-Path $raiz $x[1]) + ".descarga"; if (Test-Path $y) { Remove-Item -LiteralPath $y -Force } }; return }
}
$respaldados = @()
foreach ($t in $tocados) {
    $ruta = Join-Path $raiz $t
    if (Test-Path $ruta) { Copy-Item -LiteralPath $ruta -Destination ($ruta + ".bak-16dic2026-lote1a"); $respaldados += $t }
}
Ok ("Respaldos creados (.bak-16dic2026-lote1a): " + ($respaldados -join ", "))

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
        if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-16dic2026-lote1a") -Destination $ruta -Force }
        elseif (Test-Path $ruta) { Remove-Item -LiteralPath $ruta -Force }
    }
    Mal "Restaurado. Mandame esta pantalla."
    return
}
Write-Host ""
Ok "Archivos listos. Ahora publico el panel..."
& npx.cmd wrangler deploy
if ($LASTEXITCODE -ne 0) { Mal "No se pudo publicar el panel. Mandame esta pantalla."; return }
Write-Host ""
Ok "LISTO: textos del mapa nuevos publicados (Foto del intruso, Precision, Cerca de vos, Elegir dia)."
Write-Host ""
