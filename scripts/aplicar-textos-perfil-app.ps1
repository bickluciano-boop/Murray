# aplicar-textos-perfil-app.ps1 - App (PROXIMA build, Android e iPhone): tanda 4b de la revision de textos: presentacion, perfil, identidad, borrar cuenta, salud, actualizar y reloj en voseo, sin "Ojo Guard MS" a la vista.
# Cambia archivos de src\ (respaldo .bak-21dic2026-textosperfil en cada uno). Va en la carpeta de la APP. Si una frase no coincide, no toca nada.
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
if (-not (Test-Path (Join-Path $raiz "src\PaginaActualizar.tsx"))) { Mal "No encuentro src\PaginaActualizar.tsx en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "src\PaginaActualizar.tsx")).texto 'Ya tenés la última versión') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
$cambios = @(
    @('src\Bienvenida.tsx', 'maqueta teclado: INGRESA EL CODIGO', 'marginTop: 14 }}>INGRESA EL CÓDIGO</Text>', 'marginTop: 14 }}>INGRESÁ TU CLAVE</Text>'),
    @('src\Bienvenida.tsx', 'huella: Entras', 'sub="Entras sin QR, con passkey"', 'sub="Entrás sin QR, con passkey"'),
    @('src\Bienvenida.tsx', 'circulo: Invitas / tu decides', 'sub="Invitas con un código, tú decides quién entra"', 'sub="Invitás con un código, vos decidís quién entra"'),
    @('src\Bienvenida.tsx', 'pantalla 1: puedes hacer', 'Te mostramos qué puedes hacer.', 'Te mostramos qué podés hacer.'),
    @('src\Bienvenida.tsx', 'pantalla 2: Mira', 'titulo: "Mira dónde están los tuyos"', 'titulo: "Mirá dónde están los tuyos"'),
    @('src\Bienvenida.tsx', 'pantalla 3: Eliges / llegas / tocas', 'texto: "Eliges a dónde vas y cuánto tardas. Si no llegas a tiempo, les avisamos a tus referentes con tu última ubicación. Al llegar, tocas «Llegué»."', 'texto: "Elegís a dónde vas y cuánto tardás. Si no llegás a tiempo, les avisamos a tus referentes con tu última ubicación. Al llegar, tocás «Llegué»."'),
    @('src\Bienvenida.tsx', 'pantalla 4: Pide / Manten', 'titulo: "Pide ayuda en un segundo", texto: "Mantén el botón SOS 3 segundos', 'titulo: "Pedí ayuda en un segundo", texto: "Mantené el botón SOS 3 segundos'),
    @('src\Bienvenida.tsx', 'pantalla 4: puedes pedir', 'También puedes pedir ayuda sin abrir la app', 'También podés pedir ayuda sin abrir la app'),
    @('src\Bienvenida.tsx', 'pantalla 5: Tienes / senuelo', 'texto: "Tienes dos claves: la tuya y una señuelo, por si alguien te obliga a abrir.', 'texto: "Tenés dos claves: la tuya y una trampa, por si alguien te obliga a abrir.'),
    @('src\Bienvenida.tsx', 'pantalla 6: pierdes / Hazlo / ubicalo / activa', 'titulo: "Si pierdes el teléfono", texto: "Hazlo sonar, ubícalo en el mapa y activa el Modo perdido', 'titulo: "Si perdés el teléfono", texto: "Hacelo sonar, ubicalo en el mapa y activá el Modo perdido'),
    @('src\Bienvenida.tsx', 'pantalla 7: Suma objetos', 'texto: "Suma tus objetos y accesorios con Bluetooth.', 'texto: "Sumá tus objetos y accesorios con Bluetooth.'),
    @('src\Bienvenida.tsx', 'pantalla 7: buscas', 'Con «Detectar cerca» buscas accesorios a tu alrededor.', 'Con «Detectar cerca» buscás accesorios a tu alrededor.'),
    @('src\Bienvenida.tsx', 'pantalla 8: Pide / comparala', 'texto: "Pide una evidencia de tus equipos vinculados, con foto, audio y ubicación. Y compárala con tus propias fotos', 'texto: "Pedí una evidencia de tus equipos vinculados, con foto, audio y ubicación. Y comparala con tus propias fotos'),
    @('src\Bienvenida.tsx', 'pantalla 9: Suma telefonos', 'texto: "Suma teléfonos, relojes con chip', 'texto: "Sumá teléfonos, relojes con chip'),
    @('src\Bienvenida.tsx', 'pantalla 10: Elige un lugar', 'texto: "Elige un lugar, como Casa o el Colegio', 'texto: "Elegí un lugar, como Casa o el Colegio'),
    @('src\Bienvenida.tsx', 'pantalla 11: activas / Entras', 'si lo activas, por SMS. Entras sin QR, con huella o código de 6 números.', 'si lo activás, por SMS. Entrás sin QR, con huella o código de 6 números.'),
    @('src\Bienvenida.tsx', 'pantalla 12: sin Ojo Guard MS', 'texto: "Ojo Guard MS: el mapa de la familia', 'texto: "El panel de Ojo Guard: el mapa de la familia'),
    @('src\ArranqueIdentidad.tsx', 'camara: Activala / volve', '"Necesitamos la cámara para este paso. Actívala en los ajustes del teléfono y vuelve."', '"Necesitamos la cámara para este paso. Activala en los ajustes del teléfono y volvé."'),
    @('src\ArranqueIdentidad.tsx', 'sacar foto: Prueba', '"No se pudo sacar la foto. Prueba de nuevo."', '"No se pudo sacar la foto. Probá de nuevo."'),
    @('src\ArranqueIdentidad.tsx', 'galeria: Prueba', '"No se pudo abrir la galería. Prueba de nuevo."', '"No se pudo abrir la galería. Probá de nuevo."'),
    @('src\ArranqueIdentidad.tsx', 'guardar foto: Revisa / prueba', '"No se pudo guardar la foto. Revisa que el teléfono tenga espacio y prueba de nuevo."', '"No se pudo guardar la foto. Revisá que el teléfono tenga espacio y probá de nuevo."'),
    @('src\ArranqueIdentidad.tsx', 'punto doble', 'Podés cambiarla cuando quieras..', 'Podés cambiarla cuando quieras.'),
    @('src\FotoPerfil.tsx', 'camara: Activala / volve', '"Necesitamos la cámara para sacar la foto. Actívala en los ajustes del teléfono y vuelve."', '"Necesitamos la cámara para sacar la foto. Activala en los ajustes del teléfono y volvé."'),
    @('src\FotoPerfil.tsx', 'sacar foto: Prueba', '"No se pudo sacar la foto. Prueba de nuevo."', '"No se pudo sacar la foto. Probá de nuevo."'),
    @('src\FotoPerfil.tsx', 'galeria: Prueba', '"No se pudo abrir la galería. Prueba de nuevo."', '"No se pudo abrir la galería. Probá de nuevo."'),
    @('src\FotoPerfil.tsx', 'compartir con circulo: Revisa / toca', 'Revisa la conexión y toca Compartir con mi círculo.', 'Revisá la conexión y tocá Compartir con mi círculo.'),
    @('src\FotoPerfil.tsx', 'guardar foto: Revisa / prueba', '"No se pudo guardar la foto. Revisa que el teléfono tenga espacio y prueba de nuevo."', '"No se pudo guardar la foto. Revisá que el teléfono tenga espacio y probá de nuevo."'),
    @('src\FotoPerfil.tsx', 'compartir: Revisa / prueba', '"No se pudo compartir. Revisa la conexión y prueba de nuevo."', '"No se pudo compartir. Revisá la conexión y probá de nuevo."'),
    @('src\FotoPerfil.tsx', 'dejar de compartir: puedes / Revisa', 'la puedes volver a compartir cuando quieras.', 'la podés volver a compartir cuando quieras.'),
    @('src\FotoPerfil.tsx', 'dejar de compartir: Revisa / prueba', '"No se pudo dejar de compartir. Revisa la conexión y prueba de nuevo."', '"No se pudo dejar de compartir. Revisá la conexión y probá de nuevo."'),
    @('src\FotoPerfil.tsx', 'sin foto: Saca o elige', 'Saca o elige una nueva para que vuelva a verse.', 'Sacá o elegí una nueva para que vuelva a verse.'),
    @('src\BorrarCuenta.tsx', 'sin vinculo: Entra / vuelve', 'Este teléfono ya no está vinculado a la cuenta. Entra con tu código y vuelve a intentar.', 'Este teléfono ya no está vinculado a la cuenta. Entrá con tu código y volvé a intentar.'),
    @('src\BorrarCuenta.tsx', 'no se borro: prueba', 'No se borró nada: prueba de nuevo en unos minutos.', 'No se borró nada: probá de nuevo en unos minutos.'),
    @('src\BorrarCuenta.tsx', 'sin conexion: revisa / prueba', 'No se borró nada: revisa internet y prueba de nuevo.', 'No se borró nada: revisá internet y probá de nuevo.'),
    @('src\BorrarCuenta.tsx', 'casi todo: quieres / escribinos', 'Si quieres que revisemos que no quede nada, escríbenos a soporte@ojoguard.app.', 'Si querés que revisemos que no quede nada, escribinos a soporte@ojoguard.app.'),
    @('src\BorrarCuenta.tsx', 'cerrar: Cierra / Desliza', '"Cierra Ojo Guard para terminar." : "Desliza hacia arriba para cerrar Ojo Guard."', '"Cerrá Ojo Guard para terminar." : "Deslizá hacia arriba para cerrar Ojo Guard."'),
    @('src\BorrarCuenta.tsx', 'volver a usar: abrila / crea', 'ábrela de nuevo y crea una cuenta nueva.', 'abrila de nuevo y creá una cuenta nueva.'),
    @('src\BorrarCuenta.tsx', 'tu dejas de ver', 'y tú dejas de ver a tu familia.', 'y vos dejás de ver a tu familia.'),
    @('src\BorrarCuenta.tsx', 'confirmar: escribe', 'Para confirmar, escribe {PALABRA}:', 'Para confirmar, escribí {PALABRA}:'),
    @('src\BorrarCuenta.tsx', 'accesible: Escribe BORRAR', 'accessibilityLabel="Escribe BORRAR para confirmar"', 'accessibilityLabel="Escribí BORRAR para confirmar"'),
    @('src\TarjetaSaludPantalla.tsx', 'guardar: Revisa / prueba', '"No se pudo guardar. Revisa que el teléfono tenga espacio y prueba de nuevo."', '"No se pudo guardar. Revisá que el teléfono tenga espacio y probá de nuevo."'),
    @('src\TarjetaSaludPantalla.tsx', 'camara: Activalo', '"Se necesita el permiso de la cámara para sacar la foto. Actívalo en los ajustes del teléfono."', '"Se necesita el permiso de la cámara para sacar la foto. Activalo en los ajustes del teléfono."'),
    @('src\TarjetaSaludPantalla.tsx', 'sacar foto: Prueba', '"No se pudo sacar la foto. Prueba de nuevo."', '"No se pudo sacar la foto. Probá de nuevo."'),
    @('src\TarjetaSaludPantalla.tsx', 'galeria: Prueba', '"No se pudo abrir la galería. Prueba de nuevo."', '"No se pudo abrir la galería. Probá de nuevo."'),
    @('src\TarjetaSaludPantalla.tsx', 'guardar foto: Revisa / prueba', '"No se pudo guardar la foto. Revisa que el teléfono tenga espacio y prueba de nuevo."', '"No se pudo guardar la foto. Revisá que el teléfono tenga espacio y probá de nuevo."'),
    @('src\TarjetaSaludPantalla.tsx', 'Toca para ampliar', '. Toca para ampliar`}', '. Tocá para ampliar`}'),
    @('src\TarjetaSaludPantalla.tsx', 'Vuelve a cargarla', 'No se encontró la foto en este teléfono. Vuelve a cargarla.', 'No se encontró la foto en este teléfono. Volvé a cargarla.'),
    @('src\TarjetaSaludPantalla.tsx', 'la tienes a mano', 'teléfono y la tienes a mano cuando la necesites.', 'teléfono y la tenés a mano cuando la necesites.'),
    @('src\TarjetaSaludPantalla.tsx', 'Alergias: puedes', '"Alergias (puedes escribir otras)"', '"Alergias (podés escribir otras)"'),
    @('src\TarjetaSaludPantalla.tsx', 'Otros medicamentos: tomas', '"Otros medicamentos (los que tomas de vez en cuando)"', '"Otros medicamentos (los que tomás de vez en cuando)"'),
    @('src\TarjetaSaludPantalla.tsx', 'Toca para cerrar', '>Toca para cerrar</Text>', '>Tocá para cerrar</Text>'),
    @('src\VerificarIdentidad.tsx', 'cara no coincide: Prueba', 'Prueba de nuevo con buena luz y de frente.', 'Probá de nuevo con buena luz y de frente.'),
    @('src\VerificarIdentidad.tsx', 'DNI no figura: Revisa', 'Revisa el número y el sexo.', 'Revisá el número y el sexo.'),
    @('src\VerificarIdentidad.tsx', 'registro no responde: Prueba', '"El registro oficial no responde en este momento. Prueba en unos minutos."', '"El registro oficial no responde en este momento. Probá en unos minutos."'),
    @('src\VerificarIdentidad.tsx', 'no se pudo verificar: Revisa / prueba', 'No se pudo verificar tu identidad esta vez. Revisa los datos y prueba de nuevo.', 'No se pudo verificar tu identidad esta vez. Revisá los datos y probá de nuevo.'),
    @('src\VerificarIdentidad.tsx', 'no vinculado: Entra / vuelve', 'Este teléfono todavía no está vinculado a tu cuenta. Entra con tu código y vuelve a intentar.', 'Este teléfono todavía no está vinculado a tu cuenta. Entrá con tu código y volvé a intentar.'),
    @('src\VerificarIdentidad.tsx', 'intentos: Prueba manana', 'Hoy ya usaste todos los intentos. Prueba de nuevo mañana.', 'Hoy ya usaste todos los intentos. Probá de nuevo mañana.'),
    @('src\VerificarIdentidad.tsx', 'DNI: Revisa el numero', 'Revisa el número de DNI: tiene que tener 7 u 8 números.', 'Revisá el número de DNI: tiene que tener 7 u 8 números.'),
    @('src\VerificarIdentidad.tsx', 'sexo: Elige', 'Elige el sexo que figura en tu DNI.', 'Elegí el sexo que figura en tu DNI.'),
    @('src\VerificarIdentidad.tsx', 'consentimiento: Actualiza / prueba', 'Falta aceptar el consentimiento. Actualiza Ojo Guard a la última versión y prueba de nuevo.', 'Falta aceptar el consentimiento. Actualizá Ojo Guard a la última versión y probá de nuevo.'),
    @('src\VerificarIdentidad.tsx', 'sin conexion: Revisa / prueba', '"Sin conexión. Revisa internet y prueba de nuevo."', '"Sin conexión. Revisá internet y probá de nuevo."'),
    @('src\VerificarIdentidad.tsx', 'servicio no disponible: Prueba', '"El servicio de verificación no está disponible ahora. Prueba más tarde."', '"El servicio de verificación no está disponible ahora. Probá más tarde."'),
    @('src\VerificarIdentidad.tsx', 'camara selfie: Activala / volve', '"Necesitamos la cámara para la selfie. Actívala en los ajustes del teléfono y vuelve."', '"Necesitamos la cámara para la selfie. Activala en los ajustes del teléfono y volvé."'),
    @('src\VerificarIdentidad.tsx', 'preparar foto: Prueba', '"No se pudo preparar la foto. Prueba de nuevo."', '"No se pudo preparar la foto. Probá de nuevo."'),
    @('src\VerificarIdentidad.tsx', 'sacar foto: Prueba', '"No se pudo sacar la foto. Prueba de nuevo."', '"No se pudo sacar la foto. Probá de nuevo."'),
    @('src\VerificarIdentidad.tsx', 'luz: Busca / Evita', '"Busca una luz que te dé de frente, por ejemplo una ventana. Evita la luz de atrás."', '"Buscá una luz que te dé de frente, por ejemplo una ventana. Evitá la luz de atrás."'),
    @('src\VerificarIdentidad.tsx', 'solo tu en la imagen', '"Celular quieto, a la altura de los ojos, y solo tú en la imagen."', '"Celular quieto, a la altura de los ojos, y solo vos en la imagen."'),
    @('src\VerificarIdentidad.tsx', 'ya puedes pedir (listo)', 'Ya puedes pedir foto y audio a las personas de tu familia desde el mapa. No hace falta hacer nada más.', 'Ya podés pedir foto y audio a las personas de tu familia desde el mapa. No hace falta hacer nada más.'),
    @('src\VerificarIdentidad.tsx', 'Espera un poco', '{titulo("Espera un poco para volver a intentar")}', '{titulo("Esperá un poco para volver a intentar")}'),
    @('src\VerificarIdentidad.tsx', 'Mientras tanto puedes', 'Mientras tanto puedes usar Ojo Guard con normalidad.', 'Mientras tanto podés usar Ojo Guard con normalidad.'),
    @('src\VerificarIdentidad.tsx', 'eres tu (RENAPER)', 'Para confirmar que eres tú, vamos a comparar tu selfie', 'Para confirmar que sos vos, vamos a comparar tu selfie'),
    @('src\VerificarIdentidad.tsx', 'Puedes pedir que borremos', 'Puedes pedir que borremos tus datos cuando quieras.', 'Podés pedir que borremos tus datos cuando quieras.'),
    @('src\VerificarIdentidad.tsx', 'Para que: eres tu', 'Solo para confirmar que eres tú. No usamos tus datos', 'Solo para confirmar que sos vos. No usamos tus datos'),
    @('src\VerificarIdentidad.tsx', 'derechos: puedes / escribe', 'Es opcional: puedes omitirlo y usar Ojo Guard igual. Para borrar tus datos: Perfil > Borrar mi cuenta, o escribe a soporte@ojoguard.app.', 'Es opcional: podés omitirlo y usar Ojo Guard igual. Para borrar tus datos: Perfil > Borrar mi cuenta, o escribí a soporte@ojoguard.app.'),
    @('src\VerificarIdentidad.tsx', 'Verifica tu identidad', '{sinTituloPropio ? null : titulo("Verifica tu identidad")}', '{sinTituloPropio ? null : titulo("Verificá tu identidad")}'),
    @('src\VerificarIdentidad.tsx', 'Confirmamos que eres tu', '"Confirmamos que eres tú con tu DNI y una selfie. Es opcional por ahora', '"Confirmamos que sos vos con tu DNI y una selfie. Es opcional por ahora'),
    @('src\VerificarIdentidad.tsx', 'Pon tu cara', 'Pon tu cara dentro del óvalo, de frente y sin moverte.', 'Poné tu cara dentro del óvalo, de frente y sin moverte.'),
    @('src\VerificarIdentidad.tsx', 'saca otra', 'Si no, saca otra antes de enviar.', 'Si no, sacá otra antes de enviar.'),
    @('src\VerificarIdentidad.tsx', 'Listo: eres tu / puedes', 'Listo: confirmamos que eres tú. Ya puedes pedir foto y audio a las personas de tu familia desde el mapa.', 'Listo: confirmamos que sos vos. Ya podés pedir foto y audio a las personas de tu familia desde el mapa.'),
    @('src\PaginaActualizar.tsx', 'Ya tienes', 'Ya tienes la última versión (${e.publicada})', 'Ya tenés la última versión (${e.publicada})'),
    @('src\PaginaActualizar.tsx', 'Toca Descargar', 'Toca "Descargar la nueva versión".', 'Tocá "Descargar la nueva versión".'),
    @('src\PaginaActualizar.tsx', 'Puedes bajarla igual', 'Puedes bajarla igual.', 'Podés bajarla igual.'),
    @('src\PaginaActualizar.tsx', 'No pude consultar: Revisa / intenta', '"No pude consultar la última versión. Revisa la conexión e intenta de nuevo."', '"No pude consultar la última versión. Revisá la conexión e intentá de nuevo."'),
    @('src\PaginaActualizar.tsx', 'Bajas / instalas / avisanos', 'Bajas el archivo y lo instalas encima de esta versión. Si Android dice que no se puede instalar, no borres la app: avísanos.', 'Bajás el archivo y lo instalás encima de esta versión. Si Android dice que no se puede instalar, no borres la app: avisanos.'),
    @('src\PaginaActualizar.tsx', 'Toca para actualizar', '(${estado.publicada}). Toca para actualizar.', '(${estado.publicada}). Tocá para actualizar.'),
    @('src\PaginaActualizar.tsx', 'toca para ver si hay una nueva', '"Versión de Ojo Guard: toca para ver si hay una nueva."', '"Versión de Ojo Guard: tocá para ver si hay una nueva."'),
    @('src\RelojCaidasAviso.tsx', 'no te mueves / respondes', 'y no te mueves, te pregunta si estás bien. Si no respondes, puede llamar a emergencias', 'y no te movés, te pregunta si estás bien. Si no respondés, puede llamar a emergencias'),
    @('src\RelojCaidasAviso.tsx', 'video: Revisa / intentalo', '"No se pudo cargar el video. Revisa tu conexión a internet e inténtalo de nuevo."', '"No se pudo cargar el video. Revisá tu conexión a internet e intentá de nuevo."'),
    @('src\domain.ts', 'correo: Ingresa', 'errors.push("Ingresa un correo válido.");', 'errors.push("Ingresá un correo válido.");'),
    @('src\domain.ts', 'nombre: Ingresa', 'errors.push("Ingresa un nombre para este teléfono.");', 'errors.push("Ingresá un nombre para este teléfono.");')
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
    if (Test-Path ($ruta + ".bak-21dic2026-textosperfil")) { Mal ("Ya existe " + $t + ".bak-21dic2026-textosperfil. No toco nada."); foreach ($x in $descargas) { $y = (Join-Path $raiz $x[1]) + ".descarga"; if (Test-Path $y) { Remove-Item -LiteralPath $y -Force } }; return }
}
$respaldados = @()
foreach ($t in $tocados) {
    $ruta = Join-Path $raiz $t
    if (Test-Path $ruta) { Copy-Item -LiteralPath $ruta -Destination ($ruta + ".bak-21dic2026-textosperfil"); $respaldados += $t }
}
Ok ("Respaldos creados (.bak-21dic2026-textosperfil): " + ($respaldados -join ", "))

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
        if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-21dic2026-textosperfil") -Destination $ruta -Force }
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
    foreach ($t in $tocados) { $ruta = Join-Path $raiz $t; if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-21dic2026-textosperfil") -Destination $ruta -Force } }
    Mal "Restaurado. Mandame esta pantalla."
    return
}
Write-Host ""
Ok "LISTO: la app compila bien. Presentacion, perfil, identidad, borrar cuenta, salud y actualizar ahora hablan de vos y sin Ojo Guard MS a la vista (sale en la PROXIMA build, Android e iPhone)."
Write-Host ""
