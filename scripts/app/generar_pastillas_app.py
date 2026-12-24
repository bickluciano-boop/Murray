# Genera scripts/aplicar-pastillas-app.ps1 (app, PROXIMA build, Android e iPhone).
# Luciano (24/12/2026): "que te deje elegir el tipo de formato de pastilla y color que ayuda a la persona mayor a organizarse mejor. Si es redonda, rectangular, ovalada...".
# Cambio 6: en el modulo Medicamentos (FamiliaPantalla.tsx) cada medicamento puede tener FORMA (8), COLOR (8) y DOSIS (texto opcional). Se eligen al agregar o editar,
# se dibujan en la lista "Mis medicamentos" y en las tomas de HOY, y se guardan SOLO en este telefono (src\Pastilla.tsx, AsyncStorage), con el id del medicamento.
# NO cambia el servidor, ni el panel, ni lo que se manda al guardar (saveRemedio recibe exactamente lo mismo de antes). Archivo nuevo: src\Pastilla.tsx (se baja con huella).
# Todas las anclas estan dentro del modulo Medicamentos, tal cual lo pego Luciano (base: archivos/FamiliaRemedios-base.txt, lineas 392 a 932 de su archivo real).
import sys, hashlib
sys.path.insert(0, '/home/user/Murray/scripts/app')
import generar_textos_src_app as g

R = g.R
F = 'src\\FamiliaPantalla.tsx'
BASE = R + 'app/archivos/FamiliaRemedios-base.txt'

# ---- 1) importar el modulo nuevo (antes de las constantes de Remedios) ----
IMP_A = 'const DIAS_REMEDIO = ["dom", "lun", "mar", "mié", "jue", "vie", "sáb"];\n'
IMP_B = ('// Forma, color y dosis de cada medicamento: se guardan solo en este telefono (src\\Pastilla.tsx).\n'
         'import { COLORES_PASTILLA, FORMAS_PASTILLA, guardarPastilla, hayPastilla, Pastilla, quitarPastilla, usePastillas, type ColorPastilla, type FormaPastilla } from "./Pastilla";\n'
         + IMP_A)

# ---- 2) el borrador lleva forma, color y dosis ----
TIPO_A = 'type BorradorRemedio = { id: string | null; nombre: string; horas: string[]; frecuencia: FrecuenciaRemedio; dias: number[]; diaMes: number; hora: string };\n'
TIPO_B = 'type BorradorRemedio = { id: string | null; nombre: string; horas: string[]; frecuencia: FrecuenciaRemedio; dias: number[]; diaMes: number; hora: string; forma: FormaPastilla | null; color: ColorPastilla | null; dosis: string };\n'

# ---- 3) lo guardado en el telefono (antes del primer return condicional, para no romper el orden de los hooks) ----
# El ancla arranca en la firma de TarjetaRemedios: es la unica manera de que sea unica en TODO el archivo real
# (la linea de "aviso" + "cargar" se repite en otros componentes de FamiliaPantalla.tsx; lo mostro su corrida real).
_BASE = open(BASE, encoding="utf-8").read()
_FIRMA = [l for l in _BASE.split("\n") if l.startswith("function TarjetaRemedios(")]
assert len(_FIRMA) == 1
HOOK_A = _FIRMA[0] + '\n  const sp = estilosPermisos(P);\n'
HOOK_B = (_FIRMA[0] + '\n  const sp = estilosPermisos(P);\n'
          '  const { mapa: pastillas, recargar: recargarPastillas } = usePastillas();\n')

# ---- 4) nuevo / editar / agregar otro con este horario ----
NUEVO_A = 'setBorrador({ id: null, nombre: "", horas: [], frecuencia: "diaria", dias: TODOS_LOS_DIAS, diaMes: 1, hora: "08:00" });'
NUEVO_B = 'setBorrador({ id: null, nombre: "", horas: [], frecuencia: "diaria", dias: TODOS_LOS_DIAS, diaMes: 1, hora: "08:00", forma: null, color: null, dosis: "" });'
EDITAR_A = 'setBorrador({ id: it.id, nombre: it.nombre, horas: it.horas, frecuencia: frecuenciaDe(it), dias: it.dias.length ? it.dias : TODOS_LOS_DIAS, diaMes: it.diaMes ?? 1, hora: it.horas[0] ?? "08:00" });'
EDITAR_B = ('setBorrador({ id: it.id, nombre: it.nombre, horas: it.horas, frecuencia: frecuenciaDe(it), dias: it.dias.length ? it.dias : TODOS_LOS_DIAS, diaMes: it.diaMes ?? 1, hora: it.horas[0] ?? "08:00", '
            'forma: pastillas[it.id]?.forma ?? null, color: pastillas[it.id]?.color ?? null, dosis: pastillas[it.id]?.dosis ?? "" });')
