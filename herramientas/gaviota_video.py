"""Video de la Gaviota chillona: sus acciones seguidas, con cámara que acompaña la actuación, rótulos y sonido (gaviota_sonido.py).

Usa la misma máquina que el de la ardilla (ardilla_video.Rodaje), con sus propias escenas y el muñeco de práctica.

Uso: python3 herramientas/gaviota_video.py prueba <escena> 0.5,1.2 [salida.jpg]    cuadros sueltos
     python3 herramientas/gaviota_video.py mirar salida.jpg [escenas...]            tres cuadros chicos por escena
     python3 herramientas/gaviota_video.py rodar <escena> [<escena>...]             graba escenas (un .mp4 cada una)
     python3 herramientas/gaviota_video.py junta salida.mp4                         une todo y le pone el sonido
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('ARDILLA', os.environ.get('GAVIOTA', os.path.join(RAIZ, 'arte3d/pruebas/gaviota/Gaviota_chillona.glb'))); os.environ.setdefault('SALIDA', '/tmp/gaviota_video')
import ardilla_video as AV
from ardilla_video import C, E, muneco
from lamina_personaje import *

ESCENAS = [
    E('Quieta', 'Idle_loop', 4.6, C(0, 34, 7, 3.15, 0, .55, 0), C(4.6, -20, 4, 2.95, 0, .56, 0), titulo=True),
    E('Anuncia al muelle', 'Anuncia', 4.4, C(0, -20, 4, 2.95, 0, .56, 0), C(1.2, -26, 4, 2.7, 0, .62, .05), C(1.7, -40, 5, 3.8, 0, .66, .40), C(3.4, -44, 5, 4.0, 0, .66, .45), C(4.4, -20, 3, 3.0, 0, .56, 0)),
    E('Se acicala', 'Acicala', 3.8, C(0, -20, 3, 3.0, 0, .56, 0), C(.9, -50, 6, 2.6, -.05, .55, 0), C(2.6, -56, 6, 2.5, -.05, .55, 0), C(3.8, -24, 3, 3.0, 0, .56, 0)),
    E('Zapatea y saca un gusano', 'Pisotea', 3.6, C(0, -24, 3, 3.0, 0, .56, 0), C(.8, -30, 10, 2.8, 0, .36, .10), C(2.2, -40, 6, 2.5, 0, .50, .12), C(3.6, -20, 3, 2.7, 0, .58, 0)),
    E('Te mira con un ojo', 'Ladea', 2.8, C(0, -20, 3, 2.7, 0, .58, 0), C(.7, -8, 2, 2.0, 0, .66, .04), C(2.8, -12, 2, 2.4, 0, .62, 0)),
    E('Se ríe de ti', 'Rie', 2.6, C(0, -12, 2, 2.4, 0, .62, 0), C(.8, -10, 3, 2.9, 0, .72, .03), C(2.6, -10, 2, 2.6, 0, .62, 0)),
    E('Duerme en una pata', 'Duerme_loop', 4.0, C(0, -34, 9, 3.2, 0, .50, 0), C(4.0, -10, 7, 2.9, 0, .52, 0), corte=True),
    E('Camina como pato', 'Caminar_loop', 2.4, C(0, -66, 5, 3.3, 0, .54, -.10), C(2.4, -36, 5, 3.2, 0, .54, -.06), vel=.90, corte=True),
    E('Corre aleteando', 'Correr_loop', 2.64, C(0, -82, 7, 3.9, 0, .48, -.22), C(2.64, -42, 7, 3.6, 0, .48, -.12), vel=3.5, corte=True),
    E('Retrocede apuntando', 'Retrocede_loop', 1.6, C(0, 40, 4, 2.9, 0, .58, .05), C(1.6, 26, 3, 2.8, 0, .60, .05), vel=-.15, corte=True),
    E('Vuela', 'Volar_loop', 2.4, C(0, -30, 6, 3.9, 0, .86, 0), C(2.4, 20, 10, 3.9, 0, .86, 0), corte=True),
    E('¡Te vio!', 'Te_vio', 1.7, C(0, -14, 2, 3.0, 0, .58, 0), C(.12, -14, 1, 3.8, 0, .84, 0, 'd'), C(1.0, -16, 1, 3.6, 0, .80, 0), C(1.7, -20, 2, 3.0, 0, .62, .10), corte=True),
    E('Picotazo', 'Picotazo', 1.3, C(0, -56, 6, 3.6, 0, .50, .30), C(.47, -60, 7, 3.4, 0, .48, .36), C(1.3, -52, 6, 3.6, 0, .50, .30), muneco=muneco(.92, [(.47, 34, 0)]), tiembla=(.47, .012), corte=True),
    E('Aletazo', 'Aletazo', 1.4, C(0, -74, 6, 3.6, 0, .50, .30), C(.55, -68, 7, 3.4, 0, .50, .34), C(1.4, -62, 6, 3.6, 0, .50, .30), muneco=muneco(.72, [(.53, 8, -60)], -.12), tiembla=(.53, .012), corte=True),
    E('EL GRITO', 'Grito', 3.0, C(0, -30, 4, 3.0, 0, .58, 0), C(.85, -26, 3, 2.4, 0, .66, 0), C(1.02, -58, 6, 5.0, 0, .62, .95, 'd'), C(2.2, -62, 6, 5.1, 0, .62, .95), C(3.0, -32, 4, 3.2, 0, .58, .1), muneco=muneco(1.85, [(1.20, 46, 0), (1.42, 20, 4), (1.64, 18, -4)]), tiembla=[(1.0, .018), (1.2, .012)], corte=True),
    E('Llama a la bandada', 'Bandada', 3.4, C(0, -58, 4, 3.2, 0, .60, .1), C(.7, -52, 8, 3.6, 0, .80, .2), C(1.25, -40, 14, 5.6, 0, .55, .95, 'd'), C(2.6, -44, 14, 5.6, 0, .55, .95), C(3.4, -26, 5, 3.4, 0, .58, .2), muneco=muneco(1.70, [(1.77, 30, 14), (2.03, 30, -14), (2.29, 34, 0)]), tiembla=[(1.77, .010), (2.03, .010), (2.29, .014)], corte=True),
    E('Picada', 'Picada', 2.3, C(0, -60, 5, 4.0, 0, .62, .2), C(.7, -64, 6, 4.4, 0, .92, .2), C(1.18, -66, 7, 4.0, 0, .45, .55, 'd'), C(2.3, -50, 6, 3.6, 0, .55, .3), muneco=muneco(1.18, [(1.20, 64, 0)]), tiembla=(1.2, .022), corte=True),
    E('Le pegan', 'Golpe', .9, C(0, 14, 3, 2.8, 0, .56, 0), C(.9, 8, 2, 2.7, 0, .56, 0), tiembla=(0, .014), corte=True),
    E('Le pegan fuerte', 'Golpe_fuerte', 1.5, C(0, -30, 5, 3.4, 0, .52, 0), C(.6, -26, 6, 3.0, 0, .50, -.10), C(1.5, -18, 4, 2.8, 0, .54, 0), tiembla=(0, .022), corte=True),
    E('Ve estrellitas', 'Aturdida_loop', 2.4, C(0, -16, 4, 2.9, 0, .64, 0), C(2.4, 12, 3, 2.7, 0, .66, 0), corte=True),
    E('Baila cuando gana', 'Baila', 3.6, C(0, -14, 3, 3.2, 0, .60, 0), C(1.6, 8, 3, 3.0, 0, .62, 0), C(2.6, 4, 4, 3.4, 0, .64, 0), C(3.6, -8, 3, 2.9, 0, .62, 0), corte=True),
    E('Se va de espaldas', 'Muerte', 3.0, C(0, -34, 6, 3.6, 0, .54, 0), C(.9, -40, 9, 3.9, 0, .44, -.05), C(1.6, -52, 18, 3.4, -.05, .24, -.15), C(3.0, -48, 14, 2.6, -.08, .26, -.25), tiembla=[(0, .022), (.95, .024)], corte=True),
    E('El capitán la saluda', 'Derrotada_loop', 3.4, C(0, -48, 14, 2.6, -.08, .26, -.25), C(3.4, -30, 12, 2.2, -.10, .26, -.30), pegado=True, apaga=.8),
]
AV.ESCENAS = ESCENAS; FPS = AV.FPS; OUT = AV.OUT

class Rodaje(AV.Rodaje):
    def __init__(s, i):
        super().__init__(i)
        T = Image.new('RGBA', (900, 74), (242, 238, 252, 0)); d = ImageDraw.Draw(T); f = letra(48, 900); d.text((2, 4), 'Nv 15', font=f, fill=(*ORO, 255)); d.text((2 + d.textlength('Nv 20', font=f) + 26, 4), 'GAVIOTA CHILLONA', font=f, fill=(*CLARO, 255)); s.T = np.array(T)
AV.Rodaje = Rodaje

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'junta':
        import gaviota_sonido as S; S.junta(a[1])
    else:
        sys.argv = [AV.__file__] + a; exec(compile(open(AV.__file__).read().split("if __name__ == '__main__':")[1].replace('\n    ', '\n'), AV.__file__, 'exec'), vars(AV))
