# Genera scripts/aplicar-ubicar-cuando-la-app-falla-panel.ps1 (panel: SOLO src\index.ts, sin build de la app, sin tocar el mapa).
# Continuacion de aplicar-ubicar-con-punto-posterior-panel.ps1 (A2, publicado el 23/12/2026, Version 6f16defc).
# Prueba del 23/12/2026 22:29 (iPhone de prueba dormido 2 h 21 min): el telefono desperto, mando un punto 1,4 s despues del pedido y, 23 s despues, la APP informo la orden como "failed"
# con el error "fetch failed: UnexpectedException: The network connection was lost". Como la orden ya estaba cerrada, A2 (que solo actua si sigue pending/received a los 45 s) no pudo hacer nada,
# y el mapa mostro el texto tecnico del error aunque la ubicacion nueva ya estaba guardada.
# Arreglo (solo servidor, A3): en nativeStatus, si la app informa "failed" para una orden "locate" que sigue abierta (pending/received) y el equipo ya mando una ubicacion TOMADA despues de crear
# el pedido, la orden se cumple con ese punto (reusa la funcion cumplirUbicarConPuntoPosterior de A2: UPDATE protegido con status IN ('pending','received'), sin mail ni aviso nuevo).
# Si no hay punto posterior al pedido, la falla se informa como siempre. No toca el mapa ni la base.
# Ancla: la linea REAL 4910 de src\index.ts (lectura de solo lectura del 23/12/2026 20:38): const stampColumn = ... (entera, sin cortar).
import os, re, sys
R = '/home/user/Murray/scripts/'
S = sys.argv[1] if len(sys.argv) > 1 else '/tmp/claude-0/s/092372379761/scratchpad/ubicar3/'
SUF = '.bak-23dic2026-ubicar2'
plantilla = open(R + 'aplicar-avisos-telefonos-propios-panel.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')


def psq(s):
    return "'" + s.replace("'", "''") + "'"


FI = 'src\\index.ts'
A = r'''  const stampColumn = status === "received" ? "received_at" : status === "executed" ? "executed_at" : "failed_at";'''
B = r'''  // 23/12/2026: si la app informa que "Ubicar ahora" fallo (por ej. "la conexion de red se perdio" al despertar tras horas dormido) pero el telefono YA mando una ubicacion
  // tomada despues del pedido, la orden se cumple con ese punto (sin mail ni aviso nuevo). Si no hay punto posterior al pedido, la falla se informa como siempre.
  if (status === "failed") {
    const ordenAbierta = await env.DB.prepare("SELECT type,created_at AS createdAt FROM commands WHERE id=? AND device_id=? AND status IN ('pending','received')")
      .bind(commandId, deviceId).first<{ type: string; createdAt: string }>();
    if (ordenAbierta?.type === "locate") {
      const cumplida = await cumplirUbicarConPuntoPosterior(env, commandId, ordenAbierta.createdAt);
      if (cumplida) return json({ updated: true, commandId, status: "executed" });
    }
  }
''' + A
filas = [(FI, 'nativeStatus: Ubicar se cumple con un punto posterior aunque la app informe que fallo', A, B)]
assert A != B

os.makedirs(S, exist_ok=True)
# Con una sola fila hace falta la coma inicial: sin ella PowerShell aplana la fila y $c[0] pasa a ser una letra.
assert len(filas) == 1
cambios = "$cambios = @(\n" + "    ," + "@(%s, %s, %s, %s)" % tuple(psq(x) for x in filas[0]) + "\n)\n"

