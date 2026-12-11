# Genera scripts/aplicar-recordatorio-12h-panel.ps1: el recordatorio de configuracion espera 12 horas (antes 24) desde que se registra el equipo. Solo cambia ese numero; src\index.ts.
import re
R = '/home/user/Murray/scripts/'
tpl = open(R + 'aplicar-bajar-panel.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
SUF = '.bak-11dic2026-recordatorio3'
def psq(s):
    return "'" + s.replace("'", "''") + "'"
ns = {}
exec(open(R + 'panel/generar_recordatorio_panel.py', encoding='utf-8').read().split('\nfilas = []')[0], ns)
viejo = '    const hasta = new Date(Date.now() - 24 * 3600 * 1000).toISOString();'
nuevo = '    const hasta = new Date(Date.now() - 12 * 3600 * 1000).toISOString();'
assert ns['FUNCIONES'].count(viejo) == 1
filas = [('src\\index.ts', 'recordatorio: espera de 12 horas', viejo, nuevo)]
cambios = "$cambios = @(\n" + ',\n'.join("    @(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
if len(filas) == 1:
    cambios = cambios.replace("$cambios = @(\n    @(", "$cambios = @(\n    ,@(", 1)
assert ",@(" in cambios
cabeza = '''# aplicar-recordatorio-12h-panel.ps1 - Ojo Guard MS: el mail de recordatorio de configuracion espera 12 horas (antes 24) desde que se registra el equipo. Solo cambia ese numero.
# Cambia SOLO src\\index.ts (respaldo .bak-11dic2026-recordatorio3). Va en la carpeta del PANEL. Requiere aplicar-recordatorio-panel.ps1. Al final publica el panel solo.
'''
i = tpl.index('$ErrorActionPreference'); j = tpl.index('if (-not (Test-Path (Join-Path $raiz "wrangler.toml")))')
motor_ini = tpl[i:j]
guardas = '''if (-not (Test-Path (Join-Path $raiz "wrangler.toml"))) { Mal "Abri PowerShell en la carpeta del PANEL (la que tiene wrangler.toml), no la de la app."; return }
Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "src\\index.ts"))) { Mal "No encuentro src\\index.ts en esta carpeta."; return }
$indice = (Leer (Join-Path $raiz "src\\index.ts")).texto
if ((Contar $indice 'function recordatoriosEquipos') -eq 0) { Mal "Falta aplicar primero aplicar-recordatorio-panel.ps1. No toco nada."; return }
if ((Contar $indice 'const hasta = new Date(Date.now() - 12 * 3600 * 1000)') -ne 0) { Avi "Esto ya estaba aplicado. No toco nada."; return }
'''
cola = tpl[tpl.index('$descargas = @()'):].replace('.bak-bajar', SUF)
cola = re.sub(r'Ok "LISTO: ojoguard.app/bajar ya funciona."\n', 'Ok "LISTO: el recordatorio ahora espera 12 horas."\n', cola)
assert 'bak-bajar' not in cola and 'wrangler deploy' in cola and 'espera 12 horas' in cola
total = cabeza + motor_ini + guardas + cambios + cola
assert not [c for c in total if ord(c) > 127]
open(R + 'aplicar-recordatorio-12h-panel.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total))
