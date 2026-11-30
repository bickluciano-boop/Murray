# Genera scripts/aplicar-pantallas-etapa1-app.ps1 (app, PROXIMA build): reorganizacion de pantallas, etapa 1 (solo nombres).
# El grupo "Permisos de Android" / "Permisos del iPhone" pasa a llamarse "Configuracion del dispositivo" (y el buscador lo dice igual). No mueve piezas ni cambia funciones.
import re
R = '/home/user/Murray/scripts/'
base = open(R + 'aplicar-version-captura-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
def psq(s):
    return "'" + s.replace("'", "''") + "'"
G = 'src\\GruposConfiguracion.tsx'
I = 'src\\indiceBusqueda.ts'
# Lineas reales de la app de Luciano (pegadas el 30/11/2026): GruposConfiguracion.tsx 59 y 65, indiceBusqueda.ts 28.
filas = [(G, 'pantallas etapa 1: el grupo de permisos pasa a llamarse "Configuracion del dispositivo" (Android)', 'permisos: { titulo: "Permisos de Android", resumen:', 'permisos: { titulo: "Configuración del dispositivo", resumen:'),
         (G, 'pantallas etapa 1: lo mismo en iPhone', 'return { titulo: "Permisos del iPhone", resumen:', 'return { titulo: "Configuración del dispositivo", resumen:'),
         (I, 'pantallas etapa 1: el buscador dice "Esta en: Configuracion del dispositivo"', 'permisos: "Permisos",', 'permisos: "Configuración del dispositivo",')]
# Con UNA sola fila, PowerShell aplana @(@(...)) y $c[0] pasa a ser la primera letra: hay que anteponer una coma (,@(...)).
cambios = "$cambios = @(\n" + ',\n'.join(("    ," if len(filas) == 1 else "    ") + "@(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
cola = base[base.index('$descargas = @()'):].replace('.bak-version', '.bak-pantallas1')
MENSAJE = 'LISTO: la app compila bien. El grupo de permisos ahora se llama Configuracion del dispositivo (sale en la PROXIMA build, Android e iPhone).'
cola = re.sub(r'Ok "LISTO: la app compila bien\. Sale en la PROXIMA build[^"]*"', 'Ok "%s"' % MENSAJE, cola)
assert MENSAJE in cola
cabeza = '''# aplicar-pantallas-etapa1-app.ps1 - App (PROXIMA build): reorganizacion de pantallas, etapa 1 (solo nombres). El grupo "Permisos de Android" / "Permisos del iPhone" pasa a llamarse "Configuracion del dispositivo" (tambien en el buscador).
# Luciano (30/11/2026). NO mueve ninguna pieza ni cambia ninguna funcion; no toca el mapa ni el Inicio. Toca src\\GruposConfiguracion.tsx y src\\indiceBusqueda.ts (respaldo .bak-pantallas1). Va en la carpeta de la APP (la que tiene app.json). Si la revision de tipos falla, deja todo como estaba.
'''
i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
cola = base[base.index('$descargas = @()'):].replace('.bak-version', '.bak-pantallas1')
guardas = '''Ok "Carpeta correcta"
foreach ($f in @("src\\GruposConfiguracion.tsx", "src\\indiceBusqueda.ts")) { if (-not (Test-Path (Join-Path $raiz $f))) { Mal ("No encuentro " + $f + " en esta carpeta."); return } }
if ((Contar (Leer (Join-Path $raiz "src\\GruposConfiguracion.tsx")).texto 'titulo: "Configuración del dispositivo"') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
'''
total = cabeza + base[i0:j0] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›']
assert not bad, set(bad)
open(R + 'aplicar-pantallas-etapa1-app.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total))
