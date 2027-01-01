"""Esqueleto del Beagle jugable, él y ella: el del Labrador (labrador_huesos.py), con lo que lleva de propio.

  forma     cuál de las tres lleva en la mano: 0 la escopeta, 1 las dos pistolas, 2 el rifle. Solo sirve para que no le entren en la cara; cuál se ve lo elige la ranura
  lupa      de 0 a 1: la lupa de la corona de él baja y queda delante del ojo izquierdo
  veleta    grados de la veleta del sombrero de ella
  alas      (cuánto, cuánto se levantan, hacia adelante) la capa de hojas de él y las cintas de ella se abren a los dos lados, como en el Labrador
  El arma va en la mano derecha: el cañón sale por los nudillos (e.frente) y el lomo queda del lado del pulgar. basL = (cuánto, lugar, hacia dónde mira el lomo, hacia dónde apunta)
  dosm = (cuánto, en qué punto del cañón): la izquierda sostiene el arma por debajo
  Lo demás es igual al del Labrador.
"""
import labrador_huesos as LH, esfinge_huesos as EH
from labrador_huesos import *
PROPIO = dict(LH.PROPIO, forma=0.0, lupa=0.0, veleta=0.0); AT = dict(LH.AT, veleta=.04)
FORMAS = ('arma', 'arma_pistolas', 'arma_rifle')
def extras(R):
    base = LH.extras(R); ella = S['ella']
    def f(e, p, poner, o, W, pos):
        base(e, p, poner, o, W, pos); v = lambda k, i=0: float(p[k][i]); vu = lambda r_, s_: rad(e.vueltas(r_, s_))
        if ella: poner('LunaC', ry(rad(v('veleta') + 9*math.sin(vu(60, 360)))))
        else: k = v('lupa'); poner('LupaA', rx(rad(158*suave(k))), V(-.165, -.200, .150)*suave(k))
        poner('Aureola', rz(rad(-e.vueltas(12, 45) + 360*v('gira'))))
        Q = W['Torso'].T @ W['Cabeza']; pi_ = -math.degrees(math.atan2(-Q[1, 2], Q[2, 2])); r = lambda a, b: suave(min(1, max(0, (pi_ - a)/(b - a))))          # con la cabeza muy echada para atrás (acostado, estirándose, olfateando el suelo), lo de la espalda baja para no tocársela
        poner(*(('RosaV', I3, V(0, -1, -.25)*(.28*r(26, 40) + .15*r(38, 72))) if ella else ('CuernoA', rz(rad(-78*r(44, 70))), V(0, -1, -.25)*(.11*r(26, 40) + .12*r(42, 72)))))          # y el cuerno gira en su correa: la boca queda hacia su izquierda
    return f

