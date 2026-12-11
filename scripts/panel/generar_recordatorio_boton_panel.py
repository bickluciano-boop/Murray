# Genera scripts/aplicar-recordatorio-boton-panel.ps1: SOBRE el recordatorio ya aplicado (65ca135), suma el boton "Abrir Ojo Guard" al mail, la pagina https://ojoguard.app/abrir y la columna en /clientes.
import re
R = '/home/user/Murray/scripts/'
tpl = open(R + 'aplicar-bajar-panel.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
SUF = '.bak-11dic2026-recordatorio2'
def psq(s):
    return "'" + s.replace("'", "''") + "'"
ns = {}
exec(open(R + 'panel/generar_recordatorio_panel.py', encoding='utf-8').read().split('\nfilas = []')[0], ns)
F = ns['FUNCIONES']
a = F.index('/** GET /abrir')
b = F.index('async function recordatoriosEquipos(env: Env) {')
ABRIR = F[a:b]
assert 'function abrirApp' in ABRIR
VIEJO_P = '    "<p>Si algo no se entiende o te trab&oacute;, respond&eacute; a este mail y te ayudamos.</p>" +'
assert VIEJO_P in F  # ya es la version nueva (con boton) en el generador; el viejo texto es el que quedo en el panel
BOTON = "    '<p><a href=\"https://ojoguard.app/abrir\" style=\"display:inline-block;background:#1f4fd8;color:#ffffff;padding:12px 20px;border-radius:8px;text-decoration:none;font-weight:600\">Abrir Ojo Guard</a></p>' +\n"
assert BOTON in F
filas = []
def cambio(rotulo, viejo, nuevo):
    filas.append(('src\\index.ts', rotulo, viejo, nuevo))
cambio('mail: boton Abrir Ojo Guard', VIEJO_P, BOTON + VIEJO_P)
cambio('pagina /abrir', 'async function recordatoriosEquipos(env: Env) {', ABRIR + 'async function recordatoriosEquipos(env: Env) {')
cambio('ruta /abrir',
 'if (route === "GET /clientes") return clientesPagina(request, env);',
 'if (route === "GET /clientes") return clientesPagina(request, env);\n      if (route === "GET /abrir") { await clientesContar(request, env, "visita_abrir"); return abrirApp(); }')
cambio('/clientes: tipos', 'const tipos = ["visita_bajar", "visita_descargar", "apk_descarga", "toque_testflight"];', 'const tipos = ["visita_bajar", "visita_descargar", "apk_descarga", "toque_testflight", "visita_abrir"];')
cambio('/clientes: suma', 'toque_testflight: 0, na: 0, ni: 0 };', 'toque_testflight: 0, visita_abrir: 0, na: 0, ni: 0 };')
cambio('/clientes: columna', '<th>Tocaron Instalar en iPhone</th>', '<th>Tocaron Instalar en iPhone</th><th>Tocaron Abrir la app (mail)</th>')
cambios = "$cambios = @(\n" + ',\n'.join("    @(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
cabeza = '''# aplicar-recordatorio-boton-panel.ps1 - Ojo Guard MS: al mail de recordatorio le suma el boton "Abrir Ojo Guard" (https://ojoguard.app/abrir, que intenta abrir la app) y una columna en /clientes con los toques.
# Cambia SOLO src\\index.ts (respaldo .bak-11dic2026-recordatorio2). Va en la carpeta del PANEL. Requiere aplicar-recordatorio-panel.ps1 (65ca135). Al final publica el panel solo.
'''
i = tpl.index('$ErrorActionPreference'); j = tpl.index('if (-not (Test-Path (Join-Path $raiz "wrangler.toml")))')
motor_ini = tpl[i:j]
guardas = '''if (-not (Test-Path (Join-Path $raiz "wrangler.toml"))) { Mal "Abri PowerShell en la carpeta del PANEL (la que tiene wrangler.toml), no la de la app."; return }
Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "src\\index.ts"))) { Mal "No encuentro src\\index.ts en esta carpeta."; return }
$indice = (Leer (Join-Path $raiz "src\\index.ts")).texto
if ((Contar $indice 'function recordatoriosEquipos') -eq 0) { Mal "Falta aplicar primero aplicar-recordatorio-panel.ps1. No toco nada."; return }
if ((Contar $indice 'function abrirApp') -ne 0) { Avi "Esto ya estaba aplicado. No toco nada."; return }
'''
cola = tpl[tpl.index('$descargas = @()'):].replace('.bak-bajar', SUF)
cola = re.sub(r'Ok "LISTO: ojoguard.app/bajar ya funciona."\n', 'Ok "LISTO: el mail de recordatorio ya lleva el boton Abrir Ojo Guard (ojoguard.app/abrir)."\n', cola)
assert 'bak-bajar' not in cola and 'wrangler deploy' in cola and 'boton Abrir Ojo Guard' in cola
total = cabeza + motor_ini + guardas + cambios + cola
assert not [c for c in total if ord(c) > 127]
open(R + 'aplicar-recordatorio-boton-panel.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total), len(filas))
