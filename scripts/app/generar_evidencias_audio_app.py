# Genera scripts/aplicar-evidencias-audio-app.ps1 (app, PROXIMA build, Android e iPhone): reproductor de audio en la lista de Evidencias.
# Solo reemplaza src\EvidenciasLista.tsx (descarga con huella verificada). No toca App.tsx ni nada mas.
#
import re, hashlib, subprocess
R = '/home/user/Murray/scripts/'
COMMIT_ARCHIVOS = '054cd6ce321c061ce098d5aa7ca1f79bfc52bf1c'
import sys
sys.path.insert(0, R + 'app')
filas = []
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
cambios = "$cambios = @()\n"
cabeza = '''# aplicar-evidencias-audio-app.ps1 - App (PROXIMA build, Android e iPhone). Luciano (30/11/2026): poder escuchar el audio desde la lista de Evidencias sin abrir el detalle (que sigue con su reproductor de siempre).
# Solo reemplaza src\EvidenciasLista.tsx: cada tarjeta con audio trae un boton, una barra y el tiempo; suena uno solo a la vez, aunque el telefono este en silencio; al cerrar la semana o abrir el detalle se pausa. Requiere aplicar-evidencias-lista-app.ps1.
# Respaldo .bak-audio. Va en la carpeta de la APP (la que tiene app.json). Si la revision de tipos falla, deja todo como estaba.
'''
i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
cola = base[base.index('$descargas = @()'):].replace('$descargas = @()\n', descargas, 1).replace('.bak-version', '.bak-audio')
guardas = '''Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "src\EvidenciasLista.tsx"))) { Mal "No encuentro src\EvidenciasLista.tsx: falta aplicar primero aplicar-evidencias-lista-app.ps1."; return }
if ((Contar (Leer (Join-Path $raiz "src\EvidenciasLista.tsx")).texto 'useAudioPlayerStatus') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
'''
MENSAJE = 'LISTO: la app compila bien. La lista de Evidencias tiene el reproductor de audio en cada tarjeta (sale en la PROXIMA build, Android e iPhone).'
cola = re.sub(r'Ok "LISTO: la app compila bien\. Sale en la PROXIMA build[^"]*"', 'Ok "%s"' % MENSAJE, cola)
assert MENSAJE in cola and 'bak-version' not in cola
total = cabeza + base[i0:j0] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›→']
assert not bad, set(bad)
open(R + 'aplicar-evidencias-audio-app.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total))
