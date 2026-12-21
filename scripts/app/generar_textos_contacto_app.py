# Genera scripts/aplicar-textos-contacto-app.ps1 (tanda 5): el correo de soporte real (soporte@ojoguard.app, confirmado por Luciano el 21/12/2026)
# en la pantalla de Ayuda y en los dos avisos de la busqueda por foto de App.tsx (PROXIMA build, Android e iPhone).
# Usa el mismo motor que la tanda 4 (generar_textos_src_app.generar). El MENSAJE final NO lleva comillas dobles adentro.
import importlib.util, os
aqui = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('g4', os.path.join(aqui, 'generar_textos_src_app.py'))
g4 = importlib.util.module_from_spec(spec); spec.loader.exec_module(g4)

APP = 'App.tsx'
FILAS = [
    (APP, 'Ayuda: soporte humano', 'El canal oficial de contacto se mostrará aquí cuando sea definido por Ojo Guard.', 'Para hablar con una persona, escribinos a soporte@ojoguard.app.'),
    (APP, 'busqueda por foto: tope mensual', 'de forma automática — escribinos si esta te tiene que servir igual.', 'de forma automática — escribinos a soporte@ojoguard.app si esta te tiene que servir igual.'),
    (APP, 'busqueda por foto: no se pudo devolver', 'si el problema sigue, escribinos y te devolvemos la búsqueda a mano.', 'si el problema sigue, escribinos a soporte@ojoguard.app y te devolvemos la búsqueda a mano.'),
]

if __name__ == '__main__':
    g4.generar('aplicar-textos-contacto-app.ps1', FILAS, '.bak-21dic2026-textoscontacto', 'App.tsx',
               'Para hablar con una persona, escribinos a soporte@ojoguard.app',
               'LISTO: la app compila bien. El correo de soporte soporte@ojoguard.app ya figura en Ayuda y en los avisos de la busqueda por foto (sale en la PROXIMA build, Android e iPhone).',
               'tanda 5 de la revision de textos: el correo de soporte real en Ayuda y en los avisos de la busqueda por foto.')
