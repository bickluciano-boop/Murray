# Genera scripts/aplicar-pastillas-tarjeta-app.ps1 (app, PROXIMA build, Android e iPhone).
# Cambio 7 de la tarjeta de salud: en la seccion "Medicamentos" de la tarjeta, cada medicamento muestra su pastilla (forma y color) y la dosis que Luciano
# o la persona eligieron en Medicamentos (cambio 6). Si no eligio nada, se queda el icono de siempre. Se guarda solo en el telefono: no cambia el servidor.
# Para encontrar la pastilla de cada medicamento hace falta su id: la lista de medicamentos de la tarjeta (src\tarjetaSalud.ts) ahora guarda tambien el id
# (opcional: las copias viejas, sin id, siguen funcionando y muestran el icono de siempre hasta que haya internet y se vuelva a leer la lista).
# Requiere el cambio 5 (aspecto de la tarjeta) y el cambio 6 (src\Pastilla.tsx). Toca src\tarjetaSalud.ts y src\TarjetaSaludPantalla.tsx. No baja nada.
# Las anclas se probaron sobre el archivo de la tarjeta tal como lo deja el cambio 5 (con voseo) y sobre la copia de tarjetaSalud.ts del repositorio.
# El MENSAJE final NO lleva comillas dobles adentro. Las anclas de la tarjeta no tocan ningun texto de voseo.
import sys
sys.path.insert(0, '/home/user/Murray/scripts/app')
import generar_textos_src_app as g

R = g.R
TS = 'src\\tarjetaSalud.ts'
TSP = 'src\\TarjetaSaludPantalla.tsx'
BASE_TS = R + 'app/src/tarjetaSalud.ts'
BASE_TSP = '/tmp/claude-0/s/092372379761/scratchpad/aspecto-i/esperado-voseo.tsx'
SALIDA_TS = '/tmp/claude-0/s/092372379761/scratchpad/tarjetaSalud-pastillas.ts'
SALIDA_TSP = '/tmp/claude-0/s/092372379761/scratchpad/TarjetaSaludPantalla-pastillas.tsx'

# ---- tarjetaSalud.ts: la lista de medicamentos guarda tambien el id (opcional) ----
T1_A = 'export type MedicamentoResumen = { nombre: string; horas: string[] };'
T1_B = 'export type MedicamentoResumen = { nombre: string; horas: string[]; id?: string };'
T2_A = '.map((i) => i as { nombre?: unknown; horas?: unknown })'
T2_B = '.map((i) => i as { id?: unknown; nombre?: unknown; horas?: unknown })'
T3_A = '.map((i) => ({ nombre: texto(i.nombre, 80), horas: Array.isArray(i.horas) ? i.horas.map((h) => texto(h, 5)).filter(Boolean).slice(0, 12) : [] }))'
T3_B = ('.map((i) => ({\n'
        '            ...(typeof i.id === "string" && i.id ? { id: texto(i.id, 60) } : {}),\n'
        '            nombre: texto(i.nombre, 80),\n'
        '            horas: Array.isArray(i.horas) ? i.horas.map((h) => texto(h, 5)).filter(Boolean).slice(0, 12) : [],\n'
        '          }))')
T4_A = '.map((i) => ({ nombre: texto(i.nombre, 80), horas: [...i.horas].sort() }))'
T4_B = '.map((i) => ({ id: i.id, nombre: texto(i.nombre, 80), horas: [...i.horas].sort() }))'

# ---- TarjetaSaludPantalla.tsx ----
P1_A = 'import { avisarCamaraAbierta, soltarAvisoCamara } from "./VerificarIdentidad";\n'
P1_B = P1_A + 'import { Pastilla, hayPastilla, usePastillas } from "./Pastilla";\n'
P2_A = '  const [meds, setMeds] = useState<ListaMedicamentos | null>(null);\n'
P2_B = P2_A + '  const { mapa: pastillas, recargar: recargarPastillas } = usePastillas();\n'
# Al abrir la tarjeta se vuelve a leer lo guardado (por si se cambio una pastilla en Medicamentos con la tarjeta ya montada).
P3_A = '    void cargarMedicamentos().then((m) => {\n      if (vivo) setMeds(m);\n    });\n'
P3_B = '    void recargarPastillas();\n' + P3_A
P4_A = ('                <Image accessibilityIgnoresInvertColors source={ICONOS_SALUD.medicamentos} style={{ borderRadius: 10, height: 36, width: 36 }} />\n'
        '                <Text style={{ color: c.texto, flex: 1, fontSize: 16, fontWeight: "800" }}>{m.nombre}</Text>\n')
