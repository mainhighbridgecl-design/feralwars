"""lamina_perros.py salida.jpg [escala]: los ojos para elegir de los perros en la cara del Golden, en el orden de ojos_perro.ORDEN: de frente, de lado, de lejos, con cada emoción y con otros colores.

Primero, en_golden.py 60 con las posturas que dice `python3 lamina_perros.py posturas`. Necesita la rama golden-retriever (GOLDEN, ver en_golden.py): de ahí salen el perro, el lago y las letras."""
import importlib.util as iu, os, sys
import en_golden as N
def de_golden(n): z = iu.spec_from_file_location(n + '_golden', os.path.join(N.GOLDEN, 'golden_retriever_boceto', n + '.py')); q = iu.module_from_spec(z); z.loader.exec_module(q); return q
TO = de_golden('tomas'); K, F, C, toma = TO.K, TO.F, TO.C, TO.toma      # hay otro tomas.py, el del Maine Coon
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageDraw
F.TMP = '/tmp/perros'
NOM = (('cachorro', 'Cachorro', 'La pupila enorme y la punta de afuera caída.', 'P1'), ('luna', 'Luna', 'Negros, con la luna y el color por abajo.', 'P2'), ('eclipse', 'Eclipse', 'Redondos, con el anillo encendido.', 'P3'), ('chiquito', 'Botón chiquito', 'Los de botón más chicos, con un solo brillo.', 'P4'), ('grande', 'Botón grande', 'Los de botón más grandes. Los trae el Golden.', 'P5'))
OTROS = (('ovalado', 'C', 'Ovalado'), ('sol', 'D', 'Brillo de sol'), ('clasico', '4', 'Botón clásico'))
CARAS = (('quieto', 'Tranquilo'), ('contento', 'Contento'), ('curioso', 'Curioso'), ('preocupado', 'Preocupado'), ('decidido', 'Decidido'))
TONOS = (('cachorro', 'celeste', 'Celeste', 'P1'), ('luna', 'violeta', 'Violeta', 'P2'), ('eclipse', 'verde', 'Verde', 'P3'), ('cachorro', 'dos', 'Uno de cada uno', 'P1'), ('eclipse', 'celeste', 'Celeste', 'P3'))
POSTURAS = [f'o_{e}_{c}' for e, *_ in NOM for c, _ in CARAS] + [f'o_{e}_quieto' for e, *_ in OTROS] + [f'o_{e}_quieto_{t}' for e, t, *_ in TONOS]
MED = {'c': (1140, 680), 'p': (1140, 680), 'l': (441, 640), 'e': (420, 330), 'b': (752, 520), 't': (441, 380)}
def foto_(a):
    t, e, c, k = a; g = dict(quieto=8, contento=-4, curioso=6, preocupado=8, decidido=10)[c.split('_')[0]]; W, H = MED[t]
    cam, g = {'c': (C(0, 1.765, 0, 3.6, 11.8, 1), g), 'p': (C(-.27, 1.765, 0, 3.6, 11.8, 1), -80), 'l': (C(-.02, 1.10, 0, 7.8, 20.0, 4), g), 'e': (C(0, 1.755, 0, 4.2, 11.4, 0), g), 'b': (C(0, 1.755, 0, 4.2, 12.2, 1), g), 't': (C(0, 1.77, 0, 4.2, 10.6, 1), g)}[t]
    toma([dict(m=f'o_{e}_{c}', giro=g)], cam, round(W*k), round(H*k), pelusas=0).save(F.TMP + f'/S/perros_{t}_{e}_{c}.png')
