# respaldo-ojo-guard.ps1
# Arma el RESPALDO de la APP y del PANEL de Ojo Guard.
# SOLO COPIA: no cambia, no mueve y no borra nada de tus carpetas originales.
# Crea una carpeta NUEVA (C:\RESPALDO-OJO-GUARD\AAAA-MM-DD_HHMM) con:
#   COMPLETO      = todo el codigo, con historial (.git) y archivos de claves. Solo para vos.
#   PARA-MOSTRAR  = el codigo SIN archivos de claves, SIN volcados de datos, SIN historial y SIN copias .bak.
param(
  [string]$App   = 'C:\Users\ng\Downloads\CARPETA PRINCIPAL OJO GUARD ANDROID\OJOGUARDANDROIDV30 (1)310826\OJO-GUARD-ANDROID-V30',
  [string]$Panel = 'C:\Users\ng\Downloads\CARPETA PRINCIPAL OJO GUARD MS\OJOGUARDMSV30completo2608\OJO-GUARD-MS-V30',
  [string]$Raiz  = 'C:\RESPALDO-OJO-GUARD',
  [switch]$NoAbrir
)

$ErrorActionPreference = 'Stop'
function Ok($t)  { Write-Host ('OK    ' + $t) -ForegroundColor Green }
function Mal($t) { Write-Host ('MAL   ' + $t) -ForegroundColor Red }
function Avi($t) { Write-Host ('AVISO ' + $t) -ForegroundColor Yellow }

# Carpetas que NO entran (se regeneran o son cache). A proposito NO se saltea build ni dist: podrian tener codigo.
$pesadas = @('node_modules', '.wrangler', '.expo', 'Pods', '.gradle', '.cxx', 'DerivedData')
# Lo que NO entra en la copia PARA-MOSTRAR (filtro por NOMBRE de archivo; no se lee el interior).
$xfMostrar = @('google-services.json', 'GoogleService-Info.plist', 'credentials.json', '.env*', '.dev.vars',
  '*.jks', '*.keystore', '*.p8', '*.p12', '*.mobileprovision', '*.pem', '*.key',
  'ojo-guard-base*', 'volcado*', 'extracto*', 'inventario-panel.txt', 'poner-clave*', '*.bak*', '*.backup*')
# Cantidad de archivos que dio el inventario (sin .git; el inventario tambien salteaba build y dist).
$esperado = @{ 'APP' = 892; 'PANEL' = 716 }

function Copiar($origen, $nombre, $variante) {
  $stg = Join-Path $tmp ('OJO-GUARD-' + $nombre + '-' + $variante)
  $xd = $pesadas
  $xf = @()
  if ($variante -eq 'PARA-MOSTRAR') { $xd = $pesadas + @('.git'); $xf = $xfMostrar }
  $ra = @($origen, $stg, '/E', '/XJ', '/R:1', '/W:1', '/NFL', '/NDL', '/NJH', '/NJS', '/NP', '/XD') + $xd
  if ($xf.Count -gt 0) { $ra += '/XF'; $ra += $xf }
  & robocopy @ra | Out-Null
  if ($LASTEXITCODE -ge 8) { throw ('robocopy fallo copiando ' + $nombre + ' (' + $variante + '), codigo ' + $LASTEXITCODE) }
  return $stg
}

function Revisar($stg, $zip, $nombre, $variante) {
  $enStg = @(Get-ChildItem -LiteralPath $stg -Recurse -File -Force).Count
  $z = [System.IO.Compression.ZipFile]::OpenRead($zip)
  try {
    $archivos = @($z.Entries | Where-Object { $_.Name -ne '' })
    $enZip = $archivos.Count
    $conNM = @($archivos | Where-Object { $_.FullName -match '(^|[\\/])node_modules[\\/]' }).Count
    $sinGit = @($archivos | Where-Object { $_.FullName -notmatch '(^|[\\/])\.git[\\/]' }).Count
    $conGit = $enZip - $sinGit
  } finally { $z.Dispose() }
  if ($enZip -ne $enStg) { throw ('El zip de ' + $nombre + ' ' + $variante + ' tiene ' + $enZip + ' archivos y la copia tiene ' + $enStg) }
  if ($conNM -ne 0) { throw ('El zip de ' + $nombre + ' ' + $variante + ' trae node_modules (' + $conNM + ' archivos)') }
  Ok ($nombre + ' ' + $variante + ': ' + $enZip + ' archivos en el zip (' + $conGit + ' del historial .git), igual que la copia')
  if ($variante -eq 'COMPLETO') {
    if ($sinGit -eq $esperado[$nombre]) { Ok ($nombre + ' COMPLETO: ' + $sinGit + ' archivos sin historial = lo que dio el inventario') }
    else { Avi ($nombre + ' COMPLETO: ' + $sinGit + ' archivos sin historial; el inventario habia dado ' + $esperado[$nombre] + ' (si es MAS, pueden ser carpetas build o dist que el inventario salteaba; revisalo con calma)') }
  }
}

