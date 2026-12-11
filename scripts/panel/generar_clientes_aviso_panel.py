# Genera scripts/aplicar-clientes-aviso-panel.ps1: /clientes dice POR QUE no deja entrar (cookie ausente, sesion vencida, sesion de emergencia). Solo texto del cartel de /clientes; src\index.ts.
import re
R = '/home/user/Murray/scripts/'
tpl = open(R + 'aplicar-bajar-panel.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
SUF = '.bak-11dic2026-clientes2'
def psq(s):
    return "'" + s.replace("'", "''") + "'"
viejo = '  if (!sesion || sesion.method === "emergency") return new Response("Entra primero al panel con tu cuenta y despues abri esta pagina de nuevo.", { status: 401, headers: texto });'
nuevo = '''  if (!sesion || sesion.method === "emergency") {
    const conCookie = /(^|;\\s*)ojo_ms=/.test(request.headers.get("cookie") ?? "");
    const causa = !conCookie ? "el navegador no mando la sesion (cookie ausente)" : !sesion ? "la sesion no es valida o vencio" : "la sesion es de emergencia";
    return new Response("Entra primero al panel con tu cuenta y despues abri esta pagina de nuevo.\\n\\nDiagnostico: " + causa + ".", { status: 401, headers: texto });
  }'''
filas = [('src\\index.ts', 'cartel de /clientes con la causa', viejo, nuevo)]
cambios = "$cambios = @(\n" + ',\n'.join("    @(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
if len(filas) == 1:
    cambios = cambios.replace("$cambios = @(\n    @(", "$cambios = @(\n    ,@(", 1)  # una sola fila: la coma evita que PowerShell aplane la lista
assert len(filas) > 1 or ",@(" in cambios
cabeza = '''# aplicar-clientes-aviso-panel.ps1 - Ojo Guard MS: si /clientes no te deja entrar, el cartel dice la causa (cookie ausente / sesion vencida / emergencia). No cambia nada mas.
# Cambia SOLO src\\index.ts (respaldo .bak-11dic2026-clientes2). Va en la carpeta del PANEL (la que tiene wrangler.toml). Requiere aplicar-clientes-panel.ps1. Al final publica el panel solo.
'''
i = tpl.index('$ErrorActionPreference'); j = tpl.index('if (-not (Test-Path (Join-Path $raiz "wrangler.toml")))')
motor_ini = tpl[i:j]
guardas = '''if (-not (Test-Path (Join-Path $raiz "wrangler.toml"))) { Mal "Abri PowerShell en la carpeta del PANEL (la que tiene wrangler.toml), no la de la app."; return }
Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "src\\index.ts"))) { Mal "No encuentro src\\index.ts en esta carpeta."; return }
$indice = (Leer (Join-Path $raiz "src\\index.ts")).texto
if ((Contar $indice 'function clientesPagina') -eq 0) { Mal "Falta aplicar primero aplicar-clientes-panel.ps1. No toco nada."; return }
if ((Contar $indice 'la sesion es de emergencia') -ne 0) { Avi "Esto ya estaba aplicado. No toco nada."; return }
'''
cola = tpl[tpl.index('$descargas = @()'):].replace('.bak-bajar', SUF)
cola = re.sub(r'Ok "LISTO: ojoguard.app/bajar ya funciona."\n', 'Ok "LISTO: abri https://ojoguard.app/clientes y mandame lo que dice el cartel."\n', cola)
assert 'bak-bajar' not in cola and 'wrangler deploy' in cola and 'abri https://ojoguard.app/clientes' in cola
total = cabeza + motor_ini + guardas + cambios + cola
assert not [c for c in total if ord(c) > 127]
open(R + 'aplicar-clientes-aviso-panel.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total))
