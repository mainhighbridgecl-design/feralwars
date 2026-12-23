"""Saeta, la garza arquera que vive en el nido de Astarco: su piel y sus huesos, en su propia medida (las patas en el origen, mira hacia +z).
Astarco (astarco.py) la achica y la para en el nido. Los pedazos de cuerpo, plumas, telas y joyas salen de arquero.py; acá se dice de qué hueso es cada uno.

En reposo tiene los brazos-ala abiertos a los lados, las dos patas en el suelo y el arco sin tensar en la mano izquierda: nadie la ve así, es para doblarla bien.
Las alas: cinco puntos por brazo (G_Plu_R_1 a 5, del hombro a la muñeca). Cada pluma va entre los dos que tiene más cerca, así el abanico se abre y se cierra parejo.
"""
import sys
from arquero import *
from carne import Reparto

H0, B, X_ = V(0, .985, 0), V(0, 1.270, .006), X
CUE = [B + V(0, .040, 0), V(0, 1.375, .055), V(0, 1.465, .096), V(0, 1.555, .084), V(0, 1.640, .032), V(0, 1.725, -.004), V(0, 1.800, .012), V(0, 1.838, .050)]
HO, HR, EC = V(0, 1.858, .077), rx(math.radians(-9)), 1.42
PUN = {}          # puntos de los brazos: hombro, codo, muñeca y mano
for l, q in (('R', 1), ('L', -1)):
    S = B + X*q*.108 + Y*.012; E = S + uni((q*.80, -.58, .06))*.272; d2 = uni((q*.70, -.50, .50)); W = E + d2*.288; PUN[l] = dict(S=S, E=E, W=W, u=d2, M=W + d2*(.080 if q > 0 else .066))
def marco_mano(l): u = PUN[l]['u']; w = uni(Y - u*u[1]); return np.stack([np.cross(w, u), w, u], 1)          # columnas: de lado, hacia arriba, hacia el blanco
MANO0 = {l: marco_mano(l) for l in 'RL'}; G0 = PUN['L']['M']; W0, U0 = MANO0['L'][:, 1], MANO0['L'][:, 2]
LARGOS = (1.18, .86); KA = [(0, 0), (.10, .020), (.26, .010), (.42, -.045), (.55, -.105), (.63, -.140), (.675, -.140), (.705, -.112), (.715, -.080)]
def pala(k): z = LARGOS[k]; q = 1 if k == 0 else -1; return fina([G0 + W0*(q*a*z) + U0*b*(.5 + .5*z) for a, b in KA], 40)
PALA = [pala(0), pala(1)]; TIP = [PALA[0][36], PALA[1][36]]; _f = ((G0 - TIP[1]) @ W0)/((TIP[0] - TIP[1]) @ W0); CUERDA = TIP[1] + (TIP[0] - TIP[1])*_f          # el medio de la cuerda, a la altura del mango
FLE = V(0, 1.250, .250); LFLE = .790          # la flecha: nace en la muesca y va hacia +z
BRA = {l: fina([PUN[l][k] for k in 'SEW'], 40) for l in 'RL'}; TPLU = (.05, .27, .50, .75, 1.0)
en_brazo = lambda l, t: mz(BRA[l][min(38, int(t*39))], BRA[l][min(38, int(t*39)) + 1], t*39 - min(38, int(t*39)))
def di_pluma(l, t): q = 1 if l == 'R' else -1; return uni(V(q*(-.12 + .42*t), -.92 + .20*t, -.40 - .22*t))          # hacia dónde caen las plumas en reposo
def nor_ala(l): return uni(V(.34*(1 if l == 'R' else -1), .40, -.69))          # el lado de arriba del ala
FALDA = ((0.0, .22, .044), (.80, .32, .054), (-.80, .32, .054), (1.66, .39, .056), (-1.66, .39, .056), (2.58, .43, .054), (-2.58, .43, .054))          # (hacia dónde, largo, ancho)
MU = {l: [H0 + V(q*.030, -.030, -.010), V(q*.044, .860, -.024), V(q*.046, .735, -.032)] for l, q in (('R', 1), ('L', -1))}
ZA = {l: [V(q*.046, .760, -.031), V(q*.047, .478, -.044), V(q*.047, .030, .000)] for l, q in (('R', 1), ('L', -1))}
_L = en(HO, HR, EC); CRE = fina([_L((0, .022, -.058)), _L((0, .040, -.180)), _L((0, .034, -.320)), _L((0, -.030, -.460))], 30)

# ------------------------------------------------------------------ huesos: nombre -> (dónde, madre)
H = {'Garza': (H0, None), 'G_Pecho': (V(0, 1.130, 0), 'Garza'), 'G_Cuello_1': (CUE[1], 'G_Pecho'), 'G_Cuello_2': (V(0, 1.505, .094), 'G_Cuello_1'), 'G_Cuello_3': (V(0, 1.665, .018), 'G_Cuello_2'), 'G_Cabeza': (V(0, 1.825, .036), 'G_Cuello_3'),
     'G_Pico': (_L((0, -.0085, .056)), 'G_Cabeza'), 'G_Cresta_1': (CRE[0], 'G_Cabeza'), 'G_Cresta_2': (CRE[12], 'G_Cresta_1'), 'G_Egreta': (V(0, 1.375, .095), 'G_Pecho'), 'G_Cola': (H0 + V(0, -.050, -.110), 'Garza')}
