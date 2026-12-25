"""Video corto del Cuervo Agorero: su personalidad y sus ataques, con la cámara y el muñeco de práctica del video de la ardilla.

Uso: python3 herramientas/agorero_video.py prueba <escena> 0.5,1.2 salida.jpg | mirar salida.jpg | rodar [escenas] | junta salida.mp4
Graba en /tmp/agorero_video.
"""
import inspect, math, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('ARDILLA', os.path.join(RAIZ, 'arte3d/pruebas/agorero/Cuervo_agorero.glb')); os.environ.setdefault('SALIDA', '/tmp/agorero_video')
import ardilla_video as V
C, E, muneco = V.C, V.E, V.muneco
ESCENAS = [
    E('Quieto, vigilando', 'Idle_loop', 4.0, C(0, 30, 6, 3.9, 0, .66, 0), C(4.0, -18, 4, 3.5, 0, .68, 0), titulo=True),
    E('Saca una carta... te la muestra... y se ríe', 'Carta', 5.4, C(0, -18, 4, 3.5, 0, .68, 0), C(1.2, -34, 6, 3.0, -.05, .58, .05), C(2.0, -16, 3, 2.4, 0, .76, .12), C(3.6, -14, 2, 2.3, 0, .78, .10), C(5.4, -20, 3, 3.3, 0, .68, 0)),
    E('Pero a veces la mala le sale a él', 'Carta_mala', 5.2, C(0, -20, 3, 3.3, 0, .68, 0), C(2.0, -16, 2, 2.6, 0, .76, .06), C(2.5, -24, 4, 3.6, -.05, .70, .05), C(3.4, -40, 6, 4.2, -.15, .62, .10), C(5.2, -24, 4, 3.4, 0, .66, 0)),
    E('La polilla del sombrero', 'Polilla', 5.4, C(0, -24, 4, 3.4, 0, .70, 0), C(1.4, -40, 3, 2.4, 0, .78, .16), C(3.2, -44, 3, 2.3, 0, .78, .16), C(5.4, -24, 4, 3.3, 0, .72, 0)),
    E('Se le apaga la vela: ¡mal agüero!', 'Vela', 4.6, C(0, -24, 4, 3.3, 0, .72, 0), C(.6, -14, 4, 2.4, -.03, .86, .06), C(1.4, -20, 5, 3.9, 0, .66, 0), C(4.6, -18, 3, 3.3, 0, .70, 0)),
    E('¡Te vio!', 'Te_vio', 1.7, C(0, -18, 3, 3.6, 0, .70, 0), C(.15, -14, 2, 4.4, 0, .90, 0, 'd'), C(1.7, -12, 2, 4.2, 0, .86, 0), corte=True),
    E('Picotazo', 'Picotazo', 1.25, C(0, -62, 6, 4.0, 0, .56, .40), C(1.25, -56, 6, 4.0, 0, .56, .42), muneco=muneco(.86, [(.62, 46, 0)]), tiembla=(.62, .016), corte=True),
    E('Aletazo con ráfaga', 'Aletazo', 1.5, C(0, -48, 6, 4.6, 0, .56, .50), C(1.5, -54, 6, 4.8, 0, .56, .56), muneco=muneco(1.05, [(1.12, 62, 0)]), corte=True),
    E('Lanza tres cartas', 'Cartas', 1.9, C(0, -30, 6, 4.4, 0, .60, .40), C(.9, -40, 6, 5.0, 0, .58, .70), C(1.9, -50, 7, 5.2, 0, .56, .80), muneco=muneco(1.55, [(1.52, 52, 10)], x=.10), corte=True),
    E('Maleficio: las cartas caen en el sello', 'Maleficio', 3.0, C(0, -24, 8, 5.2, 0, .80, .40), C(1.6, -34, 12, 5.4, 0, .70, .55), C(3.0, -40, 14, 5.2, 0, .56, .60), muneco=muneco(1.1, [(2.15, 70, 14)]), tiembla=(2.15, .020), corte=True),
    E('Graznido maldito', 'Graznido', 1.7, C(0, -46, 5, 4.6, 0, .66, .50), C(1.7, -52, 5, 4.8, 0, .66, .56), muneco=muneco(1.25, [(.98, 40, 0), (1.10, 24, 0), (1.22, 16, 0)]), tiembla=(.62, .012), corte=True),
    E('Picada desde el cielo', 'Picada', 2.2, C(0, -58, 8, 4.8, 0, .70, .40), C(.8, -60, 10, 5.4, 0, .90, .45), C(1.32, -62, 8, 4.6, 0, .44, .55), C(2.2, -54, 7, 4.4, 0, .50, .50), muneco=muneco(1.10, [(1.32, 80, -10)]), tiembla=(1.32, .024), corte=True),
    E('Gana: reverencia', 'Festeja', 3.0, C(0, -20, 4, 3.6, 0, .66, 0), C(3.0, -30, 4, 3.4, 0, .60, 0), corte=True),
    E('Muere: vuela el sombrero, se va la polilla', 'Muerte', 3.4, C(0, -30, 6, 4.0, 0, .66, 0), C(1.2, -36, 10, 4.4, 0, .60, -.05), C(3.4, -46, 14, 3.4, 0, .30, -.15), tiembla=(1.5, .02), corte=True),
    E('...y queda patas arriba', 'Derrotado_loop', 2.4, C(0, -46, 14, 3.4, 0, .30, -.15), C(2.4, -30, 12, 3.0, 0, .30, -.15), pegado=True, apaga=.7),
]
V.ESCENAS[:] = ESCENAS
s = inspect.getsource(V.Rodaje).replace("'Nv 3'", "'Nv 5'").replace("'ARDILLA BELLOTERA'", "'CUERVO AGORERO'").replace("t - 4.0)/.5", "t - 3.3)/.5"); exec(compile(s, V.__file__, 'exec'), V.__dict__)

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'rodar': [V.rodar(int(i)) for i in (a[1:] or range(len(ESCENAS)))]
    elif a[0] == 'junta':
        import agorero_sonido as S; S.junta(a[1])
    elif a[0] == 'mirar':
        from PIL import Image; L = [int(i) for i in a[2:]] or range(len(ESCENAS)); w, h = 400, 225; o = Image.new('RGB', (w*3, h*len(L)))
        for j, i in enumerate(L):
            r = V.Rodaje(i)
            for k, u in enumerate((.15, .5, .85)): o.paste(Image.fromarray(r.cuadro(u*r.e['dur'])).resize((w, h), Image.LANCZOS), (k*w, j*h))
        o.save(a[1], quality=85)
    elif a[0] == 'prueba':
        from PIL import Image; r = V.Rodaje(int(a[1])); ims = [Image.fromarray(r.cuadro(float(t))) for t in a[2].split(',')]; o = Image.new('RGB', (V.W*len(ims), V.H))
        for k, q in enumerate(ims): o.paste(q, (k*V.W, 0))
        o.resize((o.width//2, o.height//2)).save(a[3], quality=85)
