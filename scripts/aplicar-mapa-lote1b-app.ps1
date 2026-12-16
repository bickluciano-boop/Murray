# aplicar-mapa-lote1b-app.ps1 - App (PROXIMA build): lote 1b del mapa (lista de cambios del 16/12/2026): sin cartel de iPhone en ingles, ubicacion al abrir (haya o no familia), el Inicio no recarga el mapa, pestana Panel neutra, "Cargando tu mapa".
# Cambia src\MapaEnApp.tsx, src\familyLocation.ts, src\GruposConfiguracion.tsx y App.tsx (respaldo .bak-16dic2026-lote1b en cada uno). Va en la carpeta de la APP. Si la revision de tipos falla, deja todo como estaba.
# Antes de construir tiene que estar publicado el panel: aplicar-mapa-lote1b-panel.ps1 (Worker c4dc0e0c, ya aplicado). No toca nada nativo: sale en la PROXIMA build.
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
foreach ($t in @("App.tsx", "src\MapaEnApp.tsx", "src\familyLocation.ts", "src\GruposConfiguracion.tsx")) { if (-not (Test-Path (Join-Path $raiz $t))) { Mal ("No encuentro " + $t + " en esta carpeta."); return } }
if ((Contar (Leer (Join-Path $raiz "src\MapaEnApp.tsx")).texto '__OJO_APP_UBICACION__') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
$cambios = @(
    @('src\GruposConfiguracion.tsx', 'barra: Panel no parece la pestana activa (boton)', 'style={[s.barraItem, s.barraPanel, abriendo && s.barraPanelApagado]}', 'style={[s.barraItem, abriendo && s.barraPanelApagado]}'),
    @('src\GruposConfiguracion.tsx', 'barra: Panel no parece la pestana activa (texto)', 'style={[s.barraTexto, s.barraTextoActivo]}>{abriendo', 'style={s.barraTexto}>{abriendo'),
    @('src\MapaEnApp.tsx', 'mapa: importar expo-location', 'import { WebView, type WebViewMessageEvent } from "react-native-webview";', 'import * as Location from "expo-location";
import { WebView, type WebViewMessageEvent } from "react-native-webview";'),
    @('src\MapaEnApp.tsx', 'mapa: referencias a la ventana y a la ultima posicion', '  const listoRef = useRef(false);', '  const listoRef = useRef(false);
  // La ventana del mapa y la ultima posicion del telefono: la app mide la ubicacion y se la pasa al mapa (la pagina no la pide, asi iPhone no muestra su cartel en ingles).
  const webRef = useRef<WebView>(null);
  const posRef = useRef<{ lat: number; lng: number; precision: number } | null>(null);'),
    @('src\MapaEnApp.tsx', 'mapa: pasarle la ubicacion al mapa', '  useEffect(() => {
    listoRef.current = estado === "listo";
  }, [estado]);', '  useEffect(() => {
    listoRef.current = estado === "listo";
  }, [estado]);

  // Ubicacion de quien mira el mapa ("Donde estoy yo", "Cerca de vos"): la mide la app (necesita el permiso de ubicacion, sin pedirlo aca) y se la pasa al mapa.
  useEffect(() => {
    let activo = true;
    let suscripcion: Location.LocationSubscription | null = null;
    const pasar = (posicion: Location.LocationObject) => {
      const punto = {
        lat: posicion.coords.latitude,
        lng: posicion.coords.longitude,
        precision: Math.max(0, Number(posicion.coords.accuracy) || 0),
      };
      posRef.current = punto;
      webRef.current?.injectJavaScript(
        `try { window.__ojoPosInicial = ${JSON.stringify(punto)}; if (window.__ojoPos) window.__ojoPos(window.__ojoPosInicial); } catch (e) {} true;`,
      );
    };
    void (async () => {
      try {
        const permiso = await Location.getForegroundPermissionsAsync();
        if (!permiso.granted || !activo) return;
        const ultima = await Location.getLastKnownPositionAsync().catch(() => null);
        if (ultima && activo) pasar(ultima);
        const nueva = await Location.watchPositionAsync(
          { accuracy: Location.Accuracy.Balanced, timeInterval: 10_000, distanceInterval: 15 },
          pasar,
        );
        if (activo) suscripcion = nueva;
        else nueva.remove();
      } catch {
        // Sin permiso o sin GPS: el mapa sigue andando, solo sin "Donde estoy yo".
      }
    })();
    return () => {
      activo = false;
      suscripcion?.remove();
    };
  }, []);'),
    @('src\MapaEnApp.tsx', 'mapa: referencia a la ventana', '          key={carga}
          source={{ uri: destino }}', '          key={carga}
          ref={webRef}
          source={{ uri: destino }}'),
    @('src\MapaEnApp.tsx', 'mapa: avisarle a la pagina que la app mide la ubicacion', 'injectedJavaScriptBeforeContentLoaded={`try { localStorage.setItem("ojo_ms_tema", "${tema}"); } catch (e) {} true;`}', 'injectedJavaScriptBeforeContentLoaded={`try { localStorage.setItem("ojo_ms_tema", "${tema}"); } catch (e) {} try { window.__OJO_APP_UBICACION__ = true; window.__ojoPosInicial = ${JSON.stringify(posRef.current)}; } catch (e) {} true;`}'),
    @('src\MapaEnApp.tsx', 'mapa: la pagina ya no pide la ubicacion a iPhone', '          domStorageEnabled
          geolocationEnabled
', '          domStorageEnabled
'),
    @('src\MapaEnApp.tsx', 'mapa: Cargando tu mapa', 'Cargando el mapa', 'Cargando tu mapa'),
    @('src\familyLocation.ts', 'ubicacion: se manda al abrir aunque no haya familia', '  const enrollment = await loadNativeEnrollment().catch(() => null);
  let comparte = false;', '  const enrollment = await loadNativeEnrollment().catch(() => null);
  // Una ubicacion actual apenas se abre la app, HAYA O NO FAMILIA (16/12/2026: un iPhone sin familia nunca mandaba y su propio mapa mostraba la ubicacion de hace horas).
  // Alcanza con el permiso "Mientras uso la app"; sin permiso no pasa nada.
  if (enrollment) {
    await mandarUbicacionActual(enrollment).catch(() => undefined);
  }
  let comparte = false;'),
    @('src\familyLocation.ts', 'ubicacion: ya no se manda de nuevo mas abajo', '  if (enrollment) await mandarUbicacionActual(enrollment).catch(() => undefined);', '  // (La ubicacion actual ya se mando mas arriba, haya o no familia.)'),
    @('src\familyLocation.ts', 'ubicacion: cada cuanto se renueva con la app abierta', 'const REVISAR_CADA_MS = 60_000;', 'const REVISAR_CADA_MS = 60_000;
// Con la app abierta se renueva la ubicacion cada 2 minutos (quieto, iPhone no manda ninguna por su cuenta).
const RENOVAR_ABIERTA_MS = 2 * 60_000;'),
    @('src\familyLocation.ts', 'ubicacion: funcion que renueva con la app abierta', 'let ultimaRevision = 0;', 'let ultimaRevision = 0;

/** Con la app abierta: una ubicacion actual cada tanto (sin mirar la familia). */
async function mandarUbicacionPeriodica() {
  const enrollment = await loadNativeEnrollment().catch(() => null);
  if (enrollment) await mandarUbicacionActual(enrollment).catch(() => undefined);
}'),
    @('src\familyLocation.ts', 'ubicacion: reloj mientras la app esta abierta', '  void adjustFamilyLocation();
  const suscripcion = AppState.addEventListener("change", (estado) => {
    if (estado === "active" && Date.now() - ultimaRevision >= REVISAR_CADA_MS) void adjustFamilyLocation();
  });
  return () => suscripcion.remove();', '  void adjustFamilyLocation();
  const suscripcion = AppState.addEventListener("change", (estado) => {
    if (estado === "active" && Date.now() - ultimaRevision >= REVISAR_CADA_MS) void adjustFamilyLocation();
  });
  const reloj = setInterval(() => {
    if (AppState.currentState === "active") void mandarUbicacionPeriodica();
  }, RENOVAR_ABIERTA_MS);
  return () => {
    suscripcion.remove();
    clearInterval(reloj);
  };'),
    @('App.tsx', 'App: el Inicio queda armado (principio)', '  if (!firstRun && grupoActual === null) {
    return (
      <SafeAreaView style={styles.setupRoot}>', '  // El Inicio (el mapa) queda SIEMPRE armado y solo se esconde en Perfil y Ajustes: asi el mapa no vuelve a cargar de cero al tocar Inicio.
  const esInicio = !firstRun && grupoActual === null;
  const vistaInicio = !firstRun ? (
      <SafeAreaView style={esInicio ? styles.setupRoot : [styles.setupRoot, { display: "none" }]}>'),
    @('App.tsx', 'App: el Inicio queda armado (medio)', '        {barraInferior}
      </SafeAreaView>
    );
  }

  return (
    <SafeAreaView style={styles.setupRoot}>', '        {esInicio ? barraInferior : null}
      </SafeAreaView>
  ) : null;

  return (
    <View style={{ flex: 1 }}>
      {vistaInicio}
      {esInicio ? null : (
    <SafeAreaView style={styles.setupRoot}>'),
    @('App.tsx', 'App: el Inicio queda armado (final)', '      {!firstRun ? barraInferior : null}
    </SafeAreaView>
  );
}', '      {!firstRun ? barraInferior : null}
    </SafeAreaView>
      )}
    </View>
  );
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
    if (Test-Path ($ruta + ".bak-16dic2026-lote1b")) { Mal ("Ya existe " + $t + ".bak-16dic2026-lote1b. No toco nada."); foreach ($x in $descargas) { $y = (Join-Path $raiz $x[1]) + ".descarga"; if (Test-Path $y) { Remove-Item -LiteralPath $y -Force } }; return }
}
$respaldados = @()
foreach ($t in $tocados) {
    $ruta = Join-Path $raiz $t
    if (Test-Path $ruta) { Copy-Item -LiteralPath $ruta -Destination ($ruta + ".bak-16dic2026-lote1b"); $respaldados += $t }
}
Ok ("Respaldos creados (.bak-16dic2026-lote1b): " + ($respaldados -join ", "))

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
        if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-16dic2026-lote1b") -Destination $ruta -Force }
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
    foreach ($t in $tocados) { $ruta = Join-Path $raiz $t; if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-16dic2026-lote1b") -Destination $ruta -Force } }
    Mal "Restaurado. Mandame esta pantalla."
    return
}
Write-Host ""
Ok "LISTO: la app compila bien. Mapa sin cartel en ingles, ubicacion al abrir, Inicio que no recarga y pestana Panel neutra: sale en la PROXIMA build (con el panel lote 1b ya publicado)."
Write-Host ""