for l, q in (('R', 1), ('L', -1)):
    p = PUN[l]; H.update({f'G_Ojo_{l}': (_L(OJ_G['c']*(q, 1, 1)), 'G_Cabeza'), f'G_Parpado_{l}': (_L(OJ_G['c']*(q, 1, 1)), 'G_Cabeza'), f'G_Brazo_{l}': (p['S'], 'G_Pecho'), f'G_Ante_{l}': (p['E'], f'G_Brazo_{l}'), f'G_Mano_{l}': (p['W'], f'G_Ante_{l}')})
    for k, t in enumerate(TPLU): H[f'G_Plu_{l}_{k + 1}'] = (en_brazo(l, t), f'G_Brazo_{l}' if k < 3 else f'G_Ante_{l}')
    H[f'G_Pata_{l}_1'] = (V(q*.044, .950, -.014), 'Garza'); H[f'G_Pata_{l}_2'] = (ZA[l][1], f'G_Pata_{l}_1'); H[f'G_Dedos_{l}'] = (ZA[l][2], f'G_Pata_{l}_2')
def _falda(i, t): a, La, wi = FALDA[i]; r = V(math.sin(a), 0, math.cos(a)); p = V(0, 1.034, 0) + r*(.112 if abs(r[2]) > .6 else .118); return p + V(0, .012, 0) - Y*(La + .012)*t + r*(.020 + .085*math.sin(min(1, t*1.15)*math.pi*.62))
for i in range(7): H[f'G_Falda_{i + 1}_1'] = (_falda(i, .03), 'Garza'); H[f'G_Falda_{i + 1}_2'] = (_falda(i, .48), f'G_Falda_{i + 1}_1')
MOÑO = H0 + V(0, .085, -.112)
def _cinta(q, t): return np.array(curva([(0, MOÑO), (.18, MOÑO + V(q*.022, -.030, -.050)), (.45, MOÑO + V(q*.040, -.150, -.075)), (.75, MOÑO + V(q*.046, -.300, -.060)), (1, MOÑO + V(q*.060, -.440, -.080))], t))
for l, q in (('R', 1), ('L', -1)): H[f'G_Cinta_{l}_1'] = (_cinta(q, .06), 'Garza'); H[f'G_Cinta_{l}_2'] = (_cinta(q, .52), f'G_Cinta_{l}_1')
H.update({'Arco': (G0, 'G_Mano_L'), 'Arco_A': (G0 + W0*.22*LARGOS[0] + U0*.015, 'Arco'), 'Arco_B': (G0 - W0*.22*LARGOS[1] + U0*.015, 'Arco'), 'Cuerda': (CUERDA, 'Arco'), 'Flecha': (FLE, 'G_Pecho')})


def tira(huesos, L, pivotes, ancho):
    """Pesos a lo largo de una línea: cada hueso manda en su tramo y cambia al otro en cada pivote, en «ancho» bloques hacia cada lado."""
    L = np.asarray(L, float); T = np.linalg.norm(np.diff(L, axis=0), axis=1).sum(); c = dlin(np.asarray(pivotes, float), L)[1]*T; an = np.broadcast_to(np.asarray(ancho, float), (len(c),))
    def f(P):
        x = dlin(P, L)[1]*T; S = [sm(a - w, a + w, x) for a, w in zip(c, an)]; W = np.zeros((len(P), len(huesos))); resta = np.ones(len(P))
        for i, s_ in enumerate(S): W[:, i] = resta*(1 - s_); resta = resta*s_
        W[:, len(S)] = resta; return list(huesos), W
    return f
solo = lambda h: (lambda P: ([h], np.ones((len(P), 1))))
def mezcla(**k): h = list(k); w = np.array([list(k.values())], float); return lambda P: (h, np.repeat(w, len(P), 0))


