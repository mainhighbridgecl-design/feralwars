"""lamina_gatos.py salida.jpg [escala]: la segunda lámina para elegir los ojos de los gatos (G3 mejorado y los reemplazos de G5 y G6), con los dos Maine Coon tal como están en el juego (vivo_glb.py). Sin Godot."""
import importlib.util as iu, os, sys
os.environ.setdefault('OMP_NUM_THREADS', '1'); AQUI = os.path.dirname(os.path.abspath(__file__)); HER = os.path.join(AQUI, '..'); sys.path[:0] = [AQUI, HER, os.path.join(HER, 'maine_coon_hembra_boceto')]
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image, ImageDraw
SAL = sys.argv[1] if len(sys.argv) > 1 else 'ojos.jpg'; K = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0; sys.argv = ['x', '.']
import foto as F, escena as E
from tomas import PR
from vivo_glb import *
import ojos_gato as O
NOM = (('gota', 'G3', 'El de antes', 'Para comparar.'), ('gota_a', 'G3a', 'Gota de rocío', 'Pupila enorme, el color aclara de a poco\ny el brillo también es una gota.'), ('gota_b', 'G3b', 'Gota botón', 'Negros y brillantes como los de botón,\ncon un hilo de color por abajo.'), ('gota_c', 'G3c', 'Gota de miel', 'Color parejo y limpio, con la pupila\nredonda y dos brillos.'),
       ('huellita', 'G7', 'Huellita', 'Oscuros, de color hondo. El brillo\nes una huellita de gato.'), ('gema', 'G8', 'Gema', 'Una piedra tallada: cada faceta brilla\ndistinto, con la pupila al medio.'))
QUEDAN = (('luna', 'G1'), ('eclipse', 'G2'), ('canica', 'G4')); MARCA = {**{n: m for n, m, _, _ in NOM}, **dict(QUEDAN)}; NUEVOS = [n for n, *_ in NOM[1:]]; TODOS = ['luna', 'eclipse', 'gota_a', 'gota_b', 'gota_c', 'canica', 'huellita', 'gema']; EL, ELLA = 'gato_maine_coon', 'gato_maine_coon_hembra'
CARAS = (('Tranquilo', 'Libre', .3, 0), ('Contento', 'Carino', 1.2, 0), ('Tierno', 'Tristeza', 2.0, 0), ('Enojado', 'Enojo', 1.0, 0), ('De noche', 'Libre', .3, .95))
DATOS = {o['n']: [np.array(q) for q in o['c'][:3]] for o in json.load(open(os.path.join(VIVOS, EL, 'datos.json')))['tonos']['ojo']}; COLORES = (('gota_a', 'Celeste'), ('gota_b', 'Turquesa'), ('gota_c', 'Verde'), ('huellita', 'Violeta'), ('gema', 'Rojo'), ('gema', 'Celeste'))
ROPA = ('armadura_0', 'pantalones_0', 'zapatos_0'); _V = {}
def gato(r, n, clip, t, noche=0.0, ropa=ROPA, color=None):
    v = _V.setdefault(r, Vivo(r)); c = Cambia(v, n, DATOS[color] if color else None) if n else None; en = c.encima(noche) if c else {'PupilaG' + l: (lambda p, q, e: (p, q, np.maximum(e, noche))) for l in 'DI'}
    return v.figura(clip, t, ropa=ropa, ojos=c, encima=en)
