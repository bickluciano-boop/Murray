# Genera scripts/aplicar-mapa-lote1b-app.ps1 (app, PROXIMA build iPhone/Android): lote 1b de la lista de cambios del 16/12/2026 (parte de la app).
# Requiere que el panel ya tenga aplicado aplicar-mapa-lote1b-panel.ps1 (bd12717, Worker c4dc0e0c) ANTES de construir.
#  1) iPhone sin cartel en ingles: el mapa (WebView) ya no pide la ubicacion por su cuenta (se saca geolocationEnabled); la app le avisa (window.__OJO_APP_UBICACION__) y le pasa su posicion (window.__ojoPosInicial / window.__ojoPos).
#  2) iPhone: la ubicacion actual se manda SIEMPRE al abrir la app y cada 2 minutos mientras esta abierta, haya o no familia (antes un iPhone sin familia nunca mandaba: el mapa mostraba "hace horas" de si mismo). familyLocation.ts.
#  3) El mapa no recarga de cero al tocar Inicio: el Inicio queda siempre armado y solo se esconde (display none) en Perfil y Ajustes. App.tsx.
#  4) La pestana "Panel" ya no parece la pestana activa (era dorada fuerte siempre). GruposConfiguracion.tsx.
#  5) "Cargando el mapa..." -> "Cargando tu mapa...". MapaEnApp.tsx.
import re
R = '/home/user/Murray/scripts/'
base = open(R + 'aplicar-version-captura-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
SUF = '.bak-16dic2026-lote1b'
def psq(s):
    return "'" + s.replace("'", "''") + "'"
MP = 'src\\MapaEnApp.tsx'; FL = 'src\\familyLocation.ts'; GC = 'src\\GruposConfiguracion.tsx'; AP = 'App.tsx'
filas = []
def cambio(archivo, rotulo, viejo, nuevo):
    filas.append((archivo, rotulo, viejo, nuevo))

# ---- 4) Panel: pestana neutra ----
cambio(GC, 'barra: Panel no parece la pestana activa (boton)',
 'style={[s.barraItem, s.barraPanel, abriendo && s.barraPanelApagado]}',
 'style={[s.barraItem, abriendo && s.barraPanelApagado]}')
cambio(GC, 'barra: Panel no parece la pestana activa (texto)',
 'style={[s.barraTexto, s.barraTextoActivo]}>{abriendo',
 'style={s.barraTexto}>{abriendo')

# ---- 1) y 5) Mapa en la app ----
cambio(MP, 'mapa: importar expo-location',
 'import { WebView, type WebViewMessageEvent } from "react-native-webview";',
 'import * as Location from "expo-location";\nimport { WebView, type WebViewMessageEvent } from "react-native-webview";')

cambio(MP, 'mapa: referencias a la ventana y a la ultima posicion',
 '  const listoRef = useRef(false);',
 '  const listoRef = useRef(false);\n'
 '  // La ventana del mapa y la ultima posicion del telefono: la app mide la ubicacion y se la pasa al mapa (la pagina no la pide, asi iPhone no muestra su cartel en ingles).\n'
 '  const webRef = useRef<WebView>(null);\n'
 '  const posRef = useRef<{ lat: number; lng: number; precision: number } | null>(null);')

cambio(MP, 'mapa: pasarle la ubicacion al mapa',
 '  useEffect(() => {\n    listoRef.current = estado === "listo";\n  }, [estado]);',
 '  useEffect(() => {\n    listoRef.current = estado === "listo";\n  }, [estado]);\n'
 '\n'
 '  // Ubicacion de quien mira el mapa ("Donde estoy yo", "Cerca de vos"): la mide la app (necesita el permiso de ubicacion, sin pedirlo aca) y se la pasa al mapa.\n'
 '  useEffect(() => {\n'
 '    let activo = true;\n'
 '    let suscripcion: Location.LocationSubscription | null = null;\n'
 '    const pasar = (posicion: Location.LocationObject) => {\n'
 '      const punto = {\n'
 '        lat: posicion.coords.latitude,\n'
 '        lng: posicion.coords.longitude,\n'
 '        precision: Math.max(0, Number(posicion.coords.accuracy) || 0),\n'
 '      };\n'
 '      posRef.current = punto;\n'
 '      webRef.current?.injectJavaScript(\n'
 '        `try { window.__ojoPosInicial = ${JSON.stringify(punto)}; if (window.__ojoPos) window.__ojoPos(window.__ojoPosInicial); } catch (e) {} true;`,\n'
 '      );\n'
 '    };\n'
 '    void (async () => {\n'
 '      try {\n'
 '        const permiso = await Location.getForegroundPermissionsAsync();\n'
 '        if (!permiso.granted || !activo) return;\n'
 '        const ultima = await Location.getLastKnownPositionAsync().catch(() => null);\n'
 '        if (ultima && activo) pasar(ultima);\n'
 '        const nueva = await Location.watchPositionAsync(\n'
 '          { accuracy: Location.Accuracy.Balanced, timeInterval: 10_000, distanceInterval: 15 },\n'
 '          pasar,\n'
 '        );\n'
 '        if (activo) suscripcion = nueva;\n'
 '        else nueva.remove();\n'
 '      } catch {\n'
 '        // Sin permiso o sin GPS: el mapa sigue andando, solo sin "Donde estoy yo".\n'
 '      }\n'
 '    })();\n'
 '    return () => {\n'
 '      activo = false;\n'
 '      suscripcion?.remove();\n'
 '    };\n'
 '  }, []);')

cambio(MP, 'mapa: referencia a la ventana',
 '          key={carga}\n          source={{ uri: destino }}',
 '          key={carga}\n          ref={webRef}\n          source={{ uri: destino }}')

cambio(MP, 'mapa: avisarle a la pagina que la app mide la ubicacion',
 'injectedJavaScriptBeforeContentLoaded={`try { localStorage.setItem("ojo_ms_tema", "${tema}"); } catch (e) {} true;`}',
 'injectedJavaScriptBeforeContentLoaded={`try { localStorage.setItem("ojo_ms_tema", "${tema}"); } catch (e) {} try { window.__OJO_APP_UBICACION__ = true; window.__ojoPosInicial = ${JSON.stringify(posRef.current)}; } catch (e) {} true;`}')

cambio(MP, 'mapa: la pagina ya no pide la ubicacion a iPhone',
 '          domStorageEnabled\n          geolocationEnabled\n',
 '          domStorageEnabled\n')

cambio(MP, 'mapa: Cargando tu mapa',
 'Cargando el mapa',
 'Cargando tu mapa')

# ---- 2) iPhone: ubicacion al abrir, haya o no familia ----
cambio(FL, 'ubicacion: se manda al abrir aunque no haya familia',
 '  const enrollment = await loadNativeEnrollment().catch(() => null);\n  let comparte = false;',
 '  const enrollment = await loadNativeEnrollment().catch(() => null);\n'
 '  // Una ubicacion actual apenas se abre la app, HAYA O NO FAMILIA (16/12/2026: un iPhone sin familia nunca mandaba y su propio mapa mostraba la ubicacion de hace horas).\n'
 '  // Alcanza con el permiso "Mientras uso la app"; sin permiso no pasa nada.\n'
 '  if (enrollment) {\n'
 '    await mandarUbicacionActual(enrollment).catch(() => undefined);\n'
 '  }\n'
 '  let comparte = false;')

cambio(FL, 'ubicacion: ya no se manda de nuevo mas abajo',
 '  if (enrollment) await mandarUbicacionActual(enrollment).catch(() => undefined);',
 '  // (La ubicacion actual ya se mando mas arriba, haya o no familia.)')

cambio(FL, 'ubicacion: cada cuanto se renueva con la app abierta',
 'const REVISAR_CADA_MS = 60_000;',
 'const REVISAR_CADA_MS = 60_000;\n// Con la app abierta se renueva la ubicacion cada 2 minutos (quieto, iPhone no manda ninguna por su cuenta).\nconst RENOVAR_ABIERTA_MS = 2 * 60_000;')

cambio(FL, 'ubicacion: funcion que renueva con la app abierta',
 'let ultimaRevision = 0;',
 'let ultimaRevision = 0;\n'
 '\n'
 '/** Con la app abierta: una ubicacion actual cada tanto (sin mirar la familia). */\n'
 'async function mandarUbicacionPeriodica() {\n'
 '  const enrollment = await loadNativeEnrollment().catch(() => null);\n'
 '  if (enrollment) await mandarUbicacionActual(enrollment).catch(() => undefined);\n'
 '}')

cambio(FL, 'ubicacion: reloj mientras la app esta abierta',
 '  void adjustFamilyLocation();\n  const suscripcion = AppState.addEventListener("change", (estado) => {\n    if (estado === "active" && Date.now() - ultimaRevision >= REVISAR_CADA_MS) void adjustFamilyLocation();\n  });\n  return () => suscripcion.remove();',
 '  void adjustFamilyLocation();\n  const suscripcion = AppState.addEventListener("change", (estado) => {\n    if (estado === "active" && Date.now() - ultimaRevision >= REVISAR_CADA_MS) void adjustFamilyLocation();\n  });\n'
 '  const reloj = setInterval(() => {\n    if (AppState.currentState === "active") void mandarUbicacionPeriodica();\n  }, RENOVAR_ABIERTA_MS);\n'
 '  return () => {\n    suscripcion.remove();\n    clearInterval(reloj);\n  };')

# ---- 3) App.tsx: el Inicio (el mapa) queda siempre armado ----
cambio(AP, 'App: el Inicio queda armado (principio)',
 '  if (!firstRun && grupoActual === null) {\n    return (\n      <SafeAreaView style={styles.setupRoot}>',
 '  // El Inicio (el mapa) queda SIEMPRE armado y solo se esconde en Perfil y Ajustes: asi el mapa no vuelve a cargar de cero al tocar Inicio.\n'
 '  const esInicio = !firstRun && grupoActual === null;\n'
 '  const vistaInicio = !firstRun ? (\n'
 '      <SafeAreaView style={esInicio ? styles.setupRoot : [styles.setupRoot, { display: "none" }]}>')

cambio(AP, 'App: el Inicio queda armado (medio)',
 '        {barraInferior}\n      </SafeAreaView>\n    );\n  }\n\n  return (\n    <SafeAreaView style={styles.setupRoot}>',
 '        {esInicio ? barraInferior : null}\n      </SafeAreaView>\n  ) : null;\n\n  return (\n    <View style={{ flex: 1 }}>\n      {vistaInicio}\n      {esInicio ? null : (\n    <SafeAreaView style={styles.setupRoot}>')

cambio(AP, 'App: el Inicio queda armado (final)',
 '      {!firstRun ? barraInferior : null}\n    </SafeAreaView>\n  );\n}',
 '      {!firstRun ? barraInferior : null}\n    </SafeAreaView>\n      )}\n    </View>\n  );\n}')

cambios = "$cambios = @(\n" + ',\n'.join("    @(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
cola = base[base.index('$descargas = @()'):].replace('.bak-version', SUF)
MENSAJE = 'LISTO: la app compila bien. Mapa sin cartel en ingles, ubicacion al abrir, Inicio que no recarga y pestana Panel neutra: sale en la PROXIMA build (con el panel lote 1b ya publicado).'
cola = re.sub(r'Ok "LISTO: la app compila bien\. Sale en la PROXIMA build[^"]*"', 'Ok "%s"' % MENSAJE, cola)
assert MENSAJE in cola
cabeza = '''# aplicar-mapa-lote1b-app.ps1 - App (PROXIMA build): lote 1b del mapa (lista de cambios del 16/12/2026): sin cartel de iPhone en ingles, ubicacion al abrir (haya o no familia), el Inicio no recarga el mapa, pestana Panel neutra, "Cargando tu mapa".
# Cambia src\\MapaEnApp.tsx, src\\familyLocation.ts, src\\GruposConfiguracion.tsx y App.tsx (respaldo .bak-16dic2026-lote1b en cada uno). Va en la carpeta de la APP. Si la revision de tipos falla, deja todo como estaba.
# Antes de construir tiene que estar publicado el panel: aplicar-mapa-lote1b-panel.ps1 (Worker c4dc0e0c, ya aplicado). No toca nada nativo: sale en la PROXIMA build.
'''
guardas = '''Ok "Carpeta correcta"
foreach ($t in @("App.tsx", "src\\MapaEnApp.tsx", "src\\familyLocation.ts", "src\\GruposConfiguracion.tsx")) { if (-not (Test-Path (Join-Path $raiz $t))) { Mal ("No encuentro " + $t + " en esta carpeta."); return } }
if ((Contar (Leer (Join-Path $raiz "src\\MapaEnApp.tsx")).texto '__OJO_APP_UBICACION__') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
'''
total = cabeza + base[i0:j0] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›•']
assert not bad, set(bad)
open(R + 'aplicar-mapa-lote1b-app.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total), len(filas))