def construir(h=.0110):
    m = Esculpido('Saeta', 5); m.jit = m.jit_p = .0; materiales(m); [m.pieza(n, p, pa) for n, (p, pa) in H.items()]; f, s_ = Z, X
    T_ = Carne(); T_.huevo(mz(H0, B, .50), (.104, .190, .094), rx(.08), 0); T_.huevo(H0 - f*.015 - Y*.02, (.100, .100, .102), None, .06); T_.huevo(B + f*.012, (.112, .090, .092), None, .06); T_.tubo([H0 - f*.05 - Y*.02, H0 - f*.16 - Y*.075], [.075, .034], .05)
    rc = [.086, .066, .052, .045, .041, .039, .040, .038]; KU = Carne().tubo(CUE, rc, 0, n=40); KC = Carne(); craneo_g(KC, HO, HR, EC); SB = T_.copia(); BR_, MS = {}, {}
    for l in 'RL': p = PUN[l]; SB.tubo([p['S'], mz(p['S'], p['E'], .45), p['E']], [.060, .046, .036], .045, n=14); BR_[l] = Carne().tubo([p['S'], mz(p['S'], p['E'], .45), p['E'], mz(p['E'], p['W'], .30), mz(p['E'], p['W'], .80), p['W']], [.058, .044, .034, .036, .025, .022], 0, n=22); MS[l] = Carne().tubo(MU[l], [.074, .054, .026], 0, n=14)
    c = T_.copia(); c.tubo(CUE, rc, .05, n=40); CN = c.copia(); craneo_g(CN, HO, HR, EC)
    for l in 'RL': p = PUN[l]; c.tubo([p['S'], mz(p['S'], p['E'], .45), p['E'], mz(p['E'], p['W'], .30), mz(p['E'], p['W'], .80), p['W']], [.058, .044, .034, .036, .025, .022], .045, n=22)
    craneo_g(c, HO, HR, EC); [c.tubo(MU[l], [.074, .054, .026], .05, n=14) for l in 'RL']
    W = Reparto([(T_, tira(['Garza', 'G_Pecho'], [H0 - Y*.1, H0, B, B + Y*.1], [H['G_Pecho'][0]], .075)), (KU, tira(['G_Pecho', 'G_Cuello_1', 'G_Cuello_2', 'G_Cuello_3', 'G_Cabeza'], CUE, [H[f'G_Cuello_{k}'][0] for k in (1, 2, 3)] + [H['G_Cabeza'][0]], (.040, .065, .065, .030))), (KC, solo('G_Cabeza'))]
                + [(BR_[l], tira(['G_Pecho', f'G_Brazo_{l}', f'G_Ante_{l}'], [B + V(0, .012, 0), PUN[l]['S'], PUN[l]['E'], PUN[l]['W']], [PUN[l]['S'], PUN[l]['E']], (.040, .034))) for l in 'RL'] + [(MS[l], tira(['Garza', f'G_Pata_{l}_1'], [H0 + V(0, .06, 0)] + MU[l], [H[f'G_Pata_{l}_1'][0]], .045)) for l in 'RL'], .016)
    P, T, N = malla_doble(c, h, [(HO + V(-.12, -.11, -.15), HO + V(.12, .12, .19), h*.38)]); loc = lambda P: (np.asarray(P) - HO) @ HR/EC
    def color(P, N):
        P = np.asarray(P, float); y = P[:, 1]; col = np.repeat(C['G0'][None], len(P), 0)*1.0; q = loc(P); q_ = q*(1, 1, 1); q_[:, 0] = np.abs(q_[:, 0]); at = (np.linalg.norm(q, axis=1) < .16)
        lomo = sm(-.2, .6, -((P - B) @ f)/.09)*(y > .85)*(y < 1.36)*(1 - sm(1.30, 1.38, y))*(np.abs(P[:, 0]) < .13); col = col*(1 - lomo[:, None]) + C['AZ1']*lomo[:, None]
        d, _ = dlin(q_, np.array([(.020, .026, .082), (.034, .040, .052), (.042, .040, .010), (.036, .024, -.034), (.012, .004, -.078)])); k = (1 - sm(.0110, .0140, d))*at; col = col*(1 - k[:, None]) + NEG*k[:, None]
        d, _ = dlin(q_, np.array([(.044, .008, .012), (.043, .010, -.008), (.038, .014, -.026)])); k = (1 - sm(.0040, .0065, d))*at; col = col*(1 - k[:, None]) + C['CO1']*k[:, None]
        k = sm(.050, .070, q[:, 2])*at*.9; col = col*(1 - k[:, None]) + C['PI0']*k[:, None]; return col
    PE = Peinado([(np.array(CUE)[::-1], .05, X), ([H0 - Y*.05, H0, B], .11, X)] + [([PUN[l][k] for k in 'SEW'], .04, Y) for l in 'RL'] + [(MU[l], .05, X) for l in 'RL'])
    m.piel(P, T, N, color, uv=PE(P, T), uv2=lambda P, N: np.stack([np.ones(len(P)), np.full(len(P), -.8)], 1), base=.66, peso=W)
    cabeza(m); alas(m); cuerpo_y_ropa(m, c, T_, CN, SB, W); arma(m); patas(m, T_); return m


def cabeza(m):
    L = en(HO, HR, EC); m.en('G_Cabeza'); ojos_r(m, HO, HR, EC, 1, OJ_G, 'NE1', 5, ('G_Ojo_', 'G_Parpado_', None), 'G_Cabeza', [NEG*1.15, NEG*.9]); pico(m, HO, HR, EC, huesos=('G_Cabeza', 'G_Pico')); m.en('G_Cabeza')
    # la cresta: plumas negras larguísimas, con punta granate y cuentas de oro
    pc = tira(['G_Cabeza', 'G_Cresta_1', 'G_Cresta_2'], CRE, [CRE[1], CRE[12]], (.012, .070))
    with m.con(peso=pc):
        for k, (x, la, al, cu) in enumerate(((-.013, .50, .10, 1), (.013, .56, .07, 1), (0, .42, .15, 0), (-.022, .34, .02, 0), (.022, .37, .00, 0), (-.006, .30, .19, 0), (.008, .27, .21, 0))):
            p = L((x, .018 + .10*al*.2, -.062)); v = HR @ uni(V(x*6, .10 + al, -1)); Q = [p + v*(-.02), p + v*la*.30 + V(0, .030, 0), p + v*la*.62 + V(x*1.2, .012 - .02*al, 0), p + v*la*.92 + V(x*2.4, -.050 - .05*(1 - al), 0)]; penacho(m, Q, .0092 if k < 3 else .0080, NEG, C['CO1'] if cu else C['AZ2'], f'cr{k}', nb=16)
            if cu:
                i = 14; Qf = fina(Q, 22); d = uni(Qf[i + 1] - Qf[i - 1]); S_, N_ = marco(d, Y)
                with m.con(suav=.9, grupo=f'cc{k}', par=11): m.loft([np.array([Qf[i] + d*h + (S_*math.cos(a) + N_*math.sin(a))*r for a in np.arange(10)*TAU/10]) for h, r in ((-.012, .006), (-.011, .0095), (0, .0115), (.011, .0095), (.012, .006))], C['OR1'], 'Marfil', (True, True), jit=0)
    joya(m, L((0, .044, -.040)), HR @ uni(V(0, 1, -.35)), .0125, C['CO1'], 'crb')


