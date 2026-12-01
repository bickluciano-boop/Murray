import { setAudioModeAsync, useAudioPlayer, useAudioPlayerStatus } from "expo-audio";
import { useEffect, useState } from "react";
import { Image, Linking, Pressable, Text, View } from "react-native";

import type { EvidenceAttempt } from "./evidenceHistory";

/**
 * Evidencias (antes "Fotos de Intrusos") › lista de intentos de entrada (30/11/2026, pedido de Luciano: "hay que mostrarlo mejor, está medio desprolijo, no se ve como
 * el panel"). Reemplaza el carrusel de costado, que quedaba cortado: ahora es una LISTA VERTICAL, la más reciente arriba, con una tarjeta por intento, parecida a la del
 * panel web: foto delantera y trasera con su etiqueta, fecha grande, línea de estado ("Delantera ✓ · Trasera ✓ · Audio 10 s ✓ · Ubicación ✓"), si se envió o quedó en cola
 * y los botones "Ver detalle" y "Abrir ubicación". Tocar la tarjeta abre el detalle de siempre (fotos grandes, mapa, audio): este archivo solo muestra la lista.
 * No cambia ninguna función ni los datos guardados.
 */

type Paleta = { [clave: string]: string };

type Props = {
  attempts: EvidenceAttempt[];
  paleta: Paleta;
  onOpen: (attempt: EvidenceAttempt) => void;
  /** Solo para pruebas: "hoy" fijo. Normalmente no se pasa. */
  ahora?: Date | undefined;
};

const DIA_MS = 24 * 60 * 60 * 1000;

/** Lunes (a las 00:00, hora del teléfono) de la semana de una fecha; null si la fecha no es válida. */
function lunesDe(fecha: Date): number | null {
  if (Number.isNaN(fecha.getTime())) return null;
  const desdeLunes = (fecha.getDay() + 6) % 7;
  return new Date(fecha.getFullYear(), fecha.getMonth(), fecha.getDate() - desdeLunes).getTime();
}

function nombreMes(ms: number): string {
  return new Date(ms).toLocaleDateString("es-AR", { month: "short" }).replace(".", "");
}

/** "16 al 22 nov" si la semana cae en un solo mes; "29 nov al 5 dic" si cruza de mes. */
function rangoSemana(lunes: number): string {
  const domingo = lunes + 6 * DIA_MS;
  const ini = new Date(lunes);
  const fin = new Date(domingo);
  return ini.getMonth() === fin.getMonth() ? `${ini.getDate()} al ${fin.getDate()} ${nombreMes(domingo)}` : `${ini.getDate()} ${nombreMes(lunes)} al ${fin.getDate()} ${nombreMes(domingo)}`;
}

type Semana = { clave: string; titulo: string; intentos: EvidenceAttempt[] };

/** Agrupa los intentos (ya vienen del más nuevo al más viejo) por semana, de lunes a domingo. */
export function agruparPorSemana(intentos: EvidenceAttempt[], ahora: Date): Semana[] {
  const esta = lunesDe(ahora);
  const grupos = new Map<string, Semana>();
  for (const intento of intentos) {
    const lunes = lunesDe(new Date(intento.occurredAt));
    const clave = lunes === null ? "sin-fecha" : String(lunes);
    let grupo = grupos.get(clave);
    if (!grupo) {
      const titulo =
        lunes === null
          ? "Sin fecha"
          : esta !== null && lunes === esta
            ? "Esta semana"
            : esta !== null && lunes === esta - 7 * DIA_MS
              ? "Semana pasada"
              : `Semana del ${rangoSemana(lunes)}`;
      grupo = { clave, titulo, intentos: [] };
      grupos.set(clave, grupo);
    }
    grupo.intentos.push(intento);
  }
  return [...grupos.values()];
}

function fechaCorta(iso: string): string {
  const fecha = new Date(iso);
  if (Number.isNaN(fecha.getTime())) return "Fecha desconocida";
  const dia = fecha.toLocaleDateString("es-AR", { day: "numeric", month: "short" }).replace(".", "");
  const hora = fecha.toLocaleTimeString("es-AR", { hour: "numeric", minute: "2-digit" });
  return `${dia} ${fecha.getFullYear()} · ${hora}`;
}

function tiempo(segundos: number): string {
  const total = Number.isFinite(segundos) && segundos > 0 ? Math.round(segundos) : 0;
  return `${Math.floor(total / 60)}:${String(total % 60).padStart(2, "0")}`;
}

