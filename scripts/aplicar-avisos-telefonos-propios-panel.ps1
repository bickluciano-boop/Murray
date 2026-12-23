# aplicar-avisos-telefonos-propios-panel.ps1 - Ojo Guard MS (panel, sin build de la app): los avisos de llegada o salida tambien se pueden armar sobre los telefonos de TU cuenta.
# Pedido de Luciano (23/12/2026): "si mi cuenta tiene hijos o mi papa adentro, tiene que pasar lo mismo; una vez que estan enlazados, ya estas confirmando que das permiso".
# Estar en la cuenta ya es el permiso: no se le manda nada al telefono al armar el aviso, y cuando llega o sale el aviso le llega a los DEMAS telefonos de la cuenta (no al vigilado; si hay uno solo, a ese).
# Cambia SOLO src\index.ts y src\panel-mapa.txt (respaldo .bak-23dic2026-telefonos). Sin tabla nueva en la base de datos. Va en la carpeta del PANEL (la que tiene wrangler.toml).
# Antes de tocar nada comprueba que el mapa es la version probada; despues comprueba la sintaxis con node y la huella final, y publica con wrangler deploy.
# Para volver atras: copiar src\index.ts.bak-23dic2026-telefonos sobre src\index.ts y src\panel-mapa.txt.bak-23dic2026-telefonos sobre src\panel-mapa.txt, y correr npx.cmd wrangler deploy.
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

function ShaTexto([string]$t) {
    $bytes = [System.Text.Encoding]::UTF8.GetBytes(($t -replace "`r`n", "`n"))
    $hash = [System.Security.Cryptography.SHA256]::Create().ComputeHash($bytes)
    return (($hash | ForEach-Object { $_.ToString("x2") }) -join "")
}
$huellaBase = "6af553ed9ae6482f2a0f9f5e4c9f4d49aa389f507433ed0dd40450aa9bd9b459"
$huellaFinal = "7fb14328cb3f70150992665254797a5e0a943756d0d37148672bf76eb5ae715a"