def ojos_r(m, o, R, e, iris, ab, borde, pest, huesos, cab, tono, larga=1.0):
    """Los ojos con huesos: el globo gira (mirada), los párpados bajan y suben, los brillos se quedan. huesos: (ojo, párpado de arriba, el de abajo o None) sin el lado; tono: (párpado cerca del borde, lejos)."""
    L = en(o, R, e); G = lambda v: R @ np.asarray(v, float); z_ = ab['r']/.040; e_ = e*z_
    for l, q in (('R', 1), ('L', -1)):
        n, ax, ay = ejes_ojo(q, ab); cc = ab['c']*(q, 1, 1); s, t = marco(n, Y); r = ab['r']; na = 30; oj = lambda be, rr: np.array([L(cc + rr*(n*math.cos(be) + (s*math.cos(a) + t*math.sin(a))*math.sin(be))) for a in np.arange(na)*TAU/na]); bes = np.linspace(.0, 1.55, 10)[1:]; uv = lambda P, v, cc=cc: ((np.asarray(P) - o) @ R/e - cc) @ v/(r*math.sin(.98)); m.en(huesos[0] + l)
        with m.con(suav=.98, grupo=f'ojo{q}{o[0]:.2f}', largo=lambda P, s=s, uv=uv: uv(P, s), canta=lambda P, t=t, uv=uv: uv(P, t), vuela=float(iris), par=3): m.manto([oj(.02, r)] + [oj(b, r) for b in bes], (1, 1, 1), mat='Mojado', fuera=lambda p: L(cc), cerrado=True, jit=0)
        m.en(cab)
        for ce, rx_, ry_ in ((uni(n + ax*.26 + ay*.36), .250, .205), (uni(n - ax*.30 - ay*.26), .115, .095)):
            s2, t2 = marco(ce, t)
            with m.con(suav=0, par=7): m.loft([np.array([L(cc + (r*1.012 + .0006*(1 - f))*uni(ce + (s2*math.cos(a)*rx_ + t2*math.sin(a)*ry_)*f)) for a in np.arange(12)*TAU/12]) for f in (1.0, .55, .02)], (1, 1, 1), 'Brillo', (False, False), jit=0, jit_p=0)
        rp = r*1.030; pt = lambda la, fi, rr=rp, cc=cc, n=n, ax=ax, ay=ay: L(cc + rr*(math.cos(la)*(math.cos(fi)*n + math.sin(fi)*ay) + math.sin(la)*ax))
        def borde_(la, k): x = r*1.10*math.sin(la)/ab['a']; y = k*(1 - x*x) if abs(x) < 1.0 else -abs(k)*.55*(x*x - 1)*(1 if k > 0 else -1); return math.asin(max(-.95, min(.95, y/(r*1.10*math.cos(la)))))
        las = np.linspace(-1.12, 1.12, 17)
        for nom, k, sg in ((huesos[1], ab['u'], 1), (huesos[2], -ab['d'], -1)):
            if nom is None: continue
            m.en(nom + l); F = [borde_(la, k) for la in las]; G_ = [[pt(la, f0 + sg*u) for la, f0 in zip(las, F)] for u in (0, .10, .28, .55, .90, 1.30)]; al = lambda P, cc=cc: np.clip(np.linalg.norm(np.asarray(P) - L(cc + ay*0), axis=1)*0 + 1, 0, 1)
            with m.con(suav=.95, grupo=f'pa{nom}{l}', par=7, col=lambda P, N: np.repeat(np.asarray(tono[0])[None], len(P), 0)): m.manto(G_, tono[0], mat='Tela', fuera=lambda p: L(cc), jit=0)
            ii = [i for i, la in enumerate(las) if abs(r*1.10*math.sin(la)) <= ab['a']*1.02]; bor = [L(cc + (np.asarray(pt(las[i], F[i]) - o) @ R/e - cc)*1.045) for i in ii]; mm = len(bor); x_ = np.linspace(0, 1, mm)
            gr = np.interp(x_, [0, .15, .6, 1], [.0014, .0024, .0038, .0034]) if sg > 0 else np.interp(x_, [0, .3, .8, 1], [.0010, .0016, .0021, .0026]); fin = [L(cc + ax*(ab['a'] + .012*z_) + ay*.0060*z_ + n*(r*.80))] if sg > 0 else []
            with m.con(suav=.9, grupo=f'li{nom}{l}', par=7): m.tubo(bor + fin, list(gr*e_) + [.0005*e_]*len(fin), C[borde], 'Tela', n=7, arriba=G(n), jit=0)
            if sg > 0:
                for j in range(pest):
                    x = (-.10 + 1.06*j/(pest - 1))*ab['a']; f = j/(pest - 1); la = math.asin(max(-1, min(1, min(x, ab['a']*.985)/(r*1.10)))); p = (np.asarray(pt(la, borde_(la, k))) - o) @ R/e; d = uni(uni(p - cc)*.75 + ay*(.75 - .15*f) + ax*(.10 + .95*f)); lar = (.013 + .017*f**.8)*e_*larga; Q = fina([L(p), L(p + d*lar/e*.5 + n*.0015), L(p + d*lar/e + ay*.0055*(1 + f)*z_)], 6)
                    with m.con(suav=.8, grupo=f'pe{nom}{l}{j}', par=7): m.tubo(Q, [.0016*e_, .0016*e_, .0014*e_, .0011*e_, .0007*e_, .0001], C[borde], 'Tela', n=4, arriba=G(ax), jit=0)


