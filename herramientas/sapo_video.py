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
    E('Nunca logra comerse esa mosca... y se enoja', 'Caza_mosca', 3.8, C(0, -30, 4, 2.28, 0, .55, .10), C(1.3, -50, 5, 2.13, 0, .58, .20), C(2.0, -24, 6, 1.6, 0, .60, .05), C(3.8, -20, 6, 1.7, 0, .58, 0)),
    E('Pierde una moneda, llora... ¡y la encuentra!', 'Pierde_moneda', 6.0, C(0, -26, 6, 2.0, 0, .52, .05), C(1.2, -34, 10, 2.2, -.1, .40, .10), C(2.0, -22, 6, 1.6, 0, .62, .05), C(3.4, -22, 6, 1.6, 0, .62, .05), C(4.6, -30, 8, 2.0, -.05, .45, .10), C(6.0, -20, 6, 1.6, 0, .62, .05), corte=True),
    E('Se burla de ti', 'Se_burla', 2.8, C(0, -20, 5, 1.7, 0, .58, .05), C(2.8, -28, 5, 1.6, 0, .58, .05), corte=True),
    E('Combo de remo: picotazo, paletazo y remazo', 'Combo_de_remo', 2.6, C(0, -60, 6, 3.2, 0, .46, .45), C(2.6, -56, 7, 3.2, 0, .44, .60), muneco=muneco(1.10, [(.55, 20, 0), (1.12, 20, 30), (1.75, 70, 0)]), tiembla=[(1.12, .012), (1.75, .024)], corte=True),
    E('Ola del pantano', 'Ola_del_pantano', 2.8, C(0, -55, 8, 3.2, 0, .45, .40), C(1.0, -55, 8, 3.4, 0, .40, .70), C(2.8, -60, 9, 3.8, 0, .40, 1.0), muneco=muneco(1.40, [(1.55, 80, 0)]), tiembla=(.95, .022), corte=True),
    E('Molinete de remo... y queda mareado', 'Molinete', 2.4, C(0, -30, 12, 3.6, 0, .40, .15), C(1.5, -40, 12, 3.6, 0, .40, .10), C(2.4, -20, 6, 2.0, 0, .55, 0), munecos=[muneco(.95, [(.95, 20, 60)], -.15), muneco(-.85, [(1.20, 20, -60)], .20)], corte=True),
    E('Burbuja trampa', 'Burbuja_trampa', 3.4, C(0, -35, 5, 2.4, 0, .50, .20), C(1.2, -50, 6, 3.2, 0, .45, .60), C(3.4, -55, 7, 3.4, 0, .45, .70), muneco=muneco(1.25, [(2.75, 60, 0)]), tiembla=(2.75, .02), corte=True),
    E('Lengüetazo', 'Lenguetazo', 1.2, C(0, -56, 6, 2.89, 0, .48, .45), C(1.2, -60, 6, 2.89, 0, .48, .50), muneco=muneco(1.15, [(.50, 40, 0)]), tiembla=(.50, .012), corte=True),
    E('Salto con pértiga y doble patada', 'Salto_con_pertiga', 2.8, C(0, -70, 6, 3.34, 0, .55, .50), C(1.4, -76, 8, 3.5, 0, .55, .75), C(2.8, -70, 6, 3.34, 0, .45, .80), muneco=muneco(1.30, [(1.42, 70, 0)]), tiembla=(1.42, .02), corte=True),
    E('Salta y cae de guata', 'Panzazo', 3.0, C(0, -45, 8, 3.5, 0, .60, .50), C(.9, -45, 14, 4.26, 0, 1.2, .60), C(1.82, -50, 12, 3.5, 0, .45, .95), C(3.0, -45, 10, 3.34, 0, .45, 1.0), muneco=muneco(1.25, [(1.82, 80, 10)]), tiembla=(1.82, .03), corte=True),
    E('¡CROOOAC!', 'Croar', 2.6, C(0, -30, 5, 2.43, 0, .50, .20), C(1.2, -34, 5, 2.28, 0, .50, .25), C(1.45, -55, 6, 3.19, 0, .48, .50), C(2.6, -55, 6, 3.34, 0, .48, .55), muneco=muneco(1.15, [(1.45, 70, 0)]), tiembla=(1.32, .022), corte=True),
    E('Escupitajo venenoso', 'Escupitajo', 2.4, C(0, -45, 6, 2.74, 0, .50, .30), C(1.0, -60, 8, 3.5, 0, .45, .75), C(2.4, -60, 10, 3.5, 0, .40, .85), muneco=muneco(1.55, [(1.30, 30, 10), (1.6, 10, -10)]), corte=True),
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
