# Genera scripts/aplicar-foto-mas-tarde-app.ps1 (app, PROXIMA build): pantalla "Tu foto de perfil".
# Luciano (17/12/2026): agregar "Mas tarde" (se puede entrar sin foto) y el texto "La ve tu circulo en el mapa. Podes cambiarla cuando quieras." (en voseo).
# Sin foto la identidad guardada queda en null: FotoPerfil.tsx ya lo maneja (muestra el circulo vacio y ofrece sacarla) y el arranque solo se repite si se vuelve a vincular el telefono.
# Nombre y foto en una sola pantalla: queda para un paso aparte (el nombre que se pide hoy es el del TELEFONO, en "Preparar este telefono").
import re
R = '/home/user/Murray/scripts/'
base = open(R + 'aplicar-version-captura-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
SUF = '.bak-17dic2026-mastarde'
def psq(s):
    return "'" + s.replace("'", "''") + "'"
AR = 'src\\ArranqueIdentidad.tsx'

V1 = '  onTerminar: (identidad: IdentidadGuardada) => void;'
N1 = '  onTerminar: (identidad: IdentidadGuardada | null) => void;'
V2 = 'Es tu foto dentro de Ojo Guard: la ven las personas con las que compartes (tu círculo), en el mapa y en la lista. Puedes usar una de la galería o sacarte una ahora, y cambiarla después desde Perfil'
N2 = 'La ve tu círculo en el mapa. Podés cambiarla cuando quieras.'
V3 = '            {sinPermiso ? boton("Abrir ajustes del teléfono", () => void Linking.openSettings()) : null}'
N3 = V3 + '''
            <Pressable accessibilityRole="button" disabled={ocupado} onPress={() => onTerminar(null)} style={{ alignItems: "center", height: 44, justifyContent: "center", opacity: ocupado ? 0.45 : 1 }}>
              <Text style={{ color: paleta.textoMedio, fontSize: 15, fontWeight: "700" }}>Más tarde</Text>
            </Pressable>'''

filas = [
    (AR, 'onTerminar puede venir sin foto', V1, N1),
    (AR, 'texto nuevo de la foto', V2, N2),
    (AR, 'boton Mas tarde', V3, N3),
]
cambios = "$cambios = @(\n" + ',\n'.join("    @(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
cola = base[base.index('$descargas = @()'):].replace('.bak-version', SUF)
MENSAJE = 'LISTO: la app compila bien. Tu foto de perfil con "Más tarde" (sale en la PROXIMA build, Android e iPhone).'
cola = re.sub(r'Ok "LISTO: la app compila bien\. Sale en la PROXIMA build[^"]*"', lambda m: 'Ok "%s"' % MENSAJE.replace('"', '`"'), cola)
assert MENSAJE.replace('"', '`"') in cola
cabeza = '''# aplicar-foto-mas-tarde-app.ps1 - App (PROXIMA build, Android e iPhone): pantalla "Tu foto de perfil" con boton "Mas tarde" (se puede entrar sin foto) y el texto "La ve tu circulo en el mapa. Podes cambiarla cuando quieras."
# Cambia src\\ArranqueIdentidad.tsx (respaldo .bak-17dic2026-mastarde). Va en la carpeta de la APP.
'''
guardas = '''Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "src\\ArranqueIdentidad.tsx"))) { Mal "No encuentro src\\ArranqueIdentidad.tsx en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "src\\ArranqueIdentidad.tsx")).texto 'onTerminar(null)') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
'''
total = cabeza + base[i0:j0] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›•®']
assert not bad, set(bad)
open(R + 'aplicar-foto-mas-tarde-app.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total), len(filas))
