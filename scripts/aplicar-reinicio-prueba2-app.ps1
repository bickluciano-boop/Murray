# aplicar-reinicio-prueba2-app.ps1 - App (PROXIMA build iPhone): arregla "Reiniciar como cliente nuevo" (solo pruebas) cuando el telefono NO esta vinculado: antes se cortaba con "no hay nada para borrar" y no limpiaba el llavero.
# Ahora, en modo prueba, sin vinculo (o con 401 del servidor) igual limpia lo local: llavero, AsyncStorage, evidencias e identidad. El toque normal y los clientes comunes NO cambian.
# Cambia SOLO src\BorrarCuenta.tsx (respaldo .bak-16dic2026-reinicio2). Va en la carpeta de la APP. Requiere haber aplicado antes aplicar-reinicio-prueba-app.ps1. No toca el panel.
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
if (-not (Test-Path (Join-Path $raiz "src\BorrarCuenta.tsx"))) { Mal "No encuentro src\BorrarCuenta.tsx en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "src\BorrarCuenta.tsx")).texto 'CLAVES_LLAVERO') -eq 0) { Mal "Falta aplicar antes aplicar-reinicio-prueba-app.ps1 (no esta CLAVES_LLAVERO en BorrarCuenta.tsx)."; return }
if ((Contar (Leer (Join-Path $raiz "src\BorrarCuenta.tsx")).texto 'yaDesvinculado') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
$cambios = @(
    @('src\BorrarCuenta.tsx', 'resultado: marca de "sin vinculo"', 'type Resultado = { ok: true; parcial: boolean } | { ok: false; mensaje: string };', 'type Resultado = { ok: true; parcial: boolean } | { ok: false; mensaje: string; sinVinculo?: boolean };'),
    @('src\BorrarCuenta.tsx', 'sin vinculo: lo marca', 'if (!enrollment) return { ok: false, mensaje:', 'if (!enrollment) return { ok: false, sinVinculo: true, mensaje:'),
    @('src\BorrarCuenta.tsx', '401: lo marca', 'if (respuesta.status === 401 || dato.error === "unauthorized") return { ok: false, mensaje:', 'if (respuesta.status === 401 || dato.error === "unauthorized") return { ok: false, sinVinculo: true, mensaje:'),
    @('src\BorrarCuenta.tsx', 'modo prueba: sin vinculo igual limpia lo local', '      const r = await borrarEnServidor();
      if (!r.ok) {
        setAviso(r.mensaje);
        return;
      }
      await limpiarTelefono(modoPrueba);
      setTerminado(r.parcial ? "parcial" : "completo");', '      const r = await borrarEnServidor();
      // Modo prueba: si el telefono ya no esta vinculado (o el servidor ya no reconoce el vinculo) no hay nada que borrar alla, pero igual se limpia lo local (llavero incluido).
      const yaDesvinculado = modoPrueba && !r.ok && r.sinVinculo === true;
      if (!r.ok && !yaDesvinculado) {
        setAviso(r.mensaje);
        return;
      }
      await limpiarTelefono(modoPrueba);
      setTerminado(r.ok && r.parcial ? "parcial" : "completo");')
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
    if (Test-Path ($ruta + ".bak-16dic2026-reinicio2")) { Mal ("Ya existe " + $t + ".bak-16dic2026-reinicio2. No toco nada."); foreach ($x in $descargas) { $y = (Join-Path $raiz $x[1]) + ".descarga"; if (Test-Path $y) { Remove-Item -LiteralPath $y -Force } }; return }
}
$respaldados = @()
foreach ($t in $tocados) {
    $ruta = Join-Path $raiz $t
    if (Test-Path $ruta) { Copy-Item -LiteralPath $ruta -Destination ($ruta + ".bak-16dic2026-reinicio2"); $respaldados += $t }
}
Ok ("Respaldos creados (.bak-16dic2026-reinicio2): " + ($respaldados -join ", "))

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
        if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-16dic2026-reinicio2") -Destination $ruta -Force }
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
    foreach ($t in $tocados) { $ruta = Join-Path $raiz $t; if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-16dic2026-reinicio2") -Destination $ruta -Force } }
    Mal "Restaurado. Mandame esta pantalla."
    return
}
Write-Host ""
Ok "LISTO: la app compila bien. Reiniciar como cliente nuevo ahora tambien funciona sin cuenta vinculada (solo pruebas): sale en la PROXIMA build de iPhone."
Write-Host ""
