# Genera scripts/aplicar-verificar-al-pedir-panel.ps1 (panel, src\panel-mapa.txt): cuando alguien sin verificar intenta pedir foto y audio a OTRA persona, el mapa
#  (a) en la app: le manda a la app el aviso {tipo:"verificar_identidad"} (la app nueva abre la verificacion; la vieja lo ignora) y
#  (b) en cualquier lugar: muestra el texto actualizado ("primero confirmamos tu identidad, una sola vez: en la app, Perfil, Verificar identidad").
# Luciano (12/12/2026): la verificacion se pide cuando la persona quiere usar esa funcion, una sola vez hasta que la aprueban. Solo cambia el aviso de ese error; el mapa no se toca.
import re
R = '/home/user/Murray/scripts/'
tpl = open(R + 'aplicar-bajar-panel.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
SUF = '.bak-12dic2026-verificar'
def psq(s):
    return "'" + s.replace("'", "''") + "'"
viejo = 'avisar(error.message === "identity_required" ? "Para pedirle foto y audio a otra persona primero hay que verificar tu identidad desde la app: Configuración, Verificar mi identidad." :'
nuevo = ('if (error.message === "identity_required" && EN_APP && window.ReactNativeWebView && window.ReactNativeWebView.postMessage) {\n'
         '      // Dentro de la app: se le avisa a la app para que ofrezca verificar ahora (la app anterior no entiende este aviso y lo ignora).\n'
         '      try { window.ReactNativeWebView.postMessage(JSON.stringify({ tipo: "verificar_identidad" })); } catch { /* sigue */ }\n'
         '    }\n'
         '    avisar(error.message === "identity_required" ? "Para pedirle foto y audio a otra persona, primero confirmamos tu identidad (una sola vez): en la app, Perfil, Verificar identidad." :')
filas = [('src\\panel-mapa.txt', 'aviso de verificacion al pedir evidencia', viejo, nuevo)]
cambios = "$cambios = @(\n" + ',\n'.join("    @(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
if len(filas) == 1:
    cambios = cambios.replace("$cambios = @(\n    @(", "$cambios = @(\n    ,@(", 1)
assert ",@(" in cambios
cabeza = '''# aplicar-verificar-al-pedir-panel.ps1 - Ojo Guard MS: al intentar pedir foto y audio a otra persona sin estar verificado, el mapa avisa a la app (que abre la verificacion) y el texto dice que se hace una sola vez, desde Perfil.
# Cambia SOLO src\\panel-mapa.txt (solo el aviso de ese error; el mapa no se toca). Respaldo .bak-12dic2026-verificar. Va en la carpeta del PANEL. Requiere aplicar-identidad-didit-panel.ps1. Al final publica el panel solo.
'''
i = tpl.index('$ErrorActionPreference'); j = tpl.index('if (-not (Test-Path (Join-Path $raiz "wrangler.toml")))')
motor_ini = tpl[i:j]
guardas = '''if (-not (Test-Path (Join-Path $raiz "wrangler.toml"))) { Mal "Abri PowerShell en la carpeta del PANEL (la que tiene wrangler.toml), no la de la app."; return }
Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "src\\panel-mapa.txt"))) { Mal "No encuentro src\\panel-mapa.txt en esta carpeta."; return }
$mapaTxt = (Leer (Join-Path $raiz "src\\panel-mapa.txt")).texto
if ((Contar $mapaTxt 'identity_required') -eq 0) { Mal "Falta aplicar primero aplicar-identidad-didit-panel.ps1. No toco nada."; return }
if ((Contar $mapaTxt 'tipo: "verificar_identidad"') -ne 0) { Avi "Esto ya estaba aplicado. No toco nada."; return }
'''
cola = tpl[tpl.index('$descargas = @()'):].replace('.bak-bajar', SUF)
cola = re.sub(r'Ok "LISTO: ojoguard.app/bajar ya funciona."\n', 'Ok "LISTO: el aviso de verificacion del mapa ya esta publicado (la app lo aprovecha desde la proxima build)."\n', cola)
assert 'bak-bajar' not in cola and 'wrangler deploy' in cola and 'aviso de verificacion del mapa' in cola
total = cabeza + motor_ini + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡']
assert not bad, set(bad)
open(R + 'aplicar-verificar-al-pedir-panel.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total))
