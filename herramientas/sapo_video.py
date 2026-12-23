"""Video corto del Sapo barquero: su personalidad y sus ataques, con la cámara y el muñeco de práctica del video de la ardilla.

Uso: python3 herramientas/sapo_video.py prueba <escena> 0.5,1.2 salida.jpg | rodar [escenas] | junta salida.mp4
Graba en /tmp/sapo_video.
"""
import inspect, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('ARDILLA', os.path.join(RAIZ, 'arte3d/pruebas/sapo/Sapo_barquero.glb')); os.environ.setdefault('SALIDA', '/tmp/sapo_video')
import ardilla_video as V
C, E, muneco = V.C, V.E, V.muneco
ESCENAS = [
    E('Cobra peaje para cruzar el pantano', 'Idle_loop', 3.0, C(0, 30, 6, 2.74, 0, .50, 0), C(3.0, -18, 4, 2.43, 0, .50, 0), titulo=True),
    E('Nunca logra comerse esa mosca', 'Caza_mosca', 3.8, C(0, -30, 4, 2.28, 0, .55, .10), C(1.3, -50, 5, 2.13, 0, .58, .20), C(2.6, -30, 12, 2.28, 0, .62, .05), C(3.8, -24, 8, 2.43, 0, .55, 0)),
    E('Remazo', 'Remazo', 1.6, C(0, -62, 6, 3.04, 0, .48, .40), C(1.6, -58, 6, 3.04, 0, .45, .45), muneco=muneco(1.00, [(.82, 60, 0)]), tiembla=(.82, .02), corte=True),
    E('Bichero: engancha y tira', 'Bichero', 2.1, C(0, -64, 6, 3.19, 0, .48, .45), C(2.1, -60, 6, 3.04, 0, .48, .45), muneco=muneco(1.10, [(.66, 24, 0), (1.20, -40, 0)]), tiembla=(.66, .012), corte=True),
    E('Lengüetazo', 'Lenguetazo', 1.2, C(0, -56, 6, 2.89, 0, .48, .45), C(1.2, -60, 6, 2.89, 0, .48, .50), muneco=muneco(1.15, [(.50, 40, 0)]), tiembla=(.50, .012), corte=True),
    E('Lanza barro con la pala', 'Paletada_de_barro', 2.4, C(0, -55, 6, 3.04, 0, .45, .30), C(1.0, -58, 8, 3.50, 0, .50, .70), C(2.4, -62, 8, 3.65, 0, .45, .85), muneco=muneco(1.70, [(1.48, 50, 0)]), tiembla=(1.48, .016), corte=True),
    E('Salto con pértiga y doble patada', 'Salto_con_pertiga', 2.8, C(0, -70, 6, 3.34, 0, .55, .50), C(1.4, -76, 8, 3.50, 0, .55, .75), C(2.8, -70, 6, 3.34, 0, .45, .80), muneco=muneco(1.30, [(1.42, 70, 0)]), tiembla=(1.42, .02), corte=True),
    E('Salta y cae de guata', 'Panzazo', 3.0, C(0, -45, 8, 3.50, 0, .60, .50), C(.9, -45, 14, 4.26, 0, 1.2, .60), C(1.82, -50, 12, 3.50, 0, .45, .95), C(3.0, -45, 10, 3.34, 0, .45, 1.0), muneco=muneco(1.25, [(1.82, 80, 10)]), tiembla=(1.82, .03), corte=True),
    E('¡CROOOAC!', 'Croar', 2.6, C(0, -30, 5, 2.43, 0, .50, .20), C(1.2, -34, 5, 2.28, 0, .50, .25), C(1.45, -55, 6, 3.19, 0, .48, .50), C(2.6, -55, 6, 3.34, 0, .48, .55), muneco=muneco(1.15, [(1.45, 70, 0)]), tiembla=(1.32, .022), corte=True),
    E('Escupitajo venenoso', 'Escupitajo', 2.4, C(0, -45, 6, 2.74, 0, .50, .30), C(1.0, -60, 8, 3.50, 0, .45, .75), C(2.4, -60, 10, 3.50, 0, .40, .85), muneco=muneco(1.55, [(1.30, 30, 10), (1.6, 10, -10)]), corte=True),
    E('Humo de pipa', 'Humo_de_pipa', 2.8, C(0, -35, 5, 2.28, 0, .52, .20), C(1.3, -50, 6, 3.04, 0, .50, .50), C(2.8, -55, 6, 3.19, 0, .50, .55), muneco=muneco(1.25, [(1.9, 20, 10), (2.1, 14, -10)]), corte=True),
    E('Muere... y la mosca se le para encima', 'Muerte', 3.4, C(0, -30, 6, 2.58, 0, .50, 0), C(1.2, -36, 10, 2.89, 0, .40, -.10), C(3.4, -60, 18, 2.28, 0, .20, -.30), tiembla=(1.5, .02), corte=True),
    E('...patas arriba', 'Derrotado_loop', 2.4, C(0, -60, 18, 2.28, 0, .20, -.30), C(2.4, -40, 14, 2.13, 0, .20, -.30), pegado=True, apaga=.7),
]
V.ESCENAS[:] = ESCENAS
s = inspect.getsource(V.Rodaje).replace("'Nv 3'", "'Nv 15'").replace("'ARDILLA BELLOTERA'", "'SAPO BARQUERO'").replace("t - 4.0)/.5", "t - 2.8)/.5"); exec(compile(s, V.__file__, 'exec'), V.__dict__)

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'rodar': [V.rodar(int(i)) for i in (a[1:] or range(len(ESCENAS)))]
    elif a[0] == 'junta':
        import sapo_sonido as S; S.junta(a[1])
    elif a[0] == 'prueba':
        from PIL import Image; r = V.Rodaje(int(a[1])); ims = [Image.fromarray(r.cuadro(float(t))) for t in a[2].split(',')]; o = Image.new('RGB', (V.W*len(ims), V.H))
        for k, q in enumerate(ims): o.paste(q, (k*V.W, 0))
        o.resize((o.width//2, o.height//2)).save(a[3], quality=85)
