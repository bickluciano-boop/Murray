# Genera scripts/aplicar-sangre-un-toque-app.ps1 (app, PROXIMA build, Android e iPhone).
# Luciano (24/12/2026): primer cambio de la tarjeta de salud, el grupo sanguineo en UN toque.
# Antes: se elegia la letra (A, B, AB, O, No se) y recien ahi aparecia una segunda fila "Positivo / Negativo" (facil de no ver).
# Ahora: ocho botones con el factor puesto (A+, A-, B+, B-, AB+, AB-, O+, O-) mas "No se". El modelo de datos NO cambia (siguen siendo sangre y factor).
# Toca SOLO src\TarjetaSaludPantalla.tsx en dos puntos (la lista SANGRES y el bloque "Grupo sanguineo" del formulario). No toca App.tsx, el mapa ni el panel.
# Cada ancla tiene que aparecer EXACTAMENTE una vez (el instalador lo comprueba antes de tocar nada). El MENSAJE final NO lleva comillas dobles adentro.
import sys, subprocess
sys.path.insert(0, '/home/user/Murray/scripts/app')
import generar_textos_src_app as g

R = g.R
TSP = 'src\\TarjetaSaludPantalla.tsx'

SANG_A = '''const SANGRES: Array<{ valor: GrupoSangre; texto: string }> = [
  { valor: "A", texto: "A" },
  { valor: "B", texto: "B" },
  { valor: "AB", texto: "AB" },
  { valor: "O", texto: "O" },
  { valor: "no-se", texto: "No sé" },
];
'''
SANG_B = '''const SANGRES: Array<{ valor: GrupoSangre; factor: FactorSangre; texto: string }> = [
  { valor: "A", factor: "+", texto: "A+" },
  { valor: "A", factor: "-", texto: "A−" },
  { valor: "B", factor: "+", texto: "B+" },
  { valor: "B", factor: "-", texto: "B−" },
  { valor: "AB", factor: "+", texto: "AB+" },
  { valor: "AB", factor: "-", texto: "AB−" },
  { valor: "O", factor: "+", texto: "O+" },
  { valor: "O", factor: "-", texto: "O−" },
  { valor: "no-se", factor: "", texto: "No sé" },
];
'''
BLOQ_A = '''        {bloque(
          "Grupo sanguíneo",
          <View style={{ gap: 10 }}>
            <View style={{ flexDirection: "row", flexWrap: "wrap", gap: 8 }}>
              {SANGRES.map((s) => chip(s.texto, b.sangre === s.valor, () => setBorrador((x) => ({ ...x, sangre: x.sangre === s.valor ? "" : s.valor, factor: s.valor === "no-se" ? "" : x.factor }))))}
            </View>
            {b.sangre && b.sangre !== "no-se" ? (
              <View style={{ flexDirection: "row", gap: 8 }}>
                {(["+", "-"] as FactorSangre[]).map((f) => chip(f === "+" ? "Positivo (+)" : "Negativo (−)", b.factor === f, () => cambiar("factor", b.factor === f ? "" : f)))}
              </View>
            ) : null}
          </View>,
        )}
'''
BLOQ_B = '''        {bloque(
          "Grupo sanguíneo",
          <View style={{ flexDirection: "row", flexWrap: "wrap", gap: 8 }}>
            {SANGRES.map((s) => {
              const elegido = b.sangre === s.valor && b.factor === s.factor;
              return chip(s.texto, elegido, () => setBorrador((x) => ({ ...x, sangre: elegido ? "" : s.valor, factor: elegido ? "" : s.factor })));
            })}
          </View>,
        )}
'''
FILAS = [
    (TSP, 'sangre: lista con el factor puesto (A+, A-, B+, B-, AB+, AB-, O+, O-, No se)', SANG_A, SANG_B),
    (TSP, 'sangre: un solo toque en el formulario (sin segunda fila Positivo / Negativo)', BLOQ_A, BLOQ_B),
]

if __name__ == '__main__':
    g.generar('aplicar-sangre-un-toque-app.ps1', FILAS, '.bak-24dic2026-sangre', TSP, 'const elegido = b.sangre === s.valor && b.factor === s.factor;',
              'LISTO: la app compila bien. En la tarjeta de salud el grupo sanguineo se elige con un solo toque (A+, A-, B+, B-, AB+, AB-, O+, O-, No se). Sale en la PROXIMA build, Android e iPhone.',
              'tarjeta de salud, primer cambio: el grupo sanguineo (con su factor + o -) se elige en un solo toque.')
    # prueba: los anclajes sobre el archivo REAL que instalo mi instalador de la tarjeta (commit e588644), no una muestra a mano
    previo = subprocess.run(['git', '-C', R, 'show', 'e588644:scripts/app/src/TarjetaSaludPantalla.tsx'], capture_output=True, text=True, check=True).stdout.replace('\r\n', '\n')
    for a, n, v, nv in FILAS:
        assert previo.count(v) == 1, (n, previo.count(v))
        assert previo.count(nv) == 0, n
    actual_repo = open(R + 'app/src/TarjetaSaludPantalla.tsx', encoding='utf-8').read().replace('\r\n', '\n')
    assert actual_repo == previo, 'el archivo del repo ya no es el de e588644'
    out = previo
    for a, n, v, nv in FILAS:
        out = out.replace(v, nv)
    assert out.count('const elegido = b.sangre === s.valor && b.factor === s.factor;') == 1
    assert 'Positivo (+)' not in out
    open('/tmp/claude-0/s/092372379761/scratchpad/sangre-nuevo.tsx', 'w', encoding='utf-8', newline='').write(out)
    print('anclajes ok; resultado en scratchpad')
