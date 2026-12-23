"""Astarco, el gran ciervo, con su nido en el lomo: dos polluelos y Saeta, la garza arquera (saeta.py). Piel, huesos y todo junto en un solo modelo.

    python3 herramientas/astarco.py salida.glb          el modelo quieto, en la pose de los huesos (boca entreabierta: así se dobla bien)
Las animaciones están en astarco_clips.py. Los pedazos de cuerpo, pelo, plumas, telas y joyas salen de arquero.py; acá se dice de qué hueso es cada uno.
Ejes: y arriba, +z adelante; R = +x. En bloques: 1,10 de lomo y 2,65 con las astas (el juego lo agranda un poco más, ESCALA en astarco.gd).
"""
import sys
import arquero as Q_
from arquero import *
from carne import Reparto
import saeta as S
from saeta import tira, solo, mezcla, ojos_r

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MARFIL = dict(LO='#c98d48', MA='#e9bf80', FL='#f6dcb0', OS='#8a4f22', PE0='#fffaf0', PE1='#f8e3b8', PE2='#d9a85c', AS0='#7a4a1c', AS1='#c08a38', AS2='#ecc673', AS3='#fff3cd'); BLA = rgb('#fffaf0')
CUE = [V(0, 1.00, .10), V(0, 1.10, .27), V(0, 1.24, .390), V(0, 1.41, .462), V(0, 1.56, .502), V(0, 1.660, .530)]; RCU = [.150, .152, .124, .100, .088, .086]
HO, HR, EC = V(0, 1.716, .580), rx(math.radians(7)), 1.24; L = en(HO, HR, EC); OJ_A = {**OJ_C, 'dentro': 1.045}
ABRE = math.radians(15); BIS = L((0, -.040, .020)); abrir = lambda P, a=ABRE: BIS + (np.asarray(P, float) - BIS) @ (HR @ rx(a) @ HR.T).T          # la boca: se modela entreabierta
PA = patas_parado(False); PATAS = {'Brazo': (V(.105, .905, .150), V(.130, .735, .115), V(.129, .440, .188), V(.125, .118, .180), 'Pecho'), 'Muslo': (V(.098, .925, -.400), V(.142, .760, -.352), V(.138, .478, -.566), V(.130, .122, -.508), 'Cadera')}
HOM = {'Brazo': 'Hombro', 'Muslo': 'Anca'}; TRAMO = {'Brazo': ('Brazo', 'Antebrazo', 'Cana', 'Pezuna'), 'Muslo': ('Muslo', 'Pierna', 'Canilla', 'Pata')}
LOMO = 1.1165; ZN = -.2075; NI = V(0, LOMO + .010, ZN); PISO_N = NI + V(0, .040, 0); ESC_G = .66          # el nido, dónde pisa Saeta y su tamaño
g_ = lambda p: PISO_N + np.asarray(p, float)*ESC_G          # de la medida de Saeta a la de él
CRESTA = [(0, L((0, .098, .022))), (.12, L((0, .099, -.045))), (.26, L((0, .060, -.108))), (.45, CUE[4] + V(0, .055, -.075)), (.65, CUE[3] + V(0, .055, -.085)), (.85, CUE[2] + V(0, .075, -.095)), (1, CUE[1] + V(0, .115, -.10))]
FCRIN = (.10, .42, .68, .92); MCRIN = ('Cabeza', 'Cuello_3', 'Cuello_2', 'Cuello_1')          # las cuatro cortinas de crin de cada lado: dónde nacen y de qué cuelgan
crin_p = lambda k, q, u: np.array(curva(CRESTA, FCRIN[k])) + V(q*(.030 + .060*math.sin(math.pi/2*min(1, u*2))), -.31*u, -.14*u)
COLG = (((.160, .292, -.112), .055), ((.255, .404, -.110), .080), ((.350, .548, -.050), .050)); COLA = [V(0, 1.080, -.600), V(0, 1.105, -.680), V(0, 1.100, -.760), V(0, 1.070, -.850)]
TRE = lambda q: (lambda p0, pf: [p0, p0 + V(q*.028, -.080, .012), mz(p0, pf, .60) + V(q*.034, .0, .020), pf, pf + V(q*.010, -.140, .010)])(L((q*.088, -.020, -.045)), CUE[3] + V(q*.120, .02, .035))
POLLOS = ((V(.075, .150, .098), (.60, .10, .40), 1.02), (V(.108, .122, -.052), (.92, -.02, .08), .84))          # (dónde está la cabeza, desde el nido; hacia dónde mira; tamaño)

# ------------------------------------------------------------------ esqueleto: nombre -> (dónde, madre)
H = {'Raiz': (V(0, 0, 0), None), 'Cuerpo': (V(0, .980, -.140), 'Raiz'), 'Cadera': (V(0, 1.000, -.330), 'Cuerpo'), 'Pecho': (V(0, .980, .070), 'Cuerpo'), 'Panza': (V(0, .860, -.080), 'Cuerpo'), 'Cuello_1': (V(0, 1.105, .250), 'Pecho'), 'Cuello_2': (V(0, 1.300, .418), 'Cuello_1'), 'Cuello_3': (V(0, 1.490, .485), 'Cuello_2'),
     'Cabeza': (V(0, 1.660, .528), 'Cuello_3'), 'Mandibula': (BIS, 'Cabeza'), 'Lengua': (abrir(L((0, -.066, .120))), 'Mandibula'), 'Lengua_Punta': (abrir(L((0, -.062, .200))), 'Lengua'), 'Nariz': (L((0, -.045, .285)), 'Cabeza'), 'Barba_1': (V(0, 1.520, .570), 'Cuello_3'), 'Barba_2': (V(0, 1.330, .520), 'Cuello_2'),
     'Cola_1': (COLA[0], 'Cadera'), 'Cola_2': (COLA[1], 'Cola_1'), 'Nido': (NI, 'Cuerpo')}
