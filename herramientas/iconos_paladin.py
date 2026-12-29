"""Ícono de la rama Devoción del Paladín: habilidad_devocion.png (redondo) y pasiva_devocion.png (hexágono), con el marco y el brillo de los demás.

python3 herramientas/iconos_paladin.py

Un corazón de luz amarrado con la cuerda de la montaña: la que ata a los suyos.
"""
import math, os
from PIL import Image, ImageDraw
from iconos_brujo import HUD, CONTORNO, _nuevo_fondo, _poli

FONDO = (134, 38, 58)


def corazon(d, c, s):
    x, y = c; g = max(2, int(s/9)); pts = []; s *= 1.18
    for i in range(48):
        t = 2*math.pi*i/48; pts.append((x + s*.060*16*math.sin(t)**3, y - s*.060*(13*math.cos(t) - 5*math.cos(2*t) - 2*math.cos(3*t) - math.cos(4*t)) - s*.08))
    _poli(d, pts, (255, 214, 104), g)
    d.ellipse([x - s*.66, y - s*.66, x - s*.26, y - s*.30], fill=(255, 246, 206))                                            # el brillo
    # la cuerda: lo cruza de hombro a cadera, como la lleva un montañés, con sus hebras y una vuelta suelta que cuelga
    arco = lambda u, dy=0: (x + s*(.74*u + .06*(1 - u*u)) + s*dy*.7, y + s*(.52*u - .10 - .10*(1 - u*u)) - s*dy)
    lazo = [(x + s*(.44 + .20*math.cos(a)), y + s*(.44 + .27*math.sin(a))) for a in (2*math.pi*k/24 for k in range(25))]
    for w, col in ((g*3.2, CONTORNO), (g*1.9, (255, 250, 236))): d.line(lazo, fill=col, width=int(w*.8), joint='curve'); d.line([arco(-1 + 2*i/16) for i in range(17)], fill=col, width=int(w), joint='curve')
    for i in range(1, 11): u = -1 + 2*i/11; d.line([arco(u - .05, -.045), arco(u + .05, .045)], fill=(196, 120, 96), width=max(1, int(g*.5)))


for tipo, escala in (('habilidad', .42), ('pasiva', .40)):
    im, c, r = _nuevo_fondo(Image.open(os.path.join(HUD, f'{tipo}_hueso.png')).convert('RGBA'), FONDO)
    capa = Image.new('RGBA', (im.width*4, im.height*4), (0, 0, 0, 0)); corazon(ImageDraw.Draw(capa), (c[0]*4, c[1]*4), r*4*escala*1.6)
    im.alpha_composite(capa.resize(im.size, Image.LANCZOS)); im.save(os.path.join(HUD, f'{tipo}_devocion.png')); print('ok', tipo)
