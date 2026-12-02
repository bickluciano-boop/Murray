# Genera scripts/aplicar-barra-chica-app.ps1 (app, PROXIMA build): barra de abajo mas chica con el SOS suave, y botones de Perfil mas chicos.
# Reemplaza src\FotoPerfil.tsx, src\MiNombre.tsx y src\BorrarCuenta.tsx (descarga con huella) y cambia unas lineas de App.tsx, src\GruposConfiguracion.tsx y src\SosBlock.tsx.
import re, hashlib, subprocess, sys
R = '/home/user/Murray/scripts/'
COMMIT_ARCHIVOS = subprocess.check_output(['git', '-C', R, 'log', '-1', '--format=%H', '--', 'app/src/FotoPerfil.tsx', 'app/src/MiNombre.tsx']).decode().strip()
sys.path.insert(0, R + 'app')
from filas_barra_chica import filas
base = open(R + 'aplicar-version-captura-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
def psq(s):
    return "'" + s.replace("'", "''") + "'"
def sha(ruta):
    return hashlib.sha256(open(ruta, 'rb').read()).hexdigest()
nuevos = [('FotoPerfil.tsx', 'src\\FotoPerfil.tsx'), ('MiNombre.tsx', 'src\\MiNombre.tsx')]
for a_, _ in nuevos:
    en_commit = subprocess.run(['git', '-C', R, 'show', COMMIT_ARCHIVOS + ':scripts/app/src/' + a_], capture_output=True).stdout
    assert hashlib.sha256(en_commit).hexdigest() == sha(R + 'app/src/' + a_), a_
descargas = "$descargas = @(\n" + ',\n'.join(("    ," if len(nuevos) == 1 else "    ") + "@(%s, %s, %s)" % (psq('https://raw.githubusercontent.com/bickluciano-boop/Murray/%s/scripts/app/src/%s' % (COMMIT_ARCHIVOS, a_)), psq(b_), psq(sha(R + 'app/src/' + a_))) for a_, b_ in nuevos) + "\n)\n"
cambios = "$cambios = @(\n" + ',\n'.join(("    ," if len(filas) == 1 else "    ") + "@(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
cabeza = '''# aplicar-barra-chica-app.ps1 - App (PROXIMA build, Android e iPhone). Luciano (02/12/2026, viendo la 220): "el SOS es mas grande y mas grotesco; unificar para que todas se vean iguales; cuanto mas chico y menos cargado, mejor".
# Barra de abajo: botones un poco mas bajos y con letra que no crece con la fuente aumentada; el SOS pasa de rojo macizo a un boton suave (fondo claro, borde y letra rojos) del mismo tamano que los otros. Perfil: "Camara" y "Galeria" mas chicos y en la misma fila, y "Asi te ven" mas corto.
# Reemplaza src\\FotoPerfil.tsx y src\\MiNombre.tsx y cambia unas lineas de src\\SosBlock.tsx y src\\GruposConfiguracion.tsx. Requiere aplicar-perfil-limpio-app.ps1. Respaldo .bak-barrachica. Va en la carpeta de la APP (la que tiene app.json). Si la revision de tipos falla, deja todo como estaba.
'''
i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
cola = base[base.index('$descargas = @()'):].replace('$descargas = @()\n', descargas, 1).replace('.bak-version', '.bak-barrachica')
guardas = '''Ok "Carpeta correcta"
foreach ($f in @("src\\FotoPerfil.tsx", "src\\MiNombre.tsx", "src\\SosBlock.tsx", "src\\GruposConfiguracion.tsx")) { if (-not (Test-Path (Join-Path $raiz $f))) { Mal ("No encuentro " + $f + " en esta carpeta."); return } }
if ((Contar (Leer (Join-Path $raiz "src\\SosBlock.tsx")).texto 'cuadradoRelleno') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
if ((Contar (Leer (Join-Path $raiz "src\\SosBlock.tsx")).texto 'cuadradoCaja: { flex: 0.8 },') -eq 0) { Mal "Falta aplicar primero aplicar-perfil-limpio-app.ps1. No toco nada."; return }
'''
total = cabeza + base[i0:j0] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›→']
assert not bad, set(bad)
MENSAJE = 'LISTO: la app compila bien. Barra de abajo mas chica con el SOS suave y botones de Perfil mas chicos (sale en la PROXIMA build, Android e iPhone).'
assert 'Ok "LISTO: la app compila bien. Sale en la PROXIMA build (Android e iPhone)."' in total
total = total.replace('Ok "LISTO: la app compila bien. Sale en la PROXIMA build (Android e iPhone)."', 'Ok "%s"' % MENSAJE)
open(R + 'aplicar-barra-chica-app.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total), COMMIT_ARCHIVOS)
