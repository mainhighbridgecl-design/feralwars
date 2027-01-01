"""Del cuerpo del Golden al del Labrador: las posturas se escriben con las medidas del Golden y las hace un perro más alto, más ancho y de brazos más largos.

Así sirve el oficio que ya está hecho (cómo se toma un báculo, cómo se cae, cómo se monta) sin que se le noten las costuras. No basta con agrandar los números: una pata en el hocico
quedaría flotando y otra en la cadera, metida en el cuerpo. Por eso hay dos esqueletos. El viejo (labrador_luna_antes.json: solo dónde nace cada pieza del Golden) hace la
postura tal como se escribió, y de ahí se mira qué estaba tocando cada mano: la cara, el pecho, un muslo, el suelo, el arma o nada. El nuevo toca lo mismo en su propio cuerpo.

    e.resolver(p)       recibe la postura escrita para el viejo y arma al nuevo
    e.viejo             el esqueleto del Golden, con el que se escriben los agarres (espada, palma, puño) y se calculan los efectos de cada clip
    e.pasa(p, W, pos)   el mapa de los efectos: de un punto de allá al mismo lugar en el cuerpo de ahora

    python3 herramientas/labrador_luna_traduce.py     vuelve a sacar las medidas del Golden
"""
import json, math, os, types
import numpy as np
from prismas import *
from raton_ladron_huesos import TAU
from bipedo import Bipedo, I3, M_, cruz, lleva, mezcla_giro
AQUI = os.path.dirname(os.path.abspath(__file__)); ARCHIVO = os.path.join(AQUI, 'labrador_luna_antes.json'); Y = V(0, 1, 0)
def saca():
    """Las medidas del Golden que hacen falta, a un archivo: así el Labrador no depende de armar al otro."""
    import golden_retriever_vivo as R; m = R.construir(False, 1.0, luz_=0); L = lambda q: np.round(np.asarray(q, float), 5).tolist(); G, a, f, n = R._ejes_arma()
    json.dump(dict(piezas={k: [L(q['pivote']), q['padre'], float(q['escala'])] for k, q in m.piezas.items()}, mano={l: [L(x) for x in q] for l, q in R.EJES_MANO.items()}, ojo={l: [L(x) if np.ndim(x) else float(x) for x in q] for l, q in R.EJE_OJO.items()}, arma=[L(x) for x in (G, a, f, n)], pistola={l: [L(x) for x in R.ejes_pistola(l)] for l in 'DI'},
                   juntas=[L(x) for x in R.JUNTAS], gola={k: [g, L(d)] for k, (g, d) in R.GOLA.items()}, com={l: L(x) for l, x in R.EJE_COM.items()}, HC=L(R.HC), tobillo=L(R.TOBILLO), planta=L(R.PLANTA), tronco=[L(q) for q in R.TRONCO], cadera=[L(q) for q in R.CADERA]), open(ARCHIVO, 'w'))
if __name__ == '__main__': saca(); raise SystemExit
import labrador_luna as MC, labrador_luna_vivo as VI
DATOS = json.load(open(ARCHIVO)); A_ = lambda q: np.array(q, float)
KZ = .78/VI.ESCALA                                              # el paso: con esto camina y corre a la misma velocidad que todos, contando su porte
KPA = 1.40                                                      # las patas en el aire: lo que crecieron del muslo al tobillo
KE = 1.20                                                       # el tamaño de los efectos y lo que se abren
KB = 1.27                                                       # los brazos y las armas
R1 = types.SimpleNamespace(N_COLA=9, JUNTAS=[A_(q) for q in DATOS['juntas']], GOLA={n: (g, A_(d)) for n, (g, d) in DATOS['gola'].items()}, EJE_COM={l: A_(q) for l, q in DATOS['com'].items()}, HC=A_(DATOS['HC']), COLA_BASE=(0, .800, -.215), viejo=True, ejes_pistola=lambda l: tuple(A_(q) for q in DATOS['pistola'][l]), FUNDA={l: (V(sg*.414, .590, .085), uni(V(-sg*.015, -1, -.03))) for l, sg in (('D', 1), ('I', -1))})
R1.h_ = lambda x, y, z: R1.HC + V(x, y, z)

