"""Video corto de la Rata de granero: su personalidad y sus ataques, con la cámara y el muñeco de práctica del video de la ardilla.

Uso: python3 herramientas/rata_video.py prueba <escena> 0.5,1.2 salida.jpg | mirar salida.jpg | rodar [escenas] | junta salida.mp4
Graba en /tmp/rata_video.
"""
import inspect, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('ARDILLA', os.path.join(RAIZ, 'arte3d/pruebas/rata/Rata_granero.glb')); os.environ.setdefault('SALIDA', '/tmp/rata_video')
import ardilla_video as V
C, E, muneco = V.C, V.E, V.muneco
ESCENAS = [
    E('Quieta, cuidando su granero', 'Idle_loop', 3.5, C(0, 30, 6, 4.4, 0, .64, 0), C(3.5, -18, 4, 4.0, 0, .64, 0), titulo=True),
    E('Quiere sacarse la ratonera de la cola', 'Ratonera', 4.6, C(0, -18, 4, 4.0, 0, .62, 0), C(1.2, -40, 10, 3.6, -.10, .42, .05), C(2.4, -36, 8, 3.2, -.12, .46, .08), C(4.6, -30, 5, 3.9, 0, .58, .1)),
    E('Tres estocadas', 'Tres_estocadas', 2.3, C(0, -62, 6, 4.8, 0, .52, .55), C(2.3, -58, 6, 4.8, 0, .52, .70), muneco=muneco(1.20, [(.58, 22, 4), (1.08, 26, -4), (1.62, 60, 0)]), tiembla=[(1.62, .018)], corte=True),
    E('Carga como toro y se lanza', 'Embestida', 2.6, C(0, -55, 6, 4.6, 0, .50, .30), C(.9, -50, 6, 4.4, 0, .50, .40), C(1.32, -70, 7, 5.6, 0, .50, 1.20), C(2.6, -66, 7, 5.6, 0, .50, 1.30), muneco=muneco(2.55, [(1.30, 70, 0)]), tiembla=(1.32, .024), corte=True),
    E('Salta, desaparece y cae encima', 'Caida_del_cielo', 3.0, C(0, -40, 8, 5.4, 0, .70, .50), C(.7, -40, 14, 6.4, 0, 1.3, .60), C(1.3, -44, 16, 5.6, 0, .60, .90), C(1.95, -46, 12, 5.0, 0, .50, 1.10), C(3.0, -40, 10, 4.8, 0, .50, 1.10),
      muneco=muneco(1.30, [(1.95, 80, 10)]), tiembla=(1.95, .03), corte=True),
    E('Remolino de tridente', 'Remolino', 2.4, C(0, -24, 5, 4.4, 0, .60, .30), C(1.3, -30, 5, 4.4, 0, .58, .35), C(1.62, -58, 6, 4.6, 0, .50, .50), C(2.4, -56, 6, 4.6, 0, .50, .50), muneco=muneco(1.12, [(1.62, 55, 0)]), tiembla=(1.62, .02), corte=True),
    E('Lo lanza atado a una soga... y tira', 'Lanzamiento', 3.0, C(0, -58, 6, 4.8, 0, .55, .50), C(1.3, -66, 7, 5.6, 0, .55, .80), C(3.0, -60, 6, 5.4, 0, .55, .75), muneco=muneco(1.55, [(1.22, 40, 0), (1.78, -30, 0)]), tiembla=(1.22, .012), corte=True),
    E('Horcazo', 'Horcazo', 1.4, C(0, -62, 6, 4.6, 0, .52, .45), C(1.4, -56, 6, 4.6, 0, .52, .48), muneco=muneco(1.05, [(.70, 52, 0)]), tiembla=(.70, .016), corte=True),
    E('Barrido en círculo', 'Barrido', 1.8, C(0, -30, 12, 5.2, 0, .40, .20), C(1.8, -40, 12, 5.2, 0, .40, .20), munecos=[muneco(.95, [(.66, 10, 60)], -.25), muneco(-.85, [(.86, 10, -60)], .30)], corte=True),
    E('Latigazo de ratonera', 'Ratonerazo', 1.7, C(0, -30, 10, 4.8, 0, .40, .25), C(1.7, -36, 10, 4.8, 0, .40, .30), muneco=muneco(.72, [(.88, 30, 40)], x=.08), tiembla=(.88, .016), corte=True),
    E('Llama a las ratas del granero', 'Llamada', 2.8, C(0, -24, 10, 5.2, 0, .40, .50), C(1.4, -34, 14, 5.6, 0, .30, .80), C(2.8, -40, 14, 5.6, 0, .30, .90), muneco=muneco(1.55, [(2.35, 30, 10), (2.5, 20, -10), (2.65, 20, 10)]), corte=True),
    E('Estornudo de peste', 'Peste', 2.6, C(0, -40, 6, 4.6, 0, .58, .40), C(1.4, -50, 6, 5.2, 0, .54, .60), C(2.6, -54, 6, 5.2, 0, .52, .64), muneco=muneco(1.25, [(1.8, 26, 0), (2.0, 16, 10)]), corte=True),
    E('Muere... y por fin se abre la ratonera', 'Muerte', 3.4, C(0, -30, 6, 4.4, 0, .60, 0), C(1.2, -36, 10, 4.8, 0, .50, -.10), C(3.4, -46, 16, 4.0, .05, .25, -.25), tiembla=(1.5, .02), corte=True),
    E('...patas arriba', 'Derrotado_loop', 2.4, C(0, -46, 16, 4.0, .05, .25, -.25), C(2.4, -32, 12, 3.6, .05, .25, -.25), pegado=True, apaga=.7),
]
V.ESCENAS[:] = ESCENAS
s = inspect.getsource(V.Rodaje).replace("'Nv 3'", "'Nv 8'").replace("'ARDILLA BELLOTERA'", "'RATA DE GRANERO'").replace("t - 4.0)/.5", "t - 3.3)/.5"); exec(compile(s, V.__file__, 'exec'), V.__dict__)

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'rodar': [V.rodar(int(i)) for i in (a[1:] or range(len(ESCENAS)))]
    elif a[0] == 'junta':
        import rata_sonido as S; S.junta(a[1])
    elif a[0] == 'prueba':
        from PIL import Image; r = V.Rodaje(int(a[1])); ims = [Image.fromarray(r.cuadro(float(t))) for t in a[2].split(',')]; o = Image.new('RGB', (V.W*len(ims), V.H))
        for k, q in enumerate(ims): o.paste(q, (k*V.W, 0))
        o.resize((o.width//2, o.height//2)).save(a[3], quality=85)