P4_B = ('                {m.id && hayPastilla(pastillas[m.id]) ? (\n'
        '                  <Pastilla forma={pastillas[m.id]?.forma ?? null} color={pastillas[m.id]?.color ?? null} tamano={36} fondo={c.fondo} />\n'
        '                ) : (\n'
        '                  <Image accessibilityIgnoresInvertColors source={ICONOS_SALUD.medicamentos} style={{ borderRadius: 10, height: 36, width: 36 }} />\n'
        '                )}\n'
        '                <View style={{ flex: 1, minWidth: 0 }}>\n'
        '                  <Text style={{ color: c.texto, fontSize: 16, fontWeight: "800" }}>{m.nombre}</Text>\n'
        '                  {m.id && pastillas[m.id]?.dosis ? <Text style={{ color: c.tenue, fontSize: 14, marginTop: 1 }}>{pastillas[m.id]?.dosis}</Text> : null}\n'
        '                </View>\n')

FILAS = [
    (TS, 'pastillas tarjeta: el medicamento lleva su id', T1_A, T1_B),
    (TS, 'pastillas tarjeta: leer el id de la copia', T2_A, T2_B),
    (TS, 'pastillas tarjeta: guardar el id en la copia', T3_A, T3_B),
    (TS, 'pastillas tarjeta: pasar el id de la lista al dia', T4_A, T4_B),
    (TSP, 'pastillas tarjeta: importar el modulo', P1_A, P1_B),
    (TSP, 'pastillas tarjeta: leer lo guardado en el telefono', P2_A, P2_B),
    (TSP, 'pastillas tarjeta: releer al abrir la tarjeta', P3_A, P3_B),
    (TSP, 'pastillas tarjeta: la pastilla y la dosis en la lista', P4_A, P4_B),
]

GUARDA_NUEVA = 'const { mapa: pastillas, recargar: recargarPastillas } = usePastillas();'
SUF = '.bak-24dic2026-pastillas-tarjeta'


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
    ts = open(BASE_TS, encoding='utf-8').read()
    tsp = open(BASE_TSP, encoding='utf-8').read()
    open(SALIDA_TS, 'w', encoding='utf-8', newline='').write(aplicar(ts, TS))
    open(SALIDA_TSP, 'w', encoding='utf-8', newline='').write(aplicar(tsp, TSP))
    print('tarjetaSalud.ts', len(ts), '->', len(aplicar(ts, TS)), '| TarjetaSaludPantalla.tsx', len(tsp), '->', len(aplicar(tsp, TSP)))
    if not generar:
        sys.exit(0)
    g.generar('aplicar-pastillas-tarjeta-app.ps1', FILAS, SUF, TSP, GUARDA_NUEVA,
              'LISTO: la app compila bien. En la tarjeta de salud, Medicamentos muestra la forma, el color y la dosis que elegiste. Sale en la PROXIMA build, Android e iPhone.',
              'septimo cambio de la tarjeta de salud: Medicamentos muestra la forma, el color y la dosis de cada medicamento (solo en el telefono).')
    ruta = R + 'aplicar-pastillas-tarjeta-app.ps1'
    ps1 = open(ruta, encoding='utf-8-sig').read().replace('\r\n', '\n')
    # requisito: el cambio 6 (src\Pastilla.tsx con el hook usePastillas)
    marca = "Avi \"Esto ya estaba aplicado en la app. No toco nada.\"; return }\n"
    assert ps1.count(marca) == 1
    req = ("if (-not (Test-Path (Join-Path $raiz \"src\\Pastilla.tsx\"))) { Mal \"Falta src\\Pastilla.tsx (el cambio de forma, color y dosis de Medicamentos). No toco nada.\"; return }\n"
           "if ((Contar (Leer (Join-Path $raiz \"src\\Pastilla.tsx\")).texto 'export function usePastillas') -eq 0) "
           "{ Mal \"src\\Pastilla.tsx no es la version esperada. No toco nada.\"; return }\n")
    ps1 = ps1.replace(marca, marca + req, 1)
    # si la revision de tipos falla, tambien se borran los respaldos para poder volver a correr
    msg = 'Mal "Restaurado. Mandame esta pantalla."'
    assert ps1.count(msg) == 2, ps1.count(msg)
    ps1 = ps1.replace(msg, 'foreach ($t in $respaldados) { Remove-Item -LiteralPath ((Join-Path $raiz $t) + "' + SUF + '") -Force -ErrorAction SilentlyContinue }\n' + msg)
    open(ruta, 'w', encoding='utf-8', newline='').write('\ufeff' + ps1.replace('\n', '\r\n'))
    print('instalador ok', len(ps1))