def alas(m):
    AZ = (C['AZ0'], C['AZ1'], C['G4']); MD = (C['G1'], C['AZ1'], C['AZ2']); BL = (C['G0'], C['G0'], C['G1'])
    for l in 'RL':
        def peso(t, l=l): k = max(0, min(3, int(np.searchsorted(TPLU, t)) - 1)); u = max(0, min(1, (t - TPLU[k])/(TPLU[k + 1] - TPLU[k]))); return mezcla(**{f'G_Plu_{l}_{k + 1}': 1 - u, f'G_Plu_{l}_{k + 2}': u})
        d = lambda t, l=l: di_pluma(l, t); m.en(f'G_Brazo_{l}')
        ala(m, [PUN[l][k] for k in 'SEW'], [(14, .04, 1.0, lambda t: .27 + .20*t, .0325, d, 0, AZ, .55), (12, .06, .98, lambda t: .17 + .09*t, .0300, d, .011, MD, .70), (13, .06, .96, lambda t: .105 + .03*t, .0250, d, .021, BL, .8), (12, .06, .98, lambda t: .17 + .09*t, .0300, d, -.011, MD, .70), (13, .06, .96, lambda t: .105 + .03*t, .0250, d, -.021, BL, .8),
                                                   (13, .12, .88, lambda t: .080, .0215, d, .034, BL, .8, .016), (13, .12, .88, lambda t: .076, .0210, d, -.031, BL, .8, .016)], 'al' + l, nor_ala(l), peso)
    # hombreras, brazales
    m.en('G_Pecho')


