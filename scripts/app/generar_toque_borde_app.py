# Genera scripts/aplicar-toque-borde-app.ps1 (app, PROXIMA build): tocar cerca de los costados de la pantalla negra abre el teclado directo; en el centro sigue pidiendo la cara (Face ID).
# Pedido de Luciano (18/12/2026): desde la build 89 cualquier toque pide primero la cara y, si lo reconoce, el teclado nunca sale; el queria poder abrir el teclado tocando "desde el costado".
# Toca App.tsx (respaldo .bak-18dic2026-toqueborde). Requiere cara-primero (build 89) ya aplicado.
import re
R = '/home/user/Murray/scripts/'
base = open(R + 'aplicar-version-captura-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
SUF = '.bak-18dic2026-toqueborde'
def psq(s):
    return "'" + s.replace("'", "''") + "'"
M = 'App.tsx'

PARES = [
    ('toque borde: costados abren el teclado, centro pide la cara',
     '      accessibilityLabel="Protector de Ojo Guard"\n'
     '      onPress={() => void abrirConCaraOHuella()}\n',
     '      accessibilityLabel="Protector de Ojo Guard"\n'
     '      onPress={(evento) => {\n'
     '        // Cerca de los costados: teclado directo. En el centro: cara primero (Face ID).\n'
     '        const toqueX = evento.nativeEvent.pageX;\n'
     '        if (toqueX < screenWidth * 0.22 || toqueX > screenWidth * 0.78) {\n'
     '          if (!pinVisible && alertState === "idle") setPinVisible(true);\n'
     '          return;\n'
     '        }\n'
     '        void abrirConCaraOHuella();\n'
     '      }}\n'),
]
filas = [(M, t, v, n) for (t, v, n) in PARES]
# Una sola fila: la coma inicial evita que PowerShell aplane @(@(...)) (si no, $c[0] es la primera letra).
cambios = "$cambios = @(\n" + ',\n'.join("    " + ("," if len(filas) == 1 else "") + "@(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
cola = base[base.index('$descargas = @()'):].replace('.bak-version', SUF)
MENSAJE = 'LISTO: la app compila bien. Tocar cerca de los costados de la pantalla negra abre el teclado; el centro sigue pidiendo la cara (sale en la PROXIMA build, Android e iPhone).'
cola = re.sub(r'Ok "LISTO: la app compila bien\. Sale en la PROXIMA build[^"]*"', lambda m: 'Ok "%s"' % MENSAJE, cola)
assert MENSAJE in cola
cabeza = '''# aplicar-toque-borde-app.ps1 - App (PROXIMA build, Android e iPhone): tocar cerca de los costados de la pantalla negra abre el teclado directo; el centro sigue pidiendo la cara.
# Cambia App.tsx (respaldo .bak-18dic2026-toqueborde). Va en la carpeta de la APP. Requiere cara-primero (build 89) ya aplicado.
'''
guardas = '''Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "App.tsx"))) { Mal "No encuentro App.tsx en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "App.tsx")).texto 'async function abrirConCaraOHuella()') -eq 0) { Mal "Falta aplicar antes aplicar-cara-primero-app.ps1. No toco nada."; return }
if ((Contar (Leer (Join-Path $raiz "App.tsx")).texto 'Cerca de los costados: teclado directo') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
'''
total = cabeza + base[i0:j0] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›•®']
assert not bad, set(bad)
open(R + 'aplicar-toque-borde-app.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total), len(filas))
