"""La pelea en el ring, para la lámina de ataques y el video: pone a Nin y al retador donde van y agrega lo que deja cada golpe: chispas, paja, polvo, piedras, brasas y la luz del golpe.

Todo es función del segundo (nada se acumula), así que cualquier cuadro se puede dibujar solo.
EVENTOS[clip] = [(segundo, qué, lugar, hacia dónde, fuerza)], en el lugar del mob (mira a +z). Los usan las chispas, el temblor de la cámara (pantera_video.py) y el sonido (pantera_sonido.py).
  golpe: pega con el cuerpo (chispas y paja del muñeco); fuego: estallido de luz; piso: pisotón (piedras y anillo de polvo); cae: alguien cae; pie: gira o frena; ruge: grito que empuja el aire; nota: se enciende un arma.
"""
import math, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import numpy as np
import pantera_luz as L, pantera_selva as S, pantera_ataques as A, pantera_clips as V_
from estudio import hx
G = A.GOLPES
def _caida(z, y=0.0, x=0.0): return (x, y, z)
EVENTOS = dict(
    Uno_dos=[(G['Uno_dos'][0], 'golpe', (.03, 1.34, 1.42), (0, .1, 1), .5), (G['Uno_dos'][1], 'golpe', (-.02, 1.32, 1.52), (-.2, .1, 1), .7), (G['Uno_dos'][2], 'golpe', (0, 1.34, 1.50), (-.8, .2, .6), 1.0)],
    Canillazo=[(.70, 'pie', (-.10, 0, .30), (0, 0, 1), .7), (G['Canillazo'][0], 'golpe', (.05, 1.24, 1.44), (-.8, .25, .6), 1.25)],
    Teep=[(G['Teep'][0], 'golpe', (.03, 1.12, 1.50), (0, .15, 1), 1.1), (G['Teep'][0] + .50, 'cae', (0, 0, 3.7), (0, 0, 1), .9)],
    Rodillazo_volador=[(.64, 'pie', (0, 0, .35), (0, 0, -1), 1.0), (G['Rodillazo_volador'][0], 'golpe', (0, 1.36, 3.50), (0, .35, 1), 1.4), (1.40, 'piso', (0, 0, 3.2), (0, 0, 1), .55), (G['Rodillazo_volador'][0] + .66, 'cae', (0, 0, 5.8), (0, 0, 1), 1.0), (2.10, 'pie', (0, 0, 3.1), (0, 0, 1), .6), (2.54, 'pie', (0, 0, .1), (0, 0, -1), .6)],
    Codo_giratorio=[(.62, 'pie', (0, 0, .15), (1, 0, 0), .6), (G['Codo_giratorio'][0], 'golpe', (0, 1.38, 1.46), (.6, .2, .8), 1.1)],
    Clinch=[(G['Clinch'][0], 'pie', (0, 0, .3), (0, 0, 1), .5)] + [(G['Clinch'][k], 'golpe', (0, 1.00, 1.12), (0, .8, .5), .85 + .1*k) for k in (1, 2, 3)] + [(G['Clinch'][4] + .50, 'cae', (1.55, 0, 2.0), (1, 0, .3), .9)],
    Barrida=[(.84, 'pie', (0, 0, 0), (1, 0, 0), 1.0), (G['Barrida'][0], 'golpe', (0, .20, 1.36), (-1, .3, .2), .8), (G['Barrida'][0] + .44, 'cae', (0, 0, 2.05), (0, 0, 1), 1.0)],
    Contragolpe=[(A.T_TRAMPA, 'zas', (0, 1.2, 1.2), (0, 0, -1), .6), (G['Contragolpe'][0], 'golpe', (.02, 1.34, 1.14), (-.3, .6, .7), 1.3)],
    Rayo_alto=[(.45, 'junta', (0, 1.1, .3), (0, 0, 1), .8), (G['Rayo_alto'][0], 'lanza', (0, 1.26, 1.05), (0, 0, 1), 1.0), (G['Rayo_alto'][1], 'golpe', (0, 1.20, 4.0), (0, .3, 1), 1.3), (G['Rayo_alto'][1] + .55, 'cae', (0, 0, 5.2), (0, 0, 1), .9)],
    Rayo_bajo=[(.50, 'junta', (0, .7, .4), (0, 0, 1), .8), (G['Rayo_bajo'][0], 'lanza', (0, .55, 1.20), (0, 0, 1), 1.0), (G['Rayo_bajo'][0] + .72, 'pie', (0, 0, 4.1), (0, 0, 1), .5)],
    Gancho_de_trueno=[(.84, 'pie', (0, 0, .3), (0, 0, -1), .8), (G['Gancho_de_trueno'][0], 'golpe', (.02, 1.14, 1.24), (0, 1, .35), 1.5), (G['Gancho_de_trueno'][0] + .04, 'trueno', (0, 2.6, .6), (0, 1, 0), 1.4), (1.66, 'piso', (0, 0, .5), (0, 0, 1), .5), (G['Gancho_de_trueno'][0] + .98, 'cae', (0, 0, 2.7), (0, 0, 1), 1.1)],
    Ocho_armas=[(G['Ocho_armas'][0], 'piso', (0, 0, .15), (0, 0, 1), 1.2), (G['Ocho_armas'][1], 'piso', (0, 0, .15), (0, 0, 1), 1.4), (G['Ocho_armas'][1], 'golpe', (.84, .5, 2.0), (.3, 1, .6), 1.0), (G['Ocho_armas'][1] + .70, 'cae', (1.1, 0, 2.9), (.3, 0, 1), .9)],
    Cien_patadas=[(h, 'golpe', (x, y, 1.46), (x*.6, .15, 1), .42 + .03*i) for i, (h, (x, y)) in enumerate(zip(G['Cien_patadas'], A._CP))] + [(3.04, 'pie', (-.10, 0, .30), (0, 0, 1), .7), (G['Cien_patadas'][8], 'golpe', (.05, 1.24, 1.50), (-.8, .3, .7), 1.7), (G['Cien_patadas'][8] + .78, 'cae', (-.7, 0, 4.3), (0, 0, 1), 1.1)],
    Paso_del_rayo=[(1.06, 'trueno', (0, 1.0, 0), (0, 1, 0), .7)] + [(h, 'golpe', q, d, .8 + .08*i) for i, (h, q, d) in enumerate(zip(G['Paso_del_rayo'], ((0, 1.30, 2.72), (.1, 1.30, 3.24), (-.20, 1.24, 2.95), (.28, 1.12, 2.9), (0, .95, 2.75)), ((0, .1, 1), (0, .1, -1), (1, .2, 0), (-1, .15, 0), (0, -.6, .6))))] + [(G['Paso_del_rayo'][4] + .10, 'piso', (0, 0, 2.3), (0, 0, 1), 1.3), (G['Paso_del_rayo'][4] + .10, 'cae', (0, 0, 3.0), (0, 0, 1), 1.0)],
    Wai_khru=[(G['Wai_khru'][0], 'toc', (.05, 1.10, 1.02), (0, .2, 1), .5), (G['Wai_khru'][1], 'ruge', (0, 1.0, 0), (0, 1, 0), .7), (G['Wai_khru'][1], 'piso', (0, 0, 0), (0, 0, 1), .8)],
    Dragon_de_rayo=[(c, 'nota', (0, 1.0, .2), (0, 0, 1), .3 + .05*i) for i, c in enumerate(A.T_CUENTA)] + [(G['Dragon_de_rayo'][8] - .62, 'junta', (.3, 1.0, 0), (0, 0, 1), 1.6), (G['Dragon_de_rayo'][8], 'dragon', (0, 1.10, 1.3), (0, 0, 1), 2.4), (G['Dragon_de_rayo'][8] + 1.45, 'rugido', (0, 7, 8), (0, 0, 1), 1.6), (G['Dragon_de_rayo'][9], 'cae_dragon', (0, 0, A.Z_DR), (0, 1, 0), 2.6)],
    Por_fin=[(0.0, 'golpe', (0, 1.36, .80), (0, .2, -1), .9), (1.16, 'ruge', (0, 1.2, .3), (0, 1, 0), .5)] + [(G['Por_fin'][i], 'golpe', (0, (1.32, 1.34, 1.36, 1.36, 1.02, 1.06, 1.22, 1.26)[i], (.30, .42, .58, .72, .88, 1.04, 1.16, 1.28)[i] + 1.10), ((-.2, .1, 1), (0, .1, 1), (.8, .2, .6), (-.8, .2, .6), (0, .8, .5), (0, .8, .5), (.8, .25, .6), (-.8, .25, .6))[i], .8 + .06*i) for i in range(8)] + [(G['Por_fin'][8], 'golpe', (.02, 1.18, 2.30), (0, 1, .35), 1.7), (G['Por_fin'][8] + .74, 'piso', (0, 0, 1.5), (0, 0, 1), .6), (G['Por_fin'][8] + 1.02, 'cae', (0, 0, 4.1), (0, 0, 1), 1.2)])

