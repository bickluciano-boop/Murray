# Genera scripts/aplicar-pasos-cortos-app.ps1 (app, PROXIMA build, Android e iPhone).
# Luciano (24/12/2026): tercer cambio de la tarjeta de salud, el formulario en PASOS CORTOS con "Omitir", como el flujo de Medicamentos de Apple Salud.
# Antes: una sola pantalla larga con todos los casilleros. Ahora: un tema por pantalla, con "Siguiente" (o "Omitir" si el paso esta vacio), "Atras",
# una barra de avance y una pantalla final "Revisar" (filas tocables para corregir) antes de guardar.
# NO cambia los datos (mismo borrador, mismos campos, mismo guardado): solo muestra de a un tema. Los bloques de siempre se reusan tal cual.
# Pasos: 1 Vos / 2 Sangre y alergias / 3 Condiciones / 4 Medicamentos / 5 Cobertura y medico / 6 Contactos / 7 Otros datos / 8 Revisar.
# Requiere el cambio 2 (aplicar-cancelar-unico-app.ps1: el final del formulario ya no tiene el segundo Cancelar). Toca SOLO src\TarjetaSaludPantalla.tsx.
# Extra chico: el boton "atras" de Android, al editar, vuelve al paso anterior (en el primer paso cancela como antes).
# Cada ancla tiene que aparecer EXACTAMENTE una vez (el instalador lo comprueba antes de tocar nada). El MENSAJE final NO lleva comillas dobles adentro.
import sys, subprocess
sys.path.insert(0, '/home/user/Murray/scripts/app')
import generar_textos_src_app as g

R = g.R
TSP = 'src\\TarjetaSaludPantalla.tsx'


def entre(prev_titulo, nuevo_paso, titulo):
    """Frontera entre dos bloques del formulario: cierra el anterior con ': null' y abre el siguiente solo en su paso."""
    a = '        )}\n\n        {bloque(\n          "%s",' % titulo
    b = '        ) : null}\n\n        {paso === %d ? bloque(\n          "%s",' % (nuevo_paso, titulo)
    return (TSP, 'pasos: el bloque "%s" va en el paso %d' % (titulo, nuevo_paso + 1), a, b)


ESTADO_A = '  const [ocupado, setOcupado] = useState(false);\n'
ESTADO_B = ('  const [ocupado, setOcupado] = useState(false);\n  const [paso, setPaso] = useState(0);\n'
            '  // Al cambiar de paso se borra el aviso anterior (por ejemplo el de la fecha) para que no quede pegado en los pasos que siguen.\n'
            '  const irAPaso = (n: number) => {\n    setAviso("");\n    setPaso(n);\n  };\n')

EMPEZAR_A = '    setAviso("");\n    setModo("editar");\n  }\n'
EMPEZAR_B = '    setAviso("");\n    setPaso(0);\n    setModo("editar");\n  }\n'

CABEZA_A = '''  function formulario() {
    const b = borrador;
    return (
      <View>
        {bloque(
          "Datos personales",'''
