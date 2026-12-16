# Genera scripts/aplicar-mapa-lote1b-panel.ps1 (panel, SOLO src\panel-mapa.txt): lote 1b parte "panel" de la lista de cambios del 16/12/2026.
# Problema: dentro de la app, el mapa (WebView) le pide la ubicacion a iPhone por su cuenta (navigator.geolocation.watchPosition) y iPhone muestra
# su cartel EN INGLES: "ojo-guard-ms-api.bickluciano.workers.dev would like to use your current location".
# Arreglo: si la app le avisa al mapa que ella ya mide la ubicacion (window.__OJO_APP_UBICACION__) el mapa NO la pide y usa la que le pasa la app
# (window.__ojoPos(...), y window.__ojoPosInicial para la primera). Sin ese aviso (navegador, compu, apps viejas) todo sigue exactamente igual.
# Compatible hacia atras: se puede publicar ANTES de la build de la app. Con una app nueva y este panel viejo el mapa perderia "Donde estoy yo"
# (la app ya no habilita la geolocalizacion de la pagina), asi que primero este panel y despues la build.
import re
R = '/home/user/Murray/scripts/'
tpl = open(R + 'aplicar-bajar-panel.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
SUF = '.bak-16dic2026-lote1b'
def psq(s):
    return "'" + s.replace("'", "''") + "'"
M = 'src\\panel-mapa.txt'
filas = []
def cambio(archivo, rotulo, viejo, nuevo):
    filas.append((archivo, rotulo, viejo, nuevo))

cambio(M, 'ubicacion de quien mira: la da la app dentro de la app',
'''let redibujoPendiente = null;
function seguirMiUbicacion() {
  if (estado.miReloj !== null || !navigator.geolocation) return;''',
'''let redibujoPendiente = null;
/** Dentro de la app, la propia app mide la ubicacion y se la pasa al mapa (window.__ojoPos): asi la pagina no la pide y iPhone no muestra su cartel en ingles. */
function usarPosicionDeLaApp(p) {
  if (!p || !Number.isFinite(Number(p.lat)) || !Number.isFinite(Number(p.lng))) return;
  const lat = Number(p.lat), lng = Number(p.lng);
  estado.yo = { lat, lng, precision: Number(p.precision) || 0 };
  // Igual que con el GPS de la pagina: se redibuja solo si te moviste 25 m o pasaron 15 s.
  const antes = estado.yoDibujado;
  const movio = !antes || Math.hypot((lat - antes.lat) * 111_000, (lng - antes.lng) * 111_000 * Math.cos((lat * Math.PI) / 180)) > 25;
  if (!redibujoPendiente && (movio || Date.now() - antes.en > 15_000)) {
    redibujoPendiente = setTimeout(() => {
      redibujoPendiente = null;
      estado.yoDibujado = { lat, lng, en: Date.now() };
      dibujar();
    }, 800);
  }
}
function seguirMiUbicacion() {
  if (window.__OJO_APP_UBICACION__) {
    window.__ojoPos = usarPosicionDeLaApp;
    if (window.__ojoPosInicial) usarPosicionDeLaApp(window.__ojoPosInicial);
    return;
  }
  if (estado.miReloj !== null || !navigator.geolocation) return;''')

cambio(M, 'dejar de seguir: la app deja de pasar posiciones',
'''  if (estado.miReloj !== null) navigator.geolocation?.clearWatch(estado.miReloj);''',
'''  if (estado.miReloj !== null) navigator.geolocation?.clearWatch(estado.miReloj);
  window.__ojoPos = null;''')

cambios = "$cambios = @(\n" + ',\n'.join("    @(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
cabeza = '''# aplicar-mapa-lote1b-panel.ps1 - Ojo Guard MS: el mapa deja de pedirle la ubicacion a iPhone por su cuenta cuando esta dentro de la app (sin cartel en ingles).
# Cambia SOLO src\\panel-mapa.txt (2 lugares). Compatible con las apps viejas y con el navegador: sin el aviso de la app, todo sigue igual. Respaldo .bak-16dic2026-lote1b. Va en la carpeta del PANEL. Al final publica el panel solo.
'''
i = tpl.index('$ErrorActionPreference'); j = tpl.index('if (-not (Test-Path (Join-Path $raiz "wrangler.toml")))')
motor_ini = tpl[i:j]
guardas = '''if (-not (Test-Path (Join-Path $raiz "wrangler.toml"))) { Mal "Abri PowerShell en la carpeta del PANEL (la que tiene wrangler.toml), no la de la app."; return }
Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "src\\panel-mapa.txt"))) { Mal "No encuentro src\\panel-mapa.txt en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "src\\panel-mapa.txt")).texto '__OJO_APP_UBICACION__') -ne 0) { Avi "Esto ya estaba aplicado. No toco nada."; return }
'''
cola = tpl[tpl.index('$descargas = @()'):].replace('.bak-bajar', SUF)
cola = re.sub(r'Ok "LISTO: ojoguard.app/bajar ya funciona."\n', 'Ok "LISTO: el mapa ya sabe recibir la ubicacion de la app (sin cartel en ingles cuando salga la build nueva)."\n', cola)
assert 'bak-bajar' not in cola and 'wrangler deploy' in cola and 'sin cartel en ingles cuando' in cola
total = cabeza + motor_ini + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡«»±—…']
assert not bad, set(bad)
open(R + 'aplicar-mapa-lote1b-panel.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total), len(filas))
