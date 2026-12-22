"""Esqueleto del Búho Hechicero (108): lo que tiene de propio sobre bipedo.py.

  alas      cada pluma larga es un hueso con punta. Con abre = 0 cuelgan del brazo como manga de túnica; con abre = 1 se abren en abanico entre
            la dirección «cola» y la mano. La cara de adentro (la noche) mira siempre al cuerpo, o adelante, o abajo, según cómo esté el brazo.
  Faldon    la túnica, tela de verdad (pano.py)
  Velas     las llamas buscan el cielo, se acuestan con el movimiento y titilan
  Libros    los tres libros persiguen su lugar con resortes, aletean y dan vuelta sus hojas
"""
import math, random
import numpy as np
from prismas import *
import bipedo
from bipedo import *
from pano import Pano, elipsoide, capsula

def hacia(a, b, k):
    """La dirección a girada una fracción k hacia b."""
    a, b = uni(a), uni(b); c = float(np.clip(np.dot(a, b), -1, 1)); t = math.acos(c)
    if t < 1e-4: return a
    if t > 3.10: b = uni(b + .1*marco(a)[0]); t = math.acos(float(np.clip(np.dot(a, b), -1, 1)))
    s = math.sin(t); return (math.sin((1 - k)*t)*a + math.sin(k*t)*b)/s

LA = (-1.00, 1.66, -.46, -72, 0, 5, .05, 0, 0, 0); LB = (-.66, 1.06, .92, 146, -28, 0, .93, 0, 0, 0); LC = (.86, 2.08, .22, 150, -6, 0, .62, .8, 0, 0)          # dónde esperan: x, y, z, giro, cabeceo, ladeo, abre, aletea, hojas, rígido
PROPIO = dict(nina=1.0, lustre=1.0, sombrero=(0, 0, 0), velas=(1, 1, 1, 1, 1), fria=0.0, perla=(1, 0), alaD=(0, 0, -1, -.1, .5), alaI=(0, 0, -1, -.1, .5), libA=LA, libB=LB, libC=LC, ojolib=(0, 0, .25), tic=(0, 1), garganta=0.0, cara_b=(0, 0, 1), rueda=0.0, libre=(0, 0, 1, 1, 0, 1, 0), tamL=(1, 1, 1), tela=(.50, 62), mundo=0.0, lengua=0.0, tamB=1.0)
AT = dict(cadera=-.040, giro=-.030, torso=0.0, cabeza=.045, manoD=.030, manoI=.045, alaD=.03, alaI=.03, sombrero=.02)


