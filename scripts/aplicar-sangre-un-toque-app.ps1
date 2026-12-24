# aplicar-sangre-un-toque-app.ps1 - App (PROXIMA build, Android e iPhone): tarjeta de salud, primer cambio: el grupo sanguineo (con su factor + o -) se elige en un solo toque.
# Cambia archivos de src\ (respaldo .bak-24dic2026-sangre en cada uno). Va en la carpeta de la APP. Si una frase no coincide, no toca nada.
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

if (-not (Test-Path (Join-Path $raiz "app.json")) -or (Test-Path (Join-Path $raiz "wrangler.toml"))) { Mal "Abri PowerShell en la carpeta de la APP (la que tiene app.json), no la del panel."; return }
Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "src\TarjetaSaludPantalla.tsx"))) { Mal "No encuentro src\TarjetaSaludPantalla.tsx en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "src\TarjetaSaludPantalla.tsx")).texto 'const elegido = b.sangre === s.valor && b.factor === s.factor;') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
$cambios = @(
    @('src\TarjetaSaludPantalla.tsx', 'sangre: lista con el factor puesto (A+, A-, B+, B-, AB+, AB-, O+, O-, No se)', 'const SANGRES: Array<{ valor: GrupoSangre; texto: string }> = [
  { valor: "A", texto: "A" },
  { valor: "B", texto: "B" },
  { valor: "AB", texto: "AB" },
  { valor: "O", texto: "O" },
  { valor: "no-se", texto: "No sé" },
];
', 'const SANGRES: Array<{ valor: GrupoSangre; factor: FactorSangre; texto: string }> = [
  { valor: "A", factor: "+", texto: "A+" },
  { valor: "A", factor: "-", texto: "A−" },
  { valor: "B", factor: "+", texto: "B+" },
  { valor: "B", factor: "-", texto: "B−" },
  { valor: "AB", factor: "+", texto: "AB+" },
  { valor: "AB", factor: "-", texto: "AB−" },
  { valor: "O", factor: "+", texto: "O+" },
  { valor: "O", factor: "-", texto: "O−" },
  { valor: "no-se", factor: "", texto: "No sé" },
];
'),
    @('src\TarjetaSaludPantalla.tsx', 'sangre: un solo toque en el formulario (sin segunda fila Positivo / Negativo)', '        {bloque(
          "Grupo sanguíneo",
          <View style={{ gap: 10 }}>
            <View style={{ flexDirection: "row", flexWrap: "wrap", gap: 8 }}>
              {SANGRES.map((s) => chip(s.texto, b.sangre === s.valor, () => setBorrador((x) => ({ ...x, sangre: x.sangre === s.valor ? "" : s.valor, factor: s.valor === "no-se" ? "" : x.factor }))))}
            </View>
            {b.sangre && b.sangre !== "no-se" ? (
              <View style={{ flexDirection: "row", gap: 8 }}>
                {(["+", "-"] as FactorSangre[]).map((f) => chip(f === "+" ? "Positivo (+)" : "Negativo (−)", b.factor === f, () => cambiar("factor", b.factor === f ? "" : f)))}
              </View>
            ) : null}
          </View>,
        )}
', '        {bloque(
          "Grupo sanguíneo",
          <View style={{ flexDirection: "row", flexWrap: "wrap", gap: 8 }}>
            {SANGRES.map((s) => {
              const elegido = b.sangre === s.valor && b.factor === s.factor;
              return chip(s.texto, elegido, () => setBorrador((x) => ({ ...x, sangre: elegido ? "" : s.valor, factor: elegido ? "" : s.factor })));
            })}
          </View>,
        )}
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
    if (Test-Path ($ruta + ".bak-24dic2026-sangre")) { Mal ("Ya existe " + $t + ".bak-24dic2026-sangre. No toco nada."); foreach ($x in $descargas) { $y = (Join-Path $raiz $x[1]) + ".descarga"; if (Test-Path $y) { Remove-Item -LiteralPath $y -Force } }; return }
}
$respaldados = @()
foreach ($t in $tocados) {
    $ruta = Join-Path $raiz $t
    if (Test-Path $ruta) { Copy-Item -LiteralPath $ruta -Destination ($ruta + ".bak-24dic2026-sangre"); $respaldados += $t }
}
Ok ("Respaldos creados (.bak-24dic2026-sangre): " + ($respaldados -join ", "))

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
        if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-24dic2026-sangre") -Destination $ruta -Force }
        elseif (Test-Path $ruta) { Remove-Item -LiteralPath $ruta -Force }
    }
    Mal "Restaurado. Mandame esta pantalla."
    return
}
Write-Host ""
Ok "Archivos listos. Reviso que la app compile (puede tardar un minuto)..."
& npx.cmd tsc --noEmit
if ($LASTEXITCODE -ne 0) {
    Mal "La revision de tipos encontro errores (arriba). Dejo todo como estaba."
    foreach ($t in $tocados) { $ruta = Join-Path $raiz $t; if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-24dic2026-sangre") -Destination $ruta -Force } }
    Mal "Restaurado. Mandame esta pantalla."
    return
}
Write-Host ""
Ok "LISTO: la app compila bien. En la tarjeta de salud el grupo sanguineo se elige con un solo toque (A+, A-, B+, B-, AB+, AB-, O+, O-, No se). Sale en la PROXIMA build, Android e iPhone."
Write-Host ""
