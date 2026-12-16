# Genera scripts/aplicar-ilustraciones-app.ps1 (app, PROXIMA build): presentacion de 4 laminas con ilustraciones 3D.
# Luciano (16/12/2026): "siempre con diseno ilustracion". Estilo aprobado: 3D suave (generado en Canva), azul marino / marfil / dorado.
#  - Las 4 imagenes (2336x1760, bajadas por Luciano a Descargas con el nombre que les puso Canva) se buscan por el comienzo del nombre, se achican a 1000x753 JPEG (calidad 85, unos 100 KB cada una) y se guardan en assets\\presentacion\\{familia,dispositivos,mayores,permisos}.jpg
#  - Bienvenida.tsx: componente Foto3D (imagen con esquinas redondeadas, 320x240) en lugar de los dibujos de formas; textos en voseo y una frase corta; "Todo listo para empezar" -> "Un ultimo paso".
import re
R = '/home/user/Murray/scripts/'
base = open(R + 'aplicar-version-captura-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
SUF = '.bak-16dic2026-ilustraciones'
def psq(s):
    return "'" + s.replace("'", "''") + "'"

B = 'src\\Bienvenida.tsx'

V_COM = '// Bienvenida: 4 laminas (Familia, Dispositivos, Salud y cuidado, Todo listo) que se muestran una sola vez, antes de pedir\n// el acceso. Todo esta dibujado con vistas de React Native (sin imagenes ni\n// librerias nuevas), con los colores de la paleta de la app, asi que sigue al\n// modo claro/noche.'
N_COM = """// Bienvenida: 4 laminas (Familia, Dispositivos, Salud y cuidado, Un ultimo paso) que se muestran una sola vez, antes de pedir
// el acceso. Cada una lleva una ilustracion 3D (assets/presentacion), con los colores
// de la paleta de la app: la imagen va dentro de una tarjeta redondeada, asi que se ve
// igual en modo claro y noche."""

FOTO = """function Foto3D({ c, origen }: { c: Colores; origen: number }) {
  return (
    <View style={{ width: 320, height: 240, borderRadius: 28, overflow: "hidden", backgroundColor: c.noche ? "#1B2036" : "#F6F1E7" }}>
      <Image source={origen} style={{ width: 320, height: 240 }} resizeMode="cover" />
    </View>
  );
}

"""
V_DIAPO = 'type Diapo = { titulo: string; texto: string; ilus: (c: Colores) => ReactNode; boton: string };'

V_TEMAS = 'const TEMAS: Diapo[] = [\n  {\n    titulo: "Cuida a tu familia",\n    texto: "• Mira dónde está cada uno, en el mapa y en vivo.\\n• Pide ayuda con el botón SOS: mantenlo 3 segundos y tu círculo recibe tu ubicación.\\n• Recibe avisos cuando alguien llega o sale de un lugar, como Casa o el Colegio.",\n    ilus: (c) => <IlusMapa c={c} />,\n    boton: "Siguiente",\n  },\n  {\n    titulo: "Protege tus dispositivos",\n    texto: "• Si pierdes el teléfono: hazlo sonar, ubícalo y activa el Modo perdido.\\n• Si alguien intenta abrirlo, se guarda una foto, 10 segundos de audio y la ubicación.\\n• Suma relojes, auriculares y objetos con Bluetooth: te avisamos si se alejan.",\n    ilus: (c) => <IlusPerdido c={c} />,\n    boton: "Siguiente",\n  },\n  {\n    titulo: "Cuida a quien más lo necesita",\n    texto: "• Recordatorios de medicamentos: la familia ve si ya confirmó que lo tomó.\\n• Avisos si el teléfono se queda sin batería o sin señal.\\n• Una tarjeta de salud con datos médicos para una emergencia.\\n• Próximamente: aviso a la familia si un reloj detecta una caída.",\n    ilus: (c) => <IlusSalud c={c} />,\n    boton: "Siguiente",\n  },\n  { titulo: "Todo listo para empezar", texto: "Falta darle a Ojo Guard dos permisos para poder avisarte a tiempo. Te los pedimos uno por uno, con una explicación cada vez.", ilus: (c) => <IlusListo c={c} />, boton: "Continuar" },\n];'
N_TEMAS = """const TEMAS: Diapo[] = [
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
];"""

filas = [
    (B, 'comentario del encabezado', V_COM, N_COM),
    (B, 'componente Foto3D', V_DIAPO, FOTO + V_DIAPO),
    (B, 'cuatro laminas con ilustracion 3D', V_TEMAS, N_TEMAS),
]
cambios = "$cambios = @(\n" + ',\n'.join(("    ," if len(filas) == 1 else "    ") + "@(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
cola = base[base.index('$descargas = @()'):].replace('.bak-version', SUF)

IMAGENES = r'''# --- Ilustraciones: buscar en Descargas, achicar y guardar en assets\presentacion ---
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

'''
assert '# --- Respaldos ---' in cola
cola = cola.replace('# --- Respaldos ---', IMAGENES + '# --- Respaldos ---', 1)
MENSAJE = 'LISTO: la app compila bien. Presentacion de 4 pantallas con ilustraciones 3D (sale en la PROXIMA build, Android e iPhone).'
cola = re.sub(r'Ok "LISTO: la app compila bien\. Sale en la PROXIMA build[^"]*"', 'Ok "%s"' % MENSAJE, cola)
assert MENSAJE in cola
cabeza = '''# aplicar-ilustraciones-app.ps1 - App (PROXIMA build, Android e iPhone): presentacion de 4 pantallas con ilustraciones 3D.
# Busca las 4 imagenes que bajaste de Canva en Descargas, las achica (1000 x 753, JPEG) y las guarda en assets\\presentacion; cambia src\\Bienvenida.tsx (respaldo .bak-16dic2026-ilustraciones).
# Va en la carpeta de la APP.
'''
guardas = '''Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "src\\Bienvenida.tsx"))) { Mal "No encuentro src\\Bienvenida.tsx en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "src\\Bienvenida.tsx")).texto 'function Foto3D') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
'''
total = cabeza + base[i0:j0] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›•']
assert not bad, set(bad)
open(R + 'aplicar-ilustraciones-app.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total), len(filas))
