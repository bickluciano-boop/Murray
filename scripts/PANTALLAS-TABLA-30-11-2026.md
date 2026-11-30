# Reorganización de pantallas de la app: tabla "pantalla actual → lugar nuevo" (30/11/2026)

Solo una TABLA. Sin código, sin sacar ninguna función, y **el mapa no se toca** (regla de Luciano del 19/11).
Fuente: secciones `CollapsibleSection` de `App.tsx` (lista de Luciano, 30/11) + lo que ya estaba en las notas (19/11). Estructura destino = la propuesta de Luciano: INICIO · PERFIL · AJUSTES · PANEL · SOS fijo.

## Dentro de Ajustes (secciones de App.tsx)
| # | Sección actual (grupo) | Lugar nuevo | Cambia |
|---|---|---|---|
| 1 | Protege tu iPhone contra robo (permisos, solo iPhone) | Configuración del dispositivo | No (solo el nombre del grupo) |
| 2 | Datos del teléfono (perfil) | Configuración del dispositivo | Sí, sale de "perfil" |
| 3 | Modo perdido — mensaje de recuperación | Modo perdido y cercanía | No |
| 4 | Apariencia (perfil) | Preferencias y apariencia | Sí, sale de "perfil" |
| 5 | Claves de acceso | Claves y seguridad | No |
| 6 | Evidencia y ubicación | Claves y seguridad | No |
| 7 | Modo cercanía | Modo perdido y cercanía | No |
| 8 | Preferencias generales | Preferencias y apariencia | No |
| 9 | Guía: evita que Android bloquee Ojo Guard | Configuración del dispositivo | No |
| 10 | Preparar autonomía para Modo perdido | Configuración del dispositivo | No |
| 11 | Protección reforzada | Configuración del dispositivo | No |
| 12 | Modo personalizado (Android) | Configuración del dispositivo | No |
| 13 | Detección de intentos de desbloqueo (opcional) | Claves y seguridad | No |
| 14 | Envíos pendientes | Diagnóstico Ojo Guard | Sí, sale de "preferencias" (propuesta mía) |
| 15 | Intentos de entrada (galería de fotos de intrusos) | **A decidir**: sale de Ajustes (se consulta, no se configura). ¿Panel o Alertas? | Sí |
| 16 | Ojo Guard MS · Teléfono principal (conexión) | Diagnóstico Ojo Guard | Sí (propuesta mía) |

## Fuera de la lista de App.tsx (ya existen, otros archivos)
| Pieza actual | Lugar nuevo | Cambia |
|---|---|---|
| Familia y amigos (unirse con código, pausar ubicación, SOS y ayudas, salir) | Familia y amigos (Ajustes) | No |
| Cuidado | Familia y amigos (Ajustes) | No |
| Medicamentos: cargarlos | Ajustes (Familia y amigos) | No |
| Medicamentos: tomas de hoy / pendientes | **A decidir**: Inicio (cuidando que el mapa no se toque) | Sí |
| Dr. Ojo Guard (grupo "protección") | Diagnóstico Ojo Guard | A confirmar |
| Actualizar Ojo Guard / versión | Diagnóstico Ojo Guard ("Diagnóstico y actualización") | Solo el nombre |
| Verificar identidad, Borrar cuenta, foto y nombre | Perfil | No |
| Salud y emergencias (Tarjeta Salud, ya hecha) | Salud y emergencias (Ajustes) | No |
| Registros técnicos (Compartir registro) | Panel, con enlace desde Diagnóstico | A confirmar |
| SOS (3 s) | Botón fijo, separado | No |
| Mapa de Inicio | **No se toca** | No |

## Decisiones de Luciano (30/11/2026)
1. Galería "Intentos de entrada" → **Panel**. (Antes de quitarla de Ajustes: verificar que el Panel web muestre las fotos de intrusos; si no, NO se quita.)
2. Medicamentos de hoy / pendientes → **Inicio** (sin tocar el mapa: va como pieza aparte, nunca dentro del mapa).
3. Envíos pendientes y conexión con Ojo Guard MS → **Diagnóstico Ojo Guard**. Aprobado.
4. Dr. Ojo Guard → **Diagnóstico Ojo Guard**.

## Etapas (después de aprobar la tabla), cada una con respaldo, prueba y marcha atrás
1. Nombres de los grupos y orden (no mueve piezas).
2. Mover de a una pieza (empezar por Apariencia).
3. Galería de intrusos (la última, tiene la decisión pendiente).

## Estado
- Etapa 1 (nombres) y etapa 2 (Apariencia -> "Preferencias y apariencia"): APLICADAS el 30/11/2026 en la carpeta de la app (salen en la proxima build). Datos del telefono -> Configuracion del dispositivo: APLICADO tambien. Grupo "Diagnostico Ojo Guard": APLICADO (la tarjeta "Actualizar" se dejo en la lista a proposito). Falta: medicamentos de hoy en Inicio; galeria de intrusos al Panel (al final).

## Cambio de decision (30/11/2026)
- La galeria "Intentos de entrada" SE QUEDA en la app (Luciano: mas comodo que ir al Panel). La etapa "galeria al Panel" queda cancelada. Las fotos tambien siguen en el Panel web.
