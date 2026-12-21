# aplicar-textos-familia-app.ps1 - App (PROXIMA build, Android e iPhone): tanda 4a de la revision de textos: Familia, SOS, proteccion, permisos, buscador y grupos de Ajustes en voseo, sin "Ojo Guard MS" a la vista.
# Cambia archivos de src\ (respaldo .bak-21dic2026-textosfamilia en cada uno). Va en la carpeta de la APP. Si una frase no coincide, no toca nada.
$ErrorActionPreference = "Continue"
function Ok($t)  { Write-Host ("OK    " + $t) -ForegroundColor Green }
function Mal($t) { Write-Host ("MAL   " + $t) -ForegroundColor Red }
function Avi($t) { Write-Host ("AVISO " + $t) -ForegroundColor Yellow }
$raiz = (Get-Location).Path
function Contar([string]$donde, [string]$que) {
    if ([string]::IsNullOrEmpty($que)) { return 0 }
    $n = 0; $i = 0
    while ($true) { $i = $donde.IndexOf($que, $i, [System.StringComparison]::Ordinal); if ($i -lt 0) { break }; $n = $n + 1; $i = $i + $que.Length }
    return $n
}
function Leer([string]$ruta) {
    $bytes = [System.IO.File]::ReadAllBytes($ruta)
    $bom = ($bytes.Length -ge 3 -and $bytes[0] -eq 0xEF -and $bytes[1] -eq 0xBB -and $bytes[2] -eq 0xBF)
    $texto = [System.IO.File]::ReadAllText($ruta, [System.Text.Encoding]::UTF8)
    return @{ texto = $texto; bom = $bom; crlf = $texto.Contains("`r`n") }
}
function Ajustar([string]$t, [bool]$crlf) { $x = ($t -replace "`r`n", "`n"); if ($crlf) { $x = $x -replace "`n", "`r`n" }; return $x }
function Sha([string]$ruta) { return (Get-FileHash -Algorithm SHA256 -LiteralPath $ruta).Hash.ToLower() }

