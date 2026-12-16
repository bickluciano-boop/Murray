# Ojo Guard: cambios a la presentacion e instalacion (prueba del 16/12/2026)

Lista que paso Luciano despues de probar hoy (16/12/2026) la instalacion completa en iPhone por TestFlight (build 0.9.1), como cliente nuevo.
Salio pantalla por pantalla. La prioridad es el mapa. Estado: SOLO ANOTADO, nada aplicado todavia (ver "Estado" al final).

## General
- Recorrido mas corto y calido, con foto o dibujo en cada pantalla (como la app de meditacion).
- Una sola idea por pantalla. Presentacion de 3 pantallas como mucho.
- Boton "Saltar" o "Mas tarde" visible en todas las pantallas.
- Pasar todo al voseo: "mira", "pedi", "podes", "compartis".
- Sacar "Version 0.9.1" de las pantallas del cliente.
- Sacar "Ojo Guard MS" (nombre interno) de pantallas y mails.
- Agregar ingles a la app (con el telefono en ingles hoy sale todo en espanol).
- Cuenta de pasos coherente (paso de "3 de 4" a "6 de 6").

## Presentacion
1. "Cuida a tu familia": dejar el titulo. Separar mapa, SOS y avisos de Casa/Colegio, una por pantalla con frase corta. Mapa con calles con nombre y alguna plaza, sin recargar.
2. "Protege tus dispositivos": los iconos parecen botones y no hacen nada. Dibujo del telefono en el centro con auriculares, reloj, llave del auto, iPad, llavero alrededor. Cambiar "Evidencia" por "Foto del intruso". La foto con 10 segundos de audio merece su propia pantalla.
3. "Cuida a quien mas lo necesita": buen titulo. Dejar solo las tarjetas (sacar las vinetas repetidas), sumar tarjeta de aviso de bateria o sin senal, sacar el reloj de caidas "proximamente" hasta que este listo, foto o dibujo de una persona mayor.
4. "Todo listo para empezar": se contradice. Cambiar a "Un ultimo paso", con los dos permisos como circulos vacios que se tildan al aceptarlos. "Tu circulo" no es un permiso.

## Cuenta e ingreso
- El orden confunde: la pantalla anterior prometia permisos y aparece la cuenta.
- Ofrecer "Continuar con Apple", "Continuar con Google" y correo (si hay Google en iPhone, Apple exige el de Apple).
- Prueba gratis de 7 dias (en vez de 3), en una linea simple "Probala gratis 7 dias". Cambiarla tambien en el App Store si aplica. Aviso un dia antes de que termine.
- Sacar el texto de "otro administrador". Sacar la numeracion 1 y 2.
- Linea bajo el correo: "Solo lo usamos para que entres, nada de spam".
- Correo y codigo en dos pasos: primero correo y "Enviarme el codigo", despues el codigo.
- Cambiar "Si el correo esta registrado" por "Te mandamos el codigo a tu correo".
- Lo bueno: entrar sin contrasena, boton de ayuda, aviso de revisar correo no deseado.

## Mail del codigo
- Titulo: "Tu codigo para entrar a Ojo Guard" en vez de "vincular tu telefono".
- Marcar el mail como espanol en su codigo (Gmail ofrece traducirlo).
- Lo bueno: llega rapido, codigo grande, vence en 15 minutos, link al panel.

## Foto de perfil
- Nombre y foto juntos en una sola pantalla, una sola vez. Agregar "Mas tarde".
- Texto: "La ve tu circulo en el mapa. Podes cambiarla cuando quieras."

## "Preparar este telefono" (paso 6 de 6)
- Sacarla del recorrido. "Modo administrador", "la empresa" y "evidencia" suenan a app de oficina.
- Vuelve a pedir la foto. "Borrar mi cuenta" va solo en Perfil.
- No hay boton para seguir ni para saltar: cada pantalla necesita un boton grande abajo.
- Al poner el nombre aparece todo el menu de ajustes y "Activar Ojo Guard" queda al final.
- Todo lo de ajustes (estado del dispositivo, datos, apariencia, claves, evidencia, cercania, preferencias, envios pendientes, agregar personas) va a la pestana Ajustes, con valores por defecto.
- Palabras tecnicas a cambiar: "Pantalla OLED", "Modo preventivo", "clave senuelo", "Ojo Guard MS - Telefono principal".
- Final propuesto: nombre y foto, boton grande "Activar Ojo Guard", bienvenida con el mapa.
- Consejos para proteger el iPhone contra robo: mostrarlos despues de activar, como sugerencia aparte.
- Tarjeta "Completa tu proteccion" en la pantalla principal, con 2 o 3 pasos. Los permisos se piden cuando hacen falta (ej. Bluetooth al agregar auriculares).

## Claves
- Sacar el teclado numerico como pantalla de inicio: la app funciona cerrada. Para entrar, Face ID en iPhone; en Android huella o cara (o el PIN del telefono).
- El teclado senuelo aparece solo en modo perdido.
- Pedir la clave de seis numeros recien al activar el modo perdido por primera vez.
- Nombres: "Tu clave" (administrador) y "Clave trampa" (senuelo): "Si alguien la usa, parece que entra, pero se le saca una foto".

