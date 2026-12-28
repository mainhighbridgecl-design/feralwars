"""con_el.py salida.jpg: el Angora y el Maine Coon del juego, los dos sin nada puesto y a la misma escala. Es la vara del pelaje. Pide gato_solo (mastin_tibetano_boceto/arma.py) y solo (arma.py)."""
import sys, os, shutil; import capilla as K; import comun as CM; from PIL import Image, ImageDraw, ImageFont
F = K.F; q = lambda m, g, x, e: dict(m=m, giro=g, x=(x, 0, 0), esc=e); E = CM.ESC; L = K.luces(clave=-36, el=46, k=1.05, contra=1.05)
if not os.path.exists(CM.M('gato_solo')): shutil.copy('/tmp/mastin_boceto/M/gato_solo.npz', CM.M('gato_solo'))
def f(mo, cam, w, h, abre=3.4): return K.toma(mo, dict(giro=0, **cam), w, h, vent=1, l=L, tar=False, radio=3.4, piedra=.62, vidrio=.50, abre=abre)
a = f([q('gato_solo', 14, -.92, 1), q('solo', -8, .82, E)], dict(alt=3, dist=8.6, mira=(.06, 1.13, 0), fov=20), 1600, 1040)
b = f([q('gato_solo', 194, -1.02, 1), q('solo', 186, .86, E)], dict(alt=7, dist=8.6, mira=(.0, 1.10, 0), fov=20), 1600, 1040)
c = f([q('gato_solo', 22, 0, 1)], dict(alt=1, dist=4.2, mira=(.02, 1.84, 0), fov=20), 792, 700, 4.6); d = f([q('solo', -14, 0, E)], dict(alt=1, dist=4.2*E, mira=(.02, 1.66, 0), fov=20), 792, 700, 4.6)
o = Image.new('RGB', (1632, 2844), '#17132e'); [o.paste(i, p) for i, p in ((a, (16, 16)), (c, (16, 1072)), (d, (824, 1072)), (b, (16, 1788)))]
t = ImageFont.truetype(os.path.join(CM.HERR, '../juego/fuentes/Montserrat.ttf'), 34); t.set_variation_by_axes([750]); D = ImageDraw.Draw(o)
for x, y, s in ((470, 1012, 'Maine Coon'), (1140, 1012, 'Angora'), (412, 1730, 'Maine Coon'), (1220, 1730, 'Angora'), (420, 2786, 'Maine Coon'), (1180, 2786, 'Angora')): D.text((x, y), s, font=t, fill='#ffe3a0', stroke_width=5, stroke_fill='#1b1538', anchor='mm')
o.save(sys.argv[1], quality=93)
