# Genera scripts/aplicar-aviso-lugar-sin-aviso-persona-panel.ps1 (panel: src\index.ts + src\panel-mapa.txt, sin build de la app).
# Pedido de Luciano (23/12/2026): "cuando pongo avisame cuando llegue mi hija a casa, que me llegue el aviso a mi, pero a ella NO le tiene que llegar un aviso de pedido;
# solo ella autoriza una sola vez que yo pueda verla y con eso alcanza. Solo mandamos la notificacion de segundo plano para que se despierte." Y: "dónde se configura el radio: ¿cuántos metros antes?".
#  1) src\index.ts (remoteFamilyAlerts): al armar un aviso de llegada/salida YA NO se le manda ningun aviso a la persona vigilada (antes: "<nombre> va a recibir un aviso cuando llegues a ...", con sonido).
#     El aviso cuando dispara (familyAlertsCheck) no cambia: le llega solo a quien lo armo.
#  2) src\panel-mapa.txt: el cartel "¿Qué tan grande?" pasa a "¿Cuántos metros alrededor del lugar?" con una linea que explica el circulo, y el texto de abajo
#     ("Cuando lo guardes, X recibe una notificación... Nada queda oculto.") deja de decir algo que ya no es cierto. Tambien se corrige el comentario viejo del codigo.
# Las anclas de index.ts salen de las lineas REALES de su archivo (lectura de solo lectura que pego el 23/12/2026, lineas 3629-3669). El mapa real de Luciano es la copia real del 21/12
# (scripts/panel/base/panel-mapa-real-21dic2026.txt) + el instalador aplicar-mapa-tiempos-foto-panel.ps1 ya publicado; se reconstruyo y sus numeros de linea coinciden exactamente con los
# de la lectura real (1834, 1839, 2042, 2092). El instalador comprueba la huella del mapa antes de tocar nada.
import hashlib, re, sys
R = '/home/user/Murray/scripts/'
BASE = R + 'panel/base/panel-mapa-23dic2026-reconstruido.txt'
S = sys.argv[1] if len(sys.argv) > 1 else '/tmp/claude-0/s/092372379761/scratchpad/avisos/'
SUF = '.bak-23dic2026-avisos'
tpl = open(R + 'aplicar-mapa-tiempos-foto-panel.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
base = open(BASE, encoding='utf-8').read().replace('\r\n', '\n')


def psq(s):
    return "'" + s.replace("'", "''") + "'"


def sha(t):
    return hashlib.sha256(t.replace('\r\n', '\n').encode('utf-8')).hexdigest()


filas = []
FI = 'src\\index.ts'
FM = 'src\\panel-mapa.txt'

# 1) Servidor: al armar el aviso no se le manda nada a la persona (4 lineas reales 3664-3667, sin el salto final)
A_I = '''  // La persona se entera de que le pusieron un aviso (como en Buscar).
  const comoMeVe = await familyNameSeenBy(env, email, target.email);
  const texto = `${comoMeVe} va a recibir un aviso cuando ${onArrive ? "llegues a" : "salgas de"} ${name}.`;
  for (const token of await pushTokensOf(env, target.email)) await sendExpoNotice(token, "Ojo Guard", texto).catch(() => false);'''
B_I = '''  // 23/12/2026 (pedido de Luciano): al armar un aviso de lugar NO se le manda nada a la persona. Ella da su permiso una sola vez y no recibe un aviso por cada pedido.
  // El aviso de llegada o salida le llega solo a quien lo armo (ver familyAlertsCheck).'''
filas.append((FI, 'armar un aviso de lugar: ya no se le manda nada a la persona', A_I, B_I))

# 2) Mapa: cartel del radio, mas claro
A_M1 = '<p class="ogm-dlg-sub">¿Qué tan grande?</p>'
B_M1 = '''<p class="ogm-dlg-sub">¿Cuántos metros alrededor del lugar?</p>
      <p class="ogm-dlg-txt" style="margin-bottom:8px">Es el círculo alrededor del lugar: el aviso sale cuando la persona entra en él (llegue a) o se aleja de él (salga de).</p>'''
filas.append((FM, 'cuadro de avisos: cartel del radio en metros', A_M1, B_M1))

# 3) Mapa: el texto de abajo ya no promete un aviso a la persona
A_M2 = '<p class="ogm-dlg-txt">Cuando lo guardes, ${esc(d.persona)} recibe una notificación en su teléfono avisándole que vas a recibir este aviso. Nada queda oculto.</p>'
B_M2 = '<p class="ogm-dlg-txt">No se le manda nada a ${esc(d.persona)} al guardar este aviso. Cuando ${d.llegue ? "llegue" : "salga"}, el aviso te llega solo a vos.</p>'
filas.append((FM, 'cuadro de avisos: ya no se le avisa a la persona', A_M2, B_M2))

# 4) Mapa: comentario viejo del codigo
A_M3 = '''// "avísame cuando llegue / salga de tal lugar". El aviso te llega a ti, y esa persona se entera
// de que lo armaste (ver familyAlertsCheck y remoteFamilyAlerts en src/index.ts).'''
B_M3 = '''// "avísame cuando llegue / salga de tal lugar". El aviso te llega solo a ti: a esa persona no se le manda nada
// al armarlo (decision de Luciano, 23/12/2026; ver familyAlertsCheck y remoteFamilyAlerts en src/index.ts).'''
filas.append((FM, 'comentario del codigo de avisos', A_M3, B_M3))

# ---- probar sobre la copia reconstruida del mapa ----
t = base
for f in filas:
    if f[0] != FM:
        continue
    assert t.count(f[2]) == 1, (f[1], t.count(f[2]))
    assert f[2] != f[3]
    t = t.replace(f[2], f[3])
spans = sorted((base.index(f[2]), base.index(f[2]) + len(f[2])) for f in filas if f[0] == FM)
for a, b in zip(spans, spans[1:]):
    assert a[1] <= b[0], ('solape', a, b)
open(S + 'nuevo-mapa.js', 'w', encoding='utf-8', newline='').write(t)
open(S + 'base-mapa.js', 'w', encoding='utf-8', newline='').write(base)
HB, HF = sha(base), sha(t)

cambios = "$cambios = @(\n" + ',\n'.join("    @(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
cabeza = '''# aplicar-aviso-lugar-sin-aviso-persona-panel.ps1 - Ojo Guard MS (panel, sin build de la app): al armar un aviso de llegada o salida ya no se le manda ningun aviso a la persona.
# Pedido de Luciano (23/12/2026): "a ella no le tiene que llegar un aviso de pedido; solo ella autoriza una sola vez que yo pueda verla y con eso alcanza". El aviso cuando llega o sale le llega solo a quien lo armo (no cambia).
# Tambien: el cartel del radio dice "Cuantos metros alrededor del lugar?" con una linea que explica el circulo, y el texto de abajo del cuadro ya no promete un aviso a la persona.
# NO cambian: Ubicar ahora (ya dice Actualizando app), Hacer sonar, Foto y audio, Modo perdido, SOS ni el aviso "miro tu recorrido" (ese sigue siendo una opcion que decide el adulto).
# Cambia SOLO src\\index.ts y src\\panel-mapa.txt (respaldo .bak-23dic2026-avisos). Va en la carpeta del PANEL (la que tiene wrangler.toml). Antes de tocar nada comprueba que el mapa es la version probada; despues comprueba la sintaxis con node y la huella final. Al final publica el panel solo (produccion).
# Para volver atras: copiar src\\index.ts.bak-23dic2026-avisos sobre src\\index.ts y src\\panel-mapa.txt.bak-23dic2026-avisos sobre src\\panel-mapa.txt, y correr npx.cmd wrangler deploy.
'''
i = tpl.index('$ErrorActionPreference')
k = tpl.index('$huellaBase = ')
j = tpl.index('if (-not (Test-Path (Join-Path $raiz "wrangler.toml")))')
motor_ini = tpl[i:k] + '$huellaBase = "%s"\n$huellaFinal = "%s"\n\n' % (HB, HF)
guardas = '''if (-not (Test-Path (Join-Path $raiz "wrangler.toml"))) { Mal "Abri PowerShell en la carpeta del PANEL (la que tiene wrangler.toml), no la de la app."; return }
Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "src\\panel-mapa.txt"))) { Mal "No encuentro src\\panel-mapa.txt en esta carpeta."; return }
if (-not (Test-Path (Join-Path $raiz "src\\index.ts"))) { Mal "No encuentro src\\index.ts en esta carpeta."; return }
$mapaTexto = (Leer (Join-Path $raiz "src\\panel-mapa.txt")).texto
$indexTexto = (Leer (Join-Path $raiz "src\\index.ts")).texto
if (((Contar $mapaTexto 'Cuántos metros alrededor del lugar') -ne 0) -or ((Contar $indexTexto 'al armar un aviso de lugar NO se le manda nada') -ne 0)) { Avi "Esto ya estaba aplicado (todo o en parte). No toco nada."; return }
if ((ShaTexto $mapaTexto) -ne $huellaBase) { Mal ("El mapa de esta carpeta no es la version que probe (largo " + $mapaTexto.Length + "). No toco nada. Mandame esta pantalla."); return }
Ok "El mapa es la version que probe"
'''
cola = tpl[tpl.index('$descargas = @()'):].replace('.bak-21dic2026-tiemposfoto', SUF)
NUEVO_FIN = ('Ok "LISTO: al armar un aviso de llegada o salida ya no se le manda nada a la persona, y el cartel del radio dice cuantos metros alrededor del lugar (panel publicado). En la app, cerra y abri el mapa para verlo."\n'
              'Write-Host "Si hiciera falta volver atras: copiar los dos archivos .bak-23dic2026-avisos sobre src\\index.ts y src\\panel-mapa.txt y correr npx.cmd wrangler deploy." -ForegroundColor Yellow\n')
cola = re.sub(r'Ok "LISTO: mapa publicado[^\n]*"\n', lambda m: NUEVO_FIN, cola)
assert SUF in cola and 'wrangler deploy' in cola and 'tiemposfoto' not in cola and 'foto pedida' not in cola, 'plantilla'
verif_mapa = 'huella final igual a la que probe'
assert verif_mapa in cola and 'node --check' in cola
total = cabeza + motor_ini + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—‹›✓']
assert not bad, set(bad)
open(S + 'aplicar-aviso-lugar-sin-aviso-persona-panel.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
open(S + 'huellas.txt', 'w').write('base %s\nfinal %s\nlargo base %d final %d\n' % (HB, HF, len(base), len(t)))
print('ok', len(filas), 'filas; ps1', len(total), 'base', HB[:12], 'final', HF[:12], len(base), '->', len(t))
