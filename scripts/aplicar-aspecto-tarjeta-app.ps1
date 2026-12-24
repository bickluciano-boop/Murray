# aplicar-aspecto-tarjeta-app.ps1 - App (PROXIMA build, Android e iPhone): quinto cambio de la tarjeta de salud: resumen corto con mosaicos de iconos 3D que abren cada seccion.
# Baja 6 iconos 3D a assets\salud-*.png (huella verificada). Cambia archivos de src\ (respaldo .bak-24dic2026-aspecto en cada uno). Va en la carpeta de la APP. Si una frase no coincide, no toca nada.
$ErrorActionPreference = "Continue"
function Ok($t)  { Write-Host ("OK    " + $t) -ForegroundColor Green }
function Mal($t) { Write-Host ("MAL   " + $t) -ForegroundColor Red }
function Avi($t) { Write-Host ("AVISO " + $t) -ForegroundColor Yellow }
$raiz = (Get-Location).Path
function Contar([string]$donde, [string]$que) {
    if ([string]::IsNullOrEmpty($que)) { return 0 }
    $n = 0; $i = 0
    while ($true) { $i = $donde.IndexOf($que, $i, [System.StringComparison]::Ordinal); if ($i -lt 0) { break }; $n = $n + 1; $i = $i + $que.Length }
    return $n
}
function Leer([string]$ruta) {
    $bytes = [System.IO.File]::ReadAllBytes($ruta)
    $bom = ($bytes.Length -ge 3 -and $bytes[0] -eq 0xEF -and $bytes[1] -eq 0xBB -and $bytes[2] -eq 0xBF)
    $texto = [System.IO.File]::ReadAllText($ruta, [System.Text.Encoding]::UTF8)
    return @{ texto = $texto; bom = $bom; crlf = $texto.Contains("`r`n") }
}
function Ajustar([string]$t, [bool]$crlf) { $x = ($t -replace "`r`n", "`n"); if ($crlf) { $x = $x -replace "`n", "`r`n" }; return $x }
function Sha([string]$ruta) { return (Get-FileHash -Algorithm SHA256 -LiteralPath $ruta).Hash.ToLower() }

