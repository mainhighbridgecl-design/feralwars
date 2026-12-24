"""Láminas de la Salamandra Malabarista.

    python3 herramientas/malabarista_lamina.py juego              saca las fotos adentro del juego (pruebas/estatua.tscn) a /tmp/malabarista
    python3 herramientas/malabarista_lamina.py diseno [salida]    la lámina del diseño: fotos del juego y detalles de cerca
Por defecto en referencias/monstruos/malabarista.jpg. MALABARISTA=/ruta.glb usa otro modelo.
"""
import multiprocessing as mp, os, subprocess, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from lamina_personaje import *
RAIZ = os.path.dirname(AQUI); GLB = os.environ.get('MALABARISTA', os.path.join(RAIZ, 'arte3d/pruebas/malabarista/Salamandra_malabarista.glb')); SAL = os.path.join(RAIZ, 'referencias/monstruos'); JUE = '/tmp/malabarista'
LUGAR = ['MUNDO=1', 'QUIEN=salamandra_lava', 'LUGAR=3', 'SACA=-13/21', 'GIRO=137', f'MODELO={GLB}']          # un claro frente a la Ciudadela del León, cerca de donde vive
TOMAS = dict(principal=('1860x1620', ['153:5:5.3:1.25:40:0.26:0.24:Guardia_loop@0.35:1.20/0.90/235']),
             poses=('866x1080', ['155:3:5.35:1.58:40:0.0:0.0:Pose_equilibrio_loop@0:0', '146:4:4.2:1.26:40:0.05:0.05:Pose_alto_loop@0:0', '150:9:3.6:0.92:40:0.17:0.16:Pose_gorra_loop@0:0', '152:6:3.7:0.92:40:0.14:0.13:Pose_se_cayo_loop@0:0']))
def juego():
    for n, (tam, T) in TOMAS.items(): os.makedirs(f'{JUE}/{n}', exist_ok=True); subprocess.run([sys.executable, os.path.join(AQUI, 'graba_godot.py'), 'fotos', 'pruebas/estatua.tscn', tam, *LUGAR, f'FOTOS={JUE}/{n}', 'TOMAS=' + ','.join(T)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); print(n, len(os.listdir(f'{JUE}/{n}')))
def _foto(a): w, h, clip, t, g, al, d, f, k = a; return Foto(GLB, LUZ_JUEGO, radio=k.pop('radio', 2.0))(w, h, clip, t, g, al, d, f, **k)
def diseno(salida):
    W, H = 2400, 2560; L = Lamina(W, H, '', 'SALAMANDRA MALABARISTA', ''); d = ImageDraw.Draw(L.o); d.rectangle((0, 0, W, 134), fill=NOCHE); d.text((28, 18), 'SALAMANDRA MALABARISTA', font=letra(80, 900), fill=CLARO); d.text((2372, 66), 'la reina del semáforo · diseño nuevo, hecho desde cero', font=letra(32, 600), fill=LILA, anchor='rm')
    ju = lambda n, k: Image.open(f'{JUE}/{n}/f_{k:03d}.png').convert('RGB'); L.panel(20, 140, 1240, 1080, ju('principal', 0), 'así se ve en el juego, al lado del Maine Coon')
    q, t = 'Guardia_loop', .35; N = [n['name'] for n in Escena(GLB).nodos]; S = tuple(n for n in N if n.startswith(('Semaforo', 'Cartel', 'Luz'))); J = tuple(n for n in N if n.startswith(('Bola', 'Fuego'))); P = []
    for i, (g, al, f, tx) in enumerate(((8, 4, (.10, 1.22, 0), 'de frente'), (-90, 4, (0, 1.22, -.16), 'de perfil'), (196, 9, (.10, 1.18, 0), 'por atrás'))): P.append((1280 + i*370, 140, 360, 530, (q, t, g, al, 7.0, f, dict(sin=S)), tx))
    P += [(1280, 690, 545, 530, (q, .35, -4, 5, 1.72, (0, 1.605, .10), dict(sin=S + J)), 'se pinta antes de cada función'), (1835, 690, 545, 530, (q, .35, 14, 4, .92, (-.262, 1.335, .20), dict(sin=S, clave=30)), 'Foquito: una luciérnaga que se cree fuego')]
    for i, (g, al, di, f, tx, o, kl) in enumerate(((-10, 12, .86, (-.02, 1.765, .10), 'la única moneda que le han dado', S + J, 30), (206, 16, 1.75, (.06, 1.46, -.14), 'tres clavas encendidas en la espalda', S + J, 206 - 170), (52, 14, 2.35, (.46, 1.02, -.32), 'los aros giran en su cola', S + J, 30), (10, 2, 2.0, (-.68, 1.36, -.16), 'el semáforo avisa lo que viene', J, 35), (12, 8, 1.85, (0, .46, .05), 'camina arriba de la pelota', S, 30))): P.append((20 + i*476, 2130, 456, 410, (q, t, g, al, di, f, dict(sin=o, clave=kl)), tx))
    with mp.get_context('fork').Pool(2) as p: I = p.map(_foto, [(w, h, *a) for x, y, w, h, a, tx in P], 1)
    for im, (x, y, w, h, a, tx) in zip(I, P): L.panel(x, y, w, h, im, tx, tam=28 if w > 400 else 26)
    for i, tx in enumerate(('equilibra el semáforo en la nariz', '¡luz roja!: el que se mueve se quema', 'después de la función, pasa el sombrero', '«¿qué bola? yo no boté nada»')): L.panel(20 + i*595, 1240, 575, 717 + 153, ju('poses', i).crop((79, 0, 787, 1071)), tx, tam=28)
    L.guardar(salida)
if __name__ == '__main__':
    a = sys.argv[1:] or ['diseno']
    if a[0] == 'juego': juego()
    else: diseno(a[1] if len(a) > 1 else os.path.join(SAL, 'malabarista.jpg'))
