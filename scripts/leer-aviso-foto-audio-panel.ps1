# Ojo Guard - lectura (SOLO LECTURA) de como el servidor avisa al telefono cuando se pide "Foto y audio" (capture-evidence).
# No cambia nada: lee src\index.ts y src\panel-mapa.txt de la carpeta donde lo corras,
# escribe el resultado en %TEMP%\lectura-aviso-foto-audio.txt y lo abre en el Bloc de notas.
# Las lineas que contengan una clave de Google (AIza) se tapan.
$ErrorActionPreference = 'Stop'
$index = Join-Path (Join-Path (Get-Location) 'src') 'index.ts'
$mapa = Join-Path (Join-Path (Get-Location) 'src') 'panel-mapa.txt'
if (-not (Test-Path $index)) {
    Write-Host 'No encuentro src\index.ts. Abri PowerShell en la carpeta del panel y volve a correr el comando.' -ForegroundColor Red
    return
}
$salida = Join-Path $env:TEMP 'lectura-aviso-foto-audio.txt'
$sb = New-Object System.Text.StringBuilder
function Linea([string]$t) { [void]$sb.AppendLine($t) }
function Recorta([string]$t) {
    if ($t -match 'AIza') { return '[linea con una clave omitida]' }
    if ($t.Length -gt 420) { return $t.Substring(0, 420) + ' ...' }
    return $t
}
# Muestra una funcion completa (hasta la primera llave de cierre en la columna 1, con un tope de lineas).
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
# Muestra cada coincidencia con algunas lineas antes y despues (con tope de coincidencias).
function Contexto([string[]]$lineas, [string]$patron, [string]$titulo, [int]$antes, [int]$despues, [int]$tope) {
    Linea ''
    Linea ('===== ' + $titulo + ' =====')
    $n = 0
    for ($i = 0; $i -lt $lineas.Count; $i++) {
        if ($lineas[$i] -match $patron) {
            $n++
            if ($n -gt $tope) { Linea ('(hay mas coincidencias; muestro solo las primeras ' + $tope + ')'); break }
            Linea ('--- coincidencia ' + $n + ' (linea ' + ($i + 1) + ') ---')
            $ini = [Math]::Max($i - $antes, 0)
            $fin = [Math]::Min($i + $despues, $lineas.Count - 1)
            for ($k = $ini; $k -le $fin; $k++) { Linea (('{0,5}: ' -f ($k + 1)) + (Recorta $lineas[$k])) }
        }
    }
    if ($n -eq 0) { Linea '(no la encontre)' }
}
$lin = [System.IO.File]::ReadAllLines($index)
Linea ('Lectura del aviso de Foto y audio - ' + (Get-Date -Format 'dd/MM/yyyy HH:mm'))
Linea ('src\index.ts: ' + $lin.Count + ' lineas')

# 1) La funcion que manda el aviso al telefono (titulo, texto, sonido, canal, nivel de interrupcion).
Extraer $lin 'async function sendExpoCommandPush\b' 'sendExpoCommandPush (el aviso que despierta al telefono y el aviso visible)' 200

# 2) Quien la llama y con que aviso.
Contexto $lin 'sendExpoCommandPush\(' 'Llamadas a sendExpoCommandPush' 4 4 12

# 3) Todo lo que dice capture-evidence en el servidor.
Contexto $lin 'capture-evidence' 'Donde aparece capture-evidence' 5 8 18

# 4) Textos de aviso de captura (el que ve la persona o el dueno).
Contexto $lin 'captura autorizada|foto y (un )?audio|nueva evidencia|pidi. una foto' 'Textos de aviso de captura' 3 4 12

# 5) Aviso a integrantes de Familia (familyMinorNotice) y aviso de seguridad.
Extraer $lin 'function familyMinorNotice\b' 'familyMinorNotice (aviso a integrantes de Familia)' 70
Extraer $lin 'function sendSecurityNotice\b' 'sendSecurityNotice (aviso de seguridad)' 60

# 6) Del mapa: como se pide la foto y el audio y que dice la tarjeta.
if (Test-Path $mapa) {
    $lm = [System.IO.File]::ReadAllLines($mapa)
    Linea ''
    Linea ('src\panel-mapa.txt: ' + $lm.Count + ' lineas')
    Contexto $lm 'capture-evidence' 'Mapa: donde se pide la captura (capture-evidence)' 4 8 8
    Contexto $lm 'Foto y audio|foto y audio' 'Mapa: textos de Foto y audio' 3 4 8
} else {
    Linea ''
    Linea '(no encontre src\panel-mapa.txt)'
}
[System.IO.File]::WriteAllText($salida, $sb.ToString(), (New-Object System.Text.UTF8Encoding($true)))
Write-Host ('Listo. Lei los archivos y no cambie nada. Resultado en: ' + $salida) -ForegroundColor Green
Start-Process notepad.exe $salida
