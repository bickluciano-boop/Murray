# Genera scripts/aplicar-permisos-camara-app.ps1 (app, PROXIMA build, iPhone): textos de los carteles de camara, microfono y Bluetooth (app.json) en palabras de todos los dias, sin "administrador" ni "titular".
# Luciano (17/12/2026): "administrador" no se entiende. Cada texto esta dos veces en app.json (infoPlist y plugin): se cambian los dos para que queden iguales. Siguen solo en espanol (el ingles viene despues).
import re
R = '/home/user/Murray/scripts/'
S = '/tmp/claude-0/s/092372379761/scratchpad/'
base = open(R + 'aplicar-version-captura-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
SUF = '.bak-17dic2026-permisos2'
def psq(s):
    return "'" + s.replace("'", "''") + "'"
AP = 'app.json'

CAM_VIEJO = 'Ojo Guard usa las cámaras frontal y trasera únicamente al registrar un intento de acceso según las reglas de seguridad configuradas.'
CAM_NUEVO = 'Para sacarte la foto de perfil y, si alguien se equivoca al querer abrir tu teléfono, sacarle una foto a esa persona.'
MIC_VIEJO_PLIST = 'Ojo Guard puede registrar un fragmento breve de audio junto con una evidencia solamente cuando el administrador lo autoriza.'
MIC_VIEJO_PLUGIN = 'Ojo Guard usa el micrófono solamente para un fragmento breve autorizado junto con una evidencia.'
MIC_NUEVO = 'Para grabar unos segundos de audio junto con la foto de un intento de acceso, solo si vos lo autorizás.'
BT_VIEJO = 'Ojo Guard usa Bluetooth únicamente para encontrar y administrar los accesorios que el titular decide agregar.'
BT_NUEVO = 'Para encontrar y conectar los accesorios que vos agregues.'
def k(clave, v, n): return '"%s": "%s"' % (clave, v), '"%s": "%s"' % (clave, n)
PARES = [
    ('camara (cartel de iOS)',) + k('NSCameraUsageDescription', CAM_VIEJO, CAM_NUEVO),
    ('microfono (cartel de iOS)',) + k('NSMicrophoneUsageDescription', MIC_VIEJO_PLIST, MIC_NUEVO),
    ('Bluetooth (cartel de iOS)',) + k('NSBluetoothAlwaysUsageDescription', BT_VIEJO, BT_NUEVO),
    ('camara (plugin)',) + k('cameraPermission', CAM_VIEJO, CAM_NUEVO),
    ('microfono (plugin)',) + k('microphonePermission', MIC_VIEJO_PLUGIN, MIC_NUEVO),
    ('Bluetooth (plugin)',) + k('bluetoothAlwaysPermission', BT_VIEJO, BT_NUEVO),
]
filas = [(AP, t, v, n) for (t, v, n) in PARES]
cambios = "$cambios = @(\n" + ',\n'.join("    @(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
cola = base[base.index('$descargas = @()'):].replace('.bak-version', SUF)
MENSAJE = 'LISTO: la app compila bien. Textos de camara, microfono y Bluetooth en app.json (salen en la PROXIMA build, iPhone).'
cola = re.sub(r'Ok "LISTO: la app compila bien\. Sale en la PROXIMA build[^"]*"', lambda m: 'Ok "%s"' % MENSAJE, cola)
assert MENSAJE in cola
cabeza = '''# aplicar-permisos-camara-app.ps1 - App (PROXIMA build, iPhone): textos de los carteles de camara, microfono y Bluetooth. Cambia app.json (respaldo .bak-17dic2026-permisos2). Va en la carpeta de la APP.
'''
guardas = '''Ok "Carpeta correcta"
if ((Contar (Leer (Join-Path $raiz "app.json")).texto 'Para encontrar y conectar los accesorios que vos agregues.') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
'''
total = cabeza + base[i0:j0] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›•®']
assert not bad, set(bad)
open(R + 'aplicar-permisos-camara-app.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total), len(filas))
