# aplicar-perfil-limpio-app.ps1 - App (PROXIMA build, Android e iPhone). Luciano (01/12/2026): "un poco mas clean, no tan tosco, que uno no tenga que bajar tanto" y "el SOS un poquito mas chiquito, no tan grotesco".
# Perfil: foto y nombre en tarjetas compactas, "Verificar mi identidad" y "Estado del dispositivo" en un renglon, "Borrar mi cuenta" como enlace chico en rojo (sigue pidiendo escribir BORRAR) y sin los botones Guardar cambios / Volver sin guardar.
# SOS: un poco mas angosto y bajo, letra mas chica y que no crece con la fuente aumentada del telefono. Reemplaza src\FotoPerfil.tsx, src\MiNombre.tsx y src\BorrarCuenta.tsx y cambia unas lineas de App.tsx, src\GruposConfiguracion.tsx y src\SosBlock.tsx.
# Requiere aplicar-ajustes-grilla-app.ps1 y aplicar-hub-sin-guardar-app.ps1. Respaldo .bak-perfil. Va en la carpeta de la APP (la que tiene app.json). Si la revision de tipos falla, deja todo como estaba.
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
foreach ($f in @("App.tsx", "src\FotoPerfil.tsx", "src\MiNombre.tsx", "src\BorrarCuenta.tsx", "src\SosBlock.tsx", "src\GruposConfiguracion.tsx")) { if (-not (Test-Path (Join-Path $raiz $f))) { Mal ("No encuentro " + $f + " en esta carpeta."); return } }
if ((Contar (Leer (Join-Path $raiz "App.tsx")).texto 'titulo="Estado del dispositivo"') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
if ((Contar (Leer (Join-Path $raiz "src\GruposConfiguracion.tsx")).texto 'TarjetaIdentidadPerfil') -eq 0) { Mal "Falta aplicar primero aplicar-ajustes-grilla-app.ps1. No toco nada."; return }
$cambios = @(
    @('App.tsx', 'perfil: "Estado del dispositivo" va plegado (un renglon) en vez de seis cuadros abiertos', '          {enGrupo(grupoActual, "perfil") ? (
            <DeviceStatusCard
              deviceName={draft.deviceName}
              isOnline={isOnline}
              lastConnectionAt={lastConnectionAt}
              locationEnabled={draft.locationEnabled}
              oledMode={draft.oledMode !== false}
              preventiveMode={draft.preventiveMode !== false}
              proximityMode={draft.proximityMode === true}
              proximityRadiusMeters={draft.proximityRadiusMeters ?? 10}
            />
          ) : null}', '          {enGrupo(grupoActual, "perfil") ? (
            <Plegable titulo="Estado del dispositivo" paleta={P} abiertoInicial={grupoActual === "todo"}>
              <DeviceStatusCard
                deviceName={draft.deviceName}
                isOnline={isOnline}
                lastConnectionAt={lastConnectionAt}
                locationEnabled={draft.locationEnabled}
                oledMode={draft.oledMode !== false}
                preventiveMode={draft.preventiveMode !== false}
                proximityMode={draft.proximityMode === true}
                proximityRadiusMeters={draft.proximityRadiusMeters ?? 10}
              />
            </Plegable>
          ) : null}'),
    @('App.tsx', 'perfil: sin Guardar cambios ni Volver sin guardar (cada tarjeta ya guarda sola)', '{grupoActual === "identidad" || grupoActual === "actualizacion" || grupoActual === "fotos" || grupoActual === "configuracion" ? null : (', '{grupoActual === "identidad" || grupoActual === "actualizacion" || grupoActual === "fotos" || grupoActual === "configuracion" || grupoActual === "perfil" ? null : ('),
    @('src\GruposConfiguracion.tsx', 'perfil: Verificar mi identidad pasa a ser un renglon', '  const s = estilos(P);
  return (
    <Pressable accessibilityRole="button" accessibilityLabel="Verificar mi identidad. Confirma que eres tú con tu DNI y una selfie" onPress={onPress} style={[s.celdaAncha, { marginBottom: 12 }]}>
      <Image source={ICONOS.identidad} style={s.iconoAncho} resizeMode="contain" />
      <View style={s.celdaAnchaTextos}>
        <Text style={s.celdaAnchaTitulo}>Verificar mi identidad</Text>
        <Text style={s.celdaDetalleIzq}>Confirma que eres tú con tu DNI y una selfie</Text>
      </View>
      <Text style={s.celdaFlecha}>{"\u203a"}</Text>
    </Pressable>
  );
}', '  return (
    <Pressable
      accessibilityRole="button"
      accessibilityLabel="Verificar mi identidad. Confirma que eres tú con tu DNI y una selfie"
      onPress={onPress}
      style={{ alignItems: "center", backgroundColor: P.superficie, borderColor: P.borde, borderRadius: 16, borderWidth: 1, flexDirection: "row", gap: 12, marginBottom: 10, minHeight: 50, paddingHorizontal: 14 }}
    >
      <Image source={ICONOS.identidad} style={{ height: 28, width: 28 }} resizeMode="contain" />
      <Text maxFontSizeMultiplier={1.15} numberOfLines={1} style={{ color: P.texto, flex: 1, fontSize: 15, fontWeight: "700" }}>Verificar mi identidad</Text>
      <Text style={{ color: P.textoMedio, fontSize: 22 }}>{"\u203a"}</Text>
    </Pressable>
  );
}'),
    @('src\SosBlock.tsx', 'sos: caja del boton un poco mas angosta', 'cuadradoCaja: { flex: 1 },', 'cuadradoCaja: { flex: 0.8 },'),
    @('src\SosBlock.tsx', 'sos: boton mas bajo y con la esquina un poco menos redonda', 'borderRadius: 12, flex: 1, justifyContent: "center", minHeight: 38', 'borderRadius: 11, flex: 1, justifyContent: "center", minHeight: 34'),
    @('src\SosBlock.tsx', 'sos: letra de SOS mas chica', 'cuadradoSos: { color: "#ffffff", fontSize: 14, fontWeight: "900", letterSpacing: 1 },', 'cuadradoSos: { color: "#ffffff", fontSize: 12, fontWeight: "900", letterSpacing: 0.8 },'),
    @('src\SosBlock.tsx', 'sos: letra de los segundos mas chica', 'cuadradoSub: { color: "#ffd9d4", fontSize: 10, fontWeight: "800", marginTop: -1 },', 'cuadradoSub: { color: "#ffd9d4", fontSize: 9, fontWeight: "800", marginTop: -1 },'),
    @('src\SosBlock.tsx', 'sos: la letra no crece con la fuente aumentada del telefono (SOS)', '<Text style={s.cuadradoSos}>SOS</Text>', '<Text maxFontSizeMultiplier={1} style={s.cuadradoSos}>SOS</Text>'),
    @('src\SosBlock.tsx', 'sos: la letra no crece con la fuente aumentada del telefono (segundos)', '<Text style={s.cuadradoSub}>{restante ?? 3} s</Text>', '<Text maxFontSizeMultiplier={1} style={s.cuadradoSub}>{restante ?? 3} s</Text>'),
    @('src\SosBlock.tsx', 'sos: la letra no crece con la fuente aumentada del telefono (Estoy bien)', '<Text style={s.cuadradoEstoyBien}>{"Estoy\nbien"}</Text>', '<Text maxFontSizeMultiplier={1} style={s.cuadradoEstoyBien}>{"Estoy\nbien"}</Text>')
)
$descargas = @(
    @('https://raw.githubusercontent.com/bickluciano-boop/Murray/4a88ea3c48b3382267511d375d87f3cdd1dd9116/scripts/app/src/FotoPerfil.tsx', 'src\FotoPerfil.tsx', '13db4ce9851b0c2564659be765afac977097de3acb35587cedce8c6ab780206d'),
    @('https://raw.githubusercontent.com/bickluciano-boop/Murray/4a88ea3c48b3382267511d375d87f3cdd1dd9116/scripts/app/src/MiNombre.tsx', 'src\MiNombre.tsx', '5c4721caa3d1add75403e97b4c4206642a6f1b615c9a4f0a1d26a1997b439e4a'),
    @('https://raw.githubusercontent.com/bickluciano-boop/Murray/4a88ea3c48b3382267511d375d87f3cdd1dd9116/scripts/app/src/BorrarCuenta.tsx', 'src\BorrarCuenta.tsx', '672452ba5f22e5007cde66d68e7fb0f19859a1e5caa76da8fbb817ed6f093c29')
)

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
    if (Test-Path ($ruta + ".bak-perfil")) { Mal ("Ya existe " + $t + ".bak-perfil. No toco nada."); foreach ($x in $descargas) { $y = (Join-Path $raiz $x[1]) + ".descarga"; if (Test-Path $y) { Remove-Item -LiteralPath $y -Force } }; return }
}
$respaldados = @()
foreach ($t in $tocados) {
    $ruta = Join-Path $raiz $t
    if (Test-Path $ruta) { Copy-Item -LiteralPath $ruta -Destination ($ruta + ".bak-perfil"); $respaldados += $t }
}
Ok ("Respaldos creados (.bak-perfil): " + ($respaldados -join ", "))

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
        if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-perfil") -Destination $ruta -Force }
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
    foreach ($t in $tocados) { $ruta = Join-Path $raiz $t; if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-perfil") -Destination $ruta -Force } }
    Mal "Restaurado. Mandame esta pantalla."
    return
}
Write-Host ""
Ok "LISTO: la app compila bien. Perfil mas limpio y SOS mas chico (sale en la PROXIMA build, Android e iPhone)."
Write-Host ""
