# Genera scripts/aplicar-mapa-lote1f-panel.ps1 (panel, SOLO src\panel-explanations.css): los botones de la derecha del mapa quedan SOLO con icono (sin nombre debajo).
# Luciano (16/12/2026): "Yo quiero solamente los iconos, porque si no ocupa mucha pantalla." Los nombres (Centrar, Invitar, Capas) los puse yo en el lote 1c.
# Se agrega al final del bloque del lote 1c/1d: sin texto (::after content none) y los botones vuelven a 34x34. No se toca display (para no pisar el .on escondido del lote 1d).
import re
R = '/home/user/Murray/scripts/'
tpl = open(R + 'aplicar-bajar-panel.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
SUF = '.bak-16dic2026-lote1f'
def psq(s):
    return "'" + s.replace("'", "''") + "'"
C2 = 'src\\panel-explanations.css'
SEL = 'html.app-mapa #og-mapa .ogm-ctrl.ogm-ctrl button[data-ogm="centrar"], html.app-mapa #og-mapa .ogm-ctrl.ogm-ctrl button[data-ogm="invitar"], html.app-mapa #og-mapa .ogm-ctrl.ogm-ctrl .ogm-capas button:not(.ogm-brujula)'
ANCLA = 'html.app-mapa #og-mapa .ogm-ctrl.ogm-ctrl .ogm-capas button.on { display: none; }'
filas = [(C2, 'botones de la derecha: solo iconos, sin nombre',
 ANCLA,
 ANCLA + '\n'
 '/* Solo iconos (pedido de Luciano, 16/12/2026): sin nombre debajo, para ocupar menos pantalla; los botones vuelven a su tamano chico. */\n'
 + SEL + ' { width: 34px; height: 34px; padding: 0; }\n'
 + SEL.replace('button[data-ogm="centrar"],', 'button[data-ogm="centrar"]::after,').replace('button[data-ogm="invitar"],', 'button[data-ogm="invitar"]::after,') + '::after { content: none; }')]
cambios = "$cambios = @(\n" + ',\n'.join("    ," * (len(filas) == 1) + "@(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
cabeza = '''# aplicar-mapa-lote1f-panel.ps1 - Ojo Guard MS: los botones de la derecha del mapa (Centrar, Invitar, Capas) quedan SOLO con icono, sin nombre debajo (dentro de la app).
# Cambia SOLO src\\panel-explanations.css (unas lineas nuevas al final del bloque del mapa). Respaldo .bak-16dic2026-lote1f. Requiere los lotes 1c y 1d del panel. Va en la carpeta del PANEL. Al final publica el panel solo; no hace falta build.
'''
i = tpl.index('$ErrorActionPreference'); j = tpl.index('if (-not (Test-Path (Join-Path $raiz "wrangler.toml")))')
guardas = '''if (-not (Test-Path (Join-Path $raiz "wrangler.toml"))) { Mal "Abri PowerShell en la carpeta del PANEL (la que tiene wrangler.toml), no la de la app."; return }
Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "src\\panel-explanations.css"))) { Mal "No encuentro src\\panel-explanations.css en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "src\\panel-explanations.css")).texto 'Solo iconos (pedido de Luciano') -ne 0) { Avi "Esto ya estaba aplicado. No toco nada."; return }
if ((Contar (Leer (Join-Path $raiz "src\\panel-explanations.css")).texto '.ogm-ctrl.ogm-ctrl .ogm-capas button.on') -eq 0) { Mal "Falta aplicar antes aplicar-mapa-lote1c-panel.ps1 y aplicar-mapa-lote1d-panel.ps1."; return }
'''
cola = tpl[tpl.index('$descargas = @()'):].replace('.bak-bajar', SUF)
cola = re.sub(r'Ok "LISTO: ojoguard.app/bajar ya funciona."\n', 'Ok "LISTO: los iconos de la derecha del mapa quedan sin nombre (solo iconos)."\n', cola)
assert 'bak-bajar' not in cola and 'wrangler deploy' in cola and 'quedan sin nombre' in cola
total = cabeza + tpl[i:j] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡«»±—…']
assert not bad, set(bad)
open(R + 'aplicar-mapa-lote1f-panel.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total), len(filas))
