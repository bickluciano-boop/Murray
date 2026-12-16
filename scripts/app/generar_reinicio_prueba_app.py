# Genera scripts/aplicar-reinicio-prueba-app.ps1 (app, PROXIMA build iPhone): "Reiniciar como cliente nuevo", SOLO PARA PRUEBAS.
# Luciano (16/12/2026): para probar la app de punta a punta como un cliente nuevo, al desinstalar y reinstalar en iPhone la app "se acuerda" (el llavero/Keychain sobrevive).
# Que hace: se activa manteniendo apretado 2,5 segundos el enlace chico "Borrar mi cuenta..." (en Perfil). Abre la misma confirmacion (hay que escribir BORRAR), pero con el titulo
#   "Reiniciar como cliente nuevo (prueba)" y, ademas de borrar la cuenta en el servidor y AsyncStorage (igual que siempre), borra las 5 claves que la app guarda en SecureStore (llavero).
# Para un cliente comun NO cambia nada: el toque normal sigue haciendo lo de siempre y el llavero queda como estaba.
# Cambia SOLO src\BorrarCuenta.tsx (el REAL de Luciano, pegado el 16/12/2026). Sin cambios en el panel: usa el endpoint que ya existe (POST /api/native/account/delete).
import re
R = '/home/user/Murray/scripts/'
base = open(R + 'aplicar-version-captura-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
SUF = '.bak-16dic2026-reinicio'
def psq(s):
    return "'" + s.replace("'", "''") + "'"
F = 'src\\BorrarCuenta.tsx'
filas = []
def cambio(rotulo, viejo, nuevo):
    filas.append((F, rotulo, viejo, nuevo))

cambio('importa SecureStore',
 'import AsyncStorage from "@react-native-async-storage/async-storage";',
 'import AsyncStorage from "@react-native-async-storage/async-storage";\n'
 'import * as SecureStore from "expo-secure-store";')

cambio('lista de claves del llavero',
 'const PALABRA = "BORRAR";',
 'const PALABRA = "BORRAR";\n'
 '// SOLO PARA PRUEBAS ("Reiniciar como cliente nuevo": se activa manteniendo apretado el enlace "Borrar mi cuenta..."). En iPhone el llavero sobrevive a desinstalar la app,\n'
 '// asi que ademas de borrar la cuenta se borran estas claves, para que la app arranque como la primera vez. Si se agrega otra clave en SecureStore, hay que sumarla aca.\n'
 'const CLAVES_LLAVERO = [\n'
 '  "ojo-guard-native-device-id-v1",\n'
 '  "ojo-guard-native-enrollment-v1",\n'
 '  "ojo-guard-native-settings-v1",\n'
 '  "ojo-guard-last-server-contact-v1",\n'
 '  "ojo-guard-sos-link-key-v1",\n'
 '];')

cambio('limpiarTelefono recibe el modo prueba',
 'async function limpiarTelefono() {',
 'async function limpiarTelefono(modoPrueba: boolean) {')

cambio('en modo prueba borra el llavero',
 '  await AsyncStorage.clear().catch(() => undefined);',
 '  await AsyncStorage.clear().catch(() => undefined);\n'
 '  if (modoPrueba) {\n'
 '    for (const clave of CLAVES_LLAVERO) await SecureStore.deleteItemAsync(clave).catch(() => undefined);\n'
 '  }')

cambio('estado del modo prueba',
 '  const [terminado, setTerminado] = useState<"completo" | "parcial" | null>(null);',
 '  const [terminado, setTerminado] = useState<"completo" | "parcial" | null>(null);\n'
 '  // Modo prueba: se activa manteniendo apretado el enlace "Borrar mi cuenta..." (el toque normal no lo activa).\n'
 '  const [modoPrueba, setModoPrueba] = useState(false);')

cambio('confirmar pasa el modo prueba',
 '      await limpiarTelefono();',
 '      await limpiarTelefono(modoPrueba);')

cambio('enlace: toque normal y apretar largo',
 'onPress={() => setAbierto(true)} style={{ alignItems: "center", marginBottom: 6, paddingVertical: 14 }}>',
 'delayLongPress={2500} onLongPress={() => { setModoPrueba(true); setAbierto(true); }} onPress={() => { setModoPrueba(false); setAbierto(true); }} style={{ alignItems: "center", marginBottom: 6, paddingVertical: 14 }}>')

cambio('titulo en modo prueba',
 '        Borrar mi cuenta\n      </Text>',
 '        {modoPrueba ? "Reiniciar como cliente nuevo (prueba)" : "Borrar mi cuenta"}\n      </Text>')

cambio('aviso del modo prueba',
 '        Borra para siempre todo lo tuyo en Ojo Guard. No se puede deshacer.\n      </Text>',
 '        Borra para siempre todo lo tuyo en Ojo Guard. No se puede deshacer.\n'
 '      </Text>\n'
 '      {modoPrueba ? (\n'
 '        <Text style={{ color: rojo, fontSize: 13.5, lineHeight: 20, marginTop: 8, fontWeight: "700" }}>\n'
 '          Modo prueba: además borra lo que esta app guarda en el llavero de este teléfono, para que arranque como la primera vez.\n'
 '        </Text>\n'
 '      ) : null}')

cambios = "$cambios = @(\n" + ',\n'.join(("    ," if len(filas) == 1 else "    ") + "@(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
cola = base[base.index('$descargas = @()'):].replace('.bak-version', SUF)
MENSAJE = 'LISTO: la app compila bien. Reiniciar como cliente nuevo (solo pruebas): sale en la PROXIMA build de iPhone.'
cola = re.sub(r'Ok "LISTO: la app compila bien\. Sale en la PROXIMA build[^"]*"', 'Ok "%s"' % MENSAJE, cola)
assert MENSAJE in cola
cabeza = '''# aplicar-reinicio-prueba-app.ps1 - App (PROXIMA build iPhone): "Reiniciar como cliente nuevo", SOLO PARA PRUEBAS. Se activa manteniendo apretado 2,5 segundos el enlace chico "Borrar mi cuenta..." (Perfil).
# Hace lo mismo que "Borrar mi cuenta" (hay que escribir BORRAR) y ademas borra lo que la app guarda en el llavero del iPhone, que sobrevive a desinstalar. El toque normal NO cambia nada para un cliente comun.
# Cambia SOLO src\\BorrarCuenta.tsx (respaldo .bak-16dic2026-reinicio). Va en la carpeta de la APP. No toca el panel.
'''
guardas = '''Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "src\\BorrarCuenta.tsx"))) { Mal "No encuentro src\\BorrarCuenta.tsx en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "src\\BorrarCuenta.tsx")).texto 'CLAVES_LLAVERO') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
'''
total = cabeza + base[i0:j0] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›•']
assert not bad, set(bad)
open(R + 'aplicar-reinicio-prueba-app.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total), len(filas))
