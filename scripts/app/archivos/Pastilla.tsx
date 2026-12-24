// Pastilla.tsx - forma, color y dosis de cada medicamento (Luciano, 24/12/2026: "que te deje elegir el tipo de formato de pastilla y color").
// Se guardan SOLO en este telefono (AsyncStorage), con el id del medicamento: no se envia nada al servidor ni al panel.
// Las formas se dibujan con la propia app (sin imagenes), con un brillo suave para que parezcan de verdad.
import AsyncStorage from "@react-native-async-storage/async-storage";
import { useCallback, useEffect, useState } from "react";
import { View } from "react-native";

export type FormaPastilla = "redonda" | "ovalada" | "alargada" | "rectangular" | "capsula" | "rombo" | "jarabe" | "crema";
export type ColorPastilla = "blanco" | "amarillo" | "naranja" | "rosa" | "rojo" | "celeste" | "azul" | "verde";
export type DatosPastilla = { forma: FormaPastilla | null; color: ColorPastilla | null; dosis: string };
export type MapaPastillas = Record<string, DatosPastilla>;

export const FORMAS_PASTILLA: { clave: FormaPastilla; nombre: string }[] = [
  { clave: "redonda", nombre: "Redonda" },
  { clave: "ovalada", nombre: "Ovalada" },
  { clave: "alargada", nombre: "Alargada" },
  { clave: "rectangular", nombre: "Rectangular" },
  { clave: "capsula", nombre: "Cápsula" },
  { clave: "rombo", nombre: "Rombo" },
  { clave: "jarabe", nombre: "Jarabe" },
  { clave: "crema", nombre: "Crema" },
];

export const COLORES_PASTILLA: { clave: ColorPastilla; nombre: string; relleno: string; borde: string }[] = [
  { clave: "blanco", nombre: "Blanco", relleno: "#F7F8FB", borde: "#AEB7C9" },
  { clave: "amarillo", nombre: "Amarillo", relleno: "#FFD84D", borde: "#C99A00" },
  { clave: "naranja", nombre: "Naranja", relleno: "#FF9F43", borde: "#C26A12" },
  { clave: "rosa", nombre: "Rosa", relleno: "#FF9DB8", borde: "#CC5C80" },
  { clave: "rojo", nombre: "Rojo", relleno: "#E5484D", borde: "#A11E24" },
  { clave: "celeste", nombre: "Celeste", relleno: "#7CC4F5", borde: "#3A86BE" },
  { clave: "azul", nombre: "Azul", relleno: "#3F6FE0", borde: "#23439A" },
  { clave: "verde", nombre: "Verde", relleno: "#4CC38A", borde: "#23805A" },
];

const GRIS_TAPA = "#6B7488";
const BLANCO_PASTILLA = "#F7F8FB";

/** Hay algo para dibujar: eligio forma o color. */
export function hayPastilla(d: DatosPastilla | undefined): d is DatosPastilla {
  return Boolean(d && (d.forma || d.color));
}

/**
 * Dibuja la pastilla dentro de un cuadrado de `tamano` puntos. Si se pasa `fondo`, la apoya sobre un mosaico de ese color (como en la lista).
 * Sin forma ni color dibuja una redonda blanca apagada ("todavia sin elegir").
 */
