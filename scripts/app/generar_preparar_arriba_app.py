# Genera scripts/aplicar-preparar-arriba-app.ps1 (app, PROXIMA build): parte de arriba de "Preparar este telefono" (ultimo paso del arranque).
# Luciano (17/12/2026), de su lista: "Modo administrador", "la empresa" y "evidencia" suenan a app de oficina; sacar la version de las pantallas.
#  - El arranque tiene 4 pasos (foto = 3 de 4): esta pantalla decia "Paso 6 de 6" con 6 barras -> "Paso 4 de 4" con 4 barras.
#  - Sin "VERSION x" en esta pantalla (en Ajustes se mantiene) y sin la tarjeta "MODO ADMINISTRADOR" ni el texto de "la empresa".
#  - Una frase simple, y la seccion "Datos del telefono" (nombre y correo) abierta la primera vez, para que la frase sea cierta.
# El resto de la pantalla (ajustes, claves, boton grande abajo) queda para pasos siguientes.
import re
R = '/home/user/Murray/scripts/'
S = '/tmp/claude-0/s/092372379761/scratchpad/'
base = open(R + 'aplicar-version-captura-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
SUF = '.bak-17dic2026-preparar'
def psq(s):
    return "'" + s.replace("'", "''") + "'"
AP = 'App.tsx'

V1 = '''          <Text style={styles.versionLabel}>VERSIÓN {APP_VERSION}</Text>
          {firstRun ? (
            <View style={{ alignItems: "center", flexDirection: "row", justifyContent: "space-between", marginTop: 14 }}>
              <View style={{ flexDirection: "row", gap: 5 }}>
                {[1, 2, 3, 4, 5, 6].map((paso) => ('''
N1 = '''          {firstRun ? null : <Text style={styles.versionLabel}>VERSIÓN {APP_VERSION}</Text>}
          {firstRun ? (
            <View style={{ alignItems: "center", flexDirection: "row", justifyContent: "space-between", marginTop: 14 }}>
              <View style={{ flexDirection: "row", gap: 5 }}>
                {[1, 2, 3, 4].map((paso) => ('''
V2 = '>Paso 6 de 6</Text>'
N2 = '>Paso 4 de 4</Text>'
V3 = open(S + 'V3.txt', encoding='utf-8').read()
N3 = '''          <Text style={styles.setupIntro}>
            Poné un nombre a este teléfono y el correo donde querés recibir los avisos.
          </Text>'''
V4 = '<CollapsibleSection grupo="permisos" title="Datos del teléfono" defaultOpen={grupoActual === "permisos"}>'
N4 = '<CollapsibleSection grupo="permisos" title="Datos del teléfono" defaultOpen={firstRun || grupoActual === "permisos"}>'

filas = [
    (AP, 'cuatro pasos, no seis', V1, N1),
    (AP, 'Paso 4 de 4', V2, N2),
    (AP, 'frase simple, sin modo administrador ni la empresa', V3, N3),
    (AP, 'datos del telefono abiertos la primera vez', V4, N4),
]
cambios = "$cambios = @(\n" + ',\n'.join("    @(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
cola = base[base.index('$descargas = @()'):].replace('.bak-version', SUF)
MENSAJE = 'LISTO: la app compila bien. Preparar este telefono: Paso 4 de 4 y sin Modo administrador (sale en la PROXIMA build, Android e iPhone).'
cola = re.sub(r'Ok "LISTO: la app compila bien\. Sale en la PROXIMA build[^"]*"', lambda m: 'Ok "%s"' % MENSAJE, cola)
assert MENSAJE in cola
cabeza = '''# aplicar-preparar-arriba-app.ps1 - App (PROXIMA build, Android e iPhone): parte de arriba de "Preparar este telefono": Paso 4 de 4 con 4 barras, sin VERSION ni la tarjeta "Modo administrador" (ni "la empresa"),
# una frase simple y "Datos del telefono" (nombre y correo) abierto la primera vez. Cambia App.tsx (respaldo .bak-17dic2026-preparar). Va en la carpeta de la APP.
'''
guardas = '''Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "App.tsx"))) { Mal "No encuentro App.tsx en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "App.tsx")).texto 'querés recibir los avisos') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
'''
total = cabeza + base[i0:j0] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›•®']
assert not bad, set(bad)
open(R + 'aplicar-preparar-arriba-app.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total), len(filas))
