# Genera scripts/aplicar-cuidado-canal-panel.ps1 (panel, pestana MAPA: src\index.ts). Mismo criterio que aplicar-orden-sin-respuesta-panel.ps1 (Dispositivos): no prometer que la orden se ejecuta sola.
# Luciano (19/11/2026): el panel decia "Ugarteche 3154" y su casa es Ugarteche 3157 (vereda de enfrente). En el Mapa, la tarjeta del equipo ahora dice "En Casa · Ugarteche 3157" (nombre del lugar guardado) cuando el equipo esta dentro del lugar
# (usa estado.lugares, ya cargado por el mapa) y no el numero de calle que adivina el sistema de direcciones. Fuera de un lugar guardado: la direccion como siempre. SOLO texto.
import re
R = '/home/user/Murray/scripts/'
tpl = open(R + 'aplicar-mapa-audio-android-panel.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
def psq(s):
    return "'" + s.replace("'", "''") + "'"
F = 'src\\index.ts'
# Lineas reales del panel de Luciano (src\\index.ts, 2803-2807, pegadas el 30/11/2026). cuidadoAvisar la usan 6 avisos: los que piden atencion (remedio sin confirmar, Buen dia sin contestar, sin senal) pasan al canal con sonido corto "ojo-medicamentos";
# los informativos ("ya confirmo", "ya contesto", bateria baja) siguen por el canal silencioso "ojo-familia-aviso".
A_1 = 'async function cuidadoAvisar(env: Env, de: string, texto: (nombre: string) => string, motivo: string) {'
B_1 = """/** Canal de Android del aviso a los referentes: los que piden atencion suenan corto (como los avisos de medicamentos); los que solo informan quedan silenciosos. */
function canalCuidado(motivo: string) {
  return motivo === "cuidado remedio" || motivo === "cuidado buen dia" || motivo === "cuidado sin senal" ? "ojo-medicamentos" : "ojo-familia-aviso";
}
""" + A_1
A_2 = 'texto(nombre), motivo, { channelId: "ojo-familia-aviso" }'
B_2 = 'texto(nombre), motivo, { channelId: canalCuidado(motivo) }'
filas = [(F, 'cuidado: funcion que elige el canal segun el tipo de aviso', A_1, B_1),
         (F, 'cuidado: cuidadoAvisar usa ese canal', A_2, B_2)]
def cambios_ps(fs):
    # con UN solo cambio hace falta la coma delante: @(@(a,b,c,d)) se aplana y $c[0] seria la primera letra de la ruta (error del 30/11/2026)
    return "$cambios = @(\n" + ',\n'.join(("    ," if len(fs) == 1 else "    ") + "@(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in fs) + "\n)\n"
i0 = tpl.index('$ErrorActionPreference'); j0 = tpl.index('if (-not (Test-Path (Join-Path $raiz "wrangler.toml")))')
cola = tpl[tpl.index('$descargas = @()'):].replace('.bak-audioandroid', '.bak-cuidadocanal')
cola = re.sub(r'foreach \(\$k in \$archivos\.Keys\) \{ Chk \(\$k \+ ": huella final"\).*\n', '', cola)
MENSAJE = 'LISTO: los avisos a los referentes que piden atencion (remedio sin confirmar, Buen dia sin contestar, sin senal) ahora suenan corto en Android; los que solo informan siguen silenciosos.'
cola = re.sub(r'Ok "LISTO: el panel quedo publicado\..*"\n', 'Ok "%s"\n' % MENSAJE, cola)
assert MENSAJE in cola
cabeza = '''# aplicar-cuidado-canal-panel.ps1 - Ojo Guard MS (servidor): los avisos a los referentes que piden atencion (remedio sin confirmar, Buen dia sin contestar, sin senal) salen por el canal con sonido corto "ojo-medicamentos" en vez del silencioso.
# Los que solo informan ("ya confirmo", "ya contesto", bateria baja) siguen silenciosos. Luciano (30/11/2026). Android: un canal ya creado no cambia de sonido; "ojo-medicamentos" ya existe en la app (build 206 o posterior); un telefono con app vieja usa el canal de respaldo del sistema. iPhone no cambia.
# Cambia SOLO src\\index.ts (respaldo .bak-cuidadocanal). Va en la carpeta del PANEL (la que tiene wrangler.toml). Al final publica el panel solo.
'''
guardas = '''if (-not (Test-Path (Join-Path $raiz "wrangler.toml"))) { Mal "Abri PowerShell en la carpeta del PANEL (la que tiene wrangler.toml), no la de la app."; return }
Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "src\\index.ts"))) { Mal "No encuentro src\\index.ts en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "src\\index.ts")).texto 'function canalCuidado') -ne 0) { Avi "Esto ya estaba aplicado. No toco nada."; return }
'''
total = cabeza + tpl[i0:j0] + guardas + cambios_ps(filas) + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›']
assert not bad, set(bad)
open(R + 'aplicar-cuidado-canal-panel.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
open('/tmp/claude-0/-home-user-Murray/459a989e-0585-521a-8ee1-3a385ef7024a/scratchpad/filas_mapa.json', 'w', encoding='utf-8').write(__import__('json').dumps(filas))
print('ok', len(total))