class Cuerpo(EH.Cuerpo):
    """Las manos y el arma resbalan por fuera de la cabeza: la copa de roble de él, la rosa de ella y las orejas largas."""
    AIRE, FIERRO = .016, .020
    def prepara(s):
        super().prepara(); s.nube = {}
        for l, n in (('I', 'Baston'), ('D', 'PistolaD')):
            for j, r in enumerate(FORMAS):
                C_ = [np.asarray(c[0], float) for c in s.m.piezas[n]['caras'] if r in c[3].split('|')] if n in s.m.piezas else []
                if not C_: continue
                X = np.unique((np.concatenate(C_) - s.P[n]).round(2), axis=0); s.nube[l, j] = X[::max(1, len(X)//150)]
    def resolver(s, p):
        """oreja = (hacia adelante, hacia afuera, torcida): las suyas cuelgan, así que giran al revés que las de un gato."""
        return super().resolver({**p, **{'oreja' + l: np.asarray(p['oreja' + l], float)*V(-1, -1, 1) for l in 'DI'}})
    def empuje(s, p, W, pos, l):
        """Cuánto hay que correr esa mano (en el mundo) para que ni ella ni lo que lleva toque la cabeza."""
        X = [pos[n + l] + s.pm[n + l] @ W[n + l].T for n in ('Mano', 'Dedos', 'Puntas', 'Pulgar')]; r = [np.full(len(x), s.AIRE) for x in X]; n = 'Baston' if l == 'I' else 'PistolaD'; q = s.nube.get((l, int(round(float(p['forma'][0])))))
        if q is not None and n in W and not (l == 'I' and float(p['basL'][0]) >= .5) and float(p['mano' + l][9]) > .9: X.append(pos[n] + q @ W[n].T); r.append(np.full(len(q), s.FIERRO))
        X, r = np.concatenate(X), np.concatenate(r); Rh = W['Cabeza']; Q = (X - pos['Cabeza']) @ Rh + s.P['Cabeza']; D, g = s.cam.mira(Q); f = r - D; k = int(f.argmax())
        if f[k] <= 0: return None
        d = g[k]
        if f[k] > .05: d = uni(d + V(1 if l == 'D' else -1, .1, .45)*min(1.6, f[k]*9))
        u = u0 = min(.60, f[k]/max(.3, float(d @ g[k])))
        for u in np.arange(u0, .62, .020):
            if (s.cam.mira(Q + d*u)[0] >= r - .004).all(): break
        return Rh @ d*u
def esqueleto(m, R):
    v, x = EH.Cuerpo, EH.extras; EH.Cuerpo, EH.extras = Cuerpo, extras
    try: return LH._esq(m, R)
    finally: EH.Cuerpo, EH.extras = v, x
def choques_rabo(P, W, pos):
    """La cola sale por debajo de los faldones de hojas y no los cruza."""
    a = .40 if not S['ella'] else .43; A = W['Cadera']; return choques_cola(P, W, pos) + [(pos['Cadera'] + A @ (V(0, .420, -.030) - P['Cadera']), A, V(a, .34, a*.84))]
def inercia(m, e, R):
    P = e.P; pu = lambda n: punta(m, P, n); hay = lambda n: n in m.piezas and len(m.piezas[n]['caras']); N1 = []
    for l, h in (('D', 0), ('I', .25)): N1 += [('Oreja' + l, pu('Oreja' + l), 3.5 + h, .20, 40, .80, .12, .03), ('Bigotes' + l, pu('Bigotes' + l), 6.6 + h, .26, 16, .5, .02, .02)]          # las orejas más largas de todos: son las que más tardan en llegar
    for n, hz, ze, lim, aire, peso in (('Frasco0', 3.0, .22, 40, .3, .5), ('Frasco1', 3.3, .22, 40, .3, .5), ('SartaA', 2.8, .26, 40, .3, .5), ('LupaA', 6.5, .20, 9, .2, .05)):
        if hay(n): N1.append((n, pu(n), hz, ze, lim, aire, peso, .03))
    C_ = [Cadena(e, [f'Cola{i}' for i in range(C.N_COLA)], C.JUNTAS[-1], hz=(4.6, 2.7), amortigua=.40, aire=.7, peso=.05, tope=.42, base=.55, choca=lambda W, pos: choques_rabo(P, W, pos), suelo=[.15, .19, .21, .21, .20, .19, .17, .15, .13]), Cadena(e, ['Pincel'], pu('Pincel') + P['Pincel'], hz=(3.8, 3.8), amortigua=.22, aire=1.6, peso=.10, base=.75, suelo=.06)]
    def encima(p, o, W, pos): o['PincelE']['r'] = o['Pincel']['r']; W['PincelE'] = W['Pincel']; [o[n].__setitem__('s', p_) for n, p_ in (('Pincel', max(.002, 1 - float(p['eriza'][0]))), ('PincelE', max(.002, float(p['eriza'][0]))))]
    return Inercia(e, [N1], C_, [Falda(e, R), Manto(e, R), Manga(e, R, 'D'), Manga(e, R, 'I')], [encima])
