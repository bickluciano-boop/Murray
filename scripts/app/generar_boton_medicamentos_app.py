# Genera scripts/aplicar-boton-medicamentos-app.ps1 (app, PROXIMA build, Android e iPhone).
# Cambio 8 de la tarjeta de salud: en la seccion "Medicamentos" de la tarjeta aparece el boton "Cargar o cambiar mis medicamentos". Al tocarlo se cierra la
# tarjeta, se abre la pantalla Familia (de Ajustes) y la seccion Medicamentos queda desplegada: ahi estan los datos del medicamento (nombre, dosis, forma y
# color) y los horarios con el aviso. No cambia el servidor ni agrega pantallas nuevas: solo lleva a la que ya existe.
# Mecanismo: src\aperturasAjustes.ts (el registro que ya usa el buscador de Ajustes) gana "pedirSeccion" y "tomarSeccionPedida" (el pedido vale unos segundos y
# se toma una sola vez); GrillaAjustes cierra la tarjeta, espera a que termine de cerrarse (en iPhone abrir otra pantalla mientras una se cierra la ignora, igual
# que en el buscador) y llama a la misma funcion que usa el cuadradito Familia; FamilySection, al aparecer, toma el pedido y agrega la seccion "remedios".
# Requiere el cambio 6 (el import de ./Pastilla en src\FamiliaPantalla.tsx es el ancla). Toca 4 archivos y no baja nada.
# Las anclas de FamiliaPantalla.tsx y GrillaAjustes.tsx salen del codigo real que Luciano pego el 24/12/2026; las de la tarjeta, del archivo tal como lo deja
# el cambio 7. El MENSAJE final NO lleva comillas dobles adentro.
import sys
sys.path.insert(0, '/home/user/Murray/scripts/app')
import generar_textos_src_app as g

R = g.R
AP = 'src\\aperturasAjustes.ts'
GR = 'src\\GrillaAjustes.tsx'
FA = 'src\\FamiliaPantalla.tsx'
TSP = 'src\\TarjetaSaludPantalla.tsx'
ESC = '/tmp/claude-0/s/092372379761/scratchpad/'
BASES = {
    AP: ESC + 'real/aperturasAjustes.ts',
    GR: ESC + 'real/GrillaAjustes.tsx',
    FA: ESC + 'real/FamiliaPantalla-prueba.tsx',
    TSP: ESC + 'pastillas-t/lf/src/TarjetaSaludPantalla.tsx',
}
SALIDAS = {
    AP: ESC + 'real/aperturasAjustes-boton.ts',
    GR: ESC + 'real/GrillaAjustes-boton.tsx',
    FA: ESC + 'real/FamiliaPantalla-boton.tsx',
    TSP: ESC + 'real/TarjetaSaludPantalla-boton.tsx',
}

# ---- aperturasAjustes.ts: el pedido de abrir una seccion de la proxima pantalla ----
A1_A = 'const registro = new Map<string, () => void>();\n'
A1_B = (A1_A +
        '\n'
        '// Pedido para la PROXIMA pantalla: una tarjeta que lleva a otra pantalla (por ejemplo "Cargar o cambiar mis medicamentos", en la tarjeta de salud) deja\n'
        '// anotada la seccion que debe abrirse; la pantalla de destino la toma UNA sola vez cuando aparece (`tomarSeccionPedida`). El pedido vale 6 segundos:\n'
        '// si la pantalla no aparece, no queda nada colgado para abrirse mas tarde por error.\n'
        'let seccionPedida: { id: string; hasta: number } | null = null;\n'
        '\n'
        'export function pedirSeccion(id: string): void {\n'
        '  seccionPedida = { id, hasta: Date.now() + 6000 };\n'
        '}\n'
        '\n'
        'export function tomarSeccionPedida(id: string): boolean {\n'
        '  const pedida = seccionPedida;\n'
        '  seccionPedida = null;\n'
        '  return Boolean(pedida && pedida.id === id && Date.now() <= pedida.hasta);\n'
        '}\n')

# ---- GrillaAjustes.tsx: la tarjeta de salud recibe el boton y la grilla lo atiende ----
G1_A = 'import { registrarApertura } from "./aperturasAjustes";\n'
G1_B = 'import { pedirSeccion, registrarApertura } from "./aperturasAjustes";\n'
G2_A = '  useEffect(() => registrarApertura("reloj", () => setRelojAbierto(true)), []);\n'
G2_B = (G2_A +
        '\n'
        '  // "Cargar o cambiar mis medicamentos" (tarjeta de salud): se cierra la tarjeta y, cuando termino de cerrarse, se abre Familia con Medicamentos desplegado.\n'
        '  const irAMedicamentos = () => {\n'
        '    setSaludAbierta(false);\n'
        '    setTimeout(() => {\n'
        '      pedirSeccion("remedios");\n'
        '      onElegir("familia");\n'
        '    }, 450);\n'
        '  };\n')
G3_A = '      <TarjetaSaludPantalla onCerrar={() => setSaludAbierta(false)} paleta={paleta} visible={saludAbierta} />\n'
G3_B = '      <TarjetaSaludPantalla onAbrirMedicamentos={irAMedicamentos} onCerrar={() => setSaludAbierta(false)} paleta={paleta} visible={saludAbierta} />\n'