def extras(R):
    M0 = {}                                                       # base de cada pluma en el molde
    for l, sg in (('D', 1), ('I', -1)):
        for n, tipo, i, hue in R.ALA[l]:
            d = {'T': lambda: uni(R.CAE + V(-sg*(.10 - .05*i), 0, 0)), 'S': lambda: uni(R.CAE + V(sg*.012*i, 0, 0)), 'P': lambda: uni(R.CAE*math.cos(math.radians(8 + 9.6*i)) + V(sg, 0, 0)*math.sin(math.radians(8 + 9.6*i)))}[tipo](); M0[n] = M_(d, Z_)
    def ala(e, l, sg, p, poner, o, W, pos):
        P = e.P; R0 = W[e.raiz]; ab, tx, ty, tz, sig = (float(q) for q in p['ala' + l]); tr = R0 @ uni(V(sg*tx, ty, tz)); c0 = pos['Torso'].copy(); sh, el, wr = pos['Brazo' + l], pos['Antebrazo' + l], pos['Mano' + l]; hd = W['Mano' + l] @ e.ma[l]['d']; bT, bS = uni(el - sh), uni(wr - el); bP = uni(mz(hd, bS, sig)); atr = R0 @ V(0, 0, -1)
        def base(r, d0, d1, b, fan=0.0):
            f = r - c0; f[1] = 0; f = uni(f); c = uni(-Y1 + f*.17 + atr*.05) if d0 is None else d0; d = hacia(c, d1, ab) if ab > .001 else c
            if abs(ab) < .999 and fan: d = uni(d + b*math.tan(math.radians(fan))*(1 - ab)*(1 - abs(np.dot(d, b))))
            q = np.cross(d, b); m_ = float(np.linalg.norm(q)); n = sg*q - f*max(0, 1 - m_*1.7)*.9; return d, uni(n - d*np.dot(n, d))
        for n, tipo, i, hue in R.ALA[l]:
            r = pos[hue] + W[hue] @ (P[n] - P[hue])
            if tipo == 'T': d, nn = base(r, None, hacia(tr, -bT, .11 - .05*i), bT, -4 + 2*i)
            elif tipo == 'S': d, nn = base(r, None, hacia(tr, bS, .014*i), bS, -3 + 1.0*i)
            else: d, nn = base(r, None, hacia(tr, bP, (8 + 9.6*i)/92), bP, 5 + 2.4*i)
            pila = {'T': i - 1, 'S': i - 3.5, 'P': i - 4}[tipo]*.0085*(1 - ab)                    # plegadas, van una encima de la otra
            poner(n, W[hue].T @ M_(d, nn) @ M0[n].T, W[hue].T @ nn*pila); poner(n + 'b')
        for nom, hue, b, br in (('b', 'Brazo', bT, uni(R.CODO - R.HOMBRO)), ('a', 'Antebrazo', bS, uni(R.MUNECA - R.CODO)), ('m', 'Mano', bP, V(1, 0, 0))):          # las coberteras siguen el plano del ala
            r = pos[hue + l]; _, nn = base(r + b*.1, None, tr, b); br = br*V(sg, 1, 1); nn = nn - b*np.dot(nn, b); n0 = Z_ - br*np.dot(Z_, br); poner(f'Cob{l}{nom}', W[hue + l].T @ M_(b, nn) @ M_(br, n0).T)
    def f(e, p, poner, o, W, pos):
        v = lambda k, i=0: float(p[k][i]); k = v('nina')
        for l, sg in (('D', 1), ('I', -1)):
            c, n, la, up, _ = e.ojos[l]; poner('Nina' + l, dt=-n*.010*max(0, k - 1), e=k); poner('Lustre' + l, e=max(.002, v('lustre')))
            poner(f'Cejon{l}0', eje_giro(n, math.radians(sg*v('ceno' + l))) @ eje_giro(la, math.radians(-90*v('ceja' + l))))
            for i in (1, 2, 3): poner(f'Cejon{l}{i}')
        dy, tx, tz = p['sombrero']; poner('Sombrero', giro(x=tx, z=tz), (0, dy, 0))
        for l, sg in (('D', 1), ('I', -1)): ala(e, l, sg, p, poner, o, W, pos)
        # el bastón: gira en la mano para que la pluma muestre su cara; con «libre» flota solo donde se le pide
        A = W['ManoD'] @ eje_giro(e.ma['D']['n'], math.radians(v('arma'))); a0, b0 = e.ma['D']['a'], Z_; ej, bw = A @ a0, A @ b0; dc = W[e.raiz] @ uni(p['cara_b']); dc = dc - ej*np.dot(dc, ej)
        if np.linalg.norm(dc) > .12: g = math.atan2(np.dot(np.cross(bw, dc), ej), np.dot(bw, dc)); e.g_b = g if e.g_b is None else e.g_b + ((g - e.g_b + math.pi) % TAU - math.pi)*.14
        g = (e.g_b or 0.0) + math.radians(v('rueda')); poner('Baston', eje_giro(e.ma['D']['n'], math.radians(v('arma'))) @ eje_giro(a0, g), e=v('tamB')); k = v('libre')
        if k > .001: R0 = I3 if v('mundo') > .5 else W[e.raiz]; ax = uni(R0 @ np.array(p['libre'][4:7], float)); q = np.cross(ax, R0 @ uni(p['cara_b'])); R1 = M_(ax, np.cross(R0 @ uni(p['cara_b']), ax)) @ M_(a0, np.cross(Z_, a0)).T @ eje_giro(a0, math.radians(v('rueda'))); e.suelto('Baston', mz(pos['Baston'], (0 if v('mundo') > .5 else pos[e.raiz]) + R0 @ np.array(p['libre'][1:4], float), k), mezcla_giro(W['Baston'], R1, k), o, W, pos)
        poner('Perla', giro(x=12, y=v('perla', 1), z=8), (0, 0, .012*math.sin(math.radians(v('perla', 1)))), max(.002, v('perla')))
        for n in e.m.orden:                                       # lo demás va quieto en su madre: después lo mueven los resortes
            if n not in W and e.m.piezas[n]['escala'] > .5 and e.padre[n] in W: poner(n)
        for i in range(5): poner(f'Fria{i}', e=.002)
    return f
