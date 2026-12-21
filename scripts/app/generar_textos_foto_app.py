# Genera scripts/aplicar-textos-foto-app.ps1 (app, PROXIMA build): voseo y sin "Ojo Guard MS" a la vista en la busqueda por foto, Bluetooth y accesorios, medicamentos y otros avisos sueltos (tanda 3 de la revision de textos del 21/12/2026).
# Pedido de Luciano (19-21/12/2026): "hay varias paginas que estan mal, algunos faltan acentos". Tandas 1 (entrada, codigo, errores comunes, actualizacion) y 2 (permisos, guia de Android, iPhone, ayuda) ya aplicadas; esta es la 3.
# Solo cambian textos (tuteo -> voseo; "Ojo Guard MS" -> "el panel de Ojo Guard"). Toca App.tsx (respaldo .bak-21dic2026-textosfoto).
# Leccion de la tanda 1: el MENSAJE final NO lleva comillas dobles adentro (PowerShell lo cortaba).
import re
R = '/home/user/Murray/scripts/'
base = open(R + 'aplicar-version-captura-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
SUF = '.bak-21dic2026-textosfoto'
def psq(s):
    return "'" + s.replace("'", "''") + "'"
AP = 'App.tsx'

PARES = [
    # --- Medicamentos
    ('medicamentos: Abri / entra / busca / toca',
     '"Abre Ojo Guard, entra a Familia y amigos, busca Medicamentos y toca «Lo tomé»."',
     '"Abrí Ojo Guard, entrá a Familia y amigos, buscá Medicamentos y tocá «Lo tomé»."'),
    # --- Aviso de Modo perdido desactivado y acceso seguro
    ('modo perdido desactivado: sin Ojo Guard MS',
     '"Se desactivó Modo perdido de forma remota desde Ojo Guard MS."',
     '"Se desactivó Modo perdido de forma remota desde el panel de Ojo Guard."'),
    ('acceso seguro: Primero vincula',
     '"Primero vincula el teléfono",',
     '"Primero vinculá el teléfono",'),
    # --- Detección de intentos de desbloqueo (opcional)
    ('deteccion de intentos: activa las que quieras',
     'activa las que quieras, ninguna reemplaza a "Solicitar',
     'activá las que quieras, ninguna reemplaza a "Solicitar'),
    # --- Busqueda por foto
    ('foto: Toca cualquiera de las dos',
     'Toca cualquiera de las dos para verla en grande.',
     'Tocá cualquiera de las dos para verla en grande.'),
    ('foto sin creditos: Compra mas paquetes',
     '"No te quedan búsquedas disponibles. Compra más paquetes desde el panel de Ojo Guard MS."',
     '"No te quedan búsquedas disponibles. Comprá más paquetes desde el panel de Ojo Guard."'),
    ('foto sin vincular: sin Ojo Guard MS',
     '"Esta función necesita que el teléfono esté vinculado a Ojo Guard MS."',
     '"Esta función necesita que el teléfono esté vinculado al panel de Ojo Guard."'),
    ('foto error: Proba de nuevo',
     '"No se pudo completar la búsqueda. Prueba de nuevo más tarde."',
     '"No se pudo completar la búsqueda. Probá de nuevo más tarde."'),
    ('devolucion tope: escribinos',
     '— escríbenos si esta te tiene que servir igual."',
     '— escribinos si esta te tiene que servir igual."'),
    ('devolucion error: Revisa la conexion / escribinos',
     '"La foto quedó descartada igual. Revisa la conexión y, si el problema sigue, escríbenos y te devolvemos la búsqueda a mano."',
     '"La foto quedó descartada igual. Revisá la conexión y, si el problema sigue, escribinos y te devolvemos la búsqueda a mano."'),
    ('foto en el mapa: sin Ojo Guard MS',
     'Cada búsqueda descuenta un crédito comprado desde el panel de Ojo Guard MS.',
     'Cada búsqueda descuenta un crédito comprado desde el panel de Ojo Guard.'),
    # --- Bluetooth y accesorios
    ('bluetooth: Elegi tu accesorio',
     '"Elige tu accesorio. La distancia indicada es aproximada."',
     '"Elegí tu accesorio. La distancia indicada es aproximada."'),
    ('bluetooth: Pone el accesorio / intenta',
     '"No se detectaron accesorios. Pon el accesorio en modo vinculación e intenta otra vez."',
     '"No se detectaron accesorios. Poné el accesorio en modo vinculación e intentá otra vez."'),
    ('bluetooth: autoriza',
     '"Para buscar accesorios, autoriza Bluetooth y Dispositivos cercanos."',
     '"Para buscar accesorios, autorizá Bluetooth y Dispositivos cercanos."'),
    ('bluetooth: Verifica / intenta',
     '"No se pudo iniciar Bluetooth. Verifica que esté encendido e intenta nuevamente."',
     '"No se pudo iniciar Bluetooth. Verificá que esté encendido e intentá nuevamente."'),
    ('accesorio: Confirma / eres / tienes',
     '"Confirma primero que eres dueño o tienes autorización para agregarlo."',
     '"Confirmá primero que sos dueño o tenés autorización para agregarlo."'),
    ('accesorio sin salida de audio: Elegilo',
     'Elígelo en Bluetooth antes de probar.',
     'Elegilo en Bluetooth antes de probar.'),
    ('elemento: Ingresa un nombre',
     '"Ingresa un nombre para incorporarlo."',
     '"Ingresá un nombre para incorporarlo."'),
    ('elemento: Elegi el tipo',
     '"Elige el tipo de elemento."',
     '"Elegí el tipo de elemento."'),
    ('elemento: Intenta nuevamente',
     '"No se pudo incorporar. Intenta nuevamente."',
     '"No se pudo incorporar. Intentá nuevamente."'),
]
filas = [(AP, t, v, n) for (t, v, n) in PARES]
cambios = "$cambios = @(\n" + ',\n'.join("    " + ("," if len(filas) == 1 else "") + "@(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
cola = base[base.index('$descargas = @()'):].replace('.bak-version', SUF)
MENSAJE = 'LISTO: la app compila bien. Busqueda por foto, Bluetooth, medicamentos y avisos sueltos ahora hablan de vos y sin Ojo Guard MS a la vista (sale en la PROXIMA build, Android e iPhone).'
assert '"' not in MENSAJE
cola = re.sub(r'Ok "LISTO: la app compila bien\. Sale en la PROXIMA build[^"]*"', lambda m: 'Ok "%s"' % MENSAJE, cola)
assert MENSAJE in cola
cabeza = '''# aplicar-textos-foto-app.ps1 - App (PROXIMA build, Android e iPhone): tanda 3 de la revision de textos: busqueda por foto, Bluetooth y accesorios, medicamentos y avisos sueltos en voseo ("Elegi", "Intenta" -> "Elegí", "Intentá"), sin "Ojo Guard MS" a la vista.
# Cambia App.tsx (respaldo .bak-21dic2026-textosfoto). Va en la carpeta de la APP. Hay que haber aplicado antes la tanda 2.
'''
guardas = '''Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "App.tsx"))) { Mal "No encuentro App.tsx en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "App.tsx")).texto 'Elegí tu accesorio') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
if ((Contar (Leer (Join-Path $raiz "App.tsx")).texto 'Guía: evitá que Android bloquee Ojo Guard') -ne 1) { Mal "Falta aplicar antes la tanda 2 de textos (permisos). No toco nada."; return }
'''
total = cabeza + base[i0:j0] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›•®→']
assert not bad, set(bad)
open(R + 'aplicar-textos-foto-app.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total), len(filas))
