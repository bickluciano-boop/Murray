# Genera scripts/aplicar-un-boton-clave-app.ps1 (app, PROXIMA build): el aviso de Face ID de la pantalla de inicio muestra UN solo boton "Usar clave".
# Luciano (18/12/2026, foto del iPhone): el aviso mostraba "Usar clave" dos veces (cancelLabel y fallbackLabel con el mismo texto; error mio en aplicar-cara-primero-app.ps1).
# En iPhone, fallbackLabel "" esconde el segundo boton (documentado en expo-local-authentication). El otro aviso ("Abrir Modo Seguro...") no se toca.
import re
R = '/home/user/Murray/scripts/'
base = open(R + 'aplicar-version-captura-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
SUF = '.bak-18dic2026-unboton'
def psq(s):
    return "'" + s.replace("'", "''") + "'"
AP = 'App.tsx'
PARES = [('Face ID de inicio: un solo boton Usar clave',
          '        cancelLabel: "Usar clave",\n        fallbackLabel: "Usar clave",\n',
          '        cancelLabel: "Usar clave",\n        fallbackLabel: "",\n')]
filas = [(AP, t, v, n) for (t, v, n) in PARES]
cambios = "$cambios = @(\n" + ',\n'.join("    ,@(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
cola = base[base.index('$descargas = @()'):].replace('.bak-version', SUF)
MENSAJE = 'LISTO: la app compila bien. El aviso de Face ID de inicio muestra un solo boton Usar clave (sale en la PROXIMA build, Android e iPhone).'
cola = re.sub(r'Ok "LISTO: la app compila bien\. Sale en la PROXIMA build[^"]*"', lambda m: 'Ok "%s"' % MENSAJE, cola)
assert MENSAJE in cola
cabeza = '''# aplicar-un-boton-clave-app.ps1 - App (PROXIMA build, Android e iPhone): el aviso de Face ID de inicio muestra un solo boton "Usar clave" (antes salia dos veces).
# Cambia App.tsx (respaldo .bak-18dic2026-unboton). Va en la carpeta de la APP (la que tiene app.json).
'''
guardas = '''Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "App.tsx"))) { Mal "No encuentro App.tsx en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "App.tsx")).texto 'fallbackLabel: "",') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
'''
total = cabeza + base[i0:j0] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›•®']
assert not bad, set(bad)
open(R + 'aplicar-un-boton-clave-app.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total), len(filas))
