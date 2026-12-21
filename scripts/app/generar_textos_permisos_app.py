# Genera scripts/aplicar-textos-permisos-app.ps1 (app, PROXIMA build): voseo, acentos y "Ajustes" sin confusion en los permisos, la guia de Android, el iPhone y la ayuda (tanda 2 de la revision de textos del 21/12/2026).
# Pedido de Luciano (19-21/12/2026): "hay varias paginas que estan mal, algunos faltan acentos". Tanda 1 (entrada, codigo, errores comunes, actualizacion) ya aplicada; esta es la 2 (permisos y la pestana Ajustes de la app).
# Solo cambian textos (tuteo -> voseo, acentos que faltaban, "Ajustes" -> "Ajustes de Android/iPhone" donde se confundia). Toca App.tsx (respaldo .bak-21dic2026-textospermisos).
# Leccion de la tanda 1: el MENSAJE final NO lleva comillas dobles adentro (PowerShell lo cortaba).
import re
R = '/home/user/Murray/scripts/'
base = open(R + 'aplicar-version-captura-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
SUF = '.bak-21dic2026-textospermisos'
def psq(s):
    return "'" + s.replace("'", "''") + "'"
AP = 'App.tsx'

PARES = [
    # --- Ayuda (pantalla de ayuda y soporte)
    ('ayuda: Revisa permisos',
     '"Revisa permisos de cámara, ubicación, micrófono y notificaciones.',
     '"Revisá permisos de cámara, ubicación, micrófono y notificaciones.'),
    ('ayuda iPhone: deja activada / tocalo / abri',
     'y deja activada la Actualización en segundo plano (Ajustes del iPhone, General). Cuando llegue un aviso, tócalo o abre la app y se hace lo pedido.',
     'y dejá activada la Actualización en segundo plano (Ajustes del iPhone, General). Cuando llegue un aviso, tocalo o abrí la app y se hace lo pedido.'),
    ('ayuda: Necesitas soporte',
     '¿Necesitas soporte humano?',
     '¿Necesitás soporte humano?'),
    ('ayuda: Cambia el fondo',
     'Cambia el fondo de la app. La pantalla de bloqueo sigue siendo oscura.',
     'Cambiá el fondo de la app. La pantalla de bloqueo sigue siendo oscura.'),
    # --- Pedido de ubicacion al activar
    ('ubicacion no permitida: Permiti / desactiva',
     '"Permite la ubicación precisa o desactiva conscientemente Adjuntar ubicación.",',
     '"Permití la ubicación precisa o desactivá conscientemente Adjuntar ubicación.",'),
    # --- Modo perdido activo (aviso al entrar a Ajustes)
    ('modo perdido activo: titulo con acento',
     '"El Modo perdido esta activo",',
     '"El Modo perdido está activo",'),
    ('modo perdido activo: entras / telefono',
     '"Si entras a Ajustes, el telefono deja de estar protegido y se le avisa al panel.",',
     '"Si entrás a Ajustes, el teléfono deja de estar protegido y se le avisa al panel.",'),
    # --- Detecciones especiales de Android (botones de prueba)
    ('PIN fallido: Proba activarlo',
     '"Prueba activarlo a mano desde Ajustes del teléfono → Seguridad',
     '"Probá activarlo a mano desde Ajustes del teléfono → Seguridad'),
    ('pantalla repetida: Proba activarlo',
     '"Prueba activarlo a mano desde Ajustes del teléfono → Aplicaciones',
     '"Probá activarlo a mano desde Ajustes del teléfono → Aplicaciones'),
    ('lectura de pantalla: tenes que activar',
     'Primero tienes que activar "Uso de datos" con el botón de arriba.',
     'Primero tenés que activar "Uso de datos" con el botón de arriba.'),
    ('lectura de pantalla: acabas de prender',
     'Si acabas de prender y apagar la pantalla varias veces',
     'Si acabás de prender y apagar la pantalla varias veces'),
    # --- Guia de Android: titulo y los cinco permisos
    ('guia Android: titulo evita',
     'title="Guía: evita que Android bloquee Ojo Guard"',
     'title="Guía: evitá que Android bloquee Ojo Guard"'),
    ('guia 1: sin leer el estado (acentos, voseo, Ajustes de Android)',
     '"No se pudo leer el estado en este telefono. Revisalo a mano: Ajustes, la lupa, escribi \\"pantalla completa\\", y activa Ojo Guard."',
     '"No se pudo leer el estado en este teléfono. Revisalo a mano: Ajustes de Android, la lupa, escribí \\"pantalla completa\\" y activá Ojo Guard."'),
    ('guia 1: permiso activo (telefono)',
     'encima del telefono bloqueado. Es el permiso que sostiene todo el Modo perdido.',
     'encima del teléfono bloqueado. Es el permiso que sostiene todo el Modo perdido.'),
    ('guia 1: permiso apagado (notificacion comun)',
     'sale como notificacion comun y hay que abrir Ojo Guard a mano para verla.',
     'sale como notificación común y hay que abrir Ojo Guard a mano para verla.'),
    ('guia 2: Toca el boton / anda a',
     'Toca el botón, ve a "Permisos de la app" → "Configuración',
     'Tocá el botón, andá a "Permisos de la app" → "Configuración'),
    ('guia 2: desactiva el interruptor',
     'de apps sin usar" y desactiva el interruptor que restringe',
     'de apps sin usar" y desactivá el interruptor que restringe'),
    ('guia 5: Ajustes contesta',
     'Este teléfono no permite este permiso: Ajustes contesta \\"Función no disponible\\"',
     'Este teléfono no permite este permiso: Android contesta \\"Función no disponible\\"'),
    ('guia 5: Si al tocar el boton Ajustes dice',
     'Si al tocar el botón Ajustes dice \\"Función no disponible\\"',
     'Si al tocar el botón Android dice \\"Función no disponible\\"'),
    # --- Detección de pantalla repetida: como probarla
    ('pantalla repetida: bloquea / prende / apaga',
     'Para probarla sin esperar: bloquea el teléfono, prende y apaga',
     'Para probarla sin esperar: bloqueá el teléfono, prendé y apagá'),
    ('pantalla repetida: vuelve aqui y toca',
     'la pantalla 3 veces sin desbloquear, vuelve aquí y toca el botón',
     'la pantalla 3 veces sin desbloquear, volvé acá y tocá el botón'),
    # --- Modo personalizado de Android
    ('modo personalizado: Ajustes de Android / crea',
     'Cómo armarlo: Ajustes → Modos → crea uno nuevo → en',
     'Cómo armarlo: Ajustes de Android → Modos → creá uno nuevo → en'),
    ('modo personalizado: deja pasar',
     '"Personas" y "Apps" deja pasar solo las notificaciones de',
     '"Personas" y "Apps" dejá pasar solo las notificaciones de'),
    ('modo personalizado: silencia / Activalo',
     'Ojo Guard y silencia el resto. Actívalo cuando quieras que',
     'Ojo Guard y silenciá el resto. Activalo cuando quieras que'),
    # --- Apariencia y preferencias
    ('apariencia: Elegi una imagen',
     'Elige una imagen de la galería. Ojo Guard guarda una copia privada dentro de la app.',
     'Elegí una imagen de la galería. Ojo Guard guarda una copia privada dentro de la app.'),
    ('preferencias: Usa negro puro',
     'Usa negro puro para gastar menos batería en pantallas OLED.',
     'Usá negro puro para gastar menos batería en pantallas OLED.'),
    ('autonomia: que tu confirmes',
     'Android exige que tú confirmes el ahorro de batería.',
     'Android exige que vos confirmes el ahorro de batería.'),
    # --- iPhone: proteccion contra robo
    ('iPhone robo: titulo Protege',
     'title={"Protege tu iPhone contra robo"}',
     'title={"Protegé tu iPhone contra robo"}'),
    ('iPhone robo 1: Ajustes del iPhone / activala',
     '1. Ajustes \\u203a Face ID y c\\u00f3digo \\u203a Protecci\\u00f3n de dispositivo robado: actívala.',
     '1. Ajustes del iPhone \\u203a Face ID y c\\u00f3digo \\u203a Protecci\\u00f3n de dispositivo robado: activala.'),
    ('iPhone robo 2: apaga Centro de control',
     'iPhone bloqueado: apaga Centro de control.',
     'iPhone bloqueado: apagá Centro de control.'),
    # --- Ultimo paso de la activacion: que el texto no pida tocar un boton que no esta
    ('ultimo paso: texto segun lo que falte',
     '            Para que Ojo Guard funcione, el teléfono tiene que dejarle usar estas cosas. Tocá «Permitir lo que falta» y contestá que sí a cada aviso.',
     '            {permisosTodoOk\n              ? "Ya está todo permitido. Tocá «Entrar a Ojo Guard»."\n              : "Para que Ojo Guard funcione, el teléfono tiene que dejarle usar estas cosas. Tocá «Permitir lo que falta» y contestá que sí a cada aviso."}'),
]
filas = [(AP, t, v, n) for (t, v, n) in PARES]
cambios = "$cambios = @(\n" + ',\n'.join("    " + ("," if len(filas) == 1 else "") + "@(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
cola = base[base.index('$descargas = @()'):].replace('.bak-version', SUF)
MENSAJE = 'LISTO: la app compila bien. Permisos, guia de Android, iPhone y ayuda ahora hablan de vos y con sus acentos (sale en la PROXIMA build, Android e iPhone).'
assert '"' not in MENSAJE
cola = re.sub(r'Ok "LISTO: la app compila bien\. Sale en la PROXIMA build[^"]*"', lambda m: 'Ok "%s"' % MENSAJE, cola)
assert MENSAJE in cola
cabeza = '''# aplicar-textos-permisos-app.ps1 - App (PROXIMA build, Android e iPhone): tanda 2 de la revision de textos: permisos, guia de Android, iPhone y ayuda en voseo y con los acentos que faltaban (por ejemplo "Revisa" -> "Revisá" y "telefono" -> "teléfono"); donde decia solo "Ajustes" ahora dice cual.
# Cambia App.tsx (respaldo .bak-21dic2026-textospermisos). Va en la carpeta de la APP. Hay que haber aplicado antes la tanda 1.
'''
guardas = '''Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "App.tsx"))) { Mal "No encuentro App.tsx en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "App.tsx")).texto 'Guía: evitá que Android bloquee Ojo Guard') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
if ((Contar (Leer (Join-Path $raiz "App.tsx")).texto 'Ya tenés la última versión') -ne 1) { Mal "Falta aplicar antes la tanda 1 de textos (entrada y codigo). No toco nada."; return }
'''
total = cabeza + base[i0:j0] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›•®→']
assert not bad, set(bad)
open(R + 'aplicar-textos-permisos-app.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total), len(filas))
