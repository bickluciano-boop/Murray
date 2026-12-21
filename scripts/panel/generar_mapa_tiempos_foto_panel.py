# Genera scripts/aplicar-mapa-tiempos-foto-panel.ps1 (panel, src\panel-mapa.txt). Dos arreglos del mapa pedidos por Luciano el 21/12/2026:
#  1) Tiempos: la tarjeta de la app, cuando el equipo dio señal de vida mucho despues de su ultima ubicacion, dice "activo hace 4 min · ubicacion hace 6 h"
#     (antes la version corta omitia la ubicacion y la distancia / precision parecian de ahora aunque tuvieran 6 h).
#  2) Foto y audio pedidos a otra persona de la familia: el mapa esperaba solo 3 minutos y el iPhone la saca recien cuando abren Ojo Guard (8 min despues).
#     Ahora se espera hasta 1 hora (el pedido vale 60 min en el servidor), se recuerda el pedido aunque se cierre el mapa, se retoma al abrirlo,
#     y la foto queda en la tarjeta de esa persona ("Foto y audio que pediste"). Cambia SOLO src\panel-mapa.txt (sin tocar el servidor ni la app).
import hashlib, re, sys
R = '/home/user/Murray/scripts/'
S = '/tmp/claude-0/s/092372379761/scratchpad/panel-tf/'
# Copia EXACTA del src\panel-mapa.txt real de Luciano (pegada por Luciano el 21/12/2026, 2586 lineas, LF). La primera copia que subio era vieja (sin los lotes 1a/1b del 16/12) y la guarda de huella frenó el instalador.
BASE = R + 'panel/base/panel-mapa-real-21dic2026.txt'
tpl = open(R + 'aplicar-mapa-lote1a-panel.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
base = open(BASE, encoding='utf-8').read().replace('\r\n', '\n')
SUF = '.bak-21dic2026-tiemposfoto'

def psq(s):
    return "'" + s.replace("'", "''") + "'"

def sha(t):
    return hashlib.sha256(t.replace('\r\n', '\n').encode('utf-8')).hexdigest()

F = 'src\\panel-mapa.txt'
filas = []

# 1) TIEMPOS: la tarjeta de la app usa el texto largo (el corto queda para las filas de la lista)
A1 = '${esc(textoHace(e, true))}${e.bateria === null ? "" : ` · ${Math.round(e.bateria)} %`}${lejos !== null'
B1 = '${esc(textoHace(e))}${e.bateria === null ? "" : ` · ${Math.round(e.bateria)} %`}${lejos !== null'
filas.append((F, 'tarjeta de la app: dice cuando es la ubicacion si es vieja', A1, B1))

# 2a) FOTO: funciones nuevas (recordar el pedido y vigilarlo hasta una hora)
A2 = '''  } catch { /* navegación privada: la foto nueva aparece al recargar */ }
}
'''
B2 = A2 + '''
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
'''
filas.append((F, 'funciones nuevas: recordar y vigilar el pedido de foto', A2, B2))

# 2b) FOTO: al pedirla a otra persona, se vigila aparte (hasta una hora) en vez de esperar solo 3 minutos
A3 = '    // La foto y el audio pueden tardar: en iPhone se sacan recién cuando el menor abre Ojo Guard.\n'
B3 = '''    // Foto y audio de otra persona de la familia: se espera aparte, hasta una hora, aunque se cierre el mapa o la tarjeta (ver vigilarFoto).
    if (tipo === "capture-evidence" && esPersona(equipo.id)) {
      avisar(`${r.pushSent ? "Pedido enviado." : "Pedido guardado."} En iPhone, la foto se saca cuando la persona abre Ojo Guard. La vas a ver acá cuando llegue (hasta 1 hora) y también te llega por mail.`);
      const pedidoEn = Date.now();
      guardarPedidoDeFoto(equipo.id, { id: r.commandId, en: pedidoEn, listo: false });
      vigilarFoto(equipo.id, r.commandId, pedidoEn, false).catch(() => undefined);
      return;
    }
''' + A3
filas.append((F, 'pedir foto a otra persona: se espera hasta una hora', A3, B3))

# 2c) FOTO: al abrir el mapa se retoman los pedidos pendientes
A4 = '  seguirMiUbicacion();\n  await refrescar(true);\n'
B4 = '  seguirMiUbicacion();\n  retomarFotosPedidas();\n  await refrescar(true);\n'
filas.append((F, 'abrir el mapa: retomar los pedidos de foto', A4, B4))

# 2d) FOTO: la tarjeta muestra la foto que llego por el pedido (la de otra cuenta no esta en la lista de evidencias propia)
A5 = '  const nueva = estado.evidencia?.id === e.id ? estado.evidencia : null;\n'
B5 = '  const nueva = estado.fotosPedidas?.[e.id] || (estado.evidencia?.id === e.id ? estado.evidencia : null);\n'
filas.append((F, 'tarjeta: la foto pedida a esa persona', A5, B5))

A6 = '<div><strong>Última evidencia</strong><small>${esc(haceCuanto(ev.en))} · también en Evidencias del panel</small>'
B6 = '<div><strong>${e.tipo === "persona" ? "Foto y audio que pediste" : "Última evidencia"}</strong><small>${esc(haceCuanto(ev.en))} · ${e.tipo === "persona" ? "también te llegó por mail" : "también en Evidencias del panel"}</small>'
filas.append((F, 'tarjeta: titulo y aviso de la foto de otra persona', A6, B6))

# ---- probar sobre la copia real ----
t = base
for f in filas:
    assert t.count(f[2]) == 1, (f[1], t.count(f[2]))
    assert f[2] != f[3]
    t = t.replace(f[2], f[3])
# ninguna ancla puede quedar solapada con otra (cada ancla se busca en el original, una sola vez)
spans = sorted((base.index(f[2]), base.index(f[2]) + len(f[2])) for f in filas)
for a, b in zip(spans, spans[1:]):
    assert a[1] <= b[0], ('solape', a, b)
open(S + 'nuevo.js', 'w', encoding='utf-8', newline='').write(t)
open(S + 'base.js', 'w', encoding='utf-8', newline='').write(base)
HB, HF = sha(base), sha(t)

cambios = "$cambios = @(\n" + ',\n'.join("    @(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
cabeza = '''# aplicar-mapa-tiempos-foto-panel.ps1 - Ojo Guard MS: dos arreglos del mapa (panel, sin build de la app).
#  1) Tiempos: la tarjeta del mapa en la app dice "activo hace 4 min · ubicacion hace 6 h" cuando el equipo dio senal de vida mucho despues de su ultima ubicacion (antes decia solo "activo hace 4 min" y la distancia y la precision parecian de ahora).
#  2) Foto y audio pedidos a otra persona de la familia: el mapa esperaba solo 3 minutos y el iPhone la saca cuando abren Ojo Guard. Ahora se espera hasta 1 hora, se recuerda el pedido aunque se cierre el mapa, se retoma al abrirlo y la foto queda en la tarjeta de esa persona.
# Cambia SOLO src\\panel-mapa.txt (respaldo .bak-21dic2026-tiemposfoto). Va en la carpeta del PANEL (la que tiene wrangler.toml). Antes de tocar nada comprueba que el archivo es la version probada; despues comprueba la sintaxis con node y la huella final. Al final publica el panel solo; no hace falta build.
'''
i = tpl.index('$ErrorActionPreference'); j = tpl.index('if (-not (Test-Path (Join-Path $raiz "wrangler.toml")))')
motor_ini = tpl[i:j] + '''function ShaTexto([string]$t) {
    $bytes = [System.Text.Encoding]::UTF8.GetBytes(($t -replace "`r`n", "`n"))
    $hash = [System.Security.Cryptography.SHA256]::Create().ComputeHash($bytes)
    return (($hash | ForEach-Object { $_.ToString("x2") }) -join "")
}
$huellaBase = "%s"
$huellaFinal = "%s"

''' % (HB, HF)
guardas = '''if (-not (Test-Path (Join-Path $raiz "wrangler.toml"))) { Mal "Abri PowerShell en la carpeta del PANEL (la que tiene wrangler.toml), no la de la app."; return }
Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "src\\panel-mapa.txt"))) { Mal "No encuentro src\\panel-mapa.txt en esta carpeta."; return }
$mapaTexto = (Leer (Join-Path $raiz "src\\panel-mapa.txt")).texto
if ((Contar $mapaTexto 'function vigilarFoto(') -ne 0) { Avi "Esto ya estaba aplicado. No toco nada."; return }
if ((Contar $mapaTexto 'function htmlEvidenciaApp(') -ne 1) { Mal "El mapa de esta carpeta no tiene la parte de evidencia de la app. No toco nada. Mandame esta pantalla."; return }
if ((ShaTexto $mapaTexto) -ne $huellaBase) { Mal ("El mapa de esta carpeta no es la version que probe (largo " + $mapaTexto.Length + "). No toco nada. Mandame esta pantalla."); return }
Ok "El mapa es la version que probe"
'''
cola = tpl[tpl.index('$descargas = @()'):].replace('.bak-16dic2026-lote1a', SUF)
verif = '''
# --- Comprobar que el archivo final es el que probe y que la sintaxis es correcta ---
Chk "src\\panel-mapa.txt: huella final igual a la que probe" ((ShaTexto ((Leer (Join-Path $raiz "src\\panel-mapa.txt")).texto)) -eq $huellaFinal)
if (Get-Command node -ErrorAction SilentlyContinue) {
    $tmpJs = Join-Path $env:TEMP "ogm-mapa-comprobar.js"
    Copy-Item -LiteralPath (Join-Path $raiz "src\\panel-mapa.txt") -Destination $tmpJs -Force
    & node --check $tmpJs 2>&1 | Out-Host
    $sintaxisOk = ($LASTEXITCODE -eq 0)
    Remove-Item -LiteralPath $tmpJs -Force -ErrorAction SilentlyContinue
    Chk "src\\panel-mapa.txt: sintaxis correcta (node --check)" $sintaxisOk
} else { Avi "No encontre node para comprobar la sintaxis; la huella final igual comprueba el archivo." }
'''
assert '\nif (-not $todoBien) {' in cola
cola = cola.replace('\nif (-not $todoBien) {', verif + '\nif (-not $todoBien) {', 1)
cola = re.sub(r'Ok "LISTO: textos del mapa nuevos publicados[^\n]*"\n',
              'Ok "LISTO: mapa publicado. La tarjeta dice desde cuando es la ubicacion y la foto pedida a otra persona se espera hasta 1 hora. En la app, cerra y abri el mapa para verlo."\n', cola)
assert SUF in cola and 'wrangler deploy' in cola and 'lote1a' not in cola, 'plantilla'
total = cabeza + motor_ini + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—‹›✓']
assert not bad, set(bad)
open(R + 'aplicar-mapa-tiempos-foto-panel.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
open(S + 'huellas.txt', 'w').write('base %s\nfinal %s\nlargo base %d final %d\n' % (HB, HF, len(base), len(t)))
print('ok', len(filas), 'filas; ps1', len(total), 'base', HB[:12], 'final', HF[:12], len(base), '->', len(t))
