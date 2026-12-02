# Filas de cambios (texto viejo -> nuevo) de aplicar-barra-chica-app.ps1. Las usan el generador y las pruebas.
# Parten del estado que deja aplicar-perfil-limpio-app.ps1 (SosBlock con flex 0.8, minHeight 34, letras 12/9).
G = 'src\\GruposConfiguracion.tsx'
S = 'src\\SosBlock.tsx'

CUADRADO_VIEJO = 'cuadrado: { alignItems: "center", backgroundColor: ROJO, borderRadius: 11, flex: 1, justifyContent: "center", minHeight: 34, overflow: "hidden", paddingHorizontal: 2 },'
CUADRADO_NUEVO = 'cuadrado: { alignItems: "center", backgroundColor: P.peligroFondo ?? "#fdecea", borderColor: P.peligroBorde ?? ROJO, borderRadius: 12, borderWidth: 1, flex: 1, justifyContent: "center", minHeight: 34, overflow: "hidden", paddingHorizontal: 2 },'

filas = [
    (S, 'sos: la caja vuelve a ocupar lo mismo que cada boton de la barra', 'cuadradoCaja: { flex: 0.8 },', 'cuadradoCaja: { flex: 1 },'),
    (S, 'sos: boton suave (fondo claro y borde rojo) como los demas de la barra', CUADRADO_VIEJO, CUADRADO_NUEVO),
    (S, 'sos: en curso queda macizo, con su borde', 'cuadradoEnCurso: { backgroundColor: ROJO_OSCURO },', 'cuadradoEnCurso: { backgroundColor: ROJO_OSCURO, borderColor: ROJO_OSCURO },\n    cuadradoRelleno: { backgroundColor: "rgba(196, 41, 27, 0.28)", bottom: 0, left: 0, position: "absolute", top: 0 },'),
    (S, 'sos: letra SOS en rojo y del tamano de la barra', 'cuadradoSos: { color: "#ffffff", fontSize: 12, fontWeight: "900", letterSpacing: 0.8 },', 'cuadradoSos: { color: P.peligro ?? ROJO, fontSize: 11, fontWeight: "900", letterSpacing: 0.6 },'),
    (S, 'sos: segundos en rojo', 'cuadradoSub: { color: "#ffd9d4", fontSize: 9, fontWeight: "800", marginTop: -1 },', 'cuadradoSub: { color: P.peligro ?? ROJO, fontSize: 9, fontWeight: "800", marginTop: -1 },'),
    (S, 'sos: la barra de progreso del toque es roja translucida (no tapa la letra)', '            style={s.cuadrado}\n          >\n            <Animated.View pointerEvents="none" style={[s.relleno, { width: ancho }]} />', '            style={s.cuadrado}\n          >\n            <Animated.View pointerEvents="none" style={[s.cuadradoRelleno, { width: ancho }]} />'),
    (G, 'barra: iconos un poco mas chicos', 'barraIcono: { height: 17, width: 17 },', 'barraIcono: { height: 16, width: 16 },'),
    (G, 'barra: botones un poco mas bajos', 'gap: 1, justifyContent: "center", paddingHorizontal: 2, paddingVertical: 4 },', 'gap: 1, justifyContent: "center", paddingHorizontal: 2, paddingVertical: 3 },'),
    (G, 'barra: el boton Panel sin borde grueso', 'borderWidth: 1.5 },', 'borderWidth: 1 },'),
    (G, 'barra: la letra no crece con la fuente aumentada (botones)', '<Text adjustsFontSizeToFit minimumFontScale={0.8} numberOfLines={1} style={[s.barraTexto, activo && s.barraTextoActivo]}>{texto}</Text>', '<Text adjustsFontSizeToFit maxFontSizeMultiplier={1} minimumFontScale={0.8} numberOfLines={1} style={[s.barraTexto, activo && s.barraTextoActivo]}>{texto}</Text>'),
    (G, 'barra: la letra no crece con la fuente aumentada (Panel)', '<Text adjustsFontSizeToFit minimumFontScale={0.8} numberOfLines={1} style={[s.barraTexto, s.barraTextoActivo]}>', '<Text adjustsFontSizeToFit maxFontSizeMultiplier={1} minimumFontScale={0.8} numberOfLines={1} style={[s.barraTexto, s.barraTextoActivo]}>'),
]
