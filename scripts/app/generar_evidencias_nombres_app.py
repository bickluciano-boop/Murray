# Genera scripts/aplicar-evidencias-nombres-app.ps1 (app, PROXIMA build, Android e iPhone): nombres de Evidencias.
# El grupo "Fotos de Intrusos" pasa a "Evidencias" y la seccion "Evidencia y ubicacion" a "Que se guarda como evidencia". Solo nombres; la galeria se queda en la app.
#
import re, hashlib, subprocess
R = '/home/user/Murray/scripts/'
COMMIT_ARCHIVOS = 'dda6d8b97b5c7018d667e763d90ab91725952712'
import sys
sys.path.insert(0, R + 'app')
A = 'App.tsx'
G = 'src\\GruposConfiguracion.tsx'
I = 'src\\indiceBusqueda.ts'
# Lineas reales de la app de Luciano: App.tsx (Select-String 30/11/2026), GruposConfiguracion-actual.tsx linea 50, indiceBusqueda.ts linea 33 (y 53 de la copia del repo).
filas = [(A, 'nombres: la seccion de Claves y seguridad se llama "Que se guarda como evidencia"', 'grupo="claves" title="Evidencia y ubicación"', 'grupo="claves" title="Qué se guarda como evidencia"'),
         (G, 'nombres: el grupo Fotos de Intrusos pasa a "Evidencias"', 'fotos: { titulo: "Fotos de Intrusos", resumen: "Los intentos de entrada que registró este teléfono." },', 'fotos: { titulo: "Evidencias", resumen: "Los intentos de entrada que registró este teléfono, con sus fotos, audio y ubicación." },'),
         (I, 'nombres: el buscador dice "Esta en: Evidencias"', 'fotos: "Fotos de Intrusos",', 'fotos: "Evidencias",'),
         (I, 'nombres: el buscador encuentra "Que se guarda como evidencia"', '{ id: "evidencia-ubicacion", titulo: "Evidencia y ubicación",', '{ id: "evidencia-ubicacion", titulo: "Qué se guarda como evidencia",')]
base = open(R + 'aplicar-version-captura-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
def psq(s):
    return "'" + s.replace("'", "''") + "'"
def sha(ruta):
    return hashlib.sha256(open(ruta, 'rb').read()).hexdigest()
nuevos = [('GrillaAjustes.tsx', 'src\\GrillaAjustes.tsx')]
for a_, _ in nuevos:
    # el archivo del commit fijado tiene que ser IGUAL al archivo local (si no, la huella del instalador no coincidiria)
    en_commit = subprocess.run(['git', '-C', R, 'show', COMMIT_ARCHIVOS + ':scripts/app/src/' + a_], capture_output=True).stdout
    assert hashlib.sha256(en_commit).hexdigest() == sha(R + 'app/src/' + a_), a_
# Con UNA sola descarga, PowerShell aplana @(@(...)): hay que anteponer una coma (,@(...)).
descargas = "$descargas = @(\n" + ',\n'.join(("    ," if len(nuevos) == 1 else "    ") + "@(%s, %s, %s)" % (psq('https://raw.githubusercontent.com/bickluciano-boop/Murray/%s/scripts/app/src/%s' % (COMMIT_ARCHIVOS, a_)), psq(b_), psq(sha(R + 'app/src/' + a_))) for a_, b_ in nuevos) + "\n)\n"
cambios = "$cambios = @(\n" + ',\n'.join(("    ," if len(filas) == 1 else "    ") + "@(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
cabeza = '''# aplicar-evidencias-nombres-app.ps1 - App (PROXIMA build, Android e iPhone). Luciano (30/11/2026): "Fotos de intrusos" y "Evidencia" tienen los mismos datos (foto frontal/trasera, audio, ubicacion): el grupo pasa a llamarse "Evidencias" y la seccion
# "Evidencia y ubicacion" de Claves y seguridad pasa a "Que se guarda como evidencia". Solo nombres: no mueve nada (la galeria se queda en la app). Reemplaza src\\GrillaAjustes.tsx (cuadradito "Evidencias") y toca App.tsx, src\\GruposConfiguracion.tsx y src\\indiceBusqueda.ts.
# Requiere aplicar-ajustes-grilla-app.ps1. Respaldo .bak-evidencias. Va en la carpeta de la APP (la que tiene app.json). Si la revision de tipos falla, deja todo como estaba.
'''
i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
cola = base[base.index('$descargas = @()'):].replace('$descargas = @()\n', descargas, 1).replace('.bak-version', '.bak-evidencias')
guardas = '''Ok "Carpeta correcta"
foreach ($f in @("App.tsx", "src\\GruposConfiguracion.tsx", "src\\indiceBusqueda.ts", "src\\GrillaAjustes.tsx")) { if (-not (Test-Path (Join-Path $raiz $f))) { Mal ("No encuentro " + $f + " en esta carpeta. Falta aplicar primero aplicar-ajustes-grilla-app.ps1."); return } }
if ((Contar (Leer (Join-Path $raiz "src\\GruposConfiguracion.tsx")).texto 'fotos: { titulo: "Evidencias"') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
'''
MENSAJE = 'LISTO: la app compila bien. Fotos de intrusos ahora se llama Evidencias y la seccion de Claves y seguridad Que se guarda como evidencia (sale en la PROXIMA build, Android e iPhone).'
cola = re.sub(r'Ok "LISTO: la app compila bien\. Sale en la PROXIMA build[^"]*"', 'Ok "%s"' % MENSAJE, cola)
assert MENSAJE in cola and 'bak-version' not in cola
total = cabeza + base[i0:j0] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›→']
assert not bad, set(bad)
open(R + 'aplicar-evidencias-nombres-app.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total))
