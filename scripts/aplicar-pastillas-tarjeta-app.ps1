# aplicar-pastillas-tarjeta-app.ps1 - App (PROXIMA build, Android e iPhone): septimo cambio de la tarjeta de salud: Medicamentos muestra la forma, el color y la dosis de cada medicamento (solo en el telefono).
# Cambia archivos de src\ (respaldo .bak-24dic2026-pastillas-tarjeta en cada uno). Va en la carpeta de la APP. Si una frase no coincide, no toca nada.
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
if (-not (Test-Path (Join-Path $raiz "src\TarjetaSaludPantalla.tsx"))) { Mal "No encuentro src\TarjetaSaludPantalla.tsx en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "src\TarjetaSaludPantalla.tsx")).texto 'const { mapa: pastillas, recargar: recargarPastillas } = usePastillas();') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
if (-not (Test-Path (Join-Path $raiz "src\Pastilla.tsx"))) { Mal "Falta src\Pastilla.tsx (el cambio de forma, color y dosis de Medicamentos). No toco nada."; return }
if ((Contar (Leer (Join-Path $raiz "src\Pastilla.tsx")).texto 'export function usePastillas') -eq 0) { Mal "src\Pastilla.tsx no es la version esperada. No toco nada."; return }
$cambios = @(
    @('src\tarjetaSalud.ts', 'pastillas tarjeta: el medicamento lleva su id', 'export type MedicamentoResumen = { nombre: string; horas: string[] };', 'export type MedicamentoResumen = { nombre: string; horas: string[]; id?: string };'),
    @('src\tarjetaSalud.ts', 'pastillas tarjeta: leer el id de la copia', '.map((i) => i as { nombre?: unknown; horas?: unknown })', '.map((i) => i as { id?: unknown; nombre?: unknown; horas?: unknown })'),
    @('src\tarjetaSalud.ts', 'pastillas tarjeta: guardar el id en la copia', '.map((i) => ({ nombre: texto(i.nombre, 80), horas: Array.isArray(i.horas) ? i.horas.map((h) => texto(h, 5)).filter(Boolean).slice(0, 12) : [] }))', '.map((i) => ({
            ...(typeof i.id === "string" && i.id ? { id: texto(i.id, 60) } : {}),
            nombre: texto(i.nombre, 80),
            horas: Array.isArray(i.horas) ? i.horas.map((h) => texto(h, 5)).filter(Boolean).slice(0, 12) : [],
          }))'),
    @('src\tarjetaSalud.ts', 'pastillas tarjeta: pasar el id de la lista al dia', '.map((i) => ({ nombre: texto(i.nombre, 80), horas: [...i.horas].sort() }))', '.map((i) => ({ id: i.id, nombre: texto(i.nombre, 80), horas: [...i.horas].sort() }))'),
    @('src\TarjetaSaludPantalla.tsx', 'pastillas tarjeta: importar el modulo', 'import { avisarCamaraAbierta, soltarAvisoCamara } from "./VerificarIdentidad";
', 'import { avisarCamaraAbierta, soltarAvisoCamara } from "./VerificarIdentidad";
import { Pastilla, hayPastilla, usePastillas } from "./Pastilla";
'),
    @('src\TarjetaSaludPantalla.tsx', 'pastillas tarjeta: leer lo guardado en el telefono', '  const [meds, setMeds] = useState<ListaMedicamentos | null>(null);
', '  const [meds, setMeds] = useState<ListaMedicamentos | null>(null);
  const { mapa: pastillas, recargar: recargarPastillas } = usePastillas();
'),
    @('src\TarjetaSaludPantalla.tsx', 'pastillas tarjeta: releer al abrir la tarjeta', '    void cargarMedicamentos().then((m) => {
      if (vivo) setMeds(m);
    });
', '    void recargarPastillas();
    void cargarMedicamentos().then((m) => {
      if (vivo) setMeds(m);
    });
'),
    @('src\TarjetaSaludPantalla.tsx', 'pastillas tarjeta: la pastilla y la dosis en la lista', '                <Image accessibilityIgnoresInvertColors source={ICONOS_SALUD.medicamentos} style={{ borderRadius: 10, height: 36, width: 36 }} />
                <Text style={{ color: c.texto, flex: 1, fontSize: 16, fontWeight: "800" }}>{m.nombre}</Text>
', '                {m.id && hayPastilla(pastillas[m.id]) ? (
                  <Pastilla forma={pastillas[m.id]?.forma ?? null} color={pastillas[m.id]?.color ?? null} tamano={36} fondo={c.fondo} />
                ) : (
                  <Image accessibilityIgnoresInvertColors source={ICONOS_SALUD.medicamentos} style={{ borderRadius: 10, height: 36, width: 36 }} />
                )}
                <View style={{ flex: 1, minWidth: 0 }}>
                  <Text style={{ color: c.texto, fontSize: 16, fontWeight: "800" }}>{m.nombre}</Text>
                  {m.id && pastillas[m.id]?.dosis ? <Text style={{ color: c.tenue, fontSize: 14, marginTop: 1 }}>{pastillas[m.id]?.dosis}</Text> : null}
                </View>
')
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
    if (Test-Path ($ruta + ".bak-24dic2026-pastillas-tarjeta")) { Mal ("Ya existe " + $t + ".bak-24dic2026-pastillas-tarjeta. No toco nada."); foreach ($x in $descargas) { $y = (Join-Path $raiz $x[1]) + ".descarga"; if (Test-Path $y) { Remove-Item -LiteralPath $y -Force } }; return }
}
$respaldados = @()
foreach ($t in $tocados) {
    $ruta = Join-Path $raiz $t
    if (Test-Path $ruta) { Copy-Item -LiteralPath $ruta -Destination ($ruta + ".bak-24dic2026-pastillas-tarjeta"); $respaldados += $t }
}
Ok ("Respaldos creados (.bak-24dic2026-pastillas-tarjeta): " + ($respaldados -join ", "))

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
        if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-24dic2026-pastillas-tarjeta") -Destination $ruta -Force }
        elseif (Test-Path $ruta) { Remove-Item -LiteralPath $ruta -Force }
    }
    foreach ($t in $respaldados) { Remove-Item -LiteralPath ((Join-Path $raiz $t) + ".bak-24dic2026-pastillas-tarjeta") -Force -ErrorAction SilentlyContinue }
Mal "Restaurado. Mandame esta pantalla."
    return
}
Write-Host ""
Ok "Archivos listos. Reviso que la app compile (puede tardar un minuto)..."
& npx.cmd tsc --noEmit
if ($LASTEXITCODE -ne 0) {
    Mal "La revision de tipos encontro errores (arriba). Dejo todo como estaba."
    foreach ($t in $tocados) { $ruta = Join-Path $raiz $t; if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-24dic2026-pastillas-tarjeta") -Destination $ruta -Force } }
    foreach ($t in $respaldados) { Remove-Item -LiteralPath ((Join-Path $raiz $t) + ".bak-24dic2026-pastillas-tarjeta") -Force -ErrorAction SilentlyContinue }
Mal "Restaurado. Mandame esta pantalla."
    return
}
Write-Host ""
Ok "LISTO: la app compila bien. En la tarjeta de salud, Medicamentos muestra la forma, el color y la dosis que elegiste. Sale en la PROXIMA build, Android e iPhone."
Write-Host ""
