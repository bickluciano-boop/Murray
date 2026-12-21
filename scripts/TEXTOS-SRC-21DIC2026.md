# Líneas de src\ con tuteo, "Ojo Guard MS" o acentos dudosos (21/12/2026)

Salida de SOLO LECTURA que pegó Luciano (comando Select-String sobre `src\*.ts*`, líneas cortadas a 220 caracteres, sin comentarios ni imports). 326 líneas; muchas son código (falsos positivos: `ultimo`, `codigo`, `telefono`, `version`, nombres de funciones). Sirve de base para la tanda 4 de textos.

```
ArranqueIdentidad.tsx:148: setAviso("Necesitamos la cámara para este paso. Actívala en los ajustes del teléfono y vuelve.");
ArranqueIdentidad.tsx:171: setAviso("No se pudo sacar la foto. Prueba de nuevo.");
ArranqueIdentidad.tsx:190: setAviso("No se pudo abrir la galería. Prueba de nuevo.");
ArranqueIdentidad.tsx:213: setAviso("No se pudo guardar la foto. Revisa que el teléfono tenga espacio y prueba de nuevo.");
ArranqueIdentidad.tsx:291: La ve tu círculo en el mapa. Podés cambiarla cuando quieras..
backgroundRemoteTask.ts:532: const ultimo = Number(await AsyncStorage.getItem(CLAVE_ULTIMO_REARMADO)) || 0;
backgroundRemoteTask.ts:810: error: `sonaba antes=${sonabaAntes}, sigue sonando despues=${sonandoDespues}`,
backgroundRemoteTask.ts:944: "Se pidió una foto de seguridad desde Ojo Guard MS.",
Bienvenida.tsx:266: <Text style={{ color: "rgba(255,255,255,0.55)", fontSize: 9.5, letterSpacing: 1, marginTop: 14 }}>INGRESA EL CÓDIGO</Text>
Bienvenida.tsx:274: <Text style={{ color: c.azul, fontSize: 11.5, fontWeight: "700", lineHeight: 15 }}>Sin internet: se envía al reconectar</Text>
Bienvenida.tsx:443: <Fila c={c} tilde titulo="Tu círculo" sub="Invitas con un código, tú decides quién entra" />
Bienvenida.tsx:481: texto: "Mirá dónde está cada uno en el mapa y en vivo, y recibí un aviso si alguien pide ayuda.",
Bienvenida.tsx:511: { titulo: "Bienvenido a Ojo Guard", texto: "Ojo Guard es un ecosistema: la app en tu teléfono, el panel en la computadora y tus dispositivos trabajan juntos para cuidar a los tuyos. Te mostramos qué puedes hacer.", ilus:
Bienvenida.tsx:512: { titulo: "Mira dónde están los tuyos", texto: "Mapa en vivo de tu círculo, con filtros En vivo, Hoy y 7 días. Cada persona es Adulto, Menor o Amigo, y cada uno ve solo lo que le corresponde.", ilus: (c) => <IlusMapa c={
Bienvenida.tsx:513: { titulo: "Camino seguro con Modo Guardián", texto: "Eliges a dónde vas y cuánto tardas. Si no llegas a tiempo, les avisamos a tus referentes con tu última ubicación. Al llegar, tocas «Llegué».", ilus: (c) => <IlusGuardi
Bienvenida.tsx:514: { titulo: "Pide ayuda en un segundo", texto: "Mantén el botón SOS 3 segundos y tu círculo recibe el aviso con tu ubicación en vivo. También puedes pedir ayuda sin abrir la app: con los botones de volumen en Android o un 
Bienvenida.tsx:515: { titulo: "Defensa antirrobo", texto: "Tienes dos claves: la tuya y una señuelo, por si alguien te obliga a abrir. Si alguien se equivoca en la pantalla de guardia, se guarda una foto, 10 segundos de audio y la ubicación
Bienvenida.tsx:516: { titulo: "Si pierdes el teléfono", texto: "Hazlo sonar, ubícalo en el mapa y activa el Modo perdido con un mensaje para quien lo encuentre: contacto y recompensa, sin mostrar tu clave ni tu correo.", ilus: (c) => <IlusP
Bienvenida.tsx:517: { titulo: "Que nada se aleje", texto: "Suma tus objetos y accesorios con Bluetooth. Si uno sale del radio seguro que elegiste, por ejemplo 5 metros, te avisamos. Con «Detectar cerca» buscas accesorios a tu alrededor.", i
Bienvenida.tsx:518: { titulo: "Evidencias y reconocimiento facial", texto: "Pide una evidencia de tus equipos vinculados, con foto, audio y ubicación. Y compárala con tus propias fotos y con intentos anteriores para saber quién fue.", ilus:
Bienvenida.tsx:519: { titulo: "Tus dispositivos y cuidado de mayores", texto: "Suma teléfonos, relojes con chip, auriculares y objetos. Ves ubicación, batería y piso estimado. Un reloj GPS puede avisar si la persona pide ayuda; el aviso de 
Bienvenida.tsx:520: { titulo: "Avisos de llegada y salida", texto: "Elige un lugar, como Casa o el Colegio, y te avisamos cuando alguien llega o se va. La persona siempre se entera de que armaste el aviso: nada oculto.", ilus: (c) => <IlusL
Bienvenida.tsx:521: { titulo: "Alertas y acceso seguro", texto: "Los movimientos de tu círculo te llegan como aviso en el teléfono. Los avisos de seguridad y las evidencias, por correo y, si lo activas, por SMS. Entras sin QR, con huella o 
Bienvenida.tsx:522: { titulo: "Tu panel en la computadora", texto: "Ojo Guard MS: el mapa de la familia, tus equipos, las evidencias y los ajustes en una pantalla grande. Es parte del mismo ecosistema que tu app.", ilus: (c) => <IlusPanel c
bluetoothProximity.ts:33: } else if (Number(Platform.Version) >= 23) {
BorrarCuenta.tsx:41: if (respuesta.status === 401 || dato.error === "unauthorized") return { ok: false, sinVinculo: true, mensaje: "Este teléfono ya no está vinculado a la cuenta. Entra con tu código y vuelve a intentar." };
BorrarCuenta.tsx:42: return { ok: false, mensaje: "No se pudo borrar la cuenta ahora. No se borró nada: prueba de nuevo en unos minutos." };
BorrarCuenta.tsx:44: return { ok: false, mensaje: "Sin conexión. No se borró nada: revisa internet y prueba de nuevo." };
BorrarCuenta.tsx:97: ? "Se borró casi todo. Si quieres que revisemos que no quede nada, escríbenos a soporte@ojoguard.app. "
BorrarCuenta.tsx:99: (Platform.OS === "android" ? "Cierra Ojo Guard para terminar." : "Desliza hacia arriba para cerrar Ojo Guard.");
BorrarCuenta.tsx:136: {modoPrueba ? "Reiniciar como cliente nuevo (prueba)" : "Borrar mi cuenta"}
BorrarCuenta.tsx:139: Borra para siempre todo lo tuyo en Ojo Guard. No se puede deshacer.
BorrarCuenta.tsx:143: Modo prueba: además borra lo que esta app guarda en el llavero de este teléfono, para que arranque como la primera vez.
BorrarCuenta.tsx:150: <Text style={{ color: paleta.textoMedio, fontSize: 13.5 }}>Para confirmar, escribe {PALABRA}:</Text>
BorrarCuenta.tsx:152: accessibilityLabel="Escribe BORRAR para confirmar"
BuscadorAjustes.tsx:37: function elegir(entrada: { grupo: string; abre?: string }) {
BuscadorAjustes.tsx:40: const cual = entrada.abre;
BuscadorAjustes.tsx:51: accessibilityHint="Abre un buscador para encontrar cualquier opción de Ajustes"
BuscadorAjustes.tsx:91: accessibilityLabel="Qué quieres buscar en Ajustes"
BuscadorAjustes.tsx:100: placeholder="¿Qué quieres buscar?"
BuscadorAjustes.tsx:152: No encontré «{consulta.trim()}». Prueba con otra palabra, por ejemplo: batería, pin, fotos, permisos o actualizar.
domain.ts:233: errors.push("Ingresa un correo válido.");
domain.ts:236: errors.push("Ingresa un nombre para este teléfono.");
EvidenciasLista.tsx:162: const ubicacion = intento.location;
EvidenciasLista.tsx:163: const latitud = ubicacion ? Number(ubicacion.latitude) : NaN;
EvidenciasLista.tsx:164: const longitud = ubicacion ? Number(ubicacion.longitude) : NaN;
EvidenciasLista.tsx:179: const direccion = ubicacion && typeof ubicacion.address === "string" && ubicacion.address.trim() ? ubicacion.address.trim() : null;
EvidenciasLista.tsx:183: accessibilityHint="Abre el detalle de este intento"
FamiliaPantalla.tsx:47: function textoDeLlave(nombre: string, codigo: string): string | null {
FamiliaPantalla.tsx:48: if (codigo === "last_recipient_other") return `Eres la única persona que recibe el SOS de ${nombre}. Pídele que sume a otra antes de apagarlo.`;
FamiliaPantalla.tsx:49: if (codigo === "last_recipient_me") return `${nombre} es la única persona que recibe tu SOS. Suma a otra antes de sacarla.`;
FamiliaPantalla.tsx:50: if (codigo === "minor_locked") return "Con un menor no se puede cortar la ubicación ni el SOS.";
FamiliaPantalla.tsx:131: const fija = noAplica || bloqueada || (encendida && llave.ultimo === true);
FamiliaPantalla.tsx:159: const telefono = plataforma.includes("ios") || plataforma.includes("iphone") ? "iPhone" : plataforma.includes("android") ? "Android" : "";
FamiliaPantalla.tsx:160: const rol = [persona.owner ? "Titular" : (ROL_CHIP[persona.role] ?? ""), telefono].filter(Boolean).join(" · ");
FamiliaPantalla.tsx:164: const ultimoRecibe = permisos.recibisSuSos.on && permisos.recibisSuSos.ultimo === true;
FamiliaPantalla.tsx:165: const ultimoEnvia = permisos.recibeTuSos.on && permisos.recibeTuSos.ultimo === true;
FamiliaPantalla.tsx:188: {bloqueada || (permisos.fijas ?? []).length ? <Text maxFontSizeMultiplier={TOPE_LETRA} style={sp.nota}>{bloqueada ? "Con un menor no se puede cortar la ubicación ni el SOS." : "Verlo y recibir su SOS no se puede apagar: 
FamiliaPantalla.tsx:241: const activa = o.valor === elegida;
FamiliaPantalla.tsx:243: <Pressable key={o.valor} accessibilityRole="button" accessibilityState={{ selected: activa }} onPress={() => onElegir(o.valor)} style={{ ...(muchas ? { alignItems: "center" as const, width: 76 } : {}), backgroundColor: a
FamiliaPantalla.tsx:244: <Text maxFontSizeMultiplier={TOPE_LETRA} style={{ color: activa ? P.doradoTexto : P.textoClaro, fontSize: 13.5, fontWeight: "700" }}>{o.texto}</Text>
FamiliaPantalla.tsx:288: const codigo = error instanceof Error ? error.message : "";
FamiliaPantalla.tsx:289: setAviso(codigo === "no_recipients" ? "Todavía no hay nadie que reciba tu SOS. Suma a alguien antes de prender el Buen día." : "No se pudo guardar. Prueba de nuevo.");
FamiliaPantalla.tsx:301: setAviso("No se pudo avisar. Prueba de nuevo.");
FamiliaPantalla.tsx:317: const codigo = error instanceof Error ? error.message : "";
FamiliaPantalla.tsx:318: setAviso(codigo === "minor_locked" ? "Con un menor no se puede apagar el SOS." : "No se pudo guardar. Prueba de nuevo.");
FamiliaPantalla.tsx:350: <FilaCuidado P={P} titulo="Batería baja y sin señal" detalle="Te avisa a ti si tu batería baja de 15%. Avisa a tu familia si pasan 6 horas sin señal (24 h si estabas en un lugar guardado)." on={prefs.bateria} guardando={
FamiliaPantalla.tsx:426: const espera = useRef<ReturnType<typeof setTimeout> | null>(null);
FamiliaPantalla.tsx:557: ? "Si no oyes bien, el teléfono puede avisarte con un destello y con vibración. Destello: en Ajustes → Accesibilidad busca «flash» (se llama «Notificación con flash» o «Flash de cámara»). Vibración: deja el teléfono en «
FamiliaPantalla.tsx:618: const codigo = error instanceof Error ? error.message : "";
FamiliaPantalla.tsx:621: ? `Puedes cargar hasta ${actual.max.items} medicamentos.`
FamiliaPantalla.tsx:624: : "No se pudo guardar. Prueba de nuevo.",
FamiliaPantalla.tsx:649: setAviso("Escribe el nombre del medicamento.");
FamiliaPantalla.tsx:655: setAviso("Agrega al menos una hora con «Agregar esta hora».");
FamiliaPantalla.tsx:659: setAviso("Elige al menos un día de la semana.");
FamiliaPantalla.tsx:717: const chip = (activa: boolean) => ({ backgroundColor: activa ? P.doradoFondo : P.campo, borderColor: activa ? P.doradoBorde : P.borde, borderRadius: 12, borderWidth: 1, paddingHorizontal: 12, paddingVertical: 8 });
FamiliaPantalla.tsx:718: const chipTexto = (activa: boolean) => ({ color: activa ? P.doradoTexto : P.textoClaro, fontSize: 13.5, fontWeight: "700" as const });
FamiliaPantalla.tsx:725: Recordatorios opcionales: los cargas y los apagas tú. A cada hora te llega un solo aviso con todos los medicamentos de esa hora; toca «Lo tomé» para confirmar.
FamiliaPantalla.tsx:844: <Text maxFontSizeMultiplier={TOPE_LETRA} style={[sp.nota, { width: "100%" }]}>Toca una hora de la lista y gira la rueda para cambiarla. La ✕ la quita.</Text>
FamiliaPantalla.tsx:847: <Text maxFontSizeMultiplier={TOPE_LETRA} style={sp.nota}>Elige la hora y toca «Agregar esta hora». Puedes poner varias. Si tomas varios medicamentos a la misma hora, carga cada uno con esa hora: te llega un solo aviso.</
FamiliaPantalla.tsx:881: {!borrador.dias.length ? <Text maxFontSizeMultiplier={TOPE_LETRA} style={sp.nota}>Toca los días en que lo tomas.</Text> : null}
FamiliaPantalla.tsx:974: {lugares.length ? lugares.map((t) => <Text key={t} maxFontSizeMultiplier={TOPE_LETRA} style={botones.ayuda}>{t}</Text>) : <Text maxFontSizeMultiplier={TOPE_LETRA} style={botones.ayuda}>Todavía no estás en ninguna familia
FamiliaPantalla.tsx:1020: code_not_found_or_expired: "Ese código no existe o ya venció. Pide uno nuevo.",
FamiliaPantalla.tsx:1023: unauthorized: "Este teléfono no está vinculado con Ojo Guard MS.",
FamiliaPantalla.tsx:1028: return ERRORES[clave] ?? "No se pudo conectar con Ojo Guard MS. Prueba de nuevo.";
FamiliaPantalla.tsx:1083: const r = await joinFamily(enrollment, codigo);
FamiliaPantalla.tsx:1085: setMensaje(`Listo: ya estás en la familia${r.role === "menor" ? ". Tus tutores van a poder ver dónde estás." : "."}`);
FamiliaPantalla.tsx:1114: setMensaje(minutos ? "Tu ubicación queda pausada por 1 hora. Tu familia ve «Ubicación pausada»." : "Volviste a compartir tu ubicación.");
FamiliaPantalla.tsx:1134: const codigo = error instanceof Error ? error.message : "";
FamiliaPantalla.tsx:1175: const codigoListo = codigo.replace(/[^A-Z0-9]/g, "").length === 6;
FamiliaPantalla.tsx:1183: <Text style={botones.ayuda}>Vincula este teléfono con Ojo Guard MS (en Ajustes, en «Ojo Guard MS») para ver a tu familia.</Text>
FamiliaPantalla.tsx:1209: {people.length ? `${people.length} ${people.length === 1 ? "persona comparte" : "personas comparten"} su ubicación contigo` : "Todavía no hay nadie"}
FamiliaPantalla.tsx:1213: ? "Las ves en el mapa del Inicio."
FamiliaPantalla.tsx:1214: : "Para sumar a alguien, toca «Sumar» en el mapa del Inicio o escribe abajo el código de tu familia."}
FamiliaPantalla.tsx:1228: <View style={[s.tarjeta, !ver("ubicacion") && { display: "none" }]}>
FamiliaPantalla.tsx:1231: {people.length ? `Compartes tu ubicación con ${listaDeNombres(people.map((p) => p.name))}.` : "Compartes tu ubicación con tu familia."} Tus tutores pueden ver dónde estás.
FamiliaPantalla.tsx:1235: <Text style={botones.ayuda}>{people.length ? `Te ven: ${listaDeNombres(people.map((p) => p.name))}.` : "Tu familia ve dónde estás."} Puedes pausarlo un rato y volver a compartir cuando quieras.</Text>
FamiliaPantalla.tsx:1255: Quién te ve y a quién le suena tu SOS. Si alguno corta, el otro recibe un aviso. Siempre queda al menos una persona que reciba tu SOS.
FamiliaPantalla.tsx:1312: <Text style={botones.ayuda}>Si alguien te invitó, escribe aquí el código de 6 letras o números que te mandó.</Text>
familyLocation.ts:122: let comparte = false;
familyLocation.ts:127: comparte = (await fetchFamily(enrollment)).people.length > 0;
familyLocation.ts:129: return; // Sin red: se deja como estaba.
FamilySection.tsx:46: code_not_found_or_expired: "Ese código no existe o ya venció. Pide uno nuevo.",
FamilySection.tsx:49: unauthorized: "Este teléfono no está vinculado con Ojo Guard MS.",
FamilySection.tsx:73: return ERRORES[clave] ?? "No se pudo conectar con Ojo Guard MS. Prueba de nuevo.";
FamilySection.tsx:117: const r = await joinFamily(enrollment, codigo);
FamilySection.tsx:119: setMensaje(`Listo: ya estás en la familia${r.role === "menor" ? ". Tus tutores van a poder ver dónde estás." : "."}`);
FamilySection.tsx:148: setMensaje(minutos ? "Tu ubicación queda pausada por 1 hora. Tu familia ve «Ubicación pausada»." : "Volviste a compartir tu ubicación.");
FamilySection.tsx:204: subtitle={people.length ? `${people.length} ${people.length === 1 ? "persona comparte" : "personas comparten"} su ubicación contigo` : "Comparte la ubicación con tu familia"}
FamilySection.tsx:207: <Text style={botones.ayuda}>Vincula este teléfono con Ojo Guard MS (más abajo) para usar Familia.</Text>
FamilySection.tsx:211: cierra. Ahi cada persona se toca y se abre en Google Maps. */}
FamilySection.tsx:266: <Text style={botones.ayuda}>Todavía no hay nadie. Para sumar a alguien, invítalo desde el mapa de Ojo Guard MS, o pídele a tu familia un código y escríbelo aquí abajo.</Text>
FamilySection.tsx:298: Compartes tu ubicación con tu familia. Tus tutores pueden ver dónde estás; siempre vas a ver aquí con quién la compartes.
floorEstimate.ts:191: ? "este teléfono no tiene sensor de barómetro (se anota una sola vez)"
FotoPerfil.tsx:60: setAviso("Necesitamos la cámara para sacar la foto. Actívala en los ajustes del teléfono y vuelve.");
FotoPerfil.tsx:85: setAviso("No se pudo sacar la foto. Prueba de nuevo.");
FotoPerfil.tsx:107: setAviso("No se pudo abrir la galería. Prueba de nuevo.");
FotoPerfil.tsx:127: setAviso(subida ? "Listo, tu foto de perfil quedó guardada y tu círculo ya la ve." : "Tu foto quedó guardada en este teléfono, pero no se pudo compartir con tu círculo. Revisa la conexión y toca Compartir con mi círculo.
FotoPerfil.tsx:129: setAviso("No se pudo guardar la foto. Revisa que el teléfono tenga espacio y prueba de nuevo.");
FotoPerfil.tsx:144: setAviso(subida ? "Listo, tu círculo ya ve tu foto." : "No se pudo compartir. Revisa la conexión y prueba de nuevo.");
FotoPerfil.tsx:157: setAviso(listo ? "Listo: tu círculo ya no ve tu foto. Sigue guardada en este teléfono y la puedes volver a compartir cuando quieras." : "No se pudo dejar de compartir. Revisa la conexión y prueba de nuevo.");
FotoPerfil.tsx:245: No encontramos tu foto en este teléfono. Saca o elige una nueva para que vuelva a verse.
GruposConfiguracion.tsx:24: export type GrupoConfiguracion = "claves" | "fotos" | "perdido" | "preferencias" | "proteccion" | "conexion" | "permisos" | "perfil" | "familia" | "actualizacion" | "identidad" | "diagnostico";
GruposConfiguracion.tsx:25: export type GrupoActualValor = GrupoConfiguracion | "configuracion" | "todo" | null;
GruposConfiguracion.tsx:32: if (actual === "configuracion") return false;
GruposConfiguracion.tsx:35: if (actual === "claves" && grupo === "conexion") return true;
GruposConfiguracion.tsx:49: claves: { titulo: "Claves y Seguridad", resumen: "Tus claves y lo que se guarda como evidencia." },
GruposConfiguracion.tsx:51: perdido: { titulo: "Modo perdido", resumen: "Qué ve quien encuentre el teléfono, la cercanía y tus accesorios." },
GruposConfiguracion.tsx:55: proteccion: { titulo: "Dr. Ojo Guard", resumen: "Revisa que el SOS, los avisos y la ubicación estén listos en este teléfono." },
GruposConfiguracion.tsx:56: conexion: { titulo: "Ojo Guard MS", resumen: "Cómo se conecta este teléfono con el panel de Ojo Guard MS." },
GruposConfiguracion.tsx:57: diagnostico: { titulo: "Diagnóstico Ojo Guard", resumen: "Revisa que todo esté listo en este teléfono, lo que falta enviar y la conexión con Ojo Guard MS." },
GruposConfiguracion.tsx:59: identidad: { titulo: "Verificar mi identidad", resumen: "Confirma que eres tú con tu DNI y una selfie. Hasta hacerlo no puedes pedir foto y audio a otras personas de tu familia." },
GruposConfiguracion.tsx:118: const bateria = useBateria();
GruposConfiguracion.tsx:122: <View style={s.telefono}>
GruposConfiguracion.tsx:145: const bateria = useBateria();
GruposConfiguracion.tsx:164: export type SeccionBarra = "inicio" | "perfil" | "configuracion";
GruposConfiguracion.tsx:231: accessibilityLabel="Abrir el panel de Ojo Guard MS"
GruposConfiguracion.tsx:236: <Image source={ICONOS.conexion} style={s.barraIcono} resizeMode="contain" />
GruposConfiguracion.tsx:269: accessibilityLabel="Verificar mi identidad. Confirma que eres tú con tu DNI y una selfie"
GruposConfiguracion.tsx:332: export function TarjetasConfiguracion({ paleta: P, android, intentos, pendientes, cercania, radioMetros, conexion, onElegir }: TarjetasProps) {
GruposConfiguracion.tsx:334: const estadoMs = conexion === "not-linked" ? "sin vincular" : conexion === "syncing" ? "buscando…" : conexion === "executed" ? "orden ejecutada" : conexion === "offline" ? "sin conexión" : "conectado";
GruposConfiguracion.tsx:342: { grupo: "identidad", detalle: "Confirma que eres tú con tu DNI y una selfie" },
GruposConfiguracion.tsx:372: <Image source={ICONOS.conexion} style={s.iconoDoble} resizeMode="contain" />
indiceBusqueda.ts:43: { id: "permisos-android", titulo: "Permisos de Android", ayuda: "Revisa que Ojo Guard tenga todo lo que necesita", grupo: "permisos", palabras: "permiso permisos autorizar acceso android estado detalle revisar permisos",
indiceBusqueda.ts:44: { id: "guia-android", titulo: "Evitar que Android bloquee Ojo Guard", ayuda: "Cuatro ajustes para que Android no frene la app", grupo: "permisos", palabras: "bloquear bloquea frena frenar cierra se cierra optimizacion se
indiceBusqueda.ts:45: { id: "iphone-robo", titulo: "Protege tu iPhone contra robo", ayuda: "Dos ajustes del iPhone, un minuto", grupo: "permisos", palabras: "iphone robo robado face id codigo proteccion dispositivo robado buscar apple", soloI
indiceBusqueda.ts:46: { id: "autonomia", titulo: "Preparar autonomía para Modo perdido", ayuda: "Batería, alarmas y avisos de pantalla completa", grupo: "permisos", palabras: "autonomia bateria alarma alarmas avisos pantalla completa exactas 
indiceBusqueda.ts:48: { id: "actualizar", titulo: "Actualizar Ojo Guard", ayuda: "Buscar una versión nueva", grupo: "permisos", palabras: "actualizar actualizacion version nueva update descargar instalar build", soloAndroid: true },
indiceBusqueda.ts:49: { id: "probar-aviso", titulo: "Probar aviso en este teléfono", ayuda: "Comprueba que las notificaciones llegan", grupo: "permisos", palabras: "probar prueba aviso notificacion notificaciones sonido llega" },
indiceBusqueda.ts:50: { id: "reforzada", titulo: "Protección reforzada", ayuda: "Mantiene Ojo Guard despierto en este teléfono", grupo: "permisos", palabras: "proteccion reforzada despierto segundo plano servicio notificacion fija bateria gas
indiceBusqueda.ts:52: { id: "nombre-telefono", titulo: "Datos del teléfono", ayuda: "El nombre de este teléfono", grupo: "permisos", palabras: "nombre telefono equipo alias como se llama datos celular" },
indiceBusqueda.ts:56: { id: "claves", titulo: "Claves de acceso", ayuda: "La clave de administrador de 6 números", grupo: "claves", palabras: "clave claves pin contrasena password codigo administrador acceso seguridad" },
indiceBusqueda.ts:57: { id: "evidencia-ubicacion", titulo: "Qué se guarda como evidencia", ayuda: "Adjuntar la ubicación a la evidencia", grupo: "claves", palabras: "evidencia ubicacion adjuntar gps foto lugar donde" },
indiceBusqueda.ts:58: { id: "deteccion-desbloqueo", titulo: "Detección de intentos de desbloqueo", ayuda: "Saca una foto sola si alguien insiste en entrar", grupo: "claves", palabras: "deteccion intentos desbloqueo desbloquear intruso intruso
indiceBusqueda.ts:59: { id: "preferencias", titulo: "Preferencias generales", ayuda: "Opciones generales de la app", grupo: "preferencias", palabras: "preferencias generales opciones configuracion ajustes" },
indiceBusqueda.ts:60: { id: "pendientes", titulo: "Envíos pendientes", ayuda: "Lo que falta enviar", grupo: "diagnostico", palabras: "envios pendientes enviar sin conexion internet cola falta mandar" },
indiceBusqueda.ts:61: { id: "intentos", titulo: "Intentos de entrada", ayuda: "Fotos y registro de quien intentó entrar", grupo: "fotos", palabras: "intentos entrada intrusos intruso fotos foto camara galeria historial quien entro registro ev
indiceBusqueda.ts:62: { id: "ms", titulo: "Ojo Guard MS · Teléfono principal", ayuda: "La conexión con el panel", grupo: "conexion", palabras: "ms panel consola vincular vinculado conexion cuenta enlace desvincular telefono principal web orde
indiceBusqueda.ts:63: { id: "salud", titulo: "Salud y emergencias", ayuda: "Tu tarjeta de salud: lo que te piden en una emergencia", grupo: "configuracion", abre: "salud", palabras: "salud tarjeta sangre grupo sanguineo factor alergia alergia
indiceBusqueda.ts:64: { id: "reloj", titulo: "Reloj con detección de caídas", ayuda: "Un complemento por si te caes y no puedes pedir ayuda", grupo: "configuracion", abre: "reloj", palabras: "reloj relojes caida caidas deteccion pulsera smart
indiceBusqueda.ts:65: { id: "familia", titulo: "Familia y amigos", ayuda: "Unirme con un código, pausar mi ubicación y el SOS", grupo: "familia", palabras: "familia amigos codigo invitar unirme pausar ubicacion sos emergencia ayuda menores hi
liveLocation.ts:126: notificationBody: "Se pidió desde Ojo Guard MS. Se apaga sola en unos minutos.",
MapaEnApp.tsx:211: function enviarAlMapa(codigo: string) {
MapaEnApp.tsx:274: "Confirma tu identidad",
MapaEnApp.tsx:275: "Para pedirle foto y audio a otra persona, primero confirmamos que eres tú con tu DNI y una selfie. Se hace una sola vez.",
MapaEnApp.tsx:357: <Text style={s.veloTexto}>Revisa que haya internet y prueba de nuevo.</Text>
MapaEnApp.tsx:386: <Text style={s.veloTexto}>Para ver el mapa con tu familia y tus equipos, vincula este teléfono con Ojo Guard MS.</Text>
MiNombre.tsx:67: setAviso("No se pudo guardar el nombre. Revisa la conexión e intenta de nuevo.");
MiNombre.tsx:72: setAviso(r.nombre ? `Listo. Tu círculo te ve como "${r.nombre}".` : "Listo. Tu círculo te ve con el nombre que te puso quien te invitó.");
MiNombre.tsx:95: placeholder="Cómo quieres que te vean"
PaginaActualizar.tsx:39: const dato = (await respuesta.json()) as { disponible?: boolean; version?: string; subido?: string };
PaginaActualizar.tsx:41: const publicada = String(dato.version ?? "").trim();
PaginaActualizar.tsx:61: return `Ya tienes la última versión (${e.publicada})${e.subido ? `, publicada el ${e.subido}` : ""}.`;
PaginaActualizar.tsx:63: return `Hay una versión nueva: ${e.publicada}${e.subido ? ` (publicada el ${e.subido})` : ""}. Toca "Descargar la nueva versión".`;
PaginaActualizar.tsx:65: return `Hay una versión publicada (${e.publicada || "sin número"}), pero no puedo saber si es más nueva que la tuya. Puedes bajarla igual.`;
PaginaActualizar.tsx:69: return "No pude consultar la última versión. Revisa la conexión e intenta de nuevo.";
PaginaActualizar.tsx:76: export function PaginaActualizar({ botones, version, build }: Props) {
PaginaActualizar.tsx:90: <Text style={botones.ayuda}>{`Tu versión: ${version} · build ${build}`}</Text>
PaginaActualizar.tsx:101: Se abre la página de descarga de Ojo Guard (ojoguard.app/descargar). Bajas el archivo y lo instalas encima de esta versión. Si Android dice que no se puede instalar, no borres la app: avísanos.
PaginaActualizar.tsx:124: ? `Hay una versión nueva de Ojo Guard (${estado.publicada}). Toca para actualizar.`
PaginaActualizar.tsx:127: : "Versión de Ojo Guard: toca para ver si hay una nueva.";
PaginaChequeo.tsx:28: return <Text style={botones.ayuda}>Vincula este teléfono con Ojo Guard MS para usar el chequeo del Dr. Ojo Guard.</Text>;
proteccion.ts:29: export type Arreglo = "ajustes" | "gesto" | "canal" | "bateria" | "bluetooth" | "pantallacompleta";
proteccion.ts:67: const base = { id: "servidor", titulo: "Conexión con Ojo Guard MS", peso: 1 };
proteccion.ts:73: return { ...base, estado: "falta", peso: 2, detalle: "Este teléfono ya no está vinculado con Ojo Guard MS. Hay que vincularlo de nuevo desde el panel." };
proteccion.ts:75: return { ...base, estado: "revisar", detalle: "No pude hablar con el servidor ahora. Revisa que tengas internet y vuelve a hacer el chequeo." };
proteccion.ts:87: const base = { id: "ubicacion", titulo: "Ubicación «Siempre»", peso: 2, arreglo: "ajustes" as const };
proteccion.ts:89: if (fondo?.granted) return { ...base, estado: "ok", detalle: "La ubicación se comparte aunque la app esté cerrada: tu familia te ve y el SOS lleva tu posición." };
proteccion.ts:92: return { ...base, estado: "revisar", detalle: "Solo se usa mientras tienes la app abierta. En los ajustes de la app, Ubicación, elige «Siempre»." };
proteccion.ts:94: return { ...base, estado: "falta", detalle: "No hay permiso de ubicación: el SOS saldría sin tu posición. En los ajustes de la app, Ubicación, elige «Siempre»." };
proteccion.ts:101: return { ...base, estado: "falta", detalle: "Está apagado: los botones de volumen no piden ayuda. Activa «Ojo Guard SOS» en Accesibilidad." };
proteccion.ts:105: return { ...base, estado: "revisar", detalle: "Figura activado, pero esta versión no puede comprobar si responde. Pruébalo con una vibración: mantén los dos botones de volumen 3 segundos." };
proteccion.ts:108: return { ...base, estado: "falta", detalle: "Figura activado pero Android lo dejó caído y no responde. Apaga «Ojo Guard SOS» en Accesibilidad y vuélvelo a prender." };
proteccion.ts:110: return { ...base, estado: "ok", detalle: "Activado y funcionando: mantén los dos botones de volumen 3 segundos y el teléfono vibra." };
proteccion.ts:118: return { ...base, estado: "revisar", detalle: "El canal de la sirena todavía no se creó. Abre Ojo Guard una vez y vuelve a hacer el chequeo." };
proteccion.ts:121: return { ...base, estado: "falta", detalle: "Silenciaste el canal «SOS de la familia»: un SOS llegaría sin sonido. Sube la importancia y deja el sonido activado." };
proteccion.ts:124: return { ...base, estado: "revisar", detalle: "Si el teléfono está en No interrumpir, la sirena no suena. Activa «Anular No interrumpir» en este canal." };
proteccion.ts:139: detalle: `Tienes «${nombre}» conectado por Bluetooth: Android puede mandar la sirena del SOS ahí y que en el teléfono no se oiga nada. Desconectalo para que suene en el teléfono.`,
proteccion.ts:149: const base = { id: "bateria", titulo: "Batería sin restricciones", peso: 1, arreglo: "bateria" as const };
proteccion.ts:151: return { ...base, estado: "revisar", detalle: "Android puede dormir la app y demorar los avisos. En Batería elige «Sin restricciones»." };
proteccion.ts:171: return { ...base, estado: "ok", detalle: "Android deja que Modo perdido tape la pantalla aunque el teléfono esté bloqueado." };
proteccion.ts:176: detalle: "Android no deja que Modo perdido tape la pantalla: con el teléfono bloqueado solo se vería una notificación. Activa los avisos de pantalla completa (Android a veces los apaga solo).",
proteccion.ts:183: const base = { id: "revision", titulo: "Revisión de órdenes en segundo plano", peso: 1, arreglo: "bateria" as const };
proteccion.ts:192: return { ...base, estado: "revisar", detalle: "Todavía no hay registro de que la app se haya despertado sola a buscar órdenes. Dejala unos minutos con el teléfono bloqueado y vuelve a hacer el chequeo." };
proteccion.ts:201: detalle: `La última vez que la app se despertó sola a buscar órdenes fue ${haceCuanto(new Date(ultima).toISOString())}. Android puede estar durmiendo la app: una orden (Modo perdido, hacer sonar) tardaría en llegar. Revi
proteccion.ts:208: "Esto la app no lo puede revisar: en Ajustes › Concentración, en cada modo que uses (No molestar, Trabajo, Dormir…), permite las notificaciones de Ojo Guard. Si no, el SOS puede llegar mudo.",
proteccion.ts:209: "Tampoco puede ver el interruptor de silencio (el botón de al costado del iPhone). Con el teléfono en silencio, el SOS aparece en pantalla pero no suena: revisa que no esté silenciado.",
proteccion.ts:210: "Con la app cerrada, el iPhone no deja sacar fotos ni grabar audio: la evidencia que pidas desde el panel se toma cuando abres Ojo Guard. Es un límite de Apple, no una falla.",
proteccion.ts:214: "La sirena del SOS sale por el volumen de alarma: revisa en Ajustes › Sonido que no esté en cero.",
proteccion.ts:215: "Después de actualizar la app o de reiniciar el teléfono, vuelve a hacer el chequeo: Android a veces apaga solo los servicios de Accesibilidad.",
proteccion.ts:229: const items = [servidor, avisos, ubicacion, itemGesto(), sirena, itemBluetooth(), itemBateria(), itemPantallaCompleta(), revision, atajo].filter((item): item is ItemProteccion => item !== null);
ProteccionBlock.tsx:40: bateria: "Abrir la batería",
ProteccionBlock.tsx:83: else if (arreglo === "bateria") openBatterySettings();
ProteccionBlock.tsx:100: setAvisoSirena(sono ? "Mandé una alarma de prueba. Si no la oís, revisa el volumen de alarma y que no tengas auriculares Bluetooth conectados." : "No pude mandar la prueba. Revisa que las notificaciones estén permitidas.
ProteccionBlock.tsx:122: : "Hay cosas para arreglar. Toca el botón de cada una."}
ProteccionBlock.tsx:148: Chequeo hecho a las {dosDigitos(resultado.revisadoEn.getHours())}:{dosDigitos(resultado.revisadoEn.getMinutes())}. Este chequeo mira lo que el teléfono permite
ProteccionBlock.tsx:155: El Dr. Ojo Guard revisa que el SOS, los avisos y la ubicación estén listos en este teléfono. Si algo falla, te dice qué tocar.
proteccionReforzada.ts:57: notificationBody: "Protección reforzada activa.",
ProteccionReforzadaTarjeta.tsx:66: Evita que Android duerma la app cuando el teléfono pasa horas quieto, para que el Modo Perdido, la alarma y la evidencia pedidos
ProteccionReforzadaTarjeta.tsx:79: {estado === "prendida" ? <Text style={estilos.ok}>Activa en este teléfono.</Text> : null}
ProteccionReforzadaTarjeta.tsx:83: Falta el permiso de ubicación «Permitir todo el tiempo». Ábrelo en Ajustes › Permisos › Ubicación, vuelve y prende el interruptor.
ProteccionReforzadaTarjeta.tsx:92: No se pudo dejar activa. Abre la app, toca el interruptor de nuevo y, si sigue igual, avísanos.
RelojCaidasAviso.tsx:34: "Si el reloj siente una caída fuerte y no te mueves, te pregunta si estás bien. Si no respondes, puede llamar a emergencias y avisar a tus contactos de emergencia.",
RelojCaidasAviso.tsx:47: texto: "Todavía no se conecta con los relojes. Es un complemento: no reemplaza ni cambia nada de lo que hace Ojo Guard.",
RelojCaidasAviso.tsx:81: {falloVideo ? "No se pudo cargar el video. Revisa tu conexión a internet e inténtalo de nuevo." : "Sin sonido. El video se carga por internet."}
RelojCaidasAviso.tsx:141: accessibilityHint={abierta ? "Cierra la información" : "Muestra la información"}
remoteApi.ts:67: error: `${ruta} termino despues de ${Math.round(tardoMs / 1000)}s`,
remoteApi.ts:202: export type CambiosCuidado = { bateria?: boolean; buenDia?: boolean; hora?: string; limiteMin?: number };
SosBlock.tsx:50: unauthorized: "Este teléfono ya no está vinculado con Ojo Guard MS.",
SosBlock.tsx:51: red: "No se pudo mandar. Revisa la conexión y prueba de nuevo.",
SosBlock.tsx:56: return ERRORES[clave] ?? "No se pudo mandar el SOS. Prueba de nuevo.";
SosBlock.tsx:153: setMensaje("Listo: les avisamos que estás bien.");
SosBlock.tsx:164: const espera = setTimeout(() => setMensaje(""), 8_000);
SosBlock.tsx:255: <Text style={s.botonCompactoSub}>Mantén apretado 3 segundos</Text>
SosBlock.tsx:270: El botón de SOS está en el Inicio, abajo: mantenlo apretado 3 segundos y avisa a tu familia con tu ubicación (les suena una sirena y te ven en el mapa 10 minutos).
SosBlock.tsx:278: Activado: mantén apretados los dos botones de volumen durante 3 segundos, aunque la pantalla esté apagada. El teléfono vibra cuando sale el pedido.
SosBlock.tsx:283: Mantén apretados los dos botones de volumen durante 3 segundos, aunque la pantalla esté apagada. Para activarlo toca el botón, busca «Ojo Guard SOS» en Accesibilidad y actívalo. Solo mira los botones de volumen: no lee l
SosBlock.tsx:299: Si el interruptor aparece gris: en la información de la app toca los tres puntos de arriba y elige «Permitir configuración restringida».
SosBlock.tsx:304: Los SOS de tu familia te llegan con una sirena. Si tu teléfono está en No interrumpir y no suena, abre esta pantalla y activa «Anular No interrumpir».
SosBlock.tsx:322: 1. En la app Atajos crea un atajo con la acción «Abrir URL», pega este enlace y llámalo «SOS Ojo Guard».{"\n"}
SosBlock.tsx:323: 2. Para dispararlo: dile a Siri «SOS Ojo Guard»; o en Ajustes › Accesibilidad › Tocar › Tocar atrás elige ese atajo; o agrégalo como control en la pantalla de bloqueo.{"\n"}
SosBlock.tsx:324: Con el iPhone bloqueado pide Face ID para abrir la app. Sigue teniendo configurado el SOS de emergencias de Apple.
sosCuentaAtras.ts:24: export type EstadoCuentaAtras = { activa: boolean; restante: number };
sosCuentaAtras.ts:27: let estado: EstadoCuentaAtras = { activa: false, restante: 0 };
sosCuentaAtras.ts:35: const copia = { ...estado };
sosCuentaAtras.ts:80: const contenido = { title: "Ojo Guard", body: "Toca para revisar.", sound: "default", data: { type: "aviso-discreto" } } as Notificaciones.NotificationContentInput;
sosCuentaAtras.ts:129: if (!estado.activa) return false;
SosCuentaAtrasPantalla.tsx:31: <Text accessibilityLabel={`Aviso a tu familia en ${cuenta.restante} segundos`} accessibilityLiveRegion="polite" style={s.numero}>
sosMapa.ts:21: const numero = (valor: unknown) => (typeof valor === "number" && Number.isFinite(valor) ? valor : null);
sosMapa.ts:38: let latitud = numero(datos.latitude);
sosMapa.ts:39: let longitud = numero(datos.longitude);
sosMapa.ts:45: const ubicacion = familia?.people.find((persona) => persona.id === datos.personId)?.lastLocation;
sosMapa.ts:46: const nuevaLatitud = numero(ubicacion?.latitude);
sosMapa.ts:47: const nuevaLongitud = numero(ubicacion?.longitude);
sosTask.ts:41: let ultimo = 0;
sosTask.ts:116: await avisar("No se pudo mandar el SOS", "Este teléfono no está vinculado con Ojo Guard MS.");
sosTask.ts:125: `Le avisamos a ${listaDeNombres(r.to)}. Si estás bien, abre Ojo Guard y toca «Estoy bien».`,
sosTask.ts:129: const codigo = error instanceof SosError ? error.code : "red";
sosTask.ts:141: : "Revisa la conexión y prueba de nuevo. Si es una emergencia, llama a emergencias.",
sosTask.ts:165: content: { title: "Prueba de la sirena", body: "Si estás oyendo la sirena, un SOS de tu familia va a sonar así." },
sosTask.ts:202: body: "Android lo muestra activado pero no responde. Apágalo y vuélvelo a prender en Accesibilidad, o haz el chequeo del Dr. Ojo Guard en Configuración > Familia.",
sosTask.ts:236: body: "Si alguien de tu familia pide ayuda, este teléfono no va a sonar. Entra a Ojo Guard, Configuración > Familia, y toca el botón de la sirena en el Dr. Ojo Guard para arreglarlo.",
sosTask.ts:277: Alert.alert("Enlace de SOS no válido", "Abre Ojo Guard, ve a Configuración > Familia y copia de nuevo el enlace del SOS.");
TarjetaPermisos.tsx:24: ? "Toca para ver el estado y el detalle"
TarjetaPermisos.tsx:26: ? "Toca para revisarlos"
TarjetaPermisos.tsx:29: : `Faltan permisos · ${permisosEnOrden} de ${permisosTotal} · toca para arreglar`;
TarjetaPermisos.tsx:38: accessibilityHint="Abre el estado y el detalle de cada permiso"
tarjetaSalud.ts:28: export type ContactoEmergencia = { nombre: string; parentesco: string; telefono: string };
tarjetaSalud.ts:113: return typeof valor === "string" ? valor.replace(/[^0-9+()\-\s]/g, "").trim().slice(0, LARGOS.telefono) : "";
TarjetaSaludEntrada.tsx:30: setDetalle("Todavía vacía · toca para cargarla");
TarjetaSaludEntrada.tsx:48: accessibilityHint="Abre tu tarjeta de salud con los datos que piden en una emergencia"
TarjetaSaludPantalla.tsx:165: setAviso("No se pudo guardar. Revisa que el teléfono tenga espacio y prueba de nuevo.");
TarjetaSaludPantalla.tsx:217: setAviso("Se necesita el permiso de la cámara para sacar la foto. Actívalo en los ajustes del teléfono.");
TarjetaSaludPantalla.tsx:239: setAviso("No se pudo sacar la foto. Prueba de nuevo.");
TarjetaSaludPantalla.tsx:256: setAviso("No se pudo abrir la galería. Prueba de nuevo.");
TarjetaSaludPantalla.tsx:269: setAviso("No se pudo guardar la foto. Revisa que el teléfono tenga espacio y prueba de nuevo.");
TarjetaSaludPantalla.tsx:281: const cambiarContacto = (i: number, campo: "nombre" | "parentesco" | "telefono", valor: string) =>
TarjetaSaludPantalla.tsx:284: function llamar(numero: string) {
TarjetaSaludPantalla.tsx:285: const marcar = numeroParaLlamar(numero);
TarjetaSaludPantalla.tsx:348: accessibilityLabel={`${titulo}. Toca para ampliar`}
TarjetaSaludPantalla.tsx:357: <Text style={{ color: c.tenue, fontSize: 12.5, textAlign: "center" }}>No se encontró la foto en este teléfono. Vuelve a cargarla.</Text>
TarjetaSaludPantalla.tsx:379: Credencial, {camara === "frente" ? "frente" : "dorso"}: que se lea bien todo el texto.
TarjetaSaludPantalla.tsx:407: const contactos = t.contactos.filter((x) => x.nombre || x.telefono);
TarjetaSaludPantalla.tsx:415: teléfono y la tienes a mano cuando la necesites.
TarjetaSaludPantalla.tsx:513: <Text style={{ color: c.suave, fontSize: 15.5 }}>{x.telefono}</Text>
TarjetaSaludPantalla.tsx:514: {boton(`Llamar a ${x.nombre || "este contacto"}`, () => llamar(x.telefono))}
TarjetaSaludPantalla.tsx:535: {t.actualizada ? `Actualizada el ${fechaLarga(t.actualizada)}. ` : ""}Esta tarjeta está solo en este teléfono: no se envía a ningún servidor.
TarjetaSaludPantalla.tsx:641: {campo("Alergias (puedes escribir otras)", b.alergias, (v) => cambiar("alergias", v), { multilinea: true, max: 400 })}
TarjetaSaludPantalla.tsx:760: <Text style={{ color: "#FFFFFF", fontSize: 14, marginTop: 10, textAlign: "center" }}>Toca para cerrar</Text>
VerificarIdentidad.tsx:105: return { mensaje: "No pudimos confirmar que tu cara coincida con la foto de tu DNI. Prueba de nuevo con buena luz y de frente.", volverA: "selfie" };
VerificarIdentidad.tsx:109: return { mensaje: "El número de DNI no figura en el registro con esos datos. Revisa el número y el sexo.", volverA: "datos" };
VerificarIdentidad.tsx:111: return { mensaje: "El registro oficial no responde en este momento. Prueba en unos minutos.", volverA: "selfie" };
VerificarIdentidad.tsx:113: return { mensaje: "No se pudo verificar tu identidad esta vez. Revisa los datos y prueba de nuevo.", volverA: "datos" };
VerificarIdentidad.tsx:117: function textoError(codigo: string): { mensaje: string; volverA: "datos" | "selfie" } {
VerificarIdentidad.tsx:120: return { mensaje: "Este teléfono todavía no está vinculado a tu cuenta. Entra con tu código y vuelve a intentar.", volverA: "datos" };
VerificarIdentidad.tsx:122: return { mensaje: "Hoy ya usaste todos los intentos. Prueba de nuevo mañana.", volverA: "datos" };
VerificarIdentidad.tsx:124: return { mensaje: "Revisa el número de DNI: tiene que tener 7 u 8 números.", volverA: "datos" };
VerificarIdentidad.tsx:126: return { mensaje: "Elige el sexo que figura en tu DNI.", volverA: "datos" };
VerificarIdentidad.tsx:128: return { mensaje: "Falta aceptar el consentimiento. Actualiza Ojo Guard a la última versión y prueba de nuevo.", volverA: "datos" };
VerificarIdentidad.tsx:132: return { mensaje: "Sin conexión. Revisa internet y prueba de nuevo.", volverA: "selfie" };
VerificarIdentidad.tsx:134: return { mensaje: "El servicio de verificación no está disponible ahora. Prueba más tarde.", volverA: "selfie" };
VerificarIdentidad.tsx:188: if (dato.error === "wait_to_retry" && dato.retryAt) return { ok: false, mensaje: "Ya hiciste varios intentos seguidos.", volverA: "datos", espera: dato.retryAt };
VerificarIdentidad.tsx:318: const numero = documento.replace(/\D/g, "");
VerificarIdentidad.tsx:319: const datosListos = numero.length >= 7 && numero.length <= 8 && sexo !== null;
VerificarIdentidad.tsx:334: setAviso("Necesitamos la cámara para la selfie. Actívala en los ajustes del teléfono y vuelve.");
VerificarIdentidad.tsx:362: setAviso("No se pudo preparar la foto. Prueba de nuevo.");
VerificarIdentidad.tsx:365: setAviso("No se pudo sacar la foto. Prueba de nuevo.");
VerificarIdentidad.tsx:378: const r = await enviarVerificacion(numero, sexo, selfieBase64);
VerificarIdentidad.tsx:426: "Busca una luz que te dé de frente, por ejemplo una ventana. Evita la luz de atrás.",
VerificarIdentidad.tsx:447: {parrafo("Ya puedes pedir foto y audio a las personas de tu familia desde el mapa. No hace falta hacer nada más.")}
VerificarIdentidad.tsx:461: {titulo("Espera un poco para volver a intentar")}
VerificarIdentidad.tsx:462: {parrafo(`Hiciste varios intentos seguidos. Podrás volver a intentar ${horaLegible(espera)}.`)}
VerificarIdentidad.tsx:463: {parrafo("Mientras tanto puedes usar Ojo Guard con normalidad.")}
VerificarIdentidad.tsx:486: {parrafo("Para confirmar que eres tú, vamos a comparar tu selfie con la foto de tu DNI en el registro oficial (RENAPER). La compara Didit, una empresa de verificación.")}
VerificarIdentidad.tsx:487: {parrafo("Ojo Guard no guarda tu selfie. Puedes pedir que borremos tus datos cuando quieras.")}
VerificarIdentidad.tsx:499: {punto("Para qué.", "Solo para confirmar que eres tú. No usamos tus datos para publicidad ni los vendemos.")}
VerificarIdentidad.tsx:501: {punto("Qué guardamos nosotros.", "La selfie no. Guardamos el resultado, el puntaje de la comparación, los últimos 3 números del DNI, una huella que no permite recuperar el número y la fecha en que aceptaste esto.")}
VerificarIdentidad.tsx:502: {punto("Cuánto tiempo.", "Didit guarda los datos de la consulta 1 mes (el plazo que le pedimos) y después los elimina.")}
VerificarIdentidad.tsx:503: {punto("Tus derechos.", "Es opcional: puedes omitirlo y usar Ojo Guard igual. Para borrar tus datos: Perfil > Borrar mi cuenta, o escribe a soporte@ojoguard.app.")}
VerificarIdentidad.tsx:533: {sinTituloPropio ? null : titulo("Verifica tu identidad")}
VerificarIdentidad.tsx:537: "Confirmamos que eres tú con tu DNI y una selfie. Es opcional por ahora, pero hasta que lo hagas no vas a poder pedir foto y audio a otras personas de tu familia.",
VerificarIdentidad.tsx:540: Ojo Guard no guarda tu selfie ni tu número completo de DNI. Se comparan con el registro oficial (RENAPER) mediante un servicio de verificación (Didit).
VerificarIdentidad.tsx:601: {camaraAbierta ? <Text style={{ color: paleta.textoMedio, fontSize: 13.5, lineHeight: 19, marginTop: 12, textAlign: "center" }}>Pon tu cara dentro del óvalo, de frente y sin moverte.</Text> : null}
VerificarIdentidad.tsx:621: <Text style={{ color: paleta.textoMedio, fontSize: 14, lineHeight: 20, textAlign: "center" }}>¿Se te ve bien la cara, sin sombras ni lentes? Si no, saca otra antes de enviar.</Text>
VerificarIdentidad.tsx:643: {parrafo("Listo: confirmamos que eres tú. Ya puedes pedir foto y audio a las personas de tu familia desde el mapa.")}
VerificarIdentidad.tsx:654: const esperaFalla = falla?.espera && Date.parse(falla.espera) > Date.now() ? falla.espera : null;

```

## Segunda lectura (solo lectura, 21/12/2026): líneas largas completas y más patrones de tuteo

Salida del segundo comando de Luciano: 64 líneas con el texto completo (sin cortar a 220 caracteres) de las líneas largas y de patrones extra de tuteo. La tanda 4 usa la unión de las dos lecturas.

```
Bienvenida.tsx:399: <Fila c={c} icono="candado" titulo="Huella o Face ID" sub="Entras sin QR, con passkey" />
Bienvenida.tsx:511: { titulo: "Bienvenido a Ojo Guard", texto: "Ojo Guard es un ecosistema: la app en tu teléfono, el panel en la computadora y tus dispositivos trabajan juntos para cuidar a los tuyos. Te mostramos qué puedes hacer.", ilus: (c) => <IlusEcosistema c={c} />, boton: "Empezar" },
Bienvenida.tsx:512: { titulo: "Mira dónde están los tuyos", texto: "Mapa en vivo de tu círculo, con filtros En vivo, Hoy y 7 días. Cada persona es Adulto, Menor o Amigo, y cada uno ve solo lo que le corresponde.", ilus: (c) => <IlusMapa c={c} />, boton: "Siguiente" },
Bienvenida.tsx:513: { titulo: "Camino seguro con Modo Guardián", texto: "Eliges a dónde vas y cuánto tardas. Si no llegas a tiempo, les avisamos a tus referentes con tu última ubicación. Al llegar, tocas «Llegué».", ilus: (c) => <IlusGuardian c={c} />, boton: "Siguiente" },
Bienvenida.tsx:514: { titulo: "Pide ayuda en un segundo", texto: "Mantén el botón SOS 3 segundos y tu círculo recibe el aviso con tu ubicación en vivo. También puedes pedir ayuda sin abrir la app: con los botones de volumen en Android o un atajo en iPhone.", ilus: (c) => <IlusSos c={c} />, boton: "Siguiente" },
Bienvenida.tsx:515: { titulo: "Defensa antirrobo", texto: "Tienes dos claves: la tuya y una señuelo, por si alguien te obliga a abrir. Si alguien se equivoca en la pantalla de guardia, se guarda una foto, 10 segundos de audio y la ubicación. Sin internet, todo espera y se envía al reconectar.", ilus: (c) => <IlusAntirrobo c={c} />, boton: "Siguiente" },
Bienvenida.tsx:516: { titulo: "Si pierdes el teléfono", texto: "Hazlo sonar, ubícalo en el mapa y activa el Modo perdido con un mensaje para quien lo encuentre: contacto y recompensa, sin mostrar tu clave ni tu correo.", ilus: (c) => <IlusPerdido c={c} />, boton: "Siguiente" },
Bienvenida.tsx:517: { titulo: "Que nada se aleje", texto: "Suma tus objetos y accesorios con Bluetooth. Si uno sale del radio seguro que elegiste, por ejemplo 5 metros, te avisamos. Con «Detectar cerca» buscas accesorios a tu alrededor.", ilus: (c) => <IlusCercania c={c} />, boton: "Siguiente" },
Bienvenida.tsx:518: { titulo: "Evidencias y reconocimiento facial", texto: "Pide una evidencia de tus equipos vinculados, con foto, audio y ubicación. Y compárala con tus propias fotos y con intentos anteriores para saber quién fue.", ilus: (c) => <IlusFacial c={c} />, boton: "Siguiente" },
Bienvenida.tsx:519: { titulo: "Tus dispositivos y cuidado de mayores", texto: "Suma teléfonos, relojes con chip, auriculares y objetos. Ves ubicación, batería y piso estimado. Un reloj GPS puede avisar si la persona pide ayuda; el aviso de posible caída está en validación.", ilus: (c) => <IlusDispositivos c={c} />, boton: "Siguiente" },
Bienvenida.tsx:520: { titulo: "Avisos de llegada y salida", texto: "Elige un lugar, como Casa o el Colegio, y te avisamos cuando alguien llega o se va. La persona siempre se entera de que armaste el aviso: nada oculto.", ilus: (c) => <IlusLugares c={c} />, boton: "Siguiente" },
Bienvenida.tsx:521: { titulo: "Alertas y acceso seguro", texto: "Los movimientos de tu círculo te llegan como aviso en el teléfono. Los avisos de seguridad y las evidencias, por correo y, si lo activas, por SMS. Entras sin QR, con huella o código de 6 números.", ilus: (c) => <IlusAcceso c={c} />, boton: "Siguiente" },
Bienvenida.tsx:522: { titulo: "Tu panel en la computadora", texto: "Ojo Guard MS: el mapa de la familia, tus equipos, las evidencias y los ajustes en una pantalla grande. Es parte del mismo ecosistema que tu app.", ilus: (c) => <IlusPanel c={c} />, boton: "Siguiente" },
BorrarCuenta.tsx:108: Para volver a usar Ojo Guard, ábrela de nuevo y crea una cuenta nueva.
BorrarCuenta.tsx:148: Se borran tus equipos, ubicaciones, evidencias (fotos y audios), tu familia y sus avisos, tu verificación de identidad y tu foto de perfil. Quienes invitaste dejan de verte, y tú dejas de ver a tu familia. Después de borrar, para volver a usar la app hay que abrir una cuenta nueva.
earbudTone.ts:277: error: `iPhone a los 6 s (app ${AppState.currentState}): ${player.playing ? "sigue sonando" : "se detuvo"}, posicion ${Math.round(player.currentTime * 10) / 10} s`,
FamiliaPantalla.tsx:129: ? (titulo === "Recibe tu SOS" ? `${nombre} no recibe tu SOS (es menor o amigo).` : `No recibes el SOS de ${nombre}.`)
FamiliaPantalla.tsx:130: : encendida ? null : !llave.mine ? "Lo apagaste tú" : `Lo apagó ${nombre} de su lado`;
FamiliaPantalla.tsx:182: <Text maxFontSizeMultiplier={TOPE_LETRA} style={sp.separador}>{`${MAYUS} \u2192 TÚ`}</Text>
FamiliaPantalla.tsx:185: <Text maxFontSizeMultiplier={TOPE_LETRA} style={sp.separador}>{`TÚ \u2192 ${MAYUS}`}</Text>
FamiliaPantalla.tsx:187: <FilaLlave P={P} tipo="sirena" titulo="Recibes su SOS" nombre={nombre} llave={permisos.recibisSuSos} bloqueada={fija("recibisSuSos")} guardando={guardandoClave("recibisSuSos")} onPress={alternar("recibisSuSos")} />
FamiliaPantalla.tsx:188: {bloqueada || (permisos.fijas ?? []).length ? <Text maxFontSizeMultiplier={TOPE_LETRA} style={sp.nota}>{bloqueada ? "Con un menor no se puede cortar la ubicación ni el SOS." : "Verlo y recibir su SOS no se puede apagar: es lo que cuida a un menor. Lo tuyo sí lo puedes cortar."}</Text> : null}
FamiliaPantalla.tsx:243: <Pressable key={o.valor} accessibilityRole="button" accessibilityState={{ selected: activa }} onPress={() => onElegir(o.valor)} style={{ ...(muchas ? { alignItems: "center" as const, width: 76 } : {}), backgroundColor: activa ? P.doradoFondo : P.campo, borderColor: activa ? P.doradoBorde : P.borde, borderRadius: 10, borderWidth: 1, paddingHorizontal: 12, paddingVertical: 8 }}>
FamiliaPantalla.tsx:327: `Si lo apagas, tu SOS no le va a llegar a nadie (hoy le llega a: ${quienes}). Tampoco van a avisar la batería ni el Buen día. Ellos van a recibir un aviso de que lo apagaste.`,
FamiliaPantalla.tsx:348: {`Servicios opcionales: los prendes y los apagas tú. ${destinatarios.length ? `Se avisa a: ${listaDeNombres(destinatarios)}.` : "Todavía no hay nadie que reciba tu SOS."}`}
FamiliaPantalla.tsx:350: <FilaCuidado P={P} titulo="Batería baja y sin señal" detalle="Te avisa a ti si tu batería baja de 15%. Avisa a tu familia si pasan 6 horas sin señal (24 h si estabas en un lugar guardado)." on={prefs.bateria} guardando={guardando.includes("bateria")} onPress={() => void cambiar("bateria", { bateria: !prefs.bateria }, (c) => ({ ...c, prefs: { ...c.prefs, bateria: !prefs.bateria } }))} />
FamiliaPantalla.tsx:557: ? "Si no oyes bien, el teléfono puede avisarte con un destello y con vibración. Destello: en Ajustes → Accesibilidad busca «flash» (se llama «Notificación con flash» o «Flash de cámara»). Vibración: deja el teléfono en «vibrar» y no en silencio total; en silencio total Android no deja que ninguna app suene ni vibre."
FamiliaPantalla.tsx:558: : "Si no oyes bien, el iPhone puede avisarte con un destello y con vibración. Destello: Ajustes → Accesibilidad → Audio y visual → «Flash LED para alertas». Vibración: Ajustes → Sonidos y vibraciones → «Vibrar en silencio»; así, con el interruptor lateral en silencio, igual vibra.";
FamiliaPantalla.tsx:562: <Text maxFontSizeMultiplier={TOPE_LETRA} style={{ color: P.textoClaro, fontSize: 13.5, fontWeight: "700", textDecorationLine: "underline" }}>{abierta ? "Ocultar" : "¿No oyes bien los avisos?"}</Text>
FamiliaPantalla.tsx:623: ? "Todavía no hay nadie que reciba tu SOS. Suma a alguien antes de prender este aviso."
FamiliaPantalla.tsx:703: Alert.alert(`¿Borrar ${it.nombre}?`, "Dejas de recibir su recordatorio.", [
FamiliaPantalla.tsx:847: <Text maxFontSizeMultiplier={TOPE_LETRA} style={sp.nota}>Elige la hora y toca «Agregar esta hora». Puedes poner varias. Si tomas varios medicamentos a la misma hora, carga cada uno con esa hora: te llega un solo aviso.</Text>
FamiliaPantalla.tsx:970: <Text style={{ color: P.textoDebil, fontSize: 12, fontWeight: "800", letterSpacing: 1.1, marginBottom: 8, marginTop: 4 }}>TÚ</Text>
FamiliaPantalla.tsx:974: {lugares.length ? lugares.map((t) => <Text key={t} maxFontSizeMultiplier={TOPE_LETRA} style={botones.ayuda}>{t}</Text>) : <Text maxFontSizeMultiplier={TOPE_LETRA} style={botones.ayuda}>Todavía no estás en ninguna familia.</Text>}
FamiliaPantalla.tsx:1150: "Dejas de ver a esa familia en el mapa y ellos dejan de verte. Para volver, te tienen que mandar una invitación nueva.",
FamiliaPantalla.tsx:1297: {(sosA(people) ?? []).length ? `Tu SOS les suena en la app a: ${listaDeNombres(sosA(people) ?? [])}.` : sosApagado ? "Tu SOS está apagado: no le suena a nadie. Enciéndelo en la tarjeta CUIDADO." : "Hoy tu SOS no le suena a nadie en la app. Suma a alguien desde el mapa del Inicio."}
FamilySection.tsx:161: "Dejas de ver a esa familia en el mapa y ellos dejan de verte. Para volver, te tienen que mandar una invitaci\u00f3n nueva.",
FotoPerfil.tsx:127: setAviso(subida ? "Listo, tu foto de perfil quedó guardada y tu círculo ya la ve." : "Tu foto quedó guardada en este teléfono, pero no se pudo compartir con tu círculo. Revisa la conexión y toca Compartir con mi círculo.");
indiceBusqueda.ts:43: { id: "permisos-android", titulo: "Permisos de Android", ayuda: "Revisa que Ojo Guard tenga todo lo que necesita", grupo: "permisos", palabras: "permiso permisos autorizar acceso android estado detalle revisar permisos", soloAndroid: true },
indiceBusqueda.ts:44: { id: "guia-android", titulo: "Evitar que Android bloquee Ojo Guard", ayuda: "Cuatro ajustes para que Android no frene la app", grupo: "permisos", palabras: "bloquear bloquea frena frenar cierra se cierra optimizacion segundo plano bateria ahorro de energia no funciona no responde guia", soloAndroid: true },
indiceBusqueda.ts:45: { id: "iphone-robo", titulo: "Protege tu iPhone contra robo", ayuda: "Dos ajustes del iPhone, un minuto", grupo: "permisos", palabras: "iphone robo robado face id codigo proteccion dispositivo robado buscar apple", soloIphone: true },
indiceBusqueda.ts:46: { id: "autonomia", titulo: "Preparar autonomía para Modo perdido", ayuda: "Batería, alarmas y avisos de pantalla completa", grupo: "permisos", palabras: "autonomia bateria alarma alarmas avisos pantalla completa exactas modo perdido preparar dr ojo guard diagnostico" },
indiceBusqueda.ts:50: { id: "reforzada", titulo: "Protección reforzada", ayuda: "Mantiene Ojo Guard despierto en este teléfono", grupo: "permisos", palabras: "proteccion reforzada despierto segundo plano servicio notificacion fija bateria gasta ordenes tardan demora", soloAndroid: true },
indiceBusqueda.ts:58: { id: "deteccion-desbloqueo", titulo: "Detección de intentos de desbloqueo", ayuda: "Saca una foto sola si alguien insiste en entrar", grupo: "claves", palabras: "deteccion intentos desbloqueo desbloquear intruso intrusos ladron pin fallido foto sola camara", soloAndroid: true },
indiceBusqueda.ts:61: { id: "intentos", titulo: "Intentos de entrada", ayuda: "Fotos y registro de quien intentó entrar", grupo: "fotos", palabras: "intentos entrada intrusos intruso fotos foto camara galeria historial quien entro registro evidencias" },
indiceBusqueda.ts:62: { id: "ms", titulo: "Ojo Guard MS · Teléfono principal", ayuda: "La conexión con el panel", grupo: "conexion", palabras: "ms panel consola vincular vinculado conexion cuenta enlace desvincular telefono principal web ordenes" },
indiceBusqueda.ts:63: { id: "salud", titulo: "Salud y emergencias", ayuda: "Tu tarjeta de salud: lo que te piden en una emergencia", grupo: "configuracion", abre: "salud", palabras: "salud tarjeta sangre grupo sanguineo factor alergia alergias medicamentos remedios obra social prepaga credencial afiliado medico emergencia accidente donante cirugias datos medicos" },
indiceBusqueda.ts:64: { id: "reloj", titulo: "Reloj con detección de caídas", ayuda: "Un complemento por si te caes y no puedes pedir ayuda", grupo: "configuracion", abre: "reloj", palabras: "reloj relojes caida caidas deteccion pulsera smartwatch apple watch galaxy watch video presentacion" },
indiceBusqueda.ts:65: { id: "familia", titulo: "Familia y amigos", ayuda: "Unirme con un código, pausar mi ubicación y el SOS", grupo: "familia", palabras: "familia amigos codigo invitar unirme pausar ubicacion sos emergencia ayuda menores hijos compartir" },
liveLocation.ts:135: error: `arranco, sigue hasta ${new Date(await hastaGuardado()).toISOString()}`,
proteccion.ts:60: const total = items.reduce((suma, item) => suma + item.peso, 0);
proteccion.ts:62: const logrado = items.reduce((suma, item) => suma + item.peso * (item.estado === "ok" ? 1 : item.estado === "revisar" ? 0.5 : 0), 0);
proteccion.ts:162: detalle: "No tengo registro de que el atajo haya funcionado. Armalo más abajo en «Pedir ayuda sin buscar el botón» y pruébalo una vez (manda un SOS de verdad: avísale a tu familia y cancélalo con «Estoy bien»).",
proteccion.ts:201: detalle: `La última vez que la app se despertó sola a buscar órdenes fue ${haceCuanto(new Date(ultima).toISOString())}. Android puede estar durmiendo la app: una orden (Modo perdido, hacer sonar) tardaría en llegar. Revisa la batería.`,
ProteccionBlock.tsx:100: setAvisoSirena(sono ? "Mandé una alarma de prueba. Si no la oís, revisa el volumen de alarma y que no tengas auriculares Bluetooth conectados." : "No pude mandar la prueba. Revisa que las notificaciones estén permitidas.");
SosBlock.tsx:48: no_recipients: "No hay nadie a quien avisar. Suma a alguien a tu familia primero.",
SosBlock.tsx:49: sos_off: "Tu SOS está apagado. Enciéndelo en Ajustes, Familia y amigos, tarjeta CUIDADO.",
SosBlock.tsx:194: accessibilityHint="Mantenlo apretado 3 segundos para avisarle a tu familia"
SosBlock.tsx:241: accessibilityHint="Mantenlo apretado 3 segundos para avisarle a tu familia"
SosBlock.tsx:283: Mantén apretados los dos botones de volumen durante 3 segundos, aunque la pantalla esté apagada. Para activarlo toca el botón, busca «Ojo Guard SOS» en Accesibilidad y actívalo. Solo mira los botones de volumen: no lee la pantalla.
sosTask.ts:138: ? "No hay nadie a quien avisar: suma a alguien a tu familia."
sosTask.ts:140: ? "Tu SOS está apagado. Enciéndelo en Ajustes, Familia y amigos."
TarjetaSaludPantalla.tsx:662: {campo("Otros medicamentos (los que tomas de vez en cuando)", b.otrosMedicamentos, (v) => cambiar("otrosMedicamentos", v), { multilinea: true, max: 300 })}
VerificarIdentidad.tsx:428: "Celular quieto, a la altura de los ojos, y solo tú en la imagen.",

```
