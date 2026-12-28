"""cumbre.py: el escenario del Mastín tibetano, una cornisa nevada en lo alto de la montaña. Todo facetado, como los personajes.

  terreno(...)  cordillera de lejos, con nieve en lo plano, roca en lo empinado y bruma según la distancia
  cornisa(...)  el suelo donde está parado: nieve con lomitas, rocas, pinos nevados y el pueblo de los perros allá abajo
  copos(...)    la nevazón
  fondo(noche)  todo junto, ya guardado para las fotos de foto.py
"""
import math, os, random, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); HERR = os.path.dirname(AQUI); sys.path[:0] = [HERR, os.path.join(HERR, 'maine_coon_hembra_boceto')]
import foto as F
from prismas import *
F.TMP = os.path.join(os.path.dirname(F.TMP), 'mastin_boceto'); [os.makedirs(os.path.join(F.TMP, q), exist_ok=True) for q in 'MS']
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
c_ = lambda *h: [rgb(q) for q in h]
NIEVE = c_('#ffffff', '#eaf3ff', '#c9def5', '#9dbfe4'); ROCA = c_('#8d93a8', '#666d86', '#484e68', '#30344a'); PINO = c_('#4f8a72', '#2f6657', '#1d463f', '#12302e'); TECHO = c_('#f0804a', '#c9522f', '#8f3324'); MURO = c_('#f5dcb4', '#d3b183', '#9a7c58')


def ruido(P, semilla, f=1.0):
    """Ruido suave en 2D (senos girados): alcanza para lomas y crestas."""
    az = np.random.default_rng(semilla); q = np.zeros(len(P)); a = 1.0
    for o in range(5):
        g = az.uniform(0, 2*math.pi, 3); k = f*(1.9**o)
        q += a*sum(np.sin(P[:, 0]*k*math.cos(t) + P[:, 1]*k*math.sin(t) + az.uniform(0, 6.28)) for t in g)/3; a *= .52
    return q

def malla(xs, zs, alto, semilla=1, tiembla=.32):
    """Triángulos de un terreno: xs, zs en cuadrícula con los nudos corridos al azar, para que no se note la cuadrícula."""
    az = np.random.default_rng(semilla); Xg, Zg = np.meshgrid(xs, zs); dx, dz = xs[1] - xs[0], zs[1] - zs[0]; Xg = Xg + az.uniform(-tiembla, tiembla, Xg.shape)*dx; Zg = Zg + az.uniform(-tiembla, tiembla, Zg.shape)*dz
    H = alto(np.stack([Xg.ravel(), Zg.ravel()], 1)).reshape(Xg.shape); P = np.stack([Xg, H, Zg], 2); a, b, c, d = P[:-1, :-1], P[:-1, 1:], P[1:, 1:], P[1:, :-1]; al = az.random(a.shape[:2]) < .5
    T1 = np.where(al[..., None, None], np.stack([a, d, c], 2), np.stack([a, d, b], 2)); T2 = np.where(al[..., None, None], np.stack([a, c, b], 2), np.stack([b, d, c], 2)); return np.concatenate([T1.reshape(-1, 3, 3), T2.reshape(-1, 3, 3)]).astype(np.float32)

def normal(T): n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); return n/np.maximum(1e-9, np.linalg.norm(n, axis=1, keepdims=True))
def lista(T, C, E=None, M=None): return tuple(np.asarray(q, np.float32) for q in (T, C, np.zeros_like(C) if E is None else E, np.zeros(len(T)) if M is None else M))
def junta(*L): return tuple(np.concatenate([q[i] for q in L]) for i in range(4))


