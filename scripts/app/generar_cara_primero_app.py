# Genera scripts/aplicar-cara-primero-app.ps1 (app, PROXIMA build): al tocar la pantalla negra se pide primero la cara (Face ID) o la huella; el teclado aparece solo si eso falla.
# Luciano (17/12/2026), de su lista "Claves" / "Face ID y teclado": hoy pide la clave de 6 numeros y despues Face ID. Con esto: tocar -> cara o huella -> Ajustes; si falla, se cancela o el telefono no la tiene -> teclado de siempre.
# Con el Modo perdido activo NO cambia nada: va directo al teclado (la cara sola no alcanza para soltar un telefono perdido). La clave trampa y la foto a quien se equivoca siguen igual.
# La cara/huella de este camino NO acepta el PIN del telefono como salida (disableDeviceFallback): si alguien conoce el PIN del telefono pero no es el dueno, tiene que pasar por el teclado con la clave de Ojo Guard.
import re
R = '/home/user/Murray/scripts/'
base = open(R + 'aplicar-version-captura-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
SUF = '.bak-17dic2026-cara'
def psq(s):
    return "'" + s.replace("'", "''") + "'"
AP = 'App.tsx'

PARES = [
    ('nuevo seguro para no abrir dos pedidos de cara a la vez',
     '  const captureInFlightRef = useRef(false);\n',
     '  const captureInFlightRef = useRef(false);\n  const biometriaGuardRef = useRef(false);\n'),
    ('lo que pasa cuando el dueno ya se identifico pasa a una funcion aparte',
     '    if (!authentication.success) {\n      setEnteredPin("");\n      return;\n    }\n    setFailedAttemptCount(0);\n    await resetFailedAttemptCount();\n',
     '    if (!authentication.success) {\n      setEnteredPin("");\n      return;\n    }\n    await continuarComoDueno();\n  }\n\n'
     '  // Lo que pasa cuando el dueño ya se identificó (con la clave y el aviso del\n'
     '  // sistema, o con la cara o la huella directo): se limpian los intentos y se\n'
     '  // entra a Ajustes. Si el Modo perdido está activo, antes se pregunta.\n'
     '  async function continuarComoDueno() {\n'
     '    setFailedAttemptCount(0);\n    await resetFailedAttemptCount();\n'),
    ('al tocar se pide primero la cara o la huella',
     '  function pressDigit(digit: string) {\n    if (alertState !== "idle") return;\n',
     '  // Al tocar la pantalla negra se pide primero la cara (Face ID) o la huella.\n'
     '  // Si sale bien se entra directo; si falla, se cancela o el teléfono no la\n'
     '  // tiene, aparece el teclado de siempre (con la clave trampa y la foto a quien\n'
     '  // se equivoca). Con el Modo perdido activo se va directo al teclado: ahí la\n'
     '  // cara sola no alcanza para soltar un teléfono perdido. Esta vía no acepta el\n'
     '  // PIN del teléfono como salida: quien lo conozca pero no sea el dueño tiene\n'
     '  // que pasar por el teclado.\n'
     '  async function abrirConCaraOHuella() {\n'
     '    if (pinVisible || alertState !== "idle") return;\n'
     '    if (biometriaGuardRef.current) return;\n'
     '    biometriaGuardRef.current = true;\n'
     '    try {\n'
     '      if (lostModeActive || Boolean(await loadLostModeState())) {\n'
     '        setPinVisible(true);\n'
     '        return;\n'
     '      }\n'
     '      const hasHardware = await LocalAuthentication.hasHardwareAsync().catch(() => false);\n'
     '      const enrolled = await LocalAuthentication.isEnrolledAsync().catch(() => false);\n'
     '      if (!hasHardware || !enrolled) {\n'
     '        setPinVisible(true);\n'
     '        return;\n'
     '      }\n'
     '      const authentication = await LocalAuthentication.authenticateAsync({\n'
     '        promptMessage: "Abrir Ojo Guard",\n'
     '        cancelLabel: "Usar clave",\n'
     '        fallbackLabel: "Usar clave",\n'
     '        disableDeviceFallback: true,\n'
     '        biometricsSecurityLevel: "strong",\n'
     '      }).catch(() => ({ success: false }));\n'
     '      if (!authentication.success) {\n'
     '        setPinVisible(true);\n'
     '        return;\n'
     '      }\n'
     '      await continuarComoDueno();\n'
     '    } finally {\n'
     '      biometriaGuardRef.current = false;\n'
     '    }\n'
     '  }\n\n'
     '  function pressDigit(digit: string) {\n    if (alertState !== "idle") return;\n'),
    ('tocar la pantalla negra pide primero la cara o la huella',
     '      onPress={() => setPinVisible(true)}\n      style={styles.guard}\n',
     '      onPress={() => void abrirConCaraOHuella()}\n      style={styles.guard}\n'),
]
filas = [(AP, t, v, n) for (t, v, n) in PARES]
cambios = "$cambios = @(\n" + ',\n'.join("    @(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
cola = base[base.index('$descargas = @()'):].replace('.bak-version', SUF)
MENSAJE = 'LISTO: la app compila bien. Al tocar la pantalla negra se pide primero la cara o la huella; el teclado aparece solo si falla (sale en la PROXIMA build, Android e iPhone).'
cola = re.sub(r'Ok "LISTO: la app compila bien\. Sale en la PROXIMA build[^"]*"', lambda m: 'Ok "%s"' % MENSAJE, cola)
assert MENSAJE in cola
cabeza = '''# aplicar-cara-primero-app.ps1 - App (PROXIMA build, Android e iPhone): al tocar la pantalla negra se pide primero la cara (Face ID) o la huella; el teclado de 6 numeros aparece solo si eso falla.
# Con el Modo perdido activo no cambia nada (va directo al teclado). La clave trampa y la foto a quien se equivoca siguen igual. Cambia App.tsx (respaldo .bak-17dic2026-cara). Va en la carpeta de la APP.
'''
guardas = '''Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "App.tsx"))) { Mal "No encuentro App.tsx en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "App.tsx")).texto 'abrirConCaraOHuella') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
'''
total = cabeza + base[i0:j0] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›•®']
assert not bad, set(bad)
open(R + 'aplicar-cara-primero-app.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total), len(filas))
