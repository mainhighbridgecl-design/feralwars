"""El rival de la película de Ocho: el que sigue. El mismo muñeco de entrenamiento de la Pantera (pantera_rival.py), con una raya vacía cosida en el pecho: la que a Ocho le falta.

Mide lo mismo que un gato del juego y usa el mismo esqueleto y las mismas posturas que caracol_rival.py:

    g = Retador(); q = g.cosas(pose(...), antes=None)
Caras: ojos 0 tranquilo, 1 susto, 2 decidido, 3 cerrados, 4 feliz, 5 equis; boca 0 raya, 1 sonrisa, 2 dientes apretados, 3 ondulada, 4 redonda, 5 grito.
"""
import math
import numpy as np
from tigre_formas import *
from prismas import Modelo
import caracol_rival as R
from caracol_rival import *
from caracol_rival import K as U          # un vóxel del juego, en bloques
ARP = C_('#e2c48c', '#c9a468', '#a67f45', '#7a5a30'); AZ = C_('#5fa8ff', '#2f7be0', '#1f57ac', '#143a78'); PAJ = C_('#ffe08a', '#e8bd55', '#b98a34'); HIL = rgb('#4a2f1c'); ROJ = rgb('#c5281e'); BLA = rgb('#f6efdf')
_ar = lambda u, k, c, n: mz(mz(ARP[2], ARP[1], lim_(.55 + .6*float(n[1]))), ARP[0], lim_(float(n[1])*1.2 - .1)); _az = lambda u, k, c, n: mz(mz(AZ[2], AZ[1], lim_(.55 + .6*float(n[1]))), AZ[0], lim_(float(n[1])*1.3 - .3))
def _paja(m, p, d, L=.10, n=7, abre=.55, w=.0075, sem=0):
    """Un manojo de paja que se escapa por la costura."""
    az = np.random.default_rng(sem + 5); d = uni(d); S, N = marco(d, Y if abs(d[1]) < .9 else X)
    for i in range(n): a = TAU*i/n + az.uniform(-.3, .3); o = S*math.cos(a) + N*math.sin(a); m.mechon(np.asarray(p, float) + o*.010, uni(d + o*abre*az.uniform(.3, 1.1)), L*az.uniform(.65, 1.15), w, w*.6, PAJ[2], PAJ[i % 2], arriba=o, mat='Cuerda', dobla=o*.10 - Y*.10, perfil=((0, .8), (.6, 1), (1, .3)))
def _punt(m, P, n, L=.030, w=.0042):
    """Puntadas atravesadas sobre una costura. P: camino, n: hacia afuera."""
    m.tubo([np.asarray(p, float) for p in P], [w*.6]*len(P), HIL, 'Cuerda', n=4)
    for i in range(1, len(P) - 1): t = uni(np.asarray(P[i + 1], float) - np.asarray(P[i - 1], float)); s = uni(np.cross(n, t)); p = np.asarray(P[i], float) + np.asarray(n)*w; m.tubo([p - s*L*.5, p + np.asarray(n)*w*.6, p + s*L*.5], [w, w, w], HIL, 'Cuerda', n=4)
