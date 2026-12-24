# Genera scripts/aplicar-editar-seccion-app.ps1 (app, PROXIMA build, Android e iPhone).
# Luciano (24/12/2026): cuarto cambio de la tarjeta de salud. Con la tarjeta ya cargada, cada seccion tiene su boton "Editar" (como en Apple Salud).
# Tocarlo abre el formulario DIRECTO en ese paso y solo ese: "Editar · <seccion>" arriba y un unico boton "Guardar" (sin Siguiente / Atras / Revisar).
# El Cancelar de arriba (el unico) descarta, y el atras de Android tambien cancela. "Editar mis datos" sigue haciendo el recorrido completo en pasos.
# Vista: "Editar" en Alergias, Condiciones, Medicamentos, Cobertura, Medico, Avisar a, Otros datos; "Editar datos personales" bajo el nombre; la caja roja de
# SANGRE se toca (lleva al paso de sangre y alergias) y dice "Editar". Las secciones vacias no se muestran en la vista (como antes): se completan con "Editar mis datos".
# NO cambia los datos ni el guardado (mismo borrador, mismo guardar()). Requiere los cambios 2 y 3 (aplicar-pasos-cortos-app.ps1). Toca SOLO src\TarjetaSaludPantalla.tsx.
# Ojo: boton(...) pasa el evento a onPress, por eso editarSeccion es una funcion aparte y empezarEdicion NO recibe parametros.
# Cada ancla tiene que aparecer EXACTAMENTE una vez (el instalador lo comprueba antes de tocar nada). El MENSAJE final NO lleva comillas dobles adentro.
import sys
sys.path.insert(0, '/home/user/Murray/scripts/app')
import generar_textos_src_app as g

R = g.R
TSP = 'src\\TarjetaSaludPantalla.tsx'

ESTADO_A = '  const [paso, setPaso] = useState(0);\n'
ESTADO_B = ('  const [paso, setPaso] = useState(0);\n'
            '  // Cuando se edita UNA sola seccion desde la tarjeta (el boton Editar de cada bloque) se muestra solo ese paso, con Guardar y sin Siguiente ni Atras.\n'
            '  const [soloUno, setSoloUno] = useState(false);\n')

EMPEZAR_A = '    setPaso(0);\n    setModo("editar");\n  }\n'
EMPEZAR_B = ('    setPaso(0);\n    setSoloUno(false);\n    setModo("editar");\n  }\n\n'
             '  // Boton Editar de cada seccion de la tarjeta: abre el formulario directo en ese paso (y solo ese).\n'
             '  function editarSeccion(destino: number) {\n    empezarEdicion();\n    setPaso(destino);\n    setSoloUno(true);\n  }\n')

BLOQUE_A = '  const bloque = (titulo: string, hijos: ReactNode, resaltado = false) => (\n'
BLOQUE_B = '  const bloque = (titulo: string, hijos: ReactNode, resaltado = false, alEditar?: () => void) => (\n'

TITULO_A = '''      <Text accessibilityRole="header" style={{ color: resaltado ? c.peligro : c.dorado, fontSize: 12.5, fontWeight: "900", letterSpacing: 1, textTransform: "uppercase" }}>
        {titulo}
      </Text>
      {hijos}
'''
TITULO_B = '''      {alEditar ? (
        <View style={{ alignItems: "center", flexDirection: "row", gap: 8, justifyContent: "space-between" }}>
          <Text accessibilityRole="header" style={{ color: resaltado ? c.peligro : c.dorado, flex: 1, fontSize: 12.5, fontWeight: "900", letterSpacing: 1, textTransform: "uppercase" }}>
            {titulo}
          </Text>
          <Pressable accessibilityLabel={`Editar ${titulo}`} accessibilityRole="button" onPress={alEditar} style={{ justifyContent: "center", minHeight: 40, paddingHorizontal: 6 }}>
            <Text style={{ color: resaltado ? c.peligro : c.dorado, fontSize: 14.5, fontWeight: "800" }}>Editar</Text>
          </Pressable>
        </View>
      ) : (
        <Text accessibilityRole="header" style={{ color: resaltado ? c.peligro : c.dorado, fontSize: 12.5, fontWeight: "900", letterSpacing: 1, textTransform: "uppercase" }}>
          {titulo}
        </Text>
      )}
      {hijos}
'''

