"""El ring de La Picazón: la misma isla del Pantano Pulga (caracol_pantano.py), con cuatro tocones de poste, lianas de cuerdas y sus letreros.

Es escenario de los videos: ningún ataque usa el ring. `Pantano()` arma los adornos una sola vez; el resto se usa igual que el del Caracol.
"""
import math, os, sys, tempfile
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from prismas import *
import caracol_pantano as CP
from caracol_pantano import lej, _suelo, _tabla_letras, anochecer, CENTRO, X, Y, Z, TAU
import piloto_campo as PC
import pulga_formas          # agrega las letras que faltaban
XR, Z0, Z1 = 2.80, -1.75, 5.35          # el cuadrilátero
def poste(m, n):
    """Tocón con sus tres amarras, cada una de un color de la máscara."""
    _suelo(m, n); t0, t1, t2 = lej('#6a5a4a', .10), lej('#54473b', .08), lej('#a98f6c', .10); S_ = [(0, .30, .10), (.06, .235, .07), (.20, .165, .03), (.55, .135, .01), (.95, .130, 0), (1.22, .140, 0), (1.25, .120, 0)]
    m.loft([np.array([V(math.sin(a), 0, math.cos(a))*(r + d*math.cos(5*a)) + Y*y for a in (TAU*k/15 for k in range(15))]) for y, r, d in S_], lambda u, k, c, nn: (t0, t1)[k % 2] if u < .93 else t2, jit=.06); m.gema(Y*1.25, Y, .105, .012, t2, 'Pelo', n=13); mu = lej('#74894b', .08); [m.loft([ovalo(V(math.sin(a)*.10, 1.245 + h, math.cos(a)*.10), X, Z, .07*f, .06*f, n=8, p=2.2) for h, f in ((0, 1), (.02, .6))], mu, jit=.10) for a in (.6, 2.4, 4.6)]
    for y, c in ((.42, '#dd2478'), (.74, '#f3a81f'), (1.06, '#2f57dd')): q = lej(c, .12); m.loft([ovalo(V(0, y + h, 0), X, Z, r, r, n=12, p=2.6) for h, r in ((-.062, .150), (-.058, .172), (.058, .172), (.062, .150))], q, jit=.06)
def _cuerdas(m, n, largo, eje):
    """Tres lianas trenzadas entre dos postes, con hojitas y alguna barba de viejo."""
    _suelo(m, n); r = np.random.default_rng(int(largo*100)); V_ = [lej(c, .12) for c in ('#5e7a3a', '#48642f', '#7b9446')]; L = [lej(c, .10) for c in ('#8aa04e', '#64824f')]
    for y in (.42, .74, 1.06):
        f = lambda u, y=y: eje*(largo*(u - .5)) + Y*(y - .10*math.sin(math.pi*u) + .010*math.sin(u*31 + y*9))
        for s in (0, math.pi): P = []; [P.append(f(u) + (Y*math.cos(u*46 + s) + np.cross(eje, Y)*math.sin(u*46 + s))*.013) for u in np.linspace(0, 1, 46)]; m.tubo(P, [.0155]*46, V_[0 if s else 1], n=5, jit=.08)
        for k in range(13): u = r.uniform(.04, .96); g = r.uniform(0, TAU); d = uni(V(math.cos(g), r.uniform(-.6, .3), math.sin(g))); m.mechon(f(u), d, r.uniform(.07, .13), .030, .008, L[k % 2], V_[2], arriba=Y, dobla=V(0, -.4, 0), perfil=((0, .3), (.4, 1), (1, .05)))
    for k in range(4): u = r.uniform(.1, .9); m.mechon(eje*(largo*(u - .5)) + Y*(.42 - .10*math.sin(math.pi*u)), -Y, r.uniform(.14, .30), .040, .014, lej('#95a684', .10), lej('#b9c6a4', .10), arriba=np.cross(eje, Y), perfil=((0, .7), (.3, 1), (1, .05)))
