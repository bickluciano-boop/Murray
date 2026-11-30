# Genera scripts/aplicar-ajustes-grilla-app.ps1 (app, PROXIMA build, Android e iPhone).
# Luciano (30/11/2026): Ajustes > Configuracion pasa a una grilla de cuadraditos de a tres (Salud, Reloj, Familia / Claves y seguridad, Fotos de intrusos, Modo perdido / Preferencias y apariencia, Diagnostico, Actualizar),
# con "Permisos de Android" en una franja angosta arriba, y la tarjeta "Verificar mi identidad" pasa a Perfil. No cambia funciones ni toca el mapa ni el Inicio.
import re, hashlib, subprocess
R = '/home/user/Murray/scripts/'
COMMIT_ARCHIVOS = 'e61e416d301199f5c0e53d0906c4d000e964b6eb'
import sys
sys.path.insert(0, R + 'app')
from filas_ajustes_grilla import filas
base = open(R + 'aplicar-version-captura-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
def psq(s):
    return "'" + s.replace("'", "''") + "'"
def sha(ruta):
    return hashlib.sha256(open(ruta, 'rb').read()).hexdigest()
nuevos = [('GrillaAjustes.tsx', 'src\\GrillaAjustes.tsx'), ('RelojCaidasAviso.tsx', 'src\\RelojCaidasAviso.tsx')]
for a_, _ in nuevos:
    # el archivo del commit fijado tiene que ser IGUAL al archivo local (si no, la huella del instalador no coincidiria)
    en_commit = subprocess.run(['git', '-C', R, 'show', COMMIT_ARCHIVOS + ':scripts/app/src/' + a_], capture_output=True).stdout
    assert hashlib.sha256(en_commit).hexdigest() == sha(R + 'app/src/' + a_), a_
descargas = "$descargas = @(\n" + ',\n'.join("    @(%s, %s, %s)" % (psq('https://raw.githubusercontent.com/bickluciano-boop/Murray/%s/scripts/app/src/%s' % (COMMIT_ARCHIVOS, a_)), psq(b_), psq(sha(R + 'app/src/' + a_))) for a_, b_ in nuevos) + "\n)\n"
cambios = "$cambios = @(\n" + ',\n'.join(("    ," if len(filas) == 1 else "    ") + "@(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
cabeza = '''# aplicar-ajustes-grilla-app.ps1 - App (PROXIMA build, Android e iPhone). Luciano (30/11/2026): Ajustes > Configuracion como GRILLA de cuadraditos de a tres con su icono (Salud, Reloj, Familia / Claves y seguridad, Fotos de intrusos, Modo perdido / Preferencias y apariencia, Diagnostico, Actualizar).
# "Permisos de Android" queda en una franja angosta arriba; "Verificar mi identidad" pasa a Perfil. Agrega src\\GrillaAjustes.tsx, reemplaza src\\RelojCaidasAviso.tsx (el contenido del reloj se puede mostrar debajo del cuadradito) y toca App.tsx, src\\GruposConfiguracion.tsx y src\\indiceBusqueda.ts.
# NO cambia ninguna funcion ni el mapa ni el Inicio. Requiere los cambios de pantallas anteriores (Diagnostico) y el video del reloj. Respaldo .bak-ajustes. Va en la carpeta de la APP (la que tiene app.json). Si la revision de tipos falla, deja todo como estaba.
'''
i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
cola = base[base.index('$descargas = @()'):].replace('$descargas = @()\n', descargas, 1).replace('.bak-version', '.bak-ajustes')
guardas = '''Ok "Carpeta correcta"
foreach ($f in @("App.tsx", "src\\GruposConfiguracion.tsx", "src\\indiceBusqueda.ts", "src\\RelojCaidasAviso.tsx", "src\\TarjetaSaludPantalla.tsx", "src\\aperturasAjustes.ts")) { if (-not (Test-Path (Join-Path $raiz $f))) { Mal ("No encuentro " + $f + " en esta carpeta."); return } }
if ((Contar (Leer (Join-Path $raiz "src\\GruposConfiguracion.tsx")).texto 'export function TarjetaIdentidadPerfil') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
if ((Contar (Leer (Join-Path $raiz "src\\GruposConfiguracion.tsx")).texto 'diagnostico: { titulo:') -eq 0) { Mal "Falta aplicar primero aplicar-pantallas-diagnostico-app.ps1."; return }
'''
MENSAJE = 'LISTO: la app compila bien. Ajustes ahora es una grilla de cuadraditos y Verificar mi identidad esta en Perfil (sale en la PROXIMA build, Android e iPhone).'
cola = re.sub(r'Ok "LISTO: la app compila bien\. Sale en la PROXIMA build[^"]*"', 'Ok "%s"' % MENSAJE, cola)
assert MENSAJE in cola and 'bak-version' not in cola
total = cabeza + base[i0:j0] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›→']
assert not bad, set(bad)
open(R + 'aplicar-ajustes-grilla-app.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total))
