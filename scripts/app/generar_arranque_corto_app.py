# Genera scripts/aplicar-arranque-corto-app.ps1 (app, PROXIMA build): arranque corto.
# Luciano + una persona nueva (11/12/2026): la introduccion es larga y la verificacion de identidad frena a quien instala (la persona se frena en el paso 5 de 6).
#  - Bienvenida.tsx: de 7 laminas (13 temas de a dos) a 4: Familia, Dispositivos, Salud y cuidado (con "Proximamente" para la caida con reloj) y "Todo listo" (permisos). Los textos viejos quedan guardados en el archivo (TEMAS_ANTERIORES), sin usarse.
#  - ArranqueIdentidad.tsx: el arranque termina con la foto de perfil (paso 3 de 4). La verificacion de identidad ya no es parte del arranque: se ofrece despues, desde Perfil y cuando se la necesita para pedir evidencias.
# Se escribe sobre los archivos REALES de Luciano (adjuntados el 11/12/2026): hay que correr aplicar-camara/arranque anteriores, que ya estan aplicados.
import re
R = '/home/user/Murray/scripts/'
base = open(R + 'aplicar-version-captura-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
SUF = '.bak-11dic2026-arranque'
def psq(s):
    return "'" + s.replace("'", "''") + "'"

B = 'src\\Bienvenida.tsx'
A = 'src\\ArranqueIdentidad.tsx'

ILUS_SALUD = '''function IlusSalud({ c }: { c: Colores }) {
  return (
    <View style={[MARCO, { justifyContent: "center", gap: 12 }]}>
      <Fila c={c} icono="campana" titulo="Medicamentos" sub="Aviso a la hora y confirmación" />
      <Fila c={c} icono="persona" titulo="Tarjeta de salud" sub="Datos para una emergencia" />
      <Fila c={c} icono="reloj" titulo="Caídas con un reloj" sub="Próximamente" />
    </View>
  );
}

'''
V_DIAPO = 'type Diapo = { titulo: string; texto: string; ilus: (c: Colores) => ReactNode; boton: string };'

TEMAS_NUEVOS = '''const TEMAS: Diapo[] = [
  {
    titulo: "Cuida a tu familia",
    texto: "• Mira dónde está cada uno, en el mapa y en vivo.\\n• Pide ayuda con el botón SOS: mantenlo 3 segundos y tu círculo recibe tu ubicación.\\n• Recibe avisos cuando alguien llega o sale de un lugar, como Casa o el Colegio.",
    ilus: (c) => <IlusMapa c={c} />,
    boton: "Siguiente",
  },
  {
    titulo: "Protege tus dispositivos",
    texto: "• Si pierdes el teléfono: hazlo sonar, ubícalo y activa el Modo perdido.\\n• Si alguien intenta abrirlo, se guarda una foto, 10 segundos de audio y la ubicación.\\n• Suma relojes, auriculares y objetos con Bluetooth: te avisamos si se alejan.",
    ilus: (c) => <IlusPerdido c={c} />,
    boton: "Siguiente",
  },
  {
    titulo: "Cuida a quien más lo necesita",
    texto: "• Recordatorios de medicamentos: la familia ve si ya confirmó que lo tomó.\\n• Avisos si el teléfono se queda sin batería o sin señal.\\n• Una tarjeta de salud con datos médicos para una emergencia.\\n• Próximamente: aviso a la familia si un reloj detecta una caída.",
    ilus: (c) => <IlusSalud c={c} />,
    boton: "Siguiente",
  },
  { titulo: "Todo listo para empezar", texto: "Falta darle a Ojo Guard dos permisos para poder avisarte a tiempo. Te los pedimos uno por uno, con una explicación cada vez.", ilus: (c) => <IlusListo c={c} />, boton: "Continuar" },
];

// Presentacion anterior (13 temas): ya no se muestra, se conserva para reutilizar los textos y dibujos.
const TEMAS_ANTERIORES: Diapo[] = ['''

V_AGR = '''// Las 13 explicaciones se mantienen tal cual; se juntan de a dos para pasar menos laminas (13 -> 7). Lo que decian no cambia.
const AGRUPAR: number[][] = [[0, 1], [2, 3], [4, 5], [6, 7], [8, 9], [10, 11], [12]];'''
N_AGR = '''// Presentacion corta (11/12/2026): una lamina por tema, cuatro en total (Familia, Dispositivos, Salud y cuidado, Todo listo).
const AGRUPAR: number[][] = [[0], [1], [2], [3]];'''

V_COM = '// Bienvenida: 7 laminas (13 explicaciones, juntadas de a dos) que se muestran una sola vez, antes de pedir'
N_COM = '// Bienvenida: 4 laminas (Familia, Dispositivos, Salud y cuidado, Todo listo) que se muestran una sola vez, antes de pedir'

V_TOT = 'const TOTAL_PASOS = 6;'
N_TOT = 'const TOTAL_PASOS = 4;'
V_PASO = '''  // Perfil = paso 3; datos del DNI = paso 4; selfie y resultado = paso 5 (el paso 6 es la pantalla siguiente).
  const pasoActual = etapa === "perfil" ? PRIMER_PASO : etapa === "datos" ? PRIMER_PASO + 1 : PRIMER_PASO + 2;'''
N_PASO = '''  // Perfil = paso 3 de 4 (el paso 4 es la pantalla siguiente, los permisos). La verificacion de identidad ya no es parte del arranque: se ofrece despues, desde Perfil, y cuando hace falta para pedir evidencias.
  const pasoActual = PRIMER_PASO;'''
V_USAR = '''      setGuardada(identidad);
      setAviso("");
      setEtapa("datos");'''
N_USAR = '''      setGuardada(identidad);
      setAviso("");
      onTerminar(identidad);'''

filas = [
    (B, 'encabezado: cuatro laminas', V_COM, N_COM),
    (B, 'dibujo nuevo de Salud', V_DIAPO, ILUS_SALUD + V_DIAPO),
    (B, 'temas nuevos (Familia, Dispositivos, Salud, Todo listo)', 'const TEMAS: Diapo[] = [', TEMAS_NUEVOS),
    (B, 'una lamina por tema', V_AGR, N_AGR),
    (A, 'el arranque tiene 4 pasos', V_TOT, N_TOT),
    (A, 'el paso actual es siempre el de la foto', V_PASO, N_PASO),
    (A, 'al usar la foto el arranque termina (sin verificacion)', V_USAR, N_USAR),
]
cambios = "$cambios = @(\n" + ',\n'.join(("    ," if len(filas) == 1 else "    ") + "@(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
cola = base[base.index('$descargas = @()'):].replace('.bak-version', SUF)
MENSAJE = 'LISTO: la app compila bien. Presentacion de 4 laminas y arranque sin verificacion (sale en la PROXIMA build, Android e iPhone).'
cola = re.sub(r'Ok "LISTO: la app compila bien\. Sale en la PROXIMA build[^"]*"', 'Ok "%s"' % MENSAJE, cola)
assert MENSAJE in cola
cabeza = '''# aplicar-arranque-corto-app.ps1 - App (PROXIMA build, Android e iPhone): arranque corto. Presentacion de 4 laminas (Familia, Dispositivos, Salud y cuidado con "Proximamente" para la caida con reloj, Todo listo)
# y el arranque termina con la foto de perfil (la verificacion de identidad ya no se pide al instalar: se ofrece despues, desde Perfil y al pedir evidencias).
# Cambia src\\Bienvenida.tsx y src\\ArranqueIdentidad.tsx (respaldo .bak-11dic2026-arranque). Va en la carpeta de la APP.
'''
guardas = '''Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "src\\Bienvenida.tsx"))) { Mal "No encuentro src\\Bienvenida.tsx en esta carpeta."; return }
if (-not (Test-Path (Join-Path $raiz "src\\ArranqueIdentidad.tsx"))) { Mal "No encuentro src\\ArranqueIdentidad.tsx en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "src\\Bienvenida.tsx")).texto 'function IlusSalud') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
'''
total = cabeza + base[i0:j0] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›•']
assert not bad, set(bad)
open(R + 'aplicar-arranque-corto-app.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total), len(filas))
