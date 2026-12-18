# Pruebas de la build 93 (iPhone) y 224/225 (Android) — 18/12/2026

Marcar cada una como OK / falla (y qué dijo la pantalla). Actualizar desde TestFlight y mirar que diga build 93 (la 92 ya está probada en el mapa).
Cuando vayas a sacar capturas: tapar mapas, direcciones, caras y mails.

## Entrar (lo nuevo de la 93)
1. Tocar en el CENTRO de la pantalla negra: pide la cara (Face ID).
2. Tocar cerca del COSTADO izquierdo y del derecho (más o menos el quinto de cada lado): se abre el teclado numérico directo, SIN pedir la cara.
3. Con la cara fallida (tapar el sensor): ¿aparece "Usar clave" en la pantalla de Face ID? Si no aparece, anotar qué botones se ven (sacar captura).
4. Clave correcta en el teclado: entra directo a Ajustes (sin segundo Face ID).
5. Un error de clave: se perdona. Segundo error seguido: foto delantera + trasera y audio (una sola vez).

## El mapa (lo nuevo de la 92)
6. Abrir el mapa: NO sale el cartel "ojo-guard-ms-api… would like to use your current location".
7. En el mapa sigue apareciendo "De vos X km" para las personas y tu marca.
8. Cerrar el mapa y volver a abrirlo: sigue mostrando tu posición (sin cartel).
9. El mapa no se recarga solo cada pocos segundos.

## Activación (primera vez, teléfono nuevo o reactivando)
10. Después de elegir clave y permisos: aparece "Último paso: revisar permisos". Encima NO sale el cartel viejo "Sin esto, no vas a poder encontrar tu teléfono…".
11. "Permitir lo que falta" pide micrófono y «Siempre»; todo verde -> "Entrar a Ojo Guard".

## Android (APK nuevo; primera vez que corre todo esto en Android)
12. Mismas pruebas 1–11 en un Android (los textos dicen "Ubicación todo el tiempo" y "Abrir configuración de Android").
13. En Android: el mapa muestra "De vos X km" y no pide permiso de ubicación del sitio.