def cuerdas_x(m, n): _cuerdas(m, n, 2*XR - .26, X)
def cuerdas_z(m, n): _cuerdas(m, n, Z1 - Z0 - .26, Z)
TA, TI_ = lej('#d8bd8c', .06), lej('#2c1622', .04)
def letrero_lucha(m, n): _tabla_letras(m, n, ('HOY LUCHA', 'LA PICAZÓN'), TA, lej('#1e389f', .04), 1.22, .130, -3)
def letrero_peine(m, n): _tabla_letras(m, n, ('PROHIBIDO', 'EL PEINE'), TA, TI_, 1.10, .125, 3)
def letrero_dos(m, n): _tabla_letras(m, n, ('NUNCA', 'HASTA 3'), TA, lej('#8c1152', .04), .98, .135, 2)
def letrero_relevo(m, n): _tabla_letras(m, n, ('¿Y EL', 'RELEVO?'), lej('#f4b9c8', .06), lej('#c2305e', .04), .92, .130, -7)
CAMBIA = dict(letrero_silencio='letrero_lucha', letrero_hola='letrero_relevo', letrero_no='letrero_peine', letrero_shhh='letrero_dos')
LUGARES = [(CAMBIA.get(q, q), x, z, g, e) for q, x, z, g, e in CP.LUGARES if q != 'carril']
LUGARES = [(q, *((x*1.12, z) if q.startswith(('letrero', 'farol')) and abs(x) > 2.3 else (x, z)), g, e) for q, x, z, g, e in LUGARES]
LUGARES += [('poste', s*XR, z, 0, 1.0) for s in (1, -1) for z in (Z0, Z1)] + [('cuerdas_x', 0, z, 0, 1.0) for z in (Z0, Z1)] + [('cuerdas_z', s*XR, (Z0 + Z1)/2, 0, 1.0) for s in (1, -1)]
CON_AZAR = CP.CON_AZAR; SOLO_SI = (); ANCHOS = dict(CP.ANCHOS, letrero_lucha=.7, letrero_peine=.7, letrero_dos=.6, letrero_relevo=.6, poste=.35, cuerdas_x=3.0, cuerdas_z=3.7)
def _arma(a):
    q, v, f_ = a
    if q not in ('poste', 'cuerdas_x', 'cuerdas_z', *CAMBIA.values()): return CP._arma(a)
    m = Modelo('Pantano', 5 + v); m.material('Pelo', (.5, .5, .5), rug=.95); m.material('Tinta', (.5, .5, .5), rug=.8); m.material('Fatuo', (.02, .08, .07), emis=(.14, .95, .72), fuerza=1.3, rug=.6); globals()[q](m, 'A'); m.hornear_luz(dist=.35, dirs=40, minimo=.45, gama=.85, tinte=(.95, 1.0, 1.0), sin_mats=('Fatuo',)); m.escribir(f'{f_}.{os.getpid()}'); os.replace(f'{f_}.{os.getpid()}', f_)
class Pantano(CP.Pantano):
    def __init__(s, carpeta=None):
        carpeta = carpeta or os.path.join(tempfile.gettempdir(), 'pulga_pantano'); os.makedirs(carpeta, exist_ok=True); s.P = []; hechos = {}; sello = int(os.path.getmtime(os.path.abspath(__file__))) + int(os.path.getmtime(CP.__file__)); faltan = {}
        for i, (q, x, z, g, e) in enumerate([('terreno', 0, 0, 0, 1), ('pasto', 0, 0, 0, 1)] + LUGARES):
            v = i % 3 if q in CON_AZAR else 0; f_ = hechos.setdefault((q, v), os.path.join(carpeta, f'{q}_{v}_{sello}.glb'))
            if not os.path.exists(f_): faltan[(q, v)] = (q, v, f_)
            h = math.radians(g); R = np.eye(4); R[:3, :3] = np.array([[math.cos(h), 0, math.sin(h)], [0, 1, 0], [-math.sin(h), 0, math.cos(h)]])*e; R[:3, 3] = (x, 0, z); s.P.append((f_, R, q))
        if faltan:
            import multiprocessing as mp
            if mp.current_process().daemon: [_arma(a) for a in faltan.values()]
            else:
                with mp.get_context('fork').Pool(2) as p: p.map(_arma, list(faltan.values()), 1)
        s.esc, s.escenas = {}, {}
