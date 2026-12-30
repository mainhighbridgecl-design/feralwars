"""jardin.py: el escenario de la Golden Retriever hembra, el cerrito donde entierra sus huesos, en una mañana de primavera después de la lluvia.

  lejos()     los campos de flores a rayas, los árboles, la casita y la cordillera con nieve
  jardin()    el suelo donde está parada: pasto, montones de tierra con una flor cada uno, la cerca y el aromo
  fondo()     todo junto, ya guardado para las fotos de foto.py
  aire(n)     pétalos y polen flotando
"""
import math, os, random, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); HERR = os.path.dirname(AQUI); sys.path[:0] = [HERR, os.path.join(HERR, 'golden_retriever_boceto'), os.path.join(HERR, 'maine_coon_hembra_boceto')]
import orilla as O                                                                                                      # solo sus ayudantes: mallas, matas y rocas
from orilla import F, malla, ruido, normal, lista, junta, mez, mata, roca
from prismas import *
from raton_ladron import bola, disco, cuerda
import golden_retriever_hembra as H, golden_retriever_hembra_ropa as R
F.TMP = os.path.join(os.path.dirname(F.TMP), 'golden_hembra'); [os.makedirs(os.path.join(F.TMP, q), exist_ok=True) for q in 'MS']
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
c_ = lambda *h: [rgb(q) for q in h]
PASTO = c_('#d4ea7c', '#9ccb55', '#64a145', '#3d743c'); TIERRA = c_('#c08a5a', '#8f5e3c', '#66402b', '#45291d'); HOJA = O.HOJA; PALO = c_('#fffaf0', '#e6dcc8', '#b7a994', '#857a6c'); TRONCO = O.PALO
CAMPO = [c_(*q) for q in (('#c9a2f0', '#8e6ad0'), ('#ff9fc4', '#e0608f'), ('#ffe06a', '#eeb02c'), ('#ff8a6e', '#d84a48'), ('#fff6e4', '#e2d4b4'), ('#bfe07a', '#7db450'), ('#e9d487', '#c4a652'))]
FLOR = c_('#fffaf0', '#ffc2da', '#f0628f', '#ffd257', '#ff9b57', '#b794ee')
MONTON = ((-1.52, .22, .22, 'm'), (1.50, .10, .24, 't'), (2.35, .75, .20, 'm'), (-2.45, .95, .24, 'a'), (1.20, -1.35, .20, 'a'), (-1.15, -1.30, .20, 't'), (-.75, 1.75, .19, 'h'), (1.35, 1.75, .21, 'm'), (3.0, -.5, .22, 't'), (-3.2, -.2, .22, 'm'))

def suelo_alto(x, z):
    r = math.hypot(x*.9, z + .1); lom = .060*float(ruido(np.array([[x, z]]), 21, 1.3)[0])*min(1, max(0, (r - .95)/1.2)); return lom - .42*max(0, -2.35 - z)**1.5 - max(0, r - 4.4)**2*.03 + .05*max(0, abs(x) - 1.6)
O.suelo_alto = suelo_alto

BRUMA = rgb('d8ecf4')
def loma(P):
    z = -P[:, 1]; u = np.clip((z - 14)/60, 0, 1); return -2.9 + 11.5*u**1.35 + (1.6*np.sin(P[:, 0]*.085 + 1.1) + 1.0*np.sin(P[:, 0]*.17 + z*.11))*np.clip((z - 18)/30, 0, 1) - .018*np.clip(z - 62, 0, 99)**2
