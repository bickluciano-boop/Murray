# Ojo Guard - lectura (SOLO LECTURA) del codigo de los avisos de llegada/salida para armarlos tambien sobre telefonos propios.
# No cambia nada: lee src\index.ts de la carpeta donde lo corras,
# escribe el resultado en %TEMP%\lectura-avisos-telefonos-propios.txt y lo abre en el Bloc de notas.
# Las lineas que contengan una clave de Google (AIza) se tapan.
$ErrorActionPreference = 'Stop'
$index = Join-Path (Join-Path (Get-Location) 'src') 'index.ts'
if (-not (Test-Path $index)) {
    Write-Host 'No encuentro src\index.ts. Abri PowerShell en la carpeta del panel y volve a correr el comando.' -ForegroundColor Red
    return
}
$salida = Join-Path $env:TEMP 'lectura-avisos-telefonos-propios.txt'
$sb = New-Object System.Text.StringBuilder
function Linea([string]$t) { [void]$sb.AppendLine($t) }
function Recorta([string]$t) {
    if ($t -match 'AIza') { return '[linea con una clave omitida]' }
    if ($t.Length -gt 300) { return $t.Substring(0, 300) + ' ...' }
    return $t
}
function Extraer([string[]]$lineas, [string]$patron, [string]$titulo, [int]$max) {
    Linea ''
    Linea ('===== ' + $titulo + ' =====')
    $hallada = $false
    for ($i = 0; $i -lt $lineas.Count; $i++) {
        if ($lineas[$i] -match $patron) {
            $hallada = $true
            $fin = [Math]::Min($i + $max - 1, $lineas.Count - 1)
            for ($j = $i + 1; $j -le $fin; $j++) { if ($lineas[$j] -match '^\}') { $fin = $j; break } }
            for ($k = $i; $k -le $fin; $k++) { Linea (('{0,5}: ' -f ($k + 1)) + (Recorta $lineas[$k])) }
            break
        }
    }
    if (-not $hallada) { Linea '(no la encontre)' }
}
$lin = [System.IO.File]::ReadAllLines($index)
Linea ('Lectura de avisos sobre telefonos propios - ' + (Get-Date -Format 'dd/MM/yyyy HH:mm'))
Linea ('src\index.ts: ' + $lin.Count + ' lineas')
Extraer $lin 'async function familyAlertTarget\b' 'familyAlertTarget (a quien se le puede armar un aviso)' 40
Extraer $lin 'async function familyAlertsBy\b' 'familyAlertsBy (lista de avisos de quien los armo)' 30
Extraer $lin 'async function nativeFamilyRegions\b' 'nativeFamilyRegions (circulos que vigila el iPhone)' 80
Linea ''
Linea '===== Lineas con constantes y llamadas de los avisos de lugar ====='
for ($i = 0; $i -lt $lin.Count; $i++) {
    if ($lin[$i] -match 'const (ALERTAS_MAX|PLACE_RADII|PLACE_EXIT_MARGIN|PLACE_MAX_ACCURACY|PLACE_NOTICE_GAP_MS)\b|familyAlertsCheck\(|familyAlertsBy\(|nativeFamilyRegions\(|familyAlertTarget\(') {
        Linea (('{0,5}: ' -f ($i + 1)) + (Recorta $lin[$i].Trim()))
    }
}
[System.IO.File]::WriteAllText($salida, $sb.ToString(), (New-Object System.Text.UTF8Encoding($true)))
Write-Host ('Listo. Lei el archivo y no cambie nada. Resultado en: ' + $salida) -ForegroundColor Green
Start-Process notepad.exe $salida
