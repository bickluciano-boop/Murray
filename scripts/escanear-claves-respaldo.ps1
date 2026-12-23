# escanear-claves-respaldo.ps1
# SOLO LECTURA. Revisa DENTRO de los zips del respaldo si hay cosas que parecen claves o datos de personas.
# Muestra unicamente: ruta del archivo dentro del zip, TIPO de coincidencia y CANTIDAD. NUNCA muestra el valor.
# No modifica ningun zip ni ningun archivo de tus carpetas. Escribe un solo .txt en la carpeta temporal.
# Por defecto revisa solo los zips PARA-MOSTRAR (lo que podrias mostrar afuera). Con -Todos revisa tambien los COMPLETO.
param(
  [string]$Raiz = 'C:\RESPALDO-OJO-GUARD',
  [string]$Carpeta = '',
  [switch]$Todos,
  [switch]$NoAbrir
)
$ErrorActionPreference = 'Stop'
function Ok($t)  { Write-Host ('OK    ' + $t) -ForegroundColor Green }
function Mal($t) { Write-Host ('MAL   ' + $t) -ForegroundColor Red }
function Avi($t) { Write-Host ('AVISO ' + $t) -ForegroundColor Yellow }

# tipo -> patron (las coincidencias se CUENTAN, jamas se imprimen)
$patrones = [ordered]@{
  'clave-google (AIza...)'         = 'AIza[0-9A-Za-z_\-]{35}'
  'llave-privada (BEGIN PRIVATE)'  = '-----BEGIN [A-Z ]*PRIVATE KEY-----'
  'token-jwt (eyJ...)'             = 'eyJ[A-Za-z0-9_\-]{15,}\.[A-Za-z0-9_\-]{15,}\.[A-Za-z0-9_\-]{10,}'
  'clave-stripe (sk_ / rk_)'       = '\b[sr]k_(live|test)_[0-9A-Za-z]{16,}'
  'clave-aws (AKIA...)'            = '\bAKIA[0-9A-Z]{16}\b'
  'token-slack (xox...)'           = '\bxox[abprs]-[0-9A-Za-z\-]{10,}'
  'clave-resend (re_...)'          = '\bre_[A-Za-z0-9]{20,}'
  'cuenta-twilio (AC/SK + 32 hex)' = '\b(AC|SK)[0-9a-f]{32}\b'
  'token-push-expo (con valor)'     = 'Expo(nent)?PushToken\[[A-Za-z0-9_\-]{15,}\]'
  'bearer-largo'                   = 'Bearer\s+[A-Za-z0-9._\-]{24,}'
  'asignacion-secreta (clave = "texto largo")' = '(?i)(api[_\-]?key|secret|token|passw(or)?d|passwd|clave)["'']?\s*[:=]\s*["''][^"''\s]{16,}["'']'
  'email-de-persona (fuera de ojoguard.app)'   = '(?<=[A-Za-z0-9._%+\-])@(?!(notificaciones\.)?ojoguard\.app\b)[A-Za-z0-9\-]+(\.[A-Za-z0-9\-]+)*\.[A-Za-z]{2,}'
}
$rx = @{}
foreach ($k in $patrones.Keys) { $rx[$k] = New-Object System.Text.RegularExpressions.Regex($patrones[$k], [System.Text.RegularExpressions.RegexOptions]::None, [TimeSpan]::FromSeconds(10)) }
$maxLineas = 60
$binarias = @('.png','.jpg','.jpeg','.gif','.webp','.ico','.icns','.ttf','.otf','.woff','.woff2','.eot','.mp3','.mp4','.wav','.m4a','.mov','.zip','.gz','.apk','.aab','.ipa','.jks','.keystore','.p12','.der','.pdf','.so','.dll','.node','.bin','.dex','.jar','.class','.a')
$tope = 50MB

