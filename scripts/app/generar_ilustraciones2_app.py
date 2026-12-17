# Genera scripts/aplicar-ilustraciones2-app.ps1 (app, PROXIMA build): presentacion, ilustraciones 2.
# Luciano (17/12/2026), probando la build como usuario nuevo: (1) Dispositivos: sumar una notebook a la imagen y al texto; (2) Cuida a quien mas lo necesita: sumar un reloj de pulsera con deteccion de caidas (en el texto, "Proximamente": la funcion no esta validada en un reloj real).
#  - Las 2 imagenes nuevas (1456x1088, bajadas a Descargas, nombres de Canva AaKD5hfk... y AaKD5hkc...) se achican a 1000x753 JPEG y reemplazan assets\\presentacion\\dispositivos.jpg y mayores.jpg (las anteriores quedan como .bak-17dic2026-notebook).
#  - Bienvenida.tsx: los textos de esas dos laminas.
import re
R = '/home/user/Murray/scripts/'
base = open(R + 'aplicar-version-captura-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
SUF = '.bak-17dic2026-notebook'
def psq(s):
    return "'" + s.replace("'", "''") + "'"

B = 'src\\Bienvenida.tsx'

V_DISP = "Sumá tu teléfono, reloj, auriculares y llaves: te avisamos si se alejan, y si perdés el teléfono lo encontrás."
N_DISP = "Sumá tu teléfono, notebook, reloj, auriculares, llaves y más: te avisamos si se alejan, y si perdés el teléfono lo encontrás."
V_MAY = "Recordatorios de medicamentos, avisos si el teléfono se queda sin batería o sin señal y una tarjeta de salud para emergencias."
N_MAY = "Recordatorios de medicamentos, avisos si el teléfono se queda sin batería o sin señal y una tarjeta de salud para emergencias. Próximamente: detección de caídas con un reloj."

filas = [
    (B, 'texto de Dispositivos (con notebook)', V_DISP, N_DISP),
    (B, 'texto de Cuida a quien mas lo necesita (reloj, proximamente)', V_MAY, N_MAY),
]
cambios = "$cambios = @(\n" + ',\n'.join(("    ," if len(filas) == 1 else "    ") + "@(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
cola = base[base.index('$descargas = @()'):].replace('.bak-version', SUF)

IMAGENES = r'''# --- Ilustraciones: buscar en Descargas, achicar y guardar en assets\presentacion ---
Add-Type -AssemblyName System.Drawing
$prefijos = [ordered]@{ dispositivos = 'AaKD5hfk'; mayores = 'AaKD5hkc' }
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
foreach ($n in $prefijos.Keys) { $viejo = Join-Path $carpetaImg ($n + ".jpg"); if (Test-Path $viejo) { Copy-Item -LiteralPath $viejo -Destination ($viejo + ".bak-17dic2026-notebook") -Force } }
foreach ($n in $prefijos.Keys) { Move-Item -LiteralPath (Join-Path $carpetaImg ($n + ".nuevo.jpg")) -Destination (Join-Path $carpetaImg ($n + ".jpg")) -Force }

'''
assert '# --- Respaldos ---' in cola
cola = cola.replace('# --- Respaldos ---', IMAGENES + '# --- Respaldos ---', 1)
MENSAJE = 'LISTO: la app compila bien. Dispositivos con notebook y cuidado de mayores con reloj (sale en la PROXIMA build, Android e iPhone).'
cola = re.sub(r'Ok "LISTO: la app compila bien\. Sale en la PROXIMA build[^"]*"', 'Ok "%s"' % MENSAJE, cola)
assert MENSAJE in cola
cabeza = '''# aplicar-ilustraciones2-app.ps1 - App (PROXIMA build, Android e iPhone): Dispositivos con notebook y Cuida a quien mas lo necesita con reloj de pulsera (caidas: Proximamente).
# Busca las 2 imagenes nuevas que bajaste de Canva en Descargas, las achica (1000 x 753, JPEG) y reemplaza las de assets\\presentacion; cambia 2 textos de src\\Bienvenida.tsx (respaldo .bak-17dic2026-notebook).
# Va en la carpeta de la APP.
'''
guardas = '''Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "src\\Bienvenida.tsx"))) { Mal "No encuentro src\\Bienvenida.tsx en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "src\\Bienvenida.tsx")).texto 'function Foto3D') -ne 1) { Mal "src\\Bienvenida.tsx no tiene las ilustraciones 3D (falta aplicar antes aplicar-ilustraciones-app). No toco nada."; return }
if ((Contar (Leer (Join-Path $raiz "src\\Bienvenida.tsx")).texto 'Sumá tu teléfono, notebook') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
'''
total = cabeza + base[i0:j0] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›•']
assert not bad, set(bad)
open(R + 'aplicar-ilustraciones2-app.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total), len(filas))
