# Genera scripts/aplicar-aspecto-tarjeta-app.ps1 (app, PROXIMA build, Android e iPhone).
# Luciano (24/12/2026): quinto cambio de la tarjeta de salud, el ASPECTO. "Nada que ver" con Apple Salud: la tarjeta era una columna larga de bloques.
# Ahora: pantalla principal CORTA (caja de sangre chica + nombre/edad/DNI, franja roja de ALERGIAS siempre visible, boton "Llamar a <primer contacto con telefono>"
# y una grilla de 3 columnas de mosaicos con iconos 3D (Medicamentos, Condiciones, Cobertura, Medico, Avisar a, Otros datos); las secciones vacias no tienen mosaico,
# Medicamentos siempre). Tocar un mosaico abre esa seccion con su icono, "‹ Tarjeta de salud" para volver y "Editar" (el del cambio 4). Al guardar una seccion se vuelve a ella.
# Los 6 iconos (Canva, aprobados por Luciano) se bajan de GitHub con huella verificada a assets\salud-*.png. NO cambia datos, guardado ni los 8 pasos de carga.
# Requiere el cambio 4 (aplicar-editar-seccion-app.ps1). Toca SOLO src\TarjetaSaludPantalla.tsx + 6 imagenes nuevas. El MENSAJE final NO lleva comillas dobles adentro.
import sys, re, os, hashlib
sys.path.insert(0, '/home/user/Murray/scripts/app')
import generar_textos_src_app as g

R = g.R
TSP = 'src\\TarjetaSaludPantalla.tsx'
COMMIT_ICONOS = '9e76e39cb1754a94327f3d7a9848f414f1ddcea7'
ICONOS = ['medicamentos', 'condiciones', 'cobertura', 'medico', 'avisar', 'otros']
SHA_ICONOS = {n: hashlib.sha256(open(R + 'app/assets/salud-%s.png' % n, 'rb').read()).hexdigest() for n in ICONOS}

BASE = '/tmp/claude-0/s/092372379761/scratchpad/editar-nuevo.tsx'
SALIDA = '/tmp/claude-0/s/092372379761/scratchpad/aspecto-nuevo.tsx'

# ---- 1) iconos y tipo de seccion (antes de las listas de atajos) ----
CONST_A = 'const ATAJOS_ALERGIAS = ['
CONST_B = '''// Iconos 3D de las secciones de la tarjeta (se bajan con el instalador a assets\\salud-*.png).
const ICONOS_SALUD = {
  medicamentos: require("../assets/salud-medicamentos.png"),
  condiciones: require("../assets/salud-condiciones.png"),
  cobertura: require("../assets/salud-cobertura.png"),
  medico: require("../assets/salud-medico.png"),
  avisar: require("../assets/salud-avisar.png"),
  otros: require("../assets/salud-otros.png"),
};
type ClaveSeccion = keyof typeof ICONOS_SALUD;

const ATAJOS_ALERGIAS = ['''

# ---- 2) estado: que seccion esta abierta ----
ESTADO_A = '  const [soloUno, setSoloUno] = useState(false);\n'
ESTADO_B = ('  const [soloUno, setSoloUno] = useState(false);\n'
            '  // Seccion abierta en la vista de la tarjeta (null = la pantalla principal con los mosaicos).\n'
            '  const [seccion, setSeccion] = useState<ClaveSeccion | null>(null);\n')

# ---- 3) al abrir la tarjeta se empieza por la pantalla principal ----
EFECTO_A = '    setMeds(null);\n    setModo("ver");\n'
EFECTO_B = '    setMeds(null);\n    setSeccion(null);\n    setModo("ver");\n'

