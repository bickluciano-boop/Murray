# aplicar-clientes-panel.ps1 - Ojo Guard MS: contadores ANONIMOS de clientes y pagina privada https://ojoguard.app/clientes.
# Cuenta por dia: entradas a /bajar, entradas a /descargar, descargas del APK y toques a "Instalar en iPhone" (ese boton ahora pasa por /ir/iphone, que cuenta y redirige a TestFlight).
# Equipos nuevos y activos salen de la tabla devices. NO se guarda IP, navegador, correo ni nada de la persona. Los robots (vista previa de WhatsApp) no se cuentan.
# /clientes la ve SOLO tu cuenta: al final te pide tu correo y lo guarda como secreto CLIENTES_EMAILS del panel (se escribe en esta terminal, no en el chat).
# Cambia SOLO src\index.ts (respaldo .bak-11dic2026-clientes). Va en la carpeta del PANEL (la que tiene wrangler.toml). Requiere aplicar-bajar-panel.ps1. Al final publica el panel solo.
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
if ((Contar $indice 'function clientesPagina') -ne 0) { Avi "Esto ya estaba aplicado. No toco nada."; return }
if ((Contar $indice 'function apkBajar') -eq 0) { Mal "Falta aplicar primero aplicar-bajar-panel.ps1. No toco nada."; return }
$usosTf = Contar $indice 'URL_TESTFLIGHT'
$usosHref = Contar $indice 'href="${URL_TESTFLIGHT}"'
if ($usosTf -ne ($usosHref + 1)) { Mal "El enlace de TestFlight se usa en un lugar que no esperaba (usos: $usosTf, botones: $usosHref). No toco nada. Mandame esta pantalla."; return }
$cambios = @(
    @('src\index.ts', 'variable CLIENTES_EMAILS', '  DIDIT_API_KEY?: string;
}', '  DIDIT_API_KEY?: string;
  /** Correos que pueden ver /clientes (separados por coma). Se carga con `wrangler secret put CLIENTES_EMAILS`. */
  CLIENTES_EMAILS?: string;
}'),
    @('src\index.ts', 'contadores y pagina de clientes', 'async function apkDescarga(request: Request, env: Env) {', '/** Contadores ANONIMOS de clientes: por dia, solo se suma 1 a "tipo + plataforma". No se guarda IP, navegador, correo ni nada de la persona. Los robots (vista previa de WhatsApp, buscadores) no se cuentan. */
async function clientesTabla(env: Env) {
  await env.DB.prepare("CREATE TABLE IF NOT EXISTS clientes_eventos (dia TEXT NOT NULL, tipo TEXT NOT NULL, plataforma TEXT NOT NULL, n INTEGER NOT NULL DEFAULT 0, PRIMARY KEY (dia, tipo, plataforma))").run();
}
function clientesDia(ms: number) {
  return new Date(ms - 3 * 3600 * 1000).toISOString().slice(0, 10);
}
async function clientesContar(request: Request, env: Env, tipo: string) {
  try {
    const ua = request.headers.get("user-agent") ?? "";
    if (/bot|crawl|spider|preview|whatsapp|facebookexternalhit|slack|telegram|twitter|curl|wget|headless/i.test(ua)) return;
    const rango = request.headers.get("range");
    if (rango && !/^bytes=0-/.test(rango)) return;
    const plataforma = /android/i.test(ua) ? "android" : /iPhone|iPad|iPod/i.test(ua) ? "iphone" : "otro";
    await clientesTabla(env);
    await env.DB.prepare("INSERT INTO clientes_eventos (dia, tipo, plataforma, n) VALUES (?, ?, ?, 1) ON CONFLICT(dia, tipo, plataforma) DO UPDATE SET n = n + 1").bind(clientesDia(Date.now()), tipo, plataforma).run();
  } catch (e) {
    console.log("clientes: no se pudo contar " + tipo);
  }
}
/** GET /clientes: cuantos entraron a la descarga, cuantos bajaron la app y cuantos equipos hay. Solo para los correos de CLIENTES_EMAILS. */
async function clientesPagina(request: Request, env: Env) {
  const texto = { "content-type": "text/plain; charset=utf-8", "cache-control": "no-store", "referrer-policy": "no-referrer" };
  const sesion = await readSessionInfo(request, env.SESSION_SECRET);
  if (!sesion || sesion.method === "emergency") return new Response("Entra primero al panel con tu cuenta y despues abri esta pagina de nuevo.", { status: 401, headers: texto });
  const permitidos = String(env.CLIENTES_EMAILS ?? "").split(",").map((x) => x.trim().toLowerCase()).filter(Boolean);
  if (!permitidos.includes(String(sesion.email).trim().toLowerCase())) return new Response("No autorizado", { status: 403, headers: texto });
  await clientesTabla(env);
  const ahora = Date.now();
  const dias: string[] = [];
  for (let i = 0; i < 14; i++) dias.push(clientesDia(ahora - i * 86400000));
  const ev = await env.DB.prepare("SELECT dia, tipo, n FROM clientes_eventos WHERE dia >= ?").bind(dias[13]).all<{ dia: string; tipo: string; n: number }>();
  const cuenta: Record<string, number> = {};
  for (const f of ev.results ?? []) cuenta[f.dia + "|" + f.tipo] = (cuenta[f.dia + "|" + f.tipo] ?? 0) + Number(f.n);
  const eq = await env.DB.prepare("SELECT platform, created_at, last_seen_at FROM devices").all<{ platform: string | null; created_at: string | null; last_seen_at: string | null }>();
  const nuevos: Record<string, number> = {};
  let total = 0;
  let activos = 0;
  for (const d of eq.results ?? []) {
    total++;
    const alta = d.created_at ? Date.parse(d.created_at) : NaN;
    if (Number.isFinite(alta)) {
      const dia = clientesDia(alta);
      if (dias.includes(dia)) {
        const p = /ios|iphone|apple/i.test(String(d.platform ?? "")) ? "iphone" : "android";
        nuevos[dia + "|" + p] = (nuevos[dia + "|" + p] ?? 0) + 1;
      }
    }
    const visto = d.last_seen_at ? Date.parse(d.last_seen_at) : NaN;
    if (Number.isFinite(visto) && ahora - visto < 7 * 86400000) activos++;
  }
  const tipos = ["visita_bajar", "visita_descargar", "apk_descarga", "toque_testflight"];
  const suma: Record<string, number> = { visita_bajar: 0, visita_descargar: 0, apk_descarga: 0, toque_testflight: 0, na: 0, ni: 0 };
  let filas = "";
  for (const dia of dias) {
    const [a, m, d] = dia.split("-");
    const na = nuevos[dia + "|android"] ?? 0;
    const ni = nuevos[dia + "|iphone"] ?? 0;
    suma.na += na;
    suma.ni += ni;
    let celdas = "";
    for (const t of tipos) {
      const n = cuenta[dia + "|" + t] ?? 0;
      suma[t] += n;
      celdas += `<td>${n}</td>`;
    }
    filas += `<tr><td>${d}/${m}</td>${celdas}<td>${na} / ${ni}</td></tr>`;
  }
  const totales = `<tr class="tot"><td>14 d&iacute;as</td>${tipos.map((t) => `<td>${suma[t]}</td>`).join("")}<td>${suma.na} / ${suma.ni}</td></tr>`;
  const html = `<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>Clientes de Ojo Guard</title><style>*{box-sizing:border-box}body{margin:0;background:#0b0c0e;color:#f3f1ea;font-family:system-ui,-apple-system,Segoe UI,sans-serif;padding:22px 16px 60px}main{max-width:760px;margin:0 auto}h1{font-weight:300;font-size:1.6rem;margin:0 0 6px}p{color:#b9b4a6;line-height:1.55}.res{display:flex;gap:28px;flex-wrap:wrap;margin:18px 0 22px}.res b{display:block;font-size:2rem;font-weight:300;color:#f3f1ea}.res span{color:#b9b4a6;font-size:.85rem}.tabla{overflow-x:auto}table{border-collapse:collapse;width:100%;min-width:560px;font-variant-numeric:tabular-nums}th,td{padding:9px 10px;border-bottom:1px solid #2a2926;text-align:right}th:first-child,td:first-child{text-align:left}th{font-weight:500;font-size:.78rem;color:#b9b4a6}tr.tot td{font-weight:600;border-top:1px solid #6b665a}.suave{font-size:.85rem}</style></head><body><main><h1>Clientes de Ojo Guard</h1><p>Contadores an&oacute;nimos: no guardan nombres, correos ni n&uacute;meros de nadie.</p><div class="res"><div><b>${total}</b><span>equipos registrados</span></div><div><b>${activos}</b><span>con se&ntilde;al en los &uacute;ltimos 7 d&iacute;as</span></div></div><div class="tabla"><table><thead><tr><th>D&iacute;a</th><th>Entraron a /bajar</th><th>Entraron a /descargar</th><th>APK descargados</th><th>Tocaron Instalar en iPhone</th><th>Equipos nuevos (Android / iPhone)</th></tr></thead><tbody>${filas}${totales}</tbody></table></div><p class="suave">D&iacute;as de Argentina. Los robots y la vista previa de WhatsApp no se cuentan; tus propias pruebas s&iacute;. Lo que realmente se instala en iPhone se ve en App Store Connect, en TestFlight, Testers.</p></main></body></html>`;
  return new Response(html, { headers: { "content-type": "text/html; charset=utf-8", "cache-control": "no-store", "referrer-policy": "no-referrer" } });
}
async function apkDescarga(request: Request, env: Env) {'),
    @('src\index.ts', 'contar entradas a /descargar', 'if (route === "GET /descargar") return apkPagina(env, request);', 'if (route === "GET /descargar") { await clientesContar(request, env, "visita_descargar"); return apkPagina(env, request); }'),
    @('src\index.ts', 'contar descargas del APK', 'if (route === "GET /descargar/ojo-guard.apk" || route === "HEAD /descargar/ojo-guard.apk") return apkDescarga(request, env);', 'if (route === "GET /descargar/ojo-guard.apk" || route === "HEAD /descargar/ojo-guard.apk") {
        if (request.method === "GET") await clientesContar(request, env, "apk_descarga");
        return apkDescarga(request, env);
      }'),
    @('src\index.ts', 'contar entradas a /bajar y rutas nuevas', 'if (route === "GET /bajar") return apkBajar(request);', 'if (route === "GET /bajar") { await clientesContar(request, env, "visita_bajar"); return apkBajar(request); }
      if (route === "GET /ir/iphone") { await clientesContar(request, env, "toque_testflight"); return Response.redirect(URL_TESTFLIGHT_REAL, 302); }
      if (route === "GET /clientes") return clientesPagina(request, env);'),
    @('src\index.ts', 'el boton de iPhone pasa por el contador', 'const URL_TESTFLIGHT = "https://testflight.apple.com/join/QcWAsHkG";', 'const URL_TESTFLIGHT = "/ir/iphone";
const URL_TESTFLIGHT_REAL = "https://testflight.apple.com/join/QcWAsHkG";')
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
    if (Test-Path ($ruta + ".bak-11dic2026-clientes")) { Mal ("Ya existe " + $t + ".bak-11dic2026-clientes. No toco nada."); foreach ($x in $descargas) { $y = (Join-Path $raiz $x[1]) + ".descarga"; if (Test-Path $y) { Remove-Item -LiteralPath $y -Force } }; return }
}
$respaldados = @()
foreach ($t in $tocados) {
    $ruta = Join-Path $raiz $t
    if (Test-Path $ruta) { Copy-Item -LiteralPath $ruta -Destination ($ruta + ".bak-11dic2026-clientes"); $respaldados += $t }
}
Ok ("Respaldos creados (.bak-11dic2026-clientes): " + ($respaldados -join ", "))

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
        if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-11dic2026-clientes") -Destination $ruta -Force }
        elseif (Test-Path $ruta) { Remove-Item -LiteralPath $ruta -Force }
    }
    Mal "Restaurado. Mandame esta pantalla."
    return
}
Write-Host ""
Ok "Archivos listos. Ahora publico el panel..."
Write-Host ""
Write-Host "Ahora hay que decir que cuenta puede ver /clientes."
$correoAdmin = (Read-Host "Escribi el correo con el que entras al panel (se guarda como secreto, no se muestra)").Trim().ToLower()
if ($correoAdmin -notmatch '^[^@\s]+@[^@\s]+\.[^@\s]+$') {
    Mal "Ese correo no parece valido. Restauro todo."
    foreach ($t in $tocados) { $ruta = Join-Path $raiz $t; if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-11dic2026-clientes") -Destination $ruta -Force } }
    Mal "Restaurado. Volve a correr el instalador."; return
}
$salidaSecreto = ($correoAdmin | & npx.cmd wrangler secret put CLIENTES_EMAILS 2>&1 | Out-String)
if ($LASTEXITCODE -ne 0) {
    Write-Host $salidaSecreto
    foreach ($t in $tocados) { $ruta = Join-Path $raiz $t; if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-11dic2026-clientes") -Destination $ruta -Force } }
    Mal "No se pudo guardar el secreto. Deje todo como estaba. Mandame esta pantalla."; return
}
Ok "Secreto guardado"
& npx.cmd wrangler deploy
if ($LASTEXITCODE -ne 0) { Mal "No se pudo publicar el panel. Mandame esta pantalla."; return }
Write-Host ""
Ok "LISTO: los contadores ya cuentan. Abri https://ojoguard.app/clientes (con la sesion del panel iniciada)."
Write-Host ""