OREJA = V(.074, .072, -.034); OREJA_D = uni((.90, .34, -.26))
for l, q in (('R', 1), ('L', -1)):
    m_ = np.array((q, 1, 1.0))
    for n in ('Ojo_', 'Parpado_', 'ParpadoBajo_', 'Ceja_'): H[n + l] = (L(OJ_A['c']*m_), 'Cabeza')
    H['Oreja_' + l] = (L(OREJA*m_), 'Cabeza'); H['OrejaPunta_' + l] = (L((OREJA + OREJA_D*.110 + V(0, .010, -.003))*m_), 'Oreja_' + l); H['Manta_' + l] = (V(q*.165, 1.015, -.205), 'Cuerpo')
    t_ = fina(TRE(q), 60); H[f'Trenza_{l}_1'] = (t_[8], 'Cabeza'); H[f'Trenza_{l}_2'] = (t_[34], f'Trenza_{l}_1')
    for k in range(4): H[f'Crin_{l}_{k + 1}_1'] = (crin_p(k, q, .06), MCRIN[k]); H[f'Crin_{l}_{k + 1}_2'] = (crin_p(k, q, .52), f'Crin_{l}_{k + 1}_1')
    for k in range(3): H[f'Colgante_{l}_{k + 1}'] = (L(np.array(COLG[k][0])*m_) - Y*.012, 'Cabeza')
    for k, (a, b, c_, e_, t_) in PATAS.items(): n1, n2, n3, n4 = (f'{x}_{l}' for x in TRAMO[k]); H[HOM[k] + '_' + l] = (a*m_, t_); H[n1] = (a*m_, HOM[k] + '_' + l); H[n2] = (b*m_, n1); H[n3] = (c_*m_, n2); H[n4] = (e_*m_, n3)
def marco_pollo(k): zp = uni(np.array(POLLOS[k][1])); xp = uni(np.cross(Y, zp)); return np.stack([xp, np.cross(zp, xp), zp], 1)
def lp(k): return en(NI + POLLOS[k][0], marco_pollo(k), POLLOS[k][2])
for k in (0, 1):
    p_ = lp(k); n = f'Pollo_{k + 1}'; H[n] = (p_((0, -.115, -.004)), 'Nido'); H[n + '_C'] = (p_((0, -.030, -.004)), n); H[n + '_O'] = (p_(OJ_P['c']*(0, 1, 1)), n + '_C'); H[n + '_P'] = (p_((0, -.006, .032)), n + '_C')
    for l, q in (('R', 1), ('L', -1)): H[f'{n}_A_{l}'] = (p_((q*.046, -.052, -.004)), n)
H.update({n: (g_(p), pa or 'Nido') for n, (p, pa) in S.H.items()}); ORDEN = list(H); IX = {n: i for i, n in enumerate(ORDEN)}


# ------------------------------------------------------------------ gestos que se arman con los huesos
def cierra(q, ab): r = ab['r']*1.10; return math.asin(min(.95, ab['u']/r)), math.asin(min(.95, ab['d']/r))
def parpados_r(l, arriba=1.0, abajo=1.0, ladeo=0.0, ab=OJ_A, R=HR, nom=('Parpado_', 'ParpadoBajo_')):
    """1 = abierto, 0 = cerrado; abajo menos de 0 = sonríe con los ojos. ladeo > 0: enojo; < 0: pena."""
    q = 1 if l == 'R' else -1; n, ax, ay = (R @ v for v in ejes_ojo(q, ab)); fu, fd = cierra(q, ab); eje = np.cross(ay, n); la = eje_giro(n, q*ladeo); a = max(0, 1 - arriba)*(fu + fd*.86); b = -max(0, 1 - abajo)*fd*.80
    return {nom[0] + l: la @ eje_giro(eje, a), nom[1] + l: eje_giro(eje, b)}
def mirada(x=0.0, y=0.0): return HR @ ry(math.radians(x)) @ rx(math.radians(-y)) @ HR.T


# ------------------------------------------------------------------ la piel
def craneo_a(c, cm):
    """La cabeza sin la mandíbula (c), y la mandíbula abierta (cm)."""
    o, R, e = HO, HR, EC; h = lambda p, r, k=.035, par=False, resta=False: [c.huevo(L(np.array(p)*(q, 1, 1)), np.array(r)*e, R, k*e, resta) for q in ((1, -1) if par else (1,))]
    h((0, .004, -.004), (.094, .104, .118), k=.05); c.tubo([L((0, -.004, .060)), L((0, -.024, .140)), L((0, -.042, .215)), L((0, -.050, .275))], np.array([.074, .0560, .0450, .0410])*e, k=.05*e, aplana=(R @ X, .94), n=14); h((.050, -.026, .036), (.045, .054, .064), k=.03, par=True); h((.052, .054, .052), (.036, .018, .046), k=.026, par=True); h((.019, -.060, .272), (.0230, .0225, .0270), k=.016, par=True)
    h(OJ_A['c'] + OJ_A['n']*.012, (.044, .042, .042), k=.010, par=True, resta=True); parpados(c, o, R, e, OJ_A)
    cm.tubo(abrir(np.array([L((0, -.052, -.010)), L((0, -.076, .080)), L((0, -.0835, .170)), L((0, -.0815, .250))])), np.array([.052, .038, .0285, .0225])*e, k=0, aplana=(R @ X, .96), n=14)
