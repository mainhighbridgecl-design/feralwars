"""Esqueleto del Labrador jugable, él y ella: el del Esfinge (esfinge_huesos.py), con lo que lleva de propio.

  alas      (cuánto se abren, cuánto se levantan en grados, hacia adelante en grados)   la capa rota de él se abre como un ala de murciélago; las alas de polilla de ella, como lo que son.
            Cuelgan de la misma grilla de tela: abiertas, cada columna va a su lugar en el abanico; a medio abrir se mezcla con la tela.
  abraza    de 0 a 1: la capa (o las alas) se le cierran alrededor del cuerpo, por delante
  regazo    de 0 a 1: la cola envuelta (colaF[2]) sube por delante hasta el pecho
  alita     (abre, alza) grados de las dos alitas chicas de la espalda de ella, y de los dos lobos de luz del legendario
  antena    (hacia afuera, hacia atrás) grados de las antenas de ella
  colea     cuánto menea la cola, de 0 a 1: la cadera la acompaña, como en un labrador de verdad. ritmo: cuántas idas y vueltas por segundo (en lo que se repite, que calce con su largo)
  llama     cuánto arde la luna del báculo: 1 es lo de siempre; de ahí para arriba se le ve el destello
  Lo demás (sonrie, colaF, cola, eriza, tela, asoma, homb, basL, dosm, gira) es igual al del Esfinge.
"""
import esfinge_huesos as EH, negro_dientes as DI
from esfinge_huesos import *
from esfinge_huesos import _tope, _dirs
PROPIO = dict(EH.PROPIO, alas=(0, 0, 0), alita=(0, 0), abraza=0.0, regazo=0.0, antena=(0, 0), colea=0.0, ritmo=2.5); AT = dict(EH.AT, alita=.03, antena=.02)
rad = math.radians
def _regazo(n): b = V(0, .812, -.140); return EH._curva_n([b, (.330, .660, -.430), (.700, .640, -.160), (.760, .700, .240), (.560, .800, .580), (.280, .900, .700), (.000, 1.010, .690), (-.200, 1.160, .600)], n)
def extras(R):
    FO = EH.formas_cola(C.N_COLA); v_ = EH.formas_cola; EH.formas_cola = lambda n: FO
    try: base = _ext(R)
    finally: EH.formas_cola = v_
    envuelta, regazo = FO[2], _regazo(C.N_COLA); n9 = C.N_COLA; ella = S['ella']
    def f(e, p, poner, o, W, pos):
        q = float(p['regazo'][0]); FO[2] = envuelta if q < .001 else [uni(mz(a, b, q)) for a, b in zip(envuelta, regazo)]
        ka = float(p['alas'][0])*(1 - float(p['abraza'][0]))
        if ka > .01: p = {**p, 'cola': np.asarray(p['cola'], float) + np.array([4*ka, (52 + 16*float(p['eriza'][0]))*ka, 0])*(1 - min(1, float(np.sum(p['colaF'][1:3]))))}          # con las alas abiertas la cola se va hacia atrás: si no, las cruza
        cw = float(p['colea'][0])
        if cw > .001: w_ = math.sin(TAU*e.tic*float(p['ritmo'][0])); p = {**p, 'cola': np.asarray(p['cola'], float) + np.array([4*cw, 34*cw*w_, 26*cw*math.sin(TAU*e.tic*float(p['ritmo'][0]) - 1.0)])}
        base(e, p, poner, o, W, pos); v = lambda k, i=0: float(p[k][i]); bo = v('boca')
        for i, l in enumerate('DI'): poner('Colmillo' + l, e=(1, DI.colmillo(bo, v('grune', i)), 1))
        er = v('eriza'); [poner(f'ColaE{i}', e=max(.002, er)) for i in range(n9)]
        ab, up = p['alita']; k, al, fr = p['alas']; ab, up = float(ab) + 30*float(k), float(up) + .5*float(al)*float(k)
        cae = max(0.0, -up)                                                                                             # las alas de arriba de ella son grandes: se abren apenas, y al caer se van para atrás. Hacia arriba tapaban la cabeza
        ac_ = mezcla_giro(I3, W['Torso'].T @ W['Cabeza'], .85) if ella else I3                                          # y acompañan a la cabeza: si el torso se agacha y ella mira al frente, le pasaban por delante de la cara
        for l, sg in (('D', 1), ('I', -1)): poner('AlitaA' + l, ac_ @ ry(rad(sg*(min(40, .9*cae) - .30*ab))) @ rz(rad(sg*max(-8, min(9, .22*up))))); poner('AlaLuz' + l, ry(rad(-sg*(ab*.30 - 4))) @ rz(rad(sg*max(-10, min(14, .30*up)))))
        ax, at = p['antena']; [poner('Antena' + l, ry(rad(sg*.2*ax)) @ rz(rad(-sg*ax)) @ rx(rad(-at))) for l, sg in (('D', 1), ('I', -1))]
        g = v('gira'); a0 = e.ma['I']['a']; ll = v('llama'); vu = lambda r_, s_: math.radians(e.vueltas(r_, s_))
        poner('Aureola', rz(rad(13*math.sin(vu(60, 360)) + 180*g))); poner('OrbitaA', eje_giro(a0, rad(e.vueltas(60, 120) + 360*g)))
        if ella: poner('Cubo', eje_giro(a0, rad(360*g)))                                                               # la calaverita da la vuelta entera y siempre queda mirando adelante
        else: poner('Cubo', eje_giro(a0, rad(e.vueltas(60, 360) + 360*g)), e=1 + .16*max(0, ll - 1.25))
        poner('LunaC', ry(vu(60, 360) + rad(360*g)), e=1 + .10*max(0, ll - 1.25))
        poner('LuzB', eje_giro(e.frente, rad(40*math.sin(vu(60, 360)))), e=max(.002, min(1.25, (ll - 1.02)*.72)))
    return f

