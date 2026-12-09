# Genera scripts/aplicar-evidencias-directo-app.ps1 (app, PROXIMA build): la pantalla de cuadraditos de Ajustes ya no muestra "Guardar cambios" ni "Volver sin guardar" (ahi no hay nada para guardar).
# Un solo cambio de texto en App.tsx. Los grupos (Claves, Preferencias, etc.) siguen con sus botones de guardar.
import re
R = '/home/user/Murray/scripts/'
base = open(R + 'aplicar-version-captura-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
def psq(s):
    return "'" + s.replace("'", "''") + "'"
V1 = '''          <CollapsibleSection
            grupo="fotos"
            defaultOpen
            title="Intentos de entrada"
            subtitle={evidenceAttempts.length > 0 ? `${evidenceAttempts.length} registrado${evidenceAttempts.length === 1 ? "" : "s"}` : "Ninguno"}
          >
            {evidenceAttempts.length > 0 ? (
              <Pressable onPress={onClearEvidence} style={styles.clearHistoryButton}>
                <Text style={styles.clearHistoryText}>Borrar historial</Text>
              </Pressable>
            ) : null}
            {evidenceAttempts.length === 0 ? (
              <Text style={styles.fieldHelp}>
                El primer intento se registra si usa la clave señuelo. Desde el
                segundo, se registra cualquier clave incorrecta. La clave del
                administrador nunca toma una foto.
              </Text>
            ) : (
              <EvidenciasLista
                attempts={evidenceAttempts}
                paleta={P}
                onOpen={(attempt) => {
                  setEmbeddedMapVisible(false);
                  setMapType("standard");
                  setSelectedEvidenceCamera("front");
                  setFaceSearchResult(null);
                  setSelectedAttempt(attempt);
                }}
              />
            )}
          </CollapsibleSection>'''
N1 = '''          {enGrupo(grupoActual, "fotos") ? (
            <View style={{ marginBottom: 12 }}>
              {evidenceAttempts.length === 0 ? (
                <Text style={styles.fieldHelp}>
                  El primer intento se registra si usa la clave señuelo. Desde el
                  segundo, se registra cualquier clave incorrecta. La clave del
                  administrador nunca toma una foto.
                </Text>
              ) : (
                <>
                  <EvidenciasLista
                    attempts={evidenceAttempts}
                    paleta={P}
                    onOpen={(attempt) => {
                      setEmbeddedMapVisible(false);
                      setMapType("standard");
                      setSelectedEvidenceCamera("front");
                      setFaceSearchResult(null);
                      setSelectedAttempt(attempt);
                    }}
                  />
                  <Text style={[styles.fieldHelp, { marginTop: 14, textAlign: "center" }]}>
                    {evidenceAttempts.length} registrado{evidenceAttempts.length === 1 ? "" : "s"} en este teléfono
                  </Text>
                  <Pressable accessibilityRole="button" onPress={onClearEvidence} style={{ alignItems: "center", paddingVertical: 10 }}>
                    <Text style={[styles.clearHistoryText, { textDecorationLine: "underline" }]}>Borrar historial</Text>
                  </Pressable>
                </>
              )}
            </View>
          ) : null}'''
filas = [
    ('App.tsx', 'evidencias: se saca la tarjeta plegable de afuera (las semanas quedan directo) y Borrar historial pasa a enlace al final', V1, N1),
]
# Con UNA sola fila, PowerShell aplana @(@(...)) y $c[0] pasa a ser la primera letra: hay que anteponer una coma (,@(...)).
cambios = "$cambios = @(\n" + ',\n'.join(("    ," if len(filas) == 1 else "    ") + "@(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
cola = base[base.index('$descargas = @()'):].replace('.bak-version', '.bak-09dic2026-evid')
MENSAJE = 'LISTO: la app compila bien. Evidencias sin la tarjeta plegable de afuera: las semanas quedan directo (sale en la PROXIMA build, Android e iPhone).'
cola = re.sub(r'Ok "LISTO: la app compila bien\. Sale en la PROXIMA build[^"]*"', 'Ok "%s"' % MENSAJE, cola)
assert MENSAJE in cola
cabeza = '''# aplicar-evidencias-directo-app.ps1 - App (PROXIMA build, Android e iPhone). Luciano (09/12/2026): "si" a sacar la tarjeta plegable "Intentos de entrada" de Evidencias (hoy hay un plegable adentro de otro) para que las semanas queden directo.
# Un cambio en App.tsx (respaldo .bak-09dic2026-evid): las semanas aparecen debajo del texto de arriba; "N registrados en este telefono" y "Borrar historial" (enlace chico) quedan al final. No cambia ninguna funcion. Va en la carpeta de la APP (la que tiene app.json). Si la revision de tipos falla, deja todo como estaba.
'''
guardas = '''Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "App.tsx"))) { Mal "No encuentro App.tsx en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "App.tsx")).texto 'title="Intentos de entrada"') -eq 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
'''
total = cabeza + base[i0:j0] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›']
assert not bad, set(bad)
open(R + 'aplicar-evidencias-directo-app.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total))
