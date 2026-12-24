# aplicar-ubicar-cuando-la-app-falla-panel.ps1 - Ojo Guard MS (panel, sin build de la app): "Ubicar ahora" tambien se cumple cuando la APP informa que fallo pero el telefono YA mando una ubicacion posterior al pedido.
# Por que (prueba del 23/12/2026 22:29, iPhone de prueba dormido 2 h 21 min): el telefono desperto, mando un punto 1,4 s despues del pedido y 23 s despues la app informo "fallo" (la conexion de red se perdio);
# el arreglo anterior solo actuaba si la orden seguia abierta a los 45 s, asi que no alcanzo, y el mapa mostro el texto tecnico del error aunque la ubicacion nueva ya estaba guardada.
# Ahora, cuando la app informa "fallo" para una orden de ubicar que sigue abierta: si el telefono ya mando una ubicacion TOMADA despues de hacer el pedido, la orden se cumple con ese punto
# ("Ubicacion recibida"); si no hay un punto posterior al pedido, la falla se informa como siempre. No manda ningun mail ni aviso nuevo.
# Necesita el arreglo anterior (aplicar-ubicar-con-punto-posterior-panel.ps1, ya publicado): si no esta, no toca nada.
# Cambia SOLO src\index.ts (respaldo .bak-23dic2026-ubicar2). No toca el mapa ni la base de datos. Va en la carpeta del PANEL (la que tiene wrangler.toml).
# Si la publicacion falla, devuelve el archivo a como estaba. Para volver atras despues de publicar: copiar src\index.ts.bak-23dic2026-ubicar2 sobre src\index.ts y correr npx.cmd wrangler deploy.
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
if ((Contar $indexTexto 'cumplirUbicarConPuntoPosterior(env, commandId, ordenAbierta.createdAt)') -ne 0) { Avi "Esto ya estaba aplicado. No toco nada."; return }
if ((Contar $indexTexto 'cumplirUbicarConPuntoPosterior(') -lt 3) { Mal "Falta el arreglo anterior (aplicar-ubicar-con-punto-posterior-panel.ps1). No toco nada. Mandame esta pantalla."; return }
Ok "El arreglo anterior esta aplicado"
$cambios = @(
    ,@('src\index.ts', 'nativeStatus: Ubicar se cumple con un punto posterior aunque la app informe que fallo', '  const stampColumn = status === "received" ? "received_at" : status === "executed" ? "executed_at" : "failed_at";', '  // 23/12/2026: si la app informa que "Ubicar ahora" fallo (por ej. "la conexion de red se perdio" al despertar tras horas dormido) pero el telefono YA mando una ubicacion
  // tomada despues del pedido, la orden se cumple con ese punto (sin mail ni aviso nuevo). Si no hay punto posterior al pedido, la falla se informa como siempre.
  if (status === "failed") {
    const ordenAbierta = await env.DB.prepare("SELECT type,created_at AS createdAt FROM commands WHERE id=? AND device_id=? AND status IN (''pending'',''received'')")
      .bind(commandId, deviceId).first<{ type: string; createdAt: string }>();
    if (ordenAbierta?.type === "locate") {
      const cumplida = await cumplirUbicarConPuntoPosterior(env, commandId, ordenAbierta.createdAt);
      if (cumplida) return json({ updated: true, commandId, status: "executed" });
    }
  }
  const stampColumn = status === "received" ? "received_at" : status === "executed" ? "executed_at" : "failed_at";')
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
    if (Test-Path ($ruta + ".bak-23dic2026-ubicar2")) { Mal ("Ya existe " + $t + ".bak-23dic2026-ubicar2. No toco nada."); foreach ($x in $descargas) { $y = (Join-Path $raiz $x[1]) + ".descarga"; if (Test-Path $y) { Remove-Item -LiteralPath $y -Force } }; return }
}
$respaldados = @()
foreach ($t in $tocados) {
    $ruta = Join-Path $raiz $t
    if (Test-Path $ruta) { Copy-Item -LiteralPath $ruta -Destination ($ruta + ".bak-23dic2026-ubicar2"); $respaldados += $t }
}
Ok ("Respaldos creados (.bak-23dic2026-ubicar2): " + ($respaldados -join ", "))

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

# --- Comprobar que la funcion se usa ahora en cuatro lugares (la definicion + tres usos) ---
Chk "src\index.ts: la funcion se define una vez y se usa tres veces" ((Contar ((Leer (Join-Path $raiz "src\index.ts")).texto) 'cumplirUbicarConPuntoPosterior(') -eq 4)

if (-not $todoBien) {
    Mal "Algo no salio bien. Restauro todo desde los respaldos."
    foreach ($t in $tocados) {
        $ruta = Join-Path $raiz $t
        if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-23dic2026-ubicar2") -Destination $ruta -Force }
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
    foreach ($t in $tocados) { $ruta = Join-Path $raiz $t; if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-23dic2026-ubicar2") -Destination $ruta -Force } }
    Mal "Restaurado. Mandame esta pantalla."
    return
}
Write-Host ""
Ok "LISTO: si la app avisa que Ubicar ahora fallo pero el telefono ya mando una ubicacion posterior al pedido, la orden se cumple con ese punto (panel publicado). No hace falta cerrar nada en la app."
Write-Host "Si hiciera falta volver atras: copiar src\index.ts.bak-23dic2026-ubicar2 sobre src\index.ts y correr npx.cmd wrangler deploy." -ForegroundColor Yellow
Write-Host ""