export function Pastilla({ forma, color, tamano = 44, fondo }: { forma: FormaPastilla | null; color: ColorPastilla | null; tamano?: number; fondo?: string }) {
  const elegida = Boolean(forma || color);
  const c = COLORES_PASTILLA.find((x) => x.clave === color) ?? COLORES_PASTILLA[0]!;
  const f: FormaPastilla = forma ?? "redonda";
  const t = tamano;
  const s = fondo ? Math.round(t * 0.78) : t;
  const grosor = Math.max(1, Math.round(s / 28));
  const sombra = { shadowColor: "#000000", shadowOffset: { width: 0, height: Math.max(1, s / 40) }, shadowOpacity: 0.22, shadowRadius: Math.max(1, s / 32) };
  const cuerpo = { backgroundColor: c.relleno, borderColor: c.borde, borderWidth: grosor, overflow: "hidden" as const, ...sombra };
  // Brillo: una franja blanca translucida arriba a la izquierda.
  const brillo = (w: number, h: number) => (
    <View pointerEvents="none" style={{ backgroundColor: "rgba(255,255,255,0.5)", borderRadius: h / 2, height: h, left: w * 0.12, position: "absolute", top: h * 0.45, width: w * 0.52 }} />
  );
  let dibujo;
  if (f === "redonda") {
    const d = s * 0.74;
    dibujo = (
      <View style={{ ...cuerpo, borderRadius: d / 2, height: d, width: d }}>
        {brillo(d, d * 0.28)}
      </View>
    );
  } else if (f === "ovalada") {
    const d = s * 0.56;
    dibujo = (
      <View style={{ ...cuerpo, borderRadius: d / 2, height: d, transform: [{ scaleX: 1.5 }], width: d }}>
        {brillo(d, d * 0.28)}
      </View>
    );
  } else if (f === "alargada") {
    const w = s * 0.9;
    const h = s * 0.4;
    dibujo = (
      <View style={{ ...cuerpo, borderRadius: h * 0.32, height: h, transform: [{ rotate: "-35deg" }], width: w }}>
        <View pointerEvents="none" style={{ backgroundColor: c.borde, bottom: 0, left: w / 2 - 1, opacity: 0.55, position: "absolute", top: 0, width: 2 }} />
        {brillo(w, h * 0.3)}
      </View>
    );
  } else if (f === "rectangular") {
    const w = s * 0.74;
    const h = s * 0.5;
    dibujo = (
      <View style={{ ...cuerpo, borderRadius: s * 0.07, height: h, transform: [{ rotate: "-15deg" }], width: w }}>
        {brillo(w, h * 0.3)}
      </View>
    );
  } else if (f === "capsula") {
    const w = s * 0.92;
    const h = s * 0.42;
    dibujo = (
      <View style={{ borderColor: c.borde, borderRadius: h / 2, borderWidth: grosor, flexDirection: "row", height: h, overflow: "hidden", transform: [{ rotate: "-35deg" }], width: w, ...sombra }}>
        <View style={{ backgroundColor: c.relleno, flex: 1 }} />
        <View style={{ backgroundColor: BLANCO_PASTILLA, flex: 1 }} />
        <View pointerEvents="none" style={{ backgroundColor: c.borde, bottom: 0, left: w / 2 - grosor, opacity: 0.6, position: "absolute", top: 0, width: 1 }} />
        {brillo(w, h * 0.3)}
      </View>
    );
  } else if (f === "rombo") {
    const d = s * 0.58;
    dibujo = (
      <View style={{ ...cuerpo, borderRadius: s * 0.08, height: d, transform: [{ rotate: "45deg" }], width: d }}>
        {brillo(d, d * 0.28)}
      </View>
    );
  } else if (f === "jarabe") {
    const ancho = s * 0.46;
    dibujo = (
      <View style={{ alignItems: "center" }}>
        <View style={{ backgroundColor: GRIS_TAPA, borderRadius: s * 0.03, height: s * 0.12, width: s * 0.28 }} />
        <View style={{ backgroundColor: c.relleno, borderColor: c.borde, borderWidth: grosor, height: s * 0.1, width: s * 0.2 }} />
        <View style={{ ...cuerpo, borderRadius: s * 0.1, height: s * 0.5, width: ancho }}>
          <View pointerEvents="none" style={{ backgroundColor: "rgba(255,255,255,0.85)", height: s * 0.14, left: 0, position: "absolute", right: 0, top: s * 0.18 }} />
          {brillo(ancho, s * 0.12)}
        </View>
      </View>
    );
  } else {
    const ancho = s * 0.38;
    dibujo = (
      <View style={{ alignItems: "center" }}>
        <View style={{ backgroundColor: GRIS_TAPA, borderRadius: s * 0.03, height: s * 0.12, width: s * 0.2 }} />
        <View style={{ ...cuerpo, borderRadius: s * 0.05, height: s * 0.52, width: ancho }}>
          <View pointerEvents="none" style={{ backgroundColor: "rgba(255,255,255,0.85)", height: s * 0.12, left: 0, position: "absolute", right: 0, top: s * 0.2 }} />
          {brillo(ancho, s * 0.1)}
        </View>
        <View style={{ backgroundColor: c.borde, height: s * 0.06, width: ancho }} />
      </View>
    );
  }
  const caja = (
    <View accessibilityElementsHidden importantForAccessibility="no-hide-descendants" style={{ alignItems: "center", height: s, justifyContent: "center", opacity: elegida ? 1 : 0.35, width: s }}>
      {dibujo}
    </View>
  );
  if (!fondo) return caja;
  return (
    <View accessibilityElementsHidden importantForAccessibility="no-hide-descendants" style={{ alignItems: "center", backgroundColor: fondo, borderRadius: t * 0.26, height: t, justifyContent: "center", width: t }}>
      {caja}
    </View>
  );
}