OTRO_A = 'setBorrador({ id: null, nombre: "", horas: it.horas, frecuencia: frecuenciaDe(it), dias: it.dias.length ? it.dias : TODOS_LOS_DIAS, diaMes: it.diaMes ?? 1, hora: it.horas[0] ?? "08:00" });'
OTRO_B = ('setBorrador({ id: null, nombre: "", horas: it.horas, frecuencia: frecuenciaDe(it), dias: it.dias.length ? it.dias : TODOS_LOS_DIAS, diaMes: it.diaMes ?? 1, hora: it.horas[0] ?? "08:00", '
          'forma: null, color: null, dosis: "" });')

# ---- 5) guardar: lo que se manda al servidor NO cambia; despues se guarda forma, color y dosis en el telefono ----
GUARDAR_A = '''    void correr("guardar", async () => {
      await saveRemedio(enrollment, datos);
      setBorrador(null);
    });
'''
GUARDAR_B = '''    const idPrevio = borrador.id;
    const idsAntes = actual.items.map((x) => x.id);
    const aspecto = { forma: borrador.forma, color: borrador.color, dosis: borrador.dosis.trim() };
    void correr("guardar", async () => {
      await saveRemedio(enrollment, datos);
      // La forma, el color y la dosis quedan solo en este telefono, con el id del medicamento (si es nuevo, se busca el id que le dio el servidor).
      // Si esto falla, el medicamento ya esta guardado: no se muestra error para que no lo carguen dos veces.
      try {
        if (idPrevio || aspecto.forma || aspecto.color || aspecto.dosis) {
          let idPastilla: string | null = idPrevio;
          if (!idPastilla) {
            const despues = await fetchRemedios(enrollment);
            idPastilla = despues.items.find((x) => !idsAntes.includes(x.id) && x.nombre === nombre)?.id ?? null;
          }
          if (idPastilla) await guardarPastilla(idPastilla, aspecto);
          await recargarPastillas();
        }
      } catch {
        // sin forma ni color: el medicamento esta bien igual
      }
      setBorrador(null);
    });
'''

# ---- 6) borrar tambien borra lo guardado en el telefono ----
BORRAR_A = 'onPress: () => void correr(`borrar-${it.id}`, () => deleteRemedio(enrollment, it.id)) },'
BORRAR_B = ('onPress: () =>\n'
            '          void correr(`borrar-${it.id}`, async () => {\n'
            '            await deleteRemedio(enrollment, it.id);\n'
            '            await quitarPastilla(it.id).catch(() => undefined);\n'
            '            await recargarPastillas();\n'
            '          }),\n'
            '      },')

# ---- 7) lista "Mis medicamentos": la pastilla a la izquierda y la dosis delante del horario ----
LISTA_A = '''            <View style={sp.fila}>
              <View style={{ flex: 1, minWidth: 0 }}>
                <Text maxFontSizeMultiplier={TOPE_LETRA} style={sp.titulo}>{it.nombre}</Text>
                <Text maxFontSizeMultiplier={TOPE_LETRA} style={sp.detalle}>{`${it.horas.join(" · ")} · ${textoFrecuenciaRemedio(it)}`}</Text>
'''
LISTA_B = '''            <View style={sp.fila}>
              <Pastilla forma={pastillas[it.id]?.forma ?? null} color={pastillas[it.id]?.color ?? null} tamano={46} fondo={P.campo} />
              <View style={{ flex: 1, minWidth: 0 }}>
                <Text maxFontSizeMultiplier={TOPE_LETRA} style={sp.titulo}>{it.nombre}</Text>
                <Text maxFontSizeMultiplier={TOPE_LETRA} style={sp.detalle}>{`${pastillas[it.id]?.dosis ? `${pastillas[it.id]?.dosis} · ` : ""}${it.horas.join(" · ")} · ${textoFrecuenciaRemedio(it)}`}</Text>
'''

