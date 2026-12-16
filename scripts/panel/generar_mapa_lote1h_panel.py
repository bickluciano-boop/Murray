# Genera scripts/aplicar-mapa-lote1h-panel.ps1 (panel, SOLO src\panel-explanations.css): mientras el mapa carga, "Mapa / Satelite" no se muestra como cuadro con texto.
# Luciano (16/12/2026, dos fotos del 13 Pro con 18 s de diferencia: "carga y despues muestra esta"): al abrir el mapa se ve unos segundos el cuadro suelto "Mapa / Satelite"
# (con texto) y recien despues el mapa lo pasa a la columna de iconos de la derecha. El cuadro suelto no es hijo de `.ogm-ctrl`; se esconde mientras no lo sea.
import re
R = '/home/user/Murray/scripts/'
tpl = open(R + 'aplicar-bajar-panel.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
SUF = '.bak-16dic2026-lote1h'
def psq(s):
    return "'" + s.replace("'", "''") + "'"
C2 = 'src\\panel-explanations.css'
ANCLA = 'html.app-mapa #og-mapa .ogm-dlg-botones { position: sticky; bottom: -22px; z-index: 2; margin: 12px -22px -22px; padding: 12px 22px 22px; background: var(--ogm-fondo); border-top: 1px solid var(--ogm-linea); }'
filas = [(C2, 'mapa: el cuadro Mapa/Satelite suelto se esconde mientras carga',
 ANCLA,
 ANCLA + '\n'
 '/* Mapa/Satelite suelto (mientras el mapa termina de cargar y lo pasa a la columna de iconos): escondido, para que no se vea unos segundos un cuadro con texto (Luciano, 16/12/2026). */\n'
 'html.app-mapa #og-mapa > .ogm-capas, html.app-mapa #og-mapa :not(.ogm-ctrl) > .ogm-capas { display: none; }')]
cambios = "$cambios = @(\n" + ',\n'.join("    ," * (len(filas) == 1) + "@(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
cabeza = '''# aplicar-mapa-lote1h-panel.ps1 - Ojo Guard MS: mientras el mapa carga no se ve el cuadro suelto Mapa/Satelite con texto (dentro de la app).
# Cambia SOLO src\\panel-explanations.css (unas lineas nuevas). Respaldo .bak-16dic2026-lote1h. Requiere el lote 1g del panel. Va en la carpeta del PANEL. Al final publica el panel solo; no hace falta build.
'''
i = tpl.index('$ErrorActionPreference'); j = tpl.index('if (-not (Test-Path (Join-Path $raiz "wrangler.toml")))')
guardas = '''if (-not (Test-Path (Join-Path $raiz "wrangler.toml"))) { Mal "Abri PowerShell en la carpeta del PANEL (la que tiene wrangler.toml), no la de la app."; return }
Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "src\\panel-explanations.css"))) { Mal "No encuentro src\\panel-explanations.css en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "src\\panel-explanations.css")).texto 'Mapa/Satelite suelto') -ne 0) { Avi "Esto ya estaba aplicado. No toco nada."; return }
if ((Contar (Leer (Join-Path $raiz "src\\panel-explanations.css")).texto 'Cuadros del mapa (Invitar, Administrar, Avisos...)') -eq 0) { Mal "Falta aplicar antes aplicar-mapa-lote1g-panel.ps1."; return }
'''
cola = tpl[tpl.index('$descargas = @()'):].replace('.bak-bajar', SUF)
cola = re.sub(r'Ok "LISTO: ojoguard.app/bajar ya funciona."\n', 'Ok "LISTO: mientras carga, el mapa ya no muestra el cuadro suelto Mapa/Satelite."\n', cola)
assert 'bak-bajar' not in cola and 'wrangler deploy' in cola and 'cuadro suelto Mapa/Satelite' in cola
total = cabeza + tpl[i:j] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡«»±—…']
assert not bad, set(bad)
open(R + 'aplicar-mapa-lote1h-panel.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total), len(filas))
