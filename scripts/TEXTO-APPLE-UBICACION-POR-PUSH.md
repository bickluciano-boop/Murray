# Texto para consultarle a Apple: ubicación a pedido en iPhone (Location Push Service Extension)

Preparado el 21/12/2026 a pedido de Luciano ("averiguaría en Apple cómo podemos mejorar esa opción, ya que la app es de seguridad").
**Es un borrador: no se manda hasta que Luciano lo revise y diga que sí.** Lo manda quien es el Account Holder (Luciano, lubick@me.com).

## ACTUALIZACIÓN (21/12/2026, mirando el portal con Luciano)

En el portal, "Location Push Service Extension" aparece en la lista normal de Capabilities del App ID `app.ojoguard.mobile` con una casilla
que se puede tildar, y NO figura en la pestaña "Capability Requests" (en esa lista, entre "Increased Performance Headroom" y "Main Camera
Access" no hay nada de ubicación). O sea: por lo que se ve, hoy NO hace falta pedírselo a Apple por formulario. Por eso este mensaje
quizás no haga falta mandarlo; queda como borrador por si, al probar la extensión en un iPhone real, Apple la rechaza o pide explicación.
Sigue sin verificarse: que funcione con la app cerrada o en segundo plano.

## Qué se quiere conseguir

Hoy, cuando alguien de la familia pide "Ubicar" a un iPhone con Ojo Guard en segundo plano (o con la app cerrada), el pedido queda
en cola y se ejecuta recién cuando la persona abre la app (comprobado el 21/12/2026: el pedido llegó al iPhone cuando se abrió la app).
Apple tiene una herramienta pensada para esto: la **Location Push Service Extension** (permiso `com.apple.developer.location.push`).
Según la página de Apple, el permiso sirve para "que una app de ubicación compartida consulte la ubicación de alguien en respuesta a una
notificación push" (texto de developer.apple.com/documentation/bundleresources/entitlements/com.apple.developer.location.push).

## Lo que NO está confirmado (antes de mandar)

- Si hoy hay que pedirle el permiso a Apple o se habilita desde Xcode/portal: la página de Apple no lo aclara; en el foro de
  desarrolladores hay mensajes viejos que hablan de un formulario y uno de 2025 que dice que el portal ya no ofrece la opción. Por eso
  el texto de abajo **pregunta** en vez de afirmar. Mirar primero developer.apple.com → Account → Certificates, Identifiers & Profiles →
  Identifiers → `app.ojoguard.mobile` → Capabilities: si aparece "Location Push Service Extension", se puede tildar sin pedir nada.
- Que el usuario deba dar permiso de ubicación "Siempre" (lo dijo una respuesta de Apple en el foro en 2021; no está en la página del permiso).
- Si con la app hecha con Expo se puede agregar la extensión sin salir de EAS Build (requiere un target nativo; hay que investigarlo; no está probado).
- Que la extensión funcione con la app cerrada/en segundo plano en iOS actuales: se prueba en un iPhone real; nada de esto se afirma hasta probarlo.

## Datos que tienen que coincidir con el pedido anterior

- App: Ojo Guard, Bundle ID `app.ojoguard.mobile`.
- Team: LUCIANO JULIAN BICK, Team ID `8XZ6R7M4A9`.
- Pedido anterior (Alertas críticas): Request ID `7R4MM73U2Y`, seguimiento con ID de caso `103014179747` (confirmar el último dígito con el mail de Apple).

## Antes de mandar, que Luciano confirme que cada frase es cierta en el producto

(las marcadas con ✔ salen de las reglas ya decididas en las notas; si alguna cambió, se corrige el texto)

- ✔ El pedido de ubicación solo lo puede hacer el titular de la cuenta o el adulto que la persona aceptó por invitación; no hay "amigos".
- ✔ La persona recibe aviso (notificación/correo) cuando se pide algo sobre su teléfono. **Ubicar** puede mostrar quién lo pidió: confirmar si el aviso de "Ubicar" sale siempre.
- ✔ La persona ve en su app quién tiene acceso (lista visible) y puede salir de la familia.
- Confirmar: ¿la persona puede pausar la ubicación? (las notas dicen que hay "Mi ubicación: pausar 1 hora/reanudar").

## Asunto

```
Question about the Location Push Service Extension entitlement (app.ojoguard.mobile, Team 8XZ6R7M4A9)
```

## Mensaje (en inglés, para Apple)

```
Hello,

I am the Account Holder of Team 8XZ6R7M4A9 (LUCIANO JULIAN BICK) and the developer of Ojo Guard
(Bundle ID app.ojoguard.mobile), a personal and family safety app for iPhone and Android.

I would like to ask how to use the Location Push Service Extension
(com.apple.developer.location.push) for our app, and whether this entitlement has to be
requested from Apple or can be enabled directly for the App ID.

What we need and why
In Ojo Guard, people join a family circle by invitation and acceptance. An adult account holder can
ask a family member's phone to report its current location. Today, when the family member's iPhone has
the app in the background or closed, that request waits until the person opens the app, which defeats
the purpose of a safety feature: the request matters most when the person is not answering.
We would like to use a location push so that, in response to that request, the extension can ask the
system for the device's current location once and send it to our server, using the standard
Core Location permission the user has already granted (Always).

How people stay in control
- The family circle exists only by invitation and acceptance; the person can see who has access
  and can leave the circle.
- The person is notified when a request is made about their phone.
- [CONFIRM BEFORE SENDING: the person can pause location sharing from the app.]
- The feature is used only for the family members' own location requests, never for advertising
  or any other purpose.

Questions
1. Is the Location Push Service Extension entitlement available to an app like ours (a family safety
   app), and what is the current process to get it (request form, or enable it in the developer account)?
2. Is there anything else we should know about eligibility, review, or the location permission the
   user must grant (for example "Always")?
3. Is there any other Apple-supported way for a family safety app to obtain a fresh location from an
   iPhone on request when the app is not in the foreground?

Thank you very much for your help.

Luciano Julian Bick
lubick@me.com
```

## Si Apple contesta o pide más datos

Responder corto y sin inventar: es una app de seguridad personal/familiar, el pedido lo inicia una persona de la familia, la persona
afectada recibe aviso y puede ver quién tiene acceso. Si piden capturas: la lista de acceso y la tarjeta del mapa. Si dicen que sí:
anotar el permiso, qué cambia en `app.json`/build (extensión nativa) y recién ahí pedirle a Luciano el OK para una build de iPhone.
