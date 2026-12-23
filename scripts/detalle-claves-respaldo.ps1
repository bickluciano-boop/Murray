# detalle-claves-respaldo.ps1
# SOLO LECTURA. Segunda pasada sobre los zips PARA-MOSTRAR: explica las coincidencias SIN mostrar nunca el valor.
# Para claves tipo "nombre = valor largo": muestra el NOMBRE, el largo y de que "forma" es el valor (letras, hex, variable, ejemplo...).
# Para claves de Google (AIza...): muestra el texto que la rodea (sin la clave) y el sitio de Google si aparece en la misma linea.
# Para emails: muestra solo cuantos hay y de que DOMINIO (gmail.com, etc.), nunca la parte de antes de la arroba.
# No modifica nada. Escribe un solo .txt en la carpeta temporal.
param(
  [string]$Raiz = 'C:\RESPALDO-OJO-GUARD',
  [string]$Carpeta = '',
  [switch]$NoAbrir
)
$ErrorActionPreference = 'Stop'
function Ok($t)  { Write-Host ('OK    ' + $t) -ForegroundColor Green }
function Mal($t) { Write-Host ('MAL   ' + $t) -ForegroundColor Red }
function Avi($t) { Write-Host ('AVISO ' + $t) -ForegroundColor Yellow }

$to = [TimeSpan]::FromSeconds(10)
$rxAsig  = New-Object System.Text.RegularExpressions.Regex('(?i)(?<ident>[A-Za-z0-9_\.\-\$]{0,30})(?<kw>api[_\-]?key|secret|token|passw(or)?d|passwd|clave)["'']?\s*[:=]\s*["''](?<val>[^"''\s]{16,})["'']', 'None', $to)
$rxAIza  = New-Object System.Text.RegularExpressions.Regex('AIza[0-9A-Za-z_\-]{35}', 'None', $to)
$rxMail  = New-Object System.Text.RegularExpressions.Regex('(?<=[A-Za-z0-9._%+\-])@(?!(notificaciones\.)?ojoguard\.app\b)(?<dom>[A-Za-z0-9\-]+(\.[A-Za-z0-9\-]+)*\.[A-Za-z]{2,})', 'None', $to)
$rxGoog  = New-Object System.Text.RegularExpressions.Regex('[a-z0-9\.\-]*googleapis\.com|[a-z0-9\.\-]*gstatic\.com|[a-z0-9\.\-]*firebase[a-z0-9\.\-]*', 'IgnoreCase', $to)
$binarias = @('.png','.jpg','.jpeg','.gif','.webp','.ico','.icns','.ttf','.otf','.woff','.woff2','.eot','.mp3','.mp4','.wav','.m4a','.mov','.zip','.gz','.apk','.aab','.ipa','.jks','.keystore','.p12','.der','.pdf','.so','.dll','.node','.bin','.dex','.jar','.class','.a')
$tope = 50MB

function Forma([string]$v) {
  if ($v -match '(?i)(prueba|ejemplo|example|test|dummy|changeme|cambiar|tu[_\-]|your[_\-]|placeholder|xxxx|0000|1234)') { return 'parece de prueba o ejemplo' }
  if ($v -match '[\$\{\}%<>]') { return 'parece una variable o plantilla (no una clave)' }
  if ($v -match '^[A-Za-z]+$') { return 'solo letras (parece un texto o un nombre)' }
  if ($v -match '^[A-Za-z]+([_\-\.][A-Za-z]+)+$') { return 'palabras unidas por guiones (parece un nombre o un texto)' }
  if ($v -match '^[A-Z2-7]+=*$') { return 'solo A-Z y 2-7 (formato base32, tipico de un secreto TOTP o de un ejemplo)' }
  if ($v -match '^[0-9a-fA-F]+$') { return 'solo hexadecimal' }
  if ($v -match '[/:]') { return 'parece una ruta o un enlace' }
  return 'mezcla de letras, numeros y simbolos (PODRIA ser una clave real)'
}
function Limpiar([string]$s) {
  # reemplaza cualquier tramo largo de letras/numeros por <largo> para no filtrar valores pegados
  return ([regex]::Replace($s, '[A-Za-z0-9_\-]{16,}', '<largo>'))
}

