"""Lámina del León del Alba: retrato grande, cara de cerca, vistas, escala junto al Maine Coon y acciones.

Uso: python3 herramientas/leon_alba_lamina.py [salida.jpg] [leon.glb] [antes.glb]
"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from estudio import *
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'espectro_elementos'))
from video_mover import F, FC, FM
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEON = os.path.join(RAIZ, 'arte3d/pruebas/leon_alba/Leon_del_Alba.glb'); GATO = os.path.join(RAIZ, 'arte3d/personajes/gato_maine_coon/quieto.glb')

LUZ_JUEGO = dict(ganancia=2.0, emision=1.0)          # materiales del león: hechos para la luz de Godot

def poner(m, yaw=0.0, pos=(0, 0, 0)):
    c, s = math.cos(yaw), math.sin(yaw); R = np.array([[c, 0, s, pos[0]], [0, 1, 0, pos[1]], [-s, 0, c, pos[2]], [0, 0, 0, 1.0]]); return {k: R @ v for k, v in m.items()}

def main(salida, leon, antes=None):
    e = Escena(leon); gato = Escena(GATO); W = 2400; o = Image.new('RGB', (W, 2330), (20, 17, 34)); d = ImageDraw.Draw(o)
    def foto(x, y, w, h, clip, t, cam, amb=None, yaw=0.0, luces=(), fov=30, con_gato=None, esc=None, emblema=None, texto=None, pos=(0, 0, 0)):
        st = Estudio(w, h); esc = esc or e; T = [st.triangulos(esc, poner(esc.pose(clip, t), yaw, pos), **LUZ_JUEGO)]
        if con_gato: T.append(st.triangulos(gato, poner(gato.pose(None, 0), con_gato[1], con_gato[0])))
        o.paste(Image.fromarray(st.dibujar(T, camara(**cam), fov=fov, amb=amb or alba(), luces=luces, emblema=emblema)), (x, y))
        if texto:
            f = F(FM, 24, 600); tw = d.textlength(texto, font=f); d.rounded_rectangle((x + 18, y + h - 56, x + 38 + tw, y + h - 18), radius=9, fill=(20, 16, 36)); d.text((x + 28, y + h - 52), texto, font=f, fill=(247, 236, 214))
    pecho = lambda f=1.0: ((0.0, 1.35, 1.75), (1, .70, .34), 1.5*f, 2.6)
    foto(0, 0, 1570, 1150, 'Idle_loop', .4, dict(giro=0, altura=.035, distancia=10.6, foco=(-.05, 2.35, 0)), alba(178, 6), .60)
    foto(1580, 0, 820, 570, 'Idle_loop', 2.55, dict(giro=-.62, altura=.05, distancia=4.9, foco=(.02, 2.42, 1.35)), alba(150, 4), texto='la cara')
    foto(1580, 580, 820, 570, 'Rugido', 1.14, dict(giro=-.74, altura=-.02, distancia=6.0, foco=(.05, 2.50, 1.35)), alba(145, 4), luces=[((0, 2.3, 2.3), (1, .75, .40), 1.2, 1.6)], texto='rugiendo')
    v = dict(altura=.10, distancia=13.4)
    foto(0, 1160, 593, 600, 'Idle_loop', 0, dict(giro=0, foco=(0, 2.35, 0), **v), alba(200, 5, -30), texto='de frente')
    foto(602, 1160, 1195, 600, 'Idle_loop', 0, dict(giro=-math.pi/2, foco=(0, 2.35, .30), **v), alba(60, 5, -60), con_gato=((-.2, 0, 3.9), 0.0), texto='de lado, a escala con el Maine Coon')
    foto(1806, 1160, 594, 600, 'Idle_loop', 0, dict(giro=2.62, foco=(0, 2.35, -.3), altura=.24, distancia=13.6), alba(330, 5, 190), texto='de atrás')
    acc = [('Caminar_loop', .13, 'camina', -1.0, (0, 1.95, -.15), 14.0), ('Correr_loop', .23, 'corre', -1.12, (0, 1.90, -.20), 15.2), ('Zarpazo_D', .435, 'zarpazo', -.66, (0, 1.95, .30), 12.4), ('Salto_de_caza', .72, 'salto de caza', -1.10, (0, 2.55, -.20), 15.4),
           ('Rugido', 1.14, 'rugido del alba', -.52, (0, 2.20, .45), 13.6)]
    for i, (c, t, tx, g, fo, di) in enumerate(acc): foto(i*481, 1770, 476 if i < 4 else W - 4*481, 560, c, t, dict(giro=g, altura=.09, distancia=di, foco=fo), alba(math.degrees(g) + 180 + 14, 5, math.degrees(g) + 22), texto=tx)
    if antes:                                  # la versión anterior, a la misma escala, para comparar el cuerpo
        st = Estudio(392, 250); ev = Escena(antes); im = Image.fromarray(st.dibujar(st.triangulos(ev, poner(ev.pose('Idle_loop', 0))), camara(giro=-math.pi/2, altura=.06, distancia=13.4*250/600*1.62, foco=(0, 2.05, .05)), fov=30, amb=ESTUDIO_LISO, vineta=.3))
        x, y = 602 + 1195 - 392 - 18, 1160 + 18; o.paste(im, (x, y)); d.rectangle((x - 2, y - 2, x + 393, y + 251), outline=(247, 236, 214), width=2); d.rounded_rectangle((x + 10, y + 206, x + 94, y + 240), radius=8, fill=(20, 16, 36)); d.text((x + 22, y + 209), 'antes', font=F(FM, 22, 600), fill=(247, 236, 214))
    d.text((44, 30), 'León del Alba', font=F(FC, 86), fill=(255, 246, 226)); d.text((50, 134), 'LUZ  ·  versión 2, con más cuerpo', font=F(FM, 28, 600), fill=(255, 206, 120))
    o.save(salida, quality=93); print(o.size, salida)

if __name__ == '__main__':
    a = sys.argv[1:]; main(a[0] if a else os.path.join(RAIZ, 'referencias/monstruos/leon_del_alba.jpg'), a[1] if len(a) > 1 else LEON, a[2] if len(a) > 2 else None)