## Permisos de ubicacion
- Pantalla propia antes del cartel de Apple, con dibujo, explicando para que sirve.
- Primer cartel: "Para que tu familia te vea en el mapa y puedas encontrar tu telefono si lo perdes."
- Cartel "Permitir siempre": sacar "Ojo Guard MS", "el titular" y "compartes". Propuesta: "Asi podes encontrar tu telefono aunque la app este cerrada, y tu familia te ve en el mapa."
- "Falta ubicacion en segundo plano": titulo "Sin esto, no vas a poder encontrar tu telefono si te lo roban", botones "Activar ahora" y "Mas tarde".

## Face ID y teclado
- Permiso de Face ID: "Para que solo vos puedas abrir Ojo Guard, con tu cara." (sacar "titular autorizado" y "Modo Seguro").
- Teclado "Ingresa el codigo": mostrarlo solo si falla Face ID. Hoy pide codigo y ademas Face ID.
- Sacar version y numero de build de la esquina inferior.

## Mapa (PRIORIDAD)
- Al abrir el mapa aparece un cartel de iOS en ingles: "ojo-guard-ms-api.bickluciano.workers.dev would like to use your current location". Parece estafa y vuelve a aparecer cada vez que se toca el boton de centrar, aunque ya se dio Allow. Causa probable: el mapa es una pagina web dentro de la app y pide la ubicacion por su cuenta. Arreglo: que la app nativa le pase la ubicacion al mapa.
- Despues de dar permisos, el mapa sigue en "Todavia no hay ubicaciones" y la tarjeta dice "sin ubicacion" aunque arriba dice "En linea". Mandar la primera ubicacion sola al activar y abrir centrado en el usuario con su foto.
- El aviso "Toca Ubicar ahora" nombra un boton que solo esta dentro de la tarjeta del telefono.
- La lista de dispositivos solo aparece al tocar "Dispositivos": mostrarla abierta desde el inicio.
- Bateria: arriba 33%, en la tarjeta el icono vacio y sin numero.
- Tarjeta repite "sin ubicacion" y "Todavia sin ubicacion".
- Iconos de la derecha del mapa sin nombre (centrar, invitar, capas).
- Pestana "Panel": no se entiende que es, y esta resaltada igual que la activa.
- "Evidencia" -> "Foto del intruso". "Hoy" y "Un dia" se confunden: "Elegir dia".
- "Cerca": no se entiende cerca de que. "Margen de error +-10 m" -> "Precision: 10 metros". "Ubicacion recibida" que desaparezca sola.
- Al tocar Inicio el mapa recarga de cero (pantalla en blanco, "Cargando el mapa...", "Abriendo Ojo Guard MS..."). Debe quedar cargado; mientras actualiza, mostrar el ultimo mapa con la foto. Texto: "Cargando tu mapa".
- Lo bueno: despues de "Ubicar ahora", foto sobre el mapa, direccion, "hace 13 s", "Como llegar", y los botones con icono y nombre. Esa deberia ser la pantalla al terminar de instalar.

## Invitar a alguien
- Lo bueno: preguntas simples con ejemplos; cada rol explica que puede hacer la otra persona.
- Voseo: "a ti", "para ti", "Tu puedes", "Tu eres" -> "a vos", "para vos", "Podes", "Sos".
- "Amigo" queda cortada abajo: achicar tarjetas para que se vean las tres.
- Boton para elegir el nombre desde los contactos.
- "Crear invitacion" -> "Enviar invitacion", que abra WhatsApp o mensajes con el link listo.

## Mails
- Llegan muchos mails durante la instalacion (codigo, telefono vinculado, solicitud de ubicacion, ubicacion recibida). Por mail solo el codigo y avisos graves (ej. intento de desbloqueo); el resto como aviso dentro de la app.

## Perfil
- Bien ubicados: nombre, foto y "Borrar mi cuenta" (moverlo al final).
- "Verificar mi identidad": una linea que explique para que sirve.
- "Quitar mi nombre": sobra.
- "Estado del dispositivo": sacarlo de Perfil y llevarlo a Ajustes como cuadrito "Mi telefono", solo bateria, ubicacion y ultima conexion.

## Ajustes
- Bien: grilla de cuadritos.
- Unificar "Ajustes" (pestana) y "Configuracion" (titulo).
- "Evidencias" -> "Fotos del intruso". "Diagnostico": esconderlo o "Ayuda tecnica".
- Unificar estilo de iconos (Salud y Reloj en color lleno, el resto dorado de linea).
- Buscador: lupita arriba a la derecha en vez de la barra grande. Adentro esta bien. Voseo: "Que queres buscar?". "Actualizar": sacarlo en iPhone (llega por App Store), dejarlo solo en Android.

## Estado (16/12/2026)
Anotado tal cual lo paso Luciano (sin acentos, como los generadores). Nada aplicado. Varios puntos son DECISIONES de producto que hay que confirmar con Luciano antes de tocar codigo
(ingreso con Apple/Google, prueba gratis de 7 dias y su configuracion en App Store, ingles, sacar el teclado numerico como inicio y pasar a Face ID, reducir mails). El resto son textos, voseo y acomodo de pantallas.
