# aplicar-evidencias-lista-app.ps1 - App (PROXIMA build, Android e iPhone). Luciano (30/11/2026): "hay que mostrarlo mejor, esta medio desprolijo; no se ve como el panel". Evidencias > Intentos de entrada: lista VERTICAL de tarjetas AGRUPADAS POR SEMANA, plegables (foto delantera y trasera con etiqueta, fecha grande,
# estado "Delantera / Trasera / Audio / Ubicacion", enviado o en cola, "Ver detalle" y "Abrir ubicacion") en vez del carrusel de costado cortado; la seccion viene abierta y esta pantalla ya no muestra "Guardar cambios" ni "Volver sin guardar".
# Agrega src\EvidenciasLista.tsx y toca App.tsx. Tocar una tarjeta abre el detalle de siempre. NO cambia datos ni funciones. Requiere src\evidenceHistory.ts (ya esta). Respaldo .bak-lista. Va en la carpeta de la APP (la que tiene app.json). Si la revision de tipos falla, deja todo como estaba.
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
foreach ($f in @("App.tsx", "src\evidenceHistory.ts")) { if (-not (Test-Path (Join-Path $raiz $f))) { Mal ("No encuentro " + $f + " en esta carpeta."); return } }
if ((Contar (Leer (Join-Path $raiz "App.tsx")).texto 'EvidenciasLista') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
$cambios = @(
    @('App.tsx', 'evidencias: import de la lista nueva', 'import { BuscadorAjustes } from "./src/BuscadorAjustes";', 'import { BuscadorAjustes } from "./src/BuscadorAjustes";
import { EvidenciasLista } from "./src/EvidenciasLista";'),
    @('App.tsx', 'evidencias: la seccion de intentos viene abierta', 'grupo="fotos"
            title="Intentos de entrada"', 'grupo="fotos"
            defaultOpen
            title="Intentos de entrada"'),
    @('App.tsx', 'evidencias: lista vertical en vez del carrusel de costado', '<ScrollView
                contentContainerStyle={styles.evidenceList}
                horizontal
                showsHorizontalScrollIndicator={false}
              >
                {evidenceAttempts.map((attempt) => (
                  <Pressable
                    key={attempt.id}
                    onPress={() => {
                      setEmbeddedMapVisible(false);
                      setMapType("standard");
                      setSelectedEvidenceCamera("front");
                      setFaceSearchResult(null);
                      setSelectedAttempt(attempt);
                    }}
                    style={styles.evidenceCard}
                  >
                    <Image
                      source={{ uri: attempt.imageUri }}
                      style={styles.evidenceThumbnail}
                    />
                    <Text style={styles.evidenceDate}>
                      {new Date(attempt.occurredAt).toLocaleString("es-AR", {
                        dateStyle: "short",
                        timeStyle: "short",
                      })}
                    </Text>
                    <Text style={styles.evidenceLocation}>
                      {attempt.location ? "Con ubicación GPS" : "Sin ubicación"}
                    </Text>
                  </Pressable>
                ))}
              </ScrollView>', '<EvidenciasLista
                attempts={evidenceAttempts}
                paleta={P}
                onOpen={(attempt) => {
                  setEmbeddedMapVisible(false);
                  setMapType("standard");
                  setSelectedEvidenceCamera("front");
                  setFaceSearchResult(null);
                  setSelectedAttempt(attempt);
                }}
              />'),
    @('App.tsx', 'evidencias: sin Guardar cambios ni Volver sin guardar en esta pantalla', '{grupoActual === "identidad" || grupoActual === "actualizacion" ? null : (', '{grupoActual === "identidad" || grupoActual === "actualizacion" || grupoActual === "fotos" ? null : (')
)
$descargas = @(
    ,@('https://raw.githubusercontent.com/bickluciano-boop/Murray/eae5fc8651df035d1027a87429d36ca602e95bc2/scripts/app/src/EvidenciasLista.tsx', 'src\EvidenciasLista.tsx', '02b779d369feb1d214d4aaccb524a01f096d93e8193348cab68f08d564e36ad1')
)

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
    if (Test-Path ($ruta + ".bak-lista")) { Mal ("Ya existe " + $t + ".bak-lista. No toco nada."); foreach ($x in $descargas) { $y = (Join-Path $raiz $x[1]) + ".descarga"; if (Test-Path $y) { Remove-Item -LiteralPath $y -Force } }; return }
}
$respaldados = @()
foreach ($t in $tocados) {
    $ruta = Join-Path $raiz $t
    if (Test-Path $ruta) { Copy-Item -LiteralPath $ruta -Destination ($ruta + ".bak-lista"); $respaldados += $t }
}
Ok ("Respaldos creados (.bak-lista): " + ($respaldados -join ", "))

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
        if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-lista") -Destination $ruta -Force }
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
    foreach ($t in $tocados) { $ruta = Join-Path $raiz $t; if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-lista") -Destination $ruta -Force } }
    Mal "Restaurado. Mandame esta pantalla."
    return
}
Write-Host ""
Ok "LISTO: la app compila bien. Evidencias ahora es una lista de tarjetas con fotos delantera y trasera, estado y Abrir ubicacion (sale en la PROXIMA build, Android e iPhone)."
Write-Host ""
