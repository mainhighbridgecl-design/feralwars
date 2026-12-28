"""ojos.py salida.jpg: los cinco ojos de botón, de cerca, de lejos y con cada emoción. Antes: arma.py 60 con todas las o_* de golden_retriever_poses.con_ojos."""
import sys, os
from concurrent.futures import ProcessPoolExecutor
from tomas import *
from PIL import Image, ImageDraw
NOM = (('grande', 'Grande', 'Los que trae puestos.', 'A'), ('chiquito', 'Chiquito', 'Separados y con un solo brillo.', 'B'), ('ovalado', 'Ovalado', 'Altos, con el brillo alargado.', 'C'), ('sol', 'Brillo de sol', 'Un solcito y un reflejo café.', 'D'), ('clasico', 'Botón clásico', 'El primero de todos.', '4'))
CARAS = (('quieto', 'Tranquilo'), ('contento', 'Contento'), ('curioso', 'Curioso'), ('preocupado', 'Preocupado'), ('decidido', 'Decidido'))
WC, HC_ = 1140, 860; WL, HL = 441, 640; WE, HE = 420, 340
def foto_(a):
    e, c, t, k = a; g = dict(quieto=8, contento=-4, curioso=6, preocupado=8, decidido=10)[c]
    cam, W, H = {'c': (C(.0, 1.70, 0, 3.6, 17.5, 1), WC, HC_), 'l': (C(-.02, 1.10, 0, 7.8, 20.0, 4), WL, HL), 'e': (C(.0, 1.735, 0, 4.2, 13.5, 0), WE, HE)}[t]
    toma([q(f'o_{e}_{c}', g)], cam, round(W*k), round(H*k), pelusas=0).save(F.TMP + f'/S/ojos_{t}_{e}_{c}.png')
if __name__ == '__main__':
    sal = sys.argv[1]; sys.argv = ['lamina.py', os.path.dirname(sal) or '.', 'nada']; import importlib.util as iu; z = iu.spec_from_file_location('lamina_golden', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lamina.py')); L = iu.module_from_spec(z); z.loader.exec_module(L); K.fondo(True)
    T_ = [(e, 'quieto', t, 1) for e, *_ in NOM for t in 'cl'] + [(e, c, 'e', 1) for e, *_ in NOM for c, _ in CARAS]
    with ProcessPoolExecutor(3) as ex: list(ex.map(foto_, T_))
    W, M, S = 2400, 48, 24; o = Image.new('RGB', (W, 9000), L.NOCHE); d = ImageDraw.Draw(o); I = lambda t, e, c='quieto': Image.open(F.TMP + f'/S/ojos_{t}_{e}_{c}.png'); y = M
    L.titulo(o, (W//2, y + 70), 'OJOS DE BOTÓN', L.F(118), g=7, sombra=10); d.text((W//2, y + 168), 'Los cinco que elegiste, para escoger uno al personalizar', font=L.mo(38, 600), fill=L.TX, anchor='mm'); y += 224
    def numero(x, y, n, r=52): d = ImageDraw.Draw(o); d.ellipse((x - r, y - r, x + r, y + r), fill=(250, 196, 84), outline=(20, 62, 52), width=6); d.text((x, y - 2), n, font=L.mo(int(r*1.25), 800), fill=(20, 52, 46), anchor='mm')
    for i, (e, t, x, n) in enumerate(NOM):                                                                               # dos grandes arriba y tres abajo
        w, h, cx, cy = (WC, HC_, M + i*(WC + S), y) if i < 2 else (752, 700, M + (i - 2)*(752 + S), y + HC_ + S); L.caja(o, I('c', e), cx, cy, w, h, t, x, tt=44, tx=31); numero(cx + 76, cy + 76, n)
    y += HC_ + 700 + 2*S + 30
    def rotulo(t, y): q_ = o.crop((0, y, W, y + 130)); L.titulo(q_, (W//2, 60), t, L.F(78), g=6, sombra=10); o.paste(q_, (0, y)); return y + 140
    y = rotulo('De lejos, de cuerpo entero', y)
    for i, (e, t, x, n) in enumerate(NOM): cx = M + i*(WL + S); L.caja(o, I('l', e), cx, y, WL, HL); numero(cx + 58, y + 58, n, 38)
    y = rotulo('Con cada emoción', y + HL + S + 30); x0 = M + 150; d = ImageDraw.Draw(o)
    for j, (c, t) in enumerate(CARAS): d.text((x0 + j*(WE + 13) + WE//2, y + 20), t, font=L.mo(36, 700), fill=L.TX, anchor='mm')
    y += 56
    for e, t, x, n in NOM:
        numero(M + 66, y + HE//2, n)
        for j, (c, _) in enumerate(CARAS): L.caja(o, I('e', e, c), x0 + j*(WE + 13), y, WE, HE)
        y += HE + 16
    o = o.crop((0, 0, W, y + M - 16)); o.save(sal, quality=90); print(o.size)
