# aplicar-ilustraciones-app.ps1 - App (PROXIMA build, Android e iPhone): presentacion de 4 pantallas con ilustraciones 3D.
# Busca las 4 imagenes que bajaste de Canva en Descargas, las achica (1000 x 753, JPEG) y las guarda en assets\presentacion; cambia src\Bienvenida.tsx (respaldo .bak-16dic2026-ilustraciones).
# Va en la carpeta de la APP.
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
if ((Contar (Leer (Join-Path $raiz "src\Bienvenida.tsx")).texto 'function Foto3D') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
$cambios = @(
    @('src\Bienvenida.tsx', 'comentario del encabezado', '// Bienvenida: 4 laminas (Familia, Dispositivos, Salud y cuidado, Todo listo) que se muestran una sola vez, antes de pedir
// el acceso. Todo esta dibujado con vistas de React Native (sin imagenes ni
// librerias nuevas), con los colores de la paleta de la app, asi que sigue al
// modo claro/noche.', '// Bienvenida: 4 laminas (Familia, Dispositivos, Salud y cuidado, Un ultimo paso) que se muestran una sola vez, antes de pedir
// el acceso. Cada una lleva una ilustracion 3D (assets/presentacion), con los colores
// de la paleta de la app: la imagen va dentro de una tarjeta redondeada, asi que se ve
// igual en modo claro y noche.'),
    @('src\Bienvenida.tsx', 'componente Foto3D', 'type Diapo = { titulo: string; texto: string; ilus: (c: Colores) => ReactNode; boton: string };', 'function Foto3D({ c, origen }: { c: Colores; origen: number }) {
  return (
    <View style={{ width: 320, height: 240, borderRadius: 28, overflow: "hidden", backgroundColor: c.noche ? "#1B2036" : "#F6F1E7" }}>
      <Image source={origen} style={{ width: 320, height: 240 }} resizeMode="cover" />
    </View>
  );
}

type Diapo = { titulo: string; texto: string; ilus: (c: Colores) => ReactNode; boton: string };'),
    @('src\Bienvenida.tsx', 'cuatro laminas con ilustracion 3D', 'const TEMAS: Diapo[] = [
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
];', 'const TEMAS: Diapo[] = [
  {
    titulo: "Cuida a tu familia",
    texto: "Mirá dónde está cada uno, en el mapa y en vivo, y recibí un aviso si alguien pide ayuda.",
    // eslint-disable-next-line @typescript-eslint/no-require-imports
    ilus: (c) => <Foto3D c={c} origen={require("../assets/presentacion/familia.jpg")} />,
    boton: "Siguiente",
  },
  {
    titulo: "Protegé tus dispositivos",
    texto: "Sumá tu teléfono, reloj, auriculares y llaves: te avisamos si se alejan, y si perdés el teléfono lo encontrás.",
    // eslint-disable-next-line @typescript-eslint/no-require-imports
    ilus: (c) => <Foto3D c={c} origen={require("../assets/presentacion/dispositivos.jpg")} />,
    boton: "Siguiente",
  },
  {
    titulo: "Cuida a quien más lo necesita",
    texto: "Recordatorios de medicamentos, avisos si el teléfono se queda sin batería o sin señal y una tarjeta de salud para emergencias.",
    // eslint-disable-next-line @typescript-eslint/no-require-imports
    ilus: (c) => <Foto3D c={c} origen={require("../assets/presentacion/mayores.jpg")} />,
    boton: "Siguiente",
  },
  {
    titulo: "Un último paso",
    texto: "Falta que Ojo Guard tenga dos permisos para avisarte a tiempo: tu ubicación y los avisos. Te los pedimos uno por uno.",
    // eslint-disable-next-line @typescript-eslint/no-require-imports
    ilus: (c) => <Foto3D c={c} origen={require("../assets/presentacion/permisos.jpg")} />,
    boton: "Continuar",
  },
];')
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

# --- Ilustraciones: buscar en Descargas, achicar y guardar en assets\presentacion ---
Add-Type -AssemblyName System.Drawing
$prefijos = [ordered]@{ familia = 'AaKBKuYg'; dispositivos = 'AaKBJRxg'; mayores = 'AaKBKuc8'; permisos = 'AaKBKuhG' }
$carpetaDescargas = Join-Path $env:USERPROFILE "Downloads"
$origenes = @{}
foreach ($n in $prefijos.Keys) {
    $f = Get-ChildItem -LiteralPath $carpetaDescargas -File -Filter ($prefijos[$n] + "*.jpg") -ErrorAction SilentlyContinue | Sort-Object LastWriteTime -Descending | Select-Object -First 1
    if ($null -eq $f) { Mal ("No encuentro en Descargas la imagen de " + $n + " (empieza con " + $prefijos[$n] + "). No toco nada."); return }
    $origenes[$n] = $f.FullName
    Ok ("Imagen de " + $n + ": " + $f.Name)
}
function Achicar([string]$origen, [string]$destino) {
    $img = $null; $bmp = $null; $g = $null
    try {
        $img = [System.Drawing.Image]::FromFile($origen)
        $bmp = New-Object System.Drawing.Bitmap 1000, 753
        $g = [System.Drawing.Graphics]::FromImage($bmp)
        $g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
        $g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::HighQuality
        $g.PixelOffsetMode = [System.Drawing.Drawing2D.PixelOffsetMode]::HighQuality
        $g.DrawImage($img, 0, 0, 1000, 753)
        $codec = [System.Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | Where-Object { $_.MimeType -eq "image/jpeg" } | Select-Object -First 1
        $par = New-Object System.Drawing.Imaging.EncoderParameters 1
        $par.Param[0] = New-Object System.Drawing.Imaging.EncoderParameter([System.Drawing.Imaging.Encoder]::Quality, [long]85)
        $bmp.Save($destino, $codec, $par)
        return $true
    } catch { return $false } finally { if ($g) { $g.Dispose() }; if ($bmp) { $bmp.Dispose() }; if ($img) { $img.Dispose() } }
}
$carpetaImg = Join-Path $raiz "assets\presentacion"
if (-not (Test-Path $carpetaImg)) { New-Item -ItemType Directory -Path $carpetaImg | Out-Null }
$imgOk = $true
foreach ($n in $prefijos.Keys) {
    $tmpImg = Join-Path $carpetaImg ($n + ".nuevo.jpg")
    $r = Achicar $origenes[$n] $tmpImg
    $dimOk = $false
    if ($r -and (Test-Path $tmpImg)) {
        try { $chk = [System.Drawing.Image]::FromFile($tmpImg); $dimOk = ($chk.Width -eq 1000 -and $chk.Height -eq 753); $chk.Dispose() } catch { }
    }
    if ($dimOk) { Ok ("assets\presentacion\" + $n + ".jpg: 1000 x 753, " + [math]::Round((Get-Item -LiteralPath $tmpImg).Length / 1KB) + " KB") } else { Mal ("No pude achicar la imagen de " + $n); $imgOk = $false }
}
if (-not $imgOk) {
    foreach ($n in $prefijos.Keys) { $y = Join-Path $carpetaImg ($n + ".nuevo.jpg"); if (Test-Path $y) { Remove-Item -LiteralPath $y -Force } }
    Mal "No toque la app. Mandame esta pantalla."; return
}
foreach ($n in $prefijos.Keys) { Move-Item -LiteralPath (Join-Path $carpetaImg ($n + ".nuevo.jpg")) -Destination (Join-Path $carpetaImg ($n + ".jpg")) -Force }

# --- Respaldos ---
$tocados = @($archivos.Keys) + @($descargas | ForEach-Object { $_[1] })
foreach ($t in $tocados) {
    $ruta = Join-Path $raiz $t
    if (Test-Path ($ruta + ".bak-16dic2026-ilustraciones")) { Mal ("Ya existe " + $t + ".bak-16dic2026-ilustraciones. No toco nada."); foreach ($x in $descargas) { $y = (Join-Path $raiz $x[1]) + ".descarga"; if (Test-Path $y) { Remove-Item -LiteralPath $y -Force } }; return }
}
$respaldados = @()
foreach ($t in $tocados) {
    $ruta = Join-Path $raiz $t
    if (Test-Path $ruta) { Copy-Item -LiteralPath $ruta -Destination ($ruta + ".bak-16dic2026-ilustraciones"); $respaldados += $t }
}
Ok ("Respaldos creados (.bak-16dic2026-ilustraciones): " + ($respaldados -join ", "))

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
        if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-16dic2026-ilustraciones") -Destination $ruta -Force }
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
    foreach ($t in $tocados) { $ruta = Join-Path $raiz $t; if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-16dic2026-ilustraciones") -Destination $ruta -Force } }
    Mal "Restaurado. Mandame esta pantalla."
    return
}
Write-Host ""
Ok "LISTO: la app compila bien. Presentacion de 4 pantallas con ilustraciones 3D (sale en la PROXIMA build, Android e iPhone)."
Write-Host ""
