# Ojo Guard - lectura (SOLO LECTURA) de como el servidor cierra una orden "Ubicar ahora" (locate).
# No cambia nada: lee src\index.ts y src\panel-mapa.txt de la carpeta donde lo corras,
# escribe el resultado en %TEMP%\lectura-cierre-orden-ubicar.txt y lo abre en el Bloc de notas.
# Las lineas que contengan una clave de Google (AIza) se tapan.
$ErrorActionPreference = 'Stop'
$index = Join-Path (Join-Path (Get-Location) 'src') 'index.ts'
$mapa = Join-Path (Join-Path (Get-Location) 'src') 'panel-mapa.txt'
if (-not (Test-Path $index)) {
    Write-Host 'No encuentro src\index.ts. Abri PowerShell en la carpeta del panel y volve a correr el comando.' -ForegroundColor Red
    return
}
$salida = Join-Path $env:TEMP 'lectura-cierre-orden-ubicar.txt'
$sb = New-Object System.Text.StringBuilder
function Linea([string]$t) { [void]$sb.AppendLine($t) }
function Recorta([string]$t) {
    if ($t -match 'AIza') { return '[linea con una clave omitida]' }
    if ($t.Length -gt 260) { return $t.Substring(0, 260) + ' ...' }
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
Linea ('Lectura del cierre de la orden Ubicar ahora - ' + (Get-Date -Format 'dd/MM/yyyy HH:mm'))
Linea ('src\index.ts: ' + $lin.Count + ' lineas')

# 1) Donde el servidor da la orden por fallida (location_timeout).
Contexto $lin 'location_timeout' 'Donde aparece location_timeout' 14 10 6

# 2) Rutas de ubicacion y de ordenes del telefono, y las funciones a las que llaman.
Linea ''
Linea '===== Rutas de ubicacion y de ordenes (lineas) ====='
$nombres = New-Object System.Collections.Generic.List[string]
for ($i = 0; $i -lt $lin.Count; $i++) {
    if ($lin[$i] -match '/api/(native|remote)/(family/)?(location|commands?)\b') {
        Linea (('{0,5}: ' -f ($i + 1)) + (Recorta $lin[$i].Trim()))
        $m = [regex]::Match($lin[$i], '(?:return|await)\s+(\w+)\(')
        if ($m.Success -and $m.Groups[1].Value -ne 'json' -and -not $nombres.Contains($m.Groups[1].Value)) { $nombres.Add($m.Groups[1].Value) }
    }
}
if ($nombres.Count -eq 0) { Linea '(no encontre rutas)' }
Linea ('Funciones a las que llaman esas rutas: ' + ($nombres -join ', '))
$vistas = New-Object System.Collections.Generic.HashSet[string]
$mostradas = 0
foreach ($nombre in $nombres) {
    if ($mostradas -ge 8) { Linea ''; Linea '(hay mas funciones; muestro solo las primeras 8)'; break }
    [void]$vistas.Add($nombre)
    Extraer $lin ('(async )?function ' + [regex]::Escape($nombre) + '\b') ('Funcion ' + $nombre) 110
    $mostradas++
}

# 3) Funciones puntuales que intervienen (las que ya se mostraron arriba no se repiten).
$puntuales = @(
    @('nativeLiveLocation', 'nativeLiveLocation (recibe la ubicacion del telefono)', 70),
    @('remoteFamilyCommand', 'remoteFamilyCommand (Ubicar ahora desde la tarjeta de una persona)', 120),
    @('sendExpoCommandPush', 'sendExpoCommandPush (el aviso que despierta al telefono)', 80)
)
foreach ($f in $puntuales) {
    if (-not $vistas.Contains($f[0])) { Extraer $lin ('async function ' + $f[0] + '\b') $f[1] $f[2] }
}

# 4) Lugares donde una orden pasa a cumplida / fallida.
Contexto $lin 'failed_at\s*=|executed_at\s*=|status\s*[=:]\s*[''"]?(executed|failed)' 'Donde una orden pasa a executed o failed' 4 6 8

# 5) Del mapa: como manda la orden, como pregunta por el resultado y que muestra.
if (Test-Path $mapa) {
    $lm = [System.IO.File]::ReadAllLines($mapa)
    Linea ''
    Linea ('src\panel-mapa.txt: ' + $lm.Count + ' lineas')
    Extraer $lm 'async function ordenar\b' 'ordenar (el mapa manda la orden y espera el resultado)' 80
    Extraer $lm '(async function|function|const|let) estadoOrden\b' 'estadoOrden (el mapa pregunta por la orden)' 25
    Contexto $lm 'location_timeout' 'Textos de fallo del mapa (location_timeout)' 2 4 3
} else {
    Linea ''
    Linea '(no encontre src\panel-mapa.txt)'
}
[System.IO.File]::WriteAllText($salida, $sb.ToString(), (New-Object System.Text.UTF8Encoding($true)))
Write-Host ('Listo. Lei los archivos y no cambie nada. Resultado en: ' + $salida) -ForegroundColor Green
Start-Process notepad.exe $salida