# ------------------------------------------------------------------------------ las telas
COLGANTES = ('Frasco0', 'Frasco1', 'Frasco2', 'SartaA')
class Falda(EH.Falda):
    def __init__(s, e, R): Tela.__init__(s, e, R, 'Cadera', R.nueva_falda(), R.FALDA['X0'], R.FALDA['campo']); s.ag = R.FALDA['agarre']; s.Q = [(n, e.P[n], punta(e.m, e.P, n)) for n in COLGANTES if n in e.m.piezas]; s.uv = {n: s.c.busca((P + v_)[None])[0] for n, P, v_ in s.Q}; s.r0 = {n: s.c.punto(s.uv[n][None])[0] for n, _, _ in s.Q}; s.cuelga = s.sobra()
    def sobra(s):
        """Los puntos de lo cosido a la falda (la estola, los picos, la túnica) que siguen a cada nudo de abajo, medidos desde el nudo."""
        fi = s.c.filas[-1]; N_ = {c: np.asarray(s.e.P[f'{s.c.n}{fi}_{c}'], float) for c in s.c.cols}; K = np.array(list(N_.values())); L = {c: [] for c in s.c.cols}
        for n, q in s.e.m.piezas.items():
            if not n.startswith(('EstolaA', 'Picos', 'Tunica')) or not len(q['caras']): continue
            X = np.unique(np.concatenate([np.asarray(c[0], float) for c in q['caras']]).round(3), axis=0); X = X[X[:, 1] < K[:, 1].max() + .04]
            if not len(X): continue
            a = np.arctan2(X[:, 0], X[:, 2])[:, None] - np.arctan2(K[:, 0], K[:, 2])[None]; j = np.abs((a + math.pi) % TAU - math.pi).argmin(1); [L[c].append(X[j == k] - N_[c]) for k, c in enumerate(s.c.cols)]
        L = {c: np.concatenate(v) for c, v in L.items() if sum(map(len, v))}; return {c: np.concatenate([v[(v @ uni(V(0, -1, z))).argsort()[-14:]] for z in (0, .6, 1.4, 3.0)]) for c, v in L.items()}
    def escribe(s, o, W, pos):
        """Cuando se agacha, la estola y los picos se apoyan en el suelo y se abren hacia afuera: no se hunden."""
        X = s.p.x.reshape(s.p.F, s.p.C, 3); fi = s.c.filas[-1]; k = np.linspace(0, 1, s.p.F)[:, None]**1.5
        for _ in range(4):
            ma = s.p.marcos(s.c.filas, s.c.cols); y = [min(0.0, float((ma[fi, c][0] + s.cuelga[c] @ (ma[fi, c][1] @ s.M0[fi, c][1].T).T)[:, 1].min()) - .025) if c in s.cuelga else 0.0 for c in s.c.cols]; f = -np.interp(np.arange(s.p.C), s.c.cols, y)
            if f.max() < .004: break
            for _ in range(2): f = np.maximum(f, .62*np.maximum(np.r_[0, f[:-1]], np.r_[f[1:], 0]))
            d = (X - pos['Cadera'])*V(1, 0, 1); d = d/np.maximum(1e-6, np.linalg.norm(d, axis=2, keepdims=True)); X += (d*.35 + V(0, 1, 0))*(k*np.minimum(f, .2))[..., None]
        super().escribe(o, W, pos)