if __name__ == '__main__':
    if sys.argv[1] == 'posturas': print(*POSTURAS); sys.exit()
    sal, k = sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 1.0; sys.argv = ['lamina.py', '.', 'nada']; L = de_golden('lamina'); K.fondo(True)
    T_ = [(t, e, 'quieto', k) for e, *_ in NOM for t in 'cpl'] + [('b', e, 'quieto', k) for e, *_ in OTROS] + [('e', e, c, k) for e, *_ in NOM for c, _ in CARAS] + [('t', e, 'quieto_' + c, k) for e, c, *_ in TONOS]
    if not os.environ.get('YA'):                                                                                         # YA=1: solo arma la lámina, con las fotos que ya están
        with ProcessPoolExecutor(3) as ex: list(ex.map(foto_, T_))
    W, M, S = 2400, 48, 24; o = Image.new('RGB', (W, 12000), L.NOCHE); y = M
    def I(t, e, c='quieto'): return Image.open(F.TMP + f'/S/perros_{t}_{e}_{c}.png').resize(MED[t], Image.LANCZOS)
    def numero(x, y, n, r=52): d = ImageDraw.Draw(o); d.ellipse((x - r, y - r, x + r, y + r), fill=(250, 196, 84), outline=(20, 62, 52), width=6); d.text((x, y - 2), n, font=L.mo(int(r*(1.25 if len(n) < 2 else 1.0)), 800), fill=(20, 52, 46), anchor='mm')
    def rotulo(t, y): q_ = o.crop((0, y, W, y + 130)); L.titulo(q_, (W//2, 60), t, L.F(78), g=6, sombra=10); o.paste(q_, (0, y)); return y + 140
    L.titulo(o, (W//2, y + 70), 'OJOS DE PERRO', L.F(118), g=7, sombra=10); ImageDraw.Draw(o).text((W//2, y + 168), 'Tres tallados y los dos de botón que pediste', font=L.mo(38, 600), fill=L.TX, anchor='mm'); y += 224
    WC, HC = MED['c']
    for i, (e, t, x, n) in enumerate(NOM):                                                                               # de frente a un lado y de perfil al otro, uno por fila
        L.caja(o, I('c', e), M, y, WC, HC, t, x, tt=44, tx=31); numero(M + 76, y + 76, n); L.caja(o, I('p', e), M + WC + S, y, WC, HC); y += HC + S
    y = rotulo('De lejos, de cuerpo entero', y + 24)
    for i, (e, _, _, n) in enumerate(NOM): x = M + i*(441 + S); L.caja(o, I('l', e), x, y, *MED['l']); numero(x + 58, y + 58, n, 38)
    y = rotulo('Con cada emoción', y + MED['l'][1] + S + 24); x0 = M + 150; WE, HE = MED['e']
    for j, (c, t) in enumerate(CARAS): ImageDraw.Draw(o).text((x0 + j*(WE + 13) + WE//2, y + 20), t, font=L.mo(36, 700), fill=L.TX, anchor='mm')
    y += 56
    for e, _, _, n in NOM:
        numero(M + 66, y + HE//2, n)
        for j, (c, _) in enumerate(CARAS): L.caja(o, I('e', e, c), x0 + j*(WE + 13), y, WE, HE)
        y += HE + 16
    y = rotulo('El color se elige aparte', y + 30); ImageDraw.Draw(o).text((W//2, y + 8), 'En P1, P2 y P3. Los de botón son siempre negros', font=L.mo(34, 600), fill=L.TX, anchor='mm'); y += 50
    for i, (e, c, t, n) in enumerate(TONOS): x = M + i*(441 + S); L.caja(o, I('t', e, 'quieto_' + c), x, y, *MED['t']); numero(x + 52, y + 52, n, 36); ImageDraw.Draw(o).text((x + 220, y + MED['t'][1] + 38), t, font=L.mo(34, 700), fill=L.TX, anchor='mm')
    y = rotulo('Los otros de botón que elegiste', y + MED['t'][1] + 96)
    for i, (e, n, t) in enumerate(OTROS): x = M + i*(752 + S); L.caja(o, I('b', e), x, y, *MED['b'], t, '', tt=40, tx=28); numero(x + 60, y + 60, n, 42)
    y += MED['b'][1] + 16; o = o.crop((0, 0, W, y + M - 16)); o.save(sal, quality=90); print(o.size)
