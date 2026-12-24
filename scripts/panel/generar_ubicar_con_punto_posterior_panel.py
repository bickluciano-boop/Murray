# Genera scripts/aplicar-ubicar-con-punto-posterior-panel.ps1 (panel: SOLO src\index.ts, sin build de la app, sin tocar el mapa).
# Hallazgo del 23/12/2026 (prueba larga, iPhone de prueba bloqueado ~2 h): iOS despierta la app en 1 s y el telefono manda un punto por /api/native/location (el servidor lo guarda en
# devices.last_location_json y location_history), pero la app se congela antes de mandar el "terminé" (POST /api/native/commands/status) y a los 45 s el mapa pregunta y el servidor da
# la orden por fallida (location_timeout) con una ubicacion ya guardada. El mapa solo se refresca cuando la orden termina bien, por eso la tarjeta seguia en "ubicacion hace 2 h".
# Arreglo (solo servidor): en los dos bloques de 45 s (equipos propios: remoteCommands; personas: remoteFamilyCommand), ANTES de darla por vencida, si la ultima ubicacion del telefono
# (devices.last_location_json) fue TOMADA despues de crear el pedido, la orden pasa a "executed" con ese punto (UPDATE protegido con status IN ('pending','received')). Si no, vence como siempre.
# No manda ningun mail ni aviso nuevo y no toca el camino bueno (la app cierra la orden en ~3 s con su "terminé").
# Las anclas salen de las lineas REALES de su archivo (lectura de solo lectura del 23/12/2026 20:38: remoteFamilyCommand 4398-4459, remoteCommands 4658-4753).
import hashlib, os, re, sys
R = '/home/user/Murray/scripts/'
S = sys.argv[1] if len(sys.argv) > 1 else '/tmp/claude-0/s/092372379761/scratchpad/ubicar/'
SUF = '.bak-23dic2026-ubicar'
plantilla = open(R + 'aplicar-avisos-telefonos-propios-panel.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')


def psq(s):
    return "'" + s.replace("'", "''") + "'"


filas = []
FI = 'src\\index.ts'

# 1) funcion nueva, antes de remoteCommands
A = r'''async function remoteCommands(request: Request, env: Env, url: URL) {'''
B = r'''// 23/12/2026: "Ubicar ahora" con el telefono muy dormido. iOS lo despierta y el telefono manda un punto por /api/native/location (que se guarda), pero a veces
// se congela antes de mandar el "termine" y la orden vence a los 45 s como "fallida" con una ubicacion ya guardada.
// Antes de darla por vencida: si la ultima ubicacion del telefono fue TOMADA despues de hacer el pedido, la orden se cumple con ese punto (sin mail ni aviso nuevo).
// Si el punto es anterior al pedido, o no hay, la orden vence como antes.
async function cumplirUbicarConPuntoPosterior(env: Env, commandId: string, createdAt: string) {
  const fila = await env.DB.prepare("SELECT d.last_location_json AS ubicacion FROM commands c JOIN devices d ON d.id=c.device_id WHERE c.id=?")
    .bind(commandId).first<{ ubicacion: string | null }>();
  if (!fila?.ubicacion) return null;
  let tomadaEn = Number.NaN;
  try { tomadaEn = Date.parse(String((JSON.parse(fila.ubicacion) as Record<string, unknown>).capturedAt ?? "")); } catch { return null; }
  if (!Number.isFinite(tomadaEn) || tomadaEn < Date.parse(createdAt)) return null;
  const ejecutadaEn = now();
  const cambio = await env.DB.prepare("UPDATE commands SET status='executed',executed_at=?,location_json=? WHERE id=? AND status IN ('pending','received')")
    .bind(ejecutadaEn, fila.ubicacion, commandId).run();
  return cambio.meta.changes ? { ejecutadaEn, ubicacion: fila.ubicacion } : null;
}

async function remoteCommands(request: Request, env: Env, url: URL) {'''
filas.append((FI, 'funcion nueva: cumplir Ubicar con un punto posterior al pedido', A, B))

# 2) personas (remoteFamilyCommand)
L = r'''    if (command.type === "locate" && ["pending", "received"].includes(String(command.status)) && Date.now() - Date.parse(String(command.createdAt)) >= 45_000) {'''
A = L
B = r'''    // 23/12/2026: antes de darla por vencida (abajo), si el telefono ya mando una ubicacion tomada despues del pedido, la orden se cumple con ese punto.
''' + L + r'''
      const cumplida = await cumplirUbicarConPuntoPosterior(env, String(command.id), String(command.createdAt));
      if (cumplida) { command.status = "executed"; command.executedAt = cumplida.ejecutadaEn; command.locationJson = cumplida.ubicacion; }
    }
''' + L
filas.append((FI, 'personas: Ubicar se cumple con un punto posterior al pedido', A, B))

# 3) equipos propios (remoteCommands)
A = r'''    if (
      command?.type === "locate" &&'''
