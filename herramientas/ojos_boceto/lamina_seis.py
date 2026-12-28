"""lamina_seis.py salida.jpg [escala]: todos los modelos de ojos de los gatos juntos, cada uno en él y en ella, de frente y de perfil, con la misma luz. Sin Godot."""
import importlib.util as iu, os, sys
os.environ.setdefault('OMP_NUM_THREADS', '1'); AQUI = os.path.dirname(os.path.abspath(__file__)); HER = os.path.join(AQUI, '..'); sys.path[:0] = [AQUI, HER, os.path.join(HER, 'maine_coon_hembra_boceto')]
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image
SAL, K = sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 1.0; sys.argv = ['x', '.']
import foto as F, escena as E
from tomas import PR
from vivo_glb import *
import ojos_tallados as T
EL, ELLA = 'gato_maine_coon', 'gato_maine_coon_hembra'; ROPA = ('armadura_0', 'pantalones_0', 'zapatos_0'); LISTA = (None, 'cachorro', 'gota', 'luna', 'eclipse', 'canica'); W1, H1 = 562, 440
def saca(a):
    r, n, g = a; t = .3 if r == EL else 2.0; v = Vivo(r); c = Tallado(v, n) if n else None; z = v.figura('Idle', t, ropa=ROPA, ojos=c, encima=c.encima(0) if c else None); M, _ = v.pose('Idle', t); m = M[v.hueso['Cabeza']]; p = m[:3, :3] @ ((v.ojo('D')[0] + v.ojo('I')[0])/2) + m[:3, 3]; h = m[:3, :3] @ np.array([0, 0, 1.]); gi = -np.degrees(np.arctan2(h[0], h[2])) - g; an = np.radians(gi); x, y = p[0]*np.cos(an) + p[2]*np.sin(an), p[1]
    sol = (6.4, 9.8, -52); mi = (x*(.86 if g > 60 else 1), y + .015, 0); ojo = np.array(mi) + F.dire(0, 2)*4.2
    F.foto([(E.cerro_('cerro_prado', PR, sol), 0), (F.pon(z, gi), 1)], dict(giro=0, alt=2, dist=4.2, mira=mi, fov=5.7), round(W1*K*1.5), round(H1*K*1.5), E.luces(clave=-36, el=44, az_sol=170, bajo=.42), fondo=E.cielo(sol=np.array(sol) - ojo), abre=2.2, centro=(0, 1.0, 0), radio=2.8, niebla=E.NIEBLA, glow=.45, satura=1.10, contraste=1.06, S=3600).save(os.path.join(F.TMP, 'S', f'seis_{r}_{n}_{g}.png'))
if __name__ == '__main__':
    sp = iu.spec_from_file_location('lamina_ella', os.path.join(HER, 'maine_coon_hembra_boceto', 'lamina.py')); sys.argv = ['lamina.py', '.', 'nada']; L = iu.module_from_spec(sp); sp.loader.exec_module(L); E.cerro_('cerro_prado', PR, (6.4, 9.8, -52))
    with ProcessPoolExecutor(4) as ex: list(ex.map(saca, [(r, n, g) for n in LISTA for r in (EL, ELLA) for g in (0, 84)]))
    W, M, S = 2400, 48, 14; B = 2*W1 + S; o = Image.new('RGB', (W, 5000), L.NOCHE); alto = 130 + 2*(H1 + S) + 34; y0 = M
    for i, n in enumerate(LISTA):
        x, y = M + (i % 2)*(W - 2*M - B), y0 + (i//2)*alto; L.titulo(o, (x + B//2, y + 58), T.TALLADOS[n]['n'] if n else 'Los de siempre', L.F(84), g=6, sombra=10)
        for j, r in enumerate((EL, ELLA)):
            for k, g in enumerate((0, 84)): L.caja(o, Image.open(os.path.join(F.TMP, 'S', f'seis_{r}_{n}_{g}.png')).resize((W1, H1), Image.LANCZOS), x + k*(W1 + S), y + 130 + j*(H1 + S), W1, H1)
    o = o.crop((0, 0, W, y0 + (len(LISTA) + 1)//2*alto + 6)); o.save(SAL, quality=92); print(o.size)
