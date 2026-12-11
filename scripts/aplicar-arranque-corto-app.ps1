# aplicar-arranque-corto-app.ps1 - App (PROXIMA build, Android e iPhone): arranque corto. Presentacion de 4 laminas (Familia, Dispositivos, Salud y cuidado con "Proximamente" para la caida con reloj, Todo listo)
# y el arranque termina con la foto de perfil (la verificacion de identidad ya no se pide al instalar: se ofrece despues, desde Perfil y al pedir evidencias).
# Cambia src\Bienvenida.tsx y src\ArranqueIdentidad.tsx (respaldo .bak-11dic2026-arranque). Va en la carpeta de la APP.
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
if (-not (Test-Path (Join-Path $raiz "src\Bienvenida.tsx"))) { Mal "No encuentro src\Bienvenida.tsx en esta carpeta."; return }
if (-not (Test-Path (Join-Path $raiz "src\ArranqueIdentidad.tsx"))) { Mal "No encuentro src\ArranqueIdentidad.tsx en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "src\Bienvenida.tsx")).texto 'function IlusSalud') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
$cambios = @(
    @('src\Bienvenida.tsx', 'encabezado: cuatro laminas', '// Bienvenida: 7 laminas (13 explicaciones, juntadas de a dos) que se muestran una sola vez, antes de pedir', '// Bienvenida: 4 laminas (Familia, Dispositivos, Salud y cuidado, Todo listo) que se muestran una sola vez, antes de pedir'),
    @('src\Bienvenida.tsx', 'dibujo nuevo de Salud', 'type Diapo = { titulo: string; texto: string; ilus: (c: Colores) => ReactNode; boton: string };', 'function IlusSalud({ c }: { c: Colores }) {
  return (
    <View style={[MARCO, { justifyContent: "center", gap: 12 }]}>
      <Fila c={c} icono="campana" titulo="Medicamentos" sub="Aviso a la hora y confirmación" />
      <Fila c={c} icono="persona" titulo="Tarjeta de salud" sub="Datos para una emergencia" />
      <Fila c={c} icono="reloj" titulo="Caídas con un reloj" sub="Próximamente" />
    </View>
  );
}

type Diapo = { titulo: string; texto: string; ilus: (c: Colores) => ReactNode; boton: string };'),
    @('src\Bienvenida.tsx', 'temas nuevos (Familia, Dispositivos, Salud, Todo listo)', 'const TEMAS: Diapo[] = [', 'const TEMAS: Diapo[] = [
  {
    titulo: "Cuida a tu familia",
    texto: "• Mira dónde está cada uno, en el mapa y en vivo.\n• Pide ayuda con el botón SOS: mantenlo 3 segundos y tu círculo recibe tu ubicación.\n• Recibe avisos cuando alguien llega o sale de un lugar, como Casa o el Colegio.",
    ilus: (c) => <IlusMapa c={c} />,
    boton: "Siguiente",
  },
  {
    titulo: "Protege tus dispositivos",
    texto: "• Si pierdes el teléfono: hazlo sonar, ubícalo y activa el Modo perdido.\n• Si alguien intenta abrirlo, se guarda una foto, 10 segundos de audio y la ubicación.\n• Suma relojes, auriculares y objetos con Bluetooth: te avisamos si se alejan.",
    ilus: (c) => <IlusPerdido c={c} />,
    boton: "Siguiente",
  },
  {
    titulo: "Cuida a quien más lo necesita",
    texto: "• Recordatorios de medicamentos: la familia ve si ya confirmó que lo tomó.\n• Avisos si el teléfono se queda sin batería o sin señal.\n• Una tarjeta de salud con datos médicos para una emergencia.\n• Próximamente: aviso a la familia si un reloj detecta una caída.",
    ilus: (c) => <IlusSalud c={c} />,
    boton: "Siguiente",
  },
  { titulo: "Todo listo para empezar", texto: "Falta darle a Ojo Guard dos permisos para poder avisarte a tiempo. Te los pedimos uno por uno, con una explicación cada vez.", ilus: (c) => <IlusListo c={c} />, boton: "Continuar" },
];

// Presentacion anterior (13 temas): ya no se muestra, se conserva para reutilizar los textos y dibujos.
const TEMAS_ANTERIORES: Diapo[] = ['),
    @('src\Bienvenida.tsx', 'una lamina por tema', '// Las 13 explicaciones se mantienen tal cual; se juntan de a dos para pasar menos laminas (13 -> 7). Lo que decian no cambia.
const AGRUPAR: number[][] = [[0, 1], [2, 3], [4, 5], [6, 7], [8, 9], [10, 11], [12]];', '// Presentacion corta (11/12/2026): una lamina por tema, cuatro en total (Familia, Dispositivos, Salud y cuidado, Todo listo).
const AGRUPAR: number[][] = [[0], [1], [2], [3]];'),
    @('src\ArranqueIdentidad.tsx', 'el arranque tiene 4 pasos', 'const TOTAL_PASOS = 6;', 'const TOTAL_PASOS = 4;'),
    @('src\ArranqueIdentidad.tsx', 'el paso actual es siempre el de la foto', '  // Perfil = paso 3; datos del DNI = paso 4; selfie y resultado = paso 5 (el paso 6 es la pantalla siguiente).
  const pasoActual = etapa === "perfil" ? PRIMER_PASO : etapa === "datos" ? PRIMER_PASO + 1 : PRIMER_PASO + 2;', '  // Perfil = paso 3 de 4 (el paso 4 es la pantalla siguiente, los permisos). La verificacion de identidad ya no es parte del arranque: se ofrece despues, desde Perfil, y cuando hace falta para pedir evidencias.
  const pasoActual = PRIMER_PASO;'),
    @('src\ArranqueIdentidad.tsx', 'al usar la foto el arranque termina (sin verificacion)', '      setGuardada(identidad);
      setAviso("");
      setEtapa("datos");', '      setGuardada(identidad);
      setAviso("");
      onTerminar(identidad);')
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
    if (Test-Path ($ruta + ".bak-11dic2026-arranque")) { Mal ("Ya existe " + $t + ".bak-11dic2026-arranque. No toco nada."); foreach ($x in $descargas) { $y = (Join-Path $raiz $x[1]) + ".descarga"; if (Test-Path $y) { Remove-Item -LiteralPath $y -Force } }; return }
}
$respaldados = @()
foreach ($t in $tocados) {
    $ruta = Join-Path $raiz $t
    if (Test-Path $ruta) { Copy-Item -LiteralPath $ruta -Destination ($ruta + ".bak-11dic2026-arranque"); $respaldados += $t }
}
Ok ("Respaldos creados (.bak-11dic2026-arranque): " + ($respaldados -join ", "))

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
        if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-11dic2026-arranque") -Destination $ruta -Force }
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
    foreach ($t in $tocados) { $ruta = Join-Path $raiz $t; if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-11dic2026-arranque") -Destination $ruta -Force } }
    Mal "Restaurado. Mandame esta pantalla."
    return
}
Write-Host ""
Ok "LISTO: la app compila bien. Presentacion de 4 laminas y arranque sin verificacion (sale en la PROXIMA build, Android e iPhone)."
Write-Host ""