def lejos():
    L = []; T = malla(np.arange(-46, 46.1, .56), np.arange(-72, -8, .56), loma, 3, .22); n = normal(T); c = T.mean(1); az = np.random.default_rng(8); u = c[:, 0]*.95 + c[:, 2]*.30; w = (-c[:, 2]) - c[:, 0]*.12 + 1.2*np.sin(c[:, 0]*.12); i, j = np.floor(u/11.0).astype(int), np.floor(w/7.5).astype(int); h = (i*7 + j*13) % 97
    C = np.zeros((len(T), 3)); col = np.array([[a, b] for a, b in CAMPO]); k = (h*5 + i) % 7; an = (h % 5)*.5 - .9; s = np.sin((c[:, 0]*np.cos(an) + c[:, 2]*np.sin(an)*.9)*math.pi/1.05); C = np.where(s[:, None] > -.25, mez(col[k, 0], col[k, 1], (az.random((len(T), 1))*.7)), mez(HOJA[2], HOJA[3], az.random((len(T), 1)))); bo = (np.abs(u/11.0 - i - .5) > .468) | (np.abs(w/7.5 - j - .5) > .455); C[bo] = mez(HOJA[1], HOJA[2], az.random((int(bo.sum()), 1)))
    lu = np.clip(.78 + .5*n[:, 0:1]*-1 + .3*n[:, 2:3], .5, 1.15); q = np.clip((-c[:, 2:3] - 18)/70, 0, 1)**.8*.52; L.append(lista(T, C*.60*lu*(1 - q) + BRUMA*q*.80))
    def sierra(P): x, z = P[:, 0], P[:, 1]; d = np.clip(1 - np.abs(z + 104)/22, 0, 1); return -2 + d**1.1*(17 + 6*np.sin(x*.11 + .6) + 4*np.sin(x*.23 + 2) + 2.6*np.sin(x*.47)) + ruido(P, 5, .32)*1.5*d
    T = malla(np.arange(-90, 91, 2.6), np.arange(-126, -84, 2.6), sierra, 5); n = normal(T); c = T.mean(1); t = np.clip(.5 + .55*-n[:, 0:1] + az.uniform(-.12, .12, (len(T), 1)), 0, 1); az_ = mez(rgb('7da3cf'), rgb('a9cbe6'), t); ni = np.clip((c[:, 1:2] - 11.5 + 2.2*np.sin(c[:, 0:1]*.9) + az.uniform(-1, 1, (len(T), 1)))/2.4, 0, 1); L.append(lista(T, mez(az_*.66, mez(rgb('cfe2f6'), rgb('ffffff'), t)*.86, ni)))      # la cordillera
    m = Modelo('Lejos', 6); m.material('Lejos', (.60, .60, .60), rug=1.0); m.material('Nube', (.58, .60, .62), emis=(.30, .33, .38), fuerza=1.0, rug=1.0); m.pieza('B', (0, 0, 0)); r = random.Random(6)
    for q in range(330):
        z = -20 - r.random()**1.1*50; x = r.uniform(-1, 1)*(8 + -z*.62); y = float(loma(np.array([[x, z]]))[0]); u_ = (x*.95 + z*.30)/11.0; w_ = (-z - x*.12 + 1.2*math.sin(x*.12))/7.5
        if min(abs(u_ - round(u_)), abs(w_ - round(w_))*.8) > .075 and r.random() < .93: continue
        s = r.uniform(.55, 1.05); k = min(.55, .05 + (-z - 18)/95); fl = r.random(); a, b = (HOJA[4], HOJA[1]) if fl < .62 else (FLOR[2], FLOR[1]) if fl < .80 else (HOJA[3], HOJA[0]) if fl < .92 else (CAMPO[2][1], CAMPO[2][0]); m.tubo([V(x, y - .1, z), V(x, y + s*.8, z)], [s*.13, s*.09], mz(TRONCO[2], BRUMA*1.2, k), 'Lejos', n=5)
        for dx, dy, e in ((0, 1.25, .80), (.42, 1.0, .52), (-.40, 1.05, .55)): bola(m, V(x + dx*s, y + dy*s, z + dx*.2), (s*e, s*e*.92, s*e), lambda u, kk, cc, nn, k=k, a=a, b=b: mz(mz(a, b, min(1, max(0, .42 - .35*nn[0] + .45*nn[1]))), BRUMA*1.2, k), 'Lejos', n=8, jit=.05)
    x, z = 7.6, -43.0; y = float(loma(np.array([[x, z]]))[0]); k = .20; co = lambda a, b: (lambda u, kk, cc, nn: mz(mz(a, b, min(1, max(0, .5 - .4*nn[0] + .3*nn[1]))), BRUMA*1.2, k)); m.caja(V(x, y + .75, z), X, Y, Z, (1.25, .85, .95), co(PALO[2], PALO[0]), 'Lejos', b=.05); m.loft([np.array([V(x + sx*1.5*w, y + 1.55 + h, z + sz*1.2) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]) for w, h in ((1, 0), (.02, 1.15))], co(CAMPO[3][1], CAMPO[3][0]), 'Lejos'); m.caja(V(x + .7, y + 2.5, z), X, Y, Z, (.17, .50, .17), co(PALO[3], PALO[1]), 'Lejos'); m.caja(V(x, y + .55, z + .97), X, Y, Z, (.26, .52, .03), co(TRONCO[2], TRONCO[1]), 'Lejos'); [m.caja(V(x + sx*.78, y + .85, z + .97), X, Y, Z, (.22, .24, .03), co(rgb('6ec3f0'), rgb('c4ecff')), 'Lejos') for sx in (1, -1)]
    for x, y, z, s in ((-27, 21, -96, 3.6), (-6, 27.5, -100, 2.7), (15, 23, -98, 3.4), (34, 25.5, -100, 3.2), (-46, 26, -100, 3.4)):                                                                                              # nubes gordas de primavera
        for i in range(13): a = i*2.4; e = r.uniform(.55, 1.25)*(1 - .035*i); bola(m, V(x + math.cos(a)*s*(.35 + .15*i), y + abs(math.sin(a*1.3))*s*.62, z + math.sin(a)*s*.4), (s*e*1.15, s*e*.82, s*e), lambda u, kk, cc, nn: mz(rgb('b9cfea'), V(1, 1, 1), min(1, max(0, .50 + .55*nn[1] - .25*nn[0]))), 'Nube', n=10, jit=.05)
    return junta(*L, F.de_modelo(m))

