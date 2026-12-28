"""lamina_uno.py salida.jpg modelo [escala]: un solo modelo de ojos al lado de los de siempre, con la misma luz: él y ella, de frente, de tres cuartos y de lejos. Sin Godot."""
import importlib.util as iu, os, sys
os.environ.setdefault('OMP_NUM_THREADS', '1'); AQUI = os.path.dirname(os.path.abspath(__file__)); HER = os.path.join(AQUI, '..'); sys.path[:0] = [AQUI, HER, os.path.join(HER, 'maine_coon_hembra_boceto')]
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image, ImageDraw
SAL, MOD, K = sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 1.0; sys.argv = ['x', '.']
import foto as F, escena as E
from tomas import PR
from vivo_glb import *
import ojos_tallados as T
EL, ELLA = 'gato_maine_coon', 'gato_maine_coon_hembra'; ROPA = ('armadura_0', 'pantalones_0', 'zapatos_0'); W1, H1 = 1140, 760; H2 = 700; _V = {}
def gato(r, n, clip, t, ropa=ROPA): v = _V.setdefault(r, Vivo(r)); c = Tallado(v, n) if n else None; return v.figura(clip, t, ropa=ropa, ojos=c, encima=c.encima(0) if c else None)
def cara(r, clip, t, gi): v = _V.setdefault(r, Vivo(r)); M, _ = v.pose(clip, t); m = M[v.hueso['Cabeza']]; q = (v.ojo('D')[0] + v.ojo('I')[0])/2; p = m[:3, :3] @ q + m[:3, 3]; a = np.radians(gi); return p[0]*np.cos(a) + p[2]*np.sin(a), p[1]
def toma(capas, c, w, h, radio=2.8):
    sol = (6.4, 9.8, -52); fo = E.cerro_('cerro_prado', PR, sol); d = F.dire(c['giro'], c['alt']); ojo = np.array(c['mira']) + d*c['dist']; return F.foto([(fo, 0)] + [(q, 1) for q in capas], c, w, h, E.luces(clave=-36, el=44, az_sol=170, bajo=.42), fondo=E.cielo(sol=np.array(sol) - ojo), abre=2.2, centro=(0, 1.0, 0), radio=radio, niebla=E.NIEBLA, glow=.45, satura=1.10, contraste=1.06, S=3600)
def saca(a):
    ti, r, n = a; k = lambda w: round(w*K)
    if ti == 'lejos': im = toma([F.pon(gato(EL, n, 'Idle', .3, ROPA + ('arma_0', 'casco_0')), 14, x=(-.62, 0, 0)), F.pon(gato(ELLA, n, 'Idle', 2.0, ROPA + ('arma_0', 'casco_0')), 12, x=(.66, 0, .1))], dict(giro=0, alt=3, dist=9.0, mira=(.02, 1.02, 0), fov=11.6), k(W1), k(H2), radio=3.4)
    else: t = .3 if r == EL else 2.0; gi = (8 if r == EL else 22) - (0 if ti == 'frente' else 34 if r == EL else 44); x, y = cara(r, 'Idle', t, gi); im = toma([F.pon(gato(r, n, 'Idle', t), gi)], dict(giro=0, alt=2, dist=4.2, mira=(x, y + .02, 0), fov=6.6), k(W1), k(H1))
    im.save(os.path.join(F.TMP, 'S', f'uno_{ti}_{r}_{n or "hoy"}.png'))
if __name__ == '__main__':
    sp = iu.spec_from_file_location('lamina_ella', os.path.join(HER, 'maine_coon_hembra_boceto', 'lamina.py')); sys.argv = ['lamina.py', '.', 'nada']; L = iu.module_from_spec(sp); sp.loader.exec_module(L); E.cerro_('cerro_prado', PR, (6.4, 9.8, -52)); FI = [('frente', EL), ('lado', EL), ('frente', ELLA), ('lado', ELLA), ('lejos', EL)]
    with ProcessPoolExecutor(4) as ex: list(ex.map(saca, [(t, r, n) for t, r in FI for n in (None, MOD)]))
    W, M, S = 2400, 48, 24; o = Image.new('RGB', (W, 6000), L.NOCHE); y = M + 10; d = ImageDraw.Draw(o)
    for i, t in enumerate(('El de ahora', 'El nuevo: ' + T.TALLADOS[MOD]['n'])): L.titulo(o, (M + W1//2 + i*(W1 + S), y + 62), t, L.F(92), g=6, sombra=10)
    y += 150
    for t, r in FI:
        h = H2 if t == 'lejos' else H1
        for i, n in enumerate((None, MOD)): L.caja(o, Image.open(os.path.join(F.TMP, 'S', f'uno_{t}_{r}_{n or "hoy"}.png')), M + i*(W1 + S), y, W1, h)
        y += h + S
    o = o.crop((0, 0, W, y + M - 24)); o.save(SAL, quality=92); print(o.size)