B = r'''    // 23/12/2026: antes de darla por vencida (abajo), si el telefono ya mando una ubicacion tomada despues del pedido, la orden se cumple con ese punto.
    if (command?.type === "locate" && ["pending", "received"].includes(String(command.status)) && Date.now() - Date.parse(String(command.createdAt)) >= 45_000) {
      const cumplida = await cumplirUbicarConPuntoPosterior(env, String(command.id), String(command.createdAt));
      if (cumplida) { command.status = "executed"; command.executedAt = cumplida.ejecutadaEn; command.locationJson = cumplida.ubicacion; }
    }
    if (
      command?.type === "locate" &&'''
filas.append((FI, 'equipos propios: Ubicar se cumple con un punto posterior al pedido', A, B))

for f in filas:
    assert f[2] != f[3]

os.makedirs(S, exist_ok=True)
cambios = "$cambios = @(\n" + ',\n'.join("    @(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"

cabeza = '''# aplicar-ubicar-con-punto-posterior-panel.ps1 - Ojo Guard MS (panel, sin build de la app): "Ubicar ahora" se cumple con la ubicacion que el telefono YA mando despues del pedido.
# Por que (prueba del 23/12/2026 con el iPhone de prueba bloqueado ~2 h): iOS despierta la app en 1 s y el telefono manda un punto, pero se congela antes de mandar el "termine";
# a los 45 s el servidor daba la orden por fallida aunque ya tenia una ubicacion tomada 1 s despues del pedido, y el mapa no se refrescaba.
# Ahora, cuando el mapa pregunta y pasaron 45 s sin "termine": si la ultima ubicacion del telefono fue TOMADA despues de hacer el pedido, la orden se cumple con ese punto
# ("Ubicacion recibida" y el mapa se refresca); si no hay un punto posterior al pedido, vence como siempre. No manda ningun mail ni aviso nuevo. El camino normal no cambia.
# Cambia SOLO src\\index.ts (respaldo .bak-23dic2026-ubicar). No toca el mapa ni la base de datos. Va en la carpeta del PANEL (la que tiene wrangler.toml).
# Si la publicacion falla, devuelve el archivo a como estaba. Para volver atras despues de publicar: copiar src\\index.ts.bak-23dic2026-ubicar sobre src\\index.ts y correr npx.cmd wrangler deploy.
'''
i = plantilla.index('$ErrorActionPreference')
k = plantilla.index('$huellaBase = ')
motor_ini = plantilla[i:k]
guardas = '''if (-not (Test-Path (Join-Path $raiz "wrangler.toml"))) { Mal "Abri PowerShell en la carpeta del PANEL (la que tiene wrangler.toml), no la de la app."; return }
Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "src\\index.ts"))) { Mal "No encuentro src\\index.ts en esta carpeta."; return }
$indexTexto = (Leer (Join-Path $raiz "src\\index.ts")).texto
if ((Contar $indexTexto 'cumplirUbicarConPuntoPosterior') -ne 0) { Avi "Esto ya estaba aplicado (todo o en parte). No toco nada."; return }
'''
cola = plantilla[plantilla.index('$descargas = @()'):].replace('.bak-23dic2026-telefonos', SUF)
# quitar la comprobacion del mapa y node --check, poner una comprobacion propia
ini = cola.index('# --- Comprobar que el archivo final es el que probe')
fin = cola.index('if (-not $todoBien) {')
nueva_comp = '''# --- Comprobar que la funcion nueva quedo definida una vez y usada en los dos lugares ---
Chk "src\\index.ts: la funcion nueva esta definida y se usa dos veces" ((Contar ((Leer (Join-Path $raiz "src\\index.ts")).texto) 'cumplirUbicarConPuntoPosterior(') -eq 3)

'''
cola = cola[:ini] + nueva_comp + cola[fin:]
# si falla la publicacion, devolver el archivo a como estaba
viejo = 'if ($LASTEXITCODE -ne 0) { Mal "No se pudo publicar el panel. Mandame esta pantalla."; return }'
nuevo = '''if ($LASTEXITCODE -ne 0) {
    Mal "No se pudo publicar el panel. Devuelvo el archivo a como estaba."
    foreach ($t in $tocados) { $ruta = Join-Path $raiz $t; if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-23dic2026-ubicar") -Destination $ruta -Force } }
    Mal "Restaurado. Mandame esta pantalla."
    return
}'''
assert viejo in cola
cola = cola.replace(viejo, nuevo)
fin_txt = re.search(r'Ok "LISTO: los avisos[^\n]*\n', cola)
assert fin_txt
cola = cola.replace(fin_txt.group(0), 'Ok "LISTO: Ubicar ahora ya se cumple con la ubicacion que el telefono mando despues del pedido (panel publicado). No hace falta cerrar nada en la app."\n')
cola = re.sub(r'Write-Host "Si hiciera falta volver atras: copiar los dos archivos[^\n]*\n', lambda m: 'Write-Host "Si hiciera falta volver atras: copiar src\\index.ts.bak-23dic2026-ubicar sobre src\\index.ts y correr npx.cmd wrangler deploy." -ForegroundColor Yellow\n', cola)
for malo in ('panel-mapa', 'huellaFinal', 'node --check', 'telefonos'):
    assert malo not in cola, malo
assert SUF in cola and 'wrangler deploy' in cola
total = cabeza + motor_ini + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127]
assert not bad, set(bad)
open(S + 'aplicar-ubicar-con-punto-posterior-panel.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(filas), 'filas; ps1', len(total))
