# aplicar-pastillas-app.ps1 - App (PROXIMA build, Android e iPhone): sexto cambio de la tarjeta de salud: forma, color y dosis de cada medicamento (solo en el telefono).
# Baja src\Pastilla.tsx (huella verificada). Cambia archivos de src\ (respaldo .bak-24dic2026-pastillas en cada uno). Va en la carpeta de la APP. Si una frase no coincide, no toca nada.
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
if (-not (Test-Path (Join-Path $raiz "src\FamiliaPantalla.tsx"))) { Mal "No encuentro src\FamiliaPantalla.tsx en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "src\FamiliaPantalla.tsx")).texto 'const { mapa: pastillas, recargar: recargarPastillas } = usePastillas();') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
if ((Contar (Leer (Join-Path $raiz "src\FamiliaPantalla.tsx")).texto 'function TarjetaRemedios') -eq 0) { Mal "No encuentro el modulo Medicamentos (TarjetaRemedios) en este archivo. No toco nada."; return }
$cambios = @(
    @('src\FamiliaPantalla.tsx', 'pastillas: importar el modulo nuevo', 'const DIAS_REMEDIO = ["dom", "lun", "mar", "mié", "jue", "vie", "sáb"];
', '// Forma, color y dosis de cada medicamento: se guardan solo en este telefono (src\Pastilla.tsx).
import { COLORES_PASTILLA, FORMAS_PASTILLA, guardarPastilla, hayPastilla, Pastilla, quitarPastilla, usePastillas, type ColorPastilla, type FormaPastilla } from "./Pastilla";
const DIAS_REMEDIO = ["dom", "lun", "mar", "mié", "jue", "vie", "sáb"];
'),
    @('src\FamiliaPantalla.tsx', 'pastillas: el borrador lleva forma, color y dosis', 'type BorradorRemedio = { id: string | null; nombre: string; horas: string[]; frecuencia: FrecuenciaRemedio; dias: number[]; diaMes: number; hora: string };
', 'type BorradorRemedio = { id: string | null; nombre: string; horas: string[]; frecuencia: FrecuenciaRemedio; dias: number[]; diaMes: number; hora: string; forma: FormaPastilla | null; color: ColorPastilla | null; dosis: string };
'),
    @('src\FamiliaPantalla.tsx', 'pastillas: lo guardado en el telefono', 'function TarjetaRemedios({ P, enrollment, botones }: { P: Paleta; enrollment: NativeEnrollment; botones: { primario: StyleProp<ViewStyle>; primarioTexto: StyleProp<TextStyle>; ayuda: StyleProp<TextStyle> } }) {
  const sp = estilosPermisos(P);
', 'function TarjetaRemedios({ P, enrollment, botones }: { P: Paleta; enrollment: NativeEnrollment; botones: { primario: StyleProp<ViewStyle>; primarioTexto: StyleProp<TextStyle>; ayuda: StyleProp<TextStyle> } }) {
  const sp = estilosPermisos(P);
  const { mapa: pastillas, recargar: recargarPastillas } = usePastillas();
'),
    @('src\FamiliaPantalla.tsx', 'pastillas: nuevo medicamento', 'setBorrador({ id: null, nombre: "", horas: [], frecuencia: "diaria", dias: TODOS_LOS_DIAS, diaMes: 1, hora: "08:00" });', 'setBorrador({ id: null, nombre: "", horas: [], frecuencia: "diaria", dias: TODOS_LOS_DIAS, diaMes: 1, hora: "08:00", forma: null, color: null, dosis: "" });'),
    @('src\FamiliaPantalla.tsx', 'pastillas: editar', 'setBorrador({ id: it.id, nombre: it.nombre, horas: it.horas, frecuencia: frecuenciaDe(it), dias: it.dias.length ? it.dias : TODOS_LOS_DIAS, diaMes: it.diaMes ?? 1, hora: it.horas[0] ?? "08:00" });', 'setBorrador({ id: it.id, nombre: it.nombre, horas: it.horas, frecuencia: frecuenciaDe(it), dias: it.dias.length ? it.dias : TODOS_LOS_DIAS, diaMes: it.diaMes ?? 1, hora: it.horas[0] ?? "08:00", forma: pastillas[it.id]?.forma ?? null, color: pastillas[it.id]?.color ?? null, dosis: pastillas[it.id]?.dosis ?? "" });'),
    @('src\FamiliaPantalla.tsx', 'pastillas: agregar otro con este horario', 'setBorrador({ id: null, nombre: "", horas: it.horas, frecuencia: frecuenciaDe(it), dias: it.dias.length ? it.dias : TODOS_LOS_DIAS, diaMes: it.diaMes ?? 1, hora: it.horas[0] ?? "08:00" });', 'setBorrador({ id: null, nombre: "", horas: it.horas, frecuencia: frecuenciaDe(it), dias: it.dias.length ? it.dias : TODOS_LOS_DIAS, diaMes: it.diaMes ?? 1, hora: it.horas[0] ?? "08:00", forma: null, color: null, dosis: "" });'),
    @('src\FamiliaPantalla.tsx', 'pastillas: guardar en el telefono', '    void correr("guardar", async () => {
      await saveRemedio(enrollment, datos);
      setBorrador(null);
    });
', '    const idPrevio = borrador.id;
    const idsAntes = actual.items.map((x) => x.id);
    const aspecto = { forma: borrador.forma, color: borrador.color, dosis: borrador.dosis.trim() };
    void correr("guardar", async () => {
      await saveRemedio(enrollment, datos);
      // La forma, el color y la dosis quedan solo en este telefono, con el id del medicamento (si es nuevo, se busca el id que le dio el servidor).
      // Si esto falla, el medicamento ya esta guardado: no se muestra error para que no lo carguen dos veces.
      try {
        if (idPrevio || aspecto.forma || aspecto.color || aspecto.dosis) {
          let idPastilla: string | null = idPrevio;
          if (!idPastilla) {
            const despues = await fetchRemedios(enrollment);
            idPastilla = despues.items.find((x) => !idsAntes.includes(x.id) && x.nombre === nombre)?.id ?? null;
          }
          if (idPastilla) await guardarPastilla(idPastilla, aspecto);
          await recargarPastillas();
        }
      } catch {
        // sin forma ni color: el medicamento esta bien igual
      }
      setBorrador(null);
    });
'),
    @('src\FamiliaPantalla.tsx', 'pastillas: borrar', 'onPress: () => void correr(`borrar-${it.id}`, () => deleteRemedio(enrollment, it.id)) },', 'onPress: () =>
          void correr(`borrar-${it.id}`, async () => {
            await deleteRemedio(enrollment, it.id);
            await quitarPastilla(it.id).catch(() => undefined);
            await recargarPastillas();
          }),
      },'),
    @('src\FamiliaPantalla.tsx', 'pastillas: lista Mis medicamentos', '            <View style={sp.fila}>
              <View style={{ flex: 1, minWidth: 0 }}>
                <Text maxFontSizeMultiplier={TOPE_LETRA} style={sp.titulo}>{it.nombre}</Text>
                <Text maxFontSizeMultiplier={TOPE_LETRA} style={sp.detalle}>{`${it.horas.join(" · ")} · ${textoFrecuenciaRemedio(it)}`}</Text>
', '            <View style={sp.fila}>
              <Pastilla forma={pastillas[it.id]?.forma ?? null} color={pastillas[it.id]?.color ?? null} tamano={46} fondo={P.campo} />
              <View style={{ flex: 1, minWidth: 0 }}>
                <Text maxFontSizeMultiplier={TOPE_LETRA} style={sp.titulo}>{it.nombre}</Text>
                <Text maxFontSizeMultiplier={TOPE_LETRA} style={sp.detalle}>{`${pastillas[it.id]?.dosis ? `${pastillas[it.id]?.dosis} · ` : ""}${it.horas.join(" · ")} · ${textoFrecuenciaRemedio(it)}`}</Text>
'),
    @('src\FamiliaPantalla.tsx', 'pastillas: tomas de HOY', '                      <Text maxFontSizeMultiplier={TOPE_LETRA} style={{ color: P.texto, fontSize: 14.5, fontWeight: "800", width: 54 }}>{t === delaHora[0] ? t.hhmm : ""}</Text>
                      <Text maxFontSizeMultiplier={TOPE_LETRA} numberOfLines={1} style={{ color: P.textoClaro, flex: 1, fontSize: 14 }}>{t.nombre}</Text>
', '                      <Text maxFontSizeMultiplier={TOPE_LETRA} style={{ color: P.texto, fontSize: 14.5, fontWeight: "800", width: 54 }}>{t === delaHora[0] ? t.hhmm : ""}</Text>
                      <View style={{ height: 26, width: 26 }}>{hayPastilla(pastillas[t.itemId]) ? <Pastilla forma={pastillas[t.itemId]?.forma ?? null} color={pastillas[t.itemId]?.color ?? null} tamano={26} /> : null}</View>
                      <Text maxFontSizeMultiplier={TOPE_LETRA} numberOfLines={1} style={{ color: P.textoClaro, flex: 1, fontSize: 14 }}>{pastillas[t.itemId]?.dosis ? `${t.nombre} · ${pastillas[t.itemId]?.dosis}` : t.nombre}</Text>
'),
    @('src\FamiliaPantalla.tsx', 'pastillas: formulario (dosis, forma y color)', '            <Text maxFontSizeMultiplier={TOPE_LETRA} style={sp.separador}>HORAS</Text>
', '            <Text maxFontSizeMultiplier={TOPE_LETRA} style={sp.separador}>DOSIS (OPCIONAL)</Text>
            <TextInput
              accessibilityLabel="Dosis del medicamento"
              maxLength={30}
              onChangeText={(texto) => setBorrador({ ...borrador, dosis: texto })}
              placeholder="Por ejemplo: 500 mg"
              placeholderTextColor={P.textoDebil}
              style={{ backgroundColor: P.campo, borderColor: P.borde, borderRadius: 12, borderWidth: 1, color: P.texto, fontSize: 16, paddingHorizontal: 12, paddingVertical: 10 }}
              value={borrador.dosis}
            />
            <Text maxFontSizeMultiplier={TOPE_LETRA} style={sp.separador}>CÓMO ES (OPCIONAL)</Text>
            <Text maxFontSizeMultiplier={TOPE_LETRA} style={sp.nota}>Elegí la forma y el color para reconocerlo rápido. Se guarda solo en este teléfono.</Text>
            <View style={{ flexDirection: "row", flexWrap: "wrap", gap: 8 }}>
              {FORMAS_PASTILLA.map((forma) => {
                const activa = borrador.forma === forma.clave;
                return (
                  <Pressable
                    key={forma.clave}
                    accessibilityLabel={`Forma: ${forma.nombre}`}
                    accessibilityRole="button"
                    accessibilityState={{ selected: activa }}
                    onPress={() => setBorrador({ ...borrador, forma: activa ? null : forma.clave })}
                    style={{ alignItems: "center", backgroundColor: activa ? P.doradoFondo : P.campo, borderColor: activa ? P.doradoBorde : P.borde, borderRadius: 12, borderWidth: activa ? 2 : 1, gap: 2, flexBasis: "22%", flexGrow: 1, paddingHorizontal: 2, paddingVertical: 6 }}
                  >
                    <Pastilla forma={forma.clave} color={borrador.color} tamano={44} />
                    <Text adjustsFontSizeToFit maxFontSizeMultiplier={TOPE_LETRA} minimumFontScale={0.8} numberOfLines={1} style={{ color: activa ? P.doradoTexto : P.textoClaro, fontSize: 12.5, fontWeight: "700", maxWidth: "100%" }}>{forma.nombre}</Text>
                  </Pressable>
                );
              })}
            </View>
            <View style={{ flexDirection: "row", flexWrap: "wrap", gap: 8 }}>
              {COLORES_PASTILLA.map((tono) => {
                const activo = borrador.color === tono.clave;
                return (
                  <Pressable
                    key={tono.clave}
                    accessibilityLabel={`Color: ${tono.nombre}`}
                    accessibilityRole="button"
                    accessibilityState={{ selected: activo }}
                    onPress={() => setBorrador({ ...borrador, color: activo ? null : tono.clave })}
                    style={{ alignItems: "center", borderColor: activo ? P.doradoBorde : "transparent", borderRadius: 14, borderWidth: 3, flexBasis: "22%", flexGrow: 1, height: 52, justifyContent: "center" }}
                  >
                    <View style={{ backgroundColor: tono.relleno, borderColor: tono.borde, borderRadius: 18, borderWidth: 1.5, height: 36, width: 36 }} />
                  </Pressable>
                );
              })}
            </View>
            <Text maxFontSizeMultiplier={TOPE_LETRA} style={sp.separador}>HORAS</Text>
')
)
$descargas = @(
    ,@('https://raw.githubusercontent.com/bickluciano-boop/Murray/bd405fe7a08dd364de3fb2c71e4a015a876760bf/scripts/app/archivos/Pastilla.tsx', 'src\Pastilla.tsx', '82a7d7531367a7e12d7818aa6f8068a88980d8f1c620c918a42252dee053b09f')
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
    if (Test-Path ($ruta + ".bak-24dic2026-pastillas")) { Mal ("Ya existe " + $t + ".bak-24dic2026-pastillas. No toco nada."); foreach ($x in $descargas) { $y = (Join-Path $raiz $x[1]) + ".descarga"; if (Test-Path $y) { Remove-Item -LiteralPath $y -Force } }; return }
}
$respaldados = @()
foreach ($t in $tocados) {
    $ruta = Join-Path $raiz $t
    if (Test-Path $ruta) { Copy-Item -LiteralPath $ruta -Destination ($ruta + ".bak-24dic2026-pastillas"); $respaldados += $t }
}
Ok ("Respaldos creados (.bak-24dic2026-pastillas): " + ($respaldados -join ", "))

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
        if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-24dic2026-pastillas") -Destination $ruta -Force }
        elseif (Test-Path $ruta) { Remove-Item -LiteralPath $ruta -Force }
    }
    foreach ($t in $respaldados) { Remove-Item -LiteralPath ((Join-Path $raiz $t) + ".bak-24dic2026-pastillas") -Force -ErrorAction SilentlyContinue }
Mal "Restaurado. Mandame esta pantalla."
    return
}
Write-Host ""
Ok "Archivos listos. Reviso que la app compile (puede tardar un minuto)..."
& npx.cmd tsc --noEmit
if ($LASTEXITCODE -ne 0) {
    Mal "La revision de tipos encontro errores (arriba). Dejo todo como estaba."
    foreach ($t in $tocados) { $ruta = Join-Path $raiz $t; if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-24dic2026-pastillas") -Destination $ruta -Force } elseif (Test-Path $ruta) { Remove-Item -LiteralPath $ruta -Force } }
    foreach ($t in $respaldados) { Remove-Item -LiteralPath ((Join-Path $raiz $t) + ".bak-24dic2026-pastillas") -Force -ErrorAction SilentlyContinue }
Mal "Restaurado. Mandame esta pantalla."
    return
}
Write-Host ""
Ok "LISTO: la app compila bien. En Medicamentos cada uno puede tener forma, color y dosis (se guardan solo en este telefono). Sale en la PROXIMA build, Android e iPhone."
Write-Host ""
