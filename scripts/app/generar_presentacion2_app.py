# Genera scripts/aplicar-presentacion2-app.ps1 (app, PROXIMA build): presentacion, cambio 2.
# Luciano (16/12/2026), pantalla "Protege tus dispositivos": una idea por pantalla, en voseo, sin iconos que parezcan botones.
#  - Bienvenida.tsx: la lamina de Dispositivos pasa a 3: "Protege tus dispositivos" (dibujo nuevo IlusAlrededor: el telefono al centro con auriculares, reloj, llave del auto, iPad y llavero), "Si perdes el telefono" (dibujo nuevo IlusSonar, sin los tres botones) y "Foto del intruso" (IlusAntirrobo que ya existia).
#  - Total 8 laminas. "INGRESA EL CODIGO" -> "INGRESA EL CODIGO" en voseo en el dibujo del telefono bloqueado.
import re
R = '/home/user/Murray/scripts/'
base = open(R + 'aplicar-version-captura-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
SUF = '.bak-16dic2026-presentacion2'
def psq(s):
    return "'" + s.replace("'", "''") + "'"

B = 'src\\Bienvenida.tsx'

NUEVOS = """function IlusAlrededor({ c }: { c: Colores }) {
  const cuerpo = c.noche ? "#41507F" : "#9CABCB";
  const suave = c.noche ? "#243056" : "#CAD5EC";
  return (
    <View style={MARCO}>
      <Circulo x={160} y={135} r={112} borde={DORADO} />
      <Circulo x={160} y={135} r={74} relleno={c.noche ? "#16203F" : "#EEF2FB"} />
      <View style={{ position: "absolute", left: 124, top: 76, width: 72, height: 118, borderRadius: 20, borderWidth: 2, borderColor: c.noche ? "#5B6BA3" : "#14213D", backgroundColor: "#14213D", alignItems: "center", justifyContent: "center" }}>
        <View style={{ width: 60, height: 104, borderRadius: 14, backgroundColor: "#1B2D5E", alignItems: "center", justifyContent: "center" }}>
          <Logo ancho={42} />
        </View>
      </View>
      <View style={{ position: "absolute", left: 30, top: 26, width: 56, height: 56 }}>
        <View style={{ position: "absolute", left: 6, top: 0, width: 44, height: 40, borderTopLeftRadius: 22, borderTopRightRadius: 22, borderWidth: 5, borderBottomWidth: 0, borderColor: c.azul }} />
        <View style={{ position: "absolute", left: 0, top: 26, width: 16, height: 26, borderRadius: 8, backgroundColor: c.azul }} />
        <View style={{ position: "absolute", left: 40, top: 26, width: 16, height: 26, borderRadius: 8, backgroundColor: c.azul }} />
      </View>
      <View style={{ position: "absolute", left: 236, top: 20, width: 40, height: 70, alignItems: "center" }}>
        <View style={{ width: 22, height: 14, backgroundColor: suave }} />
        <View style={{ width: 40, height: 42, borderRadius: 12, backgroundColor: DORADO, alignItems: "center", justifyContent: "center" }}>
          <View style={{ width: 28, height: 30, borderRadius: 8, backgroundColor: "#14213D" }} />
        </View>
        <View style={{ width: 22, height: 14, backgroundColor: suave }} />
      </View>
      <View style={{ position: "absolute", left: 14, top: 170, width: 84, height: 62, borderRadius: 10, backgroundColor: cuerpo, alignItems: "center", justifyContent: "center" }}>
        <View style={{ width: 74, height: 52, borderRadius: 5, backgroundColor: c.noche ? "#1B2D5E" : "#EAF0F7" }} />
      </View>
      <View style={{ position: "absolute", left: 250, top: 170, width: 46, height: 62, borderRadius: 14, backgroundColor: c.azul, alignItems: "center", paddingTop: 8 }}>
        <View style={{ width: 12, height: 12, borderRadius: 6, backgroundColor: c.noche ? "#0B1020" : "#FAF8F3" }} />
        <View style={{ width: 16, height: 16, borderRadius: 8, backgroundColor: c.noche ? DORADO : "#14213D", marginTop: 10 }} />
        <View style={{ width: 24, height: 11, borderRadius: 4, backgroundColor: c.noche ? DORADO : "#14213D", marginTop: 6 }} />
      </View>
      <View style={{ position: "absolute", left: 134, top: 212, width: 52, height: 52 }}>
        <View style={{ position: "absolute", left: 0, top: 0, width: 30, height: 30, borderRadius: 15, borderWidth: 4, borderColor: cuerpo }} />
        <View style={{ position: "absolute", left: 22, top: 22, width: 24, height: 24, borderRadius: 7, backgroundColor: DORADO }} />
      </View>
    </View>
  );
}

function IlusSonar({ c }: { c: Colores }) {
  return (
    <View style={MARCO}>
      <Circulo x={160} y={120} r={118} relleno={c.noche ? "rgba(65,80,127,0.18)" : "rgba(156,171,203,0.18)"} />
      <Circulo x={160} y={120} r={88} relleno={c.noche ? "rgba(65,80,127,0.28)" : "rgba(156,171,203,0.28)"} />
      <Circulo x={160} y={120} r={60} relleno={c.noche ? "#16203F" : "#EEF2FB"} />
      <View style={{ position: "absolute", left: 123, top: 62, width: 74, height: 128, borderRadius: 20, borderWidth: 2, borderColor: c.noche ? "#5B6BA3" : "#14213D", backgroundColor: "#14213D", alignItems: "center", justifyContent: "center", elevation: 8 }}>
        <View style={{ width: 62, height: 112, borderRadius: 14, backgroundColor: "#1B2D5E", alignItems: "center", justifyContent: "center" }}>
          <Logo ancho={44} />
        </View>
      </View>
      <View style={{ position: "absolute", left: 236, top: 70, width: 44, height: 44, borderRadius: 22, backgroundColor: DORADO, alignItems: "center", justifyContent: "center" }}>
        <Icono nombre="pin" color="#3A2A05" tam={22} />
      </View>
      <View style={{ position: "absolute", left: 0, right: 0, bottom: 4, alignItems: "center" }}>
        <Pastilla c={c} texto="Modo perdido activado" fondo={c.p.doradoRelleno} color={c.p.sobreDorado} />
      </View>
    </View>
  );
}

"""

V_DIAPO = 'type Diapo = { titulo: string; texto: string; ilus: (c: Colores) => ReactNode; boton: string };'

V_DISP = """  {
    titulo: "Protege tus dispositivos",
    texto: "• Si pierdes el teléfono: hazlo sonar, ubícalo y activa el Modo perdido.\\n• Si alguien intenta abrirlo, se guarda una foto, 10 segundos de audio y la ubicación.\\n• Suma relojes, auriculares y objetos con Bluetooth: te avisamos si se alejan.",
    ilus: (c) => <IlusPerdido c={c} />,
    boton: "Siguiente",
  },"""
N_DISP = """  {
    titulo: "Protegé tus dispositivos",
    texto: "Sumá tu reloj, auriculares y llaves con Bluetooth: te avisamos si se alejan.",
    ilus: (c) => <IlusAlrededor c={c} />,
    boton: "Siguiente",
  },
  {
    titulo: "Si perdés el teléfono",
    texto: "Hacelo sonar, ubicalo en el mapa y activá el Modo perdido.",
    ilus: (c) => <IlusSonar c={c} />,
    boton: "Siguiente",
  },
  {
    titulo: "Foto del intruso",
    texto: "Si alguien intenta abrirlo, se guarda una foto, 10 segundos de audio y la ubicación.",
    ilus: (c) => <IlusAntirrobo c={c} />,
    boton: "Siguiente",
  },"""

V_AGR = """// Presentacion corta: una lamina por tema, seis en total (Familia: mapa, SOS y avisos de lugares; Dispositivos; Salud y cuidado; Todo listo).
const AGRUPAR: number[][] = [[0], [1], [2], [3], [4], [5]];"""
N_AGR = """// Presentacion corta: una lamina por tema, ocho en total (Familia: mapa, SOS y avisos de lugares; Dispositivos: alrededor, perdido y foto del intruso; Salud y cuidado; Todo listo).
const AGRUPAR: number[][] = [[0], [1], [2], [3], [4], [5], [6], [7]];"""

V_COM = '// Bienvenida: 6 laminas (Familia en tres, Dispositivos, Salud y cuidado, Todo listo) que se muestran una sola vez, antes de pedir'
N_COM = '// Bienvenida: 8 laminas (Familia en tres, Dispositivos en tres, Salud y cuidado, Todo listo) que se muestran una sola vez, antes de pedir'

V_COD = 'INGRESA EL CÓDIGO'
N_COD = 'INGRESÁ EL CÓDIGO'

filas = [
    (B, 'encabezado: ocho laminas', V_COM, N_COM),
    (B, 'dibujos nuevos (alrededor y perdido)', V_DIAPO, NUEVOS + V_DIAPO),
    (B, 'Dispositivos en tres laminas', V_DISP, N_DISP),
    (B, 'una lamina por tema (ocho)', V_AGR, N_AGR),
    (B, 'voseo en el telefono bloqueado', V_COD, N_COD),
]
cambios = "$cambios = @(\n" + ',\n'.join(("    ," if len(filas) == 1 else "    ") + "@(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
cola = base[base.index('$descargas = @()'):].replace('.bak-version', SUF)
MENSAJE = 'LISTO: la app compila bien. Presentacion: Dispositivos en tres pantallas (sale en la PROXIMA build, Android e iPhone).'
cola = re.sub(r'Ok "LISTO: la app compila bien\. Sale en la PROXIMA build[^"]*"', 'Ok "%s"' % MENSAJE, cola)
assert MENSAJE in cola
cabeza = '''# aplicar-presentacion2-app.ps1 - App (PROXIMA build, Android e iPhone): presentacion, cambio 2.
# "Protege tus dispositivos" se separa en tres pantallas (dispositivos alrededor del telefono, si perdes el telefono, foto del intruso) con una frase corta en voseo cada una.
# Cambia src\\Bienvenida.tsx (respaldo .bak-16dic2026-presentacion2). Va en la carpeta de la APP.
'''
guardas = '''Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "src\\Bienvenida.tsx"))) { Mal "No encuentro src\\Bienvenida.tsx en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "src\\Bienvenida.tsx")).texto 'Pedí ayuda en un segundo') -ne 1) { Mal "src\\Bienvenida.tsx no tiene la Familia en tres pantallas (falta aplicar antes aplicar-presentacion1-app). No toco nada."; return }
if ((Contar (Leer (Join-Path $raiz "src\\Bienvenida.tsx")).texto 'function IlusAlrededor') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
'''
total = cabeza + base[i0:j0] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›•']
assert not bad, set(bad)
open(R + 'aplicar-presentacion2-app.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total), len(filas))