def piel(m, h):
    TR = Carne(); cuerpo(TR, []); KU = Carne().tubo(CUE, RCU, 0, n=30).tubo([(0, .92, .29), (0, 1.10, .42), (0, 1.34, .510)], [.085, .072, .052], .07, n=12); KH, KM = Carne(), Carne(); craneo_a(KH, KM); solo_ = Carne(); cuerpo(solo_, PA); cu = solo_.copia(); cu.tubo(CUE, RCU, .10, n=30); cu.tubo([(0, .92, .29), (0, 1.10, .42), (0, 1.34, .510)], [.085, .072, .052], .07, n=12); c = cu.copia(); craneo_a(c, KM2 := Carne()); c.L += [(f, lo, hi, .022, r) for f, lo, hi, k, r in KM2.L]
    ESP = [V(0, 1.0, z) for z in np.linspace(-.66, .34, 20)]; ft = tira(['Cadera', 'Cuerpo', 'Pecho'], ESP, [H['Cadera'][0], H['Pecho'][0]], (.13, .12))
    def tronco(P): P = np.asarray(P, float); h_, W = ft(P); p = .80*sm(.93, .80, P[:, 1])*np.exp(-((P[:, 2] + .09)/.24)**4)*(np.abs(P[:, 0]) < .2); return h_ + ['Panza'], np.concatenate([W*(1 - p[:, None]), p[:, None]], 1)
    partes = [(TR, tronco), (KU, tira(['Pecho', 'Cuello_1', 'Cuello_2', 'Cuello_3', 'Cabeza'], CUE, [H[n][0] for n in ('Cuello_1', 'Cuello_2', 'Cuello_3', 'Cabeza')], (.070, .080, .075, .040))), (KH, solo('Cabeza')), (KM, solo('Mandibula'), .0045)]
    for (q, Lp, Rp), (k, l) in zip(PA, (('Brazo', 'R'), ('Brazo', 'L'), ('Muslo', 'R'), ('Muslo', 'L'))): n = [f'{HOM[k]}_{l}'] + [f'{x}_{l}' for x in TRAMO[k]]; partes.append((Carne().tubo(Lp, Rp, 0, n=34), tira(n, Lp, [Lp[0]*.35 + Lp[1]*.65] + [H[x][0] for x in n[2:]], (.055, .048, .034, .022))))
    W = Reparto(partes, .024); P, T, N = malla_doble(c, h, [(HO + V(-.18, -.27, -.17), HO + V(.18, .17, .45), h*.48)])
    PI, PR = pintas_de(solo_); oj = [L(OJ_A['c']*(q, 1, 1)) for q in (1, -1)]; loc = lambda P: (np.asarray(P) - HO) @ HR/EC; esm = lambda P: KM(P) < KH(P); cerr = lambda P: abrir(P, -ABRE)
    def quieta(P): e = esm(P); return np.where(e[:, None], cerr(P), P), e          # dónde queda cada punto con la boca cerrada
    def cara_col(P, N):
        P, _ = quieta(P); q = loc(P); d = np.linalg.norm(q - (0, -.01, .06), axis=1); w_ = 1 - sm(.16, .24, d); w_ = np.maximum(w_, ((q[:, 2] > .10) & (np.abs(q[:, 0]) < .09) & (np.abs(q[:, 1]) < .13)).astype(float)); osc = np.exp(-(q[:, 0]/.030)**2)*sm(.02, .14, q[:, 2])*(1 - sm(.27, .30, q[:, 2])*.4)*(q[:, 1] > -.04)*.62 + .85*sm(.262, .285, q[:, 2]) + .55*np.exp(-((np.abs(q[:, 0]) - .050)/.030)**2 - ((q[:, 1] - .062)/.024)**2 - ((q[:, 2] - .055)/.05)**2); osc = np.clip(osc, 0, .85)[:, None]; return C['MA']*1.03*(1 - osc) + C['OS']*osc, w_
    LC = np.array(CUE); cuello_col = lambda P, N: (lambda d, u: (np.repeat((C['MA']*1.02)[None], len(P), 0), sm(.30, .55, u)*(d < .24)))(*dlin(P, LC)); base, _ = pinta_ciervo(TRONCO, PA, cara_col, cuello_col)
    def crema(P):
        P = np.asarray(P, float); y, z, x = P[:, 1], P[:, 2], np.abs(P[:, 0]); q = loc(quieta(P)[0]); f = np.maximum(np.minimum(.845 + .035*np.sin(z*7) - y, np.minimum(.42 - np.abs(z + .10), .10 - x)), np.minimum(-.50 - z, .115*(1 - np.sqrt((x/.118)**2 + ((y - .925)/.150)**2))))
        d, u = dlin(P, LC); dv = P - np.stack([np.interp(u, np.linspace(0, 1, len(LC)), LC[:, j]) for j in range(3)], 1); f = np.maximum(f, np.minimum(np.minimum(dv[:, 2]*.85 - dv[:, 1]*.45 - .045, .085 - x), np.minimum(y - .88, 1.70 - y)))
        me = np.minimum(np.minimum(-.058 - q[:, 1] + .10*sm(.10, .28, q[:, 2])*.55, .36 - q[:, 2]), np.minimum(q[:, 2] + .01, .16 - np.abs(q[:, 0]))); ant = .058 - np.min([np.linalg.norm(P - o - HR @ (OJ_A['n']*(k, 1, 1))*.004*EC, axis=1) for o, k in zip(oj, (1, -1))], 0)/EC; ho = np.minimum(.030 - np.abs(q[:, 1] + .034), np.minimum(q[:, 2] - .225, .262 - q[:, 2])); f = np.maximum(f, np.maximum(np.where(np.abs(q[:, 1]) < .2, me, -.5), np.maximum(ant, ho))); dp = np.linalg.norm(P[:, None] - PI[None], axis=2) - PR[None]; return np.clip(np.maximum(f, -dp.min(1)), -.9, .9)
    def pinta(P, N):
        c_ = base(P, N); k = sm(-.006, .006, crema(P))[:, None]; c_ = c_*(1 - k) + BLA*k; e = esm(P); den = np.where(e, KH(cerr(P)), KM(abrir(P))); lz = loc(np.where(e[:, None], cerr(P), P))[:, 2]; b = sm(.004, -.003, den)*sm(.045, .080, lz)*(np.linalg.norm(P - HO, axis=1) < .50); na = sm(.021, .015, np.min([np.linalg.norm(loc(P) - (k*.019, -.040, .310), axis=1) for k in (1, -1)], 0)); c_ = c_*(1 - b[:, None]) + C['RO1']*.62*b[:, None]; return c_*(1 - na[:, None]) + C['NE1']*na[:, None]          # adentro de la boca, y el fondo de la nariz
    PE = Peinado([(TRONCO[::-1], .20, Y), (LC[::-1], .125, Z), ([L((0, -.045, .30)), L((0, -.02, .12)), L((0, .01, -.03)), L((0, 0, -.13))], .080, Y)] + [(Lp, r, Z) for (_, Lp, _), r in zip(PA, (.052, .052, .062, .062))])
    m.piel(P, T, N, pinta, uv=PE(P, T), uv2=lambda P, N: np.stack([np.ones(len(P)), np.full(len(P), -.8)], 1), base=.62, peso=W)
    return dict(c=c, solo=solo_, cuello=cu, W=W, tronco=tronco)


