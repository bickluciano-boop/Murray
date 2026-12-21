# aplicar-textos-foto-app.ps1 - App (PROXIMA build, Android e iPhone): tanda 3 de la revision de textos: busqueda por foto, Bluetooth y accesorios, medicamentos y avisos sueltos en voseo ("Elegi", "Intenta" -> "Elegí", "Intentá"), sin "Ojo Guard MS" a la vista.
# Cambia App.tsx (respaldo .bak-21dic2026-textosfoto). Va en la carpeta de la APP. Hay que haber aplicado antes la tanda 2.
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
if (-not (Test-Path (Join-Path $raiz "App.tsx"))) { Mal "No encuentro App.tsx en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "App.tsx")).texto 'Elegí tu accesorio') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
if ((Contar (Leer (Join-Path $raiz "App.tsx")).texto 'Guía: evitá que Android bloquee Ojo Guard') -ne 1) { Mal "Falta aplicar antes la tanda 2 de textos (permisos). No toco nada."; return }
$cambios = @(
    @('App.tsx', 'medicamentos: Abri / entra / busca / toca', '"Abre Ojo Guard, entra a Familia y amigos, busca Medicamentos y toca «Lo tomé»."', '"Abrí Ojo Guard, entrá a Familia y amigos, buscá Medicamentos y tocá «Lo tomé»."'),
    @('App.tsx', 'modo perdido desactivado: sin Ojo Guard MS', '"Se desactivó Modo perdido de forma remota desde Ojo Guard MS."', '"Se desactivó Modo perdido de forma remota desde el panel de Ojo Guard."'),
    @('App.tsx', 'acceso seguro: Primero vincula', '"Primero vincula el teléfono",', '"Primero vinculá el teléfono",'),
    @('App.tsx', 'deteccion de intentos: activa las que quieras', 'activa las que quieras, ninguna reemplaza a "Solicitar', 'activá las que quieras, ninguna reemplaza a "Solicitar'),
    @('App.tsx', 'foto: Toca cualquiera de las dos', 'Toca cualquiera de las dos para verla en grande.', 'Tocá cualquiera de las dos para verla en grande.'),
    @('App.tsx', 'foto sin creditos: Compra mas paquetes', '"No te quedan búsquedas disponibles. Compra más paquetes desde el panel de Ojo Guard MS."', '"No te quedan búsquedas disponibles. Comprá más paquetes desde el panel de Ojo Guard."'),
    @('App.tsx', 'foto sin vincular: sin Ojo Guard MS', '"Esta función necesita que el teléfono esté vinculado a Ojo Guard MS."', '"Esta función necesita que el teléfono esté vinculado al panel de Ojo Guard."'),
    @('App.tsx', 'foto error: Proba de nuevo', '"No se pudo completar la búsqueda. Prueba de nuevo más tarde."', '"No se pudo completar la búsqueda. Probá de nuevo más tarde."'),
    @('App.tsx', 'devolucion tope: escribinos', '— escríbenos si esta te tiene que servir igual."', '— escribinos si esta te tiene que servir igual."'),
    @('App.tsx', 'devolucion error: Revisa la conexion / escribinos', '"La foto quedó descartada igual. Revisa la conexión y, si el problema sigue, escríbenos y te devolvemos la búsqueda a mano."', '"La foto quedó descartada igual. Revisá la conexión y, si el problema sigue, escribinos y te devolvemos la búsqueda a mano."'),
    @('App.tsx', 'foto en el mapa: sin Ojo Guard MS', 'Cada búsqueda descuenta un crédito comprado desde el panel de Ojo Guard MS.', 'Cada búsqueda descuenta un crédito comprado desde el panel de Ojo Guard.'),
    @('App.tsx', 'bluetooth: Elegi tu accesorio', '"Elige tu accesorio. La distancia indicada es aproximada."', '"Elegí tu accesorio. La distancia indicada es aproximada."'),
    @('App.tsx', 'bluetooth: Pone el accesorio / intenta', '"No se detectaron accesorios. Pon el accesorio en modo vinculación e intenta otra vez."', '"No se detectaron accesorios. Poné el accesorio en modo vinculación e intentá otra vez."'),
    @('App.tsx', 'bluetooth: autoriza', '"Para buscar accesorios, autoriza Bluetooth y Dispositivos cercanos."', '"Para buscar accesorios, autorizá Bluetooth y Dispositivos cercanos."'),
    @('App.tsx', 'bluetooth: Verifica / intenta', '"No se pudo iniciar Bluetooth. Verifica que esté encendido e intenta nuevamente."', '"No se pudo iniciar Bluetooth. Verificá que esté encendido e intentá nuevamente."'),
    @('App.tsx', 'accesorio: Confirma / eres / tienes', '"Confirma primero que eres dueño o tienes autorización para agregarlo."', '"Confirmá primero que sos dueño o tenés autorización para agregarlo."'),
    @('App.tsx', 'accesorio sin salida de audio: Elegilo', 'Elígelo en Bluetooth antes de probar.', 'Elegilo en Bluetooth antes de probar.'),
    @('App.tsx', 'elemento: Ingresa un nombre', '"Ingresa un nombre para incorporarlo."', '"Ingresá un nombre para incorporarlo."'),
    @('App.tsx', 'elemento: Elegi el tipo', '"Elige el tipo de elemento."', '"Elegí el tipo de elemento."'),
    @('App.tsx', 'elemento: Intenta nuevamente', '"No se pudo incorporar. Intenta nuevamente."', '"No se pudo incorporar. Intentá nuevamente."')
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
    if (Test-Path ($ruta + ".bak-21dic2026-textosfoto")) { Mal ("Ya existe " + $t + ".bak-21dic2026-textosfoto. No toco nada."); foreach ($x in $descargas) { $y = (Join-Path $raiz $x[1]) + ".descarga"; if (Test-Path $y) { Remove-Item -LiteralPath $y -Force } }; return }
}
$respaldados = @()
foreach ($t in $tocados) {
    $ruta = Join-Path $raiz $t
    if (Test-Path $ruta) { Copy-Item -LiteralPath $ruta -Destination ($ruta + ".bak-21dic2026-textosfoto"); $respaldados += $t }
}
Ok ("Respaldos creados (.bak-21dic2026-textosfoto): " + ($respaldados -join ", "))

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
        if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-21dic2026-textosfoto") -Destination $ruta -Force }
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
    foreach ($t in $tocados) { $ruta = Join-Path $raiz $t; if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-21dic2026-textosfoto") -Destination $ruta -Force } }
    Mal "Restaurado. Mandame esta pantalla."
    return
}
Write-Host ""
Ok "LISTO: la app compila bien. Busqueda por foto, Bluetooth, medicamentos y avisos sueltos ahora hablan de vos y sin Ojo Guard MS a la vista (sale en la PROXIMA build, Android e iPhone)."
Write-Host ""