CUMBRES = ((4.2, -58, 14.2, 17.5), (-13.5, -66, 10.5, 14.0), (20, -64, 11.0, 14.5), (-33, -72, 15.0, 17.0), (39, -74, 15.0, 17.0), (-6.5, -50, 2.4, 9.0), (12.5, -47, 2.6, 9.0), (-24, -50, 5.0, 11.0), (29, -52, 6.0, 11.0), (58, -80, 16.0, 20.0), (-58, -80, 16.0, 20.0))
def terreno(bruma, k_bruma=(28.0, 84.0, .70), cumbres=CUMBRES, base=-10.0, luz=1.0):
    def alto(P):
        h = np.full(len(P), base); r = ruido(P, 5, .16)
        for i, (x, z, a, w) in enumerate(cumbres):
            d = P - np.array([x, z]); an = np.arctan2(d[:, 1], d[:, 0]); q = np.hypot(d[:, 0], d[:, 1]*1.05)/w; cr = 1 + .16*np.sin(an*5 + i*1.7) + .10*np.sin(an*9 + i*2.9); q = q*cr; h = np.maximum(h, base + (a - base)*np.clip(1 - q, 0, 1)**1.12 + r*1.0*np.clip(1 - q, 0, 1)**.4)
        return h + r*.55
    T = malla(np.arange(-78, 79, 1.75), np.arange(-92, -21, 1.75), alto, 3); n = normal(T); n *= np.sign(n[:, 1:2]); c = T.mean(1); az = np.random.default_rng(8); al = c[:, 1]
    nieve = np.clip((n[:, 1] - .44 + .020*(al - 1) + az.uniform(-.10, .10, len(T)))/.12, 0, 1)[:, None]; R = ROCA[2] + (ROCA[0] - ROCA[2])*np.clip(.35 + .4*n[:, 0:1] + az.uniform(-.2, .2, (len(T), 1)), 0, 1); N = NIEVE[2] + (NIEVE[0] - NIEVE[2])*np.clip(.55 + .45*n[:, 1:2] + az.uniform(-.12, .12, (len(T), 1)), 0, 1)
    C = R*(1 - nieve) + N*nieve; d = np.hypot(c[:, 0]*.6, c[:, 2]); k = np.clip((d - k_bruma[0])/(k_bruma[1] - k_bruma[0]), 0, 1)[:, None]**.8*k_bruma[2]; k = np.clip(k + np.clip((2.5 - al)/12, 0, 1)[:, None]*.55, 0, .96); return T, C*luz, k, bruma

def pino(m, x, y, z, h, az):
    g = az.uniform(-.05, .05); m.tubo([V(x, y - .3, z), V(x + g*h, y + h*.92, z)], [h*.040, h*.012], ROCA[3], n=6); niv = 7
    for j in range(niv):
        u = j/(niv - 1); yy = y + h*(.16 + .72*u); r = h*(.30*(1 - u)**.85 + .045); n = int(13 - 6*u)
        for i in range(n):
            t = 2*math.pi*(i + .5*(j % 2))/n + az.uniform(-.12, .12); d = V(math.cos(t), 0, math.sin(t)); L = r*az.uniform(.86, 1.14); p = V(x + g*h*(yy - y)/h, yy + h*.045, z); m.mechon(p, uni(d + V(0, -.38, 0)), L, r*.30, r*.085, PINO[3 if i % 3 else 2], PINO[1 if i % 2 else 2], arriba=Y, dobla=(0, -.34, 0), quilla=.8, perfil=((0, .55), (.45, 1), (.8, .62), (1, .06)))
            if (i + j) % 3: m.mechon(p + V(0, h*.012, 0) + d*L*.10, uni(d + V(0, -.36, 0)), L*.88, r*.25, r*.080, NIEVE[1], NIEVE[0], arriba=Y, dobla=(0, -.33, 0), quilla=.1, perfil=((0, .4), (.45, 1), (.8, .66), (1, .10)))
    m.mechon(V(x + g*h, y + h*.88, z), Y, h*.16, h*.028, h*.028, PINO[2], NIEVE[0], arriba=Z, quilla=1)

def roca(m, c, r, az, nieve=True):
    c = np.asarray(c, float); n = 9; fa = az.random(); K = [(1 + az.uniform(-.20, .20)) for _ in range(n)]; q = lambda y, k: np.array([c + V(math.cos(t)*r[0]*k*K[i]*(1 + az.uniform(-.05, .05)), y*r[1]*(1 + az.uniform(-.06, .06)), math.sin(t)*r[2]*k*K[i]) for i, t in enumerate(2*math.pi*(j + fa)/n for j in range(n))])
    m.loft([q(-.5, .92), q(-.05, 1.04), q(.42, .90), q(.78, .60), q(.94, .26)], lambda u, k, cc, nn: mz(ROCA[3], ROCA[0], min(1, max(0, .32 + .45*nn[1] + .25*nn[0] + az.uniform(-.1, .1)))), jit=.07)
    if nieve: m.loft([q(.52, .84), q(.70, .80), q(.98, .52), q(1.10, .18)], lambda u, k, cc, nn: mz(NIEVE[2], NIEVE[0], min(1, max(0, .45 + .6*nn[1]))), jit=.02)

