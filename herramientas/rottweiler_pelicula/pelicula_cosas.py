"""pelicula_cosas.py: lo que se mueve en la fragua mientras se filma al Rottweiler: las llamas del horno, las pavesas, la paja, las astillas y el muñeco de práctica.

  llamas(t)            las del horno, vivas
  pavesas(t)           las chispas que suben con el calor
  copos(t)             la nieve de la última escena
  Muneco               un saco con orejas de gato, clavado a un poste: recibe, se tambalea, pierde pedazos y vuelve a su sitio
Todo depende solo del segundo: un cuadro se puede dibujar suelto.
"""
import math, os, random, sys
import numpy as np
AQUI = os.path.dirname(os.path.realpath(__file__)); HERR = os.environ.get('HERR', os.path.dirname(AQUI)); [sys.path.insert(0, q) for q in (os.path.join(HERR, 'rottweiler_boceto'), HERR)]
import pantera_luz as L
import fragua as FR, rottweiler_ropa as R
from rottweiler import V, X, Y, Z, uni, mz, c_, Modelo, suave, bola, ovalo, marco
f32 = np.float32
def lote(T, C=None, E=None, mat='Base', Tp=None):
    """Un montón de triángulos ya calculados."""
    T = np.asarray(T, f32).reshape(-1, 3, 3); n = len(T); q = L.Cosas(T, np.broadcast_to(np.asarray((0, 0, 0) if C is None else C, f32), (n, 3)).copy(), np.broadcast_to(np.asarray((0, 0, 0) if E is None else E, f32), (n, 3)).copy(), np.zeros(n, np.int32), [mat]); q.Tp = None if Tp is None else np.asarray(Tp, f32).reshape(-1, 3, 3); return q
def mueve(c, M, k=1.0, d=(0, 0, 0)):
    """Gira, agranda y corre un montón, y también donde estaba en el cuadro anterior."""
    M = np.asarray(M, f32); d = np.asarray(d, f32); f = lambda T: (T*k) @ M.T + d; q = L.Cosas(f(c.T), c.C, c.E, c.M, c.nombres); q.Tp = None if c.Tp is None else f(c.Tp); return q
def ry(g): a = math.radians(g); return np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
def rx(g): a = math.radians(g); return np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
def rz(g): a = math.radians(g); return np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])

# ------------------------------------------------------------------------------ el fuego del horno
LLA = [np.array(e)*f for e, f in (((1.0, .20, .02), 1.2), ((1.0, .46, .06), 1.6), ((1.0, .80, .36), 2.1))]
_LL = None
def _siembra(n=30):
    az = random.Random(20); P, D, L_, W_, F_, V_ = [], [], [], [], [], []
    for i in range(n):
        x = (i/(n - 1)*2 - 1)*1.06 + az.uniform(-.05, .05); z = az.uniform(-3.25, -2.80); s = math.sqrt(max(0, FR.RI**2 - x*x)); P.append(V(x, FR.CEN[1] - s + .22, z)); D.append(uni(V(-x*.32 + az.uniform(-.1, .1), 1, .06))); L_.append((1.05 + 1.15*(1 - (x/1.10)**2))*az.uniform(.70, 1.20)); W_.append(.185*az.uniform(.8, 1.35)); F_.append(az.uniform(0, 6.28)); V_.append(az.uniform(.85, 1.25))
    return [np.array(q) for q in (P, D, L_, W_, F_, V_)]
