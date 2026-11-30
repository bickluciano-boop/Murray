# Genera scripts/aplicar-orden-mapa-panel.ps1 (panel, pestana MAPA: src\panel-mapa.txt). Mismo criterio que aplicar-orden-sin-respuesta-panel.ps1 (Dispositivos): no prometer que la orden se ejecuta sola.
# Luciano (19/11/2026): el panel decia "Ugarteche 3154" y su casa es Ugarteche 3157 (vereda de enfrente). En el Mapa, la tarjeta del equipo ahora dice "En Casa · Ugarteche 3157" (nombre del lugar guardado) cuando el equipo esta dentro del lugar
# (usa estado.lugares, ya cargado por el mapa) y no el numero de calle que adivina el sistema de direcciones. Fuera de un lugar guardado: la direccion como siempre. SOLO texto.
import re
R = '/home/user/Murray/scripts/'
tpl = open(R + 'aplicar-mapa-audio-android-panel.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
def psq(s):
    return "'" + s.replace("'", "''") + "'"
F = 'src\\panel-mapa.txt'
# Linea real de la copia de Luciano (src\\panel-mapa.txt, linea 2447, pegada por el 30/11/2026). La rama "guardada" (sin push) prometia "se ejecuta cuando se conecte": el 18/11 se vio que NO es cierto (el telefono dormido toma la orden al desbloquearse).
A_A = '`Orden guardada \u00b7 se ejecuta cuando ${aparato} se conecte.`'
A_B = '`Orden guardada \u00b7 ${aparato} la toma al conectarse. Si tarda, que alguien desbloquee la pantalla.`'
filas = [(F, 'mapa: aviso de orden guardada sin prometer que se ejecuta sola', A_A, A_B)]
def cambios_ps(fs):
    # con UN solo cambio hace falta la coma delante: @(@(a,b,c,d)) se aplana y $c[0] seria la primera letra de la ruta (error del 30/11/2026)
    return "$cambios = @(\n" + ',\n'.join(("    ," if len(fs) == 1 else "    ") + "@(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in fs) + "\n)\n"
i0 = tpl.index('$ErrorActionPreference'); j0 = tpl.index('if (-not (Test-Path (Join-Path $raiz "wrangler.toml")))')
cola = tpl[tpl.index('$descargas = @()'):].replace('.bak-audioandroid', '.bak-ordenmapa')
cola = re.sub(r'foreach \(\$k in \$archivos\.Keys\) \{ Chk \(\$k \+ ": huella final"\).*\n', '', cola)
MENSAJE = 'LISTO: en el Mapa, cuando una orden queda guardada sin aviso al telefono, el cartel ya no promete que se ejecuta sola. Solo texto.'
cola = re.sub(r'Ok "LISTO: el panel quedo publicado\..*"\n', 'Ok "%s"\n' % MENSAJE, cola)
assert MENSAJE in cola
cabeza = '''# aplicar-orden-mapa-panel.ps1 - Ojo Guard MS (panel, pestana MAPA): cuando una orden queda guardada sin aviso al telefono, el cartel dice "Orden guardada · <el equipo> la toma al conectarse. Si tarda, que alguien desbloquee la pantalla." y no "se ejecuta cuando se conecte".
# Luciano/Claude (30/11/2026): el 18/11 se vio que el telefono dormido toma la orden al desbloquearse; la frase vieja prometia algo falso. Mismo criterio que aplicar-orden-sin-respuesta-panel.ps1 (Dispositivos). SOLO texto. Cambia src\\panel-mapa.txt (respaldo .bak-ordenmapa). Va en la carpeta del PANEL (la que tiene wrangler.toml).
'''
guardas = '''if (-not (Test-Path (Join-Path $raiz "wrangler.toml"))) { Mal "Abri PowerShell en la carpeta del PANEL (la que tiene wrangler.toml), no la de la app."; return }
Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "src\\panel-mapa.txt"))) { Mal "No encuentro src\\panel-mapa.txt en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "src\\panel-mapa.txt")).texto 'la toma al conectarse') -ne 0) { Avi "Esto ya estaba aplicado. No toco nada."; return }
'''
total = cabeza + tpl[i0:j0] + guardas + cambios_ps(filas) + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›']
assert not bad, set(bad)
open(R + 'aplicar-orden-mapa-panel.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
open('/tmp/claude-0/-home-user-Murray/459a989e-0585-521a-8ee1-3a385ef7024a/scratchpad/filas_mapa.json', 'w', encoding='utf-8').write(__import__('json').dumps(filas))
print('ok', len(total))