def _seccion(T):
    Q = np.array(T, float); ys = np.linspace(Q[0][0], Q[-1][0], 200); G = np.array([curva([(q[0], q[1:]) for q in Q], y) for y in ys])
    def f(y): return [float(np.interp(y, ys, G[:, i])) for i in range(4)]                                               # z, lado, adelante, atrás
    return f
_T1, _C1, _T2, _C2 = _seccion(DATOS['tronco']), _seccion(DATOS['cadera']), _seccion(MC.TRONCO), _seccion(MC.CADERA)
_YS = ((.0, .0), (.60, .85), (.735, .99), (.845, 1.105), (.915, 1.18), (1.0, 1.275), (1.09, 1.38), (1.18, 1.49), (1.262, 1.60), (1.335, 1.70), (1.402, 1.785), (1.50, 1.90), (1.735, 2.143), (2.03, 2.476), (3.0, 3.60))      # a qué altura de él corresponde cada altura del otro
def ya(y): return float(np.interp(y, [a for a, _ in _YS], [b for _, b in _YS]))
def _radio(sec, y, s, c): z, a, f, b = sec(y); return z, ((abs(s)/a)**2.2 + (abs(c)/(f if c >= 0 else b))**2.2)**(-1/2.2)
SUAVE = lambda d, a, b: 1 - suave((d - a)/(b - a))
LIMBOS = ((('Muslo', 'Canilla'), (.165, .120), (.215, .145)), (('Canilla', 'Pie'), (.110, .088), (.145, .098)))              # de dónde a dónde, y lo gordo que era y que es
RIGIDAS = {'Mandoble': KB, 'Escopeta': KB, 'PistolaD': 1.24, 'PistolaI': 1.24, 'Cola8': 1.25}                                                                # lo que lleva en la mano, y cuánto creció

class Anclas:
    """Las partes del cuerpo viejo y del nuevo, ya en su pose: con ellas se pasa un punto de uno al otro."""
    def __init__(s, P1, P2, W1, pos1, W2, pos2): s.P1, s.P2, s.W1, s.pos1, s.W2, s.pos2 = P1, P2, W1, pos1, W2, pos2
    def cabeza(s, x):
        q = s.W1['Cabeza'].T @ (x - s.pos1['Cabeza']) + s.P1['Cabeza'] - R1.HC; e = (q - V(0, 0, .06))/V(.34, .30, .46); k = float(np.linalg.norm(e)); d = float(np.linalg.norm(q - V(0, 0, .06)))*(1 - 1/max(k, 1.0)); return d, s.pos2['Cabeza'] + s.W2['Cabeza'] @ (VI.crecido(q*V(1, 1, .985) + MC.HC) - s.P2['Cabeza'])
    def tronco(s, x):
        t = s.W1['Torso'].T @ (x - s.pos1['Torso']) + s.P1['Torso']; c = s.W1['Cadera'].T @ (x - s.pos1['Cadera']) + s.P1['Cadera']; k = suave((t[1] - .80)/.20); R = []
        for q, n, sa, sb, y0, y1 in ((c, 'Cadera', _C1, _C2, .625, .900), (t, 'Torso', _T1, _T2, .870, 1.400)):
            y = min(y1, max(y0, q[1])); z = sa(y)[0]; v = V(q[0], 0, q[2] - z); r = max(1e-6, float(np.hypot(v[0], v[2]))); se, co = v[0]/r, v[2]/r; _, ra = _radio(sa, y, se, co); y2 = ya(y); z2, rb = _radio(sb, y2, se, co); fuera = r - ra
            r2 = rb + fuera if fuera > 0 else rb*r/ra; R.append((math.hypot(max(0.0, fuera), q[1] - y), s.pos2[n] + s.W2[n] @ (V(se*r2, y2 + (q[1] - y), z2 + co*r2) - s.P2[n])))
        return R[0][0]*(1 - k) + R[1][0]*k, R[0][1]*(1 - k) + R[1][1]*k
    def pierna(s, x):
        me = (9.0, x)
        for l in 'DI':
            for (a, b), ra, rb in LIMBOS:
                A, B, C, D = s.pos1[a + l], s.pos1[b + l], s.pos2[a + l], s.pos2[b + l]; u = B - A; t = min(1.0, max(0.0, float((x - A) @ u/(u @ u)))); v = x - A - u*t; r = max(1e-6, float(np.linalg.norm(v))); g1 = ra[0] + (ra[1] - ra[0])*t; g2 = rb[0] + (rb[1] - rb[0])*t
                if r - g1 < me[0]: w = s.W2[a + l] @ s.W1[a + l].T @ v/r; me = (r - g1, C + (D - C)*t + w*(g2 + r - g1 if r > g1 else g2*r/g1))
        return me
    def rigida(s, n, x, k): q = s.W1[n].T @ (x - s.pos1[n]); return s.pos2[n] + s.W2[n] @ (q*k)