def llamas(t, fuerza=1.0):
    """Lenguas de tres pieles que suben, se tuercen y se cortan arriba."""
    global _LL
    if _LL is None: _LL = _siembra()
    P, D, Lr, Wr, F, Ve = _LL; n = len(P); U = np.linspace(0, 1, 9); Q = np.linspace(0, 2*np.pi, 6)[:-1]; T, E = [], []
    S = np.cross(D, [0, 0, 1.0]); S /= np.linalg.norm(S, axis=1, keepdims=True); N = np.cross(S, D); w = 7.2*Ve
    for c in range(3):
        LL = Lr*(1, .74, .46)[c]*fuerza*(1 + .16*np.sin(w*.62*t + F*1.3) + .10*np.sin(w*1.37*t + 2.1*F)); ww = Wr*(1, .66, .36)[c]*(1 + .08*np.sin(w*t + F))
        a = U[None]*5.2 + F[:, None] + c*.5 - (w*t)[:, None]; b = U[None]*4.1 + F[:, None]*1.7 - (w*.83*t)[:, None]; me = (Lr*.12)[:, None]*U[None]*(1 - .15*U[None])
        ce = P[:, None] + D[:, None]*(LL[:, None]*U[None])[..., None] + S[:, None]*(np.sin(a)*me)[..., None] + N[:, None]*(np.cos(b)*me*.7)[..., None]
        r = ww[:, None]*(.55 + .75*np.sin(np.pi*np.minimum(1, U[None]*1.25 + .12)))*(1 - U[None])**.55 + .0008
        q = Q + c; an = ce[:, :, None] + (S[:, None, None]*np.cos(q)[None, None, :, None] + N[:, None, None]*np.sin(q)[None, None, :, None])*r[:, :, None, None]
        A, B = an[:, :-1], an[:, 1:]; A2, B2 = np.roll(A, -1, 2), np.roll(B, -1, 2); T.append(np.stack([np.stack([A, A2, B2], -2), np.stack([A, B2, B], -2)], 3).reshape(-1, 3, 3)); E.append(np.tile(LLA[c], (len(T[-1]), 1)))
    return lote(np.concatenate(T), None, np.concatenate(E), 'Llama')

# ------------------------------------------------------------------------------ chispas, paja, piedras y nieve
_OC = np.array([(1, 0, 0), (0, 0, 1), (-1, 0, 0), (0, 0, -1)], float)
def rombos(P, D, l, w, E):
    """Chispas largas: P centro, D hacia dónde vuelan, l largo, w ancho, E luz propia."""
    P, D = np.asarray(P, float).reshape(-1, 3), np.asarray(D, float).reshape(-1, 3)
    if not len(P): return None
    D = D/np.maximum(1e-9, np.linalg.norm(D, axis=1, keepdims=True)); a = np.cross(D, (.13, 1, .07)); a /= np.maximum(1e-9, np.linalg.norm(a, axis=1, keepdims=True)); b = np.cross(D, a); l, w = np.broadcast_to(l, (len(P),))[:, None], np.broadcast_to(w, (len(P),))[:, None]
    p0, p1 = P - D*l*.75, P + D*l*.25; q = [P + a*w, P + b*w, P - a*w, P - b*w]; T = np.stack([np.stack(z, 1) for i in range(4) for z in ((p0, q[i], q[(i + 1) % 4]), (p1, q[(i + 1) % 4], q[i]))], 1); return lote(T, None, np.repeat(np.broadcast_to(np.asarray(E, float), (len(P), 3)), 8, 0), 'Llama')
def pedazos(P, G, r, C, mat='Tela', E=None):
    """Pajas, astillas y piedras: P centro, G giro en grados (n, 3), r medio tamaño (n, 3), C color."""
    P = np.asarray(P, float).reshape(-1, 3)
    if not len(P): return None
    G = np.radians(np.asarray(G, float).reshape(-1, 3)); r = np.broadcast_to(np.asarray(r, float), P.shape); B = np.array([(0, 1, 0), (1, 0, .5), (-.9, 0, .6), (0, 0, -1), (0, -1, 0)])[None]*r[:, None]; cx, sx, cy, sy, cz, sz = np.cos(G[:, 0]), np.sin(G[:, 0]), np.cos(G[:, 1]), np.sin(G[:, 1]), np.cos(G[:, 2]), np.sin(G[:, 2])
    x, y, z = B[..., 0], B[..., 1], B[..., 2]; y, z = y*cx[:, None] - z*sx[:, None], y*sx[:, None] + z*cx[:, None]; x, z = x*cy[:, None] + z*sy[:, None], -x*sy[:, None] + z*cy[:, None]; x, y = x*cz[:, None] - y*sz[:, None], x*sz[:, None] + y*cz[:, None]; B = np.stack([x, y, z], -1) + P[:, None]; F_ = [(0, 1, 2), (0, 2, 3), (0, 3, 1), (4, 2, 1), (4, 3, 2), (4, 1, 3)]
    T = np.stack([B[:, list(f)] for f in F_], 1); K = np.array([1.12, .95, .82, .62, .55, .5]); C = np.broadcast_to(np.asarray(C, float), P.shape); return lote(T, (C[:, None]*K[None, :, None]).reshape(-1, 3), None if E is None else np.repeat(np.broadcast_to(E, P.shape), 6, 0), mat)