Z_ = V(0, 0, 1)


class Faldon:
    """La túnica cuelga de la cadera y choca con las piernas: al correr, se levanta y se le ven las medias. Es paño grueso: el aire que la rodea se
    mueve en parte con ella y nunca se da vuelta como un paraguas. tela = (cuánto aire la acompaña, ángulo máximo desde la cadera)."""
    def __init__(s, e, R): s.e, s.R = e, R; s.p = Pano(R.molde_faldon(), gravedad=bipedo.G_*1.15, aire=3.4, doblez=.16, roce=.12); s.ag = R.agarre_faldon(); s.X0, s.M0 = R.TUN['malla'], R.TUN['marcos']; s.sueltas = [f'Fal{f}_{c}' for f in R.FH for c in R.FCH]; s.x = None
    def reinicia(s): s.x = None
    def paso(s, p, o, W, pos, dt, vi):
        P, T, t0 = s.e.P, W['Cadera'], pos['Cadera']; ag = t0 + (s.ag - P['Cadera']) @ T.T; ch = s.R.choques_faldon(P, W, pos); ac, lim = (float(q) for q in p['tela'])
        if s.x is None: s.p.poner(t0 + (s.X0 - P['Cadera']) @ T.T); s.x = t0.copy()
        ve = np.clip((t0 - s.x)/dt, -14, 14); s.x = t0.copy(); s.p.paso(ag, ch, dt, vi + ve*ac)
        X_ = s.p.x.reshape(s.p.F, s.p.C, 3); d = X_[1:] - ag[None]; L = np.linalg.norm(d, axis=2); ab = -T[:, 1]; c = (d @ ab)/L; mal = c < math.cos(math.radians(lim))
        if mal.any():
            q = d/L[..., None] - ab*c[..., None]; q /= np.maximum(1e-6, np.linalg.norm(q, axis=2, keepdims=True)); bien = (ab*math.cos(math.radians(lim)) + q*math.sin(math.radians(lim)))*L[..., None]; X_[1:][mal] += ((bien - d)*.30)[mal].astype(np.float32); s.p.v.reshape(s.p.F, s.p.C, 3)[1:][mal] *= .55
        for (f, c), (x, R_) in s.p.marcos(s.R.FH, s.R.FCH).items(): n = f'Fal{f}_{c}'; o[n] = dict(r=T.T @ R_ @ s.M0[f, c][1].T, t=T.T @ (x - t0) - (P[n] - P['Cadera'])); W[n], pos[n] = T @ o[n]['r'], x


