# Genera scripts/aplicar-foto-audio-silencioso-propios-panel.ps1 (panel: SOLO src\index.ts, sin build de la app, sin tocar el mapa).
# Pedido de Luciano (23-24/12/2026): "llega la notificacion con ruido, que no esta bueno con ruido cuando es foto, porque si a un ladron le paso, lo va a apagar el telefono".
# Lectura real de solo lectura (24/12/2026, src\index.ts 8512 lineas, sendExpoCommandPush lineas 162-262): el pedido de foto y audio a un telefono PROPIO sale sin "aviso" propio (remoteCommand,
# linea ~4777) y usa el texto base de la linea 180: "Ojo Guard - Solicitud de evidencia / Abre Ojo Guard para realizar la captura autorizada.", con sonido "default" y canal ojo-busqueda-v2.
# Arreglo (solo servidor): para "capture-evidence" SIN aviso propio (telefono propio y reintento automatico) el aviso visible pasa a ser el mismo que "Ubicar ahora":
# "Ojo Guard / Actualizando app", sin sonido y, en iPhone, en modo pasivo. Las personas de Familia NO cambian (familyMinorNotice sigue mandando su aviso, que suena).
# El aviso de datos (_contentAvailable), que es el que despierta la app, no se toca. Necesita el arreglo de "Ubicar ahora" (aplicar-ubicar-actualizando-app-panel.ps1, ya publicado).
# Anclas: las lineas REALES 173 y 226 de src\index.ts (lectura del 24/12/2026), enteras.
import os, re, sys
R = '/home/user/Murray/scripts/'
S = sys.argv[1] if len(sys.argv) > 1 else '/tmp/claude-0/s/092372379761/scratchpad/foto/'
SUF = '.bak-24dic2026-foto'
plantilla = open(R + 'aplicar-avisos-telefonos-propios-panel.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')


def psq(s):
    return "'" + s.replace("'", "''") + "'"


FI = 'src\\index.ts'
# 1) Un solo punto para el aviso visible: si es "capture-evidence" y quien llama no trae aviso propio (telefono propio y reintento), sale el aviso corto y sin sonido.
A1 = r'''  if (type === "locate") aviso = { title: "Ojo Guard", body: "Actualizando app", silencioso: true };
'''
B1 = A1 + r'''  // 24/12/2026 (pedido de Luciano): el aviso de "Foto y audio" a un telefono propio no debe sonar ni decir que van a sacar una captura (si el telefono lo tiene un ladron, lo apagaria).
  // Sale igual que "Ubicar ahora": corto, sin sonido y en iPhone en modo pasivo. Las personas de Familia traen su propio aviso (familyMinorNotice) y no cambian.
  if (type === "capture-evidence" && !aviso) aviso = { title: "Ojo Guard", body: "Actualizando app", silencioso: true };
'''
# 2) iPhone: nivel pasivo tambien para ese aviso silencioso de "Foto y audio".
A2 = r'''      ...(type === "locate" ? { interruptionLevel: "passive" } : {}),
'''
B2 = r'''      // "Foto y audio" a un telefono propio: tambien pasivo (el aviso silencioso de arriba).
      ...((type === "locate" || (type === "capture-evidence" && aviso?.silencioso)) ? { interruptionLevel: "passive" } : {}),
'''
filas = [(FI, 'foto y audio (telefono propio): aviso corto y sin sonido', A1, B1),
         (FI, 'foto y audio (telefono propio): modo pasivo en iPhone', A2, B2)]