# ---- FamiliaPantalla.tsx: al aparecer, abre la seccion pedida ----
F1_A = 'import { COLORES_PASTILLA, FORMAS_PASTILLA, guardarPastilla, hayPastilla, Pastilla, quitarPastilla, usePastillas, type ColorPastilla, type FormaPastilla } from "./Pastilla";\n'
F1_B = F1_A + 'import { tomarSeccionPedida } from "./aperturasAjustes";\n'
F2_A = '  const alternar = (k: string) => setVerSec((v) => (v.includes(k) ? v.filter((x) => x !== k) : [...v, k]));\n'
F2_B = (F2_A +
        '  // Si se llego desde "Cargar o cambiar mis medicamentos" de la tarjeta de salud, la seccion Medicamentos se abre sola.\n'
        '  useEffect(() => {\n'
        '    if (tomarSeccionPedida("remedios")) setVerSec((v) => (v.includes("remedios") ? v : [...v, "remedios"]));\n'
        '  }, []);\n')

# ---- TarjetaSaludPantalla.tsx: el boton en la seccion Medicamentos ----
T1_A = 'type Props = { visible: boolean; onCerrar: () => void; paleta: Paleta };\n'
T1_B = 'type Props = { visible: boolean; onCerrar: () => void; paleta: Paleta; onAbrirMedicamentos?: () => void };\n'
T2_A = 'export function TarjetaSaludPantalla({ visible, onCerrar, paleta }: Props) {\n'
T2_B = 'export function TarjetaSaludPantalla({ visible, onCerrar, paleta, onAbrirMedicamentos }: Props) {\n'
T3_A = ('            {meds?.desdeCopia && meds.copiadaEn ? (\n'
        '              <Text style={{ color: c.tenue, fontSize: 12.5 }}>Sin conexión: lista guardada el {fechaLarga(meds.copiadaEn)}.</Text>\n'
        '            ) : null}\n')
T3_B = (T3_A +
        '            {onAbrirMedicamentos ? <View style={{ marginTop: 8 }}>{boton("Cargar o cambiar mis medicamentos", onAbrirMedicamentos, { principal: true })}</View> : null}\n')

FILAS = [
    (AP, 'boton medicamentos: pedir y tomar una seccion', A1_A, A1_B),
    (GR, 'boton medicamentos: importar pedirSeccion', G1_A, G1_B),
    (GR, 'boton medicamentos: la grilla atiende el boton', G2_A, G2_B),
    (GR, 'boton medicamentos: la tarjeta recibe el boton', G3_A, G3_B),
    (FA, 'boton medicamentos: importar tomarSeccionPedida', F1_A, F1_B),
    (FA, 'boton medicamentos: Familia abre Medicamentos', F2_A, F2_B),
    (TSP, 'boton medicamentos: la tarjeta acepta el boton', T1_A, T1_B),
    (TSP, 'boton medicamentos: leer el boton', T2_A, T2_B),
    (TSP, 'boton medicamentos: el boton en la seccion', T3_A, T3_B),
]

GUARDA_NUEVA = 'onAbrirMedicamentos'
SUF = '.bak-24dic2026-boton-medicamentos'


def aplicar(texto, archivo):
    nuevo = texto
    for (a, rot, viejo, new) in FILAS:
        if a != archivo:
            continue
        assert texto.count(viejo) == 1, (rot, texto.count(viejo))
        nuevo = nuevo.replace(viejo, new)
    return nuevo


if __name__ == '__main__':
    generar = len(sys.argv) > 1 and sys.argv[1] == 'instalador'
    for a in (AP, GR, FA, TSP):
        base = open(BASES[a], encoding='utf-8').read()
        nuevo = aplicar(base, a)
        open(SALIDAS[a], 'w', encoding='utf-8', newline='').write(nuevo)
        print(a, len(base), '->', len(nuevo))
    if not generar:
        sys.exit(0)
    g.generar('aplicar-boton-medicamentos-app.ps1', FILAS, SUF, TSP, GUARDA_NUEVA,
              'LISTO: la app compila bien. En la tarjeta de salud, Medicamentos tiene el boton Cargar o cambiar mis medicamentos, que abre Familia con Medicamentos desplegado. Sale en la PROXIMA build, Android e iPhone.',
              'octavo cambio de la tarjeta de salud: boton Cargar o cambiar mis medicamentos en la seccion Medicamentos (lleva a la pantalla de Medicamentos de Familia).')
    ruta = R + 'aplicar-boton-medicamentos-app.ps1'
    ps1 = open(ruta, encoding='utf-8-sig').read().replace('\r\n', '\n')
    # si la revision de tipos falla, tambien se borran los respaldos para poder volver a correr
    msg = 'Mal "Restaurado. Mandame esta pantalla."'
    assert ps1.count(msg) == 2, ps1.count(msg)
    ps1 = ps1.replace(msg, 'foreach ($t in $respaldados) { Remove-Item -LiteralPath ((Join-Path $raiz $t) + "' + SUF + '") -Force -ErrorAction SilentlyContinue }\n' + msg)
    open(ruta, 'w', encoding='utf-8', newline='').write('\ufeff' + ps1.replace('\n', '\r\n'))
    print('instalador ok', len(ps1))
