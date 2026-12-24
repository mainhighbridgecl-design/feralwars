"""Video del Cocodrilo tirano: sus acciones seguidas, con cámara que acompaña la actuación, rótulos y sonido (tirano_sonido.py).

Usa la misma máquina que el de la ardilla (ardilla_video.Rodaje), con sus propias escenas, sombra más ancha (es un jefe) y muñecos de
práctica que el barro se puede tragar.

Uso: python3 herramientas/tirano_video.py prueba <escena> 0.5,1.2 [salida.jpg]    cuadros sueltos
     python3 herramientas/tirano_video.py mirar salida.jpg [escenas...]            tres cuadros chicos por escena
     python3 herramientas/tirano_video.py rodar <escena> [<escena>...]             graba escenas (un .mp4 cada una)
     python3 herramientas/tirano_video.py junta salida.mp4                         une todo y le pone el sonido
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('ARDILLA', os.environ.get('TIRANO', os.path.join(RAIZ, 'arte3d/pruebas/cocodrilo/Cocodrilo_tirano.glb'))); os.environ.setdefault('SALIDA', '/tmp/tirano_video')
import ardilla_video as AV
from ardilla_video import C, E, ks
from lamina_personaje import *
NIVEL, TITULO = 'Nv 19', 'COCODRILO TIRANO'
def muneco(z, golpes, x=0.0, hasta=99.0): return dict(p=(x, z), golpes=golpes, desde=0.0, hasta=hasta)

APLASTA = lambda t: (float(ks(t, (.745, 0), (.775, 76), (.815, 86, 'd'), (1.22, 81), (1.30, 58), (1.43, -26, 'd'), (1.55, 13), (1.70, -5))), 0.0)
def mordido(t):
    """Lo agarra de la cabeza, lo zamarrea y lo suelta."""
    if t < .56: return 0.0, 0.0
    if t < 1.06: return 10.0, 26*math.sin(math.tau*4.2*t)
    q = math.exp(-3.2*(t - 1.06)); return 34*q*math.cos(math.tau*2.4*(t - 1.06)), 12*q*math.sin(math.tau*2.4*(t - 1.06))

I0 = (-24, 6, 7.0, 0, 1.16, -.05)
ESCENAS = [
    E('El rey del pantano', 'Idle_loop', 5.6, C(0, 38, 9, 7.8, 0, 1.10, -.35), C(2.6, -4, 4, 6.4, 0, 1.22, 0), C(5.6, *I0), titulo=True),
    E('La corona siempre se le tuerce', 'Corona', 5.0, C(0, *I0), C(.55, -20, 4, 4.6, 0, 1.62, .15), C(1.7, -16, 3, 4.2, -.02, 1.66, .15), C(2.55, -22, 3, 3.9, 0, 1.64, .20), C(3.9, -14, 4, 4.4, 0, 1.62, .15), C(5.0, *I0)),
    E('«¡Trono!»', 'Trono', 6.8, C(0, *I0), C(.6, -30, 5, 6.2, -.12, 1.10, .05), C(1.5, -26, 5, 6.7, 0, 1.08, .10), C(2.6, -14, 5, 5.9, 0, .98, .25), C(3.6, -22, 4, 6.0, 0, 1.06, .15), C(5.2, -18, 5, 6.3, 0, 1.06, .10), C(6.0, -40, 8, 7.0, -.15, 1.08, -.30), C(6.8, *I0)),
    E('Se les cayó la cola...', 'Se_les_cae', 5.4, C(0, 44, 9, 7.4, 0, 1.0, -.45), C(.7, 62, 9, 7.3, .10, 1.06, -.90), C(1.25, 72, 9, 6.9, .16, 1.10, -.92), C(2.2, 70, 9, 6.7, .16, 1.13, -.82), C(3.1, 72, 9, 6.6, .16, 1.10, -.88), C(4.2, 60, 9, 7.0, .05, 1.06, -.60), C(5.4, 34, 8, 7.4, 0, 1.08, -.25), corte=True),
    E('El sapo dentista', 'Dentista', 7.0, C(0, -26, 6, 6.8, 0, 1.12, 0), C(1.1, -34, 7, 6.6, -.10, 1.0, .35), C(1.9, -26, 5, 4.6, .05, 1.34, .50), C(3.3, -20, 5, 4.2, .05, 1.38, .50), C(4.4, -18, 4, 3.9, .02, 1.42, .45), C(4.70, -20, 4, 4.4, .02, 1.40, .55), C(5.05, -28, 7, 6.4, .10, 1.06, .75, 'd'), C(7.0, *I0), tiembla=(4.96, .016), corte=True),
    E('Duerme parado (y la corte también)', 'Duerme_loop', 5.2, C(0, -34, 8, 6.4, 0, 1.18, 0), C(2.8, -24, 6, 5.0, 0, 1.36, .15), C(5.2, 46, 9, 7.0, 0, 1.02, -.55), corte=True),
    E('Pasea a su corte', 'Caminar_loop', 3.70, C(0, -78, 6, 8.2, 0, 1.0, -.55), C(3.70, -34, 6, 7.4, 0, 1.08, -.30), vel=.95, corte=True),
    E('Carga (y los sapos se agarran)', 'Correr_loop', 2.53, C(0, -92, 8, 8.8, 0, 1.0, -.60), C(1.3, -60, 8, 8.2, 0, 1.02, -.45), C(2.53, -36, 7, 7.6, 0, 1.08, -.20), vel=4.84, corte=True),
    E('Retrocede sin bajar la mirada', 'Retrocede_loop', 2.0, C(0, 40, 6, 7.0, 0, 1.08, 0), C(2.0, 24, 5, 6.6, 0, 1.12, .05), vel=-.433, corte=True),
    E('¡Te vio! «¡Tú!»', 'Te_vio', 2.4, C(0, -16, 3, 6.6, 0, 1.24, 0), C(.12, -16, 2, 7.6, 0, 1.52, 0, 'd'), C(.80, -30, 5, 7.0, -.10, 1.24, -.10), C(1.10, -8, 2, 5.6, -.04, 1.22, .20, 'd'), C(2.4, -22, 4, 6.8, 0, 1.12, .10), tiembla=(.99, .010), corte=True),
    E('Remazo real', 'Remazo', 1.7, C(0, -52, 7, 8.0, 0, 1.12, .55), C(.60, -50, 7, 8.2, 0, 1.30, .50), C(.80, -54, 8, 7.4, 0, .86, .75, 'd'), C(1.7, -48, 7, 7.8, 0, 1.02, .50), muneco=muneco(1.78, APLASTA, .04), tiembla=(.755, .040), corte=True),
    E('Mordida', 'Mordida', 1.5, C(0, -58, 6, 7.6, 0, 1.12, .55), C(.42, -56, 5, 7.2, 0, 1.30, .45), C(.60, -60, 6, 6.8, 0, .98, .85, 'd'), C(1.5, -52, 6, 7.4, 0, 1.06, .50), muneco=muneco(1.86, mordido), tiembla=(.56, .022), corte=True),
    E('Coletazo (con sapos y todo)', 'Coletazo', 2.0, C(0, -26, 14, 9.0, 0, .92, 0), C(.55, -28, 15, 9.4, 0, .86, 0), C(1.3, -22, 13, 8.8, 0, .92, 0), C(2.0, -26, 10, 8.0, 0, 1.0, -.10), munecos=[muneco(.60, [(.76, 30, 70)], 1.90), muneco(1.50, [(.88, 40, 66)], -1.40)], tiembla=[(.76, .016), (.88, .018)], corte=True),
    E('¡Que el pantano te trague!', 'Fauces', 4.2, C(0, -30, 6, 7.6, 0, 1.18, .10), C(.55, -34, 6, 7.4, 0, 1.34, .20), C(1.0, -58, 12, 10.0, 0, .98, 1.30), C(1.9, -56, 14, 9.6, 0, .92, 1.45), C(2.14, -54, 12, 8.6, 0, .90, 1.60, 'd'), C(2.75, -50, 11, 8.8, 0, .95, 1.35), C(3.3, -24, 6, 6.2, 0, 1.20, .20), C(4.2, *I0), muneco=muneco(2.75, [(1.75, 10, 14)], 0, 2.13), tiembla=[(1.12, .018), (1.74, .010), (2.14, .034), (2.46, .014), (2.72, .014)], corte=True),
    E('Ira real', 'Ira', 3.0, C(0, -22, 5, 7.0, 0, 1.14, .05), C(1.05, -18, 4, 6.4, 0, 1.22, .10), C(1.45, -24, 3, 5.6, 0, 1.44, .10), C(1.72, -26, 4, 5.2, 0, 1.22, .35, 'd'), C(2.4, -22, 4, 5.4, 0, 1.20, .30), C(3.0, -24, 6, 7.0, 0, 1.12, .05), tiembla=[(.42, .016), (.74, .016), (1.06, .024), (1.66, .034), (1.95, .022), (2.2, .014)], corte=True),
    E('Le pegan', 'Golpe', .9, C(0, 14, 4, 6.2, 0, 1.14, 0), C(.9, 8, 3, 6.0, 0, 1.14, 0), tiembla=(0, .018), corte=True),
    E('Le pegan fuerte', 'Golpe_fuerte', 2.0, C(0, -28, 6, 7.0, 0, 1.08, 0), C(.45, -20, 5, 6.0, 0, 1.20, 0), C(1.05, -14, 4, 4.8, 0, 1.48, .12), C(2.0, -20, 5, 6.4, 0, 1.18, 0), tiembla=(0, .028), corte=True),
    E('Ve estrellitas', 'Aturdido_loop', 2.4, C(0, -18, 6, 7.0, 0, 1.24, 0), C(2.4, 12, 5, 6.6, 0, 1.28, 0), corte=True),
    E('Te ganó: dicta sentencia', 'Celebra', 5.6, C(0, *I0), C(.7, -16, 4, 5.0, -.08, 1.34, .20), C(1.7, -12, 3, 4.3, -.18, 1.40, .22), C(2.15, -10, 3, 3.5, -.30, 1.36, .28, 'd'), C(2.6, -10, 3, 3.6, -.26, 1.38, .28), C(3.05, -22, 5, 5.6, 0, 1.24, 0), C(4.2, 30, 8, 7.4, .05, 1.04, -.45), C(5.6, 20, 6, 7.0, 0, 1.12, -.10), tiembla=(2.02, .010), corte=True),
    E('¡Cayó el tirano!', 'Muerte', 5.2, C(0, -26, 6, 7.2, 0, 1.14, 0), C(.9, -34, 7, 8.4, 0, 1.40, .10), C(1.22, -38, 9, 8.8, -.05, 1.44, .25), C(1.50, -42, 12, 8.0, -.10, .84, .35, 'a'), C(2.6, -44, 13, 7.6, -.10, .78, .20), C(3.5, -34, 10, 6.4, -.05, 1.02, .10), C(5.2, -26, 8, 5.6, 0, 1.16, .10), tiembla=[(0, .020), (1.42, .046), (1.64, .016)], corte=True),
    E('¡Viva el nuevo rey!', 'Derrotado_loop', 4.0, C(0, -26, 8, 5.6, 0, 1.16, .10), C(4.0, 6, 10, 6.6, 0, 1.02, .15), pegado=True, apaga=.9),
]
AV.ESCENAS = ESCENAS; FPS = AV.FPS; OUT = AV.OUT

class Rodaje(AV.Rodaje):
    def __init__(s, i):
        super().__init__(i)
        T = Image.new('RGBA', (900, 74), (242, 238, 252, 0)); d = ImageDraw.Draw(T); f = letra(48, 900); d.text((2, 4), NIVEL, font=f, fill=(*ORO, 255)); d.text((2 + d.textlength(NIVEL, font=f) + 26, 4), TITULO, font=f, fill=(*CLARO, 255)); s.T = np.array(T)
        s.st = Estudio(AV.W, AV.H, ss=2, R=3072); s.st.sin_sombra = .6; dib = s.st.dibujar
        def dibujar(T, cam, centro=None, radio=None, **k): return dib(T, cam, centro=(centro[0], .9, max(-.6, min(1.2, centro[2]))), radio=4.4 if s.e['clip'] in ('Fauces', 'Coletazo') else 3.7, **k)
        s.st.dibujar = dibujar
    def cuadro(s, t):
        e = s.e
        if 'muneco' in e and t >= e['muneco']['hasta']: s.e = {k: v for k, v in e.items() if k != 'muneco'}
        try: return super().cuadro(t)
        finally: s.e = e
AV.Rodaje = Rodaje

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'junta':
        import tirano_sonido as S; S.junta(a[1])
    else:
        sys.argv = [AV.__file__] + a; exec(compile(open(AV.__file__).read().split("if __name__ == '__main__':")[1].replace('\n    ', '\n'), AV.__file__, 'exec'), vars(AV))