# ---- 4) la vista (se reemplaza todo el cuerpo de la tarjeta cargada) ----
VISTA_NUEVA = r'''    // ---- Resumen corto con mosaicos: cada seccion se abre al tocarla ----
    const primero = contactos.find((x) => x.telefono) ?? null;
    const nMeds = meds ? meds.items.length : 0;
    const lleno: Record<ClaveSeccion, boolean> = {
      medicamentos: true,
      condiciones: Boolean(t.condiciones),
      cobertura: Boolean(t.obraSocial || t.plan || t.afiliado || t.telefonoObraSocial || t.credencialFrente || t.credencialDorso),
      medico: Boolean(t.medico || t.telefonoMedico),
      avisar: contactos.length > 0,
      otros: Boolean(t.donante || t.cirugias || t.instrucciones),
    };
    const secciones: Record<ClaveSeccion, { titulo: string; corto: string; resumen: string; paso: number; contenido: ReactNode }> = {
      medicamentos: {
        titulo: "Medicamentos",
        corto: "Medicamentos",
        resumen: meds === null ? "Cargando…" : nMeds ? `${nMeds} ${nMeds === 1 ? "cargado" : "cargados"}` : t.otrosMedicamentos ? "Otros" : "Sin cargar",
        paso: 3,
        contenido: (
          <>
            {meds === null ? <ActivityIndicator color={c.dorado} style={{ alignSelf: "flex-start" }} /> : null}
            {meds && meds.items.length === 0 && !t.otrosMedicamentos ? (
              <Text style={{ color: c.tenue, fontSize: 15, lineHeight: 22 }}>No hay medicamentos cargados. Se cargan en Medicamentos y aparecen aquí.</Text>
            ) : null}
            {meds?.items.map((m, i) => (
              <View key={`${m.nombre}-${i}`} style={{ alignItems: "center", borderTopColor: c.borde, borderTopWidth: i === 0 ? 0 : 1, flexDirection: "row", gap: 10, paddingVertical: 8 }}>
                <Image accessibilityIgnoresInvertColors source={ICONOS_SALUD.medicamentos} style={{ borderRadius: 10, height: 36, width: 36 }} />
                <Text style={{ color: c.texto, flex: 1, fontSize: 16, fontWeight: "800" }}>{m.nombre}</Text>
                {m.horas.length ? (
                  <Text style={{ backgroundColor: c.fondo, borderRadius: 9, color: c.texto, fontSize: 13, fontWeight: "800", overflow: "hidden", paddingHorizontal: 8, paddingVertical: 4 }}>
                    {m.horas.join(" · ")}
                  </Text>
                ) : null}
              </View>
            ))}
            {t.otrosMedicamentos ? dato("Otros", t.otrosMedicamentos) : null}
            {meds?.desdeCopia && meds.copiadaEn ? (
              <Text style={{ color: c.tenue, fontSize: 12.5 }}>Sin conexión: lista guardada el {fechaLarga(meds.copiadaEn)}.</Text>
            ) : null}
          </>
        ),
      },
      condiciones: {
        titulo: "Condiciones médicas",
        corto: "Condiciones",
        resumen: t.condiciones,
        paso: 2,
        contenido: <Text style={{ color: c.texto, fontSize: 16.5, lineHeight: 24 }}>{t.condiciones}</Text>,
      },
      cobertura: {
        titulo: "Cobertura de salud",
        corto: "Cobertura",
        resumen: t.obraSocial || "Datos cargados",
        paso: 4,
        contenido: (
          <>
            {dato("Obra social", t.obraSocial)}
            {dato("Plan", t.plan)}
            {dato("N.º de afiliado", t.afiliado)}
            {t.telefonoObraSocial ? (
              <View style={{ alignItems: "flex-start", gap: 6 }}>
                {dato("Urgencias", t.telefonoObraSocial)}
                {boton("Llamar a la obra social", () => llamar(t.telefonoObraSocial))}
              </View>
            ) : null}
            {t.credencialFrente || t.credencialDorso ? (
              <View style={{ flexDirection: "row", flexWrap: "wrap", gap: 10, marginTop: 6 }}>
                {miniatura(t.credencialFrente, "Credencial, frente")}
                {miniatura(t.credencialDorso, "Credencial, dorso")}
              </View>
            ) : null}
          </>
        ),
      },
      medico: {
        titulo: "Médico de cabecera",
        corto: "Médico",
        resumen: t.medico || t.telefonoMedico,
        paso: 4,
        contenido: (
          <>
            {dato("Nombre", t.medico)}
            {dato("Teléfono", t.telefonoMedico)}
            {t.telefonoMedico ? boton("Llamar al médico", () => llamar(t.telefonoMedico)) : null}
          </>
        ),
      },
      avisar: {
        titulo: "Avisar a",
        corto: "Avisar a",
        resumen: `${contactos.length} ${contactos.length === 1 ? "contacto" : "contactos"}`,
        paso: 5,
        contenido: (
          <>
            {contactos.map((x, i) => (
              <View key={`${x.nombre}-${i}`} style={{ gap: 6, marginBottom: 6 }}>
                <Text style={{ color: c.texto, fontSize: 16.5, fontWeight: "700" }}>
                  {x.nombre || "Sin nombre"}
                  {x.parentesco ? <Text style={{ color: c.suave, fontWeight: "400" }}>{`  (${x.parentesco})`}</Text> : null}
                </Text>
                {x.telefono ? (
                  <View style={{ alignItems: "flex-start", gap: 6 }}>
                    <Text style={{ color: c.suave, fontSize: 15.5 }}>{x.telefono}</Text>
                    {boton(`Llamar a ${x.nombre || "este contacto"}`, () => llamar(x.telefono))}
                  </View>
                ) : null}
              </View>
            ))}
          </>
        ),
      },
      otros: {
        titulo: "Otros datos",
        corto: "Otros datos",
        resumen: t.donante ? `Donante: ${t.donante === "si" ? "Sí" : t.donante === "no" ? "No" : "No sé"}` : "Ver datos",
        paso: 6,
        contenido: (
          <>
            {t.donante ? dato("Donante de órganos", t.donante === "si" ? "Sí" : t.donante === "no" ? "No" : "No sé") : null}
            {dato("Cirugías o implantes", t.cirugias)}
            {dato("Instrucciones importantes", t.instrucciones)}
          </>
        ),
      },
    };

    // Una seccion abierta: su icono, el titulo, "Editar" y lo que hay cargado. Si ya no tiene datos se vuelve a la pantalla principal.
    if (seccion && lleno[seccion]) {
      const s = secciones[seccion];
      return (
        <View>
          <Pressable accessibilityLabel="Volver a la tarjeta de salud" accessibilityRole="button" onPress={() => setSeccion(null)} style={{ alignSelf: "flex-start", justifyContent: "center", minHeight: 44 }}>
            <Text style={{ color: c.dorado, fontSize: 15.5, fontWeight: "800" }}>‹ Tarjeta de salud</Text>
          </Pressable>
          <View style={{ alignItems: "center", flexDirection: "row", gap: 10, marginBottom: 10 }}>
            <Image accessibilityIgnoresInvertColors source={ICONOS_SALUD[seccion]} style={{ borderRadius: 12, height: 42, width: 42 }} />
            <Text accessibilityRole="header" style={{ color: c.texto, flex: 1, fontSize: 22, fontWeight: "900" }}>
              {s.titulo}
            </Text>
            <Pressable accessibilityLabel={`Editar ${s.titulo}`} accessibilityRole="button" onPress={() => editarSeccion(s.paso)} style={{ justifyContent: "center", minHeight: 44, paddingHorizontal: 6 }}>
              <Text style={{ color: c.dorado, fontSize: 15.5, fontWeight: "800" }}>Editar</Text>
            </Pressable>
          </View>
          <View style={{ backgroundColor: c.superficie, borderColor: c.borde, borderRadius: 16, borderWidth: 1, gap: 6, padding: 14 }}>{s.contenido}</View>
        </View>
      );
    }

    const claves = (Object.keys(secciones) as ClaveSeccion[]).filter((k) => lleno[k]);
    const mosaicos = claves.map((k) => (
      <Pressable
        key={k}
        accessibilityLabel={`${secciones[k].titulo}. ${secciones[k].resumen}`}
        accessibilityRole="button"
        onPress={() => setSeccion(k)}
        style={{ alignItems: "center", backgroundColor: c.superficie, borderColor: c.borde, borderRadius: 14, borderWidth: 1, flex: 1, gap: 2, paddingHorizontal: 6, paddingVertical: 9 }}
      >
        <Image accessibilityIgnoresInvertColors source={ICONOS_SALUD[k]} style={{ borderRadius: 14, height: 54, marginBottom: 3, width: 54 }} />
        <Text adjustsFontSizeToFit minimumFontScale={0.75} numberOfLines={1} style={{ color: c.texto, fontSize: 12.5, fontWeight: "900", maxWidth: "100%" }}>
          {secciones[k].corto}
        </Text>
        <Text numberOfLines={1} style={{ color: c.suave, fontSize: 11, maxWidth: "100%" }}>
          {secciones[k].resumen}
        </Text>
      </Pressable>
    ));
    const filas: ReactNode[][] = [];
    for (let i = 0; i < mosaicos.length; i += 3) filas.push(mosaicos.slice(i, i + 3));

    return (
      <View>
        <View style={{ alignItems: "center", flexDirection: "row", gap: 12, marginBottom: 10 }}>
          <Pressable
            accessibilityLabel={sangre ? `Grupo sanguíneo ${sangre}. Tocá para editar` : "Grupo sanguíneo sin cargar. Tocá para editar"}
            accessibilityRole="button"
            onPress={() => editarSeccion(1)}
            style={{ alignItems: "center", backgroundColor: sangre ? c.sangre : c.borde, borderRadius: 14, justifyContent: "center", minWidth: 66, paddingHorizontal: 6, paddingVertical: 8 }}
          >
            <Text style={{ color: sangre ? "#FFFFFF" : c.tenue, fontSize: sangre && sangre.length > 3 ? 19 : 25, fontWeight: "900" }}>{sangre || "—"}</Text>
            <Text style={{ color: sangre ? "#FFFFFF" : c.tenue, fontSize: 9.5, fontWeight: "800", letterSpacing: 0.5 }}>SANGRE</Text>
            <Text style={{ color: sangre ? "#FFFFFF" : c.tenue, fontSize: 9.5, fontWeight: "800", textDecorationLine: "underline" }}>Editar</Text>
          </Pressable>
          <View style={{ flex: 1 }}>
            <Text style={{ color: c.texto, fontSize: 17.5, fontWeight: "900" }}>{t.nombre || "Sin nombre"}</Text>
            {edad !== null || t.nacimiento ? (
              <Text style={{ color: c.suave, fontSize: 13.5 }}>
                {edad !== null ? `${edad} años` : ""}
                {edad !== null && t.nacimiento ? " · " : ""}
                {t.nacimiento ? textoDeFecha(t.nacimiento) : ""}
              </Text>
            ) : null}
            {t.documento ? <Text style={{ color: c.suave, fontSize: 13.5 }}>DNI {t.documento}</Text> : null}
            <Pressable accessibilityLabel="Editar datos personales" accessibilityRole="button" onPress={() => editarSeccion(0)} style={{ alignSelf: "flex-start", justifyContent: "center", minHeight: 38 }}>
              <Text style={{ color: c.dorado, fontSize: 13.5, fontWeight: "800" }}>Editar datos personales</Text>
            </Pressable>
          </View>
        </View>

        {t.alergias ? (
          <Pressable
            accessibilityLabel={`Alergias: ${t.alergias}. Tocá para editar`}
            accessibilityRole="button"
            onPress={() => editarSeccion(1)}
            style={{ backgroundColor: c.peligroFondo, borderColor: c.peligro, borderRadius: 12, borderWidth: 1, marginBottom: 9, paddingHorizontal: 12, paddingVertical: 8 }}
          >
            <View style={{ alignItems: "center", flexDirection: "row", justifyContent: "space-between" }}>
              <Text style={{ color: c.peligro, fontSize: 10.5, fontWeight: "900", letterSpacing: 1 }}>ALERGIAS</Text>
              <Text style={{ color: c.peligro, fontSize: 12.5, fontWeight: "800" }}>Editar</Text>
            </View>
            <Text style={{ color: c.texto, fontSize: 15.5, fontWeight: "800", lineHeight: 21 }}>{t.alergias}</Text>
          </Pressable>
        ) : null}

        {primero ? (
          <Pressable
            accessibilityLabel={`Llamar a ${primero.nombre || "este contacto"}`}
            accessibilityRole="button"
            onPress={() => llamar(primero.telefono)}
            style={{ alignItems: "center", borderColor: c.dorado, borderRadius: 12, borderWidth: 1.5, justifyContent: "center", marginBottom: 10, minHeight: 42, paddingHorizontal: 12 }}
          >
            <Text style={{ color: c.dorado, fontSize: 14, fontWeight: "800" }}>
              {`Llamar a ${primero.nombre || "este contacto"}${primero.parentesco ? ` (${primero.parentesco})` : ""}`}
            </Text>
          </Pressable>
        ) : null}

        {filas.map((fila, i) => (
          <View key={`fila-${i}`} style={{ flexDirection: "row", gap: 8, marginBottom: 8 }}>
            {fila}
            {Array.from({ length: 3 - fila.length }).map((_, k) => (
              <View key={`vacio-${k}`} style={{ flex: 1 }} />
            ))}
          </View>
        ))}

        <Text style={{ color: c.tenue, fontSize: 11.5, lineHeight: 17, marginTop: 2, textAlign: "center" }}>
          {t.actualizada ? `Actualizada el ${fechaLarga(t.actualizada)}. ` : ""}Esta tarjeta está solo en este teléfono: no se envía a ningún servidor.
        </Text>
        <View style={{ gap: 10, marginTop: 12 }}>
          {boton("Editar mis datos", empezarEdicion, { principal: true })}
          {boton("Borrar la tarjeta", confirmarBorrado, { peligro: true })}
        </View>
      </View>
    );
  }

'''