class Velas:
    """Cinco llamas: siempre hacia arriba, con retraso al moverse, y un temblor que no se repite igual en ninguna."""
    def __init__(s, e): s.e = e; s.sueltas = [f'{a}{i}' for a in ('Llama', 'Fria') for i in range(5)]; s.d = None
    def reinicia(s): s.d = None
    def paso(s, p, o, W, pos, dt, vi):
        e, S, x0 = s.e, W['Sombrero'], pos['Sombrero']; X_ = np.array([x0 + S @ (e.P[f'Llama{i}'] - e.P['Sombrero']) for i in range(5)])
        if s.d is None: s.d = np.tile(Y1, (5, 1)); s.u = np.zeros((5, 3)); s.xa = X_.copy()
        ve = np.clip((X_ - s.xa)/dt, -9, 9); s.xa = X_.copy(); t, T = (float(q) for q in p['tic']); fr = float(p['fria'][0]); n = max(1, int(round(dt*240)))
        for i in range(5):
            k = max(1, round(T*(1.7 + .23*i))); a = TAU*t/T; q = .5*math.sin(a*k + i*2.1) + .3*math.sin(a*k*2 + i*1.3 + 1) + .2*math.sin(a*k*3 + i*.7); q2 = .6*math.sin(a*k + i*1.1 + 2) + .4*math.sin(a*k*2 + i*3.1); me = uni(Y1 + (vi - ve[i])*.115 + V(q, 0, q2)*.10)
            for _ in range(n): s.u[i] += ((me - s.d[i])*380 - s.u[i]*22)*dt/n; s.d[i] = uni(s.d[i] + s.u[i]*dt/n)
            f = float(p['velas'][i]); est = 1 + .13*q + .05*min(3, np.linalg.norm(ve[i])); R_ = S.T @ lleva(Y1, s.d[i])
            for nom, w in (('Llama', f*(1 - fr)), ('Fria', f*fr*1.15)):
                w = max(0, w); g = V((1 - .10*q)*w, est*w**.8 if w > 0 else 0, (1 - .10*q)*w); o[f'{nom}{i}'] = dict(r=R_, s=np.maximum(.002, g)); W[f'{nom}{i}'], pos[f'{nom}{i}'] = S @ R_, X_[i]


