# aplicar-selfie-ayuda-app.ps1 - App (PROXIMA build, Android e iPhone): ayuda con la selfie de la verificacion (consejos, texto sobre el ovalo, "se te ve bien?" en la vista previa) y la espera entre intentos (3 intentos; 30 minutos; otros 3; 24 horas).
# Cambia SOLO src\VerificarIdentidad.tsx (respaldo .bak-12dic2026-selfie). Va en la carpeta de la APP. Requiere aplicar-intentos-panel.ps1 (el servidor manda los intentos que quedan y la hora de espera).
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
if (-not (Test-Path (Join-Path $raiz "src\VerificarIdentidad.tsx"))) { Mal "No encuentro src\VerificarIdentidad.tsx en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "src\VerificarIdentidad.tsx")).texto 'function consultarEspera') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
$cambios = @(
    @('src\VerificarIdentidad.tsx', 'resultado: intentos que quedan y espera', 'type Resultado = { ok: true } | { ok: false; mensaje: string; volverA: "datos" | "selfie" };', 'type Resultado = { ok: true } | { ok: false; mensaje: string; volverA: "datos" | "selfie"; restantes?: number | undefined; espera?: string | undefined };'),
    @('src\VerificarIdentidad.tsx', 'lee la respuesta con intentos y espera', '    const dato = (await respuesta.json().catch(() => ({}))) as { verified?: boolean; outcome?: string; error?: string };
    if (!respuesta.ok) return { ok: false, ...textoError(dato.error ?? `http_${respuesta.status}`) };
    if (dato.verified === true) return { ok: true };
    return { ok: false, ...textoRechazo(dato.outcome ?? "") };', '    const dato = (await respuesta.json().catch(() => ({}))) as { verified?: boolean; outcome?: string; error?: string; attemptsLeft?: number; retryAt?: string | null };
    if (!respuesta.ok) {
      // El servidor pide esperar (tandas de 3 intentos): se muestra hasta cuando.
      if (dato.error === "wait_to_retry" && dato.retryAt) return { ok: false, mensaje: "Ya hiciste varios intentos seguidos.", volverA: "datos", espera: dato.retryAt };
      return { ok: false, ...textoError(dato.error ?? `http_${respuesta.status}`) };
    }
    if (dato.verified === true) return { ok: true };
    return { ok: false, ...textoRechazo(dato.outcome ?? ""), restantes: dato.attemptsLeft, espera: dato.retryAt ?? undefined };'),
    @('src\VerificarIdentidad.tsx', 'funciones de la hora y la espera', 'export function VerificarIdentidad({', '/** "hoy a las 14:30", "mañana a las 09:15" o "el 14/12 a las 09:15". */
function horaLegible(iso: string): string {
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return "más tarde";
  const dos = (n: number) => String(n).padStart(2, "0");
  const hora = `${dos(d.getHours())}:${dos(d.getMinutes())}`;
  const hoy = new Date();
  const manana = new Date(hoy.getFullYear(), hoy.getMonth(), hoy.getDate() + 1);
  if (d.toDateString() === hoy.toDateString()) return `hoy a las ${hora}`;
  if (d.toDateString() === manana.toDateString()) return `mañana a las ${hora}`;
  return `el ${dos(d.getDate())}/${dos(d.getMonth() + 1)} a las ${hora}`;
}

/** Si hay que esperar para volver a intentar (tandas de 3 intentos), la hora hasta la que hay que esperar; si no, null. */
async function consultarEspera(): Promise<string | null> {
  try {
    const enrollment = await loadNativeEnrollment();
    if (!enrollment) return null;
    const respuesta = await fetch(`${URL_API}/api/native/identity?deviceId=${encodeURIComponent(enrollment.deviceId)}`, {
      headers: { accept: "application/json", authorization: `Bearer ${enrollment.accessToken}` },
    });
    if (!respuesta.ok) return null;
    const dato = (await respuesta.json()) as { lockedUntil?: string | null };
    return dato.lockedUntil && Date.parse(dato.lockedUntil) > Date.now() ? dato.lockedUntil : null;
  } catch {
    return null;
  }
}

export function VerificarIdentidad({'),
    @('src\VerificarIdentidad.tsx', 'estado y consulta de la espera', '  const [verDetalle, setVerDetalle] = useState(false);
', '  const [verDetalle, setVerDetalle] = useState(false);
  // Si el servidor dice que hay que esperar para volver a intentar, la hora hasta la que hay que esperar.
  const [espera, setEspera] = useState<string | null>(null);

  useEffect(() => {
    let vigente = true;
    void consultarEspera().then((hasta) => {
      if (vigente) setEspera(hasta);
    });
    return () => {
      vigente = false;
    };
  }, []);
'),
    @('src\VerificarIdentidad.tsx', 'consejos para la selfie', '  const parrafo = (t: string) => <Text style={{ color: paleta.textoMedio, fontSize: 15, lineHeight: 23, marginTop: 10 }}>{t}</Text>;
', '  const parrafo = (t: string) => <Text style={{ color: paleta.textoMedio, fontSize: 15, lineHeight: 23, marginTop: 10 }}>{t}</Text>;
  // Lo que mas hace fallar la comparacion: poca luz, luz de atras, lentes o gorra, y moverse. Se muestra antes de la selfie y despues de un rechazo.
  const consejos = (
    <View style={{ gap: 8, marginTop: 14, padding: 16, borderRadius: 16, borderWidth: 1, borderColor: paleta.borde, backgroundColor: tarjeta }}>
      {[
        "Busca una luz que te dé de frente, por ejemplo una ventana. Evita la luz de atrás.",
        "Cara descubierta: sin lentes, gorra, barbijo ni pelo sobre los ojos.",
        "Celular quieto, a la altura de los ojos, y solo tú en la imagen.",
        "No la saques en un auto ni caminando.",
      ].map((t) => (
        <Text key={t} style={{ color: paleta.textoMedio, fontSize: 14, lineHeight: 20 }}>{`• ${t}`}</Text>
      ))}
    </View>
  );
'),
    @('src\VerificarIdentidad.tsx', 'pantalla de espera al entrar', '  if (etapa === "datos" && consentimiento !== "aceptado") {
', '  if (espera && Date.parse(espera) > Date.now() && etapa !== "resultado") {
    return (
      <View style={{ gap: 14 }}>
        {titulo("Espera un poco para volver a intentar")}
        {parrafo(`Hiciste varios intentos seguidos. Podrás volver a intentar ${horaLegible(espera)}.`)}
        {parrafo("Mientras tanto puedes usar Ojo Guard con normalidad.")}
        {permitirOmitir ? <View style={{ marginTop: 8 }}>{boton("Seguir sin verificar", () => onListo("omitida"), { principal: true })}</View> : null}
      </View>
    );
  }

  if (etapa === "datos" && consentimiento !== "aceptado") {
'),
    @('src\VerificarIdentidad.tsx', 'selfie: consejos en vez del renglon suelto', '        {parrafo("Una foto con buena luz, de frente y sin lentes oscuros. La comparamos con la foto que el registro oficial tiene de tu DNI.")}
', '        {parrafo("La comparamos con la foto que el registro oficial tiene de tu DNI. Para que salga bien:")}
        {consejos}
'),
    @('src\VerificarIdentidad.tsx', 'selfie: texto sobre el ovalo', '        {aviso ? (
          <Text accessibilityLiveRegion="polite" style={{ color: paleta.peligro, fontSize: 13.5, lineHeight: 19, marginTop: 14, textAlign: "center" }}>
', '        {camaraAbierta ? <Text style={{ color: paleta.textoMedio, fontSize: 13.5, lineHeight: 19, marginTop: 12, textAlign: "center" }}>Pon tu cara dentro del óvalo, de frente y sin moverte.</Text> : null}
        {aviso ? (
          <Text accessibilityLiveRegion="polite" style={{ color: paleta.peligro, fontSize: 13.5, lineHeight: 19, marginTop: 14, textAlign: "center" }}>
'),
    @('src\VerificarIdentidad.tsx', 'selfie: pregunta bajo la vista previa', '            <>
              {boton("Verificar mi identidad", () => void verificar(), { principal: true, deshabilitado: ocupado })}
', '            <>
              <Text style={{ color: paleta.textoMedio, fontSize: 14, lineHeight: 20, textAlign: "center" }}>¿Se te ve bien la cara, sin sombras ni lentes? Si no, saca otra antes de enviar.</Text>
              {boton("Verificar mi identidad", () => void verificar(), { principal: true, deshabilitado: ocupado })}
'),
    @('src\VerificarIdentidad.tsx', 'rechazo: intentos que quedan, espera y consejos', '  const falla = resultado && resultado.ok === false ? resultado : null;
  return (
    <View style={{ gap: 14 }}>
      {titulo("No pudimos verificarte")}
      <Text accessibilityLiveRegion="polite" style={{ color: paleta.textoMedio, fontSize: 15, lineHeight: 23 }}>
        {falla?.mensaje ?? "No se pudo verificar tu identidad esta vez."}
      </Text>
      <View style={{ gap: 10, marginTop: 8 }}>
        {boton("Probar de nuevo", () => irA(falla?.volverA ?? "datos"), { principal: true })}
        {permitirOmitir ? enlace("Seguir sin verificar", () => onListo("omitida")) : null}
      </View>
    </View>
  );
}', '  const falla = resultado && resultado.ok === false ? resultado : null;
  const esperaFalla = falla?.espera && Date.parse(falla.espera) > Date.now() ? falla.espera : null;
  return (
    <View style={{ gap: 14 }}>
      {titulo("No pudimos verificarte")}
      <Text accessibilityLiveRegion="polite" style={{ color: paleta.textoMedio, fontSize: 15, lineHeight: 23 }}>
        {falla?.mensaje ?? "No se pudo verificar tu identidad esta vez."}
      </Text>
      {esperaFalla ? (
        <Text style={{ color: paleta.texto, fontSize: 15, lineHeight: 23, fontWeight: "700" }}>{`Podrás volver a intentar ${horaLegible(esperaFalla)}.`}</Text>
      ) : typeof falla?.restantes === "number" ? (
        <Text style={{ color: paleta.textoDebil, fontSize: 13.5, lineHeight: 19 }}>
          {falla.restantes === 1 ? "Te queda 1 intento en esta tanda." : `Te quedan ${falla.restantes} intentos en esta tanda.`}
        </Text>
      ) : null}
      {falla?.volverA === "selfie" && !esperaFalla ? consejos : null}
      <View style={{ gap: 10, marginTop: 8 }}>
        {esperaFalla ? null : boton("Probar de nuevo", () => irA(falla?.volverA ?? "datos"), { principal: true })}
        {permitirOmitir ? enlace("Seguir sin verificar", () => onListo("omitida")) : null}
      </View>
    </View>
  );
}')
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
    if (Test-Path ($ruta + ".bak-12dic2026-selfie")) { Mal ("Ya existe " + $t + ".bak-12dic2026-selfie. No toco nada."); foreach ($x in $descargas) { $y = (Join-Path $raiz $x[1]) + ".descarga"; if (Test-Path $y) { Remove-Item -LiteralPath $y -Force } }; return }
}
$respaldados = @()
foreach ($t in $tocados) {
    $ruta = Join-Path $raiz $t
    if (Test-Path $ruta) { Copy-Item -LiteralPath $ruta -Destination ($ruta + ".bak-12dic2026-selfie"); $respaldados += $t }
}
Ok ("Respaldos creados (.bak-12dic2026-selfie): " + ($respaldados -join ", "))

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
        if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-12dic2026-selfie") -Destination $ruta -Force }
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
    foreach ($t in $tocados) { $ruta = Join-Path $raiz $t; if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-12dic2026-selfie") -Destination $ruta -Force } }
    Mal "Restaurado. Mandame esta pantalla."
    return
}
Write-Host ""
Ok "LISTO: la app compila bien. Consejos para la selfie, intentos que quedan y hora de espera (sale en la PROXIMA build, Android e iPhone)."
Write-Host ""
