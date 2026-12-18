# Genera scripts/aplicar-mapa-ubicacion-app.ps1 (app, PROXIMA build): el mapa de la app deja de pedir permiso de ubicacion "al sitio": la app le pasa su propia posicion.
# Luciano (18/12/2026, build 91, iPhone): sobre el mapa salia "ojo-guard-ms-api.bickluciano.workers.dev would like to use your current location" una y otra vez.
# Causa: la pagina del mapa llama a navigator.geolocation.watchPosition (para "De vos 2,3 km", "Cerca", "Donde estoy yo ahora"); iOS pregunta por sitio y se olvida al recargar.
# Arreglo (opcion A, solo en la app, el panel NO se toca ni se publica): antes de que cargue la pagina se reemplaza navigator.geolocation por un puente. La pagina sigue llamando igual;
# el puente le pide la posicion a la app (que ya tiene el permiso de ubicacion) y la app se la manda con injectJavaScript. La distancia se conserva.
# Toca src\MapaEnApp.tsx (respaldo .bak-18dic2026-mapaubic). Va en la carpeta de la APP. Requiere haber aplicado antes aplicar-mapa-renueva-app.ps1.
import re
R = '/home/user/Murray/scripts/'
base = open(R + 'aplicar-version-captura-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
SUF = '.bak-18dic2026-mapaubic'
def psq(s):
    return "'" + s.replace("'", "''") + "'"
M = 'src\\MapaEnApp.tsx'

PUENTE = '''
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
'''

FUNCIONES = '''  // Posicion de este telefono para el mapa (ver PUENTE_UBICACION): se pide una sola vez y se le va mandando a la pagina.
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

'''

PARES = [
    ('mapa ubicacion: import de expo-location',
     'import { WebView, type WebViewMessageEvent } from "react-native-webview";\n',
     'import * as Location from "expo-location";\nimport { WebView, type WebViewMessageEvent } from "react-native-webview";\n'),
    ('mapa ubicacion: puente que reemplaza navigator.geolocation',
     'const RENOVAR_MS = 20 * 60_000;\n',
     'const RENOVAR_MS = 20 * 60_000;\n' + PUENTE),
    ('mapa ubicacion: referencias',
     '  const habiaMapa = useRef(false);\n',
     '  const habiaMapa = useRef(false);\n'
     '  // Posicion de este telefono para el mapa (la app se la pasa a la pagina, que ya no la pide al sistema).\n'
     '  const webRef = useRef<WebView>(null);\n'
     '  const suscripcionPos = useRef<{ remove: () => void } | null>(null);\n'
     '  const pidiendoPos = useRef(false);\n'
     '  const ultimaPos = useRef<{ lat: number; lng: number; acc: number } | null>(null);\n'),
    ('mapa ubicacion: funciones que mandan la posicion',
     '  function alMensaje(evento: WebViewMessageEvent) {\n',
     FUNCIONES + '  function alMensaje(evento: WebViewMessageEvent) {\n'),
    ('mapa ubicacion: la pagina pide la posicion',
     '      if (dato.tipo === "latido") {\n',
     '      if (dato.tipo === "pos_pedir") {\n        void empezarUbicacion();\n        return;\n      }\n      if (dato.tipo === "latido") {\n'),
    ('mapa ubicacion: la ventana web usa la referencia',
     '          key={carga}\n          source={{ uri: destino }}\n',
     '          key={carga}\n          ref={webRef}\n          source={{ uri: destino }}\n'),
    ('mapa ubicacion: el puente corre antes de la pagina',
     '          injectedJavaScriptBeforeContentLoaded={`try { localStorage.setItem("ojo_ms_tema", "${tema}"); } catch (e) {} true;`}\n',
     '          injectedJavaScriptBeforeContentLoaded={`try { localStorage.setItem("ojo_ms_tema", "${tema}"); } catch (e) {} ${PUENTE_UBICACION} true;`}\n'),
]
filas = [(M, t, v, n) for (t, v, n) in PARES]
cambios = "$cambios = @(\n" + ',\n'.join("    @(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
cola = base[base.index('$descargas = @()'):].replace('.bak-version', SUF)
MENSAJE = 'LISTO: la app compila bien. El mapa ya no le pide permiso de ubicacion al sitio: la app le pasa su posicion y se conserva la distancia (sale en la PROXIMA build, Android e iPhone).'
cola = re.sub(r'Ok "LISTO: la app compila bien\. Sale en la PROXIMA build[^"]*"', lambda m: 'Ok "%s"' % MENSAJE, cola)
assert MENSAJE in cola
cabeza = '''# aplicar-mapa-ubicacion-app.ps1 - App (PROXIMA build, Android e iPhone): el mapa deja de pedirle permiso de ubicacion "al sitio"; la app le pasa su propia posicion (se conserva la distancia).
# Cambia src\\MapaEnApp.tsx (respaldo .bak-18dic2026-mapaubic). Va en la carpeta de la APP (la que tiene app.json). Requiere aplicar-mapa-renueva-app.ps1 antes.
'''
guardas = '''Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "src\\MapaEnApp.tsx"))) { Mal "No encuentro src\\MapaEnApp.tsx en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "src\\MapaEnApp.tsx")).texto 'const PUENTE_UBICACION') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
'''
total = cabeza + base[i0:j0] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›•®']
assert not bad, set(bad)
open(R + 'aplicar-mapa-ubicacion-app.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total), len(filas))
