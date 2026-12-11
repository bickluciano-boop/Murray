# Genera scripts/aplicar-clientes-aviso2-panel.ps1: el cartel de /clientes muestra los NOMBRES de las cookies que llegan (nunca los valores) y el metodo de la sesion. Solo texto; src\index.ts.
import re
R = '/home/user/Murray/scripts/'
tpl = open(R + 'aplicar-bajar-panel.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
SUF = '.bak-11dic2026-clientes3'
def psq(s):
    return "'" + s.replace("'", "''") + "'"
# El bloque que dejo el instalador anterior, tal cual (se toma del propio generador para que sea identico).
ns = {}
exec(open(R + 'panel/generar_clientes_aviso_panel.py', encoding='utf-8').read().split('cambios = "$cambios')[0], ns)
previo = ns['nuevo']
viejo = previo
nuevo = '''  if (!sesion || sesion.method === "emergency") {
    const nombres = (request.headers.get("cookie") ?? "").split(";").map((x) => x.split("=")[0].trim()).filter(Boolean).join(", ") || "ninguna";
    const causa = !sesion ? "no hay sesion valida" : "la sesion es de emergencia";
    return new Response("Entra primero al panel con tu cuenta y despues abri esta pagina de nuevo.\\n\\nDiagnostico: " + causa + ".\\nCookies recibidas (solo los nombres): " + nombres + ".\\nMetodo de la sesion: " + String(sesion?.method ?? "ninguno") + ".", { status: 401, headers: texto });
  }'''
filas = [('src\\index.ts', 'cartel de /clientes con nombres de cookies', viejo, nuevo)]
cambios = "$cambios = @(\n" + ',\n'.join("    @(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
if len(filas) == 1:
    cambios = cambios.replace("$cambios = @(\n    @(", "$cambios = @(\n    ,@(", 1)
assert len(filas) > 1 or ",@(" in cambios
cabeza = '''# aplicar-clientes-aviso2-panel.ps1 - Ojo Guard MS: el cartel de /clientes muestra los NOMBRES de las cookies que llegan (nunca los valores) y el metodo de la sesion, para ver por que no reconoce la sesion.
# Cambia SOLO src\\index.ts (respaldo .bak-11dic2026-clientes3). Va en la carpeta del PANEL (la que tiene wrangler.toml). Requiere aplicar-clientes-aviso-panel.ps1. Al final publica el panel solo.
'''
i = tpl.index('$ErrorActionPreference'); j = tpl.index('if (-not (Test-Path (Join-Path $raiz "wrangler.toml")))')
motor_ini = tpl[i:j]
guardas = '''if (-not (Test-Path (Join-Path $raiz "wrangler.toml"))) { Mal "Abri PowerShell en la carpeta del PANEL (la que tiene wrangler.toml), no la de la app."; return }
Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "src\\index.ts"))) { Mal "No encuentro src\\index.ts en esta carpeta."; return }
$indice = (Leer (Join-Path $raiz "src\\index.ts")).texto
if ((Contar $indice 'la sesion es de emergencia') -eq 0) { Mal "Falta aplicar primero aplicar-clientes-aviso-panel.ps1. No toco nada."; return }
if ((Contar $indice 'Cookies recibidas') -ne 0) { Avi "Esto ya estaba aplicado. No toco nada."; return }
'''
cola = tpl[tpl.index('$descargas = @()'):].replace('.bak-bajar', SUF)
cola = re.sub(r'Ok "LISTO: ojoguard.app/bajar ya funciona."\n', 'Ok "LISTO: entra al panel con el codigo del autenticador y abri https://ojoguard.app/clientes; mandame lo que dice el cartel."\n', cola)
assert 'bak-bajar' not in cola and 'wrangler deploy' in cola and 'del autenticador' in cola
total = cabeza + motor_ini + guardas + cambios + cola
assert not [c for c in total if ord(c) > 127]
open(R + 'aplicar-clientes-aviso2-panel.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total))
