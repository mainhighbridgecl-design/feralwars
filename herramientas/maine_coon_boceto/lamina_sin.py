"""lamina_sin.py salida.jpg : arma la lámina del Maine Coon sin nada puesto con las tomas de /tmp/mcs (S_<toma>.png, hechas con tomas_sin.py)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); SAL = sys.argv[1]; sys.argv = ['x', 'nada']
import lamina as L
from lamina import *
W, M, S = 2400, 48, 24; o = Image.new('RGB', (W, 7400), NOCHE); L.d = d = ImageDraw.Draw(o); I = lambda n: Image.open('/tmp/mcs/S_' + n + '.png'); y = M
titulo(o, (W//2, y + 66), 'MAINE COON, SIN NADA PUESTO', F(C9, 100), g=7, sombra=10); d = L.d = ImageDraw.Draw(o); d.text((W//2, y + 160), 'Solo él. Todo lo demás aparece cuando lo equipa', font=mo(36, 600), fill=TX, anchor='mm'); y += 216
w3, h3 = (W - 2*M - 2*S)//3, 960
for i, (n, t, x) in enumerate((('nada', 'De frente', 'Puro gato: melena de león, pechera, anillos en los\nbrazos y piernas, guantes y calcetines blancos.'), ('corre', 'Como lo ves al jugar', 'La melena le cae por el lomo y las rayas bajan en\npunta hasta la cola.'), ('zarpa', 'Sin espada', 'Si no tiene arma equipada, pelea a zarpazos,\ncon las uñas afuera.'))): L.caja(o, I(n), M + i*(w3 + S), y, w3, h3, t, x, tt=34, tx=25)
y += h3 + S; w4 = (W - 2*M - 3*S)//4
for i, (n, t, x) in enumerate((('cara', 'El jopo', 'Se peina para atrás, a lo león. Las\nargollas ahora vienen con el casco.'), ('pechera', 'La pechera', 'Puro pelo largo, sin ningún dibujo.\nLa armadura se la tapa.'), ('lomo', 'El lomo', 'La capa ahora viene con la armadura,\nasí que la espalda quedó a la vista.'), ('patas', 'Las patas', 'Peludas y con almohadillas rosadas: se\nle ven al correr y al sentarse.'))): L.caja(o, I(n), M + i*(w4 + S), y, w4, w4, t, x, tt=30, tx=22)
y += w4 + S + 34; d.text((W//2, y + 18), 'Cada cosa sale solo con su pieza equipada', font=mo(42, 800), fill=OR, anchor='mm'); y += 74; w6 = (W - 2*M - 5*S)//6; h6 = 640
for i, (t, x) in enumerate((('Sin nada', 'Solo el gato.'), ('+ Espada', 'Con su cascabel.'), ('+ Zapatos', 'Las botas abiertas.'), ('+ Pantalones', 'Cinto, faldones, grebas,\nbolsa y ovillo.'), ('+ Armadura', 'Coraza, hombreras,\nbrazales y capa.'), ('+ Casco', 'Casco con corona, argollas\ny cuentas de la trenza.'))): L.caja(o, I(f'paso{i}'), M + i*(w6 + S), y, w6, h6, t, x + ('' if '\n' in x else '\n '), tt=27, tx=20)
y += h6 + S; hh = 800; L.caja(o, I('secreto'), M, y, W - 2*M, hh); q = o.crop((0, y, W, y + hh)); titulo(q, (M + 60, 150), 'LA BASE DE TODOS', F(C9, 84), g=6, sombra=10, ancla='lm'); o.paste(q, (0, y)); d = ImageDraw.Draw(o)
d.multiline_text((M + 62, y + 246), 'Cualquier combinación funciona:\npuede andar con casco y sin nada más,\no con armadura y a pata pelada.\n\nY sin equipo sigue siendo él.', font=mo(38, 650), fill=TX, spacing=14, stroke_width=4, stroke_fill=(24, 12, 44))
y += hh + M; o.crop((0, 0, W, y)).save(SAL, quality=91); print((W, y), os.path.getsize(SAL)//1024, 'KB')