def junta_pesos(L, x0):
    """L: [(peso, lugar)]. Lo que nadie reclama se queda en x0."""
    w = np.array([q[0] for q in L]); m = float(w.max()) if len(w) else 0.0
    if m <= 1e-6: return x0
    k = w*w; k /= k.sum(); return x0*(1 - m) + sum(a*q[1] for a, q in zip(k, L))*m

CUERPO_ = {'Cadera', 'Torso', 'Pecho', 'Cuello', 'Cabeza', 'Mandoble', 'Escopeta'} | {a + l for a in ('Hombro', 'Brazo', 'Antebrazo', 'Mano', 'Muslo', 'Canilla', 'Pie') for l in 'DI'}
def _viejo(completo, extras):
    P = DATOS['piezas']; raiz = next(n for n, q in P.items() if q[1] is None); nom = lambda n: 'Labrador' if n == raiz else n; m = types.SimpleNamespace(orden=[nom(n) for n in P if completo or n == raiz or n in CUERPO_]); m.piezas = {nom(n): dict(pivote=A_(q[0]), padre=nom(q[1]) if q[1] else None, escala=q[2]) for n, q in P.items() if nom(n) in m.orden}
    G, a, f, n = (A_(q) for q in DATOS['arma']); bo = A_(DATOS['planta']) - A_(DATOS['tobillo']); ojo = {l: tuple(A_(q) if isinstance(q, list) else q for q in L) for l, L in DATOS['ojo'].items()}
    e = Bipedo(m, 'Labrador', {l: tuple(A_(q) for q in L) for l, L in DATOS['mano'].items()}, ojo, eje_arma=a, arma=None, centro=(0, .85, 0), planta=(0, bo[1], bo[2]), parpado=60, extras=extras(R1), rodillas=.24, lado='I', codos=None)
    e.filo = f; e.agarre = {'I': G - e.P['ManoI']}; e.agarre['D'] = e.agarre['I']*V(-1, 1, 1); e.R = R1; return e

CADERA_K, PIE_XZ = V(1.35, 1.40, 1.35), V(KZ*1.08, 1.30, KZ)
HONDO = dict(Totem=.14, Espinas=.14, Monta=9, Monta_corre=9, Monta_r=9, Monta_corre_r=9)                                     # cuánto se puede enterrar un arma: la clava en la tierra, o va montado y el piso queda más abajo
def _puntas(e):
    """Las puntas de cada arma, por clase: las que podrían tocar el piso."""
    D = np.array([V(math.cos(a)*math.cos(b), math.sin(b), math.sin(a)*math.cos(b)) for b in np.linspace(-1.5, 1.5, 9) for a in np.arange(12)*TAU/12]); S = {}
    for c, n, a in (('brujo', 'Mandoble', 'arma'), ('chaman', 'Mandoble', 'arma_chaman'), ('rastreador', 'Escopeta', 'arma_rastreador')):
        Q = [np.asarray(f[0], float) for f in e.m.piezas.get(n, {}).get('caras', ()) if f[3].endswith('|' + a)]
        if Q: Q = np.concatenate(Q) - e.P[n]; S[c, n] = Q[np.unique((Q @ D.T).argmax(0))]
    return S