try {
  Add-Type -AssemblyName System.IO.Compression.FileSystem
  if ($Carpeta -eq '') {
    $ult = Get-ChildItem -LiteralPath $Raiz -Directory | Sort-Object Name -Descending | Select-Object -First 1
    if ($null -eq $ult) { throw ('No encuentro carpetas de respaldo en ' + $Raiz) }
    $Carpeta = $ult.FullName
  }
  $zips = @(Get-ChildItem -LiteralPath $Carpeta -Filter 'OJO-GUARD-*-PARA-MOSTRAR.zip' | Sort-Object Name)
  if ($zips.Count -eq 0) { throw ('No hay zips PARA-MOSTRAR en ' + $Carpeta) }
  Ok ('Voy a revisar ' + $zips.Count + ' zips de ' + $Carpeta)

  $sal = New-Object System.Collections.Generic.List[string]
  $sal.Add('DETALLE DE COINCIDENCIAS - nunca se muestran los valores ni la parte de los mails antes de la arroba')
  $sal.Add('Carpeta: ' + $Carpeta)
  $sal.Add('')
  foreach ($zf in $zips) {
    Write-Host ('... revisando ' + $zf.Name) -ForegroundColor Cyan
    $z = [System.IO.Compression.ZipFile]::OpenRead($zf.FullName)
    $filasAsig = New-Object System.Collections.Generic.List[string]
    $filasAIza = New-Object System.Collections.Generic.List[string]
    $doms = @{}
    $distintos = @{}
    $totMail = 0
    try {
      foreach ($e in $z.Entries) {
        if ($e.Name -eq '') { continue }
        $ext = [System.IO.Path]::GetExtension($e.Name).ToLower()
        if ($binarias -contains $ext -or $e.Length -gt $tope -or $e.FullName -match '(^|/)\.git/') { continue }
        $sr = New-Object System.IO.StreamReader($e.Open(), [System.Text.Encoding]::UTF8)
        try { $texto = $sr.ReadToEnd() } finally { $sr.Dispose() }
        $corto = $e.FullName
        try {
          foreach ($m in $rxAsig.Matches($texto)) {
            $linea = ($texto.Substring(0, $m.Index).Split("`n")).Count
            $filasAsig.Add('  ' + $corto + ' (linea ' + $linea + '): nombre "' + (Limpiar ($m.Groups['ident'].Value + $m.Groups['kw'].Value)) + '", valor de ' + $m.Groups['val'].Value.Length + ' caracteres -> ' + (Forma $m.Groups['val'].Value))
          }
          foreach ($m in $rxAIza.Matches($texto)) {
            $linea = ($texto.Substring(0, $m.Index).Split("`n")).Count
            $ini = [Math]::Max(0, $m.Index - 30)
            $antes = Limpiar ($texto.Substring($ini, $m.Index - $ini).Replace("`r",' ').Replace("`n",' '))
            $finL = $texto.IndexOf("`n", $m.Index); if ($finL -lt 0) { $finL = $texto.Length }
            $iniL = $texto.LastIndexOf("`n", [Math]::Max(0, $m.Index - 1)); if ($iniL -lt 0) { $iniL = 0 }
            $lin = $texto.Substring($iniL, $finL - $iniL)
            $lin = $lin.Replace($m.Value, '<CLAVE>')
            $g = $rxGoog.Match($lin)
            $sitio = 'no aparece un sitio de Google en esa linea'
            if ($g.Success) { $sitio = 'en esa linea aparece: ' + $g.Value }
            $filasAIza.Add('  ' + $corto + ' (linea ' + $linea + '): justo antes dice "' + $antes + '"; ' + $sitio)
          }
          foreach ($m in $rxMail.Matches($texto)) {
            $totMail++
            $d = $m.Groups['dom'].Value.ToLower()
            $doms[$d] = 1 + [int]$doms[$d]
            $ini = [Math]::Max(0, $m.Index - 64)
            $pre = $texto.Substring($ini, $m.Index - $ini)
            $lm = [regex]::Match($pre, '[A-Za-z0-9._%+\-]+$')
            $distintos[($lm.Value.ToLower() + '@' + $d)] = 1
          }
        } catch { $sal.Add('  NO REVISADO por tardar demasiado: ' + $corto) }
      }
    } finally { $z.Dispose() }
    $sal.Add('=== ' + $zf.Name + ' ===')
    $sal.Add('A) Lineas tipo "nombre = valor largo": ' + $filasAsig.Count)
    foreach ($l in $filasAsig) { $sal.Add($l) }
    $sal.Add('B) Claves de Google (AIza...): ' + $filasAIza.Count)
    foreach ($l in $filasAIza) { $sal.Add($l) }
    $sal.Add('C) Emails fuera de ojoguard.app: ' + $totMail + ' en total, ' + $distintos.Count + ' direcciones distintas. Por dominio:')
    foreach ($k in ($doms.Keys | Sort-Object { -[int]$doms[$_] } | Select-Object -First 15)) { $sal.Add('    ' + $k + ': ' + $doms[$k]) }
    $sal.Add('')
    Ok ($zf.Name + ': ' + $filasAsig.Count + ' de tipo A, ' + $filasAIza.Count + ' de tipo B, ' + $totMail + ' mails')
  }
  $archivo = Join-Path $env:TEMP 'detalle-claves-respaldo.txt'
  Set-Content -LiteralPath $archivo -Value $sal -Encoding UTF8
  Ok ('Resultado escrito en ' + $archivo)
  if (-not $NoAbrir) { try { Start-Process notepad.exe -ArgumentList ('"' + $archivo + '"') } catch { } }
} catch {
  Mal ('Fallo: ' + $_.Exception.Message)
  Avi 'No se modifico nada.'
  exit 1
}
