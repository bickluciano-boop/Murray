# Genera scripts/aplicar-nombre-limpio-app.ps1 (app, PROXIMA build): la tarjeta Mi nombre de Perfil sin texto cortado.
# Reemplaza src\FotoPerfil.tsx, src\MiNombre.tsx y src\BorrarCuenta.tsx (descarga con huella) y cambia unas lineas de App.tsx, src\GruposConfiguracion.tsx y src\SosBlock.tsx.
import re, hashlib, subprocess, sys
R = '/home/user/Murray/scripts/'
COMMIT_ARCHIVOS = subprocess.check_output(['git', '-C', R, 'log', '-1', '--format=%H', '--', 'app/src/MiNombre.tsx']).decode().strip()
sys.path.insert(0, R + 'app')
filas = []
base = open(R + 'aplicar-version-captura-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
def psq(s):
    return "'" + s.replace("'", "''") + "'"
def sha(ruta):
    return hashlib.sha256(open(ruta, 'rb').read()).hexdigest()
nuevos = [('MiNombre.tsx', 'src\\MiNombre.tsx')]
for a_, _ in nuevos:
    en_commit = subprocess.run(['git', '-C', R, 'show', COMMIT_ARCHIVOS + ':scripts/app/src/' + a_], capture_output=True).stdout
    assert hashlib.sha256(en_commit).hexdigest() == sha(R + 'app/src/' + a_), a_
descargas = "$descargas = @(\n" + ',\n'.join(("    ," if len(nuevos) == 1 else "    ") + "@(%s, %s, %s)" % (psq('https://raw.githubusercontent.com/bickluciano-boop/Murray/%s/scripts/app/src/%s' % (COMMIT_ARCHIVOS, a_)), psq(b_), psq(sha(R + 'app/src/' + a_))) for a_, b_ in nuevos) + "\n)\n"
cambios = "$cambios = @(\n)\n"
cabeza = '''# aplicar-nombre-limpio-app.ps1 - App (PROXIMA build, Android e iPhone). Luciano (03/12/2026, viendo la 221): en la tarjeta "Mi nombre" el nombre sale cortado y el texto "Asi te ven" tambien.
# Reemplaza src\\MiNombre.tsx: sin el texto "Asi te ven", el campo ocupa todo el ancho (letra 14 que no crece con la fuente aumentada) y "Guardar" aparece solo cuando se cambia el nombre. Respaldo .bak-03dic2026-nombre. Va en la carpeta de la APP (la que tiene app.json). Si la revision de tipos falla, deja todo como estaba.
'''
i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
cola = base[base.index('$descargas = @()'):].replace('$descargas = @()\n', descargas, 1).replace('.bak-version', '.bak-03dic2026-nombre')
guardas = '''Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "src\\MiNombre.tsx"))) { Mal "No encuentro src\\MiNombre.tsx en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "src\\MiNombre.tsx")).texto 'ocupado || (!sinCambios && limpio)') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
'''
total = cabeza + base[i0:j0] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›→']
assert not bad, set(bad)
MENSAJE = 'LISTO: la app compila bien. Mi nombre en Perfil sin texto cortado (sale en la PROXIMA build, Android e iPhone).'
assert 'Ok "LISTO: la app compila bien. Sale en la PROXIMA build (Android e iPhone)."' in total
total = total.replace('Ok "LISTO: la app compila bien. Sale en la PROXIMA build (Android e iPhone)."', 'Ok "%s"' % MENSAJE)
open(R + 'aplicar-nombre-limpio-app.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total), COMMIT_ARCHIVOS)
