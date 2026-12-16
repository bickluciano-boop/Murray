# Genera scripts/aplicar-reinicio-prueba2-app.ps1 (app, PROXIMA build iPhone): arregla "Reiniciar como cliente nuevo" cuando el telefono NO esta vinculado.
# Luciano (16/12/2026, iPhone de prueba con la build 82): al mantener apretado "Borrar mi cuenta..." salia "Este telefono no esta vinculado a una cuenta, asi que no hay nada para borrar" y el
# reinicio se cortaba antes de limpiar el llavero (seguia el teclado numerico). Causa: confirmar() corta si borrarEnServidor() devuelve ok:false, y sin vinculo siempre lo devuelve.
# Arreglo: SOLO en modo prueba, si no hay vinculo (o el servidor contesta 401 "ya no esta vinculado") se salta el servidor y se limpia igual lo local (llavero, AsyncStorage, evidencias, identidad).
# Para un cliente comun no cambia nada. Se escribe sobre el src\BorrarCuenta.tsx YA parcheado por aplicar-reinicio-prueba-app.ps1 (be39718). Sin cambios en el panel.
import re
R = '/home/user/Murray/scripts/'
base = open(R + 'aplicar-version-captura-app.ps1', encoding='utf-8-sig').read().replace('\r\n', '\n')
SUF = '.bak-16dic2026-reinicio2'
def psq(s):
    return "'" + s.replace("'", "''") + "'"
F = 'src\\BorrarCuenta.tsx'
filas = []
def cambio(rotulo, viejo, nuevo):
    filas.append((F, rotulo, viejo, nuevo))

cambio('resultado: marca de "sin vinculo"',
 'type Resultado = { ok: true; parcial: boolean } | { ok: false; mensaje: string };',
 'type Resultado = { ok: true; parcial: boolean } | { ok: false; mensaje: string; sinVinculo?: boolean };')

cambio('sin vinculo: lo marca',
 'if (!enrollment) return { ok: false, mensaje:',
 'if (!enrollment) return { ok: false, sinVinculo: true, mensaje:')

cambio('401: lo marca',
 'if (respuesta.status === 401 || dato.error === "unauthorized") return { ok: false, mensaje:',
 'if (respuesta.status === 401 || dato.error === "unauthorized") return { ok: false, sinVinculo: true, mensaje:')

cambio('modo prueba: sin vinculo igual limpia lo local',
 '      const r = await borrarEnServidor();\n'
 '      if (!r.ok) {\n'
 '        setAviso(r.mensaje);\n'
 '        return;\n'
 '      }\n'
 '      await limpiarTelefono(modoPrueba);\n'
 '      setTerminado(r.parcial ? "parcial" : "completo");',
 '      const r = await borrarEnServidor();\n'
 '      // Modo prueba: si el telefono ya no esta vinculado (o el servidor ya no reconoce el vinculo) no hay nada que borrar alla, pero igual se limpia lo local (llavero incluido).\n'
 '      const yaDesvinculado = modoPrueba && !r.ok && r.sinVinculo === true;\n'
 '      if (!r.ok && !yaDesvinculado) {\n'
 '        setAviso(r.mensaje);\n'
 '        return;\n'
 '      }\n'
 '      await limpiarTelefono(modoPrueba);\n'
 '      setTerminado(r.ok && r.parcial ? "parcial" : "completo");')

cambios = "$cambios = @(\n" + ',\n'.join(("    ," if len(filas) == 1 else "    ") + "@(%s, %s, %s, %s)" % tuple(psq(x) for x in f) for f in filas) + "\n)\n"
i0 = base.index('$ErrorActionPreference'); j0 = base.index('Ok "Carpeta correcta"')
cola = base[base.index('$descargas = @()'):].replace('.bak-version', SUF)
MENSAJE = 'LISTO: la app compila bien. Reiniciar como cliente nuevo ahora tambien funciona sin cuenta vinculada (solo pruebas): sale en la PROXIMA build de iPhone.'
cola = re.sub(r'Ok "LISTO: la app compila bien\. Sale en la PROXIMA build[^"]*"', 'Ok "%s"' % MENSAJE, cola)
assert MENSAJE in cola
cabeza = '''# aplicar-reinicio-prueba2-app.ps1 - App (PROXIMA build iPhone): arregla "Reiniciar como cliente nuevo" (solo pruebas) cuando el telefono NO esta vinculado: antes se cortaba con "no hay nada para borrar" y no limpiaba el llavero.
# Ahora, en modo prueba, sin vinculo (o con 401 del servidor) igual limpia lo local: llavero, AsyncStorage, evidencias e identidad. El toque normal y los clientes comunes NO cambian.
# Cambia SOLO src\\BorrarCuenta.tsx (respaldo .bak-16dic2026-reinicio2). Va en la carpeta de la APP. Requiere haber aplicado antes aplicar-reinicio-prueba-app.ps1. No toca el panel.
'''
guardas = '''Ok "Carpeta correcta"
if (-not (Test-Path (Join-Path $raiz "src\\BorrarCuenta.tsx"))) { Mal "No encuentro src\\BorrarCuenta.tsx en esta carpeta."; return }
if ((Contar (Leer (Join-Path $raiz "src\\BorrarCuenta.tsx")).texto 'CLAVES_LLAVERO') -eq 0) { Mal "Falta aplicar antes aplicar-reinicio-prueba-app.ps1 (no esta CLAVES_LLAVERO en BorrarCuenta.tsx)."; return }
if ((Contar (Leer (Join-Path $raiz "src\\BorrarCuenta.tsx")).texto 'yaDesvinculado') -ne 0) { Avi "Esto ya estaba aplicado en la app. No toco nada."; return }
'''
total = cabeza + base[i0:j0] + guardas + cambios + cola
bad = [c for c in total if ord(c) > 127 and c not in 'áéíóúñÁÉÍÓÚÑ¿¡…·—«»−✓✕‹›•']
assert not bad, set(bad)
open(R + 'aplicar-reinicio-prueba2-app.ps1', 'w', encoding='utf-8-sig', newline='').write(total.replace('\n', '\r\n'))
print('ok', len(total), len(filas))
