# Genera scripts/aplicar-clave-directa-app.ps1 (app, PROXIMA build): con la clave correcta se entra directo a Ajustes, sin un segundo aviso de Face ID.
# Luciano (18/12/2026, iPhone de prueba, build 89): la clave numerica se escribia bien pero despues la app pedia OTRA vez la cara ("Abrir Modo Seguro de Ojo Guard");
# si no se ponia la cara, el teclado se vaciaba en silencio y parecia que la clave no servia. Regla pedida por Luciano: la cara o la clave abren cada una por si sola;
# un error de tipeo se perdona; desde el segundo error se saca foto delantera, trasera y audio (eso ya funciona asi y NO se toca).
import re
R = '/home/user/Murray/scripts/'
base = open(R + 'aplicar-version-captura-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
SUF = '.bak-18dic2026-clavedirecta'
def psq(s):
    return "'" + s.replace("'", "''") + "'"
AP = 'App.tsx'

VIEJO = '''  async function openOwnerSettings() {
    const hasHardware = await LocalAuthentication.hasHardwareAsync().catch(() => false);
    const enrolled = await LocalAuthentication.isEnrolledAsync().catch(() => false);
    if (!hasHardware || !enrolled) {
      Alert.alert(
        "Configura un acceso seguro",
        "Para abrir Modo Seguro, primero configura huella, rostro o PIN de bloqueo en este teléfono.",
      );
      setEnteredPin("");
      return;
    }
    const authentication = await LocalAuthentication.authenticateAsync({
      promptMessage: "Abrir Modo Seguro de Ojo Guard",
      cancelLabel: "Cancelar",
      fallbackLabel: "Usar PIN del teléfono",
      disableDeviceFallback: false,
      biometricsSecurityLevel: "strong",
    }).catch(() => ({ success: false }));
    if (!authentication.success) {
      setEnteredPin("");
      return;
    }
    await continuarComoDueno();
  }
'''
NUEVO = '''  async function openOwnerSettings() {
    // La clave correcta ya es la prueba: entra directo, sin pedir otra vez la cara.
    // (Antes habia un segundo aviso del sistema; si no se pasaba, el teclado se vaciaba en silencio.)
    await continuarComoDueno();
  }
'''
PARES = [('clave correcta: entra directo, sin segundo aviso de Face ID', VIEJO, NUEVO)]
filas = [(AP, t, v, n) for (t, v, n) in PARES]
cambios = "$cambios = @(\n" + ',\n'.join("    @(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
# una sola fila: coma inicial para que PowerShell la trate como lista de filas
cambios = cambios.replace("$cambios = @(\n    @(", "$cambios = @(\n    ,@(", 1)
i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
cola = base[base.index('$descargas = @()'):].replace('.bak-version', SUF)
MENSAJE = 'LISTO: la app compila bien. Con la clave correcta se entra directo, sin segundo Face ID (sale en la PROXIMA build, Android e iPhone).'
cola = re.sub(r'Ok "LISTO: la app compila bien\. Sale en la PROXIMA build[^"]*"', lambda m: 'Ok "%s"' % MENSAJE, cola)
assert MENSAJE in cola
cabeza = '''# aplicar-clave-directa-app.ps1 - App (PROXIMA build, Android e iPhone): con la clave correcta se entra directo a Ajustes, sin un segundo aviso de Face ID.
# Cambia App.tsx (respaldo .bak-18dic2026-clavedirecta). Va en la carpeta de la APP (la que tiene app.json).
'''
guardas = '''Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "App.tsx"))) { Mal "No encuentro App.tsx en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "App.tsx")).texto 'La clave correcta ya es la prueba') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
'''
total = cabeza + base[i0:j0] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›•®']
assert not bad, set(bad)
open(R + 'aplicar-clave-directa-app.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total), len(filas))
