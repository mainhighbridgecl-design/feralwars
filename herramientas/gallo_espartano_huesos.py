"""Esqueleto del Gallo Espartano: lo que tiene de propio sobre bipedo.py.

  casco     la nariz y las carrilleras giran sobre las rosetas; la cresta y el penacho no se mueven con ellas
  alas      cada pluma larga es un hueso con punta: con abre = 0 cuelgan del brazo, con abre = 1 se abren en abanico y se ve el amanecer
  golilla   54 plumas que se abren alrededor del cuello con un solo número
  escudo    va fijo al antebrazo y gira sobre él para mirar hacia donde se le pida; suelto, vuela como un disco
  lanza     en la mano izquierda del modelo (su derecha): «arma» la hace girar en la palma (180 = agarre por arriba del hombro)
  Capa      tela de verdad (pano.py) con el tajo para la cola
  Faldar    las tiras se levantan con el muslo que sube, y después se mecen solas
"""
import math, random
import numpy as np
from prismas import *
import bipedo
from bipedo import *
from pano import Pano
from buho_hechicero_huesos import hacia
Z_ = V(0, 0, 1)

PROPIO = dict(casco=(1, 1), capacete=(0, 0, 0), golilla=0.0, cresta=(1, 0), llamas=(0,)*7, penacho=(0, 0), alaD=(0, 0, -1, -.1, .5), alaI=(0, 0, -1, -.1, .5), escudo=(.35, .10, 1.0), recto=0.0, escL=(0, 0, 1, 1, 0, 0, 1, 0), lanL=(0, 0, 1, 1, 0, 1, 0, 0), desliza=0.0, rueda=0.0, esp=0.0, espL=(0, 0, 1, 1, 0, 1, 0, 0), tapa=0.0, ojosH=(0, 0), cola=(0, 0, 0), tela=(.45, 78), barba=0.0, brasas=0.0, tamE=1.0, tamL=1.0, asoma=(0, 0), mundo=0.0)
AT = dict(cadera=-.035, giro=-.028, torso=0.0, cabeza=.040, manoD=.030, manoI=.030, alaD=.05, alaI=.05, golilla=.05, casco=0.0, cola=.04, escudo=.03, arma=0.0)


