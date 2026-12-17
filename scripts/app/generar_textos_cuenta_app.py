# Genera scripts/aplicar-textos-cuenta-app.ps1 (app, PROXIMA build): "Crea tu cuenta" pasa a "Creá tu cuenta" y el pie de "Preparar este telefono" ya no dice "administrador".
# Luciano (17/12/2026): voseo en el titulo de la cuenta y un pie de "Preparar este telefono" en palabras de todos los dias (sin "administrador").
import re
R = '/home/user/Murray/scripts/'
base = open(R + 'aplicar-version-captura-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
SUF = '.bak-17dic2026-textos'
def psq(s):
    return "'" + s.replace("'", "''") + "'"
AP = 'App.tsx'

PARES = [
    ('titulo de la cuenta en voseo',
     '<Text style={styles.setupTitle}>Crea tu cuenta</Text>',
     '<Text style={styles.setupTitle}>Creá tu cuenta</Text>'),
    ('pie de Preparar este telefono sin la palabra administrador',
     '              La cámara y la ubicación requieren autorización del administrador.\n'
     '              iPhone y Android muestran sus indicadores de privacidad cuando se\n'
     '              usan.\n',
     '              Ojo Guard te va a pedir permiso para usar la cámara y la ubicación.\n'
     '              El iPhone y el Android muestran un aviso cuando se usan.\n'),
]
filas = [(AP, t, v, n) for (t, v, n) in PARES]
cambios = "$cambios = @(\n" + ',\n'.join("    @(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
cola = base[base.index('$descargas = @()'):].replace('.bak-version', SUF)
MENSAJE = 'LISTO: la app compila bien. El titulo dice Creá tu cuenta y el pie de Preparar este telefono ya no dice administrador (sale en la PROXIMA build, Android e iPhone).'
cola = re.sub(r'Ok "LISTO: la app compila bien\. Sale en la PROXIMA build[^"]*"', lambda m: 'Ok "%s"' % MENSAJE, cola)
assert MENSAJE in cola
cabeza = '''# aplicar-textos-cuenta-app.ps1 - App (PROXIMA build, Android e iPhone): "Creá tu cuenta" en voseo y el pie de "Preparar este telefono" sin la palabra "administrador".
# Cambia App.tsx (respaldo .bak-17dic2026-textos). Va en la carpeta de la APP.
'''
guardas = '''Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "App.tsx"))) { Mal "No encuentro App.tsx en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "App.tsx")).texto 'Creá tu cuenta') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
'''
total = cabeza + base[i0:j0] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›•®']
assert not bad, set(bad)
open(R + 'aplicar-textos-cuenta-app.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total), len(filas))
