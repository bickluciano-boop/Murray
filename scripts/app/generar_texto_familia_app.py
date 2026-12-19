# Genera scripts/aplicar-texto-familia-app.ps1 (app, PROXIMA build): arregla la coma de la primera pantalla de la presentacion, pone en voseo dos titulos corrige el final de Dispositivos (cualquier dispositivo, no solo el telefono) y el texto de Un ultimo paso (sin contar permisos).
# Luciano (19/12/2026, foto de la pantalla "Cuida a tu familia"): "esta mal puesta la coma".
# "Mirá dónde está cada uno, en el mapa y en vivo, y recibí un aviso..." -> la coma despues de "uno" separa "cada uno" de "en el mapa": sobra. Queda "Mirá dónde está cada uno en el mapa y en vivo, y recibí un aviso si alguien pide ayuda."
# De paso, voseo (regla de la app): "Cuida a tu familia" -> "Cuidá a tu familia"; "Cuida a quien más lo necesita" -> "Cuidá a quien más lo necesita".
# Dispositivos (Luciano 19/12/2026, foto): el final debe hablar de cualquier dispositivo que se pierda; confirmo que hoy se encuentra la computadora y cualquier cosa enlazada.
# Toca src\\Bienvenida.tsx (respaldo .bak-19dic2026-textofamilia). Solo cambia textos.
import re
R = '/home/user/Murray/scripts/'
base = open(R + 'aplicar-version-captura-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
SUF = '.bak-19dic2026-textofamilia'
def psq(s):
    return "'" + s.replace("'", "''") + "'"
M = 'src\\Bienvenida.tsx'

PARES = [
    ('texto familia: voseo en el titulo y coma corregida',
     '    titulo: "Cuida a tu familia",\n'
     '    texto: "Mirá dónde está cada uno, en el mapa y en vivo, y recibí un aviso si alguien pide ayuda.",\n',
     '    titulo: "Cuidá a tu familia",\n'
     '    texto: "Mirá dónde está cada uno en el mapa y en vivo, y recibí un aviso si alguien pide ayuda.",\n'),
    ('texto mayores: voseo en el titulo',
     '    titulo: "Cuida a quien más lo necesita",\n',
     '    titulo: "Cuidá a quien más lo necesita",\n'),
    ('texto dispositivos: si pierden cualquier dispositivo, no solo el telefono',
     '    texto: "Sumá tu teléfono, notebook, reloj, auriculares, llaves y más: te avisamos si se alejan, y si perdés el teléfono lo encontrás.",\n',
     '    texto: "Sumá tu teléfono, notebook, reloj, auriculares, llaves y más: te avisamos si se alejan, y si perdés alguno de ellos, lo encontrás.",\n'),
    ('texto ultimo paso: sin contar los permisos (la app pide cinco mas adelante)',
     '    texto: "Falta que Ojo Guard tenga dos permisos para avisarte a tiempo: tu ubicación y los avisos. Te los pedimos uno por uno.",\n',
     '    texto: "Falta darle a Ojo Guard los permisos para avisarte a tiempo. Te los pedimos uno por uno y te explicamos para qué sirve cada uno.",\n'),
]
filas = [(M, t, v, n) for (t, v, n) in PARES]
# Una sola fila: la coma inicial evita que PowerShell aplane @(@(...)) (si no, $c[0] es la primera letra).
cambios = "$cambios = @(\n" + ',\n'.join("    " + ("," if len(filas) == 1 else "") + "@(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
cola = base[base.index('$descargas = @()'):].replace('.bak-version', SUF)
MENSAJE = 'LISTO: la app compila bien. Presentacion: coma corregida en la primera pantalla, titulos en voseo, final de Dispositivos y Un ultimo paso (sale en la PROXIMA build, Android e iPhone).'
cola = re.sub(r'Ok "LISTO: la app compila bien\. Sale en la PROXIMA build[^"]*"', lambda m: 'Ok "%s"' % MENSAJE, cola)
assert MENSAJE in cola
cabeza = '''# aplicar-texto-familia-app.ps1 - App (PROXIMA build, Android e iPhone): presentacion, coma de la primera pantalla, titulos en voseo, final de Dispositivos y Un ultimo paso.
# Cambia src\\Bienvenida.tsx (respaldo .bak-19dic2026-textofamilia). Va en la carpeta de la APP.
'''
guardas = '''Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "src\\Bienvenida.tsx"))) { Mal "No encuentro src\\Bienvenida.tsx en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "src\\Bienvenida.tsx")).texto 'titulo: "Cuidá a tu familia"') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
'''
total = cabeza + base[i0:j0] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›•®']
assert not bad, set(bad)
open(R + 'aplicar-texto-familia-app.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total), len(filas))
