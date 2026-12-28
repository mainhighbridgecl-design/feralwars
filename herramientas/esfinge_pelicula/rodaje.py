"""rodaje.py: arma cada cuadro de la película. Un plano es una función t -> dict(quien=[...], mobs=[...], hechizos=[...], cam=..., puntos=[...]); aquí están las piezas comunes."""
import os, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from cine import *
import escena as ES
MOBS = '/home/user/gatos-vs-perros/arte3d/monstruos/'; _A = {}
def actor(q):
    if q not in _A: _A[q] = Actor(q)
    return _A[q]
def mob(n, tono=1.0):
    if ('m', n) not in _A: _A['m', n] = Mob(MOBS + n + '/modelo.glb', tono=tono)
    return _A['m', n]
def hech():
    if 'h' not in _A: _A['h'] = Hechizos()
    return _A['h']
def plaza():
    if 'p' not in _A: _A['p'] = F.abre(F.TMP + '/M/plaza.npz')
    return _A['p']
suave = lambda u: (lambda x: x*x*(3 - 2*x))(min(1.0, max(0.0, u)))
def sigue(q, L, t, une=.16):
    """L: [(clip, cuándo empieza[, desde qué segundo del clip, velocidad])]: la pose de ahora, fundida con la anterior."""
    a = actor(q); i = max([k for k, x in enumerate(L) if x[1] <= t], default=0); f = lambda k: (lambda c, t0, d=0.0, v=1.0: a.pose(c, d + (t - t0)*v))(*L[k]); p = f(i)
    if i and t - L[i][1] < une: p = mezcla(f(i - 1), p, suave((t - L[i][1])/une), a.escd)
    return p, L[i][0], t - L[i][1]
def giro_v(x, z, g): R = ry_(g); return R @ np.array([x, 0, z])
_PU = {}
def de_mago(q, clip, x, giro):
    """De dónde salen los hechizos: la palma y el cubo en cada segundo del clip, en el marco del mago."""
    a = actor(q)
    def lug(hu, t, d=(0, 0, 0)):
        k = (q, clip, hu, round(t, 3))
        if k not in _PU: W, X = a.huesos(a.pose(clip, t)); i = a.ix[hu]; _PU[k] = (X[i] + W[i] @ np.asarray(d, float))*a.esc
        return _PU[k]
    return (lambda t: lug('DedosD', t)), (lambda t: lug('Cubo', t))
def contexto(q, clip, blancos): m, c = de_mago(q, clip, 0, 0); return hech().H.De(mano=m, cubo=c, blancos=blancos, ella=q == 'ella')
def lanza(q, clip, t, x, giro, blancos, fn=None, ts=None):
    """El hechizo de ese clip en el segundo t. blancos: [(x, z, alto)] en el marco del mago."""
    H = hech().H
    if clip in H.TODOS: L, d = H.TODOS[clip][0](t, contexto(q, clip, blancos))
    else: L, d = H.tiro(t, contexto(q, clip, blancos), e=1.5 if clip == 'Ataque3' else 1.0)
    O, Vv = hech().tris(L, x, giro); R = ry_(giro); d['luces'] = [(R @ np.asarray(p, float) + np.asarray(x, float), c, e) for p, c, e in d.get('luces', ()) if e > .01]; return O, Vv, d
def luces_de(cielo=None, rayo=()):
    """La luz de la escena: se apaga cuando se nubla y pega un golpe en cada rayo."""
    n, r = 0.0, 0.0
    if cielo: n = cielo[1]*(.62 if cielo[0] == 'N' else .35)
    for w in rayo: r = max(r, math.exp(-max(0, w)/.030) if 0 <= w < .15 else 0)
    l = ES.luces(k=.88*(1 - .62*n) + .8*r, contra=1.0, cie=.66*(1 - .55*n) + .5*r, bajo=.40)
    if cielo and cielo[0] == 'F': l['cielo'] = 'd9a4c8'
    return l, n, r
def fondo_de(cielo=None, n=0.0, r=0.0):
    f0 = ES.cielo(); C = hx = F.hx; f = lambda d: f0(np.stack([d[:, 0], np.maximum(d[:, 1], .012), d[:, 2]], 1))          # bajo el horizonte sigue el color del cielo: si no, queda una raya oscura
    if not n and not r: return f
    c1 = F.hx('15122a') if cielo and cielo[0] == 'N' else F.hx('4a0f1c')
    return lambda d: (f(d)*(1 - n) + c1*n + F.hx('b9b4ff')*r*.30).astype(np.float32)
def despeja(t, cam, r=6.0):
    """Ninguna columna entre la cámara y ellos."""
    d = F.dire(cam.get('giro', 0), cam.get('alt', 8)); m = np.asarray(cam['mira'], float); o = m + d*cam['dist']; c = t[0][:, 0]; q = c - o; z = -(q @ d); la = np.linalg.norm(q + z[:, None]*d, axis=1); fuera = (c[:, 1] > .25) & (z < cam['dist'] - 1.5) & (np.linalg.norm(c[:, [0, 2]], axis=1) < 14); return tuple(x[~fuera] for x in t) if fuera.any() else t
def cuadro(P, W=1280, H=720, ss=2):
    """P: lo que devuelve un plano."""
    capas = [(despeja(plaza(), P['cam']), 0)] if P.get('plaza', True) else []; Vv, pu = [], list(P.get('puntos', ())); cielo, rayo = None, []
    for q in P.get('quien', ()): capas.append((actor(q['q']).tris(q['p'], q.get('ropa', 'superior'), q.get('x', (0, 0, 0)), q.get('giro', 0), q.get('brillo', 1.0), tono=q.get('tono')), 1))
    for q in P.get('mobs', ()): capas.append((mob(q['m']).tris(q['L'], q.get('x', (0, 0, 0)), q.get('giro', 0), q.get('esc', 1.0), q.get('brillo', 1.0), q.get('tinte'), q.get('inclina')), 1))
    for q in P.get('extra', ()): capas.append((q, 1))
    for O, V_, d in P.get('hechizos', ()): capas += [(o, 2) for o in O]; Vv += V_; pu += [(p, LUZ_P[c], e*1.0, 4.6, False) for p, c, e in d['luces']]; cielo = d.get('cielo') or cielo; rayo += list(d.get('rayo', ()))
    l, n, r = luces_de(cielo, rayo); c = dict(P['cam'])
    if P.get('sacude'): a, t = P['sacude']; c['mira'] = np.asarray(c['mira'], float) + a*np.array([math.sin(t*61), math.sin(t*73 + 1), math.sin(t*53 + 2)])*.05
    nb = list(ES.NIEBLA); return toma(capas, c, W, H, l, velos=Vv, ss=ss, fondo=fondo_de(cielo, n, r), puntos=pu, centro=P.get('centro', c['mira']), radio=P.get('radio', 3.0), niebla=nb, glow=.62, satura=1.08, contraste=1.05, abre=P.get('abre', 0.0), S=P.get('S', 2048))