# ---- 8) tomas de HOY: una pastilla chica y la dosis junto al nombre ----
HOY_A = '''                      <Text maxFontSizeMultiplier={TOPE_LETRA} style={{ color: P.texto, fontSize: 14.5, fontWeight: "800", width: 54 }}>{t === delaHora[0] ? t.hhmm : ""}</Text>
                      <Text maxFontSizeMultiplier={TOPE_LETRA} numberOfLines={1} style={{ color: P.textoClaro, flex: 1, fontSize: 14 }}>{t.nombre}</Text>
'''
HOY_B = '''                      <Text maxFontSizeMultiplier={TOPE_LETRA} style={{ color: P.texto, fontSize: 14.5, fontWeight: "800", width: 54 }}>{t === delaHora[0] ? t.hhmm : ""}</Text>
                      <View style={{ height: 26, width: 26 }}>{hayPastilla(pastillas[t.itemId]) ? <Pastilla forma={pastillas[t.itemId]?.forma ?? null} color={pastillas[t.itemId]?.color ?? null} tamano={26} /> : null}</View>
                      <Text maxFontSizeMultiplier={TOPE_LETRA} numberOfLines={1} style={{ color: P.textoClaro, flex: 1, fontSize: 14 }}>{pastillas[t.itemId]?.dosis ? `${t.nombre} · ${pastillas[t.itemId]?.dosis}` : t.nombre}</Text>
'''

# ---- 9) el formulario: dosis, forma y color (antes de las horas) ----
FORM_A = '            <Text maxFontSizeMultiplier={TOPE_LETRA} style={sp.separador}>HORAS</Text>\n'
FORM_B = '''            <Text maxFontSizeMultiplier={TOPE_LETRA} style={sp.separador}>DOSIS (OPCIONAL)</Text>
            <TextInput
              accessibilityLabel="Dosis del medicamento"
              maxLength={30}
              onChangeText={(texto) => setBorrador({ ...borrador, dosis: texto })}
              placeholder="Por ejemplo: 500 mg"
              placeholderTextColor={P.textoDebil}
              style={{ backgroundColor: P.campo, borderColor: P.borde, borderRadius: 12, borderWidth: 1, color: P.texto, fontSize: 16, paddingHorizontal: 12, paddingVertical: 10 }}
              value={borrador.dosis}
            />
            <Text maxFontSizeMultiplier={TOPE_LETRA} style={sp.separador}>CÓMO ES (OPCIONAL)</Text>
            <Text maxFontSizeMultiplier={TOPE_LETRA} style={sp.nota}>Elegí la forma y el color para reconocerlo rápido. Se guarda solo en este teléfono.</Text>
            <View style={{ flexDirection: "row", flexWrap: "wrap", gap: 8 }}>
              {FORMAS_PASTILLA.map((forma) => {
                const activa = borrador.forma === forma.clave;
                return (
                  <Pressable
                    key={forma.clave}
                    accessibilityLabel={`Forma: ${forma.nombre}`}
                    accessibilityRole="button"
                    accessibilityState={{ selected: activa }}
                    onPress={() => setBorrador({ ...borrador, forma: activa ? null : forma.clave })}
                    style={{ alignItems: "center", backgroundColor: activa ? P.doradoFondo : P.campo, borderColor: activa ? P.doradoBorde : P.borde, borderRadius: 12, borderWidth: activa ? 2 : 1, gap: 2, flexBasis: "22%", flexGrow: 1, paddingHorizontal: 2, paddingVertical: 6 }}
                  >
                    <Pastilla forma={forma.clave} color={borrador.color} tamano={44} />
                    <Text adjustsFontSizeToFit maxFontSizeMultiplier={TOPE_LETRA} minimumFontScale={0.8} numberOfLines={1} style={{ color: activa ? P.doradoTexto : P.textoClaro, fontSize: 12.5, fontWeight: "700", maxWidth: "100%" }}>{forma.nombre}</Text>
                  </Pressable>
                );
              })}
            </View>
            <View style={{ flexDirection: "row", flexWrap: "wrap", gap: 8 }}>
              {COLORES_PASTILLA.map((tono) => {
                const activo = borrador.color === tono.clave;
                return (
                  <Pressable
                    key={tono.clave}
                    accessibilityLabel={`Color: ${tono.nombre}`}
                    accessibilityRole="button"
                    accessibilityState={{ selected: activo }}
                    onPress={() => setBorrador({ ...borrador, color: activo ? null : tono.clave })}
                    style={{ alignItems: "center", borderColor: activo ? P.doradoBorde : "transparent", borderRadius: 14, borderWidth: 3, flexBasis: "22%", flexGrow: 1, height: 52, justifyContent: "center" }}
                  >
                    <View style={{ backgroundColor: tono.relleno, borderColor: tono.borde, borderRadius: 18, borderWidth: 1.5, height: 36, width: 36 }} />
                  </Pressable>
                );
              })}
            </View>
''' + FORM_A

