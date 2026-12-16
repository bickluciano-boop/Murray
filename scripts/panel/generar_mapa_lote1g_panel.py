# Genera scripts/aplicar-mapa-lote1g-panel.ps1 (panel, SOLO src\panel-explanations.css): en los cuadros del mapa (Invitar a alguien, Administrar, Avisos de ubicacion...) los botones
# de abajo (Crear invitacion / Cancelar / Listo / Guardar) quedan SIEMPRE a la vista, pegados al borde de abajo del cuadro.
# Luciano (16/12/2026, captura del 13 Pro): en "Invitar a alguien" el cuadro es mas alto que la pantalla; "Cancelar" esta mas abajo, no se ve, y la unica X visible
# es la de la APP (arriba a la izquierda), que lleva a la pantalla del protector y pide el codigo numerico. Con los botones siempre a la vista se sale sin esa X.
import re
R = '/home/user/Murray/scripts/'
tpl = open(R + 'aplicar-bajar-panel.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
SUF = '.bak-16dic2026-lote1g'
def psq(s):
    return "'" + s.replace("'", "''") + "'"
C2 = 'src\\panel-explanations.css'
ANCLA = 'html.app-mapa #og-mapa .ogm-ctrl.ogm-ctrl button[data-ogm="centrar"]::after, html.app-mapa #og-mapa .ogm-ctrl.ogm-ctrl button[data-ogm="invitar"]::after, html.app-mapa #og-mapa .ogm-ctrl.ogm-ctrl .ogm-capas button:not(.ogm-brujula)::after { content: none; }'
filas = [(C2, 'cuadros del mapa: botones de abajo siempre a la vista',
 ANCLA,
 ANCLA + '\n'
 '/* Cuadros del mapa (Invitar, Administrar, Avisos...): los botones de abajo (Cancelar, Listo, Guardar) quedan siempre a la vista, sin tener que bajar (Luciano, 16/12/2026). */\n'
 'html.app-mapa #og-mapa .ogm-dlg-botones { position: sticky; bottom: -22px; z-index: 2; margin: 12px -22px -22px; padding: 12px 22px 22px; background: var(--ogm-fondo); border-top: 1px solid var(--ogm-linea); }')]
cambios = "$cambios = @(\n" + ',\n'.join("    ," * (len(filas) == 1) + "@(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
cabeza = '''# aplicar-mapa-lote1g-panel.ps1 - Ojo Guard MS: en los cuadros del mapa (Invitar a alguien, etc.) los botones de abajo (Cancelar, Listo, Guardar) quedan siempre a la vista (dentro de la app).
# Cambia SOLO src\\panel-explanations.css (unas lineas nuevas). Respaldo .bak-16dic2026-lote1g. Requiere el lote 1f del panel. Va en la carpeta del PANEL. Al final publica el panel solo; no hace falta build.
'''
i = tpl.index('$ErrorActionPreference'); j = tpl.index('if (-not (Test-Path (Join-Path $raiz "wrangler.toml")))')
guardas = '''if (-not (Test-Path (Join-Path $raiz "wrangler.toml"))) { Mal "Abri PowerShell en la carpeta del PANEL (la que tiene wrangler.toml), no la de la app."; return }
Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "src\\panel-explanations.css"))) { Mal "No encuentro src\\panel-explanations.css en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "src\\panel-explanations.css")).texto 'Cuadros del mapa (Invitar, Administrar, Avisos...)') -ne 0) { Avi "Esto ya estaba aplicado. No toco nada."; return }
if ((Contar (Leer (Join-Path $raiz "src\\panel-explanations.css")).texto 'Solo iconos (pedido de Luciano') -eq 0) { Mal "Falta aplicar antes aplicar-mapa-lote1f-panel.ps1."; return }
'''
cola = tpl[tpl.index('$descargas = @()'):].replace('.bak-bajar', SUF)
cola = re.sub(r'Ok "LISTO: ojoguard.app/bajar ya funciona."\n', 'Ok "LISTO: en los cuadros del mapa, Cancelar/Listo quedan siempre a la vista."\n', cola)
assert 'bak-bajar' not in cola and 'wrangler deploy' in cola and 'siempre a la vista' in cola
total = cabeza + tpl[i:j] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡«»±—…']
assert not bad, set(bad)
open(R + 'aplicar-mapa-lote1g-panel.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total), len(filas))
