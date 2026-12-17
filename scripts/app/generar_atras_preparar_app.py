# Genera scripts/aplicar-atras-preparar-app.ps1 (app, PROXIMA build): "Preparar este telefono" (paso 4 de 4) tiene un boton "Atras" que vuelve al paso 3 (la foto de perfil).
# Luciano (17/12/2026): "seria conveniente que aca este la palabra atras y se pueda ir un paso para atras". Reusa el boton cancelar que ya existe (solo se mostraba en Ajustes). Desde la foto, "Mas tarde" o la foto vuelven a Preparar este telefono. El paso 3 -> 2 (cuenta/codigo) no se toca.
import re
R = '/home/user/Murray/scripts/'
base = open(R + 'aplicar-version-captura-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
SUF = '.bak-17dic2026-atras'
def psq(s):
    return "'" + s.replace("'", "''") + "'"
AP = 'App.tsx'

PARES = [
    ('Atras en Preparar este telefono vuelve a la foto',
     '            : undefined\n        }\n      />\n      </>\n',
     '            : () => setScreen("identity")\n        }\n      />\n      </>\n'),
    ('el boton dice Atras la primera vez',
     '<Text style={[styles.cancelButtonText, { fontSize: 15 }]}>Volver sin guardar</Text>',
     '<Text style={[styles.cancelButtonText, { fontSize: 15 }]}>{firstRun ? "Atrás" : "Volver sin guardar"}</Text>'),
]
filas = [(AP, t, v, n) for (t, v, n) in PARES]
cambios = "$cambios = @(\n" + ',\n'.join("    @(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
cola = base[base.index('$descargas = @()'):].replace('.bak-version', SUF)
MENSAJE = 'LISTO: la app compila bien. Preparar este telefono tiene un boton Atras que vuelve a la foto (sale en la PROXIMA build, Android e iPhone).'
cola = re.sub(r'Ok "LISTO: la app compila bien\. Sale en la PROXIMA build[^"]*"', lambda m: 'Ok "%s"' % MENSAJE, cola)
assert MENSAJE in cola
cabeza = '''# aplicar-atras-preparar-app.ps1 - App (PROXIMA build, Android e iPhone): boton "Atras" en "Preparar este telefono" (paso 4 de 4), vuelve al paso 3 (la foto).
# Cambia App.tsx (respaldo .bak-17dic2026-atras). Va en la carpeta de la APP.
'''
guardas = '''Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "App.tsx"))) { Mal "No encuentro App.tsx en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "App.tsx")).texto '{firstRun ? "Atrás" : "Volver sin guardar"}') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
'''
total = cabeza + base[i0:j0] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›•®']
assert not bad, set(bad)
open(R + 'aplicar-atras-preparar-app.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total), len(filas))