SANGRE_ABRE_A = '''          <View
            accessibilityLabel={sangre ? `Grupo sanguíneo ${sangre}` : "Grupo sanguíneo sin cargar"}
            style={{ alignItems: "center", backgroundColor: sangre ? c.sangre : c.borde, borderRadius: 18, justifyContent: "center", minWidth: 92, paddingHorizontal: 10, paddingVertical: 14 }}
          >
'''
SANGRE_ABRE_B = '''          <Pressable
            accessibilityLabel={sangre ? `Grupo sanguíneo ${sangre}. Tocá para editar` : "Grupo sanguíneo sin cargar. Tocá para editar"}
            accessibilityRole="button"
            onPress={() => editarSeccion(1)}
            style={{ alignItems: "center", backgroundColor: sangre ? c.sangre : c.borde, borderRadius: 18, justifyContent: "center", minWidth: 92, paddingHorizontal: 10, paddingVertical: 14 }}
          >
'''
SANGRE_CIERRA_A = '''            <Text style={{ color: sangre ? "#FFFFFF" : c.tenue, fontSize: 11.5, fontWeight: "800" }}>SANGRE</Text>
          </View>
'''
SANGRE_CIERRA_B = '''            <Text style={{ color: sangre ? "#FFFFFF" : c.tenue, fontSize: 11.5, fontWeight: "800" }}>SANGRE</Text>
            <Text style={{ color: sangre ? "#FFFFFF" : c.tenue, fontSize: 11.5, fontWeight: "800", textDecorationLine: "underline" }}>Editar</Text>
          </Pressable>
'''

DNI_A = '''            {t.documento ? <Text style={{ color: c.suave, fontSize: 15.5 }}>DNI {t.documento}</Text> : null}
          </View>
'''
DNI_B = '''            {t.documento ? <Text style={{ color: c.suave, fontSize: 15.5 }}>DNI {t.documento}</Text> : null}
            <Pressable accessibilityLabel="Editar datos personales" accessibilityRole="button" onPress={() => editarSeccion(0)} style={{ alignSelf: "flex-start", justifyContent: "center", minHeight: 40 }}>
              <Text style={{ color: c.dorado, fontSize: 14.5, fontWeight: "800" }}>Editar datos personales</Text>
            </Pressable>
          </View>
'''

ALERGIAS_A = '{t.alergias}</Text>, true) : null}'
ALERGIAS_B = '{t.alergias}</Text>, true, () => editarSeccion(1)) : null}'
CONDICIONES_A = '{t.condiciones}</Text>) : null}'
CONDICIONES_B = '{t.condiciones}</Text>, false, () => editarSeccion(2)) : null}'

MEDS_A = '''Sin conexión: lista guardada el {fechaLarga(meds.copiadaEn)}.</Text>
            ) : null}
          </>,
        )}
'''
MEDS_B = '''Sin conexión: lista guardada el {fechaLarga(meds.copiadaEn)}.</Text>
            ) : null}
          </>,
          false,
          () => editarSeccion(3),
        )}
'''

COBERTURA_A = '''                    {miniatura(t.credencialDorso, "Credencial, dorso")}
                  </View>
                ) : null}
              </>,
            )
          : null}
'''
COBERTURA_B = '''                    {miniatura(t.credencialDorso, "Credencial, dorso")}
                  </View>
                ) : null}
              </>,
              false,
              () => editarSeccion(4),
            )
          : null}
'''

MEDICO_A = '''                {t.telefonoMedico ? boton("Llamar al médico", () => llamar(t.telefonoMedico)) : null}
              </>,
            )
          : null}
'''
MEDICO_B = '''                {t.telefonoMedico ? boton("Llamar al médico", () => llamar(t.telefonoMedico)) : null}
              </>,
              false,
              () => editarSeccion(4),
            )
          : null}
'''

CONTACTOS_A = '''                        {boton(`Llamar a ${x.nombre || "este contacto"}`, () => llamar(x.telefono))}
                      </View>
                    ) : null}
                  </View>
                ))}
              </>,
            )
          : null}
'''
CONTACTOS_B = '''                        {boton(`Llamar a ${x.nombre || "este contacto"}`, () => llamar(x.telefono))}
                      </View>
                    ) : null}
                  </View>
                ))}
              </>,
              false,
              () => editarSeccion(5),
            )
          : null}
'''

OTROS_A = '''                {dato("Instrucciones importantes", t.instrucciones)}
              </>,
            )
          : null}
'''
OTROS_B = '''                {dato("Instrucciones importantes", t.instrucciones)}
              </>,
              false,
              () => editarSeccion(6),
            )
          : null}
'''

INDICADOR_A = '    const indicador = (\n'
INDICADOR_B = '''    const indicador = soloUno ? (
      <View style={{ marginBottom: 12 }}>
        <Text style={{ color: c.suave, fontSize: 13.5, fontWeight: "800" }}>{`Editar · ${NOMBRES_PASOS[paso]}`}</Text>
      </View>
    ) : (
'''

