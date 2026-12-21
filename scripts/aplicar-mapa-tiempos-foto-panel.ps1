# aplicar-mapa-tiempos-foto-panel.ps1 - Ojo Guard MS: dos arreglos del mapa (panel, sin build de la app).
#  1) Tiempos: la tarjeta del mapa en la app dice "activo hace 4 min · ubicacion hace 6 h" cuando el equipo dio senal de vida mucho despues de su ultima ubicacion (antes decia solo "activo hace 4 min" y la distancia y la precision parecian de ahora).
#  2) Foto y audio pedidos a otra persona de la familia: el mapa esperaba solo 3 minutos y el iPhone la saca cuando abren Ojo Guard. Ahora se espera hasta 1 hora, se recuerda el pedido aunque se cierre el mapa, se retoma al abrirlo y la foto queda en la tarjeta de esa persona.
# Cambia SOLO src\panel-mapa.txt (respaldo .bak-21dic2026-tiemposfoto). Va en la carpeta del PANEL (la que tiene wrangler.toml). Antes de tocar nada comprueba que el archivo es la version probada; despues comprueba la sintaxis con node y la huella final. Al final publica el panel solo; no hace falta build.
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

function ShaTexto([string]$t) {
    $bytes = [System.Text.Encoding]::UTF8.GetBytes(($t -replace "`r`n", "`n"))
    $hash = [System.Security.Cryptography.SHA256]::Create().ComputeHash($bytes)
    return (($hash | ForEach-Object { $_.ToString("x2") }) -join "")
}
$huellaBase = "f2514826eef5acec850c48a4a15c350afc19be79776302b0840cfdd65ff07e5a"
$huellaFinal = "9f37c7ac2b701ed8c70f26706dcf20db986cb68a2c922117b012bb22e21e3f22"

if (-not (Test-Path (Join-Path $raiz "wrangler.toml"))) { Mal "Abri PowerShell en la carpeta del PANEL (la que tiene wrangler.toml), no la de la app."; return }
Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "src\panel-mapa.txt"))) { Mal "No encuentro src\panel-mapa.txt en esta carpeta."; return }
$mapaTexto = (Leer (Join-Path $raiz "src\panel-mapa.txt")).texto
if ((Contar $mapaTexto 'function vigilarFoto(') -ne 0) { Avi "Esto ya estaba aplicado. No toco nada."; return }
if ((Contar $mapaTexto 'function htmlEvidenciaApp(') -ne 1) { Mal "El mapa de esta carpeta no tiene la parte de evidencia de la app. No toco nada. Mandame esta pantalla."; return }
if ((ShaTexto $mapaTexto) -ne $huellaBase) { Mal ("El mapa de esta carpeta no es la version que probe (largo " + $mapaTexto.Length + "). No toco nada. Mandame esta pantalla."); return }
Ok "El mapa es la version que probe"
$cambios = @(
    @('src\panel-mapa.txt', 'tarjeta de la app: dice cuando es la ubicacion si es vieja', '${esc(textoHace(e, true))}${e.bateria === null ? "" : ` · ${Math.round(e.bateria)} %`}${lejos !== null', '${esc(textoHace(e))}${e.bateria === null ? "" : ` · ${Math.round(e.bateria)} %`}${lejos !== null'),
    @('src\panel-mapa.txt', 'funciones nuevas: recordar y vigilar el pedido de foto', '  } catch { /* navegación privada: la foto nueva aparece al recargar */ }
}
', '  } catch { /* navegación privada: la foto nueva aparece al recargar */ }
}

// Foto y audio que pediste a otra persona de tu familia. Puede tardar: en iPhone se saca recién cuando la persona abre Ojo Guard.
// El pedido se recuerda (en este teléfono o navegador) y se espera hasta una hora aunque se cierre el mapa o la tarjeta; al abrir el mapa se retoma.
// La foto la ve solo quien la pidió (también le llega por mail).
const FOTO_PEDIDA = "ojo_ms_fotos_pedidas";
const VALE_PEDIDO_MS = 60 * 60_000;
const VALE_FOTO_LISTA_MS = 7 * 24 * 3600_000;
function pedidosDeFoto() {
  try { return JSON.parse(localStorage.getItem(FOTO_PEDIDA) || "{}") || {}; } catch { return {}; }
}
function guardarPedidoDeFoto(equipoId, datos) {
  try {
    const todos = pedidosDeFoto();
    if (datos) todos[equipoId] = datos; else delete todos[equipoId];
    localStorage.setItem(FOTO_PEDIDA, JSON.stringify(todos));
  } catch { /* navegación privada: el pedido se sigue esperando mientras el mapa esté abierto */ }
}