function abrirUbicacion(latitude: number, longitude: number) {
  void Linking.openURL(`https://www.google.com/maps/search/?api=1&query=${latitude},${longitude}`).catch(() => undefined);
}

export function EvidenciasLista({ attempts, paleta, onOpen, ahora }: Props) {
  const c = {
    superficie: paleta.superficieHonda ?? paleta.superficie ?? "#FFFFFF",
    borde: paleta.borde ?? "#DFE4F0",
    texto: paleta.texto ?? "#14213D",
    suave: paleta.textoSuave ?? "#4A5578",
    tenue: paleta.textoTenue ?? paleta.textoSuave ?? "#5B6482",
    dorado: paleta.doradoTexto ?? "#7A5A00",
    doradoFondo: paleta.doradoFondo ?? "#FFF4D6",
    doradoBorde: paleta.doradoBorde ?? "#E0B84A",
    exito: paleta.exito ?? "#1E7B34",
    exitoFondo: paleta.exitoFondo ?? "#E6F4EA",
    exitoBorde: paleta.exitoBorde ?? "#9CCBA8",
    error: paleta.error ?? "#B3261E",
    fondoAudio: paleta.fondo ?? "#F7F8FC",
  };

  const etiquetaFoto = (texto: string) => (
    <View style={{ backgroundColor: "rgba(20,33,61,0.88)", borderRadius: 10, bottom: 8, left: 8, paddingHorizontal: 8, paddingVertical: 3, position: "absolute" }}>
      <Text style={{ color: "#FFFFFF", fontSize: 11.5, fontWeight: "700" }}>{texto}</Text>
    </View>
  );

  const semanas = agruparPorSemana(attempts, ahora ?? new Date());
  // La semana más reciente viene abierta; las demás, plegadas (se abren al tocarlas).
  const [abiertas, setAbiertas] = useState<{ [clave: string]: boolean }>(() => {
    const primera = semanas[0];
    return primera ? { [primera.clave]: true } : {};
  });

  // UN solo reproductor para toda la lista (como el del detalle): al tocar el ▶ de otro intento cambia la fuente y arranca.
  const [activoId, setActivoId] = useState<string | null>(null);
  const [pedirPlay, setPedirPlay] = useState(false);
  const activo = attempts.find((intento) => intento.id === activoId) ?? null;
  const reproductor = useAudioPlayer(activo?.audioUri ?? null);
  const estadoAudio = useAudioPlayerStatus(reproductor);
  useEffect(() => {
    if (!pedirPlay || !activo?.audioUri) return;
    setPedirPlay(false);
    void (async () => {
      await setAudioModeAsync({ playsInSilentMode: true }).catch(() => undefined);
      reproductor.play();
    })();
  }, [pedirPlay, reproductor, activo?.audioUri]);
  const detener = () => {
    reproductor.pause();
    setActivoId(null);
    setPedirPlay(false);
  };
  const alternarAudio = (intento: EvidenceAttempt) => {
    if (!intento.audioUri) return;
    if (activoId === intento.id) {
      if (estadoAudio.playing) {
        reproductor.pause();
        return;
      }
      if (estadoAudio.didJustFinish || (estadoAudio.duration > 0 && estadoAudio.currentTime >= estadoAudio.duration - 0.2)) void Promise.resolve(reproductor.seekTo(0)).catch(() => undefined);
      void (async () => {
        await setAudioModeAsync({ playsInSilentMode: true }).catch(() => undefined);
        reproductor.play();
      })();
      return;
    }
    setActivoId(intento.id);
    setPedirPlay(true);
  };
  const abrirDetalle = (intento: EvidenceAttempt) => {
    reproductor.pause();
    onOpen(intento);
  };

  const tarjeta = (intento: EvidenceAttempt) => {
      const ubicacion = intento.location;
      const latitud = ubicacion ? Number(ubicacion.latitude) : NaN;
      const longitud = ubicacion ? Number(ubicacion.longitude) : NaN;
      const conUbicacion = Number.isFinite(latitud) && Number.isFinite(longitud);
      const segundos = typeof intento.audioDurationSeconds === "number" && intento.audioDurationSeconds > 0 ? Math.round(intento.audioDurationSeconds) : null;
      const partes = [
        `Delantera ${intento.imageUri ? "✓" : "—"}`,
        `Trasera ${intento.rearImageUri ? "✓" : "—"}`,
        intento.audioUri ? `Audio${segundos !== null ? ` ${segundos} s` : ""} ✓` : "Audio —",
        `Ubicación ${conUbicacion ? "✓" : "—"}`,
      ];
      const envio =
        intento.deliveryStatus === "sent"
          ? { texto: "Enviado", fondo: c.exitoFondo, borde: c.exitoBorde, color: c.exito }
          : intento.deliveryStatus === "queued"
            ? { texto: "En cola", fondo: c.doradoFondo, borde: c.doradoBorde, color: c.dorado }
            : { texto: "No se pudo enviar", fondo: "#FDECEA", borde: "#E8A59F", color: c.error };
      const direccion = ubicacion && typeof ubicacion.address === "string" && ubicacion.address.trim() ? ubicacion.address.trim() : null;
      return (
        <View key={intento.id} style={{ backgroundColor: c.superficie, borderColor: c.borde, borderRadius: 18, borderWidth: 1, gap: 10, overflow: "hidden", padding: 10 }}>
          <Pressable
            accessibilityHint="Abre el detalle de este intento"
            accessibilityLabel={`Intento de entrada del ${fechaCorta(intento.occurredAt)}. ${partes.join(", ")}`}
            accessibilityRole="button"
            onPress={() => abrirDetalle(intento)}
            style={{ gap: 10 }}
          >
            <View style={{ flexDirection: "row", gap: 8 }}>
              <View style={{ aspectRatio: 3 / 4, backgroundColor: "#0B0F1A", borderRadius: 12, overflow: "hidden", width: "48.5%" }}>
                <Image resizeMode="cover" source={{ uri: intento.imageUri }} style={{ height: "100%", width: "100%" }} />
                {etiquetaFoto("Delantera")}
              </View>
              {intento.rearImageUri ? (
                <View style={{ aspectRatio: 3 / 4, backgroundColor: "#0B0F1A", borderRadius: 12, overflow: "hidden", width: "48.5%" }}>
                  <Image resizeMode="cover" source={{ uri: intento.rearImageUri }} style={{ height: "100%", width: "100%" }} />
                  {etiquetaFoto("Trasera")}
                </View>
              ) : (
                <View style={{ alignItems: "center", aspectRatio: 3 / 4, backgroundColor: c.doradoFondo, borderColor: c.doradoBorde, borderRadius: 12, borderWidth: 1, justifyContent: "center", paddingHorizontal: 10, width: "48.5%" }}>
                  <Text style={{ color: c.dorado, fontSize: 12.5, fontWeight: "700", textAlign: "center" }}>Sin foto trasera</Text>
                </View>
              )}
            </View>
            <View style={{ gap: 4 }}>
              <View style={{ alignItems: "center", flexDirection: "row", gap: 8, justifyContent: "space-between" }}>
                <Text style={{ color: c.dorado, flexShrink: 1, fontSize: 11.5, fontWeight: "800", letterSpacing: 0.6 }}>INTENTO</Text>
                <View style={{ backgroundColor: envio.fondo, borderColor: envio.borde, borderRadius: 12, borderWidth: 1, paddingHorizontal: 10, paddingVertical: 3 }}>
                  <Text style={{ color: envio.color, fontSize: 12, fontWeight: "800" }}>{envio.texto}</Text>
                </View>
              </View>
              <Text maxFontSizeMultiplier={1.15} style={{ color: c.texto, fontSize: 19, fontWeight: "800", lineHeight: 24 }}>{fechaCorta(intento.occurredAt)}</Text>
            </View>
            {direccion ? <Text numberOfLines={2} style={{ color: c.suave, fontSize: 13.5, lineHeight: 19 }}>{direccion} (aprox.)</Text> : null}
            <View style={{ columnGap: 14, flexDirection: "row", flexWrap: "wrap", rowGap: 2 }}>
              {partes.map((parte) => (
                <Text key={parte} style={{ color: c.tenue, fontSize: 13, fontWeight: "700", lineHeight: 18 }}>{parte}</Text>
              ))}
            </View>
          </Pressable>
          {intento.audioUri ? (
            <View style={{ alignItems: "center", backgroundColor: c.fondoAudio, borderColor: c.borde, borderRadius: 12, borderWidth: 1, flexDirection: "row", gap: 10, paddingHorizontal: 10, paddingVertical: 8 }}>
              <Pressable
                accessibilityLabel={activoId === intento.id && estadoAudio.playing ? "Pausar el audio de este intento" : "Reproducir el audio de este intento"}
                accessibilityRole="button"
                onPress={() => alternarAudio(intento)}
                style={{ alignItems: "center", backgroundColor: c.texto, borderRadius: 18, height: 36, justifyContent: "center", width: 36 }}
              >
                <Text style={{ color: c.superficie, fontSize: 15, fontWeight: "900" }}>{activoId === intento.id && estadoAudio.playing ? "❚❚" : "▶"}</Text>
              </Pressable>
              <View style={{ flex: 1, gap: 4 }}>
                <Text style={{ color: c.texto, fontSize: 13.5, fontWeight: "800" }}>Audio de evidencia</Text>
                <View style={{ backgroundColor: c.borde, borderRadius: 3, height: 5, overflow: "hidden" }}>
                  <View style={{ backgroundColor: c.dorado, height: 5, width: activoId === intento.id && estadoAudio.duration > 0 ? `${Math.min(100, Math.max(0, (estadoAudio.currentTime / estadoAudio.duration) * 100))}%` : "0%" }} />
                </View>
              </View>
              <Text style={{ color: c.suave, fontSize: 13, fontVariant: ["tabular-nums"], fontWeight: "700" }}>
                {activoId === intento.id ? `${tiempo(estadoAudio.currentTime)} / ${tiempo(estadoAudio.duration > 0 ? estadoAudio.duration : intento.audioDurationSeconds ?? 0)}` : tiempo(intento.audioDurationSeconds ?? 0)}
              </Text>
            </View>
          ) : null}
          <View style={{ flexDirection: "row", gap: 8 }}>
            <Pressable
              accessibilityRole="button"
              onPress={() => abrirDetalle(intento)}
              style={{ alignItems: "center", backgroundColor: c.texto, borderRadius: 12, flex: 1, paddingVertical: 11 }}
            >
              <Text style={{ color: c.superficie, fontSize: 14.5, fontWeight: "800" }}>Ver detalle</Text>
            </Pressable>
            {conUbicacion ? (
              <Pressable
                accessibilityLabel="Abrir la ubicación de este intento en el mapa"
                accessibilityRole="button"
                onPress={() => abrirUbicacion(latitud, longitud)}
                style={{ alignItems: "center", backgroundColor: c.doradoFondo, borderColor: c.doradoBorde, borderRadius: 12, borderWidth: 1, flex: 1, paddingVertical: 11 }}
              >
                <Text style={{ color: c.dorado, fontSize: 14.5, fontWeight: "800" }}>Abrir ubicación</Text>
              </Pressable>
            ) : null}
          </View>
        </View>
      );
  };

  return (
    <View style={{ gap: 12 }}>
      <Text maxFontSizeMultiplier={1.15} style={{ color: c.suave, fontSize: 13, lineHeight: 18 }}>Lo más reciente va arriba. Tocá una semana para abrirla.</Text>
      {semanas.map((semana) => {
        const abierta = Boolean(abiertas[semana.clave]);
        const cuantos = semana.intentos.length;
        return (
          <View key={semana.clave} style={{ gap: 10 }}>
            <Pressable
              accessibilityLabel={`${semana.titulo}, ${cuantos} intento${cuantos === 1 ? "" : "s"}`}
              accessibilityRole="button"
              accessibilityState={{ expanded: abierta }}
              onPress={() => {
                if (abierta && activoId !== null && semana.intentos.some((intento) => intento.id === activoId)) detener();
                setAbiertas((previas) => ({ ...previas, [semana.clave]: !previas[semana.clave] }));
              }}
              style={{ alignItems: "center", backgroundColor: abierta ? c.doradoFondo : c.superficie, borderColor: abierta ? c.doradoBorde : c.borde, borderRadius: 14, borderWidth: 1, flexDirection: "row", gap: 10, justifyContent: "space-between", paddingHorizontal: 14, paddingVertical: 12 }}
            >
              <View style={{ flex: 1, gap: 1 }}>
                <Text maxFontSizeMultiplier={1.15} style={{ color: c.texto, fontSize: 15.5, fontWeight: "800" }}>{semana.titulo}</Text>
                <Text style={{ color: c.suave, fontSize: 13 }}>{cuantos} intento{cuantos === 1 ? "" : "s"}</Text>
              </View>
              <Text style={{ color: c.dorado, fontSize: 22, transform: [{ rotate: abierta ? "90deg" : "0deg" }] }}>›</Text>
            </Pressable>
            {abierta ? semana.intentos.map((intento) => tarjeta(intento)) : null}
          </View>
        );
      })}
    </View>
  );
}
