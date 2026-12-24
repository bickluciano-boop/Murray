# aplicar-ubicar-con-punto-posterior-panel.ps1 - Ojo Guard MS (panel, sin build de la app): "Ubicar ahora" se cumple con la ubicacion que el telefono YA mando despues del pedido.
# Por que (prueba del 23/12/2026 con el iPhone de prueba bloqueado ~2 h): iOS despierta la app en 1 s y el telefono manda un punto, pero se congela antes de mandar el "termine";
# a los 45 s el servidor daba la orden por fallida aunque ya tenia una ubicacion tomada 1 s despues del pedido, y el mapa no se refrescaba.
# Ahora, cuando el mapa pregunta y pasaron 45 s sin "termine": si la ultima ubicacion del telefono fue TOMADA despues de hacer el pedido, la orden se cumple con ese punto
# ("Ubicacion recibida" y el mapa se refresca); si no hay un punto posterior al pedido, vence como siempre. No manda ningun mail ni aviso nuevo. El camino normal no cambia.
# Cambia SOLO src\index.ts (respaldo .bak-23dic2026-ubicar). No toca el mapa ni la base de datos. Va en la carpeta del PANEL (la que tiene wrangler.toml).
# Si la publicacion falla, devuelve el archivo a como estaba. Para volver atras despues de publicar: copiar src\index.ts.bak-23dic2026-ubicar sobre src\index.ts y correr npx.cmd wrangler deploy.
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
if ((Contar $indexTexto 'cumplirUbicarConPuntoPosterior') -ne 0) { Avi "Esto ya estaba aplicado (todo o en parte). No toco nada."; return }
$cambios = @(
    @('src\index.ts', 'funcion nueva: cumplir Ubicar con un punto posterior al pedido', 'async function remoteCommands(request: Request, env: Env, url: URL) {', '// 23/12/2026: "Ubicar ahora" con el telefono muy dormido. iOS lo despierta y el telefono manda un punto por /api/native/location (que se guarda), pero a veces
// se congela antes de mandar el "termine" y la orden vence a los 45 s como "fallida" con una ubicacion ya guardada.
// Antes de darla por vencida: si la ultima ubicacion del telefono fue TOMADA despues de hacer el pedido, la orden se cumple con ese punto (sin mail ni aviso nuevo).
// Si el punto es anterior al pedido, o no hay, la orden vence como antes.
async function cumplirUbicarConPuntoPosterior(env: Env, commandId: string, createdAt: string) {
  const fila = await env.DB.prepare("SELECT d.last_location_json AS ubicacion FROM commands c JOIN devices d ON d.id=c.device_id WHERE c.id=?")
    .bind(commandId).first<{ ubicacion: string | null }>();
  if (!fila?.ubicacion) return null;
  let tomadaEn = Number.NaN;
  try { tomadaEn = Date.parse(String((JSON.parse(fila.ubicacion) as Record<string, unknown>).capturedAt ?? "")); } catch { return null; }
  if (!Number.isFinite(tomadaEn) || tomadaEn < Date.parse(createdAt)) return null;
  const ejecutadaEn = now();
  const cambio = await env.DB.prepare("UPDATE commands SET status=''executed'',executed_at=?,location_json=? WHERE id=? AND status IN (''pending'',''received'')")
    .bind(ejecutadaEn, fila.ubicacion, commandId).run();
  return cambio.meta.changes ? { ejecutadaEn, ubicacion: fila.ubicacion } : null;
}

async function remoteCommands(request: Request, env: Env, url: URL) {'),
    @('src\index.ts', 'personas: Ubicar se cumple con un punto posterior al pedido', '    if (command.type === "locate" && ["pending", "received"].includes(String(command.status)) && Date.now() - Date.parse(String(command.createdAt)) >= 45_000) {', '    // 23/12/2026: antes de darla por vencida (abajo), si el telefono ya mando una ubicacion tomada despues del pedido, la orden se cumple con ese punto.
    if (command.type === "locate" && ["pending", "received"].includes(String(command.status)) && Date.now() - Date.parse(String(command.createdAt)) >= 45_000) {
      const cumplida = await cumplirUbicarConPuntoPosterior(env, String(command.id), String(command.createdAt));
      if (cumplida) { command.status = "executed"; command.executedAt = cumplida.ejecutadaEn; command.locationJson = cumplida.ubicacion; }
    }
    if (command.type === "locate" && ["pending", "received"].includes(String(command.status)) && Date.now() - Date.parse(String(command.createdAt)) >= 45_000) {'),
    @('src\index.ts', 'equipos propios: Ubicar se cumple con un punto posterior al pedido', '    if (
      command?.type === "locate" &&', '    // 23/12/2026: antes de darla por vencida (abajo), si el telefono ya mando una ubicacion tomada despues del pedido, la orden se cumple con ese punto.
    if (command?.type === "locate" && ["pending", "received"].includes(String(command.status)) && Date.now() - Date.parse(String(command.createdAt)) >= 45_000) {
      const cumplida = await cumplirUbicarConPuntoPosterior(env, String(command.id), String(command.createdAt));
      if (cumplida) { command.status = "executed"; command.executedAt = cumplida.ejecutadaEn; command.locationJson = cumplida.ubicacion; }
    }
    if (
      command?.type === "locate" &&')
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
    if (Test-Path ($ruta + ".bak-23dic2026-ubicar")) { Mal ("Ya existe " + $t + ".bak-23dic2026-ubicar. No toco nada."); foreach ($x in $descargas) { $y = (Join-Path $raiz $x[1]) + ".descarga"; if (Test-Path $y) { Remove-Item -LiteralPath $y -Force } }; return }
}
$respaldados = @()
foreach ($t in $tocados) {
    $ruta = Join-Path $raiz $t
    if (Test-Path $ruta) { Copy-Item -LiteralPath $ruta -Destination ($ruta + ".bak-23dic2026-ubicar"); $respaldados += $t }
}
Ok ("Respaldos creados (.bak-23dic2026-ubicar): " + ($respaldados -join ", "))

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

# --- Comprobar que la funcion nueva quedo definida una vez y usada en los dos lugares ---
Chk "src\index.ts: la funcion nueva esta definida y se usa dos veces" ((Contar ((Leer (Join-Path $raiz "src\index.ts")).texto) 'cumplirUbicarConPuntoPosterior(') -eq 3)

if (-not $todoBien) {
    Mal "Algo no salio bien. Restauro todo desde los respaldos."
    foreach ($t in $tocados) {
        $ruta = Join-Path $raiz $t
        if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-23dic2026-ubicar") -Destination $ruta -Force }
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
    foreach ($t in $tocados) { $ruta = Join-Path $raiz $t; if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-23dic2026-ubicar") -Destination $ruta -Force } }
    Mal "Restaurado. Mandame esta pantalla."
    return
}
Write-Host ""
Ok "LISTO: Ubicar ahora ya se cumple con la ubicacion que el telefono mando despues del pedido (panel publicado). No hace falta cerrar nada en la app."
Write-Host "Si hiciera falta volver atras: copiar src\index.ts.bak-23dic2026-ubicar sobre src\index.ts y correr npx.cmd wrangler deploy." -ForegroundColor Yellow
Write-Host ""
