# aplicar-ubicar-actualizando-app-panel.ps1 - Ojo Guard MS (solo servidor, sin build): "Ubicar ahora" deja de decir quien miro y de sonar.
# Motivo (22-23/12/2026, pedido de Luciano): avisar cada vez que alguien pide la ubicacion es muy atosigante. Ahora el aviso dice solo "Actualizando app", sin sonido, y en iPhone en modo pasivo (queda en la lista de avisos, no prende la pantalla).
# Vale para tus equipos, para las personas de la familia y para el reintento automatico. NO cambian: Hacer sonar, Foto y audio, Modo perdido, SOS ni Seguir en vivo. El aviso silencioso que despierta la app no se toca.
# Cambia SOLO src\index.ts (respaldo .bak-23dic2026-actualizando). Va en la carpeta del PANEL (la que tiene wrangler.toml). Al final publica el panel solo (produccion).
# Para volver atras: copiar src\index.ts.bak-23dic2026-actualizando sobre src\index.ts y correr npx.cmd wrangler deploy.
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
if (-not (Test-Path (Join-Path $raiz "src\index.ts"))) { Mal "No encuentro src\index.ts en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "src\index.ts")).texto 'if (type === "locate") aviso = {') -ne 0) { Avi "Esto ya estaba aplicado. No toco nada."; return }
$cambios = @(
    @('src\index.ts', 'ubicar ahora: aviso corto y sin sonido (equipos propios, familia y reintento)', '  if (!pushToken || !/^(ExponentPushToken|ExpoPushToken)\[.+\]$/.test(pushToken)) return false;
  const content: Record<CommandType, { title: string; body: string; kind: string }> = {
', '  if (!pushToken || !/^(ExponentPushToken|ExpoPushToken)\[.+\]$/.test(pushToken)) return false;
  // 23/12/2026 (pedido de Luciano: avisar cada vez que alguien pide la ubicacion es muy atosigante): "Ubicar ahora" ya no dice quien miro ni suena.
  // Sale un aviso corto, sin sonido, y en iPhone en modo pasivo (queda en la lista de avisos, no prende la pantalla). Vale para equipos propios, Familia y el reintento del cron.
  // El aviso de datos (_contentAvailable), que es el que despierta la app, no cambia.
  if (type === "locate") aviso = { title: "Ojo Guard", body: "Actualizando app", silencioso: true };
  const content: Record<CommandType, { title: string; body: string; kind: string }> = {
'),
    @('src\index.ts', 'ubicar ahora: modo pasivo en iPhone', '      ...(type === "alarm" ? { interruptionLevel: "time-sensitive" } : {}),
', '      ...(type === "alarm" ? { interruptionLevel: "time-sensitive" } : {}),
      // "Ubicar ahora": modo pasivo de iOS (entra a la lista de avisos sin prender la pantalla ni sonar).
      ...(type === "locate" ? { interruptionLevel: "passive" } : {}),
'),
    @('src\index.ts', 'ubicar ahora: texto de Familia', '  if (type === "locate") return { titulo: "Ojo Guard", texto: `${quien} vio d\u00f3nde est\u00e1s.`, asunto: null, silencioso: true };
', '  if (type === "locate") return { titulo: "Ojo Guard", texto: "Actualizando app", asunto: null, silencioso: true };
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
    if (Test-Path ($ruta + ".bak-23dic2026-actualizando")) { Mal ("Ya existe " + $t + ".bak-23dic2026-actualizando. No toco nada."); foreach ($x in $descargas) { $y = (Join-Path $raiz $x[1]) + ".descarga"; if (Test-Path $y) { Remove-Item -LiteralPath $y -Force } }; return }
}
$respaldados = @()
foreach ($t in $tocados) {
    $ruta = Join-Path $raiz $t
    if (Test-Path $ruta) { Copy-Item -LiteralPath $ruta -Destination ($ruta + ".bak-23dic2026-actualizando"); $respaldados += $t }
}
Ok ("Respaldos creados (.bak-23dic2026-actualizando): " + ($respaldados -join ", "))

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
        if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-23dic2026-actualizando") -Destination $ruta -Force }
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
Ok "LISTO: Ubicar ahora avisa solo Actualizando app, sin sonido y en modo pasivo (panel publicado)."
Write-Host "Si hiciera falta volver atras: copiar src\index.ts.bak-23dic2026-actualizando sobre src\index.ts y correr npx.cmd wrangler deploy." -ForegroundColor Yellow
Write-Host ""
