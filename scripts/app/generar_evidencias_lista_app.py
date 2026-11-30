# Genera scripts/aplicar-evidencias-lista-app.ps1 (app, PROXIMA build, Android e iPhone): lista vertical de Evidencias.
# Reemplaza el carrusel de costado de "Intentos de entrada" por una lista de tarjetas parecida a la del panel. Agrega src\EvidenciasLista.tsx y toca App.tsx (4 cambios).
#
import re, hashlib, subprocess
R = '/home/user/Murray/scripts/'
COMMIT_ARCHIVOS = 'eae5fc8651df035d1027a87429d36ca602e95bc2'
import sys
sys.path.insert(0, R + 'app')
from filas_evidencias_lista import filas
base = open(R + 'aplicar-version-captura-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
def psq(s):
    return "'" + s.replace("'", "''") + "'"
def sha(ruta):
    return hashlib.sha256(open(ruta, 'rb').read()).hexdigest()
nuevos = [('EvidenciasLista.tsx', 'src\\EvidenciasLista.tsx')]
for a_, _ in nuevos:
    # el archivo del commit fijado tiene que ser IGUAL al archivo local (si no, la huella del instalador no coincidiria)
    en_commit = subprocess.run(['git', '-C', R, 'show', COMMIT_ARCHIVOS + ':scripts/app/src/' + a_], capture_output=True).stdout
    assert hashlib.sha256(en_commit).hexdigest() == sha(R + 'app/src/' + a_), a_
# Con UNA sola descarga, PowerShell aplana @(@(...)): hay que anteponer una coma (,@(...)).
descargas = "$descargas = @(\n" + ',\n'.join(("    ," if len(nuevos) == 1 else "    ") + "@(%s, %s, %s)" % (psq('https://raw.githubusercontent.com/bickluciano-boop/Murray/%s/scripts/app/src/%s' % (COMMIT_ARCHIVOS, a_)), psq(b_), psq(sha(R + 'app/src/' + a_))) for a_, b_ in nuevos) + "\n)\n"
cambios = "$cambios = @(\n" + ',\n'.join(("    ," if len(filas) == 1 else "    ") + "@(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
cabeza = '''# aplicar-evidencias-lista-app.ps1 - App (PROXIMA build, Android e iPhone). Luciano (30/11/2026): "hay que mostrarlo mejor, esta medio desprolijo; no se ve como el panel". Evidencias > Intentos de entrada: lista VERTICAL de tarjetas AGRUPADAS POR SEMANA, plegables (foto delantera y trasera con etiqueta, fecha grande,
# estado "Delantera / Trasera / Audio / Ubicacion", enviado o en cola, "Ver detalle" y "Abrir ubicacion") en vez del carrusel de costado cortado; la seccion viene abierta y esta pantalla ya no muestra "Guardar cambios" ni "Volver sin guardar".
# Agrega src\\EvidenciasLista.tsx y toca App.tsx. Tocar una tarjeta abre el detalle de siempre. NO cambia datos ni funciones. Requiere src\\evidenceHistory.ts (ya esta). Respaldo .bak-lista. Va en la carpeta de la APP (la que tiene app.json). Si la revision de tipos falla, deja todo como estaba.
'''
i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
cola = base[base.index('$descargas = @()'):].replace('$descargas = @()\n', descargas, 1).replace('.bak-version', '.bak-lista')
guardas = '''Ok "Carpeta correcta"
foreach ($f in @("App.tsx", "src\\evidenceHistory.ts")) { if (-not (Test-Path (Join-Path $raiz $f))) { Mal ("No encuentro " + $f + " en esta carpeta."); return } }
if ((Contar (Leer (Join-Path $raiz "App.tsx")).texto 'EvidenciasLista') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
'''
MENSAJE = 'LISTO: la app compila bien. Evidencias ahora es una lista de tarjetas con fotos delantera y trasera, estado y Abrir ubicacion (sale en la PROXIMA build, Android e iPhone).'
cola = re.sub(r'Ok "LISTO: la app compila bien\. Sale en la PROXIMA build[^"]*"', 'Ok "%s"' % MENSAJE, cola)
assert MENSAJE in cola and 'bak-version' not in cola
total = cabeza + base[i0:j0] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›→']
assert not bad, set(bad)
open(R + 'aplicar-evidencias-lista-app.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total))
