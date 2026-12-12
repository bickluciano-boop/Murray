# aplicar-intentos-panel.ps1 - Ojo Guard MS: intentos de la verificacion de identidad en tandas de 3 (3 intentos; si fallan, 30 minutos; otros 3; si fallan, 24 horas; despues 3 por dia). Reemplaza el tope de 5 por dia.
# El estado de la verificacion ahora trae `lockedUntil`, y verificar devuelve `retryAt` o el error `wait_to_retry` con la hora hasta la que hay que esperar. Cambia SOLO src\index.ts (respaldo .bak-12dic2026-intentos). Va en la carpeta del PANEL.
# Requiere aplicar-identidad-didit-panel.ps1. Al final publica el panel solo.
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
if ((Contar $indice 'async function nativeIdentityVerify') -eq 0) { Mal "Falta aplicar primero aplicar-identidad-didit-panel.ps1. No toco nada."; return }
if ((Contar $indice 'function idBloqueoColumnas') -ne 0) { Avi "Esto ya estaba aplicado. No toco nada."; return }
$cambios = @(
    @('src\index.ts', 'identidad: funciones de la espera entre intentos', 'async function nativeIdentityVerify(request: Request, env: Env) {', '/** Verificacion de identidad: espera tras la falla numero N (fallas seguidas). Tandas de 3: la 3.a falla espera 30 minutos; la 6.a y las siguientes (9, 12...) esperan 24 horas. */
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
async function nativeIdentityVerify(request: Request, env: Env) {'),
    @('src\index.ts', 'identidad: lee fallas y espera guardadas', '  const hoy = now().slice(0, 10);
  const previo = await env.DB.prepare("SELECT status, attempts, attempts_day AS day FROM identity_checks WHERE email=?")
    .bind(email).first<{ status: string; attempts: number; day: string | null }>();', '  const hoy = now().slice(0, 10);
  await idBloqueoColumnas(env);
  const previo = await env.DB.prepare("SELECT status, attempts, attempts_day AS day, fails, locked_until FROM identity_checks WHERE email=?")
    .bind(email).first<{ status: string; attempts: number; day: string | null; fails: number | null; locked_until: string | null }>();'),
    @('src\index.ts', 'identidad: frena si hay que esperar (reemplaza el tope diario)', '  if (intentos >= ID_INTENTOS_POR_DIA) return json({ error: "too_many_attempts" }, 429);
', '  // Tandas de 3 intentos: tras 3 fallas, 30 minutos; tras 6 (y cada 3 despues), 24 horas. Se ve en idBloqueo.
  const fallas = previo?.fails ?? 0;
  if (previo?.locked_until && Date.parse(previo.locked_until) > Date.now()) return json({ error: "wait_to_retry", retryAt: previo.locked_until }, 429);
'),
    @('src\index.ts', 'identidad: cuenta la falla y guarda la espera', '  return json({
    verified: verificada,
    outcome,
    retry: outcome === "BIOMETRIC_IMAGE_UNUSABLE" || outcome === "REGISTRY_UNAVAILABLE",
    attemptsLeft: Math.max(0, ID_INTENTOS_POR_DIA - nuevosIntentos),
  });', '  const fallasNuevas = verificada ? 0 : outcome === "REGISTRY_UNAVAILABLE" ? fallas : fallas + 1;
  const minutosEspera = verificada || outcome === "REGISTRY_UNAVAILABLE" ? 0 : idBloqueo(fallasNuevas);
  const bloqueoHasta = minutosEspera > 0 ? new Date(Date.now() + minutosEspera * 60_000).toISOString() : null;
  await env.DB.prepare("UPDATE identity_checks SET fails=?, locked_until=? WHERE email=?").bind(fallasNuevas, bloqueoHasta, email).run();
  return json({
    verified: verificada,
    outcome,
    retry: outcome === "BIOMETRIC_IMAGE_UNUSABLE" || outcome === "REGISTRY_UNAVAILABLE",
    attemptsLeft: bloqueoHasta ? 0 : 3 - (fallasNuevas % 3),
    retryAt: bloqueoHasta,
  });'),
    @('src\index.ts', 'identidad: el estado dice hasta cuando hay que esperar', '  return json({ verified: fila?.status === "verificada", status: fila?.status ?? "sin_verificar", outcome: fila?.outcome ?? null, verifiedAt: fila?.verifiedAt ?? null });', '  await idBloqueoColumnas(env);
  const bloqueo = await env.DB.prepare("SELECT locked_until AS hasta FROM identity_checks WHERE email=?").bind(email).first<{ hasta: string | null }>();
  const lockedUntil = bloqueo?.hasta && Date.parse(bloqueo.hasta) > Date.now() ? bloqueo.hasta : null;
  return json({ verified: fila?.status === "verificada", status: fila?.status ?? "sin_verificar", outcome: fila?.outcome ?? null, verifiedAt: fila?.verifiedAt ?? null, lockedUntil });')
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
    if (Test-Path ($ruta + ".bak-12dic2026-intentos")) { Mal ("Ya existe " + $t + ".bak-12dic2026-intentos. No toco nada."); foreach ($x in $descargas) { $y = (Join-Path $raiz $x[1]) + ".descarga"; if (Test-Path $y) { Remove-Item -LiteralPath $y -Force } }; return }
}
$respaldados = @()
foreach ($t in $tocados) {
    $ruta = Join-Path $raiz $t
    if (Test-Path $ruta) { Copy-Item -LiteralPath $ruta -Destination ($ruta + ".bak-12dic2026-intentos"); $respaldados += $t }
}
Ok ("Respaldos creados (.bak-12dic2026-intentos): " + ($respaldados -join ", "))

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
        if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-12dic2026-intentos") -Destination $ruta -Force }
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
Ok "LISTO: la verificacion ahora tiene tandas de 3 intentos (30 minutos, despues 24 horas)."
Write-Host ""