if (-not (Test-Path (Join-Path $raiz "wrangler.toml"))) { Mal "Abri PowerShell en la carpeta del PANEL (la que tiene wrangler.toml), no la de la app."; return }
Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "src\panel-mapa.txt"))) { Mal "No encuentro src\panel-mapa.txt en esta carpeta."; return }
if (-not (Test-Path (Join-Path $raiz "src\index.ts"))) { Mal "No encuentro src\index.ts en esta carpeta."; return }
$mapaTexto = (Leer (Join-Path $raiz "src\panel-mapa.txt")).texto
$indexTexto = (Leer (Join-Path $raiz "src\index.ts")).texto
if (((Contar $mapaTexto 'const idDeAviso = ') -ne 0) -or ((Contar $indexTexto 'Aviso sobre un telefono de la misma cuenta') -ne 0)) { Avi "Esto ya estaba aplicado (todo o en parte). No toco nada."; return }
if ((ShaTexto $mapaTexto) -ne $huellaBase) { Mal ("El mapa de esta carpeta no es la version que probe (largo " + $mapaTexto.Length + "). No toco nada. Mandame esta pantalla."); return }
Ok "El mapa es la version que probe"
$cambios = @(
    @('src\index.ts', 'familyAlertTarget: acepta telefonos de la cuenta', 'async function familyAlertTarget(env: Env, viewer: string, personId: string) {
  const persona = (await familyPeopleFor(env, viewer)).find((p) => p.id === personId);', 'async function familyAlertTarget(env: Env, viewer: string, personId: string) {
  // 23/12/2026 (pedido de Luciano): tambien se puede armar un aviso sobre un telefono de la misma cuenta ("telefono:<id>").
  // Aviso sobre un telefono de la misma cuenta: estar en la cuenta ya es el permiso, no se le pide ni se le avisa nada.
  if (personId.startsWith("telefono:")) {
    const telefono = await env.DB.prepare("SELECT id,name FROM devices WHERE id=? AND owner_email=? AND approval_status=''approved''").bind(personId.slice("telefono:".length), viewer).first<{ id: string; name: string | null }>();
    if (!telefono) return null;
    return { email: viewer, name: String(telefono.name || "Tel\u00e9fono"), deviceId: telefono.id as string | null };
  }
  const persona = (await familyPeopleFor(env, viewer)).find((p) => p.id === personId);'),
    @('src\index.ts', 'familyAlertTarget: personas con deviceId nulo', '  if (!email || email === viewer) return null;
  return { email, name: String(persona.name) };', '  if (!email || email === viewer) return null;
  return { email, name: String(persona.name), deviceId: null as string | null };'),
    @('src\index.ts', 'remoteFamilyAlerts: estado inicial con la ubicacion de ese telefono', '  let inside: number | null = null;
  try {
    const loc = dispositivo?.loc ? JSON.parse(dispositivo.loc) as Record<string, unknown> : null;', '  let inside: number | null = null;
  // Aviso sobre un telefono de la cuenta: se parte de la ultima ubicacion de ESE telefono (no de la del principal).
  const dispositivoPropio = target.deviceId
    ? await env.DB.prepare("SELECT last_location_json AS loc FROM devices WHERE id=? AND owner_email=?").bind(target.deviceId, email).first<{ loc: string | null }>()
    : null;
  try {
    const fuente = target.deviceId ? dispositivoPropio : dispositivo;
    const loc = fuente?.loc ? JSON.parse(fuente.loc) as Record<string, unknown> : null;'),
    @('src\index.ts', 'familyAlertsCheck: que avisos cuentan con este telefono', '  if (principal?.id !== deviceId) return;
  const ahora = Date.now();
  // Con la ubicacion en pausa (adultos y amigos pueden) no se avisa nada.
  const pausa = await env.DB.prepare("SELECT 1 AS p FROM family_members WHERE member_email=? AND status=''activo'' AND paused_until IS NOT NULL AND paused_until>? LIMIT 1")
    .bind(device.email, new Date(ahora).toISOString()).first<{ p: number }>();
  if (pausa) return;
  for (const aviso of avisos.results) {', '  // 23/12/2026: los avisos sobre un telefono de la cuenta ("telefono:<id>") cuentan con la ubicacion de ESE telefono; los de personas, con la del principal de la cuenta (como antes).
  const esPrincipal = principal?.id === deviceId;
  const aEvaluar = avisos.results.filter((a) => (a.personId.startsWith("telefono:") ? a.personId === `telefono:${deviceId}` : esPrincipal));
  if (!aEvaluar.length) return;
  const ahora = Date.now();
  // Con la ubicacion en pausa (adultos y amigos pueden) no se avisa nada sobre personas.
  const pausa = await env.DB.prepare("SELECT 1 AS p FROM family_members WHERE member_email=? AND status=''activo'' AND paused_until IS NOT NULL AND paused_until>? LIMIT 1")
    .bind(device.email, new Date(ahora).toISOString()).first<{ p: number }>();
  const enPausa = Boolean(pausa);
  for (const aviso of aEvaluar) {
    if (enPausa && !aviso.personId.startsWith("telefono:")) continue;'),
    @('src\index.ts', 'familyAlertsCheck: telefonos de la cuenta sin revision de familia', '    // Si la persona ya no esta en la familia de quien armo el aviso (salio o la quitaron), el aviso se borra.
    const personaDelAviso = (await familyPeopleFor(env, aviso.watcherEmail)).find((p) => p.id === aviso.personId);
    if (!personaDelAviso) { await env.DB.prepare("DELETE FROM family_alerts WHERE id=?").bind(aviso.id).run(); continue; }
    if (personaDelAviso.locCut) continue;', '    // Si la persona ya no esta en la familia de quien armo el aviso (salio o la quitaron), el aviso se borra.
    // Aviso sobre un telefono de la misma cuenta: no hay familia que revisar (el telefono esta aprobado en la cuenta, se comprobo arriba).
    const esTelefono = aviso.personId.startsWith("telefono:");
    const personaDelAviso = esTelefono ? null : (await familyPeopleFor(env, aviso.watcherEmail)).find((p) => p.id === aviso.personId);
    if (!esTelefono && !personaDelAviso) { await env.DB.prepare("DELETE FROM family_alerts WHERE id=?").bind(aviso.id).run(); continue; }
    if (personaDelAviso?.locCut) continue;'),
    @('src\index.ts', 'familyAlertsCheck: el aviso no va al telefono vigilado', '    for (const token of await pushTokensOf(env, aviso.watcherEmail)) await sendExpoNoticeLogged(env, token, "Ojo Guard", texto, "aviso de lugar").catch(() => false);', '    // Si el aviso es sobre un telefono de la cuenta, NO le llega a ese telefono (es el vigilado); si la cuenta tiene uno solo, le llega igual.
    const tokensAviso = await pushTokensOf(env, aviso.watcherEmail);
    const tokenVigilado = esTelefono ? ((await env.DB.prepare("SELECT push_token AS t FROM devices WHERE id=?").bind(deviceId).first<{ t: string | null }>())?.t ?? null) : null;
    const destinos = tokensAviso.filter((t) => t !== tokenVigilado);
    for (const token of destinos.length ? destinos : tokensAviso) await sendExpoNoticeLogged(env, token, "Ojo Guard", texto, "aviso de lugar").catch(() => false);'),
    @('src\index.ts', 'nativeFamilyRegions: circulos de los avisos sobre este telefono', '  if (principal?.id !== deviceId) return json({ regions: [] });
  const avisos = await env.DB.prepare("SELECT id,latitude,longitude,radius FROM family_alerts WHERE target_email=? ORDER BY created_at LIMIT 40")
    .bind(device.email).all<{ id: string; latitude: number; longitude: number; radius: number }>();', '  // 23/12/2026: el telefono principal vigila los avisos sobre personas; cualquier telefono de la cuenta vigila los avisos que se armaron sobre el.
  const esPrincipal = principal?.id === deviceId;
  const avisos = await env.DB.prepare("SELECT id,latitude,longitude,radius FROM family_alerts WHERE target_email=? AND (person_id=? OR (?=1 AND person_id NOT LIKE ''telefono:%'')) ORDER BY created_at LIMIT 40")
    .bind(device.email, `telefono:${deviceId}`, esPrincipal ? 1 : 0).all<{ id: string; latitude: number; longitude: number; radius: number }>();'),
    @('src\panel-mapa.txt', 'mapa: id de los avisos (personas y telefonos propios)', 'const avisosDe = (equipo) => (equipo?.tipo === "persona" ? estado.alertas.filter((a) => a.personId === equipo.idFamilia) : []);', '// Con que id guarda el servidor los avisos: las personas de la familia por su id, los teléfonos de tu cuenta como "telefono:<id>".
const idDeAviso = (equipo) => (equipo?.tipo === "persona" ? equipo.idFamilia : equipo?.tipo === "telefono" ? `telefono:${equipo.id}` : "");
const avisosDe = (equipo) => { const id = idDeAviso(equipo); return id ? estado.alertas.filter((a) => a.personId === id) : []; };'),
    @('src\panel-mapa.txt', 'mapa: abrir el cuadro de avisos tambien para telefonos propios', '  if (!equipo || equipo.tipo !== "persona") return;
  estado.dialogo = {
    paso: "aviso-nuevo", personaId: equipo.idFamilia,', '  const idAviso = idDeAviso(equipo);
  if (!idAviso) return;
  estado.dialogo = {
    paso: "aviso-nuevo", personaId: idAviso,'),
    @('src\panel-mapa.txt', 'mapa: boton de avisos en la tarjeta de la app', '${e.tipo === "persona" ? htmlAvisos(e) : ""}', '${e.tipo === "persona" || e.tipo === "telefono" ? htmlAvisos(e) : ""}'),
    @('src\panel-mapa.txt', 'mapa: boton de avisos en la tarjeta del panel', '${elegido.tipo === "persona" ? htmlAvisos(elegido) : ""}', '${elegido.tipo === "persona" || elegido.tipo === "telefono" ? htmlAvisos(elegido) : ""}'),
    @('src\panel-mapa.txt', 'mapa: mensaje de aviso no permitido', 'No puedes armar este aviso: esa persona ya no está en tu familia, o entraste con el acceso de emergencia.', 'No puedes armar este aviso: esa persona ya no está en tu familia (o ese teléfono ya no es de tu cuenta), o entraste con el acceso de emergencia.')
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
    if (Test-Path ($ruta + ".bak-23dic2026-telefonos")) { Mal ("Ya existe " + $t + ".bak-23dic2026-telefonos. No toco nada."); foreach ($x in $descargas) { $y = (Join-Path $raiz $x[1]) + ".descarga"; if (Test-Path $y) { Remove-Item -LiteralPath $y -Force } }; return }
}
$respaldados = @()
foreach ($t in $tocados) {
    $ruta = Join-Path $raiz $t
    if (Test-Path $ruta) { Copy-Item -LiteralPath $ruta -Destination ($ruta + ".bak-23dic2026-telefonos"); $respaldados += $t }
}
Ok ("Respaldos creados (.bak-23dic2026-telefonos): " + ($respaldados -join ", "))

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

# --- Comprobar que el archivo final es el que probe y que la sintaxis es correcta ---
Chk "src\panel-mapa.txt: huella final igual a la que probe" ((ShaTexto ((Leer (Join-Path $raiz "src\panel-mapa.txt")).texto)) -eq $huellaFinal)
if (Get-Command node -ErrorAction SilentlyContinue) {
    $tmpJs = Join-Path $env:TEMP "ogm-mapa-comprobar.js"
    Copy-Item -LiteralPath (Join-Path $raiz "src\panel-mapa.txt") -Destination $tmpJs -Force
    & node --check $tmpJs 2>&1 | Out-Host
    $sintaxisOk = ($LASTEXITCODE -eq 0)
    Remove-Item -LiteralPath $tmpJs -Force -ErrorAction SilentlyContinue
    Chk "src\panel-mapa.txt: sintaxis correcta (node --check)" $sintaxisOk
} else { Avi "No encontre node para comprobar la sintaxis; la huella final igual comprueba el archivo." }

if (-not $todoBien) {
    Mal "Algo no salio bien. Restauro todo desde los respaldos."
    foreach ($t in $tocados) {
        $ruta = Join-Path $raiz $t
        if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-23dic2026-telefonos") -Destination $ruta -Force }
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
Ok "LISTO: los avisos de llegada o salida ya se pueden armar tambien sobre los telefonos de tu cuenta (panel publicado). En la app, cerra y abri el mapa para verlo."
Write-Host "Si hiciera falta volver atras: copiar los dos archivos .bak-23dic2026-telefonos sobre src\index.ts y src\panel-mapa.txt y correr npx.cmd wrangler deploy." -ForegroundColor Yellow
Write-Host ""