def refugio(m, c, gir=0.0, k=1.0):
    """Lo que quedó del refugio: la punta del techo, con sus tejas de pizarra, y la chimenea asomada en la nieve. La puerta la lleva él."""
    import mastin_tibetano as G
    az = random.Random(17); R = ry(math.radians(gir)) @ rz(math.radians(-7)) @ rx(math.radians(5)); c = np.asarray(c, float); q = lambda x, y, z: c + R @ (V(x, y, z)*k); d = lambda x, y, z: R @ V(x, y, z); L, H, W = .95, .92, .98
    for s in (1, -1):                                                                                                   # las dos aguas
        n = uni(d(0, W, s*H)); dn = uni(d(0, -H, s*W)); la = d(1, 0, 0); largo = math.hypot(H, W); m.loft([np.array([q(x, H - .02 + h, 0) for x in (-L, L)] + [q(x, -.02 + h, s*W) for x in (L, -L)]) for h in (-.05, 0)], G.M3, jit=.05)
        for j in range(6):
            for i in range(9):
                x = -L + (i + .5 + (.25 if j % 2 else -.25))*2*L/9; t = .02 + j/6.2
                if az.random() < .10: continue                                                                          # faltan algunas
                p = q(x, H*(1 - t), s*W*t) + n*(.012 + .004*az.random())*k; G.teja(m, p, uni(np.cross(dn, n)), uni(dn + la*az.uniform(-.05, .05)), n, L/9*1.04*k, largo/6.2*1.35*k, .028*k, mz(G.A4, G.A2, az.uniform(.25, .85)), G.A2)
        for i in range(24): t = az.random()**1.6*.75; x = az.uniform(-.95, .95)*L; m.gema(q(x, H*(1 - t), s*W*t) + n*.040*k, uni(n + V(0, .4, 0)), az.uniform(.09, .20)*k, az.uniform(.025, .055)*k, lambda u, kk, cc, nn: mz(NIEVE[2], NIEVE[0], min(1, max(0, .45 + .6*nn[1]))), 'Nieve', n=7, h2=.03)
    m.tubo([q(-L*1.04, H + .02, 0), q(L*1.04, H + .02, 0)], [.045*k]*2, G.M2, n=6)
    for e in (1, -1):                                                                                                   # las tablas del frontis, con su ventanita redonda a oscuras
        for i in range(8): x = -W + (i + .5)*W/4; y1 = H*(1 - abs(x)/W); m.caja(q(e*(L - .06), y1*.5 - .06, x), d(0, 0, 1), d(0, 1, 0), d(e, 0, 0), (W/8.3*k, (y1*.5 + .06)*k, .020*k), mz(G.M2, G.M1, az.random()), b=.15, jit=.07)
        disco(m, q(e*(L - .035), H*.42, 0), d(e, 0, 0), .15*k, .020*k, G.M3, 'Pelo', n=12); disco(m, q(e*(L - .010), H*.42, 0), d(e, 0, 0), .115*k, .012*k, G.U1, 'Pelo', n=12)
    for j in range(6):                                                                                                  # la chimenea
        for i in range(4): a = math.pi/2*i + (.25 if j % 2 else 0); m.caja(q(.42 + .105*math.cos(a), H*.62 + j*.115, -.30 + .105*math.sin(a)), d(-math.sin(a), 0, math.cos(a)), d(0, 1, 0), d(math.cos(a), 0, math.sin(a)), (.125*k, .056*k, .075*k), mz(ROCA[2], ROCA[0], az.random()), b=.3, jit=.08)
    m.gema(q(.42, H*.62 + .67, -.30), Y, .20*k, .085*k, NIEVE[0], 'Nieve', n=8, h2=.03)

