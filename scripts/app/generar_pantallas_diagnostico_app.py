# Genera scripts/aplicar-pantallas-diagnostico-app.ps1 (app, PROXIMA build): reorganizacion de pantallas, grupo nuevo "Diagnostico Ojo Guard".
# Junta el Dr. Ojo Guard, Envios pendientes y la conexion con Ojo Guard MS. No cambia funciones.
import re
R = '/home/user/Murray/scripts/'
base = open(R + 'aplicar-version-captura-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
def psq(s):
    return "'" + s.replace("'", "''") + "'"
G = 'src\\GruposConfiguracion.tsx'
I = 'src\\indiceBusqueda.ts'
A = 'App.tsx'
# Lineas reales de la app de Luciano (pegadas el 30/11/2026): App.tsx 3012-3014, 3859, 4594-4596, 4666; GruposConfiguracion.tsx 24, 56, 76, 318; indiceBusqueda.ts 34.
filas = [(A, 'diagnostico: los accesos viejos al Dr. Ojo Guard y a la conexion con Ojo Guard MS llevan al grupo nuevo', 'reiniciarSecciones();\n    setGrupo(nuevo);', 'reiniciarSecciones();\n    // El Dr. Ojo Guard y la conexion con Ojo Guard MS ahora viven en "Diagnostico Ojo Guard": cualquier acceso viejo (buscador, Vincular) llega ahi.\n    setGrupo(nuevo === "proteccion" || nuevo === "conexion" ? "diagnostico" : nuevo);'),
         (A, 'diagnostico: la pagina del Dr. Ojo Guard se muestra en el grupo nuevo', '{grupoActual === "proteccion" ? (', '{grupoActual === "diagnostico" ? ('),
         (A, 'diagnostico: Envios pendientes pasa al grupo nuevo', 'grupo="preferencias"\n            title="Envíos pendientes"', 'grupo="diagnostico"\n            title="Envíos pendientes"'),
         (A, 'diagnostico: la conexion con Ojo Guard MS pasa al grupo nuevo', 'grupo="conexion"\n            title="Ojo Guard MS', 'grupo="diagnostico"\n            title="Ojo Guard MS'),
         (G, 'diagnostico: grupo nuevo en el tipo', '"familia" | "actualizacion" | "identidad";', '"familia" | "actualizacion" | "identidad" | "diagnostico";'),
         (G, 'diagnostico: titulo y resumen del grupo nuevo', '  conexion: { titulo: "Ojo Guard MS", resumen: "Cómo se conecta este teléfono con el panel de Ojo Guard MS." },', '  conexion: { titulo: "Ojo Guard MS", resumen: "Cómo se conecta este teléfono con el panel de Ojo Guard MS." },\n  diagnostico: { titulo: "Diagnóstico Ojo Guard", resumen: "Revisa que todo esté listo en este teléfono, lo que falta enviar y la conexión con Ojo Guard MS." },'),
         (G, 'diagnostico: icono del grupo nuevo', 'proteccion: require("../assets/config-chequeo.png"),', 'proteccion: require("../assets/config-chequeo.png"),\n  diagnostico: require("../assets/config-chequeo.png"),'),
         (G, 'diagnostico: la tarjeta del Dr. Ojo Guard pasa a Diagnostico Ojo Guard', '{ grupo: "proteccion", detalle: "Chequeo del teléfono y prueba de sirena" },', '{ grupo: "diagnostico", detalle: "Chequeo del teléfono, envíos pendientes y conexión" },'),
         (I, 'diagnostico: el buscador lleva "Envios pendientes" al grupo nuevo', 'titulo: "Envíos pendientes", ayuda: "Lo que falta enviar", grupo: "preferencias",', 'titulo: "Envíos pendientes", ayuda: "Lo que falta enviar", grupo: "diagnostico",'),
         (I, 'diagnostico: el buscador dice "Esta en: Diagnostico Ojo Guard"', 'conexion: "Ojo Guard MS",', 'conexion: "Diagnóstico Ojo Guard",\n  proteccion: "Diagnóstico Ojo Guard",\n  diagnostico: "Diagnóstico Ojo Guard",')]
# Con UNA sola fila, PowerShell aplana @(@(...)) y $c[0] pasa a ser la primera letra: hay que anteponer una coma (,@(...)).
cambios = "$cambios = @(\n" + ',\n'.join(("    ," if len(filas) == 1 else "    ") + "@(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
cola = base[base.index('$descargas = @()'):].replace('.bak-version', '.bak-pantallas5')
MENSAJE = 'LISTO: la app compila bien. Diagnostico Ojo Guard junta el Dr. Ojo Guard, Envios pendientes y la conexion con Ojo Guard MS (sale en la PROXIMA build, Android e iPhone).'
cola = re.sub(r'Ok "LISTO: la app compila bien\. Sale en la PROXIMA build[^"]*"', 'Ok "%s"' % MENSAJE, cola)
assert MENSAJE in cola
cabeza = '''# aplicar-pantallas-diagnostico-app.ps1 - App (PROXIMA build): reorganizacion de pantallas. Grupo nuevo "Diagnostico Ojo Guard": el Dr. Ojo Guard (con el acceso a Actualizar adentro), Envios pendientes y la conexion con Ojo Guard MS.
# Luciano (30/11/2026). La tarjeta del Dr. Ojo Guard pasa a decir Diagnostico Ojo Guard; la tarjeta "Actualizar Ojo Guard" (Android) SE QUEDA en la lista para no perder el acceso sin internet. Cualquier acceso viejo (buscador, Vincular) llega al grupo nuevo.
# NO cambia ninguna funcion ni toca el mapa ni el Inicio. Toca App.tsx, src\\GruposConfiguracion.tsx y src\\indiceBusqueda.ts (respaldo .bak-pantallas5). Va en la carpeta de la APP (la que tiene app.json). Si la revision de tipos falla, deja todo como estaba.
'''
guardas = '''Ok "Carpeta correcta"
foreach ($f in @("App.tsx", "src\\GruposConfiguracion.tsx", "src\\indiceBusqueda.ts")) { if (-not (Test-Path (Join-Path $raiz $f))) { Mal ("No encuentro " + $f + " en esta carpeta."); return } }
if ((Contar (Leer (Join-Path $raiz "src\\GruposConfiguracion.tsx")).texto 'diagnostico: { titulo: "Diagnóstico Ojo Guard"') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
'''
total = cabeza + base[i0:j0] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›']
assert not bad, set(bad)
open(R + 'aplicar-pantallas-diagnostico-app.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total))
