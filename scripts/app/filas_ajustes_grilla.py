# Filas de cambios (texto viejo -> nuevo) de aplicar-ajustes-grilla-app.ps1. Las usan el generador y las pruebas.
# Lineas reales de la app de Luciano: App.tsx 57, 68, 69, 3021, 3789, 3817-3834, 3841-3843, 3873 (trozos-app.txt, 30/11/2026) y GruposConfiguracion.tsx / indiceBusqueda.ts (archivos actuales).
A = 'App.tsx'
G = 'src\\GruposConfiguracion.tsx'
I = 'src\\indiceBusqueda.ts'

BLOQUE_VIEJO = '<TarjetaPermisos\n                paleta={P}\n                android={Platform.OS === "android"}\n                permisosEnOrden={permisosEnOrden}\n                permisosTotal={4}\n                onPress={() => elegirGrupo("permisos")}\n              />\n              <TarjetaSaludAjustes paleta={P} />\n              <TarjetasConfiguracion\n                paleta={P}\n                android={Platform.OS === "android"}\n                intentos={evidenceAttempts.length}\n                pendientes={pendingCount}\n                cercania={draft.proximityMode === true}\n                radioMetros={draft.proximityRadiusMeters ?? 10}\n                conexion={remoteState}\n                onElegir={elegirGrupo}\n              />'

BLOQUE_NUEVO = """<BandaPermisos
                paleta={P}
                android={Platform.OS === "android"}
                permisosEnOrden={permisosEnOrden}
                permisosTotal={4}
                compacta
                onPress={() => elegirGrupo("permisos")}
              />
              <GrillaAjustes paleta={P} android={Platform.OS === "android"} onElegir={elegirGrupo} />"""

ONLISTO_VIEJO = 'onListo={() => elegirGrupo("configuracion")}\n              paleta={P}\n              permitirOmitir={false}'
ONLISTO_NUEVO = ONLISTO_VIEJO.replace('elegirGrupo("configuracion")', 'elegirGrupo("perfil")')

IDENTIDAD_COMP = """type IdentidadPerfilProps = { paleta: Paleta; onPress: () => void };

/** Perfil: la entrada a "Verificar mi identidad" (antes estaba entre las tarjetas de Configuración). */
export function TarjetaIdentidadPerfil({ paleta: P, onPress }: IdentidadPerfilProps) {
  const s = estilos(P);
  return (
    <Pressable accessibilityRole="button" accessibilityLabel="Verificar mi identidad. Confirma que eres tú con tu DNI y una selfie" onPress={onPress} style={[s.celdaAncha, { marginBottom: 12 }]}>
      <Image source={ICONOS.identidad} style={s.iconoAncho} resizeMode="contain" />
      <View style={s.celdaAnchaTextos}>
        <Text style={s.celdaAnchaTitulo}>Verificar mi identidad</Text>
        <Text style={s.celdaDetalleIzq}>Confirma que eres tú con tu DNI y una selfie</Text>
      </View>
      <Text style={s.celdaFlecha}>{"\\u203a"}</Text>
    </Pressable>
  );
}

"""

FOTO = '{enGrupo(grupoActual, "perfil") ? <FotoPerfil noche={temaActivo === "oscuro"} paleta={P} /> : null}'

