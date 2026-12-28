"""ojos.py salida.jpg [boton]: la lámina para elegir los ojos (o las variantes del botón). Antes: arma.py 60 con quieto contento curioso preocupado decidido y las o_* que muestra."""
import sys, os
from concurrent.futures import ProcessPoolExecutor
from tomas import *
from PIL import Image, ImageDraw
NOM_1 = (('ahora', 'Los de ahora', 'Grandes, redondos y con borde grueso.'), ('almendra', 'Almendra', 'Más chicos, café oscuro y borde fino.\nLos más parecidos a un Golden real.'), ('cachorro', 'Cachorro', 'Redondos y casi negros, con la punta\nde afuera caída. Los más tiernos.'), ('miel', 'Miel', 'Rasgados y color ámbar, con el borde\nmarcado. Los más bravos.'), ('boton', 'Botón', 'Negros y brillantes, sin color ni blanco.\nLos más simples.'), ('risueno', 'Risueño', 'La mejilla sube y casi los cierra:\nparece que siempre sonríe.'))
NOM_2 = (('boton', 'Los 4 que elegiste', 'El botón original, para comparar.'), ('b_grande', 'Grande', 'El mismo botón, más grande y con tres\nbrillos. El más tierno.'), ('b_chico', 'Chiquito', 'Chicos, separados y con un solo brillo.\nComo un peluche.'), ('b_oval', 'Ovalado', 'Altos y angostos, con el brillo alargado.\nEl más de dibujo animado.'), ('b_sol', 'Brillo de sol', 'El brillo es un solcito, y abajo queda\nun reflejo café muy oscuro.'), ('b_calmo', 'Tranquilo', 'El párpado baja un poco y le da una\nmirada serena.'))
BOTONES = 'boton' in sys.argv[2:]; NOM = NOM_2 if BOTONES else NOM_1; MARCA = 'ABCDE' if BOTONES else '12345'; BASE_ = '4' if BOTONES else 'Ahora'
CARAS = (('quieto', 'Tranquilo'), ('contento', 'Contento'), ('curioso', 'Curioso'), ('preocupado', 'Preocupado'), ('decidido', 'Decidido'))
pose = lambda e, c: c if e == 'ahora' else f'o_{e}_{c}'; WC, HC_ = 1140, 860; WL, HL = 752, 700; WE, HE = 420, 340
def foto_(a):
    e, c, t, k = a; g = dict(quieto=8, contento=-4, curioso=6, preocupado=8, decidido=10)[c]
    cam, W, H = {'c': (C(.0, 1.70, 0, 3.6, 17.5, 1), WC, HC_), 'l': (C(-.02, 1.12, 0, 7.8, 20.5, 4), WL, HL), 'e': (C(.0, 1.735, 0, 4.2, 13.5, 0), WE, HE)}[t]
    toma([q(pose(e, c), g)], cam, round(W*k), round(H*k), pelusas=0).save(F.TMP + f'/S/ojos_{t}_{e}_{c}.png')
if __name__ == '__main__':
    sal = sys.argv[1]; sys.argv = ['lamina.py', os.path.dirname(sal) or '.', 'nada']; import importlib.util as iu; z = iu.spec_from_file_location('lamina_golden', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lamina.py')); L = iu.module_from_spec(z); z.loader.exec_module(L); K.fondo(True)
    T_ = [(e, 'quieto', t, 1) for e, _, _ in NOM for t in 'cl'] + [(e, c, 'e', 1) for e, _, _ in NOM for c, _ in CARAS]
    with ProcessPoolExecutor(3) as ex: list(ex.map(foto_, T_))
    W, M, S = 2400, 48, 24; o = Image.new('RGB', (W, 9000), L.NOCHE); d = ImageDraw.Draw(o); I = lambda t, e, c='quieto': Image.open(F.TMP + f'/S/ojos_{t}_{e}_{c}.png'); y = M
    L.titulo(o, (W//2, y + 70), 'OJOS DE BOTÓN' if BOTONES else 'ELIGE SUS OJOS', L.F(118), g=7, sombra=10); d.text((W//2, y + 168), ('Solo cambian los ojos y las cejas. En Decidido, de la A a la E bajan más las cejas y el párpado.' if BOTONES else 'Solo cambian los ojos y la altura de las cejas. El resto sigue igual.'), font=L.mo(38, 600), fill=L.TX, anchor='mm'); y += 224
    def numero(x, y, n, r=52):
        d.ellipse((x - r, y - r, x + r, y + r), fill=(250, 196, 84), outline=(20, 62, 52), width=6); d.text((x, y - 2), str(n), font=L.mo(int(r*1.25), 800), fill=(20, 52, 46), anchor='mm')
    for i, (e, t, x) in enumerate(NOM):
        cx, cy = M + (i % 2)*(WC + S), y + (i//2)*(HC_ + S); L.caja(o, I('c', e), cx, cy, WC, HC_, t, x, tt=48, tx=33)
        if i or BOTONES: numero(cx + 84, cy + 84, MARCA[i - 1] if i else BASE_)
    y += 3*(HC_ + S) + 30; q_ = o.crop((0, y, W, y + 130)); L.titulo(q_, (W//2, 60), 'De lejos, de cuerpo entero', L.F(78), g=6, sombra=10); o.paste(q_, (0, y)); y += 140
    for i, (e, t, x) in enumerate(NOM):
        cx, cy = M + (i % 3)*(WL + S), y + (i//3)*(HL + S); L.caja(o, I('l', e), cx, cy, WL, HL); d = ImageDraw.Draw(o)
        if i or BOTONES: numero(cx + 66, cy + 66, MARCA[i - 1] if i else BASE_, 44)
        else: d.text((cx + 26, cy + 26), 'Ahora', font=L.mo(46, 800), fill=L.OR, stroke_width=5, stroke_fill=(12, 44, 42))
    y += 2*(HL + S) + 30; q_ = o.crop((0, y, W, y + 130)); L.titulo(q_, (W//2, 60), 'Con cada emoción', L.F(78), g=6, sombra=10); o.paste(q_, (0, y)); y += 140; x0 = M + 150
    for j, (c, t) in enumerate(CARAS): d.text((x0 + j*(WE + 13) + WE//2, y + 20), t, font=L.mo(36, 700), fill=L.TX, anchor='mm')
    y += 56
    for i, (e, t, x) in enumerate(NOM):
        if i or BOTONES: numero(M + 66, y + HE//2, MARCA[i - 1] if i else BASE_)
        else: d.text((M + 66, y + HE//2), 'Ahora', font=L.mo(38, 800), fill=L.OR, anchor='mm')
        for j, (c, _) in enumerate(CARAS): L.caja(o, I('e', e, c), x0 + j*(WE + 13), y, WE, HE); d = ImageDraw.Draw(o)
        y += HE + 16
    o = o.crop((0, 0, W, y + M - 16)); o.save(sal, quality=90); print(o.size)
