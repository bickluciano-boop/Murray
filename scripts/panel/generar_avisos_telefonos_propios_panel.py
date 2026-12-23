# Genera scripts/aplicar-avisos-telefonos-propios-panel.ps1 (panel: src\index.ts + src\panel-mapa.txt, sin build de la app).
# Pedido de Luciano (23/12/2026): los avisos "avisame cuando llegue o salga" tienen que poder armarse tambien sobre los telefonos de SU propia cuenta
# (el telefono de su papa, de sus hijos...): "una vez que estan enlazados, ya estas confirmando que das permiso". Hoy solo existen para personas de la familia.
# Diseno (sin tabla nueva): el aviso sobre un telefono propio se guarda con person_id = "telefono:<id del dispositivo>", target_email = el mismo correo de quien lo arma.
#  - familyAlertTarget acepta "telefono:<id>" si ese dispositivo es de la cuenta y esta aprobado.
#  - remoteFamilyAlerts: el estado inicial sale de la ultima ubicacion de ESE telefono (no de la del principal).
#  - familyAlertsCheck: el aviso "telefono:" se evalua solo con la ubicacion de ESE telefono (los de personas siguen usando solo el principal); no pasa por la familia ni por la pausa;
#    el aviso le llega a los demas telefonos de la cuenta (no al vigilado; si la cuenta tiene un solo telefono, a ese).
#  - nativeFamilyRegions: cada telefono vigila los circulos de los avisos armados sobre el (el principal, ademas, los de personas, como antes).
#  - Mapa: el boton "Avisarme cuando ... llegue o salga" tambien sale en las tarjetas de telefonos propios.
# Las anclas de index.ts salen de las lineas REALES de su archivo (lecturas de solo lectura del 23/12/2026: remoteFamilyAlerts/familyAlertsCheck lineas 3629-3714 y familyAlertTarget/nativeFamilyRegions 3496-3568).
# El mapa de base es el mapa real ya publicado hoy (huella 6af553ed..., la que verifico su instalador): scripts/panel/base/panel-mapa-23dic2026-avisos-aplicado.txt.
import hashlib, re, sys
R = '/home/user/Murray/scripts/'
BASE = R + 'panel/base/panel-mapa-23dic2026-avisos-aplicado.txt'
S = sys.argv[1] if len(sys.argv) > 1 else '/tmp/claude-0/s/092372379761/scratchpad/telefonos/'
SUF = '.bak-23dic2026-telefonos'
tpl = open(R + 'aplicar-mapa-tiempos-foto-panel.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
base = open(BASE, encoding='utf-8').read().replace('\r\n', '\n')


def psq(s):
    return "'" + s.replace("'", "''") + "'"


def sha(t):
    return hashlib.sha256(t.replace('\r\n', '\n').encode('utf-8')).hexdigest()


filas = []
FI = 'src\\index.ts'
FM = 'src\\panel-mapa.txt'

# ---------------- Servidor (src\index.ts) ----------------
# 1) familyAlertTarget: rama nueva para "telefono:<id>"
A = r'''async function familyAlertTarget(env: Env, viewer: string, personId: string) {
  const persona = (await familyPeopleFor(env, viewer)).find((p) => p.id === personId);'''
B = r'''async function familyAlertTarget(env: Env, viewer: string, personId: string) {
  // 23/12/2026 (pedido de Luciano): tambien se puede armar un aviso sobre un telefono de la misma cuenta ("telefono:<id>").
  // Aviso sobre un telefono de la misma cuenta: estar en la cuenta ya es el permiso, no se le pide ni se le avisa nada.
  if (personId.startsWith("telefono:")) {
    const telefono = await env.DB.prepare("SELECT id,name FROM devices WHERE id=? AND owner_email=? AND approval_status='approved'").bind(personId.slice("telefono:".length), viewer).first<{ id: string; name: string | null }>();
    if (!telefono) return null;
    return { email: viewer, name: String(telefono.name || "Tel\u00e9fono"), deviceId: telefono.id as string | null };
  }
  const persona = (await familyPeopleFor(env, viewer)).find((p) => p.id === personId);'''
filas.append((FI, 'familyAlertTarget: acepta telefonos de la cuenta', A, B))

# 2) familyAlertTarget: las personas devuelven deviceId nulo (mismo tipo)
A = r'''  if (!email || email === viewer) return null;
  return { email, name: String(persona.name) };'''
B = r'''  if (!email || email === viewer) return null;
  return { email, name: String(persona.name), deviceId: null as string | null };'''
filas.append((FI, 'familyAlertTarget: personas con deviceId nulo', A, B))

# 3) remoteFamilyAlerts: estado inicial con la ubicacion de ese telefono
A = r'''  let inside: number | null = null;
  try {
    const loc = dispositivo?.loc ? JSON.parse(dispositivo.loc) as Record<string, unknown> : null;'''
B = r'''  let inside: number | null = null;
  // Aviso sobre un telefono de la cuenta: se parte de la ultima ubicacion de ESE telefono (no de la del principal).
  const dispositivoPropio = target.deviceId
    ? await env.DB.prepare("SELECT last_location_json AS loc FROM devices WHERE id=? AND owner_email=?").bind(target.deviceId, email).first<{ loc: string | null }>()
    : null;
  try {
    const fuente = target.deviceId ? dispositivoPropio : dispositivo;
    const loc = fuente?.loc ? JSON.parse(fuente.loc) as Record<string, unknown> : null;'''
filas.append((FI, 'remoteFamilyAlerts: estado inicial con la ubicacion de ese telefono', A, B))

# 4) familyAlertsCheck: que avisos se evaluan con este dispositivo
A = r'''  if (principal?.id !== deviceId) return;
  const ahora = Date.now();
  // Con la ubicacion en pausa (adultos y amigos pueden) no se avisa nada.
  const pausa = await env.DB.prepare("SELECT 1 AS p FROM family_members WHERE member_email=? AND status='activo' AND paused_until IS NOT NULL AND paused_until>? LIMIT 1")
    .bind(device.email, new Date(ahora).toISOString()).first<{ p: number }>();
  if (pausa) return;
  for (const aviso of avisos.results) {'''
B = r'''  // 23/12/2026: los avisos sobre un telefono de la cuenta ("telefono:<id>") cuentan con la ubicacion de ESE telefono; los de personas, con la del principal de la cuenta (como antes).
  const esPrincipal = principal?.id === deviceId;
  const aEvaluar = avisos.results.filter((a) => (a.personId.startsWith("telefono:") ? a.personId === `telefono:${deviceId}` : esPrincipal));
  if (!aEvaluar.length) return;
  const ahora = Date.now();
  // Con la ubicacion en pausa (adultos y amigos pueden) no se avisa nada sobre personas.
  const pausa = await env.DB.prepare("SELECT 1 AS p FROM family_members WHERE member_email=? AND status='activo' AND paused_until IS NOT NULL AND paused_until>? LIMIT 1")
    .bind(device.email, new Date(ahora).toISOString()).first<{ p: number }>();
  const enPausa = Boolean(pausa);
  for (const aviso of aEvaluar) {
    if (enPausa && !aviso.personId.startsWith("telefono:")) continue;'''
filas.append((FI, 'familyAlertsCheck: que avisos cuentan con este telefono', A, B))

# 5) familyAlertsCheck: un telefono de la cuenta no tiene "familia" que revisar
A = r'''    // Si la persona ya no esta en la familia de quien armo el aviso (salio o la quitaron), el aviso se borra.
    const personaDelAviso = (await familyPeopleFor(env, aviso.watcherEmail)).find((p) => p.id === aviso.personId);
    if (!personaDelAviso) { await env.DB.prepare("DELETE FROM family_alerts WHERE id=?").bind(aviso.id).run(); continue; }
    if (personaDelAviso.locCut) continue;'''
B = r'''    // Si la persona ya no esta en la familia de quien armo el aviso (salio o la quitaron), el aviso se borra.
    // Aviso sobre un telefono de la misma cuenta: no hay familia que revisar (el telefono esta aprobado en la cuenta, se comprobo arriba).
    const esTelefono = aviso.personId.startsWith("telefono:");
    const personaDelAviso = esTelefono ? null : (await familyPeopleFor(env, aviso.watcherEmail)).find((p) => p.id === aviso.personId);
    if (!esTelefono && !personaDelAviso) { await env.DB.prepare("DELETE FROM family_alerts WHERE id=?").bind(aviso.id).run(); continue; }
    if (personaDelAviso?.locCut) continue;'''
filas.append((FI, 'familyAlertsCheck: telefonos de la cuenta sin revision de familia', A, B))

# 6) familyAlertsCheck: el aviso no le llega al telefono vigilado
A = r'''    for (const token of await pushTokensOf(env, aviso.watcherEmail)) await sendExpoNoticeLogged(env, token, "Ojo Guard", texto, "aviso de lugar").catch(() => false);'''
B = r'''    // Si el aviso es sobre un telefono de la cuenta, NO le llega a ese telefono (es el vigilado); si la cuenta tiene uno solo, le llega igual.
    const tokensAviso = await pushTokensOf(env, aviso.watcherEmail);
    const tokenVigilado = esTelefono ? ((await env.DB.prepare("SELECT push_token AS t FROM devices WHERE id=?").bind(deviceId).first<{ t: string | null }>())?.t ?? null) : null;
    const destinos = tokensAviso.filter((t) => t !== tokenVigilado);
    for (const token of destinos.length ? destinos : tokensAviso) await sendExpoNoticeLogged(env, token, "Ojo Guard", texto, "aviso de lugar").catch(() => false);'''
filas.append((FI, 'familyAlertsCheck: el aviso no va al telefono vigilado', A, B))

# 7) nativeFamilyRegions: cada telefono vigila los circulos de los avisos armados sobre el
A = r'''  if (principal?.id !== deviceId) return json({ regions: [] });
  const avisos = await env.DB.prepare("SELECT id,latitude,longitude,radius FROM family_alerts WHERE target_email=? ORDER BY created_at LIMIT 40")
    .bind(device.email).all<{ id: string; latitude: number; longitude: number; radius: number }>();'''
B = r'''  // 23/12/2026: el telefono principal vigila los avisos sobre personas; cualquier telefono de la cuenta vigila los avisos que se armaron sobre el.
  const esPrincipal = principal?.id === deviceId;
  const avisos = await env.DB.prepare("SELECT id,latitude,longitude,radius FROM family_alerts WHERE target_email=? AND (person_id=? OR (?=1 AND person_id NOT LIKE 'telefono:%')) ORDER BY created_at LIMIT 40")
    .bind(device.email, `telefono:${deviceId}`, esPrincipal ? 1 : 0).all<{ id: string; latitude: number; longitude: number; radius: number }>();'''
filas.append((FI, 'nativeFamilyRegions: circulos de los avisos sobre este telefono', A, B))

# ---------------- Mapa (src\panel-mapa.txt) ----------------
A = r'''const avisosDe = (equipo) => (equipo?.tipo === "persona" ? estado.alertas.filter((a) => a.personId === equipo.idFamilia) : []);'''
B = r'''// Con que id guarda el servidor los avisos: las personas de la familia por su id, los teléfonos de tu cuenta como "telefono:<id>".
const idDeAviso = (equipo) => (equipo?.tipo === "persona" ? equipo.idFamilia : equipo?.tipo === "telefono" ? `telefono:${equipo.id}` : "");
const avisosDe = (equipo) => { const id = idDeAviso(equipo); return id ? estado.alertas.filter((a) => a.personId === id) : []; };'''
filas.append((FM, 'mapa: id de los avisos (personas y telefonos propios)', A, B))

A = r'''  if (!equipo || equipo.tipo !== "persona") return;
  estado.dialogo = {
    paso: "aviso-nuevo", personaId: equipo.idFamilia,'''
B = r'''  const idAviso = idDeAviso(equipo);
  if (!idAviso) return;
  estado.dialogo = {
    paso: "aviso-nuevo", personaId: idAviso,'''
filas.append((FM, 'mapa: abrir el cuadro de avisos tambien para telefonos propios', A, B))

A = r'''${e.tipo === "persona" ? htmlAvisos(e) : ""}'''
B = r'''${e.tipo === "persona" || e.tipo === "telefono" ? htmlAvisos(e) : ""}'''
filas.append((FM, 'mapa: boton de avisos en la tarjeta de la app', A, B))

A = r'''${elegido.tipo === "persona" ? htmlAvisos(elegido) : ""}'''
B = r'''${elegido.tipo === "persona" || elegido.tipo === "telefono" ? htmlAvisos(elegido) : ""}'''
filas.append((FM, 'mapa: boton de avisos en la tarjeta del panel', A, B))

A = r'''No puedes armar este aviso: esa persona ya no está en tu familia, o entraste con el acceso de emergencia.'''
B = r'''No puedes armar este aviso: esa persona ya no está en tu familia (o ese teléfono ya no es de tu cuenta), o entraste con el acceso de emergencia.'''
filas.append((FM, 'mapa: mensaje de aviso no permitido', A, B))

# ---- probar sobre la copia del mapa ----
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
import os
os.makedirs(S, exist_ok=True)
open(S + 'nuevo-mapa.js', 'w', encoding='utf-8', newline='').write(t)
open(S + 'base-mapa.js', 'w', encoding='utf-8', newline='').write(base)
HB, HF = sha(base), sha(t)

cambios = "$cambios = @(\n" + ',\n'.join("    @(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
cabeza = '''# aplicar-avisos-telefonos-propios-panel.ps1 - Ojo Guard MS (panel, sin build de la app): los avisos de llegada o salida tambien se pueden armar sobre los telefonos de TU cuenta.
# Pedido de Luciano (23/12/2026): "si mi cuenta tiene hijos o mi papa adentro, tiene que pasar lo mismo; una vez que estan enlazados, ya estas confirmando que das permiso".
# Estar en la cuenta ya es el permiso: no se le manda nada al telefono al armar el aviso, y cuando llega o sale el aviso le llega a los DEMAS telefonos de la cuenta (no al vigilado; si hay uno solo, a ese).
# Cambia SOLO src\\index.ts y src\\panel-mapa.txt (respaldo .bak-23dic2026-telefonos). Sin tabla nueva en la base de datos. Va en la carpeta del PANEL (la que tiene wrangler.toml).
# Antes de tocar nada comprueba que el mapa es la version probada; despues comprueba la sintaxis con node y la huella final, y publica con wrangler deploy.
# Para volver atras: copiar src\\index.ts.bak-23dic2026-telefonos sobre src\\index.ts y src\\panel-mapa.txt.bak-23dic2026-telefonos sobre src\\panel-mapa.txt, y correr npx.cmd wrangler deploy.
'''
i = tpl.index('$ErrorActionPreference')
k = tpl.index('$huellaBase = ')
motor_ini = tpl[i:k] + '$huellaBase = "%s"\n$huellaFinal = "%s"\n\n' % (HB, HF)
guardas = '''if (-not (Test-Path (Join-Path $raiz "wrangler.toml"))) { Mal "Abri PowerShell en la carpeta del PANEL (la que tiene wrangler.toml), no la de la app."; return }
Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "src\\panel-mapa.txt"))) { Mal "No encuentro src\\panel-mapa.txt en esta carpeta."; return }
if (-not (Test-Path (Join-Path $raiz "src\\index.ts"))) { Mal "No encuentro src\\index.ts en esta carpeta."; return }
$mapaTexto = (Leer (Join-Path $raiz "src\\panel-mapa.txt")).texto
$indexTexto = (Leer (Join-Path $raiz "src\\index.ts")).texto
if (((Contar $mapaTexto 'const idDeAviso = ') -ne 0) -or ((Contar $indexTexto 'Aviso sobre un telefono de la misma cuenta') -ne 0)) { Avi "Esto ya estaba aplicado (todo o en parte). No toco nada."; return }
if ((ShaTexto $mapaTexto) -ne $huellaBase) { Mal ("El mapa de esta carpeta no es la version que probe (largo " + $mapaTexto.Length + "). No toco nada. Mandame esta pantalla."); return }
Ok "El mapa es la version que probe"
'''
cola = tpl[tpl.index('$descargas = @()'):].replace('.bak-21dic2026-tiemposfoto', SUF)
NUEVO_FIN = ('Ok "LISTO: los avisos de llegada o salida ya se pueden armar tambien sobre los telefonos de tu cuenta (panel publicado). En la app, cerra y abri el mapa para verlo."\n'
              'Write-Host "Si hiciera falta volver atras: copiar los dos archivos .bak-23dic2026-telefonos sobre src\\index.ts y src\\panel-mapa.txt y correr npx.cmd wrangler deploy." -ForegroundColor Yellow\n')
cola = re.sub(r'Ok "LISTO: mapa publicado[^\n]*"\n', lambda m: NUEVO_FIN, cola)
assert SUF in cola and 'wrangler deploy' in cola and 'tiemposfoto' not in cola and 'foto pedida' not in cola, 'plantilla'
assert 'huella final igual a la que probe' in cola and 'node --check' in cola
total = cabeza + motor_ini + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—‹›✓']
assert not bad, set(bad)
open(S + 'aplicar-avisos-telefonos-propios-panel.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
open(S + 'huellas.txt', 'w').write('base %s\nfinal %s\nlargo base %d final %d\n' % (HB, HF, len(base), len(t)))
print('ok', len(filas), 'filas; ps1', len(total), 'base', HB[:12], 'final', HF[:12], len(base), '->', len(t))
