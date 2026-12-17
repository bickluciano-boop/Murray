# Genera scripts/aplicar-pantalla-ubicacion-app.ps1 (app, PROXIMA build): pantalla propia antes del cartel de ubicacion del telefono, con la ilustracion del mapa.
# Luciano (17/12/2026), de su lista "Permisos de ubicacion". Sale al activar (y al guardar Ajustes) solo si el telefono todavia puede preguntar; el boton Continuar sigue al cartel del telefono. Reusa assets/presentacion/familia.jpg (ya en la app).
import re
R = '/home/user/Murray/scripts/'
base = open(R + 'aplicar-version-captura-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
SUF = '.bak-17dic2026-pantallaubi'
def psq(s):
    return "'" + s.replace("'", "''") + "'"
AP = 'App.tsx'

MODAL = '  // Pantalla propia antes del cartel del teléfono: explica para qué se pide la ubicación (con la ilustración del mapa).\n  const pantallaUbicacion = ubicacionPorExplicar ? (\n    <Modal animationType="fade" presentationStyle="fullScreen" visible onRequestClose={() => undefined}>\n      <SafeAreaView style={styles.setupRoot}>\n        <View style={{ flex: 1, padding: 24, justifyContent: "space-between" }}>\n          <View style={{ gap: 18 }}>\n            <View style={{ width: "100%", aspectRatio: 1000 / 753, borderRadius: 28, overflow: "hidden" }}>\n              <Image source={require("./assets/presentacion/familia.jpg")} style={{ width: "100%", height: "100%" }} resizeMode="cover" />\n            </View>\n            <Text style={styles.setupTitle}>Para que tu familia te vea en el mapa</Text>\n            <Text style={[styles.fieldHelp, { fontSize: 16, lineHeight: 23 }]}>\n              Ojo Guard te va a pedir permiso para usar tu ubicación. Así tu familia te ve en el mapa y vos podés encontrar tu teléfono si lo perdés.\n            </Text>\n            <Text style={[styles.fieldHelp, { fontSize: 16, lineHeight: 23 }]}>\n              {Platform.OS === "ios"\n                ? "Cuando el teléfono te lo pregunte, permitila. Después elegí «Siempre»: así podés encontrarlo aunque la app esté cerrada."\n                : "Cuando el teléfono te lo pregunte, permitila. Después te llevamos a la configuración para que elijas «Permitir todo el tiempo»: así podés encontrarlo aunque la app esté cerrada."}\n            </Text>\n          </View>\n          <Pressable\n            onPress={() => {\n              const seguir = ubicacionPorExplicar;\n              setUbicacionPorExplicar(null);\n              setTimeout(() => seguir?.(), 450);\n            }}\n            style={styles.primaryButton}\n          >\n            <Text style={styles.primaryButtonText}>Continuar</Text>\n          </Pressable>\n        </View>\n      </SafeAreaView>\n    </Modal>\n  ) : null;\n\n'
PARES = [
    ('estado de la pantalla de ubicacion',
     '  const [alertState, setAlertState] = useState<AlertState>("idle");\n',
     '  const [alertState, setAlertState] = useState<AlertState>("idle");\n  const [ubicacionPorExplicar, setUbicacionPorExplicar] = useState<(() => void) | null>(null);\n'),
    ('funcion que espera el Continuar',
     '  async function persistDraft() {\n',
     '  // Muestra la pantalla de ubicacion y espera el Continuar antes de pedir el permiso al telefono.\n  function explicarUbicacion(): Promise<void> {\n    return new Promise<void>((resolver) => {\n      setUbicacionPorExplicar(() => () => resolver());\n    });\n  }\n\n  async function persistDraft() {\n'),
    ('la pantalla sale antes del cartel de ubicacion',
     '      const locationPermission = await Location.requestForegroundPermissionsAsync();\n',
     '      const ubicacionPrevia = await Location.getForegroundPermissionsAsync();\n      if (!ubicacionPrevia.granted && ubicacionPrevia.canAskAgain !== false) await explicarUbicacion();\n      const locationPermission = await Location.requestForegroundPermissionsAsync();\n'),
    ('la pantalla de ubicacion se dibuja junto a la de preparar',
     '  if (screen === "setup" || screen === "settings") {\n    return (\n      <SetupScreen\n',
     MODAL + '  if (screen === "setup" || screen === "settings") {\n    return (\n      <>\n      {pantallaUbicacion}\n      <SetupScreen\n'),
    ('cierre del fragmento',
     '            : undefined\n        }\n      />\n    );\n  }\n\n  return (\n',
     '            : undefined\n        }\n      />\n      </>\n    );\n  }\n\n  return (\n'),
]
filas = [(AP, t, v, n) for (t, v, n) in PARES]
cambios = "$cambios = @(\n" + ',\n'.join("    @(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
cola = base[base.index('$descargas = @()'):].replace('.bak-version', SUF)
MENSAJE = 'LISTO: la app compila bien. Antes del cartel de ubicacion del telefono sale una pantalla propia con el mapa (sale en la PROXIMA build, Android e iPhone).'
cola = re.sub(r'Ok "LISTO: la app compila bien\. Sale en la PROXIMA build[^"]*"', lambda m: 'Ok "%s"' % MENSAJE, cola)
assert MENSAJE in cola
cabeza = '''# aplicar-pantalla-ubicacion-app.ps1 - App (PROXIMA build, Android e iPhone): pantalla propia, con la ilustracion del mapa, antes del cartel de ubicacion del telefono.
# Cambia App.tsx (respaldo .bak-17dic2026-pantallaubi). Va en la carpeta de la APP.
'''
guardas = '''Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "App.tsx"))) { Mal "No encuentro App.tsx en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "App.tsx")).texto 'function explicarUbicacion') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
'''
total = cabeza + base[i0:j0] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›•®']
assert not bad, set(bad)
open(R + 'aplicar-pantalla-ubicacion-app.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total), len(filas))
