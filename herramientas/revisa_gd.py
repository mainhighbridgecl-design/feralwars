"""Revisa el código del juego con el Godot DE VERDAD, en unos segundos y sin abrir el editor.

    python3 herramientas/revisa_gd.py            juego/ y juego3d/
    python3 herramientas/revisa_gd.py --todo     también pruebas/

Correrlo siempre antes de subir código o de mandar el zip. Muestra cada error con su archivo y su línea (los mismos que saldrían al
abrir el proyecto: tipos que no se pueden adivinar, nombres que no existen, sangría...) y sale con 1 si hay alguno.

Cómo: junta en /tmp/godot/codigo una copia liviana (el código, las escenas y solo las imágenes y modelos que el código precarga), la
importa y abre una escena que carga cada .gd con los autoload puestos. No escribe nada en el repo. No juega: un error que solo pasa
jugando (un nodo que falta, una red caída) no se ve acá.
"""
import json, os, re, shutil, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from foto_godot import BASE, BIN, RAIZ, instala

GUION = '''extends Node
func _ready() -> void:
	var lista: Array = JSON.parse_string(FileAccess.get_file_as_string("res://revisa_lista.json"))
	for r in lista: ResourceLoader.load(r)
	print("FIN")
	get_tree().quit()
'''
ESCENA = '[gd_scene load_steps=2 format=3]\n[ext_resource type="Script" path="res://revisa_todo.gd" id="1"]\n[node name="R" type="Node"]\nscript = ExtResource("1")\n'
TEXTO = ('.gd', '.tscn', '.tres', '.gdshader', '.gdshaderinc')


def archivos(carpetas):
    return sorted(os.path.relpath(os.path.join(d, f), RAIZ).replace(os.sep, '/') for c in carpetas for d, _, fs in os.walk(os.path.join(RAIZ, c)) for f in fs if f.endswith('.gd'))

def necesita(ruta):
    """Qué otros archivos pide uno apenas se carga: preload(), extends "res://..." y los recursos de una escena."""
    if not ruta.endswith(TEXTO): return []
    s = open(os.path.join(RAIZ, ruta), encoding='utf-8').read(); s = re.sub(r'^\s*#.*$', '', s, flags=re.M) if ruta.endswith('.gd') else s
    p = r'preload\(\s*"res://([^"]+)"|^extends\s+"res://([^"]+)"' if ruta.endswith('.gd') else (r'#include\s+"res://([^"]+)"' if 'gdshader' in ruta else r'path="res://([^"]+)"')
    q = [next(x for x in m if x) if isinstance(m, tuple) else m for m in re.findall(p, s, re.M)]; d = os.path.dirname(ruta)
    return q + ([os.path.normpath(os.path.join(d, x)).replace(os.sep, '/') for x in re.findall(r'preload\(\s*"(?!res://)([^"]+)"', s)] if ruta.endswith('.gd') else [])

def revisa(todo=False):
    instala(); P = os.path.join(BASE, 'codigo'); os.makedirs(P, exist_ok=True); L = archivos(('juego', 'juego3d') + (('pruebas',) if todo else ()))
    cfg = open(os.path.join(RAIZ, 'project.godot'), encoding='utf-8').read(); pila = L + re.findall(r'"\*?res://([^"]+)"', cfg); va = {'project.godot'}
    while pila:                                    # todo lo que hace falta, siguiendo la cadena
        r = pila.pop()
        if r in va or not os.path.isfile(os.path.join(RAIZ, r)): continue
        va.add(r); pila += necesita(r)
    for d, _, fs in os.walk(P):                    # fuera lo que ya no está en el repo
        if '.godot' in d.split(os.sep): continue
        for f in fs:
            r = os.path.relpath(os.path.join(d, f), P).replace(os.sep, '/')
            if r not in va and not (r.endswith(('.import', '.uid')) and r.rsplit('.', 1)[0] in va): os.remove(os.path.join(d, f))
    for r in va:                                   # y se copia solo lo que cambió (así la importación queda guardada)
        a, b = os.path.join(RAIZ, r), os.path.join(P, r)
        if not os.path.exists(b) or os.stat(a).st_mtime != os.stat(b).st_mtime or os.path.getsize(a) != os.path.getsize(b): os.makedirs(os.path.dirname(b), exist_ok=True); shutil.copy2(a, b)
    json.dump(['res://' + x for x in L], open(os.path.join(P, 'revisa_lista.json'), 'w')); open(os.path.join(P, 'revisa_todo.gd'), 'w').write(GUION); open(os.path.join(P, 'revisa_todo.tscn'), 'w').write(ESCENA)
    corre = lambda *a: subprocess.run([BIN, '--headless', *a], cwd=P, capture_output=True, text=True, timeout=600, stdin=subprocess.DEVNULL)
    corre('--import'); r = corre('res://revisa_todo.tscn'); T = (r.stderr + '\n' + r.stdout).splitlines(); mal = set()
    for k, x in enumerate(T):
        m = re.search(r'(?:Parse|Compile) Error: (.*)', x)
        if m and 'depended scripts' not in m[1]: mal.add((next((re.search(r'\((res://[^)]+)\)', y)[1] for y in T[k + 1:k + 3] if '(res://' in y), '?').removeprefix('res://'), m[1]))
    for d, x in sorted(mal): print(f'  {d}   {x}')
    if 'FIN' not in r.stdout: print('  Godot no terminó de revisar:\n' + '\n'.join(T[-12:])); return 1
    print(f'{len(L)} scripts revisados con Godot 4.8: ' + ('sin errores' if not mal else f'{len(mal)} errores')); return 1 if mal else 0


if __name__ == '__main__': sys.exit(revisa('--todo' in sys.argv))
