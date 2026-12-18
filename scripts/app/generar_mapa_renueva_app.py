# Genera scripts/aplicar-mapa-renueva-app.ps1 (app, PROXIMA build): el mapa de la app se renueva solo cuando cae en la pantalla de entrada y no se tapa si falla la conexion.
# Luciano (17-18/12/2026, dos iPhone): "Entra a tu cuenta" aparecia dentro del mapa, "No se pudo cargar el mapa... The network connection was lost" tapaba todo,
# y en otras apps las personas nunca desaparecen. Causa (leida en el servidor): el mapa se abre con un enlace de UN SOLO USO que vence al minuto; si ya se uso o vencio,
# el servidor manda a /acceso-v7 (sin ?app=mapa) = pantalla de entrada.
#  - Si la ventana del mapa termina en una pagina del panel que NO es el mapa (sin app=mapa), pide un enlace nuevo en silencio (como mucho 3 por minuto).
#  - El aviso "sin_sesion" del mapa tambien renueva el acceso solo (antes tapaba el mapa con el cartel de error).
#  - Si el mapa ya habia andado y falla la conexion, NO se tapa: aparece un aviso chico "Sin conexion con el mapa" + Reintentar, y se reintenta solo cada 15 s.
#  - Al renovar con un mapa que ya andaba, no se vuelve a tapar con "Cargando".
# Toca src\MapaEnApp.tsx (respaldo .bak-18dic2026-mapa). Va en la carpeta de la APP.
import re
R = '/home/user/Murray/scripts/'
base = open(R + 'aplicar-version-captura-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
SUF = '.bak-18dic2026-mapa'
def psq(s):
    return "'" + s.replace("'", "''") + "'"
M = 'src\\MapaEnApp.tsx'

PARES = [
    ('mapa: recuerda si alguna vez anduvo',
     '  const listoRef = useRef(false);\n',
     '  const listoRef = useRef(false);\n'
     '  // Si el mapa ya anduvo una vez: ante una falla de conexion no se tapa, se muestra un aviso chico.\n'
     '  const habiaMapa = useRef(false);\n'),
    ('mapa: al renovar con un mapa que anduvo no se tapa con Cargando',
     '    setEstado("cargando");\n    setMotivo("");\n    try {\n      const vinculo = await loadNativeEnrollment();\n',
     '    setEstado(habiaMapa.current ? "listo" : "cargando");\n    setMotivo("");\n    try {\n      const vinculo = await loadNativeEnrollment();\n'),
    ('mapa: marca que anduvo',
     '    listoRef.current = estado === "listo";\n',
     '    listoRef.current = estado === "listo";\n    if (estado === "listo") habiaMapa.current = true;\n'),
    ('mapa: reintento solo cada 15 s cuando falla con el mapa ya andado',
     '  useEffect(() => {\n    listoRef.current = estado === "listo";\n',
     '  // Si falla la conexion con un mapa que ya andaba, se reintenta solo cada 15 segundos (como mucho 3 por minuto, ver recargarSola).\n'
     '  useEffect(() => {\n'
     '    if (estado !== "error" || !habiaMapa.current) return;\n'
     '    const otra = setTimeout(() => recargarSola("Sin conexión con el mapa."), 15_000);\n'
     '    return () => clearTimeout(otra);\n'
     '  }, [estado, motivo, recargarSola]);\n\n'
     '  useEffect(() => {\n    listoRef.current = estado === "listo";\n'),
    ('mapa: sin_sesion renueva el acceso solo',
     '      if (dato.tipo === "sin_sesion") setEstado("error");\n',
     '      if (dato.tipo === "sin_sesion") recargarSola("La sesión del mapa venció.");\n'),
    ('mapa: si cae en la pantalla de entrada, renueva solo',
     '          onMessage={alMensaje}\n',
     '          onMessage={alMensaje}\n'
     '          // El enlace de acceso es de un solo uso y vence al minuto: si ya se uso o vencio, el servidor manda a la pantalla de entrada (sin app=mapa). Se pide uno nuevo en silencio.\n'
     '          onNavigationStateChange={(nav: { url?: string; loading?: boolean }) => {\n'
     '            const url = nav.url ?? "";\n'
     '            if (nav.loading === false && url.startsWith(ORIGEN) && !url.includes("app=mapa") && !url.includes("/auth/device") && !huboLatido.current) recargarSola("El acceso al mapa venció.");\n'
     '          }}\n'),
    ('mapa: el cartel que tapa solo si nunca anduvo',
     '      {estado === "error" ? (\n        <View style={s.velo}>\n',
     '      {estado === "error" && !habiaMapa.current ? (\n        <View style={s.velo}>\n'),
    ('mapa: aviso chico de sin conexion si ya habia andado',
     '      {estado === "listo" && lento ? (\n',
     '      {estado === "error" && habiaMapa.current ? (\n'
     '        <View style={s.avisoLento}>\n'
     '          <Text style={s.avisoLentoTexto}>Sin conexión con el mapa. Se reintenta solo.</Text>\n'
     '          <Pressable accessibilityRole="button" onPress={() => void cargar()}>\n'
     '            <Text style={s.avisoLentoBoton}>Reintentar</Text>\n'
     '          </Pressable>\n'
     '        </View>\n'
     '      ) : null}\n\n'
     '      {estado === "listo" && lento ? (\n'),
]
filas = [(M, t, v, n) for (t, v, n) in PARES]
cambios = "$cambios = @(\n" + ',\n'.join("    @(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
cola = base[base.index('$descargas = @()'):].replace('.bak-version', SUF)
MENSAJE = 'LISTO: la app compila bien. El mapa se renueva solo si cae en la pantalla de entrada y no se tapa si falla la conexion (sale en la PROXIMA build, Android e iPhone).'
cola = re.sub(r'Ok "LISTO: la app compila bien\. Sale en la PROXIMA build[^"]*"', lambda m: 'Ok "%s"' % MENSAJE, cola)
assert MENSAJE in cola
cabeza = '''# aplicar-mapa-renueva-app.ps1 - App (PROXIMA build, Android e iPhone): el mapa se renueva solo si cae en la pantalla de entrada y no se tapa si falla la conexion.
# Cambia src\\MapaEnApp.tsx (respaldo .bak-18dic2026-mapa). Va en la carpeta de la APP (la que tiene app.json).
'''
guardas = '''Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "src\\MapaEnApp.tsx"))) { Mal "No encuentro src\\MapaEnApp.tsx en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "src\\MapaEnApp.tsx")).texto 'const habiaMapa = useRef(false);') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
'''
total = cabeza + base[i0:j0] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›•®']
assert not bad, set(bad)
open(R + 'aplicar-mapa-renueva-app.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total), len(filas))