if (-not (Test-Path (Join-Path $raiz "app.json")) -or (Test-Path (Join-Path $raiz "wrangler.toml"))) { Mal "Abri PowerShell en la carpeta de la APP (la que tiene app.json), no la del panel."; return }
Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "src\TarjetaSaludPantalla.tsx"))) { Mal "No encuentro src\TarjetaSaludPantalla.tsx en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "src\TarjetaSaludPantalla.tsx")).texto 'const [seccion, setSeccion] = useState<ClaveSeccion | null>(null);') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
if ((Contar (Leer (Join-Path $raiz "src\TarjetaSaludPantalla.tsx")).texto 'const [soloUno, setSoloUno] = useState(false);') -eq 0) { Mal "Falta aplicar primero aplicar-editar-seccion-app.ps1. No toco nada."; return }
$cambios = @(
    @('src\TarjetaSaludPantalla.tsx', 'iconos 3D y tipo de seccion', 'const ATAJOS_ALERGIAS = [', '// Iconos 3D de las secciones de la tarjeta (se bajan con el instalador a assets\salud-*.png).
const ICONOS_SALUD = {
  medicamentos: require("../assets/salud-medicamentos.png"),
  condiciones: require("../assets/salud-condiciones.png"),
  cobertura: require("../assets/salud-cobertura.png"),
  medico: require("../assets/salud-medico.png"),
  avisar: require("../assets/salud-avisar.png"),
  otros: require("../assets/salud-otros.png"),
};
type ClaveSeccion = keyof typeof ICONOS_SALUD;

const ATAJOS_ALERGIAS = ['),
    @('src\TarjetaSaludPantalla.tsx', 'estado: seccion abierta', '  const [soloUno, setSoloUno] = useState(false);
', '  const [soloUno, setSoloUno] = useState(false);
  // Seccion abierta en la vista de la tarjeta (null = la pantalla principal con los mosaicos).
  const [seccion, setSeccion] = useState<ClaveSeccion | null>(null);
'),
    @('src\TarjetaSaludPantalla.tsx', 'al abrir: pantalla principal', '    setMeds(null);
    setModo("ver");
', '    setMeds(null);
    setSeccion(null);
    setModo("ver");
'),
    @('src\TarjetaSaludPantalla.tsx', 'vista: resumen con mosaicos', '    return (
      <View>
        <View style={{ alignItems: "center", flexDirection: "row", gap: 14, marginBottom: 14 }}>
          <Pressable
            accessibilityLabel={sangre ? `Grupo sanguíneo ${sangre}. Tocá para editar` : "Grupo sanguíneo sin cargar. Tocá para editar"}
            accessibilityRole="button"
            onPress={() => editarSeccion(1)}
            style={{ alignItems: "center", backgroundColor: sangre ? c.sangre : c.borde, borderRadius: 18, justifyContent: "center", minWidth: 92, paddingHorizontal: 10, paddingVertical: 14 }}
          >
            <Text style={{ color: sangre ? "#FFFFFF" : c.tenue, fontSize: sangre && sangre.length > 3 ? 22 : 34, fontWeight: "900" }}>{sangre || "—"}</Text>
            <Text style={{ color: sangre ? "#FFFFFF" : c.tenue, fontSize: 11.5, fontWeight: "800" }}>SANGRE</Text>
            <Text style={{ color: sangre ? "#FFFFFF" : c.tenue, fontSize: 11.5, fontWeight: "800", textDecorationLine: "underline" }}>Editar</Text>
          </Pressable>
          <View style={{ flex: 1 }}>
            <Text style={{ color: c.texto, fontSize: 22, fontWeight: "900" }}>{t.nombre || "Sin nombre"}</Text>
            {edad !== null || t.nacimiento ? (
              <Text style={{ color: c.suave, fontSize: 15.5 }}>
                {edad !== null ? `${edad} años` : ""}
                {edad !== null && t.nacimiento ? " · " : ""}
                {t.nacimiento ? textoDeFecha(t.nacimiento) : ""}
              </Text>
            ) : null}
            {t.documento ? <Text style={{ color: c.suave, fontSize: 15.5 }}>DNI {t.documento}</Text> : null}
            <Pressable accessibilityLabel="Editar datos personales" accessibilityRole="button" onPress={() => editarSeccion(0)} style={{ alignSelf: "flex-start", justifyContent: "center", minHeight: 40 }}>
              <Text style={{ color: c.dorado, fontSize: 14.5, fontWeight: "800" }}>Editar datos personales</Text>
            </Pressable>
          </View>
        </View>

        {t.alergias ? bloque("Alergias", <Text style={{ color: c.texto, fontSize: 17, fontWeight: "700", lineHeight: 24 }}>{t.alergias}</Text>, true, () => editarSeccion(1)) : null}
        {t.condiciones ? bloque("Condiciones médicas", <Text style={{ color: c.texto, fontSize: 16.5, lineHeight: 24 }}>{t.condiciones}</Text>, false, () => editarSeccion(2)) : null}

        {bloque(
          "Medicamentos",
          <>
            {meds === null ? <ActivityIndicator color={c.dorado} style={{ alignSelf: "flex-start" }} /> : null}
            {meds && meds.items.length === 0 && !t.otrosMedicamentos ? (
              <Text style={{ color: c.tenue, fontSize: 15, lineHeight: 22 }}>No hay medicamentos cargados. Se cargan en Medicamentos y aparecen aquí.</Text>
            ) : null}
            {meds?.items.map((m) => (
              <Text key={m.nombre} style={{ color: c.texto, fontSize: 16.5, lineHeight: 24 }}>
                • {m.nombre}
                {m.horas.length ? <Text style={{ color: c.suave }}>{`  (${m.horas.join(", ")} h)`}</Text> : null}
              </Text>
            ))}
            {t.otrosMedicamentos ? dato("Otros", t.otrosMedicamentos) : null}
            {meds?.desdeCopia && meds.copiadaEn ? (
              <Text style={{ color: c.tenue, fontSize: 12.5 }}>Sin conexión: lista guardada el {fechaLarga(meds.copiadaEn)}.</Text>
            ) : null}
          </>,
          false,
          () => editarSeccion(3),
        )}

        {t.obraSocial || t.plan || t.afiliado || t.telefonoObraSocial || t.credencialFrente || t.credencialDorso
          ? bloque(
              "Cobertura de salud",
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
              </>,
              false,
              () => editarSeccion(4),
            )
          : null}

        {t.medico || t.telefonoMedico
          ? bloque(
              "Médico de cabecera",
              <>
                {dato("Nombre", t.medico)}
                {dato("Teléfono", t.telefonoMedico)}
                {t.telefonoMedico ? boton("Llamar al médico", () => llamar(t.telefonoMedico)) : null}
              </>,
              false,
              () => editarSeccion(4),
            )
          : null}

        {contactos.length
          ? bloque(
              "Avisar a",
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
              </>,
              false,
              () => editarSeccion(5),
            )
          : null}

        {t.donante || t.cirugias || t.instrucciones
          ? bloque(
              "Otros datos",
              <>
                {t.donante ? dato("Donante de órganos", t.donante === "si" ? "Sí" : t.donante === "no" ? "No" : "No sé") : null}
                {dato("Cirugías o implantes", t.cirugias)}
                {dato("Instrucciones importantes", t.instrucciones)}
              </>,
              false,
              () => editarSeccion(6),
            )
          : null}

        <Text style={{ color: c.tenue, fontSize: 12.5, lineHeight: 18, marginTop: 4, textAlign: "center" }}>
          {t.actualizada ? `Actualizada el ${fechaLarga(t.actualizada)}. ` : ""}Esta tarjeta está solo en este teléfono: no se envía a ningún servidor.
        </Text>
        <View style={{ gap: 10, marginTop: 14 }}>
          {boton("Editar mis datos", empezarEdicion, { principal: true })}
          {boton("Borrar la tarjeta", confirmarBorrado, { peligro: true })}
        </View>
      </View>
    );
  }

', '    // ---- Resumen corto con mosaicos: cada seccion se abre al tocarla ----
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

'),
    @('src\TarjetaSaludPantalla.tsx', 'scroll: clave por seccion', 'key={modo === "editar" ? `paso-${paso}` : "ver"}', 'key={modo === "editar" ? `paso-${paso}` : `ver-${seccion ?? "inicio"}`}'),
    @('src\TarjetaSaludPantalla.tsx', 'atras de Android: cierra la seccion', 'onRequestClose={() => (modo === "editar" ? (paso > 0 && !soloUno ? irAPaso(paso - 1) : void cancelarEdicion()) : onCerrar())}', 'onRequestClose={() => (modo === "editar" ? (paso > 0 && !soloUno ? irAPaso(paso - 1) : void cancelarEdicion()) : seccion ? setSeccion(null) : onCerrar())}')
)
$descargas = @(
    @('https://raw.githubusercontent.com/bickluciano-boop/Murray/9e76e39cb1754a94327f3d7a9848f414f1ddcea7/scripts/app/assets/salud-medicamentos.png', 'assets\salud-medicamentos.png', '27fb751eaaee3c9617290d68105ef1808d39891ba6bd9582bab4aac9902752f9'),
    @('https://raw.githubusercontent.com/bickluciano-boop/Murray/9e76e39cb1754a94327f3d7a9848f414f1ddcea7/scripts/app/assets/salud-condiciones.png', 'assets\salud-condiciones.png', 'f8e3cac71b71c4815f28b19739e2613d4019287ef8b2ed3f2f1579355bf3bf48'),
    @('https://raw.githubusercontent.com/bickluciano-boop/Murray/9e76e39cb1754a94327f3d7a9848f414f1ddcea7/scripts/app/assets/salud-cobertura.png', 'assets\salud-cobertura.png', 'be2df3e3830556343f89b34d5097e1572dd1668b9f9b9d727191ab3eaa08988c'),
    @('https://raw.githubusercontent.com/bickluciano-boop/Murray/9e76e39cb1754a94327f3d7a9848f414f1ddcea7/scripts/app/assets/salud-medico.png', 'assets\salud-medico.png', '0af95b00bc3005985499bf8f72b4249f57a1cbe6c8a6d526d7f741f4019a68fc'),
    @('https://raw.githubusercontent.com/bickluciano-boop/Murray/9e76e39cb1754a94327f3d7a9848f414f1ddcea7/scripts/app/assets/salud-avisar.png', 'assets\salud-avisar.png', 'c8579acb8dfee42f308c1fe2e6d3a7d0e4a97dbabb4ea5517f200f60826a6465'),
    @('https://raw.githubusercontent.com/bickluciano-boop/Murray/9e76e39cb1754a94327f3d7a9848f414f1ddcea7/scripts/app/assets/salud-otros.png', 'assets\salud-otros.png', '5f5eb313398d3b8b0557490658aa9e299a0215a1bddc3a3bd19d34df291c851e')
)

# --- Revisar que todas las anclas esten exactamente una vez, en todos los archivos ---
$archivos = @{}
foreach ($c in $cambios) {
    $ruta = Join-Path $raiz $c[0]
    if (-not (Test-Path $ruta)) { Mal ("No encuentro " + $c[0]); return }
    if (-not $archivos.ContainsKey($c[0])) { $archivos[$c[0]] = Leer $ruta }
}
$ok = $true
foreach ($c in $cambios) {
    $f = $archivos[$c[0]]
    $ancla = Ajustar $c[2] $f.crlf
    $cuantos = Contar $f.texto $ancla
    if ($cuantos -eq 1) { Ok ($c[0] + ": " + $c[1] + ": 1") } else { Mal ($c[0] + ": " + $c[1] + ": " + $cuantos + " (esperaba 1)"); $ok = $false }
}
if (-not $ok) { Mal "Alguna ancla no coincide. No toco nada. Mandame esta pantalla."; return }

# --- Descargar archivos nuevos y verificar que llegaron completos ---
foreach ($d in $descargas) {
    $tmp = (Join-Path $raiz $d[1]) + ".descarga"
    try { Invoke-WebRequest -UseBasicParsing $d[0] -OutFile $tmp } catch { }
    if (-not (Test-Path $tmp) -or (Sha $tmp) -ne $d[2]) {
        foreach ($x in $descargas) { $y = (Join-Path $raiz $x[1]) + ".descarga"; if (Test-Path $y) { Remove-Item -LiteralPath $y -Force } }
        Mal ("No se pudo descargar bien " + $d[1] + ". No toque nada."); return
    }
    Ok ("Descargado y verificado: " + $d[1])
}

# --- Respaldos ---
$tocados = @($archivos.Keys) + @($descargas | ForEach-Object { $_[1] })
foreach ($t in $tocados) {
    $ruta = Join-Path $raiz $t
    if (Test-Path ($ruta + ".bak-24dic2026-aspecto")) { Mal ("Ya existe " + $t + ".bak-24dic2026-aspecto. No toco nada."); foreach ($x in $descargas) { $y = (Join-Path $raiz $x[1]) + ".descarga"; if (Test-Path $y) { Remove-Item -LiteralPath $y -Force } }; return }
}
$respaldados = @()
foreach ($t in $tocados) {
    $ruta = Join-Path $raiz $t
    if (Test-Path $ruta) { Copy-Item -LiteralPath $ruta -Destination ($ruta + ".bak-24dic2026-aspecto"); $respaldados += $t }
}
Ok ("Respaldos creados (.bak-24dic2026-aspecto): " + ($respaldados -join ", "))

# --- Aplicar ---
$esperado = @{}
foreach ($k in $archivos.Keys) { $esperado[$k] = $archivos[$k].texto.Length }
$nuevos = @{}
foreach ($k in $archivos.Keys) { $nuevos[$k] = $archivos[$k].texto }
foreach ($c in $cambios) {
    $f = $archivos[$c[0]]
    $ancla = Ajustar $c[2] $f.crlf; $reemplazo = Ajustar $c[3] $f.crlf
    $nuevos[$c[0]] = $nuevos[$c[0]].Replace($ancla, $reemplazo)
    $esperado[$c[0]] = $esperado[$c[0]] + ($reemplazo.Length - $ancla.Length)
}
foreach ($k in $archivos.Keys) { [System.IO.File]::WriteAllText((Join-Path $raiz $k), $nuevos[$k], (New-Object System.Text.UTF8Encoding($archivos[$k].bom))) }
foreach ($d in $descargas) { Move-Item -LiteralPath ((Join-Path $raiz $d[1]) + ".descarga") -Destination (Join-Path $raiz $d[1]) -Force }

# --- Verificar ---
$todoBien = $true
function Chk([string]$que, [bool]$cond) { if ($cond) { Ok $que } else { Mal $que; $script:todoBien = $false } }
foreach ($c in $cambios) {
    $v = (Leer (Join-Path $raiz $c[0]))
    Chk ($c[0] + ": " + $c[1] + " aplicado") ((Contar $v.texto (Ajustar $c[3] $v.crlf)) -eq 1)
}
foreach ($k in $archivos.Keys) {
    $largo = (Leer (Join-Path $raiz $k)).texto.Length
    Chk ($k + ": largo " + $largo + " (esperado " + $esperado[$k] + ")") ($largo -eq $esperado[$k])
}
foreach ($d in $descargas) { Chk ($d[1] + ": verificado") ((Sha (Join-Path $raiz $d[1])) -eq $d[2]) }

if (-not $todoBien) {
    Mal "Algo no salio bien. Restauro todo desde los respaldos."
    foreach ($t in $tocados) {
        $ruta = Join-Path $raiz $t
        if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-24dic2026-aspecto") -Destination $ruta -Force }
        elseif (Test-Path $ruta) { Remove-Item -LiteralPath $ruta -Force }
    }
    foreach ($t in $respaldados) { Remove-Item -LiteralPath ((Join-Path $raiz $t) + ".bak-24dic2026-aspecto") -Force -ErrorAction SilentlyContinue }
Mal "Restaurado. Mandame esta pantalla."
    return
}
Write-Host ""
Ok "Archivos listos. Reviso que la app compile (puede tardar un minuto)..."
& npx.cmd tsc --noEmit
if ($LASTEXITCODE -ne 0) {
    Mal "La revision de tipos encontro errores (arriba). Dejo todo como estaba."
    foreach ($t in $tocados) { $ruta = Join-Path $raiz $t; if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-24dic2026-aspecto") -Destination $ruta -Force } elseif (Test-Path $ruta) { Remove-Item -LiteralPath $ruta -Force } }
    foreach ($t in $respaldados) { Remove-Item -LiteralPath ((Join-Path $raiz $t) + ".bak-24dic2026-aspecto") -Force -ErrorAction SilentlyContinue }
Mal "Restaurado. Mandame esta pantalla."
    return
}
Write-Host ""
Ok "LISTO: la app compila bien. La tarjeta de salud ahora es un resumen corto con mosaicos de iconos 3D: cada seccion se abre al tocarla (sale en la PROXIMA build, Android e iPhone)."
Write-Host ""
