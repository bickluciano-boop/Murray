# Genera scripts/aplicar-mapa-lote1d-panel.ps1 (panel, SOLO src\panel-explanations.css): arregla el boton "Capas" duplicado que dejo el lote 1c.
# Luciano (16/12/2026, captura del iPhone 13 Pro con la build 84): en la columna de la derecha aparecian Centrar, Invitar, Capas y OTRA VEZ Capas.
# Causa (mia): la regla nueva del lote 1c (display:flex en `.ogm-ctrl.ogm-ctrl .ogm-capas button:not(.ogm-brujula)`) es mas especifica que la que esconde el boton activo
# (`.ogm-capas button.on { display: none }`), asi que el boton "Mapa" (activo) volvio a mostrarse. Reproducido en un navegador con el CSS real y probado el arreglo:
# se agrega la regla `.ogm-ctrl.ogm-ctrl .ogm-capas button.on { display: none; }` justo despues (misma especificidad, va despues, gana).
import re
R = '/home/user/Murray/scripts/'
tpl = open(R + 'aplicar-bajar-panel.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
SUF = '.bak-16dic2026-lote1d'
def psq(s):
    return "'" + s.replace("'", "''") + "'"
C2 = 'src\\panel-explanations.css'
filas = [(C2, 'capas: el boton activo vuelve a esconderse (sin duplicado)',
 'html.app-mapa #og-mapa .ogm-ctrl.ogm-ctrl .ogm-capas button:not(.ogm-brujula)::after { content: "Capas"; }',
 'html.app-mapa #og-mapa .ogm-ctrl.ogm-ctrl .ogm-capas button:not(.ogm-brujula)::after { content: "Capas"; }\n'
 '/* El boton de capas activo sigue escondido (queda solo el que cambia el mapa): sin esto aparecia "Capas" dos veces. */\n'
 'html.app-mapa #og-mapa .ogm-ctrl.ogm-ctrl .ogm-capas button.on { display: none; }')]
cambios = "$cambios = @(\n" + ',\n'.join("    ," * (len(filas) == 1) + "@(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
cabeza = '''# aplicar-mapa-lote1d-panel.ps1 - Ojo Guard MS: arregla el boton "Capas" que salia dos veces en los iconos de la derecha del mapa (dentro de la app). Error mio del lote 1c.
# Cambia SOLO src\\panel-explanations.css (1 linea nueva). Respaldo .bak-16dic2026-lote1d. Requiere haber aplicado antes aplicar-mapa-lote1c-panel.ps1. Va en la carpeta del PANEL. Al final publica el panel solo (no necesita build).
'''
i = tpl.index('$ErrorActionPreference'); j = tpl.index('if (-not (Test-Path (Join-Path $raiz "wrangler.toml")))')
guardas = '''if (-not (Test-Path (Join-Path $raiz "wrangler.toml"))) { Mal "Abri PowerShell en la carpeta del PANEL (la que tiene wrangler.toml), no la de la app."; return }
Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "src\\panel-explanations.css"))) { Mal "No encuentro src\\panel-explanations.css en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "src\\panel-explanations.css")).texto 'ogm-ctrl.ogm-ctrl button[data-ogm="centrar"]') -eq 0) { Mal "Falta aplicar antes aplicar-mapa-lote1c-panel.ps1."; return }
if ((Contar (Leer (Join-Path $raiz "src\\panel-explanations.css")).texto '.ogm-ctrl.ogm-ctrl .ogm-capas button.on') -ne 0) { Avi "Esto ya estaba aplicado. No toco nada."; return }
'''
cola = tpl[tpl.index('$descargas = @()'):].replace('.bak-bajar', SUF)
cola = re.sub(r'Ok "LISTO: ojoguard.app/bajar ya funciona."\n', 'Ok "LISTO: ya no sale Capas dos veces en los iconos de la derecha del mapa."\n', cola)
assert 'bak-bajar' not in cola and 'wrangler deploy' in cola and 'ya no sale Capas dos veces' in cola
total = cabeza + tpl[i:j] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡«»±—…']
assert not bad, set(bad)
open(R + 'aplicar-mapa-lote1d-panel.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total), len(filas))
