"""lamina_sin.py salida.jpg : arma la lámina del Maine Coon sin armadura con las tomas de /tmp/mcs (S_<toma>.png, hechas con tomas_sin.py)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); SAL = sys.argv[1]; sys.argv = ['x', 'nada']
import lamina as L
from lamina import *
W, M, S = 2400, 48, 24; o = Image.new('RGB', (W, 7400), NOCHE); L.d = d = ImageDraw.Draw(o); I = lambda n: Image.open('/tmp/mcs/S_' + n + '.png'); y = M
titulo(o, (W//2, y + 66), 'MAINE COON, SIN ARMADURA', F(C9, 104), g=7, sombra=10); d = L.d = ImageDraw.Draw(o); d.text((W//2, y + 160), 'Lo que hay debajo del rey', font=mo(36, 600), fill=TX, anchor='mm'); y += 216
w3, h3 = (W - 2*M - 2*S)//3, 960
for i, (n, t, x) in enumerate((('frente', 'De frente', 'Así se ve cuando no lleva ninguna pieza puesta.\nEs puro pelo, y todo lo de rey se lo hizo él.'), ('espalda', 'Como lo ves al jugar', 'Las patas blancas, las piernas peludas con los\nmismos anillos de la cola y la mantita.'), ('ruge', 'Rugiendo', 'Tiene los mismos ataques y emociones: solo\ncambia lo que lleva encima.'))): L.caja(o, I(n), M + i*(w3 + S), y, w3, h3, t, x, tt=34, tx=25)
y += h3 + S; w4 = (W - 2*M - 3*S)//4
for f, fila in enumerate(((('corona', 'La corona', 'De papel y pintada con crayones. Le\nqueda chica y se le dobló una punta.'), ('corazon', 'El corazón de león', 'Lo tiene dibujado en el pelo del pecho.\nLa coraza se lo tapa.'), ('collar', 'La pulsera', 'Es su primer collar, el de cuando era\ngatito. Todavía le cierra.'), ('retazo', 'El taparrabo', 'El retazo que sobró cuando cortó su\nmantita para hacerse la capa.')),
                          (('patas', 'Las patas', 'Peludas y con almohadillas rosadas.\nSe le ven al correr y al sentarse.'), ('piernas', 'Los pantalones', 'Son de pelo: largos, con anillos y con\ncalcetines blancos.'), ('ovillo', 'El cinto y el ovillo', 'El cinto es un cordel de dos vueltas.\nDe ahí cuelga el ovillo.'), ('sardina', 'La bolsa', 'Con una sardina adentro, para el\ncamino.')))):
    for i, (n, t, x) in enumerate(fila): L.caja(o, I(n), M + i*(w4 + S), y + f*(w4 + S), w4, w4, t, x, tt=30, tx=22)
y += 2*(w4 + S); hh = 860; L.caja(o, I('secreto'), M, y, W - 2*M, hh); q = o.crop((0, y, W, y + hh)); titulo(q, (M + 60, 130), 'REY HECHO EN CASA', F(C9, 84), g=6, sombra=10, ancla='lm'); o.paste(q, (0, y)); d = L.d = ImageDraw.Draw(o)
d.multiline_text((M + 62, y + 216), 'La corona la recortó él.\nLa capa es su mantita.\nEl cinto es un cordel.\n\nLo único que no se inventó\nes el corazón de león:\ncon ese nació.', font=mo(38, 650), fill=TX, spacing=14, stroke_width=4, stroke_fill=(24, 12, 44))
y += hh + S + 30; d.text((W//2, y + 20), 'Cada pieza que consigue reemplaza a una de las suyas', font=mo(40, 800), fill=OR, anchor='mm'); y += 72; w5 = (W - 2*M - 4*S)//5; h5 = 720
for i, (t, x) in enumerate((('Sin nada', 'Corona de papel, corazón\na la vista y taparrabo.'), ('Con zapatos', 'Cambian solo las patas:\nlo demás sigue igual.'), ('Con pantalones', 'Se van el cordel y el\ntaparrabo.'), ('Con armadura', 'Tapa el corazón y pone\nla hombrera.'), ('Con casco', 'Se guarda la corona de\npapel.'))): L.caja(o, I(f'paso{i}'), M + i*(w5 + S), y, w5, h5, t, x, tt=29, tx=23)
y += h5 + S; hh = 800; L.caja(o, I('antes'), M, y, W - 2*M, hh, foco=(.5, .75)); d = ImageDraw.Draw(o)
for f, t in ((.34, 'Antes, sin nada puesto'), (.66, 'Ahora')): d.text((M + int((W - 2*M)*f), y + hh - 44), t, font=mo(34, 800), fill=OR, anchor='mm', stroke_width=5, stroke_fill=(20, 14, 44))
y += hh + M; o.crop((0, 0, W, y)).save(SAL, quality=91); print((W, y), os.path.getsize(SAL)//1024, 'KB')
