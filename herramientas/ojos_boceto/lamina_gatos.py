"""lamina_gatos.py salida.jpg [escala]: la tercera lámina para elegir los ojos de los gatos: los de vidrio (ojos_vidrio.py), cada uno en él y en ella, de lejos, y al lado los que ya quedaron.
Los dos Maine Coon salen tal como están en el juego (vivo_glb.py). Sin Godot."""
import importlib.util as iu, os, sys
os.environ.setdefault('OMP_NUM_THREADS', '1'); AQUI = os.path.dirname(os.path.abspath(__file__)); HER = os.path.join(AQUI, '..'); sys.path[:0] = [AQUI, HER, os.path.join(HER, 'maine_coon_hembra_boceto')]
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image, ImageDraw
SAL = sys.argv[1] if len(sys.argv) > 1 else 'ojos.jpg'; K = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0; sys.argv = ['x', '.']
import foto as F, escena as E
from tomas import PR
from vivo_glb import *
import ojos_gato as O, ojos_vidrio as Z
NOM = (('mimoso', 'G9', 'Tierno', 'Grandes y caídos hacia afuera. Oscuros arriba\ny del color que elijas abajo.'), ('almendra', 'G10', 'Almendra', 'En punta hacia la oreja, con su delineado.\nEl más gato de todos.'),
       ('alto', 'G11', 'Perla', 'Altos y ovalados, oscuros y brillantes.'), ('sonador', 'G12', 'Soñador', 'A medio cerrar, tranquilo y seguro.'))
QUEDAN = (('luna', 'G1', 'Luna'), ('eclipse', 'G2', 'Eclipse'), ('gota_b', 'G3b', 'Gota'), ('canica', 'G4', 'Canica')); EL, ELLA = 'gato_maine_coon', 'gato_maine_coon_hembra'
DATOS = {o['n']: [np.array(q) for q in o['c'][:3]] for o in json.load(open(os.path.join(VIVOS, EL, 'datos.json')))['tonos']['ojo']}; ROPA = ('armadura_0', 'pantalones_0', 'zapatos_0'); _V = {}
def gato(r, n, clip, t, noche=0.0, ropa=ROPA, color=None):
    v = _V.setdefault(r, Vivo(r)); c = Vidrio(v, n, DATOS[color or Z.VIDRIO[n]['color']]) if n in Z.VIDRIO else Cambia(v, n, DATOS[color] if color else None); return v.figura(clip, t, ropa=ropa, ojos=c, encima=c.encima(noche))
W1, H1 = 1140, 800; W4, H4 = 558, 520; cam = lambda x, y, dist, fov, alt=1: dict(giro=0, alt=alt, dist=dist, mira=(x, y, 0), fov=fov)
def toma(capas, c, w, h, centro=(0, 1.0, 0), radio=2.8):
    sol = (6.4, 9.8, -52); fo = E.cerro_('cerro_prado', PR, sol); d = F.dire(c['giro'], c['alt']); ojo = np.array(c['mira']) + d*c['dist']
    return F.foto([(fo, 0)] + [(q, 1) for q in capas], c, w, h, E.luces(clave=-36, el=44, az_sol=170, bajo=.42), fondo=E.cielo(sol=np.array(sol) - ojo), abre=2.2, centro=centro, radio=radio, niebla=E.NIEBLA, glow=.6, satura=1.10, contraste=1.06)
def saca(a):
    ti, n = a; k = lambda w: round(w*K)
    if ti == 'el': im = toma([F.pon(gato(EL, n, 'Libre', .3), 9)], cam(.0, 1.335, 4.2, 9.6), k(W1), k(H1))
    if ti == 'ella': im = toma([F.pon(gato(ELLA, n, 'Libre', 3.2), 24)], cam(.0, 1.335, 4.2, 9.6), k(W1), k(H1))
    if ti == 'lejos': im = toma([F.pon(gato(EL, n, 'Idle', .3, ropa=ROPA + ('arma_0', 'casco_0')), 14, x=(-.62, 0, 0)), F.pon(gato(ELLA, n, 'Idle', 3.2, ropa=ROPA + ('arma_0', 'casco_0')), 12, x=(.66, 0, .1))], cam(.02, .96, 9.0, 14.2, 3), k(W4), k(H4), radio=3.4)
    if ti == 'junto': im = toma([F.pon(gato(EL, n, 'Libre', .3), 9)], cam(.0, 1.37, 4.2, 7.6), k(W4), k(H4))
    im.save(os.path.join(F.TMP, 'S', f'{ti}_{n}.png'))
if __name__ == '__main__':
    sp = iu.spec_from_file_location('lamina_ella', os.path.join(HER, 'maine_coon_hembra_boceto', 'lamina.py')); sys.argv = ['lamina.py', '.', 'nada']; L = iu.module_from_spec(sp); sp.loader.exec_module(L); E.cerro_('cerro_prado', PR, (6.4, 9.8, -52)); [piel_de(Vivo(r), l) for r in (EL, ELLA) for l in 'DI']
    with ProcessPoolExecutor(4) as ex: list(ex.map(saca, [(t, n) for t in ('el', 'ella', 'lejos') for n, *_ in NOM] + [('junto', n) for n, *_ in QUEDAN]))
    I = lambda ti, n: Image.open(os.path.join(F.TMP, 'S', f'{ti}_{n}.png')); W, M, S = 2400, 48, 24; o = Image.new('RGB', (W, 6000), L.NOCHE); y = M
    def numero(x, y, t, r=52): d = ImageDraw.Draw(o); d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 208, 124), outline=(66, 22, 62), width=6); d.text((x, y - 2), t, font=L.mo(int(r*(1.02 if len(t) < 3 else .82)), 800), fill=(58, 20, 58), anchor='mm')
    def sub(t): global y; y += 26; q = o.crop((0, y, W, y + 130)); L.titulo(q, (W//2, 60), t, L.F(78), g=6, sombra=10); o.paste(q, (0, y)); y += 136
    L.titulo(o, (W//2, y + 70), 'OJOS DE GATO', L.F(128), g=7, sombra=10); ImageDraw.Draw(o).text((W//2, y + 172), 'Cuatro nuevos, hechos desde cero. Cada uno en él y en ella.', font=L.mo(40, 600), fill=L.TX, anchor='mm'); y += 224
    for n, m, t, x in NOM: L.caja(o, I('el', n), M, y, W1, H1, t, x, tt=52, tx=34); L.caja(o, I('ella', n), M + W1 + S, y, W1, H1); numero(M + 92, y + 92, m, 66); y += H1 + S
    sub('De lejos, de cuerpo entero')
    for i, (n, m, *_) in enumerate(NOM): L.caja(o, I('lejos', n), M + i*(W4 + S), y, W4, H4); numero(M + i*(W4 + S) + 62, y + 62, m, 46)
    y += H4 + S; sub('Los que ya quedaron')
    for i, (n, m, t) in enumerate(QUEDAN): L.caja(o, I('junto', n), M + i*(W4 + S), y, W4, H4, t, '', tt=40, tx=10); numero(M + i*(W4 + S) + 62, y + 62, m, 46)
    y += H4 + S; o = o.crop((0, 0, W, y + M - 24)); o.save(SAL, quality=91); print(o.size)