def cuerpo_y_ropa(m, c, T_, CN, SB, W):
    f, s_ = Z, X; AZ = (C['AZ0'], C['AZ1'], C['G4']); BL = (C['G0'], C['G0'], C['G1']); t10 = lambda P, N: np.stack([np.full(len(P), .5), np.full(len(P), 10.0)], 1); trama = lambda P, N: np.stack([P[:, 2] + P[:, 0]*.6, P[:, 1] + P[:, 0]*.4], 1); ang = lambda a: V(math.sin(a), 0, math.cos(a))
    m.en('G_Cola')
    for k in range(9): a = (k - 4)/4; pluma(m, H0 - f*.120 - Y*(.062 + .004*abs(a)) + s_*a*.030, uni(-f*.62 - Y*.70 + s_*a*.42), uni(Y*.6 - f*.7), .27 - .05*abs(a), .030, *AZ, gr=f'co{k}', pt=.55)
    m.en('Garza'); plumaje(m, T_, [([V(0, y, 0)]*9, [ang(math.pi + (k - 4 + .5*(i % 2))*.30) for k in range(9)], -Y - f*.2, .110, .026, (C['G1'], C['AZ1'], C['AZ2'])) for i, y in enumerate((.93, .985))], 'es', peso=W.fijo); plumaje(m, T_, [([V(0, y, 0)]*n, [ang(-1.75 + 3.5*(k + .5*(i % 2))/n) for k in range(n)], -Y + f*.1, .085, .022, BL) for i, (y, n) in enumerate(((.905, 9), (.945, 11), (.985, 12), (1.020, 13)))], 'ca', peso=W.fijo)
    # casaca granate, con filete de oro
    CAJ = (V(-.26, .84, -.26), V(.26, 1.46, .26)); SS = [(PUN[l]['S'], q) for l, q in (('R', 1), ('L', -1))]
    def reg(P): l = P - B; y = P[:, 1]; esc = 1.395 - y - np.maximum(0, .085 - np.abs(l[:, 0] + .10*(1.395 - y)))*2.6*(l[:, 2] > 0); return np.minimum(np.minimum(y - 1.062, esc), np.min([np.linalg.norm(P - S - s_*k*.020, axis=1) - .068 for S, k in SS], 0))
    CA = T_.copia().tubo(CUE[:3], [.086, .066, .052], .05, n=12); O = m.prenda(CA, .011, reg, h=.0080, caja=CAJ, col=lambda P, N: mzc((0, C['CO2']), (1, C['CO1']*.92))((P[:, 1] - 1.05)/.34), alfa=.7, uv=trama, uv2=t10, peso=W)
    with m.con(suav=.9, par=11, peso=W): m.ribete(O, .0062, C['OR1'], 'Marfil', n=6, cada=4, jit=0)
    # faja, broche y faldones
    O = m.prenda(T_, .020, lambda P: .034 - np.abs(P[:, 1] - 1.066), h=.0080, caja=CAJ, col=lambda P, N: np.repeat(rgb('#22305c')[None], len(P), 0), alfa=.7, uv=trama, uv2=t10, peso=W)
    with m.con(suav=.9, par=11, peso=W): m.ribete(O, .0050, C['OR1'], 'Marfil', n=6, cada=4, jit=0)
    m.en('Garza'); p, nn = T_.toca(V(0, 1.066, 0), f, .4, .026); joya(m, p, nn, .021, C['AZ0'], 'fa', lados=8)
    for i, (a, La, wi) in enumerate(FALDA):
        r = ang(a); p, nn = T_.toca(V(0, 1.034, 0), r, .4, .014); Q = [p + (_falda(i, t) - _falda(i, 0)) for t in np.linspace(0, 1, 6)]
        with m.con(peso=tira(['Garza', f'G_Falda_{i + 1}_1', f'G_Falda_{i + 1}_2'], fina(Q, 20), [H[f'G_Falda_{i + 1}_1'][0], H[f'G_Falda_{i + 1}_2'][0]], (.012, .060))): cinta(m, Q, wi, C['CO1']*.95 if i else rgb('#2b3c74'), C['CO2'] if i else rgb('#22305c'), f'fal{i}', nor=nn, nb=14, ancho=((0, .72), (.35, 1.0), (.8, 1.18), (1, 1.10)))
    for l, k in (('R', 1), ('L', -1)):
        cinta(m, [MOÑO, MOÑO + s_*k*.055 + Y*.040 - f*.030, MOÑO + s_*k*.110 + Y*.012 - f*.045, MOÑO + s_*k*.060 - Y*.022 - f*.030, MOÑO], .022, rgb('#2b3c74'), rgb('#22305c'), f'mo{k}', nor=Y, punta=False, nb=14); Q = [_cinta(k, t) for t in np.linspace(0, 1, 9)]
        with m.con(peso=tira(['Garza', f'G_Cinta_{l}_1', f'G_Cinta_{l}_2'], fina(Q, 24), [H[f'G_Cinta_{l}_1'][0], H[f'G_Cinta_{l}_2'][0]], (.020, .080))): cinta(m, Q, .024, rgb('#2b3c74'), rgb('#22305c'), f'mc{k}', nor=V(0, .2, -1), nb=18)
    # hombreras de oro y granate
    for l, k in (('R', 1), ('L', -1)):
        S, E = PUN[l]['S'], PUN[l]['E']; ax = uni(E - S); ar = uni(Y - ax*ax[1]); ce = np.cross(ax, ar)
        with m.con(peso=mezcla(**{'G_Pecho': .50, f'G_Brazo_{l}': .50})):
            for j, (atras, La, wi, su) in enumerate(((.010, .115, .037, .012), (-.022, .102, .035, .021), (-.046, .084, .031, .030))):
                for h_ in ((-1, 1, 0) if j < 2 else (0,)): r = uni(ar*math.cos(h_*.80) + ce*math.sin(h_*.80)); p, nn = SB.toca(S + ax*atras, r, .3, su); placa(m, SB, p, ax*.95 + ce*h_*.10, La*(1 - .14*abs(h_)), wi, su + (.004 if h_ == 0 else 0), C['CO2'], C['CO1'], alza=.016, t=.006, nu=7, borde=.0030, gr=f'hg{k}{j}{h_}')
            pj, nj = SB.toca(S - ax*.046, ar, .3, .042); joya(m, pj, nj, .0135, C['AZ0'], f'hg{k}')
        m.en(f'G_Ante_{l}'); E, W_ = PUN[l]['E'], PUN[l]['W']; d = uni(W_ - E); S_, N_ = marco(d, Y); lw = np.linalg.norm(W_ - E)
        with m.con(suav=.9, grupo=f'bz{l}', par=11): m.loft([np.array([E + d*lw*t + (S_*math.cos(a) + N_*math.sin(a))*r for a in np.arange(16)*TAU/16]) for t, r in ((.72, .026), (.725, .033), (.76, .034), (.80, .0315), (.92, .0300), (.96, .0325), (.985, .0310), (.99, .024))], C['OR1'], 'Marfil', (False, False), jit=0)
    # pecho: egretas largas que caen sobre la casaca, y torques
    g = np.random.default_rng(4); m.en('G_Pecho')
    for k in range(26):
        a = (k - 12.5)/12.5; r = uni(f*math.cos(a*1.5) + s_*math.sin(a*1.5)); p, nn = c.toca(mz(np.array(CUE[1]), np.array(CUE[2]), .1 + .6*g.uniform()), r, .3, .001); la = (.21 - .07*abs(a))*g.uniform(.85, 1.15); Q = [p, p + r*.028 - Y*la*.30, p + r*(.052 - .02*abs(a)) - Y*la*.68, p + r*(.040 - .02*abs(a)) - Y*la]
        with m.con(peso=tira(['G_Cuello_1', 'G_Egreta'], fina(Q, 12), [mz(Q[0], Q[1], .5)], .035)): penacho(m, Q, .0085, C['G0'], C['G0'] if k % 3 else C['AZ1'], f'eg{k}', nb=9, nor=r)
    P1, _ = CN.toca(np.repeat(np.array(CUE[1])[None] + V(.002, .018, .010), 24, 0), np.array([X*math.cos(a) + uni(Z*.86 - Y*.5)*math.sin(a) for a in np.linspace(0, TAU, 25)[:-1]]), .3, .006); P1 = np.concatenate([P1, P1[:1]]); wt = W.fijo(CUE[1])
    with m.con(peso=wt):
        with m.con(suav=.9, grupo='tor', par=11): m.tubo(P1, [.0078]*25, C['OR1'], 'Marfil', n=8, arriba=Y, tapas=(False, False), jit=0)
        p, nn = CN.toca(np.array(CUE[1]) + V(.002, .010, .010), uni(f + Z*.5), .3, .012); joya(m, p, nn, .0140, C['CO1'], 'tg')
    for k in range(12):          # las lágrimas negras de la garganta
        t = .20 + .055*(k//2); z_ = 1 if k % 2 else -1; j = t*(len(CUE) - 1); i = int(j); cp = mz(np.array(CUE[i]), np.array(CUE[min(i + 1, len(CUE) - 1)]), j - i); r = uni(Z + X*z_*.42); p, nn = c.toca(cp, r, .2, .001)
        with m.con(peso=W.fijo(p)): pluma(m, p, uni(-Y + nn*.10), nn, .036, .0065, NEG*1.6, NEG, NEG, gr=f'la{k}', nb=5)
    # el carcaj con sus plumas
    m.en('Garza'); a, b = H0 + s_*.150 - f*.030 + V(0, -.160, .055), H0 + s_*.196 - f*.055 + V(0, .085, -.060); d = uni(b - a); S_, N_ = marco(d, X); r = .054; ani = lambda t, f_: np.array([mz(a, b, t) + (S_*math.cos(x) + N_*math.sin(x))*r*f_ for x in np.arange(18)*TAU/18]); lb = np.linalg.norm(b - a)
    with m.con(suav=.92, grupo='car', pliegue=60, par=7, col=lambda P, N: mzc((0, rgb('#151a33')), (1, rgb('#2b3c74')))((np.asarray(P) - a) @ d/lb)): m.loft([ani(-.07, .25), ani(-.055, .60), ani(-.01, .82), ani(.10, .92), ani(.55, .98), ani(.98, 1.05), ani(1.0, 1.06), ani(1.0, .94), ani(.86, .90)], C['CU1'], 'Tela', (True, True), jit=0)
    for t_, g_ in ((.06, 1.02), (.94, 1.12)):
        with m.con(suav=.9, grupo=f'arg{t_}', par=11): m.loft([ani(t_ - .050, g_*.96), ani(t_ - .048, g_*1.02), ani(t_, g_*1.06), ani(t_ + .048, g_*1.02), ani(t_ + .050, g_*.96)], C['OR1'], 'Marfil', (False, False), jit=0)
    for k in range(4): z_ = 1 if k % 2 else -1; Q = [mz(a, b, .12 + .76*t) + (S_*math.cos(z_*t*TAU*.75 + k*1.57) + N_*math.sin(z_*t*TAU*.75 + k*1.57))*r*(.93 + .06*t) for t in np.linspace(0, 1, 16)]; m.ctx = {**m.ctx}; _t(m, Q, .0038, f'cz{k}')
    g = np.random.default_rng(6); atr = uni(-f*.4 + s_*.2); atr = uni(atr - d*np.dot(atr, d))
    for i in range(11): an = i*2.4; rr = r*.70*math.sqrt((i + .5)/11); dd = uni(d + (S_*math.cos(an) + N_*math.sin(an))*.22 + g.normal(0, .02, 3)); p = b + (S_*math.cos(an) + N_*math.sin(an))*rr - d*.03; pluma(m, p, dd, uni(S_*math.cos(an + 1.5) + N_*math.sin(an + 1.5)), .17 + .04*g.uniform(), .020, C['G0'], C['AZ1'] if i % 2 else C['G1'], C['G4'] if i % 2 else C['CO1'], gr=f'cg{i}', pt=.62, nb=7)
def _t(m, Q, r, gr):
    with m.con(suav=.85, grupo=gr, par=11): m.tubo(Q, [r]*len(Q), C['OR1'], 'Marfil', n=5, jit=0)


def arma(m):
    """Arco, cuerda, flecha y manos."""
    LAC = (rgb('#1b1418'), rgb('#3a1a1e'), C['CO2'], rgb('#3a1a1e'), rgb('#1b1418')); w, u, s = W0, U0, np.cross(W0, U0); GU = C['CO2']*1.0
    for k in (0, 1):
        q = 1 if k == 0 else -1; P = PALA[k]; hu = 'Arco_A' if k == 0 else 'Arco_B'; al = lambda Q, P=P: dlin(Q, P)[1]; r = lambda t: float(np.interp(t, [0, .10, .16, .45, .75, .93, 1], [.0215, .0215, .0245, .0210, .0150, .0120, .0050])); N0 = u; secs = []
        pe = lambda Q, q=q, hu=hu, k=k: (lambda x: (['Arco', hu], np.stack([1 - x, x], 1)))(sm(.09, .36, ((np.asarray(Q) - G0) @ w)*q/LARGOS[k])); m.en('Arco')
        for i in np.linspace(0, 39, 26).round().astype(int): p = P[i]; d = uni(P[min(i + 1, 39)] - P[max(i - 1, 0)]); S, N0 = marco(d, N0); t = i/39; secs.append(np.array([p + S*math.cos(a)*r(t)*1.05 + N0*math.sin(a)*r(t)*(1 - .28*sm(.15, .5, t)) for a in np.arange(10)*TAU/10]))
        with m.con(peso=pe):
            with m.con(suav=.92, grupo=f'arc{q}', par=4, vuela=al, largo=lambda Q, al=al: al(Q)*1.4, canta=lambda Q: (np.asarray(Q) @ s)*2, col=lambda Q, N, al=al: mzc((0, LAC[0]), (.20, LAC[1]), (.55, LAC[2]), (.85, LAC[3]), (1, LAC[4]))(al(Q))): m.loft(secs, C['CU0'], 'Tela', (False, True), jit=0, jit_p=0)
            ii = lambda t: int(round(39*t))
            for t0, t1, f in ((.135, .200, 1.22), (.900, .945, 1.30)):
                B0 = lambda t, f: (lambda p, d: np.array([p + (S1*math.cos(a)*1.05 + N1*math.sin(a))*r(t)*f for S1, N1 in (marco(d, u),) for a in np.arange(12)*TAU/12]))(P[ii(t)], uni(P[min(39, ii(t) + 1)] - P[max(0, ii(t) - 1)]))
                with m.con(suav=.9, grupo=f'cas{q}{t0}', par=11): m.loft([B0(t0, f*.86), B0(t0, f), B0((t0 + t1)/2, f*1.05), B0(t1, f), B0(t1, f*.86)], C['OR1'], 'Marfil', (False, False), jit=0)
            p, d = P[17], uni(P[18] - P[16]); S_, N_ = marco(d, u)          # plumas atadas
            with m.con(suav=.9, grupo=f'at{q}', par=11): m.loft([np.array([p + d*h + (S_*math.cos(a) + N_*math.sin(a))*r_ for a in np.arange(12)*TAU/12]) for h, r_ in ((-.020, .017), (-.019, .0225), (0, .0245), (.019, .0225), (.020, .017))], C['OR1'], 'Marfil', (False, False), jit=0)
            for j in range(4): pluma(m, p + s*.020 - w*.008 + u*.006*(j - 1.5), uni(s*.10 - w + u*((j - 1.5)*.20 - .10)), s, .150 - .018*abs(j - 1.5), .015, C['G0'], C['G1'], C['CO1'], gr=f'ap{q}{j}', pt=.66, nb=7)
            pb = P[34]
            for j in range(6): a = j*TAU/6; m.en('Arco'); _borla(m, pb - u*.030 - w*q*.02, V(0, -1, 0) + (s*math.cos(a) + u*math.sin(a))*.20, s)
        # la cuerda: derecha de la punta a la muesca; una punta es de la pala, la otra de la mano
        def pc(Q, hu=hu, a=TIP[k]): x = np.clip(np.linalg.norm(np.asarray(Q) - a, axis=1)/np.linalg.norm(CUERDA - a), 0, 1).round(); return [hu, 'Cuerda'], np.stack([1 - x, x], 1)
        with m.con(suav=.9, par=5, peso=pc, vuela=lambda Q, a=TIP[k]: np.linalg.norm(np.asarray(Q) - a, axis=1)/np.linalg.norm(CUERDA - a)): m.tubo([TIP[k], CUERDA], [.0036, .0036], C['ES'], 'Flor', n=6, jit=0)
    m.en('Arco')
    with m.con(suav=.8, grupo='mango', par=7): m.tubo([G0 - w*.052, G0 - w*.050, G0, G0 + w*.050, G0 + w*.052], [.020, .0265, .0245, .0265, .020], C['CO2'], 'Tela', n=12, arriba=u, jit=0)
    mano(m, G0, w, u, -s, .78, 'puño', GU); m.pieles[-1]['pieza'] = 'G_Mano_L'; Md = MANO0['R']; mano(m, PUN['R']['M'], Md[:, 1], Md[:, 2], -Md[:, 0], .78, 'gancho', GU); m.pieles[-1]['pieza'] = 'G_Mano_R'
    m.en('Flecha'); flecha(m, FLE + Z*.004, FLE + Z*LFLE, .21)
def _borla(m, p0, d, ar):
    with m.con(suav=.5, par=7): m.mechon(p0, d, .055, .0055, .003, C['CO1'], C['CO0'], arriba=ar, mat='Tela')


def patas(m, T_):
    BL = (C['G0'], C['G0'], C['G1'])
    for l, q in (('R', 1), ('L', -1)):
        M_ = np.array(MU[l]); MC = Carne(); MC.tubo(M_, [.074, .054, .026], 0, n=14); d0, d1 = uni(M_[1] - M_[0]), uni(M_[2] - M_[1]); fin = np.array(ZA[l][0]) + uni(np.array(ZA[l][1]) - np.array(ZA[l][0]))*.075; pt = tira(['Garza', f'G_Pata_{l}_1'], [H0 + V(0, .06, 0)] + MU[l], [H[f'G_Pata_{l}_1'][0]], .045)
        for i, (t, n) in enumerate(zip((.94, .80, .66, .52, .38, .24, .10), (8, 9, 10, 11, 12, 12, 12))):
            o_ = mz(M_[0], M_[1], t*2) if t < .5 else mz(M_[1], M_[2], t*2 - 1); d = d1 if i < 4 else d0; S_, N_ = marco(d, X); P_, Nn = MC.toca(np.repeat(o_[None], n, 0), np.array([S_*math.cos(a) + N_*math.sin(a) for a in (np.arange(n) + .5*(i % 2))*TAU/n]), .16, .001)
            for k, (p, nn) in enumerate(zip(P_, Nn)):
                if T_(p[None])[0] < -.006: continue
                v = uni(d - nn*np.dot(d, nn)); la = .088 + .006*i; me = fin + (p - fin - d*np.dot(p - fin, d))*.30; v = uni(v*.6 + uni(me - p)*.4) if i < 3 else v; H_, w_ = pt(p[None])
                with m.con(peso=mezcla(**dict(zip(H_, w_[0])))): pluma(m, p - v*la*.10, v, nn, la, .0125 + .0016*i, *(BL if i else (C['G0'], C['G1'], C['AZ1'])), gr=f'mu{l}{i}_{k}', nb=6)
        m.en(f'G_Pata_{l}_2')
        with m.con(peso=tira([f'G_Pata_{l}_1', f'G_Pata_{l}_2'], ZA[l], [ZA[l][1]], .022)): pata_g(m, ZA[l], l, anillos=())
        pata_anillos(m, ZA[l], l, ((.42, 'CO1'), (.62, 'AZ0')) if l == 'L' else ((.42, 'CO1'),)); m.en(f'G_Dedos_{l}'); dedos_g(m, ZA[l][2] - Y*.015, V(q*.10, 0, 1), l)
def pata_anillos(m, P, gr, anillos, r=.0150):
    for t, col in anillos:
        p = mz(P[1], P[2], t); d = uni(P[2] - P[1]); S, N = marco(d, Z); rr = r*1.05
        with m.con(suav=.9, grupo=f'an{gr}{t}', par=11): m.loft([np.array([p + d*h + (S*math.cos(a) + N*math.sin(a))*rr*k for a in np.arange(14)*TAU/14]) for h, k in ((-.016, 1.0), (-.015, 1.25), (-.009, 1.38), (0, 1.22), (.009, 1.38), (.015, 1.25), (.016, 1.0))], C['OR1'], 'Marfil', (False, False), jit=0)
        for k in range(3): a = k*TAU/3 + .4; joya(m, p + (S*math.cos(a) + N*math.sin(a))*rr*1.3 + d*.010, S*math.cos(a) + N*math.sin(a), .0055, C[col], f'{gr}{t}{k}')


if __name__ == '__main__':
    import time
    t = time.time(); m = construir(); print('armada', round(time.time() - t, 1), len(H), 'huesos'); m.hornear(sin_mats=('Brillo',)); print(m.escribir_suave(sys.argv[1]), round(time.time() - t, 1), 's')
