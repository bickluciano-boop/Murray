# Genera scripts/aplicar-llavero-geocercos-vivo-sos-app.ps1 (app, PROXIMA build iPhone): zonas, ubicacion en vivo y SOS dejan de confundir "no se pudo leer el llavero" con "no hay vinculo".
# Por que (21/12/2026): los tres leian el vinculo con `loadNativeEnrollment().catch(() => null)`. Si el llavero no se puede leer (iPhone recien reiniciado y todavia sin desbloquear, o la
#   version vieja de la clave) el error se volvia null y: las zonas se APAGABAN (adjustFamilyGeofences y al cruzar un borde), la ubicacion en vivo se APAGABA ("sin vinculo") y el SOS
#   decia "Este telefono no esta vinculado al panel" aunque lo estuviera. Es el mismo defecto que ya se arreglo en la ubicacion familiar (aplicar-llavero-segundo-plano-app.ps1).
# Que hace (3 archivos; los textos viejos salen de lo que Luciano pego el 21/12/2026 con un comando de solo lectura):
#   src\familyGeofence.ts  si la lectura falla, NO apaga las zonas (en los dos lugares); solo las apaga si la lectura anduvo y no hay vinculo.
#   src\liveLocation.ts    igual con la ubicacion en vivo.
#   src\sosTask.ts         si la lectura falla, el SOS avisa que no pudo LEER el vinculo (no que "no esta vinculado") y pide desbloquear el iPhone y probar de nuevo.
# Requiere aplicar-llavero-segundo-plano-app.ps1 (con las claves nuevas, el caso comun ya queda resuelto; esto cubre el que queda).
import re
R = '/home/user/Murray/scripts/'
base = open(R + 'aplicar-version-captura-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
SUF = '.bak-21dic2026-llavero2'
def psq(s):
    return "'" + s.replace("'", "''") + "'"
filas = []
def cambio(archivo, rotulo, viejo, nuevo):
    filas.append((archivo, rotulo, viejo, nuevo))

LECTURA = (
 '    const lecturaVinculo = await loadNativeEnrollment().then(\n'
 '      (vinculo) => ({ leido: true as const, vinculo }),\n'
 '      () => ({ leido: false as const, vinculo: null }),\n'
 '    );\n')

# ---------------------------------------------------------------- src\familyGeofence.ts
F = 'src\\familyGeofence.ts'
cambio(F, 'renovar zonas: no apagar si el llavero no se puede leer',
 '    const enrollment = await loadNativeEnrollment().catch(() => null);\n'
 '    if (!enrollment) {\n'
 '      await stopFamilyGeofences();\n'
 '      return;\n'
 '    }\n'
 '    const lugares = await pedirLugares(enrollment).catch(() => null);',
 '    // 21/12/2026: un error al leer el llavero (iPhone recien reiniciado y sin desbloquear) no es "sin vinculo": se dejan las zonas como estan en vez de apagarlas.\n'
 + LECTURA +
 '    if (!lecturaVinculo.leido) return;\n'
 '    const enrollment = lecturaVinculo.vinculo;\n'
 '    if (!enrollment) {\n'
 '      await stopFamilyGeofences();\n'
 '      return;\n'
 '    }\n'
 '    const lugares = await pedirLugares(enrollment).catch(() => null);')
cambio(F, 'cruzar un borde: no apagar si el llavero no se puede leer',
 '    const enrollment = await loadNativeEnrollment().catch(() => null);\n'
 '    if (!enrollment) {\n'
 '      await stopFamilyGeofences();\n'
 '      return;\n'
 '    }\n'
 '    const position =',
 '    // 21/12/2026: igual que arriba: si el llavero no se puede leer, este aviso se pierde pero las zonas siguen registradas.\n'
 + LECTURA +
 '    if (!lecturaVinculo.leido) return;\n'
 '    const enrollment = lecturaVinculo.vinculo;\n'
 '    if (!enrollment) {\n'
 '      await stopFamilyGeofences();\n'
 '      return;\n'
 '    }\n'
 '    const position =')

# ---------------------------------------------------------------- src\liveLocation.ts
F = 'src\\liveLocation.ts'
cambio(F, 'ubicacion en vivo: no apagar si el llavero no se puede leer',
 '    const enrollment = await loadNativeEnrollment().catch(() => null);\n'
 '    if (!enrollment) {\n'
 '      await stopLiveLocation("sin vinculo");\n'
 '      return;\n'
 '    }',
 '    // 21/12/2026: un error al leer el llavero (iPhone recien reiniciado y sin desbloquear) no es "sin vinculo": se salta este punto y el seguimiento en vivo sigue.\n'
 + LECTURA +
 '    if (!lecturaVinculo.leido) return;\n'
 '    const enrollment = lecturaVinculo.vinculo;\n'
 '    if (!enrollment) {\n'
 '      await stopLiveLocation("sin vinculo");\n'
 '      return;\n'
 '    }')

# ---------------------------------------------------------------- src\sosTask.ts
F = 'src\\sosTask.ts'
cambio(F, 'SOS: distinguir "no se pudo leer" de "no esta vinculado"',
 '    const enrollment = await loadNativeEnrollment().catch(() => null);\n'
 '    if (!enrollment) {\n'
 '      await avisar("No se pudo mandar el SOS", "Este teléfono no está vinculado al panel de Ojo Guard.");\n'
 '      return;\n'
 '    }',
 '    // 21/12/2026: antes un error al leer el llavero se mostraba como "no esta vinculado", que es falso y confunde en una emergencia.\n'
 + LECTURA +
 '    if (!lecturaVinculo.leido) {\n'
 '      await avisar(\n'
 '        "No se pudo mandar el SOS",\n'
 '        "No se pudo leer el vínculo de este teléfono con Ojo Guard (por ejemplo, si el iPhone se acaba de reiniciar y todavía no lo desbloqueaste). Desbloqueá el iPhone y probá de nuevo.",\n'
 '      );\n'
 '      return;\n'
 '    }\n'
 '    const enrollment = lecturaVinculo.vinculo;\n'
 '    if (!enrollment) {\n'
 '      await avisar("No se pudo mandar el SOS", "Este teléfono no está vinculado al panel de Ojo Guard.");\n'
 '      return;\n'
 '    }')

cambios = "$cambios = @(\n" + ',\n'.join(("    ," if len(filas) == 1 else "    ") + "@(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
cola = base[base.index('$descargas = @()'):].replace('.bak-version', SUF)
MENSAJE = 'LISTO: la app compila bien. Zonas, ubicacion en vivo y SOS ya no se apagan ni mienten si el llavero no se puede leer. Sale en la PROXIMA build de iPhone.'
cola = re.sub(r'Ok "LISTO: la app compila bien\. Sale en la PROXIMA build[^"]*"', 'Ok "%s"' % MENSAJE, cola)
assert MENSAJE in cola
cabeza = '''# aplicar-llavero-geocercos-vivo-sos-app.ps1 - App (PROXIMA build iPhone): zonas, ubicacion en vivo y SOS dejan de confundir "no se pudo leer el llavero" con "no hay vinculo".
# Antes, si el llavero no se podia leer, las zonas y la ubicacion en vivo se apagaban solas y el SOS decia "no esta vinculado" aunque lo estuviera.
# Cambia src\\familyGeofence.ts, src\\liveLocation.ts y src\\sosTask.ts (respaldos .bak-21dic2026-llavero2). Requiere aplicar-llavero-segundo-plano-app.ps1. Va en la carpeta de la APP. No toca el panel.
'''
guardas = '''Ok "Carpeta correcta"
foreach ($f in @("src\\remoteStorage.ts", "src\\familyGeofence.ts", "src\\liveLocation.ts", "src\\sosTask.ts")) {
    if (-not (Test-Path (Join-Path $raiz $f))) { Mal ("No encuentro " + $f + " en esta carpeta."); return }
}
if ((Contar (Leer (Join-Path $raiz "src\\remoteStorage.ts")).texto 'ENROLLMENT_KEY_V2') -eq 0) { Mal "Falta aplicar primero aplicar-llavero-segundo-plano-app.ps1. No toco nada."; return }
if ((Contar (Leer (Join-Path $raiz "src\\liveLocation.ts")).texto 'lecturaVinculo') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
'''
total = cabeza + base[i0:j0] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›•']
assert not bad, set(bad)
open(R + 'aplicar-llavero-geocercos-vivo-sos-app.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total), len(filas))