class Manto(EH.Manto):
    """La capa rota de él, las alas de polilla de ella. Con alas > 0 cada nudo tira hacia su lugar en el ala abierta."""
    def __init__(s, e, R):
        super().__init__(e, R); X = s.X0; s.L = np.linalg.norm(X[1:] - X[:1], axis=2); s.nc = X.shape[1]; s.lad = [(1, 6 - c) if c <= 6 else (-1, c - 7) for c in range(s.nc)]                     # (lado, 0 en el espinazo … 6 en el borde)
    def abiertas(s, ag, T, al, fr):
        """Dónde va cada nudo con las alas abiertas: un abanico por lado, con el borde de afuera arriba y las puntas curvadas hacia atrás."""
        F = s.L.shape[0]; X = np.zeros((F, s.nc, 3))
        for c, (sg, i) in enumerate(s.lad):
            u = i/6; g = rad(12 + (74 + al)*u**.85); d = V(sg*math.sin(g), -math.cos(g), -.30 - .10*u + math.tan(rad(fr))*u); d = uni(d); k = np.linspace(1/F, 1, F); cu = V(sg*.10, .16*u, -.10); la = s.L[:, c]*(1.0 + .06*u)
            X[:, c] = ag[c] + (np.outer(la, d) + np.outer(la*k, cu)) @ T.T
        return X
    def cerradas(s, ag, W, pos):
        """Las alas alrededor del cuerpo: cada columna da la vuelta por fuera de los brazos y las de afuera casi se tocan adelante."""
        F = s.L.shape[0]; T = W['Torso']; t0 = pos['Torso']; X = np.zeros((F, s.nc, 3)); g = (ag - t0) @ T; k = np.linspace(1/F, 1, F)
        for c, (sg, i) in enumerate(s.lad):
            u = i/6; f0 = math.atan2(abs(g[c][0]), -g[c][2]); r0 = math.hypot(g[c][0], g[c][2]); f = f0 + (rad(14 + 128*u**.92) - f0)*np.array([suave(min(1, q*2.0)) for q in k]); w = np.array([suave(min(1, q*2.2)) for q in k]); rx, rz = .640, np.where(np.cos(f) > 0, .50, .66); X[:, c] = np.stack([sg*np.sin(f)*(r0 + (rx - r0)*w), g[c][1] - s.L[:, c]*(.95 - .10*u), -np.cos(f)*(r0 + (rz - r0)*w)], 1) @ T.T + t0
        return X
    def paso(s, p, o, W, pos, dt, vi):
        ab = float(p['abraza'][0]); k, al, fr = (float(q) for q in p['alas'])
        k = max(k, ab)
        if k > .02: p = {**p, 'tela': (float(p['tela'][0]), max(float(p['tela'][1]), 78 + 70*k))}
        super().paso(p, o, W, pos, dt, vi)
        if k <= .001: return
        T = W['Torso']; ag = s.agarre(W, pos); Xo = s.abiertas(ag, T, al, fr) if ab < .999 else 0; Xo = Xo*(1 - suave(ab)) + s.cerradas(ag, W, pos)*suave(ab) if ab > .001 else Xo; ba = np.maximum(0, .075 - Xo[..., 1]); de = Xo - pos['Torso']; de[..., 1] = 0; de = de/np.maximum(1e-6, np.linalg.norm(de, axis=2, keepdims=True)); Xo = Xo + de*(.75*ba)[..., None]; Xo[..., 1] = np.maximum(.075 + .02*(np.arange(s.nc)%2), Xo[..., 1]); X = s.p.x.reshape(s.p.F, s.p.C, 3); q = np.linspace(.75, 1, len(Xo))[:, None, None]*0 + suave(min(1, k)); X[1:] = X[1:]*(1 - q) + Xo*q; v = s.p.v.reshape(s.p.F, s.p.C, 3); v[1:] *= (1 - .9*q); s.escribe(o, W, pos)

