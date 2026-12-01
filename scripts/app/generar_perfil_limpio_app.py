# Genera scripts/aplicar-perfil-limpio-app.ps1 (app, PROXIMA build, Android e iPhone): Perfil mas limpio y SOS mas chico.
# Reemplaza src\FotoPerfil.tsx, src\MiNombre.tsx y src\BorrarCuenta.tsx (descarga con huella) y cambia unas lineas de App.tsx, src\GruposConfiguracion.tsx y src\SosBlock.tsx.
import re, hashlib, subprocess, sys
R = '/home/user/Murray/scripts/'
COMMIT_ARCHIVOS = subprocess.check_output(['git', '-C', R, 'log', '-1', '--format=%H', '--', 'app/src/FotoPerfil.tsx', 'app/src/MiNombre.tsx', 'app/src/BorrarCuenta.tsx']).decode().strip()
sys.path.insert(0, R + 'app')
from filas_perfil_limpio import filas
base = open(R + 'aplicar-version-captura-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
def psq(s):
    return "'" + s.replace("'", "''") + "'"
def sha(ruta):
    return hashlib.sha256(open(ruta, 'rb').read()).hexdigest()
nuevos = [('FotoPerfil.tsx', 'src\\FotoPerfil.tsx'), ('MiNombre.tsx', 'src\\MiNombre.tsx'), ('BorrarCuenta.tsx', 'src\\BorrarCuenta.tsx')]
for a_, _ in nuevos:
    en_commit = subprocess.run(['git', '-C', R, 'show', COMMIT_ARCHIVOS + ':scripts/app/src/' + a_], capture_output=True).stdout
    assert hashlib.sha256(en_commit).hexdigest() == sha(R + 'app/src/' + a_), a_
descargas = "$descargas = @(\n" + ',\n'.join(("    ," if len(nuevos) == 1 else "    ") + "@(%s, %s, %s)" % (psq('https://raw.githubusercontent.com/bickluciano-boop/Murray/%s/scripts/app/src/%s' % (COMMIT_ARCHIVOS, a_)), psq(b_), psq(sha(R + 'app/src/' + a_))) for a_, b_ in nuevos) + "\n)\n"
cambios = "$cambios = @(\n" + ',\n'.join(("    ," if len(filas) == 1 else "    ") + "@(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
cabeza = '''# aplicar-perfil-limpio-app.ps1 - App (PROXIMA build, Android e iPhone). Luciano (01/12/2026): "un poco mas clean, no tan tosco, que uno no tenga que bajar tanto" y "el SOS un poquito mas chiquito, no tan grotesco".
# Perfil: foto y nombre en tarjetas compactas, "Verificar mi identidad" y "Estado del dispositivo" en un renglon, "Borrar mi cuenta" como enlace chico en rojo (sigue pidiendo escribir BORRAR) y sin los botones Guardar cambios / Volver sin guardar.
# SOS: un poco mas angosto y bajo, letra mas chica y que no crece con la fuente aumentada del telefono. Reemplaza src\\FotoPerfil.tsx, src\\MiNombre.tsx y src\\BorrarCuenta.tsx y cambia unas lineas de App.tsx, src\\GruposConfiguracion.tsx y src\\SosBlock.tsx.
# Requiere aplicar-ajustes-grilla-app.ps1 y aplicar-hub-sin-guardar-app.ps1. Respaldo .bak-perfil. Va en la carpeta de la APP (la que tiene app.json). Si la revision de tipos falla, deja todo como estaba.
'''
i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
cola = base[base.index('$descargas = @()'):].replace('$descargas = @()\n', descargas, 1).replace('.bak-version', '.bak-perfil')
guardas = '''Ok "Carpeta correcta"
foreach ($f in @("App.tsx", "src\\FotoPerfil.tsx", "src\\MiNombre.tsx", "src\\BorrarCuenta.tsx", "src\\SosBlock.tsx", "src\\GruposConfiguracion.tsx")) { if (-not (Test-Path (Join-Path $raiz $f))) { Mal ("No encuentro " + $f + " en esta carpeta."); return } }
if ((Contar (Leer (Join-Path $raiz "App.tsx")).texto 'titulo="Estado del dispositivo"') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
if ((Contar (Leer (Join-Path $raiz "src\\GruposConfiguracion.tsx")).texto 'TarjetaIdentidadPerfil') -eq 0) { Mal "Falta aplicar primero aplicar-ajustes-grilla-app.ps1. No toco nada."; return }
'''
total = cabeza + base[i0:j0] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›→']
assert not bad, set(bad)
MENSAJE = 'LISTO: la app compila bien. Perfil mas limpio y SOS mas chico (sale en la PROXIMA build, Android e iPhone).'
assert 'Ok "LISTO: la app compila bien. Sale en la PROXIMA build (Android e iPhone)."' in total
total = total.replace('Ok "LISTO: la app compila bien. Sale en la PROXIMA build (Android e iPhone)."', 'Ok "%s"' % MENSAJE)
open(R + 'aplicar-perfil-limpio-app.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total), COMMIT_ARCHIVOS)