BR = [np.array(e)*f for e, f in FR.H.BRASAS]
def pavesas(t, n=120, sem=6, k=1.0, x=(-2.6, 2.6), y=(.05, 4.0), z=(-2.0, 1.9), ojo=None):
    az = np.random.default_rng(sem); p = np.stack([az.uniform(*x, n), az.uniform(*y, n), az.uniform(*z, n)], 1); v = az.uniform(.22, .85, n); f = az.uniform(0, 7, n); H_ = y[1] - y[0]; yy = y[0] + (p[:, 1] - y[0] + v*t) % H_; P = np.stack([p[:, 0] + .16*np.sin(1.3*t + f + yy*1.1), yy, p[:, 2] + .12*np.cos(1.1*t + 2*f)], 1); D = np.stack([.21*np.cos(1.3*t + f + yy*1.1), v, -.13*np.sin(1.1*t + 2*f)], 1); a = np.minimum(1, np.minimum((yy - y[0])/.3, (y[1] - yy)/.8))*(.65 + .35*np.sin(6*t + f))*k
    if ojo is not None: a = a*np.clip((np.linalg.norm(P - np.asarray(ojo, float), axis=1) - 1.5)/.6, 0, 1)                # cerca de la cámara, nada: taparía
    q = a > .06; ta = az.choice([.0045, .006, .006, .008], n); return rombos(P[q], D[q], (.05*(.6 + v))[q]*a[q]**.5, ta[q], np.array([BR[i] for i in az.choice([3, 4, 4, 5, 6], n)])[q]*a[q][:, None])
def copos(t, n=520, sem=2, PX=.95, ojo=None):
    """La nieve que cae despacio. Cerca de él no cae: se derrite antes."""
    az = np.random.default_rng(sem); H_ = 4.4; x, y, z = az.uniform(-5.6, 5.6, n), az.uniform(0, H_, n), az.uniform(-.1, 4.4, n); v = az.uniform(.34, .62, n); f = az.uniform(0, 7, n); yy = (y - v*t) % H_; P = np.stack([x + .14*np.sin(.9*t + f) - .10*(H_ - yy), yy, z + .10*np.cos(.8*t + 2*f)], 1); d = np.hypot(P[:, 0] - PX, P[:, 2] - .3); q = ~((d < 1.25) & (yy < 2.5))
    if ojo is not None: q &= np.linalg.norm(P - np.asarray(ojo, float), axis=1) > 1.9
    r = az.choice([.007, .009, .012, .016], n)[q]; c = pedazos(P[q], np.stack([40*t + 50*f, 30*t*v, 20*f], 1)[q], r[:, None]*np.ones(3), (.9, .9, .9), 'Nieve', (.20, .23, .30)); return c
def tiro(t, t0, p, d, n, v=(1.6, 5.0), abre=.8, sem=0, g=9.0, roce=2.0, piso=.015):
    """Dónde va cada pedazo de los que saltaron en t0: (cuáles, lugar, velocidad, cuánto lleva)."""
    az = np.random.default_rng(int(t0*997) + sem*31 + 5); D = uni(np.asarray(d, float)) + az.normal(0, .55, (n, 3))*abre; D /= np.linalg.norm(D, axis=1, keepdims=True); W = D*az.uniform(*v, n)[:, None]; u = t - t0; P = np.asarray(p, float) + W*(1 - math.exp(-roce*u))/roce + np.array([0, -.5*g*u*u, 0]); P[:, 1] = np.maximum(piso, P[:, 1]); return P, W*math.exp(-roce*u) + np.array([0, -g*u, 0]), u, az
PAJ = np.array([(.95, .74, .34), (.78, .56, .22), (1.0, .86, .50), (.62, .42, .18)])*.85
def paja(t, t0, p, d, n=16, k=1.0, sem=0):
    if not t0 < t < t0 + 1.6: return None
    P, W, u, az = tiro(t, t0, p, d, n, (1.2, 4.2*k), .95, sem, 5.5, 3.4); s = max(0.0, 1 - max(0, u - 1.1)/.5); f = az.uniform(0, 360, (n, 3)); return pedazos(P, f + np.array([500, 340, 260])*min(u, .7), np.array([.010, .008, .060])*az.uniform(.6, 1.3, (n, 1))*s*k**.5 + 1e-5, PAJ[az.integers(0, 4, n)])