filas = [
    (A, 'ajustes: la lista de imports de GruposConfiguracion pasa de TarjetasConfiguracion a TarjetaIdentidadPerfil', 'TarjetaTelefono, TarjetasConfiguracion, useSeVe,', 'TarjetaIdentidadPerfil, TarjetaTelefono, useSeVe,'),
    (A, 'ajustes: import de la grilla en lugar de la entrada de Salud', 'import { TarjetaSaludAjustes } from "./src/TarjetaSaludEntrada";', 'import { GrillaAjustes } from "./src/GrillaAjustes";'),
    (A, 'ajustes: TarjetaPermisos ya no se usa (queda la franja angosta)', 'import { TarjetaPermisos } from "./src/TarjetaPermisos";', '// TarjetaPermisos ya no se usa en Ajustes (ahora es la franja angosta BandaPermisos compacta); el archivo sigue en src.'),
    (A, 'ajustes: Configuracion = franja angosta de permisos + grilla de cuadraditos', BLOQUE_VIEJO, BLOQUE_NUEVO),
    (A, 'perfil: la tarjeta Verificar mi identidad va en Perfil', FOTO, FOTO + '\n          {grupoActual === "perfil" ? <TarjetaIdentidadPerfil paleta={P} onPress={() => elegirGrupo("identidad")} /> : null}'),
    (A, 'perfil: al terminar de verificar la identidad se vuelve a Perfil', ONLISTO_VIEJO, ONLISTO_NUEVO),
    (A, 'perfil: "Atras" de Verificar mi identidad vuelve a Perfil', 'onVolver={grupoActual === "perfil" ? undefined : () => elegirGrupo("configuracion")}', 'onVolver={grupoActual === "perfil" ? undefined : () => elegirGrupo(grupoActual === "identidad" ? "perfil" : "configuracion")}'),
    (A, 'perfil: la barra de abajo marca Perfil mientras se verifica la identidad', 'grupoActual === "perfil" ? "perfil" : "configuracion";', 'grupoActual === "perfil" || grupoActual === "identidad" ? "perfil" : "configuracion";'),
    (G, 'ajustes: la franja de permisos puede ser compacta (tipo)', 'soloSiFalta?: boolean;', 'soloSiFalta?: boolean;\n  /** Más baja y angosta (Configuración, 30/11/2026). */\n  compacta?: boolean;'),
    (G, 'ajustes: la franja de permisos puede ser compacta (parametro)', 'soloSiFalta = false, onPress }: BandaProps) {', 'soloSiFalta = false, compacta = false, onPress }: BandaProps) {'),
    (G, 'ajustes: la franja de permisos puede ser compacta (estilo)', 'style={[s.banda, { backgroundColor: colores.fondo, borderColor: colores.borde }]}', 'style={[s.banda, compacta && s.bandaCompacta, { backgroundColor: colores.fondo, borderColor: colores.borde }]}'),
    (G, 'ajustes: estilo de la franja compacta', 'bandaTexto: { fontSize: 15, fontWeight: "700", textAlign: "center" },', 'bandaTexto: { fontSize: 15, fontWeight: "700", textAlign: "center" },\n    bandaCompacta: { marginBottom: 10, minHeight: 38, paddingVertical: 7 },'),
    (G, 'ajustes: la franja compacta dice menos (completa)', '`Permisos de Android: ${permisosEnOrden}/${permisosTotal} OK ✓ · ver detalle ›`', 'compacta ? `Permisos de Android: ${permisosEnOrden}/${permisosTotal} OK ✓ ›` : `Permisos de Android: ${permisosEnOrden}/${permisosTotal} OK ✓ · ver detalle ›`'),
    (G, 'ajustes: la franja compacta dice menos (faltan permisos)', '`Permisos de Android: ${permisosEnOrden}/${permisosTotal} · arreglar ›`', 'compacta ? `Permisos de Android: ${permisosEnOrden}/${permisosTotal} · arreglar ›` : `Permisos de Android: ${permisosEnOrden}/${permisosTotal} · arreglar ›`'),
    (G, 'perfil: componente de la tarjeta Verificar mi identidad', 'type BandaProps = {', IDENTIDAD_COMP + 'type BandaProps = {'),
    (I, 'ajustes: el buscador dice "Esta en: Perfil" para la identidad y nombra Actualizar', 'familia: "Familia y amigos",', 'familia: "Familia y amigos",\n  identidad: "Perfil",\n  actualizacion: "Actualizar Ojo Guard",'),
]
