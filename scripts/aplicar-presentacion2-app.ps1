# aplicar-presentacion2-app.ps1 - App (PROXIMA build, Android e iPhone): presentacion, cambio 2.
# "Protege tus dispositivos" se separa en tres pantallas (dispositivos alrededor del telefono, si perdes el telefono, foto del intruso) con una frase corta en voseo cada una.
# Cambia src\Bienvenida.tsx (respaldo .bak-16dic2026-presentacion2). Va en la carpeta de la APP.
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
if ((Contar (Leer (Join-Path $raiz "src\Bienvenida.tsx")).texto 'Pedí ayuda en un segundo') -ne 1) { Mal "src\Bienvenida.tsx no tiene la Familia en tres pantallas (falta aplicar antes aplicar-presentacion1-app). No toco nada."; return }
if ((Contar (Leer (Join-Path $raiz "src\Bienvenida.tsx")).texto 'function IlusAlrededor') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
$cambios = @(
    @('src\Bienvenida.tsx', 'encabezado: ocho laminas', '// Bienvenida: 6 laminas (Familia en tres, Dispositivos, Salud y cuidado, Todo listo) que se muestran una sola vez, antes de pedir', '// Bienvenida: 8 laminas (Familia en tres, Dispositivos en tres, Salud y cuidado, Todo listo) que se muestran una sola vez, antes de pedir'),
    @('src\Bienvenida.tsx', 'dibujos nuevos (alrededor y perdido)', 'type Diapo = { titulo: string; texto: string; ilus: (c: Colores) => ReactNode; boton: string };', 'function IlusAlrededor({ c }: { c: Colores }) {
  const cuerpo = c.noche ? "#41507F" : "#9CABCB";
  const suave = c.noche ? "#243056" : "#CAD5EC";
  return (
    <View style={MARCO}>
      <Circulo x={160} y={135} r={112} borde={DORADO} />
      <Circulo x={160} y={135} r={74} relleno={c.noche ? "#16203F" : "#EEF2FB"} />
      <View style={{ position: "absolute", left: 124, top: 76, width: 72, height: 118, borderRadius: 20, borderWidth: 2, borderColor: c.noche ? "#5B6BA3" : "#14213D", backgroundColor: "#14213D", alignItems: "center", justifyContent: "center" }}>
        <View style={{ width: 60, height: 104, borderRadius: 14, backgroundColor: "#1B2D5E", alignItems: "center", justifyContent: "center" }}>
          <Logo ancho={42} />
        </View>
      </View>
      <View style={{ position: "absolute", left: 30, top: 26, width: 56, height: 56 }}>
        <View style={{ position: "absolute", left: 6, top: 0, width: 44, height: 40, borderTopLeftRadius: 22, borderTopRightRadius: 22, borderWidth: 5, borderBottomWidth: 0, borderColor: c.azul }} />
        <View style={{ position: "absolute", left: 0, top: 26, width: 16, height: 26, borderRadius: 8, backgroundColor: c.azul }} />
        <View style={{ position: "absolute", left: 40, top: 26, width: 16, height: 26, borderRadius: 8, backgroundColor: c.azul }} />
      </View>
      <View style={{ position: "absolute", left: 236, top: 20, width: 40, height: 70, alignItems: "center" }}>
        <View style={{ width: 22, height: 14, backgroundColor: suave }} />
        <View style={{ width: 40, height: 42, borderRadius: 12, backgroundColor: DORADO, alignItems: "center", justifyContent: "center" }}>
          <View style={{ width: 28, height: 30, borderRadius: 8, backgroundColor: "#14213D" }} />
        </View>
        <View style={{ width: 22, height: 14, backgroundColor: suave }} />
      </View>
      <View style={{ position: "absolute", left: 14, top: 170, width: 84, height: 62, borderRadius: 10, backgroundColor: cuerpo, alignItems: "center", justifyContent: "center" }}>
        <View style={{ width: 74, height: 52, borderRadius: 5, backgroundColor: c.noche ? "#1B2D5E" : "#EAF0F7" }} />
      </View>
      <View style={{ position: "absolute", left: 250, top: 170, width: 46, height: 62, borderRadius: 14, backgroundColor: c.azul, alignItems: "center", paddingTop: 8 }}>
        <View style={{ width: 12, height: 12, borderRadius: 6, backgroundColor: c.noche ? "#0B1020" : "#FAF8F3" }} />
        <View style={{ width: 16, height: 16, borderRadius: 8, backgroundColor: c.noche ? DORADO : "#14213D", marginTop: 10 }} />
        <View style={{ width: 24, height: 11, borderRadius: 4, backgroundColor: c.noche ? DORADO : "#14213D", marginTop: 6 }} />
      </View>
      <View style={{ position: "absolute", left: 134, top: 212, width: 52, height: 52 }}>
        <View style={{ position: "absolute", left: 0, top: 0, width: 30, height: 30, borderRadius: 15, borderWidth: 4, borderColor: cuerpo }} />
        <View style={{ position: "absolute", left: 22, top: 22, width: 24, height: 24, borderRadius: 7, backgroundColor: DORADO }} />
      </View>
    </View>
  );
}

function IlusSonar({ c }: { c: Colores }) {
  return (
    <View style={MARCO}>
      <Circulo x={160} y={120} r={118} relleno={c.noche ? "rgba(65,80,127,0.18)" : "rgba(156,171,203,0.18)"} />
      <Circulo x={160} y={120} r={88} relleno={c.noche ? "rgba(65,80,127,0.28)" : "rgba(156,171,203,0.28)"} />
      <Circulo x={160} y={120} r={60} relleno={c.noche ? "#16203F" : "#EEF2FB"} />
      <View style={{ position: "absolute", left: 123, top: 62, width: 74, height: 128, borderRadius: 20, borderWidth: 2, borderColor: c.noche ? "#5B6BA3" : "#14213D", backgroundColor: "#14213D", alignItems: "center", justifyContent: "center", elevation: 8 }}>
        <View style={{ width: 62, height: 112, borderRadius: 14, backgroundColor: "#1B2D5E", alignItems: "center", justifyContent: "center" }}>
          <Logo ancho={44} />
        </View>
      </View>
      <View style={{ position: "absolute", left: 236, top: 70, width: 44, height: 44, borderRadius: 22, backgroundColor: DORADO, alignItems: "center", justifyContent: "center" }}>
        <Icono nombre="pin" color="#3A2A05" tam={22} />
      </View>
      <View style={{ position: "absolute", left: 0, right: 0, bottom: 4, alignItems: "center" }}>
        <Pastilla c={c} texto="Modo perdido activado" fondo={c.p.doradoRelleno} color={c.p.sobreDorado} />
      </View>
    </View>
  );
}

type Diapo = { titulo: string; texto: string; ilus: (c: Colores) => ReactNode; boton: string };'),
    @('src\Bienvenida.tsx', 'Dispositivos en tres laminas', '  {
    titulo: "Protege tus dispositivos",
    texto: "• Si pierdes el teléfono: hazlo sonar, ubícalo y activa el Modo perdido.\n• Si alguien intenta abrirlo, se guarda una foto, 10 segundos de audio y la ubicación.\n• Suma relojes, auriculares y objetos con Bluetooth: te avisamos si se alejan.",
    ilus: (c) => <IlusPerdido c={c} />,
    boton: "Siguiente",
  },', '  {
    titulo: "Protegé tus dispositivos",
    texto: "Sumá tu reloj, auriculares y llaves con Bluetooth: te avisamos si se alejan.",
    ilus: (c) => <IlusAlrededor c={c} />,
    boton: "Siguiente",
  },
  {
    titulo: "Si perdés el teléfono",
    texto: "Hacelo sonar, ubicalo en el mapa y activá el Modo perdido.",
    ilus: (c) => <IlusSonar c={c} />,
    boton: "Siguiente",
  },
  {
    titulo: "Foto del intruso",
    texto: "Si alguien intenta abrirlo, se guarda una foto, 10 segundos de audio y la ubicación.",
    ilus: (c) => <IlusAntirrobo c={c} />,
    boton: "Siguiente",
  },'),
    @('src\Bienvenida.tsx', 'una lamina por tema (ocho)', '// Presentacion corta: una lamina por tema, seis en total (Familia: mapa, SOS y avisos de lugares; Dispositivos; Salud y cuidado; Todo listo).
const AGRUPAR: number[][] = [[0], [1], [2], [3], [4], [5]];', '// Presentacion corta: una lamina por tema, ocho en total (Familia: mapa, SOS y avisos de lugares; Dispositivos: alrededor, perdido y foto del intruso; Salud y cuidado; Todo listo).
const AGRUPAR: number[][] = [[0], [1], [2], [3], [4], [5], [6], [7]];'),
    @('src\Bienvenida.tsx', 'voseo en el telefono bloqueado', 'INGRESA EL CÓDIGO', 'INGRESÁ EL CÓDIGO')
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
    if (Test-Path ($ruta + ".bak-16dic2026-presentacion2")) { Mal ("Ya existe " + $t + ".bak-16dic2026-presentacion2. No toco nada."); foreach ($x in $descargas) { $y = (Join-Path $raiz $x[1]) + ".descarga"; if (Test-Path $y) { Remove-Item -LiteralPath $y -Force } }; return }
}
$respaldados = @()
foreach ($t in $tocados) {
    $ruta = Join-Path $raiz $t
    if (Test-Path $ruta) { Copy-Item -LiteralPath $ruta -Destination ($ruta + ".bak-16dic2026-presentacion2"); $respaldados += $t }
}
Ok ("Respaldos creados (.bak-16dic2026-presentacion2): " + ($respaldados -join ", "))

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
        if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-16dic2026-presentacion2") -Destination $ruta -Force }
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
    foreach ($t in $tocados) { $ruta = Join-Path $raiz $t; if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-16dic2026-presentacion2") -Destination $ruta -Force } }
    Mal "Restaurado. Mandame esta pantalla."
    return
}
Write-Host ""
Ok "LISTO: la app compila bien. Presentacion: Dispositivos en tres pantallas (sale en la PROXIMA build, Android e iPhone)."
Write-Host ""
