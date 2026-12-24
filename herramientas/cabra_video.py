"""Video de la Cabra montañista: sus acciones seguidas, con cámara que acompaña la actuación, rótulos y sonido (cabra_sonido.py).

Usa la misma máquina que el de la ardilla (ardilla_video.Rodaje), con sus propias escenas y el muñeco de práctica.

Uso: python3 herramientas/cabra_video.py prueba <escena> 0.5,1.2 [salida.jpg]    cuadros sueltos
     python3 herramientas/cabra_video.py mirar salida.jpg [escenas...]            tres cuadros chicos por escena
     python3 herramientas/cabra_video.py rodar <escena> [<escena>...]             graba escenas (un .mp4 cada una)
     python3 herramientas/cabra_video.py junta salida.mp4                         une todo y le pone el sonido
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('ARDILLA', os.environ.get('CABRA', os.path.join(RAIZ, 'arte3d/pruebas/cabra/Cabra_montanista.glb'))); os.environ.setdefault('SALIDA', '/tmp/cabra_video')
import ardilla_video as AV
from ardilla_video import C, E, muneco
from lamina_personaje import *

ESCENAS = [
    E('Quieta', 'Idle_loop', 4.8, C(0, 34, 7, 3.3, 0, .62, 0), C(4.8, -22, 4, 3.1, 0, .64, 0), titulo=True),
    E('Mira lejos con el catalejo', 'Catalejo', 4.6, C(0, -22, 4, 3.1, 0, .64, 0), C(.9, -40, 4, 2.6, .02, .72, 0), C(1.4, 18, 3, 2.7, .04, .76, .08), C(2.7, 30, 2, 2.5, .04, .78, .10), C(3.5, 10, 3, 2.6, .02, .74, .05), C(4.6, -24, 4, 3.1, 0, .64, 0)),
    E('¡Cumbre!', 'Cumbre', 4.6, C(0, -24, 4, 3.1, 0, .64, 0), C(.8, -34, 6, 3.3, -.06, .66, .05), C(1.35, -30, 8, 3.0, -.10, .50, .15), C(2.0, -10, 2, 2.6, -.04, .80, .08), C(3.2, -6, 2, 2.4, -.02, .84, .05), C(4.6, -22, 4, 3.1, 0, .64, 0)),
    E('Hace frío allá arriba', 'Frio', 3.8, C(0, -22, 4, 3.1, 0, .64, 0), C(1.2, -16, 3, 2.4, 0, .66, .06), C(2.4, -12, 2, 2.1, 0, .72, .08), C(3.8, -22, 4, 3.0, 0, .64, 0)),
    E('Revisa la brújula', 'Brujula', 3.8, C(0, -22, 4, 3.0, 0, .64, 0), C(1.0, -14, 12, 2.2, 0, .64, .10), C(2.0, -18, 6, 2.6, 0, .68, .08), C(3.0, -40, 4, 3.4, .10, .66, .10), C(3.8, -24, 4, 3.0, 0, .64, 0)),
    E('Duerme con las gafas de antifaz', 'Duerme_loop', 4.0, C(0, -34, 9, 3.3, 0, .58, 0), C(4.0, -12, 7, 2.9, 0, .60, 0), corte=True),
    E('Camina con paso firme', 'Caminar_loop', 2.52, C(0, -66, 5, 3.5, 0, .58, -.10), C(2.52, -36, 5, 3.3, 0, .58, -.06), vel=.857, corte=True),
    E('Corre cerro abajo', 'Correr_loop', 2.40, C(0, -84, 7, 4.0, 0, .52, -.22), C(2.40, -44, 7, 3.7, 0, .52, -.12), vel=3.3, corte=True),
    E('Retrocede con los cuernos bajos', 'Retrocede_loop', 1.6, C(0, 40, 4, 3.0, 0, .60, .05), C(1.6, 26, 3, 2.9, 0, .62, .05), vel=-.15, corte=True),
    E('¡Te vio!', 'Te_vio', 1.6, C(0, -14, 2, 3.1, 0, .64, 0), C(.12, -14, 1, 3.9, 0, .90, 0, 'd'), C(1.0, -18, 2, 3.4, 0, .74, 0), C(1.6, -22, 2, 3.1, 0, .64, .10), corte=True),
    E('Cabezazo', 'Cabezazo', 1.3, C(0, -60, 6, 3.7, 0, .56, .30), C(.47, -64, 7, 3.5, 0, .54, .36), C(1.3, -56, 6, 3.7, 0, .56, .30), muneco=muneco(.92, [(.47, 40, 0)]), tiembla=(.47, .014), corte=True),
    E('Gancho de piolet', 'Gancho', 1.4, C(0, -40, 6, 3.6, 0, .62, .25), C(.55, -34, 8, 3.4, 0, .66, .30), C(1.4, -40, 6, 3.6, 0, .62, .25), muneco=muneco(.86, [(.54, 30, -30)], -.10), tiembla=(.54, .012), corte=True),
    E('El garfio: te trae de un tirón', 'Garfio', 2.9, C(0, -40, 6, 3.4, 0, .74, .10), C(.8, -46, 6, 3.6, 0, .80, .20), C(1.1, -70, 8, 5.4, 0, .60, 1.05, 'd'), C(2.2, -72, 8, 5.4, 0, .58, 1.0), C(2.9, -40, 6, 3.6, 0, .64, .20),
      muneco=muneco(2.10, [(1.12, 18, 0), (1.45, -34, 0), (1.90, -40, 0)]), tiembla=[(1.45, .008), (1.90, .010)], corte=True),
    E('Salto de cumbre', 'Salto_cumbre', 3.0, C(0, -50, 5, 3.6, 0, .60, .15), C(.45, -46, 4, 2.7, 0, .74, .08), C(.62, -64, 8, 5.6, 0, 1.10, .70, 'd'), C(.98, -64, 6, 6.2, 0, 1.40, .85), C(1.30, -62, 10, 5.0, 0, .52, 1.10), C(2.2, -58, 8, 4.8, 0, .50, .90), C(3.0, -40, 5, 3.6, 0, .60, .25),
      muneco=muneco(1.62, [(1.38, 70, 0)]), tiembla=[(1.38, .030), (1.46, .016)], corte=True),
    E('Le pegan', 'Golpe', .9, C(0, 14, 3, 2.9, 0, .62, 0), C(.9, 8, 2, 2.8, 0, .62, 0), tiembla=(0, .014), corte=True),
    E('Le pegan fuerte', 'Golpe_fuerte', 1.5, C(0, -30, 5, 3.5, 0, .58, 0), C(.6, -26, 6, 3.1, 0, .56, -.10), C(1.5, -18, 4, 2.9, 0, .60, 0), tiembla=(0, .022), corte=True),
    E('Ve estrellitas', 'Aturdida_loop', 2.4, C(0, -16, 4, 3.0, 0, .72, 0), C(2.4, 12, 3, 2.8, 0, .74, 0), corte=True),
    E('Canta a la tirolesa cuando gana', 'Baila', 3.6, C(0, -14, 3, 3.3, 0, .66, 0), C(1.6, 10, 3, 3.0, 0, .68, 0), C(2.6, 4, 4, 3.4, 0, .70, 0), C(3.6, -8, 3, 3.0, 0, .68, 0), corte=True),
    E('Cae de bruces', 'Muerte', 3.0, C(0, -36, 6, 3.7, 0, .58, 0), C(.9, -60, 10, 3.9, 0, .48, .15), C(1.6, -74, 16, 3.3, -.02, .42, .35), C(3.0, -64, 18, 2.8, -.04, .44, .40), tiembla=[(0, .022), (.95, .024)], corte=True),
    E('La pica le clava la banderita', 'Derrotada_loop', 3.4, C(0, -64, 18, 2.8, -.04, .44, .40), C(3.4, -40, 16, 2.4, -.04, .46, .42), pegado=True, apaga=.8),
]
AV.ESCENAS = ESCENAS; FPS = AV.FPS; OUT = AV.OUT

class Rodaje(AV.Rodaje):
    def __init__(s, i):
        super().__init__(i)
        T = Image.new('RGBA', (900, 74), (242, 238, 252, 0)); d = ImageDraw.Draw(T); f = letra(48, 900); d.text((2, 4), 'Nv 17', font=f, fill=(*ORO, 255)); d.text((2 + d.textlength('Nv 17', font=f) + 26, 4), 'CABRA MONTAÑISTA', font=f, fill=(*CLARO, 255)); s.T = np.array(T)
AV.Rodaje = Rodaje

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'junta':
        import cabra_sonido as S; S.junta(a[1])
    else:
        sys.argv = [AV.__file__] + a; exec(compile(open(AV.__file__).read().split("if __name__ == '__main__':")[1].replace('\n    ', '\n'), AV.__file__, 'exec'), vars(AV))