def modelo():
    m = Modelo('Retador', 9); m.jit, m.jit_p = .05, .05; materiales(m); p = R._piv(7.5); o = {}
    def pz(n): m.pieza(n, tuple(p.get(n, p['cabeza'])))
    # cuerpo: un saco relleno, con faja azul y el número
    pz('cuerpo'); se = [(.405, .190, .150), (.44, .235, .185), (.56, .255, .195), (.70, .262, .200), (.84, .270, .196), (.94, .250, .175), (1.00, .165, .125)]; m.loft([ovalo(V(0, y, 0), X, Z, a, b, n=16, p=2.6) for y, a, b in se], _ar, 'Tela', jit=.05)
    m.loft([ovalo(V(0, y, 0), X, Z, a, b, n=16, p=2.6) for y, a, b in ((.455, .250, .200), (.462, .262, .212), (.545, .272, .216), (.552, .262, .204))], _az, 'Saten', (False, False), jit=.04); m.mechon(V(.20, .50, .16), uni(V(.3, -1, .35)), .20, .030, .008, AZ[2], AZ[1], arriba=V(.3, 0, 1), mat='Saten', perfil=((0, .8), (.7, 1), (1, .8)))
    fr = lambda x, y, h=0.0: (lambda q: V(q[0], y + .74, q[1]))((lambda a, b: (x, b*(1 - min(.97, abs(x)/a)**2.6)**(1/2.6) + h))(.264, .199)); HV_ = por([(0, -.150), (.040, -.075), (.052, .010), (.038, .100), (0, .185), (-.038, .100), (-.052, .010), (-.040, -.075), (0, -.150)], 49); [m.tubo([fr(*HV_[i], .004), fr(*HV_[i + 1], .004), fr(*HV_[i + 2], .004)], [.0085]*3, MA2, 'Tela', n=5, jit=.03) for i in range(0, 48, 3)]; _punt(m, [fr(-.19, .155 + .008*math.sin(i*1.9), .002)*V(0, 1, 1) + V(-.17 + .085*i, 0, 0) for i in range(5)], Z)
    [_paja(m, V(x, y, z), V(dx, dy, dz), L, 7, .6, sem=i) for i, (x, y, z, dx, dy, dz, L) in enumerate(((.20, .98, .05, .8, .9, .3, .11), (-.19, .97, .02, -.8, .9, .2, .10), (-.235, .63, .10, -1, .2, .5, .08), (.10, .42, .17, .4, -.6, .9, .08)))]; m.tubo([V(0, .47, -.19), V(0, .72, -.215), V(0, .95, -.18)], [.007]*3, HIL, 'Cuerda', n=4)
    # cabeza: redonda, con casco de sparring
    pz('cabeza'); c = V(0, 1.335, .01); bola(m, c, (.335, .315, .300), _ar, 'Tela', n=18, p=2.35, filas=(-.97, -.80, -.52, -.18, .18, .52, .80, .97), jit=.04); m.loft([ovalo(V(0, y, 0), X, Z, a, a*.86, n=12) for y, a in ((.985, .15), (1.06, .17))], _ar, 'Tela', jit=.05); _paja(m, V(.10, 1.02, .13), V(.5, -.2, 1), .07, 6, .7, sem=11); _paja(m, V(-.12, 1.02, -.10), V(-.6, -.1, -1), .09, 7, .7, sem=12)
    for a0, a1 in ((108, 252),): m.loft([np.array([c + V(.352*math.sin(math.radians(a))*math.cos(math.radians(e)), .330*math.sin(math.radians(e)), .318*math.cos(math.radians(a))*math.cos(math.radians(e))) for a in np.linspace(a0, a1, 13)] + [c + V(.33*math.sin(math.radians(a))*math.cos(math.radians(e)), .31*math.sin(math.radians(e)), .298*math.cos(math.radians(a))*math.cos(math.radians(e))) for a in np.linspace(a1, a0, 13)]) for e in np.linspace(-34, 58, 8)], _az, 'Saten', jit=.04)
    fre = [c + V(.345*math.sin(math.radians(a)), .172 + .02*math.cos(math.radians(a*2)), .306*math.cos(math.radians(a))) for a in np.linspace(-118, 118, 21)]; m.loft([ovalo(q, uni(V(q[0], 0, q[2])), Y, .034, .058, n=8, p=2.8) for q in fre], _az, 'Saten', jit=.04)
    for s in (1, -1): m.tubo([c + V(s*.338, .16, .02), c + V(s*.362, .0, .06), c + V(s*.335, -.17, .08), c + V(s*.22, -.285, .11)], [.036, .042, .036, .020], _az, 'Saten', n=8, jit=.04)
    m.tubo([c + V(-.22, -.285, .11), c + V(0, -.315, .13), c + V(.22, -.285, .11)], [.018]*3, AZ[2], 'Saten', n=6)
    for k in range(3): q = np.asarray(fre[4 + 6*k]); m.gema(q + uni(V(q[0], 0, q[2]))*.030, uni(V(q[0], 0, q[2])), .020, .012, BLA, 'Tela', n=7, h2=.004)
    # una oreja de gato y una de perro
    m.mechon(c + V(-.215, .245, .0), uni(V(-.30, 1, -.05)), .235, .098, .042, ARP[1], ARP[2], arriba=Z, mat='Tela', perfil=((0, 1), (.35, .92), (.75, .50), (1, .06))); m.mechon(c + V(-.215, .262, .030), uni(V(-.30, 1, -.02)), .165, .058, .016, rgb('#d98a86'), rgb('#b9625f'), arriba=Z, mat='Tela', perfil=((0, 1), (.4, .85), (1, .06)))
    m.mechon(c + V(.225, .270, .0), uni(V(.95, .55, .15)), .270, .080, .036, ARP[2], ARP[3], arriba=Y, dobla=V(.10, -1.05, .10), mat='Tela', perfil=((0, .75), (.35, 1.05), (.75, 1), (1, .40))); _punt(m, [c + V(-.05 + .012*i, .318 - .004*i*i, .02 - .05*i) for i in range(4)], Y)
    # brazos con guantes; piernas de arpillera amarrada
    for l, s in (('d', 1), ('i', -1)):
        a, b = p['brazo_' + l], p['antebrazo_' + l]; pz('brazo_' + l); m.tubo([a + V(-s*.075, .015, 0), a + V(-s*.02, .030, 0), a - Y*.02, mz(a, b, .5), b - Y*.03], [.050, .080, .088, .080, .074], _ar, 'Tela', n=11, jit=.05); aro(m, a - Y*.075, Y, .082, .012, HIL, 'Cuerda', n=12, n2=5); _paja(m, a + V(s*.05, .045, 0), V(s, .9, 0), .08, 6, .7, sem=20 + s)
        pz('antebrazo_' + l); m.tubo([b + Y*.02, b - Y*.06, b - Y*.115], [.070, .074, .070], _ar, 'Tela', n=11, jit=.05); m.loft([ovalo(b - Y*y, X, Z, r_, r_*1.02, n=12, p=2.4) for y, r_ in ((.095, .082), (.105, .094), (.150, .094), (.158, .084))], BLA, 'Tela', jit=.03); bola(m, b + V(0, -.255, .018), (.118, .125, .128), _az, 'Saten', n=13, p=2.6, jit=.04); bola(m, b + V(-s*.105, -.225, .060), (.044, .070, .050), _az, 'Saten', n=9, jit=.04); m.tubo([b + V(s*.119, -.32, .05), b + V(s*.124, -.25, .07), b + V(s*.108, -.18, .08)], [.006]*3, BLA, 'Tela', n=4)
        h, k_, t = p['pierna_' + l], p['pie_' + l], p['planta_' + l]; pz('pierna_' + l); m.tubo([h + Y*.04, h - Y*.05, k_ + Y*.03, k_ - Y*.03], [.092, .108, .090, .080], _ar, 'Tela', n=12, jit=.05); aro(m, mz(h, k_, .55), Y, .100, .011, HIL, 'Cuerda', n=12, n2=5)
        pz('pie_' + l); m.tubo([k_ + Y*.02, mz(k_, t, .5), t + Y*.0], [.080, .078, .072], _ar, 'Tela', n=11, jit=.05); aro(m, mz(k_, t, .45), Y, .080, .010, AZ[1], 'Saten', n=12, n2=5); pz('planta_' + l); m.loft([ovalo(V(t[0], y, .030), X, Z, a_, b_, n=12, p=2.5) for y, a_, b_ in ((.002, .082, .112), (.030, .092, .122), (.075, .080, .100), (.100, .055, .060))], _ar, 'Tela', jit=.05); _paja(m, t + V(0, -.02, .13), V(0, .2, 1), .05, 5, .8, sem=30 + s)
    q = p['cola']; pz('cola'); m.act = 'cola'; soga(m, [q + V(0, 0, .03), q + V(0, .04, -.13), q + V(0, .16, -.25), q + V(0, .32, -.29)], .024, [ARP[0], ARP[1], ARP[2]]); _paja(m, q + V(0, .32, -.29), V(0, 1, -.1), .09, 8, .5, sem=40)
    # las caras: botones e hilo
    Fz = lambda x, y, h=0.0: V(x, c[1] + y, c[2] + .300*math.sqrt(max(.02, 1 - (abs(x)/.335)**2.35 - (abs(y)/.315)**2.35)) + h); hilo = lambda P, w=.011: m.tubo([Fz(x, y, .006) for x, y in P], [w]*len(P), HIL, 'Cuerda', n=5)
    def boton(x, y, r, aro_=None):
        q = Fz(x, y, .004); n = uni(Fz(x, y, 1) - c + V(0, 0, 2)); None if aro_ is None else aro(m, q, n, r*1.32, .012, aro_, 'Tela', n=14, n2=5); m.loft([ovalo(q + n*z, X, Y, r*k, r*k, n=14, p=2) for z, k in ((0, 1), (.014, 1), (.020, .82))], rgb('#1c1722'), 'Gema', (False, True), jit=.02); [m.gema(q + n*.022 + V(dx*r*.34, dy*r*.34, 0), n, r*.13, .003, ARP[0], 'Cuerda', n=6, h2=.001) for dx in (1, -1) for dy in (1, -1)]; m.gema(q + n*.021 + V(-r*.36, r*.50, 0), n, r*.16, .004, BLANCO, 'Brillo', n=6, h2=.001)
    for k in range(6):
        m.pieza(f'ojos{k}', tuple(p['cabeza']))
        for s in (1, -1):
            x, y = s*.140, .010
            if k in (0, 2): boton(x, y, .058)
            if k == 1: boton(x, y + .01, .050, BLA)
            if k == 0: hilo([(x - .05, y + .098), (x, y + .108), (x + .05, y + .098)])
            if k == 1: hilo([(x - s*.055, y + .135), (x, y + .128), (x + s*.055, y + .105)])
            if k == 2: hilo([(x - s*.070, y + .062), (x, y + .092), (x + s*.060, y + .112)], .015)
            if k == 3: hilo([(x - .055, y), (x, y - .012), (x + .055, y)], .012)
            if k == 4: hilo([(x - .055, y - .02), (x, y + .035), (x + .055, y - .02)], .012)
            if k == 5: hilo([(x - .046, y - .046), (x + .046, y + .046)], .014); hilo([(x - .046, y + .046), (x + .046, y - .046)], .014)
        m.pieza(f'boca{k}', tuple(p['cabeza']))
        if k == 0: hilo([(-.06, -.125), (0, -.130), (.06, -.125)])
        elif k == 1: hilo([(-.09, -.105), (-.04, -.140), (.04, -.140), (.09, -.105)])
        elif k == 2: hilo([(-.095, -.125), (.095, -.125)], .012); [hilo([(x, -.100), (x, -.150)], .008) for x in np.linspace(-.075, .075, 6)]
        elif k == 3: hilo([(-.10, -.120), (-.06, -.145), (-.02, -.115), (.02, -.145), (.06, -.115), (.10, -.140)])
        else: a, b = (.036, .040) if k == 4 else (.082, .070); y = -.130 if k == 4 else -.145; Q = [(a*math.cos(t), y + b*math.sin(t)) for t in np.linspace(0, TAU, 15)[:-1]]; mancha(m, Fz, Q, rgb('#5a1520'), 'Tela', .006, centro=(0, y)); hilo(Q + [Q[0]], .009); k == 5 and mancha(m, Fz, [(a*.62*math.cos(t), y - b*.42 + b*.42*math.sin(t)) for t in np.linspace(0, TAU, 11)[:-1]], rgb('#e0637a'), 'Tela', .010, centro=(0, y - b*.42))
    [m.gema(Fz(s*.215, -.075, .004), uni(V(s*.5, 0, 1)), .040, .006, rgb('#e08a7a'), 'Tela', n=8, h2=.002) for s in (1, -1)]; return m
