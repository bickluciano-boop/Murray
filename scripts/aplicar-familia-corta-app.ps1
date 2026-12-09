# aplicar-familia-corta-app.ps1 - App (PROXIMA build, Android e iPhone). Luciano (10/12/2026, viendo Familia y amigos): "esta es muy larga".
# Cambios de texto y de orden en src\FamiliaPantalla.tsx y src\GruposConfiguracion.tsx (respaldo .bak-10dic2026-familia): Mi ubicacion, Permisos, Cuidado, Medicamentos y Unirme a una familia pasan a renglones plegados (cerrados) con un resumen al lado; adentro queda todo igual; Mi familia con un texto mas corto y la descripcion de arriba de un renglon. Tu, Mi familia y SOS y ayuda siguen a la vista. Va en la carpeta de la APP (la que tiene app.json). Si la revision de tipos falla, deja todo como estaba.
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
foreach ($f in @("src\FamiliaPantalla.tsx", "src\GruposConfiguracion.tsx")) { if (-not (Test-Path (Join-Path $raiz $f))) { Mal ("No encuentro " + $f + " en esta carpeta."); return } }
if ((Contar (Leer (Join-Path $raiz "src\FamiliaPantalla.tsx")).texto 'function Plegador') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
$cambios = @(
    @('src\FamiliaPantalla.tsx', 'familia: renglon plegable (componente nuevo)', '/** A quien le suena el SOS de esta persona (lo decide el servidor y lo manda en `sosTo`). null si el servidor todavia no lo manda. */', '/** Un renglón que abre y cierra una sección de esta pantalla (Mi ubicación, Permisos, Cuidado, Medicamentos, Unirme). */
function Plegador({ P, titulo, resumen, abierto, onToggle }: { P: Paleta; titulo: string; resumen?: string; abierto: boolean; onToggle: () => void }) {
  return (
    <Pressable
      accessibilityRole="button"
      accessibilityState={{ expanded: abierto }}
      onPress={onToggle}
      style={{ alignItems: "center", backgroundColor: P.superficie, borderColor: P.borde, borderRadius: 14, borderWidth: 1, flexDirection: "row", gap: 10, marginBottom: abierto ? 8 : 0, marginTop: 10, minHeight: 48, paddingHorizontal: 14, paddingVertical: 8 }}
    >
      <Text maxFontSizeMultiplier={TOPE_LETRA} style={{ color: P.texto, fontSize: 15, fontWeight: "800" }}>{titulo}</Text>
      <Text maxFontSizeMultiplier={TOPE_LETRA} numberOfLines={1} style={{ color: P.textoDebil, flex: 1, fontSize: 13, textAlign: "right" }}>{resumen ?? ""}</Text>
      <Text style={{ color: P.doradoTexto, fontSize: 12 }}>{abierto ? "\u25be" : "\u25b8"}</Text>
    </Pressable>
  );
}

/** A quien le suena el SOS de esta persona (lo decide el servidor y lo manda en `sosTo`). null si el servidor todavia no lo manda. */'),
    @('src\FamiliaPantalla.tsx', 'familia: estado de las secciones plegadas', '  const [sosApagado, setSosApagado] = useState(false);
', '  const [sosApagado, setSosApagado] = useState(false);
  // Secciones plegadas de la pantalla (Mi ubicación, Permisos, Cuidado, Medicamentos, Unirme): cerradas hasta que se tocan.
  const [verSec, setVerSec] = useState<string[]>([]);
  const ver = (k: string) => verSec.includes(k);
  const alternar = (k: string) => setVerSec((v) => (v.includes(k) ? v.filter((x) => x !== k) : [...v, k]));
'),
    @('src\FamiliaPantalla.tsx', 'familia: Mi familia con un texto corto', '            <Text style={botones.ayuda}>
              {people.length
                ? "Las ves en el mapa del Inicio, con cómo están y lo que puedes hacer con cada una. Para sumar a alguien, toca «Sumar» en la lista de abajo del mapa."
                : "Para sumar a alguien, toca «Sumar» en la lista de abajo del mapa del Inicio, o pídele a tu familia un código y escríbelo más abajo."}
            </Text>', '            <Text style={botones.ayuda}>
              {people.length
                ? "Las ves en el mapa del Inicio."
                : "Para sumar a alguien, toca «Sumar» en el mapa del Inicio o escribe abajo el código de tu familia."}
            </Text>'),
    @('src\FamiliaPantalla.tsx', 'familia: Mi ubicacion plegada', '          <Text style={s.etiqueta}>MI UBICACIÓN</Text>
          <View style={s.tarjeta}>', '          <Plegador P={P} titulo="Mi ubicación" resumen={people.length ? `te ven ${people.length} ${people.length === 1 ? "persona" : "personas"}` : ""} abierto={ver("ubicacion")} onToggle={() => alternar("ubicacion")} />
          <View style={[s.tarjeta, !ver("ubicacion") && { display: "none" }]}>'),
    @('src\FamiliaPantalla.tsx', 'familia: Permisos plegados', '          <Text style={s.etiqueta}>PERMISOS</Text>
          <View style={s.tarjeta}>', '          <Plegador P={P} titulo="Permisos" resumen={`${(people as PersonaConPermisos[]).filter((p) => p.permisos).length} ${(people as PersonaConPermisos[]).filter((p) => p.permisos).length === 1 ? "persona" : "personas"}`} abierto={ver("permisos")} onToggle={() => alternar("permisos")} />
          <View style={[s.tarjeta, !ver("permisos") && { display: "none" }]}>'),
    @('src\FamiliaPantalla.tsx', 'familia: Cuidado plegado', '      {enrollment ? <TarjetaCuidado key={`cuidado-${recarga}`} P={P} enrollment={enrollment} botones={botones} onSosApagado={setSosApagado} /> : null}', '      {enrollment ? (
        <>
          <Plegador P={P} titulo="Cuidado" resumen="servicios opcionales" abierto={ver("cuidado")} onToggle={() => alternar("cuidado")} />
          <View style={ver("cuidado") ? undefined : { display: "none" }}>
            <TarjetaCuidado key={`cuidado-${recarga}`} P={P} enrollment={enrollment} botones={botones} onSosApagado={setSosApagado} />
          </View>
        </>
      ) : null}'),
    @('src\FamiliaPantalla.tsx', 'familia: Medicamentos plegados', '      {enrollment ? <TarjetaRemedios key={`remedios-${recarga}`} P={P} enrollment={enrollment} botones={botones} /> : null}', '      {enrollment ? (
        <>
          <Plegador P={P} titulo="Medicamentos" resumen="recordatorios" abierto={ver("remedios")} onToggle={() => alternar("remedios")} />
          <View style={ver("remedios") ? undefined : { display: "none" }}>
            <TarjetaRemedios key={`remedios-${recarga}`} P={P} enrollment={enrollment} botones={botones} />
          </View>
        </>
      ) : null}'),
    @('src\FamiliaPantalla.tsx', 'familia: Unirme plegado (abierto si todavia no hay familia)', '          <Text style={s.etiqueta}>UNIRME A UNA FAMILIA</Text>
          <View style={s.tarjeta}>', '          <Plegador P={P} titulo="Unirme a una familia" resumen="con un código" abierto={ver("unirme") || !hayFamilia} onToggle={() => alternar("unirme")} />
          <View style={[s.tarjeta, !(ver("unirme") || !hayFamilia) && { display: "none" }]}>'),
    @('src\FamiliaPantalla.tsx', 'familia: se saca el rotulo CUIDADO de adentro (ya lo dice el renglon)', '      <Text style={{ color: P.textoDebil, fontSize: 12, fontWeight: "800", letterSpacing: 1.1, marginBottom: 8, marginTop: 20 }}>CUIDADO</Text>
', '      {/* El título «Cuidado» lo pone el renglón de arriba. */}
'),
    @('src\FamiliaPantalla.tsx', 'familia: se saca el rotulo MEDICAMENTOS de adentro (ya lo dice el renglon)', '      <Text style={{ color: P.textoDebil, fontSize: 12, fontWeight: "800", letterSpacing: 1.1, marginBottom: 8, marginTop: 20 }}>MEDICAMENTOS</Text>
', '      {/* El título «Medicamentos» lo pone el renglón de arriba. */}
'),
    @('src\GruposConfiguracion.tsx', 'familia: descripcion de un renglon', 'resumen: "Unirte con un código, pausar tu ubicación, el SOS y cómo pedir ayuda sin abrir la app. Las personas se ven y se suman desde el mapa del Inicio." },', 'resumen: "Tu familia, tu ubicación, el SOS y tu cuidado." },')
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
    if (Test-Path ($ruta + ".bak-10dic2026-familia")) { Mal ("Ya existe " + $t + ".bak-10dic2026-familia. No toco nada."); foreach ($x in $descargas) { $y = (Join-Path $raiz $x[1]) + ".descarga"; if (Test-Path $y) { Remove-Item -LiteralPath $y -Force } }; return }
}
$respaldados = @()
foreach ($t in $tocados) {
    $ruta = Join-Path $raiz $t
    if (Test-Path $ruta) { Copy-Item -LiteralPath $ruta -Destination ($ruta + ".bak-10dic2026-familia"); $respaldados += $t }
}
Ok ("Respaldos creados (.bak-10dic2026-familia): " + ($respaldados -join ", "))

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
        if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-10dic2026-familia") -Destination $ruta -Force }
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
    foreach ($t in $tocados) { $ruta = Join-Path $raiz $t; if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-10dic2026-familia") -Destination $ruta -Force } }
    Mal "Restaurado. Mandame esta pantalla."
    return
}
Write-Host ""
Ok "LISTO: la app compila bien. Familia y amigos mas corta (sale en la PROXIMA build, Android e iPhone)."
Write-Host ""