# ------------------------------------------------------------------------------ partículas: todo se calcula para el segundo t
_uni = lambda v: np.asarray(v, float)/max(1e-9, float(np.linalg.norm(v)))
def _abanico(az, d, n, abre):
    d = _uni(d); v = az.normal(0, 1, (n, 3)); v /= np.linalg.norm(v, axis=1, keepdims=True); q = d + v*abre; return q/np.linalg.norm(q, axis=1, keepdims=True)
class Monton:
    """Triangulitos sueltos de un cuadro."""
    def __init__(s): s.T, s.C, s.E = [], [], []
    def astilla(s, p, d, l, w, e, lado=None):
        """Una chispa: rombo largo (cuatro caras) en la dirección en que vuela."""
        d = _uni(d); a = _uni(np.cross(d, (0.13, 1, .07))); b = np.cross(d, a); p0, p1, m = p - d*l*.75, p + d*l*.25, p; q = [m + a*w, m + b*w, m - a*w, m - b*w]
        for i in range(4): s.T += [(p0, q[i], q[(i + 1) % 4]), (p1, q[(i + 1) % 4], q[i])]; s.C += [(0, 0, 0)]*2; s.E += [e]*2
    def pedazo(s, p, r, R, c, e=(0, 0, 0)):
        """Una piedrita o una paja: caja de tetraedro doble."""
        P = np.array([(0, r[1], 0), (r[0], 0, r[2]*.5), (-r[0]*.9, .0, r[2]*.6), (0, 0, -r[2]), (0, -r[1], 0)]) @ np.asarray(R).T + p
        for a, b, k, m in ((0, 1, 2, 1.12), (0, 2, 3, .95), (0, 3, 1, .82), (4, 2, 1, .62), (4, 3, 2, .55), (4, 1, 3, .5)): s.T.append((P[a], P[b], P[k])); s.C.append(np.asarray(c, float)*m); s.E.append(e)
    def cosas(s): return L.de_colores((np.array(s.T, float).reshape(-1, 3, 3), np.array(s.C, float).reshape(-1, 3), np.array(s.E, float).reshape(-1, 3))) if s.T else None