def cara_a(m, c):
    G = lambda v: HR @ np.asarray(v, float); ojos_r(m, HO, HR, EC, 0, OJ_A, 'PES', 9, ('Ojo_', 'Parpado_', 'ParpadoBajo_'), 'Cabeza', [rgb('#fbf0dc'), rgb('#e2bd86')], .82); m.en('Nariz')
    k = Carne(); k.huevo((0, -.0375, .3030), (.0330, .0225, .0165), k=0); k.huevo((0, -.0530, .3060), (.0120, .0160, .0110), k=.012); [k.huevo((q*.0190, -.0400, .3185), (.0088, .0062, .0120), rz(q*.5), k=.006, resta=True) for q in (1, -1)]; P, T, N = k.malla(.0050)
    m.piel(HO + (P*EC) @ HR.T, T, N @ HR.T, lambda p, n: mzc((0, C['NE1']), (1, C['NE0']))(((n @ HR)[:, 1]*.5 + .5)), alfa=.9, base=.62, uv2=lambda p, n: np.stack([np.zeros(len(p)), np.full(len(p), 7.0)], 1))
    for l, q in (('R', 1), ('L', -1)):
        with m.con(peso=tira(['Oreja_' + l, 'OrejaPunta_' + l], [H['Oreja_' + l][0], H['OrejaPunta_' + l][0], L((OREJA + OREJA_D*.215 + V(0, .040, -.012))*(q, 1, 1))], [H['OrejaPunta_' + l][0]], .055)): orejas(m, L, G, EC, lados=(q,))
        m.en('Ceja_' + l); M = []          # cejitas: cinco mechones cortos
        for j in range(6): t = j/5; p, n = (x[0] for x in c.apoya(np.array([L((q*(.050 + .030*t), .070 - .006*t - .010*t*t, .088 - .062*t))]), -.001)); d = uni(G(V(q*.45, .30 - .25*t, -.75))); la = .040 + .010*math.sin(math.pi*t); M.append(([p, p + d*la*.5 + n*.0085, p + d*la + n*.006], 1.0))
        mechones(m, M, C['OS']*1.05, C['LO'], w=.0105, t=.0055, n=6, nl=5, nor=lambda p: HO + V(0, 0, 0) - p)
    # la lengua
    U = np.array([L((0, -.066, .075)), L((0, -.064, .130)), L((0, -.062, .185)), L((0, -.0625, .240))]); U = abrir(U)
    with m.con(peso=tira(['Mandibula', 'Lengua', 'Lengua_Punta'], fina(U, 20), [H['Lengua'][0], H['Lengua_Punta'][0]], (.014, .022)), suav=.95, grupo='len', par=7, col=lambda P, N: mzc((0, C['RO1']*.8), (1, C['RO0']*.95))(np.asarray(N)[:, 1]*.5 + .5)):
        F = fina(U, 12); S_ = []
        for i, p in enumerate(F): u = i/11; w = .0215*EC*(math.sin(math.pi*min(1, .30 + .70*u))**.6 if u < .99 else .10); d = uni(F[min(11, i + 1)] - F[max(0, i - 1)]); s_, n_ = marco(d, Y); S_.append(np.array([p + s_*math.cos(a)*w + n_*(math.sin(a)*.0070*(1 - .3*u) - .003*(1 - (abs(math.cos(a))))*(math.sin(a) > 0)) for a in np.arange(14)*TAU/14]))
        m.loft(S_, C['RO0'], 'Mojado', (True, True), jit=0)
    m.en('Cabeza')
    astas(m, HO, HR, EC, [(.040, .088, -.022), (.080, .180, -.070), (.170, .310, -.125), (.285, .440, -.122), (.360, .570, -.050), (.372, .690, .036), (.350, .770, .086)],
          [(.075, [(0, 0, 0), (.012, .030, .070), (.022, .095, .130), (.012, .170, .155)], .0215, .95), (.235, [(0, 0, 0), (.040, .020, .060), (.075, .072, .110), (.080, .140, .128)], .0190, .95), (.47, [(0, 0, 0), (.055, .022, .020), (.115, .070, .030), (.142, .145, .018)], .0200, 1), (.62, [(0, 0, 0), (-.020, .050, .050), (-.024, .115, .085), (-.010, .170, .090)], .0155, 1), (.70, [(0, 0, 0), (.060, .045, -.030), (.100, .110, -.050), (.104, .175, -.052)], .0170, 1), (.82, [(0, 0, 0), (-.045, .050, -.035), (-.062, .115, -.062), (-.050, .170, -.075)], .0145, 1)], r0=.0285)
    for k, (p, la) in enumerate(COLG):
        for l, z in (('R', 1), ('L', -1)): m.en(f'Colgante_{l}_{k + 1}'); colgante(m, L(np.array(p)*(z, 1, 1)) - Y*.012, la, f'as{k}{z}', (C['VE0'], C['CO1'], C['AZ0'])[k])
    m.en('Cabeza')
    for k, (p, la, cae) in enumerate((((.062, .110, .012), .066, (.5, -.75, .5)), ((.050, .118, -.055), .060, (.75, -.55, -.35)), ((.026, .116, .040), .054, (.10, -.45, .9)))):
        for z in (1, -1): copihue(m, L(np.array(p)*(z, 1, 1)), la, f'{k}{z}', cual=k + (z > 0)*3, cae=HR @ (np.array(cae)*(z, 1, 1)))
    for k in range(7):
        for z in (1, -1): a = -1.2 + k*.55; p = L((z*(.046 + .012*math.cos(a)), .092, -.022 + .034*math.sin(a))); d = HR @ uni(V(z*(.6 + .5*math.cos(a)), .10 + .15*(k % 2), .9*math.sin(a))); hoja(m, p, d, HR @ V(0, 1, .1), .066 + .012*(k % 3), .0175, C['HO2'], C['HO0'], dobla=(0, -.35, 0), oro=False, t=.0025)
    DI = [L((x, .092 + .012*(1 - (x/.066)**2), .034 + .034*(1 - (x/.066)**2))) for x in np.linspace(-.066, .066, 17)]; P1, N1 = c.apoya(np.array(DI), .004)
    with m.con(suav=.9, grupo='dia', par=11): m.tubo(P1, [.0036]*17, C['OR1'], 'Marfil', n=6, arriba=HR @ Y, jit=0)
    p, nn = c.apoya(np.array([L((0, .098, .072))]), .006); joya(m, p[0], nn[0], .0145, C['VE0'], 'fre')
    for k in (1, -1): p1, n1 = c.apoya(np.array([L((k*.030, .098, .064))]), .005); joya(m, p1[0], n1[0], .0080, C['CO1'], f'fr{k}')