from raton_ladron import disco
def pueblo(m, x0, y0, z0, k, noche, az):
    """Bastión del Alba, chiquito, allá abajo: murallas, techos rojos y las ventanas prendidas."""
    luz = V(1, 1, 1)
    def casa(x, y, z, w, h, t=1.0):
        c = V(x, y, z); m.caja(c + Y*h*.5, X, Y, Z, (w, h*.5 + .6, w*.8), lambda u, q, cc, n: mz(MURO[2], MURO[0], min(1, max(0, .45 + .3*n[1] + .35*n[2] + .2*n[0]))), 'Lejos', b=.06, jit=.05); a = w*1.22; m.loft([np.array([c + V(sx*a, h, sz*a*.85) for sx, sz in ((1, 1), (-1, 1), (-1, -1), (1, -1))]), np.array([c + V(sx*a*.06, h + w*1.5*t, sz*a*.06) for sx, sz in ((1, 1), (-1, 1), (-1, -1), (1, -1))])], lambda u, q, cc, n: mz(TECHO[2], TECHO[0], min(1, max(0, .40 + .5*n[1] + .3*n[2]))) if noche or q % 2 else NIEVE[1], 'Lejos', jit=.05)
        for i in range(max(1, int(h/(w*.9)))):
            for sx in (-.42, .42): p = c + V(sx*w, h*.30 + i*w*.95, w*.8 + .02); s = w*.15; m.cara([p - X*s - Y*s*1.4, p + X*s - Y*s*1.4, p + X*s + Y*s*1.4, p - X*s + Y*s*1.4], Z, luz, 'Luz')
    for i in range(26): a = az.uniform(-1, 1); b = az.uniform(-1, 1); casa(x0 + a*6*k, y0 + (1 - a*a)*.8*k, z0 - 2.4*k*b, az.uniform(.32, .52)*k, az.uniform(.5, 1.0)*k)
    for x, h, w in ((-1.6, 3.0, .50), (0, 4.6, .70), (1.7, 3.4, .52), (-5.6, 2.0, .55), (5.6, 2.0, .55)): casa(x0 + x*k, y0 + (.6 if abs(x) < 3 else 0)*k, z0 - .5*k, w*k, h*k, 1.35)
    m.caja(V(x0, y0 + .3*k, z0 + 2.9*k), X, Y, Z, (6.3*k, .95*k, .35*k), lambda u, q, cc, n: mz(MURO[2], MURO[1], min(1, max(0, .45 + .3*n[1] + .35*n[2]))), 'Lejos', b=.05, jit=.05)
    for i in range(17): m.caja(V(x0 + (i - 8)*.76*k, y0 + 1.38*k, z0 + 2.9*k), X, Y, Z, (.20*k, .18*k, .36*k), MURO[1], 'Lejos', b=.05)

HUELLAS = [(.95 + .62*i + .12*math.sin(i*1.9), .95 + .46*i + (.16 if i % 2 else -.16), .55 + .05*math.sin(i)) for i in range(7)]
def suelo_alto(x, z):
    r = math.hypot(x*.92, z + .6); P = np.array([[x, z]]); lom = .085*float(ruido(P, 21, 1.25)[0])*min(1, max(0, (r - .9)/1.6)); hu = sum(.055*math.exp(-(((x - a)*math.cos(g) + (z - b)*math.sin(g))/.17)**2 - ((-(x - a)*math.sin(g) + (z - b)*math.cos(g))/.12)**2) for a, b, g in HUELLAS); return lom - hu - max(0, r - 3.6)**2*.10

