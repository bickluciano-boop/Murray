# aplicar-barra-chica-app.ps1 - App (PROXIMA build, Android e iPhone). Luciano (02/12/2026, viendo la 220): "el SOS es mas grande y mas grotesco; unificar para que todas se vean iguales; cuanto mas chico y menos cargado, mejor".
# Barra de abajo: botones un poco mas bajos y con letra que no crece con la fuente aumentada; el SOS pasa de rojo macizo a un boton suave (fondo claro, borde y letra rojos) del mismo tamano que los otros. Perfil: "Camara" y "Galeria" mas chicos y en la misma fila, y "Asi te ven" mas corto.
# Reemplaza src\FotoPerfil.tsx y src\MiNombre.tsx y cambia unas lineas de src\SosBlock.tsx y src\GruposConfiguracion.tsx. Requiere aplicar-perfil-limpio-app.ps1. Respaldo .bak-barrachica. Va en la carpeta de la APP (la que tiene app.json). Si la revision de tipos falla, deja todo como estaba.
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
foreach ($f in @("src\FotoPerfil.tsx", "src\MiNombre.tsx", "src\SosBlock.tsx", "src\GruposConfiguracion.tsx")) { if (-not (Test-Path (Join-Path $raiz $f))) { Mal ("No encuentro " + $f + " en esta carpeta."); return } }
if ((Contar (Leer (Join-Path $raiz "src\SosBlock.tsx")).texto 'cuadradoRelleno') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
if ((Contar (Leer (Join-Path $raiz "src\SosBlock.tsx")).texto 'cuadradoCaja: { flex: 0.8 },') -eq 0) { Mal "Falta aplicar primero aplicar-perfil-limpio-app.ps1. No toco nada."; return }
$cambios = @(
    @('src\SosBlock.tsx', 'sos: la caja vuelve a ocupar lo mismo que cada boton de la barra', 'cuadradoCaja: { flex: 0.8 },', 'cuadradoCaja: { flex: 1 },'),
    @('src\SosBlock.tsx', 'sos: boton suave (fondo claro y borde rojo) como los demas de la barra', 'cuadrado: { alignItems: "center", backgroundColor: ROJO, borderRadius: 11, flex: 1, justifyContent: "center", minHeight: 34, overflow: "hidden", paddingHorizontal: 2 },', 'cuadrado: { alignItems: "center", backgroundColor: P.peligroFondo ?? "#fdecea", borderColor: P.peligroBorde ?? ROJO, borderRadius: 12, borderWidth: 1, flex: 1, justifyContent: "center", minHeight: 34, overflow: "hidden", paddingHorizontal: 2 },'),
    @('src\SosBlock.tsx', 'sos: en curso queda macizo, con su borde', 'cuadradoEnCurso: { backgroundColor: ROJO_OSCURO },', 'cuadradoEnCurso: { backgroundColor: ROJO_OSCURO, borderColor: ROJO_OSCURO },
    cuadradoRelleno: { backgroundColor: "rgba(196, 41, 27, 0.28)", bottom: 0, left: 0, position: "absolute", top: 0 },'),
    @('src\SosBlock.tsx', 'sos: letra SOS en rojo y del tamano de la barra', 'cuadradoSos: { color: "#ffffff", fontSize: 12, fontWeight: "900", letterSpacing: 0.8 },', 'cuadradoSos: { color: P.peligro ?? ROJO, fontSize: 11, fontWeight: "900", letterSpacing: 0.6 },'),
    @('src\SosBlock.tsx', 'sos: segundos en rojo', 'cuadradoSub: { color: "#ffd9d4", fontSize: 9, fontWeight: "800", marginTop: -1 },', 'cuadradoSub: { color: P.peligro ?? ROJO, fontSize: 9, fontWeight: "800", marginTop: -1 },'),
    @('src\SosBlock.tsx', 'sos: la barra de progreso del toque es roja translucida (no tapa la letra)', '            style={s.cuadrado}
          >
            <Animated.View pointerEvents="none" style={[s.relleno, { width: ancho }]} />', '            style={s.cuadrado}
          >
            <Animated.View pointerEvents="none" style={[s.cuadradoRelleno, { width: ancho }]} />'),
    @('src\GruposConfiguracion.tsx', 'barra: iconos un poco mas chicos', 'barraIcono: { height: 17, width: 17 },', 'barraIcono: { height: 16, width: 16 },'),
    @('src\GruposConfiguracion.tsx', 'barra: botones un poco mas bajos', 'gap: 1, justifyContent: "center", paddingHorizontal: 2, paddingVertical: 4 },', 'gap: 1, justifyContent: "center", paddingHorizontal: 2, paddingVertical: 3 },'),
    @('src\GruposConfiguracion.tsx', 'barra: el boton Panel sin borde grueso', 'borderWidth: 1.5 },', 'borderWidth: 1 },'),
    @('src\GruposConfiguracion.tsx', 'barra: la letra no crece con la fuente aumentada (botones)', '<Text adjustsFontSizeToFit minimumFontScale={0.8} numberOfLines={1} style={[s.barraTexto, activo && s.barraTextoActivo]}>{texto}</Text>', '<Text adjustsFontSizeToFit maxFontSizeMultiplier={1} minimumFontScale={0.8} numberOfLines={1} style={[s.barraTexto, activo && s.barraTextoActivo]}>{texto}</Text>'),
    @('src\GruposConfiguracion.tsx', 'barra: la letra no crece con la fuente aumentada (Panel)', '<Text adjustsFontSizeToFit minimumFontScale={0.8} numberOfLines={1} style={[s.barraTexto, s.barraTextoActivo]}>', '<Text adjustsFontSizeToFit maxFontSizeMultiplier={1} minimumFontScale={0.8} numberOfLines={1} style={[s.barraTexto, s.barraTextoActivo]}>')
)
$descargas = @(
    @('https://raw.githubusercontent.com/bickluciano-boop/Murray/a1a77ae6d2dd04ae8ff8b861e69e6e6f020ab9f5/scripts/app/src/FotoPerfil.tsx', 'src\FotoPerfil.tsx', '49280278f374d15d8a582387c5504e266b01b6eb3507b7a1fecd45000447d10a'),
    @('https://raw.githubusercontent.com/bickluciano-boop/Murray/a1a77ae6d2dd04ae8ff8b861e69e6e6f020ab9f5/scripts/app/src/MiNombre.tsx', 'src\MiNombre.tsx', '8652f0251180ed9960953ec03202f6bc42ba92704f3000b025c9c63efd27ca09')
)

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
    if (Test-Path ($ruta + ".bak-barrachica")) { Mal ("Ya existe " + $t + ".bak-barrachica. No toco nada."); foreach ($x in $descargas) { $y = (Join-Path $raiz $x[1]) + ".descarga"; if (Test-Path $y) { Remove-Item -LiteralPath $y -Force } }; return }
}
$respaldados = @()
foreach ($t in $tocados) {
    $ruta = Join-Path $raiz $t
    if (Test-Path $ruta) { Copy-Item -LiteralPath $ruta -Destination ($ruta + ".bak-barrachica"); $respaldados += $t }
}
Ok ("Respaldos creados (.bak-barrachica): " + ($respaldados -join ", "))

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
        if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-barrachica") -Destination $ruta -Force }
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
    foreach ($t in $tocados) { $ruta = Join-Path $raiz $t; if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-barrachica") -Destination $ruta -Force } }
    Mal "Restaurado. Mandame esta pantalla."
    return
}
Write-Host ""
Ok "LISTO: la app compila bien. Barra de abajo mas chica con el SOS suave y botones de Perfil mas chicos (sale en la PROXIMA build, Android e iPhone)."
Write-Host ""
