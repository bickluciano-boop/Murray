# Genera scripts/aplicar-mapa-lote1a-panel.ps1 (panel, src\panel-mapa.txt y src\panel-app.txt): textos del mapa de la lista de cambios del 16/12/2026 (lote 1a, SIN build de la app).
# Luciano (16/12/2026, prueba de instalacion como cliente nuevo en iPhone). Solo textos y rotulos; el mapa no se mueve ni se redibuja distinto.
#  - "Evidencia" -> "Foto del intruso" en tus equipos y "Foto y audio" en las personas.
#  - "Margen de error +-10 m" -> "Precision: 10 metros" (tarjeta de la app y tarjeta de la compu).
#  - "Cerca" -> "Cerca de vos" (no se entendia cerca de que).
#  - "Un dia" -> "Elegir dia" (se confundia con "Hoy").
#  - Aviso "Todavia no hay ubicaciones. Toca Ubicar ahora..." -> dice donde esta ese boton (dentro de la tarjeta del dispositivo).
#  - Tarjeta de la app: ya no repite "sin ubicacion" dos veces; la segunda linea explica que hacer.
#  - Pantalla de entrada: "Abriendo Ojo Guard MS..." -> "Abriendo Ojo Guard..." (sin el nombre interno).
# NO incluye (van con build de la app, lote 1b): el cartel de iOS en ingles, la primera ubicacion al activar, el mapa que recarga al tocar Inicio, la pestana "Panel", la bateria, los iconos con nombre.
import re
R = '/home/user/Murray/scripts/'
tpl = open(R + 'aplicar-bajar-panel.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
SUF = '.bak-16dic2026-lote1a'
def psq(s):
    return "'" + s.replace("'", "''") + "'"
M = 'src\\panel-mapa.txt'
A = 'src\\panel-app.txt'
filas = []
def cambio(archivo, rotulo, viejo, nuevo):
    filas.append((archivo, rotulo, viejo, nuevo))

cambio(M, 'aviso: donde esta el boton Ubicar ahora',
 'aviso("Todavía no hay ubicaciones. Toca «Ubicar ahora» para pedir la primera.");',
 'aviso("Todavía no hay ubicaciones. Tocá un dispositivo y después «Ubicar ahora».");')

cambio(M, 'boton Evidencia: Foto del intruso / Foto y audio',
 'baldosa("capture-evidence", ICONO_EVIDENCIA, "Evidencia", e.tipo === "persona"',
 'baldosa("capture-evidence", ICONO_EVIDENCIA, e.tipo === "persona" ? "Foto y audio" : "Foto del intruso", e.tipo === "persona"')

cambio(M, 'tarjeta de la app: Precision',
 '`Margen de error ±${Math.round(e.precision)} m`',
 '`Precisión: ${Math.round(e.precision)} metros`')

cambio(M, 'tarjeta de la compu: Precision',
 '<em>Margen de error</em>${elegido.precision === null ? "—" : `±${Math.round(elegido.precision)} m`}',
 '<em>Precisión</em>${elegido.precision === null ? "—" : `${Math.round(elegido.precision)} metros`}')

cambio(M, 'Cerca de vos',
 'return "Cerca";',
 'return "Cerca de vos";')

cambio(M, 'Un dia -> Elegir dia',
 '<button type="button" data-rango="dia">Un día</button>',
 '<button type="button" data-rango="dia">Elegir día</button>')

cambio(M, 'tarjeta de la app: sin ubicacion no se repite',
 '(e.lat !== null ? `${e.lat.toFixed(5)}, ${e.lng.toFixed(5)}` : "Todavía sin ubicación"))}</small></div>',
 '(e.lat !== null ? `${e.lat.toFixed(5)}, ${e.lng.toFixed(5)}` : (puedeOrdenar(e) ? "Tocá «Ubicar ahora» para pedir su ubicación." : "Todavía no mandó su ubicación.")))}</small></div>')

cambio(A, 'entrada: sin el nombre interno (1)', '"Acceso confirmado. Abriendo Ojo Guard MS…"', '"Acceso confirmado. Abriendo Ojo Guard…"')
cambio(A, 'entrada: sin el nombre interno (2)', '"Acceso seguro creado. Abriendo Ojo Guard MS…"', '"Acceso seguro creado. Abriendo Ojo Guard…"')
cambio(A, 'entrada: sin el nombre interno (3)', 'message.textContent = "Código aceptado. Abriendo Ojo Guard MS…"', 'message.textContent = "Código aceptado. Abriendo Ojo Guard…"')
cambio(A, 'entrada: sin el nombre interno (4)', '"Código de verificación creado. Abriendo Ojo Guard MS…"', '"Código de verificación creado. Abriendo Ojo Guard…"')
cambio(A, 'entrada: sin el nombre interno (5)', ': "Código aceptado. Abriendo Ojo Guard MS…"', ': "Código aceptado. Abriendo Ojo Guard…"')

cambios = "$cambios = @(\n" + ',\n'.join("    @(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
cabeza = '''# aplicar-mapa-lote1a-panel.ps1 - Ojo Guard MS: textos del mapa (lista de cambios del 16/12/2026, lote 1a, sin build de la app): "Foto del intruso", "Precision: N metros", "Cerca de vos", "Elegir dia", aviso de "Ubicar ahora" y entrada sin "MS".
# Cambia SOLO textos de src\\panel-mapa.txt y src\\panel-app.txt (el mapa no se mueve). Respaldo .bak-16dic2026-lote1a. Va en la carpeta del PANEL. Al final publica el panel solo.
'''
i = tpl.index('$ErrorActionPreference'); j = tpl.index('if (-not (Test-Path (Join-Path $raiz "wrangler.toml")))')
motor_ini = tpl[i:j]
guardas = '''if (-not (Test-Path (Join-Path $raiz "wrangler.toml"))) { Mal "Abri PowerShell en la carpeta del PANEL (la que tiene wrangler.toml), no la de la app."; return }
Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "src\\panel-mapa.txt"))) { Mal "No encuentro src\\panel-mapa.txt en esta carpeta."; return }
if (-not (Test-Path (Join-Path $raiz "src\\panel-app.txt"))) { Mal "No encuentro src\\panel-app.txt en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "src\\panel-mapa.txt")).texto 'Foto del intruso') -ne 0) { Avi "Esto ya estaba aplicado. No toco nada."; return }
'''
cola = tpl[tpl.index('$descargas = @()'):].replace('.bak-bajar', SUF)
cola = re.sub(r'Ok "LISTO: ojoguard.app/bajar ya funciona."\n', 'Ok "LISTO: textos del mapa nuevos publicados (Foto del intruso, Precision, Cerca de vos, Elegir dia)."\n', cola)
assert 'bak-bajar' not in cola and 'wrangler deploy' in cola and 'textos del mapa nuevos' in cola
total = cabeza + motor_ini + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡«»±—…']
assert not bad, set(bad)
open(R + 'aplicar-mapa-lote1a-panel.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total), len(filas))
