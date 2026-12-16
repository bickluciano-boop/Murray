# Genera scripts/aplicar-mapa-lote1c-panel.ps1 (panel; src\panel-mapa.txt, src\panel-mapa.css y src\panel-explanations.css): lote 1c de la lista de cambios del 16/12/2026 (SIN build de la app).
#  1) "Ubicacion recibida." y "Sonido detenido." se borran solos a los 6 s (antes quedaban en la tarjeta hasta cerrarla).
#  2) Bateria en la lista: el icono se ve (relleno con el color del texto, no el apagado) y lleva el numero al lado ("33%"). Antes: icono vacio y sin numero.
#  3) Iconos de la derecha del mapa dentro de la app (Centrar, Invitar, Capas): llevan su nombre visible debajo. Solo CSS (::after); el HTML no cambia.
# NO incluye: la lista de dispositivos abierta desde el inicio (falta ver el codigo), ni nada de la app.
import re
R = '/home/user/Murray/scripts/'
tpl = open(R + 'aplicar-bajar-panel.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
SUF = '.bak-16dic2026-lote1c'
def psq(s):
    return "'" + s.replace("'", "''") + "'"
M = 'src\\panel-mapa.txt'; C1 = 'src\\panel-mapa.css'; C2 = 'src\\panel-explanations.css'
filas = []
def cambio(archivo, rotulo, viejo, nuevo):
    filas.append((archivo, rotulo, viejo, nuevo))

cambio(M, 'cartel: Ubicacion recibida / Sonido detenido se borran solos',
 ': "Sonido detenido.");\n        estado.ultimoRecorrido = 0;',
 ': "Sonido detenido.");\n'
 '        // "Ubicacion recibida." y "Sonido detenido." se borran solos a los 6 segundos (antes quedaban en la tarjeta hasta cerrarla).\n'
 '        if (tipo !== "alarm") {\n'
 '          const idAviso = equipo.id, textoAviso = estado.mensajeOrden?.texto;\n'
 '          setTimeout(() => { if (estado.mensajeOrden?.id === idAviso && estado.mensajeOrden?.texto === textoAviso) mensajeTarjeta("", idAviso); }, 6000);\n'
 '        }\n'
 '        estado.ultimoRecorrido = 0;')

cambio(M, 'bateria en la lista: con numero',
 'Math.min(100, e.bateria))}%"></i></span>`;',
 'Math.min(100, e.bateria))}%"></i></span> ${Math.round(e.bateria)}%`;')

cambio(C1, 'bateria: el relleno se ve',
 '.ogm-bat i { display: block; height: 100%; background: var(--ogm-suave); border-radius: 1px; }',
 '.ogm-bat i { display: block; height: 100%; background: var(--ogm-texto); border-radius: 1px; }')

cambio(C2, 'iconos de la derecha con nombre (solo en la app)',
 'html.app-mapa #og-mapa .ogm-ctrl .ogm-capas button.ogm-brujula.hidden { display: none; }',
 'html.app-mapa #og-mapa .ogm-ctrl .ogm-capas button.ogm-brujula.hidden { display: none; }\n'
 '/* Los iconos de la derecha llevan su nombre debajo (antes no se entendia que hacia cada uno). */\n'
 'html.app-mapa #og-mapa .ogm-ctrl.ogm-ctrl button[data-ogm="centrar"], html.app-mapa #og-mapa .ogm-ctrl.ogm-ctrl button[data-ogm="invitar"], html.app-mapa #og-mapa .ogm-ctrl.ogm-ctrl .ogm-capas button:not(.ogm-brujula) { display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 1px; width: 48px; height: 46px; padding: 2px 0; }\n'
 'html.app-mapa #og-mapa .ogm-ctrl.ogm-ctrl button[data-ogm="centrar"]::after, html.app-mapa #og-mapa .ogm-ctrl.ogm-ctrl button[data-ogm="invitar"]::after, html.app-mapa #og-mapa .ogm-ctrl.ogm-ctrl .ogm-capas button:not(.ogm-brujula)::after { font: 700 9px/1.1 system-ui, sans-serif; letter-spacing: 0; color: var(--ogm-texto); }\n'
 'html.app-mapa #og-mapa .ogm-ctrl.ogm-ctrl button[data-ogm="centrar"]::after { content: "Centrar"; }\n'
 'html.app-mapa #og-mapa .ogm-ctrl.ogm-ctrl button[data-ogm="invitar"]::after { content: "Invitar"; }\n'
 'html.app-mapa #og-mapa .ogm-ctrl.ogm-ctrl .ogm-capas button:not(.ogm-brujula)::after { content: "Capas"; }')

cambios = "$cambios = @(\n" + ',\n'.join("    @(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
cabeza = '''# aplicar-mapa-lote1c-panel.ps1 - Ojo Guard MS: el cartel "Ubicacion recibida" se borra solo, la bateria de la lista muestra el numero y los iconos de la derecha del mapa (en la app) llevan su nombre.
# Cambia SOLO src\\panel-mapa.txt, src\\panel-mapa.css y src\\panel-explanations.css. Respaldo .bak-16dic2026-lote1c. Va en la carpeta del PANEL. Al final publica el panel solo (no necesita build de la app).
'''
i = tpl.index('$ErrorActionPreference'); j = tpl.index('if (-not (Test-Path (Join-Path $raiz "wrangler.toml")))')
motor_ini = tpl[i:j]
guardas = '''if (-not (Test-Path (Join-Path $raiz "wrangler.toml"))) { Mal "Abri PowerShell en la carpeta del PANEL (la que tiene wrangler.toml), no la de la app."; return }
Ok "Carpeta correcta"
foreach ($t in @("src\\panel-mapa.txt", "src\\panel-mapa.css", "src\\panel-explanations.css")) { if (-not (Test-Path (Join-Path $raiz $t))) { Mal ("No encuentro " + $t + " en esta carpeta."); return } }
if ((Contar (Leer (Join-Path $raiz "src\\panel-explanations.css")).texto 'ogm-ctrl.ogm-ctrl') -ne 0) { Avi "Esto ya estaba aplicado. No toco nada."; return }
'''
cola = tpl[tpl.index('$descargas = @()'):].replace('.bak-bajar', SUF)
cola = re.sub(r'Ok "LISTO: ojoguard.app/bajar ya funciona."\n', 'Ok "LISTO: el cartel se borra solo, la bateria muestra el numero y los iconos de la derecha tienen nombre (se ve al abrir el mapa)."\n', cola)
assert 'bak-bajar' not in cola and 'wrangler deploy' in cola and 'el cartel se borra solo' in cola
total = cabeza + motor_ini + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡«»±—…']
assert not bad, set(bad)
open(R + 'aplicar-mapa-lote1c-panel.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total), len(filas))
