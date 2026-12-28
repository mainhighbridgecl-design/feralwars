"""lamina_ella.py salida.jpg [ella|el] [escala]: Gatito en ella (o en él), antes y después de achicarlo y hundirlo, y el otro al lado; de frente, de tres cuartos y de perfil. Sin Godot."""
import importlib.util as iu, os, sys
os.environ.setdefault('OMP_NUM_THREADS', '1'); AQUI = os.path.dirname(os.path.abspath(__file__)); HER = os.path.join(AQUI, '..'); sys.path[:0] = [AQUI, HER, os.path.join(HER, 'maine_coon_hembra_boceto')]
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image, ImageDraw
SAL, DE, K = sys.argv[1], (sys.argv + ['ella'])[2], float(sys.argv[3]) if len(sys.argv) > 3 else 1.0; sys.argv = ['x', '.']
import foto as F, escena as E
from tomas import PR
from vivo_glb import *
import ojos_tallados as T
EL, ELLA = 'gato_maine_coon', 'gato_maine_coon_hembra'; ROPA = ('armadura_0', 'pantalones_0', 'zapatos_0'); W1, H1 = 752, 640; YA = T.TALLADOS['cachorro'][DE]; ANTES = dict(achica=1.0, mete=1.0, sube=0, inclina=0, monta=1.2, punta=(8.0, 15.0), mezcla=.35); COL = ((ELLA, 'antes', 'Ella, antes'), (ELLA, 'ya', 'Ella, corregida'), (EL, 'ya', 'Él')) if DE == 'ella' else ((EL, 'antes', 'Él, antes'), (EL, 'ya', 'Él, corregido'), (ELLA, 'ya', 'Ella'))
def saca(a):
    r, q, g = a; T.TALLADOS['cachorro'][DE] = ANTES if q == 'antes' else YA; t = .3 if r == EL else 2.0; v = Vivo(r); c = Tallado(v, 'cachorro'); z = v.figura('Idle', t, ropa=ROPA, ojos=c, encima=c.encima(0)); M, _ = v.pose('Idle', t); m = M[v.hueso['Cabeza']]; p = m[:3, :3] @ ((v.ojo('D')[0] + v.ojo('I')[0])/2) + m[:3, 3]; h = m[:3, :3] @ np.array([0, 0, 1.]); gi = -np.degrees(np.arctan2(h[0], h[2])) - g; an = np.radians(gi); x, y = p[0]*np.cos(an) + p[2]*np.sin(an), p[1]
    sol = (6.4, 9.8, -52); fo = E.cerro_('cerro_prado', PR, sol); d = F.dire(0, 2); mi = (x*(.55 if g > 60 else 1), y + .015, 0); ojo = np.array(mi) + d*4.2
    F.foto([(fo, 0), (F.pon(z, gi), 1)], dict(giro=0, alt=2, dist=4.2, mira=mi, fov=6.6), round(W1*K), round(H1*K), E.luces(clave=-36, el=44, az_sol=170, bajo=.42), fondo=E.cielo(sol=np.array(sol) - ojo), abre=2.2, centro=(0, 1.0, 0), radio=2.8, niebla=E.NIEBLA, glow=.45, satura=1.10, contraste=1.06, S=3600).save(os.path.join(F.TMP, 'S', f'ella_{r}_{q}_{g}.png'))
if __name__ == '__main__':
    sp = iu.spec_from_file_location('lamina_ella_', os.path.join(HER, 'maine_coon_hembra_boceto', 'lamina.py')); sys.argv = ['lamina.py', '.', 'nada']; L = iu.module_from_spec(sp); sp.loader.exec_module(L); E.cerro_('cerro_prado', PR, (6.4, 9.8, -52)); G = (0, 38, 84)
    with ProcessPoolExecutor(4) as ex: list(ex.map(saca, [(r, q, g) for g in G for r, q, _ in COL]))
    W, M, S = 2400, 48, 24; o = Image.new('RGB', (W, 4000), L.NOCHE); y = M + 10
    for i, (_, _, t) in enumerate(COL): L.titulo(o, (M + W1//2 + i*(W1 + S), y + 56), t, L.F(80), g=6, sombra=10)
    y += 136
    for g in G:
        for i, (r, q, _) in enumerate(COL): L.caja(o, Image.open(os.path.join(F.TMP, 'S', f'ella_{r}_{q}_{g}.png')), M + i*(W1 + S), y, W1, H1)
        y += H1 + S
    o = o.crop((0, 0, W, y + M - 24)); o.save(SAL, quality=92); print(o.size)
