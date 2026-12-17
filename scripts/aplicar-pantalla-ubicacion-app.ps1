# aplicar-pantalla-ubicacion-app.ps1 - App (PROXIMA build, Android e iPhone): pantalla propia, con la ilustracion del mapa, antes del cartel de ubicacion del telefono.
# Cambia App.tsx (respaldo .bak-17dic2026-pantallaubi). Va en la carpeta de la APP.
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
if ((Contar (Leer (Join-Path $raiz "App.tsx")).texto 'function explicarUbicacion') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
$cambios = @(
    @('App.tsx', 'estado de la pantalla de ubicacion', '  const [alertState, setAlertState] = useState<AlertState>("idle");
', '  const [alertState, setAlertState] = useState<AlertState>("idle");
  const [ubicacionPorExplicar, setUbicacionPorExplicar] = useState<(() => void) | null>(null);
'),
    @('App.tsx', 'funcion que espera el Continuar', '  async function persistDraft() {
', '  // Muestra la pantalla de ubicacion y espera el Continuar antes de pedir el permiso al telefono.
  function explicarUbicacion(): Promise<void> {
    return new Promise<void>((resolver) => {
      setUbicacionPorExplicar(() => () => resolver());
    });
  }

  async function persistDraft() {
'),
    @('App.tsx', 'la pantalla sale antes del cartel de ubicacion', '      const locationPermission = await Location.requestForegroundPermissionsAsync();
', '      const ubicacionPrevia = await Location.getForegroundPermissionsAsync();
      if (!ubicacionPrevia.granted && ubicacionPrevia.canAskAgain !== false) await explicarUbicacion();
      const locationPermission = await Location.requestForegroundPermissionsAsync();
'),
    @('App.tsx', 'la pantalla de ubicacion se dibuja junto a la de preparar', '  if (screen === "setup" || screen === "settings") {
    return (
      <SetupScreen
', '  // Pantalla propia antes del cartel del teléfono: explica para qué se pide la ubicación (con la ilustración del mapa).
  const pantallaUbicacion = ubicacionPorExplicar ? (
    <Modal animationType="fade" presentationStyle="fullScreen" visible onRequestClose={() => undefined}>
      <SafeAreaView style={styles.setupRoot}>
        <View style={{ flex: 1, padding: 24, justifyContent: "space-between" }}>
          <View style={{ gap: 18 }}>
            <View style={{ width: "100%", aspectRatio: 1000 / 753, borderRadius: 28, overflow: "hidden" }}>
              <Image source={require("./assets/presentacion/familia.jpg")} style={{ width: "100%", height: "100%" }} resizeMode="cover" />
            </View>
            <Text style={styles.setupTitle}>Para que tu familia te vea en el mapa</Text>
            <Text style={[styles.fieldHelp, { fontSize: 16, lineHeight: 23 }]}>
              Ojo Guard te va a pedir permiso para usar tu ubicación. Así tu familia te ve en el mapa y vos podés encontrar tu teléfono si lo perdés.
            </Text>
            <Text style={[styles.fieldHelp, { fontSize: 16, lineHeight: 23 }]}>
              {Platform.OS === "ios"
                ? "Cuando el teléfono te lo pregunte, permitila. Después elegí «Siempre»: así podés encontrarlo aunque la app esté cerrada."
                : "Cuando el teléfono te lo pregunte, permitila. Después te llevamos a la configuración para que elijas «Permitir todo el tiempo»: así podés encontrarlo aunque la app esté cerrada."}
            </Text>
          </View>
          <Pressable
            onPress={() => {
              const seguir = ubicacionPorExplicar;
              setUbicacionPorExplicar(null);
              setTimeout(() => seguir?.(), 450);
            }}
            style={styles.primaryButton}
          >
            <Text style={styles.primaryButtonText}>Continuar</Text>
          </Pressable>
        </View>
      </SafeAreaView>
    </Modal>
  ) : null;

  if (screen === "setup" || screen === "settings") {
    return (
      <>
      {pantallaUbicacion}
      <SetupScreen
'),
    @('App.tsx', 'cierre del fragmento', '            : undefined
        }
      />
    );
  }

  return (
', '            : undefined
        }
      />
      </>
    );
  }

  return (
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
    if (Test-Path ($ruta + ".bak-17dic2026-pantallaubi")) { Mal ("Ya existe " + $t + ".bak-17dic2026-pantallaubi. No toco nada."); foreach ($x in $descargas) { $y = (Join-Path $raiz $x[1]) + ".descarga"; if (Test-Path $y) { Remove-Item -LiteralPath $y -Force } }; return }
}
$respaldados = @()
foreach ($t in $tocados) {
    $ruta = Join-Path $raiz $t
    if (Test-Path $ruta) { Copy-Item -LiteralPath $ruta -Destination ($ruta + ".bak-17dic2026-pantallaubi"); $respaldados += $t }
}
Ok ("Respaldos creados (.bak-17dic2026-pantallaubi): " + ($respaldados -join ", "))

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
        if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-17dic2026-pantallaubi") -Destination $ruta -Force }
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
    foreach ($t in $tocados) { $ruta = Join-Path $raiz $t; if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-17dic2026-pantallaubi") -Destination $ruta -Force } }
    Mal "Restaurado. Mandame esta pantalla."
    return
}
Write-Host ""
Ok "LISTO: la app compila bien. Antes del cartel de ubicacion del telefono sale una pantalla propia con el mapa (sale en la PROXIMA build, Android e iPhone)."
Write-Host ""