def astillas(t, t0, p, d, n=14, k=1.0, sem=0):
    if not t0 < t < t0 + 1.4: return None
    P, W, u, az = tiro(t, t0, p, d, n, (1.6, 5.2*k), .75, sem, 9.5, 1.6); s = max(0.0, 1 - max(0, u - .9)/.5); f = az.uniform(0, 360, (n, 3)); return pedazos(P, f + np.array([700, 420, 300])*min(u, .6), np.array([.014, .012, .055])*az.uniform(.5, 1.6, (n, 1))*s + 1e-5, mz(np.array(FR.M3), np.array(FR.M0), .55), 'Madera')
def chispazo(t, t0, p, d, n=46, k=1.0, sem=0):
    """El chorro de chispas de fierro contra fierro, a lo grande: solo para el video."""
    if not t0 < t < t0 + .8: return None
    P, W, u, az = tiro(t, t0, p, d, n, (2.4, 8.5*k), .85, sem, 9.0, 2.2); T = az.uniform(.18, .75, n); a = 1 - u/T; q = a > .02; ve = np.linalg.norm(W, axis=1); return rombos(P[q], W[q], (np.clip(.022*ve, .03, .16)*(.4 + .6*a))[q], (.0075*a + .002)[q]*k**.3, np.array([BR[i] for i in az.choice([4, 5, 5, 6], n)])[q]*(.5 + 1.1*a[q])[:, None])