AN_F = np.radians(np.arange(0, 88, 3.0)); L_F = np.array([.14, .20, .27, .34])
def extras(R):
    M0 = {}                                                       # base de cada pluma del ala en el molde
    for l, sg in (('D', 1), ('I', -1)):
        for n, tipo, i, hue in R.ALA[l]:
            d = uni(R.CAE + V(-sg*(.12 - .04*i), 0, 0)) if tipo == 'T' else uni(R.CAE + V(sg*.012*i, 0, 0)) if tipo == 'S' else uni(R.CAE*math.cos(math.radians(9 + 10.4*i)) + V(sg, 0, 0)*math.sin(math.radians(9 + 10.4*i))); M0[n] = M_(d, Z_)
    GG = {}                                                       # golilla abierta: un disco de plumas que mira hacia adelante, como un sol
    for (j, i), (g, v, n) in R.GOLA.items(): a = math.radians(g); c = math.cos(a); t = uni(V(math.sin(a), -c*(.80 if c > 0 else .34) + .17*(j - .7)*(1 - abs(c)*.5), .30*max(0, c) - .10 + .55*min(0, c))); GG[f'Gola{j}_{i}'] = M_(t, uni(V(0, .22, 1))) @ M_(v, n).T
    def ala(e, l, sg, p, poner, o, W, pos):
        P = e.P; R0 = W[e.raiz]; ab, tx, ty, tz, sig = (float(q) for q in p['ala' + l]); tr = R0 @ uni(V(sg*tx, ty, tz)); c0 = pos['Torso'].copy(); sh, el, wr = pos['Brazo' + l], pos['Antebrazo' + l], pos['Mano' + l]; hd = W['Mano' + l] @ e.ma[l]['d']; bT, bS = uni(el - sh), uni(wr - el); bP = uni(mz(hd, bS, sig)); atr = R0 @ V(0, 0, -1)
        def base(r, d1, b, fan=0.0):
            f = r - c0; f[1] = 0; f = uni(f); c = uni(-Y1 + f*.20 + atr*.16); d = hacia(c, d1, ab) if ab > .001 else c
            if abs(ab) < .999 and fan: d = uni(d + b*math.tan(math.radians(fan))*(1 - ab)*(1 - abs(np.dot(d, b))))
            q = cruz(d, b); m_ = float(np.linalg.norm(q)); n = sg*q - f*max(0, 1 - m_*1.7)*.9; return d, uni(n - d*np.dot(n, d))
        for n, tipo, i, hue in R.ALA[l]:
            r = pos[hue] + W[hue] @ (P[n] - P[hue])
            if tipo == 'T': d, nn = base(r, hacia(tr, -bT, .12 - .04*i), bT, -5 + 2*i)
            elif tipo == 'S': d, nn = base(r, hacia(tr, bS, .014*i), bS, -4 + 1.0*i)
            else: d, nn = base(r, hacia(tr, bP, (9 + 10.4*i)/92), bP, 5 + 2.6*i)
            pila = {'T': i - 1.5, 'S': i - 4, 'P': i - 3.5}[tipo]*.0080*(1 - ab); poner(n, W[hue].T @ M_(d, nn) @ M0[n].T, W[hue].T @ nn*pila); poner(n + 'b')
        for nom, hue, b, br in (('b', 'Brazo', bT, uni(R.CODO - R.HOMBRO)), ('a', 'Antebrazo', bS, uni(R.MUNECA - R.CODO)), ('m', 'Mano', bP, V(1, 0, 0))):
            r = pos[hue + l]; _, nn = base(r + b*.1, tr, b); br = br*V(sg, 1, 1); nn = nn - b*np.dot(nn, b); n0 = Z_ - br*np.dot(Z_, br); poner(f'Cob{l}{nom}', W[hue + l].T @ M_(b, nn) @ M_(br, n0).T)
    def f(e, p, poner, o, W, pos):
        v = lambda k, i=0: float(p[k][i]); R0, r0 = W[e.raiz], pos[e.raiz]
        dz, dy = p['asoma']                                       # la cabeza de gallina: se queda atrás y se adelanta de golpe en cada paso
        if abs(dz) + abs(dy) > 1e-4:
            d = V(0, dy, dz); o['Cuello']['t'] = o['Cuello'].get('t', 0) + d; d = W['Pecho'] @ d; mio = {'Cuello'}
            for n in e.m.orden:
                if n in pos and (n in mio or e.padre[n] in mio): mio.add(n); pos[n] = pos[n] + d
        # casco, cresta, penacho y golilla
        x, y, z = p['capacete']; poner('Casco', giro(x, y, z)); poner('Nasal', rx(-math.radians(R.SUBE_N)*(1 - v('casco')))); a = rx(-math.radians(R.SUBE_C)*(1 - v('casco', 1)))
        for l in 'DI': poner('Carrillera' + l, a)
        er, on = p['cresta']
        for i in range(7): poner(f'Cresta{i}', rx(-math.radians((1 - er)*(26 + 7*i) + on*math.sin(i*1.3))), e=max(.5, .55 + .45*er) if er < 1 else 1.0); poner(f'CrestaF{i}', ry(.35*math.sin(e.tic*9 + i*2.1)), e=max(.002, v('llamas', i)*(1 + .16*math.sin(e.tic*13 + i*1.7))))
        for l, sg in (('D', 1), ('I', -1)): poner('Brasa' + l, rx(.12*math.sin(e.tic*11 + sg)), e=max(.002, v('brasas')*(1 + .12*math.sin(e.tic*15 + sg*1.3))))
        ab, inc = p['penacho']
        for i in range(R.N_PEN): u = (i - (R.N_PEN - 1)/2)/((R.N_PEN - 1)/2); poner(f'Penacho{i}', eje_giro(Z_, math.radians(-ab*u)) @ rx(math.radians(inc)))
        g = v('golilla')
        for n, R1 in GG.items(): poner(n, mezcla_giro(I3, R1, min(1, g*(1 + .10*math.sin(e.P[n][0]*40 + e.P[n][2]*23)))), e=1 + .30*min(1, max(0, g)))
        for l, sg in (('D', 1), ('I', -1)): ala(e, l, sg, p, poner, o, W, pos); b = v('barba'); poner('Barba0' + l, rx(-math.radians(b))); poner('Barba1' + l)
        # cola: alza, abre en abanico y barre
        al, ab, ba = p['cola']; poner('Cola', giro(-al, ba, 0))
        for l, sg in (('D', 1), ('I', -1)):
            poner(f'Hoz{l}0', ry(math.radians(-sg*ab*.30)) @ rx(math.radians(-ab*.10)))
            for i in range(4): poner(f'Men{l}{i}0', ry(math.radians(-sg*ab*(.45 + .16*i)))); poner(f'Tim{l}{i}', ry(math.radians(-sg*ab*(.25 + .16*i))))
        # faldar: cada tira se abre lo justo para no atravesar los muslos
        H = W['Cadera'].T; Mu = [(H @ (pos['Muslo' + l] - pos['Cadera']), H @ (pos['Canilla' + l] - pos['Cadera'])) for l in 'DI']; sm = e.R.SUBE
        for i in range(R.N_FALDA):
            d = R.polar(360*i/R.N_FALDA); x0 = e.P[f'Falda{i}'] - e.P['Cadera']; an = AN_F; c_, s_ = np.cos(an), np.sin(an); v0 = uni(-Y1 + d*.20); ej = cruz(Y1, d); dn = cruz(ej, v0); D = v0*c_[:, None] - dn*s_[:, None]; X_ = x0 + D[:, None]*L_F[None, :, None]; mal = np.zeros(len(an), bool)
            for A, B_ in Mu: ab_ = B_ - A; tt = np.clip(((X_ - A) @ ab_)/np.dot(ab_, ab_), 0, 1); mal |= (np.linalg.norm(X_ - A - tt[..., None]*ab_, axis=2) < np.interp(tt, (0, .3, .6, 1), (.128, .146, .124, .084))).any(1)
            k = int(np.argmax(~mal)) if (~mal).any() else len(an) - 1; poner(f'Falda{i}', eje_giro(ej, -an[k]))
        Rm, rm = (I3, np.zeros(3)) if v('mundo') > .5 else (R0, r0)          # lo suelto va en medidas del cuerpo, o del piso si está tendido
        # escudo: fijo al antebrazo, mira hacia donde se le pide
        A = W['AntebrazoD']; um = uni(R.MUNECA - R.CODO); u = A @ um; de = R0 @ uni(p['escudo']); de = de - u*np.dot(de, u); nm = R.EJE_E[2] - um*np.dot(R.EJE_E[2], um); RE = M_(u, de if np.linalg.norm(de) > .05 else A @ nm) @ M_(um, nm).T; cd = (e.P['AntebrazoD'] + e.P['ManoD'])/2 - e.P['Escudo']; cd = cd - um*np.dot(cd, um)
        nw = RE @ R.EJE_E[2]; up = Y1 - nw*nw[1]; ue = RE @ R.EJE_E[1]; gi = math.atan2(float(np.dot(cruz(ue, up), nw)), float(np.dot(ue, up)))*v('recto') if np.linalg.norm(up) > .1 else 0.0; RE = eje_giro(nw, gi) @ RE          # recto: el emblema derecho aunque el brazo cuelgue
        poner('Escudo', A.T @ RE, A.T @ (A @ cd - RE @ cd), e=v('tamE')); poner('Porpax', eje_giro(R.EJE_E[2], -gi)); k = v('escL')
        if k > .001: q = p['escL']; n = uni(Rm @ uni(q[4:7])); s = Rm @ (Y1 if abs(uni(q[4:7])[1]) < .9 else -Z_); s = s - n*np.dot(s, n); s = uni(s) if np.linalg.norm(s) > .05 else marco(n)[0]; R1 = eje_giro(n, math.radians(float(q[7]))) @ M_(n, s) @ M_(R.EJE_E[2], R.EJE_E[1]).T; e.suelto('Escudo', mz(pos['Escudo'], rm + Rm @ np.array(q[1:4], float), k), mezcla_giro(W['Escudo'], R1, k), o, W, pos); poner('Porpax')
        # lanza y espada
        MI = e.ma['I']; a0 = MI['a']; GR = eje_giro(MI['n'], math.radians(v('arma'))); poner('Lanza', GR @ eje_giro(a0, math.radians(v('rueda'))), GR @ a0*v('desliza'), e=v('tamL')); k = v('lanL')
        if k > .001: q = p['lanL']; ax = uni(Rm @ uni(q[4:7])); s = cruz(ax, Rm @ Z_); s = s if np.linalg.norm(s) > .05 else cruz(ax, Rm @ V(1, 0, 0)); R1 = M_(ax, cruz(uni(s), ax)) @ M_(a0, cruz(V(1, 0, 0), a0)).T @ eje_giro(a0, math.radians(float(q[7]))); e.suelto('Lanza', mz(pos['Lanza'], rm + Rm @ np.array(q[1:4], float), k), mezcla_giro(W['Lanza'], R1, k), o, W, pos)
        poner('Vaina'); poner('Espada'); d_, n_, s_, B = R.EJES['Espada']; k = v('esp')
        if k > .001: RM = W['ManoI']; aw, dw = RM @ a0, RM @ MI['d']; Rt = M_(aw, dw) @ M_(-d_, s_).T; gr = pos['ManoI'] + RM @ (R.EJES['Lanza'][3] - e.P['ManoI']); e.suelto('Espada', mz(pos['Espada'], gr + aw*.055, k), mezcla_giro(W['Espada'], Rt, k), o, W, pos)
        k = v('espL')
        if k > .001: q = p['espL']; ax = uni(Rm @ uni(q[4:7])); s = cruz(ax, Rm @ V(1, 0, 0)); s = s if np.linalg.norm(s) > .05 else Rm @ Z_; R1 = eje_giro(ax, math.radians(float(q[7]))) @ M_(ax, uni(s)) @ M_(-d_, s_).T; e.suelto('Espada', mz(pos['Espada'], rm + Rm @ np.array(q[1:4], float), k), mezcla_giro(W['Espada'], R1, k), o, W, pos)
        poner('Cuna'); poner('Huevo'); poner('TapaH', rx(-math.radians(46*v('tapa')))); poner('OjosH', ry(math.radians(v('ojosH'))) @ rx(-math.radians(v('ojosH', 1))), (0, .020*v('tapa'), 0))
        for n in e.m.orden:                                       # lo demás va quieto en su madre: después lo mueven los resortes
            if n not in W and e.m.piezas[n]['escala'] > .5 and e.padre[n] in W: poner(n)
    return f


