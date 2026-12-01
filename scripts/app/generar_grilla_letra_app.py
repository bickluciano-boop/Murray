# Genera scripts/aplicar-grilla-letra-app.ps1 (app, PROXIMA build, Android e iPhone): nombres de la grilla de Ajustes en renglones enteros y letra mas chica.
# Solo reemplaza src\GrillaAjustes.tsx (descarga con huella verificada). No toca App.tsx ni nada mas.
#
import re, hashlib, subprocess
R = '/home/user/Murray/scripts/'
COMMIT_ARCHIVOS = 'f666241f909420062ec6d760d5d2f190af0cd86f'
import sys
sys.path.insert(0, R + 'app')
filas = []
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
cambios = "$cambios = @()\n"
cabeza = '''# aplicar-grilla-letra-app.ps1 - App (PROXIMA build, Android e iPhone). Luciano (30/11/2026, viendo la 219): en los cuadraditos de Ajustes las palabras largas se partian (Evidencia/s, Preferenc/ias, Diagnosti/co). Ahora una palabra sola va entera en un renglon,
# las de dos van una arriba y otra abajo (Claves y / seguridad, Modo / perdido), todo con letra un poco mas chica (11,5). Solo reemplaza src\GrillaAjustes.tsx. Requiere aplicar-evidencias-nombres-app.ps1. Respaldo .bak-letra. Va en la carpeta de la APP (la que tiene app.json). Si la revision de tipos falla, deja todo como estaba.
'''
i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
cola = base[base.index('$descargas = @()'):].replace('$descargas = @()\n', descargas, 1).replace('.bak-version', '.bak-letra')
guardas = '''Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "src\GrillaAjustes.tsx"))) { Mal "No encuentro src\GrillaAjustes.tsx: falta aplicar primero aplicar-ajustes-grilla-app.ps1."; return }
if ((Contar (Leer (Join-Path $raiz "src\GrillaAjustes.tsx")).texto 'Un renglón por línea del nombre') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
'''
MENSAJE = 'LISTO: la app compila bien. Los nombres de los cuadraditos de Ajustes ya no se parten (sale en la PROXIMA build, Android e iPhone).'
cola = re.sub(r'Ok "LISTO: la app compila bien\. Sale en la PROXIMA build[^"]*"', 'Ok "%s"' % MENSAJE, cola)
assert MENSAJE in cola and 'bak-version' not in cola
total = cabeza + base[i0:j0] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›→']
assert not bad, set(bad)
open(R + 'aplicar-grilla-letra-app.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total))