/** Espera la foto y el audio de un pedido (cada 3 s los primeros 2 minutos, después cada 15 s) hasta que lleguen, fallen o pase una hora. */
async function vigilarFoto(equipoId, comandoId, desdeMs, listaDeAntes) {
  estado.vigiladas = estado.vigiladas || new Set();
  if (estado.vigiladas.has(comandoId)) return;
  estado.vigiladas.add(comandoId);
  const avisar = (texto) => mensajeTarjeta(texto, equipoId);
  const desde = Number(desdeMs) || Date.now();
  try {
    for (let vuelta = 0; estado.abierto; vuelta += 1) {
      let c = null;
      try {
        c = (await estadoOrden(comandoId, equipoId))?.command || null;
      } catch (error) {
        if (error?.status === 401) return;
        if (error?.status === 403 || error?.status === 404) { guardarPedidoDeFoto(equipoId, null); return; }
      }
      if (c?.status === "executed") {
        if (c.evidence?.front) {
          estado.fotosPedidas = estado.fotosPedidas || {};
          estado.fotosPedidas[equipoId] = { front: c.evidence.front, audio: c.evidence.audio, en: c.executedAt || new Date().toISOString() };
          guardarPedidoDeFoto(equipoId, { id: comandoId, en: desde, listo: true });
          if (!listaDeAntes) {
            avisar("Llegaron la foto y el audio. También te los mandamos por mail.");
            if (estado.elegido === equipoId) estado.verEvidencia = true;
          }
        } else {
          guardarPedidoDeFoto(equipoId, null);
          if (!listaDeAntes) avisar("El teléfono sacó la foto y el audio. Te llegan por mail.");
        }
        try { dibujar(); } catch (error) { console.error("dibujar", error); }
        return;
      }
      if (c?.status === "failed") {
        guardarPedidoDeFoto(equipoId, null);
        if (!listaDeAntes) avisar(`No se pudo: ${MOTIVOS_CAPTURA[String(c.error || "").split(":")[0]] || "el teléfono no pudo sacar la foto."}`);
        return;
      }
      if (listaDeAntes) return;
      if (Date.now() - desde > VALE_PEDIDO_MS) {
        guardarPedidoDeFoto(equipoId, null);
        avisar("Pasó una hora y la foto no llegó. Podés volver a pedirla.");
        return;
      }
      await new Promise((ok) => setTimeout(ok, vuelta < 40 ? 3000 : 15000));
    }
  } finally {
    estado.vigiladas.delete(comandoId);
  }
}