def cornisa(noche=False, pinos=True, casa=None, pies=((.37, .20), (-.39, .10)), semilla=9):
    """El suelo de la escena, con sombra de contacto horneada."""
    m = Modelo('Cornisa', semilla); az = random.Random(semilla); m.material('Pelo', (.60, .60, .60), rug=.9); m.material('Metal', (.60, .60, .60), rug=.8); m.material('Nieve', (.66, .68, .72), rug=.6); m.material('Lejos', (.50, .50, .52), rug=1.0); m.material('Luz', (.12, .08, .03), emis=(1.0, .60, .20), fuerza=1.35 if noche else .85); m.material('Chispa', (.2, .2, .2), emis=(.9, .95, 1.0), fuerza=.9)
    m.pieza('Rocas', (0, 0, 0))
    for x, z, rx_, ry_, rz_ in ((-2.75, -.65, .62, .60, .50), (-3.25, -.10, .36, .34, .32), (2.75, -.95, .60, .72, .52), (3.35, -.35, .40, .36, .36), (-1.75, -2.15, .50, .40, .44), (1.9, -2.6, .62, .52, .5), (-3.8, .75, .5, .32, .42), (3.9, .85, .5, .36, .44)): roca(m, V(x, suelo_alto(x, z) - .04, z), (rx_, ry_, rz_), az)
    if pinos: m.pieza('Pinos', (0, 0, 0)); [pino(m, x, suelo_alto(x, z) - .05, z, h, az) for x, z, h in ((-3.6, -2.3, 3.5), (-4.7, -1.4, 2.7), (-5.2, -3.4, 4.3), (4.0, -2.7, 3.8), (5.0, -1.7, 2.9), (5.7, -3.9, 4.6), (-2.45, -4.4, 2.6), (3.0, -4.6, 2.9))]
    if casa: m.pieza('Refugio', (0, 0, 0)); refugio(m, *casa)
    m.pieza('Bultos', (0, 0, 0))
    for i in range(46):                                                                                                 # montoncitos de nieve
        a, r = az.uniform(0, 2*math.pi), az.uniform(1.25, 4.2); x, z = r*math.cos(a), r*math.sin(a)*.9; s = az.uniform(.05, .15); m.gema(V(x, suelo_alto(x, z) - s*.1, z), uni(V(az.uniform(-.2, .2), 1, az.uniform(-.2, .2))), s*1.5, s*.55, lambda u, k, cc, n: mz(NIEVE[2], NIEVE[0], min(1, max(0, .4 + .7*n[1]))), 'Nieve', n=7, h2=s*.2)
    for x0, z0 in pies:                                                                            # la nieve que corrió con las patas
        for i in range(22): a = az.uniform(0, 2*math.pi); s = az.uniform(.030, .075); m.gema(V(x0 + math.cos(a)*az.uniform(.20, .27), -.005, z0 + math.sin(a)*az.uniform(.30, .38)), uni(V(az.uniform(-.2, .2), 1, az.uniform(-.2, .2))), s*1.5, s*.75, lambda u, k, cc, n: mz(NIEVE[2], NIEVE[0], min(1, max(0, .4 + .7*n[1]))), 'Nieve', n=7, h2=.02)
    for i in range(34): a, r = az.uniform(0, 2*math.pi), az.uniform(1.6, 4.0); x, z = r*math.cos(a), r*math.sin(a)*.9; [m.mechon(V(x + az.uniform(-.05, .05), suelo_alto(x, z) - .02, z), uni(V(az.uniform(-.5, .5), 1, az.uniform(-.4, .4))), az.uniform(.10, .22), .011, .006, rgb('#8a6a44'), rgb('#e2c48c'), arriba=Z, dobla=(-.3, 0, 0), quilla=1, perfil=((0, .8), (.45, 1), (1, 0))) for _ in range(4)]      # pasto seco que se asoma
    m.hornear_luz(dirs=30, dist=.7, suelo=-9); R = F.de_modelo(m)
    T = malla(np.arange(-7.2, 7.3, .19), np.arange(-5.2, 6.4, .19), lambda P: np.array([suelo_alto(*q) for q in P]), 4); n = normal(T); n *= np.sign(n[:, 1:2]); c = T.mean(1); q = np.random.default_rng(6); C = NIEVE[2] + (NIEVE[0] - NIEVE[2])*np.clip(.72 + 1.3*(n[:, 0:1]*-.35 + n[:, 1:2] - .97) + q.uniform(-.16, .16, (len(T), 1)), 0, 1); C = C*np.array([.50, .55, .635])
    return junta(R, lista(T, C))

def copos(n, caja_, viento, tam=(.008, .020), semilla=3, sin=None, luz=.75):
    """Nieve en el aire: rombos chicos, alargados hacia donde sopla."""
    az = random.Random(semilla); m = Modelo('Copos', 3); m.material('Copo', (.30, .30, .32), emis=(luz, luz*1.02, luz*1.08), fuerza=1.0); m.pieza('Copos', (0, 0, 0)); v = uni(viento); k = 0
    while k < n:
        p = V(*(az.uniform(a, b) for a, b in caja_))
        if sin and sin(p): k += 1; continue
        r = az.uniform(*tam); m.gema(p, uni(v + V(*(az.uniform(-.25, .25) for _ in 'xyz'))), r, r*az.uniform(1.2, 3.0), V(1, 1, 1), 'Copo', n=4, jit=0, jit_p=0); k += 1
    return F.de_modelo(m)