def _rot(a): from pantera_formas import giro; return giro(*a)
ORO3 = [(3.2, 2.5, 1.35), (3.0, 1.55, .30), (2.6, .85, .10)]; FUE3 = [(3.0, 1.35, .22), (2.7, .70, .07), (3.2, 2.2, .9), (1.9, .28, .03)]; PAJA = [(.95, .78, .36), (.80, .60, .24), (1.0, .88, .52)]; ROCA = [np.asarray(c, float)*.55 for c in ((.20, .34, .36), (.15, .27, .30), (.28, .42, .42))]
AMB_ = hx('ffb14a')
def _v(p, v, u, g=-9.0, k=2.6): return p + v*(1 - np.exp(-k*u))/k + np.array([0, g*u*u/2, 0])
def evento(t, ev, M, N, LU, sem=0, chispa=1.0):
    """Agrega a M (triángulos), N (nubes) y LU (luces) lo que se ve de un evento en el segundo t."""
    t0, q, p, d, k = ev; u = t - t0; p = np.asarray(p, float); az = np.random.default_rng(int(t0*997) + sem*31 + len(q))
    if u < 0 or u > 2.2: return
    if q in ('golpe', 'toc'):
        n = int((26 if q == 'golpe' else 10)*k*chispa); D = _abanico(az, d, n, .95); V = az.uniform(2.2, 8.5, n)*(.75 + .35*k); W = az.uniform(.16, .50, n)
        for i in range(n):
            if u < W[i]: f = 1 - u/W[i]; x = _v(p, D[i]*V[i], u); y = _v(p, D[i]*V[i], u + .012); M.astilla(x, y - x, max(.03, .040*V[i]*f), .010*f + .003, np.array(ORO3[i % 3])*(.35 + .65*f))
        if q == 'golpe':
            n = int(9*k); D = _abanico(az, np.asarray(d, float) + (0, .5, 0), n, .9)          # paja del muñeco
            for i in range(n):
                W = az.uniform(.7, 1.3)
                if u < W: x = _v(p, D[i]*az.uniform(1.4, 3.6), u, -2.6, 3.0) + np.array([math.sin(9*u + i), 0, math.cos(8*u + 2*i)])*.04*u; x[1] = max(.012, x[1]); M.pedazo(x, (.008, .055, .006), _rot((300*u + 70*i, 210*u + 40*i, 90*i)), PAJA[i % 3])
            for i in range(3): w = .30 + .1*i; u < w and N.append((p + _uni(d)*(.1 + .5*u) + az.normal(0, .09, 3), (.12 + .85*u)*(.8 + .3*k), '#ffe2b0', .42*(1 - u/w)*min(1, k)))
        LU.append(L.farol(p - _uni(d)*.05 + np.array([0, .05, 0]), AMB_*5.5*k*math.exp(-u*15), .10)) if u < .28 else None
    elif q == 'fuego':
        n = int(54*k*chispa); D = _abanico(az, d, n, 1.1); V = az.uniform(1.2, 6.5, n)*(.7 + .3*k); W = az.uniform(.35, 1.25, n)
        for i in range(n):
            if u < W[i]: f = 1 - u/W[i]; g = -2.2 if i % 3 else 1.2; x = _v(p, D[i]*V[i], u, g, 3.2) + np.array([math.sin(6*u + i), 0, math.cos(7*u + i)])*.07*u; y = _v(p, D[i]*V[i], u + .012, g, 3.2) + np.array([math.sin(6*(u + .012) + i), 0, math.cos(7*(u + .012) + i)])*.07*(u + .012); x[1] > .01 and M.astilla(x, y - x, max(.035, .034*V[i]*f), .013*f + .004, np.array(FUE3[i % 4])*(.3 + .7*f))
        for i in range(int(5 + 3*k)): w = .55 + .10*(i % 4); u < w and N.append((p + az.normal(0, .16*k, 3) + np.array([0, .7*u + .05, 0]) + _uni(d)*.5*u, (.18 + .75*u)*(.6 + .5*k), '#ff8a34' if i % 2 and u < .25 else '#3b3038', (.50 if u > .12 else .30)*(1 - u/w)))
        LU.append(L.farol(p + np.array([0, .10, 0]), hx('ff7a2a')*7.0*k*math.exp(-u*5.5), .14)) if u < .75 else None
    elif q in ('piso', 'cae'):
        c = '#7f9a96' if q == 'piso' else '#93a59c'; n = int((16 if q == 'piso' else 9)*k + 4)
        for i in range(n): a = 2*math.pi*(i + az.uniform(0, .6))/n; r = (.22 + 1.5*k*(1 - math.exp(-3.2*u)))*az.uniform(.75, 1.1); w = az.uniform(.75, 1.25); u < w and N.append((p + np.array([math.sin(a)*r, .06 + .28*u*az.uniform(.4, 1.2), math.cos(a)*r]), (.16 + .42*u)*(.6 + .45*k), c, .46*(1 - u/w)*min(1.0, .5 + .5*k)))
        n = int((22 if q == 'piso' else 7)*k); D = _abanico(az, (0, 1, 0), n, .85); V = az.uniform(1.6, 4.6, n)*(.7 + .3*k)
        for i in range(n):
            tv = max(.05, 2*D[i][1]*V[i]/9.0); y = D[i][1]*V[i]*u - 4.5*u*u if u < tv else max(0.0, .30*D[i][1]*V[i]*(u - tv) - 4.5*(u - tv)**2); r = az.uniform(.010, .034)*(1.3 if i < 4 else 1); f = 1 - max(0.0, (u - 1.5)/.6)
            if f > .05: x = p + np.array([D[i][0]*V[i]*min(u, tv + .12), y + r*.6, D[i][2]*V[i]*min(u, tv + .12)]); w = min(u, tv + .12); M.pedazo(x, (r*f, r*.8*f, r*f), _rot((500*w + 70*i, 260*w, 90*i)), ROCA[i % 3])
        if q == 'cae':
            for i in range(int(7*k)): w = az.uniform(.8, 1.4); D1 = _abanico(az, (0, 1, 0), 1, 1.0)[0]; x = _v(p + np.array([0, .1, 0]), D1*az.uniform(1.2, 2.8), u, -3.0, 3.0); x[1] = max(.012, x[1]); u < w and M.pedazo(x, (.008, .055, .006), _rot((260*u + 70*i, 190*u, 90*i)), PAJA[i % 3])
    elif q == 'pie':
        for i in range(7): a = 2*math.pi*(i + az.uniform(0, .8))/7; r = .10 + .55*k*(1 - math.exp(-4*u))*az.uniform(.6, 1.1); w = az.uniform(.5, .85); u < w and N.append((p + _uni(d)*.45*k*(1 - math.exp(-4*u)) + np.array([math.sin(a)*r, .05 + .20*u, math.cos(a)*r]), (.10 + .30*u)*(.7 + .4*k), '#7f9a96', .36*(1 - u/w)*min(1.0, k + .2)))
    elif q == 'ruge':
        dd = _uni(d); alto = abs(dd[1]) > .7
        for i in range(int(12*k + 4)): a = 2*math.pi*i/int(12*k + 4); w = az.uniform(.5, .95); b = np.array([math.sin(a), 0, math.cos(a)]); r = (.35 + 2.3*k*(1 - math.exp(-3*u)))*az.uniform(.7, 1.1); u < w and N.append((np.array([p[0], .10 + .22*u, 0 if alto else p[2]*.35]) + b*r*np.array([.8, 0, 1.0]), (.18 + .45*u)*(.7 + .25*k), '#8aa09a', .34*(1 - u/w)))
        LU.append(L.farol(p + dd*.2, hx('ff8a2c')*5.0*k*math.exp(-u*4), .16)) if u < .9 else None
    elif q == 'nota': LU.append(L.farol(p, AMB_*(2.2 + 3*k)*math.exp(-u*7), .14)) if u < .5 else None