/** Al abrir el mapa: sigue esperando los pedidos de foto que quedaron pendientes y vuelve a traer la última foto que llegó. */
function retomarFotosPedidas() {
  if (DEMO) return;
  const todos = pedidosDeFoto();
  for (const equipoId of Object.keys(todos)) {
    const p = todos[equipoId];
    const vieja = Boolean(p?.listo) && Date.now() - Number(p.en) > VALE_FOTO_LISTA_MS;
    if (!p?.id || !esPersona(equipoId) || vieja) { guardarPedidoDeFoto(equipoId, null); continue; }
    vigilarFoto(equipoId, p.id, Number(p.en), Boolean(p.listo)).catch(() => undefined);
  }
}
'),
    @('src\panel-mapa.txt', 'pedir foto a otra persona: se espera hasta una hora', '    // La foto y el audio pueden tardar: en iPhone se sacan recién cuando el menor abre Ojo Guard.
', '    // Foto y audio de otra persona de la familia: se espera aparte, hasta una hora, aunque se cierre el mapa o la tarjeta (ver vigilarFoto).
    if (tipo === "capture-evidence" && esPersona(equipo.id)) {
      avisar(`${r.pushSent ? "Pedido enviado." : "Pedido guardado."} En iPhone, la foto se saca cuando la persona abre Ojo Guard. La vas a ver acá cuando llegue (hasta 1 hora) y también te llega por mail.`);
      const pedidoEn = Date.now();
      guardarPedidoDeFoto(equipo.id, { id: r.commandId, en: pedidoEn, listo: false });
      vigilarFoto(equipo.id, r.commandId, pedidoEn, false).catch(() => undefined);
      return;
    }
    // La foto y el audio pueden tardar: en iPhone se sacan recién cuando el menor abre Ojo Guard.
'),
    @('src\panel-mapa.txt', 'abrir el mapa: retomar los pedidos de foto', '  seguirMiUbicacion();
  await refrescar(true);
', '  seguirMiUbicacion();
  retomarFotosPedidas();
  await refrescar(true);
'),
    @('src\panel-mapa.txt', 'tarjeta: la foto pedida a esa persona', '  const nueva = estado.evidencia?.id === e.id ? estado.evidencia : null;
', '  const nueva = estado.fotosPedidas?.[e.id] || (estado.evidencia?.id === e.id ? estado.evidencia : null);
'),
    @('src\panel-mapa.txt', 'tarjeta: titulo y aviso de la foto de otra persona', '<div><strong>Última evidencia</strong><small>${esc(haceCuanto(ev.en))} · también en Evidencias del panel</small>', '<div><strong>${e.tipo === "persona" ? "Foto y audio que pediste" : "Última evidencia"}</strong><small>${esc(haceCuanto(ev.en))} · ${e.tipo === "persona" ? "también te llegó por mail" : "también en Evidencias del panel"}</small>')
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
    if (Test-Path ($ruta + ".bak-21dic2026-tiemposfoto")) { Mal ("Ya existe " + $t + ".bak-21dic2026-tiemposfoto. No toco nada."); foreach ($x in $descargas) { $y = (Join-Path $raiz $x[1]) + ".descarga"; if (Test-Path $y) { Remove-Item -LiteralPath $y -Force } }; return }
}
$respaldados = @()
foreach ($t in $tocados) {
    $ruta = Join-Path $raiz $t
    if (Test-Path $ruta) { Copy-Item -LiteralPath $ruta -Destination ($ruta + ".bak-21dic2026-tiemposfoto"); $respaldados += $t }
}
Ok ("Respaldos creados (.bak-21dic2026-tiemposfoto): " + ($respaldados -join ", "))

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

# --- Comprobar que el archivo final es el que probe y que la sintaxis es correcta ---
Chk "src\panel-mapa.txt: huella final igual a la que probe" ((ShaTexto ((Leer (Join-Path $raiz "src\panel-mapa.txt")).texto)) -eq $huellaFinal)
if (Get-Command node -ErrorAction SilentlyContinue) {
    $tmpJs = Join-Path $env:TEMP "ogm-mapa-comprobar.js"
    Copy-Item -LiteralPath (Join-Path $raiz "src\panel-mapa.txt") -Destination $tmpJs -Force
    & node --check $tmpJs 2>&1 | Out-Host
    $sintaxisOk = ($LASTEXITCODE -eq 0)
    Remove-Item -LiteralPath $tmpJs -Force -ErrorAction SilentlyContinue
    Chk "src\panel-mapa.txt: sintaxis correcta (node --check)" $sintaxisOk
} else { Avi "No encontre node para comprobar la sintaxis; la huella final igual comprueba el archivo." }

if (-not $todoBien) {
    Mal "Algo no salio bien. Restauro todo desde los respaldos."
    foreach ($t in $tocados) {
        $ruta = Join-Path $raiz $t
        if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-21dic2026-tiemposfoto") -Destination $ruta -Force }
        elseif (Test-Path $ruta) { Remove-Item -LiteralPath $ruta -Force }
    }
    Mal "Restaurado. Mandame esta pantalla."
    return
}
Write-Host ""
Ok "Archivos listos. Ahora publico el panel..."
& npx.cmd wrangler deploy
if ($LASTEXITCODE -ne 0) { Mal "No se pudo publicar el panel. Mandame esta pantalla."; return }
Write-Host ""
Ok "LISTO: mapa publicado. La tarjeta dice desde cuando es la ubicacion y la foto pedida a otra persona se espera hasta 1 hora. En la app, cerra y abri el mapa para verlo."
Write-Host ""
