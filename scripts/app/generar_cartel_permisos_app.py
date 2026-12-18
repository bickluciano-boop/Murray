# Genera scripts/aplicar-cartel-permisos-app.ps1 (app, PROXIMA build): quita el cartel viejo "Sin esto, no vas a poder encontrar tu telefono..." de la activacion.
# Motivo (foto de Luciano, build 91): ese Alert de persistDraft aparecia ENCIMA del paso final obligatorio "Ultimo paso: revisar permisos", que ya avisa lo mismo en rojo.
# Solo se muestra cuando se guarda desde Ajustes (screen !== "setup"), donde no hay paso final. El pedido de "Siempre" del sistema se conserva.
# Toca App.tsx (respaldo .bak-18dic2026-cartelpermisos). Requiere aplicar-permisos-final-app.ps1 ya aplicado.
import re
R = '/home/user/Murray/scripts/'
base = open(R + 'aplicar-version-captura-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
SUF = '.bak-18dic2026-cartelpermisos'
def psq(s):
    return "'" + s.replace("'", "''") + "'"
M = 'App.tsx'

PARES = [
    ('cartel permisos: el aviso viejo de Siempre solo fuera de la activacion',
     '      const backgroundLocation = await Location.requestBackgroundPermissionsAsync();\n'
     '      if (!backgroundLocation.granted) {\n'
     '        Alert.alert(\n'
     '          "Sin esto, no vas a poder encontrar tu tel\u00e9fono si te lo roban",\n',
     '      const backgroundLocation = await Location.requestBackgroundPermissionsAsync();\n'
     '      // En la activacion (screen === "setup") lo avisa el paso final de permisos; este cartel queda solo para guardar desde Ajustes.\n'
     '      if (!backgroundLocation.granted && screen !== "setup") {\n'
     '        Alert.alert(\n'
     '          "Sin esto, no vas a poder encontrar tu tel\u00e9fono si te lo roban",\n'),
]
filas = [(M, t, v, n) for (t, v, n) in PARES]
# Una sola fila: la coma inicial evita que PowerShell aplane @(@(...)) (si no, $c[0] es la primera letra).
cambios = "$cambios = @(\n" + ',\n'.join("    " + ("," if len(filas) == 1 else "") + "@(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
cola = base[base.index('$descargas = @()'):].replace('.bak-version', SUF)
MENSAJE = 'LISTO: la app compila bien. Al activar ya no sale el cartel viejo de Siempre encima del paso final de permisos (sale en la PROXIMA build, Android e iPhone).'
cola = re.sub(r'Ok "LISTO: la app compila bien\. Sale en la PROXIMA build[^"]*"', lambda m: 'Ok "%s"' % MENSAJE, cola)
assert MENSAJE in cola
cabeza = '''# aplicar-cartel-permisos-app.ps1 - App (PROXIMA build, Android e iPhone): al activar, quita el cartel viejo de Siempre que salia encima del paso final de permisos.
# Cambia App.tsx (respaldo .bak-18dic2026-cartelpermisos). Va en la carpeta de la APP. Requiere aplicar-permisos-final-app.ps1 ya aplicado.
'''
guardas = '''Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "App.tsx"))) { Mal "No encuentro App.tsx en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "App.tsx")).texto 'const [permisosFinal, setPermisosFinal]') -eq 0) { Mal "Falta aplicar antes aplicar-permisos-final-app.ps1. No toco nada."; return }
if ((Contar (Leer (Join-Path $raiz "App.tsx")).texto '!backgroundLocation.granted && screen !== "setup"') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
'''
total = cabeza + base[i0:j0] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›•®']
assert not bad, set(bad)
open(R + 'aplicar-cartel-permisos-app.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total), len(filas))
