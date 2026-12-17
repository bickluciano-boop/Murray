# Genera scripts/aplicar-preparar-ajustes-app.ps1 (app, PROXIMA build): "Preparar este telefono" muestra solo nombre/correo del telefono y el boton "Activar Ojo Guard".
# Luciano (17/12/2026), de su lista: todo lo de ajustes (estado del dispositivo, apariencia, claves, evidencia, cercania, preferencias, envios pendientes, MS) va a la pestana Ajustes con sus valores por defecto;
# "Borrar mi cuenta" y la foto solo en Perfil; "Protege tu iPhone" se ofrecera despues de activar (paso aparte). Los ajustes siguen en Ajustes: no se borra nada.
# Truco: la primera vez el contexto de grupo va en null (solo se ven secciones SIN grupo) y "Datos del telefono" se marca sin grupo; los bloques sueltos llevan !firstRun.
import re
R = '/home/user/Murray/scripts/'
S = '/tmp/claude-0/s/092372379761/scratchpad/'
base = open(R + 'aplicar-version-captura-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
SUF = '.bak-17dic2026-preparar2'
def psq(s):
    return "'" + s.replace("'", "''") + "'"
AP = 'App.tsx'

def par(v, n): return (v, n)
PARES = [
    ('el contexto de ajustes va vacio la primera vez (solo se ve Datos del telefono)',
     '<GrupoActual.Provider value={grupoActual}>', '<GrupoActual.Provider value={firstRun ? null : grupoActual}>'),
    ('Datos del telefono se ve la primera vez',
     '<CollapsibleSection grupo="permisos" title="Datos del teléfono" defaultOpen={firstRun || grupoActual === "permisos"}>',
     '<CollapsibleSection grupo={firstRun ? undefined : "permisos"} title="Datos del teléfono" defaultOpen={firstRun || grupoActual === "permisos"}>'),
    ('sin foto de perfil en la primera vez', '{enGrupo(grupoActual, "perfil") ? <FotoPerfil', '{!firstRun && enGrupo(grupoActual, "perfil") ? <FotoPerfil'),
    ('sin Borrar mi cuenta en la primera vez', '{enGrupo(grupoActual, "perfil") ? <BorrarCuenta', '{!firstRun && enGrupo(grupoActual, "perfil") ? <BorrarCuenta'),
    ('sin Estado del dispositivo en la primera vez', '{enGrupo(grupoActual, "perfil") ? (', '{!firstRun && enGrupo(grupoActual, "perfil") ? ('),
    ('sin accesorios en la primera vez', '{enGrupo(grupoActual, "perdido") ? (', '{!firstRun && enGrupo(grupoActual, "perdido") ? ('),
    ('sin lista de fotos en la primera vez', '{enGrupo(grupoActual, "fotos") ? (', '{!firstRun && enGrupo(grupoActual, "fotos") ? ('),
]
filas = [(AP, t, v, n) for (t, v, n) in PARES]
cambios = "$cambios = @(\n" + ',\n'.join("    @(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
cola = base[base.index('$descargas = @()'):].replace('.bak-version', SUF)
MENSAJE = 'LISTO: la app compila bien. Preparar este telefono muestra solo nombre, correo y Activar Ojo Guard (sale en la PROXIMA build, Android e iPhone).'
cola = re.sub(r'Ok "LISTO: la app compila bien\. Sale en la PROXIMA build[^"]*"', lambda m: 'Ok "%s"' % MENSAJE, cola)
assert MENSAJE in cola
cabeza = '''# aplicar-preparar-ajustes-app.ps1 - App (PROXIMA build, Android e iPhone): "Preparar este telefono" muestra solo el nombre y el correo del telefono y el boton "Activar Ojo Guard".
# El resto de los ajustes (apariencia, claves, evidencia, cercania, preferencias, envios pendientes, MS, foto y estado del dispositivo) sigue en la pestana Ajustes. Cambia App.tsx (respaldo .bak-17dic2026-preparar2). Va en la carpeta de la APP.
'''
guardas = '''Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "App.tsx"))) { Mal "No encuentro App.tsx en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "App.tsx")).texto 'value={firstRun ? null : grupoActual}') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
'''
total = cabeza + base[i0:j0] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›•®']
assert not bad, set(bad)
open(R + 'aplicar-preparar-ajustes-app.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total), len(filas))