# ------------------------------------------------------------------------------ el muñeco de práctica
AR, AR2, AR3 = c_('#94703f', '#5d4426', '#b8935a')
PARTES = ('Pie', 'Poste', 'Cuerpo', 'BrazoA', 'BrazoB', 'Cabeza', 'Olla')
EJE_M = dict(Pie=V(0, 0, 0), Poste=V(0, .08, 0), Cuerpo=V(0, .74, 0), BrazoA=V(.16, 1.28, 0), BrazoB=V(-.16, 1.28, 0), Cabeza=V(0, 1.50, 0), Olla=V(0, 1.86, 0))      # por dónde gira cada parte
def arpillera(az, k=1.0): return lambda u, kk, c, n: mz(mz(AR2, AR, min(1, max(0, .42 + .45*n[1] + .25*n[2]))), AR3, .30*az.random())*k*(1 + az.uniform(-.10, .10))
def _arma():
    m = Modelo('Muneco', 7); FR.materiales(m); az = random.Random(31); R.pal('superior'); [m.material(n, (.5, .5, .5), rug=.8) for n in ('Tela', 'Cuerda', 'Cuero', 'Metal')]
    m.pieza('Pie', (0, 0, 0)); [m.caja(V(0, .045, 0), ax, Y, np.cross(ax, Y), (.42, .045, .075), lambda u, k, c, n: mz(FR.M3, FR.M1, min(1, max(0, .4 + .4*n[1])))*(1 + az.uniform(-.15, .15)), 'Madera', b=.2, jit=.06) for ax in (X, Z)]
    for i in range(5): a = 2*math.pi*i/5 + .3; bola(m, V(math.cos(a)*.27, .115, math.sin(a)*.27), (.105, .075, .105), lambda u, k, c, n: mz(V(.02, .02, .024), V(.075, .07, .072), max(0, n[1])), 'Cuero', n=7, jit=.10)       # saquitos de carbón, para que no se caiga
    m.pieza('Poste', (0, 0, 0)); m.loft([ovalo(V(.010*math.sin(5*y), y, 0), X, Z, r, r, n=9, p=2, fase=.5) for y, r in ((.06, .082), (.4, .074), (.8, .078), (1.3, .070), (1.62, .066))], lambda u, k, c, n: mz(FR.M3, FR.M1, min(1, max(0, .35 + .5*n[2])))*(1 + az.uniform(-.16, .16)), 'Madera', jit=.07)
    m.pieza('Cuerpo', (0, 0, 0)); m.loft([ovalo(V(0, y, dz), X, Z, a, b, n=13, p=2.3, fase=.5) for y, a, b, dz in ((.70, .105, .100, 0), (.76, .235, .200, .005), (.90, .310, .262, .010), (1.06, .322, .270, .012), (1.22, .290, .240, .005), (1.36, .215, .180, 0), (1.45, .110, .100, 0), (1.52, .135, .125, 0))], arpillera(az), 'Tela', jit=.05)
    for y, r, rz_ in ((.735, .165, .150), (1.445, .118, .108)): R.cuerda(m, [V(math.cos(a)*r, y, math.sin(a)*rz_) for a in np.linspace(0, 2*math.pi, 21)], .019, *c_('#d8b98a', '#7a4a34'))
    P = lambda g, y, k=1.0: (lambda q: q)(V(math.sin(math.radians(g))*np.interp(y, (.76, .90, 1.06, 1.22, 1.36), (.235, .310, .322, .290, .215))*k, y, math.cos(math.radians(g))*np.interp(y, (.76, .90, 1.06, 1.22, 1.36), (.200, .262, .270, .240, .180))*k + .008))
    m.loft([np.array([P(g, y, k) for g, y in ((-15, .93), (13, .91), (16, 1.10), (-13, 1.12))]) for k in (1.0, 1.045)], lambda u, k, c, n: V(.40, .055, .035), 'Tela', jit=.04)                          # un parche cosido
    for g, y, dg, dy in ((-15, .97, -5, .02), (-14.4, 1.03, -5, .02), (-14, 1.09, -5, .02), (13, .95, 5, .02), (14, 1.01, 5, .02), (15, 1.07, 5, .02)): m.tubo([P(g - dg*.6, y, 1.055), P(g + dg*.6, y + dy, 1.055)], [.008, .008], AR3, 'Cuerda', n=4)
    for i in range(16): g, y = az.uniform(-180, 180), az.choice((.72, .73, 1.47)); p = V(math.sin(math.radians(g))*.12, y, math.cos(math.radians(g))*.11); m.tubo([p, p + uni(p*V(1, 0, 1)*5 + Y*az.uniform(-.9, .5))*az.uniform(.08, .16)], [.008, .002], PAJ[i % 4], 'Tela', n=4)
    for s, l in ((1, 'A'), (-1, 'B')):
        m.pieza('Brazo' + l, (0, 0, 0)); m.tubo([V(s*x, 1.28 + .012*math.sin(9*x), 0) for x in (.10, .30, .52)], [.044, .040, .036], FR.M1, 'Madera', n=8, jit=.08); bola(m, V(s*.60, 1.275, 0), (.120, .105, .110), arpillera(az, .95), 'Tela', n=9, jit=.06); R.cuerda(m, [V(s*.490, 1.28 + math.cos(a)*.050, math.sin(a)*.050) for a in np.linspace(0, 2*math.pi, 13)], .015, *c_('#d8b98a', '#7a4a34'))
        for i in range(6): d = uni(V(s*az.uniform(.4, 1), az.uniform(-.8, .6), az.uniform(-.7, .7))); p = V(s*.60, 1.275, 0) + d*.095; m.tubo([p, p + d*az.uniform(.05, .10)], [.007, .002], PAJ[i % 4], 'Tela', n=4)
    m.pieza('Cabeza', (0, 0, 0)); c = V(0, 1.70, .01); bola(m, c, (.245, .205, .225), arpillera(az), 'Tela', n=13, jit=.05); PC = lambda g, e, k=1.0: c + V(.245*math.sin(math.radians(g))*math.cos(math.radians(e)), .205*math.sin(math.radians(e)), .225*math.cos(math.radians(g))*math.cos(math.radians(e)))*k
    for s in (1, -1):                                                                                                    # orejas de gato, cosidas con lana
        b = c + V(s*.130, .150, 0); m.loft([np.array([b + V(s*x*k + s*.050*(1 - k), h, z*k) for x, z in ((-.090, .034), (.090, .034), (.090, -.034), (-.090, -.034))]) for h, k in ((-.03, 1.0), (.09, .66), (.19, .06))], arpillera(az, .92), 'Tela', jit=.05); m.loft([np.array([b + V(s*x*k + s*.050*(1 - k), h, .040*k + z) for x, z in ((-.05, 0), (.05, 0), (.05, -.008), (-.05, -.008))]) for h, k in ((.0, 1.0), (.09, .62), (.14, .10))], V(.40, .055, .035), 'Tela', jit=.04)
        o = PC(s*25, 6, 1.0)                                                                                             # los ojos: dos botones distintos
        if s > 0: R.disco(m, o, uni(o - c), .052, .020, V(.03, .03, .035), n=12)
        else: [m.tubo([PC(-25 + a*8, 6 - b_*10, 1.03), PC(-25 - a*8, 6 + b_*10, 1.03)], [.012, .012], V(.03, .03, .035), 'Cuerda', n=5) for a, b_ in ((1, 1), (-1, 1))]
        for e in (-14, -22): m.tubo([PC(s*20, e, 1.01), PC(s*48, e + 3, 1.18), PC(s*66, e + 1, 1.36)], [.005, .005, .003], V(.05, .05, .055), 'Metal', n=4)         # bigotes de alambre
    m.loft([np.array([PC(g, e, k) for g, e in ((-7, -6), (7, -6), (0, -15))]) for k in (1.0, 1.07)], V(.40, .055, .035), 'Tela'); B_ = [PC(g, -26 + 6*(abs(g)/20)**1.5, 1.02) for g in (-20, -10, 0, 10, 20)]; m.tubo(B_, [.009]*5, V(.03, .03, .035), 'Cuerda', n=5); [m.tubo([PC(g, -21 + 6*(abs(g)/20)**1.5, 1.03), PC(g, -31 + 6*(abs(g)/20)**1.5, 1.03)], [.008, .008], V(.03, .03, .035), 'Cuerda', n=4) for g in (-14, -5, 5, 14)]
    m.pieza('Olla', (0, 0, 0)); o = V(.015, 1.875, 0); ti = uni(V(.12, 1, -.05)); S, N = marco(ti, Z); k_ = lambda y, r: ovalo(o + ti*y, S, N, r, r, n=16, p=2, fase=.5)                                       # una olla abollada, de casco
    m.loft([k_(-.045, .205), (k_(.03, .212)), k_(.12, .196), k_(.165, .160), k_(.178, .10)], lambda u, k, cc, n: mz(FR.A3, FR.A1, min(1, max(0, .30 + .45*n[1] + .3*n[2])))*(1 + az.uniform(-.15, .15)), 'Metal', jit=.07); m.tubo([o + ti*-.04 + S*math.cos(a)*.212 + N*math.sin(a)*.212 for a in np.linspace(0, 2*math.pi, 21)], [.014]*21, FR.A2, 'Metal', n=6, tapas=(False, False)); m.tubo([o + S*.20 + ti*.07, o + S*.33 + ti*.10, o + S*.47 + ti*.10], [.022, .020, .024], FR.A3, 'Metal', n=7, jit=.05)
    return {n: L.de_mundo(_solo(m, n)) for n in PARTES}
