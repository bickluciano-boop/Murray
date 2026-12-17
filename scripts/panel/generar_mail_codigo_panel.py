# Genera scripts/aplicar-mail-codigo-panel.ps1 (panel, src\index.ts, SIN build de la app): el mail con el codigo de ingreso dice "Tu codigo para entrar a Ojo Guard" y ya no nombra a "Ojo Guard MS" ni dice "vincular".
# Luciano (16-17/12/2026), de su lista "Mail del codigo". El idioma del mail ya sale marcado como espanol (Content-Language y lang="es" en el envio): no se toca. Sale por la misma funcion sendCode para la app y para el panel.
# Los textos del archivo estan en UTF-8 (PowerShell 5 los muestra con simbolos raros, es solo la pantalla). Al final PUBLICA el panel (wrangler deploy): solo con el OK de Luciano.
import re
R = '/home/user/Murray/scripts/'
tpl = open(R + 'aplicar-mapa-audio-android-panel.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
SUF = '.bak-17dic2026-mail'
def psq(s):
    return "'" + s.replace("'", "''") + "'"
A1 = 'subject: linking ? "Código para vincular tu teléfono a Ojo Guard MS" : "Tu código de Ojo Guard",'
B1 = 'subject: "Tu código para entrar a Ojo Guard",'
A2 = '${linking ? "Úsalo en la aplicación para vincular este teléfono con Ojo Guard MS." : "Úsalo para autorizar el acceso a Ojo Guard MS."}'
B2 = '${linking ? "Usalo en la aplicación para entrar a Ojo Guard." : "Usalo para entrar al panel de Ojo Guard."}'
pares = [(A1, B1), (A2, B2)]
nombres = ['asunto del mail: Tu codigo para entrar a Ojo Guard', 'texto del mail sin "vincular" ni "Ojo Guard MS"']
filas = [('src\\index.ts', n, a, b) for n, (a, b) in zip(nombres, pares)]
cambios = "$cambios = @(\n" + ',\n'.join("    @(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
cabeza = '''# aplicar-mail-codigo-panel.ps1 - Ojo Guard MS (panel): el mail con el codigo de ingreso dice "Tu codigo para entrar a Ojo Guard"; ya no dice "vincular tu telefono" ni nombra a "Ojo Guard MS".
# Cambia src\\index.ts (respaldo .bak-17dic2026-mail). Va en la carpeta del PANEL (la que tiene wrangler.toml). Sin build de la app. Al final PUBLICA el panel (wrangler deploy).
'''
i = tpl.index('$ErrorActionPreference'); j = tpl.index('if (-not (Test-Path (Join-Path $raiz "wrangler.toml")))')
guardas = '''if (-not (Test-Path (Join-Path $raiz "wrangler.toml"))) { Mal "Abri PowerShell en la carpeta del PANEL (la que tiene wrangler.toml), no la de la app."; return }
Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "src\\index.ts"))) { Mal "No encuentro src\\index.ts en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "src\\index.ts")).texto 'subject: "Tu código para entrar a Ojo Guard",') -ne 0) { Avi "Esto ya estaba aplicado. No toco nada."; return }
'''
cola = tpl[tpl.index('$descargas = @()'):].replace('.bak-audioandroid', SUF)
cola = re.sub(r'Ok "LISTO: el panel quedo publicado\..*"\n', 'Ok "LISTO: el panel quedo publicado. El mail del codigo dice Tu codigo para entrar a Ojo Guard, sin vincular y sin Ojo Guard MS."\n', cola)
assert 'bak-audioandroid' not in cola and 'wrangler deploy' in cola and 'sin vincular' in cola
total = cabeza + tpl[i:j] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—‹›✓']
assert not bad, set(bad)
open(R + 'aplicar-mail-codigo-panel.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\r\n', '\n').replace('\n', '\r\n'))
print('ok', len(total), len(filas))
