# Genera scripts/aplicar-estado-limpio-app.ps1 (app, PROXIMA build): la pantalla de cuadraditos de Ajustes ya no muestra "Guardar cambios" ni "Volver sin guardar" (ahi no hay nada para guardar).
# Un solo cambio de texto en App.tsx. Los grupos (Claves, Preferencias, etc.) siguen con sus botones de guardar.
import re
R = '/home/user/Murray/scripts/'
base = open(R + 'aplicar-version-captura-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
def psq(s):
    return "'" + s.replace("'", "''") + "'"
V1 = '''        <Text style={styles.fieldLabel}>Estado del dispositivo</Text>'''
N1 = '''        <Text numberOfLines={2} style={[styles.deviceName, { flex: 1, marginRight: 8, marginTop: 0 }]}>
          {deviceName.trim() || deviceLabel || "Teléfono protegido"}
        </Text>'''
V2 = '''      </View>
      <Text style={styles.deviceName}>{deviceName.trim() || deviceLabel || "Teléfono protegido"}</Text>
      <View style={styles.statusGrid}>'''
N2 = '''      </View>
      <View style={styles.statusGrid}>'''
filas = [
    ('App.tsx', 'estado del dispositivo: el nombre del telefono va en el renglon del cartel En linea (sin repetir el titulo)', V1, N1),
    ('App.tsx', 'estado del dispositivo: se saca el nombre repetido de abajo', V2, N2),
]
# Con UNA sola fila, PowerShell aplana @(@(...)) y $c[0] pasa a ser la primera letra: hay que anteponer una coma (,@(...)).
cambios = "$cambios = @(\n" + ',\n'.join(("    ," if len(filas) == 1 else "    ") + "@(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
cola = base[base.index('$descargas = @()'):].replace('.bak-version', '.bak-09dic2026-estado')
MENSAJE = 'LISTO: la app compila bien. La tarjeta Estado del dispositivo de Perfil ya no repite el titulo (sale en la PROXIMA build, Android e iPhone).'
cola = re.sub(r'Ok "LISTO: la app compila bien\. Sale en la PROXIMA build[^"]*"', 'Ok "%s"' % MENSAJE, cola)
assert MENSAJE in cola
cabeza = '''# aplicar-estado-limpio-app.ps1 - App (PROXIMA build, Android e iPhone). Luciano (09/12/2026, viendo Perfil en el iPhone): "Estado del dispositivo" aparecia dos veces seguidas (el titulo plegable y el titulo de la tarjeta de adentro).
# Dos cambios en App.tsx (respaldo .bak-09dic2026-estado): dentro de la tarjeta, el nombre del telefono pasa al renglon del cartel "En linea" y se saca el titulo repetido y el nombre de abajo. Requiere aplicar-perfil-limpio-app.ps1. Va en la carpeta de la APP (la que tiene app.json). Si la revision de tipos falla, deja todo como estaba.
'''
guardas = '''Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "App.tsx"))) { Mal "No encuentro App.tsx en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "App.tsx")).texto 'styles.deviceName, { flex: 1, marginRight: 8') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
'''
total = cabeza + base[i0:j0] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›']
assert not bad, set(bad)
open(R + 'aplicar-estado-limpio-app.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total))
