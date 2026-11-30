# Genera scripts/aplicar-pantallas-etapa2-app.ps1 (app, PROXIMA build): reorganizacion de pantallas, etapa 2 (una pieza).
# Apariencia pasa de "Mi perfil" a "Preferencias", que pasa a llamarse "Preferencias y apariencia". No cambia funciones.
import re
R = '/home/user/Murray/scripts/'
base = open(R + 'aplicar-version-captura-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
def psq(s):
    return "'" + s.replace("'", "''") + "'"
G = 'src\\GruposConfiguracion.tsx'
I = 'src\\indiceBusqueda.ts'
A = 'App.tsx'
# Lineas reales de la app de Luciano (pegadas el 30/11/2026): App.tsx 4176, indiceBusqueda.ts 32 y 49, GruposConfiguracion.tsx 52, 53 y 317.
filas = [(A, 'pantallas etapa 2: la seccion Apariencia pasa de "Mi perfil" a "Preferencias"', '<CollapsibleSection grupo="perfil" title="Apariencia" subtitle="Modo noche, fondo de pantalla y teclado">', '<CollapsibleSection grupo="preferencias" title="Apariencia" subtitle="Modo noche, fondo de pantalla y teclado">'),
         (I, 'pantallas etapa 2: el buscador encuentra Apariencia en Preferencias', '{ id: "apariencia", titulo: "Apariencia", ayuda: "Modo noche, fondo de pantalla y teclado", grupo: "perfil",', '{ id: "apariencia", titulo: "Apariencia", ayuda: "Modo noche, fondo de pantalla y teclado", grupo: "preferencias",'),
         (I, 'pantallas etapa 2: el buscador dice "Esta en: Preferencias y apariencia"', 'preferencias: "Preferencias",', 'preferencias: "Preferencias y apariencia",'),
         (G, 'pantallas etapa 2: el grupo Preferencias pasa a "Preferencias y apariencia"', 'preferencias: { titulo: "Preferencias", resumen: "Modo preventivo, pantalla OLED y lo que falta enviar." },', 'preferencias: { titulo: "Preferencias y apariencia", resumen: "Modo noche, fondo de pantalla, teclado, modo preventivo, pantalla OLED y lo que falta enviar." },'),
         (G, 'pantallas etapa 2: "Mi perfil" ya no habla de como se ve la app', 'resumen: "Los datos de este teléfono y cómo se ve la app." }', 'resumen: "Los datos de este teléfono." }'),
         (G, 'pantallas etapa 2: la tarjeta de Preferencias nombra la apariencia', '{ grupo: "preferencias", detalle: pendientes > 0 ? `Modo preventivo, OLED · ${pendientes} por enviar` : "Modo preventivo, OLED y envíos" },', '{ grupo: "preferencias", detalle: pendientes > 0 ? `Apariencia, OLED · ${pendientes} por enviar` : "Apariencia, modo preventivo y envíos" },')]
# Con UNA sola fila, PowerShell aplana @(@(...)) y $c[0] pasa a ser la primera letra: hay que anteponer una coma (,@(...)).
cambios = "$cambios = @(\n" + ',\n'.join(("    ," if len(filas) == 1 else "    ") + "@(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
cola = base[base.index('$descargas = @()'):].replace('.bak-version', '.bak-pantallas2')
MENSAJE = 'LISTO: la app compila bien. Apariencia ahora esta en Preferencias y apariencia (sale en la PROXIMA build, Android e iPhone).'
cola = re.sub(r'Ok "LISTO: la app compila bien\. Sale en la PROXIMA build[^"]*"', 'Ok "%s"' % MENSAJE, cola)
assert MENSAJE in cola
cabeza = '''# aplicar-pantallas-etapa2-app.ps1 - App (PROXIMA build): reorganizacion de pantallas, etapa 2 (una pieza). La seccion "Apariencia" (modo noche, fondo de pantalla y teclado) pasa de "Mi perfil" a "Preferencias", que pasa a llamarse "Preferencias y apariencia" (tambien en el buscador).
# Luciano (30/11/2026). NO cambia ninguna funcion ni toca el mapa ni el Inicio. Toca App.tsx (una palabra: grupo="perfil" -> grupo="preferencias"), src\\GruposConfiguracion.tsx y src\\indiceBusqueda.ts (respaldo .bak-pantallas2). Va en la carpeta de la APP (la que tiene app.json). Si la revision de tipos falla, deja todo como estaba.
'''
guardas = '''Ok "Carpeta correcta"
foreach ($f in @("App.tsx", "src\\GruposConfiguracion.tsx", "src\\indiceBusqueda.ts")) { if (-not (Test-Path (Join-Path $raiz $f))) { Mal ("No encuentro " + $f + " en esta carpeta."); return } }
if ((Contar (Leer (Join-Path $raiz "src\\GruposConfiguracion.tsx")).texto 'titulo: "Preferencias y apariencia"') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
'''
total = cabeza + base[i0:j0] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›']
assert not bad, set(bad)
open(R + 'aplicar-pantallas-etapa2-app.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total))
