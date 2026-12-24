# aplicar-pasos-cortos-app.ps1 - App (PROXIMA build, Android e iPhone): tarjeta de salud, tercer cambio: el formulario en pasos cortos con Omitir, barra de avance y pantalla Revisar antes de guardar.
# Cambia archivos de src\ (respaldo .bak-24dic2026-pasos en cada uno). Va en la carpeta de la APP. Si una frase no coincide, no toca nada.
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
if ((Contar (Leer (Join-Path $raiz "src\TarjetaSaludPantalla.tsx")).texto 'const [paso, setPaso] = useState(0);') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
if ((Contar (Leer (Join-Path $raiz "src\TarjetaSaludPantalla.tsx")).texto 'disabled={ocupado && modo === "editar"}') -eq 0) { Mal "Falta aplicar primero aplicar-cancelar-unico-app.ps1. No toco nada."; return }
$cambios = @(
    @('src\TarjetaSaludPantalla.tsx', 'pasos: estado del paso actual', '  const [ocupado, setOcupado] = useState(false);
', '  const [ocupado, setOcupado] = useState(false);
  const [paso, setPaso] = useState(0);
  // Al cambiar de paso se borra el aviso anterior (por ejemplo el de la fecha) para que no quede pegado en los pasos que siguen.
  const irAPaso = (n: number) => {
    setAviso("");
    setPaso(n);
  };
'),
    @('src\TarjetaSaludPantalla.tsx', 'pasos: al empezar a editar se vuelve al primer paso', '    setAviso("");
    setModo("editar");
  }
', '    setAviso("");
    setPaso(0);
    setModo("editar");
  }
'),
    @('src\TarjetaSaludPantalla.tsx', 'pasos: definiciones y primer paso (Datos personales)', '  function formulario() {
    const b = borrador;
    return (
      <View>
        {bloque(
          "Datos personales",', '  function formulario() {
    const b = borrador;
    // Pasos cortos: cada paso muestra uno o dos de los bloques de siempre. Los datos son los mismos (el borrador); solo cambia lo que se ve.
    const NOMBRES_PASOS = ["Vos", "Sangre y alergias", "Condiciones", "Medicamentos", "Cobertura y médico", "Contactos", "Otros datos", "Revisar"];
    const ULTIMO = NOMBRES_PASOS.length - 1;
    const contactosCargados = b.contactos.filter((x) => x.nombre || x.telefono || x.parentesco).length;
    const conDatos = [
      Boolean(b.nombre || fechaTexto || b.documento),
      Boolean(b.sangre || b.alergias),
      Boolean(b.condiciones),
      Boolean(b.otrosMedicamentos || (meds && meds.items.length)),
      Boolean(b.obraSocial || b.plan || b.afiliado || b.telefonoObraSocial || b.credencialFrente || b.credencialDorso || b.medico || b.telefonoMedico),
      contactosCargados > 0,
      Boolean(b.donante || b.cirugias || b.instrucciones),
    ];
    const resumen: Array<[string, string, number]> = [
      ["Vos", [b.nombre, fechaTexto, b.documento ? `DNI ${b.documento}` : ""].filter(Boolean).join(" · "), 0],
      ["Sangre", textoSangre(b), 1],
      ["Alergias", b.alergias, 1],
      ["Condiciones médicas", b.condiciones, 2],
      ["Medicamentos", [meds && meds.items.length ? `${meds.items.length} cargados en Medicamentos` : "", b.otrosMedicamentos].filter(Boolean).join(" · "), 3],
      ["Cobertura y médico", [b.obraSocial, b.plan, b.medico].filter(Boolean).join(" · "), 4],
      ["Contactos", contactosCargados ? `${contactosCargados} ${contactosCargados === 1 ? "persona" : "personas"}` : "", 5],
      ["Otros datos", [b.donante ? `Donante: ${b.donante === "si" ? "sí" : b.donante === "no" ? "no" : "no sé"}` : "", b.cirugias, b.instrucciones].filter(Boolean).join(" · "), 6],
    ];
    const guardarDesdeRevisar = () => {
      // Si la fecha no es válida, se vuelve al primer paso (ahí está el casillero) y el aviso de siempre explica qué corregir.
      if (fechaTexto.trim() && !fechaDeTexto(fechaTexto)) setPaso(0);
      void guardar();
    };
    const indicador = (
      <View style={{ gap: 6, marginBottom: 12 }}>
        <Text style={{ color: c.suave, fontSize: 13.5, fontWeight: "800" }}>{`Paso ${paso + 1} de ${NOMBRES_PASOS.length} · ${NOMBRES_PASOS[paso]}`}</Text>
        <View style={{ flexDirection: "row", gap: 4 }}>
          {NOMBRES_PASOS.map((n, i) => (
            <View key={n} style={{ backgroundColor: i <= paso ? c.dorado : c.borde, borderRadius: 3, flex: 1, height: 5 }} />
          ))}
        </View>
      </View>
    );
    const revisar = () =>
      bloque(
        "Revisar",
        <View style={{ gap: 4 }}>
          <Text style={{ color: c.suave, fontSize: 14, lineHeight: 20, marginBottom: 6 }}>Mirá que esté todo bien antes de guardar. Tocá una fila para corregirla.</Text>
          {resumen.map(([titulo, valor, destino]) => (
            <Pressable
              key={titulo}
              accessibilityLabel={`${titulo}: ${valor || "sin cargar"}. Tocá para cambiarlo`}
              accessibilityRole="button"
              onPress={() => irAPaso(destino)}
              style={{ borderTopColor: c.borde, borderTopWidth: 1, gap: 2, justifyContent: "center", minHeight: 48, paddingVertical: 8 }}
            >
              <Text style={{ color: c.dorado, fontSize: 12.5, fontWeight: "800" }}>{titulo}</Text>
              <Text numberOfLines={3} style={{ color: valor ? c.texto : c.tenue, fontSize: 15.5, lineHeight: 21 }}>
                {valor || "Sin cargar"}
              </Text>
            </Pressable>
          ))}
        </View>,
      );
    const navegacion =
      paso < ULTIMO ? (
        <View style={{ gap: 10, marginTop: 6 }}>
          {boton(conDatos[paso] ? "Siguiente" : "Omitir", () => irAPaso(paso + 1), { principal: true })}
          {paso > 0 ? boton("Atrás", () => irAPaso(paso - 1)) : null}
        </View>
      ) : (
        <View style={{ gap: 10, marginTop: 6 }}>
          {boton(ocupado ? "Guardando…" : "Guardar", guardarDesdeRevisar, { principal: true, deshabilitado: ocupado })}
          {boton("Atrás", () => irAPaso(ULTIMO - 1), { deshabilitado: ocupado })}
        </View>
      );
    return (
      <View>
        {indicador}
        {paso === 0 ? bloque(
          "Datos personales",'),
    @('src\TarjetaSaludPantalla.tsx', 'pasos: el bloque "Grupo sanguíneo" va en el paso 2', '        )}

        {bloque(
          "Grupo sanguíneo",', '        ) : null}

        {paso === 1 ? bloque(
          "Grupo sanguíneo",'),
    @('src\TarjetaSaludPantalla.tsx', 'pasos: el bloque "Alergias" va en el paso 2', '        )}

        {bloque(
          "Alergias",', '        ) : null}

        {paso === 1 ? bloque(
          "Alergias",'),
    @('src\TarjetaSaludPantalla.tsx', 'pasos: el bloque "Condiciones médicas" va en el paso 3', '        )}

        {bloque(
          "Condiciones médicas",', '        ) : null}

        {paso === 2 ? bloque(
          "Condiciones médicas",'),
    @('src\TarjetaSaludPantalla.tsx', 'pasos: el bloque "Medicamentos" va en el paso 4', '        )}

        {bloque(
          "Medicamentos",', '        ) : null}

        {paso === 3 ? bloque(
          "Medicamentos",'),
    @('src\TarjetaSaludPantalla.tsx', 'pasos: el bloque "Cobertura de salud" va en el paso 5', '        )}

        {bloque(
          "Cobertura de salud",', '        ) : null}

        {paso === 4 ? bloque(
          "Cobertura de salud",'),
    @('src\TarjetaSaludPantalla.tsx', 'pasos: el bloque "Médico de cabecera" va en el paso 5', '        )}

        {bloque(
          "Médico de cabecera",', '        ) : null}

        {paso === 4 ? bloque(
          "Médico de cabecera",'),
    @('src\TarjetaSaludPantalla.tsx', 'pasos: el bloque "Avisar a (contactos de emergencia)" va en el paso 6', '        )}

        {bloque(
          "Avisar a (contactos de emergencia)",', '        ) : null}

        {paso === 5 ? bloque(
          "Avisar a (contactos de emergencia)",'),
    @('src\TarjetaSaludPantalla.tsx', 'pasos: el bloque "Otros datos" va en el paso 7', '        )}

        {bloque(
          "Otros datos",', '        ) : null}

        {paso === 6 ? bloque(
          "Otros datos",'),
    @('src\TarjetaSaludPantalla.tsx', 'pasos: pantalla Revisar y botones Siguiente / Omitir / Atras / Guardar', '        )}

        <View style={{ gap: 10, marginTop: 6 }}>
          {boton(ocupado ? "Guardando…" : "Guardar", () => void guardar(), { principal: true, deshabilitado: ocupado })}
        </View>
      </View>
    );
  }
', '        ) : null}

        {paso === ULTIMO ? revisar() : null}

        {navegacion}
      </View>
    );
  }
'),
    @('src\TarjetaSaludPantalla.tsx', 'pasos: la lista vuelve arriba al cambiar de paso', '<ScrollView contentContainerStyle={{ padding: 16, paddingBottom: 40 }} keyboardShouldPersistTaps="handled">', '<ScrollView key={modo === "editar" ? `paso-${paso}` : "ver"} contentContainerStyle={{ padding: 16, paddingBottom: 40 }} keyboardShouldPersistTaps="handled">'),
    @('src\TarjetaSaludPantalla.tsx', 'pasos: el atras de Android vuelve al paso anterior', '<Modal animationType="slide" onRequestClose={() => (modo === "editar" ? void cancelarEdicion() : onCerrar())} transparent={false} visible={visible}>', '<Modal animationType="slide" onRequestClose={() => (modo === "editar" ? (paso > 0 ? irAPaso(paso - 1) : void cancelarEdicion()) : onCerrar())} transparent={false} visible={visible}>')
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
    if (Test-Path ($ruta + ".bak-24dic2026-pasos")) { Mal ("Ya existe " + $t + ".bak-24dic2026-pasos. No toco nada."); foreach ($x in $descargas) { $y = (Join-Path $raiz $x[1]) + ".descarga"; if (Test-Path $y) { Remove-Item -LiteralPath $y -Force } }; return }
}
$respaldados = @()
foreach ($t in $tocados) {
    $ruta = Join-Path $raiz $t
    if (Test-Path $ruta) { Copy-Item -LiteralPath $ruta -Destination ($ruta + ".bak-24dic2026-pasos"); $respaldados += $t }
}
Ok ("Respaldos creados (.bak-24dic2026-pasos): " + ($respaldados -join ", "))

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
        if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-24dic2026-pasos") -Destination $ruta -Force }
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
    foreach ($t in $tocados) { $ruta = Join-Path $raiz $t; if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-24dic2026-pasos") -Destination $ruta -Force } }
    Mal "Restaurado. Mandame esta pantalla."
    return
}
Write-Host ""
Ok "LISTO: la app compila bien. La tarjeta de salud se completa en pasos cortos con Omitir y una pantalla final para revisar antes de guardar (sale en la PROXIMA build, Android e iPhone)."
Write-Host ""