W1, H1 = 1140, 860; W3, H3 = 752, 700; WE, HE = 420, 340; W6, H6 = 364, 330; W4, H4 = 558, 470
cam = lambda x, y, dist, fov, alt=1: dict(giro=0, alt=alt, dist=dist, mira=(x, y, 0), fov=fov)
NOCHE_ = dict(luces=[F.luz(-32, 46, '9fb6ff', 1.05, True, espec=.5), F.luz(160, 26, '7f9cff', 1.5, solo=True), F.luz(70, 10, '5a6fd0', .35, solo=True)], cielo='6f86d8', cielo_e=.34, suelo='3a3f66', suelo_e=.20, borde='9fb4ff', borde_e=.34, refleja='8fa4ff', refleja_e=.6)
def toma(capas, c, w, h, noche=False, centro=(0, 1.0, 0), radio=2.8):
    sol = (6.4, 9.8, -52); fo = E.cerro_('cerro_prado', PR, sol); d = F.dire(c['giro'], c['alt']); ojo = np.array(c['mira']) + d*c['dist']; L0 = dict(clave=-36, el=44, az_sol=170, bajo=.42)
    if noche: fo = (fo[0], fo[1]*np.array([.26, .34, .62], np.float32), fo[2]*np.where(fo[2].max(1, keepdims=True) > .8, np.array([.50, .60, .92], np.float32), .25), fo[3]); return F.foto([(fo, 0)] + [(q, 1) for q in capas], c, w, h, NOCHE_, fondo=E.cielo('0c1236', '1c2a62', '3a4a92', '10142c', sol=np.array(sol) - ojo, col='8fa4e8'), abre=2.2, centro=centro, radio=radio, niebla=('27336c', 7.0, 34.0, .8), glow=.7, satura=1.08, contraste=1.05)
    return F.foto([(fo, 0)] + [(q, 1) for q in capas], c, w, h, E.luces(**L0), fondo=E.cielo(sol=np.array(sol) - ojo), abre=2.2, centro=centro, radio=radio, niebla=E.NIEBLA, glow=.6, satura=1.10, contraste=1.06)
def saca(a):
    ti, n, i = a; k = lambda w: round(w*K); nom = f'{ti}_{n or "hoy"}_{i}'
    if ti == 'el': im = toma([F.pon(gato(EL, n, 'Libre', .3), 9)], cam(.0, 1.335, 4.2, 12.2), k(W1), k(H1))
    if ti == 'ella': im = toma([F.pon(gato(ELLA, n, 'Libre', 3.2), 24)], cam(.0, 1.385, 4.2, 10.6), k(W3), k(H3))
    if ti == 'lejos': im = toma([F.pon(gato(EL, n, 'Idle', .3, ropa=ROPA + ('arma_0', 'casco_0')), 14, x=(-.62, 0, 0)), F.pon(gato(ELLA, n, 'Idle', 3.2, ropa=ROPA + ('arma_0', 'casco_0')), 12, x=(.66, 0, .1))], cam(.02, .96, 9.0, 14.2, 3), k(W3), k(H3), radio=3.4)
    if ti == 'cara': _, cl, t, no = CARAS[i]; y = {'Tristeza': 1.345, 'Enojo': 1.345}.get(cl, 1.40); im = toma([F.pon(gato(EL, n, cl, t, no), 9)], cam(.0, y, 4.2, 9.6), k(WE), k(HE), noche=no > 0)
    if ti == 'junto': im = toma([F.pon(gato(EL, n, 'Guardia', .4), 4)], cam(.0, 1.33, 4.2, 8.6), k(W4), k(H4))
    if ti == 'color': im = toma([F.pon(gato(ELLA if i % 2 else EL, n, 'Libre', 3.2 if i % 2 else .3, color=COLORES[i][1]), 24 if i % 2 else 9)], cam(.0, 1.385 if i % 2 == 0 else 1.375, 4.2, 6.8), k(W6), k(H6))
    im.save(os.path.join(F.TMP, 'S', nom + '.png')); return nom
