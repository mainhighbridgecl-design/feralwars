"""adelanto.py salida: el gato solo y las tres clases, de frente y de espaldas, sobre fondo de estudio."""
import sys, os; import comun as C; F = C.F
from PIL import Image, ImageDraw, ImageFont
FU = os.path.join(os.path.dirname(C.HERR), 'juego', 'fuentes', ''); w, h = 560, 760; N = (('solo', 'Sin nada puesto'), ('clerigo', 'Clérigo'), ('mago', 'Mago'), ('arquero', 'Arquero')); o = Image.new('RGB', (w*4, h*2 + 74), (24, 20, 48))
for i, (n, t) in enumerate(N):
    m = F.abre(C.M(n))
    for j, g in enumerate((6, 190)): o.paste(F.foto([(F.pon(m, g), 1)], dict(giro=0, alt=4, dist=7.6, mira=((.10, -.12)[j], 1.30, 0), fov=22.5), w, h, fondo=F.liso('5d5a94', '2c2858'), amb=C.ESTUDIO), (i*w, j*h))
f = ImageFont.truetype(FU + 'Cardo-Bold.ttf', 50); d = ImageDraw.Draw(o); [d.text((i*w + w//2, h*2 + 34), t, font=f, fill=(255, 220, 140), anchor='mm') for i, (_, t) in enumerate(N)]; o.save(sys.argv[1], quality=92); print(o.size)
