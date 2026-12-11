# aplicar-recordatorio-panel.ps1 - Ojo Guard MS: UN mail de bienvenida y ayuda por equipo que se registro hace mas de 24 h y todavia no mando ubicacion.
# Dice que falta (ubicacion, notificaciones, verificacion sin hacer); no sabe en que pantalla quedo. Una sola vez por equipo, de 9 a 20 h (Argentina), maximo 5 por vuelta, respuestas a soporte.
# No toca equipos de mas de 14 dias ni los correos de CLIENTES_EMAILS. Cambia SOLO src\index.ts (respaldo .bak-11dic2026-recordatorio). Va en la carpeta del PANEL. Requiere aplicar-clientes-panel.ps1 (y que la columna de /clientes siga como la dejo ese instalador). Al final publica el panel solo.
$ErrorActionPreference = "Continue"
function Ok($t)  { Write-Host ("OK    " + $t) -ForegroundColor Green }
function Mal($t) { Write-Host ("MAL   " + $t) -ForegroundColor Red }
function Avi($t) { Write-Host ("AVISO " + $t) -ForegroundColor Yellow }
$raiz = (Get-Location).Path
function Contar([string]$donde, [string]$que) {
    if ([string]::IsNullOrEmpty($que)) { return 0 }
    $n = 0; $i = 0
    while ($true) { $i = $donde.IndexOf($que, $i, [System.StringComparison]::Ordinal); if ($i -lt 0) { break }; $n = $n + 1; $i = $i + $que.Length }
    return $n
}
function Leer([string]$ruta) {
    $bytes = [System.IO.File]::ReadAllBytes($ruta)
    $bom = ($bytes.Length -ge 3 -and $bytes[0] -eq 0xEF -and $bytes[1] -eq 0xBB -and $bytes[2] -eq 0xBF)
    $texto = [System.IO.File]::ReadAllText($ruta, [System.Text.Encoding]::UTF8)
    return @{ texto = $texto; bom = $bom; crlf = $texto.Contains("`r`n") }
}
function Ajustar([string]$t, [bool]$crlf) { $x = ($t -replace "`r`n", "`n"); if ($crlf) { $x = $x -replace "`n", "`r`n" }; return $x }
function Sha([string]$ruta) { return (Get-FileHash -Algorithm SHA256 -LiteralPath $ruta).Hash.ToLower() }