class Cuerpo(EH.Cuerpo):
    """Las manos y el bastón resbalan por fuera de la cabeza, que en éste lleva capucha, cuernos y las orejas colgando."""
    AIRE, PALO = .030, .085
    def prepara(s):
        super().prepara(); P = []                                                                                       # la cabeza del báculo entera, no solo el palo: la calavera con sus cuernos, o la medialuna
        for n in ('Baston', 'Cubo', 'FarolB', 'Papeles', 'Campana0', 'Campana2'):
            if n in s.m.piezas and len(s.m.piezas[n]['caras']): X_ = np.concatenate([np.asarray(c[0]) for c in s.m.piezas[n]['caras']]) - s.P['Baston']; h = X_ @ s.ma['I']['a']; P.append(X_[h > .50])
        P = np.unique(np.concatenate(P).round(2), axis=0); s.cab = P[::max(1, len(P)//110)]
    def empuje(s, p, W, pos, l):
        e = super().empuje(p, W, pos, l)
        if l == 'D' or float(p['basL'][0]) >= .5 or 'Baston' not in W: return e
        X_ = pos['Baston'] + s.cab @ W['Baston'].T + (0 if e is None else e); Rh = W['Cabeza']; Q = (X_ - pos['Cabeza']) @ Rh + s.P['Cabeza']; D, g = s.cam.mira(Q); f = .035 - D; k = int(f.argmax())
        if f[k] <= 0: return e
        d = uni(g[k] + V(-1, .05, .30)*min(1.6, f[k]*9)); u = u0 = min(.60, f[k]/max(.3, float(d @ g[k])))
        for u in np.arange(u0, .62, .020):
            if (s.cam.mira(Q + d*u)[0] >= .031).all(): break
        return Rh @ d*u + (0 if e is None else e)
def esqueleto(m, R):
    v, x = EH.Cuerpo, EH.extras; EH.Cuerpo, EH.extras = Cuerpo, extras
    try: return _esq(m, R)
    finally: EH.Cuerpo, EH.extras = v, x
_esq, _ext = EH.esqueleto, EH.extras
def choques_rabo(P, W, pos):
    """La cola de nutria es gruesa: sale por debajo de los picos de la falda y no los cruza."""
    a = .41 if not S['ella'] else .44; A = W['Cadera']; return choques_cola(P, W, pos) + [(pos['Cadera'] + A @ (V(0, .400, -.030) - P['Cadera']), A, V(a, .36, a*.86))]
def inercia(m, e, R):
    P = e.P; pu = lambda n: punta(m, P, n); ella = S['ella']; hay = lambda n: n in m.piezas and len(m.piezas[n]['caras']); N1 = []
    for l, h in (('D', 0), ('I', .3)): N1 += [('Oreja' + l, pu('Oreja' + l), 4.4 + h*.6, .20, 34, .75, .10, .03), ('Bigotes' + l, pu('Bigotes' + l), 6.6 + h, .26, 16, .5, .02, .02)]
    for n, hz, ze, lim, aire, peso in (('Frasco0', 3.0, .22, 40, .3, .5), ('Frasco1', 3.3, .22, 40, .3, .5), ('Frasco2', 3.1, .22, 40, .3, .5), ('SartaA', 2.8, .26, 40, .3, .5), ('AlitaAD', 5.2, .22, 16, .9, .04), ('AlitaAI', 5.5, .22, 16, .9, .04), ('AlaLuzD', 3.6, .26, 12, 1.0, .02), ('AlaLuzI', 3.8, .26, 12, 1.0, .02), ('AntenaD', 4.6, .15, 24, 1.1, .05), ('AntenaI', 4.9, .15, 24, 1.1, .05)):
        if hay(n): N1.append((n, pu(n), hz, ze, lim, aire, peso, .03))
    for n in ('FarolB', 'Papeles', 'Campana0', 'Campana1', 'Campana2', 'Campana3'):                                       # el frasco, los colmillos y las sartas cuelgan de verdad: siempre hacia abajo
        if hay(n): L = float(np.linalg.norm(pu(n))); N1.append((n, -e.ma['I']['a']*L, 0, 4.6, 112, .3, 1.0, .03))
    C_ = [Cadena(e, [f'Cola{i}' for i in range(C.N_COLA)], C.JUNTAS[-1], hz=(4.4, 2.5), amortigua=.42, aire=.7, peso=.05, tope=.42, base=.55, choca=lambda W, pos: choques_rabo(P, W, pos), suelo=[.16, .20, .22, .22, .21, .20, .18, .16, .14]), Cadena(e, ['Pincel'], pu('Pincel') + P['Pincel'], hz=(3.8, 3.8), amortigua=.22, aire=1.6, peso=.10, base=.75, suelo=.06)]
    def encima(p, o, W, pos): o['PincelE']['r'] = o['Pincel']['r']; W['PincelE'] = W['Pincel']; [o[n].__setitem__('s', p_) for n, p_ in (('Pincel', max(.002, 1 - float(p['eriza'][0]))), ('PincelE', max(.002, float(p['eriza'][0]))))]
    return Inercia(e, [N1], C_, [Falda(e, R), Manto(e, R), Manga(e, R, 'D'), Manga(e, R, 'I')], [encima])
