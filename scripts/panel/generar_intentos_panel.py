# Genera scripts/aplicar-intentos-panel.ps1 (panel, src\index.ts): nueva regla de intentos de la verificacion de identidad, en tandas de 3.
# Luciano (12/12/2026): 3 intentos seguidos; si los 3 salen mal, hay que esperar media hora; otros 3 y si salen mal, 24 horas; despues de las 24 horas, 3 intentos y otra vez 24 horas si salen mal.
# Reemplaza el tope de 5 por dia. Las fallas seguidas se cuentan en la columna `fails` y la espera en `locked_until` (se agregan solas). Una verificacion aprobada deja todo en cero. Si el registro oficial no contesta no se cobra ni cuenta.
import re
R = '/home/user/Murray/scripts/'
tpl = open(R + 'aplicar-bajar-panel.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
SUF = '.bak-12dic2026-intentos'
def psq(s):
    return "'" + s.replace("'", "''") + "'"

FUNCIONES = r'''/** Verificacion de identidad: espera tras la falla numero N (fallas seguidas). Tandas de 3: la 3.a falla espera 30 minutos; la 6.a y las siguientes (9, 12...) esperan 24 horas. */
function idBloqueo(fallas: number): number {
  if (fallas > 0 && fallas % 3 === 0) return fallas === 3 ? 30 : 24 * 60;
  return 0;
}
async function idBloqueoColumnas(env: Env) {
  const cols = await env.DB.prepare("PRAGMA table_info(identity_checks)").all<{ name: string }>();
  const nombres = new Set((cols.results ?? []).map((c) => c.name));
  if (!nombres.has("fails")) await env.DB.prepare("ALTER TABLE identity_checks ADD COLUMN fails INTEGER NOT NULL DEFAULT 0").run();
  if (!nombres.has("locked_until")) await env.DB.prepare("ALTER TABLE identity_checks ADD COLUMN locked_until TEXT").run();
}
'''
V_ANCLA_F = 'async function nativeIdentityVerify(request: Request, env: Env) {'

V_PREVIO = '''  const hoy = now().slice(0, 10);
  const previo = await env.DB.prepare("SELECT status, attempts, attempts_day AS day FROM identity_checks WHERE email=?")
    .bind(email).first<{ status: string; attempts: number; day: string | null }>();'''
N_PREVIO = '''  const hoy = now().slice(0, 10);
  await idBloqueoColumnas(env);
  const previo = await env.DB.prepare("SELECT status, attempts, attempts_day AS day, fails, locked_until FROM identity_checks WHERE email=?")
    .bind(email).first<{ status: string; attempts: number; day: string | null; fails: number | null; locked_until: string | null }>();'''

V_TOPE = '  if (intentos >= ID_INTENTOS_POR_DIA) return json({ error: "too_many_attempts" }, 429);\n'
N_TOPE = ('  // Tandas de 3 intentos: tras 3 fallas, 30 minutos; tras 6 (y cada 3 despues), 24 horas. Se ve en idBloqueo.\n'
          '  const fallas = previo?.fails ?? 0;\n'
          '  if (previo?.locked_until && Date.parse(previo.locked_until) > Date.now()) return json({ error: "wait_to_retry", retryAt: previo.locked_until }, 429);\n')

V_RESP = '''  return json({
    verified: verificada,
    outcome,
    retry: outcome === "BIOMETRIC_IMAGE_UNUSABLE" || outcome === "REGISTRY_UNAVAILABLE",
    attemptsLeft: Math.max(0, ID_INTENTOS_POR_DIA - nuevosIntentos),
  });'''
N_RESP = '''  const fallasNuevas = verificada ? 0 : outcome === "REGISTRY_UNAVAILABLE" ? fallas : fallas + 1;
  const minutosEspera = verificada || outcome === "REGISTRY_UNAVAILABLE" ? 0 : idBloqueo(fallasNuevas);
  const bloqueoHasta = minutosEspera > 0 ? new Date(Date.now() + minutosEspera * 60_000).toISOString() : null;
  await env.DB.prepare("UPDATE identity_checks SET fails=?, locked_until=? WHERE email=?").bind(fallasNuevas, bloqueoHasta, email).run();
  return json({
    verified: verificada,
    outcome,
    retry: outcome === "BIOMETRIC_IMAGE_UNUSABLE" || outcome === "REGISTRY_UNAVAILABLE",
    attemptsLeft: bloqueoHasta ? 0 : 3 - (fallasNuevas % 3),
    retryAt: bloqueoHasta,
  });'''

V_ST = '  return json({ verified: fila?.status === "verificada", status: fila?.status ?? "sin_verificar", outcome: fila?.outcome ?? null, verifiedAt: fila?.verifiedAt ?? null });'
N_ST = '''  await idBloqueoColumnas(env);
  const bloqueo = await env.DB.prepare("SELECT locked_until AS hasta FROM identity_checks WHERE email=?").bind(email).first<{ hasta: string | null }>();
  const lockedUntil = bloqueo?.hasta && Date.parse(bloqueo.hasta) > Date.now() ? bloqueo.hasta : null;
  return json({ verified: fila?.status === "verificada", status: fila?.status ?? "sin_verificar", outcome: fila?.outcome ?? null, verifiedAt: fila?.verifiedAt ?? null, lockedUntil });'''

filas = [
    ('src\\index.ts', 'identidad: funciones de la espera entre intentos', V_ANCLA_F, FUNCIONES + V_ANCLA_F),
    ('src\\index.ts', 'identidad: lee fallas y espera guardadas', V_PREVIO, N_PREVIO),
    ('src\\index.ts', 'identidad: frena si hay que esperar (reemplaza el tope diario)', V_TOPE, N_TOPE),
    ('src\\index.ts', 'identidad: cuenta la falla y guarda la espera', V_RESP, N_RESP),
    ('src\\index.ts', 'identidad: el estado dice hasta cuando hay que esperar', V_ST, N_ST),
]
cambios = "$cambios = @(\n" + ',\n'.join("    @(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
cabeza = '''# aplicar-intentos-panel.ps1 - Ojo Guard MS: intentos de la verificacion de identidad en tandas de 3 (3 intentos; si fallan, 30 minutos; otros 3; si fallan, 24 horas; despues 3 por dia). Reemplaza el tope de 5 por dia.
# El estado de la verificacion ahora trae `lockedUntil`, y verificar devuelve `retryAt` o el error `wait_to_retry` con la hora hasta la que hay que esperar. Cambia SOLO src\\index.ts (respaldo .bak-12dic2026-intentos). Va en la carpeta del PANEL.
# Requiere aplicar-identidad-didit-panel.ps1. Al final publica el panel solo.
'''
i = tpl.index('$ErrorActionPreference'); j = tpl.index('if (-not (Test-Path (Join-Path $raiz "wrangler.toml")))')
motor_ini = tpl[i:j]
guardas = '''if (-not (Test-Path (Join-Path $raiz "wrangler.toml"))) { Mal "Abri PowerShell en la carpeta del PANEL (la que tiene wrangler.toml), no la de la app."; return }
Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "src\\index.ts"))) { Mal "No encuentro src\\index.ts en esta carpeta."; return }
$indice = (Leer (Join-Path $raiz "src\\index.ts")).texto
if ((Contar $indice 'async function nativeIdentityVerify') -eq 0) { Mal "Falta aplicar primero aplicar-identidad-didit-panel.ps1. No toco nada."; return }
if ((Contar $indice 'function idBloqueoColumnas') -ne 0) { Avi "Esto ya estaba aplicado. No toco nada."; return }
'''
cola = tpl[tpl.index('$descargas = @()'):].replace('.bak-bajar', SUF)
cola = re.sub(r'Ok "LISTO: ojoguard.app/bajar ya funciona."\n', 'Ok "LISTO: la verificacion ahora tiene tandas de 3 intentos (30 minutos, despues 24 horas)."\n', cola)
assert 'bak-bajar' not in cola and 'wrangler deploy' in cola and 'tandas de 3 intentos' in cola
total = cabeza + motor_ini + guardas + cambios + cola
assert not [c for c in total if ord(c) > 127]
open(R + 'aplicar-intentos-panel.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total), len(filas))
