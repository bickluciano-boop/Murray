# aplicar-sin-senal-persona-panel.ps1 - Ojo Guard MS (servidor): el aviso "No tenemos senal de X" a la familia usa la senal mas reciente de CUALQUIERA de los telefonos principales de la persona.
# Antes: con dos telefonos principales (uno callado y otro activo) el aviso podia repetirse cada 5 min (el activo borraba la marca de "ya avise"). Luciano (30/11/2026). NO cambia el aviso de "dejo de responder" por equipo ni la bateria. Requiere aplicar-cuidado-lugares-panel.ps1.
# Cambia SOLO src\index.ts (respaldo .bak-sensenalpersona). Va en la carpeta del PANEL (la que tiene wrangler.toml). Al final publica el panel solo.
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
if ((Contar (Leer (Join-Path $raiz "src\index.ts")).texto 'function cuidadoVistoPersona') -ne 0) { Avi "Esto ya estaba aplicado. No toco nada."; return }
if ((Contar (Leer (Join-Path $raiz "src\index.ts")).texto 'cuidadoLugarConocido') -eq 0) { Mal "Falta aplicar primero aplicar-cuidado-lugares-panel.ps1."; return }
$cambios = @(
    @('src\index.ts', 'sin senal: funcion que busca la senal mas reciente de la persona', 'async function cuidadoCron(env: Env, ahoraMs = Date.now()) {', '/** La senal mas reciente de CUALQUIERA de los telefonos principales de la persona (mismo correo): el "sin senal" a la familia es sobre la persona, no sobre un telefono. Si uno solo da senal, la persona tiene senal. */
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
async function cuidadoCron(env: Env, ahoraMs = Date.now()) {'),
    @('src\index.ts', 'sin senal: el estado y el silencio miran a la persona, no a un telefono', 'if (calladoMin !== null) {
          if (e.silence_at && Number.isFinite(visto) && visto > Date.parse(e.silence_at)) { e.silence_at = null; cambio = true; }', 'const personaVista = cuidadoVistoPersona(equipos.results, eq.email), vistoPersona = personaVista.ms;
        const calladoPersonaMin = Number.isFinite(vistoPersona) ? (ahoraMs - vistoPersona) / 60_000 : null;
        if (calladoPersonaMin !== null) {
          if (e.silence_at && Number.isFinite(vistoPersona) && vistoPersona > Date.parse(e.silence_at)) { e.silence_at = null; cambio = true; }'),
    @('src\index.ts', 'sin senal: el reloj de silencio usa la senal de la persona', 'const despiertoMin = cuidadoMinutosDespierto(visto, ahoraMs, prefs.tz);', 'const despiertoMin = cuidadoMinutosDespierto(vistoPersona, ahoraMs, prefs.tz);'),
    @('src\index.ts', 'sin senal: la ultima ubicacion es la del telefono visto mas recientemente', 'const lugar = await cuidadoLugarConocido(env, eq.id, eq.email);', 'const lugar = await cuidadoLugarConocido(env, personaVista.id || eq.id, eq.email);'),
    @('src\index.ts', 'sin senal: las horas de silencio son las de la persona', 'const horas = Math.floor(calladoMin / 60), bat =', 'const horas = Math.floor((calladoPersonaMin ?? calladoMin) / 60), bat =')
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
    if (Test-Path ($ruta + ".bak-sensenalpersona")) { Mal ("Ya existe " + $t + ".bak-sensenalpersona. No toco nada."); foreach ($x in $descargas) { $y = (Join-Path $raiz $x[1]) + ".descarga"; if (Test-Path $y) { Remove-Item -LiteralPath $y -Force } }; return }
}
$respaldados = @()
foreach ($t in $tocados) {
    $ruta = Join-Path $raiz $t
    if (Test-Path $ruta) { Copy-Item -LiteralPath $ruta -Destination ($ruta + ".bak-sensenalpersona"); $respaldados += $t }
}
Ok ("Respaldos creados (.bak-sensenalpersona): " + ($respaldados -join ", "))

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
        if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-sensenalpersona") -Destination $ruta -Force }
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
Ok "LISTO: el aviso de sin senal a la familia usa la senal mas reciente de cualquier telefono principal de la persona (se acabo el aviso repetido)."
Write-Host ""
