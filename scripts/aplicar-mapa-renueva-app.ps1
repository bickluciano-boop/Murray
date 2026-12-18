# aplicar-mapa-renueva-app.ps1 - App (PROXIMA build, Android e iPhone): el mapa se renueva solo si cae en la pantalla de entrada y no se tapa si falla la conexion.
# Cambia src\MapaEnApp.tsx (respaldo .bak-18dic2026-mapa). Va en la carpeta de la APP (la que tiene app.json).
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
if (-not (Test-Path (Join-Path $raiz "src\MapaEnApp.tsx"))) { Mal "No encuentro src\MapaEnApp.tsx en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "src\MapaEnApp.tsx")).texto 'const habiaMapa = useRef(false);') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
$cambios = @(
    @('src\MapaEnApp.tsx', 'mapa: recuerda si alguna vez anduvo', '  const listoRef = useRef(false);
', '  const listoRef = useRef(false);
  // Si el mapa ya anduvo una vez: ante una falla de conexion no se tapa, se muestra un aviso chico.
  const habiaMapa = useRef(false);
'),
    @('src\MapaEnApp.tsx', 'mapa: al renovar con un mapa que anduvo no se tapa con Cargando', '    setEstado("cargando");
    setMotivo("");
    try {
      const vinculo = await loadNativeEnrollment();
', '    setEstado(habiaMapa.current ? "listo" : "cargando");
    setMotivo("");
    try {
      const vinculo = await loadNativeEnrollment();
'),
    @('src\MapaEnApp.tsx', 'mapa: marca que anduvo', '    listoRef.current = estado === "listo";
', '    listoRef.current = estado === "listo";
    if (estado === "listo") habiaMapa.current = true;
'),
    @('src\MapaEnApp.tsx', 'mapa: reintento solo cada 15 s cuando falla con el mapa ya andado', '  useEffect(() => {
    listoRef.current = estado === "listo";
', '  // Si falla la conexion con un mapa que ya andaba, se reintenta solo cada 15 segundos (como mucho 3 por minuto, ver recargarSola).
  useEffect(() => {
    if (estado !== "error" || !habiaMapa.current) return;
    const otra = setTimeout(() => recargarSola("Sin conexión con el mapa."), 15_000);
    return () => clearTimeout(otra);
  }, [estado, motivo, recargarSola]);

  useEffect(() => {
    listoRef.current = estado === "listo";
'),
    @('src\MapaEnApp.tsx', 'mapa: sin_sesion renueva el acceso solo', '      if (dato.tipo === "sin_sesion") setEstado("error");
', '      if (dato.tipo === "sin_sesion") recargarSola("La sesión del mapa venció.");
'),
    @('src\MapaEnApp.tsx', 'mapa: si cae en la pantalla de entrada, renueva solo', '          onMessage={alMensaje}
', '          onMessage={alMensaje}
          // El enlace de acceso es de un solo uso y vence al minuto: si ya se uso o vencio, el servidor manda a la pantalla de entrada (sin app=mapa). Se pide uno nuevo en silencio.
          onNavigationStateChange={(nav: { url?: string; loading?: boolean }) => {
            const url = nav.url ?? "";
            if (nav.loading === false && url.startsWith(ORIGEN) && !url.includes("app=mapa") && !url.includes("/auth/device") && !huboLatido.current) recargarSola("El acceso al mapa venció.");
          }}
'),
    @('src\MapaEnApp.tsx', 'mapa: el cartel que tapa solo si nunca anduvo', '      {estado === "error" ? (
        <View style={s.velo}>
', '      {estado === "error" && !habiaMapa.current ? (
        <View style={s.velo}>
'),
    @('src\MapaEnApp.tsx', 'mapa: aviso chico de sin conexion si ya habia andado', '      {estado === "listo" && lento ? (
', '      {estado === "error" && habiaMapa.current ? (
        <View style={s.avisoLento}>
          <Text style={s.avisoLentoTexto}>Sin conexión con el mapa. Se reintenta solo.</Text>
          <Pressable accessibilityRole="button" onPress={() => void cargar()}>
            <Text style={s.avisoLentoBoton}>Reintentar</Text>
          </Pressable>
        </View>
      ) : null}

      {estado === "listo" && lento ? (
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
    if (Test-Path ($ruta + ".bak-18dic2026-mapa")) { Mal ("Ya existe " + $t + ".bak-18dic2026-mapa. No toco nada."); foreach ($x in $descargas) { $y = (Join-Path $raiz $x[1]) + ".descarga"; if (Test-Path $y) { Remove-Item -LiteralPath $y -Force } }; return }
}
$respaldados = @()
foreach ($t in $tocados) {
    $ruta = Join-Path $raiz $t
    if (Test-Path $ruta) { Copy-Item -LiteralPath $ruta -Destination ($ruta + ".bak-18dic2026-mapa"); $respaldados += $t }
}
Ok ("Respaldos creados (.bak-18dic2026-mapa): " + ($respaldados -join ", "))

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
        if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-18dic2026-mapa") -Destination $ruta -Force }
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
    foreach ($t in $tocados) { $ruta = Join-Path $raiz $t; if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-18dic2026-mapa") -Destination $ruta -Force } }
    Mal "Restaurado. Mandame esta pantalla."
    return
}
Write-Host ""
Ok "LISTO: la app compila bien. El mapa se renueva solo si cae en la pantalla de entrada y no se tapa si falla la conexion (sale en la PROXIMA build, Android e iPhone)."
Write-Host ""