class Libros:
    """Cada libro busca su lugar con un resorte (o lo sigue rígido, para que un mordisco pegue cuando debe), aletea con las tapas y pasa sus hojas."""
    HZ = {'A': 1.7, 'B': 2.1, 'C': 2.5}
    def __init__(s, e): s.e = e; s.sueltas = [f'Libro{k}{q}' for k in 'ABC' for q in ('', 'D', 'I', 'H0', 'H1')] + ['OjoLibro', 'ParLibro', 'Lengua', 'Sinhueso', 'Sinhueso2']; s.st = None
    def reinicia(s): s.st = None
    def paso(s, p, o, W, pos, dt, vi):
        e = s.e; R0, r0 = W[e.raiz], pos[e.raiz]; mu = float(p['mundo'][0]) > .5; Rb, rb = (I3, np.zeros(3)) if mu else (R0, r0); t, T = (float(q) for q in p['tic']); ini = s.st is None; s.st = {} if ini else s.st; n = max(1, int(round(dt*240)))
        for j, k in enumerate('ABC'):
            q = p['lib' + k]; x, y, z, ya, ca, la, ab, al, ho, ri = (float(a) for a in q); m_ = max(1, round(T*(.46 + .11*j))); a = TAU*t/T; flota = (V(.5*math.sin(a*m_ + j), math.sin(a*m_ + j*1.7), .4*math.cos(a*m_ + j*2.3))*(.030, .024, .042)[j])*(1 - ri); me = rb + Rb @ (V(x, y, z) + flota); Rm = Rb @ giro(ca + 3*math.sin(a*m_ + j)*(1 - ri), ya + 4*math.sin(a*m_ + j + 1)*(1 - ri), la)
            if ini: s.st[k] = [me.copy(), np.zeros(3), Rm.copy()]
            X_, U, Q = s.st[k]; om = TAU*s.HZ[k]
            if ri > .5: s.st[k] = [me, (me - X_)/dt*.35, mezcla_giro(Q, Rm, 1 - math.exp(-dt*40))]
            else:
                for _ in range(n): U = U + ((me - X_)*om*om - U*1.15*om)*dt/n; X_ = X_ + U*dt/n
                L = uni(Y1 + np.clip(U, -3, 3)*.10); s.st[k] = [X_, U, mezcla_giro(Q, lleva(Y1, L) @ Rm, 1 - math.exp(-dt*9))]
            X_, U, Q = s.st[k]; nb = 'Libro' + k; o[nb] = dict(r=R0.T @ Q, t=R0.T @ (X_ - r0) - (e.P[nb] - e.P[e.raiz]), s=max(.002, float(p['tamL'][j]))); W[nb], pos[nb] = Q, X_
            ka = max(1, round(T*(3.0 if k == 'C' else 1.6))); b = ab + al*(.20 + .22*math.sin(a*ka + j)); gi = -90*(1 - b)
            for l, sg in (('D', 1), ('I', -1)): o[nb + l] = dict(r=ry(math.radians(sg*gi))); W[nb + l], pos[nb + l] = Q @ o[nb + l]['r'], X_ + Q @ (e.P[nb + l] - e.P[nb])
            for h in (0, 1):                                      # las hojas sueltas van de una tapa a la otra; ho avanza una hoja por unidad
                u = (ho + .45*h) % 1.0; lim = max(4, 86*min(1, b)); g = mz(-lim + 3*h, lim - 5*h, suave(min(1, u/.62))) if ho > 0 else lim - 4 - 6*h; o[f'{nb}H{h}'] = dict(r=ry(math.radians(-90 - float(g)))); W[f'{nb}H{h}'], pos[f'{nb}H{h}'] = Q @ o[f'{nb}H{h}']['r'], X_ + Q @ (e.P[f'{nb}H{h}'] - e.P[nb])
        yo, po, par = (float(a) for a in p['ojolib']); A = W['LibroAD']; o['OjoLibro'] = dict(r=I3, t=V(-.034*yo, .034*po, 0)); o['ParLibro'] = dict(r=I3, s=V(1, 1, 1)); par = min(1, max(0, par)); o['ParLibro'] = dict(r=I3, s=V(1, 1.0 - .0*par, 1), t=V(0, 0, .030*(1 - par)))
        for n_ in ('OjoLibro', 'ParLibro'): W[n_], pos[n_] = A, pos['LibroAD'] + A @ (e.P[n_] - e.P['LibroAD'] + o[n_]['t'])
        # el marcador cuelga del libro como una lengua, esté el libro como esté; la lengua de verdad sale cuando muerde
        B_, h = W['LibroA'], dt/n; x = pos['LibroA'] + B_ @ (e.P['Lengua'] - e.P['LibroA']); ej = -B_[:, 1]; LL = .20
        if ini: s.q, s.uq, s.xq = x + ej*LL, np.zeros(3), x.copy()
        ux = (x - s.xq)/dt
        for i in range(n):
            s.uq = s.uq + (V(0, -bipedo.G_, 0) + ej*5.5 - (s.uq - vi*.5)*1.6)*h; q = s.q + s.uq*h; c_ = s.xq + ux*h*(i + 1); d = uni(q - c_); co = float(np.dot(d, ej)); lm = 1.75
            if co < math.cos(lm): d = ej*math.cos(lm) + uni(d - ej*co)*math.sin(lm)
            q = c_ + d*LL; s.uq = np.clip((q - s.q)/h, -12, 12); s.q = q
        s.xq = x.copy(); RL = lleva(ej, uni(s.q - x)); o['Lengua'] = dict(r=B_.T @ RL @ B_); W['Lengua'], pos['Lengua'] = RL @ B_, x
        k = float(p['lengua'][0]); a = TAU*t*2.6; o['Sinhueso'] = dict(r=ry(math.radians(9*math.sin(a) - 4)), s=V(max(.002, k), max(.002, k), max(.002, k**1.3))); o['Sinhueso2'] = dict(r=ry(math.radians(20*math.sin(a - 1.1) - 10)))
        for n_, pa in (('Sinhueso', 'LibroA'), ('Sinhueso2', 'Sinhueso')): W[n_], pos[n_] = W[pa] @ o[n_]['r'], pos[pa] + W[pa] @ (e.P[n_] - e.P[pa])*(1 if pa == 'LibroA' else k)


def esqueleto(m, R):
    bipedo.G_ = 9.8/R.ESCALA
    e = Bipedo(m, R.NOMBRE, R.EJES_MANO, R.EJE_OJO, eje_arma=R.EJES['Baston'][0], arma='Baston', centro=(0, 1.0, 0), planta=(0, -.095, .100), parpado=108, extras=extras(R), rodillas=.24)
    e.g_b = None; e.agarre = R.EJES['Baston'][3] - e.P['ManoD']; e.nib = e.agarre + e.ma['D']['a']*R.NIB; e.R = R; return e

