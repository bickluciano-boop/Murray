# aplicar-textos-permisos-app.ps1 - App (PROXIMA build, Android e iPhone): tanda 2 de la revision de textos: permisos, guia de Android, iPhone y ayuda en voseo y con los acentos que faltaban (por ejemplo "Revisa" -> "Revisá" y "telefono" -> "teléfono"); donde decia solo "Ajustes" ahora dice cual.
# Cambia App.tsx (respaldo .bak-21dic2026-textospermisos). Va en la carpeta de la APP. Hay que haber aplicado antes la tanda 1.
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
if ((Contar (Leer (Join-Path $raiz "App.tsx")).texto 'Guía: evitá que Android bloquee Ojo Guard') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
if ((Contar (Leer (Join-Path $raiz "App.tsx")).texto 'Ya tenés la última versión') -ne 1) { Mal "Falta aplicar antes la tanda 1 de textos (entrada y codigo). No toco nada."; return }
$cambios = @(
    @('App.tsx', 'ayuda: Revisa permisos', '"Revisa permisos de cámara, ubicación, micrófono y notificaciones.', '"Revisá permisos de cámara, ubicación, micrófono y notificaciones.'),
    @('App.tsx', 'ayuda iPhone: deja activada / tocalo / abri', 'y deja activada la Actualización en segundo plano (Ajustes del iPhone, General). Cuando llegue un aviso, tócalo o abre la app y se hace lo pedido.', 'y dejá activada la Actualización en segundo plano (Ajustes del iPhone, General). Cuando llegue un aviso, tocalo o abrí la app y se hace lo pedido.'),
    @('App.tsx', 'ayuda: Necesitas soporte', '¿Necesitas soporte humano?', '¿Necesitás soporte humano?'),
    @('App.tsx', 'ayuda: Cambia el fondo', 'Cambia el fondo de la app. La pantalla de bloqueo sigue siendo oscura.', 'Cambiá el fondo de la app. La pantalla de bloqueo sigue siendo oscura.'),
    @('App.tsx', 'ubicacion no permitida: Permiti / desactiva', '"Permite la ubicación precisa o desactiva conscientemente Adjuntar ubicación.",', '"Permití la ubicación precisa o desactivá conscientemente Adjuntar ubicación.",'),
    @('App.tsx', 'modo perdido activo: titulo con acento', '"El Modo perdido esta activo",', '"El Modo perdido está activo",'),
    @('App.tsx', 'modo perdido activo: entras / telefono', '"Si entras a Ajustes, el telefono deja de estar protegido y se le avisa al panel.",', '"Si entrás a Ajustes, el teléfono deja de estar protegido y se le avisa al panel.",'),
    @('App.tsx', 'PIN fallido: Proba activarlo', '"Prueba activarlo a mano desde Ajustes del teléfono → Seguridad', '"Probá activarlo a mano desde Ajustes del teléfono → Seguridad'),
    @('App.tsx', 'pantalla repetida: Proba activarlo', '"Prueba activarlo a mano desde Ajustes del teléfono → Aplicaciones', '"Probá activarlo a mano desde Ajustes del teléfono → Aplicaciones'),
    @('App.tsx', 'lectura de pantalla: tenes que activar', 'Primero tienes que activar "Uso de datos" con el botón de arriba.', 'Primero tenés que activar "Uso de datos" con el botón de arriba.'),
    @('App.tsx', 'lectura de pantalla: acabas de prender', 'Si acabas de prender y apagar la pantalla varias veces', 'Si acabás de prender y apagar la pantalla varias veces'),
    @('App.tsx', 'guia Android: titulo evita', 'title="Guía: evita que Android bloquee Ojo Guard"', 'title="Guía: evitá que Android bloquee Ojo Guard"'),
    @('App.tsx', 'guia 1: sin leer el estado (acentos, voseo, Ajustes de Android)', '"No se pudo leer el estado en este telefono. Revisalo a mano: Ajustes, la lupa, escribi \"pantalla completa\", y activa Ojo Guard."', '"No se pudo leer el estado en este teléfono. Revisalo a mano: Ajustes de Android, la lupa, escribí \"pantalla completa\" y activá Ojo Guard."'),
    @('App.tsx', 'guia 1: permiso activo (telefono)', 'encima del telefono bloqueado. Es el permiso que sostiene todo el Modo perdido.', 'encima del teléfono bloqueado. Es el permiso que sostiene todo el Modo perdido.'),
    @('App.tsx', 'guia 1: permiso apagado (notificacion comun)', 'sale como notificacion comun y hay que abrir Ojo Guard a mano para verla.', 'sale como notificación común y hay que abrir Ojo Guard a mano para verla.'),
    @('App.tsx', 'guia 2: Toca el boton / anda a', 'Toca el botón, ve a "Permisos de la app" → "Configuración', 'Tocá el botón, andá a "Permisos de la app" → "Configuración'),
    @('App.tsx', 'guia 2: desactiva el interruptor', 'de apps sin usar" y desactiva el interruptor que restringe', 'de apps sin usar" y desactivá el interruptor que restringe'),
    @('App.tsx', 'guia 5: Ajustes contesta', 'Este teléfono no permite este permiso: Ajustes contesta \"Función no disponible\"', 'Este teléfono no permite este permiso: Android contesta \"Función no disponible\"'),
    @('App.tsx', 'guia 5: Si al tocar el boton Ajustes dice', 'Si al tocar el botón Ajustes dice \"Función no disponible\"', 'Si al tocar el botón Android dice \"Función no disponible\"'),
    @('App.tsx', 'pantalla repetida: bloquea / prende / apaga', 'Para probarla sin esperar: bloquea el teléfono, prende y apaga', 'Para probarla sin esperar: bloqueá el teléfono, prendé y apagá'),
    @('App.tsx', 'pantalla repetida: vuelve aqui y toca', 'la pantalla 3 veces sin desbloquear, vuelve aquí y toca el botón', 'la pantalla 3 veces sin desbloquear, volvé acá y tocá el botón'),
    @('App.tsx', 'modo personalizado: Ajustes de Android / crea', 'Cómo armarlo: Ajustes → Modos → crea uno nuevo → en', 'Cómo armarlo: Ajustes de Android → Modos → creá uno nuevo → en'),
    @('App.tsx', 'modo personalizado: deja pasar', '"Personas" y "Apps" deja pasar solo las notificaciones de', '"Personas" y "Apps" dejá pasar solo las notificaciones de'),
    @('App.tsx', 'modo personalizado: silencia / Activalo', 'Ojo Guard y silencia el resto. Actívalo cuando quieras que', 'Ojo Guard y silenciá el resto. Activalo cuando quieras que'),
    @('App.tsx', 'apariencia: Elegi una imagen', 'Elige una imagen de la galería. Ojo Guard guarda una copia privada dentro de la app.', 'Elegí una imagen de la galería. Ojo Guard guarda una copia privada dentro de la app.'),
    @('App.tsx', 'preferencias: Usa negro puro', 'Usa negro puro para gastar menos batería en pantallas OLED.', 'Usá negro puro para gastar menos batería en pantallas OLED.'),
    @('App.tsx', 'autonomia: que tu confirmes', 'Android exige que tú confirmes el ahorro de batería.', 'Android exige que vos confirmes el ahorro de batería.'),
    @('App.tsx', 'iPhone robo: titulo Protege', 'title={"Protege tu iPhone contra robo"}', 'title={"Protegé tu iPhone contra robo"}'),
    @('App.tsx', 'iPhone robo 1: Ajustes del iPhone / activala', '1. Ajustes \u203a Face ID y c\u00f3digo \u203a Protecci\u00f3n de dispositivo robado: actívala.', '1. Ajustes del iPhone \u203a Face ID y c\u00f3digo \u203a Protecci\u00f3n de dispositivo robado: activala.'),
    @('App.tsx', 'iPhone robo 2: apaga Centro de control', 'iPhone bloqueado: apaga Centro de control.', 'iPhone bloqueado: apagá Centro de control.'),
    @('App.tsx', 'ultimo paso: texto segun lo que falte', '            Para que Ojo Guard funcione, el teléfono tiene que dejarle usar estas cosas. Tocá «Permitir lo que falta» y contestá que sí a cada aviso.', '            {permisosTodoOk
              ? "Ya está todo permitido. Tocá «Entrar a Ojo Guard»."
              : "Para que Ojo Guard funcione, el teléfono tiene que dejarle usar estas cosas. Tocá «Permitir lo que falta» y contestá que sí a cada aviso."}')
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
    if (Test-Path ($ruta + ".bak-21dic2026-textospermisos")) { Mal ("Ya existe " + $t + ".bak-21dic2026-textospermisos. No toco nada."); foreach ($x in $descargas) { $y = (Join-Path $raiz $x[1]) + ".descarga"; if (Test-Path $y) { Remove-Item -LiteralPath $y -Force } }; return }
}
$respaldados = @()
foreach ($t in $tocados) {
    $ruta = Join-Path $raiz $t
    if (Test-Path $ruta) { Copy-Item -LiteralPath $ruta -Destination ($ruta + ".bak-21dic2026-textospermisos"); $respaldados += $t }
}
Ok ("Respaldos creados (.bak-21dic2026-textospermisos): " + ($respaldados -join ", "))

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
        if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-21dic2026-textospermisos") -Destination $ruta -Force }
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
    foreach ($t in $tocados) { $ruta = Join-Path $raiz $t; if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-21dic2026-textospermisos") -Destination $ruta -Force } }
    Mal "Restaurado. Mandame esta pantalla."
    return
}
Write-Host ""
Ok "LISTO: la app compila bien. Permisos, guia de Android, iPhone y ayuda ahora hablan de vos y con sus acentos (sale en la PROXIMA build, Android e iPhone)."
Write-Host ""
