# Genera scripts/aplicar-textos-ajustes-app.ps1 (app, PROXIMA build): palabras tecnicas de Ajustes en palabras de todos los dias.
# Luciano (17/12/2026), de su lista: "Modo preventivo" -> "Proteccion siempre activa", "Pantalla OLED" -> "Negro puro (ahorra bateria)", "Ojo Guard MS · Telefono principal" -> "Conexion con el panel · Telefono principal". Solo cambian los textos: las opciones guardadas (preventiveMode, oledMode) siguen igual.
import re
R = '/home/user/Murray/scripts/'
base = open(R + 'aplicar-version-captura-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
SUF = '.bak-17dic2026-ajustes'
def psq(s):
    return "'" + s.replace("'", "''") + "'"
AP = 'App.tsx'

PARES = [
    ('Modo preventivo pasa a Proteccion siempre activa',
     '<Text style={styles.fieldLabel}>Modo preventivo</Text>',
     '<Text style={styles.fieldLabel}>Protección siempre activa</Text>'),
    ('ayuda de Proteccion siempre activa',
     'Mantiene activa la protección y las reglas de intentos.',
     'Mantiene la protección activa y sigue las reglas de intentos fallidos.'),
    ('Pantalla OLED pasa a Negro puro',
     '<Text style={styles.fieldLabel}>Pantalla OLED</Text>',
     '<Text style={styles.fieldLabel}>Negro puro (ahorra batería)</Text>'),
    ('ayuda de Negro puro',
     'Usa negro puro para reducir iluminación y consumo en pantallas OLED.',
     'Usa negro puro para gastar menos batería en pantallas OLED.'),
    ('Ojo Guard MS pasa a Conexion con el panel',
     'title="Ojo Guard MS · Teléfono principal"',
     'title="Conexión con el panel · Teléfono principal"'),
]
filas = [(AP, t, v, n) for (t, v, n) in PARES]
cambios = "$cambios = @(\n" + ',\n'.join("    @(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
cola = base[base.index('$descargas = @()'):].replace('.bak-version', SUF)
MENSAJE = 'LISTO: la app compila bien. Ajustes dice Proteccion siempre activa, Negro puro y Conexion con el panel (sale en la PROXIMA build, Android e iPhone).'
cola = re.sub(r'Ok "LISTO: la app compila bien\. Sale en la PROXIMA build[^"]*"', lambda m: 'Ok "%s"' % MENSAJE, cola)
assert MENSAJE in cola
cabeza = '''# aplicar-textos-ajustes-app.ps1 - App (PROXIMA build, Android e iPhone): "Modo preventivo", "Pantalla OLED" y "Ojo Guard MS · Telefono principal" con palabras de todos los dias.
# Cambia App.tsx (respaldo .bak-17dic2026-ajustes). Va en la carpeta de la APP.
'''
guardas = '''Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "App.tsx"))) { Mal "No encuentro App.tsx en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "App.tsx")).texto 'Protección siempre activa') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
'''
total = cabeza + base[i0:j0] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›•®']
assert not bad, set(bad)
open(R + 'aplicar-textos-ajustes-app.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total), len(filas))
