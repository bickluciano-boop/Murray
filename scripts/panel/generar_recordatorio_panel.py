# Genera scripts/aplicar-recordatorio-panel.ps1: UN mail de bienvenida y ayuda por equipo que se registro hace mas de 24 h y todavia no mando ubicacion (configuracion a medias).
# Luciano (11/12/2026): "automatico, mientras detecte bien el paso en el que esta y le falta" + "tambien se le puede poner bienvenida a Ojo Guard".
# Dice QUE falta (ubicacion, notificaciones, verificacion sin hacer). NO sabe en que pantalla quedo: la app no manda ese dato al panel (haria falta una version nueva de la app).
# Reglas: equipos primarios aprobados, creados hace entre 24 h y 14 dias (no toca equipos viejos), sin ubicacion nunca, sin otro equipo del mismo correo con ubicacion, correo que no este en CLIENTES_EMAILS (pruebas propias),
# solo de 9 a 20 h de Argentina, maximo 5 por vuelta, una sola vez por equipo (tabla recordatorios_equipo), responde a SUPPORT_EMAIL. Corre en la vuelta de cada 15 minutos.
import re
R = '/home/user/Murray/scripts/'
tpl = open(R + 'aplicar-bajar-panel.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
SUF = '.bak-11dic2026-recordatorio'
def psq(s):
    return "'" + s.replace("'", "''") + "'"

FUNCIONES = r'''/** Recordatorio de configuracion: UN mail de bienvenida y ayuda por equipo que se registro hace mas de 24 h y nunca mando ubicacion. Dice que falta; no sabe en que pantalla quedo la persona. */
async function recordatoriosTabla(env: Env) {
  await env.DB.prepare("CREATE TABLE IF NOT EXISTS recordatorios_equipo (device_id TEXT PRIMARY KEY, enviado_at TEXT NOT NULL, motivo TEXT NOT NULL)").run();
}
function recordatorioHtml(sinPush: boolean, sinVerificar: boolean) {
  const extra =
    (sinPush ? "<li>Acept&aacute; las notificaciones cuando la app las pida.</li>" : "") +
    (sinVerificar ? "<li>Si la verificaci&oacute;n de identidad no te sali&oacute;, toc&aacute; <b>Seguir sin verificar</b>: pod&eacute;s usar la app igual y volver a probarla otro d&iacute;a.</li>" : "");
  return '<div style="font-family:Arial,sans-serif;max-width:560px;margin:auto;padding:24px;color:#1b1d21;line-height:1.55"><h2 style="font-weight:600">Te damos la bienvenida a Ojo Guard</h2>' +
    "<p>Vimos que instalaste la app, pero la configuraci&oacute;n qued&oacute; a mitad de camino y tu tel&eacute;fono todav&iacute;a no comparte su ubicaci&oacute;n. Para terminarla:</p>" +
    "<ol><li>Abr&iacute; Ojo Guard.</li><li>Segu&iacute; los pasos hasta el final. Cuando pida permiso de ubicaci&oacute;n, aceptalo y eleg&iacute; la opci&oacute;n <b>Siempre</b> si te la ofrece.</li>" + extra + "</ol>" +
    "<p>Si algo no se entiende o te trab&oacute;, respond&eacute; a este mail y te ayudamos.</p>" +
    '<p style="color:#6b6f76;font-size:13px">Este es un &uacute;nico mensaje de ayuda: no te vamos a escribir de nuevo por esto.</p></div>';
}
async function recordatoriosEquipos(env: Env) {
  try {
    if (!env.RESEND_API_KEY || !env.MAIL_FROM) return;
    const hora = new Date(Date.now() - 3 * 3600 * 1000).getUTCHours();
    if (hora < 9 || hora >= 20) return;
    await recordatoriosTabla(env);
    await idTabla(env);
    const desde = new Date(Date.now() - 14 * 86400000).toISOString();
    const hasta = new Date(Date.now() - 24 * 3600 * 1000).toISOString();
    const propios = String(env.CLIENTES_EMAILS ?? "").split(",").map((x) => x.trim().toLowerCase()).filter(Boolean);
    const filas = await env.DB.prepare(
      "SELECT d.id AS id, d.owner_email AS email, d.push_token AS push, i.status AS idst FROM devices d LEFT JOIN identity_checks i ON i.email = d.owner_email LEFT JOIN recordatorios_equipo r ON r.device_id = d.id " +
      "WHERE d.device_role = 'primary' AND d.approval_status = 'approved' AND d.last_location_at IS NULL AND d.created_at >= ? AND d.created_at <= ? AND r.device_id IS NULL " +
      "AND NOT EXISTS (SELECT 1 FROM devices x WHERE x.owner_email = d.owner_email AND x.last_location_at IS NOT NULL) ORDER BY d.created_at LIMIT 5"
    ).bind(desde, hasta).all<{ id: string; email: string | null; push: string | null; idst: string | null }>();
    for (const f of filas.results ?? []) {
      const correo = String(f.email ?? "").trim();
      if (!correo || propios.includes(correo.toLowerCase())) continue;
      const motivo = "sin_ubicacion" + (f.push ? "" : ",sin_push") + (f.idst === "verificada" ? "" : ",sin_verificar");
      await env.DB.prepare("INSERT OR IGNORE INTO recordatorios_equipo (device_id, enviado_at, motivo) VALUES (?, ?, ?)").bind(f.id, new Date().toISOString(), motivo).run();
      let enviado = false;
      try {
        const r = await fetchCorreo("https://api.resend.com/emails", {
          method: "POST",
          headers: { authorization: `Bearer ${env.RESEND_API_KEY}`, "content-type": "application/json" },
          body: JSON.stringify({ from: env.MAIL_FROM, reply_to: env.SUPPORT_EMAIL, to: [correo], subject: "Te damos la bienvenida a Ojo Guard. Te falta un paso", html: recordatorioHtml(!f.push, f.idst !== "verificada") }),
        });
        enviado = r.ok;
      } catch (e) {
        enviado = false;
      }
      if (!enviado) await env.DB.prepare("DELETE FROM recordatorios_equipo WHERE device_id = ?").bind(f.id).run();
    }
  } catch (e) {
    console.log("recordatorios: no se pudo revisar");
  }
}
'''

filas = []
def cambio(rotulo, viejo, nuevo):
    filas.append(('src\\index.ts', rotulo, viejo, nuevo))
cambio('recordatorio de configuracion (funciones)',
 'async function apkDescarga(request: Request, env: Env) {',
 FUNCIONES + 'async function apkDescarga(request: Request, env: Env) {')
H = 'async scheduled(_controller: ScheduledController, env: Env, ctx: ExecutionContext) {\n'
cambio('recordatorio de configuracion (cada 15 minutos)', H,
 H + '    if (_controller.cron === "*/15 * * * *") ctx.waitUntil(recordatoriosEquipos(env));\n')

cambios = "$cambios = @(\n" + ',\n'.join("    @(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
if len(filas) == 1:
    cambios = cambios.replace("$cambios = @(\n    @(", "$cambios = @(\n    ,@(", 1)
cabeza = '''# aplicar-recordatorio-panel.ps1 - Ojo Guard MS: UN mail de bienvenida y ayuda por equipo que se registro hace mas de 24 h y todavia no mando ubicacion.
# Dice que falta (ubicacion, notificaciones, verificacion sin hacer); no sabe en que pantalla quedo. Una sola vez por equipo, de 9 a 20 h (Argentina), maximo 5 por vuelta, respuestas a soporte.
# No toca equipos de mas de 14 dias ni los correos de CLIENTES_EMAILS. Cambia SOLO src\\index.ts (respaldo .bak-11dic2026-recordatorio). Va en la carpeta del PANEL. Requiere aplicar-clientes-panel.ps1. Al final publica el panel solo.
'''
i = tpl.index('$ErrorActionPreference'); j = tpl.index('if (-not (Test-Path (Join-Path $raiz "wrangler.toml")))')
motor_ini = tpl[i:j]
guardas = '''if (-not (Test-Path (Join-Path $raiz "wrangler.toml"))) { Mal "Abri PowerShell en la carpeta del PANEL (la que tiene wrangler.toml), no la de la app."; return }
Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "src\\index.ts"))) { Mal "No encuentro src\\index.ts en esta carpeta."; return }
$indice = (Leer (Join-Path $raiz "src\\index.ts")).texto
if ((Contar $indice 'function recordatoriosEquipos') -ne 0) { Avi "Esto ya estaba aplicado. No toco nada."; return }
if ((Contar $indice 'async function fetchCorreo') -eq 0) { Mal "No encuentro fetchCorreo en el panel. No toco nada."; return }
if ((Contar $indice 'async function idTabla') -eq 0) { Mal "Falta aplicar primero la verificacion de identidad (idTabla). No toco nada."; return }
if ((Contar $indice 'CLIENTES_EMAILS') -eq 0) { Mal "Falta aplicar primero aplicar-clientes-panel.ps1. No toco nada."; return }
'''
cola = tpl[tpl.index('$descargas = @()'):].replace('.bak-bajar', SUF)
cola = re.sub(r'Ok "LISTO: ojoguard.app/bajar ya funciona."\n', 'Ok "LISTO: el recordatorio de configuracion ya esta activo (un mail por equipo, de 9 a 20 h)."\n', cola)
assert 'bak-bajar' not in cola and 'wrangler deploy' in cola and 'recordatorio de configuracion ya esta' in cola
total = cabeza + motor_ini + guardas + cambios + cola
assert not [c for c in total if ord(c) > 127]
open(R + 'aplicar-recordatorio-panel.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total), len(filas))
