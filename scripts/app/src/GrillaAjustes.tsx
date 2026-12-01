import { useEffect, useState, type ReactNode } from "react";
import { Image, Pressable, Text, View, type ImageSourcePropType } from "react-native";

import { registrarApertura } from "./aperturasAjustes";
import type { GrupoConfiguracion } from "./GruposConfiguracion";
import { RelojCaidasDetalle } from "./RelojCaidasAviso";
import { TarjetaSaludPantalla } from "./TarjetaSaludPantalla";

/**
 * Ajustes › Configuración (30/11/2026, pedido de Luciano): en vez de una lista larga de tarjetas, una GRILLA de cuadraditos de a tres, cada uno con su ícono
 * y un nombre corto. Menos filas y más compacto:
 *
 *   Salud · Reloj · Familia
 *   Claves y seguridad (candado) · Evidencias (cámara) · Modo perdido
 *   Preferencias y apariencia · Diagnóstico · Actualizar (solo Android)
 *
 * Al tocar un cuadradito se abre su contenido completo, como antes: Salud abre su pantalla, Reloj despliega su información debajo de la primera fila y los
 * demás abren su grupo. No cambia ninguna función ni los textos de adentro, y no toca el mapa del Inicio. "Permisos de Android" queda arriba, en una franja
 * angosta (BandaPermisos con `compacta`), y "Verificar mi identidad" pasó a Perfil.
 */

type Paleta = { [clave: string]: string };

type Props = {
  paleta: Paleta;
  android: boolean;
  onElegir: (grupo: GrupoConfiguracion) => void;
};

type Celda = {
  clave: string;
  /** El nombre, un elemento por renglón: una palabra sola va entera en un renglón; si son dos, una arriba y otra abajo (nunca se parte una palabra). */
  lineas: string[];
  etiqueta: string;
  icono: ReactNode;
  activa?: boolean;
  onPress: () => void;
};

const IMAGENES: { [clave: string]: ImageSourcePropType } = {
  familia: require("../assets/config-familia.png"),
  fotos: require("../assets/config-camara.png"),
  perdido: require("../assets/config-radar.png"),
  preferencias: require("../assets/config-ajustes.png"),
  diagnostico: require("../assets/config-chequeo.png"),
  actualizacion: require("../assets/config-actualizar.png"),
};

function IconoImagen({ clave }: { clave: string }) {
  const fuente = IMAGENES[clave];
  if (!fuente) return null;
  return <Image source={fuente} style={{ height: 38, width: 38 }} resizeMode="contain" />;
}

/** Cruz roja de Salud (la misma de siempre, dibujada con vistas). */
function IconoSalud() {
  return (
    <View style={{ alignItems: "center", backgroundColor: "#C0392B", borderRadius: 11, height: 38, justifyContent: "center", width: 38 }}>
      <View style={{ backgroundColor: "#FFFFFF", borderRadius: 1.5, height: 5, position: "absolute", width: 20 }} />
      <View style={{ backgroundColor: "#FFFFFF", borderRadius: 1.5, height: 20, position: "absolute", width: 5 }} />
    </View>
  );
}

/** Reloj azul (el mismo de siempre, dibujado con vistas). */
function IconoReloj() {
  return (
    <View style={{ alignItems: "center", backgroundColor: "#2F6FED", borderRadius: 11, height: 38, justifyContent: "center", width: 38 }}>
      <View style={{ borderColor: "#FFFFFF", borderRadius: 6, borderWidth: 2, height: 19, width: 16 }} />
      <View style={{ backgroundColor: "#FFFFFF", borderRadius: 1.5, height: 2, position: "absolute", top: 6, width: 8 }} />
      <View style={{ backgroundColor: "#FFFFFF", borderRadius: 1.5, bottom: 6, height: 2, position: "absolute", width: 8 }} />
    </View>
  );
}

/** Candado de Claves y seguridad, dibujado con vistas. */
function IconoCandado({ color }: { color: string }) {
  return (
    <View style={{ alignItems: "center", height: 38, justifyContent: "center", width: 38 }}>
      <View
        style={{
          borderBottomWidth: 0,
          borderColor: color,
          borderTopLeftRadius: 9,
          borderTopRightRadius: 9,
          borderWidth: 3.5,
          height: 15,
          width: 18,
        }}
      />
      <View style={{ backgroundColor: color, borderRadius: 5, height: 17, width: 26 }}>
        <View style={{ alignSelf: "center", backgroundColor: "#FFFFFF", borderRadius: 2, height: 6, marginTop: 5, width: 4 }} />
      </View>
    </View>
  );
}

