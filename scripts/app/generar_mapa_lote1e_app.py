# Genera scripts/aplicar-mapa-lote1e-app.ps1 (app, PROXIMA build iPhone): lote 1e (16/12/2026).
# Problema medido en el iPhone (build 84): al ir de Perfil a Inicio el mapa se recarga (sale "Entra a tu cuenta" y despues "Cargando").
# Causa probable: el Inicio se escondia con display none; en iPhone una ventana web sin pantalla puede ser soltada de memoria por iOS y, al volver,
# se recarga con el enlace de un solo uso ya gastado (pantalla de acceso) y despues la app la vuelve a cargar.
# Arreglo: el Inicio escondido NO usa display none: queda del mismo tamano, invisible (opacity 0), sin toques y escondido para VoiceOver.
# Requiere el lote 1b de la app (const vistaInicio). Solo cambia App.tsx.
import re
R = '/home/user/Murray/scripts/'
base = open(R + 'aplicar-version-captura-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
SUF = '.bak-16dic2026-lote1e'
def psq(s):
    return "'" + s.replace("'", "''") + "'"
AP = 'App.tsx'
filas = []
def cambio(archivo, rotulo, viejo, nuevo):
    filas.append((archivo, rotulo, viejo, nuevo))

cambio(AP, 'App: el Inicio escondido queda en pantalla, invisible (no display none)',
 '<SafeAreaView style={esInicio ? styles.setupRoot : [styles.setupRoot, { display: "none" }]}>',
 '<SafeAreaView\n'
 '        style={esInicio ? styles.setupRoot : [styles.setupRoot, { position: "absolute", top: 0, left: 0, right: 0, bottom: 0, opacity: 0 }]}\n'
 '        pointerEvents={esInicio ? "auto" : "none"}\n'
 '        accessibilityElementsHidden={!esInicio}\n'
 '        importantForAccessibility={esInicio ? "auto" : "no-hide-descendants"}\n'
 '      >')

cambios = "$cambios = @(\n" + ',\n'.join("    " + ("," if len(filas) == 1 else "") + "@(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
cola = base[base.index('$descargas = @()'):].replace('.bak-version', SUF)
MENSAJE = 'LISTO: la app compila bien. El mapa escondido en Perfil y Ajustes ya no se pierde de memoria: sale en la PROXIMA build.'
cola = re.sub(r'Ok "LISTO: la app compila bien\. Sale en la PROXIMA build[^"]*"', 'Ok "%s"' % MENSAJE, cola)
assert MENSAJE in cola
cabeza = '''# aplicar-mapa-lote1e-app.ps1 - App (PROXIMA build): lote 1e del mapa (16/12/2026): el mapa escondido en Perfil y Ajustes ya no usa display none (iOS lo soltaba de memoria y recargaba al volver a Inicio).
# Cambia solo App.tsx (respaldo .bak-16dic2026-lote1e). Va en la carpeta de la APP. Necesita el lote 1b de la app ya aplicado. Si la revision de tipos falla, deja todo como estaba.
'''
guardas = '''Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "App.tsx"))) { Mal "No encuentro App.tsx en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "App.tsx")).texto 'no-hide-descendants') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
if ((Contar (Leer (Join-Path $raiz "App.tsx")).texto 'const vistaInicio') -eq 0) { Mal "Falta aplicar primero aplicar-mapa-lote1b-app.ps1. No toco nada."; return }
'''
total = cabeza + base[i0:j0] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›•']
assert not bad, set(bad)
open(R + 'aplicar-mapa-lote1e-app.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total), len(filas))