def pavesas(t, n=46, sem=3, lo=(-3.2, .1, -3.0), hi=(3.2, 3.6, 2.2), ojo=None):
    """Chispas de los faroles que suben despacio y unas hojas secas: el aire de la noche. ojo: dónde está la cámara (cerca de ella no pasa nada, que taparía)."""
    az = np.random.default_rng(sem); M = Monton(); lo, hi = np.asarray(lo, float), np.asarray(hi, float)
    for i in range(n):
        p = az.uniform(lo, hi); v = az.uniform(.10, .34); f = az.uniform(0, 7); h = i % 6 == 0; y = lo[1] + (p[1] - lo[1] + (v if not h else -v*.8)*t) % (hi[1] - lo[1]); x = np.array([p[0] + .18*math.sin(.9*t + f), y, p[2] + .14*math.cos(.7*t + 2*f)]); k = min(1, (y - lo[1])/.3, (hi[1] - y)/.5)*(.6 + .4*math.sin(5*t + f)); k *= 1.0 if ojo is None else min(1.0, max(0.0, (float(np.linalg.norm(x - np.asarray(ojo, float))) - (2.6 if h else 1.4))/.5))
        if h and k > .3: M.pedazo(x, (.022, .004, .040), _rot((50*t*v + 60*i, 90*t*v, 40*math.sin(2*t + f))), ((.13, .16, .05), (.22, .10, .03), (.10, .18, .08))[i % 3])
        elif not h and k > .05: M.astilla(x, (.2*math.sin(t + f), 1, .1), .030, .0085, np.array(FUE3[i % 3])*.55*k)
    return M.cosas()