def pelo(m, d):
    """Melena, barba, trenzas y cola."""
    c, W = d['c'], d['W']; g = np.random.default_rng(12); M, dat = [], []
    for capa_, (n, ab_, la0, wi) in enumerate(((46, .052, .33, 1.32), (46, .034, .35, 1.28), (44, .014, .36, 1.18))):
        for k in range(n):
            f = (k + .5*(capa_ % 2))/(n - .5); q = (1 if k % 2 else -1); cp = np.array(curva(CRESTA, min(1, f))); an = ab_*q*g.uniform(.80, 1.1); p, nn = c.toca(cp - V(0, .05, -.055) + X*an*.8, uni(V(an*9, .75 - .25*f, -.62)), .35, -.004); la = la0*(.72 + .42*math.sin(math.pi*min(1, .22 + .70*f)))*g.uniform(.88, 1.12); ond = g.uniform(-1, 1); at = .42 + .10*ond; hol = .010 + .013*capa_
            ts = np.array([.14, .32, .52, .74, 1.0]); Q = [p + X*q*(.075 + .020*capa_)*math.sin(math.pi/2*min(1, t*2.0)) + V(0, .030*capa_*.5*math.sin(math.pi*min(1, t*1.6)) - la*.92*t**1.25, -la*at*t - .050*t*t) + V(q*.008*math.sin(t*7 + k), .006*math.sin(t*9 + 2*k), 0) for t in ts]; M.append((np.concatenate([[p], peinar(c, Q, hol*np.array([.7, 1, 1.1, 1.2, 1.3]))]), wi*g.uniform(.88, 1.12))); dat.append((f, 'R' if q > 0 else 'L', p))
    raiz = W.calc(np.array([x[2] for x in dat]))
    def pm(i, P_):
        f, l, _ = dat[i]; k = max(0, min(2, int(np.searchsorted(FCRIN, f)) - 1)); v = max(0, min(1, (f - FCRIN[k])/(FCRIN[k + 1] - FCRIN[k]))); r = raiz[i]; j = np.argsort(-r)[:2]; r = r[j]/r[j].sum(); hs = [W.h[x] for x in j] + [f'Crin_{l}_{k + 1}_1', f'Crin_{l}_{k + 2}_1', f'Crin_{l}_{k + 1}_2', f'Crin_{l}_{k + 2}_2']
        def f_(P): u = dlin(P, P_)[1]; a, b = sm(.03, .26, u), sm(.36, .76, u); return hs, np.stack([(1 - a)*r[0], (1 - a)*r[1], (a - a*b)*(1 - v), (a - a*b)*v, a*b*(1 - v), a*b*v], 1)
        return f_
    mechones(m, M, mz(C['PE2'], C['PE1'], .82), C['PE0'], w=.0235, t=.0100, n=9, nl=5, nor=lambda p: uni(V(np.sign(p[0])*min(1, abs(p[0])*9), .45, -.25)), pesos=pm)
    g = np.random.default_rng(31); B = [np.array(curva([(0, CUE[4] + V(0, -.03, .06)), (.5, CUE[3] + V(0, -.03, .08)), (1, CUE[2] + V(0, .03, .12))], t + g.uniform(-.03, .03))) + X*(x + g.uniform(-.010, .010)) for t in np.linspace(.03, .97, 13) for x in np.linspace(-.080, .080, 10)]; rb = {}
    def pb(i, P_):
        w = W.calc(P_[:1])[0]; j = np.argsort(-w)[:2]; r = w[j]/w[j].sum(); v = float(sm(1.52, 1.34, P_[0][1])); hs = [W.h[x] for x in j] + ['Barba_1', 'Barba_2']
        return lambda P: (lambda a: (hs, np.stack([(1 - a)*r[0], (1 - a)*r[1], a*(1 - v), a*v], 1)))(.92*sm(.08, .65, dlin(P, P_)[1]))
    barba(m, c, B, lambda p, n: V(p[0]*1.6, -1, .05), .150, C['CR'], C['G0'], w=.0130, t=.007, suelta=.045, pesos=pb)
    for l, k in (('R', 1), ('L', -1)):
        with m.con(peso=tira(['Cabeza', f'Trenza_{l}_1', f'Trenza_{l}_2'], fina(TRE(k), 60), [H[f'Trenza_{l}_1'][0], H[f'Trenza_{l}_2'][0]], (.018, .040))): trenza(m, TRE(k), .0150, C['PE1'], C['PE0'], f'{k}', cuentas=(.36, .66, .985))
    b0 = V(0, 1.085, -.628); M = []; g = np.random.default_rng(8); pc = lambda i, P_: (lambda P: (lambda u: (lambda a, b: (['Cadera', 'Cola_1', 'Cola_2'], np.stack([1 - a, a - a*b, a*b], 1)))(sm(.0, .10, u), sm(.22, .55, u)))(dlin(P, P_)[1]))
    for k in range(34): a = g.uniform(-1, 1); al = k/33; la = .21 + .06*g.uniform(); d0 = uni(V(a*.50, .50 - .75*al, -.80)); M.append(([b0 + V(a*.020, .010 - .030*al, .012), b0 + d0*la*.40 + V(0, .022, 0), b0 + d0*la*.75 + V(a*.02, .008, 0), b0 + d0*la + V(a*.03, -.035, .0)], g.uniform(.85, 1.2)))
    mechones(m, M[:15], C['PE2'], C['PE0'], w=.022, t=.010, nor=lambda p: uni(V(p[0]*2, .8, -.5)), pesos=pc); mechones(m, M[15:], C['CR1'], C['G0'], w=.022, t=.010, nor=lambda p: uni(V(p[0]*2, -.3, -.9)), pesos=pc)


