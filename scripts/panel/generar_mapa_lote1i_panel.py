# Genera scripts/aplicar-mapa-lote1i-panel.ps1 (panel, SOLO src\panel-explanations.css): sin el cartel "Abriendo Ojo Guard..." al cargar el mapa dentro de la app.
# Luciano (16/12/2026, build 83): pidio sacar el cartel "Abriendo Ojo Guard" que sale mientras carga el mapa. Ese cartel es `html.abriendo body::after` (pantalla de espera
# del lote "panel sin saltos"): tapa el acceso y el panel vacio hasta que el mapa dibuja. Dentro de la app (html.app-mapa) se deja la misma cortina del mismo color pero SIN texto;
# en la compu y en el boton "Panel" (consola) todo sigue igual.
import re
R = '/home/user/Murray/scripts/'
tpl = open(R + 'aplicar-bajar-panel.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
SUF = '.bak-16dic2026-lote1i'
def psq(s):
    return "'" + s.replace("'", "''") + "'"
C2 = 'src\\panel-explanations.css'
ANCLA = 'html.app-mapa #og-mapa > .ogm-capas, html.app-mapa #og-mapa :not(.ogm-ctrl) > .ogm-capas { display: none; }'
filas = [(C2, 'mapa en la app: la pantalla de espera sin texto',
 ANCLA,
 ANCLA + '\n'
 '/* Sin cartel de entrada: dentro de la app la cortina de espera ("Abriendo Ojo Guard...") queda sin texto, con el mismo fondo (Luciano, 16/12/2026). */\n'
 'html.app-mapa.abriendo body::after { content: ""; }')]
cambios = "$cambios = @(\n" + ',\n'.join("    ," * (len(filas) == 1) + "@(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
cabeza = '''# aplicar-mapa-lote1i-panel.ps1 - Ojo Guard MS: sin el cartel "Abriendo Ojo Guard..." mientras carga el mapa dentro de la app.
# Cambia SOLO src\\panel-explanations.css (2 lineas nuevas). Respaldo .bak-16dic2026-lote1i. Requiere el lote 1h del panel. Va en la carpeta del PANEL. Al final publica el panel solo; no hace falta build.
'''
i = tpl.index('$ErrorActionPreference'); j = tpl.index('if (-not (Test-Path (Join-Path $raiz "wrangler.toml")))')
guardas = '''if (-not (Test-Path (Join-Path $raiz "wrangler.toml"))) { Mal "Abri PowerShell en la carpeta del PANEL (la que tiene wrangler.toml), no la de la app."; return }
Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "src\\panel-explanations.css"))) { Mal "No encuentro src\\panel-explanations.css en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "src\\panel-explanations.css")).texto 'Sin cartel de entrada') -ne 0) { Avi "Esto ya estaba aplicado. No toco nada."; return }
if ((Contar (Leer (Join-Path $raiz "src\\panel-explanations.css")).texto 'Mapa/Satelite suelto') -eq 0) { Mal "Falta aplicar antes aplicar-mapa-lote1h-panel.ps1."; return }
'''
cola = tpl[tpl.index('$descargas = @()'):].replace('.bak-bajar', SUF)
cola = re.sub(r'Ok "LISTO: ojoguard.app/bajar ya funciona."\n', 'Ok "LISTO: mientras carga, el mapa ya no muestra el cartel de entrada."\n', cola)
assert 'bak-bajar' not in cola and 'wrangler deploy' in cola and 'ya no muestra el cartel de entrada' in cola
total = cabeza + tpl[i:j] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡«»±—…']
assert not bad, set(bad)
open(R + 'aplicar-mapa-lote1i-panel.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total), len(filas))