class Capa:
    """La capa cuelga de los hombros y choca con el cuerpo, las patas y la cola. tela = (cuánto aire la acompaña, ángulo máximo desde la espalda)."""
    def __init__(s, e, R): s.e, s.R = e, R; s.p = Pano(R.plano_capa(), gravedad=bipedo.G_*1.10, aire=2.6, doblez=.10, roce=.14, corte=R.CORTE); s.ag = R.agarre_capa(); s.X0, s.M0 = R.CAPA['malla'], R.CAPA['marcos']; s.sueltas = [f'Capa{f}_{c}' for f in R.FHC for c in R.CHC]; s.x = None
    def reinicia(s): s.x = None
    def paso(s, p, o, W, pos, dt, vi):
        P, T, t0 = s.e.P, W['Pecho'], pos['Pecho']; ag = t0 + (s.ag - P['Pecho']) @ T.T; ch = s.R.choques_capa(P, W, pos); ac, lim = (float(q) for q in p['tela'])
        if s.x is None: s.p.poner(t0 + (s.X0 - P['Pecho']) @ T.T); s.x = t0.copy()
        ve = np.clip((t0 - s.x)/dt, -14, 14); s.x = t0.copy(); s.p.paso(ag, ch, dt, vi + ve*ac)
        X_ = s.p.x.reshape(s.p.F, s.p.C, 3); d = X_[1:] - ag[None]; L = np.linalg.norm(d, axis=2); ab = uni(-T[:, 1]*.97 - T[:, 2]*.24); c = (d @ ab)/L; mal = c < math.cos(math.radians(lim))          # nunca se da vuelta por encima de la cabeza
        if mal.any(): q = d/L[..., None] - ab*c[..., None]; q /= np.maximum(1e-6, np.linalg.norm(q, axis=2, keepdims=True)); bien = (ab*math.cos(math.radians(lim)) + q*math.sin(math.radians(lim)))*L[..., None]; X_[1:][mal] += ((bien - d)*.30)[mal].astype(np.float32); s.p.v.reshape(s.p.F, s.p.C, 3)[1:][mal] *= .55
        for (f, c), (x, R_) in s.p.marcos(s.R.FHC, s.R.CHC).items(): n = f'Capa{f}_{c}'; o[n] = dict(r=T.T @ R_ @ s.M0[f, c][1].T, t=T.T @ (x - t0) - (P[n] - P['Pecho'])); W[n], pos[n] = T @ o[n]['r'], x


