import { useEffect, useRef, useState } from "react";
import { ActivityIndicator, Image, Linking, Pressable, Text, View } from "react-native";
import { CameraView, useCameraPermissions } from "expo-camera";
import * as ImagePicker from "expo-image-picker";
import { cargarIdentidad, guardarPerfil, mismoArchivo } from "./ArranqueIdentidad";
import { dejarDeCompartirFoto, fotoSubida, marcarFotoSubida, subirFotoPerfil } from "./fotoPerfilServidor";
import { Icono } from "./Iconos";
import { MiNombre } from "./MiNombre";
import { avisarCamaraAbierta, soltarAvisoCamara, type PaletaIdentidad } from "./VerificarIdentidad";

// Tarjeta "Mi foto de perfil" dentro de Perfil: ver la foto, cambiarla con la camara de la app (en algunos Android, como Xiaomi, la camara del
// sistema saca a la app) o elegir otra de la galeria. La foto se guarda en el telefono y se comparte con el circulo (el servidor se la muestra
// solo a quienes ya ven a esta persona en la lista de familia).

const DORADO = "#D4A94D";

export function FotoPerfil({ paleta, noche }: { paleta: PaletaIdentidad; noche: boolean }) {
  const [perfilUri, setPerfilUri] = useState<string | null>(null);
  const [compartida, setCompartida] = useState(true);
  const [fotoRota, setFotoRota] = useState(false);
  const [nuevaUri, setNuevaUri] = useState<string | null>(null);
  const [cargando, setCargando] = useState(true);
  const [camaraAbierta, setCamaraAbierta] = useState(false);
  const [camaraLista, setCamaraLista] = useState(false);
  const [permisoCamara, pedirPermisoCamara] = useCameraPermissions();
  const camaraRef = useRef<CameraView>(null);
  const [ocupado, setOcupado] = useState(false);
  const [aviso, setAviso] = useState("");
  const [sinPermiso, setSinPermiso] = useState(false);

  const azul = noche ? "#7C9CFF" : paleta.doradoRelleno;
  const azulSuave = noche ? "#1A2757" : "#E4EBFC";

  useEffect(() => {
    let vivo = true;
    void cargarIdentidad().then((identidad) => {
      if (!vivo) return;
      setPerfilUri(identidad?.perfilUri ?? null);
      void fotoSubida().then((subida) => {
        if (vivo) setCompartida(!identidad?.perfilUri || (subida !== null && mismoArchivo(subida, identidad.perfilUri)));
      });
      setCargando(false);
    });
    return () => {
      vivo = false;
    };
  }, []);

  async function abrirCamara() {
    if (ocupado) return;
    setAviso("");
    setSinPermiso(false);
    let concedido = permisoCamara?.granted === true;
    if (!concedido) {
      const respuesta = await pedirPermisoCamara().catch(() => null);
      concedido = respuesta?.granted === true;
    }
    if (!concedido) {
      setSinPermiso(true);
      setAviso("Necesitamos la cámara para sacar la foto. Actívala en los ajustes del teléfono y vuelve.");
      return;
    }
    setNuevaUri(null);
    setCamaraLista(false);
    setCamaraAbierta(true);
  }

  async function sacarConCamara() {
    if (ocupado || !camaraLista) return;
    setOcupado(true);
    setAviso("");
    try {
      const sacar = () => camaraRef.current?.takePictureAsync({ base64: false, quality: 0.7, skipProcessing: false });
      // En iPhone la camara avisa "lista" un instante antes de poder sacar y a veces la primera falla: se reintenta una vez.
      let foto = await Promise.resolve(sacar()).catch(() => null);
      if (!foto?.uri) {
        await new Promise<void>((listo) => setTimeout(listo, 700));
        foto = await Promise.resolve(sacar()).catch(() => null);
      }
      if (foto?.uri) {
        setNuevaUri(foto.uri);
        setFotoRota(false);
        setCamaraAbierta(false);
      } else {
        setAviso("No se pudo sacar la foto. Prueba de nuevo.");
      }
    } finally {
      setOcupado(false);
    }
  }

  async function elegirDeGaleria() {
    if (ocupado) return;
    setOcupado(true);
    setAviso("");
    setSinPermiso(false);
    try {
      // La galeria del sistema tambien manda la app a segundo plano: se avisa para que la guardia no lo tome por una salida de la app.
      avisarCamaraAbierta();
      const resultado = await ImagePicker.launchImageLibraryAsync({ mediaTypes: ["images"], quality: 0.85 });
      const uri = resultado.canceled ? null : (resultado.assets[0]?.uri ?? null);
      if (uri) {
        setNuevaUri(uri);
        setFotoRota(false);
      }
    } catch {
      setAviso("No se pudo abrir la galería. Prueba de nuevo.");
    } finally {
      soltarAvisoCamara();
      setOcupado(false);
    }
  }

  async function usarFoto() {
    if (!nuevaUri || ocupado) return;
    setOcupado(true);
    setAviso("");
    try {
      const guardada = await guardarPerfil(nuevaUri);
      if (guardada) {
        setPerfilUri(guardada.perfilUri);
        setFotoRota(false);
        const subida = await subirFotoPerfil(guardada.perfilUri);
        if (subida) await marcarFotoSubida(guardada.perfilUri);
        setCompartida(subida);
        setNuevaUri(null);
        setAviso(subida ? "Listo, tu foto de perfil quedó guardada y tu círculo ya la ve." : "Tu foto quedó guardada en este teléfono, pero no se pudo compartir con tu círculo. Revisa la conexión y toca Compartir con mi círculo.");
      } else {
        setAviso("No se pudo guardar la foto. Revisa que el teléfono tenga espacio y prueba de nuevo.");
      }
    } finally {
      setOcupado(false);
    }
  }

  async function compartirAhora() {
    if (!perfilUri || ocupado) return;
    setOcupado(true);
    setAviso("");
    try {
      const subida = await subirFotoPerfil(perfilUri);
      if (subida) await marcarFotoSubida(perfilUri);
      setCompartida(subida);
      setAviso(subida ? "Listo, tu círculo ya ve tu foto." : "No se pudo compartir. Revisa la conexión y prueba de nuevo.");
    } finally {
      setOcupado(false);
    }
  }

  async function dejarDeCompartir() {
    if (ocupado) return;
    setOcupado(true);
    setAviso("");
    try {
      const listo = await dejarDeCompartirFoto();
      if (listo) setCompartida(false);
      setAviso(listo ? "Listo: tu círculo ya no ve tu foto. Sigue guardada en este teléfono y la puedes volver a compartir cuando quieras." : "No se pudo dejar de compartir. Revisa la conexión y prueba de nuevo.");
    } finally {
      setOcupado(false);
    }
  }

  // Botones chicos (36 de alto): la tarjeta ocupa poco lugar y todo se ve sin bajar.
  const chico = (texto: string, onPress: () => void, opciones: { principal?: boolean; deshabilitado?: boolean } = {}) => (
    <Pressable
      accessibilityRole="button"
      disabled={opciones.deshabilitado === true}
      onPress={onPress}
      style={{
        minHeight: 38,
        borderRadius: 19,
        alignItems: "center",
        justifyContent: "center",
        paddingHorizontal: 14,
        backgroundColor: opciones.principal ? paleta.doradoRelleno : "transparent",
        borderWidth: opciones.principal ? 0 : 1.5,
        borderColor: azul,
        opacity: opciones.deshabilitado ? 0.45 : 1,
      }}
    >
      <Text maxFontSizeMultiplier={1.15} style={{ color: opciones.principal ? paleta.sobreDorado : azul, fontSize: 14, fontWeight: "800" }}>{texto}</Text>
    </Pressable>
  );

  const mostrada = nuevaUri ?? perfilUri;
  const sinFoto = !mostrada || (fotoRota && !nuevaUri);

  const avatar = cargando ? (
    <View style={{ width: 84, height: 84, alignItems: "center", justifyContent: "center" }}>
      <ActivityIndicator color={azul} />
    </View>
  ) : !sinFoto ? (
    <Image onError={() => setFotoRota(true)} source={{ uri: mostrada ?? "" }} resizeMode="cover" style={{ width: 84, height: 84, borderRadius: 42, borderWidth: 3, borderColor: DORADO }} />
  ) : (
    <View style={{ width: 84, height: 84, borderRadius: 42, backgroundColor: azulSuave, borderWidth: 2, borderStyle: "dashed", borderColor: DORADO, alignItems: "center", justifyContent: "center" }}>
      <Icono nombre="persona" color={azul} tam={40} />
    </View>
  );

  return (
    <>
    <MiNombre paleta={paleta} noche={noche} />
    <View style={{ backgroundColor: paleta.superficie, borderRadius: 16, borderWidth: 1, borderColor: paleta.borde, paddingHorizontal: 14, paddingVertical: 12, marginBottom: 10 }}>
      {camaraAbierta ? (
        <View style={{ alignItems: "center", gap: 10 }}>
          <View style={{ width: 200, height: 200, borderRadius: 100, overflow: "hidden", borderWidth: 4, borderColor: DORADO, backgroundColor: "#000" }}>
            <CameraView ref={camaraRef} facing="front" mirror animateShutter={false} onCameraReady={() => setCamaraLista(true)} style={{ flex: 1 }} />
          </View>
          <View style={{ flexDirection: "row", flexWrap: "wrap", gap: 8, justifyContent: "center" }}>
            {chico(camaraLista ? "Sacar la foto" : "Preparando la cámara…", () => void sacarConCamara(), { principal: true, deshabilitado: ocupado || !camaraLista })}
            {chico("Cancelar", () => setCamaraAbierta(false), { deshabilitado: ocupado })}
          </View>
        </View>
      ) : (
        <View style={{ alignItems: "center", flexDirection: "row", gap: 14 }}>
          {avatar}
          <View style={{ flex: 1, gap: 6 }}>
            <Text accessibilityRole="header" maxFontSizeMultiplier={1.15} style={{ color: paleta.texto, fontSize: 16, fontWeight: "800" }}>
              Mi foto de perfil
            </Text>
            <Text maxFontSizeMultiplier={1.15} style={{ color: paleta.textoMedio, fontSize: 12.5, lineHeight: 17 }}>
              La ve tu círculo en el mapa y las listas.
            </Text>
            <View style={{ flexDirection: "row", flexWrap: "wrap", gap: 8 }}>
              {nuevaUri ? (
                <>
                  {chico("Usar esta foto", () => void usarFoto(), { principal: true, deshabilitado: ocupado })}
                  {chico("Sacar otra", () => void abrirCamara(), { deshabilitado: ocupado })}
                  {chico("Cancelar", () => setNuevaUri(null), { deshabilitado: ocupado })}
                </>
              ) : (
                <>
                  {chico(perfilUri ? "Cámara" : "Sacarme una foto", () => void abrirCamara(), { principal: !(perfilUri && !compartida), deshabilitado: ocupado || cargando })}
                  {chico("Galería", () => void elegirDeGaleria(), { deshabilitado: ocupado || cargando })}
                  {perfilUri && !compartida ? chico("Compartir con mi círculo", () => void compartirAhora(), { principal: true, deshabilitado: ocupado }) : null}
                  {sinPermiso ? chico("Abrir ajustes", () => void Linking.openSettings()) : null}
                </>
              )}
            </View>
          </View>
        </View>
      )}
      {fotoRota && !nuevaUri && perfilUri ? (
        <Text style={{ color: paleta.textoMedio, fontSize: 13, lineHeight: 18, marginTop: 10 }}>
          No encontramos tu foto en este teléfono. Saca o elige una nueva para que vuelva a verse.
        </Text>
      ) : null}
      {aviso ? (
        <Text accessibilityLiveRegion="polite" style={{ color: sinPermiso ? paleta.peligro : paleta.textoMedio, fontSize: 13, lineHeight: 18, marginTop: 10 }}>
          {aviso}
        </Text>
      ) : null}
      {ocupado && !camaraAbierta ? <ActivityIndicator color={azul} style={{ marginTop: 10 }} /> : null}
      {perfilUri && compartida && !camaraAbierta && !nuevaUri ? (
        <Pressable accessibilityRole="button" disabled={ocupado} onPress={() => void dejarDeCompartir()} style={{ alignSelf: "flex-start", opacity: ocupado ? 0.45 : 1, paddingTop: 10 }}>
          <Text maxFontSizeMultiplier={1.15} style={{ color: azul, fontSize: 13.5, fontWeight: "800" }}>Dejar de compartir mi foto</Text>
        </Pressable>
      ) : null}
    </View>
    </>
  );
}
