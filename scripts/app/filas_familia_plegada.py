# Filas de cambios (texto viejo -> nuevo) de aplicar-familia-corta-app.ps1. Las usan el generador y las pruebas.
# Lineas reales de la app de Luciano: src\FamiliaPantalla.tsx (79002 bytes, 1335 lineas, enviado el 10/12/2026) y GruposConfiguracion.tsx.
F = 'src\\FamiliaPantalla.tsx'
G = 'src\\GruposConfiguracion.tsx'

PLEGADOR = '''/** Un renglón que abre y cierra una sección de esta pantalla (Mi ubicación, Permisos, Cuidado, Medicamentos, Unirme). */
function Plegador({ P, titulo, resumen, abierto, onToggle }: { P: Paleta; titulo: string; resumen?: string; abierto: boolean; onToggle: () => void }) {
  return (
    <Pressable
      accessibilityRole="button"
      accessibilityState={{ expanded: abierto }}
      onPress={onToggle}
      style={{ alignItems: "center", backgroundColor: P.superficie, borderColor: P.borde, borderRadius: 14, borderWidth: 1, flexDirection: "row", gap: 10, marginBottom: abierto ? 8 : 0, marginTop: 10, minHeight: 48, paddingHorizontal: 14, paddingVertical: 8 }}
    >
      <Text maxFontSizeMultiplier={TOPE_LETRA} style={{ color: P.texto, fontSize: 15, fontWeight: "800" }}>{titulo}</Text>
      <Text maxFontSizeMultiplier={TOPE_LETRA} numberOfLines={1} style={{ color: P.textoDebil, flex: 1, fontSize: 13, textAlign: "right" }}>{resumen ?? ""}</Text>
      <Text style={{ color: P.doradoTexto, fontSize: 12 }}>{abierto ? "\\u25be" : "\\u25b8"}</Text>
    </Pressable>
  );
}

'''
ANCLA_SOSA = '/** A quien le suena el SOS de esta persona (lo decide el servidor y lo manda en `sosTo`). null si el servidor todavia no lo manda. */'

FAMILIA_VIEJO = '''            <Text style={botones.ayuda}>
              {people.length
                ? "Las ves en el mapa del Inicio, con cómo están y lo que puedes hacer con cada una. Para sumar a alguien, toca «Sumar» en la lista de abajo del mapa."
                : "Para sumar a alguien, toca «Sumar» en la lista de abajo del mapa del Inicio, o pídele a tu familia un código y escríbelo más abajo."}
            </Text>'''
FAMILIA_NUEVO = '''            <Text style={botones.ayuda}>
              {people.length
                ? "Las ves en el mapa del Inicio."
                : "Para sumar a alguien, toca «Sumar» en el mapa del Inicio o escribe abajo el código de tu familia."}
            </Text>'''

def bloque(clave, titulo, resumen):
    return '''          <Plegador P={P} titulo="%s" resumen={%s} abierto={ver("%s")} onToggle={() => alternar("%s")} />
          <View style={[s.tarjeta, !ver("%s") && { display: "none" }]}>''' % (titulo, resumen, clave, clave, clave)

CUIDADO_VIEJO = '''      {enrollment ? <TarjetaCuidado key={`cuidado-${recarga}`} P={P} enrollment={enrollment} botones={botones} onSosApagado={setSosApagado} /> : null}'''
CUIDADO_NUEVO = '''      {enrollment ? (
        <>
          <Plegador P={P} titulo="Cuidado" resumen="servicios opcionales" abierto={ver("cuidado")} onToggle={() => alternar("cuidado")} />
          <View style={ver("cuidado") ? undefined : { display: "none" }}>
            <TarjetaCuidado key={`cuidado-${recarga}`} P={P} enrollment={enrollment} botones={botones} onSosApagado={setSosApagado} />
          </View>
        </>
      ) : null}'''