NAVEGACION_A = '    const navegacion =\n      paso < ULTIMO ? (\n'
NAVEGACION_B = '''    const navegacion =
      soloUno ? (
        <View style={{ gap: 10, marginTop: 6 }}>
          {boton(ocupado ? "Guardando…" : "Guardar", () => void guardar(), { principal: true, deshabilitado: ocupado })}
        </View>
      ) : paso < ULTIMO ? (
'''

ATRAS_A = '(paso > 0 ? irAPaso(paso - 1) : void cancelarEdicion())'
ATRAS_B = '(paso > 0 && !soloUno ? irAPaso(paso - 1) : void cancelarEdicion())'

FILAS = [
    (TSP, 'editar: estado de edicion de una sola seccion', ESTADO_A, ESTADO_B),
    (TSP, 'editar: empezar edicion reinicia y funcion editarSeccion', EMPEZAR_A, EMPEZAR_B),
    (TSP, 'editar: el bloque acepta un boton Editar (parametro)', BLOQUE_A, BLOQUE_B),
    (TSP, 'editar: el titulo del bloque muestra el boton Editar', TITULO_A, TITULO_B),
    (TSP, 'editar: caja de sangre se puede tocar (abre)', SANGRE_ABRE_A, SANGRE_ABRE_B),
    (TSP, 'editar: caja de sangre se puede tocar (cierra y dice Editar)', SANGRE_CIERRA_A, SANGRE_CIERRA_B),
    (TSP, 'editar: Editar datos personales bajo el nombre', DNI_A, DNI_B),
    (TSP, 'editar: Alergias', ALERGIAS_A, ALERGIAS_B),
    (TSP, 'editar: Condiciones medicas', CONDICIONES_A, CONDICIONES_B),
    (TSP, 'editar: Medicamentos', MEDS_A, MEDS_B),
    (TSP, 'editar: Cobertura de salud', COBERTURA_A, COBERTURA_B),
    (TSP, 'editar: Medico de cabecera', MEDICO_A, MEDICO_B),
    (TSP, 'editar: Avisar a (contactos)', CONTACTOS_A, CONTACTOS_B),
    (TSP, 'editar: Otros datos', OTROS_A, OTROS_B),
    (TSP, 'editar: indicador de una sola seccion', INDICADOR_A, INDICADOR_B),
    (TSP, 'editar: una sola seccion solo tiene Guardar', NAVEGACION_A, NAVEGACION_B),
    (TSP, 'editar: el atras de Android cancela si es una sola seccion', ATRAS_A, ATRAS_B),
]

GUARDA_NUEVA = 'const [soloUno, setSoloUno] = useState(false);'

if __name__ == '__main__':
    g.generar('aplicar-editar-seccion-app.ps1', FILAS, '.bak-24dic2026-editar', TSP, GUARDA_NUEVA,
              'LISTO: la app compila bien. Con la tarjeta de salud cargada, cada seccion tiene su boton Editar y abre solo esa parte con un unico Guardar (sale en la PROXIMA build, Android e iPhone).',
              'tarjeta de salud, cuarto cambio: boton Editar en cada seccion de la tarjeta cargada (abre solo esa parte, con un unico Guardar).')
    # el instalador exige el cambio 3: se agrega la guarda de requisito justo despues de la de "ya aplicado"
    ps1 = open(R + 'aplicar-editar-seccion-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
    marca = "Avi \"Esto ya estaba aplicado en la app. No toco nada.\"; return }\n"
    assert ps1.count(marca) == 1
    req = ("if ((Contar (Leer (Join-Path $raiz \"" + TSP + "\")).texto 'const [paso, setPaso] = useState(0);') -eq 0) "
           "{ Mal \"Falta aplicar primero aplicar-pasos-cortos-app.ps1. No toco nada.\"; return }\n")
    ps1 = ps1.replace(marca, marca + req, 1)
    open(R + 'aplicar-editar-seccion-app.ps1', 'w', encoding='utf-8-sig', newline='').write(ps1.replace('\n', '\r\n'))
    # prueba: anclajes sobre el resultado REAL de los cambios 1, 2 y 3
    base = open('/tmp/claude-0/s/092372379761/scratchpad/pasos-nuevo.tsx', encoding='utf-8').read()
    for a, n, v, nv in FILAS:
        assert base.count(v) == 1, (n, base.count(v))
    out = base
    for a, n, v, nv in FILAS:
        out = out.replace(v, nv)
    assert out.count(GUARDA_NUEVA) == 1
    open('/tmp/claude-0/s/092372379761/scratchpad/editar-nuevo.tsx', 'w', encoding='utf-8', newline='').write(out)
    print('anclajes ok (%d); resultado en scratchpad' % len(FILAS))
