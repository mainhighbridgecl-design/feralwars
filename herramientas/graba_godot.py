"""Corre, fotografía y graba escenas del juego en el Godot DE VERDAD, con los modelos, los sonidos y el mundo reales.

    python3 herramientas/graba_godot.py copia                                   pone al día la copia del proyecto (/tmp/godot/juego) y la importa
    python3 herramientas/graba_godot.py corre  pruebas/leon_alba.tscn [VAR=valor ...]          la corre sin dibujar (comprobaciones)
    python3 herramientas/graba_godot.py fotos  pruebas/leon_alba.tscn 1280x720 [VAR=valor ...]  la corre dibujando (la escena guarda sus fotos)
    python3 herramientas/graba_godot.py video  pruebas/leon_alba.tscn salida.avi 1280x720 [VAR=valor ...]   la graba cuadro por cuadro, con sonido

Los VAR=valor son variables de entorno para la escena (OS.get_environment). Sin tarjeta de video dibuja con el procesador: para probar
conviene que la escena solo dibuje los cuadros que mira (RenderingServer.render_loop_enabled = false y force_draw() cuando toca).
La primera importación tarda unos minutos; después solo lo que cambió. No escribe nada en el repo.
"""
import os, shutil, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from foto_godot import BASE, BIN, RAIZ, instala

P = os.path.join(BASE, 'juego'); CARPETAS = ('arte', 'arte3d', 'juego', 'juego3d', 'pruebas')


def copia():
    """Deja en P lo mismo que hay en el repo (sin tocar la caché de Godot) e importa lo nuevo."""
    instala(); os.makedirs(P, exist_ok=True); n = b = 0; hay = set()
    for c in CARPETAS:
        for d, _, fs in os.walk(os.path.join(RAIZ, c)):
            for f in fs:
                if f.endswith(('.import', '.uid', '.pyc')): continue
                r = os.path.relpath(os.path.join(d, f), RAIZ); hay.add(r); x, y = os.path.join(RAIZ, r), os.path.join(P, r)
                if not os.path.exists(y) or os.path.getsize(x) != os.path.getsize(y) or int(os.stat(x).st_mtime) != int(os.stat(y).st_mtime):
                    if os.path.exists(y) and os.path.getsize(x) == os.path.getsize(y) and open(x, 'rb').read() == open(y, 'rb').read(): shutil.copystat(x, y); continue
                    os.makedirs(os.path.dirname(y), exist_ok=True); shutil.copy2(x, y); n += 1
        for d, _, fs in os.walk(os.path.join(P, c)):
            for f in fs:
                r = os.path.relpath(os.path.join(d, f), P); base = r.rsplit('.', 1)[0] if r.endswith(('.import', '.uid')) else r
                if base not in hay: os.remove(os.path.join(P, r)); b += 1
    shutil.copy2(os.path.join(RAIZ, 'project.godot'), P)
    for extra in ('revisa_todo.gd', 'revisa_todo.tscn', 'herramientas', 'referencias', 'tienda', 'servidor', 'docs', 'paquetes'):       # que no pierda tiempo en eso
        q = os.path.join(P, extra); shutil.rmtree(q, ignore_errors=True) if os.path.isdir(q) else (os.path.exists(q) and os.remove(q))
    r = subprocess.run([BIN, '--headless', '--import'], cwd=P, capture_output=True, text=True, stdin=subprocess.DEVNULL)
    mal = [x for x in (r.stderr + r.stdout).splitlines() if 'ERROR' in x or 'Parse Error' in x]
    print(f'{n} archivos copiados, {b} borrados · importación: ' + ('bien' if not mal else f'{len(mal)} errores: ' + ' | '.join(mal[:4])))


def corre(escena, modo, salida='', tam='1280x720', var=()):
    e = dict(os.environ, **dict(v.split('=', 1) for v in var)); w, h = tam.split('x')
    if modo == 'corre': orden = [BIN, '--headless', '--fixed-fps', '30', 'res://' + escena]
    else:
        orden = ['xvfb-run', '-a', '-s', f'-screen 0 {w}x{h}x24', BIN, '--rendering-method', 'gl_compatibility', '--rendering-driver', 'opengl3', '--resolution', tam, '--fixed-fps', '30']
        orden += (['--write-movie', os.path.abspath(salida)] if modo == 'video' else ['--audio-driver', 'Dummy']) + ['res://' + escena]
    r = subprocess.run(orden, cwd=P, env=e, capture_output=True, text=True, stdin=subprocess.DEVNULL)
    T = [x for x in (r.stdout + '\n' + r.stderr).splitlines() if x.strip()]; ve = []
    for x in T:
        if any(k in x for k in ('OpenGL API', 'Godot Engine v', 'xkbcomp', 'XKEYBOARD', 'keysym', 'Movie Maker', 'Done recording', '----')): continue
        ve.append(x)
    print('\n'.join(ve[-160:])); return r.returncode


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    if a[0] == 'copia': copia()
    elif a[0] == 'corre': sys.exit(corre(a[1], 'corre', var=a[2:]))
    elif a[0] == 'fotos': sys.exit(corre(a[1], 'fotos', tam=a[2], var=a[3:]))
    elif a[0] == 'video': sys.exit(corre(a[1], 'video', a[2], a[3], a[4:]))
