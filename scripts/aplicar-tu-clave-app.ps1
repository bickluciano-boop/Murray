# aplicar-tu-clave-app.ps1 - App (PROXIMA build, Android e iPhone): "Preparar este telefono" pide "Tu clave" (6 numeros); la "Clave trampa" es opcional y se pone en Ajustes.
# Arregla que en la build 88 nadie nuevo podia activar (la validacion exigia las dos claves y la pantalla las escondia). Cambia App.tsx (respaldo .bak-17dic2026-tuclave). Va en la carpeta de la APP.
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
if (-not (Test-Path (Join-Path $raiz "App.tsx"))) { Mal "No encuentro App.tsx en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "App.tsx")).texto 'Tu clave — 6 números') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
$cambios = @(
    @('App.tsx', 'los carteles de clave dicen Tu clave / Clave trampa y la trampa vacia no frena', '    const errors = validateSettings(normalized);
', '    // La clave trampa es opcional (se pone en Ajustes); los carteles hablan de "Tu clave" y "Clave trampa".
    const errors = validateSettings(normalized)
      .filter((e) => !(normalized.decoyPin.length === 0 && e === "La clave señuelo debe tener seis números."))
      .map((e) =>
        e === "La clave de administrador debe tener seis números."
          ? "Tu clave tiene que tener seis números."
          : e === "La clave señuelo debe tener seis números."
            ? "La clave trampa tiene que tener seis números."
            : e,
      );
'),
    @('App.tsx', 'Tu clave se pide la primera vez y la trampa queda para Ajustes', '          <CollapsibleSection grupo="claves" title="Claves de acceso" defaultOpen={grupoActual === "claves"}>
            <Field
              keyboardType="number-pad"
              label="Clave de administrador — 6 números"
              maxLength={PIN_LENGTH}
              secureTextEntry
              value={draft.adminPin}
              onChangeText={(adminPin) =>
                onChange({ ...draft, adminPin: digitsOnly(adminPin) })
              }
            />
            <Field
              keyboardType="number-pad"
              label="Clave señuelo — 6 números"
              maxLength={PIN_LENGTH}
              secureTextEntry
              value={draft.decoyPin}
              onChangeText={(decoyPin) =>
                onChange({ ...draft, decoyPin: digitsOnly(decoyPin) })
              }
            />
          </CollapsibleSection>
', '          <CollapsibleSection grupo={firstRun ? undefined : "claves"} title={firstRun ? "Tu clave" : "Claves de acceso"} defaultOpen={firstRun || grupoActual === "claves"}>
            <Field
              keyboardType="number-pad"
              label="Tu clave — 6 números"
              maxLength={PIN_LENGTH}
              secureTextEntry
              value={draft.adminPin}
              onChangeText={(adminPin) =>
                onChange({ ...draft, adminPin: digitsOnly(adminPin) })
              }
            />
            <Text style={[styles.fieldHelp, { marginBottom: 10 }]}>
              La usás para abrir Ojo Guard cuando la cara o la huella no te reconocen. Anotala en un lugar seguro.
            </Text>
            {firstRun ? null : (
              <Field
                keyboardType="number-pad"
                label="Clave trampa — 6 números"
                maxLength={PIN_LENGTH}
                secureTextEntry
                value={draft.decoyPin}
                onChangeText={(decoyPin) =>
                  onChange({ ...draft, decoyPin: digitsOnly(decoyPin) })
                }
              />
            )}
          </CollapsibleSection>
'),
    @('App.tsx', 'texto de la galeria de intentos con Clave trampa y Tu clave', '                  El primer intento se registra si usa la clave señuelo. Desde el
                  segundo, se registra cualquier clave incorrecta. La clave del
                  administrador nunca toma una foto.
', '                  El primer intento se registra si usa la clave trampa. Desde el
                  segundo, se registra cualquier clave incorrecta. Tu clave
                  nunca toma una foto.
'),
    @('App.tsx', 'texto al pie de Ajustes sin la palabra administrador', 'Esta pantalla solo se abre con tu clave de administrador, que nunca saca fotos ni registra evidencia.', 'Esta pantalla solo se abre con tu cara, tu huella o tu clave, que nunca sacan fotos ni registran evidencia.')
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
    if (Test-Path ($ruta + ".bak-17dic2026-tuclave")) { Mal ("Ya existe " + $t + ".bak-17dic2026-tuclave. No toco nada."); foreach ($x in $descargas) { $y = (Join-Path $raiz $x[1]) + ".descarga"; if (Test-Path $y) { Remove-Item -LiteralPath $y -Force } }; return }
}
$respaldados = @()
foreach ($t in $tocados) {
    $ruta = Join-Path $raiz $t
    if (Test-Path $ruta) { Copy-Item -LiteralPath $ruta -Destination ($ruta + ".bak-17dic2026-tuclave"); $respaldados += $t }
}
Ok ("Respaldos creados (.bak-17dic2026-tuclave): " + ($respaldados -join ", "))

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
        if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-17dic2026-tuclave") -Destination $ruta -Force }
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
    foreach ($t in $tocados) { $ruta = Join-Path $raiz $t; if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-17dic2026-tuclave") -Destination $ruta -Force } }
    Mal "Restaurado. Mandame esta pantalla."
    return
}
Write-Host ""
Ok "LISTO: la app compila bien. Preparar este telefono pide solo Tu clave; la Clave trampa se pone en Ajustes (sale en la PROXIMA build, Android e iPhone)."
Write-Host ""
