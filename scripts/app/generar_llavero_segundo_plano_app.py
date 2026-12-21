# Genera scripts/aplicar-llavero-segundo-plano-app.ps1 (app, PROXIMA build iPhone): el segundo plano del iPhone BLOQUEADO puede leer el vinculo con el panel.
# Por que (21/12/2026): el vinculo (enrollment) y los ajustes se guardaban en el llavero con "solo con el iPhone desbloqueado". Con el iPhone bloqueado iOS despierta la app
#   (la prueba de las 19:09, 19:15 y 19:26 lo mostro 3 de 3) pero la lectura falla (KeyChainException: User interaction is not allowed), la tarea muere antes de pedir las
#   ordenes (nunca aparece "commands-fetched" en el historial) y "Ubicar ahora" vence a los 45 s. Ademas la ubicacion familiar APAGA el seguimiento si no puede leer el vinculo.
# Que hace (6 archivos de la app):
#   src\remoteStorage.ts     el vinculo pasa a una clave NUEVA (-v2) con "despues del primer desbloqueo"; se copia solo desde la vieja la primera vez que se abre la app.
#   src\lastServerContact.ts el ultimo contacto tambien (clave -v2).
#   src\storage.ts           copia SIN SECRETOS de los ajustes (solo ubicacion activada y mensaje de recuperacion) para el segundo plano. Los PIN NO cambian.
#   src\backgroundRemoteTask.ts  usa esa copia en la ubicacion y en la sincronizacion de segundo plano.
#   src\familyLocation.ts    si el llavero no se puede leer, NO apaga el seguimiento de ubicacion (solo lo apaga si la lectura anduvo y no hay vinculo).
#   src\BorrarCuenta.tsx     suma las claves nuevas a la lista que borra "Reiniciar como cliente nuevo".
# Anclas: todos los textos viejos salen de lo que Luciano pego el 21/12/2026 (archivos completos: remoteStorage, storage, lastServerContact; trozos del resto).
import re
R = '/home/user/Murray/scripts/'
base = open(R + 'aplicar-version-captura-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
SUF = '.bak-21dic2026-llavero'
def psq(s):
    return "'" + s.replace("'", "''") + "'"
filas = []
def cambio(archivo, rotulo, viejo, nuevo):
    filas.append((archivo, rotulo, viejo, nuevo))

# ---------------------------------------------------------------- src\remoteStorage.ts
F = 'src\\remoteStorage.ts'
cambio(F, 'clave nueva del vinculo',
 'const ENROLLMENT_KEY = "ojo-guard-native-enrollment-v1";',
 'const ENROLLMENT_KEY = "ojo-guard-native-enrollment-v1";\n'
 '// 21/12/2026: el vinculo con el panel ahora se guarda en esta clave NUEVA con la opcion "despues del primer desbloqueo". La vieja (ENROLLMENT_KEY) era "solo con el iPhone\n'
 '// desbloqueado": con el iPhone bloqueado el segundo plano no la podia leer, asi que no podia pedir ordenes ni mandar la ubicacion (KeyChainException: User interaction is not allowed).\n'
 '// La vieja se sigue leyendo y se copia a la nueva la primera vez que se abre la app con esta version.\n'
 'const ENROLLMENT_KEY_V2 = "ojo-guard-native-enrollment-v2";')

cambio(F, 'lee la clave nueva y migra la vieja',
 'export async function loadNativeEnrollment(): Promise<NativeEnrollment | null> {\n'
 '  const value = await SecureStore.getItemAsync(ENROLLMENT_KEY);\n'
 '  if (!value) return null;\n'
 '  try {\n'
 '    const enrollment = JSON.parse(value) as NativeEnrollment;\n'
 '    if (!enrollment.deviceId || !enrollment.accessToken) return null;\n'
 '    return enrollment;\n'
 '  } catch {\n'
 '    return null;\n'
 '  }\n'
 '}',
 'function leerVinculo(value: string | null): NativeEnrollment | null {\n'
 '  if (!value) return null;\n'
 '  try {\n'
 '    const enrollment = JSON.parse(value) as NativeEnrollment;\n'
 '    if (!enrollment.deviceId || !enrollment.accessToken) return null;\n'
 '    return enrollment;\n'
 '  } catch {\n'
 '    return null;\n'
 '  }\n'
 '}\n'
 '\n'
 'export async function loadNativeEnrollment(): Promise<NativeEnrollment | null> {\n'
 '  const nuevo = leerVinculo(await SecureStore.getItemAsync(ENROLLMENT_KEY_V2));\n'
 '  if (nuevo) return nuevo;\n'
 '  // Todavia no se copio: se lee la vieja (solo anda con el iPhone desbloqueado, igual que antes) y se copia a la nueva. La vieja queda, por si hay que volver a una version anterior.\n'
 '  const viejo = leerVinculo(await SecureStore.getItemAsync(ENROLLMENT_KEY));\n'
 '  if (viejo) {\n'
 '    await SecureStore.setItemAsync(ENROLLMENT_KEY_V2, JSON.stringify(viejo), {\n'
 '      keychainAccessible: SecureStore.AFTER_FIRST_UNLOCK_THIS_DEVICE_ONLY,\n'
 '    }).catch(() => undefined);\n'
 '  }\n'
 '  return viejo;\n'
 '}')

cambio(F, 'guarda en la clave nueva',
 'export async function saveNativeEnrollment(enrollment: NativeEnrollment) {\n'
 '  await SecureStore.setItemAsync(ENROLLMENT_KEY, JSON.stringify(enrollment), {\n'
 '    keychainAccessible: SecureStore.WHEN_UNLOCKED_THIS_DEVICE_ONLY,\n'
 '  });\n'
 '}',
 'export async function saveNativeEnrollment(enrollment: NativeEnrollment) {\n'
 '  await SecureStore.setItemAsync(ENROLLMENT_KEY_V2, JSON.stringify(enrollment), {\n'
 '    keychainAccessible: SecureStore.AFTER_FIRST_UNLOCK_THIS_DEVICE_ONLY,\n'
 '  });\n'
 '  // Se borra la vieja para que no "resucite" un vinculo anterior. Si no se puede, no pasa nada: la nueva manda.\n'
 '  await SecureStore.deleteItemAsync(ENROLLMENT_KEY).catch(() => undefined);\n'
 '}')

cambio(F, 'al desvincular borra las dos',
 '  await SecureStore.deleteItemAsync(ENROLLMENT_KEY);',
 '  await SecureStore.deleteItemAsync(ENROLLMENT_KEY_V2);\n'
 '  await SecureStore.deleteItemAsync(ENROLLMENT_KEY);')

# ---------------------------------------------------------------- src\lastServerContact.ts
F = 'src\\lastServerContact.ts'
cambio(F, 'clave nueva del ultimo contacto',
 'const KEY = "ojo-guard-last-server-contact-v1";',
 'const KEY = "ojo-guard-last-server-contact-v1";\n'
 '// 21/12/2026: clave nueva con "despues del primer desbloqueo", para que el ultimo contacto tambien se anote con el iPhone bloqueado.\n'
 'const KEY_V2 = "ojo-guard-last-server-contact-v2";')
cambio(F, 'guarda en la clave nueva',
 '    await SecureStore.setItemAsync(KEY, new Date().toISOString());',
 '    await SecureStore.setItemAsync(KEY_V2, new Date().toISOString(), {\n'
 '      keychainAccessible: SecureStore.AFTER_FIRST_UNLOCK_THIS_DEVICE_ONLY,\n'
 '    });')
cambio(F, 'lee la nueva y si no la vieja',
 '    return await SecureStore.getItemAsync(KEY);',
 '    return (await SecureStore.getItemAsync(KEY_V2)) ?? (await SecureStore.getItemAsync(KEY));')

# ---------------------------------------------------------------- src\storage.ts
F = 'src\\storage.ts'
cambio(F, 'copia sin secretos para el segundo plano',
 'const SETTINGS_KEY = "ojo-guard-native-settings-v1";',
 'const SETTINGS_KEY = "ojo-guard-native-settings-v1";\n'
 '// 21/12/2026: los ajustes completos (con los PIN) se guardan "solo con el iPhone desbloqueado" y siguen igual. Pero el segundo plano necesita dos cosas con el iPhone BLOQUEADO:\n'
 '// si la ubicacion esta activada y el mensaje de recuperacion del Modo perdido. Esas tres cosas NO son secretas, asi que se guardan aparte en una copia chica con "despues del primer\n'
 '// desbloqueo". Si se agrega algo mas al segundo plano que lea los ajustes, hay que sumarlo aca (y NUNCA poner los PIN ni el correo en esta copia).\n'
 'const SETTINGS_BG_KEY = "ojo-guard-native-settings-bg-v1";\n'
 '\n'
 'export type AjustesSegundoPlano = Pick<GuardSettings, "locationEnabled" | "recoveryMessage" | "recoveryContact">;\n'
 '\n'
 'async function guardarCopiaSegundoPlano(settings: GuardSettings) {\n'
 '  try {\n'
 '    const copia: AjustesSegundoPlano = {\n'
 '      locationEnabled: settings.locationEnabled,\n'
 '      recoveryMessage: settings.recoveryMessage,\n'
 '      recoveryContact: settings.recoveryContact,\n'
 '    };\n'
 '    await SecureStore.setItemAsync(SETTINGS_BG_KEY, JSON.stringify(copia), {\n'
 '      keychainAccessible: SecureStore.AFTER_FIRST_UNLOCK_THIS_DEVICE_ONLY,\n'
 '    });\n'
 '  } catch {\n'
 '    // Es una copia de ayuda: si no se puede guardar, los ajustes de verdad siguen intactos.\n'
 '  }\n'
 '}')
cambio(F, 'al cargar con exito, actualiza la copia',
 '    return stored;',
 '    await guardarCopiaSegundoPlano(stored);\n'
 '    return stored;')
cambio(F, 'al guardar, actualiza la copia y lectura para el segundo plano',
 'export async function saveSettings(settings: GuardSettings) {\n'
 '  await SecureStore.setItemAsync(SETTINGS_KEY, JSON.stringify(settings), {\n'
 '    keychainAccessible: SecureStore.WHEN_UNLOCKED_THIS_DEVICE_ONLY,\n'
 '  });\n'
 '}',
 'export async function saveSettings(settings: GuardSettings) {\n'
 '  await SecureStore.setItemAsync(SETTINGS_KEY, JSON.stringify(settings), {\n'
 '    keychainAccessible: SecureStore.WHEN_UNLOCKED_THIS_DEVICE_ONLY,\n'
 '  });\n'
 '  await guardarCopiaSegundoPlano(settings);\n'
 '}\n'
 '\n'
 '/**\n'
 ' * Lo unico de los ajustes que necesita el segundo plano, leido de la copia sin secretos (anda con el iPhone bloqueado).\n'
 ' * Si todavia no hay copia (no se abrio la app con esta version), prueba con la lectura completa: anda con el iPhone desbloqueado y en Android.\n'
 ' */\n'
 'export async function loadSettingsParaSegundoPlano(): Promise<AjustesSegundoPlano | null> {\n'
 '  try {\n'
 '    const value = await SecureStore.getItemAsync(SETTINGS_BG_KEY);\n'
 '    if (value) return JSON.parse(value) as AjustesSegundoPlano;\n'
 '  } catch {\n'
 '    // Sin copia o ilegible: se sigue con la lectura completa de abajo.\n'
 '  }\n'
 '  return loadSettings();\n'
 '}')

# ---------------------------------------------------------------- src\backgroundRemoteTask.ts
F = 'src\\backgroundRemoteTask.ts'
cambio(F, 'ubicacion en segundo plano usa la copia',
 'async function backgroundLocation(): Promise<CapturedLocation | null> {\n'
 '  const settings = await loadSettings();\n'
 '  if (!settings?.locationEnabled) throw new Error("location_disabled");',
 '// 21/12/2026: con el iPhone bloqueado los ajustes completos (tienen los PIN) no se pueden leer, y la tarea moria ahi antes de pedir las ordenes. Esta lectura trae SOLO lo que necesita\n'
 '// el segundo plano (ubicacion activada y mensaje de recuperacion), de una copia sin secretos. Se importa aca adentro para no tocar la lista de imports de arriba.\n'
 'async function ajustesDeSegundoPlano() {\n'
 '  const { loadSettingsParaSegundoPlano } = await import("./storage");\n'
 '  return loadSettingsParaSegundoPlano();\n'
 '}\n'
 '\n'
 'async function backgroundLocation(): Promise<CapturedLocation | null> {\n'
 '  const settings = await ajustesDeSegundoPlano();\n'
 '  if (!settings?.locationEnabled) throw new Error("location_disabled");')
cambio(F, 'sincronizacion de segundo plano usa la copia',
 '  const settings = await loadSettings();\n'
 '  // La pantalla de Modo perdido tiene que volver aunque no haya inscripcion y',
 '  const settings = await ajustesDeSegundoPlano();\n'
 '  // La pantalla de Modo perdido tiene que volver aunque no haya inscripcion y')

# ---------------------------------------------------------------- src\familyLocation.ts
F = 'src\\familyLocation.ts'
cambio(F, 'no apagar el seguimiento si el llavero no se puede leer',
 '    const enrollment = await loadNativeEnrollment().catch(() => null);\n'
 '    if (!enrollment) {\n'
 '      await Location.stopLocationUpdatesAsync(TAREA_FAMILIA).catch(() => undefined);\n'
 '      return;\n'
 '    }',
 '    // 21/12/2026: antes un error al leer el llavero (iPhone bloqueado) se confundia con "no hay vinculo" y APAGABA el seguimiento, que recien volvia al abrir la app.\n'
 '    // Ahora solo se apaga si la lectura anduvo y de verdad no hay vinculo; si la lectura falla, se salta este punto y el seguimiento sigue.\n'
 '    const lectura = await loadNativeEnrollment().then(\n'
 '      (vinculo) => ({ leido: true as const, vinculo }),\n'
 '      () => ({ leido: false as const, vinculo: null }),\n'
 '    );\n'
 '    if (!lectura.leido) return;\n'
 '    const enrollment = lectura.vinculo;\n'
 '    if (!enrollment) {\n'
 '      await Location.stopLocationUpdatesAsync(TAREA_FAMILIA).catch(() => undefined);\n'
 '      return;\n'
 '    }')

# ---------------------------------------------------------------- src\BorrarCuenta.tsx
F = 'src\\BorrarCuenta.tsx'
cambio(F, 'claves nuevas en la lista del llavero',
 '  "ojo-guard-last-server-contact-v1",\n'
 '  "ojo-guard-sos-link-key-v1",\n'
 '];',
 '  "ojo-guard-last-server-contact-v1",\n'
 '  "ojo-guard-last-server-contact-v2",\n'
 '  "ojo-guard-native-enrollment-v2",\n'
 '  "ojo-guard-native-settings-bg-v1",\n'
 '  "ojo-guard-sos-link-key-v1",\n'
 '];')

cambios = "$cambios = @(\n" + ',\n'.join(("    ," if len(filas) == 1 else "    ") + "@(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
cola = base[base.index('$descargas = @()'):].replace('.bak-version', SUF)
MENSAJE = 'LISTO: la app compila bien. El llavero para el segundo plano del iPhone bloqueado sale en la PROXIMA build de iPhone. Despues de instalarla, abri la app una vez (con el iPhone desbloqueado) para que copie el vinculo.'
cola = re.sub(r'Ok "LISTO: la app compila bien\. Sale en la PROXIMA build[^"]*"', 'Ok "%s"' % MENSAJE, cola)
assert MENSAJE in cola
cabeza = '''# aplicar-llavero-segundo-plano-app.ps1 - App (PROXIMA build iPhone): el segundo plano del iPhone BLOQUEADO puede leer el vinculo con el panel y sus pocos ajustes no secretos.
# Con el iPhone bloqueado iOS despierta la app pero el llavero "solo desbloqueado" no se podia leer: no pedia las ordenes y la ubicacion familiar se apagaba sola.
# Cambia src\\remoteStorage.ts, src\\lastServerContact.ts, src\\storage.ts, src\\backgroundRemoteTask.ts, src\\familyLocation.ts y src\\BorrarCuenta.tsx (respaldos .bak-21dic2026-llavero).
# Los PIN y el resto de los ajustes NO cambian. Va en la carpeta de la APP. No toca el panel.
'''
guardas = '''Ok "Carpeta correcta"
foreach ($f in @("src\\remoteStorage.ts", "src\\lastServerContact.ts", "src\\storage.ts", "src\\backgroundRemoteTask.ts", "src\\familyLocation.ts", "src\\BorrarCuenta.tsx")) {
    if (-not (Test-Path (Join-Path $raiz $f))) { Mal ("No encuentro " + $f + " en esta carpeta."); return }
}
if ((Contar (Leer (Join-Path $raiz "src\\remoteStorage.ts")).texto 'ENROLLMENT_KEY_V2') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
'''
total = cabeza + base[i0:j0] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›•']
assert not bad, set(bad)
open(R + 'aplicar-llavero-segundo-plano-app.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total), len(filas))
