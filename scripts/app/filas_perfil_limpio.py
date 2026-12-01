# Filas de cambios (texto viejo -> nuevo) de aplicar-perfil-limpio-app.ps1. Las usan el generador y las pruebas.
# Lineas reales de la app de Luciano: App.tsx 3869-3880 (trozos-perfil.txt, 01/12/2026), SosBlock.tsx 207-208 y 346-351 (archivo actual), GruposConfiguracion.tsx (componente que puso aplicar-ajustes-grilla).
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from filas_ajustes_grilla import IDENTIDAD_COMP

A = 'App.tsx'
G = 'src\\GruposConfiguracion.tsx'
S = 'src\\SosBlock.tsx'

DSC_VIEJO = '''          {enGrupo(grupoActual, "perfil") ? (
            <DeviceStatusCard
              deviceName={draft.deviceName}
              isOnline={isOnline}
              lastConnectionAt={lastConnectionAt}
              locationEnabled={draft.locationEnabled}
              oledMode={draft.oledMode !== false}
              preventiveMode={draft.preventiveMode !== false}
              proximityMode={draft.proximityMode === true}
              proximityRadiusMeters={draft.proximityRadiusMeters ?? 10}
            />
          ) : null}'''
DSC_NUEVO = '''          {enGrupo(grupoActual, "perfil") ? (
            <Plegable titulo="Estado del dispositivo" paleta={P} abiertoInicial={grupoActual === "todo"}>
              <DeviceStatusCard
                deviceName={draft.deviceName}
                isOnline={isOnline}
                lastConnectionAt={lastConnectionAt}
                locationEnabled={draft.locationEnabled}
                oledMode={draft.oledMode !== false}
                preventiveMode={draft.preventiveMode !== false}
                proximityMode={draft.proximityMode === true}
                proximityRadiusMeters={draft.proximityRadiusMeters ?? 10}
              />
            </Plegable>
          ) : null}'''

PIE_VIEJO = '{grupoActual === "identidad" || grupoActual === "actualizacion" || grupoActual === "fotos" || grupoActual === "configuracion" ? null : ('
PIE_NUEVO = '{grupoActual === "identidad" || grupoActual === "actualizacion" || grupoActual === "fotos" || grupoActual === "configuracion" || grupoActual === "perfil" ? null : ('

# La entrada a "Verificar mi identidad" pasa de tarjeta grande a un renglon.
i = IDENTIDAD_COMP.index('  const s = estilos(P);')
j = IDENTIDAD_COMP.index('  );\n}', i) + len('  );\n}')
IDENT_VIEJO = IDENTIDAD_COMP[i:j].replace('"\\\\u203a"', '"\\u203a"')
IDENT_NUEVO = '''  return (
    <Pressable
      accessibilityRole="button"
      accessibilityLabel="Verificar mi identidad. Confirma que eres tú con tu DNI y una selfie"
      onPress={onPress}
      style={{ alignItems: "center", backgroundColor: P.superficie, borderColor: P.borde, borderRadius: 16, borderWidth: 1, flexDirection: "row", gap: 12, marginBottom: 10, minHeight: 50, paddingHorizontal: 14 }}
    >
      <Image source={ICONOS.identidad} style={{ height: 28, width: 28 }} resizeMode="contain" />
      <Text maxFontSizeMultiplier={1.15} numberOfLines={1} style={{ color: P.texto, flex: 1, fontSize: 15, fontWeight: "700" }}>Verificar mi identidad</Text>
      <Text style={{ color: P.textoMedio, fontSize: 22 }}>{"\\u203a"}</Text>
    </Pressable>
  );
}'''

filas = [
    (A, 'perfil: "Estado del dispositivo" va plegado (un renglon) en vez de seis cuadros abiertos', DSC_VIEJO, DSC_NUEVO),
    (A, 'perfil: sin Guardar cambios ni Volver sin guardar (cada tarjeta ya guarda sola)', PIE_VIEJO, PIE_NUEVO),
    (G, 'perfil: Verificar mi identidad pasa a ser un renglon', IDENT_VIEJO, IDENT_NUEVO),
    (S, 'sos: caja del boton un poco mas angosta', 'cuadradoCaja: { flex: 1 },', 'cuadradoCaja: { flex: 0.8 },'),
    (S, 'sos: boton mas bajo y con la esquina un poco menos redonda', 'borderRadius: 12, flex: 1, justifyContent: "center", minHeight: 38', 'borderRadius: 11, flex: 1, justifyContent: "center", minHeight: 34'),
    (S, 'sos: letra de SOS mas chica', 'cuadradoSos: { color: "#ffffff", fontSize: 14, fontWeight: "900", letterSpacing: 1 },', 'cuadradoSos: { color: "#ffffff", fontSize: 12, fontWeight: "900", letterSpacing: 0.8 },'),
    (S, 'sos: letra de los segundos mas chica', 'cuadradoSub: { color: "#ffd9d4", fontSize: 10, fontWeight: "800", marginTop: -1 },', 'cuadradoSub: { color: "#ffd9d4", fontSize: 9, fontWeight: "800", marginTop: -1 },'),
    (S, 'sos: la letra no crece con la fuente aumentada del telefono (SOS)', '<Text style={s.cuadradoSos}>SOS</Text>', '<Text maxFontSizeMultiplier={1} style={s.cuadradoSos}>SOS</Text>'),
    (S, 'sos: la letra no crece con la fuente aumentada del telefono (segundos)', '<Text style={s.cuadradoSub}>{restante ?? 3} s</Text>', '<Text maxFontSizeMultiplier={1} style={s.cuadradoSub}>{restante ?? 3} s</Text>'),
    (S, 'sos: la letra no crece con la fuente aumentada del telefono (Estoy bien)', '<Text style={s.cuadradoEstoyBien}>{"Estoy\\nbien"}</Text>', '<Text maxFontSizeMultiplier={1} style={s.cuadradoEstoyBien}>{"Estoy\\nbien"}</Text>'),
]
