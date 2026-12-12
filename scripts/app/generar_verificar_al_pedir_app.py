# Genera scripts/aplicar-verificar-al-pedir-app.ps1 (app, PROXIMA build): cuando el mapa avisa {tipo:"verificar_identidad"} (alguien sin verificar quiso pedir foto y audio a otra persona),
# la app muestra "Confirma tu identidad" con "Verificar ahora" (abre Ajustes > Verificar mi identidad) y "Ahora no". Se vuelve a ofrecer cada vez que lo intente hasta que la aprueben; despues nunca mas (lo decide el servidor).
import re
R = '/home/user/Murray/scripts/'
base = open(R + 'aplicar-version-captura-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
SUF = '.bak-12dic2026-verificar'
def psq(s):
    return "'" + s.replace("'", "''") + "'"
M = 'src\\MapaEnApp.tsx'; I = 'src\\InicioMapa.tsx'; A = 'App.tsx'
filas = [
 (M, 'mapa: importar Alert',
  'import { ActivityIndicator, AppState, Linking, Pressable, StyleSheet, Text, View } from "react-native";',
  'import { ActivityIndicator, Alert, AppState, Linking, Pressable, StyleSheet, Text, View } from "react-native";'),
 (M, 'mapa: propiedad onVerificar',
  '  onVincular: () => void;\n};\n\nexport function MapaEnApp({ paleta: P, tema, onVincular }: Props) {',
  '  onVincular: () => void;\n  /** Abre la verificacion de identidad (cuando alguien sin verificar quiere pedir foto y audio a otra persona). */\n  onVerificar?: () => void;\n};\n\nexport function MapaEnApp({ paleta: P, tema, onVincular, onVerificar }: Props) {'),
 (M, 'mapa: el aviso verificar_identidad',
  '      if (dato.tipo === "sin_sesion") setEstado("error");',
  '      if (dato.tipo === "verificar_identidad") {\n        // Para pedirle foto y audio a OTRA persona hay que haberse verificado (una sola vez). Se ofrece hacerlo ahora.\n        Alert.alert(\n          "Confirma tu identidad",\n          "Para pedirle foto y audio a otra persona, primero confirmamos que eres tú con tu DNI y una selfie. Se hace una sola vez.",\n          [\n            { text: "Ahora no", style: "cancel" },\n            { text: "Verificar ahora", onPress: () => onVerificar?.() },\n          ],\n        );\n        return;\n      }\n      if (dato.tipo === "sin_sesion") setEstado("error");'),
 (I, 'inicio: propiedad onVerificar',
  '  onVincular: () => void;\n  /** La banda de permisos que faltan, si hace falta mostrarla. */',
  '  onVincular: () => void;\n  /** Abre la verificacion de identidad (viene del mapa). */\n  onVerificar?: () => void;\n  /** La banda de permisos que faltan, si hace falta mostrarla. */'),
 (I, 'inicio: firma y mapa',
  'export function InicioMapa({ paleta: P, tema, nombre, enLinea, onVincular, banda, aviso }: Props) {',
  'export function InicioMapa({ paleta: P, tema, nombre, enLinea, onVincular, onVerificar, banda, aviso }: Props) {'),
 (I, 'inicio: pasa onVerificar al mapa',
  '      <MapaEnApp paleta={P} tema={tema} onVincular={onVincular} />',
  '      <MapaEnApp paleta={P} tema={tema} onVincular={onVincular} onVerificar={onVerificar} />'),
 (A, 'App: el Inicio abre la verificacion',
  '          onVincular={() => elegirGrupo("conexion")}\n          botones={{',
  '          onVincular={() => elegirGrupo("conexion")}\n          onVerificar={() => elegirGrupo("identidad")}\n          botones={{'),
]
cambios = "$cambios = @(\n" + ',\n'.join(("    ," if len(filas) == 1 else "    ") + "@(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
cola = base[base.index('$descargas = @()'):].replace('.bak-version', SUF)
MENSAJE = 'LISTO: la app compila bien. Al intentar pedir evidencia sin estar verificado, la app ofrece verificar ahora (sale en la PROXIMA build, Android e iPhone).'
cola = re.sub(r'Ok "LISTO: la app compila bien\. Sale en la PROXIMA build[^"]*"', 'Ok "%s"' % MENSAJE, cola)
assert MENSAJE in cola
cabeza = '''# aplicar-verificar-al-pedir-app.ps1 - App (PROXIMA build, Android e iPhone): al intentar pedir foto y audio a otra persona sin estar verificado, el mapa avisa a la app y la app ofrece "Verificar ahora" (abre Ajustes > Verificar mi identidad) o "Ahora no".
# Cambia src\\MapaEnApp.tsx, src\\InicioMapa.tsx y App.tsx (respaldo .bak-12dic2026-verificar). Va en la carpeta de la APP. Funciona junto con aplicar-verificar-al-pedir-panel.ps1 (el panel manda el aviso).
'''
guardas = '''Ok "Carpeta correcta"
foreach ($n in @("App.tsx", "src\\MapaEnApp.tsx", "src\\InicioMapa.tsx")) { if (-not (Test-Path (Join-Path $raiz $n))) { Mal ("No encuentro " + $n + " en esta carpeta."); return } }
if ((Contar (Leer (Join-Path $raiz "src\\MapaEnApp.tsx")).texto 'verificar_identidad') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
'''
total = cabeza + base[i0:j0] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›•']
assert not bad, set(bad)
open(R + 'aplicar-verificar-al-pedir-app.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total), len(filas))
