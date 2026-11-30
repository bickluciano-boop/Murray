# aplicar-ajustes-grilla-app.ps1 - App (PROXIMA build, Android e iPhone). Luciano (30/11/2026): Ajustes > Configuracion como GRILLA de cuadraditos de a tres con su icono (Salud, Reloj, Familia / Claves y seguridad, Fotos de intrusos, Modo perdido / Preferencias y apariencia, Diagnostico, Actualizar).
# "Permisos de Android" queda en una franja angosta arriba; "Verificar mi identidad" pasa a Perfil. Agrega src\GrillaAjustes.tsx, reemplaza src\RelojCaidasAviso.tsx (el contenido del reloj se puede mostrar debajo del cuadradito) y toca App.tsx, src\GruposConfiguracion.tsx y src\indiceBusqueda.ts.
# NO cambia ninguna funcion ni el mapa ni el Inicio. Requiere los cambios de pantallas anteriores (Diagnostico) y el video del reloj. Respaldo .bak-ajustes. Va en la carpeta de la APP (la que tiene app.json). Si la revision de tipos falla, deja todo como estaba.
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
foreach ($f in @("App.tsx", "src\GruposConfiguracion.tsx", "src\indiceBusqueda.ts", "src\RelojCaidasAviso.tsx", "src\TarjetaSaludPantalla.tsx", "src\aperturasAjustes.ts")) { if (-not (Test-Path (Join-Path $raiz $f))) { Mal ("No encuentro " + $f + " en esta carpeta."); return } }
if ((Contar (Leer (Join-Path $raiz "src\GruposConfiguracion.tsx")).texto 'export function TarjetaIdentidadPerfil') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
if ((Contar (Leer (Join-Path $raiz "src\GruposConfiguracion.tsx")).texto 'diagnostico: { titulo:') -eq 0) { Mal "Falta aplicar primero aplicar-pantallas-diagnostico-app.ps1."; return }
$cambios = @(
    @('App.tsx', 'ajustes: la lista de imports de GruposConfiguracion pasa de TarjetasConfiguracion a TarjetaIdentidadPerfil', 'TarjetaTelefono, TarjetasConfiguracion, useSeVe,', 'TarjetaIdentidadPerfil, TarjetaTelefono, useSeVe,'),
    @('App.tsx', 'ajustes: import de la grilla en lugar de la entrada de Salud', 'import { TarjetaSaludAjustes } from "./src/TarjetaSaludEntrada";', 'import { GrillaAjustes } from "./src/GrillaAjustes";'),
    @('App.tsx', 'ajustes: TarjetaPermisos ya no se usa (queda la franja angosta)', 'import { TarjetaPermisos } from "./src/TarjetaPermisos";', '// TarjetaPermisos ya no se usa en Ajustes (ahora es la franja angosta BandaPermisos compacta); el archivo sigue en src.'),
    @('App.tsx', 'ajustes: Configuracion = franja angosta de permisos + grilla de cuadraditos', '<TarjetaPermisos
                paleta={P}
                android={Platform.OS === "android"}
                permisosEnOrden={permisosEnOrden}
                permisosTotal={4}
                onPress={() => elegirGrupo("permisos")}
              />
              <TarjetaSaludAjustes paleta={P} />
              <TarjetasConfiguracion
                paleta={P}
                android={Platform.OS === "android"}
                intentos={evidenceAttempts.length}
                pendientes={pendingCount}
                cercania={draft.proximityMode === true}
                radioMetros={draft.proximityRadiusMeters ?? 10}
                conexion={remoteState}
                onElegir={elegirGrupo}
              />', '<BandaPermisos
                paleta={P}
                android={Platform.OS === "android"}
                permisosEnOrden={permisosEnOrden}
                permisosTotal={4}
                compacta
                onPress={() => elegirGrupo("permisos")}
              />
              <GrillaAjustes paleta={P} android={Platform.OS === "android"} onElegir={elegirGrupo} />'),
    @('App.tsx', 'perfil: la tarjeta Verificar mi identidad va en Perfil', '{enGrupo(grupoActual, "perfil") ? <FotoPerfil noche={temaActivo === "oscuro"} paleta={P} /> : null}', '{enGrupo(grupoActual, "perfil") ? <FotoPerfil noche={temaActivo === "oscuro"} paleta={P} /> : null}
          {grupoActual === "perfil" ? <TarjetaIdentidadPerfil paleta={P} onPress={() => elegirGrupo("identidad")} /> : null}'),
    @('App.tsx', 'perfil: al terminar de verificar la identidad se vuelve a Perfil', 'onListo={() => elegirGrupo("configuracion")}
              paleta={P}
              permitirOmitir={false}', 'onListo={() => elegirGrupo("perfil")}
              paleta={P}
              permitirOmitir={false}'),
    @('App.tsx', 'perfil: "Atras" de Verificar mi identidad vuelve a Perfil', 'onVolver={grupoActual === "perfil" ? undefined : () => elegirGrupo("configuracion")}', 'onVolver={grupoActual === "perfil" ? undefined : () => elegirGrupo(grupoActual === "identidad" ? "perfil" : "configuracion")}'),
    @('App.tsx', 'perfil: la barra de abajo marca Perfil mientras se verifica la identidad', 'grupoActual === "perfil" ? "perfil" : "configuracion";', 'grupoActual === "perfil" || grupoActual === "identidad" ? "perfil" : "configuracion";'),
    @('src\GruposConfiguracion.tsx', 'ajustes: la franja de permisos puede ser compacta (tipo)', 'soloSiFalta?: boolean;', 'soloSiFalta?: boolean;
  /** Más baja y angosta (Configuración, 30/11/2026). */
  compacta?: boolean;'),
    @('src\GruposConfiguracion.tsx', 'ajustes: la franja de permisos puede ser compacta (parametro)', 'soloSiFalta = false, onPress }: BandaProps) {', 'soloSiFalta = false, compacta = false, onPress }: BandaProps) {'),
    @('src\GruposConfiguracion.tsx', 'ajustes: la franja de permisos puede ser compacta (estilo)', 'style={[s.banda, { backgroundColor: colores.fondo, borderColor: colores.borde }]}', 'style={[s.banda, compacta && s.bandaCompacta, { backgroundColor: colores.fondo, borderColor: colores.borde }]}'),
    @('src\GruposConfiguracion.tsx', 'ajustes: estilo de la franja compacta', 'bandaTexto: { fontSize: 15, fontWeight: "700", textAlign: "center" },', 'bandaTexto: { fontSize: 15, fontWeight: "700", textAlign: "center" },
    bandaCompacta: { marginBottom: 10, minHeight: 38, paddingVertical: 7 },'),
    @('src\GruposConfiguracion.tsx', 'ajustes: la franja compacta dice menos (completa)', '`Permisos de Android: ${permisosEnOrden}/${permisosTotal} OK ✓ · ver detalle ›`', 'compacta ? `Permisos de Android: ${permisosEnOrden}/${permisosTotal} OK ✓ ›` : `Permisos de Android: ${permisosEnOrden}/${permisosTotal} OK ✓ · ver detalle ›`'),
    @('src\GruposConfiguracion.tsx', 'ajustes: la franja compacta dice menos (faltan permisos)', '`Permisos de Android: ${permisosEnOrden}/${permisosTotal} · arreglar ›`', 'compacta ? `Permisos de Android: ${permisosEnOrden}/${permisosTotal} · arreglar ›` : `Permisos de Android: ${permisosEnOrden}/${permisosTotal} · arreglar ›`'),
    @('src\GruposConfiguracion.tsx', 'perfil: componente de la tarjeta Verificar mi identidad', 'type BandaProps = {', 'type IdentidadPerfilProps = { paleta: Paleta; onPress: () => void };

/** Perfil: la entrada a "Verificar mi identidad" (antes estaba entre las tarjetas de Configuración). */
export function TarjetaIdentidadPerfil({ paleta: P, onPress }: IdentidadPerfilProps) {
  const s = estilos(P);
  return (
    <Pressable accessibilityRole="button" accessibilityLabel="Verificar mi identidad. Confirma que eres tú con tu DNI y una selfie" onPress={onPress} style={[s.celdaAncha, { marginBottom: 12 }]}>
      <Image source={ICONOS.identidad} style={s.iconoAncho} resizeMode="contain" />
      <View style={s.celdaAnchaTextos}>
        <Text style={s.celdaAnchaTitulo}>Verificar mi identidad</Text>
        <Text style={s.celdaDetalleIzq}>Confirma que eres tú con tu DNI y una selfie</Text>
      </View>
      <Text style={s.celdaFlecha}>{"\u203a"}</Text>
    </Pressable>
  );
}

type BandaProps = {'),
    @('src\indiceBusqueda.ts', 'ajustes: el buscador dice "Esta en: Perfil" para la identidad y nombra Actualizar', 'familia: "Familia y amigos",', 'familia: "Familia y amigos",
  identidad: "Perfil",
  actualizacion: "Actualizar Ojo Guard",')
)
$descargas = @(
    @('https://raw.githubusercontent.com/bickluciano-boop/Murray/e61e416d301199f5c0e53d0906c4d000e964b6eb/scripts/app/src/GrillaAjustes.tsx', 'src\GrillaAjustes.tsx', '63b765ba60b5ce4b77ce7b5577748cb9d06c96aecccd70a77e9334a1aa70162d'),
    @('https://raw.githubusercontent.com/bickluciano-boop/Murray/e61e416d301199f5c0e53d0906c4d000e964b6eb/scripts/app/src/RelojCaidasAviso.tsx', 'src\RelojCaidasAviso.tsx', '0b89861edde4b6d60c5662a13906781b12217b2ad6ee61a8e0c2e7be476d0c86')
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
    if (Test-Path ($ruta + ".bak-ajustes")) { Mal ("Ya existe " + $t + ".bak-ajustes. No toco nada."); foreach ($x in $descargas) { $y = (Join-Path $raiz $x[1]) + ".descarga"; if (Test-Path $y) { Remove-Item -LiteralPath $y -Force } }; return }
}
$respaldados = @()
foreach ($t in $tocados) {
    $ruta = Join-Path $raiz $t
    if (Test-Path $ruta) { Copy-Item -LiteralPath $ruta -Destination ($ruta + ".bak-ajustes"); $respaldados += $t }
}
Ok ("Respaldos creados (.bak-ajustes): " + ($respaldados -join ", "))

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
        if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-ajustes") -Destination $ruta -Force }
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
    foreach ($t in $tocados) { $ruta = Join-Path $raiz $t; if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-ajustes") -Destination $ruta -Force } }
    Mal "Restaurado. Mandame esta pantalla."
    return
}
Write-Host ""
Ok "LISTO: la app compila bien. Ajustes ahora es una grilla de cuadraditos y Verificar mi identidad esta en Perfil (sale en la PROXIMA build, Android e iPhone)."
Write-Host ""
