# Genera scripts/aplicar-ubicacion-textos-app.ps1 (app, PROXIMA build): el aviso "Falta ubicacion en segundo plano" con palabras de todos los dias y sin la version/build en la pantalla de bloqueo.
# Luciano (17/12/2026), de su lista "Permisos de ubicacion" y "Face ID y teclado": titulo "Sin esto, no vas a poder encontrar tu telefono si te lo roban", botones "Activar ahora" y "Mas tarde"; sacar version y numero de build de la esquina inferior.
# "Activar ahora" hace lo mismo que el viejo "Abrir configuracion" (abre los ajustes del telefono) y "Mas tarde" lo mismo que "Seguir sin ubicacion remota". La version y el build se siguen viendo en Ajustes.
import re
R = '/home/user/Murray/scripts/'
base = open(R + 'aplicar-version-captura-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
SUF = '.bak-17dic2026-ubicacion'
def psq(s):
    return "'" + s.replace("'", "''") + "'"
AP = 'App.tsx'

PARES = [
    ('aviso de ubicacion en segundo plano con palabras de todos los dias',
     '        Alert.alert(\n          "Falta ubicación en segundo plano",\n          "Para encontrar este teléfono desde Ojo Guard MS cuando la app está cerrada, elige Permitir todo el tiempo en la configuración de ubicación.",\n          [\n            { text: "Seguir sin ubicación remota", style: "cancel" },\n            { text: "Abrir configuración", onPress: () => void openSystemSettings() },\n          ],\n        );\n',
     '        Alert.alert(\n          "Sin esto, no vas a poder encontrar tu teléfono si te lo roban",\n          Platform.OS === "ios"\n            ? "Entrá a la configuración de ubicación y elegí «Siempre», así podés encontrarlo aunque la app esté cerrada."\n            : "Entrá a la configuración de ubicación y elegí «Permitir todo el tiempo», así podés encontrarlo aunque la app esté cerrada.",\n          [\n            { text: "Más tarde", style: "cancel" },\n            { text: "Activar ahora", onPress: () => void openSystemSettings() },\n          ],\n        );\n'),
    ('sin version ni build en la pantalla de bloqueo',
     '        {pinVisible || lostModeActive ? (\n          <Text style={styles.guardVersion}>{APP_VERSION} · build {APP_BUILD_LABEL}</Text>\n        ) : null}\n',
     '        {/* Sin versión ni build en la pantalla de bloqueo: se ven en Ajustes. */}\n'),
]
filas = [(AP, t, v, n) for (t, v, n) in PARES]
cambios = "$cambios = @(\n" + ',\n'.join("    @(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
cola = base[base.index('$descargas = @()'):].replace('.bak-version', SUF)
MENSAJE = 'LISTO: la app compila bien. El aviso de ubicacion en segundo plano tiene palabras de todos los dias y la pantalla de bloqueo ya no muestra la version (sale en la PROXIMA build, Android e iPhone).'
cola = re.sub(r'Ok "LISTO: la app compila bien\. Sale en la PROXIMA build[^"]*"', lambda m: 'Ok "%s"' % MENSAJE, cola)
assert MENSAJE in cola
cabeza = '''# aplicar-ubicacion-textos-app.ps1 - App (PROXIMA build, Android e iPhone): el aviso "Falta ubicacion en segundo plano" dice "Sin esto, no vas a poder encontrar tu telefono si te lo roban" con botones "Activar ahora" y "Mas tarde", y la pantalla de bloqueo ya no muestra version ni build.
# La version y el build se siguen viendo en Ajustes. Cambia App.tsx (respaldo .bak-17dic2026-ubicacion). Va en la carpeta de la APP.
'''
guardas = '''Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "App.tsx"))) { Mal "No encuentro App.tsx en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "App.tsx")).texto 'Sin esto, no vas a poder encontrar tu teléfono si te lo roban') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
'''
total = cabeza + base[i0:j0] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›•®']
assert not bad, set(bad)
open(R + 'aplicar-ubicacion-textos-app.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total), len(filas))