try {
  Add-Type -AssemblyName System.IO.Compression.FileSystem
  if ($Carpeta -eq '') {
    $ult = Get-ChildItem -LiteralPath $Raiz -Directory | Sort-Object Name -Descending | Select-Object -First 1
    if ($null -eq $ult) { throw ('No encuentro carpetas de respaldo en ' + $Raiz) }
    $Carpeta = $ult.FullName
  }
  $filtro = 'OJO-GUARD-*-PARA-MOSTRAR.zip'
  if ($Todos) { $filtro = 'OJO-GUARD-*.zip' }
  $zips = @(Get-ChildItem -LiteralPath $Carpeta -Filter $filtro | Sort-Object Name)
  if ($zips.Count -eq 0) { throw ('No hay zips ' + $filtro + ' en ' + $Carpeta) }
  Ok ('Voy a revisar ' + $zips.Count + ' zips de ' + $Carpeta)

  $sal = New-Object System.Collections.Generic.List[string]
  $sal.Add('ESCANEO DE CLAVES Y DATOS DE PERSONAS - solo rutas, tipos y cantidades (nunca el valor)')
  $sal.Add('Carpeta: ' + $Carpeta)
  $sal.Add('Fecha: ' + (Get-Date -Format 'yyyy-MM-dd HH:mm'))
  $sal.Add('')
  foreach ($zf in $zips) {
    Write-Host ('... revisando ' + $zf.Name) -ForegroundColor Cyan
    $z = [System.IO.Compression.ZipFile]::OpenRead($zf.FullName)
    $leidos = 0; $salteados = 0; $conHallazgos = 0
    $porTipo = @{}
    $lineas = New-Object System.Collections.Generic.List[string]
    try {
      foreach ($e in $z.Entries) {
        if ($e.Name -eq '') { continue }
        $ext = [System.IO.Path]::GetExtension($e.Name).ToLower()
        if ($binarias -contains $ext -or $e.Length -gt $tope -or $e.FullName -match '(^|/)\.git/') { $salteados++; continue }
        $sr = New-Object System.IO.StreamReader($e.Open(), [System.Text.Encoding]::UTF8)
        try { $texto = $sr.ReadToEnd() } finally { $sr.Dispose() }
        $leidos++
        $hall = @()
        foreach ($k in $patrones.Keys) {
          try { $n = $rx[$k].Matches($texto).Count } catch { $n = 0; $hall += ('NO REVISADO (tardaba demasiado): ' + $k) }
          if ($n -gt 0) { $hall += ($k + ' = ' + $n); $porTipo[$k] = 1 + [int]$porTipo[$k] }
        }
        if ($hall.Count -gt 0) { $conHallazgos++; $lineas.Add('  ' + $e.FullName + '  ->  ' + ($hall -join ' ; ')) }
      }
    } finally { $z.Dispose() }
    $sal.Add('=== ' + $zf.Name + ' ===')
    $sal.Add('Archivos revisados: ' + $leidos + ' | salteados (imagenes, binarios, historial .git): ' + $salteados + ' | archivos con coincidencias: ' + $conHallazgos)
    if ($lineas.Count -eq 0) { $sal.Add('  (sin coincidencias)') } else {
      $i = 0
      foreach ($l in $lineas) { $i++; if ($i -le $maxLineas) { $sal.Add($l) } }
      if ($lineas.Count -gt $maxLineas) { $sal.Add('  ... y ' + ($lineas.Count - $maxLineas) + ' archivos mas con coincidencias (no se listan)') }
    }
    if ($porTipo.Count -gt 0) {
      $sal.Add('  Resumen (cantidad de ARCHIVOS por tipo):')
      foreach ($k in $porTipo.Keys) { $sal.Add('    ' + $k + ': ' + $porTipo[$k]) }
    }
    $sal.Add('')
    Ok ($zf.Name + ': ' + $leidos + ' archivos revisados, ' + $conHallazgos + ' con coincidencias')
  }
  $sal.Add('Nota: "coincidencia" no es lo mismo que "clave real": puede ser un ejemplo, un texto de prueba o una clave publica.')
  $archivo = Join-Path $env:TEMP 'escaneo-claves-respaldo.txt'
  Set-Content -LiteralPath $archivo -Value $sal -Encoding UTF8
  Ok ('Resultado escrito en ' + $archivo)
  if (-not $NoAbrir) { try { Start-Process notepad.exe -ArgumentList ('"' + $archivo + '"') } catch { } }
} catch {
  Mal ('Fallo: ' + $_.Exception.Message)
  Avi 'No se modifico nada.'
  exit 1
}
