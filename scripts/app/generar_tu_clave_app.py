# Genera scripts/aplicar-tu-clave-app.ps1 (app, PROXIMA build): "Preparar este telefono" pide "Tu clave" (6 numeros); la clave trampa es opcional y se pone en Ajustes.
# Luciano (17/12/2026): en la build 88 la primera pantalla escondia las claves pero validateSettings (src/domain.ts) exigia las dos, y nadie nuevo podia activar.
# Decidido con Luciano: la primera pantalla pide solo "Tu clave"; la clave trampa queda vacia hasta que se pone en Ajustes; los textos hablan de "Tu clave" y "Clave trampa" (no "administrador" ni "senuelo").
# No se toca src/domain.ts: App.tsx saca el error de la trampa vacia y cambia el texto de los dos errores de clave.
import re
R = '/home/user/Murray/scripts/'
base = open(R + 'aplicar-version-captura-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
SUF = '.bak-17dic2026-tuclave'
def psq(s):
    return "'" + s.replace("'", "''") + "'"
AP = 'App.tsx'

VIEJO_CLAVES = '''          <CollapsibleSection grupo="claves" title="Claves de acceso" defaultOpen={grupoActual === "claves"}>
            <Field
              keyboardType="number-pad"
              label="Clave de administrador — 6 números"
              maxLength={PIN_LENGTH}
              secureTextEntry
              value={draft.adminPin}
              onChangeText={(adminPin) =>
                onChange({ ...draft, adminPin: digitsOnly(adminPin) })
              }
            />
            <Field
              keyboardType="number-pad"
              label="Clave señuelo — 6 números"
              maxLength={PIN_LENGTH}
              secureTextEntry
              value={draft.decoyPin}
              onChangeText={(decoyPin) =>
                onChange({ ...draft, decoyPin: digitsOnly(decoyPin) })
              }
            />
          </CollapsibleSection>
'''
NUEVO_CLAVES = '''          <CollapsibleSection grupo={firstRun ? undefined : "claves"} title={firstRun ? "Tu clave" : "Claves de acceso"} defaultOpen={firstRun || grupoActual === "claves"}>
            <Field
              keyboardType="number-pad"
              label="Tu clave — 6 números"
              maxLength={PIN_LENGTH}
              secureTextEntry
              value={draft.adminPin}
              onChangeText={(adminPin) =>
                onChange({ ...draft, adminPin: digitsOnly(adminPin) })
              }
            />
            <Text style={[styles.fieldHelp, { marginBottom: 10 }]}>
              La usás para abrir Ojo Guard cuando la cara o la huella no te reconocen. Anotala en un lugar seguro.
            </Text>
            {firstRun ? null : (
              <Field
                keyboardType="number-pad"
                label="Clave trampa — 6 números"
                maxLength={PIN_LENGTH}
                secureTextEntry
                value={draft.decoyPin}
                onChangeText={(decoyPin) =>
                  onChange({ ...draft, decoyPin: digitsOnly(decoyPin) })
                }
              />
            )}
          </CollapsibleSection>
'''

PARES = [
    ('los carteles de clave dicen Tu clave / Clave trampa y la trampa vacia no frena',
     '    const errors = validateSettings(normalized);\n',
     '    // La clave trampa es opcional (se pone en Ajustes); los carteles hablan de "Tu clave" y "Clave trampa".\n'
     '    const errors = validateSettings(normalized)\n'
     '      .filter((e) => !(normalized.decoyPin.length === 0 && e === "La clave señuelo debe tener seis números."))\n'
     '      .map((e) =>\n'
     '        e === "La clave de administrador debe tener seis números."\n'
     '          ? "Tu clave tiene que tener seis números."\n'
     '          : e === "La clave señuelo debe tener seis números."\n'
     '            ? "La clave trampa tiene que tener seis números."\n'
     '            : e,\n'
     '      );\n'),
    ('Tu clave se pide la primera vez y la trampa queda para Ajustes', VIEJO_CLAVES, NUEVO_CLAVES),
    ('texto de la galeria de intentos con Clave trampa y Tu clave',
     '                  El primer intento se registra si usa la clave señuelo. Desde el\n'
     '                  segundo, se registra cualquier clave incorrecta. La clave del\n'
     '                  administrador nunca toma una foto.\n',
     '                  El primer intento se registra si usa la clave trampa. Desde el\n'
     '                  segundo, se registra cualquier clave incorrecta. Tu clave\n'
     '                  nunca toma una foto.\n'),
    ('texto al pie de Ajustes sin la palabra administrador',
     'Esta pantalla solo se abre con tu clave de administrador, que nunca saca fotos ni registra evidencia.',
     'Esta pantalla solo se abre con tu cara, tu huella o tu clave, que nunca sacan fotos ni registran evidencia.'),
]
filas = [(AP, t, v, n) for (t, v, n) in PARES]
cambios = "$cambios = @(\n" + ',\n'.join("    @(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
cola = base[base.index('$descargas = @()'):].replace('.bak-version', SUF)
MENSAJE = 'LISTO: la app compila bien. Preparar este telefono pide solo Tu clave; la Clave trampa se pone en Ajustes (sale en la PROXIMA build, Android e iPhone).'
cola = re.sub(r'Ok "LISTO: la app compila bien\. Sale en la PROXIMA build[^"]*"', lambda m: 'Ok "%s"' % MENSAJE, cola)
assert MENSAJE in cola
cabeza = '''# aplicar-tu-clave-app.ps1 - App (PROXIMA build, Android e iPhone): "Preparar este telefono" pide "Tu clave" (6 numeros); la "Clave trampa" es opcional y se pone en Ajustes.
# Arregla que en la build 88 nadie nuevo podia activar (la validacion exigia las dos claves y la pantalla las escondia). Cambia App.tsx (respaldo .bak-17dic2026-tuclave). Va en la carpeta de la APP.
'''
guardas = '''Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "App.tsx"))) { Mal "No encuentro App.tsx en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "App.tsx")).texto 'Tu clave — 6 números') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
'''
total = cabeza + base[i0:j0] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›•®']
assert not bad, set(bad)
open(R + 'aplicar-tu-clave-app.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total), len(filas))