# ---- 5) el scroll vuelve arriba al abrir o cerrar una seccion ----
KEY_A = 'key={modo === "editar" ? `paso-${paso}` : "ver"}'
KEY_B = 'key={modo === "editar" ? `paso-${paso}` : `ver-${seccion ?? "inicio"}`}'

# ---- 6) el atras de Android cierra la seccion abierta (y si no hay ninguna, cierra la tarjeta) ----
ATRAS_A = 'onRequestClose={() => (modo === "editar" ? (paso > 0 && !soloUno ? irAPaso(paso - 1) : void cancelarEdicion()) : onCerrar())}'
ATRAS_B = 'onRequestClose={() => (modo === "editar" ? (paso > 0 && !soloUno ? irAPaso(paso - 1) : void cancelarEdicion()) : seccion ? setSeccion(null) : onCerrar())}'


def region_vieja(base):
    i = base.index('    return (\n      <View>\n        <View style={{ alignItems: "center", flexDirection: "row", gap: 14, marginBottom: 14 }}>\n')
    j = base.index('  // ---- MODO EDITAR ----\n')
    return base[i:j]


def filas(base_texto=None):
    f = []
    f.append((TSP, 'iconos 3D y tipo de seccion', CONST_A, CONST_B))
    f.append((TSP, 'estado: seccion abierta', ESTADO_A, ESTADO_B))
    f.append((TSP, 'al abrir: pantalla principal', EFECTO_A, EFECTO_B))
    f.append((TSP, 'vista: resumen con mosaicos', region_vieja(base_texto), VISTA_NUEVA))
    f.append((TSP, 'scroll: clave por seccion', KEY_A, KEY_B))
    f.append((TSP, 'atras de Android: cierra la seccion', ATRAS_A, ATRAS_B))
    return f