try {
  Add-Type -AssemblyName System.IO.Compression.FileSystem

  foreach ($p in @($App, $Panel)) { if (-not (Test-Path -LiteralPath $p)) { throw ('No encuentro la carpeta: ' + $p) } }
  Ok 'Encontre las carpetas de la app y del panel'
  if (-not (Get-Command robocopy -ErrorAction SilentlyContinue)) { throw 'No encuentro robocopy (viene con Windows)' }

  $dest = Join-Path $Raiz (Get-Date -Format 'yyyy-MM-dd_HHmm')
  if (Test-Path -LiteralPath $dest) { throw ('Ya existe ' + $dest + ' (espera un minuto y volve a correrlo)') }

  try {
    $unidad = (Split-Path -Path $dest -Qualifier).TrimEnd(':')
    $libre = [math]::Round((Get-PSDrive -Name $unidad).Free / 1GB, 1)
  } catch { $libre = $null }
  if ($null -eq $libre) { Avi 'No pude medir el espacio libre; sigo' }
  elseif ($libre -lt 5) { throw ('Poco espacio libre: ' + $libre + ' GB (hacen falta 5 GB)') }
  else { Ok ('Espacio libre: ' + $libre + ' GB') }

  New-Item -ItemType Directory -Path $dest -Force | Out-Null
  $tmp = Join-Path $dest '_tmp'
  New-Item -ItemType Directory -Path $tmp -Force | Out-Null
  Ok ('Carpeta del respaldo: ' + $dest)

  $trabajos = @(
    @{ Nombre = 'APP';   Origen = $App },
    @{ Nombre = 'PANEL'; Origen = $Panel }
  )
  foreach ($t in $trabajos) {
    foreach ($variante in @('COMPLETO', 'PARA-MOSTRAR')) {
      Write-Host ('... copiando ' + $t.Nombre + ' ' + $variante) -ForegroundColor Cyan
      $stg = Copiar $t.Origen $t.Nombre $variante
      $zip = Join-Path $dest ('OJO-GUARD-' + $t.Nombre + '-' + $variante + '.zip')
      Write-Host ('... comprimiendo ' + $t.Nombre + ' ' + $variante) -ForegroundColor Cyan
      [System.IO.Compression.ZipFile]::CreateFromDirectory($stg, $zip, [System.IO.Compression.CompressionLevel]::Optimal, $true)
      Revisar $stg $zip $t.Nombre $variante
    }
  }

  # Huellas SHA-256 de cada zip
  $lineas = @()
  foreach ($z in (Get-ChildItem -LiteralPath $dest -Filter '*.zip' | Sort-Object Name)) {
    $h = (Get-FileHash -LiteralPath $z.FullName -Algorithm SHA256).Hash.ToLower()
    $lineas += ($h + '  ' + $z.Name + '  (' + [math]::Round($z.Length / 1MB, 1) + ' MB)')
  }
  Set-Content -LiteralPath (Join-Path $dest 'LISTA-SHA256.txt') -Value $lineas -Encoding UTF8
  Ok 'Lista de huellas SHA-256 escrita'

  # LEEME
  try { $nodeV = (& node -v) } catch { $nodeV = 'no estaba instalado' }
  try { $npmV = (& npm.cmd -v) } catch { try { $npmV = (& npm -v) } catch { $npmV = 'no estaba instalado' } }
  $fecha = Get-Date -Format 'yyyy-MM-dd HH:mm'
  $leeme = @'
OJO GUARD - RESPALDO DEL CODIGO
Armado: {{FECHA}}   (Node {{NODE}}, npm {{NPM}} en la PC donde se armo)

QUE HAY EN ESTA CARPETA
- OJO-GUARD-APP-COMPLETO.zip
    La app (iPhone y Android son UN solo proyecto Expo / React Native). Trae el historial (.git)
    y el archivo google-services.json. SOLO PARA EL DUENO: guardarlo en discos propios.
- OJO-GUARD-PANEL-COMPLETO.zip
    El panel y el servidor (Cloudflare Worker). Trae un archivo .sql de la base del 14/09/2026
    (por su nombre, un volcado de la base) y archivos volcado-* y extracto-*: pueden tener datos
    de personas y claves. SOLO PARA EL DUENO.
- OJO-GUARD-APP-PARA-MOSTRAR.zip y OJO-GUARD-PANEL-PARA-MOSTRAR.zip
    Lo mismo sin archivos de claves, sin volcados, sin historial y sin copias .bak/.backup.
    El filtro es por NOMBRE de archivo: no se leyo el interior. Antes de mostrarlo afuera conviene
    revisar que no haya claves escritas dentro de algun archivo (por ejemplo app.json, eas.json, wrangler.toml).
- LISTA-SHA256.txt
    La huella de cada .zip, para comprobar que no se danaron al copiarlos.

COMO SE RECONSTRUYE (resumen)
APP (iPhone y Android):
  1. Descomprimir el zip. Instalar Node.js y, dentro de la carpeta, correr:  npm ci
     (la copia no trae node_modules: se regeneran desde package-lock.json).
  2. Las compilaciones se hacen en la nube de Expo (EAS), con la cuenta Expo del dueno
     (proyecto @lubick1975/ojo-guard-native):
        npx eas build --platform ios
        npx eas build --platform android
  3. Las credenciales de firma (certificados de Apple, llave de Android) NO estan en esta copia:
     viven en las cuentas de Expo, Apple y Google del dueno.
PANEL (servidor):
  1. Descomprimir el zip. Dentro de la carpeta correr:  npm ci
  2. Cuenta de Cloudflare del dueno: Worker ojo-guard-ms-api, base D1 ojo-guard-ms, dominio ojoguard.app.
     La configuracion esta en wrangler.toml; la estructura de la base, en la carpeta migrations.
  3. Publicar:  npx wrangler deploy   (ATENCION: publica en produccion).
  4. Los secretos del Worker (claves de servicios) NO estan en esta copia: se cargan con wrangler secret put.
  La base de datos con los datos de las personas NO esta incluida.

HISTORIA Y NOTAS
Cada cambio, prueba y decision esta anotado en GitHub: repositorio bickluciano-boop/Murray,
carpeta scripts, archivo PENDIENTES-OJO-GUARD.md (alli tambien estan todos los instaladores).

ESTADO AL 23/12/2026 (segun esas notas; no se verifico desde esta carpeta)
  Panel publicado: version del Worker 635501c5-4529-463d-9f07-39ab88d21724.
  App: iPhone build 96, Android build 226.

CUENTAS Y CLAVES: NO van en esta carpeta. Anotarlas aparte, en un lugar seguro del dueno
(Apple, Expo, Google/Android, Cloudflare, el dominio, el correo de soporte).
'@
  $leeme = $leeme.Replace('{{FECHA}}', $fecha).Replace('{{NODE}}', [string]$nodeV).Replace('{{NPM}}', [string]$npmV)
  Set-Content -LiteralPath (Join-Path $dest 'LEEME.txt') -Value $leeme -Encoding UTF8
  Ok 'LEEME.txt escrito'

  # Borra SOLO la carpeta de trabajo que creo este mismo script.
  if ((Split-Path -Path $tmp -Leaf) -eq '_tmp' -and $tmp.StartsWith($dest) -and (Test-Path -LiteralPath $tmp)) {
    Remove-Item -LiteralPath $tmp -Recurse -Force
    Ok 'Copias de trabajo temporales borradas (solo las que creo este script)'
  }

  Write-Host ''
  Ok ('RESPALDO LISTO en ' + $dest)
  foreach ($f in (Get-ChildItem -LiteralPath $dest | Sort-Object Name)) {
    Write-Host ('   ' + $f.Name + '   ' + [math]::Round($f.Length / 1MB, 1) + ' MB')
  }
  Avi 'Las copias COMPLETO tienen claves y quiza datos de personas: guardalas solo en discos tuyos (no en la nube, no por mail).'
  Avi 'Falta copiar esta carpeta a un SEGUNDO lugar fuera de esta PC (disco externo o pendrive).'
  if (-not $NoAbrir) { try { Invoke-Item -LiteralPath $dest } catch { } }
} catch {
  Mal ('Fallo: ' + $_.Exception.Message)
  Avi 'Tus carpetas originales NO se tocaron. Si quedo algo a medias, esta dentro de la carpeta nueva del respaldo y se puede borrar.'
  exit 1
}
