# Genera scripts/aplicar-familia-corta-app.ps1 (app, PROXIMA build): la pantalla de cuadraditos de Ajustes ya no muestra "Guardar cambios" ni "Volver sin guardar" (ahi no hay nada para guardar).
# Un solo cambio de texto en App.tsx. Los grupos (Claves, Preferencias, etc.) siguen con sus botones de guardar.
import re
R = '/home/user/Murray/scripts/'
base = open(R + 'aplicar-version-captura-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
def psq(s):
    return "'" + s.replace("'", "''") + "'"
import sys, os
sys.path.insert(0, os.path.join(R, 'app'))
from filas_familia_plegada import filas
# Con UNA sola fila, PowerShell aplana @(@(...)) y $c[0] pasa a ser la primera letra: hay que anteponer una coma (,@(...)).
cambios = "$cambios = @(\n" + ',\n'.join(("    ," if len(filas) == 1 else "    ") + "@(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
cola = base[base.index('$descargas = @()'):].replace('.bak-version', '.bak-10dic2026-familia')
MENSAJE = 'LISTO: la app compila bien. Familia y amigos mas corta (sale en la PROXIMA build, Android e iPhone).'
cola = re.sub(r'Ok "LISTO: la app compila bien\. Sale en la PROXIMA build[^"]*"', 'Ok "%s"' % MENSAJE, cola)
assert MENSAJE in cola
cabeza = '''# aplicar-familia-corta-app.ps1 - App (PROXIMA build, Android e iPhone). Luciano (10/12/2026, viendo Familia y amigos): "esta es muy larga".
# Cambios de texto y de orden en src\\FamiliaPantalla.tsx y src\\GruposConfiguracion.tsx (respaldo .bak-10dic2026-familia): Mi ubicacion, Permisos, Cuidado, Medicamentos y Unirme a una familia pasan a renglones plegados (cerrados) con un resumen al lado; adentro queda todo igual; Mi familia con un texto mas corto y la descripcion de arriba de un renglon. Tu, Mi familia y SOS y ayuda siguen a la vista. Va en la carpeta de la APP (la que tiene app.json). Si la revision de tipos falla, deja todo como estaba.
'''
guardas = '''Ok "Carpeta correcta"
foreach ($f in @("src\\FamiliaPantalla.tsx", "src\\GruposConfiguracion.tsx")) { if (-not (Test-Path (Join-Path $raiz $f))) { Mal ("No encuentro " + $f + " en esta carpeta."); return } }
if ((Contar (Leer (Join-Path $raiz "src\\FamiliaPantalla.tsx")).texto 'function Plegador') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
'''
total = cabeza + base[i0:j0] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›']
assert not bad, set(bad)
open(R + 'aplicar-familia-corta-app.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total))