// ---------------------------------------------------------------------------
// Guardado en el telefono: { [id del medicamento]: { forma, color, dosis } }
// ---------------------------------------------------------------------------
const CLAVE_PASTILLAS = "ojo_pastillas_v1";

function formaValida(x: unknown): FormaPastilla | null {
  return FORMAS_PASTILLA.some((f) => f.clave === x) ? (x as FormaPastilla) : null;
}
function colorValido(x: unknown): ColorPastilla | null {
  return COLORES_PASTILLA.some((k) => k.clave === x) ? (x as ColorPastilla) : null;
}

async function leerPastillas(): Promise<MapaPastillas> {
  try {
    const crudo = await AsyncStorage.getItem(CLAVE_PASTILLAS);
    if (!crudo) return {};
    const dato = JSON.parse(crudo) as unknown;
    if (!dato || typeof dato !== "object") return {};
    const mapa: MapaPastillas = {};
    for (const [id, valor] of Object.entries(dato as Record<string, unknown>)) {
      const v = (valor ?? {}) as Record<string, unknown>;
      const d: DatosPastilla = { forma: formaValida(v.forma), color: colorValido(v.color), dosis: typeof v.dosis === "string" ? v.dosis.slice(0, 30) : "" };
      if (d.forma || d.color || d.dosis) mapa[id] = d;
    }
    return mapa;
  } catch {
    return {};
  }
}

/** Guarda lo elegido para un medicamento; si no queda nada (sin forma, color ni dosis) lo borra. */
export async function guardarPastilla(id: string, datos: DatosPastilla): Promise<void> {
  const mapa = await leerPastillas();
  const limpio: DatosPastilla = { forma: datos.forma, color: datos.color, dosis: datos.dosis.trim().slice(0, 30) };
  if (limpio.forma || limpio.color || limpio.dosis) mapa[id] = limpio;
  else delete mapa[id];
  await AsyncStorage.setItem(CLAVE_PASTILLAS, JSON.stringify(mapa));
}

export async function quitarPastilla(id: string): Promise<void> {
  const mapa = await leerPastillas();
  if (!(id in mapa)) return;
  delete mapa[id];
  await AsyncStorage.setItem(CLAVE_PASTILLAS, JSON.stringify(mapa));
}

/** Lee lo guardado al abrir la pantalla; `recargar` lo vuelve a leer (despues de guardar o borrar). */
export function usePastillas(): { mapa: MapaPastillas; recargar: () => Promise<void> } {
  const [mapa, setMapa] = useState<MapaPastillas>({});
  const recargar = useCallback(async () => {
    setMapa(await leerPastillas());
  }, []);
  useEffect(() => {
    let vivo = true;
    void leerPastillas().then((m) => {
      if (vivo) setMapa(m);
    });
    return () => {
      vivo = false;
    };
  }, []);
  return { mapa, recargar };
}