export function GrillaAjustes({ paleta, android, onElegir }: Props) {
  const [saludAbierta, setSaludAbierta] = useState(false);
  const [relojAbierto, setRelojAbierto] = useState(false);
  const c = {
    superficie: paleta.superficieHonda ?? paleta.superficie ?? "#FFFFFF",
    borde: paleta.borde ?? "#DFE4F0",
    texto: paleta.texto ?? "#14213D",
    suave: paleta.textoSuave ?? "#4A5578",
    doradoBorde: paleta.doradoBorde ?? "#E0B84A",
    doradoFondo: paleta.doradoFondo ?? "#FFF4D6",
  };

  // El buscador de Ajustes puede abrir Salud y desplegar el Reloj.
  useEffect(() => registrarApertura("salud", () => setSaludAbierta(true)), []);
  useEffect(() => registrarApertura("reloj", () => setRelojAbierto(true)), []);

  const filaUno: Celda[] = [
    { clave: "salud", lineas: ["Salud"], etiqueta: "Salud y emergencias. Tu tarjeta de salud", icono: <IconoSalud />, onPress: () => setSaludAbierta(true) },
    {
      clave: "reloj",
      lineas: ["Reloj"],
      etiqueta: "Reloj con detección de caídas. Un complemento por si te caes",
      icono: <IconoReloj />,
      activa: relojAbierto,
      onPress: () => setRelojAbierto((v) => !v),
    },
    { clave: "familia", lineas: ["Familia"], etiqueta: "Familia y amigos. Unirme con un código, pausar mi ubicación y el SOS", icono: <IconoImagen clave="familia" />, onPress: () => onElegir("familia") },
  ];
  const filaDos: Celda[] = [
    { clave: "claves", lineas: ["Claves y", "seguridad"], etiqueta: "Claves y seguridad. PIN de administrador, evidencia y detección de intentos", icono: <IconoCandado color={c.texto} />, onPress: () => onElegir("claves") },
    { clave: "fotos", lineas: ["Evidencias"], etiqueta: "Evidencias. Los intentos de entrada de este teléfono, con fotos, audio y ubicación", icono: <IconoImagen clave="fotos" />, onPress: () => onElegir("fotos") },
    { clave: "perdido", lineas: ["Modo", "perdido"], etiqueta: "Modo perdido y cercanía", icono: <IconoImagen clave="perdido" />, onPress: () => onElegir("perdido") },
  ];
  const filaTres: Celda[] = [
    { clave: "preferencias", lineas: ["Preferencias"], etiqueta: "Preferencias y apariencia. Modo noche, fondo, modo preventivo y envíos pendientes", icono: <IconoImagen clave="preferencias" />, onPress: () => onElegir("preferencias") },
    { clave: "diagnostico", lineas: ["Diagnóstico"], etiqueta: "Diagnóstico Ojo Guard. Chequeo del teléfono, envíos pendientes y conexión", icono: <IconoImagen clave="diagnostico" />, onPress: () => onElegir("diagnostico") },
    ...(android
      ? [{ clave: "actualizacion", lineas: ["Actualizar"], etiqueta: "Actualizar Ojo Guard. Versión instalada y buscar una nueva", icono: <IconoImagen clave="actualizacion" />, onPress: () => onElegir("actualizacion") }]
      : []),
  ];

  const fila = (celdas: Celda[]) => (
    <View key={celdas.map((x) => x.clave).join("-")} style={{ flexDirection: "row", gap: 10 }}>
      {celdas.map((x) => (
        <Pressable
          key={x.clave}
          accessibilityLabel={x.etiqueta}
          accessibilityRole="button"
          accessibilityState={x.clave === "reloj" ? { expanded: Boolean(x.activa) } : {}}
          onPress={x.onPress}
          style={{
            alignItems: "center",
            aspectRatio: 1,
            backgroundColor: x.activa ? c.doradoFondo : c.superficie,
            borderColor: x.activa ? c.doradoBorde : c.borde,
            borderRadius: 18,
            borderWidth: 1,
            flex: 1,
            gap: 4,
            justifyContent: "center",
            paddingHorizontal: 6,
          }}
        >
          {x.icono}
          {/* Un renglón por línea del nombre, todos con el mismo tamaño (11,5): una palabra sola va entera y las de dos van una arriba y otra abajo. Si alguna no entrara, se achica sola en vez de partirse. */}
          <View style={{ height: 30, justifyContent: "center" }}>
            {x.lineas.map((linea) => (
              <Text key={linea} adjustsFontSizeToFit maxFontSizeMultiplier={1.15} minimumFontScale={0.8} numberOfLines={1} style={{ color: c.texto, fontSize: 11.5, fontWeight: "800", lineHeight: 14, textAlign: "center" }}>
                {linea}
              </Text>
            ))}
          </View>
        </Pressable>
      ))}
      {Array.from({ length: Math.max(0, 3 - celdas.length) }, (_, i) => (
        <View key={`vacio-${i}`} style={{ flex: 1 }} />
      ))}
    </View>
  );

  return (
    <View style={{ gap: 10, marginBottom: 12, marginTop: 2 }}>
      {fila(filaUno)}
      {relojAbierto ? (
        <View style={{ backgroundColor: c.superficie, borderColor: c.borde, borderRadius: 14, borderWidth: 1, overflow: "hidden" }}>
          <View style={{ gap: 1, paddingHorizontal: 14, paddingVertical: 10 }}>
            <Text style={{ color: c.texto, fontSize: 15, fontWeight: "800" }}>Reloj con detección de caídas</Text>
            <Text style={{ color: c.suave, fontSize: 13, lineHeight: 18 }}>Un complemento por si te caes</Text>
          </View>
          <RelojCaidasDetalle paleta={paleta} />
        </View>
      ) : null}
      {fila(filaDos)}
      {fila(filaTres)}
      <TarjetaSaludPantalla onCerrar={() => setSaludAbierta(false)} paleta={paleta} visible={saludAbierta} />
    </View>
  );
}
