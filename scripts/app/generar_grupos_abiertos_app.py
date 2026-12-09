# Genera scripts/aplicar-grupos-abiertos-app.ps1 (app, PROXIMA build): la pantalla de cuadraditos de Ajustes ya no muestra "Guardar cambios" ni "Volver sin guardar" (ahi no hay nada para guardar).
# Un solo cambio de texto en App.tsx. Los grupos (Claves, Preferencias, etc.) siguen con sus botones de guardar.
import re
R = '/home/user/Murray/scripts/'
base = open(R + 'aplicar-version-captura-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
def psq(s):
    return "'" + s.replace("'", "''") + "'"
A = 'App.tsx'
G = 'src\\GruposConfiguracion.tsx'
filas = [
    (G, 'preferencias: titulo corto (entra en un renglon) y descripcion corta', 'preferencias: { titulo: "Preferencias y apariencia", resumen: "Modo noche, fondo de pantalla, teclado, modo preventivo, pantalla OLED y lo que falta enviar." },', 'preferencias: { titulo: "Preferencias", resumen: "Modo noche, fondo, teclado y modo preventivo." },'),
    (G, 'perdido: titulo corto (entra en un renglon)', 'perdido: { titulo: "Modo Perdido y Cercanía",', 'perdido: { titulo: "Modo perdido",'),
    (A, 'preferencias: "Apariencia" viene abierta al entrar al grupo', '<CollapsibleSection grupo="preferencias" title="Apariencia" subtitle="Modo noche, fondo de pantalla y teclado">', '<CollapsibleSection grupo="preferencias" title="Apariencia" subtitle="Modo noche, fondo de pantalla y teclado" defaultOpen={grupoActual === "preferencias"}>'),
    (A, 'perdido: el mensaje de recuperacion viene abierto al entrar al grupo', '<CollapsibleSection grupo="perdido" title="Modo perdido — mensaje de recuperación">', '<CollapsibleSection grupo="perdido" title="Modo perdido — mensaje de recuperación" defaultOpen={grupoActual === "perdido"}>'),
    (A, 'dispositivo: "Datos del telefono" viene abierto al entrar al grupo', '<CollapsibleSection grupo="permisos" title="Datos del teléfono">', '<CollapsibleSection grupo="permisos" title="Datos del teléfono" defaultOpen={grupoActual === "permisos"}>'),
    (A, 'todas las pantallas de Ajustes: se oculta el texto de camara y ubicacion (queda solo en el primer arranque)', '{["configuracion", "perfil", "fotos", "claves"].includes(grupoActual ?? "") ? null : (', '{grupoActual !== "todo" ? null : ('),
    (A, 'todas las pantallas de Ajustes: se oculta el texto de la clave de administrador (queda solo en el primer arranque)', '{!firstRun && !["configuracion", "perfil", "fotos", "claves"].includes(grupoActual ?? "") ? (', '{!firstRun && grupoActual === "todo" ? ('),
]
# Con UNA sola fila, PowerShell aplana @(@(...)) y $c[0] pasa a ser la primera letra: hay que anteponer una coma (,@(...)).
cambios = "$cambios = @(\n" + ',\n'.join(("    ," if len(filas) == 1 else "    ") + "@(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
cola = base[base.index('$descargas = @()'):].replace('.bak-version', '.bak-09dic2026-grupos')
MENSAJE = 'LISTO: la app compila bien. Cada pantalla de Ajustes abre con lo principal a la vista y sin los textos largos (sale en la PROXIMA build, Android e iPhone).'
cola = re.sub(r'Ok "LISTO: la app compila bien\. Sale en la PROXIMA build[^"]*"', 'Ok "%s"' % MENSAJE, cola)
assert MENSAJE in cola
cabeza = '''# aplicar-grupos-abiertos-app.ps1 - App (PROXIMA build, Android e iPhone). Luciano (09/12/2026): "pasa en todas: primero se ve muerta (todo cerrado) y lo importante queda abajo".
# Siete cambios de texto (respaldo .bak-09dic2026-grupos): Preferencias y Modo perdido con titulo corto; "Apariencia", "Modo perdido - mensaje de recuperacion" y "Datos del telefono" abiertos al entrar a su pantalla; y los dos textos largos de privacidad solo en el primer arranque. Requiere aplicar-claves-limpio-app.ps1. Va en la carpeta de la APP (la que tiene app.json). Si la revision de tipos falla, deja todo como estaba.
'''
guardas = '''Ok "Carpeta correcta"
foreach ($f in @("App.tsx", "src\\GruposConfiguracion.tsx")) { if (-not (Test-Path (Join-Path $raiz $f))) { Mal ("No encuentro " + $f + " en esta carpeta."); return } }
if ((Contar (Leer (Join-Path $raiz "App.tsx")).texto 'defaultOpen={grupoActual === "preferencias"}') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
if ((Contar (Leer (Join-Path $raiz "App.tsx")).texto '"fotos", "claves"].includes') -eq 0) { Mal "Falta aplicar primero aplicar-claves-limpio-app.ps1. No toco nada."; return }
'''
total = cabeza + base[i0:j0] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›']
assert not bad, set(bad)
open(R + 'aplicar-grupos-abiertos-app.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total))
