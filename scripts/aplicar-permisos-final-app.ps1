# aplicar-permisos-final-app.ps1 - App (PROXIMA build, Android e iPhone): "Activar Ojo Guard" termina con el paso obligatorio "Revisar permisos" (lista verde/roja, pide camara, microfono, ubicacion, Siempre y avisos).
# Cambia App.tsx (respaldo .bak-18dic2026-permisosfinal). Va en la carpeta de la APP (la que tiene app.json).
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
if (-not (Test-Path (Join-Path $raiz "App.tsx"))) { Mal "No encuentro App.tsx en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "App.tsx")).texto 'const [permisosFinal, setPermisosFinal]') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
$cambios = @(
    @('App.tsx', 'permisos final: tipo de fila', 'const EMPTY_SETTINGS: GuardSettings = {
', '// Una fila del ultimo paso de "Activar Ojo Guard" (Revisar permisos).
type FilaPermiso = { id: string; nombre: string; sin: string; ok: boolean };

const EMPTY_SETTINGS: GuardSettings = {
'),
    @('App.tsx', 'permisos final: estados y aviso al volver de Ajustes', '  const [ubicacionPorExplicar, setUbicacionPorExplicar] = useState<(() => void) | null>(null);
', '  const [ubicacionPorExplicar, setUbicacionPorExplicar] = useState<(() => void) | null>(null);
  const [permisosFinal, setPermisosFinal] = useState<(() => void) | null>(null);
  const [filasPermisos, setFilasPermisos] = useState<FilaPermiso[]>([]);
  const [permisosIntentado, setPermisosIntentado] = useState(false);
  const [permisosOcupado, setPermisosOcupado] = useState(false);
  // Al volver de los Ajustes del telefono, la lista se vuelve a leer sola.
  useEffect(() => {
    if (!permisosFinal) return;
    const suscripcion = AppState.addEventListener("change", (estado) => {
      if (estado === "active") void evaluarPermisos(false).then(setFilasPermisos);
    });
    return () => suscripcion.remove();
  }, [permisosFinal]);
'),
    @('App.tsx', 'permisos final: funciones', '  // Muestra la pantalla de ubicacion y espera el Continuar antes de pedir el permiso al telefono.
', '  // Lee (o pide, con los avisos del telefono) los permisos que hacen que Ojo Guard funcione.
  async function evaluarPermisos(pedir: boolean): Promise<FilaPermiso[]> {
    const camara = await requestCameraPermission();
    const filas: FilaPermiso[] = [
      { id: "camara", nombre: "Cámara", sin: "Sin la cámara no hay fotos de quien toque tu teléfono.", ok: camara.granted },
    ];
    if (draft.audioEvidenceEnabled) {
      const microfono = pedir ? await requestRecordingPermissionsAsync() : await getRecordingPermissionsAsync();
      filas.push({ id: "microfono", nombre: "Micrófono", sin: "Sin el micrófono no hay audio de evidencia.", ok: microfono.granted });
    }
    if (draft.locationEnabled) {
      let primerPlano = await Location.getForegroundPermissionsAsync();
      if (!primerPlano.granted && pedir && primerPlano.canAskAgain !== false) {
        primerPlano = await Location.requestForegroundPermissionsAsync();
      }
      filas.push({ id: "ubicacion", nombre: "Ubicación", sin: "Sin la ubicación no se sabe dónde está tu teléfono.", ok: primerPlano.granted });
      let segundoPlano = await Location.getBackgroundPermissionsAsync();
      if (!segundoPlano.granted && primerPlano.granted && pedir && segundoPlano.canAskAgain !== false) {
        segundoPlano = await Location.requestBackgroundPermissionsAsync();
      }
      filas.push({
        id: "siempre",
        nombre: Platform.OS === "ios" ? "Ubicación «Siempre»" : "Ubicación todo el tiempo",
        sin: "Sin esto no podés encontrar tu teléfono si la app está cerrada.",
        ok: segundoPlano.granted,
      });
    }
    const nativas = await loadNativeNotifications();
    if (nativas) {
      let avisos = await nativas.getPermissionsAsync();
      if (!notificationPermissionGranted(avisos) && pedir) avisos = await nativas.requestPermissionsAsync();
      filas.push({
        id: "avisos",
        nombre: "Avisos",
        sin: "Sin los avisos el teléfono no recibe tus pedidos (Hacer sonar, Modo perdido).",
        ok: notificationPermissionGranted(avisos),
      });
    }
    return filas;
  }

  // Ultimo paso de "Activar Ojo Guard": no se puede saltear. Espera hasta que la persona toca "Entrar".
  function pasoFinalPermisos(): Promise<void> {
    return new Promise<void>((resolver) => {
      void evaluarPermisos(false).then((filas) => {
        setFilasPermisos(filas);
        setPermisosIntentado(false);
        setPermisosFinal(() => () => resolver());
      });
    });
  }

  async function permitirLoQueFalta() {
    if (permisosOcupado) return;
    setPermisosOcupado(true);
    try {
      setFilasPermisos(await evaluarPermisos(true));
      setPermisosIntentado(true);
    } finally {
      setPermisosOcupado(false);
    }
  }

  function terminarPasoPermisos() {
    const faltan = filasPermisos.filter((fila) => !fila.ok);
    if (faltan.length) {
      setCaptureDiagnostic(
        `Faltan permisos: ${faltan.map((fila) => fila.nombre).join(", ")}. ${faltan.map((fila) => fila.sin).join(" ")}`,
      );
    }
    const seguir = permisosFinal;
    setPermisosFinal(null);
    setTimeout(() => seguir?.(), 450);
  }

  // Muestra la pantalla de ubicacion y espera el Continuar antes de pedir el permiso al telefono.
'),
    @('App.tsx', 'permisos final: se llama al guardar la activacion', '    setDraft(normalized);
    setEnteredPin("");
    setPinVisible(false);
    setScreen("guard");
  }

  async function askPermissions() {
', '    setDraft(normalized);
    // Ultimo paso obligatorio solo al activar por primera vez (no al guardar cambios desde Ajustes).
    if (screen === "setup") await pasoFinalPermisos();
    setEnteredPin("");
    setPinVisible(false);
    setScreen("guard");
  }

  async function askPermissions() {
'),
    @('App.tsx', 'permisos final: pantalla', '  if (screen === "setup" || screen === "settings") {
    return (
      <>
      {pantallaUbicacion}
', '  // Ultimo paso de la activacion: lista de permisos en verde o rojo. No tiene X ni forma de saltearlo.
  const permisosTodoOk = filasPermisos.every((fila) => fila.ok);
  const pantallaPermisos = permisosFinal ? (
    <Modal animationType="fade" presentationStyle="fullScreen" visible onRequestClose={() => undefined}>
      <SafeAreaView style={styles.setupRoot}>
        <ScrollView contentContainerStyle={{ flexGrow: 1, padding: 24, gap: 18 }}>
          <Text style={styles.setupTitle}>Último paso: revisar permisos</Text>
          <Text style={[styles.fieldHelp, { fontSize: 16, lineHeight: 23 }]}>
            Para que Ojo Guard funcione, el teléfono tiene que dejarle usar estas cosas. Tocá «Permitir lo que falta» y contestá que sí a cada aviso.
          </Text>
          {filasPermisos.map((fila) => (
            <View key={fila.id} style={{ gap: 3 }}>
              <Text style={{ color: fila.ok ? P.exito : P.peligroFuerte, fontSize: 18, fontWeight: "800" }}>
                {fila.ok ? "✓" : "✕"} {fila.nombre} · {fila.ok ? "permitido" : "no permitido"}
              </Text>
              {fila.ok ? null : <Text style={[styles.fieldHelp, { color: P.peligroFuerte }]}>{fila.sin}</Text>}
            </View>
          ))}
          {permisosTodoOk ? (
            <Pressable onPress={terminarPasoPermisos} style={styles.primaryButton}>
              <Text style={styles.primaryButtonText}>Entrar a Ojo Guard</Text>
            </Pressable>
          ) : !permisosIntentado ? (
            <Pressable
              disabled={permisosOcupado}
              onPress={() => void permitirLoQueFalta()}
              style={[styles.primaryButton, permisosOcupado && { opacity: 0.6 }]}
            >
              <Text style={styles.primaryButtonText}>Permitir lo que falta</Text>
            </Pressable>
          ) : (
            <>
              <Text style={[styles.fieldHelp, { fontSize: 15, lineHeight: 22 }]}>
                {Platform.OS === "ios"
                  ? "Lo que sigue en rojo hay que activarlo a mano: tocá el botón, entrá a Ojo Guard y prendé lo que falta. Después volvé acá."
                  : "Lo que sigue en rojo hay que activarlo a mano: tocá el botón, entrá a Permisos y prendé lo que falta. Después volvé acá."}
              </Text>
              <Pressable onPress={() => void openSystemSettings()} style={styles.primaryButton}>
                <Text style={styles.primaryButtonText}>{Platform.OS === "ios" ? "Abrir los ajustes del iPhone" : "Abrir configuración de Android"}</Text>
              </Pressable>
              <Pressable onPress={terminarPasoPermisos} style={styles.secondaryButton}>
                <Text style={styles.secondaryButtonText}>Entrar igual</Text>
              </Pressable>
            </>
          )}
        </ScrollView>
      </SafeAreaView>
    </Modal>
  ) : null;

  if (screen === "setup" || screen === "settings") {
    return (
      <>
      {pantallaUbicacion}
      {pantallaPermisos}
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
    if (Test-Path ($ruta + ".bak-18dic2026-permisosfinal")) { Mal ("Ya existe " + $t + ".bak-18dic2026-permisosfinal. No toco nada."); foreach ($x in $descargas) { $y = (Join-Path $raiz $x[1]) + ".descarga"; if (Test-Path $y) { Remove-Item -LiteralPath $y -Force } }; return }
}
$respaldados = @()
foreach ($t in $tocados) {
    $ruta = Join-Path $raiz $t
    if (Test-Path $ruta) { Copy-Item -LiteralPath $ruta -Destination ($ruta + ".bak-18dic2026-permisosfinal"); $respaldados += $t }
}
Ok ("Respaldos creados (.bak-18dic2026-permisosfinal): " + ($respaldados -join ", "))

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
        if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-18dic2026-permisosfinal") -Destination $ruta -Force }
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
    foreach ($t in $tocados) { $ruta = Join-Path $raiz $t; if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-18dic2026-permisosfinal") -Destination $ruta -Force } }
    Mal "Restaurado. Mandame esta pantalla."
    return
}
Write-Host ""
Ok "LISTO: la app compila bien. Activar termina con el paso obligatorio Revisar permisos (sale en la PROXIMA build, Android e iPhone)."
Write-Host ""
