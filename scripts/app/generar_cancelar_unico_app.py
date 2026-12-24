# Genera scripts/aplicar-cancelar-unico-app.ps1 (app, PROXIMA build, Android e iPhone).
# Luciano (24/12/2026): segundo cambio de la tarjeta de salud, UN solo "Cancelar" al editar.
# Antes: "Cancelar" arriba (encabezado, siempre visible) y otra vez abajo, junto a "Guardar".
# Ahora: queda el de arriba; abajo solo "Guardar". El de arriba pasa a deshabilitarse mientras se guarda (el de abajo ya lo hacia con "ocupado"):
# asi no se puede cancelar a mitad de un guardado y borrar fotos de la credencial que ese guardado esta por conservar.
# Toca SOLO src\TarjetaSaludPantalla.tsx en dos puntos (el boton de abajo y el boton del encabezado). Independiente del cambio de la sangre (no comparten lineas).
# Cada ancla tiene que aparecer EXACTAMENTE una vez (el instalador lo comprueba antes de tocar nada). El MENSAJE final NO lleva comillas dobles adentro.
import sys, subprocess
sys.path.insert(0, '/home/user/Murray/scripts/app')
import generar_textos_src_app as g

R = g.R
TSP = 'src\\TarjetaSaludPantalla.tsx'

ABAJO_A = '''          {boton(ocupado ? "Guardando…" : "Guardar", () => void guardar(), { principal: true, deshabilitado: ocupado })}
          {boton("Cancelar", () => void cancelarEdicion(), { deshabilitado: ocupado })}
        </View>
'''
ABAJO_B = '''          {boton(ocupado ? "Guardando…" : "Guardar", () => void guardar(), { principal: true, deshabilitado: ocupado })}
        </View>
'''
ARRIBA_A = '''<Pressable accessibilityLabel={modo === "editar" ? "Cancelar la edición" : "Cerrar"} accessibilityRole="button" onPress='''
ARRIBA_B = '''<Pressable accessibilityLabel={modo === "editar" ? "Cancelar la edición" : "Cerrar"} accessibilityRole="button" disabled={ocupado && modo === "editar"} onPress='''
FILAS = [
    (TSP, 'cancelar: queda un solo boton (se quita el de abajo, junto a Guardar)', ABAJO_A, ABAJO_B),
    (TSP, 'cancelar: el de arriba no se puede tocar mientras se guarda', ARRIBA_A, ARRIBA_B),
]

if __name__ == '__main__':
    g.generar('aplicar-cancelar-unico-app.ps1', FILAS, '.bak-24dic2026-cancelar', TSP, 'disabled={ocupado && modo === "editar"}',
              'LISTO: la app compila bien. Al editar la tarjeta de salud queda un solo Cancelar (el de arriba), que no se puede tocar mientras se guarda. Sale en la PROXIMA build, Android e iPhone.',
              'tarjeta de salud, segundo cambio: un solo Cancelar al editar (el de arriba), deshabilitado mientras se guarda.')
    # prueba: anclajes sobre el archivo REAL de la fase 1 (commit e588644) y tambien sobre el resultado del cambio de la sangre
    previo = subprocess.run(['git', '-C', R, 'show', 'e588644:scripts/app/src/TarjetaSaludPantalla.tsx'], capture_output=True, text=True, check=True).stdout.replace('\r\n', '\n')
    sangre = open('/tmp/claude-0/s/092372379761/scratchpad/sangre-nuevo.tsx', encoding='utf-8').read()
    for nombre, base in (('fase 1', previo), ('fase 1 + sangre', sangre)):
        for a, n, v, nv in FILAS:
            assert base.count(v) == 1, (nombre, n, base.count(v))
            assert base.count(nv) == 0, (nombre, n)
        out = base
        for a, n, v, nv in FILAS:
            out = out.replace(v, nv)
        assert out.count('disabled={ocupado && modo === "editar"}') == 1
        assert out.count('"Cancelar"') == base.count('"Cancelar"') - 1 + 0, (nombre, out.count('"Cancelar"'), base.count('"Cancelar"'))
        open('/tmp/claude-0/s/092372379761/scratchpad/cancelar-nuevo-%s.tsx' % ('solo' if nombre == 'fase 1' else 'sobre-sangre'), 'w', encoding='utf-8', newline='').write(out)
    print('anclajes ok en las dos bases')
