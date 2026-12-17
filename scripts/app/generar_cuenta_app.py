# Genera scripts/aplicar-cuenta-app.ps1 (app, PROXIMA build): pantalla "Crea tu cuenta".
# Luciano (17/12/2026): una semana de prueba gratis en una sola linea, sin la tarjeta "Prueba de 3 dias" ni el texto de "otro administrador", sin la numeracion 1 y 2, sin "VERSION 0.9.1",
# bajo el correo "Solo lo usamos para que entres, nada de spam." y el boton "Enviarme el codigo". OJO: la prueba NO vence sola (el servidor no tiene vencimiento); es solo el texto.
# Entrar con Google / Apple queda para un proyecto aparte.
import re
R = '/home/user/Murray/scripts/'
base = open(R + 'aplicar-version-captura-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
SUF = '.bak-17dic2026-cuenta'
def psq(s):
    return "'" + s.replace("'", "''") + "'"
AP = 'App.tsx'

V1 = '          <Text style={styles.versionLabel}>VERSIÓN {APP_VERSION}</Text>\n          <Text style={styles.setupTitle}>Crea tu cuenta o ingresa</Text>\n          <Text style={styles.setupIntro}>\n            El acceso no usa contraseña. Te enviaremos un código personal de\n            seis números por correo.\n          </Text>\n\n          <Text style={styles.accessStepLabel}>1 · TU ACCESO</Text>\n'
N1 = """          <Text style={styles.setupTitle}>Crea tu cuenta</Text>
          <Text style={styles.setupIntro}>
            Entrás sin contraseña: te mandamos un código a tu correo.
          </Text>
"""
V2 = '          <Pressable\n            onPress={() => onAccessType("trial")}\n            style={[\n              styles.accessChoice,\n              accessType === "trial" && styles.accessChoiceSelected,\n            ]}\n          >\n            <Text style={styles.accessChoiceTitle}>Prueba de 3 días</Text>\n            <Text style={styles.fieldHelp}>\n              Acceso personal e independiente, sin compartir datos ni\n              configuración de otro administrador.\n            </Text>\n          </Pressable>\n'
N2 = """          <Text style={styles.accessChoiceTitle}>Probala gratis una semana</Text>
"""
V3 = '              <Text style={styles.accessStepLabel}>2 · ESCRIBE TU CORREO</Text>\n              <Field\n                autoCapitalize="none"\n                keyboardType="email-address"\n                label="Correo de ingreso"\n                onChangeText={onChangeEmail}\n                placeholder="tu@correo.com"\n                value={email}\n              />\n'
N3 = """              <Field
                autoCapitalize="none"
                keyboardType="email-address"
                label="Correo de ingreso"
                onChangeText={onChangeEmail}
                placeholder="tu@correo.com"
                value={email}
              />
              {codeWasRequested ? null : (
                <Text style={styles.fieldHelp}>Solo lo usamos para que entres, nada de spam.</Text>
              )}
"""
V4 = '{busy ? "Enviando…" : "Enviar código"}'
N4 = '{busy ? "Enviando…" : "Enviarme el código"}'
V5 = 'Selecciona Empresa o Prueba de 3 días para continuar.'
N5 = 'Elegí una opción para continuar.'

filas = [
    (AP, 'titulo, intro y sin version ni numeracion', V1, N1),
    (AP, 'una semana gratis en una linea (sin tarjeta de 3 dias)', V2, N2),
    (AP, 'correo: sin numeracion y con la linea de spam', V3, N3),
    (AP, 'boton Enviarme el codigo', V4, N4),
    (AP, 'aviso sin los 3 dias', V5, N5),
]
cambios = "$cambios = @(\n" + ',\n'.join("    @(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
cola = base[base.index('$descargas = @()'):].replace('.bak-version', SUF)
MENSAJE = 'LISTO: la app compila bien. Crea tu cuenta con una semana gratis (sale en la PROXIMA build, Android e iPhone).'
cola = re.sub(r'Ok "LISTO: la app compila bien\. Sale en la PROXIMA build[^"]*"', 'Ok "%s"' % MENSAJE, cola)
assert MENSAJE in cola
cabeza = '''# aplicar-cuenta-app.ps1 - App (PROXIMA build, Android e iPhone): pantalla "Crea tu cuenta" con "Probala gratis una semana", sin la tarjeta de 3 dias, sin numeracion ni version, y el boton "Enviarme el codigo".
# Cambia App.tsx (respaldo .bak-17dic2026-cuenta). La prueba NO vence sola: es solo el texto. Va en la carpeta de la APP.
'''
guardas = '''Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "App.tsx"))) { Mal "No encuentro App.tsx en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "App.tsx")).texto 'Probala gratis una semana') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
'''
total = cabeza + base[i0:j0] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›•®']
assert not bad, set(bad)
open(R + 'aplicar-cuenta-app.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total), len(filas))
