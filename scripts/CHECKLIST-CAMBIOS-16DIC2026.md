# Checklist de los cambios de la prueba del 16/12/2026 (estado al 17/12/2026)

Leyenda: [x] hecho · [~] hecho a medias · [ ] pendiente · (P) probado por Luciano en el iPhone · (B) ya en el código, sale en la build que se está sacando el 17/12 (sin probar en teléfono)
Base: build 85 (probada). Después de la 85 hubo una build con las 4 ilustraciones 3D de la presentación (la instalaste el 17/12; no anoté su número).

## Presentación (4 pantallas como máximo)
- [x] Recorrido más corto: 4 pantallas (Familia, Dispositivos, Cuida a quien más lo necesita, Un último paso) (P)
- [x] Una ilustración 3D en cada pantalla, una sola idea por pantalla (P)
- [x] Voseo en los textos de la presentación (P)
- [x] Dispositivos con notebook, reloj, auriculares, llaves "y más: te avisamos…" (B)
- [x] Cuida a quien más lo necesita con reloj de caídas como "Próximamente" (B)
- [~] "Un último paso": texto cambiado (P); falta que los dos círculos se tilden al aceptar (la imagen es fija)
- [ ] Botón "Saltar" / "Más tarde" visible en la presentación
- [ ] Explicar en contexto (al entrar a cada función) lo que se sacó de la presentación: mapa, SOS, avisos Casa/Colegio, "si perdés el teléfono", foto del intruso
- [ ] Sacar "Versión 0.9.1" de todas las pantallas (ya salió de Crea tu cuenta y Preparar este teléfono (B); falta la esquina inferior)

## Cuenta e ingreso
- [x] Crea tu cuenta: "Probala gratis una semana" en una línea, sin tarjeta de 3 días, sin "otro administrador", sin numeración 1 y 2, sin versión, "Solo lo usamos para que entres, nada de spam", botón "Enviarme el código" (B)
- [ ] Vencimiento real de la prueba (hoy es solo un texto: el servidor no la vence), aviso un día antes, configuración en App Store
- [ ] Continuar con Apple / Google (proyecto aparte: servidor + configuración, las claves solo en tu terminal)
- [ ] Correo y código en dos pasos
- [ ] Orden de pantallas (la anterior promete permisos y aparece la cuenta)

## Mail del código
- [ ] Título "Tu código para entrar a Ojo Guard"
- [ ] Marcar el mail como español (lang es)

## Foto de perfil
- [x] Botón "Más tarde" y texto "La ve tu círculo en el mapa. Podés cambiarla cuando quieras." (B)
- [ ] Nombre y foto juntos en una sola pantalla (hoy el nombre que se pide es el del teléfono)

## "Preparar este teléfono"
- [x] "Paso 4 de 4" (decía 6 de 6) (B)
- [x] Sin "Modo administrador", "la empresa" ni versión; frase simple (B)
- [x] Solo nombre y correo del teléfono y el botón "Activar Ojo Guard"; ajustes, foto y "Borrar mi cuenta" fuera de esta pantalla (B)
- [ ] Palabras técnicas en Ajustes: "Pantalla OLED", "Modo preventivo", "clave señuelo", "Ojo Guard MS - Teléfono principal"
- [ ] Consejos "Protege tu iPhone contra robo" como sugerencia aparte, después de activar
- [ ] Tarjeta "Completa tu protección" en la pantalla principal
- [ ] Final: bienvenida con el mapa

## Claves
- [ ] Sacar el teclado numérico como pantalla de inicio (Face ID / huella)
- [ ] Teclado señuelo solo en modo perdido; clave de seis números recién al activar el modo perdido
- [ ] Nombres "Tu clave" y "Clave trampa"

## Permisos de ubicación
- [x] Textos de los carteles de iOS: ubicación al usar y "Permitir siempre" (B)
- [ ] Pantalla propia con dibujo antes del cartel de Apple
- [ ] "Falta ubicación en segundo plano": nuevo título y botones "Activar ahora" / "Más tarde"

## Face ID y teclado
- [x] Texto del permiso de Face ID (B)
- [ ] Teclado "Ingresá el código" solo si falla Face ID
- [ ] Sacar versión y número de build de la esquina inferior

## Mapa (prioridad)
- [x] Sin cartel de iOS en inglés (P, build 84/85)
- [x] Ubicación al abrir la app, aunque no haya familia (P, build 85)
- [x] Pestaña Panel neutra (P, build 85)
- [x] Sin X en el Inicio; "Cargando tu mapa"; sin cartel "Abriendo Ojo Guard" (P)
- [x] Panel publicado: "Foto del intruso" (antes Evidencia), "Precisión: N metros", "Cerca de vos", "Elegir día", aviso "Toca un dispositivo y después Ubicar ahora", sin "sin ubicación" repetido, solo íconos a la derecha sin "Capas" duplicado, botones de los cuadros siempre a la vista
- [~] Mapa que no recarga al volver a Inicio: aceptado como está (carga ~10 s con "Cargando tu mapa")
- [ ] Lista de dispositivos abierta desde el inicio
- [ ] Batería: ícono vacío en la tarjeta (en la 84 se vio 43 %; falta revisar caso sin dato)
- [ ] "Ubicación recibida" que desaparezca sola (verificar si entró en el lote 1c)
- [ ] Mapa con calles con nombre (idea para después)

## Invitar a alguien
- [ ] Voseo ("a vos", "Podés", "Sos")
- [ ] Achicar tarjetas para que se vea "Amigo"
- [ ] Elegir el nombre desde los contactos
- [ ] "Crear invitación" → "Enviar invitación" con WhatsApp/mensajes y el link listo

## Mails
- [ ] Por mail solo el código y avisos graves; el resto como aviso dentro de la app

## Perfil
- [x] "Estado del dispositivo" plegable (hecho el 9/12; falta moverlo a Ajustes como "Mi teléfono")
- [ ] "Borrar mi cuenta" al final; "Verificar mi identidad" con una línea que explique para qué; sacar "Quitar mi nombre"

## Ajustes
- [ ] Unificar "Ajustes" y "Configuración"; "Evidencias" → "Fotos del intruso"; "Diagnóstico" → "Ayuda técnica"
- [ ] Iconos del mismo estilo; buscador con lupita; voseo "¿Qué querés buscar?"; sacar "Actualizar" en iPhone

## General
- [ ] Voseo en toda la app (hecho en lo nuevo; no revisé el resto)
- [ ] Sacar "Ojo Guard MS" de pantallas y mails (en el mapa ya salió "Abriendo Ojo Guard MS")
- [ ] Inglés / idioma según el teléfono (se hace al final, cuando el español esté definitivo)