if (-not (Test-Path (Join-Path $raiz "wrangler.toml"))) { Mal "Abri PowerShell en la carpeta del PANEL (la que tiene wrangler.toml), no la de la app."; return }
Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "src\index.ts"))) { Mal "No encuentro src\index.ts en esta carpeta."; return }
$indice = (Leer (Join-Path $raiz "src\index.ts")).texto
if ((Contar $indice 'function recordatoriosEquipos') -ne 0) { Avi "Esto ya estaba aplicado. No toco nada."; return }
if ((Contar $indice 'async function fetchCorreo') -eq 0) { Mal "No encuentro fetchCorreo en el panel. No toco nada."; return }
if ((Contar $indice 'async function idTabla') -eq 0) { Mal "Falta aplicar primero la verificacion de identidad (idTabla). No toco nada."; return }
if ((Contar $indice 'function clientesPagina') -eq 0) { Mal "Falta aplicar primero aplicar-clientes-panel.ps1. No toco nada."; return }
$cambios = @(
    @('src\index.ts', 'recordatorio de configuracion (funciones)', 'async function apkDescarga(request: Request, env: Env) {', '/** Recordatorio de configuracion: UN mail de bienvenida y ayuda por equipo que se registro hace mas de 24 h y nunca mando ubicacion. Dice que falta; no sabe en que pantalla quedo la persona. */
async function recordatoriosTabla(env: Env) {
  await env.DB.prepare("CREATE TABLE IF NOT EXISTS recordatorios_equipo (device_id TEXT PRIMARY KEY, enviado_at TEXT NOT NULL, motivo TEXT NOT NULL)").run();
}
function recordatorioHtml(sinPush: boolean, sinVerificar: boolean) {
  const extra =
    (sinPush ? "<li>Acept&aacute; las notificaciones cuando la app las pida.</li>" : "") +
    (sinVerificar ? "<li>Si la verificaci&oacute;n de identidad no te sali&oacute;, toc&aacute; <b>Seguir sin verificar</b>: pod&eacute;s usar la app igual y volver a probarla otro d&iacute;a.</li>" : "");
  return ''<div style="font-family:Arial,sans-serif;max-width:560px;margin:auto;padding:24px;color:#1b1d21;line-height:1.55"><h2 style="font-weight:600">Te damos la bienvenida a Ojo Guard</h2>'' +
    "<p>Vimos que instalaste la app, pero la configuraci&oacute;n qued&oacute; a mitad de camino y tu tel&eacute;fono todav&iacute;a no comparte su ubicaci&oacute;n. Para terminarla:</p>" +
    "<ol><li>Abr&iacute; Ojo Guard.</li><li>Segu&iacute; los pasos hasta el final. Cuando pida permiso de ubicaci&oacute;n, aceptalo y eleg&iacute; la opci&oacute;n <b>Siempre</b> si te la ofrece.</li>" + extra + "</ol>" +
    ''<p><a href="https://ojoguard.app/abrir" style="display:inline-block;background:#1f4fd8;color:#ffffff;padding:12px 20px;border-radius:8px;text-decoration:none;font-weight:600">Abrir Ojo Guard</a></p>'' +
    "<p>Si algo no se entiende o te trab&oacute;, respond&eacute; a este mail y te ayudamos.</p>" +
    ''<p style="color:#6b6f76;font-size:13px">Este es un &uacute;nico mensaje de ayuda: no te vamos a escribir de nuevo por esto.</p></div>'';
}
/** GET /abrir: pagina a la que lleva el boton del mail. Intenta abrir la app (ojoguard://) y, si no esta instalada, ofrece bajarla. */
function abrirApp() {
  const html = `<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>Abrir Ojo Guard</title><style>*{box-sizing:border-box}body{margin:0;min-height:100vh;background:#0b0c0e;color:#f3f1ea;font-family:system-ui,-apple-system,Segoe UI,sans-serif;padding:34px 18px}main{max-width:480px;margin:0 auto}h1{font-weight:300;font-size:1.6rem}p{color:#b9b4a6;line-height:1.55}.boton{display:inline-block;background:#1f4fd8;color:#fff;padding:13px 22px;border-radius:10px;text-decoration:none;font-weight:600}a.l{color:#8fb4ff}</style></head><body><main><h1>Abriendo Ojo Guard&hellip;</h1><p>Si no se abre sola, toc&aacute; el bot&oacute;n.</p><p><a class="boton" href="ojoguard://">Abrir Ojo Guard</a></p><p>&iquest;Todav&iacute;a no la ten&eacute;s instalada? <a class="l" href="/bajar">Instalala desde ac&aacute;</a>.</p></main><script>setTimeout(function(){location.href="ojoguard://";},400);</script></body></html>`;
  return new Response(html, { headers: { "content-type": "text/html; charset=utf-8", "cache-control": "no-store", "referrer-policy": "no-referrer" } });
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
      "WHERE d.device_role = ''primary'' AND d.approval_status = ''approved'' AND d.last_location_at IS NULL AND d.created_at >= ? AND d.created_at <= ? AND r.device_id IS NULL " +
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
async function apkDescarga(request: Request, env: Env) {'),
    @('src\index.ts', 'ruta /abrir', 'if (route === "GET /clientes") return clientesPagina(request, env);', 'if (route === "GET /clientes") return clientesPagina(request, env);
      if (route === "GET /abrir") { await clientesContar(request, env, "visita_abrir"); return abrirApp(); }'),
    @('src\index.ts', '/clientes: tipos', 'const tipos = ["visita_bajar", "visita_descargar", "apk_descarga", "toque_testflight"];', 'const tipos = ["visita_bajar", "visita_descargar", "apk_descarga", "toque_testflight", "visita_abrir"];'),
    @('src\index.ts', '/clientes: suma', 'toque_testflight: 0, na: 0, ni: 0 };', 'toque_testflight: 0, visita_abrir: 0, na: 0, ni: 0 };'),
    @('src\index.ts', '/clientes: columna', '<th>Tocaron Instalar en iPhone</th>', '<th>Tocaron Instalar en iPhone</th><th>Tocaron Abrir la app (mail)</th>'),
    @('src\index.ts', 'recordatorio de configuracion (cada 15 minutos)', 'async scheduled(_controller: ScheduledController, env: Env, ctx: ExecutionContext) {
', 'async scheduled(_controller: ScheduledController, env: Env, ctx: ExecutionContext) {
    if (_controller.cron === "*/15 * * * *") ctx.waitUntil(recordatoriosEquipos(env));
')
)
$descargas = @()

# --- Revisar que todas las anclas esten exactamente una vez, en todos los archivos ---
$archivos = @{}
foreach ($c in $cambios) {
    $ruta = Join-Path $raiz $c[0]
    if (-not (Test-Path $ruta)) { Mal ("No encuentro " + $c[0]); return }
    if (-not $archivos.ContainsKey($c[0])) { $archivos[$c[0]] = Leer $ruta }
}
$ok = $true
foreach ($c in $cambios) {
    $f = $archivos[$c[0]]
    $ancla = Ajustar $c[2] $f.crlf
    $cuantos = Contar $f.texto $ancla
    if ($cuantos -eq 1) { Ok ($c[0] + ": " + $c[1] + ": 1") } else { Mal ($c[0] + ": " + $c[1] + ": " + $cuantos + " (esperaba 1)"); $ok = $false }
}
if (-not $ok) { Mal "Alguna ancla no coincide. No toco nada. Mandame esta pantalla."; return }

# --- Descargar archivos nuevos y verificar que llegaron completos ---
foreach ($d in $descargas) {
    $tmp = (Join-Path $raiz $d[1]) + ".descarga"
    try { Invoke-WebRequest -UseBasicParsing $d[0] -OutFile $tmp } catch { }
    if (-not (Test-Path $tmp) -or (Sha $tmp) -ne $d[2]) {
        foreach ($x in $descargas) { $y = (Join-Path $raiz $x[1]) + ".descarga"; if (Test-Path $y) { Remove-Item -LiteralPath $y -Force } }
        Mal ("No se pudo descargar bien " + $d[1] + ". No toque nada."); return
    }
    Ok ("Descargado y verificado: " + $d[1])
}

# --- Respaldos ---
$tocados = @($archivos.Keys) + @($descargas | ForEach-Object { $_[1] })
foreach ($t in $tocados) {
    $ruta = Join-Path $raiz $t
    if (Test-Path ($ruta + ".bak-11dic2026-recordatorio")) { Mal ("Ya existe " + $t + ".bak-11dic2026-recordatorio. No toco nada."); foreach ($x in $descargas) { $y = (Join-Path $raiz $x[1]) + ".descarga"; if (Test-Path $y) { Remove-Item -LiteralPath $y -Force } }; return }
}
$respaldados = @()
foreach ($t in $tocados) {
    $ruta = Join-Path $raiz $t
    if (Test-Path $ruta) { Copy-Item -LiteralPath $ruta -Destination ($ruta + ".bak-11dic2026-recordatorio"); $respaldados += $t }
}
Ok ("Respaldos creados (.bak-11dic2026-recordatorio): " + ($respaldados -join ", "))

# --- Aplicar ---
$esperado = @{}
foreach ($k in $archivos.Keys) { $esperado[$k] = $archivos[$k].texto.Length }
$nuevos = @{}
foreach ($k in $archivos.Keys) { $nuevos[$k] = $archivos[$k].texto }
foreach ($c in $cambios) {
    $f = $archivos[$c[0]]
    $ancla = Ajustar $c[2] $f.crlf; $reemplazo = Ajustar $c[3] $f.crlf
    $nuevos[$c[0]] = $nuevos[$c[0]].Replace($ancla, $reemplazo)
    $esperado[$c[0]] = $esperado[$c[0]] + ($reemplazo.Length - $ancla.Length)
}
foreach ($k in $archivos.Keys) { [System.IO.File]::WriteAllText((Join-Path $raiz $k), $nuevos[$k], (New-Object System.Text.UTF8Encoding($archivos[$k].bom))) }
foreach ($d in $descargas) { Move-Item -LiteralPath ((Join-Path $raiz $d[1]) + ".descarga") -Destination (Join-Path $raiz $d[1]) -Force }

# --- Verificar ---
$todoBien = $true
function Chk([string]$que, [bool]$cond) { if ($cond) { Ok $que } else { Mal $que; $script:todoBien = $false } }
foreach ($c in $cambios) {
    $v = (Leer (Join-Path $raiz $c[0]))
    Chk ($c[0] + ": " + $c[1] + " aplicado") ((Contar $v.texto (Ajustar $c[3] $v.crlf)) -eq 1)
}
foreach ($k in $archivos.Keys) {
    $largo = (Leer (Join-Path $raiz $k)).texto.Length
    Chk ($k + ": largo " + $largo + " (esperado " + $esperado[$k] + ")") ($largo -eq $esperado[$k])
}
foreach ($d in $descargas) { Chk ($d[1] + ": verificado") ((Sha (Join-Path $raiz $d[1])) -eq $d[2]) }

if (-not $todoBien) {
    Mal "Algo no salio bien. Restauro todo desde los respaldos."
    foreach ($t in $tocados) {
        $ruta = Join-Path $raiz $t
        if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-11dic2026-recordatorio") -Destination $ruta -Force }
        elseif (Test-Path $ruta) { Remove-Item -LiteralPath $ruta -Force }
    }
    Mal "Restaurado. Mandame esta pantalla."
    return
}
Write-Host ""
Ok "Archivos listos. Ahora publico el panel..."
& npx.cmd wrangler deploy
if ($LASTEXITCODE -ne 0) { Mal "No se pudo publicar el panel. Mandame esta pantalla."; return }
Write-Host ""
Ok "LISTO: el recordatorio de configuracion ya esta activo (un mail por equipo, de 9 a 20 h)."
Write-Host ""