CASA = (V(-1.95, -.30, -2.70), -58, 1.18)
def fondo(noche=False, pinos=True, bruma='bfdcf5', casa=CASA, pies=True):
    r = F.TMP + f"/M/cumbre{'_noche' if noche else ''}{'' if pinos else '_sp'}{'' if casa else '_sc'}{'' if pies else '_sh'}.npz"
    if not os.path.exists(r):
        T, C, k, b = terreno(rgb(bruma)); az = random.Random(4); m = Modelo('Pueblo', 4); m.material('Lejos', (.62, .62, .62), rug=1.0); m.material('Luz', (.12, .08, .03), emis=(1.0, .62, .22), fuerza=1.5 if noche else .9); m.pieza('P', (0, 0, 0)); pueblo(m, -7.4, -5.0, -34, .62, noche, az); P = F.de_modelo(m); kk = .34; B = rgb(bruma)
        far = lista(T, C*.62*(1 - k) + B*k*(.95 if not noche else .16)); P = lista(P[0], P[1]*(1 - kk) + B*kk*(.8 if not noche else .10), P[2]); np.savez(r, *junta(cornisa(noche, pinos, casa, ((.37, .20), (-.39, .10)) if pies else ()), far, P))
    return F.abre(r)

def cielo(noche=False, sol=(.205, .148, -1)):
    s = np.array(sol, float); s /= np.linalg.norm(s); q = [rgb(x) for x in (('2a63b8', '7db9ec', 'ffe9cf', 'b9d6ef') if not noche else ('070b22', '12204a', '27406f', '0e1836'))]; A, M, B, P = q; C = rgb('fff0c8'); az = np.random.default_rng(2); est = az.normal(size=(900, 3)); est[:, 1] = np.abs(est[:, 1]); est[:, 2] = -np.abs(est[:, 2]); est /= np.linalg.norm(est, axis=1, keepdims=True); br = az.uniform(.35, 1.0, 900)
    def f(d):
        e = d[:, 1:2]; a = np.clip((e + .02)/.22, 0, 1); a = a*a*(3 - 2*a); b = np.clip((e - .12)/.50, 0, 1); b = b*b*(3 - 2*b); c = B*(1 - a) + M*a; c = c*(1 - b) + A*b; c = np.where(e < -.03, P, c)
        if not noche: g = np.clip((d*s).sum(1, keepdims=True), 0, 1); return (c + C*(g**12*.17 + g**260*.42 + np.clip((g - .99962)/.00009, 0, 1)*1.5)).astype(np.float32)
        x = np.arctan2(d[:, 0], -d[:, 2])[:, None]; y = np.arcsin(np.clip(d[:, 1], -1, 1))[:, None]                    # la aurora: dos cortinas verdes que ondulan
        for y0, k, col, fase in ((.150, .62, '3ff0b0', 0.0), (.205, .45, '7a7bff', 1.7)): o = y0 + .055*np.sin(x*4.2 + fase) + .030*np.sin(x*9.5 + fase*2); t = (y - o); h = np.where(t < 0, np.exp(-(t/.018)**2), np.exp(-t/.13))*(.55 + .45*np.sin(x*23 + 3*np.sin(x*7 + fase)))*k; c = c + rgb(col)*h*.42
        for i in range(0, len(d), 200000):
            w = d[i:i + 200000]; g = np.zeros(len(w))
            for j in range(0, 900, 300): D = w @ est[j:j + 300].T.astype(np.float32); g = np.maximum(g, (np.clip((D - .9999972)/.0000028, 0, 1)*br[j:j + 300]).max(1))
            c[i:i + 200000] += g[:, None]*np.array([.95, .97, 1.05])
        return c.astype(np.float32)
    return f

def luces(noche=False, clave=-34, el=42, k=1.0, contra=1.0, az_sol=158):
    L = F.luz
    if noche: return dict(luces=[L(150, 38, '8fb4ff', .95, True, espec=.5), L(205, 30, 'a9c4ff', .80, solo=True), L(-60, 50, '6f8fe0', .40, solo=True), L(60, 30, '5a76c8', .22, solo=True)], cielo='3a5296', cielo_e=.42, suelo='4a5f92', suelo_e=.26, borde='8fb4ff', borde_e=.34, refleja='6a86c8', refleja_e=.55)
    return dict(luces=[L(clave, el, 'fff1d8', 2.10*k, True, espec=.5, deja=.10), L(az_sol, 20, 'ffd59a', 1.7*contra, True, espec=.5), L(az_sol + 44, 38, 'ffe2b8', .9*contra, solo=True), L(clave + 105, 12, 'bcd6ff', .62*k, solo=True)], cielo='bcd4fb', cielo_e=.70, suelo='c3d3ee', suelo_e=.52, borde='fff2dc', borde_e=.34, refleja='eef5ff', refleja_e=1.0)