def tulipan(m, p, h, az, col, k=1.0):
    g = V(az.uniform(-.06, .06), 0, az.uniform(-.05, .05)); t = p + Y*h + g; m.tubo([p - Y*.02, mz(p, t, .5) + g*.3, t], [.009*k, .008*k, .007*k], HOJA[3], n=5); u = uni(Y + g*1.2); S, N = marco(u, X)
    for q, (n, r, L, ab) in enumerate(((3, .020, .105, .16), (3, .026, .112, .26))):
        for i in range(n): a = 2*math.pi*(i + .5*q)/n; e = S*math.cos(a) + N*math.sin(a); R.petalo(m, t + e*r*k*.5, uni(u + e*ab), uni(e - u*.1), L*k, .042*k, mz(col[1], TIERRA[2], .10), col[0], dobla=.20, forma=((0, .45), (.25, .95), (.50, 1.0), (.75, .72), (1, .06)))
    for s in (1, -1): d = V(s*.35, 1, az.uniform(-.2, .3)); m.mechon(p, uni(d), h*az.uniform(.75, 1.0), .024*k, .007, HOJA[3], HOJA[1], arriba=uni(V(s, .3, .4)), dobla=(s*.06, -.02, 0), quilla=.5, perfil=((0, .6), (.35, 1), (.75, .65), (1, .04)))
def dedal(m, p, h, az, k=1.0):
    """Dedal de oro, la flor naranja que en primavera llena los cerros."""
    t = p + Y*h + V(az.uniform(-.04, .04), 0, az.uniform(-.03, .03)); m.tubo([p - Y*.02, t], [.006, .005], HOJA[3], n=4); u = uni(V(az.uniform(-.35, .35), 1, .55)); R.flor(m, t, u, .052*k, 4, FLOR[4], CAMPO[2][0], CAMPO[2][1], abre=.62, w=.80)
