# Genera scripts/aplicar-privacidad-oculta2-app.ps1 (app, PROXIMA build): la pantalla de cuadraditos de Ajustes ya no muestra "Guardar cambios" ni "Volver sin guardar" (ahi no hay nada para guardar).
# Un solo cambio de texto en App.tsx. Los grupos (Claves, Preferencias, etc.) siguen con sus botones de guardar.
import re
R = '/home/user/Murray/scripts/'
base = open(R + 'aplicar-version-captura-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
def psq(s):
    return "'" + s.replace("'", "''") + "'"
V1 = '{["configuracion", "perfil"].includes(grupoActual ?? "") ? null : ('
N1 = '{["configuracion", "perfil", "fotos"].includes(grupoActual ?? "") ? null : ('
V2 = '''          {!firstRun ? (
            <Text style={styles.privacy}>
              Esta pantalla solo se abre con tu clave de administrador, que nunca saca fotos ni registra evidencia.
            </Text>
          ) : null}'''
N2 = '''          {!firstRun && !["configuracion", "perfil", "fotos"].includes(grupoActual ?? "") ? (
            <Text style={styles.privacy}>
              Esta pantalla solo se abre con tu clave de administrador, que nunca saca fotos ni registra evidencia.
            </Text>
          ) : null}'''
filas = [
    ('App.tsx', 'evidencias: tambien se oculta el texto de privacidad de la camara y la ubicacion', V1, N1),
    ('App.tsx', 'ajustes, perfil y evidencias: se oculta "Esta pantalla solo se abre con tu clave de administrador..."', V2, N2),
]
# Con UNA sola fila, PowerShell aplana @(@(...)) y $c[0] pasa a ser la primera letra: hay que anteponer una coma (,@(...)).
cambios = "$cambios = @(\n" + ',\n'.join(("    ," if len(filas) == 1 else "    ") + "@(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
cola = base[base.index('$descargas = @()'):].replace('.bak-version', '.bak-03dic2026-priv2')
MENSAJE = 'LISTO: la app compila bien. Ajustes, Perfil y Evidencias ya no muestran los textos de privacidad de abajo (sale en la PROXIMA build, Android e iPhone).'
cola = re.sub(r'Ok "LISTO: la app compila bien\. Sale en la PROXIMA build[^"]*"', 'Ok "%s"' % MENSAJE, cola)
assert MENSAJE in cola
cabeza = '''# aplicar-privacidad-oculta2-app.ps1 - App (PROXIMA build, Android e iPhone). Luciano (03/12/2026): ocultar tambien los textos largos de privacidad de abajo en Ajustes y en Evidencias ("La camara y la ubicacion requieren..." y "Esta pantalla solo se abre con tu clave de administrador...").
# Dos cambios de condicion en App.tsx (respaldo .bak-03dic2026-priv2): el primer texto tambien se oculta en Evidencias y el segundo se oculta en Ajustes, Perfil y Evidencias. Requiere aplicar-privacidad-oculta-app.ps1. Va en la carpeta de la APP (la que tiene app.json). Si la revision de tipos falla, deja todo como estaba.
'''
guardas = '''Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "App.tsx"))) { Mal "No encuentro App.tsx en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "App.tsx")).texto '"perfil", "fotos"].includes(grupoActual ?? "") ? null') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
'''
total = cabeza + base[i0:j0] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›']
assert not bad, set(bad)
open(R + 'aplicar-privacidad-oculta2-app.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total))