# ------------------------------------------------------------------------------ poner a los dos en el ring
def donde(x=0.0, z=0.0, gira=0.0):
    """Dónde está parado Nin y hacia dónde mira (90 = hacia la derecha de la cámara de frente)."""
    a = math.radians(gira); W = np.eye(4); W[:3, :3] = [[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]; W[:3, 3] = (x, 0, z); return W
def lleva(W, p): return W[:3, :3] @ np.asarray(p, float) + W[:3, 3]
def mueve(q, W): R = W[:3, :3].T.astype(np.float32); d = W[:3, 3].astype(np.float32); o = L.Cosas(q.T @ R + d, q.C, q.E, q.M, q.nombres); o.Tp = None if q.Tp is None else q.Tp @ R + d; return o
def mundo(e, clip, t, W): return {i: W @ m for i, m in e.pose(clip, t).items()}
_LZ = dict(FxRugido=(hx('ff8a2c')*8.5, .26, (0, 0, .5)), FxLuna=(AMB_*.95, .16, (0, 0, 0)), FxLlama=(hx('ff7a2a')*1.5, .10, (0, .45, 0)), FxMaestro=(hx('ffa03a')*1.5, .22, (0, 1.05, 0)), FxFarol=(hx('ff9a45')*1.7, .14, (0, .45, 0)), FxGolpe=(AMB_*3.2, .08, (0, 0, 0)), FxFarolN=(hx('ff9a45')*2.2, .16, (0, .45, 0)), FxBicho=(hx('c8ff6a')*.16, .03, (0, 0, 0)))
def luces_de(e, M):
    """La luz que echan sus efectos encendidos, para que alumbren de verdad el ring y a los dos."""
    o = []; LZ = [0, np.zeros(3)]
    for i, q in enumerate(e.nodos):
        n = q['name']
        if n[:2] != 'Fx' or i not in M: continue
        m = M[i]; s = float(np.linalg.norm(m[:3, :3], axis=0).max())
        if s < .02: continue
        b = n.rstrip('0123456789')
        if b == 'FxLanza': LZ[0] += s; LZ[1] += m[:3, 3]; continue
        if b in _LZ: c, r, d = _LZ[b]; o.append(L.farol(m[:3, :3] @ np.asarray(d, float) + m[:3, 3], c*min(s, 1.6)*(1.0 if b != 'FxRugido' else min(1.6, .6 + s)), r*min(1.0, s + .2)))
    if LZ[0]: o.append(L.farol(LZ[1]/max(1, round(LZ[0]/3.0)) *0 + np.array([M[next(i for i, q in enumerate(e.nodos) if q['name'] == 'Cadera')][0, 3], .55, M[next(i for i, q in enumerate(e.nodos) if q['name'] == 'Cadera')][2, 3]]), AMB_*.16*LZ[0], .30))
    return o
def arma(e, g, clip, t, W, antes=None, rival=True, chispa=1.0, eventos=None, sucio=True):
    """Todo lo de un cuadro de pelea: (cosas, marcas del piso, luces, nubes, posturas del rival). antes: el segundo del cuadro anterior, para filmar."""
    M = mundo(e, clip, t, W); K = [L.de_modelo(e, M, antes=None if antes is None else mundo(e, clip, antes, W))]; RI = []; Mo, N, LU = Monton(), [], []
    if rival and clip in A.RIVAL:
        RI = A.RIVAL[clip](t); RA = A.RIVAL[clip](antes) if antes is not None else [None]*len(RI); K += [mueve(g.cosas(p, a), W) for p, a in zip(RI, RA)]
    for ev in (EVENTOS.get(clip, ()) if eventos is None else eventos): evento(t, ev, Mo, N, LU, chispa=chispa)
    for p in RI:          # si quedó chamuscado, humea
        ti = float(np.mean(p['tinte']))
        if ti < .8:
            for i in range(7): f = (t*1.3 + i/7) % 1; c = np.asarray(p['lugar'], float) + np.array([.10*math.sin(5*i + 2*t), .55 + 1.0*f, .10*math.cos(4*i)]); N.append((c, .10 + .26*f, '#3a3440', .42*(1 - f)*min(1, f*5)*(1 - ti)*1.5))
    q = Mo.cosas(); K += [mueve(q, W)] if q is not None else []; N = [(lleva(W, c), r, co, al) for c, r, co, al in N]; LU = [(l[0], *lleva(W, l[1:4]), *l[4:]) for l in LU] + luces_de(e, M)
    return K, _marcas(clip, t, W), LU, N, RI
def _marcas(clip, t, W):
    a = math.atan2(W[0, 2], W[2, 2]); o = []
    for m in A.piso_en(clip, t):
        m = list(m); p = lleva(W, (m[1], 0, m[2])); m[1], m[2] = p[0], p[2]
        if m[0] == 2: m[3] = m[3] + a
        elif m[0] in (1, 4): d = W[:3, :3] @ np.array([m[3], 0, m[4]]); m[3], m[4] = d[0], d[2]
        o.append(tuple(m))
    return o
def corona_en_poste(e, clip):
    """El mongkhon colgado del poste, sacado de una animación donde ya está ahí (Te_vio, al final). Solo sus piezas duras: las blandas son de todo el cuerpo."""
    M = e.pose(clip, e.anims[clip][1]); rig, _ = L._partes(e); X = []
    for i, P, c, em, me in rig:
        if e.nodos[i]['name'].startswith('Mongkhon'): m = M[i]; X.append((P @ m[:3, :3].T.astype(np.float32) + m[:3, 3].astype(np.float32), c*2.0, em, me))
    return L.Cosas(*(np.concatenate(q) for q in zip(*X)), [m.get('name', f'm{i}') for i, m in enumerate(e.j['materials'])])
def abre_ring(q, lado=0):
    """El ring sin el poste ni las cuerdas de un costado (1 derecha, -1 izquierda), para que no tapen la pelea."""
    if not lado: return q
    c = q.T.mean(1); x, y, z = c[:, 0]*lado, c[:, 1], c[:, 2]; fuera = ((np.abs(x - S.LADO) < .24) & (y > .30) & (z > S.CZ - S.LADO + .30)) | (np.hypot(x - S.LADO, z - (S.CZ + S.LADO)) < .62) & (y > .012); k = ~fuera; return L.Cosas(q.T[k], q.C[k], q.E[k], q.M[k], q.nombres)