if __name__ == '__main__':
    base = open(BASE, encoding='utf-8').read().replace('\r\n', '\n')
    rows = filas(base)
    nuevo = base
    for (_a, rot, viejo, new) in rows:
        assert base.count(viejo) == 1, (rot, base.count(viejo))
        nuevo = nuevo.replace(viejo, new)
    open(SALIDA, 'w', encoding='utf-8', newline='').write(nuevo)
    print('base', len(base), 'nuevo', len(nuevo))
    SUF = '.bak-24dic2026-aspecto'
    g.generar('aplicar-aspecto-tarjeta-app.ps1', rows, SUF, TSP, 'const [seccion, setSeccion] = useState<ClaveSeccion | null>(null);',
              'LISTO: la app compila bien. La tarjeta de salud ahora es un resumen corto con mosaicos de iconos 3D: cada seccion se abre al tocarla (sale en la PROXIMA build, Android e iPhone).',
              'quinto cambio de la tarjeta de salud: resumen corto con mosaicos de iconos 3D que abren cada seccion.')
    ps1 = open(R + 'aplicar-aspecto-tarjeta-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
    psq = g.psq
    # 1) guarda de requisito (cambio 4) justo despues de la de "ya aplicado"
    marca = "Avi \"Esto ya estaba aplicado en la app. No toco nada.\"; return }\n"
    assert ps1.count(marca) == 1
    req = ("if ((Contar (Leer (Join-Path $raiz \"" + TSP + "\")).texto 'const [soloUno, setSoloUno] = useState(false);') -eq 0) "
           "{ Mal \"Falta aplicar primero aplicar-editar-seccion-app.ps1. No toco nada.\"; return }\n")
    ps1 = ps1.replace(marca, marca + req, 1)
    # 2) los 6 iconos nuevos: se bajan con huella verificada
    filas_d = ',\n'.join("    @(%s, %s, %s)" % (psq('https://raw.githubusercontent.com/bickluciano-boop/Murray/%s/scripts/app/assets/salud-%s.png' % (COMMIT_ICONOS, n)),
                                                psq('assets\\salud-%s.png' % n), psq(SHA_ICONOS[n])) for n in ICONOS)
    assert ps1.count('$descargas = @()\n') == 1
    ps1 = ps1.replace('$descargas = @()\n', '$descargas = @(\n' + filas_d + '\n)\n', 1)
    # 3) si la revision de tipos falla tambien se sacan los iconos nuevos, y se borran los respaldos para poder volver a correr
    viejo = 'if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-24dic2026-aspecto") -Destination $ruta -Force } }'
    assert ps1.count(viejo) == 1, ps1.count(viejo)
    ps1 = ps1.replace(viejo, 'if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-24dic2026-aspecto") -Destination $ruta -Force } elseif (Test-Path $ruta) { Remove-Item -LiteralPath $ruta -Force } }')
    msg = 'Mal "Restaurado. Mandame esta pantalla."'
    assert ps1.count(msg) == 2, ps1.count(msg)
    ps1 = ps1.replace(msg, 'foreach ($t in $respaldados) { Remove-Item -LiteralPath ((Join-Path $raiz $t) + ".bak-24dic2026-aspecto") -Force -ErrorAction SilentlyContinue }\n' + msg)
    ps1 = ps1.replace('# Cambia archivos de src\\ (respaldo', '# Baja 6 iconos 3D a assets\\salud-*.png (huella verificada). Cambia archivos de src\\ (respaldo', 1)
    open(R + 'aplicar-aspecto-tarjeta-app.ps1', 'w', encoding='utf-8-sig', newline='').write(ps1.replace('\n', '\r\n'))
    print('instalador con descargas ok', len(ps1))