REMEDIOS_VIEJO = '''      {enrollment ? <TarjetaRemedios key={`remedios-${recarga}`} P={P} enrollment={enrollment} botones={botones} /> : null}'''
REMEDIOS_NUEVO = '''      {enrollment ? (
        <>
          <Plegador P={P} titulo="Medicamentos" resumen="recordatorios" abierto={ver("remedios")} onToggle={() => alternar("remedios")} />
          <View style={ver("remedios") ? undefined : { display: "none" }}>
            <TarjetaRemedios key={`remedios-${recarga}`} P={P} enrollment={enrollment} botones={botones} />
          </View>
        </>
      ) : null}'''

LABEL_CUIDADO = '''      <Text style={{ color: P.textoDebil, fontSize: 12, fontWeight: "800", letterSpacing: 1.1, marginBottom: 8, marginTop: 20 }}>CUIDADO</Text>
'''
LABEL_REMEDIOS = '''      <Text style={{ color: P.textoDebil, fontSize: 12, fontWeight: "800", letterSpacing: 1.1, marginBottom: 8, marginTop: 20 }}>MEDICAMENTOS</Text>
'''

filas = [
    (F, 'familia: renglon plegable (componente nuevo)', ANCLA_SOSA, PLEGADOR + ANCLA_SOSA),
    (F, 'familia: estado de las secciones plegadas', '  const [sosApagado, setSosApagado] = useState(false);\n', '  const [sosApagado, setSosApagado] = useState(false);\n  // Secciones plegadas de la pantalla (Mi ubicación, Permisos, Cuidado, Medicamentos, Unirme): cerradas hasta que se tocan.\n  const [verSec, setVerSec] = useState<string[]>([]);\n  const ver = (k: string) => verSec.includes(k);\n  const alternar = (k: string) => setVerSec((v) => (v.includes(k) ? v.filter((x) => x !== k) : [...v, k]));\n'),
    (F, 'familia: Mi familia con un texto corto', FAMILIA_VIEJO, FAMILIA_NUEVO),
    (F, 'familia: Mi ubicacion plegada', '          <Text style={s.etiqueta}>MI UBICACIÓN</Text>\n          <View style={s.tarjeta}>', bloque('ubicacion', 'Mi ubicación', 'people.length ? `te ven ${people.length} ${people.length === 1 ? "persona" : "personas"}` : ""')),
    (F, 'familia: Permisos plegados', '          <Text style={s.etiqueta}>PERMISOS</Text>\n          <View style={s.tarjeta}>', bloque('permisos', 'Permisos', '`${(people as PersonaConPermisos[]).filter((p) => p.permisos).length} ${(people as PersonaConPermisos[]).filter((p) => p.permisos).length === 1 ? "persona" : "personas"}`')),
    (F, 'familia: Cuidado plegado', CUIDADO_VIEJO, CUIDADO_NUEVO),
    (F, 'familia: Medicamentos plegados', REMEDIOS_VIEJO, REMEDIOS_NUEVO),
    (F, 'familia: Unirme plegado (abierto si todavia no hay familia)', '          <Text style={s.etiqueta}>UNIRME A UNA FAMILIA</Text>\n          <View style={s.tarjeta}>', '''          <Plegador P={P} titulo="Unirme a una familia" resumen="con un código" abierto={ver("unirme") || !hayFamilia} onToggle={() => alternar("unirme")} />
          <View style={[s.tarjeta, !(ver("unirme") || !hayFamilia) && { display: "none" }]}>'''),
    (F, 'familia: se saca el rotulo CUIDADO de adentro (ya lo dice el renglon)', LABEL_CUIDADO, '      {/* El título «Cuidado» lo pone el renglón de arriba. */}\n'),
    (F, 'familia: se saca el rotulo MEDICAMENTOS de adentro (ya lo dice el renglon)', LABEL_REMEDIOS, '      {/* El título «Medicamentos» lo pone el renglón de arriba. */}\n'),
    (G, 'familia: descripcion de un renglon', 'resumen: "Unirte con un código, pausar tu ubicación, el SOS y cómo pedir ayuda sin abrir la app. Las personas se ven y se suman desde el mapa del Inicio." },', 'resumen: "Tu familia, tu ubicación, el SOS y tu cuidado." },'),
]
