# aplicar-mapa-lote1c-panel.ps1 - Ojo Guard MS: el cartel "Ubicacion recibida" se borra solo, la bateria de la lista muestra el numero y los iconos de la derecha del mapa (en la app) llevan su nombre.
# Cambia SOLO src\panel-mapa.txt, src\panel-mapa.css y src\panel-explanations.css. Respaldo .bak-16dic2026-lote1c. Va en la carpeta del PANEL. Al final publica el panel solo (no necesita build de la app).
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
foreach ($t in @("src\panel-mapa.txt", "src\panel-mapa.css", "src\panel-explanations.css")) { if (-not (Test-Path (Join-Path $raiz $t))) { Mal ("No encuentro " + $t + " en esta carpeta."); return } }
if ((Contar (Leer (Join-Path $raiz "src\panel-explanations.css")).texto 'ogm-ctrl.ogm-ctrl') -ne 0) { Avi "Esto ya estaba aplicado. No toco nada."; return }
$cambios = @(
    @('src\panel-mapa.txt', 'cartel: Ubicacion recibida / Sonido detenido se borran solos', ': "Sonido detenido.");
        estado.ultimoRecorrido = 0;', ': "Sonido detenido.");
        // "Ubicacion recibida." y "Sonido detenido." se borran solos a los 6 segundos (antes quedaban en la tarjeta hasta cerrarla).
        if (tipo !== "alarm") {
          const idAviso = equipo.id, textoAviso = estado.mensajeOrden?.texto;
          setTimeout(() => { if (estado.mensajeOrden?.id === idAviso && estado.mensajeOrden?.texto === textoAviso) mensajeTarjeta("", idAviso); }, 6000);
        }
        estado.ultimoRecorrido = 0;'),
    @('src\panel-mapa.txt', 'bateria en la lista: con numero', 'Math.min(100, e.bateria))}%"></i></span>`;', 'Math.min(100, e.bateria))}%"></i></span> ${Math.round(e.bateria)}%`;'),
    @('src\panel-mapa.css', 'bateria: el relleno se ve', '.ogm-bat i { display: block; height: 100%; background: var(--ogm-suave); border-radius: 1px; }', '.ogm-bat i { display: block; height: 100%; background: var(--ogm-texto); border-radius: 1px; }'),
    @('src\panel-explanations.css', 'iconos de la derecha con nombre (solo en la app)', 'html.app-mapa #og-mapa .ogm-ctrl .ogm-capas button.ogm-brujula.hidden { display: none; }', 'html.app-mapa #og-mapa .ogm-ctrl .ogm-capas button.ogm-brujula.hidden { display: none; }
/* Los iconos de la derecha llevan su nombre debajo (antes no se entendia que hacia cada uno). */
html.app-mapa #og-mapa .ogm-ctrl.ogm-ctrl button[data-ogm="centrar"], html.app-mapa #og-mapa .ogm-ctrl.ogm-ctrl button[data-ogm="invitar"], html.app-mapa #og-mapa .ogm-ctrl.ogm-ctrl .ogm-capas button:not(.ogm-brujula) { display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 1px; width: 48px; height: 46px; padding: 2px 0; }
html.app-mapa #og-mapa .ogm-ctrl.ogm-ctrl button[data-ogm="centrar"]::after, html.app-mapa #og-mapa .ogm-ctrl.ogm-ctrl button[data-ogm="invitar"]::after, html.app-mapa #og-mapa .ogm-ctrl.ogm-ctrl .ogm-capas button:not(.ogm-brujula)::after { font: 700 9px/1.1 system-ui, sans-serif; letter-spacing: 0; color: var(--ogm-texto); }
html.app-mapa #og-mapa .ogm-ctrl.ogm-ctrl button[data-ogm="centrar"]::after { content: "Centrar"; }
html.app-mapa #og-mapa .ogm-ctrl.ogm-ctrl button[data-ogm="invitar"]::after { content: "Invitar"; }
html.app-mapa #og-mapa .ogm-ctrl.ogm-ctrl .ogm-capas button:not(.ogm-brujula)::after { content: "Capas"; }')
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
    if (Test-Path ($ruta + ".bak-16dic2026-lote1c")) { Mal ("Ya existe " + $t + ".bak-16dic2026-lote1c. No toco nada."); foreach ($x in $descargas) { $y = (Join-Path $raiz $x[1]) + ".descarga"; if (Test-Path $y) { Remove-Item -LiteralPath $y -Force } }; return }
}
$respaldados = @()
foreach ($t in $tocados) {
    $ruta = Join-Path $raiz $t
    if (Test-Path $ruta) { Copy-Item -LiteralPath $ruta -Destination ($ruta + ".bak-16dic2026-lote1c"); $respaldados += $t }
}
Ok ("Respaldos creados (.bak-16dic2026-lote1c): " + ($respaldados -join ", "))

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
        if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-16dic2026-lote1c") -Destination $ruta -Force }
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
Ok "LISTO: el cartel se borra solo, la bateria muestra el numero y los iconos de la derecha tienen nombre (se ve al abrir el mapa)."
Write-Host ""