FILAS = [
    (F, 'pastillas: importar el modulo nuevo', IMP_A, IMP_B),
    (F, 'pastillas: el borrador lleva forma, color y dosis', TIPO_A, TIPO_B),
    (F, 'pastillas: lo guardado en el telefono', HOOK_A, HOOK_B),
    (F, 'pastillas: nuevo medicamento', NUEVO_A, NUEVO_B),
    (F, 'pastillas: editar', EDITAR_A, EDITAR_B),
    (F, 'pastillas: agregar otro con este horario', OTRO_A, OTRO_B),
    (F, 'pastillas: guardar en el telefono', GUARDAR_A, GUARDAR_B),
    (F, 'pastillas: borrar', BORRAR_A, BORRAR_B),
    (F, 'pastillas: lista Mis medicamentos', LISTA_A, LISTA_B),
    (F, 'pastillas: tomas de HOY', HOY_A, HOY_B),
    (F, 'pastillas: formulario (dosis, forma y color)', FORM_A, FORM_B),
]

GUARDA_NUEVA = 'const { mapa: pastillas, recargar: recargarPastillas } = usePastillas();'
SUF = '.bak-24dic2026-pastillas'
SALIDA_REGION = '/tmp/claude-0/s/092372379761/scratchpad/pastillas-region.tsx'


def aplicar_a_texto(base):
    nuevo = base
    for (_a, rot, viejo, new) in FILAS:
        assert base.count(viejo) == 1, (rot, base.count(viejo))
        nuevo = nuevo.replace(viejo, new)
    return nuevo


if __name__ == '__main__':
    commit = sys.argv[1] if len(sys.argv) > 1 else None
    base = open(BASE, encoding='utf-8').read()
    nuevo = aplicar_a_texto(base)
    open(SALIDA_REGION, 'w', encoding='utf-8', newline='').write(nuevo)
    print('region base', len(base), 'nueva', len(nuevo))
    if not commit:
        sys.exit(0)
    sha = hashlib.sha256(open(R + 'app/archivos/Pastilla.tsx', 'rb').read()).hexdigest()
    psq = g.psq
    g.generar('aplicar-pastillas-app.ps1', FILAS, SUF, F, GUARDA_NUEVA,
              'LISTO: la app compila bien. En Medicamentos cada uno puede tener forma, color y dosis (se guardan solo en este telefono). Sale en la PROXIMA build, Android e iPhone.',
              'sexto cambio de la tarjeta de salud: forma, color y dosis de cada medicamento (solo en el telefono).')
    ps1 = open(R + 'aplicar-pastillas-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
    # 1) requisito: el modulo Medicamentos (la rueda de horas y los medicamentos por momento del dia)
    marca = "Avi \"Esto ya estaba aplicado en la app. No toco nada.\"; return }\n"
    assert ps1.count(marca) == 1
    req = ("if ((Contar (Leer (Join-Path $raiz \"" + F + "\")).texto 'function TarjetaRemedios') -eq 0) "
           "{ Mal \"No encuentro el modulo Medicamentos (TarjetaRemedios) en este archivo. No toco nada.\"; return }\n")
    ps1 = ps1.replace(marca, marca + req, 1)
    # 2) el archivo nuevo src\Pastilla.tsx se baja con huella (una sola fila: lleva coma adelante o PowerShell aplana la lista)
    fila_d = "    ,@(%s, %s, %s)" % (psq('https://raw.githubusercontent.com/bickluciano-boop/Murray/%s/scripts/app/archivos/Pastilla.tsx' % commit), psq('src\\Pastilla.tsx'), psq(sha))
    assert ps1.count('$descargas = @()\n') == 1
    ps1 = ps1.replace('$descargas = @()\n', '$descargas = @(\n' + fila_d + '\n)\n', 1)
    # 3) si la revision de tipos falla se saca tambien el archivo nuevo, y se borran los respaldos para poder volver a correr
    viejo = 'if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-24dic2026-pastillas") -Destination $ruta -Force } }'
    assert ps1.count(viejo) == 1, ps1.count(viejo)
    ps1 = ps1.replace(viejo, 'if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-24dic2026-pastillas") -Destination $ruta -Force } elseif (Test-Path $ruta) { Remove-Item -LiteralPath $ruta -Force } }')
    msg = 'Mal "Restaurado. Mandame esta pantalla."'
    assert ps1.count(msg) == 2, ps1.count(msg)
    ps1 = ps1.replace(msg, 'foreach ($t in $respaldados) { Remove-Item -LiteralPath ((Join-Path $raiz $t) + ".bak-24dic2026-pastillas") -Force -ErrorAction SilentlyContinue }\n' + msg)
    ps1 = ps1.replace('# Cambia archivos de src\\ (respaldo', '# Baja src\\Pastilla.tsx (huella verificada). Cambia archivos de src\\ (respaldo', 1)
    open(R + 'aplicar-pastillas-app.ps1', 'w', encoding='utf-8', newline='').write('\ufeff' + ps1.replace('\n', '\r\n'))
    print('instalador con descarga ok', len(ps1), 'sha Pastilla.tsx', sha)