def ropa(m, d):
    c, solo_, cuello, W, tronco = (d[k] for k in ('c', 'solo', 'cuello', 'W', 'tronco')); tela = lambda a, b, y0, y1: (lambda P, N: mzc((0, a), (1, b))((P[:, 1] - y0)/(y1 - y0))); t7 = lambda P, N: np.stack([np.full(len(P), .5), np.full(len(P), 7.0)], 1); t10 = lambda P, N: np.stack([np.full(len(P), .5), np.full(len(P), 10.0)], 1); trama = lambda P, N: np.stack([P[:, 2] + P[:, 0]*.6, P[:, 1] + P[:, 0]*.4], 1)
    for (_, l_, _), (k, l) in zip(PA, (('Brazo', 'R'), ('Brazo', 'L'), ('Muslo', 'R'), ('Muslo', 'L'))): pezuna(m, l_, 1, huesos=(f'{TRAMO[k][2]}_{l}', f'{TRAMO[k][3]}_{l}'))
    def cae(bajo=0.0):          # la gualdrapa: arriba va con el lomo; los faldones cuelgan de su hueso
        def f(P): P = np.asarray(P, float); h_, w = tronco(P); a = .94*sm(1.03, .87, P[:, 1])*(sm(bajo - .03, bajo + .03, P[:, 1]) if bajo else 1); r = (P[:, 0] > 0)*1.0; return h_ + ['Manta_R', 'Manta_L'], np.concatenate([w*(1 - a[:, None]), (a*r)[:, None], (a*(1 - r))[:, None]], 1)
        return f
    WM = cae(); m.en('Cuerpo')
    def man(P): z = P[:, 2]; return np.minimum(np.minimum(z + .470, .055 - z), P[:, 1] - .790 - .038*np.cos((z + .2075)*TAU/.2625))
    su_m = lambda P: .016 + .020*sm(1.02, .82, P[:, 1]); O = m.prenda(solo_, su_m, man, h=.0105, col=tela(C['VE3'], C['VE1'], .78, 1.10), alfa=.7, uv=trama, uv2=t10, peso=WM)
    with m.con(peso=WM):
        with m.con(suav=.9, par=11): m.ribete(O, .0088, C['OR1'], 'Marfil', n=6, cada=3, jit=0)
        for o_, n_ in O:
            for i in range(0, len(o_) - 1, max(1, len(o_)//70)):
                if o_[i][1] < .885:
                    with m.con(suav=.5, par=7): m.mechon(o_[i], V(0, -1, 0) + n_[i]*.12, .046, .0058, .0035, C['OR1'], C['OR0'], arriba=n_[i], mat='Tela')
        for k in (1, -1):
            for zc in (-.340, -.075):
                for Q in ([(0, .845), (0, .91), (0, .985), (0, 1.045)], [(0, .885), (.040, .905), (.070, .950), (.080, 1.000)], [(0, .885), (-.040, .905), (-.070, .950), (-.080, 1.000)], [(.046, .915), (.044, .950), (.034, .985)], [(-.046, .915), (-.044, .950), (-.034, .985)]):
                    Z_ = fina([(z, y, 0) for z, y in Q], 10); O_ = np.array([V(0, y, zc + z) for z, y in Z_[:, :2]]); P1, N1 = solo_.toca(O_, np.repeat(V(k, 0, 0)[None], 10, 0), .5, .0); P1 = P1 + N1*(su_m(P1) + .002)[:, None]
                    with m.con(suav=.6, par=11): m.trazo(list(zip(P1, N1)), .0105, .0060, C['OR0'], 'Marfil', perfil=lambda t: 1 - .70*t)
                p, n = (x[0] for x in solo_.toca(np.array([V(0, .872, zc)]), np.array([V(k, 0, 0)]), .5, .034)); joya(m, p, n, .0165, C['CO1'], f'gu{k}{zc}')
    WC = cae(.80); O = m.prenda(solo_, lambda P: su_m(P) + .010, lambda P: .024 - np.abs(P[:, 2] + .2075), h=.0095, col=lambda P, N: np.repeat(C['CU1'][None], len(P), 0), alfa=.7, uv2=t7, peso=WC)
    with m.con(suav=.9, par=11, peso=WC): m.ribete(O, .0046, C['OR1'], 'Marfil', n=5, cada=4, jit=0)
    # pechera de hojas, filete y medallón
    m.en('Pecho'); ej = lambda t: mz(CUE[1], CUE[2], t)
    with m.con(peso=W):
        for f, (y, n, La, wi) in enumerate(((1.020, 11, .130, .043), (1.085, 11, .130, .043), (1.150, 10, .125, .042), (1.212, 9, .110, .040))):
            for i in range(n): a = (-1 + 2*(i + .5)/n)*1.45; cx = V(0, y, .20 + .55*(y - 1.0)); r = V(math.sin(a), -.05, math.cos(a)); p, nn = cuello.toca(cx, r, .5, .012); k = .5 + .5*math.sin(i*2.1 + f); placa(m, cuello, p, V(-r[0]*.25, -1, .05), La*(1 - .10*abs(a)), wi, .013 + .005*f, mz(C['VE2'], C['VE1'], .25 + .4*k), mz(C['VE1'], C['VE0'], .35 + .5*k), alza=.010, nu=7, borde=.0028, gr=f'pe{f}{i}')
        aa = np.linspace(-1.62, 1.62, 32); P1, Nn = cuello.toca(np.repeat(V(0, 1.236, .20 + .55*.236)[None], 32, 0), np.array([V(math.sin(a), .02 + .10*abs(a)/1.6, math.cos(a)) for a in aa]), .5, .024)
        with m.con(suav=.9, grupo='col', par=11): m.tubo(P1, [.0115]*32, C['OR1'], 'Marfil', n=8, arriba=Y, jit=0)
        for k in range(2, 30, 3): joya(m, P1[k] + Nn[k]*.008, Nn[k], .0070, (C['CO1'], C['AZ0'])[(k//3) % 2], f'cl{k}')
    dn = uni(CUE[2] - CUE[1]); S_, N_ = marco(dn, Z); pc, nc = cuello.toca(ej(.70), uni(N_*(1 if N_[2] > 0 else -1)), .4, .032); up_ = uni(Y - nc*nc[1]); la_ = np.cross(up_, nc)
    with m.con(peso=W.fijo(pc)):
        joya(m, pc, nc, .030, C['VE0']*1.15, 'med')
        for k in (1, -1):
            for j, (an, La, wi) in enumerate(((66, .120, .022), (40, .110, .021), (14, .095, .019), (-12, .075, .017))): a = math.radians(an); d_ = la_*k*math.cos(a) + up_*math.sin(a); placa(m, cuello, pc + d_*.030 - nc*.02, d_, La, wi, .030 - .001*j, C['OR1'], C['OR0'], oro=False, alza=.006, gr=f'am{k}{j}', nervio=False, mat='Marfil', nu=7)
        for k in (-2, -1, 0, 1, 2): colgante(m, pc - up_*(.030 - .004*abs(k)) + la_*k*.020 + nc*.004, .050 - .008*abs(k), f'pm{k}', (C['CO1'], C['AZ0'], C['CO1'])[abs(k)], cae=V(0, -1, 0) + nc*.18)
    for i, ((_, l_, _), h_) in enumerate(zip(PA, ('Cana_R', 'Cana_L', 'Canilla_R', 'Canilla_L'))):
        m.en(h_); B = Carne(); B.tubo(l_, RAD_D if i < 2 else RAD_T, k=.0, n=34); de = i < 2; a_, b_ = (l_[3], l_[5]) if de else (l_[3], l_[6]); d_ = uni(b_ - a_); fr = uni(Z - d_*d_[2]) if abs(d_[2]) < .8 else uni(Y - d_*d_[1]); p, nn = B.toca(mz(a_, b_, .02 if de else .10), fr, .12, .004); placa(m, B, p, d_, .200 if de else .250, .027, .0045, C['VE2'], C['VE0'], alza=.004, borde=.0030, gr=f'can{i}', t=.007)


def pollo_r(m, k):
    """Un polluelo: cuerpo, cabeza, ojos (se achatan para cerrarse), pico y dos alitas."""
    n, o, R, e = f'Pollo_{k + 1}', NI + POLLOS[k][0], marco_pollo(k), POLLOS[k][2]; l_ = en(o, R, e); KB = Carne(); KB.huevo(l_((0, -.070, -.004)), np.array((.050, .054, .050))*e, R, 0); KC = Carne(); KC.huevo(l_((0, 0, 0)), np.array((.0420, .0390, .0400))*e, R, 0)
    c = KB.copia(); c.huevo(l_((0, 0, 0)), np.array((.0420, .0390, .0400))*e, R, .02*e)
    for q in (1, -1): c.huevo(l_(OJ_P['c']*(q, 1, 1) + OJ_P['n']*(q, 1, 1)*.004), np.array((.0165, .0160, .0160))*e, R, .004*e, True)
    parpados(c, o, R, e, OJ_P); P, T, N = c.malla(.0046*e); W = Reparto([(KB, solo(n)), (KC, solo(n + '_C'))], .010); m.en(n); m.piel(P, T, N, lambda p, n_: mzc((-1, C['G1']), (.3, C['G0']), (1, C['G0']))(n_[:, 1])*1.0, uv=lambda p, n_: np.stack([p[:, 1]*3, p[:, 0]*3 + p[:, 2]*2], 1), uv2=lambda p, n_: np.stack([np.full(len(p), .5), np.full(len(p), 8.4)], 1), horneada=True, base=.60, peso=W)
    m.en(n + '_O'); ojos(m, o, R, e, 1, OJ_P, 'NE1', pest=0); g = np.random.default_rng(9 + k); B = [uni(g.normal(0, 1, 3)) for _ in range(300)]; B = [l_(b*np.array((.046, .044, .044)) + (V(0, 0, 0) if i % 2 else V(0, -.070, -.004))) for i, b in enumerate(B) if not (i % 2 and b[2] > .25 and b[1] < .75)]; pa, na = c.apoya(np.array(B), 0); w = W.calc(pa)
    for p, nn, w_ in zip(pa, na, w):
        v = uni(nn*.75 + g.normal(0, .30, 3) + V(0, -.45, 0)); m.en(W.h[int(np.argmax(w_))])
        with m.con(suav=.8, par=8.6): m.mechon(p - nn*.002, v, e*g.uniform(.014, .024), .0040*e, .0022*e, C['G1'], C['G0'], arriba=nn, mat='Pluma', jit_p=0)
    m.en(n + '_C')
    for j in range(5): a = (j - 2)*.30; p = l_((a*.02, .037, -.004)); penacho(m, [p, p + R @ V(a*.03, .026, -.004)*e, p + R @ V(a*.07, .046, -.018 - .01*(j % 2))*e], .0042*e, C['G2'], C['G3'], f'{n}c{j}', nb=6, nor=R @ Z)
    for sg, al, hu in ((1, .0090, '_C'), (-1, .0055, '_P')):
        m.en(n + hu); S_ = [np.array([l_(V(0, -.0055, .034 + .030*u) + V(.0115*(1 - u)**.8*math.cos(a), sg*al*(1 - u)**.7*abs(math.sin(a)), 0)) for a in np.linspace(0, math.pi, 9)] + [l_((0, -.0055 - sg*.0003, .034 + .030*u))]) for u in np.linspace(0, .98, 6)]
        with m.con(suav=.9, grupo=f'{n}p{sg}', pliegue=60, par=7): m.loft(S_, C['PI1'], 'Marfil', (True, True), jit=0)
    for l, q in (('R', 1), ('L', -1)):
        m.en(f'{n}_A_{l}'); b = V(q*.046, -.052, -.004)
        for j in range(6): a = math.radians(-20 + 22*j); pluma(m, l_(b + V(q*.004, -.004*j, .010 - .005*j)), R @ uni(V(q*.35, -math.cos(a)*.9, -.25 - .9*math.sin(max(0, a)))), R @ V(q, .25, 0), (.044 - .002*abs(j - 2))*e, .0085*e, C['G0'], C['G1'], C['G2'], gr=f'{n}a{l}{j}', nb=6)


class Pareja(Esculpido):
    """Astarco dibuja lo suyo y suma la malla de Saeta, ya hecha y achicada a su lugar en el nido."""
    otra = None
    def _armar(s, nombres, ix): A, B = super()._armar(nombres, ix), s.otra; n = len(A[0]); return tuple(np.concatenate(x) for x in zip(A[:7], B[:7])) + (np.concatenate([A[7], B[7] + n]),)
def construir(h=1.0, hornear=True):
    """h: detalle (1 = entero). La malla sale completa; aligera_piel.py la deja en su peso para el juego."""
    dirs = 90 if hornear else 12; g = S.construir(.0110/h); g.hornear(sin_mats=('Brillo',), dirs=dirs, fuera=('Flecha',), claras=[n for n in S.H if 'Parpado' in n or 'Ojo' in n]); a = g._armar([n for n in g.orden if g.piezas[n]['caras']], IX); otra = (a[0]*ESC_G + PISO_N,) + tuple(a[1:])
    Q_.C.update({k: rgb(v) for k, v in MARFIL.items()}); m = Pareja('Astarco', 5); m.jit = m.jit_p = .0; materiales(m); [m.pieza(n, *H[n]) for n in ORDEN]; m.otra = otra
    m.en('Cuerpo'); d = piel(m, .0125/h); cara_a(m, d['c']); pelo(m, d); ropa(m, d); m.en('Nido'); nido(m, NI, .165, .085); [pollo_r(m, k) for k in (0, 1)]; m.hornear(sin_mats=('Brillo',), dirs=dirs, claras=[n for n in H if n.startswith(('Ojo', 'Parpado', 'Lengua'))]); return m


if __name__ == '__main__':
    import time
    t = time.time(); m = construir(float(sys.argv[2]) if len(sys.argv) > 2 else 1.0); print(len(H), 'huesos', round(time.time() - t, 1), 's'); print(m.escribir_suave(sys.argv[1]), round(time.time() - t, 1), 's')
