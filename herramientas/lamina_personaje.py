"""Láminas de personaje: fondo azul noche, paneles redondeados y rótulos en pastilla (el formato de las fichas de mobs nuevos).

    L = Lamina(2400, 2040, 'Nv 3', 'ARDILLA BELLOTERA', 'nuevo diseño, hecho desde cero')
    L.panel(x, y, w, h, imagen, 'rótulo')
    L.guardar('salida.jpg')

taller(cam) es el ambiente del estudio: piso y pared azules, luz blanca de costado y sombra marcada.
"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from estudio import *
MONT = '/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
NOCHE, ORO, CLARO, LILA = (20, 24, 38), (250, 180, 52), (242, 238, 252), (168, 170, 208)
LUZ_JUEGO = dict(ganancia=2.0, emision=1.0)

def letra(t, peso=600): f = ImageFont.truetype(MONT, t); f.set_variation_by_axes([peso]); return f

def nivel_de(mid):
    """«Nv 13»: el nivel que tiene hoy ese monstruo en el juego (juego/datos/monstruos.json), para los rótulos."""
    import json, os
    d = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'juego/datos/monstruos.json'), encoding='utf-8')); d = d if isinstance(d, list) else d['monstruos']; return f"Nv {next(x['nivel'] for x in d if x['id'] == mid)}"
def taller(cam=0.0, clave=38.0, alto=46.0, cuadricula=False):
    """cam: hacia dónde mira la cámara, en grados. clave: de qué lado viene la luz."""
    return dict(clave=(dire(cam + clave, alto), hx('fff4e2')*1.92), relleno=(dire(cam - 50, 18), hx('9fb4ff')*.36), contraluz=(dire(cam + 190, 30), hx('bcd2ff')*.62), amb=(hx('b4c4ee')*.66, hx('8a96c6')*.38), borde=hx('dfe8ff')*.22,
                cielo=(hx('35495e'),)*4, lejos=hx('35495e'), sol=(dire(cam + 180, -60), np.zeros(3)), nubes=0.0, estrellas=0.0,
                piso=dict(piedra=hx('5f7ca8')*.62, junta=hx('708bc4')*.66 if cuadricula else hx('5f7ca8')*.62, oro=hx('5f7ca8'), emblema=0.0, reflejo=.02, niebla=15.0 if cuadricula else 60.0, baldosa=.62 if cuadricula else 500.0))


class Lamina:
    def __init__(s, W, H, marca, titulo, bajada): s.W, s.H = W, H; s.o = Image.new('RGB', (W, H), NOCHE); d = ImageDraw.Draw(s.o); f = letra(84, 900); d.text((28, 18), marca, font=f, fill=ORO); d.text((28 + d.textlength(marca, font=f) + 44, 18), titulo, font=f, fill=CLARO); f = letra(42, 500); d.text((W - 28 - d.textlength(bajada, font=f), 46), bajada, font=f, fill=LILA)

    def panel(s, x, y, w, h, im, rotulo=None, r=26, borde=0, tam=30):
        im = im if isinstance(im, Image.Image) else Image.fromarray(im); im = im.resize((w, h), Image.LANCZOS) if im.size != (w, h) else im; k = 3; ma = Image.new('L', (w*k, h*k), 0); ImageDraw.Draw(ma).rounded_rectangle((0, 0, w*k - 1, h*k - 1), r*k, fill=255); ma = ma.resize((w, h), Image.LANCZOS)
        if borde: mb = Image.new('L', ((w + 2*borde)*k, (h + 2*borde)*k), 0); ImageDraw.Draw(mb).rounded_rectangle((0, 0, (w + 2*borde)*k - 1, (h + 2*borde)*k - 1), (r + borde)*k, fill=255); s.o.paste(CLARO, (x - borde, y - borde), mb.resize((w + 2*borde, h + 2*borde), Image.LANCZOS))
        s.o.paste(im, (x, y), ma)
        if rotulo:
            while ImageDraw.Draw(s.o).textlength(rotulo, font=letra(tam, 600)) + tam*1.2 + 28 > w: tam -= 1
            s.pastilla(x + 14, y + h - 16 - int(tam*1.62), rotulo, tam)

    def pastilla(s, x, y, tx, tam=30, abajo=False):
        d = ImageDraw.Draw(s.o); f = letra(tam, 600); tw = int(d.textlength(tx, font=f)); h = int(tam*1.62); w = tw + int(tam*1.2); k = 3; ma = Image.new('L', (w*k, h*k), 0); ImageDraw.Draw(ma).rounded_rectangle((0, 0, w*k - 1, h*k - 1), h*k//2, fill=216); s.o.paste((24, 27, 40), (x, y), ma.resize((w, h), Image.LANCZOS)); ImageDraw.Draw(s.o).text((x + int(tam*.6), y + h/2), tx, font=f, fill=(245, 243, 252), anchor='lm')

    def guardar(s, ruta): s.o.save(ruta, quality=93); print(s.o.size, ruta)


class Foto:
    """Saca fotos de un .glb: foto(clip, segundo, giro, altura, distancia, foco) en grados y bloques."""
    def __init__(s, ruta, luz=LUZ_JUEGO, radio=1.15, ss=3): s.e = Escena(ruta) if isinstance(ruta, str) else ruta; s.luz, s.radio, s.ss = luz, radio, ss
    def __call__(s, w, h, clip, t, giro, altura, dist, foco, fov=26, clave=38, alto=46, centro=(0, .5, 0), sin=(), antes=None):
        st = Estudio(w, h, ss=s.ss, R=3072); st.sin_sombra = .6; T = st.sobre_piso(st.triangulos(s.e, s.e.pose(clip, t), ocultar=sin, **s.luz)); return st.dibujar(T, camara(giro=math.radians(giro), altura=math.radians(altura), distancia=dist, foco=foco), fov=fov, amb=taller(giro, clave, alto), centro=centro, radio=s.radio, vineta=.12)
