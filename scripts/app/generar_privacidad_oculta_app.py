# Genera scripts/aplicar-privacidad-oculta-app.ps1 (app, PROXIMA build): la pantalla de cuadraditos de Ajustes ya no muestra "Guardar cambios" ni "Volver sin guardar" (ahi no hay nada para guardar).
# Un solo cambio de texto en App.tsx. Los grupos (Claves, Preferencias, etc.) siguen con sus botones de guardar.
import re
R = '/home/user/Murray/scripts/'
base = open(R + 'aplicar-version-captura-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
def psq(s):
    return "'" + s.replace("'", "''") + "'"
V = '''          <Text style={styles.privacy}>
            La cámara y la ubicación requieren autorización del administrador.
            iPhone y Android muestran sus indicadores de privacidad cuando se
            usan.
          </Text>'''
N = '''          {["configuracion", "perfil"].includes(grupoActual ?? "") ? null : (
            <Text style={styles.privacy}>
              La cámara y la ubicación requieren autorización del administrador.
              iPhone y Android muestran sus indicadores de privacidad cuando se
              usan.
            </Text>
          )}'''
filas = [('App.tsx', 'ajustes y perfil: se oculta el texto de privacidad de abajo (queda en los demas grupos)', V, N)]
# Con UNA sola fila, PowerShell aplana @(@(...)) y $c[0] pasa a ser la primera letra: hay que anteponer una coma (,@(...)).
cambios = "$cambios = @(\n" + ',\n'.join(("    ," if len(filas) == 1 else "    ") + "@(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
cola = base[base.index('$descargas = @()'):].replace('.bak-version', '.bak-02dic2026-priv')
MENSAJE = 'LISTO: la app compila bien. Ajustes y Perfil ya no muestran el texto de privacidad de abajo (sale en la PROXIMA build, Android e iPhone).'
cola = re.sub(r'Ok "LISTO: la app compila bien\. Sale en la PROXIMA build[^"]*"', 'Ok "%s"' % MENSAJE, cola)
assert MENSAJE in cola
cabeza = '''# aplicar-privacidad-oculta-app.ps1 - App (PROXIMA build, Android e iPhone). Luciano (02/12/2026): ocultar en Ajustes y Perfil el texto largo "La camara y la ubicacion requieren autorizacion del administrador. iPhone y Android muestran sus indicadores de privacidad..." (ensucia la pantalla).
# Un solo cambio en App.tsx (respaldo .bak-02dic2026-priv): ese texto deja de verse en Ajustes y en Perfil; sigue en los demas grupos. Va en la carpeta de la APP (la que tiene app.json). Si la revision de tipos falla, deja todo como estaba.
'''
guardas = '''Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "App.tsx"))) { Mal "No encuentro App.tsx en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "App.tsx")).texto '["configuracion", "perfil"].includes(grupoActual ?? "") ? null') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
'''
total = cabeza + base[i0:j0] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›']
assert not bad, set(bad)
open(R + 'aplicar-privacidad-oculta-app.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total))
