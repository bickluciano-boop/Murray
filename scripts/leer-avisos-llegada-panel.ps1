# Ojo Guard - lectura (SOLO LECTURA) de los avisos de llegada/salida del panel.
# No cambia nada: lee src\*.ts / src\*.html / src\*.txt de la carpeta donde lo corras,
# escribe el resultado en %TEMP%\lectura-avisos-llegada.txt y lo abre en el Bloc de notas.
# Las lineas que contengan una clave de Google (AIza) se tapan.
$ErrorActionPreference = 'Stop'
$src = Join-Path (Get-Location) 'src'
$index = Join-Path $src 'index.ts'
if (-not (Test-Path $index)) {
    Write-Host 'No encuentro src\index.ts. Abri PowerShell en la carpeta del panel y volve a correr el comando.' -ForegroundColor Red
    return
}
$salida = Join-Path $env:TEMP 'lectura-avisos-llegada.txt'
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
Linea ('Lectura de avisos de llegada/salida - ' + (Get-Date -Format 'dd/MM/yyyy HH:mm'))
Linea ('src\index.ts: ' + $lin.Count + ' lineas')
Extraer $lin 'async function remoteFamilyAlerts\b' 'remoteFamilyAlerts (crear / listar / borrar avisos)' 160
Extraer $lin 'async function familyAlertsCheck\b' 'familyAlertsCheck (cuando dispara el aviso)' 90
Extraer $lin 'async function sendExpoNotice\b' 'sendExpoNotice' 60
Extraer $lin 'async function sendExpoNoticeLogged\b' 'sendExpoNoticeLogged' 60
Linea ''
Linea '===== Lineas de src\index.ts que mandan avisos (sendExpoNotice( y textos de avisos) ====='
for ($i = 0; $i -lt $lin.Count; $i++) {
    if ($lin[$i] -match 'sendExpoNotice(Logged)?\(|va a recibir un aviso') {
        Linea (('{0,5}: ' -f ($i + 1)) + (Recorta $lin[$i].Trim()))
    }
}
Linea ''
Linea '===== Textos del cuadro de avisos y del radio en el resto de src\ ====='
$patron = 'Nada queda oculto|recibe una notificaci.n|Qu. tan grande|AVISO_RADIOS|Avisarme cuando'
$archivos = Get-ChildItem -Path $src -File -Recurse | Where-Object { $_.Extension -in '.ts', '.html', '.txt', '.js', '.tsx' -and $_.FullName -notmatch 'node_modules|copias-' }
foreach ($a in $archivos) {
    $l = [System.IO.File]::ReadAllLines($a.FullName)
    for ($i = 0; $i -lt $l.Count; $i++) {
        if ($l[$i] -match $patron) {
            $rel = $a.FullName.Substring($src.Length + 1)
            Linea ($rel + ' ' + (('{0,5}: ' -f ($i + 1))) + (Recorta $l[$i].Trim()))
        }
    }
}
[System.IO.File]::WriteAllText($salida, $sb.ToString(), (New-Object System.Text.UTF8Encoding($true)))
Write-Host ('Listo. Lei los archivos y no cambie nada. Resultado en: ' + $salida) -ForegroundColor Green
Start-Process notepad.exe $salida
