# Genera scripts/aplicar-pantallas-datos-app.ps1 (app, PROXIMA build): reorganizacion de pantallas, una pieza.
# "Datos del telefono" pasa de "Mi perfil" a "Configuracion del dispositivo". No cambia funciones.
import re
R = '/home/user/Murray/scripts/'
base = open(R + 'aplicar-version-captura-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
def psq(s):
    return "'" + s.replace("'", "''") + "'"
G = 'src\\GruposConfiguracion.tsx'
I = 'src\\indiceBusqueda.ts'
A = 'App.tsx'
# Lineas reales de la app de Luciano (pegadas el 30/11/2026): App.tsx 4131, indiceBusqueda.ts 48, GruposConfiguracion.tsx 53 y el resumen de "permisos" (Android 59 / iPhone 65).
filas = [(A, 'pantallas etapa 3: la seccion Datos del telefono pasa de "Mi perfil" a "Configuracion del dispositivo"', '<CollapsibleSection grupo="perfil" title="Datos del teléfono">', '<CollapsibleSection grupo="permisos" title="Datos del teléfono">'),
         (I, 'pantallas etapa 3: el buscador encuentra Datos del telefono en Configuracion del dispositivo', 'titulo: "Datos del teléfono", ayuda: "El nombre de este teléfono", grupo: "perfil",', 'titulo: "Datos del teléfono", ayuda: "El nombre de este teléfono", grupo: "permisos",'),
         (G, 'pantallas etapa 3: "Mi perfil" ya no dice datos del telefono', 'perfil: { titulo: "Mi perfil", resumen: "Los datos de este teléfono." }', 'perfil: { titulo: "Mi perfil", resumen: "Tu nombre, tu foto y tu cuenta." }'),
         (G, 'pantallas etapa 3: resumen de Configuracion del dispositivo (Android)', 'resumen: "Los ajustes de Android que, si no se tocan, frenan Ojo Guard en silencio."', 'resumen: "El nombre de este teléfono y los ajustes de Android que, si no se tocan, frenan Ojo Guard en silencio."'),
         (G, 'pantallas etapa 3: resumen de Configuracion del dispositivo (iPhone)', 'resumen: "Los ajustes del iPhone que ayudan a que Ojo Guard avise a tiempo."', 'resumen: "El nombre de este teléfono y los ajustes del iPhone que ayudan a que Ojo Guard avise a tiempo."')]
# Con UNA sola fila, PowerShell aplana @(@(...)) y $c[0] pasa a ser la primera letra: hay que anteponer una coma (,@(...)).
cambios = "$cambios = @(\n" + ',\n'.join(("    ," if len(filas) == 1 else "    ") + "@(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
cola = base[base.index('$descargas = @()'):].replace('.bak-version', '.bak-pantallas3')
MENSAJE = 'LISTO: la app compila bien. Datos del telefono ahora esta en Configuracion del dispositivo (sale en la PROXIMA build, Android e iPhone).'
cola = re.sub(r'Ok "LISTO: la app compila bien\. Sale en la PROXIMA build[^"]*"', 'Ok "%s"' % MENSAJE, cola)
assert MENSAJE in cola
cabeza = '''# aplicar-pantallas-datos-app.ps1 - App (PROXIMA build): reorganizacion de pantallas, una pieza. La seccion "Datos del telefono" (el nombre de este telefono) pasa de "Mi perfil" a "Configuracion del dispositivo" (tambien en el buscador).
# Luciano (30/11/2026). NO cambia ninguna funcion ni toca el mapa ni el Inicio. Toca App.tsx (una palabra: grupo="perfil" -> grupo="permisos"), src\\GruposConfiguracion.tsx y src\\indiceBusqueda.ts (respaldo .bak-pantallas3). Va en la carpeta de la APP (la que tiene app.json). Si la revision de tipos falla, deja todo como estaba.
'''
guardas = '''Ok "Carpeta correcta"
foreach ($f in @("App.tsx", "src\\GruposConfiguracion.tsx", "src\\indiceBusqueda.ts")) { if (-not (Test-Path (Join-Path $raiz $f))) { Mal ("No encuentro " + $f + " en esta carpeta."); return } }
if ((Contar (Leer (Join-Path $raiz "src\\GruposConfiguracion.tsx")).texto 'El nombre de este teléfono y los ajustes de Android') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
'''
total = cabeza + base[i0:j0] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›']
assert not bad, set(bad)
open(R + 'aplicar-pantallas-datos-app.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total))