def esqueleto(m, R):
    bipedo.G_ = 9.8/R.ESCALA; bo = R.PLANTA - R.TOBILLO
    e = Bipedo(m, R.NOMBRE, R.EJES_MANO, R.EJE_OJO, eje_arma=R.EJES['Lanza'][0], arma=None, centro=(0, 1.05, 0), planta=(0, bo[1], bo[2]), parpado=100, extras=extras(R), rodillas=.10, lado='I', corva=True)
    e.agarre = R.EJES['Lanza'][3] - e.P['ManoI']; e.R = R; e.tic = 0.0; return e

def inercia(m, e, R):
    P = e.P; pu = lambda n: punta(m, P, n); N1, N2 = [], []
    for l, sg in (('D', 1), ('I', -1)):
        for n, tipo, i, hue in R.ALA[l]: k = {'T': i*.1, 'S': .3 + i*.04, 'P': .7 + i*.04}[tipo]; N1.append((n, P[n + 'b'] - P[n], mz(7.4, 5.6, k), .42, 24, .50, .06, .02)); N2.append((n + 'b', pu(n + 'b'), mz(6.6, 4.8, k), .30, 32, 1.0, .08, .03))
        for i in range(5): N1.append((f'Cai{l}{i}', pu(f'Cai{l}{i}'), 4.6 + .3*i, .30, 30, 1.1, .10, .03))
        for i in range(4): N1.append((f'Tim{l}{i}', pu(f'Tim{l}{i}'), 5.6 - .3*i, .28, 22, .9, .08, .03))
        N1.append((f'CintaL{l}', pu(f'CintaL{l}'), 0, 1.6, 90, 1.6, 1.0, .02))
    for (j, i) in R.GOLA: n = f'Gola{j}_{i}'; N1.append((n, pu(n), 6.8 + .5*((i*7 + j*3) % 5)/4, .30, 26, .8, .05, .02))
    for i in range(R.N_PEN): N1.append((f'Penacho{i}', pu(f'Penacho{i}'), 7.0 + .45*((i*5) % 4), .24, 20, .9, .03, .02))
    for i in range(7): N1.append((f'Cresta{i}', pu(f'Cresta{i}'), 7.6 - .22*abs(i - 3), .22, 13, .3, .03, .02))
    for i in range(R.N_FALDA): N1.append((f'Falda{i}', pu(f'Falda{i}'), 4.4 + .35*((i*3) % 4), .34, 34, .6, .12, .03))
    N1 += [('Cuna', V(-.12, -.20, .04), 0, 2.2, 30, .2, 1.0, .1), ('Bolsa', V(.01, -.10, .02), 5.0, .3, 22, .2, .3, .05), ('Vaina', V(.10, -.46, -.22), 3.6, .34, 26, .3, .25, .05)]
    # la cola: cadenas largas que arrastran su curva
    C_ = [Cadena(e, [f'Hoz{l}{i}' for i in range(5)], R.PUNTAS_H[f'Hoz{l}'], hz=(4.4, 2.3), amortigua=.26, aire=1.1, peso=.03, tope=.42, base=.34) for l in 'DI'] + [Cadena(e, [f'Men{l}{i}{j}' for j in range(R.HOCES[f'Men{l}{i}'])], R.PUNTAS_H[f'Men{l}{i}'], hz=(4.9 - .15*i, 2.9), amortigua=.27, aire=1.1, peso=.03, tope=.42, base=.34) for l in 'DI' for i in range(4)]
    C_ += [Cadena(e, ['Zorro0', 'Zorro1', 'Zorro2'], R.EJES['Zorro'], hz=(1.3, 1.2), amortigua=.42, aire=.9, peso=1.0, tope=.60, base=3.1)]
    for l, sg in (('D', 1), ('I', -1)): C_.append(Cadena(e, ['Barba0' + l, 'Barba1' + l], e.P['Barba1' + l] + V(sg*.004, -.105, .002), hz=(4.6, 3.4), amortigua=.24, aire=.5, peso=.18, tope=.55, base=.60))
    return Inercia(e, [N1, N2], C_, [Capa(e, R)])
