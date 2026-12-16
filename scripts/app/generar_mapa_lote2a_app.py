# Genera scripts/aplicar-mapa-lote2a-app.ps1 (app, PROXIMA build iPhone = build 85): vuelve el mapa y el Inicio al codigo de la build 83 y agrega solo dos cosas (16/12/2026).
# Luciano: la build 84 (lote 1b de la app) recargaba el mapa solo cada 8-28 s (medido con wrangler tail en el 13 Pro); con la 83 anda bien.
# Este instalador toma como BASE los respaldos del lote 1b (= codigo de la 83) de App.tsx y src\MapaEnApp.tsx (no el archivo actual), aplica:
#   1) App.tsx: sin la X de arriba a la izquierda del Inicio (esa X vuelve a la pantalla de guardia = teclado numerico; la clave solo se pide al abrir la app).
#   2) src\MapaEnApp.tsx: "Cargando el mapa" -> "Cargando tu mapa".
# y escribe el resultado sobre los archivos actuales (los de la 84 quedan en .bak-16dic2026-lote2a). src\familyLocation.ts (ubicacion al abrir) y src\GruposConfiguracion.tsx (Panel neutro) del lote 1b se dejan como estan.
import re
R = '/home/user/Murray/scripts/'
base = open(R + 'aplicar-version-captura-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
SUF = '.bak-16dic2026-lote2a'
BASE_SUF = '.bak-16dic2026-lote1b'
def psq(s):
    return "'" + s.replace("'", "''") + "'"
AP = 'App.tsx'; MP = 'src\\MapaEnApp.tsx'
filas = []
def cambio(archivo, rotulo, viejo, nuevo):
    filas.append((archivo, rotulo, viejo, nuevo))

cambio(AP, 'Inicio: sin la X que vuelve a la pantalla de guardia',
 '        <HelpButton context="settings" />\n'
 '        {onCancel ? (\n'
 '          <Pressable\n'
 '            accessibilityLabel="Volver a la pantalla de guardia"\n'
 '            accessibilityRole="button"\n'
 '            onPress={onCancel}\n'
 '            style={styles.closeSettingsButton}\n'
 '          >\n'
 '            <Text style={styles.closeSettingsButtonText}>✕</Text>\n'
 '          </Pressable>\n'
 '        ) : null}\n'
 '        <InicioMapa\n',
 '        <HelpButton context="settings" />\n'
 '        {/* Sin la X en el Inicio: la clave se pide solo al abrir la app, nunca mientras se usa (pedido de Luciano, 16/12/2026). */}\n'
 '        <InicioMapa\n')
cambio(MP, 'mapa: Cargando tu mapa', 'Cargando el mapa', 'Cargando tu mapa')

cambios = "$cambios = @(\n" + ',\n'.join("    @(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
cola = base[base.index('$descargas = @()'):].replace('.bak-version', SUF)
# La BASE de App.tsx y MapaEnApp.tsx son los respaldos del lote 1b (codigo de la 83), no los archivos actuales.
viejo_lectura = '    if (-not $archivos.ContainsKey($c[0])) { $archivos[$c[0]] = Leer $ruta }'
nuevo_lectura = '    if (-not $archivos.ContainsKey($c[0])) { $archivos[$c[0]] = Leer ($ruta + ".bak-16dic2026-lote1b") }'
assert cola.count(viejo_lectura) == 1
cola = cola.replace(viejo_lectura, nuevo_lectura)
viejo_ex = '    $ruta = Join-Path $raiz $c[0]\n    if (-not (Test-Path $ruta)) { Mal ("No encuentro " + $c[0]); return }\n'
assert cola.count(viejo_ex) == 1
cola = cola.replace(viejo_ex, '    $ruta = Join-Path $raiz $c[0]\n    if (-not (Test-Path $ruta)) { Mal ("No encuentro " + $c[0]); return }\n    if (-not (Test-Path ($ruta + ".bak-16dic2026-lote1b"))) { Mal ("No encuentro el respaldo " + $c[0] + ".bak-16dic2026-lote1b (la base de la build 83). No toco nada."); return }\n')
MENSAJE = 'LISTO: la app compila bien. Mapa e Inicio como en la build 83, sin la X del Inicio y con la ubicacion al abrir: sale en la PROXIMA build (85).'
cola = re.sub(r'Ok "LISTO: la app compila bien\. Sale en la PROXIMA build[^"]*"', 'Ok "%s"' % MENSAJE, cola)
assert MENSAJE in cola
cabeza = '''# aplicar-mapa-lote2a-app.ps1 - App (PROXIMA build, la 85): mapa e Inicio como en la build 83 (que anda bien), sin la X del Inicio. Se queda con la ubicacion al abrir y la pestana Panel neutra del lote 1b.
# Toma como base los respaldos .bak-16dic2026-lote1b de App.tsx y src\\MapaEnApp.tsx (el codigo de la 83) y escribe el resultado sobre los archivos actuales (los de la 84 quedan en .bak-16dic2026-lote2a). Va en la carpeta de la APP. Si la revision de tipos falla, deja todo como estaba.
'''
guardas = '''Ok "Carpeta correcta"
foreach ($t in @("App.tsx", "src\\MapaEnApp.tsx", "src\\familyLocation.ts", "src\\GruposConfiguracion.tsx")) { if (-not (Test-Path (Join-Path $raiz $t))) { Mal ("No encuentro " + $t + " en esta carpeta."); return } }
if ((Contar (Leer (Join-Path $raiz "App.tsx")).texto 'Sin la X en el Inicio') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
if ((Contar (Leer (Join-Path $raiz "App.tsx")).texto 'const vistaInicio') -eq 0) { Avi "El Inicio ya no tiene el cambio de la build 84. Mandame esta pantalla antes de seguir."; return }
if (-not (Test-Path (Join-Path $raiz "App.tsx.bak-16dic2026-lote1b")) -or -not (Test-Path (Join-Path $raiz "src\\MapaEnApp.tsx.bak-16dic2026-lote1b"))) { Mal "No estan los respaldos .bak-16dic2026-lote1b (la base de la build 83). No toco nada."; return }
if ((Contar (Leer (Join-Path $raiz "App.tsx.bak-16dic2026-lote1b")).texto 'const vistaInicio') -ne 0) { Mal "El respaldo de App.tsx no es el de la build 83. No toco nada."; return }
if ((Contar (Leer (Join-Path $raiz "src\\MapaEnApp.tsx.bak-16dic2026-lote1b")).texto '__OJO_APP_UBICACION__') -ne 0) { Mal "El respaldo de MapaEnApp.tsx no es el de la build 83. No toco nada."; return }
'''
total = cabeza + base[i0:j0] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›•']
assert not bad, set(bad)
open(R + 'aplicar-mapa-lote2a-app.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total), len(filas))
