# aplicar-reinicio-prueba-app.ps1 - App (PROXIMA build iPhone): "Reiniciar como cliente nuevo", SOLO PARA PRUEBAS. Se activa manteniendo apretado 2,5 segundos el enlace chico "Borrar mi cuenta..." (Perfil).
# Hace lo mismo que "Borrar mi cuenta" (hay que escribir BORRAR) y ademas borra lo que la app guarda en el llavero del iPhone, que sobrevive a desinstalar. El toque normal NO cambia nada para un cliente comun.
# Cambia SOLO src\BorrarCuenta.tsx (respaldo .bak-16dic2026-reinicio). Va en la carpeta de la APP. No toca el panel.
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
if (-not (Test-Path (Join-Path $raiz "src\BorrarCuenta.tsx"))) { Mal "No encuentro src\BorrarCuenta.tsx en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "src\BorrarCuenta.tsx")).texto 'CLAVES_LLAVERO') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
$cambios = @(
    @('src\BorrarCuenta.tsx', 'importa SecureStore', 'import AsyncStorage from "@react-native-async-storage/async-storage";', 'import AsyncStorage from "@react-native-async-storage/async-storage";
import * as SecureStore from "expo-secure-store";'),
    @('src\BorrarCuenta.tsx', 'lista de claves del llavero', 'const PALABRA = "BORRAR";', 'const PALABRA = "BORRAR";
// SOLO PARA PRUEBAS ("Reiniciar como cliente nuevo": se activa manteniendo apretado el enlace "Borrar mi cuenta..."). En iPhone el llavero sobrevive a desinstalar la app,
// asi que ademas de borrar la cuenta se borran estas claves, para que la app arranque como la primera vez. Si se agrega otra clave en SecureStore, hay que sumarla aca.
const CLAVES_LLAVERO = [
  "ojo-guard-native-device-id-v1",
  "ojo-guard-native-enrollment-v1",
  "ojo-guard-native-settings-v1",
  "ojo-guard-last-server-contact-v1",
  "ojo-guard-sos-link-key-v1",
];'),
    @('src\BorrarCuenta.tsx', 'limpiarTelefono recibe el modo prueba', 'async function limpiarTelefono() {', 'async function limpiarTelefono(modoPrueba: boolean) {'),
    @('src\BorrarCuenta.tsx', 'en modo prueba borra el llavero', '  await AsyncStorage.clear().catch(() => undefined);', '  await AsyncStorage.clear().catch(() => undefined);
  if (modoPrueba) {
    for (const clave of CLAVES_LLAVERO) await SecureStore.deleteItemAsync(clave).catch(() => undefined);
  }'),
    @('src\BorrarCuenta.tsx', 'estado del modo prueba', '  const [terminado, setTerminado] = useState<"completo" | "parcial" | null>(null);', '  const [terminado, setTerminado] = useState<"completo" | "parcial" | null>(null);
  // Modo prueba: se activa manteniendo apretado el enlace "Borrar mi cuenta..." (el toque normal no lo activa).
  const [modoPrueba, setModoPrueba] = useState(false);'),
    @('src\BorrarCuenta.tsx', 'confirmar pasa el modo prueba', '      await limpiarTelefono();', '      await limpiarTelefono(modoPrueba);'),
    @('src\BorrarCuenta.tsx', 'enlace: toque normal y apretar largo', 'onPress={() => setAbierto(true)} style={{ alignItems: "center", marginBottom: 6, paddingVertical: 14 }}>', 'delayLongPress={2500} onLongPress={() => { setModoPrueba(true); setAbierto(true); }} onPress={() => { setModoPrueba(false); setAbierto(true); }} style={{ alignItems: "center", marginBottom: 6, paddingVertical: 14 }}>'),
    @('src\BorrarCuenta.tsx', 'titulo en modo prueba', '        Borrar mi cuenta
      </Text>', '        {modoPrueba ? "Reiniciar como cliente nuevo (prueba)" : "Borrar mi cuenta"}
      </Text>'),
    @('src\BorrarCuenta.tsx', 'aviso del modo prueba', '        Borra para siempre todo lo tuyo en Ojo Guard. No se puede deshacer.
      </Text>', '        Borra para siempre todo lo tuyo en Ojo Guard. No se puede deshacer.
      </Text>
      {modoPrueba ? (
        <Text style={{ color: rojo, fontSize: 13.5, lineHeight: 20, marginTop: 8, fontWeight: "700" }}>
          Modo prueba: además borra lo que esta app guarda en el llavero de este teléfono, para que arranque como la primera vez.
        </Text>
      ) : null}')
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
    if (Test-Path ($ruta + ".bak-16dic2026-reinicio")) { Mal ("Ya existe " + $t + ".bak-16dic2026-reinicio. No toco nada."); foreach ($x in $descargas) { $y = (Join-Path $raiz $x[1]) + ".descarga"; if (Test-Path $y) { Remove-Item -LiteralPath $y -Force } }; return }
}
$respaldados = @()
foreach ($t in $tocados) {
    $ruta = Join-Path $raiz $t
    if (Test-Path $ruta) { Copy-Item -LiteralPath $ruta -Destination ($ruta + ".bak-16dic2026-reinicio"); $respaldados += $t }
}
Ok ("Respaldos creados (.bak-16dic2026-reinicio): " + ($respaldados -join ", "))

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
        if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-16dic2026-reinicio") -Destination $ruta -Force }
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
    foreach ($t in $tocados) { $ruta = Join-Path $raiz $t; if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-16dic2026-reinicio") -Destination $ruta -Force } }
    Mal "Restaurado. Mandame esta pantalla."
    return
}
Write-Host ""
Ok "LISTO: la app compila bien. Reiniciar como cliente nuevo (solo pruebas): sale en la PROXIMA build de iPhone."
Write-Host ""