assert A1 != B1 and A2 != B2
os.makedirs(S, exist_ok=True)
cambios = "$cambios = @(\n" + ',\n'.join("    @(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"

cabeza = '''# aplicar-foto-audio-silencioso-propios-panel.ps1 - Ojo Guard MS (panel, sin build de la app): el aviso de "Foto y audio" a TUS telefonos deja de sonar y de decir que van a sacar una captura.
# Por que (pedido de Luciano, 23-24/12/2026): si le roban el telefono, un aviso con ruido y con el texto "Abre Ojo Guard para realizar la captura autorizada" delata la captura y el ladron lo apaga.
# Ahora, para tus equipos propios, el aviso dice solo "Ojo Guard / Actualizando app", sin sonido y, en iPhone, en modo pasivo (queda en la lista de avisos, no prende la pantalla). Es el mismo aviso que Ubicar ahora.
# NO cambian: las personas de tu Familia (su aviso de Foto y audio sigue sonando), Hacer sonar, Modo perdido, SOS, Seguir en vivo ni el aviso silencioso que despierta la app.
# Ojo: en iPhone la camara solo arranca con Ojo Guard abierta; un aviso silencioso no hace que la foto se saque sola. Con la app cerrada la orden espera hasta que alguien abra Ojo Guard (vence a la hora).
# Necesita el arreglo de Ubicar ahora (aplicar-ubicar-actualizando-app-panel.ps1, ya publicado): si no esta, no toca nada.
# Cambia SOLO src\\index.ts (respaldo .bak-24dic2026-foto). No toca el mapa ni la base de datos. Va en la carpeta del PANEL (la que tiene wrangler.toml).
# Si la publicacion falla, devuelve el archivo a como estaba. Para volver atras despues de publicar: copiar src\\index.ts.bak-24dic2026-foto sobre src\\index.ts y correr npx.cmd wrangler deploy.
'''
i = plantilla.index('$ErrorActionPreference')
k = plantilla.index('$huellaBase = ')
motor_ini = plantilla[i:k]
guardas = '''if (-not (Test-Path (Join-Path $raiz "wrangler.toml"))) { Mal "Abri PowerShell en la carpeta del PANEL (la que tiene wrangler.toml), no la de la app."; return }
Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "src\\index.ts"))) { Mal "No encuentro src\\index.ts en esta carpeta."; return }
$indexTexto = (Leer (Join-Path $raiz "src\\index.ts")).texto
if ((Contar $indexTexto 'if (type === "capture-evidence" && !aviso) aviso = {') -ne 0) { Avi "Esto ya estaba aplicado. No toco nada."; return }
if ((Contar $indexTexto 'if (type === "locate") aviso = {') -ne 1) { Mal "Falta el arreglo de Ubicar ahora (aplicar-ubicar-actualizando-app-panel.ps1). No toco nada. Mandame esta pantalla."; return }
Ok "El arreglo de Ubicar ahora esta aplicado"
'''
cola = plantilla[plantilla.index('$descargas = @()'):].replace('.bak-23dic2026-telefonos', SUF)
ini = cola.index('# --- Comprobar que el archivo final es el que probe')
fin = cola.index('if (-not $todoBien) {')
nueva_comp = '''# --- Comprobar que el aviso silencioso quedo una sola vez y que el de Ubicar ahora sigue ---
$despues = (Leer (Join-Path $raiz "src\\index.ts")).texto
Chk "src\\index.ts: Foto y audio (telefono propio) con aviso silencioso: 1" ((Contar $despues 'if (type === "capture-evidence" && !aviso) aviso = {') -eq 1)
Chk "src\\index.ts: Ubicar ahora sigue igual: 1" ((Contar $despues 'if (type === "locate") aviso = {') -eq 1)

'''
cola = cola[:ini] + nueva_comp + cola[fin:]
viejo = 'if ($LASTEXITCODE -ne 0) { Mal "No se pudo publicar el panel. Mandame esta pantalla."; return }'
nuevo = '''if ($LASTEXITCODE -ne 0) {
    Mal "No se pudo publicar el panel. Devuelvo el archivo a como estaba."
    foreach ($t in $tocados) { $ruta = Join-Path $raiz $t; if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-24dic2026-foto") -Destination $ruta -Force } }
    Mal "Restaurado. Mandame esta pantalla."
    return
}'''
assert viejo in cola
cola = cola.replace(viejo, nuevo)
fin_txt = re.search(r'Ok "LISTO: los avisos[^\n]*\n', cola)
assert fin_txt
cola = cola.replace(fin_txt.group(0), 'Ok "LISTO: el aviso de Foto y audio a tus telefonos ahora dice solo Actualizando app, sin sonido y en modo pasivo (panel publicado). Las personas de la familia no cambian."\n')
cola = re.sub(r'Write-Host "Si hiciera falta volver atras: copiar los dos archivos[^\n]*\n', lambda m: 'Write-Host "Si hiciera falta volver atras: copiar src\\index.ts.bak-24dic2026-foto sobre src\\index.ts y correr npx.cmd wrangler deploy." -ForegroundColor Yellow\n', cola)
for malo in ('panel-mapa', 'huellaFinal', 'node --check', 'bak-23dic2026', 'ubicar2'):
    assert malo not in cola, malo
assert SUF in cola and 'wrangler deploy' in cola
total = cabeza + motor_ini + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127]
assert not bad, set(bad)
open(S + 'aplicar-foto-audio-silencioso-propios-panel.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(filas), 'filas; ps1', len(total))
