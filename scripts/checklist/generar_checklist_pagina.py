# Genera la pagina para tildar (Artifact) desde scripts/CHECKLIST-CAMBIOS-16DIC2026.md.
# Uso: python3 generar_checklist_pagina.py <salida.html>
# Los ids de los items son c001, c002... por orden en el .md: al agregar items, ponerlos AL FINAL de su seccion NO conserva ids; para no perder tildes, agregar solo al final del archivo o regenerar con cuidado.
import json, re, sys
md = open('/home/user/Murray/scripts/CHECKLIST-CAMBIOS-16DIC2026.md', encoding='utf-8').read().split('\n')
items = []; grupo = ''
for l in md:
    if l.startswith('## '):
        grupo = l[3:].strip(); continue
    m = re.match(r'- \[( |x|~)\] (.*)$', l)
    if not m or not grupo or grupo.startswith('Leyenda'):
        continue
    marca, texto = m.group(1), m.group(2)
    probado = '(P' in texto
    texto = re.sub(r'\s*\((P|B)(,[^)]*)?\)', '', texto).strip()
    s = 'pendiente' if marca == ' ' else 'medias' if marca == '~' else 'probado' if probado else 'sin_probar'
    items.append({'id': 'c%03d' % (len(items) + 1), 's': s, 'g': grupo, 't': texto})
datos = json.dumps(items, ensure_ascii=False).replace('<', '\\u003c')
html = open('/home/user/Murray/scripts/checklist/plantilla.html', encoding='utf-8').read().replace('/*ITEMS*/[]', datos)
open(sys.argv[1], 'w', encoding='utf-8').write(html)
print(len(items), {k: sum(1 for i in items if i['s'] == k) for k in ('probado', 'sin_probar', 'medias', 'pendiente')})
