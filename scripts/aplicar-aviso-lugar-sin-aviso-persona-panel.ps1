# aplicar-aviso-lugar-sin-aviso-persona-panel.ps1 - Ojo Guard MS (panel, sin build de la app): al armar un aviso de llegada o salida ya no se le manda ningun aviso a la persona.
# Pedido de Luciano (23/12/2026): "a ella no le tiene que llegar un aviso de pedido; solo ella autoriza una sola vez que yo pueda verla y con eso alcanza". El aviso cuando llega o sale le llega solo a quien lo armo (no cambia).
# Tambien: el cartel del radio dice "Cuantos metros alrededor del lugar?" con una linea que explica el circulo, y el texto de abajo del cuadro ya no promete un aviso a la persona.
# NO cambian: Ubicar ahora (ya dice Actualizando app), Hacer sonar, Foto y audio, Modo perdido, SOS ni el aviso "miro tu recorrido" (ese sigue siendo una opcion que decide el adulto).
# Cambia SOLO src\index.ts y src\panel-mapa.txt (respaldo .bak-23dic2026-avisos). Va en la carpeta del PANEL (la que tiene wrangler.toml). Antes de tocar nada comprueba que el mapa es la version probada; despues comprueba la sintaxis con node y la huella final. Al final publica el panel solo (produccion).
# Para volver atras: copiar src\index.ts.bak-23dic2026-avisos sobre src\index.ts y src\panel-mapa.txt.bak-23dic2026-avisos sobre src\panel-mapa.txt, y correr npx.cmd wrangler deploy.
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
$huellaBase = "9f37c7ac2b701ed8c70f26706dcf20db986cb68a2c922117b012bb22e21e3f22"
$huellaFinal = "6af553ed9ae6482f2a0f9f5e4c9f4d49aa389f507433ed0dd40450aa9bd9b459"

if (-not (Test-Path (Join-Path $raiz "wrangler.toml"))) { Mal "Abri PowerShell en la carpeta del PANEL (la que tiene wrangler.toml), no la de la app."; return }
Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "src\panel-mapa.txt"))) { Mal "No encuentro src\panel-mapa.txt en esta carpeta."; return }
if (-not (Test-Path (Join-Path $raiz "src\index.ts"))) { Mal "No encuentro src\index.ts en esta carpeta."; return }
$mapaTexto = (Leer (Join-Path $raiz "src\panel-mapa.txt")).texto
$indexTexto = (Leer (Join-Path $raiz "src\index.ts")).texto
if (((Contar $mapaTexto 'Cuántos metros alrededor del lugar') -ne 0) -or ((Contar $indexTexto 'al armar un aviso de lugar NO se le manda nada') -ne 0)) { Avi "Esto ya estaba aplicado (todo o en parte). No toco nada."; return }
if ((ShaTexto $mapaTexto) -ne $huellaBase) { Mal ("El mapa de esta carpeta no es la version que probe (largo " + $mapaTexto.Length + "). No toco nada. Mandame esta pantalla."); return }
Ok "El mapa es la version que probe"
$cambios = @(
    @('src\index.ts', 'armar un aviso de lugar: ya no se le manda nada a la persona', '  // La persona se entera de que le pusieron un aviso (como en Buscar).
  const comoMeVe = await familyNameSeenBy(env, email, target.email);
  const texto = `${comoMeVe} va a recibir un aviso cuando ${onArrive ? "llegues a" : "salgas de"} ${name}.`;
  for (const token of await pushTokensOf(env, target.email)) await sendExpoNotice(token, "Ojo Guard", texto).catch(() => false);', '  // 23/12/2026 (pedido de Luciano): al armar un aviso de lugar NO se le manda nada a la persona. Ella da su permiso una sola vez y no recibe un aviso por cada pedido.
  // El aviso de llegada o salida le llega solo a quien lo armo (ver familyAlertsCheck).'),
    @('src\panel-mapa.txt', 'cuadro de avisos: cartel del radio en metros', '<p class="ogm-dlg-sub">¿Qué tan grande?</p>', '<p class="ogm-dlg-sub">¿Cuántos metros alrededor del lugar?</p>
      <p class="ogm-dlg-txt" style="margin-bottom:8px">Es el círculo alrededor del lugar: el aviso sale cuando la persona entra en él (llegue a) o se aleja de él (salga de).</p>'),
    @('src\panel-mapa.txt', 'cuadro de avisos: ya no se le avisa a la persona', '<p class="ogm-dlg-txt">Cuando lo guardes, ${esc(d.persona)} recibe una notificación en su teléfono avisándole que vas a recibir este aviso. Nada queda oculto.</p>', '<p class="ogm-dlg-txt">No se le manda nada a ${esc(d.persona)} al guardar este aviso. Cuando ${d.llegue ? "llegue" : "salga"}, el aviso te llega solo a vos.</p>'),
    @('src\panel-mapa.txt', 'comentario del codigo de avisos', '// "avísame cuando llegue / salga de tal lugar". El aviso te llega a ti, y esa persona se entera
// de que lo armaste (ver familyAlertsCheck y remoteFamilyAlerts en src/index.ts).', '// "avísame cuando llegue / salga de tal lugar". El aviso te llega solo a ti: a esa persona no se le manda nada
// al armarlo (decision de Luciano, 23/12/2026; ver familyAlertsCheck y remoteFamilyAlerts en src/index.ts).')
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
    if (Test-Path ($ruta + ".bak-23dic2026-avisos")) { Mal ("Ya existe " + $t + ".bak-23dic2026-avisos. No toco nada."); foreach ($x in $descargas) { $y = (Join-Path $raiz $x[1]) + ".descarga"; if (Test-Path $y) { Remove-Item -LiteralPath $y -Force } }; return }
}
$respaldados = @()
foreach ($t in $tocados) {
    $ruta = Join-Path $raiz $t
    if (Test-Path $ruta) { Copy-Item -LiteralPath $ruta -Destination ($ruta + ".bak-23dic2026-avisos"); $respaldados += $t }
}
Ok ("Respaldos creados (.bak-23dic2026-avisos): " + ($respaldados -join ", "))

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
        if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-23dic2026-avisos") -Destination $ruta -Force }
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
Ok "LISTO: al armar un aviso de llegada o salida ya no se le manda nada a la persona, y el cartel del radio dice cuantos metros alrededor del lugar (panel publicado). En la app, cerra y abri el mapa para verlo."
Write-Host "Si hiciera falta volver atras: copiar los dos archivos .bak-23dic2026-avisos sobre src\index.ts y src\panel-mapa.txt y correr npx.cmd wrangler deploy." -ForegroundColor Yellow
Write-Host ""
