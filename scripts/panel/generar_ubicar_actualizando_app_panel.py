# Genera scripts/aplicar-ubicar-actualizando-app-panel.ps1: "Ubicar ahora" deja de decir quien miro y de sonar.
# Pedido de Luciano (22-23/12/2026): "no es bueno que avise cuando uno pide ubicacion... es muy atosigante" y le gusta el texto "Actualizando app".
# Solo servidor (src\index.ts), sin build. Las anclas salen de las lineas REALES de su archivo (lectura de solo lectura que pego el 23/12/2026,
# lineas 156-256 y 4359-4369 de src\index.ts). La maquinaria (revision de anclas, respaldo, verificacion, publicacion) es la del instalador
# aplicar-hacer-sonar-iphone-panel.ps1, que ya se aplico en su PC.
import re
R = '/home/user/Murray/scripts/'
SUFIJO = '.bak-23dic2026-actualizando'
tpl = open(R + 'aplicar-hacer-sonar-iphone-panel.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')


def psq(s):
    return "'" + s.replace("'", "''") + "'"


# 1) Un solo punto para TODOS los caminos del pedido "locate": equipos propios (remoteCommand), Familia y el reintento del cron.
A_1 = r'''  if (!pushToken || !/^(ExponentPushToken|ExpoPushToken)\[.+\]$/.test(pushToken)) return false;
  const content: Record<CommandType, { title: string; body: string; kind: string }> = {
'''
B_1 = r'''  if (!pushToken || !/^(ExponentPushToken|ExpoPushToken)\[.+\]$/.test(pushToken)) return false;
  // 23/12/2026 (pedido de Luciano: avisar cada vez que alguien pide la ubicacion es muy atosigante): "Ubicar ahora" ya no dice quien miro ni suena.
  // Sale un aviso corto, sin sonido, y en iPhone en modo pasivo (queda en la lista de avisos, no prende la pantalla). Vale para equipos propios, Familia y el reintento del cron.
  // El aviso de datos (_contentAvailable), que es el que despierta la app, no cambia.
  if (type === "locate") aviso = { title: "Ojo Guard", body: "Actualizando app", silencioso: true };
  const content: Record<CommandType, { title: string; body: string; kind: string }> = {
'''

# 2) iPhone: nivel pasivo (iOS 15 o mas): entra a la lista sin prender la pantalla ni sonar.
A_2 = '''      ...(type === "alarm" ? { interruptionLevel: "time-sensitive" } : {}),
'''
B_2 = '''      ...(type === "alarm" ? { interruptionLevel: "time-sensitive" } : {}),
      // "Ubicar ahora": modo pasivo de iOS (entra a la lista de avisos sin prender la pantalla ni sonar).
      ...(type === "locate" ? { interruptionLevel: "passive" } : {}),
'''

# 3) Texto de Familia: que el codigo diga lo mismo que sale (el texto viejo ya no se usa para "locate").
A_3 = r'''  if (type === "locate") return { titulo: "Ojo Guard", texto: `${quien} vio d\u00f3nde est\u00e1s.`, asunto: null, silencioso: true };
'''
B_3 = r'''  if (type === "locate") return { titulo: "Ojo Guard", texto: "Actualizando app", asunto: null, silencioso: true };
'''

F = 'src\\index.ts'
filas = [(F, 'ubicar ahora: aviso corto y sin sonido (equipos propios, familia y reintento)', A_1, B_1),
         (F, 'ubicar ahora: modo pasivo en iPhone', A_2, B_2),
         (F, 'ubicar ahora: texto de Familia', A_3, B_3)]
cambios = "$cambios = @(\n" + ',\n'.join("    @(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"

cabeza = '''# aplicar-ubicar-actualizando-app-panel.ps1 - Ojo Guard MS (solo servidor, sin build): "Ubicar ahora" deja de decir quien miro y de sonar.
# Motivo (22-23/12/2026, pedido de Luciano): avisar cada vez que alguien pide la ubicacion es muy atosigante. Ahora el aviso dice solo "Actualizando app", sin sonido, y en iPhone en modo pasivo (queda en la lista de avisos, no prende la pantalla).
# Vale para tus equipos, para las personas de la familia y para el reintento automatico. NO cambian: Hacer sonar, Foto y audio, Modo perdido, SOS ni Seguir en vivo. El aviso silencioso que despierta la app no se toca.
# Cambia SOLO src\\index.ts (respaldo .bak-23dic2026-actualizando). Va en la carpeta del PANEL (la que tiene wrangler.toml). Al final publica el panel solo (produccion).
# Para volver atras: copiar src\\index.ts.bak-23dic2026-actualizando sobre src\\index.ts y correr npx.cmd wrangler deploy.
'''
i = tpl.index('$ErrorActionPreference'); j = tpl.index('if (-not (Test-Path (Join-Path $raiz "wrangler.toml")))')
motor_ini = tpl[i:j]
guardas = '''if (-not (Test-Path (Join-Path $raiz "wrangler.toml"))) { Mal "Abri PowerShell en la carpeta del PANEL (la que tiene wrangler.toml), no la de la app."; return }
Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "src\\index.ts"))) { Mal "No encuentro src\\index.ts en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "src\\index.ts")).texto 'if (type === "locate") aviso = {') -ne 0) { Avi "Esto ya estaba aplicado. No toco nada."; return }
'''
cola = tpl[tpl.index('$descargas = @()'):].replace('.bak-sonar-iphone', SUFIJO)
FIN = ('Ok "LISTO: Ubicar ahora avisa solo Actualizando app, sin sonido y en modo pasivo (panel publicado)."\n'
       'Write-Host "Si hiciera falta volver atras: copiar src\\index.ts.bak-23dic2026-actualizando sobre src\\index.ts y correr npx.cmd wrangler deploy." -ForegroundColor Yellow\n')
cola = re.sub(r'Ok "LISTO: .*"\n', lambda m: FIN, cola)
assert 'bak-sonar-iphone' not in cola and 'wrangler deploy' in cola and 'Actualizando app' in cola
total = cabeza + motor_ini + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127]
assert not bad, set(bad)
if __name__ == '__main__':
    open(R + 'aplicar-ubicar-actualizando-app-panel.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
    print('ok', len(total))
