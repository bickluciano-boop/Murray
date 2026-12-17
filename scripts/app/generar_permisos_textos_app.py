# Genera scripts/aplicar-permisos-textos-app.ps1 (app, PROXIMA build, iPhone): textos de los carteles de permisos de iOS (ubicacion y Face ID) en app.json.
# Luciano (17/12/2026), de su lista: sacar "alerta de seguridad", "titular", "Modo Seguro" y "Ojo Guard MS". Los textos de camara, microfono y Bluetooth no se tocan (no estan en su lista).
# Cada texto esta dos veces en app.json (infoPlist y plugin): se cambian los dos para que queden iguales. Los textos siguen solo en espanol (el ingles viene despues).
import re
R = '/home/user/Murray/scripts/'
S = '/tmp/claude-0/s/092372379761/scratchpad/'
base = open(R + 'aplicar-version-captura-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
SUF = '.bak-17dic2026-permisos'
def psq(s):
    return "'" + s.replace("'", "''") + "'"
AP = 'app.json'

LOC_VIEJO = 'Ojo Guard adjunta la ubicación del teléfono a una alerta de seguridad cuando el usuario habilita esta función.'
LOC_NUEVO = 'Para que tu familia te vea en el mapa y puedas encontrar tu teléfono si lo perdés.'
FACE_VIEJO = 'Ojo Guard usa Face ID únicamente para confirmar que el titular autorizado abre Modo Seguro.'
FACE_NUEVO = 'Para que solo vos puedas abrir Ojo Guard, con tu cara.'
# OJO: en app.json la "o" de "ubicacion" va escrita como \u00f3 (barra, u, 00f3), tal cual esta en el archivo de Luciano.
SIEMPRE_VIEJO = 'Ojo Guard usa la ubicación en segundo plano cuando el titular solicita encontrar su teléfono desde Ojo Guard MS y, si compartes tu ubicaci\\u00f3n con tu familia, para que te vean en el mapa.'
SIEMPRE_NUEVO = 'Así podés encontrar tu teléfono aunque la app esté cerrada, y tu familia te ve en el mapa.'
def k(clave, v, n): return (clave, '"%s": "%s"' % (clave, v), '"%s": "%s"' % (clave, n))
PARES = [
    ('ubicacion al usar la app (cartel de iOS)',) + k('NSLocationWhenInUseUsageDescription', LOC_VIEJO, LOC_NUEVO)[1:],
    ('Face ID (cartel de iOS)',) + k('NSFaceIDUsageDescription', FACE_VIEJO, FACE_NUEVO)[1:],
    ('ubicacion al usar la app (plugin)',) + k('locationWhenInUsePermission', LOC_VIEJO, LOC_NUEVO)[1:],
    ('ubicacion siempre (plugin)',) + k('locationAlwaysAndWhenInUsePermission', SIEMPRE_VIEJO, SIEMPRE_NUEVO)[1:],
    ('Face ID (plugin)',) + k('faceIDPermission', FACE_VIEJO, FACE_NUEVO)[1:],
]
filas = [(AP, t, v, n) for (t, v, n) in PARES]
cambios = "$cambios = @(\n" + ',\n'.join("    @(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
cola = base[base.index('$descargas = @()'):].replace('.bak-version', SUF)
MENSAJE = 'LISTO: la app compila bien. Textos de ubicacion y Face ID en app.json (salen en la PROXIMA build, iPhone).'
cola = re.sub(r'Ok "LISTO: la app compila bien\. Sale en la PROXIMA build[^"]*"', lambda m: 'Ok "%s"' % MENSAJE, cola)
assert MENSAJE in cola
cabeza = '''# aplicar-permisos-textos-app.ps1 - App (PROXIMA build, iPhone): textos de los carteles de ubicacion y Face ID. Cambia app.json (respaldo .bak-17dic2026-permisos). Va en la carpeta de la APP.
'''
guardas = '''Ok "Carpeta correcta"
if ((Contar (Leer (Join-Path $raiz "app.json")).texto 'Para que solo vos puedas abrir Ojo Guard, con tu cara.') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
'''
total = cabeza + base[i0:j0] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›•®']
assert not bad, set(bad)
open(R + 'aplicar-permisos-textos-app.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total), len(filas))
