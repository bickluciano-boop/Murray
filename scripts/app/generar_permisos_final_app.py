# Genera scripts/aplicar-permisos-final-app.ps1 (app, PROXIMA build): ultimo paso OBLIGATORIO de "Activar Ojo Guard": "Revisar permisos".
# Luciano (18/12/2026): en el iPhone de prueba el Microfono nunca aparecia en Ajustes del iPhone porque la app NUNCA lo pedia al activar (solo en "Revisar permisos" de Ajustes).
# Decidido con Luciano: despues de "Activar" y antes de la pantalla negra, un paso que NO se puede saltear con la lista (Camara, Microfono, Ubicacion, Ubicacion Siempre, Avisos):
# verde "permitido" o rojo "no permitido" + que evidencia se pierde; boton "Permitir lo que falta" (pide con los avisos del iPhone) y despues "Abrir los ajustes del iPhone";
# si la persona niega algo, puede entrar pero queda el cartel rojo (tarjeta "Diagnostico de captura") hasta que lo arregle.
# Toca App.tsx (respaldo .bak-18dic2026-permisosfinal). Va en la carpeta de la APP.
import re
R = '/home/user/Murray/scripts/'
base = open(R + 'aplicar-version-captura-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
SUF = '.bak-18dic2026-permisosfinal'
def psq(s):
    return "'" + s.replace("'", "''") + "'"
AP = 'App.tsx'

TIPO = '''// Una fila del ultimo paso de "Activar Ojo Guard" (Revisar permisos).
type FilaPermiso = { id: string; nombre: string; sin: string; ok: boolean };

'''
ESTADOS = '''  const [permisosFinal, setPermisosFinal] = useState<(() => void) | null>(null);
  const [filasPermisos, setFilasPermisos] = useState<FilaPermiso[]>([]);
  const [permisosIntentado, setPermisosIntentado] = useState(false);
  const [permisosOcupado, setPermisosOcupado] = useState(false);
  // Al volver de los Ajustes del telefono, la lista se vuelve a leer sola.
  useEffect(() => {
    if (!permisosFinal) return;
    const suscripcion = AppState.addEventListener("change", (estado) => {
      if (estado === "active") void evaluarPermisos(false).then(setFilasPermisos);
    });
    return () => suscripcion.remove();
  }, [permisosFinal]);
'''
FUNCIONES = '''  // Lee (o pide, con los avisos del telefono) los permisos que hacen que Ojo Guard funcione.
  async function evaluarPermisos(pedir: boolean): Promise<FilaPermiso[]> {
    const camara = await requestCameraPermission();
    const filas: FilaPermiso[] = [
      { id: "camara", nombre: "Cámara", sin: "Sin la cámara no hay fotos de quien toque tu teléfono.", ok: camara.granted },
    ];
    if (draft.audioEvidenceEnabled) {
      const microfono = pedir ? await requestRecordingPermissionsAsync() : await getRecordingPermissionsAsync();
      filas.push({ id: "microfono", nombre: "Micrófono", sin: "Sin el micrófono no hay audio de evidencia.", ok: microfono.granted });
    }
    if (draft.locationEnabled) {
      let primerPlano = await Location.getForegroundPermissionsAsync();
      if (!primerPlano.granted && pedir && primerPlano.canAskAgain !== false) {
        primerPlano = await Location.requestForegroundPermissionsAsync();
      }
      filas.push({ id: "ubicacion", nombre: "Ubicación", sin: "Sin la ubicación no se sabe dónde está tu teléfono.", ok: primerPlano.granted });
      let segundoPlano = await Location.getBackgroundPermissionsAsync();
      if (!segundoPlano.granted && primerPlano.granted && pedir && segundoPlano.canAskAgain !== false) {
        segundoPlano = await Location.requestBackgroundPermissionsAsync();
      }
      filas.push({
        id: "siempre",
        nombre: Platform.OS === "ios" ? "Ubicación «Siempre»" : "Ubicación todo el tiempo",
        sin: "Sin esto no podés encontrar tu teléfono si la app está cerrada.",
        ok: segundoPlano.granted,
      });
    }
    const nativas = await loadNativeNotifications();
    if (nativas) {
      let avisos = await nativas.getPermissionsAsync();
      if (!notificationPermissionGranted(avisos) && pedir) avisos = await nativas.requestPermissionsAsync();
      filas.push({
        id: "avisos",
        nombre: "Avisos",
        sin: "Sin los avisos el teléfono no recibe tus pedidos (Hacer sonar, Modo perdido).",
        ok: notificationPermissionGranted(avisos),
      });
    }
    return filas;
  }

  // Ultimo paso de "Activar Ojo Guard": no se puede saltear. Espera hasta que la persona toca "Entrar".
  function pasoFinalPermisos(): Promise<void> {
    return new Promise<void>((resolver) => {
      void evaluarPermisos(false).then((filas) => {
        setFilasPermisos(filas);
        setPermisosIntentado(false);
        setPermisosFinal(() => () => resolver());
      });
    });
  }

  async function permitirLoQueFalta() {
    if (permisosOcupado) return;
    setPermisosOcupado(true);
    try {
      setFilasPermisos(await evaluarPermisos(true));
      setPermisosIntentado(true);
    } finally {
      setPermisosOcupado(false);
    }
  }

  function terminarPasoPermisos() {
    const faltan = filasPermisos.filter((fila) => !fila.ok);
    if (faltan.length) {
      setCaptureDiagnostic(
        `Faltan permisos: ${faltan.map((fila) => fila.nombre).join(", ")}. ${faltan.map((fila) => fila.sin).join(" ")}`,
      );
    }
    const seguir = permisosFinal;
    setPermisosFinal(null);
    setTimeout(() => seguir?.(), 450);
  }

'''
PANTALLA = '''  // Ultimo paso de la activacion: lista de permisos en verde o rojo. No tiene X ni forma de saltearlo.
  const permisosTodoOk = filasPermisos.every((fila) => fila.ok);
  const pantallaPermisos = permisosFinal ? (
    <Modal animationType="fade" presentationStyle="fullScreen" visible onRequestClose={() => undefined}>
      <SafeAreaView style={styles.setupRoot}>
        <ScrollView contentContainerStyle={{ flexGrow: 1, padding: 24, gap: 18 }}>
          <Text style={styles.setupTitle}>Último paso: revisar permisos</Text>
          <Text style={[styles.fieldHelp, { fontSize: 16, lineHeight: 23 }]}>
            Para que Ojo Guard funcione, el teléfono tiene que dejarle usar estas cosas. Tocá «Permitir lo que falta» y contestá que sí a cada aviso.
          </Text>
          {filasPermisos.map((fila) => (
            <View key={fila.id} style={{ gap: 3 }}>
              <Text style={{ color: fila.ok ? P.exito : P.peligroFuerte, fontSize: 18, fontWeight: "800" }}>
                {fila.ok ? "✓" : "✕"} {fila.nombre} · {fila.ok ? "permitido" : "no permitido"}
              </Text>
              {fila.ok ? null : <Text style={[styles.fieldHelp, { color: P.peligroFuerte }]}>{fila.sin}</Text>}
            </View>
          ))}
          {permisosTodoOk ? (
            <Pressable onPress={terminarPasoPermisos} style={styles.primaryButton}>
              <Text style={styles.primaryButtonText}>Entrar a Ojo Guard</Text>
            </Pressable>
          ) : !permisosIntentado ? (
            <Pressable
              disabled={permisosOcupado}
              onPress={() => void permitirLoQueFalta()}
              style={[styles.primaryButton, permisosOcupado && { opacity: 0.6 }]}
            >
              <Text style={styles.primaryButtonText}>Permitir lo que falta</Text>
            </Pressable>
          ) : (
            <>
              <Text style={[styles.fieldHelp, { fontSize: 15, lineHeight: 22 }]}>
                {Platform.OS === "ios"
                  ? "Lo que sigue en rojo hay que activarlo a mano: tocá el botón, entrá a Ojo Guard y prendé lo que falta. Después volvé acá."
                  : "Lo que sigue en rojo hay que activarlo a mano: tocá el botón, entrá a Permisos y prendé lo que falta. Después volvé acá."}
              </Text>
              <Pressable onPress={() => void openSystemSettings()} style={styles.primaryButton}>
                <Text style={styles.primaryButtonText}>{Platform.OS === "ios" ? "Abrir los ajustes del iPhone" : "Abrir configuración de Android"}</Text>
              </Pressable>
              <Pressable onPress={terminarPasoPermisos} style={styles.secondaryButton}>
                <Text style={styles.secondaryButtonText}>Entrar igual</Text>
              </Pressable>
            </>
          )}
        </ScrollView>
      </SafeAreaView>
    </Modal>
  ) : null;

'''
PARES = [
    ('permisos final: tipo de fila',
     'const EMPTY_SETTINGS: GuardSettings = {\n',
     TIPO + 'const EMPTY_SETTINGS: GuardSettings = {\n'),
    ('permisos final: estados y aviso al volver de Ajustes',
     '  const [ubicacionPorExplicar, setUbicacionPorExplicar] = useState<(() => void) | null>(null);\n',
     '  const [ubicacionPorExplicar, setUbicacionPorExplicar] = useState<(() => void) | null>(null);\n' + ESTADOS),
    ('permisos final: funciones',
     '  // Muestra la pantalla de ubicacion y espera el Continuar antes de pedir el permiso al telefono.\n',
     FUNCIONES + '  // Muestra la pantalla de ubicacion y espera el Continuar antes de pedir el permiso al telefono.\n'),
    ('permisos final: se llama al guardar la activacion',
     '    setDraft(normalized);\n    setEnteredPin("");\n    setPinVisible(false);\n    setScreen("guard");\n  }\n\n  async function askPermissions() {\n',
     '    setDraft(normalized);\n    // Ultimo paso obligatorio solo al activar por primera vez (no al guardar cambios desde Ajustes).\n    if (screen === "setup") await pasoFinalPermisos();\n    setEnteredPin("");\n    setPinVisible(false);\n    setScreen("guard");\n  }\n\n  async function askPermissions() {\n'),
    ('permisos final: pantalla',
     '  if (screen === "setup" || screen === "settings") {\n    return (\n      <>\n      {pantallaUbicacion}\n',
     PANTALLA + '  if (screen === "setup" || screen === "settings") {\n    return (\n      <>\n      {pantallaUbicacion}\n      {pantallaPermisos}\n'),
]
filas = [(AP, t, v, n) for (t, v, n) in PARES]
cambios = "$cambios = @(\n" + ',\n'.join("    @(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
cola = base[base.index('$descargas = @()'):].replace('.bak-version', SUF)
MENSAJE = 'LISTO: la app compila bien. Activar termina con el paso obligatorio Revisar permisos (sale en la PROXIMA build, Android e iPhone).'
cola = re.sub(r'Ok "LISTO: la app compila bien\. Sale en la PROXIMA build[^"]*"', lambda m: 'Ok "%s"' % MENSAJE, cola)
assert MENSAJE in cola
cabeza = '''# aplicar-permisos-final-app.ps1 - App (PROXIMA build, Android e iPhone): "Activar Ojo Guard" termina con el paso obligatorio "Revisar permisos" (lista verde/roja, pide camara, microfono, ubicacion, Siempre y avisos).
# Cambia App.tsx (respaldo .bak-18dic2026-permisosfinal). Va en la carpeta de la APP (la que tiene app.json).
'''
guardas = '''Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "App.tsx"))) { Mal "No encuentro App.tsx en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "App.tsx")).texto 'const [permisosFinal, setPermisosFinal]') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
'''
total = cabeza + base[i0:j0] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›•®']
assert not bad, set(bad)
open(R + 'aplicar-permisos-final-app.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total), len(filas))
