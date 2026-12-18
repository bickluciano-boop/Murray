# Genera scripts/aplicar-mapa-ubicacion2-app.ps1 (app, PROXIMA build): completa aplicar-mapa-ubicacion-app.ps1 usando tambien el mecanismo que el PANEL YA TIENE (lote 1b del panel, publicado el 16/12).
# Hallazgo (18/12/2026, leyendo las notas del 16/12): el cartel de iPhone "ojo-guard-ms-api... would like to use your current location" NO es nuevo; es el que el lote 1b ya queria resolver.
# El panel publicado: si la app define window.__OJO_APP_UBICACION__ la pagina NO usa navigator.geolocation y toma la posicion de window.__ojoPos / window.__ojoPosInicial ({lat, lng, precision}).
# La parte de la app de ese lote se retiro con la build 84 (junto con otros cambios que recargaban el mapa), por eso el cartel volvio.
# Problema del primer instalador solo con el puente: el panel hace window.__ojoPos = null al cerrar el mapa, y eso podia dejar al puente sin canal. Con esto:
#  - la app avisa window.__OJO_APP_UBICACION__ = true y pasa __ojoPosInicial antes de que cargue la pagina (el panel nuevo usa ESE camino y no pide nada al sistema);
#  - cada posicion se manda con "precision" (lo que lee el panel) y con "acc" (lo que lee el puente) y tambien se guarda en __ojoPosInicial;
#  - la app empieza a medir la posicion al cargar el mapa (ya no espera que la pagina la pida);
#  - el puente de antes queda como RED DE SEGURIDAD si el panel no tuviera el aviso.
# Toca src\\MapaEnApp.tsx (respaldo .bak-18dic2026-mapaubic2). Requiere aplicar-mapa-ubicacion-app.ps1 ya aplicado.
import re
R = '/home/user/Murray/scripts/'
base = open(R + 'aplicar-version-captura-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
SUF = '.bak-18dic2026-mapaubic2'
def psq(s):
    return "'" + s.replace("'", "''") + "'"
M = 'src\\MapaEnApp.tsx'

PARES = [
    ('mapa ubicacion 2: cada posicion va con precision y se guarda como inicial',
     '  function entregarUbicacion(punto: { lat: number; lng: number; acc: number }) {\n'
     '    enviarAlMapa(`window.__ojoPos && window.__ojoPos(${JSON.stringify(punto)})`);\n'
     '  }\n',
     '  function entregarUbicacion(punto: { lat: number; lng: number; acc: number }) {\n'
     '    // "precision" la lee el panel nuevo y "acc" el puente; __ojoPosInicial cubre el caso de que la pagina todavia no haya llegado a pedirla.\n'
     '    const dato = JSON.stringify({ ...punto, precision: punto.acc });\n'
     '    enviarAlMapa(`try { window.__ojoPosInicial = ${dato}; if (window.__ojoPos) window.__ojoPos(window.__ojoPosInicial); } catch (e) {}`);\n'
     '  }\n'),
    ('mapa ubicacion 2: la app avisa que ella pasa la posicion',
     '          injectedJavaScriptBeforeContentLoaded={`try { localStorage.setItem("ojo_ms_tema", "${tema}"); } catch (e) {} ${PUENTE_UBICACION} true;`}\n',
     '          injectedJavaScriptBeforeContentLoaded={`try { localStorage.setItem("ojo_ms_tema", "${tema}"); } catch (e) {} try { window.__OJO_APP_UBICACION__ = true; window.__ojoPosInicial = ${JSON.stringify(ultimaPos.current ? { ...ultimaPos.current, precision: ultimaPos.current.acc } : null)}; } catch (e) {} ${PUENTE_UBICACION} true;`}\n'),
    ('mapa ubicacion 2: empieza a medir al cargar el mapa',
     '          onLoadEnd={() => setEstado((actual) => (actual === "cargando" ? "listo" : actual))}\n',
     '          onLoadEnd={() => {\n'
     '            setEstado((actual) => (actual === "cargando" ? "listo" : actual));\n'
     '            void empezarUbicacion();\n'
     '          }}\n'),
]
filas = [(M, t, v, n) for (t, v, n) in PARES]
cambios = "$cambios = @(\n" + ',\n'.join("    @(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
cola = base[base.index('$descargas = @()'):].replace('.bak-version', SUF)
MENSAJE = 'LISTO: la app compila bien. El mapa usa la posicion de la app por el camino del panel y por el puente de respaldo (sale en la PROXIMA build, Android e iPhone).'
cola = re.sub(r'Ok "LISTO: la app compila bien\. Sale en la PROXIMA build[^"]*"', lambda m: 'Ok "%s"' % MENSAJE, cola)
assert MENSAJE in cola
cabeza = '''# aplicar-mapa-ubicacion2-app.ps1 - App (PROXIMA build, Android e iPhone): el mapa usa la posicion de la app por el camino que el panel ya tiene (aviso __OJO_APP_UBICACION__) y por el puente de respaldo.
# Cambia src\\MapaEnApp.tsx (respaldo .bak-18dic2026-mapaubic2). Va en la carpeta de la APP. Requiere aplicar-mapa-ubicacion-app.ps1 ya aplicado.
'''
guardas = '''Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "src\\MapaEnApp.tsx"))) { Mal "No encuentro src\\MapaEnApp.tsx en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "src\\MapaEnApp.tsx")).texto 'const PUENTE_UBICACION') -eq 0) { Mal "Falta aplicar antes aplicar-mapa-ubicacion-app.ps1. No toco nada."; return }
if ((Contar (Leer (Join-Path $raiz "src\\MapaEnApp.tsx")).texto 'window.__OJO_APP_UBICACION__ = true') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
'''
total = cabeza + base[i0:j0] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›•®']
assert not bad, set(bad)
open(R + 'aplicar-mapa-ubicacion2-app.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total), len(filas))
