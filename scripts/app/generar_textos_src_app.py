# Genera scripts/aplicar-textos-familia-app.ps1 (tanda 4a) y scripts/aplicar-textos-perfil-app.ps1 (tanda 4b): voseo y sin "Ojo Guard MS" a la vista en los archivos de src\ (app, PROXIMA build).
# Base: lectura de SOLO LECTURA que pego Luciano (scripts/TEXTOS-SRC-21DIC2026.md + segunda lectura con las lineas largas completas).
# 4a: Familia, SOS, proteccion, permisos, buscador, grupos de Ajustes, avisos. 4b: presentacion, perfil, identidad, borrar cuenta, salud, actualizar, reloj, errores de validacion.
# Cada ancla tiene que aparecer EXACTAMENTE una vez en su archivo (el instalador lo comprueba antes de tocar nada). El MENSAJE final NO lleva comillas dobles adentro.
import re
R = '/home/user/Murray/scripts/'
base = open(R + 'aplicar-version-captura-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
def psq(s):
    return "'" + s.replace("'", "''") + "'"

FAM = 'src\\FamiliaPantalla.tsx'
FSE = 'src\\FamilySection.tsx'
MAP = 'src\\MapaEnApp.tsx'
MIN = 'src\\MiNombre.tsx'
SOS = 'src\\SosBlock.tsx'
STK = 'src\\sosTask.ts'
PRB = 'src\\ProteccionBlock.tsx'
PRO = 'src\\proteccion.ts'
PRR = 'src\\ProteccionReforzadaTarjeta.tsx'
TPE = 'src\\TarjetaPermisos.tsx'
TSE = 'src\\TarjetaSaludEntrada.tsx'
BRT = 'src\\backgroundRemoteTask.ts'
LIV = 'src\\liveLocation.ts'
GRU = 'src\\GruposConfiguracion.tsx'
IND = 'src\\indiceBusqueda.ts'
BUS = 'src\\BuscadorAjustes.tsx'
CHE = 'src\\PaginaChequeo.tsx'
BIE = 'src\\Bienvenida.tsx'
ARR = 'src\\ArranqueIdentidad.tsx'
FOT = 'src\\FotoPerfil.tsx'
BOR = 'src\\BorrarCuenta.tsx'
TSP = 'src\\TarjetaSaludPantalla.tsx'
VER = 'src\\VerificarIdentidad.tsx'
ACT = 'src\\PaginaActualizar.tsx'
REL = 'src\\RelojCaidasAviso.tsx'
DOM = 'src\\domain.ts'

# ---------------------------------------------------------------- 4a
A = [
    # --- FamiliaPantalla.tsx
    (FAM, 'sos unica persona (otro)', 'Eres la única persona que recibe el SOS de ${nombre}. Pídele que sume a otra antes de apagarlo.', 'Sos la única persona que recibe el SOS de ${nombre}. Pedile que sume a otra antes de apagarlo.'),
    (FAM, 'sos unica persona (yo)', 'es la única persona que recibe tu SOS. Suma a otra antes de sacarla.', 'es la única persona que recibe tu SOS. Sumá a otra antes de sacarla.'),
    (FAM, 'No recibes el SOS', 'No recibes el SOS de ${nombre}.', 'No recibís el SOS de ${nombre}.'),
    (FAM, 'Lo apagaste tu', '"Lo apagaste tú"', '"Lo apagaste vos"'),
    (FAM, 'separador tu (1)', '${MAYUS} \\u2192 TÚ', '${MAYUS} \\u2192 VOS'),
    (FAM, 'separador tu (2)', 'TÚ \\u2192 ${MAYUS}', 'VOS \\u2192 ${MAYUS}'),
    (FAM, 'etiqueta TU', 'marginBottom: 8, marginTop: 4 }}>TÚ</Text>', 'marginBottom: 8, marginTop: 4 }}>VOS</Text>'),
    (FAM, 'Recibes su SOS', 'titulo="Recibes su SOS"', 'titulo="Recibís su SOS"'),
    (FAM, 'Lo tuyo si lo puedes cortar', 'Lo tuyo sí lo puedes cortar.', 'Lo tuyo sí lo podés cortar.'),
    (FAM, 'Si lo apagas', 'Si lo apagas, tu SOS no le va a llegar a nadie', 'Si lo apagás, tu SOS no le va a llegar a nadie'),
    (FAM, 'Servicios opcionales prendes/apagas', 'Servicios opcionales: los prendes y los apagas tú.', 'Servicios opcionales: los prendés y los apagás vos.'),
    (FAM, 'Te avisa a ti', 'Te avisa a ti si tu batería baja de 15%.', 'Te avisa a vos si tu batería baja de 15%.'),
    (FAM, 'oyes bien (Android)', 'Si no oyes bien, el teléfono puede avisarte', 'Si no oís bien, el teléfono puede avisarte'),
    (FAM, 'destello Android', 'Destello: en Ajustes → Accesibilidad busca «flash»', 'Destello: en Ajustes de Android → Accesibilidad buscá «flash»'),
    (FAM, 'vibracion Android', 'Vibración: deja el teléfono en «vibrar»', 'Vibración: dejá el teléfono en «vibrar»'),
    (FAM, 'oyes bien (iPhone)', 'Si no oyes bien, el iPhone puede avisarte', 'Si no oís bien, el iPhone puede avisarte'),
    (FAM, 'destello iPhone', 'Destello: Ajustes → Accesibilidad → Audio y visual', 'Destello: Ajustes del iPhone → Accesibilidad → Audio y visual'),
    (FAM, 'vibracion iPhone', 'Vibración: Ajustes → Sonidos y vibraciones', 'Vibración: Ajustes del iPhone → Sonidos y vibraciones'),
    (FAM, 'No oyes bien los avisos', '{abierta ? "Ocultar" : "¿No oyes bien los avisos?"}', '{abierta ? "Ocultar" : "¿No oís bien los avisos?"}'),
    (FAM, 'Buen dia: Suma / Prueba', 'Suma a alguien antes de prender el Buen día." : "No se pudo guardar. Prueba de nuevo."', 'Sumá a alguien antes de prender el Buen día." : "No se pudo guardar. Probá de nuevo."'),
    (FAM, 'menor SOS: Prueba', 'Con un menor no se puede apagar el SOS." : "No se pudo guardar. Prueba de nuevo."', 'Con un menor no se puede apagar el SOS." : "No se pudo guardar. Probá de nuevo."'),
    (FAM, 'No se pudo avisar: Prueba', '"No se pudo avisar. Prueba de nuevo."', '"No se pudo avisar. Probá de nuevo."'),
    (FAM, 'medicamento guardar: Prueba', '"No se pudo guardar. Prueba de nuevo.",', '"No se pudo guardar. Probá de nuevo.",'),
    (FAM, 'prender este aviso: Suma', 'Suma a alguien antes de prender este aviso.', 'Sumá a alguien antes de prender este aviso.'),
    (FAM, 'Puedes cargar hasta', 'Puedes cargar hasta ${actual.max.items} medicamentos.', 'Podés cargar hasta ${actual.max.items} medicamentos.'),
    (FAM, 'Escribe el nombre del medicamento', '"Escribe el nombre del medicamento."', '"Escribí el nombre del medicamento."'),
    (FAM, 'Agrega al menos una hora', '"Agrega al menos una hora con «Agregar esta hora»."', '"Agregá al menos una hora con «Agregar esta hora»."'),
    (FAM, 'Elige al menos un dia', '"Elige al menos un día de la semana."', '"Elegí al menos un día de la semana."'),
    (FAM, 'Dejas de recibir recordatorio', '"Dejas de recibir su recordatorio."', '"Dejás de recibir su recordatorio."'),
    (FAM, 'Recordatorios opcionales', 'Recordatorios opcionales: los cargas y los apagas tú. A cada hora te llega un solo aviso con todos los medicamentos de esa hora; toca «Lo tomé» para confirmar.', 'Recordatorios opcionales: los cargás y los apagás vos. A cada hora te llega un solo aviso con todos los medicamentos de esa hora; tocá «Lo tomé» para confirmar.'),
    (FAM, 'Toca una hora de la lista', 'Toca una hora de la lista y gira la rueda para cambiarla.', 'Tocá una hora de la lista y girá la rueda para cambiarla.'),
    (FAM, 'Elige la hora y toca', 'Elige la hora y toca «Agregar esta hora». Puedes poner varias. Si tomas varios medicamentos a la misma hora, carga cada uno con esa hora: te llega un solo aviso.', 'Elegí la hora y tocá «Agregar esta hora». Podés poner varias. Si tomás varios medicamentos a la misma hora, cargá cada uno con esa hora: te llega un solo aviso.'),
    (FAM, 'Toca los dias', 'Toca los días en que lo tomas.', 'Tocá los días en que lo tomás.'),
    (FAM, 'codigo vencido: Pide', 'code_not_found_or_expired: "Ese código no existe o ya venció. Pide uno nuevo."', 'code_not_found_or_expired: "Ese código no existe o ya venció. Pedí uno nuevo."'),
    (FAM, 'unauthorized: sin Ojo Guard MS', 'unauthorized: "Este teléfono no está vinculado con Ojo Guard MS."', 'unauthorized: "Este teléfono no está vinculado al panel de Ojo Guard."'),
    (FAM, 'conectar: sin Ojo Guard MS / Prueba', '"No se pudo conectar con Ojo Guard MS. Prueba de nuevo."', '"No se pudo conectar con el panel de Ojo Guard. Probá de nuevo."'),
    (FAM, 'Dejas de ver a esa familia', '"Dejas de ver a esa familia en el mapa y ellos dejan de verte.', '"Dejás de ver a esa familia en el mapa y ellos dejan de verte.'),
    (FAM, 'Vincula este telefono (familia)', 'Vincula este teléfono con Ojo Guard MS (en Ajustes, en «Ojo Guard MS») para ver a tu familia.', 'Vinculá este teléfono con el panel de Ojo Guard (en Ajustes, en «Panel de Ojo Guard») para ver a tu familia.'),
    (FAM, 'ubicacion contigo', '"personas comparten"} su ubicación contigo', '"personas comparten"} su ubicación con vos'),
    (FAM, 'Para sumar a alguien: toca / escribe', '"Para sumar a alguien, toca «Sumar» en el mapa del Inicio o escribe abajo el código de tu familia."', '"Para sumar a alguien, tocá «Sumar» en el mapa del Inicio o escribí abajo el código de tu familia."'),
    (FAM, 'Compartes con lista', 'Compartes tu ubicación con ${listaDeNombres(people.map((p) => p.name))}.', 'Compartís tu ubicación con ${listaDeNombres(people.map((p) => p.name))}.'),
    (FAM, 'Compartes con tu familia', '"Compartes tu ubicación con tu familia."', '"Compartís tu ubicación con tu familia."'),
    (FAM, 'Puedes pausarlo', 'Puedes pausarlo un rato y volver a compartir cuando quieras.', 'Podés pausarlo un rato y volver a compartir cuando quieras.'),
    (FAM, 'Enciendelo en la tarjeta CUIDADO', 'Enciéndelo en la tarjeta CUIDADO.', 'Encendelo en la tarjeta CUIDADO.'),
    (FAM, 'Si alguien te invito: escribe aqui', 'Si alguien te invitó, escribe aquí el código de 6 letras o números que te mandó.', 'Si alguien te invitó, escribí acá el código de 6 letras o números que te mandó.'),
    # --- FamilySection.tsx
    (FSE, 'codigo vencido: Pide', 'code_not_found_or_expired: "Ese código no existe o ya venció. Pide uno nuevo."', 'code_not_found_or_expired: "Ese código no existe o ya venció. Pedí uno nuevo."'),
    (FSE, 'unauthorized: sin Ojo Guard MS', 'unauthorized: "Este teléfono no está vinculado con Ojo Guard MS."', 'unauthorized: "Este teléfono no está vinculado al panel de Ojo Guard."'),
    (FSE, 'conectar: sin Ojo Guard MS / Prueba', '"No se pudo conectar con Ojo Guard MS. Prueba de nuevo."', '"No se pudo conectar con el panel de Ojo Guard. Probá de nuevo."'),
    (FSE, 'Dejas de ver a esa familia', '"Dejas de ver a esa familia en el mapa y ellos dejan de verte.', '"Dejás de ver a esa familia en el mapa y ellos dejan de verte.'),
    (FSE, 'ubicacion contigo', 'su ubicación contigo', 'su ubicación con vos'),
    (FSE, 'Vincula este telefono', 'Vincula este teléfono con Ojo Guard MS (más abajo) para usar Familia.', 'Vinculá este teléfono con el panel de Ojo Guard (más abajo) para usar Familia.'),
    (FSE, 'Todavia no hay nadie: invitalo', 'Todavía no hay nadie. Para sumar a alguien, invítalo desde el mapa de Ojo Guard MS, o pídele a tu familia un código y escríbelo aquí abajo.', 'Todavía no hay nadie. Para sumar a alguien, invitalo desde el mapa del panel de Ojo Guard, o pedile a tu familia un código y escribilo acá abajo.'),
    (FSE, 'Compartes tu ubicacion', 'Compartes tu ubicación con tu familia. Tus tutores pueden ver dónde estás; siempre vas a ver aquí con quién la compartes.', 'Compartís tu ubicación con tu familia. Tus tutores pueden ver dónde estás; siempre vas a ver acá con quién la compartís.'),
    # --- MapaEnApp.tsx
    (MAP, 'Confirma tu identidad', '"Confirma tu identidad",', '"Confirmá tu identidad",'),
    (MAP, 'eres tu con tu DNI', 'primero confirmamos que eres tú con tu DNI y una selfie. Se hace una sola vez.', 'primero confirmamos que sos vos con tu DNI y una selfie. Se hace una sola vez.'),
    (MAP, 'Revisa que haya internet', 'Revisa que haya internet y prueba de nuevo.', 'Revisá que haya internet y probá de nuevo.'),
    (MAP, 'vincula este telefono con el panel', 'vincula este teléfono con Ojo Guard MS.', 'vinculá este teléfono con el panel de Ojo Guard.'),
    # --- MiNombre.tsx
    (MIN, 'guardar nombre: Revisa / intenta', '"No se pudo guardar el nombre. Revisa la conexión e intenta de nuevo."', '"No se pudo guardar el nombre. Revisá la conexión e intentá de nuevo."'),
    (MIN, 'placeholder quieres', 'placeholder="Cómo quieres que te vean"', 'placeholder="Cómo querés que te vean"'),
    # --- SosBlock.tsx
    (SOS, 'no_recipients: Suma', 'no_recipients: "No hay nadie a quien avisar. Suma a alguien a tu familia primero."', 'no_recipients: "No hay nadie a quien avisar. Sumá a alguien a tu familia primero."'),
    (SOS, 'sos_off: Enciendelo', 'sos_off: "Tu SOS está apagado. Enciéndelo en Ajustes, Familia y amigos, tarjeta CUIDADO."', 'sos_off: "Tu SOS está apagado. Encendelo en Ajustes, Familia y amigos, tarjeta CUIDADO."'),
    (SOS, 'unauthorized: sin Ojo Guard MS', 'unauthorized: "Este teléfono ya no está vinculado con Ojo Guard MS."', 'unauthorized: "Este teléfono ya no está vinculado al panel de Ojo Guard."'),
    (SOS, 'red: Revisa / prueba', 'red: "No se pudo mandar. Revisa la conexión y prueba de nuevo."', 'red: "No se pudo mandar. Revisá la conexión y probá de nuevo."'),
    (SOS, 'No se pudo mandar el SOS: Prueba', '"No se pudo mandar el SOS. Prueba de nuevo."', '"No se pudo mandar el SOS. Probá de nuevo."'),
    (SOS, 'Manten apretado (boton)', '>Mantén apretado 3 segundos<', '>Mantené apretado 3 segundos<'),
    (SOS, 'mantenlo apretado: avisa', 'mantenlo apretado 3 segundos y avisa a tu familia con tu ubicación', 'mantenelo apretado 3 segundos y avisá a tu familia con tu ubicación'),
    (SOS, 'Activado: manten apretados', 'Activado: mantén apretados los dos botones de volumen', 'Activado: mantené apretados los dos botones de volumen'),
    (SOS, 'Manten apretados: toca / busca / activalo', 'Mantén apretados los dos botones de volumen durante 3 segundos, aunque la pantalla esté apagada. Para activarlo toca el botón, busca «Ojo Guard SOS» en Accesibilidad y actívalo.', 'Mantené apretados los dos botones de volumen durante 3 segundos, aunque la pantalla esté apagada. Para activarlo tocá el botón, buscá «Ojo Guard SOS» en Accesibilidad y activalo.'),
    (SOS, 'interruptor gris: toca / elige', 'en la información de la app toca los tres puntos de arriba y elige «Permitir configuración restringida».', 'en la información de la app tocá los tres puntos de arriba y elegí «Permitir configuración restringida».'),
    (SOS, 'No interrumpir: abre / activa', 'abre esta pantalla y activa «Anular No interrumpir».', 'abrí esta pantalla y activá «Anular No interrumpir».'),
    (SOS, 'Atajos 1: crea / pega / llamalo', '1. En la app Atajos crea un atajo con la acción «Abrir URL», pega este enlace y llámalo «SOS Ojo Guard».', '1. En la app Atajos creá un atajo con la acción «Abrir URL», pegá este enlace y llamalo «SOS Ojo Guard».'),
    (SOS, 'Atajos 2: dile / elige / agregalo', '2. Para dispararlo: dile a Siri «SOS Ojo Guard»; o en Ajustes › Accesibilidad › Tocar › Tocar atrás elige ese atajo; o agrégalo como control en la pantalla de bloqueo.', '2. Para dispararlo: decile a Siri «SOS Ojo Guard»; o en Ajustes del iPhone › Accesibilidad › Tocar › Tocar atrás elegí ese atajo; o agregalo como control en la pantalla de bloqueo.'),
    # --- sosTask.ts
    (STK, 'no vinculado: sin Ojo Guard MS', '"Este teléfono no está vinculado con Ojo Guard MS."', '"Este teléfono no está vinculado al panel de Ojo Guard."'),
    (STK, 'Estoy bien: abre / toca', 'Si estás bien, abre Ojo Guard y toca «Estoy bien».', 'Si estás bien, abrí Ojo Guard y tocá «Estoy bien».'),
    (STK, 'nadie a quien avisar: suma', '"No hay nadie a quien avisar: suma a alguien a tu familia."', '"No hay nadie a quien avisar: sumá a alguien a tu familia."'),
    (STK, 'SOS apagado: Enciendelo', '"Tu SOS está apagado. Enciéndelo en Ajustes, Familia y amigos."', '"Tu SOS está apagado. Encendelo en Ajustes, Familia y amigos."'),
    (STK, 'Revisa / prueba / llama', '"Revisa la conexión y prueba de nuevo. Si es una emergencia, llama a emergencias."', '"Revisá la conexión y probá de nuevo. Si es una emergencia, llamá a emergencias."'),
    (STK, 'Android activado no responde', 'Apágalo y vuélvelo a prender en Accesibilidad, o haz el chequeo del Dr. Ojo Guard en Configuración > Familia.', 'Apagalo y volvelo a prender en Accesibilidad, o hacé el chequeo del Dr. Ojo Guard en Configuración > Familia.'),
    (STK, 'no va a sonar: Entra / toca', 'Entra a Ojo Guard, Configuración > Familia, y toca el botón de la sirena en el Dr. Ojo Guard para arreglarlo.', 'Entrá a Ojo Guard, Configuración > Familia, y tocá el botón de la sirena en el Dr. Ojo Guard para arreglarlo.'),
    (STK, 'Enlace de SOS: Abre / ve / copia', '"Abre Ojo Guard, ve a Configuración > Familia y copia de nuevo el enlace del SOS."', '"Abrí Ojo Guard, andá a Configuración > Familia y copiá de nuevo el enlace del SOS."'),
    # --- ProteccionBlock.tsx
    (PRB, 'alarma de prueba: revisa el volumen', 'Si no la oís, revisa el volumen de alarma', 'Si no la oís, revisá el volumen de alarma'),
    (PRB, 'No pude mandar la prueba: Revisa', 'No pude mandar la prueba. Revisa que las notificaciones estén permitidas.', 'No pude mandar la prueba. Revisá que las notificaciones estén permitidas.'),
    (PRB, 'Toca el boton de cada una', '"Hay cosas para arreglar. Toca el botón de cada una."', '"Hay cosas para arreglar. Tocá el botón de cada una."'),
    # --- proteccion.ts
    (PRO, 'titulo conexion', 'titulo: "Conexión con Ojo Guard MS"', 'titulo: "Conexión con el panel de Ojo Guard"'),
    (PRO, 'ya no vinculado', 'vinculado con Ojo Guard MS. Hay que vincularlo de nuevo desde el panel.', 'vinculado al panel de Ojo Guard. Hay que vincularlo de nuevo desde ahí.'),
    (PRO, 'servidor: Revisa / vuelve', 'Revisa que tengas internet y vuelve a hacer el chequeo.', 'Revisá que tengas internet y volvé a hacer el chequeo.'),
    (PRO, 'ubicacion revisar: tienes / elige', 'Solo se usa mientras tienes la app abierta. En los ajustes de la app, Ubicación, elige «Siempre».', 'Solo se usa mientras tenés la app abierta. En los ajustes de la app, Ubicación, elegí «Siempre».'),
    (PRO, 'ubicacion falta: elige', 'el SOS saldría sin tu posición. En los ajustes de la app, Ubicación, elige «Siempre».', 'el SOS saldría sin tu posición. En los ajustes de la app, Ubicación, elegí «Siempre».'),
    (PRO, 'gesto apagado: Activa', 'los botones de volumen no piden ayuda. Activa «Ojo Guard SOS» en Accesibilidad.', 'los botones de volumen no piden ayuda. Activá «Ojo Guard SOS» en Accesibilidad.'),
    (PRO, 'gesto: Pruebalo / manten', 'Pruébalo con una vibración: mantén los dos botones de volumen 3 segundos.', 'Probalo con una vibración: mantené los dos botones de volumen 3 segundos.'),
    (PRO, 'gesto caido: Apaga / vuelvelo', 'Apaga «Ojo Guard SOS» en Accesibilidad y vuélvelo a prender.', 'Apagá «Ojo Guard SOS» en Accesibilidad y volvelo a prender.'),
    (PRO, 'gesto ok: manten', 'Activado y funcionando: mantén los dos botones de volumen 3 segundos', 'Activado y funcionando: mantené los dos botones de volumen 3 segundos'),
    (PRO, 'canal sirena: Abre / vuelve', 'Abre Ojo Guard una vez y vuelve a hacer el chequeo.', 'Abrí Ojo Guard una vez y volvé a hacer el chequeo.'),
    (PRO, 'canal silenciado: Sube / deja', 'Sube la importancia y deja el sonido activado.', 'Subí la importancia y dejá el sonido activado.'),
    (PRO, 'No interrumpir: Activa', 'Activa «Anular No interrumpir» en este canal.', 'Activá «Anular No interrumpir» en este canal.'),
    (PRO, 'Bluetooth: Tienes', 'Tienes «${nombre}» conectado por Bluetooth', 'Tenés «${nombre}» conectado por Bluetooth'),
    (PRO, 'bateria: elige', 'En Batería elige «Sin restricciones».', 'En Batería elegí «Sin restricciones».'),
    (PRO, 'atajo: pruebalo / avisale / cancelalo', 'y pruébalo una vez (manda un SOS de verdad: avísale a tu familia y cancélalo con «Estoy bien»).', 'y probalo una vez (manda un SOS de verdad: avisale a tu familia y cancelalo con «Estoy bien»).'),
    (PRO, 'pantalla completa: Activa', 'Activa los avisos de pantalla completa (Android a veces los apaga solo).', 'Activá los avisos de pantalla completa (Android a veces los apaga solo).'),
    (PRO, 'revision: vuelve', 'Dejala unos minutos con el teléfono bloqueado y vuelve a hacer el chequeo.', 'Dejala unos minutos con el teléfono bloqueado y volvé a hacer el chequeo.'),
    (PRO, 'revision tarde: Revisa la bateria', 'tardaría en llegar. Revisa la batería.', 'tardaría en llegar. Revisá la batería.'),
    (PRO, 'iPhone Concentracion: permite', 'en Ajustes › Concentración, en cada modo que uses (No molestar, Trabajo, Dormir…), permite las notificaciones de Ojo Guard.', 'en Ajustes del iPhone › Concentración, en cada modo que uses (No molestar, Trabajo, Dormir…), permití las notificaciones de Ojo Guard.'),
    (PRO, 'iPhone silencio: revisa', 'el SOS aparece en pantalla pero no suena: revisa que no esté silenciado.', 'el SOS aparece en pantalla pero no suena: revisá que no esté silenciado.'),
    (PRO, 'iPhone fotos: abres', 'se toma cuando abres Ojo Guard.', 'se toma cuando abrís Ojo Guard.'),
    (PRO, 'volumen de alarma: revisa', 'revisa en Ajustes › Sonido que no esté en cero.', 'revisá en Ajustes de Android › Sonido que no esté en cero.'),
    (PRO, 'despues de actualizar: vuelve', 'reiniciar el teléfono, vuelve a hacer el chequeo', 'reiniciar el teléfono, volvé a hacer el chequeo'),
    # --- ProteccionReforzadaTarjeta.tsx
    (PRR, 'Abrelo en Ajustes', 'Ábrelo en Ajustes › Permisos › Ubicación, vuelve y prende el interruptor.', 'Abrilo en Ajustes de Android › Permisos › Ubicación, volvé y prendé el interruptor.'),
    (PRR, 'No se pudo dejar activa', 'Abre la app, toca el interruptor de nuevo y, si sigue igual, avísanos.', 'Abrí la app, tocá el interruptor de nuevo y, si sigue igual, avisanos.'),
    # --- TarjetaPermisos.tsx / TarjetaSaludEntrada.tsx
    (TPE, 'Toca para ver el estado', '"Toca para ver el estado y el detalle"', '"Tocá para ver el estado y el detalle"'),
    (TPE, 'Toca para revisarlos', '"Toca para revisarlos"', '"Tocá para revisarlos"'),
    (TPE, 'toca para arreglar', '· toca para arreglar', '· tocá para arreglar'),
    (TSE, 'toca para cargarla', '"Todavía vacía · toca para cargarla"', '"Todavía vacía · tocá para cargarla"'),
    # --- avisos de segundo plano
    (BRT, 'foto de seguridad: sin Ojo Guard MS', '"Se pidió una foto de seguridad desde Ojo Guard MS."', '"Se pidió una foto de seguridad desde el panel de Ojo Guard."'),
    (LIV, 'ubicacion en vivo: sin Ojo Guard MS', '"Se pidió desde Ojo Guard MS. Se apaga sola en unos minutos."', '"Se pidió desde el panel de Ojo Guard. Se apaga sola en unos minutos."'),
    # --- GruposConfiguracion.tsx
    (GRU, 'grupo conexion: sin Ojo Guard MS', 'titulo: "Ojo Guard MS", resumen: "Cómo se conecta este teléfono con el panel de Ojo Guard MS."', 'titulo: "Panel de Ojo Guard", resumen: "Cómo se conecta este teléfono con el panel de Ojo Guard."'),
    (GRU, 'grupo diagnostico: sin Ojo Guard MS', 'lo que falta enviar y la conexión con Ojo Guard MS.', 'lo que falta enviar y la conexión con el panel de Ojo Guard.'),
    (GRU, 'grupo identidad: Confirma / eres tu / puedes', 'Confirma que eres tú con tu DNI y una selfie. Hasta hacerlo no puedes pedir foto y audio a otras personas de tu familia.', 'Confirmá que sos vos con tu DNI y una selfie. Hasta hacerlo no podés pedir foto y audio a otras personas de tu familia.'),
    (GRU, 'etiqueta accesible panel', 'accessibilityLabel="Abrir el panel de Ojo Guard MS"', 'accessibilityLabel="Abrir el panel de Ojo Guard"'),
    (GRU, 'etiqueta accesible identidad', 'Verificar mi identidad. Confirma que eres tú con tu DNI y una selfie"', 'Verificar mi identidad. Confirmá que sos vos con tu DNI y una selfie"'),
    (GRU, 'tarjeta identidad: detalle', 'detalle: "Confirma que eres tú con tu DNI y una selfie"', 'detalle: "Confirmá que sos vos con tu DNI y una selfie"'),
    # --- indiceBusqueda.ts / BuscadorAjustes.tsx / PaginaChequeo.tsx
    (IND, 'iphone-robo: Protege', 'titulo: "Protege tu iPhone contra robo"', 'titulo: "Protegé tu iPhone contra robo"'),
    (IND, 'ms: sin Ojo Guard MS', 'titulo: "Ojo Guard MS · Teléfono principal"', 'titulo: "Panel de Ojo Guard · Teléfono principal"'),
    (IND, 'reloj: puedes', 'ayuda: "Un complemento por si te caes y no puedes pedir ayuda"', 'ayuda: "Un complemento por si te caes y no podés pedir ayuda"'),
    (BUS, 'accesible: quieres buscar', 'accessibilityLabel="Qué quieres buscar en Ajustes"', 'accessibilityLabel="Qué querés buscar en Ajustes"'),
    (BUS, 'placeholder: quieres buscar', 'placeholder="¿Qué quieres buscar?"', 'placeholder="¿Qué querés buscar?"'),
    (BUS, 'No encontre: Prueba', 'Prueba con otra palabra, por ejemplo: batería, pin, fotos, permisos o actualizar.', 'Probá con otra palabra, por ejemplo: batería, pin, fotos, permisos o actualizar.'),
    (CHE, 'chequeo: Vincula', 'Vincula este teléfono con Ojo Guard MS para usar el chequeo del Dr. Ojo Guard.', 'Vinculá este teléfono con el panel de Ojo Guard para usar el chequeo del Dr. Ojo Guard.'),
]

# ---------------------------------------------------------------- 4b
B = [
    # --- Bienvenida.tsx
    (BIE, 'maqueta teclado: INGRESA EL CODIGO', 'marginTop: 14 }}>INGRESA EL CÓDIGO</Text>', 'marginTop: 14 }}>INGRESÁ TU CLAVE</Text>'),
    (BIE, 'huella: Entras', 'sub="Entras sin QR, con passkey"', 'sub="Entrás sin QR, con passkey"'),
    (BIE, 'circulo: Invitas / tu decides', 'sub="Invitas con un código, tú decides quién entra"', 'sub="Invitás con un código, vos decidís quién entra"'),
    (BIE, 'pantalla 1: puedes hacer', 'Te mostramos qué puedes hacer.', 'Te mostramos qué podés hacer.'),
    (BIE, 'pantalla 2: Mira', 'titulo: "Mira dónde están los tuyos"', 'titulo: "Mirá dónde están los tuyos"'),
    (BIE, 'pantalla 3: Eliges / llegas / tocas', 'texto: "Eliges a dónde vas y cuánto tardas. Si no llegas a tiempo, les avisamos a tus referentes con tu última ubicación. Al llegar, tocas «Llegué»."', 'texto: "Elegís a dónde vas y cuánto tardás. Si no llegás a tiempo, les avisamos a tus referentes con tu última ubicación. Al llegar, tocás «Llegué»."'),
    (BIE, 'pantalla 4: Pide / Manten', 'titulo: "Pide ayuda en un segundo", texto: "Mantén el botón SOS 3 segundos', 'titulo: "Pedí ayuda en un segundo", texto: "Mantené el botón SOS 3 segundos'),
    (BIE, 'pantalla 4: puedes pedir', 'También puedes pedir ayuda sin abrir la app', 'También podés pedir ayuda sin abrir la app'),
    (BIE, 'pantalla 5: Tienes / senuelo', 'texto: "Tienes dos claves: la tuya y una señuelo, por si alguien te obliga a abrir.', 'texto: "Tenés dos claves: la tuya y una trampa, por si alguien te obliga a abrir.'),
    (BIE, 'pantalla 6: pierdes / Hazlo / ubicalo / activa', 'titulo: "Si pierdes el teléfono", texto: "Hazlo sonar, ubícalo en el mapa y activa el Modo perdido', 'titulo: "Si perdés el teléfono", texto: "Hacelo sonar, ubicalo en el mapa y activá el Modo perdido'),
    (BIE, 'pantalla 7: Suma objetos', 'texto: "Suma tus objetos y accesorios con Bluetooth.', 'texto: "Sumá tus objetos y accesorios con Bluetooth.'),
    (BIE, 'pantalla 7: buscas', 'Con «Detectar cerca» buscas accesorios a tu alrededor.', 'Con «Detectar cerca» buscás accesorios a tu alrededor.'),
    (BIE, 'pantalla 8: Pide / comparala', 'texto: "Pide una evidencia de tus equipos vinculados, con foto, audio y ubicación. Y compárala con tus propias fotos', 'texto: "Pedí una evidencia de tus equipos vinculados, con foto, audio y ubicación. Y comparala con tus propias fotos'),
    (BIE, 'pantalla 9: Suma telefonos', 'texto: "Suma teléfonos, relojes con chip', 'texto: "Sumá teléfonos, relojes con chip'),
    (BIE, 'pantalla 10: Elige un lugar', 'texto: "Elige un lugar, como Casa o el Colegio', 'texto: "Elegí un lugar, como Casa o el Colegio'),
    (BIE, 'pantalla 11: activas / Entras', 'si lo activas, por SMS. Entras sin QR, con huella o código de 6 números.', 'si lo activás, por SMS. Entrás sin QR, con huella o código de 6 números.'),
    (BIE, 'pantalla 12: sin Ojo Guard MS', 'texto: "Ojo Guard MS: el mapa de la familia', 'texto: "El panel de Ojo Guard: el mapa de la familia'),
    # --- ArranqueIdentidad.tsx
    (ARR, 'camara: Activala / volve', '"Necesitamos la cámara para este paso. Actívala en los ajustes del teléfono y vuelve."', '"Necesitamos la cámara para este paso. Activala en los ajustes del teléfono y volvé."'),
    (ARR, 'sacar foto: Prueba', '"No se pudo sacar la foto. Prueba de nuevo."', '"No se pudo sacar la foto. Probá de nuevo."'),
    (ARR, 'galeria: Prueba', '"No se pudo abrir la galería. Prueba de nuevo."', '"No se pudo abrir la galería. Probá de nuevo."'),
    (ARR, 'guardar foto: Revisa / prueba', '"No se pudo guardar la foto. Revisa que el teléfono tenga espacio y prueba de nuevo."', '"No se pudo guardar la foto. Revisá que el teléfono tenga espacio y probá de nuevo."'),
    (ARR, 'punto doble', 'Podés cambiarla cuando quieras..', 'Podés cambiarla cuando quieras.'),
    # --- FotoPerfil.tsx
    (FOT, 'camara: Activala / volve', '"Necesitamos la cámara para sacar la foto. Actívala en los ajustes del teléfono y vuelve."', '"Necesitamos la cámara para sacar la foto. Activala en los ajustes del teléfono y volvé."'),
    (FOT, 'sacar foto: Prueba', '"No se pudo sacar la foto. Prueba de nuevo."', '"No se pudo sacar la foto. Probá de nuevo."'),
    (FOT, 'galeria: Prueba', '"No se pudo abrir la galería. Prueba de nuevo."', '"No se pudo abrir la galería. Probá de nuevo."'),
    (FOT, 'compartir con circulo: Revisa / toca', 'Revisa la conexión y toca Compartir con mi círculo.', 'Revisá la conexión y tocá Compartir con mi círculo.'),
    (FOT, 'guardar foto: Revisa / prueba', '"No se pudo guardar la foto. Revisa que el teléfono tenga espacio y prueba de nuevo."', '"No se pudo guardar la foto. Revisá que el teléfono tenga espacio y probá de nuevo."'),
    (FOT, 'compartir: Revisa / prueba', '"No se pudo compartir. Revisa la conexión y prueba de nuevo."', '"No se pudo compartir. Revisá la conexión y probá de nuevo."'),
    (FOT, 'dejar de compartir: puedes / Revisa', 'la puedes volver a compartir cuando quieras.', 'la podés volver a compartir cuando quieras.'),
    (FOT, 'dejar de compartir: Revisa / prueba', '"No se pudo dejar de compartir. Revisa la conexión y prueba de nuevo."', '"No se pudo dejar de compartir. Revisá la conexión y probá de nuevo."'),
    (FOT, 'sin foto: Saca o elige', 'Saca o elige una nueva para que vuelva a verse.', 'Sacá o elegí una nueva para que vuelva a verse.'),
    # --- BorrarCuenta.tsx
    (BOR, 'sin vinculo: Entra / vuelve', 'Este teléfono ya no está vinculado a la cuenta. Entra con tu código y vuelve a intentar.', 'Este teléfono ya no está vinculado a la cuenta. Entrá con tu código y volvé a intentar.'),
    (BOR, 'no se borro: prueba', 'No se borró nada: prueba de nuevo en unos minutos.', 'No se borró nada: probá de nuevo en unos minutos.'),
    (BOR, 'sin conexion: revisa / prueba', 'No se borró nada: revisa internet y prueba de nuevo.', 'No se borró nada: revisá internet y probá de nuevo.'),
    (BOR, 'casi todo: quieres / escribinos', 'Si quieres que revisemos que no quede nada, escríbenos a soporte@ojoguard.app.', 'Si querés que revisemos que no quede nada, escribinos a soporte@ojoguard.app.'),
    (BOR, 'cerrar: Cierra / Desliza', '"Cierra Ojo Guard para terminar." : "Desliza hacia arriba para cerrar Ojo Guard."', '"Cerrá Ojo Guard para terminar." : "Deslizá hacia arriba para cerrar Ojo Guard."'),
    (BOR, 'volver a usar: abrila / crea', 'ábrela de nuevo y crea una cuenta nueva.', 'abrila de nuevo y creá una cuenta nueva.'),
    (BOR, 'tu dejas de ver', 'y tú dejas de ver a tu familia.', 'y vos dejás de ver a tu familia.'),
    (BOR, 'confirmar: escribe', 'Para confirmar, escribe {PALABRA}:', 'Para confirmar, escribí {PALABRA}:'),
    (BOR, 'accesible: Escribe BORRAR', 'accessibilityLabel="Escribe BORRAR para confirmar"', 'accessibilityLabel="Escribí BORRAR para confirmar"'),
    # --- TarjetaSaludPantalla.tsx
    (TSP, 'guardar: Revisa / prueba', '"No se pudo guardar. Revisa que el teléfono tenga espacio y prueba de nuevo."', '"No se pudo guardar. Revisá que el teléfono tenga espacio y probá de nuevo."'),
    (TSP, 'camara: Activalo', '"Se necesita el permiso de la cámara para sacar la foto. Actívalo en los ajustes del teléfono."', '"Se necesita el permiso de la cámara para sacar la foto. Activalo en los ajustes del teléfono."'),
    (TSP, 'sacar foto: Prueba', '"No se pudo sacar la foto. Prueba de nuevo."', '"No se pudo sacar la foto. Probá de nuevo."'),
    (TSP, 'galeria: Prueba', '"No se pudo abrir la galería. Prueba de nuevo."', '"No se pudo abrir la galería. Probá de nuevo."'),
    (TSP, 'guardar foto: Revisa / prueba', '"No se pudo guardar la foto. Revisa que el teléfono tenga espacio y prueba de nuevo."', '"No se pudo guardar la foto. Revisá que el teléfono tenga espacio y probá de nuevo."'),
    (TSP, 'Toca para ampliar', '. Toca para ampliar`}', '. Tocá para ampliar`}'),
    (TSP, 'Vuelve a cargarla', 'No se encontró la foto en este teléfono. Vuelve a cargarla.', 'No se encontró la foto en este teléfono. Volvé a cargarla.'),
    (TSP, 'la tienes a mano', 'teléfono y la tienes a mano cuando la necesites.', 'teléfono y la tenés a mano cuando la necesites.'),
    (TSP, 'Alergias: puedes', '"Alergias (puedes escribir otras)"', '"Alergias (podés escribir otras)"'),
    (TSP, 'Otros medicamentos: tomas', '"Otros medicamentos (los que tomas de vez en cuando)"', '"Otros medicamentos (los que tomás de vez en cuando)"'),
    (TSP, 'Toca para cerrar', '>Toca para cerrar</Text>', '>Tocá para cerrar</Text>'),
    # --- VerificarIdentidad.tsx
    (VER, 'cara no coincide: Prueba', 'Prueba de nuevo con buena luz y de frente.', 'Probá de nuevo con buena luz y de frente.'),
    (VER, 'DNI no figura: Revisa', 'Revisa el número y el sexo.', 'Revisá el número y el sexo.'),
    (VER, 'registro no responde: Prueba', '"El registro oficial no responde en este momento. Prueba en unos minutos."', '"El registro oficial no responde en este momento. Probá en unos minutos."'),
    (VER, 'no se pudo verificar: Revisa / prueba', 'No se pudo verificar tu identidad esta vez. Revisa los datos y prueba de nuevo.', 'No se pudo verificar tu identidad esta vez. Revisá los datos y probá de nuevo.'),
    (VER, 'no vinculado: Entra / vuelve', 'Este teléfono todavía no está vinculado a tu cuenta. Entra con tu código y vuelve a intentar.', 'Este teléfono todavía no está vinculado a tu cuenta. Entrá con tu código y volvé a intentar.'),
    (VER, 'intentos: Prueba manana', 'Hoy ya usaste todos los intentos. Prueba de nuevo mañana.', 'Hoy ya usaste todos los intentos. Probá de nuevo mañana.'),
    (VER, 'DNI: Revisa el numero', 'Revisa el número de DNI: tiene que tener 7 u 8 números.', 'Revisá el número de DNI: tiene que tener 7 u 8 números.'),
    (VER, 'sexo: Elige', 'Elige el sexo que figura en tu DNI.', 'Elegí el sexo que figura en tu DNI.'),
    (VER, 'consentimiento: Actualiza / prueba', 'Falta aceptar el consentimiento. Actualiza Ojo Guard a la última versión y prueba de nuevo.', 'Falta aceptar el consentimiento. Actualizá Ojo Guard a la última versión y probá de nuevo.'),
    (VER, 'sin conexion: Revisa / prueba', '"Sin conexión. Revisa internet y prueba de nuevo."', '"Sin conexión. Revisá internet y probá de nuevo."'),
    (VER, 'servicio no disponible: Prueba', '"El servicio de verificación no está disponible ahora. Prueba más tarde."', '"El servicio de verificación no está disponible ahora. Probá más tarde."'),
    (VER, 'camara selfie: Activala / volve', '"Necesitamos la cámara para la selfie. Actívala en los ajustes del teléfono y vuelve."', '"Necesitamos la cámara para la selfie. Activala en los ajustes del teléfono y volvé."'),
    (VER, 'preparar foto: Prueba', '"No se pudo preparar la foto. Prueba de nuevo."', '"No se pudo preparar la foto. Probá de nuevo."'),
    (VER, 'sacar foto: Prueba', '"No se pudo sacar la foto. Prueba de nuevo."', '"No se pudo sacar la foto. Probá de nuevo."'),
    (VER, 'luz: Busca / Evita', '"Busca una luz que te dé de frente, por ejemplo una ventana. Evita la luz de atrás."', '"Buscá una luz que te dé de frente, por ejemplo una ventana. Evitá la luz de atrás."'),
    (VER, 'solo tu en la imagen', '"Celular quieto, a la altura de los ojos, y solo tú en la imagen."', '"Celular quieto, a la altura de los ojos, y solo vos en la imagen."'),
    (VER, 'ya puedes pedir (listo)', 'Ya puedes pedir foto y audio a las personas de tu familia desde el mapa. No hace falta hacer nada más.', 'Ya podés pedir foto y audio a las personas de tu familia desde el mapa. No hace falta hacer nada más.'),
    (VER, 'Espera un poco', '{titulo("Espera un poco para volver a intentar")}', '{titulo("Esperá un poco para volver a intentar")}'),
    (VER, 'Mientras tanto puedes', 'Mientras tanto puedes usar Ojo Guard con normalidad.', 'Mientras tanto podés usar Ojo Guard con normalidad.'),
    (VER, 'eres tu (RENAPER)', 'Para confirmar que eres tú, vamos a comparar tu selfie', 'Para confirmar que sos vos, vamos a comparar tu selfie'),
    (VER, 'Puedes pedir que borremos', 'Puedes pedir que borremos tus datos cuando quieras.', 'Podés pedir que borremos tus datos cuando quieras.'),
    (VER, 'Para que: eres tu', 'Solo para confirmar que eres tú. No usamos tus datos', 'Solo para confirmar que sos vos. No usamos tus datos'),
    (VER, 'derechos: puedes / escribe', 'Es opcional: puedes omitirlo y usar Ojo Guard igual. Para borrar tus datos: Perfil > Borrar mi cuenta, o escribe a soporte@ojoguard.app.', 'Es opcional: podés omitirlo y usar Ojo Guard igual. Para borrar tus datos: Perfil > Borrar mi cuenta, o escribí a soporte@ojoguard.app.'),
    (VER, 'Verifica tu identidad', '{sinTituloPropio ? null : titulo("Verifica tu identidad")}', '{sinTituloPropio ? null : titulo("Verificá tu identidad")}'),
    (VER, 'Confirmamos que eres tu', '"Confirmamos que eres tú con tu DNI y una selfie. Es opcional por ahora', '"Confirmamos que sos vos con tu DNI y una selfie. Es opcional por ahora'),
    (VER, 'Pon tu cara', 'Pon tu cara dentro del óvalo, de frente y sin moverte.', 'Poné tu cara dentro del óvalo, de frente y sin moverte.'),
    (VER, 'saca otra', 'Si no, saca otra antes de enviar.', 'Si no, sacá otra antes de enviar.'),
    (VER, 'Listo: eres tu / puedes', 'Listo: confirmamos que eres tú. Ya puedes pedir foto y audio a las personas de tu familia desde el mapa.', 'Listo: confirmamos que sos vos. Ya podés pedir foto y audio a las personas de tu familia desde el mapa.'),
    # --- PaginaActualizar.tsx
    (ACT, 'Ya tienes', 'Ya tienes la última versión (${e.publicada})', 'Ya tenés la última versión (${e.publicada})'),
    (ACT, 'Toca Descargar', 'Toca "Descargar la nueva versión".', 'Tocá "Descargar la nueva versión".'),
    (ACT, 'Puedes bajarla igual', 'Puedes bajarla igual.', 'Podés bajarla igual.'),
    (ACT, 'No pude consultar: Revisa / intenta', '"No pude consultar la última versión. Revisa la conexión e intenta de nuevo."', '"No pude consultar la última versión. Revisá la conexión e intentá de nuevo."'),
    (ACT, 'Bajas / instalas / avisanos', 'Bajas el archivo y lo instalas encima de esta versión. Si Android dice que no se puede instalar, no borres la app: avísanos.', 'Bajás el archivo y lo instalás encima de esta versión. Si Android dice que no se puede instalar, no borres la app: avisanos.'),
    (ACT, 'Toca para actualizar', '(${estado.publicada}). Toca para actualizar.', '(${estado.publicada}). Tocá para actualizar.'),
    (ACT, 'toca para ver si hay una nueva', '"Versión de Ojo Guard: toca para ver si hay una nueva."', '"Versión de Ojo Guard: tocá para ver si hay una nueva."'),
    # --- RelojCaidasAviso.tsx
    (REL, 'no te mueves / respondes', 'y no te mueves, te pregunta si estás bien. Si no respondes, puede llamar a emergencias', 'y no te movés, te pregunta si estás bien. Si no respondés, puede llamar a emergencias'),
    (REL, 'video: Revisa / intentalo', '"No se pudo cargar el video. Revisa tu conexión a internet e inténtalo de nuevo."', '"No se pudo cargar el video. Revisá tu conexión a internet e intentá de nuevo."'),
    # --- domain.ts
    (DOM, 'correo: Ingresa', 'errors.push("Ingresa un correo válido.");', 'errors.push("Ingresá un correo válido.");'),
    (DOM, 'nombre: Ingresa', 'errors.push("Ingresa un nombre para este teléfono.");', 'errors.push("Ingresá un nombre para este teléfono.");'),
]


def generar(nombre_ps1, filas, suf, centinela_archivo, guarda_nueva, mensaje, descripcion):
    cambios = "$cambios = @(\n" + ',\n'.join("    " + ("," if len(filas) == 1 else "") + "@(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
    i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
    cola = base[base.index('$descargas = @()'):].replace('.bak-version', suf)
    assert '"' not in mensaje
    cola = re.sub(r'Ok "LISTO: la app compila bien\. Sale en la PROXIMA build[^"]*"', lambda m: 'Ok "%s"' % mensaje, cola)
    assert mensaje in cola
    cabeza = '# ' + nombre_ps1 + ' - App (PROXIMA build, Android e iPhone): ' + descripcion + '\n# Cambia archivos de src\\ (respaldo ' + suf + ' en cada uno). Va en la carpeta de la APP. Si una frase no coincide, no toca nada.\n'
    guardas = ('Ok "Carpeta correcta"\n'
               'if (-not (Test-Path (Join-Path $raiz "' + centinela_archivo + '"))) { Mal "No encuentro ' + centinela_archivo + ' en esta carpeta."; return }\n'
               'if ((Contar (Leer (Join-Path $raiz "' + centinela_archivo + '")).texto \'' + guarda_nueva + '\') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }\n')
    total = cabeza + base[i0:j0] + guardas + cambios + cola
    bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›•®→›º']
    assert not bad, set(bad)
    open(R + nombre_ps1, 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
    print(nombre_ps1, len(total), len(filas))


if __name__ == '__main__':
    generar('aplicar-textos-familia-app.ps1', A, '.bak-21dic2026-textosfamilia', 'src\\proteccion.ts', 'Tenés «${nombre}» conectado',
            'LISTO: la app compila bien. Familia, SOS, proteccion, permisos y buscador ahora hablan de vos y sin Ojo Guard MS a la vista (sale en la PROXIMA build, Android e iPhone).',
            'tanda 4a de la revision de textos: Familia, SOS, proteccion, permisos, buscador y grupos de Ajustes en voseo, sin "Ojo Guard MS" a la vista.')
    generar('aplicar-textos-perfil-app.ps1', B, '.bak-21dic2026-textosperfil', 'src\\PaginaActualizar.tsx', 'Ya tenés la última versión',
            'LISTO: la app compila bien. Presentacion, perfil, identidad, borrar cuenta, salud y actualizar ahora hablan de vos y sin Ojo Guard MS a la vista (sale en la PROXIMA build, Android e iPhone).',
            'tanda 4b de la revision de textos: presentacion, perfil, identidad, borrar cuenta, salud, actualizar y reloj en voseo, sin "Ojo Guard MS" a la vista.')