def _solo(m, n):
    q = Modelo('q', 1); q.mats = m.mats; q.piezas = {n: m.piezas[n]}; q.orden = [n]; return q
_MU = None
def sacude(t, golpes, w=11.0, k=3.4):
    """Cuánto se dobla en el segundo t: una varilla que recibe y vibra. golpes = [(segundo, hacia dónde (x, z), grados)]"""
    a = np.zeros(2)
    for h, d, g in golpes:
        u = t - h
        if u > 0: a += np.asarray(d, float)*g*math.exp(-k*u)*math.sin(w*u + .001)/math.exp(-k*.14)
    return a
def muneco(t, dt, lugar=(0, 0, 0), gira=180.0, golpes=(), vuelan=None, faltan=(), entero=None, tiembla=0.0, w=11.0):
    """El muñeco en el segundo t. golpes: ver sacude, en las direcciones del mundo. vuelan: {parte: (segundo, velocidad, giros por segundo)} para lo que se le sale. faltan: lo que ya perdió.
    entero(t) -> (giro 3x3, corrida): si lo mueven entero. Devuelve [Cosas]."""
    global _MU
    if _MU is None: _MU = _arma()
    x0 = np.asarray(lugar, float); G0 = ry(gira)
    def pose(t):
        P = {}; a = sacude(t, golpes, w); te = tiembla(t) if callable(tiembla) else tiembla; a = a + np.array([math.sin(61*t), math.cos(53*t)])*1.6*te; ax = np.array([a[1], 0, -a[0]]); g = math.radians(float(np.linalg.norm(ax))); Rm = R_eje(ax, g); EN = entero(t) if entero else None
        for n in PARTES:
            if n in faltan: continue
            M, d = G0, x0.copy()
            if n != 'Pie':
                b = {'Poste': .55, 'Cuerpo': 1.0, 'BrazoA': 1.05, 'BrazoB': 1.05, 'Cabeza': 1.35, 'Olla': 1.45}[n]; Rn = R_eje(ax, g*b); pv = V(0, .10, 0); M = Rn @ G0; d = x0 + pv - Rn @ pv
                if n in ('Cabeza', 'Olla') and g: a2 = sacude(t - .035, golpes, w*1.5, k=4.0)*.55; ex = np.array([a2[1], 0, -a2[0]]); gg = math.radians(float(np.linalg.norm(ex))); pv = EJE_M['Cabeza']; Rq = R_eje(ex, gg); c0 = M @ pv + d; M = Rq @ M; d = c0 - M @ pv
                if n in ('BrazoA', 'BrazoB') and g: a2 = sacude(t - .03, golpes, w*1.8, k=5.0)*.8; Rq = rz(float(a2.sum())); c0 = M @ EJE_M[n] + d; M = M @ Rq; d = c0 - M @ EJE_M[n]
            if vuelan and n in vuelan and t > vuelan[n][0]:
                h, v, gi = vuelan[n][:3]; u = t - h; M0, d0 = (P_(h - 1e-4))[n]; c = M0 @ (EJE_M[n] + CENTRO_[n]) + d0; y = c[1] + v[1]*u - 4.9*u*u; x = c + np.array([v[0], 0, v[2]])*(1 - math.exp(-1.0*u)); pi = SUELO_[n]; T_ = (v[1] + math.sqrt(max(0, v[1]**2 + 19.6*(c[1] - pi))))/9.8
                if u > T_: u2 = u - T_; vb = .30*(9.8*T_ - v[1]); y = max(pi, pi + vb*u2 - 4.9*u2*u2); gi = np.asarray(gi)*(T_ + min(u2, 2*vb/9.8)*.5)/u
                x[1] = y; Rv = R_eje(gi, math.radians(float(np.linalg.norm(gi)))*u); M = Rv @ M0; d = x - M @ (EJE_M[n] + CENTRO_[n])
            if EN is not None and not (vuelan and n in vuelan and t > vuelan[n][0]): c = V(0, .85, 0) + x0; M = EN[0] @ M; d = EN[0] @ (d - c) + c + np.asarray(EN[1], float)
            P[n] = (M, d)
        return P
    P_ = pose; A, B = pose(t), pose(t - dt); S = []
    for n, (M, d) in A.items(): q = mueve(_MU[n], M, 1.0, d); M2, d2 = B.get(n, (M, d)); q.Tp = (_MU[n].T @ np.asarray(M2, f32).T + np.asarray(d2, f32)); S.append(q)
    return S
