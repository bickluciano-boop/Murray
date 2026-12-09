# Genera scripts/aplicar-claves-limpio-app.ps1 (app, PROXIMA build): la pantalla de cuadraditos de Ajustes ya no muestra "Guardar cambios" ni "Volver sin guardar" (ahi no hay nada para guardar).
# Un solo cambio de texto en App.tsx. Los grupos (Claves, Preferencias, etc.) siguen con sus botones de guardar.
import re
R = '/home/user/Murray/scripts/'
base = open(R + 'aplicar-version-captura-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
def psq(s):
    return "'" + s.replace("'", "''") + "'"
A = 'App.tsx'
G = 'src\\GruposConfiguracion.tsx'
V_PRIV1 = '{["configuracion", "perfil", "fotos"].includes(grupoActual ?? "") ? null : ('
N_PRIV1 = '{["configuracion", "perfil", "fotos", "claves"].includes(grupoActual ?? "") ? null : ('
V_PRIV2 = '{!firstRun && !["configuracion", "perfil", "fotos"].includes(grupoActual ?? "") ? ('
N_PRIV2 = '{!firstRun && !["configuracion", "perfil", "fotos", "claves"].includes(grupoActual ?? "") ? ('
V_BTN = '''              <Pressable onPress={onSave} style={styles.primaryButton}>
                <Text style={styles.primaryButtonText}>
                  {firstRun ? "Activar Ojo Guard" : "Guardar cambios"}
                </Text>
              </Pressable>'''
N_BTN = '''              <Pressable onPress={onSave} style={[styles.primaryButton, !firstRun && { height: 44, minHeight: 44, paddingVertical: 0 }]}>
                <Text style={[styles.primaryButtonText, !firstRun && { fontSize: 16 }]}>
                  {firstRun ? "Activar Ojo Guard" : "Guardar cambios"}
                </Text>
              </Pressable>'''
V_CANCEL = '<Text style={styles.cancelButtonText}>Volver sin guardar</Text>'
N_CANCEL = '<Text style={[styles.cancelButtonText, { fontSize: 15 }]}>Volver sin guardar</Text>'
filas = [
    (G, 'claves: el texto de arriba pasa a un renglon', 'resumen: "Tus claves, la detección de intentos de desbloqueo, lo que se guarda como evidencia y cómo se conecta este teléfono con el panel de Ojo Guard MS." },', 'resumen: "Tus claves y lo que se guarda como evidencia." },'),
    (A, 'claves: "Claves de acceso" viene abierta al entrar al grupo', '<CollapsibleSection grupo="claves" title="Claves de acceso">', '<CollapsibleSection grupo="claves" title="Claves de acceso" defaultOpen={grupoActual === "claves"}>'),
    (A, 'claves: tambien se oculta el texto de camara y ubicacion', V_PRIV1, N_PRIV1),
    (A, 'claves: tambien se oculta el texto de la clave de administrador', V_PRIV2, N_PRIV2),
    (A, 'claves: Guardar cambios mas chico (no en el primer arranque)', V_BTN, N_BTN),
    (A, 'claves: Volver sin guardar mas chico', V_CANCEL, N_CANCEL),
]
# Con UNA sola fila, PowerShell aplana @(@(...)) y $c[0] pasa a ser la primera letra: hay que anteponer una coma (,@(...)).
cambios = "$cambios = @(\n" + ',\n'.join(("    ," if len(filas) == 1 else "    ") + "@(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
cola = base[base.index('$descargas = @()'):].replace('.bak-version', '.bak-09dic2026-claves')
MENSAJE = 'LISTO: la app compila bien. Claves y seguridad mas limpio (sale en la PROXIMA build, Android e iPhone).'
cola = re.sub(r'Ok "LISTO: la app compila bien\. Sale en la PROXIMA build[^"]*"', 'Ok "%s"' % MENSAJE, cola)
assert MENSAJE in cola
cabeza = '''# aplicar-claves-limpio-app.ps1 - App (PROXIMA build, Android e iPhone). Luciano (09/12/2026): la pantalla Claves y seguridad se veia casi vacia (dos secciones cerradas), con una descripcion de 4 renglones, un boton Guardar cambios muy grande y dos textos largos de privacidad.
# Seis cambios de texto (respaldo .bak-09dic2026-claves): descripcion de un renglon, "Claves de acceso" abierta al entrar, se ocultan los dos textos de privacidad tambien en Claves, y Guardar cambios / Volver sin guardar mas chicos (el primer arranque queda igual). Requiere aplicar-privacidad-oculta2-app.ps1. Va en la carpeta de la APP (la que tiene app.json). Si la revision de tipos falla, deja todo como estaba.
'''
guardas = '''Ok "Carpeta correcta"
foreach ($f in @("App.tsx", "src\\GruposConfiguracion.tsx")) { if (-not (Test-Path (Join-Path $raiz $f))) { Mal ("No encuentro " + $f + " en esta carpeta."); return } }
if ((Contar (Leer (Join-Path $raiz "App.tsx")).texto '"fotos", "claves"].includes') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
'''
total = cabeza + base[i0:j0] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›']
assert not bad, set(bad)
open(R + 'aplicar-claves-limpio-app.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total))
