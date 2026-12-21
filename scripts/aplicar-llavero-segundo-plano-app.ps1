# aplicar-llavero-segundo-plano-app.ps1 - App (PROXIMA build iPhone): el segundo plano del iPhone BLOQUEADO puede leer el vinculo con el panel y sus pocos ajustes no secretos.
# Con el iPhone bloqueado iOS despierta la app pero el llavero "solo desbloqueado" no se podia leer: no pedia las ordenes y la ubicacion familiar se apagaba sola.
# Cambia src\remoteStorage.ts, src\lastServerContact.ts, src\storage.ts, src\backgroundRemoteTask.ts, src\familyLocation.ts y src\BorrarCuenta.tsx (respaldos .bak-21dic2026-llavero).
# Los PIN y el resto de los ajustes NO cambian. Va en la carpeta de la APP. No toca el panel.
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
foreach ($f in @("src\remoteStorage.ts", "src\lastServerContact.ts", "src\storage.ts", "src\backgroundRemoteTask.ts", "src\familyLocation.ts", "src\BorrarCuenta.tsx")) {
    if (-not (Test-Path (Join-Path $raiz $f))) { Mal ("No encuentro " + $f + " en esta carpeta."); return }
}
if ((Contar (Leer (Join-Path $raiz "src\remoteStorage.ts")).texto 'ENROLLMENT_KEY_V2') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
$cambios = @(
    @('src\remoteStorage.ts', 'clave nueva del vinculo', 'const ENROLLMENT_KEY = "ojo-guard-native-enrollment-v1";', 'const ENROLLMENT_KEY = "ojo-guard-native-enrollment-v1";
// 21/12/2026: el vinculo con el panel ahora se guarda en esta clave NUEVA con la opcion "despues del primer desbloqueo". La vieja (ENROLLMENT_KEY) era "solo con el iPhone
// desbloqueado": con el iPhone bloqueado el segundo plano no la podia leer, asi que no podia pedir ordenes ni mandar la ubicacion (KeyChainException: User interaction is not allowed).
// La vieja se sigue leyendo y se copia a la nueva la primera vez que se abre la app con esta version.
const ENROLLMENT_KEY_V2 = "ojo-guard-native-enrollment-v2";'),
    @('src\remoteStorage.ts', 'lee la clave nueva y migra la vieja', 'export async function loadNativeEnrollment(): Promise<NativeEnrollment | null> {
  const value = await SecureStore.getItemAsync(ENROLLMENT_KEY);
  if (!value) return null;
  try {
    const enrollment = JSON.parse(value) as NativeEnrollment;
    if (!enrollment.deviceId || !enrollment.accessToken) return null;
    return enrollment;
  } catch {
    return null;
  }
}', 'function leerVinculo(value: string | null): NativeEnrollment | null {
  if (!value) return null;
  try {
    const enrollment = JSON.parse(value) as NativeEnrollment;
    if (!enrollment.deviceId || !enrollment.accessToken) return null;
    return enrollment;
  } catch {
    return null;
  }
}

export async function loadNativeEnrollment(): Promise<NativeEnrollment | null> {
  const nuevo = leerVinculo(await SecureStore.getItemAsync(ENROLLMENT_KEY_V2));
  if (nuevo) return nuevo;
  // Todavia no se copio: se lee la vieja (solo anda con el iPhone desbloqueado, igual que antes) y se copia a la nueva. La vieja queda, por si hay que volver a una version anterior.
  const viejo = leerVinculo(await SecureStore.getItemAsync(ENROLLMENT_KEY));
  if (viejo) {
    await SecureStore.setItemAsync(ENROLLMENT_KEY_V2, JSON.stringify(viejo), {
      keychainAccessible: SecureStore.AFTER_FIRST_UNLOCK_THIS_DEVICE_ONLY,
    }).catch(() => undefined);
  }
  return viejo;
}'),
    @('src\remoteStorage.ts', 'guarda en la clave nueva', 'export async function saveNativeEnrollment(enrollment: NativeEnrollment) {
  await SecureStore.setItemAsync(ENROLLMENT_KEY, JSON.stringify(enrollment), {
    keychainAccessible: SecureStore.WHEN_UNLOCKED_THIS_DEVICE_ONLY,
  });
}', 'export async function saveNativeEnrollment(enrollment: NativeEnrollment) {
  await SecureStore.setItemAsync(ENROLLMENT_KEY_V2, JSON.stringify(enrollment), {
    keychainAccessible: SecureStore.AFTER_FIRST_UNLOCK_THIS_DEVICE_ONLY,
  });
  // Se borra la vieja para que no "resucite" un vinculo anterior. Si no se puede, no pasa nada: la nueva manda.
  await SecureStore.deleteItemAsync(ENROLLMENT_KEY).catch(() => undefined);
}'),
    @('src\remoteStorage.ts', 'al desvincular borra las dos', '  await SecureStore.deleteItemAsync(ENROLLMENT_KEY);', '  await SecureStore.deleteItemAsync(ENROLLMENT_KEY_V2);
  await SecureStore.deleteItemAsync(ENROLLMENT_KEY);'),
    @('src\lastServerContact.ts', 'clave nueva del ultimo contacto', 'const KEY = "ojo-guard-last-server-contact-v1";', 'const KEY = "ojo-guard-last-server-contact-v1";
// 21/12/2026: clave nueva con "despues del primer desbloqueo", para que el ultimo contacto tambien se anote con el iPhone bloqueado.
const KEY_V2 = "ojo-guard-last-server-contact-v2";'),
    @('src\lastServerContact.ts', 'guarda en la clave nueva', '    await SecureStore.setItemAsync(KEY, new Date().toISOString());', '    await SecureStore.setItemAsync(KEY_V2, new Date().toISOString(), {
      keychainAccessible: SecureStore.AFTER_FIRST_UNLOCK_THIS_DEVICE_ONLY,
    });'),
    @('src\lastServerContact.ts', 'lee la nueva y si no la vieja', '    return await SecureStore.getItemAsync(KEY);', '    return (await SecureStore.getItemAsync(KEY_V2)) ?? (await SecureStore.getItemAsync(KEY));'),
    @('src\storage.ts', 'copia sin secretos para el segundo plano', 'const SETTINGS_KEY = "ojo-guard-native-settings-v1";', 'const SETTINGS_KEY = "ojo-guard-native-settings-v1";
// 21/12/2026: los ajustes completos (con los PIN) se guardan "solo con el iPhone desbloqueado" y siguen igual. Pero el segundo plano necesita dos cosas con el iPhone BLOQUEADO:
// si la ubicacion esta activada y el mensaje de recuperacion del Modo perdido. Esas tres cosas NO son secretas, asi que se guardan aparte en una copia chica con "despues del primer
// desbloqueo". Si se agrega algo mas al segundo plano que lea los ajustes, hay que sumarlo aca (y NUNCA poner los PIN ni el correo en esta copia).
const SETTINGS_BG_KEY = "ojo-guard-native-settings-bg-v1";

export type AjustesSegundoPlano = Pick<GuardSettings, "locationEnabled" | "recoveryMessage" | "recoveryContact">;

async function guardarCopiaSegundoPlano(settings: GuardSettings) {
  try {
    const copia: AjustesSegundoPlano = {
      locationEnabled: settings.locationEnabled,
      recoveryMessage: settings.recoveryMessage,
      recoveryContact: settings.recoveryContact,
    };
    await SecureStore.setItemAsync(SETTINGS_BG_KEY, JSON.stringify(copia), {
      keychainAccessible: SecureStore.AFTER_FIRST_UNLOCK_THIS_DEVICE_ONLY,
    });
  } catch {
    // Es una copia de ayuda: si no se puede guardar, los ajustes de verdad siguen intactos.
  }
}'),
    @('src\storage.ts', 'al cargar con exito, actualiza la copia', '    return stored;', '    await guardarCopiaSegundoPlano(stored);
    return stored;'),
    @('src\storage.ts', 'al guardar, actualiza la copia y lectura para el segundo plano', 'export async function saveSettings(settings: GuardSettings) {
  await SecureStore.setItemAsync(SETTINGS_KEY, JSON.stringify(settings), {
    keychainAccessible: SecureStore.WHEN_UNLOCKED_THIS_DEVICE_ONLY,
  });
}', 'export async function saveSettings(settings: GuardSettings) {
  await SecureStore.setItemAsync(SETTINGS_KEY, JSON.stringify(settings), {
    keychainAccessible: SecureStore.WHEN_UNLOCKED_THIS_DEVICE_ONLY,
  });
  await guardarCopiaSegundoPlano(settings);
}

/**
 * Lo unico de los ajustes que necesita el segundo plano, leido de la copia sin secretos (anda con el iPhone bloqueado).
 * Si todavia no hay copia (no se abrio la app con esta version), prueba con la lectura completa: anda con el iPhone desbloqueado y en Android.
 */
export async function loadSettingsParaSegundoPlano(): Promise<AjustesSegundoPlano | null> {
  try {
    const value = await SecureStore.getItemAsync(SETTINGS_BG_KEY);
    if (value) return JSON.parse(value) as AjustesSegundoPlano;
  } catch {
    // Sin copia o ilegible: se sigue con la lectura completa de abajo.
  }
  return loadSettings();
}'),
    @('src\backgroundRemoteTask.ts', 'ubicacion en segundo plano usa la copia', 'async function backgroundLocation(): Promise<CapturedLocation | null> {
  const settings = await loadSettings();
  if (!settings?.locationEnabled) throw new Error("location_disabled");', '// 21/12/2026: con el iPhone bloqueado los ajustes completos (tienen los PIN) no se pueden leer, y la tarea moria ahi antes de pedir las ordenes. Esta lectura trae SOLO lo que necesita
// el segundo plano (ubicacion activada y mensaje de recuperacion), de una copia sin secretos. Se importa aca adentro para no tocar la lista de imports de arriba.
async function ajustesDeSegundoPlano() {
  const { loadSettingsParaSegundoPlano } = await import("./storage");
  return loadSettingsParaSegundoPlano();
}

async function backgroundLocation(): Promise<CapturedLocation | null> {
  const settings = await ajustesDeSegundoPlano();
  if (!settings?.locationEnabled) throw new Error("location_disabled");'),
    @('src\backgroundRemoteTask.ts', 'sincronizacion de segundo plano usa la copia', '  const settings = await loadSettings();
  // La pantalla de Modo perdido tiene que volver aunque no haya inscripcion y', '  const settings = await ajustesDeSegundoPlano();
  // La pantalla de Modo perdido tiene que volver aunque no haya inscripcion y'),
    @('src\familyLocation.ts', 'no apagar el seguimiento si el llavero no se puede leer', '    const enrollment = await loadNativeEnrollment().catch(() => null);
    if (!enrollment) {
      await Location.stopLocationUpdatesAsync(TAREA_FAMILIA).catch(() => undefined);
      return;
    }', '    // 21/12/2026: antes un error al leer el llavero (iPhone bloqueado) se confundia con "no hay vinculo" y APAGABA el seguimiento, que recien volvia al abrir la app.
    // Ahora solo se apaga si la lectura anduvo y de verdad no hay vinculo; si la lectura falla, se salta este punto y el seguimiento sigue.
    const lectura = await loadNativeEnrollment().then(
      (vinculo) => ({ leido: true as const, vinculo }),
      () => ({ leido: false as const, vinculo: null }),
    );
    if (!lectura.leido) return;
    const enrollment = lectura.vinculo;
    if (!enrollment) {
      await Location.stopLocationUpdatesAsync(TAREA_FAMILIA).catch(() => undefined);
      return;
    }'),
    @('src\BorrarCuenta.tsx', 'claves nuevas en la lista del llavero', '  "ojo-guard-last-server-contact-v1",
  "ojo-guard-sos-link-key-v1",
];', '  "ojo-guard-last-server-contact-v1",
  "ojo-guard-last-server-contact-v2",
  "ojo-guard-native-enrollment-v2",
  "ojo-guard-native-settings-bg-v1",
  "ojo-guard-sos-link-key-v1",
];')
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
    if (Test-Path ($ruta + ".bak-21dic2026-llavero")) { Mal ("Ya existe " + $t + ".bak-21dic2026-llavero. No toco nada."); foreach ($x in $descargas) { $y = (Join-Path $raiz $x[1]) + ".descarga"; if (Test-Path $y) { Remove-Item -LiteralPath $y -Force } }; return }
}
$respaldados = @()
foreach ($t in $tocados) {
    $ruta = Join-Path $raiz $t
    if (Test-Path $ruta) { Copy-Item -LiteralPath $ruta -Destination ($ruta + ".bak-21dic2026-llavero"); $respaldados += $t }
}
Ok ("Respaldos creados (.bak-21dic2026-llavero): " + ($respaldados -join ", "))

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
        if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-21dic2026-llavero") -Destination $ruta -Force }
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
    foreach ($t in $tocados) { $ruta = Join-Path $raiz $t; if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-21dic2026-llavero") -Destination $ruta -Force } }
    Mal "Restaurado. Mandame esta pantalla."
    return
}
Write-Host ""
Ok "LISTO: la app compila bien. El llavero para el segundo plano del iPhone bloqueado sale en la PROXIMA build de iPhone. Despues de instalarla, abri la app una vez (con el iPhone desbloqueado) para que copie el vinculo."
Write-Host ""