CENTRO_ = {n: V(0, 0, 0) for n in PARTES}; CENTRO_.update(BrazoA=V(.36, 0, 0), BrazoB=V(-.36, 0, 0), Cabeza=V(0, .22, 0), Olla=V(.05, .06, 0), Cuerpo=V(0, .34, 0), Poste=V(0, .75, 0)); SUELO_ = dict(Pie=0, Poste=.08, Cuerpo=.24, BrazoA=.10, BrazoB=.10, Cabeza=.20, Olla=.14)
def R_eje(a, g):
    a = np.asarray(a, float); n = np.linalg.norm(a)
    if n < 1e-9 or abs(g) < 1e-9: return np.eye(3)
    from rottweiler import eje_giro
    return eje_giro(a/n, g)
if __name__ == '__main__':
    from PIL import Image
    im = FR.foto(1100, 700, [FR.estudio(('llamas',)), llamas(1.3), pavesas(1.3)] + muneco(.2, .01, (-1.0, 0, .3), 20) + muneco(.30, .01, (.9, 0, .3), -30, [(.14, (-.9, .3), 26)], dict(Olla=(.14, (-1.5, 3.2, .8), (0, 200, 500)), BrazoB=(.14, (1.5, 2.2, .8), (0, 300, 400)))) + [q for q in (paja(.30, .14, (.7, 1.2, .5), (-1, .5, .6), 30), astillas(.30, .14, (.7, 1.2, .5), (-1, .5, .6), 14), chispazo(.30, .14, (.7, 1.2, .5), (-1, .5, .6))) if q], FR.camara(6.2, (0, 1.1, 0), 4), 30, 24, lz=FR.luces(.7, 2.0, 1.05), amb=FR.ambiente(1.7)); Image.fromarray(im).save(sys.argv[1], quality=93)