class Retador(R.Jugador):
    def __init__(s):
        import pantera_luz as L
        m = modelo(); s.P = R._piv(7.5); s.partes, s.caras = {}, {}; nom = list(m.mats); nu = {n: i for i, n in enumerate(nom)}; s.nombres = nom
        for n in m.orden:
            T, C, E, M = [], [], [], []; pv = m.piezas[n]['pivote']
            for p, nor, c, mt in m.piezas[n]['caras']:
                q = m.mats[mt]; b = np.asarray(c)*np.asarray(q['base'])*2.0; e = np.asarray(q['emis'] if q['emis'] is not None else (0, 0, 0), float)*q['fuerza']
                for a in range(1, len(p) - 1): T.append((p[0] - pv, p[a] - pv, p[a + 1] - pv)); C.append(b); E.append(e); M.append(nu[mt])
            r = (np.array(T, float).reshape(-1, 3, 3), np.array(C, float).reshape(-1, 3), np.array(E, float).reshape(-1, 3), np.array(M, int))
            if n[:4] in ('ojos', 'boca'): s.caras[n[:4], int(n[4])] = r
            else: s.partes[n] = r
    def _lugar(s, p):
        M, R0 = s.marcos(p); D = R0 @ np.diag(np.asarray(p['s'], float)) @ R0.T; return [((D @ M[n][0]).T, M[n][1], q) for n, q in list(s.partes.items()) + [('cabeza', s.caras['ojos', int(p['ojos'])]), ('cabeza', s.caras['boca', int(p['boca'])])]]
    def cosas(s, p, antes=None):
        """El muñeco en esa postura, para pantera_luz. antes: la postura del cuadro anterior."""
        import pantera_luz as L
        A = s._lugar(p); ti = np.asarray(p['tinte'], float); q = L.Cosas(np.concatenate([P @ R_ + x for R_, x, (P, *_) in A]), np.concatenate([c*ti for *_, (P, c, e, me) in A]), np.concatenate([e for *_, (P, c, e, me) in A]), np.concatenate([me for *_, (P, c, e, me) in A]), s.nombres)
        if antes is not None: B = s._lugar(dict(antes, ojos=p['ojos'], boca=p['boca'])); q.Tp = L.f32(np.concatenate([P @ R_ + x for R_, x, (P, *_) in B]))
        return q