if __name__ == '__main__':
    sp = iu.spec_from_file_location('lamina_ella', os.path.join(HER, 'maine_coon_hembra_boceto', 'lamina.py')); sys.argv = ['lamina.py', '.', 'nada']; L = iu.module_from_spec(sp); sp.loader.exec_module(L); E.cerro_('cerro_prado', PR, (6.4, 9.8, -52))
    T = [(t, n, 0) for t in ('el', 'ella', 'lejos') for n, *_ in NOM] + [('cara', n, i) for n in NUEVOS for i in range(len(CARAS))] + [('junto', n, 0) for n in TODOS] + [('color', n, i) for i, (n, _) in enumerate(COLORES)]
    if 'SOLO' in os.environ: T = [t for t in T if t[0] in os.environ['SOLO'].split(',')]
    with ProcessPoolExecutor(4) as ex: list(ex.map(saca, T))
    I = lambda ti, n, i=0: Image.open(os.path.join(F.TMP, 'S', f'{ti}_{n or "hoy"}_{i}.png')); W, M, S = 2400, 48, 24; o = Image.new('RGB', (W, 12000), L.NOCHE); d = ImageDraw.Draw(o); y = M
    def numero(x, y, t, r=52): d = ImageDraw.Draw(o); d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 208, 124), outline=(66, 22, 62), width=6); d.text((x, y - 2), t, font=L.mo(int(r*(1.02 if len(t) < 3 else .82)), 800), fill=(58, 20, 58), anchor='mm')
    def sub(t): global y; y += 26; q = o.crop((0, y, W, y + 130)); L.titulo(q, (W//2, 60), t, L.F(78), g=6, sombra=10); o.paste(q, (0, y)); y += 136
    def grandes(Q):
        global y
        for i, (n, m, t, x) in enumerate(Q): cx, cy = M + (i % 2)*(W1 + S), y + (i//2)*(H1 + S); L.caja(o, I('el', n), cx, cy, W1, H1, t, x, tt=48, tx=33); numero(cx + 88, cy + 88, m, 62)
        y += (len(Q) + 1)//2*(H1 + S)
    def de_tres(ti):
        global y
        for i, (n, m, *_) in enumerate(NOM): cx, cy = M + (i % 3)*(W3 + S), y + (i//3)*(H3 + S); L.caja(o, I(ti, n), cx, cy, W3, H3); numero(cx + 68, cy + 68, m, 50)
        y += 2*(H3 + S)
    L.titulo(o, (W//2, y + 70), 'OJOS DE GATO', L.F(128), g=7, sombra=10); d.text((W//2, y + 172), 'Tres maneras de mejorar G3, y dos nuevos en lugar de G5 y G6.', font=L.mo(40, 600), fill=L.TX, anchor='mm'); y += 206
    sub('G3, mejorado'); grandes(NOM[:4]); sub('En lugar de G5 y G6'); grandes(NOM[4:]); sub('En ella'); de_tres('ella'); sub('De lejos, de cuerpo entero'); de_tres('lejos'); sub('Con cada emoción'); x0 = M + 150; d = ImageDraw.Draw(o)
    for j, (t, *_) in enumerate(CARAS): d.text((x0 + j*(WE + 13) + WE//2, y + 20), t, font=L.mo(36, 700), fill=L.TX, anchor='mm')
    y += 56
    for n in NUEVOS:
        numero(M + 66, y + HE//2, MARCA[n], 54)
        for j in range(len(CARAS)): L.caja(o, I('cara', n, j), x0 + j*(WE + 13), y, WE, HE)
        y += HE + 16
    sub('Con otros colores')
    for i, (n, c) in enumerate(COLORES): cx = M + i*(W6 + 24); L.caja(o, I('color', n, i), cx, y, W6, H6); numero(cx + 48, y + 48, MARCA[n], 38); ImageDraw.Draw(o).text((cx + W6//2, y + H6 + 32), c, font=L.mo(34, 700), fill=L.TX, anchor='mm')
    y += H6 + 60; sub('Todos juntos, con los que ya quedaron')
    for i, n in enumerate(TODOS): cx, cy = M + (i % 4)*(W4 + S), y + (i//4)*(H4 + S); L.caja(o, I('junto', n), cx, cy, W4, H4); numero(cx + 60, cy + 60, MARCA[n], 46)
    y += 2*(H4 + S); o = o.crop((0, 0, W, y + M - 24)); o.save(SAL, quality=90); print(o.size)