CABEZA_B = '''  function formulario() {
    const b = borrador;
    // Pasos cortos: cada paso muestra uno o dos de los bloques de siempre. Los datos son los mismos (el borrador); solo cambia lo que se ve.
    const NOMBRES_PASOS = ["Vos", "Sangre y alergias", "Condiciones", "Medicamentos", "Cobertura y médico", "Contactos", "Otros datos", "Revisar"];
    const ULTIMO = NOMBRES_PASOS.length - 1;
    const contactosCargados = b.contactos.filter((x) => x.nombre || x.telefono || x.parentesco).length;
    const conDatos = [
      Boolean(b.nombre || fechaTexto || b.documento),
      Boolean(b.sangre || b.alergias),
      Boolean(b.condiciones),
      Boolean(b.otrosMedicamentos || (meds && meds.items.length)),
      Boolean(b.obraSocial || b.plan || b.afiliado || b.telefonoObraSocial || b.credencialFrente || b.credencialDorso || b.medico || b.telefonoMedico),
      contactosCargados > 0,
      Boolean(b.donante || b.cirugias || b.instrucciones),
    ];
    const resumen: Array<[string, string, number]> = [
      ["Vos", [b.nombre, fechaTexto, b.documento ? `DNI ${b.documento}` : ""].filter(Boolean).join(" · "), 0],
      ["Sangre", textoSangre(b), 1],
      ["Alergias", b.alergias, 1],
      ["Condiciones médicas", b.condiciones, 2],
      ["Medicamentos", [meds && meds.items.length ? `${meds.items.length} cargados en Medicamentos` : "", b.otrosMedicamentos].filter(Boolean).join(" · "), 3],
      ["Cobertura y médico", [b.obraSocial, b.plan, b.medico].filter(Boolean).join(" · "), 4],
      ["Contactos", contactosCargados ? `${contactosCargados} ${contactosCargados === 1 ? "persona" : "personas"}` : "", 5],
      ["Otros datos", [b.donante ? `Donante: ${b.donante === "si" ? "sí" : b.donante === "no" ? "no" : "no sé"}` : "", b.cirugias, b.instrucciones].filter(Boolean).join(" · "), 6],
    ];
    const guardarDesdeRevisar = () => {
      // Si la fecha no es válida, se vuelve al primer paso (ahí está el casillero) y el aviso de siempre explica qué corregir.
      if (fechaTexto.trim() && !fechaDeTexto(fechaTexto)) setPaso(0);
      void guardar();
    };
    const indicador = (
      <View style={{ gap: 6, marginBottom: 12 }}>
        <Text style={{ color: c.suave, fontSize: 13.5, fontWeight: "800" }}>{`Paso ${paso + 1} de ${NOMBRES_PASOS.length} · ${NOMBRES_PASOS[paso]}`}</Text>
        <View style={{ flexDirection: "row", gap: 4 }}>
          {NOMBRES_PASOS.map((n, i) => (
            <View key={n} style={{ backgroundColor: i <= paso ? c.dorado : c.borde, borderRadius: 3, flex: 1, height: 5 }} />
          ))}
        </View>
      </View>
    );
    const revisar = () =>
      bloque(
        "Revisar",
        <View style={{ gap: 4 }}>
          <Text style={{ color: c.suave, fontSize: 14, lineHeight: 20, marginBottom: 6 }}>Mirá que esté todo bien antes de guardar. Tocá una fila para corregirla.</Text>
          {resumen.map(([titulo, valor, destino]) => (
            <Pressable
              key={titulo}
              accessibilityLabel={`${titulo}: ${valor || "sin cargar"}. Tocá para cambiarlo`}
              accessibilityRole="button"
              onPress={() => irAPaso(destino)}
              style={{ borderTopColor: c.borde, borderTopWidth: 1, gap: 2, justifyContent: "center", minHeight: 48, paddingVertical: 8 }}
            >
              <Text style={{ color: c.dorado, fontSize: 12.5, fontWeight: "800" }}>{titulo}</Text>
              <Text numberOfLines={3} style={{ color: valor ? c.texto : c.tenue, fontSize: 15.5, lineHeight: 21 }}>
                {valor || "Sin cargar"}
              </Text>
            </Pressable>
          ))}
        </View>,
      );
    const navegacion =
      paso < ULTIMO ? (
        <View style={{ gap: 10, marginTop: 6 }}>
          {boton(conDatos[paso] ? "Siguiente" : "Omitir", () => irAPaso(paso + 1), { principal: true })}
          {paso > 0 ? boton("Atrás", () => irAPaso(paso - 1)) : null}
        </View>
      ) : (
        <View style={{ gap: 10, marginTop: 6 }}>
          {boton(ocupado ? "Guardando…" : "Guardar", guardarDesdeRevisar, { principal: true, deshabilitado: ocupado })}
          {boton("Atrás", () => irAPaso(ULTIMO - 1), { deshabilitado: ocupado })}
        </View>
      );
    return (
      <View>
        {indicador}
        {paso === 0 ? bloque(
          "Datos personales",'''

FINAL_A = '''        )}

        <View style={{ gap: 10, marginTop: 6 }}>
          {boton(ocupado ? "Guardando…" : "Guardar", () => void guardar(), { principal: true, deshabilitado: ocupado })}
        </View>
      </View>
    );
  }
'''
FINAL_B = '''        ) : null}

        {paso === ULTIMO ? revisar() : null}

        {navegacion}
      </View>
    );
  }
'''

