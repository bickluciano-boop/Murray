# Genera scripts/aplicar-evidencias-orden-app.ps1 (app, PROXIMA build, Android e iPhone): Evidencias mas ordenada y amable, y limite de 60 intentos.
# Reemplaza src\EvidenciasLista.tsx (textos cortos, fecha clara, semanas legibles) y sube MAX_ATTEMPTS de 20 a 60 en src\evidenceHistory.ts.
#
import re, hashlib, subprocess
R = '/home/user/Murray/scripts/'
COMMIT_ARCHIVOS = 'd1b6f22c686c26bdfe1907def738935c5a4dbb51'
import sys
sys.path.insert(0, R + 'app')
from filas_evidencias_limite import filas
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
cabeza = '''# aplicar-evidencias-orden-app.ps1 - App (PROXIMA build, Android e iPhone). Luciano (01/12/2026, viendo la 219): "cuanto mas friendly y ordenado ayuda a entender" y "solamente te deja ver 2 semanas?" (la app guardaba solo 20 intentos).
# Reemplaza src\EvidenciasLista.tsx (texto de arriba corto, "INTENTO", fecha "21 nov 2026 · 10:12 p. m.", semanas "Semana del 16 al 22 nov", letra con tope para que no se parta cuando el telefono tiene la fuente aumentada) y cambia UNA linea de src\evidenceHistory.ts: se guardan hasta 60 intentos en el telefono.
# Los que ya se borraron no vuelven (siguen en el panel). Requiere aplicar-evidencias-lista-app.ps1. Respaldo .bak-orden. Va en la carpeta de la APP (la que tiene app.json). Si la revision de tipos falla, deja todo como estaba.
'''
i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
cola = base[base.index('$descargas = @()'):].replace('$descargas = @()\n', descargas, 1).replace('.bak-version', '.bak-orden')
guardas = '''Ok "Carpeta correcta"
foreach ($f in @("src\EvidenciasLista.tsx", "src\evidenceHistory.ts")) { if (-not (Test-Path (Join-Path $raiz $f))) { Mal ("No encuentro " + $f + " en esta carpeta."); return } }
if ((Contar (Leer (Join-Path $raiz "src\evidenceHistory.ts")).texto 'const MAX_ATTEMPTS = 60;') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
'''
total = cabeza + base[i0:j0] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›→']
assert not bad, set(bad)
MENSAJE = 'LISTO: la app compila bien. Evidencias con textos mas claros y hasta 60 intentos guardados (sale en la PROXIMA build, Android e iPhone).'
total = total.replace('Ok "LISTO: la app compila bien. Sale en la PROXIMA build (Android e iPhone)."', 'Ok "%s"' % MENSAJE)
assert MENSAJE in total
open(R + 'aplicar-evidencias-orden-app.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total))
