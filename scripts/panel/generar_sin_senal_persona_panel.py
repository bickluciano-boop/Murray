# Genera scripts/aplicar-sin-senal-persona-panel.ps1 (panel, pestana MAPA: src\index.ts). Mismo criterio que aplicar-orden-sin-respuesta-panel.ps1 (Dispositivos): no prometer que la orden se ejecuta sola.
# Luciano (19/11/2026): el panel decia "Ugarteche 3154" y su casa es Ugarteche 3157 (vereda de enfrente). En el Mapa, la tarjeta del equipo ahora dice "En Casa · Ugarteche 3157" (nombre del lugar guardado) cuando el equipo esta dentro del lugar
# (usa estado.lugares, ya cargado por el mapa) y no el numero de calle que adivina el sistema de direcciones. Fuera de un lugar guardado: la direccion como siempre. SOLO texto.
import re
R = '/home/user/Murray/scripts/'
tpl = open(R + 'aplicar-mapa-audio-android-panel.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
def psq(s):
    return "'" + s.replace("'", "''") + "'"
F = 'src\\index.ts'
# Lineas reales del panel de Luciano (src\\index.ts, 2816-2867, pegadas el 30/11/2026). El estado del "sin senal" (e = cuidadoEstado) es POR CUENTA (correo), pero el chequeo recorre CADA telefono principal:
# con dos principales (uno callado y otro activo) el callado avisa, el activo borra silence_at, y en la vuelta siguiente (5 min) el callado vuelve a avisar. Ahora el "sin senal" usa la senal mas reciente de CUALQUIER principal de la persona.
A_0 = 'async function cuidadoCron(env: Env, ahoraMs = Date.now()) {'
B_0 = """/** La senal mas reciente de CUALQUIERA de los telefonos principales de la persona (mismo correo): el "sin senal" a la familia es sobre la persona, no sobre un telefono. Si uno solo da senal, la persona tiene senal. */
function cuidadoVistoPersona(equipos: Array<{ id: string; email: string; lastSeenAt: string | null }>, email: string) {
  const clave = String(email).trim().toLowerCase();
  let mejor = { ms: NaN, id: "" };
  for (const q of equipos) {
    if (String(q.email).trim().toLowerCase() !== clave) continue;
    const ms = q.lastSeenAt ? Date.parse(q.lastSeenAt) : NaN;
    if (Number.isFinite(ms) && (!Number.isFinite(mejor.ms) || ms > mejor.ms)) mejor = { ms, id: q.id };
  }
  return mejor;
}
""" + A_0
A_1 = 'if (calladoMin !== null) {\n          if (e.silence_at && Number.isFinite(visto) && visto > Date.parse(e.silence_at)) { e.silence_at = null; cambio = true; }'
B_1 = """const personaVista = cuidadoVistoPersona(equipos.results, eq.email), vistoPersona = personaVista.ms;
        const calladoPersonaMin = Number.isFinite(vistoPersona) ? (ahoraMs - vistoPersona) / 60_000 : null;
        if (calladoPersonaMin !== null) {
          if (e.silence_at && Number.isFinite(vistoPersona) && vistoPersona > Date.parse(e.silence_at)) { e.silence_at = null; cambio = true; }"""
A_2 = 'const despiertoMin = cuidadoMinutosDespierto(visto, ahoraMs, prefs.tz);'
B_2 = 'const despiertoMin = cuidadoMinutosDespierto(vistoPersona, ahoraMs, prefs.tz);'
A_3 = 'const lugar = await cuidadoLugarConocido(env, eq.id, eq.email);'
B_3 = 'const lugar = await cuidadoLugarConocido(env, personaVista.id || eq.id, eq.email);'
A_4 = 'const horas = Math.floor(calladoMin / 60), bat ='
B_4 = 'const horas = Math.floor((calladoPersonaMin ?? calladoMin) / 60), bat ='
filas = [(F, 'sin senal: funcion que busca la senal mas reciente de la persona', A_0, B_0),
         (F, 'sin senal: el estado y el silencio miran a la persona, no a un telefono', A_1, B_1),
         (F, 'sin senal: el reloj de silencio usa la senal de la persona', A_2, B_2),
         (F, 'sin senal: la ultima ubicacion es la del telefono visto mas recientemente', A_3, B_3),
         (F, 'sin senal: las horas de silencio son las de la persona', A_4, B_4)]
def cambios_ps(fs):
    # con UN solo cambio hace falta la coma delante: @(@(a,b,c,d)) se aplana y $c[0] seria la primera letra de la ruta (error del 30/11/2026)
    return "$cambios = @(\n" + ',\n'.join(("    ," if len(fs) == 1 else "    ") + "@(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in fs) + "\n)\n"
i0 = tpl.index('$ErrorActionPreference'); j0 = tpl.index('if (-not (Test-Path (Join-Path $raiz "wrangler.toml")))')
cola = tpl[tpl.index('$descargas = @()'):].replace('.bak-audioandroid', '.bak-sensenalpersona')
cola = re.sub(r'foreach \(\$k in \$archivos\.Keys\) \{ Chk \(\$k \+ ": huella final"\).*\n', '', cola)
MENSAJE = 'LISTO: el aviso de sin senal a la familia usa la senal mas reciente de cualquier telefono principal de la persona (se acabo el aviso repetido).'
cola = re.sub(r'Ok "LISTO: el panel quedo publicado\..*"\n', 'Ok "%s"\n' % MENSAJE, cola)
assert MENSAJE in cola
cabeza = '''# aplicar-sin-senal-persona-panel.ps1 - Ojo Guard MS (servidor): el aviso "No tenemos senal de X" a la familia usa la senal mas reciente de CUALQUIERA de los telefonos principales de la persona.
# Antes: con dos telefonos principales (uno callado y otro activo) el aviso podia repetirse cada 5 min (el activo borraba la marca de "ya avise"). Luciano (30/11/2026). NO cambia el aviso de "dejo de responder" por equipo ni la bateria. Requiere aplicar-cuidado-lugares-panel.ps1.
# Cambia SOLO src\\index.ts (respaldo .bak-sensenalpersona). Va en la carpeta del PANEL (la que tiene wrangler.toml). Al final publica el panel solo.
'''
guardas = '''if (-not (Test-Path (Join-Path $raiz "wrangler.toml"))) { Mal "Abri PowerShell en la carpeta del PANEL (la que tiene wrangler.toml), no la de la app."; return }
Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "src\\index.ts"))) { Mal "No encuentro src\\index.ts en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "src\\index.ts")).texto 'function cuidadoVistoPersona') -ne 0) { Avi "Esto ya estaba aplicado. No toco nada."; return }
if ((Contar (Leer (Join-Path $raiz "src\\index.ts")).texto 'cuidadoLugarConocido') -eq 0) { Mal "Falta aplicar primero aplicar-cuidado-lugares-panel.ps1."; return }
'''
total = cabeza + tpl[i0:j0] + guardas + cambios_ps(filas) + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›']
assert not bad, set(bad)
open(R + 'aplicar-sin-senal-persona-panel.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
open('/tmp/claude-0/-home-user-Murray/459a989e-0585-521a-8ee1-3a385ef7024a/scratchpad/filas_mapa.json', 'w', encoding='utf-8').write(__import__('json').dumps(filas))
print('ok', len(total))
