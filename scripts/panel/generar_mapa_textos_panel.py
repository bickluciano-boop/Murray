# Genera scripts/aplicar-mapa-textos-panel.ps1 (panel, src\panel-mapa.txt): textos del mapa cuando un telefono no responde. SOLO textos; el mapa no se toca.
# Luciano (12/12/2026): el telefono de Guido no da senal desde el 1/12; "Ubicar ahora" muestra "No se pudo: location_timeout" y el cartel "Conectando con el telefono..." queda fijo.
#  - Un error de una orden ya no se muestra como codigo: location_timeout dice "el telefono no respondio (puede estar apagado o sin internet)".
#  - Seguir en vivo: si despues de esperar el telefono no contesto, el cartel dice que no responde (antes quedaba "Conectando..." para siempre).
import re
R = '/home/user/Murray/scripts/'
tpl = open(R + 'aplicar-bajar-panel.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
SUF = '.bak-12dic2026-textos'
def psq(s):
    return "'" + s.replace("'", "''") + "'"
V1 = '''  capture_already_running: "el teléfono ya estaba sacando otra foto.",
};'''
N1 = V1 + '''

// Errores de una orden (ubicar, hacer sonar) dichos en palabras: antes se mostraba el codigo tal cual.
const MOTIVOS_ORDEN = {
  location_timeout: "el teléfono no respondió. Puede estar apagado o sin internet.",
};'''
V2 = '      if (c.status === "failed") { avisar(c.error ? `No se pudo: ${c.error}` : `${Aparato} no pudo completar la orden.`); break; }'
N2 = '      if (c.status === "failed") { avisar(c.error ? `No se pudo: ${MOTIVOS_ORDEN[String(c.error).split(":")[0]] || c.error}` : `${Aparato} no pudo completar la orden.`); break; }'
V3 = '''      dibujar();
      return;
    }
  }
}

async function detenerVivo() {'''
N3 = '''      dibujar();
      return;
    }
  }
  // Si despues de esperar el telefono no contesto, se dice en vez de dejar "Conectando..." para siempre (la orden se sigue renovando por si se conecta).
  if (estado.vivo?.id === id && String(estado.vivo.texto || "").startsWith("Conectando")) {
    estado.vivo.texto = "El teléfono no responde: puede estar apagado o sin internet.";
    dibujar();
  }
}

async function detenerVivo() {'''
filas = [('src\\panel-mapa.txt', 'errores de ordenes en palabras', V1, N1),
         ('src\\panel-mapa.txt', 'el error de una orden usa las palabras', V2, N2),
         ('src\\panel-mapa.txt', 'seguir en vivo: dice que no responde', V3, N3)]
cambios = "$cambios = @(\n" + ',\n'.join("    @(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
cabeza = '''# aplicar-mapa-textos-panel.ps1 - Ojo Guard MS: cuando un telefono no responde, el mapa lo dice en palabras ("el telefono no respondio, puede estar apagado o sin internet") y el cartel "Conectando..." deja de quedar fijo.
# Cambia SOLO textos de src\\panel-mapa.txt (el mapa no se toca). Respaldo .bak-12dic2026-textos. Va en la carpeta del PANEL. Al final publica el panel solo.
'''
i = tpl.index('$ErrorActionPreference'); j = tpl.index('if (-not (Test-Path (Join-Path $raiz "wrangler.toml")))')
motor_ini = tpl[i:j]
guardas = '''if (-not (Test-Path (Join-Path $raiz "wrangler.toml"))) { Mal "Abri PowerShell en la carpeta del PANEL (la que tiene wrangler.toml), no la de la app."; return }
Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "src\\panel-mapa.txt"))) { Mal "No encuentro src\\panel-mapa.txt en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "src\\panel-mapa.txt")).texto 'const MOTIVOS_ORDEN') -ne 0) { Avi "Esto ya estaba aplicado. No toco nada."; return }
'''
cola = tpl[tpl.index('$descargas = @()'):].replace('.bak-bajar', SUF)
cola = re.sub(r'Ok "LISTO: ojoguard.app/bajar ya funciona."\n', 'Ok "LISTO: el mapa ahora dice en palabras cuando un telefono no responde."\n', cola)
assert 'bak-bajar' not in cola and 'wrangler deploy' in cola and 'dice en palabras' in cola
total = cabeza + motor_ini + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡']
assert not bad, set(bad)
open(R + 'aplicar-mapa-textos-panel.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total))