cabeza = '''# aplicar-ubicar-cuando-la-app-falla-panel.ps1 - Ojo Guard MS (panel, sin build de la app): "Ubicar ahora" tambien se cumple cuando la APP informa que fallo pero el telefono YA mando una ubicacion posterior al pedido.
# Por que (prueba del 23/12/2026 22:29, iPhone de prueba dormido 2 h 21 min): el telefono desperto, mando un punto 1,4 s despues del pedido y 23 s despues la app informo "fallo" (la conexion de red se perdio);
# el arreglo anterior solo actuaba si la orden seguia abierta a los 45 s, asi que no alcanzo, y el mapa mostro el texto tecnico del error aunque la ubicacion nueva ya estaba guardada.
# Ahora, cuando la app informa "fallo" para una orden de ubicar que sigue abierta: si el telefono ya mando una ubicacion TOMADA despues de hacer el pedido, la orden se cumple con ese punto
# ("Ubicacion recibida"); si no hay un punto posterior al pedido, la falla se informa como siempre. No manda ningun mail ni aviso nuevo.
# Necesita el arreglo anterior (aplicar-ubicar-con-punto-posterior-panel.ps1, ya publicado): si no esta, no toca nada.
# Cambia SOLO src\\index.ts (respaldo .bak-23dic2026-ubicar2). No toca el mapa ni la base de datos. Va en la carpeta del PANEL (la que tiene wrangler.toml).
# Si la publicacion falla, devuelve el archivo a como estaba. Para volver atras despues de publicar: copiar src\\index.ts.bak-23dic2026-ubicar2 sobre src\\index.ts y correr npx.cmd wrangler deploy.
'''
i = plantilla.index('$ErrorActionPreference')
k = plantilla.index('$huellaBase = ')
motor_ini = plantilla[i:k]
guardas = '''if (-not (Test-Path (Join-Path $raiz "wrangler.toml"))) { Mal "Abri PowerShell en la carpeta del PANEL (la que tiene wrangler.toml), no la de la app."; return }
Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "src\\index.ts"))) { Mal "No encuentro src\\index.ts en esta carpeta."; return }
$indexTexto = (Leer (Join-Path $raiz "src\\index.ts")).texto
if ((Contar $indexTexto 'cumplirUbicarConPuntoPosterior(env, commandId, ordenAbierta.createdAt)') -ne 0) { Avi "Esto ya estaba aplicado. No toco nada."; return }
if ((Contar $indexTexto 'cumplirUbicarConPuntoPosterior(') -lt 3) { Mal "Falta el arreglo anterior (aplicar-ubicar-con-punto-posterior-panel.ps1). No toco nada. Mandame esta pantalla."; return }
Ok "El arreglo anterior esta aplicado"
'''
cola = plantilla[plantilla.index('$descargas = @()'):].replace('.bak-23dic2026-telefonos', SUF)
ini = cola.index('# --- Comprobar que el archivo final es el que probe')
fin = cola.index('if (-not $todoBien) {')
nueva_comp = '''# --- Comprobar que la funcion se usa ahora en cuatro lugares (la definicion + tres usos) ---
Chk "src\\index.ts: la funcion se define una vez y se usa tres veces" ((Contar ((Leer (Join-Path $raiz "src\\index.ts")).texto) 'cumplirUbicarConPuntoPosterior(') -eq 4)

'''
cola = cola[:ini] + nueva_comp + cola[fin:]
viejo = 'if ($LASTEXITCODE -ne 0) { Mal "No se pudo publicar el panel. Mandame esta pantalla."; return }'
nuevo = '''if ($LASTEXITCODE -ne 0) {
    Mal "No se pudo publicar el panel. Devuelvo el archivo a como estaba."
    foreach ($t in $tocados) { $ruta = Join-Path $raiz $t; if ($respaldados -contains $t) { Copy-Item -LiteralPath ($ruta + ".bak-23dic2026-ubicar2") -Destination $ruta -Force } }
    Mal "Restaurado. Mandame esta pantalla."
    return
}'''
assert viejo in cola
cola = cola.replace(viejo, nuevo)
fin_txt = re.search(r'Ok "LISTO: los avisos[^\n]*\n', cola)
assert fin_txt
cola = cola.replace(fin_txt.group(0), 'Ok "LISTO: si la app avisa que Ubicar ahora fallo pero el telefono ya mando una ubicacion posterior al pedido, la orden se cumple con ese punto (panel publicado). No hace falta cerrar nada en la app."\n')
cola = re.sub(r'Write-Host "Si hiciera falta volver atras: copiar los dos archivos[^\n]*\n', lambda m: 'Write-Host "Si hiciera falta volver atras: copiar src\\index.ts.bak-23dic2026-ubicar2 sobre src\\index.ts y correr npx.cmd wrangler deploy." -ForegroundColor Yellow\n', cola)
for malo in ('panel-mapa', 'huellaFinal', 'node --check', 'telefonos'):
    assert malo not in cola, malo
assert SUF in cola and 'wrangler deploy' in cola
total = cabeza + motor_ini + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127]
assert not bad, set(bad)
open(S + 'aplicar-ubicar-cuando-la-app-falla-panel.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(filas), 'fila; ps1', len(total))
