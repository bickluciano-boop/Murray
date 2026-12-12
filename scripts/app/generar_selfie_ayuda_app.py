# Genera scripts/aplicar-selfie-ayuda-app.ps1 (app, PROXIMA build): ayuda con la selfie de la verificacion + espera entre intentos.
# Luciano (12/12/2026): consejos antes de la selfie, vista previa antes de mandar, pausa con consejos tras un rechazo, y la regla de tandas de 3 intentos (30 minutos, despues 24 horas).
#  - Selfie: lista de consejos (luz de frente, cara descubierta, celular quieto, no en movimiento), texto sobre el ovalo y "se te ve bien?" bajo la vista previa.
#  - Rechazo: muestra los intentos que quedan en la tanda, o la hora hasta la que hay que esperar (sin boton de reintentar), y repite los consejos si fue por la foto.
#  - Al entrar: si el servidor dice que hay que esperar (`lockedUntil`), se muestra la hora y no se piden datos.
# Se escribe sobre el VerificarIdentidad.tsx REAL de Luciano (adjuntado el 12/12/2026). Requiere aplicar-intentos-panel.ps1 (panel).
import re
R = '/home/user/Murray/scripts/'
base = open(R + 'aplicar-version-captura-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
SUF = '.bak-12dic2026-selfie'
def psq(s):
    return "'" + s.replace("'", "''") + "'"
F = 'src\\VerificarIdentidad.tsx'
filas = []
def cambio(rotulo, viejo, nuevo):
    filas.append((F, rotulo, viejo, nuevo))

cambio('resultado: intentos que quedan y espera',
 'type Resultado = { ok: true } | { ok: false; mensaje: string; volverA: "datos" | "selfie" };',
 'type Resultado = { ok: true } | { ok: false; mensaje: string; volverA: "datos" | "selfie"; restantes?: number | undefined; espera?: string | undefined };')

cambio('lee la respuesta con intentos y espera',
 '    const dato = (await respuesta.json().catch(() => ({}))) as { verified?: boolean; outcome?: string; error?: string };\n'
 '    if (!respuesta.ok) return { ok: false, ...textoError(dato.error ?? `http_${respuesta.status}`) };\n'
 '    if (dato.verified === true) return { ok: true };\n'
 '    return { ok: false, ...textoRechazo(dato.outcome ?? "") };',
 '    const dato = (await respuesta.json().catch(() => ({}))) as { verified?: boolean; outcome?: string; error?: string; attemptsLeft?: number; retryAt?: string | null };\n'
 '    if (!respuesta.ok) {\n'
 '      // El servidor pide esperar (tandas de 3 intentos): se muestra hasta cuando.\n'
 '      if (dato.error === "wait_to_retry" && dato.retryAt) return { ok: false, mensaje: "Ya hiciste varios intentos seguidos.", volverA: "datos", espera: dato.retryAt };\n'
 '      return { ok: false, ...textoError(dato.error ?? `http_${respuesta.status}`) };\n'
 '    }\n'
 '    if (dato.verified === true) return { ok: true };\n'
 '    return { ok: false, ...textoRechazo(dato.outcome ?? ""), restantes: dato.attemptsLeft, espera: dato.retryAt ?? undefined };')

AYUDAS = '''/** "hoy a las 14:30", "mañana a las 09:15" o "el 14/12 a las 09:15". */
function horaLegible(iso: string): string {
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return "más tarde";
  const dos = (n: number) => String(n).padStart(2, "0");
  const hora = `${dos(d.getHours())}:${dos(d.getMinutes())}`;
  const hoy = new Date();
  const manana = new Date(hoy.getFullYear(), hoy.getMonth(), hoy.getDate() + 1);
  if (d.toDateString() === hoy.toDateString()) return `hoy a las ${hora}`;
  if (d.toDateString() === manana.toDateString()) return `mañana a las ${hora}`;
  return `el ${dos(d.getDate())}/${dos(d.getMonth() + 1)} a las ${hora}`;
}

/** Si hay que esperar para volver a intentar (tandas de 3 intentos), la hora hasta la que hay que esperar; si no, null. */
async function consultarEspera(): Promise<string | null> {
  try {
    const enrollment = await loadNativeEnrollment();
    if (!enrollment) return null;
    const respuesta = await fetch(`${URL_API}/api/native/identity?deviceId=${encodeURIComponent(enrollment.deviceId)}`, {
      headers: { accept: "application/json", authorization: `Bearer ${enrollment.accessToken}` },
    });
    if (!respuesta.ok) return null;
    const dato = (await respuesta.json()) as { lockedUntil?: string | null };
    return dato.lockedUntil && Date.parse(dato.lockedUntil) > Date.now() ? dato.lockedUntil : null;
  } catch {
    return null;
  }
}

'''
cambio('funciones de la hora y la espera', 'export function VerificarIdentidad({', AYUDAS + 'export function VerificarIdentidad({')

cambio('estado y consulta de la espera',
 '  const [verDetalle, setVerDetalle] = useState(false);\n',
 '  const [verDetalle, setVerDetalle] = useState(false);\n'
 '  // Si el servidor dice que hay que esperar para volver a intentar, la hora hasta la que hay que esperar.\n'
 '  const [espera, setEspera] = useState<string | null>(null);\n\n'
 '  useEffect(() => {\n'
 '    let vigente = true;\n'
 '    void consultarEspera().then((hasta) => {\n'
 '      if (vigente) setEspera(hasta);\n'
 '    });\n'
 '    return () => {\n'
 '      vigente = false;\n'
 '    };\n'
 '  }, []);\n')

cambio('consejos para la selfie',
 '  const parrafo = (t: string) => <Text style={{ color: paleta.textoMedio, fontSize: 15, lineHeight: 23, marginTop: 10 }}>{t}</Text>;\n',
 '  const parrafo = (t: string) => <Text style={{ color: paleta.textoMedio, fontSize: 15, lineHeight: 23, marginTop: 10 }}>{t}</Text>;\n'
 '  // Lo que mas hace fallar la comparacion: poca luz, luz de atras, lentes o gorra, y moverse. Se muestra antes de la selfie y despues de un rechazo.\n'
 '  const consejos = (\n'
 '    <View style={{ gap: 8, marginTop: 14, padding: 16, borderRadius: 16, borderWidth: 1, borderColor: paleta.borde, backgroundColor: tarjeta }}>\n'
 '      {[\n'
 '        "Busca una luz que te dé de frente, por ejemplo una ventana. Evita la luz de atrás.",\n'
 '        "Cara descubierta: sin lentes, gorra, barbijo ni pelo sobre los ojos.",\n'
 '        "Celular quieto, a la altura de los ojos, y solo tú en la imagen.",\n'
 '        "No la saques en un auto ni caminando.",\n'
 '      ].map((t) => (\n'
 '        <Text key={t} style={{ color: paleta.textoMedio, fontSize: 14, lineHeight: 20 }}>{`• ${t}`}</Text>\n'
 '      ))}\n'
 '    </View>\n'
 '  );\n')

cambio('pantalla de espera al entrar',
 '  if (etapa === "datos" && consentimiento !== "aceptado") {\n',
 '  if (espera && Date.parse(espera) > Date.now() && etapa !== "resultado") {\n'
 '    return (\n'
 '      <View style={{ gap: 14 }}>\n'
 '        {titulo("Espera un poco para volver a intentar")}\n'
 '        {parrafo(`Hiciste varios intentos seguidos. Podrás volver a intentar ${horaLegible(espera)}.`)}\n'
 '        {parrafo("Mientras tanto puedes usar Ojo Guard con normalidad.")}\n'
 '        {permitirOmitir ? <View style={{ marginTop: 8 }}>{boton("Seguir sin verificar", () => onListo("omitida"), { principal: true })}</View> : null}\n'
 '      </View>\n'
 '    );\n'
 '  }\n\n'
 '  if (etapa === "datos" && consentimiento !== "aceptado") {\n')

cambio('selfie: consejos en vez del renglon suelto',
 '        {parrafo("Una foto con buena luz, de frente y sin lentes oscuros. La comparamos con la foto que el registro oficial tiene de tu DNI.")}\n',
 '        {parrafo("La comparamos con la foto que el registro oficial tiene de tu DNI. Para que salga bien:")}\n'
 '        {consejos}\n')

cambio('selfie: texto sobre el ovalo',
 '        {aviso ? (\n          <Text accessibilityLiveRegion="polite" style={{ color: paleta.peligro, fontSize: 13.5, lineHeight: 19, marginTop: 14, textAlign: "center" }}>\n',
 '        {camaraAbierta ? <Text style={{ color: paleta.textoMedio, fontSize: 13.5, lineHeight: 19, marginTop: 12, textAlign: "center" }}>Pon tu cara dentro del óvalo, de frente y sin moverte.</Text> : null}\n'
 '        {aviso ? (\n          <Text accessibilityLiveRegion="polite" style={{ color: paleta.peligro, fontSize: 13.5, lineHeight: 19, marginTop: 14, textAlign: "center" }}>\n')

cambio('selfie: pregunta bajo la vista previa',
 '            <>\n              {boton("Verificar mi identidad", () => void verificar(), { principal: true, deshabilitado: ocupado })}\n',
 '            <>\n              <Text style={{ color: paleta.textoMedio, fontSize: 14, lineHeight: 20, textAlign: "center" }}>¿Se te ve bien la cara, sin sombras ni lentes? Si no, saca otra antes de enviar.</Text>\n'
 '              {boton("Verificar mi identidad", () => void verificar(), { principal: true, deshabilitado: ocupado })}\n')

V_FALLA = '''  const falla = resultado && resultado.ok === false ? resultado : null;
  return (
    <View style={{ gap: 14 }}>
      {titulo("No pudimos verificarte")}
      <Text accessibilityLiveRegion="polite" style={{ color: paleta.textoMedio, fontSize: 15, lineHeight: 23 }}>
        {falla?.mensaje ?? "No se pudo verificar tu identidad esta vez."}
      </Text>
      <View style={{ gap: 10, marginTop: 8 }}>
        {boton("Probar de nuevo", () => irA(falla?.volverA ?? "datos"), { principal: true })}
        {permitirOmitir ? enlace("Seguir sin verificar", () => onListo("omitida")) : null}
      </View>
    </View>
  );
}'''
N_FALLA = '''  const falla = resultado && resultado.ok === false ? resultado : null;
  const esperaFalla = falla?.espera && Date.parse(falla.espera) > Date.now() ? falla.espera : null;
  return (
    <View style={{ gap: 14 }}>
      {titulo("No pudimos verificarte")}
      <Text accessibilityLiveRegion="polite" style={{ color: paleta.textoMedio, fontSize: 15, lineHeight: 23 }}>
        {falla?.mensaje ?? "No se pudo verificar tu identidad esta vez."}
      </Text>
      {esperaFalla ? (
        <Text style={{ color: paleta.texto, fontSize: 15, lineHeight: 23, fontWeight: "700" }}>{`Podrás volver a intentar ${horaLegible(esperaFalla)}.`}</Text>
      ) : typeof falla?.restantes === "number" ? (
        <Text style={{ color: paleta.textoDebil, fontSize: 13.5, lineHeight: 19 }}>
          {falla.restantes === 1 ? "Te queda 1 intento en esta tanda." : `Te quedan ${falla.restantes} intentos en esta tanda.`}
        </Text>
      ) : null}
      {falla?.volverA === "selfie" && !esperaFalla ? consejos : null}
      <View style={{ gap: 10, marginTop: 8 }}>
        {esperaFalla ? null : boton("Probar de nuevo", () => irA(falla?.volverA ?? "datos"), { principal: true })}
        {permitirOmitir ? enlace("Seguir sin verificar", () => onListo("omitida")) : null}
      </View>
    </View>
  );
}'''
cambio('rechazo: intentos que quedan, espera y consejos', V_FALLA, N_FALLA)

cambios = "$cambios = @(\n" + ',\n'.join(("    ," if len(filas) == 1 else "    ") + "@(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
cola = base[base.index('$descargas = @()'):].replace('.bak-version', SUF)
MENSAJE = 'LISTO: la app compila bien. Consejos para la selfie, intentos que quedan y hora de espera (sale en la PROXIMA build, Android e iPhone).'
cola = re.sub(r'Ok "LISTO: la app compila bien\. Sale en la PROXIMA build[^"]*"', 'Ok "%s"' % MENSAJE, cola)
assert MENSAJE in cola
cabeza = '''# aplicar-selfie-ayuda-app.ps1 - App (PROXIMA build, Android e iPhone): ayuda con la selfie de la verificacion (consejos, texto sobre el ovalo, "se te ve bien?" en la vista previa) y la espera entre intentos (3 intentos; 30 minutos; otros 3; 24 horas).
# Cambia SOLO src\\VerificarIdentidad.tsx (respaldo .bak-12dic2026-selfie). Va en la carpeta de la APP. Requiere aplicar-intentos-panel.ps1 (el servidor manda los intentos que quedan y la hora de espera).
'''
guardas = '''Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "src\\VerificarIdentidad.tsx"))) { Mal "No encuentro src\\VerificarIdentidad.tsx en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "src\\VerificarIdentidad.tsx")).texto 'function consultarEspera') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
'''
total = cabeza + base[i0:j0] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›•']
assert not bad, set(bad)
open(R + 'aplicar-selfie-ayuda-app.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total), len(filas))
