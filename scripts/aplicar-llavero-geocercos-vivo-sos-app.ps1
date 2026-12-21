# aplicar-llavero-geocercos-vivo-sos-app.ps1 - App (PROXIMA build iPhone): zonas, ubicacion en vivo y SOS dejan de confundir "no se pudo leer el llavero" con "no hay vinculo".
# Antes, si el llavero no se podia leer, las zonas y la ubicacion en vivo se apagaban solas y el SOS decia "no esta vinculado" aunque lo estuviera.
# Cambia src\familyGeofence.ts, src\liveLocation.ts y src\sosTask.ts (respaldos .bak-21dic2026-llavero2). Requiere aplicar-llavero-segundo-plano-app.ps1. Va en la carpeta de la APP. No toca el panel.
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
foreach ($f in @("src\remoteStorage.ts", "src\familyGeofence.ts", "src\liveLocation.ts", "src\sosTask.ts")) {
    if (-not (Test-Path (Join-Path $raiz $f))) { Mal ("No encuentro " + $f + " en esta carpeta."); return }
}
if ((Contar (Leer (Join-Path $raiz "src\remoteStorage.ts")).texto 'ENROLLMENT_KEY_V2') -eq 0) { Mal "Falta aplicar primero aplicar-llavero-segundo-plano-app.ps1. No toco nada."; return }
if ((Contar (Leer (Join-Path $raiz "src\liveLocation.ts")).texto 'lecturaVinculo') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
$cambios = @(
    @('src\familyGeofence.ts', 'renovar zonas: no apagar si el llavero no se puede leer', '    const enrollment = await loadNativeEnrollment().catch(() => null);
    if (!enrollment) {
      await stopFamilyGeofences();
      return;
    }
    const lugares = await pedirLugares(enrollment).catch(() => null);', '    // 21/12/2026: un error al leer el llavero (iPhone recien reiniciado y sin desbloquear) no es "sin vinculo": se dejan las zonas como estan en vez de apagarlas.
    const lecturaVinculo = await loadNativeEnrollment().then(
      (vinculo) => ({ leido: true as const, vinculo }),
      () => ({ leido: false as const, vinculo: null }),
    );
    if (!lecturaVinculo.leido) return;
    const enrollment = lecturaVinculo.vinculo;
    if (!enrollment) {
      await stopFamilyGeofences();
      return;
    }
    const lugares = await pedirLugares(enrollment).catch(() => null);'),
    @('src\familyGeofence.ts', 'cruzar un borde: no apagar si el llavero no se puede leer', '    const enrollment = await loadNativeEnrollment().catch(() => null);
    if (!enrollment) {
      await stopFamilyGeofences();
      return;
    }
    const position =', '    // 21/12/2026: igual que arriba: si el llavero no se puede leer, este aviso se pierde pero las zonas siguen registradas.
    const lecturaVinculo = await loadNativeEnrollment().then(
      (vinculo) => ({ leido: true as const, vinculo }),
      () => ({ leido: false as const, vinculo: null }),
    );
    if (!lecturaVinculo.leido) return;
    const enrollment = lecturaVinculo.vinculo;
    if (!enrollment) {
      await stopFamilyGeofences();
      return;
    }
    const position ='),
    @('src\liveLocation.ts', 'ubicacion en vivo: no apagar si el llavero no se puede leer', '    const enrollment = await loadNativeEnrollment().catch(() => null);
    if (!enrollment) {
      await stopLiveLocation("sin vinculo");
      return;
    }', '    // 21/12/2026: un error al leer el llavero (iPhone recien reiniciado y sin desbloquear) no es "sin vinculo": se salta este punto y el seguimiento en vivo sigue.
    const lecturaVinculo = await loadNativeEnrollment().then(
      (vinculo) => ({ leido: true as const, vinculo }),
      () => ({ leido: false as const, vinculo: null }),
    );
    if (!lecturaVinculo.leido) return;
    const enrollment = lecturaVinculo.vinculo;
    if (!enrollment) {
      await stopLiveLocation("sin vinculo");
      return;
    }'),
    @('src\sosTask.ts', 'SOS: distinguir "no se pudo leer" de "no esta vinculado"', '    const enrollment = await loadNativeEnrollment().catch(() => null);
    if (!enrollment) {
      await avisar("No se pudo mandar el SOS", "Este teléfono no está vinculado al panel de Ojo Guard.");
      return;
    }', '    // 21/12/2026: antes un error al leer el llavero se mostraba como "no esta vinculado", que es falso y confunde en una emergencia.
    const lecturaVinculo = await loadNativeEnrollment().then(
      (vinculo) => ({ leido: true as const, vinculo }),
      () => ({ leido: false as const, vinculo: null }),
    );
    if (!lecturaVinculo.leido) {
      await avisar(
        "No se pudo mandar el SOS",
        "No se pudo leer el vínculo de este teléfono con Ojo Guard (por ejemplo, si el iPhone se acaba de reiniciar y todavía no lo desbloqueaste). Desbloqueá el iPhone y probá de nuevo.",
      );
      return;
    }
    const enrollment = lecturaVinculo.vinculo;
    if (!enrollment) {
      await avisar("No se pudo mandar el SOS", "Este teléfono no está vinculado al panel de Ojo Guard.");
      return;
    }')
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
    if (Test-Path ($ruta + ".bak-21dic2026-llavero2")) { Mal ("Ya existe " + $t + ".bak-21dic2026-llavero2. No toco nada."); foreach ($x in $descargas) { $y = (Join-Path $raiz $x[1]) + ".descarga"; if (Test-Path $y) { Remove-Item -LiteralPath $y -Force } }; return }
}
$respaldados = @()
foreach ($t in $tocados) {
    $ruta = Join-Path $raiz $t
    if (Test-Path $ruta) { Copy-Item -LiteralPath $ruta -Destination ($ruta + ".bak-21dic2026-llavero2"); $respaldados += $t }
}
Ok ("Respaldos creados (.bak-21dic2026-llavero2): " + ($respaldados -join ", "))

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
        if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-21dic2026-llavero2") -Destination $ruta -Force }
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
    foreach ($t in $tocados) { $ruta = Join-Path $raiz $t; if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-21dic2026-llavero2") -Destination $ruta -Force } }
    Mal "Restaurado. Mandame esta pantalla."
    return
}
Write-Host ""
Ok "LISTO: la app compila bien. Zonas, ubicacion en vivo y SOS ya no se apagan ni mienten si el llavero no se puede leer. Sale en la PROXIMA build de iPhone."
Write-Host ""