def inercia(m, e, R):
    P = e.P; pu = lambda n: punta(m, P, n); N1, N2 = [], []
    for l, sg in (('D', 1), ('I', -1)):
        for n, tipo, i, hue in R.ALA[l]:
            k = {'T': i*.1, 'S': .3 + i*.05, 'P': .7 + i*.035}[tipo]; v = P[n + 'b'] - P[n]; N1.append((n, v, mz(6.2, 4.6, k), .42, 26, .55, .10, .02)); v2 = pu(n + 'b'); N2.append((n + 'b', v2, mz(5.6, 4.0, k), .30, 34, 1.1, .12, .03))
    N1 += [('Tintero', V(0, -.18, .02), 0, 2.2, 34, .2, 1.0, .1), ('Pergaminos', V(0, -.13, .02), 0, 2.8, 30, .2, 1.0, .1), ('Reloj', V(0, -.13, .01), 0, 2.4, 34, .2, 1.0, .1), ('Sombrero', V(0, .42, -.02), 6.0, .24, 7, .3, .02, .02)]
    panza = lambda W, pos: [(pos['Torso'] + W['Torso'] @ (V(0, .930, .016) - P['Torso']), W['Torso'], V(.500, .470, .545)), (pos['Cadera'] + W['Cadera'] @ (V(0, .66, .01) - P['Cadera']), W['Cadera'], V(.49, .22, .52))]
    ca = [Cadena(e, [f'Barba{i}' for i in range(4)], R.BARBA_FIN, hz=(4.0, 2.2), amortigua=.30, aire=1.3, peso=.10, tope=.50, base=.45, choca=panza)]
    for l, sg in (('D', 1), ('I', -1)): ca += [Cadena(e, [f'Barba{l}0', f'Barba{l}1'], V(sg*.232, 1.045, .540), hz=(4.2, 2.6), amortigua=.28, aire=1.3, peso=.10, tope=.50, base=.45, choca=panza), Cadena(e, [f'Cejon{l}{i}' for i in range(4)], R.CEJON[l][-1], hz=(7.5, 2.8), amortigua=.26, aire=1.2, peso=.02, tope=.45, base=.30)]
    ca.append(Cadena(e, ['Vano0', 'Vano1', 'Vano2'], R.VANO_PUNTA[0], hz=(9.0, 5.5), amortigua=.20, aire=.8, tope=.22, base=.12)); q = lambda v: R.SC + R.INCL @ v; ca.append(Cadena(e, ['Cono0', 'Cono1', 'Cono2'], q(R.CONO_FIN), hz=(4.6, 2.3), amortigua=.24, aire=1.0, peso=.04, tope=.45, base=.22))
    return Inercia(e, [N1, N2], ca, [Faldon(e, R), Colgante(e), Velas(e), Libros(e)])

class Colgante:
    """La luna de la punta del sombrero: un péndulo que cuelga del último tramo del cono."""
    sueltas = ['Colgante']
    def __init__(s, e): s.e, s.q = e, None
    def reinicia(s): s.q = None
    def paso(s, p, o, W, pos, dt, vi):
        e = s.e; n = 'Colgante'; pa = 'Cono2'; x = pos[pa] + W[pa] @ (e.P[n] - e.P[pa]); L = .12; k = max(1, int(round(dt*240))); h = dt/k
        if s.q is None: s.q = x - Y1*L; s.u = np.zeros(3); s.x = x.copy()
        ux = (x - s.x)/dt
        for i in range(k): s.u = s.u + (V(0, -bipedo.G_, 0) - (s.u - vi*.3)*1.2)*h; q = s.q + s.u*h; c = s.x + ux*h*(i + 1); q = c + uni(q - c)*L; s.u = np.clip((q - s.q)/h, -12, 12); s.q = q
        s.x = x.copy(); R_ = lleva(-Y1, s.q - x) @ ry(math.atan2(W['Cabeza'][0, 2], W['Cabeza'][2, 2])); o[n] = dict(r=W[pa].T @ R_); W[n], pos[n] = R_, x
