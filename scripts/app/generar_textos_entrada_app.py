# Genera scripts/aplicar-textos-entrada-app.ps1 (app, PROXIMA build): voseo y nombre claro en las pantallas de entrada, codigo, errores comunes y actualizacion (tanda 1 de la revision de textos del 21/12/2026).
# Pedido de Luciano (19-21/12/2026): "hay varias paginas que estan mal, algunos faltan acentos"; se acordo empezar por entrada, codigo, errores comunes y actualizacion. Solo cambian textos (tuteo -> voseo; "Ojo Guard MS" -> "el panel"; "Ingresa el codigo" del teclado -> "Ingresa tu clave"). Toca App.tsx (respaldo .bak-21dic2026-textosentrada).
import re
R = '/home/user/Murray/scripts/'
base = open(R + 'aplicar-version-captura-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
SUF = '.bak-21dic2026-textosentrada'
def psq(s):
    return "'" + s.replace("'", "''") + "'"
AP = 'App.tsx'

PARES = [
    ('vinculacion: falta autorizar desde el panel',
     'Falta autorizarlo desde Ojo Guard MS: entra al panel, autoriza este equipo y después vuelve a vincularlo.',
     'Falta autorizarlo desde el panel de Ojo Guard: entrá, autorizá este equipo y después volvé a vincularlo.'),
    ('codigo incorrecto: Pedi uno nuevo',
     'El código no es correcto o ya venció. Pide uno nuevo.',
     'El código no es correcto o ya venció. Pedí uno nuevo.'),
    ('vinculacion sin respuesta: Revisa la conexion',
     'no hubo una respuesta válida del servidor. Revisa la conexión y vuelve a intentar.',
     'no hubo una respuesta válida del servidor. Revisá la conexión y volvé a intentar.'),
    ('ayuda del acceso: Elegi Empresa o Prueba',
     'Elige Empresa o Prueba, ingresa tu correo y usa el código de seis números recibido. El código vence a los 15 minutos.',
     'Elegí Empresa o Prueba, ingresá tu correo y usá el código de seis números que recibiste. El código vence a los 15 minutos.'),
    ('pendientes sin enviar: Revisa internet',
     '. Revisa internet y vuelve a intentar.`,',
     '. Revisá internet y volvé a intentar.`,'),
    ('pediste un codigo hace poco',
     'ese sigue siendo válido: busca el correo que ya te llegó. Si no aparece, espera unos segundos y vuelve a pedirlo.',
     'ese sigue siendo válido: buscá el correo que ya te llegó. Si no aparece, esperá unos segundos y volvé a pedirlo.'),
    ('codigo pedido: sin Ojo Guard MS',
     'Le pedimos el código a Ojo Guard MS. Si el correo está registrado, va a llegar en unos instantes — revisa también la carpeta de correo no deseado.',
     'Ya pedimos el código. Si el correo está registrado, va a llegar en unos instantes — revisá también la carpeta de correo no deseado.'),
    ('no pudimos pedir el codigo: Revisa la conexion',
     '        } Revisa la conexión y vuelve a intentar.`,',
     '        } Revisá la conexión y volvé a intentar.`,'),
    ('codigo vencido: Pedi uno nuevo',
     'El código venció. Pide uno nuevo para continuar.',
     'El código venció. Pedí uno nuevo para continuar.'),
    ('acceso seguro: Verifica la conexion',
     'Todavía no pudimos iniciar el acceso seguro. Verifica la conexión y vuelve a intentar.',
     'Todavía no pudimos iniciar el acceso seguro. Verificá la conexión y volvé a intentar.'),
    ('no pudimos abrir el panel (titulo)',
     '"No pudimos abrir Ojo Guard MS",',
     '"No pudimos abrir el panel",'),
    ('no pudimos abrir el panel (mensaje)',
     '"Verifica la conexión a internet y vuelve a intentar.",',
     '"Verificá la conexión a internet y volvé a intentar.",'),
    ('teclado: Ingresa tu clave',
     '<Text style={styles.pinTitle}>Ingresa el código</Text>',
     '<Text style={styles.pinTitle}>Ingresá tu clave</Text>'),
    ('galeria sin permiso: Revisa el permiso',
     '"Revisa el permiso de fotos o abre la configuración de Android.",',
     '"Revisá el permiso de fotos o abrí la configuración de Android.",'),
    ('actualizacion: Ya tenes la ultima version',
     'Ya tienes la última versión (',
     'Ya tenés la última versión ('),
    ('actualizacion sin conexion: Revisa la conexion',
     'No pude consultar la última versión. Revisa la conexión e intenta de nuevo.',
     'No pude consultar la última versión. Revisá la conexión e intentá de nuevo.'),
]
filas = [(AP, t, v, n) for (t, v, n) in PARES]
cambios = "$cambios = @(\n" + ',\n'.join("    " + ("," if len(filas) == 1 else "") + "@(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
cola = base[base.index('$descargas = @()'):].replace('.bak-version', SUF)
MENSAJE = 'LISTO: la app compila bien. Entrada, codigo, errores comunes y actualizacion ahora hablan de vos y sin "Ojo Guard MS" (sale en la PROXIMA build, Android e iPhone).'
cola = re.sub(r'Ok "LISTO: la app compila bien\. Sale en la PROXIMA build[^"]*"', lambda m: 'Ok "%s"' % MENSAJE, cola)
assert MENSAJE in cola
cabeza = '''# aplicar-textos-entrada-app.ps1 - App (PROXIMA build, Android e iPhone): tanda 1 de la revision de textos: entrada, codigo, errores comunes y actualizacion en voseo ("Pedi uno nuevo", "Revisa la conexion y volve a intentar"), sin "Ojo Guard MS" a la vista y el teclado dice "Ingresa tu clave".
# Cambia App.tsx (respaldo .bak-21dic2026-textosentrada). Va en la carpeta de la APP.
'''
guardas = '''Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "App.tsx"))) { Mal "No encuentro App.tsx en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "App.tsx")).texto 'Ya tenés la última versión') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
'''
total = cabeza + base[i0:j0] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›•®']
assert not bad, set(bad)
open(R + 'aplicar-textos-entrada-app.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total), len(filas))
