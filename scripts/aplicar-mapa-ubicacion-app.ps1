# aplicar-mapa-ubicacion-app.ps1 - App (PROXIMA build, Android e iPhone): el mapa deja de pedirle permiso de ubicacion "al sitio"; la app le pasa su propia posicion (se conserva la distancia).
# Cambia src\MapaEnApp.tsx (respaldo .bak-18dic2026-mapaubic). Va en la carpeta de la APP (la que tiene app.json). Requiere aplicar-mapa-renueva-app.ps1 antes.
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
if (-not (Test-Path (Join-Path $raiz "src\MapaEnApp.tsx"))) { Mal "No encuentro src\MapaEnApp.tsx en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "src\MapaEnApp.tsx")).texto 'const PUENTE_UBICACION') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
$cambios = @(
    @('src\MapaEnApp.tsx', 'mapa ubicacion: import de expo-location', 'import { WebView, type WebViewMessageEvent } from "react-native-webview";
', 'import * as Location from "expo-location";
import { WebView, type WebViewMessageEvent } from "react-native-webview";
'),
    @('src\MapaEnApp.tsx', 'mapa ubicacion: puente que reemplaza navigator.geolocation', 'const RENOVAR_MS = 20 * 60_000;
', 'const RENOVAR_MS = 20 * 60_000;

/**
 * Puente de ubicacion: la pagina del mapa llama a navigator.geolocation (para las distancias "de vos"). En el iPhone eso hace que el sistema pregunte
 * "este sitio quiere usar tu ubicacion" cada vez que el mapa carga. Este codigo corre ANTES de la pagina y reemplaza navigator.geolocation: la pagina
 * sigue llamando igual, pero la posicion se la manda la app (que ya tiene el permiso) con window.__ojoPos / window.__ojoPosError.
 */
const PUENTE_UBICACION = `(function () {
  try {
    var esperando = {};
    var proximo = 0;
    var ultima = null;
    function aPosicion(p) {
      return { coords: { latitude: p.lat, longitude: p.lng, accuracy: p.acc, altitude: null, altitudeAccuracy: null, heading: null, speed: null }, timestamp: Date.now() };
    }
    function avisar(tipo) {
      try { window.ReactNativeWebView.postMessage(JSON.stringify({ tipo: tipo })); } catch (e) {}
    }
    window.__ojoPos = function (p) {
      ultima = p;
      Object.keys(esperando).forEach(function (k) {
        var e = esperando[k];
        try { e.ok(aPosicion(p)); } catch (x) {}
        if (e.una) delete esperando[k];
      });
    };
    window.__ojoPosError = function () {
      Object.keys(esperando).forEach(function (k) {
        var e = esperando[k];
        try { if (e.err) e.err({ code: 1, message: "Ubicación no disponible" }); } catch (x) {}
        if (e.una) delete esperando[k];
      });
    };
    var puente = {
      getCurrentPosition: function (ok, err) {
        proximo += 1;
        esperando[proximo] = { ok: ok, err: err, una: true };
        if (ultima) { window.__ojoPos(ultima); } else { avisar("pos_pedir"); }
      },
      watchPosition: function (ok, err) {
        proximo += 1;
        var id = proximo;
        esperando[id] = { ok: ok, err: err, una: false };
        if (ultima) { try { ok(aPosicion(ultima)); } catch (x) {} }
        avisar("pos_pedir");
        return id;
      },
      clearWatch: function (id) { delete esperando[id]; }
    };
    Object.defineProperty(navigator, "geolocation", { value: puente, configurable: true });
  } catch (e) {}
})();`;
'),
    @('src\MapaEnApp.tsx', 'mapa ubicacion: referencias', '  const habiaMapa = useRef(false);
', '  const habiaMapa = useRef(false);
  // Posicion de este telefono para el mapa (la app se la pasa a la pagina, que ya no la pide al sistema).
  const webRef = useRef<WebView>(null);
  const suscripcionPos = useRef<{ remove: () => void } | null>(null);
  const pidiendoPos = useRef(false);
  const ultimaPos = useRef<{ lat: number; lng: number; acc: number } | null>(null);
'),
    @('src\MapaEnApp.tsx', 'mapa ubicacion: funciones que mandan la posicion', '  function alMensaje(evento: WebViewMessageEvent) {
', '  // Posicion de este telefono para el mapa (ver PUENTE_UBICACION): se pide una sola vez y se le va mandando a la pagina.
  function enviarAlMapa(codigo: string) {
    webRef.current?.injectJavaScript(`${codigo}; true;`);
  }
  function entregarUbicacion(punto: { lat: number; lng: number; acc: number }) {
    enviarAlMapa(`window.__ojoPos && window.__ojoPos(${JSON.stringify(punto)})`);
  }
  async function empezarUbicacion() {
    if (ultimaPos.current) entregarUbicacion(ultimaPos.current);
    if (suscripcionPos.current || pidiendoPos.current) return;
    pidiendoPos.current = true;
    try {
      const permiso = await Location.getForegroundPermissionsAsync();
      if (!permiso.granted) {
        enviarAlMapa("window.__ojoPosError && window.__ojoPosError()");
        return;
      }
      const ultima = await Location.getLastKnownPositionAsync().catch(() => null);
      if (ultima) {
        const punto = { lat: ultima.coords.latitude, lng: ultima.coords.longitude, acc: ultima.coords.accuracy ?? 50 };
        ultimaPos.current = punto;
        entregarUbicacion(punto);
      }
      suscripcionPos.current = await Location.watchPositionAsync(
        { accuracy: Location.Accuracy.Balanced, timeInterval: 10_000, distanceInterval: 10 },
        (posicion) => {
          const punto = { lat: posicion.coords.latitude, lng: posicion.coords.longitude, acc: posicion.coords.accuracy ?? 50 };
          ultimaPos.current = punto;
          entregarUbicacion(punto);
        },
      );
    } catch {
      enviarAlMapa("window.__ojoPosError && window.__ojoPosError()");
    } finally {
      pidiendoPos.current = false;
    }
  }
  useEffect(
    () => () => {
      suscripcionPos.current?.remove();
      suscripcionPos.current = null;
    },
    [],
  );

  function alMensaje(evento: WebViewMessageEvent) {
'),
    @('src\MapaEnApp.tsx', 'mapa ubicacion: la pagina pide la posicion', '      if (dato.tipo === "latido") {
', '      if (dato.tipo === "pos_pedir") {
        void empezarUbicacion();
        return;
      }
      if (dato.tipo === "latido") {
'),
    @('src\MapaEnApp.tsx', 'mapa ubicacion: la ventana web usa la referencia', '          key={carga}
          source={{ uri: destino }}
', '          key={carga}
          ref={webRef}
          source={{ uri: destino }}
'),
    @('src\MapaEnApp.tsx', 'mapa ubicacion: el puente corre antes de la pagina', '          injectedJavaScriptBeforeContentLoaded={`try { localStorage.setItem("ojo_ms_tema", "${tema}"); } catch (e) {} true;`}
', '          injectedJavaScriptBeforeContentLoaded={`try { localStorage.setItem("ojo_ms_tema", "${tema}"); } catch (e) {} ${PUENTE_UBICACION} true;`}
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
    if (Test-Path ($ruta + ".bak-18dic2026-mapaubic")) { Mal ("Ya existe " + $t + ".bak-18dic2026-mapaubic. No toco nada."); foreach ($x in $descargas) { $y = (Join-Path $raiz $x[1]) + ".descarga"; if (Test-Path $y) { Remove-Item -LiteralPath $y -Force } }; return }
}
$respaldados = @()
foreach ($t in $tocados) {
    $ruta = Join-Path $raiz $t
    if (Test-Path $ruta) { Copy-Item -LiteralPath $ruta -Destination ($ruta + ".bak-18dic2026-mapaubic"); $respaldados += $t }
}
Ok ("Respaldos creados (.bak-18dic2026-mapaubic): " + ($respaldados -join ", "))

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
        if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-18dic2026-mapaubic") -Destination $ruta -Force }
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
    foreach ($t in $tocados) { $ruta = Join-Path $raiz $t; if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-18dic2026-mapaubic") -Destination $ruta -Force } }
    Mal "Restaurado. Mandame esta pantalla."
    return
}
Write-Host ""
Ok "LISTO: la app compila bien. El mapa ya no le pide permiso de ubicacion al sitio: la app le pasa su posicion y se conserva la distancia (sale en la PROXIMA build, Android e iPhone)."
Write-Host ""
