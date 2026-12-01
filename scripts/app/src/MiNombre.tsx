import { useEffect, useState } from "react";
import { ActivityIndicator, Pressable, Text, TextInput, View } from "react-native";
import { loadNativeEnrollment } from "./remoteStorage";
import type { PaletaIdentidad } from "./VerificarIdentidad";

// Tarjeta "Mi nombre" dentro de Perfil: es como te ven las personas de tu circulo en el mapa y en las listas. Si no pones ninguno, te ven con el
// nombre que te puso quien te invito. Se guarda en el servidor (el mismo para todos los que te ven).

const URL_API = "https://ojo-guard-ms-api.bickluciano.workers.dev";
const LARGO_MAXIMO = 30;

async function pedir(ruta: string, cuerpo?: Record<string, unknown>): Promise<{ ok: boolean; nombre: string | null }> {
  const enrollment = await loadNativeEnrollment();
  if (!enrollment) return { ok: false, nombre: null };
  const control = new AbortController();
  const corte = setTimeout(() => control.abort(), 20_000);
  try {
    const url = cuerpo ? `${URL_API}${ruta}` : `${URL_API}${ruta}?deviceId=${encodeURIComponent(enrollment.deviceId)}`;
    const respuesta = await fetch(url, {
      method: cuerpo ? "POST" : "GET",
      headers: { accept: "application/json", "content-type": "application/json", authorization: `Bearer ${enrollment.accessToken}` },
      ...(cuerpo ? { body: JSON.stringify({ deviceId: enrollment.deviceId, ...cuerpo }) } : {}),
      signal: control.signal,
    });
    if (!respuesta.ok) return { ok: false, nombre: null };
    const dato = (await respuesta.json().catch(() => ({}))) as { name?: string | null };
    return { ok: true, nombre: typeof dato.name === "string" && dato.name.trim() ? dato.name.trim() : null };
  } catch {
    return { ok: false, nombre: null };
  } finally {
    clearTimeout(corte);
  }
}

export function MiNombre({ paleta, noche }: { paleta: PaletaIdentidad; noche: boolean }) {
  const [valor, setValor] = useState("");
  const [guardado, setGuardado] = useState<string | null>(null);
  const [cargando, setCargando] = useState(true);
  const [ocupado, setOcupado] = useState(false);
  const [aviso, setAviso] = useState("");

  const azul = noche ? "#7C9CFF" : paleta.doradoRelleno;

  useEffect(() => {
    let vivo = true;
    void pedir("/api/native/profile-name").then((r) => {
      if (!vivo) return;
      setGuardado(r.nombre);
      setValor(r.nombre ?? "");
      setCargando(false);
    });
    return () => {
      vivo = false;
    };
  }, []);

  const limpio = valor.replace(/\s+/g, " ").trim();
  const sinCambios = limpio === (guardado ?? "");

  async function guardar(nombre: string) {
    if (ocupado) return;
    setOcupado(true);
    setAviso("");
    const r = await pedir("/api/native/profile-name", { name: nombre });
    setOcupado(false);
    if (!r.ok) {
      setAviso("No se pudo guardar el nombre. Revisa la conexión e intenta de nuevo.");
      return;
    }
    setGuardado(r.nombre);
    setValor(r.nombre ?? "");
    setAviso(r.nombre ? `Listo. Tu círculo te ve como "${r.nombre}".` : "Listo. Tu círculo te ve con el nombre que te puso quien te invitó.");
  }

  return (
    <View style={{ backgroundColor: paleta.superficie, borderRadius: 16, borderWidth: 1, borderColor: paleta.borde, paddingHorizontal: 14, paddingVertical: 12, marginBottom: 10 }}>
      <View style={{ flexDirection: "row", alignItems: "baseline", justifyContent: "space-between", gap: 8 }}>
        <Text accessibilityRole="header" maxFontSizeMultiplier={1.15} style={{ color: paleta.texto, fontSize: 16, fontWeight: "800" }}>
          Mi nombre
        </Text>
        <Text maxFontSizeMultiplier={1.15} numberOfLines={1} style={{ color: paleta.textoMedio, flexShrink: 1, fontSize: 12.5 }}>
          Así te ven en el mapa y las listas
        </Text>
      </View>
      {cargando ? (
        <ActivityIndicator color={azul} style={{ marginTop: 10 }} />
      ) : (
        <>
          <View style={{ alignItems: "center", flexDirection: "row", gap: 8, marginTop: 10 }}>
            <TextInput
              accessibilityLabel="Mi nombre"
              value={valor}
              onChangeText={(texto) => {
                setValor(texto.slice(0, LARGO_MAXIMO));
                setAviso("");
              }}
              maxLength={LARGO_MAXIMO}
              autoCapitalize="words"
              autoCorrect={false}
              placeholder="Cómo quieres que te vean"
              placeholderTextColor={paleta.textoMedio}
              style={{ flex: 1, minWidth: 0, borderWidth: 1, borderColor: paleta.borde, borderRadius: 12, paddingHorizontal: 12, paddingVertical: 8, fontSize: 15, color: paleta.texto }}
            />
            <Pressable
              accessibilityRole="button"
              disabled={ocupado || sinCambios || !limpio}
              onPress={() => void guardar(limpio)}
              style={{ borderRadius: 12, flexShrink: 0, paddingHorizontal: 14, paddingVertical: 10, alignItems: "center", backgroundColor: azul, opacity: ocupado || sinCambios || !limpio ? 0.45 : 1 }}
            >
              <Text maxFontSizeMultiplier={1.15} style={{ color: paleta.sobreDorado, fontSize: 14, fontWeight: "800" }}>{ocupado ? "…" : "Guardar"}</Text>
            </Pressable>
          </View>
          {aviso ? (
            <Text accessibilityLiveRegion="polite" style={{ color: paleta.textoMedio, fontSize: 13, lineHeight: 18, marginTop: 8 }}>
              {aviso}
            </Text>
          ) : null}
          {guardado ? (
            <Pressable accessibilityRole="button" disabled={ocupado} onPress={() => void guardar("")} style={{ alignSelf: "flex-start", opacity: ocupado ? 0.45 : 1, paddingTop: 8 }}>
              <Text maxFontSizeMultiplier={1.15} style={{ color: azul, fontSize: 13.5, fontWeight: "800" }}>Quitar mi nombre</Text>
            </Pressable>
          ) : null}
        </>
      )}
    </View>
  );
}