def _grados(R):
    """Al revés que giro(): de la matriz a sus grados."""
    return np.degrees([math.asin(max(-1, min(1, -R[1, 2]))), math.atan2(R[0, 2], R[2, 2]), math.atan2(R[1, 0], R[1, 1])])
def traductor(e, extras):
    """Le enseña al esqueleto nuevo e a recibir las posturas del viejo."""
    base = e.resolver; R1.ESCALA = e.R.ESCALA; e.viejo = _viejo(True, extras); chico = _viejo(False, extras); so = set(chico.P)
    grande = Bipedo(types.SimpleNamespace(orden=[n for n in e.m.orden if n in so], piezas={n: dict(pivote=e.P[n], padre=e.padre[n], escala=1.0) for n in so if n in e.P}), e.raiz, {l: (e.ma[l]['d'], e.ma[l]['n'], e.ma[l]['s']) for l in 'DI'}, e.ojos, eje_arma=e.ma['I']['a'], centro=e.centro, planta=e.planta, parpado=e.par, rodillas=e.rod, lado=e.lado, codos=None, extras=extras(e.R)); grande.filo, grande.agarre, grande.R = e.filo, e.agarre, e.R
    ka = (e.br['D']['a'] + e.br['D']['b'])/(chico.br['D']['a'] + chico.br['D']['b']); a0 = e.ma['I']['a']
    def cuerpo(p):
        """Lo que no son las manos: la cadera a su altura, los pies más abiertos, los saltos más altos."""
        q = {k: v.copy() for k, v in p.items()}; q['cadera'] = q['cadera']*CADERA_K; r = q['raiz']; q['raiz'] = r*V(KZ, 1.25 if r[1] > 0 else 1.35, KZ)
        for l in 'DI': f = q['pie' + l]; su = min(1.0, max(0.0, float(f[7]))); f[:3] = f[:3]*(PIE_XZ*(1 - su) + KPA*su)
        for l in 'DI': q['oreja' + l][1] = max(-60.0, q['oreja' + l][1])                                                 # ni con el viento se le dan vuelta por encima del sombrero
        q['desliza'] = q['desliza']*KB; q['espL'][1:4] *= KB; return q
    AR = _puntas(e)
    def acuesta(q):
        """Tendido: los hombros son más anchos que antes. Sube lo que se le hunde la cadera, el pecho se ladea lo que falte y la cabeza se apoya en el piso."""
        for _ in range(2):
            _, W, pos = grande.resolver(q); ca = max(0.0, max(.170 - pos['Muslo' + l][1] for l in 'DI')); ho = max(0.0, max(.150 - pos['Brazo' + l][1] for l in 'DI'))
            if ca + ho <= 1e-4: break
            q['raiz'][1] += ca; ho = max(0.0, ho - ca); u = W['Torso'][:, 1]; n = cruz(u, Y)
            if ho > 0 and np.linalg.norm(n) > .3: q['torso'][:] = _grados(W['Cadera'].T @ eje_giro(n, math.asin(min(.5, ho/.62))) @ W['Torso'])
        for _ in range(2):                                                                                              # al caerse o levantarse, ningún pie pasa por debajo del piso
            _, W, pos = grande.resolver(q); R0 = W[e.raiz]; ya_ = True
            for l in 'DI':
                x = pos['Pie' + l]; h = max(.130 - x[1], .045 - (x + W['Pie' + l] @ V(0, -.110, .230))[1])
                if h > .004 and getattr(e, 'clip', '')[:5] != 'Monta': q['pie' + l][:3] += R0.T @ V(0, h, 0); ya_ = False
            if ya_: break
        else: _, W, pos = grande.resolver(q)
        c = pos['Cabeza'] + W['Cabeza'] @ (VI.crecido(MC.HC) - e.P['Cabeza']); k = suave((.66 - pos['Cuello'][1])/.22); gap = max(0.0, c[1] - .335)
        if k > 0 and gap > 0: b = V(0, -min(gap, .26)*k, 0); q['_baja'] = b; pos['Cabeza'] = pos['Cabeza'] + b
        return W, pos
    def resolver(p):
        q = cuerpo(p); _, W1, pos1 = chico.resolver(p); W2, pos2 = acuesta(q); an = Anclas(chico.P, e.P, W1, pos1, W2, pos2); R0, r0 = W2[e.raiz], pos2[e.raiz]; X = {}
        for l, sg in (('D', 1), ('I', -1)):
            Rm = W1['Mano' + l]; x = pos1['Mano' + l] + Rm @ chico.agarre[l]; S1 = pos1['Torso'] + W1['Torso'] @ (chico.P['Brazo' + l] - chico.P['Torso']); S2 = pos2['Torso'] + W2['Torso'] @ (e.P['Brazo' + l] - e.P['Torso'])
            L = [(SUAVE(d, .05, .30), z) for d, z in (an.cabeza(x),)] + [(SUAVE(d, .03, .22), z) for d, z in (an.tronco(x),)] + [(SUAVE(d, .02, .16), z) for d, z in (an.pierna(x),)]
            y = junta_pesos([(min(1.0, w), z) for w, z in L], S2 + (x - S1)*ka); su = SUAVE(x[1], .10, .42); y[1] = y[1]*(1 - su) + x[1]*1.24*su; X[l] = (x, y, Rm)                              # cerca del suelo, el suelo manda
        dm = float(p['dosm'][0]); d = X['D'][0] - X['I'][0]; w = SUAVE(float(np.linalg.norm(d)), .20, .46)*(1 - min(1, dm))                        # las dos manos juntas siguen juntas
        if w > 0: c = (X['D'][1] + X['I'][1])/2; X = {l: (x, y*(1 - w) + (c + d*sg*.5*1.20)*w, R) for (l, (x, y, R)), sg in zip(X.items(), (1, -1))}
        def pon(l, y, Rm): H = R0.T @ Rm @ chico.ma[l]['M']; a, dd = H[:, 0], cruz(H[:, 0], H[:, 1]); R_ = R0 @ M_(a, cruz(dd, a)) @ e.ma[l]['M'].T; z = q['mano' + l]; z[:3] = R0.T @ (y - R_ @ e.agarre[l] - r0); z[3:6], z[6:9] = a, dd; z[10:13] = 0, 0, 1; return R_
        pl = float(p['espL'][0])
        if pl > .5 and dm < .5: m0 = pos1['Mandoble']; d_ = float(np.linalg.norm(np.cross(X['I'][0] - m0, W1['Mandoble'] @ chico.ma['I']['a'])))     # apoyado en el bastón plantado, la mano va al bastón
        else: d_ = 9.0
        RI = None
        for l, (x, y, Rm) in X.items():
            if l == 'I' and d_ < .05: q_ = q['espL']; ax = uni(R0 @ q_[4:7]); t = float((x - m0) @ (W1['Mandoble'] @ chico.ma['I']['a']))*KB; y = r0 + R0 @ q_[1:4] + ax*t; X[l] = (x, y, Rm)
            R_ = pon(l, y, Rm)
            if l == 'I': RI = R_
        if dm > .02:                                                                                                    # la izquierda también sostiene el arma: va al mismo lugar del mango, que ahora es más largo
            ar = 'Escopeta' if float(p['esco'][0]) < .5 else 'Mandoble'; u = float((X['D'][0] - pos1[ar]) @ (W1[ar] @ chico.ma['I']['a'])); fuera = X['D'][0] - pos1[ar] - W1[ar] @ chico.ma['I']['a']*u; G0 = X['I'][1]; ax = RI @ a0; y = G0 + ax*(u - float(p['desliza'][0])*0 - float((X['I'][0] - pos1[ar]) @ (W1[ar] @ chico.ma['I']['a'])))*KB + fuera; x0, y0, Rm = X['D']; pon('D', y0*(1 - dm) + y*dm, Rm)
        mem = dict(e._mem) if hasattr(e, '_mem') else None; sal = base(q); c = getattr(e, 'clase', None)
        if c is None: return sal
        for _ in range(2):                                                                                              # las armas crecieron: ninguna se entierra al tomarla ni al dejarla
            o, W, pos = sal; n = 'Escopeta' if c == 'rastreador' else 'Mandoble'
            if (c, n) not in AR or float(p['tamE'][0]) < .5 or n not in W: return sal
            h = -.010 - HONDO.get(getattr(e, 'clip', ''), 0.0) - float((AR[c, n] @ W[n].T)[:, 1].min() + pos[n][1])
            if h <= .004: return sal
            k = float(q['espL'][0]); a = W[n] @ a0
            if c != 'rastreador' and a[1] > .5 and k < .5 and dm < .5: q['desliza'] = q['desliza'] + h/a[1]                            # el báculo resbala por la mano
            else:
                for l in ('I', 'D') if dm > .5 else ('I',): q['mano' + l][:3] += W[e.raiz].T @ V(0, h, 0)*(1 - min(1.0, k))
            if k > .001: q['espL'] = q['espL'].copy(); q['espL'][2] += h
            e._mem = mem; sal = base(q)
        return sal
    e.resolver = resolver
    def pasa(p, W, pos):
        """El mapa de los efectos: con la postura p del viejo y el nuevo ya resuelto."""
        _, W1, pos1 = e.viejo.resolver(p); an = Anclas(e.viejo.P, e.P, W1, pos1, W, pos); va = [(n, k) for n, k in RIGIDAS.items() if n in W1 and n in W and (n[:3] not in ('Esc', 'Pis') or getattr(e, 'clase', '') == 'rastreador') and (n != 'Mandoble' or getattr(e, 'clase', '') != 'rastreador')]
        def punto(x):
            x = np.asarray(x, float); b = V(x[0]*KE, ya(x[1]) if x[1] < 2.3 else ya(2.3) + (x[1] - 2.3)*1.15, x[2]*KE); L = []
            d, z = an.cabeza(x); L.append((SUAVE(d, .20, .75), z))
            for n, k in va:
                if n in ('Mandoble', 'Escopeta'): a = W1[n] @ e.viejo.ma['I']['a']; t = float((x - pos1[n]) @ a); d = float(np.linalg.norm(x - pos1[n] - a*min(1.25, max(-.9, t))))
                elif n[:3] == 'Pis': a = W1[n] @ R1.ejes_pistola(n[-1])[0]; t = float((x - pos1[n]) @ a); d = float(np.linalg.norm(x - pos1[n] - a*min(.45, max(0, t))))
                else: d = float(np.linalg.norm(x - pos1[n]))
                L.append((SUAVE(d, .10, .40), an.rigida(n, x, k)))
            for l in 'DI': d = float(np.linalg.norm(x - pos1['Mano' + l] - W1['Mano' + l] @ e.viejo.agarre[l])); g = e.viejo.agarre[l]; L.append((SUAVE(d, .10, .36), pos['Mano' + l] + W['Mano' + l] @ (e.agarre[l] + (W1['Mano' + l].T @ (x - pos1['Mano' + l]) - g)*1.2)))
            return junta_pesos(L, b)
        return punto, W1, pos1
    e.pasa = pasa; return e