def lavanda(m, p, h, az, k=1.0):
    d = uni(V(az.uniform(-.22, .22), 1, az.uniform(-.16, .16))); m.tubo([p - Y*.02, p + d*h], [.005, .004], HOJA[2], n=4)
    for j in range(7): q = p + d*(h - .015*j*k); [m.gema(q + V(math.cos(a), 0, math.sin(a))*(.010 + .0012*j)*k, uni(V(math.cos(a), .7, math.sin(a))), .0100*k, .014*k, mz(CAMPO[0][1], CAMPO[0][0], az.random()), 'Tela', n=4) for a in (j, j + 2.1, j + 4.2)]
def margara(m, p, h, az, k=1.0):
    t = p + Y*h + V(az.uniform(-.04, .04), 0, az.uniform(-.03, .03)); m.tubo([p - Y*.02, t], [.007, .006], HOJA[3], n=4); R.margarita(m, t, uni(V(az.uniform(-.35, .35), .85, .75)), .055*k, 9)
def monton(m, x, z, r, que, az):
    """Aquí enterró algo. Seguro que se acuerda. Casi seguro."""
    y = suelo_alto(x, z) - .02; n = 13; K = [1 + az.uniform(-.10, .10) for _ in range(n)]; an = lambda k, h: np.array([V(x + math.cos(t)*r*k*K[i], y + h*r + az.uniform(-.008, .008), z + math.sin(t)*r*k*K[i]*.92) for i, t in enumerate(2*math.pi*j/n for j in range(n))]); m.loft([an(1.08, 0), an(1.0, .16), an(.78, .40), an(.48, .56), an(.12, .60)], lambda u, k, c, nn: mz(TIERRA[3], TIERRA[0], min(1, max(0, .30 + .45*nn[1] + .2*nn[2] + az.uniform(-.10, .10)))), 'Pelo', jit=.08)
    for i in range(9): a = az.uniform(0, 6.28); s = az.uniform(.012, .028); q = r*az.uniform(1.0, 1.45); m.gema(V(x + math.cos(a)*q, suelo_alto(x + math.cos(a)*q, z + math.sin(a)*q) + s*.3, z + math.sin(a)*q), Y, s, s*.7, mz(TIERRA[2], TIERRA[0], az.random()), 'Pelo', n=6, h2=s*.3)
    t = V(x, y + r*.56, z)
    if que == 't': tulipan(m, t, .30, az, (FLOR[2], FLOR[2]*.8), 1.25); tulipan(m, t + V(.05, -.02, .03), .22, az, (FLOR[1], FLOR[2]), 1.05)
    if que == 'm': margara(m, t, .24, az, 1.6); margara(m, t + V(-.05, -.02, .02), .15, az, 1.15)
    if que == 'a': [dedal(m, t + V(a, -.02, b), h, az, 1.35) for a, b, h in ((0, 0, .22), (.06, .02, .15), (-.05, .03, .17))]
    if que == 'h': R.hueso(m, t + Y*.030, uni(V(.40, 1, .10)), uni(V(1, -.4, 0)), .250, .031); [R.hoja(m, t + V(.10, -.02, .05), uni(V(s*.8, .75, .2)), uni(V(-s*.4, .8, .5)), .075, .028, HOJA[2], HOJA[0], dobla=-.25) for s in (1, -1)]      # esta todavía no brota
