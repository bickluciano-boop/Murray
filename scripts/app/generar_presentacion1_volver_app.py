# Genera scripts/aplicar-presentacion1-volver-app.ps1 (app, PROXIMA build): vuelve "Cuida a tu familia" a UNA sola pantalla (deshace el cambio 1; Luciano 16/12/2026: la presentacion de entrada son 4 pantallas como maximo, el resto se explica en contexto).
# Luciano (16/12/2026), pantalla "Cuida a tu familia": separar mapa, SOS y avisos de Casa/Colegio, una idea por pantalla con frase corta, en voseo.
#  - Bienvenida.tsx: la primera lamina (3 viñetas) pasa a 3 laminas: "Cuida a tu familia" (mapa), "Pedi ayuda en un segundo" (SOS) y "Enterate cuando llegan" (Casa / Colegio, dibujo IlusLugares que ya existia).
#  - El resto de las laminas no se toca. En total 6 laminas, "Saltar" sigue en todas menos la ultima.
#  - IlusSos: "Manten 3 segundos" -> "Mantene 3 segundos" (voseo).
import re
R = '/home/user/Murray/scripts/'
base = open(R + 'aplicar-version-captura-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
SUF = '.bak-16dic2026-volver1'
def psq(s):
    return "'" + s.replace("'", "''") + "'"

B = 'src\\Bienvenida.tsx'

V_FAM = '''  {
    titulo: "Cuida a tu familia",
    texto: "• Mira dónde está cada uno, en el mapa y en vivo.\\n• Pide ayuda con el botón SOS: mantenlo 3 segundos y tu círculo recibe tu ubicación.\\n• Recibe avisos cuando alguien llega o sale de un lugar, como Casa o el Colegio.",
    ilus: (c) => <IlusMapa c={c} />,
    boton: "Siguiente",
  },'''
N_FAM = '''  {
    titulo: "Cuida a tu familia",
    texto: "Mirá dónde está cada uno, en el mapa y en vivo.",
    ilus: (c) => <IlusMapa c={c} />,
    boton: "Siguiente",
  },
  {
    titulo: "Pedí ayuda en un segundo",
    texto: "Mantené el botón SOS 3 segundos y tu círculo recibe tu ubicación.",
    ilus: (c) => <IlusSos c={c} />,
    boton: "Siguiente",
  },
  {
    titulo: "Enterate cuando llegan",
    texto: "Elegí un lugar, como Casa o el Colegio, y te avisamos cuando alguien llega o sale.",
    ilus: (c) => <IlusLugares c={c} />,
    boton: "Siguiente",
  },'''

V_AGR = '''// Presentacion corta (11/12/2026): una lamina por tema, cuatro en total (Familia, Dispositivos, Salud y cuidado, Todo listo).
const AGRUPAR: number[][] = [[0], [1], [2], [3]];'''
N_AGR = '''// Presentacion corta: una lamina por tema, seis en total (Familia: mapa, SOS y avisos de lugares; Dispositivos; Salud y cuidado; Todo listo).
const AGRUPAR: number[][] = [[0], [1], [2], [3], [4], [5]];'''

V_COM = '// Bienvenida: 4 laminas (Familia, Dispositivos, Salud y cuidado, Todo listo) que se muestran una sola vez, antes de pedir'
N_COM = '// Bienvenida: 6 laminas (Familia en tres, Dispositivos, Salud y cuidado, Todo listo) que se muestran una sola vez, antes de pedir'

V_SOS = 'Mantén 3 segundos'
N_SOS = 'Mantené 3 segundos'

filas = [
    (B, 'encabezado: cuatro laminas', N_COM, V_COM),
    (B, 'Familia vuelve a una sola lamina', N_FAM, V_FAM),
    (B, 'una lamina por tema (cuatro)', N_AGR, V_AGR),
]
cambios = "$cambios = @(\n" + ',\n'.join(("    ," if len(filas) == 1 else "    ") + "@(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
cola = base[base.index('$descargas = @()'):].replace('.bak-version', SUF)
MENSAJE = 'LISTO: la app compila bien. Presentacion: la Familia vuelve a una sola pantalla (sale en la PROXIMA build, Android e iPhone).'
cola = re.sub(r'Ok "LISTO: la app compila bien\. Sale en la PROXIMA build[^"]*"', 'Ok "%s"' % MENSAJE, cola)
assert MENSAJE in cola
cabeza = '''# aplicar-presentacion1-volver-app.ps1 - App (PROXIMA build, Android e iPhone): "Cuida a tu familia" vuelve a UNA sola pantalla.
# Deshace el cambio 1 de la presentacion (las tres pantallas de la familia): la presentacion de entrada queda en 4 pantallas (Familia, Dispositivos, Salud y cuidado, Todo listo).
# Cambia src\\Bienvenida.tsx (respaldo .bak-16dic2026-volver1). Va en la carpeta de la APP.
'''
guardas = '''Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "src\\Bienvenida.tsx"))) { Mal "No encuentro src\\Bienvenida.tsx en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "src\\Bienvenida.tsx")).texto 'function IlusAlrededor') -ne 0) { Mal "src\\Bienvenida.tsx ya tiene el cambio 2. No toco nada."; return }
if ((Contar (Leer (Join-Path $raiz "src\\Bienvenida.tsx")).texto 'Pedí ayuda en un segundo') -ne 1) { Avi "La Familia ya estaba en una sola pantalla. No toco nada."; return }
'''
total = cabeza + base[i0:j0] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›•']
assert not bad, set(bad)
open(R + 'aplicar-presentacion1-volver-app.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total), len(filas))
