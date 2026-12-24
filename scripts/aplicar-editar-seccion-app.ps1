# aplicar-editar-seccion-app.ps1 - App (PROXIMA build, Android e iPhone): tarjeta de salud, cuarto cambio: boton Editar en cada seccion de la tarjeta cargada (abre solo esa parte, con un unico Guardar).
# Cambia archivos de src\ (respaldo .bak-24dic2026-editar en cada uno). Va en la carpeta de la APP. Si una frase no coincide, no toca nada.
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
if ((Contar (Leer (Join-Path $raiz "src\TarjetaSaludPantalla.tsx")).texto 'const [soloUno, setSoloUno] = useState(false);') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
if ((Contar (Leer (Join-Path $raiz "src\TarjetaSaludPantalla.tsx")).texto 'const [paso, setPaso] = useState(0);') -eq 0) { Mal "Falta aplicar primero aplicar-pasos-cortos-app.ps1. No toco nada."; return }
$cambios = @(
    @('src\TarjetaSaludPantalla.tsx', 'editar: estado de edicion de una sola seccion', '  const [paso, setPaso] = useState(0);
', '  const [paso, setPaso] = useState(0);
  // Cuando se edita UNA sola seccion desde la tarjeta (el boton Editar de cada bloque) se muestra solo ese paso, con Guardar y sin Siguiente ni Atras.
  const [soloUno, setSoloUno] = useState(false);
'),
    @('src\TarjetaSaludPantalla.tsx', 'editar: empezar edicion reinicia y funcion editarSeccion', '    setPaso(0);
    setModo("editar");
  }
', '    setPaso(0);
    setSoloUno(false);
    setModo("editar");
  }

  // Boton Editar de cada seccion de la tarjeta: abre el formulario directo en ese paso (y solo ese).
  function editarSeccion(destino: number) {
    empezarEdicion();
    setPaso(destino);
    setSoloUno(true);
  }
'),
    @('src\TarjetaSaludPantalla.tsx', 'editar: el bloque acepta un boton Editar (parametro)', '  const bloque = (titulo: string, hijos: ReactNode, resaltado = false) => (
', '  const bloque = (titulo: string, hijos: ReactNode, resaltado = false, alEditar?: () => void) => (
'),
    @('src\TarjetaSaludPantalla.tsx', 'editar: el titulo del bloque muestra el boton Editar', '      <Text accessibilityRole="header" style={{ color: resaltado ? c.peligro : c.dorado, fontSize: 12.5, fontWeight: "900", letterSpacing: 1, textTransform: "uppercase" }}>
        {titulo}
      </Text>
      {hijos}
', '      {alEditar ? (
        <View style={{ alignItems: "center", flexDirection: "row", gap: 8, justifyContent: "space-between" }}>
          <Text accessibilityRole="header" style={{ color: resaltado ? c.peligro : c.dorado, flex: 1, fontSize: 12.5, fontWeight: "900", letterSpacing: 1, textTransform: "uppercase" }}>
            {titulo}
          </Text>
          <Pressable accessibilityLabel={`Editar ${titulo}`} accessibilityRole="button" onPress={alEditar} style={{ justifyContent: "center", minHeight: 40, paddingHorizontal: 6 }}>
            <Text style={{ color: resaltado ? c.peligro : c.dorado, fontSize: 14.5, fontWeight: "800" }}>Editar</Text>
          </Pressable>
        </View>
      ) : (
        <Text accessibilityRole="header" style={{ color: resaltado ? c.peligro : c.dorado, fontSize: 12.5, fontWeight: "900", letterSpacing: 1, textTransform: "uppercase" }}>
          {titulo}
        </Text>
      )}
      {hijos}
'),
    @('src\TarjetaSaludPantalla.tsx', 'editar: caja de sangre se puede tocar (abre)', '          <View
            accessibilityLabel={sangre ? `Grupo sanguíneo ${sangre}` : "Grupo sanguíneo sin cargar"}
            style={{ alignItems: "center", backgroundColor: sangre ? c.sangre : c.borde, borderRadius: 18, justifyContent: "center", minWidth: 92, paddingHorizontal: 10, paddingVertical: 14 }}
          >
', '          <Pressable
            accessibilityLabel={sangre ? `Grupo sanguíneo ${sangre}. Tocá para editar` : "Grupo sanguíneo sin cargar. Tocá para editar"}
            accessibilityRole="button"
            onPress={() => editarSeccion(1)}
            style={{ alignItems: "center", backgroundColor: sangre ? c.sangre : c.borde, borderRadius: 18, justifyContent: "center", minWidth: 92, paddingHorizontal: 10, paddingVertical: 14 }}
          >
'),
    @('src\TarjetaSaludPantalla.tsx', 'editar: caja de sangre se puede tocar (cierra y dice Editar)', '            <Text style={{ color: sangre ? "#FFFFFF" : c.tenue, fontSize: 11.5, fontWeight: "800" }}>SANGRE</Text>
          </View>
', '            <Text style={{ color: sangre ? "#FFFFFF" : c.tenue, fontSize: 11.5, fontWeight: "800" }}>SANGRE</Text>
            <Text style={{ color: sangre ? "#FFFFFF" : c.tenue, fontSize: 11.5, fontWeight: "800", textDecorationLine: "underline" }}>Editar</Text>
          </Pressable>
'),
    @('src\TarjetaSaludPantalla.tsx', 'editar: Editar datos personales bajo el nombre', '            {t.documento ? <Text style={{ color: c.suave, fontSize: 15.5 }}>DNI {t.documento}</Text> : null}
          </View>
', '            {t.documento ? <Text style={{ color: c.suave, fontSize: 15.5 }}>DNI {t.documento}</Text> : null}
            <Pressable accessibilityLabel="Editar datos personales" accessibilityRole="button" onPress={() => editarSeccion(0)} style={{ alignSelf: "flex-start", justifyContent: "center", minHeight: 40 }}>
              <Text style={{ color: c.dorado, fontSize: 14.5, fontWeight: "800" }}>Editar datos personales</Text>
            </Pressable>
          </View>
'),
    @('src\TarjetaSaludPantalla.tsx', 'editar: Alergias', '{t.alergias}</Text>, true) : null}', '{t.alergias}</Text>, true, () => editarSeccion(1)) : null}'),
    @('src\TarjetaSaludPantalla.tsx', 'editar: Condiciones medicas', '{t.condiciones}</Text>) : null}', '{t.condiciones}</Text>, false, () => editarSeccion(2)) : null}'),
    @('src\TarjetaSaludPantalla.tsx', 'editar: Medicamentos', 'Sin conexión: lista guardada el {fechaLarga(meds.copiadaEn)}.</Text>
            ) : null}
          </>,
        )}
', 'Sin conexión: lista guardada el {fechaLarga(meds.copiadaEn)}.</Text>
            ) : null}
          </>,
          false,
          () => editarSeccion(3),
        )}
'),
    @('src\TarjetaSaludPantalla.tsx', 'editar: Cobertura de salud', '                    {miniatura(t.credencialDorso, "Credencial, dorso")}
                  </View>
                ) : null}
              </>,
            )
          : null}