def cerca(m, x0, x1, z, az):
    for i, x in enumerate(np.arange(x0, x1 + .01, .24)):
        y = suelo_alto(x, z) - .06; h = .52 + az.uniform(-.02, .02); g = az.uniform(-.03, .03); q = lambda w, hh: np.array([V(x + sx*w + g*hh, y + hh, z + sz*.020) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); m.loft([q(.058, 0), q(.058, h), q(.006, h + .10)], lambda u, k, c, n: mz(PALO[2], PALO[0], min(1, max(0, .45 - .3*n[0] + .3*n[1] + .25*n[2] + az.uniform(-.06, .06)))), 'Pelo', jit=.04)
    for hh in (.18, .40): m.tubo([V(x, suelo_alto(x, z) - .06 + hh, z - .035) for x in np.linspace(x0 - .10, x1 + .10, 9)], [.030]*9, lambda u, k, c, n: mz(PALO[3], PALO[1], .5 + .4*n[1]), 'Pelo', n=5, aplana=.6)
def aromo(m, c, h, az, ramas=17):
    """El aromo: el primero que florece, todo en bolitas amarillas."""
    c = np.asarray(c, float); m.tubo([c - Y*.4, c + V(.05, h*.25, 0), c + V(-.06, h*.5, .04), c + V(.03, h*.76, 0)], [h*.050, h*.040, h*.034, h*.022], lambda u, k, cc, n: mz(TRONCO[3], TRONCO[1], min(1, max(0, .42 - .35*n[0] + .30*n[2]))), n=9, jit=.07)
    for i in range(ramas):
        a = 2*math.pi*i/ramas + az.uniform(-.2, .2); d = V(math.cos(a), 0, math.sin(a)); r = h*az.uniform(.26, .56); o = c + Y*h*az.uniform(.52, .76); e = c + d*r + Y*h*az.uniform(.66, .98); t = mz(o, e, .55) + Y*h*.07; ram = [(0, o), (.55, t), (1, e - Y*h*.05)]; m.tubo([curva(ram, u) for u in np.linspace(0, 1, 6)], [.012*h*(1 - .75*u) for u in np.linspace(0, 1, 6)], TRONCO[2], n=5, jit=.06)
        for j in range(7):
            p = curva(ram, .42 + .58*j/6) + V(az.uniform(-.10, .10), az.uniform(-.08, .06), az.uniform(-.10, .10))*h*.4; g = uni(d*.6 - Y*az.uniform(.5, 1.0) + V(az.uniform(-.4, .4), 0, az.uniform(-.4, .4))); L = h*az.uniform(.09, .16); m.tubo([p, p + g*L], [.0022*h, .0014*h], HOJA[3], n=4)
            for q in range(9): x = p + g*L*(q/8.0) + V(az.uniform(-1, 1), az.uniform(-1, 1), az.uniform(-1, 1))*h*.013; s = h*az.uniform(.0095, .0150); bola(m, x, (s, s, s), mz(CAMPO[2][1], CAMPO[2][0], az.random()), 'Tela', n=6, jit=.06)
            for q in range(4): s_ = 1 if q % 2 else -1; e_ = uni(np.cross(g, Y + X*.3)*s_ + g*.6); m.mechon(p + g*L*(.1 + .22*q), e_, h*.045, h*.0085, h*.003, HOJA[3], HOJA[1], arriba=Y, quilla=.4, perfil=((0, .4), (.4, 1), (.8, .55), (1, .04)))

def jardin(pies=((.25, .10), (-.25, .10)), sin=()):
    R.pal('superior'); m = Modelo('Jardin', 9); H.materiales(m); R.materiales_ropa(m); m.material('Pelo', (.60, .60, .60), rug=.9); az = random.Random(9); m.pieza('Todo', (0, 0, 0)); libre = lambda x, z, k=1.25: all(math.hypot(x - a, z - b) > r*k for a, b, r, _ in MONTON)
    for x, z, r, q in MONTON: monton(m, x, z, r, q, az)
    for x, z, a, b, c in ((-2.9, -1.3, .30, .22, .26), (2.75, -1.55, .34, .26, .28), (3.6, .9, .28, .20, .24), (-3.7, 1.1, .32, .22, .28)): roca(m, V(x, suelo_alto(x, z) - .02, z), (a, b, c), az)
    if 'cerca' not in sin: cerca(m, -4.9, -1.75, -2.25, az); cerca(m, 1.70, 4.9, -2.25, az)
    if 'aromo' not in sin: aromo(m, V(4.15, suelo_alto(4.15, -2.8), -3.1), 4.7, az, 19); aromo(m, V(-6.6, -1.4, -5.2), 4.8, random.Random(3), 13)
    for x, z, n in ((-2.05, -1.85, 46), (-3.4, -1.75, 40), (2.15, -1.95, 40), (3.3, -1.7, 34), (-2.75, -.55, 22)):                                                                          # matas de lavanda
        for _ in range(n): a, r = az.uniform(0, 6.28), az.random()**.5*.30; q = V(x + math.cos(a)*r*1.4, 0, z + math.sin(a)*r); q[1] = suelo_alto(q[0], q[2]); lavanda(m, q, az.uniform(.34, .58), az, 1.45)
        mata(m, x, z, az, 9, .22)
    n = 0
    while n < 300:
        a, r = az.uniform(0, 6.28), az.uniform(.75, 4.5); x, z = r*math.cos(a), r*math.sin(a)*.92
        if z < -2.6 or not libre(x, z): continue
        mata(m, x, z, az, 5, az.uniform(.07, .18)*(1 if r > 1.3 else .55)); n += 1
    n = 0
    while n < 92:
        a, r = az.uniform(0, 6.28), az.uniform(1.10, 4.2); x, z = r*math.cos(a), r*math.sin(a)*.9
        if z < -2.1 or (0 < z < 2.3 and -.75 < x < 1.55) or not libre(x, z, 1.4): continue
        p = V(x, suelo_alto(x, z), z); k = az.uniform(.8, 1.15); c = [(FLOR[2], FLOR[2]*.8), (FLOR[1], FLOR[2]), (FLOR[3], FLOR[4]), (FLOR[0], CAMPO[4][1]), (FLOR[5], CAMPO[0][1])][n % 5]; q = n % 4
        if q == 0: tulipan(m, p, az.uniform(.18, .28), az, c, k)
        elif q == 1: margara(m, p, az.uniform(.10, .20), az, k)
        elif q == 2: dedal(m, p, az.uniform(.10, .18), az, k)
        else: t = p + Y*az.uniform(.10, .18); m.tubo([p - Y*.01, t], [.006, .005], HOJA[3], n=4); R.flor(m, t, uni(V(az.uniform(-.3, .3), .8, .7)), .046*k, 5, c[1], c[0], abre=.25)
        n += 1
    m.hornear_luz(dirs=26, dist=.6, suelo=-9); Q = F.de_modelo(m)
    T = malla(np.arange(-7.4, 7.5, .17), np.arange(-5.4, 6.4, .17), lambda P: np.array([suelo_alto(*q) for q in P]), 4); n = normal(T); c = T.mean(1); q = np.random.default_rng(6); u = q.uniform(0, 1, (len(T), 1)); C = mez(PASTO[2], PASTO[1], np.clip(.20 + u*.75 - .9*n[:, 0:1], 0, 1)); so = np.ones((len(T), 1))
    for x, z, r, _ in MONTON: k = np.exp(-((np.hypot(c[:, 0] - x, c[:, 2] - z)/(r*1.45))**4))[:, None]*.8; C = mez(C, mez(TIERRA[2], TIERRA[0], u), k)
    for x0, z0 in pies: so *= 1 - .50*np.exp(-(((c[:, 0] - x0)/.24)**2 + ((c[:, 2] - z0)/.30)**2))[:, None]
    return junta(Q, lista(T, C*.50*so))
def fondo(pies=True, sin=()):
    r = F.TMP + f"/M/jardin{'' if pies else '_sp'}{''.join('_' + s for s in sin)}.npz"; l = F.TMP + '/M/lejos.npz'
    if not os.path.exists(l): np.savez(l + '.tmp.npz', *lejos()); os.replace(l + '.tmp.npz', l)
    if not os.path.exists(r): np.savez(r + '.tmp.npz', *junta(jardin(((.25, .10), (-.25, .10)) if pies else (), sin), F.abre(l))); os.replace(r + '.tmp.npz', r)
    return F.abre(r)

def aire(n, semilla=3, caja_=((-3.4, 3.4), (.10, 3.8), (-3.0, 1.8)), k=1.0):
    az = random.Random(semilla); m = Modelo('Aire', 3); m.material('Polen', (.3, .3, .2), emis=(1.0, .88, .50), fuerza=.95); m.material('Vuela', (.60, .60, .60), emis=(.34, .15, .22), fuerza=1.0); m.pieza('A', (0, 0, 0))
    for i in range(n):
        p = V(*(az.uniform(a, b) for a, b in caja_))
        if i % 3 == 0: d = uni(V(az.uniform(-1, 1), az.uniform(-.6, .4), az.uniform(-1, 1))); m.mechon(p, d, .068*k, .026*k, .005, FLOR[2] if i % 2 else FLOR[1], FLOR[1] if i % 2 else FLOR[0], arriba=uni(V(az.uniform(-1, 1), 1, az.uniform(-1, 1))), quilla=.4, dobla=(0, .10, 0), perfil=((0, .25), (.35, .9), (.70, 1), (1, .35)), mat='Vuela')
        else: r = az.uniform(.005, .011)*k; m.gema(p, Y, r, r*1.3, V(1, 1, 1), 'Polen', n=4, jit=0, jit_p=0)
    return F.de_modelo(m)

def cielo(sol=(-.55, .42, -1), arco=(.10, -.085, 17.0)):
    """Azul de mañana, con el arcoíris que dejó la lluvia."""
    s = np.array(sol, float); s /= np.linalg.norm(s); A, M, B, P = [rgb(x) for x in ('3f94dc', '8fd0f2', 'f1fafa', 'cfe6f0')]; e0 = np.array([math.sin(arco[0]), math.sin(arco[1]), -math.cos(arco[0])]); e0 /= np.linalg.norm(e0); IRIS = np.array([rgb(x) for x in ('ff6a6a', 'ffb04a', 'ffe95e', '6fe08a', '5cc4ff', '9b7cf0')])
    def f(d):
        e = d[:, 1:2]; a = np.clip((e + .01)/.22, 0, 1); a = a*a*(3 - 2*a); b = np.clip((e - .10)/.52, 0, 1); b = b*b*(3 - 2*b); c = B*(1 - a) + M*a; c = c*(1 - b) + A*b; c = np.where(e < -.03, P, c); g = np.clip((d*s).sum(1, keepdims=True), 0, 1); c = c + rgb('fff2cc')*(g**8*.12)
        t = np.degrees(np.arccos(np.clip(d @ e0, -1, 1))); u = (arco[2] - t)/1.75; v = np.clip(u, 0, .9999)*6; i = v.astype(int); w = v - i; q = np.minimum(i + 1, 5); co = IRIS[i]*(1 - w[:, None]) + IRIS[q]*w[:, None]; k = np.clip(np.minimum(u, 1 - u)/.16, 0, 1)[:, None]*.50*np.clip((e + .02)/.10, 0, 1); return (c*(1 - k) + co*k).astype(np.float32)
    return f
def luces(clave=-36, el=44, k=1.0, contra=1.0, az_sol=205):
    L = F.luz; return dict(luces=[L(clave, el, 'fff4de', 2.15*k, True, espec=.5, deja=.10), L(az_sol, 30, 'ffdfae', 1.6*contra, True, espec=.5), L(az_sol - 60, 34, 'ffd8c8', .85*contra, solo=True), L(clave + 105, 14, 'ffd6e2', .55*k, solo=True)], cielo='e6ecf0', cielo_e=.70, suelo='f0cd92', suelo_e=.56, borde='fff2dc', borde_e=.34, refleja='f4faff', refleja_e=1.0)
NIEBLA = ('dcecf4', 12.0, 70.0, .20)
if __name__ == '__main__':                                                                                              # una mirada al lugar, con ella puesta
    f = [a for a in sys.argv[1:]]; fo = fondo(); c = [(fo, 0), (aire(150), 0)] + ([(F.pon(F.abre(F.TMP + f'/M/{f[0]}.npz'), 12), 1)] if f else [])
    F.foto(c, dict(giro=0, alt=2, dist=8.2, mira=(0, 1.3, 0), fov=30), 900, 1100, luces(), ss=1, fondo=cielo(), abre=1.6, centro=(0, 1.2, 0), radio=3.4, niebla=NIEBLA, glow=.55, satura=1.08).save('/tmp/jardin.jpg', quality=90)