if (-not (Test-Path (Join-Path $raiz "app.json")) -or (Test-Path (Join-Path $raiz "wrangler.toml"))) { Mal "Abri PowerShell en la carpeta de la APP (la que tiene app.json), no la del panel."; return }
Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "src\proteccion.ts"))) { Mal "No encuentro src\proteccion.ts en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "src\proteccion.ts")).texto 'Tenés «${nombre}» conectado') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
$cambios = @(
    @('src\FamiliaPantalla.tsx', 'sos unica persona (otro)', 'Eres la única persona que recibe el SOS de ${nombre}. Pídele que sume a otra antes de apagarlo.', 'Sos la única persona que recibe el SOS de ${nombre}. Pedile que sume a otra antes de apagarlo.'),
    @('src\FamiliaPantalla.tsx', 'sos unica persona (yo)', 'es la única persona que recibe tu SOS. Suma a otra antes de sacarla.', 'es la única persona que recibe tu SOS. Sumá a otra antes de sacarla.'),
    @('src\FamiliaPantalla.tsx', 'No recibes el SOS', 'No recibes el SOS de ${nombre}.', 'No recibís el SOS de ${nombre}.'),
    @('src\FamiliaPantalla.tsx', 'Lo apagaste tu', '"Lo apagaste tú"', '"Lo apagaste vos"'),
    @('src\FamiliaPantalla.tsx', 'separador tu (1)', '${MAYUS} \u2192 TÚ', '${MAYUS} \u2192 VOS'),
    @('src\FamiliaPantalla.tsx', 'separador tu (2)', 'TÚ \u2192 ${MAYUS}', 'VOS \u2192 ${MAYUS}'),
    @('src\FamiliaPantalla.tsx', 'etiqueta TU', 'marginBottom: 8, marginTop: 4 }}>TÚ</Text>', 'marginBottom: 8, marginTop: 4 }}>VOS</Text>'),
    @('src\FamiliaPantalla.tsx', 'Recibes su SOS', 'titulo="Recibes su SOS"', 'titulo="Recibís su SOS"'),
    @('src\FamiliaPantalla.tsx', 'Lo tuyo si lo puedes cortar', 'Lo tuyo sí lo puedes cortar.', 'Lo tuyo sí lo podés cortar.'),
    @('src\FamiliaPantalla.tsx', 'Si lo apagas', 'Si lo apagas, tu SOS no le va a llegar a nadie', 'Si lo apagás, tu SOS no le va a llegar a nadie'),
    @('src\FamiliaPantalla.tsx', 'Servicios opcionales prendes/apagas', 'Servicios opcionales: los prendes y los apagas tú.', 'Servicios opcionales: los prendés y los apagás vos.'),
    @('src\FamiliaPantalla.tsx', 'Te avisa a ti', 'Te avisa a ti si tu batería baja de 15%.', 'Te avisa a vos si tu batería baja de 15%.'),
    @('src\FamiliaPantalla.tsx', 'oyes bien (Android)', 'Si no oyes bien, el teléfono puede avisarte', 'Si no oís bien, el teléfono puede avisarte'),
    @('src\FamiliaPantalla.tsx', 'destello Android', 'Destello: en Ajustes → Accesibilidad busca «flash»', 'Destello: en Ajustes de Android → Accesibilidad buscá «flash»'),
    @('src\FamiliaPantalla.tsx', 'vibracion Android', 'Vibración: deja el teléfono en «vibrar»', 'Vibración: dejá el teléfono en «vibrar»'),
    @('src\FamiliaPantalla.tsx', 'oyes bien (iPhone)', 'Si no oyes bien, el iPhone puede avisarte', 'Si no oís bien, el iPhone puede avisarte'),
    @('src\FamiliaPantalla.tsx', 'destello iPhone', 'Destello: Ajustes → Accesibilidad → Audio y visual', 'Destello: Ajustes del iPhone → Accesibilidad → Audio y visual'),
    @('src\FamiliaPantalla.tsx', 'vibracion iPhone', 'Vibración: Ajustes → Sonidos y vibraciones', 'Vibración: Ajustes del iPhone → Sonidos y vibraciones'),
    @('src\FamiliaPantalla.tsx', 'No oyes bien los avisos', '{abierta ? "Ocultar" : "¿No oyes bien los avisos?"}', '{abierta ? "Ocultar" : "¿No oís bien los avisos?"}'),
    @('src\FamiliaPantalla.tsx', 'Buen dia: Suma / Prueba', 'Suma a alguien antes de prender el Buen día." : "No se pudo guardar. Prueba de nuevo."', 'Sumá a alguien antes de prender el Buen día." : "No se pudo guardar. Probá de nuevo."'),
    @('src\FamiliaPantalla.tsx', 'menor SOS: Prueba', 'Con un menor no se puede apagar el SOS." : "No se pudo guardar. Prueba de nuevo."', 'Con un menor no se puede apagar el SOS." : "No se pudo guardar. Probá de nuevo."'),
    @('src\FamiliaPantalla.tsx', 'No se pudo avisar: Prueba', '"No se pudo avisar. Prueba de nuevo."', '"No se pudo avisar. Probá de nuevo."'),
    @('src\FamiliaPantalla.tsx', 'medicamento guardar: Prueba', '"No se pudo guardar. Prueba de nuevo.",', '"No se pudo guardar. Probá de nuevo.",'),
    @('src\FamiliaPantalla.tsx', 'prender este aviso: Suma', 'Suma a alguien antes de prender este aviso.', 'Sumá a alguien antes de prender este aviso.'),
    @('src\FamiliaPantalla.tsx', 'Puedes cargar hasta', 'Puedes cargar hasta ${actual.max.items} medicamentos.', 'Podés cargar hasta ${actual.max.items} medicamentos.'),
    @('src\FamiliaPantalla.tsx', 'Escribe el nombre del medicamento', '"Escribe el nombre del medicamento."', '"Escribí el nombre del medicamento."'),
    @('src\FamiliaPantalla.tsx', 'Agrega al menos una hora', '"Agrega al menos una hora con «Agregar esta hora»."', '"Agregá al menos una hora con «Agregar esta hora»."'),
    @('src\FamiliaPantalla.tsx', 'Elige al menos un dia', '"Elige al menos un día de la semana."', '"Elegí al menos un día de la semana."'),
    @('src\FamiliaPantalla.tsx', 'Dejas de recibir recordatorio', '"Dejas de recibir su recordatorio."', '"Dejás de recibir su recordatorio."'),
    @('src\FamiliaPantalla.tsx', 'Recordatorios opcionales', 'Recordatorios opcionales: los cargas y los apagas tú. A cada hora te llega un solo aviso con todos los medicamentos de esa hora; toca «Lo tomé» para confirmar.', 'Recordatorios opcionales: los cargás y los apagás vos. A cada hora te llega un solo aviso con todos los medicamentos de esa hora; tocá «Lo tomé» para confirmar.'),
    @('src\FamiliaPantalla.tsx', 'Toca una hora de la lista', 'Toca una hora de la lista y gira la rueda para cambiarla.', 'Tocá una hora de la lista y girá la rueda para cambiarla.'),
    @('src\FamiliaPantalla.tsx', 'Elige la hora y toca', 'Elige la hora y toca «Agregar esta hora». Puedes poner varias. Si tomas varios medicamentos a la misma hora, carga cada uno con esa hora: te llega un solo aviso.', 'Elegí la hora y tocá «Agregar esta hora». Podés poner varias. Si tomás varios medicamentos a la misma hora, cargá cada uno con esa hora: te llega un solo aviso.'),
    @('src\FamiliaPantalla.tsx', 'Toca los dias', 'Toca los días en que lo tomas.', 'Tocá los días en que lo tomás.'),
    @('src\FamiliaPantalla.tsx', 'codigo vencido: Pide', 'code_not_found_or_expired: "Ese código no existe o ya venció. Pide uno nuevo."', 'code_not_found_or_expired: "Ese código no existe o ya venció. Pedí uno nuevo."'),
    @('src\FamiliaPantalla.tsx', 'unauthorized: sin Ojo Guard MS', 'unauthorized: "Este teléfono no está vinculado con Ojo Guard MS."', 'unauthorized: "Este teléfono no está vinculado al panel de Ojo Guard."'),
    @('src\FamiliaPantalla.tsx', 'conectar: sin Ojo Guard MS / Prueba', '"No se pudo conectar con Ojo Guard MS. Prueba de nuevo."', '"No se pudo conectar con el panel de Ojo Guard. Probá de nuevo."'),
    @('src\FamiliaPantalla.tsx', 'Dejas de ver a esa familia', '"Dejas de ver a esa familia en el mapa y ellos dejan de verte.', '"Dejás de ver a esa familia en el mapa y ellos dejan de verte.'),
    @('src\FamiliaPantalla.tsx', 'Vincula este telefono (familia)', 'Vincula este teléfono con Ojo Guard MS (en Ajustes, en «Ojo Guard MS») para ver a tu familia.', 'Vinculá este teléfono con el panel de Ojo Guard (en Ajustes, en «Panel de Ojo Guard») para ver a tu familia.'),
    @('src\FamiliaPantalla.tsx', 'ubicacion contigo', '"personas comparten"} su ubicación contigo', '"personas comparten"} su ubicación con vos'),
    @('src\FamiliaPantalla.tsx', 'Para sumar a alguien: toca / escribe', '"Para sumar a alguien, toca «Sumar» en el mapa del Inicio o escribe abajo el código de tu familia."', '"Para sumar a alguien, tocá «Sumar» en el mapa del Inicio o escribí abajo el código de tu familia."'),
    @('src\FamiliaPantalla.tsx', 'Compartes con lista', 'Compartes tu ubicación con ${listaDeNombres(people.map((p) => p.name))}.', 'Compartís tu ubicación con ${listaDeNombres(people.map((p) => p.name))}.'),
    @('src\FamiliaPantalla.tsx', 'Compartes con tu familia', '"Compartes tu ubicación con tu familia."', '"Compartís tu ubicación con tu familia."'),
    @('src\FamiliaPantalla.tsx', 'Puedes pausarlo', 'Puedes pausarlo un rato y volver a compartir cuando quieras.', 'Podés pausarlo un rato y volver a compartir cuando quieras.'),
    @('src\FamiliaPantalla.tsx', 'Enciendelo en la tarjeta CUIDADO', 'Enciéndelo en la tarjeta CUIDADO.', 'Encendelo en la tarjeta CUIDADO.'),
    @('src\FamiliaPantalla.tsx', 'Si alguien te invito: escribe aqui', 'Si alguien te invitó, escribe aquí el código de 6 letras o números que te mandó.', 'Si alguien te invitó, escribí acá el código de 6 letras o números que te mandó.'),
    @('src\FamilySection.tsx', 'codigo vencido: Pide', 'code_not_found_or_expired: "Ese código no existe o ya venció. Pide uno nuevo."', 'code_not_found_or_expired: "Ese código no existe o ya venció. Pedí uno nuevo."'),
    @('src\FamilySection.tsx', 'unauthorized: sin Ojo Guard MS', 'unauthorized: "Este teléfono no está vinculado con Ojo Guard MS."', 'unauthorized: "Este teléfono no está vinculado al panel de Ojo Guard."'),
    @('src\FamilySection.tsx', 'conectar: sin Ojo Guard MS / Prueba', '"No se pudo conectar con Ojo Guard MS. Prueba de nuevo."', '"No se pudo conectar con el panel de Ojo Guard. Probá de nuevo."'),
    @('src\FamilySection.tsx', 'Dejas de ver a esa familia', '"Dejas de ver a esa familia en el mapa y ellos dejan de verte.', '"Dejás de ver a esa familia en el mapa y ellos dejan de verte.'),
    @('src\FamilySection.tsx', 'ubicacion contigo', 'su ubicación contigo', 'su ubicación con vos'),
    @('src\FamilySection.tsx', 'Vincula este telefono', 'Vincula este teléfono con Ojo Guard MS (más abajo) para usar Familia.', 'Vinculá este teléfono con el panel de Ojo Guard (más abajo) para usar Familia.'),
    @('src\FamilySection.tsx', 'Todavia no hay nadie: invitalo', 'Todavía no hay nadie. Para sumar a alguien, invítalo desde el mapa de Ojo Guard MS, o pídele a tu familia un código y escríbelo aquí abajo.', 'Todavía no hay nadie. Para sumar a alguien, invitalo desde el mapa del panel de Ojo Guard, o pedile a tu familia un código y escribilo acá abajo.'),
    @('src\FamilySection.tsx', 'Compartes tu ubicacion', 'Compartes tu ubicación con tu familia. Tus tutores pueden ver dónde estás; siempre vas a ver aquí con quién la compartes.', 'Compartís tu ubicación con tu familia. Tus tutores pueden ver dónde estás; siempre vas a ver acá con quién la compartís.'),
    @('src\MapaEnApp.tsx', 'Confirma tu identidad', '"Confirma tu identidad",', '"Confirmá tu identidad",'),
    @('src\MapaEnApp.tsx', 'eres tu con tu DNI', 'primero confirmamos que eres tú con tu DNI y una selfie. Se hace una sola vez.', 'primero confirmamos que sos vos con tu DNI y una selfie. Se hace una sola vez.'),
    @('src\MapaEnApp.tsx', 'Revisa que haya internet', 'Revisa que haya internet y prueba de nuevo.', 'Revisá que haya internet y probá de nuevo.'),
    @('src\MapaEnApp.tsx', 'vincula este telefono con el panel', 'vincula este teléfono con Ojo Guard MS.', 'vinculá este teléfono con el panel de Ojo Guard.'),
    @('src\MiNombre.tsx', 'guardar nombre: Revisa / intenta', '"No se pudo guardar el nombre. Revisa la conexión e intenta de nuevo."', '"No se pudo guardar el nombre. Revisá la conexión e intentá de nuevo."'),
    @('src\MiNombre.tsx', 'placeholder quieres', 'placeholder="Cómo quieres que te vean"', 'placeholder="Cómo querés que te vean"'),
    @('src\SosBlock.tsx', 'no_recipients: Suma', 'no_recipients: "No hay nadie a quien avisar. Suma a alguien a tu familia primero."', 'no_recipients: "No hay nadie a quien avisar. Sumá a alguien a tu familia primero."'),
    @('src\SosBlock.tsx', 'sos_off: Enciendelo', 'sos_off: "Tu SOS está apagado. Enciéndelo en Ajustes, Familia y amigos, tarjeta CUIDADO."', 'sos_off: "Tu SOS está apagado. Encendelo en Ajustes, Familia y amigos, tarjeta CUIDADO."'),
    @('src\SosBlock.tsx', 'unauthorized: sin Ojo Guard MS', 'unauthorized: "Este teléfono ya no está vinculado con Ojo Guard MS."', 'unauthorized: "Este teléfono ya no está vinculado al panel de Ojo Guard."'),
    @('src\SosBlock.tsx', 'red: Revisa / prueba', 'red: "No se pudo mandar. Revisa la conexión y prueba de nuevo."', 'red: "No se pudo mandar. Revisá la conexión y probá de nuevo."'),
    @('src\SosBlock.tsx', 'No se pudo mandar el SOS: Prueba', '"No se pudo mandar el SOS. Prueba de nuevo."', '"No se pudo mandar el SOS. Probá de nuevo."'),
    @('src\SosBlock.tsx', 'Manten apretado (boton)', '>Mantén apretado 3 segundos<', '>Mantené apretado 3 segundos<'),
    @('src\SosBlock.tsx', 'mantenlo apretado: avisa', 'mantenlo apretado 3 segundos y avisa a tu familia con tu ubicación', 'mantenelo apretado 3 segundos y avisá a tu familia con tu ubicación'),
    @('src\SosBlock.tsx', 'Activado: manten apretados', 'Activado: mantén apretados los dos botones de volumen', 'Activado: mantené apretados los dos botones de volumen'),
    @('src\SosBlock.tsx', 'Manten apretados: toca / busca / activalo', 'Mantén apretados los dos botones de volumen durante 3 segundos, aunque la pantalla esté apagada. Para activarlo toca el botón, busca «Ojo Guard SOS» en Accesibilidad y actívalo.', 'Mantené apretados los dos botones de volumen durante 3 segundos, aunque la pantalla esté apagada. Para activarlo tocá el botón, buscá «Ojo Guard SOS» en Accesibilidad y activalo.'),
    @('src\SosBlock.tsx', 'interruptor gris: toca / elige', 'en la información de la app toca los tres puntos de arriba y elige «Permitir configuración restringida».', 'en la información de la app tocá los tres puntos de arriba y elegí «Permitir configuración restringida».'),
    @('src\SosBlock.tsx', 'No interrumpir: abre / activa', 'abre esta pantalla y activa «Anular No interrumpir».', 'abrí esta pantalla y activá «Anular No interrumpir».'),
    @('src\SosBlock.tsx', 'Atajos 1: crea / pega / llamalo', '1. En la app Atajos crea un atajo con la acción «Abrir URL», pega este enlace y llámalo «SOS Ojo Guard».', '1. En la app Atajos creá un atajo con la acción «Abrir URL», pegá este enlace y llamalo «SOS Ojo Guard».'),
    @('src\SosBlock.tsx', 'Atajos 2: dile / elige / agregalo', '2. Para dispararlo: dile a Siri «SOS Ojo Guard»; o en Ajustes › Accesibilidad › Tocar › Tocar atrás elige ese atajo; o agrégalo como control en la pantalla de bloqueo.', '2. Para dispararlo: decile a Siri «SOS Ojo Guard»; o en Ajustes del iPhone › Accesibilidad › Tocar › Tocar atrás elegí ese atajo; o agregalo como control en la pantalla de bloqueo.'),
    @('src\sosTask.ts', 'no vinculado: sin Ojo Guard MS', '"Este teléfono no está vinculado con Ojo Guard MS."', '"Este teléfono no está vinculado al panel de Ojo Guard."'),
    @('src\sosTask.ts', 'Estoy bien: abre / toca', 'Si estás bien, abre Ojo Guard y toca «Estoy bien».', 'Si estás bien, abrí Ojo Guard y tocá «Estoy bien».'),
    @('src\sosTask.ts', 'nadie a quien avisar: suma', '"No hay nadie a quien avisar: suma a alguien a tu familia."', '"No hay nadie a quien avisar: sumá a alguien a tu familia."'),
    @('src\sosTask.ts', 'SOS apagado: Enciendelo', '"Tu SOS está apagado. Enciéndelo en Ajustes, Familia y amigos."', '"Tu SOS está apagado. Encendelo en Ajustes, Familia y amigos."'),
    @('src\sosTask.ts', 'Revisa / prueba / llama', '"Revisa la conexión y prueba de nuevo. Si es una emergencia, llama a emergencias."', '"Revisá la conexión y probá de nuevo. Si es una emergencia, llamá a emergencias."'),
    @('src\sosTask.ts', 'Android activado no responde', 'Apágalo y vuélvelo a prender en Accesibilidad, o haz el chequeo del Dr. Ojo Guard en Configuración > Familia.', 'Apagalo y volvelo a prender en Accesibilidad, o hacé el chequeo del Dr. Ojo Guard en Configuración > Familia.'),
    @('src\sosTask.ts', 'no va a sonar: Entra / toca', 'Entra a Ojo Guard, Configuración > Familia, y toca el botón de la sirena en el Dr. Ojo Guard para arreglarlo.', 'Entrá a Ojo Guard, Configuración > Familia, y tocá el botón de la sirena en el Dr. Ojo Guard para arreglarlo.'),
    @('src\sosTask.ts', 'Enlace de SOS: Abre / ve / copia', '"Abre Ojo Guard, ve a Configuración > Familia y copia de nuevo el enlace del SOS."', '"Abrí Ojo Guard, andá a Configuración > Familia y copiá de nuevo el enlace del SOS."'),
    @('src\ProteccionBlock.tsx', 'alarma de prueba: revisa el volumen', 'Si no la oís, revisa el volumen de alarma', 'Si no la oís, revisá el volumen de alarma'),
    @('src\ProteccionBlock.tsx', 'No pude mandar la prueba: Revisa', 'No pude mandar la prueba. Revisa que las notificaciones estén permitidas.', 'No pude mandar la prueba. Revisá que las notificaciones estén permitidas.'),
    @('src\ProteccionBlock.tsx', 'Toca el boton de cada una', '"Hay cosas para arreglar. Toca el botón de cada una."', '"Hay cosas para arreglar. Tocá el botón de cada una."'),
    @('src\proteccion.ts', 'titulo conexion', 'titulo: "Conexión con Ojo Guard MS"', 'titulo: "Conexión con el panel de Ojo Guard"'),
    @('src\proteccion.ts', 'ya no vinculado', 'vinculado con Ojo Guard MS. Hay que vincularlo de nuevo desde el panel.', 'vinculado al panel de Ojo Guard. Hay que vincularlo de nuevo desde ahí.'),
    @('src\proteccion.ts', 'servidor: Revisa / vuelve', 'Revisa que tengas internet y vuelve a hacer el chequeo.', 'Revisá que tengas internet y volvé a hacer el chequeo.'),
    @('src\proteccion.ts', 'ubicacion revisar: tienes / elige', 'Solo se usa mientras tienes la app abierta. En los ajustes de la app, Ubicación, elige «Siempre».', 'Solo se usa mientras tenés la app abierta. En los ajustes de la app, Ubicación, elegí «Siempre».'),
    @('src\proteccion.ts', 'ubicacion falta: elige', 'el SOS saldría sin tu posición. En los ajustes de la app, Ubicación, elige «Siempre».', 'el SOS saldría sin tu posición. En los ajustes de la app, Ubicación, elegí «Siempre».'),
    @('src\proteccion.ts', 'gesto apagado: Activa', 'los botones de volumen no piden ayuda. Activa «Ojo Guard SOS» en Accesibilidad.', 'los botones de volumen no piden ayuda. Activá «Ojo Guard SOS» en Accesibilidad.'),
    @('src\proteccion.ts', 'gesto: Pruebalo / manten', 'Pruébalo con una vibración: mantén los dos botones de volumen 3 segundos.', 'Probalo con una vibración: mantené los dos botones de volumen 3 segundos.'),
    @('src\proteccion.ts', 'gesto caido: Apaga / vuelvelo', 'Apaga «Ojo Guard SOS» en Accesibilidad y vuélvelo a prender.', 'Apagá «Ojo Guard SOS» en Accesibilidad y volvelo a prender.'),
    @('src\proteccion.ts', 'gesto ok: manten', 'Activado y funcionando: mantén los dos botones de volumen 3 segundos', 'Activado y funcionando: mantené los dos botones de volumen 3 segundos'),
    @('src\proteccion.ts', 'canal sirena: Abre / vuelve', 'Abre Ojo Guard una vez y vuelve a hacer el chequeo.', 'Abrí Ojo Guard una vez y volvé a hacer el chequeo.'),
    @('src\proteccion.ts', 'canal silenciado: Sube / deja', 'Sube la importancia y deja el sonido activado.', 'Subí la importancia y dejá el sonido activado.'),
    @('src\proteccion.ts', 'No interrumpir: Activa', 'Activa «Anular No interrumpir» en este canal.', 'Activá «Anular No interrumpir» en este canal.'),
    @('src\proteccion.ts', 'Bluetooth: Tienes', 'Tienes «${nombre}» conectado por Bluetooth', 'Tenés «${nombre}» conectado por Bluetooth'),
    @('src\proteccion.ts', 'bateria: elige', 'En Batería elige «Sin restricciones».', 'En Batería elegí «Sin restricciones».'),
    @('src\proteccion.ts', 'atajo: pruebalo / avisale / cancelalo', 'y pruébalo una vez (manda un SOS de verdad: avísale a tu familia y cancélalo con «Estoy bien»).', 'y probalo una vez (manda un SOS de verdad: avisale a tu familia y cancelalo con «Estoy bien»).'),
    @('src\proteccion.ts', 'pantalla completa: Activa', 'Activa los avisos de pantalla completa (Android a veces los apaga solo).', 'Activá los avisos de pantalla completa (Android a veces los apaga solo).'),
    @('src\proteccion.ts', 'revision: vuelve', 'Dejala unos minutos con el teléfono bloqueado y vuelve a hacer el chequeo.', 'Dejala unos minutos con el teléfono bloqueado y volvé a hacer el chequeo.'),
    @('src\proteccion.ts', 'revision tarde: Revisa la bateria', 'tardaría en llegar. Revisa la batería.', 'tardaría en llegar. Revisá la batería.'),
    @('src\proteccion.ts', 'iPhone Concentracion: permite', 'en Ajustes › Concentración, en cada modo que uses (No molestar, Trabajo, Dormir…), permite las notificaciones de Ojo Guard.', 'en Ajustes del iPhone › Concentración, en cada modo que uses (No molestar, Trabajo, Dormir…), permití las notificaciones de Ojo Guard.'),
    @('src\proteccion.ts', 'iPhone silencio: revisa', 'el SOS aparece en pantalla pero no suena: revisa que no esté silenciado.', 'el SOS aparece en pantalla pero no suena: revisá que no esté silenciado.'),
    @('src\proteccion.ts', 'iPhone fotos: abres', 'se toma cuando abres Ojo Guard.', 'se toma cuando abrís Ojo Guard.'),
    @('src\proteccion.ts', 'volumen de alarma: revisa', 'revisa en Ajustes › Sonido que no esté en cero.', 'revisá en Ajustes de Android › Sonido que no esté en cero.'),
    @('src\proteccion.ts', 'despues de actualizar: vuelve', 'reiniciar el teléfono, vuelve a hacer el chequeo', 'reiniciar el teléfono, volvé a hacer el chequeo'),
    @('src\ProteccionReforzadaTarjeta.tsx', 'Abrelo en Ajustes', 'Ábrelo en Ajustes › Permisos › Ubicación, vuelve y prende el interruptor.', 'Abrilo en Ajustes de Android › Permisos › Ubicación, volvé y prendé el interruptor.'),
    @('src\ProteccionReforzadaTarjeta.tsx', 'No se pudo dejar activa', 'Abre la app, toca el interruptor de nuevo y, si sigue igual, avísanos.', 'Abrí la app, tocá el interruptor de nuevo y, si sigue igual, avisanos.'),
    @('src\TarjetaPermisos.tsx', 'Toca para ver el estado', '"Toca para ver el estado y el detalle"', '"Tocá para ver el estado y el detalle"'),
    @('src\TarjetaPermisos.tsx', 'Toca para revisarlos', '"Toca para revisarlos"', '"Tocá para revisarlos"'),
    @('src\TarjetaPermisos.tsx', 'toca para arreglar', '· toca para arreglar', '· tocá para arreglar'),
    @('src\TarjetaSaludEntrada.tsx', 'toca para cargarla', '"Todavía vacía · toca para cargarla"', '"Todavía vacía · tocá para cargarla"'),
    @('src\backgroundRemoteTask.ts', 'foto de seguridad: sin Ojo Guard MS', '"Se pidió una foto de seguridad desde Ojo Guard MS."', '"Se pidió una foto de seguridad desde el panel de Ojo Guard."'),
    @('src\liveLocation.ts', 'ubicacion en vivo: sin Ojo Guard MS', '"Se pidió desde Ojo Guard MS. Se apaga sola en unos minutos."', '"Se pidió desde el panel de Ojo Guard. Se apaga sola en unos minutos."'),
    @('src\GruposConfiguracion.tsx', 'grupo conexion: sin Ojo Guard MS', 'titulo: "Ojo Guard MS", resumen: "Cómo se conecta este teléfono con el panel de Ojo Guard MS."', 'titulo: "Panel de Ojo Guard", resumen: "Cómo se conecta este teléfono con el panel de Ojo Guard."'),
    @('src\GruposConfiguracion.tsx', 'grupo diagnostico: sin Ojo Guard MS', 'lo que falta enviar y la conexión con Ojo Guard MS.', 'lo que falta enviar y la conexión con el panel de Ojo Guard.'),
    @('src\GruposConfiguracion.tsx', 'grupo identidad: Confirma / eres tu / puedes', 'Confirma que eres tú con tu DNI y una selfie. Hasta hacerlo no puedes pedir foto y audio a otras personas de tu familia.', 'Confirmá que sos vos con tu DNI y una selfie. Hasta hacerlo no podés pedir foto y audio a otras personas de tu familia.'),
    @('src\GruposConfiguracion.tsx', 'etiqueta accesible panel', 'accessibilityLabel="Abrir el panel de Ojo Guard MS"', 'accessibilityLabel="Abrir el panel de Ojo Guard"'),
    @('src\GruposConfiguracion.tsx', 'etiqueta accesible identidad', 'Verificar mi identidad. Confirma que eres tú con tu DNI y una selfie"', 'Verificar mi identidad. Confirmá que sos vos con tu DNI y una selfie"'),
    @('src\GruposConfiguracion.tsx', 'tarjeta identidad: detalle', 'detalle: "Confirma que eres tú con tu DNI y una selfie"', 'detalle: "Confirmá que sos vos con tu DNI y una selfie"'),
    @('src\indiceBusqueda.ts', 'iphone-robo: Protege', 'titulo: "Protege tu iPhone contra robo"', 'titulo: "Protegé tu iPhone contra robo"'),
    @('src\indiceBusqueda.ts', 'ms: sin Ojo Guard MS', 'titulo: "Ojo Guard MS · Teléfono principal"', 'titulo: "Panel de Ojo Guard · Teléfono principal"'),
    @('src\indiceBusqueda.ts', 'reloj: puedes', 'ayuda: "Un complemento por si te caes y no puedes pedir ayuda"', 'ayuda: "Un complemento por si te caes y no podés pedir ayuda"'),
    @('src\BuscadorAjustes.tsx', 'accesible: quieres buscar', 'accessibilityLabel="Qué quieres buscar en Ajustes"', 'accessibilityLabel="Qué querés buscar en Ajustes"'),
    @('src\BuscadorAjustes.tsx', 'placeholder: quieres buscar', 'placeholder="¿Qué quieres buscar?"', 'placeholder="¿Qué querés buscar?"'),
    @('src\BuscadorAjustes.tsx', 'No encontre: Prueba', 'Prueba con otra palabra, por ejemplo: batería, pin, fotos, permisos o actualizar.', 'Probá con otra palabra, por ejemplo: batería, pin, fotos, permisos o actualizar.'),
    @('src\PaginaChequeo.tsx', 'chequeo: Vincula', 'Vincula este teléfono con Ojo Guard MS para usar el chequeo del Dr. Ojo Guard.', 'Vinculá este teléfono con el panel de Ojo Guard para usar el chequeo del Dr. Ojo Guard.')
)
$descargas = @()

# --- Revisar que todas las anclas esten exactamente una vez, en todos los archivos ---
$archivos = @{}
foreach ($c in $cambios) {
    $ruta = Join-Path $raiz $c[0]
    if (-not (Test-Path $ruta)) { Mal ("No encuentro " + $c[0]); return }
    if (-not $archivos.ContainsKey($c[0])) { $archivos[$c[0]] = Leer $ruta }
}
$ok = $true
foreach ($c in $cambios) {
    $f = $archivos[$c[0]]
    $ancla = Ajustar $c[2] $f.crlf
    $cuantos = Contar $f.texto $ancla
    if ($cuantos -eq 1) { Ok ($c[0] + ": " + $c[1] + ": 1") } else { Mal ($c[0] + ": " + $c[1] + ": " + $cuantos + " (esperaba 1)"); $ok = $false }
}
if (-not $ok) { Mal "Alguna ancla no coincide. No toco nada. Mandame esta pantalla."; return }

# --- Descargar archivos nuevos y verificar que llegaron completos ---
foreach ($d in $descargas) {
    $tmp = (Join-Path $raiz $d[1]) + ".descarga"
    try { Invoke-WebRequest -UseBasicParsing $d[0] -OutFile $tmp } catch { }
    if (-not (Test-Path $tmp) -or (Sha $tmp) -ne $d[2]) {
        foreach ($x in $descargas) { $y = (Join-Path $raiz $x[1]) + ".descarga"; if (Test-Path $y) { Remove-Item -LiteralPath $y -Force } }
        Mal ("No se pudo descargar bien " + $d[1] + ". No toque nada."); return
    }
    Ok ("Descargado y verificado: " + $d[1])
}

# --- Respaldos ---
$tocados = @($archivos.Keys) + @($descargas | ForEach-Object { $_[1] })
foreach ($t in $tocados) {
    $ruta = Join-Path $raiz $t
    if (Test-Path ($ruta + ".bak-21dic2026-textosfamilia")) { Mal ("Ya existe " + $t + ".bak-21dic2026-textosfamilia. No toco nada."); foreach ($x in $descargas) { $y = (Join-Path $raiz $x[1]) + ".descarga"; if (Test-Path $y) { Remove-Item -LiteralPath $y -Force } }; return }
}
$respaldados = @()
foreach ($t in $tocados) {
    $ruta = Join-Path $raiz $t
    if (Test-Path $ruta) { Copy-Item -LiteralPath $ruta -Destination ($ruta + ".bak-21dic2026-textosfamilia"); $respaldados += $t }
}
Ok ("Respaldos creados (.bak-21dic2026-textosfamilia): " + ($respaldados -join ", "))

# --- Aplicar ---
$esperado = @{}
foreach ($k in $archivos.Keys) { $esperado[$k] = $archivos[$k].texto.Length }
$nuevos = @{}
foreach ($k in $archivos.Keys) { $nuevos[$k] = $archivos[$k].texto }
foreach ($c in $cambios) {
    $f = $archivos[$c[0]]
    $ancla = Ajustar $c[2] $f.crlf; $reemplazo = Ajustar $c[3] $f.crlf
    $nuevos[$c[0]] = $nuevos[$c[0]].Replace($ancla, $reemplazo)
    $esperado[$c[0]] = $esperado[$c[0]] + ($reemplazo.Length - $ancla.Length)
}
foreach ($k in $archivos.Keys) { [System.IO.File]::WriteAllText((Join-Path $raiz $k), $nuevos[$k], (New-Object System.Text.UTF8Encoding($archivos[$k].bom))) }
foreach ($d in $descargas) { Move-Item -LiteralPath ((Join-Path $raiz $d[1]) + ".descarga") -Destination (Join-Path $raiz $d[1]) -Force }

# --- Verificar ---
$todoBien = $true
function Chk([string]$que, [bool]$cond) { if ($cond) { Ok $que } else { Mal $que; $script:todoBien = $false } }
foreach ($c in $cambios) {
    $v = (Leer (Join-Path $raiz $c[0]))
    Chk ($c[0] + ": " + $c[1] + " aplicado") ((Contar $v.texto (Ajustar $c[3] $v.crlf)) -eq 1)
}
foreach ($k in $archivos.Keys) {
    $largo = (Leer (Join-Path $raiz $k)).texto.Length
    Chk ($k + ": largo " + $largo + " (esperado " + $esperado[$k] + ")") ($largo -eq $esperado[$k])
}
foreach ($d in $descargas) { Chk ($d[1] + ": verificado") ((Sha (Join-Path $raiz $d[1])) -eq $d[2]) }

if (-not $todoBien) {
    Mal "Algo no salio bien. Restauro todo desde los respaldos."
    foreach ($t in $tocados) {
        $ruta = Join-Path $raiz $t
        if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-21dic2026-textosfamilia") -Destination $ruta -Force }
        elseif (Test-Path $ruta) { Remove-Item -LiteralPath $ruta -Force }
    }
    Mal "Restaurado. Mandame esta pantalla."
    return
}
Write-Host ""
Ok "Archivos listos. Reviso que la app compile (puede tardar un minuto)..."
& npx.cmd tsc --noEmit
if ($LASTEXITCODE -ne 0) {
    Mal "La revision de tipos encontro errores (arriba). Dejo todo como estaba."
    foreach ($t in $tocados) { $ruta = Join-Path $raiz $t; if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-21dic2026-textosfamilia") -Destination $ruta -Force } }
    Mal "Restaurado. Mandame esta pantalla."
    return
}
Write-Host ""
Ok "LISTO: la app compila bien. Familia, SOS, proteccion, permisos y buscador ahora hablan de vos y sin Ojo Guard MS a la vista (sale en la PROXIMA build, Android e iPhone)."
Write-Host ""