', '                    {miniatura(t.credencialDorso, "Credencial, dorso")}
                  </View>
                ) : null}
              </>,
              false,
              () => editarSeccion(4),
            )
          : null}
'),
    @('src\TarjetaSaludPantalla.tsx', 'editar: Medico de cabecera', '                {t.telefonoMedico ? boton("Llamar al médico", () => llamar(t.telefonoMedico)) : null}
              </>,
            )
          : null}
', '                {t.telefonoMedico ? boton("Llamar al médico", () => llamar(t.telefonoMedico)) : null}
              </>,
              false,
              () => editarSeccion(4),
            )
          : null}
'),
    @('src\TarjetaSaludPantalla.tsx', 'editar: Avisar a (contactos)', '                        {boton(`Llamar a ${x.nombre || "este contacto"}`, () => llamar(x.telefono))}
                      </View>
                    ) : null}
                  </View>
                ))}
              </>,
            )
          : null}
', '                        {boton(`Llamar a ${x.nombre || "este contacto"}`, () => llamar(x.telefono))}
                      </View>
                    ) : null}
                  </View>
                ))}
              </>,
              false,
              () => editarSeccion(5),
            )
          : null}
'),
    @('src\TarjetaSaludPantalla.tsx', 'editar: Otros datos', '                {dato("Instrucciones importantes", t.instrucciones)}
              </>,
            )
          : null}
', '                {dato("Instrucciones importantes", t.instrucciones)}
              </>,
              false,
              () => editarSeccion(6),
            )
          : null}
'),
    @('src\TarjetaSaludPantalla.tsx', 'editar: indicador de una sola seccion', '    const indicador = (
', '    const indicador = soloUno ? (
      <View style={{ marginBottom: 12 }}>
        <Text style={{ color: c.suave, fontSize: 13.5, fontWeight: "800" }}>{`Editar · ${NOMBRES_PASOS[paso]}`}</Text>
      </View>
    ) : (
'),
    @('src\TarjetaSaludPantalla.tsx', 'editar: una sola seccion solo tiene Guardar', '    const navegacion =
      paso < ULTIMO ? (
', '    const navegacion =
      soloUno ? (
        <View style={{ gap: 10, marginTop: 6 }}>
          {boton(ocupado ? "Guardando…" : "Guardar", () => void guardar(), { principal: true, deshabilitado: ocupado })}
        </View>
      ) : paso < ULTIMO ? (
'),
    @('src\TarjetaSaludPantalla.tsx', 'editar: el atras de Android cancela si es una sola seccion', '(paso > 0 ? irAPaso(paso - 1) : void cancelarEdicion())', '(paso > 0 && !soloUno ? irAPaso(paso - 1) : void cancelarEdicion())')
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
    if (Test-Path ($ruta + ".bak-24dic2026-editar")) { Mal ("Ya existe " + $t + ".bak-24dic2026-editar. No toco nada."); foreach ($x in $descargas) { $y = (Join-Path $raiz $x[1]) + ".descarga"; if (Test-Path $y) { Remove-Item -LiteralPath $y -Force } }; return }
}
$respaldados = @()
foreach ($t in $tocados) {
    $ruta = Join-Path $raiz $t
    if (Test-Path $ruta) { Copy-Item -LiteralPath $ruta -Destination ($ruta + ".bak-24dic2026-editar"); $respaldados += $t }
}
Ok ("Respaldos creados (.bak-24dic2026-editar): " + ($respaldados -join ", "))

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
        if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-24dic2026-editar") -Destination $ruta -Force }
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
    foreach ($t in $tocados) { $ruta = Join-Path $raiz $t; if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-24dic2026-editar") -Destination $ruta -Force } }
    Mal "Restaurado. Mandame esta pantalla."
    return
}
Write-Host ""
Ok "LISTO: la app compila bien. Con la tarjeta de salud cargada, cada seccion tiene su boton Editar y abre solo esa parte con un unico Guardar (sale en la PROXIMA build, Android e iPhone)."
Write-Host ""