SCROLL_A = '<ScrollView contentContainerStyle={{ padding: 16, paddingBottom: 40 }} keyboardShouldPersistTaps="handled">'
SCROLL_B = '<ScrollView key={modo === "editar" ? `paso-${paso}` : "ver"} contentContainerStyle={{ padding: 16, paddingBottom: 40 }} keyboardShouldPersistTaps="handled">'

ATRAS_A = '<Modal animationType="slide" onRequestClose={() => (modo === "editar" ? void cancelarEdicion() : onCerrar())} transparent={false} visible={visible}>'
ATRAS_B = '<Modal animationType="slide" onRequestClose={() => (modo === "editar" ? (paso > 0 ? irAPaso(paso - 1) : void cancelarEdicion()) : onCerrar())} transparent={false} visible={visible}>'

FILAS = [
    (TSP, 'pasos: estado del paso actual', ESTADO_A, ESTADO_B),
    (TSP, 'pasos: al empezar a editar se vuelve al primer paso', EMPEZAR_A, EMPEZAR_B),
    (TSP, 'pasos: definiciones y primer paso (Datos personales)', CABEZA_A, CABEZA_B),
    entre('Datos personales', 1, 'Grupo sanguíneo'),
    entre('Grupo sanguíneo', 1, 'Alergias'),
    entre('Alergias', 2, 'Condiciones médicas'),
    entre('Condiciones médicas', 3, 'Medicamentos'),
    entre('Medicamentos', 4, 'Cobertura de salud'),
    entre('Cobertura de salud', 4, 'Médico de cabecera'),
    entre('Médico de cabecera', 5, 'Avisar a (contactos de emergencia)'),
    entre('Avisar a', 6, 'Otros datos'),
    (TSP, 'pasos: pantalla Revisar y botones Siguiente / Omitir / Atras / Guardar', FINAL_A, FINAL_B),
    (TSP, 'pasos: la lista vuelve arriba al cambiar de paso', SCROLL_A, SCROLL_B),
    (TSP, 'pasos: el atras de Android vuelve al paso anterior', ATRAS_A, ATRAS_B),
]

GUARDA_NUEVA = 'const [paso, setPaso] = useState(0);'

if __name__ == '__main__':
    g.generar('aplicar-pasos-cortos-app.ps1', FILAS, '.bak-24dic2026-pasos', TSP, GUARDA_NUEVA,
              'LISTO: la app compila bien. La tarjeta de salud se completa en pasos cortos con Omitir y una pantalla final para revisar antes de guardar (sale en la PROXIMA build, Android e iPhone).',
              'tarjeta de salud, tercer cambio: el formulario en pasos cortos con Omitir, barra de avance y pantalla Revisar antes de guardar.')
    # el instalador exige el cambio 2: se agrega la guarda de requisito justo despues de la de "ya aplicado"
    ps1 = open(R + 'aplicar-pasos-cortos-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
    marca = "Avi \"Esto ya estaba aplicado en la app. No toco nada.\"; return }\n"
    assert ps1.count(marca) == 1
    req = ("if ((Contar (Leer (Join-Path $raiz \"" + TSP + "\")).texto 'disabled={ocupado && modo === \"editar\"}') -eq 0) "
           "{ Mal \"Falta aplicar primero aplicar-cancelar-unico-app.ps1. No toco nada.\"; return }\n")
    ps1 = ps1.replace(marca, marca + req, 1)
    open(R + 'aplicar-pasos-cortos-app.ps1', 'w', encoding='utf-8-sig', newline='').write(ps1.replace('\n', '\r\n'))
    # prueba: anclajes sobre el resultado REAL de los cambios 1 y 2 (copias de prueba hechas con los instaladores ya publicados)
    base = open('/tmp/claude-0/s/092372379761/scratchpad/cancelar-nuevo-sobre-sangre.tsx', encoding='utf-8').read()
    for a, n, v, nv in FILAS:
        assert base.count(v) == 1, (n, base.count(v))
    out = base
    for a, n, v, nv in FILAS:
        out = out.replace(v, nv)
    assert out.count(GUARDA_NUEVA) == 1
    open('/tmp/claude-0/s/092372379761/scratchpad/pasos-nuevo.tsx', 'w', encoding='utf-8', newline='').write(out)
    print('anclajes ok (%d); resultado en scratchpad' % len(FILAS))
