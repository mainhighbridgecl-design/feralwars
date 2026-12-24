"""La pelea del Lobo Feroz: golpes, especiales y lo que le pasa cuando le pegan. Las posturas base y las ayudas están en lobo_feroz_clips.py.

Los segundos en que pega cada ataque son los G_*; de ahí salen los efectos, los sonidos y, en el juego, el daño.

REGLA (lo pidió Rober): los ataques tienen que ser relevantes al juego. Cada uno le hace algo al jugador, avisa antes dónde va a pegar, y lo que pega sale
de él: el hacha, las zarpas, la puerta del brazo, los dientes, las piedras de la panza, el salto, la manada, el hielo y el soplido. Nada de casas ni de
árboles que aparecen de la nada.
"""
from lobo_feroz_clips import *
from lobo_feroz_clips import ESTELAS, E_, _FI
from lobo_feroz_efectos import TRAMOS, ABANICO, FILA

def clavada(C, eje, filo, ug, u2=None, **k): return hacha(C, eje, filo, ug=ug, uq=1.02, u2=u2, **k)                    # el hacha pedida por donde quedó la cabeza (trabada en el suelo o en un tronco)
def susto(p, t, t0, t1):
    """Merienda se mete adentro y cierra los postigos entre t0 y t1."""
    k = ps(t, t0 - .04, t0 + .06)*(1 - ps(t, t1, t1 + .28)); p['post'][:] = np.minimum(p['post'], 1 - k); p['ov'][0] = min(p['ov'][0], 1 - k)
def remece(p, t, t0, a=1.0):
    """Después del golpe el cuerpo queda temblando un poco."""
    u = t - t0
    if u > 0: q = a*math.exp(-9*u)*math.sin(38*u); mas(p, torso=(3*q, 0, 0), cabeza=(-2.4*q, 0, 0), cadera=(0, -.012*q, 0))
def vive(T, mira=0.0, v=1):
    """Lo que siempre pasa: Merienda mira y la veleta gira."""
    def f(p, t): merienda(p, t, T, mira=mira); p['veleta'][0] = gira(t, T, v, 24, 12)
    return f
def aullo(t, L, W, pos, e=1.0, dura=.55, base=0, dire=None):
    """Aros de voz que salen de la boca: L = segundos en que sale cada uno."""
    d = {}
    for i, t0 in enumerate(L):
        u = (t - t0)/dura
        if 0 < u < 1: f = uni(W['Cabeza'] @ V(0, -.04, 1)) if dire is None else uni(np.array(dire, float)); d[f'Aro{(base + i) % 5}'] = (boca_(W, pos, .80, -.12) + f*(.06 + 1.3*u)*e, lleva(Z_, f) @ rz(1.2*u + i), V(1, 1, 1)*e*(.30 + 1.9*u)*(1 if u < .5 else suave((1 - u)/.5)))
    return d
def nieve_v(t, t0, c, n=8, r=1.4, dura=.6, base=0, abre=.7): return polvo(t, t0, c, n, r, dura, base, abre=abre)

# ------------------------------------------------------------------------------ de la calma a la pelea y de vuelta
T_ALE, G_ALE = 2.0, 1.30
def _alerta():
    """Levanta las orejas, sonríe con todos los dientes, revolea el hacha y se agacha gruñendo. Merienda ya sabe cómo es: adentro y con los postigos cerrados."""
    s = B0(cabeza=(-8, 0, 0), torso=(-4, 0, 0), cadera=(0, .02, -.03), ojo=1.05, parpadoD=-.05, parpadoI=-.05, cejaD=.16, cejaI=.16, orejaD=(-8, -4, 0), orejaI=(-8, -4, 0), melena=.30, cola=(22, 0, 0)); g = B0(cabeza=(13, 4, 0), torso=(9, 0, 0), cadera=(0, -.05, 0), labio=(1, 1), parpadoD=.42, parpadoI=.42, cenoD=12, cenoI=12, melena=.15, orejaD=(16, 8, 0), orejaI=(16, 8, 0)); r = lambda Q, ej, fi, **k: con(g, **hacha(Q, ej, fi, ug=.12, d=k.pop('d', (-.2, 0, 1)), polo=(1.0, -.30, -.60)), **k)
    f1 = r((-1.04, 1.52, .62), (-.35, -.15, .90), (-.85, .50, -.25), torso=(2, 6, 0), giro=(2, 8, 0), cabeza=(6, 2, 0)); f2 = r((-1.00, 2.02, .42), (-.25, .85, .45), (-.85, 0, -.50), torso=(-6, -4, 0), giro=(0, -8, 0), cadera=(0, .01, -.02), cabeza=(2, 2, 0)); f3 = r((-1.02, 1.78, .02), (-.45, .42, -.78), (-.80, -.55, .15), torso=(0, -16, 0), giro=(2, -20, 0), cadera=(0, -.04, -.03), cabeza=(2, 2, 0), d=(-.5, .4, .5)); h = GU(cadera=(-.02, -.265, .01), torso=(27, -6, 0), cabeza=(-4, 2, 0), boca=27, labio=(1, 1), melena=.75, cola=(34, 0, 0), cenoD=16, cenoI=16)
    def suma(p, t): merienda(p, t, T_ALE); susto(p, t, .52, 1.62); p['veleta'][0] = gira(t, T_ALE); remece(p, t, G_ALE, 1.0); p['cabeza'][1] += 1.6*math.sin(64*t)*tramo(t, G_ALE, 1.75, .05, .25)
    return claves([(0, P0()), (.12, s), (.34, s), (.52, g), (.66, g), (.82, f1), (.95, f2), (1.10, f3), (G_ALE, h), (1.62, con(h, boca=20, cadera=(-.02, -.235, 0))), (T_ALE, G0())], suma=suma, atraso=dict(cabeza=0))
def fx_alerta(t, W, pos): return junta(admira(t, .06, W, pos, .55), brillo(t, .54, boca_(W, pos, .74, -.20), 0, .9, .32), polvo(t, G_ALE - .02, V(.07, .05, .45), 5, 1.2, .5, abre=.6), polvo(t, G_ALE + .02, V(-.75, .05, -.8), 4, 1.2, .5, 5, abre=.6), aro_(t, G_ALE, V(0, .02, .1), 1.7, .5, .3, 'OndaP'), aullo(t, (G_ALE + .02, G_ALE + .15, G_ALE + .28), W, pos, .62, .42), copos(t, G_ALE, V(0, .4, .2), 9, 1.0, 6, 1.5, 0, .5) if t > 1 else {})
T_DSC = 1.80
def _descansar():
    """Pasó el peligro: se endereza, se acomoda el moño y aquí no ha pasado nada."""
    a = GU(torso=(6, -6, 0), giro=(3, -12, 0), cadera=(-.01, -.08, -.02), cabeza=(-8, 2, 0), labio=(.2, .2), boca=0, melena=.10, respira=2.0, **hacha((-.980, 1.260, .020), (-.50, -.68, -.52), (-.75, -.20, .45), ug=.16, d=(-.30, -.20, .90), polo=(1.0, -.10, -.70))); m_ = lambda s: B0(manoD=mano((.250 + s, 1.560, .640), (-.5, .75, .1), (-.80, .30, -.20), .55, 'R', polo=(1.0, -.75, -.1), pulgar=.6), cabeza=(-13, 0, 3 + 20*s), torso=(2, 0, 0), parpadoD=.72, parpadoI=.72, cejaD=.12, cejaI=.12, cenoD=-8, cenoI=-8)
    def suma(p, t): merienda(p, t, T_DSC, mira=tramo(t, .9, 1.7, .2, .2)); p['veleta'][0] = gira(t, T_DSC)
    return claves([(0, G0()), (.40, a), (.66, con(a, torso=(9, -4, 0), cabeza=(8, 2, 0), respira=-.4, boca=9)), (.96, B0(cabeza=(0, 0, 0))), (1.10, m_(0)), (1.22, m_(.05)), (1.34, m_(-.03)), (1.46, m_(.03)), (T_DSC, P0())], suma=suma)
def fx_descansar(t, W, pos): u = (t - .58)/.5; n = boca_(W, pos, .86, -.10); return junta({f'Polvo{i}': (n + V(.05*(i - 1), .04*u, .10 + .40*u), ry(2*u + i), .34*nace(u, .3, .5)*(.6 + .8*u)) for i in range(3)} if 0 < u < 1 else {}, polvo(t, .96, V(-1.0, .05, .32), 4, .7, .4, 4, abre=.4), brillo(t, 1.40, boca_(W, pos, .40, -.62), 0, .7, .3))

# ------------------------------------------------------------------------------ golpes
T_HAC, G_HAC = 1.70, .64; X_HAC = V(-.06, .02, 1.86)
def _hachazo():
    """Apunta con la patita blanca, levanta el hacha hasta el cielo y la entierra. Le cuesta sacarla."""
    a = GU(cadera=(0, -.10, -.12), giro=(1, -20, 0), torso=(-2, -16, 0), cabeza=(0, 4, 0), **hacha((-.980, 2.380, -.260), (.28, .30, -.90), (.10, .95, .30), ug=.25, d=(.10, .20, .90), polo=(1.0, .10, -.60)), manoD=palma('D', (.300, 1.780, 1.060), (-.05, .85, .45), (0, -.40, 1), .05, polo=(1.0, -.8, -.1)), boca=12, melena=.45, labio=(1, 1), pieD=pie(.120, 0, .380, 0, 8)); ap = con(a, cadera=(0, -.04, .06), giro=(6, -8, 0), torso=(6, -4, 0), cabeza=(-4, 2, 0), **hacha((-.800, 2.420, .420), (.10, .88, .38), (.05, -.40, .92), ug=.12, d=(.10, .10, .95), polo=(1.0, 0, -.40)), manoD=mano((.120, 1.820, .960), (-.6, .7, -.2), (-.75, -.1, .4), .4, 'R', polo=(1.0, -.7, -.1)))
    me = GU(cadera=(0, -.17, .16), giro=(10, 2, 0), torso=(18, 6, 0), cabeza=(-4, -2, 0), asoma=(.03, 0), boca=22, labio=(1, 1), melena=.6, pieD=pie(.110, 0, .600, 0, 6), pieI=pie(-.140, 0, -.300, 24, -40), **hacha((-.420, 1.920, 1.060), (.14, .10, 1), (.02, -.98, .10), ug=.02, d=(.20, .10, .95), polo=(1.0, -.1, -.4)), manoD=mano((-.060, 1.640, .700), (-.6, .7, -.2), (-.75, -.1, .4), .6, 'R', polo=(1.0, -.5, -.2)))
    C = V(-.06, .47, 2.06); K = lambda ej, ug=-.10, **k: con(GU(cadera=(0, -.27, .20), giro=(12, 8, 0), torso=(28, 12, 0), cabeza=(-4, -4, 0), asoma=(.06, -.02), boca=26, labio=(1, 1), melena=.7, cenoD=16, cenoI=16, pieD=pie(.110, 0, .640, 0, 6), pieI=pie(-.140, 0, -.300, 40, -40), cola=(38, 0, 0)), **clavada(C, ej, (0, -.88, -.46), ug, -.62, d=(.35, .10, .60), d2=(-.45, .10, .60), polo=(1.0, -.2, -.5), polo2=(1.0, -.2, -.5)), **k)
    h = K((.13, -.45, .88)); y1 = K((.10, -.62, .78), cadera=(0, -.20, .04), torso=(18, 10, 0), cabeza=(0, -4, 0), boca=0, parpadoD=.75, parpadoI=.75, labio=(.8, .8)); y2 = K((.12, -.54, .83), cadera=(0, -.23, .10), torso=(22, 10, 0), cabeza=(2, -4, 0), boca=4, parpadoD=.55, parpadoI=.55); y3 = K((.08, -.66, .75), cadera=(0, -.17, -.08), torso=(8, 8, 0), giro=(4, 6, 0), cabeza=(-6, -4, 0), boca=6, parpadoD=.95, parpadoI=.95, labio=(1, 1)); s = GU(cadera=(-.02, -.10, -.16), torso=(4, -4, 0), giro=(2, -8, 0), cabeza=(-4, 4, 0), melena=.4, boca=8, **hacha((-.760, 1.720, .640), (.05, .55, .80), (0, -.75, .60), ug=.10, d=(.2, 0, .9), polo=(1.0, -.2, -.5)))
    def suma(p, t): vive(T_HAC)(p, t); susto(p, t, .50, 1.20); remece(p, t, G_HAC, 1.5)
    return claves([(0, G0()), (.34, a), (.47, con(a, cadera=(0, -.08, -.15), torso=(-6, -18, 0))), (.560, ap), (.604, me), (G_HAC, h), (.76, h), (.92, y1), (1.00, y2), (1.14, y3), (1.32, s), (T_HAC, G0())], suma=suma, atraso=dict(cabeza=.02, manoD=0, manoI=0, giro=-.01, cadera=-.01))
def fx_hachazo(t, W, pos): return junta(ESTELAS['EstelaH'](t) if 'EstelaH' in ESTELAS else {}, estallido(t, G_HAC, X_HAC + V(0, .12, 0), 1.10, .22, .3, nom='ChoqueV'), grieta(t, G_HAC, X_HAC, 1.05, 1.0), polvo(t, G_HAC, X_HAC + V(0, .04, 0), 9, 1.7, .62, abre=.75) if t < 1.15 else polvo(t, 1.16, X_HAC, 6, 1.3, .5, abre=.5), aro_(t, G_HAC, X_HAC, 2.0, .45, .3), esquirlas(t, G_HAC, X_HAC, (0, 2.6, .4), 14, 0, .55, 2.6), {k: v for g in (.90, 1.00) for k, v in esquirlas(t, g, X_HAC, (0, 1.6, -.2), 5, 0, .30, 1.4, sem=int(g*100)).items()})

T_BAR, G_BAR = 1.55, .62
def _barrido():
    """Un revés de leñador, a una mano y con todo el brazo: del suelo de atrás hasta el otro lado."""
    a = GU(cadera=(-.05, -.20, -.10), giro=(8, -38, 0), torso=(14, -32, 0), cabeza=(-2, 6, 0), **hacha((-.940, 1.240, -.520), (-.55, .02, -.84), (-.84, -.10, .55), ug=.12, d=(-.45, -.70, .30), polo=(1.0, .10, -.60)), manoD=mano((.560, 1.560, .780), (-.75, .60, .10), (-.30, .45, .85), .25, 'R', polo=(1.0, -.6, -.2)), melena=.45); m1 = con(a, cadera=(0, -.24, .06), giro=(9, -14, 0), torso=(17, -8, 0), **hacha((-.960, 1.180, .520), (-.95, -.04, .30), (.30, 0, .95), ug=.10, d=(-.20, -.30, .90), polo=(1.0, 0, -.5)), boca=14); h = GU(cadera=(.02, -.25, .16), giro=(10, 8, 0), torso=(18, 16, 0), cabeza=(-4, 0, 0), boca=26, labio=(1, 1), melena=.65, pieD=pie(.120, 0, .460, 0, 8), pieI=pie(-.140, 0, -.300, 30, -40), **hacha((-.220, 1.130, 1.060), (.05, -.10, 1), (1, 0, -.05), ug=.10, d=(.70, -.20, .60), polo=(1.0, -.2, -.3)), manoD=mano((.980, 1.360, .180), (-.4, .6, .7), (.60, -.45, -.30), .30, 'R', polo=(1.0, -.2, -.7)), cola=(30, 0, 18))
    f = con(h, giro=(9, 18, 0), torso=(18, 34, 0), cabeza=(-2, 4, 0), **hacha((.360, 1.220, .960), (.90, .02, .42), (.42, 0, -.90), ug=.10, d=(.85, -.15, .20), polo=(1.0, -.4, -.1)), manoD=mano((1.020, 1.480, -.180), (-.2, .6, .8), (.70, -.25, -.45), .35, 'R', polo=(1.0, -.2, -.8)), boca=14, cola=(26, 0, 30)); g = con(f, torso=(16, 38, 0), **hacha((.480, 1.340, .860), (.92, .28, -.20), (-.20, .10, -.95), ug=.10, d=(.80, .10, .10), polo=(1.0, -.5, -.1)), boca=6); b = GU(cadera=(0, -.10, -.02), torso=(8, -2, 0), giro=(5, -8, 0), cabeza=(0, 4, 0), **hacha((-.560, 1.900, .700), (.10, .95, .22), (.35, -.20, .90), ug=.12, d=(.4, .1, .8), polo=(1.0, -.3, -.4)), melena=.4)
    def suma(p, t): vive(T_BAR)(p, t); susto(p, t, .50, .95)
    return claves([(0, G0()), (.36, a), (.46, con(a, torso=(14, -36, 0))), (.545, m1), (G_BAR, h), (.71, f), (.86, g), (1.14, b), (T_BAR, G0())], suma=suma, atraso=dict(cabeza=.02, manoI=0, manoD=.02, giro=-.02, cadera=-.02))
def fx_barrido(t, W, pos): x = V(.10, .95, 2.10); return junta(ESTELAS['EstelaB'](t) if 'EstelaB' in ESTELAS else {}, estallido(t, G_BAR + .01, x, .80, .22, .4), polvo(t, G_BAR - .05, V(-.8, .05, 1.6), 4, 1.3, .5, 0, abre=.6), polvo(t, G_BAR + .02, V(.2, .05, 2.0), 4, 1.3, .5, 4, abre=.6), polvo(t, G_BAR + .09, V(1.3, .05, 1.5), 4, 1.3, .5, 8, abre=.6), esquirlas(t, G_BAR, x, (1.8, .7, .2), 10, 0, .42, 2.0), copos(t, G_BAR, x, 8, .85, 8, 1.4, 0, .3))

T_ZAR, G_ZAR = 1.55, (.38, .68, 1.02)
def _zarpazos():
    """Zarpazo, revés… y portazo: la puerta de la casa de palos también pega."""
    HI = lambda **k: hacha((-.800, 1.180, -.220), (-.60, -.08, -.80), (-.55, -.80, .30), ug=.18, d=(-.35, -.75, .30), polo=(1.0, .10, -.70), **k); Z = lambda x, y, z, d, a, c=.42, p=(1.0, -.3, -.4): mano((x, y, z), a, d, c, 'R', polo=p, pulgar=.3)
    a = GU(giro=(8, -6, 0), torso=(10, 26, 0), cadera=(.03, -.16, -.06), cabeza=(-2, -2, 0), manoD=Z(.980, 2.120, .100, (.10, .85, .30), (-.75, .15, .6)), **HI(), boca=8, melena=.4); h1 = GU(giro=(12, -22, 0), torso=(24, -16, 0), cadera=(0, -.24, .16), cabeza=(-6, 6, 0), manoD=Z(-.080, 1.240, 1.200, (-.55, -.40, .72), (-.45, .85, .10)), **HI(), boca=24, melena=.6, pieD=pie(.120, 0, .500, 0, 6), pieI=pie(-.140, 0, -.300, 26, -40)); e1 = con(h1, torso=(24, -26, 0), manoD=Z(-.420, 1.060, .880, (-.85, -.40, .30), (-.25, .85, .45)), boca=8)
    h2 = con(h1, giro=(9, -4, 0), torso=(14, 12, 0), cadera=(.02, -.20, .18), cabeza=(-6, 0, 0), manoD=Z(.560, 1.720, 1.180, (.45, .45, .75), (-.55, .80, -.10), .40), boca=26); e2 = con(h2, torso=(8, 28, 0), manoD=Z(1.020, 1.980, .620, (.80, .55, .15), (-.35, .60, .70), .35), boca=6); a3 = GU(giro=(9, 6, 0), torso=(8, 30, 0), cadera=(.03, -.17, -.02), cabeza=(-2, -4, 0), manoD=mano((.420, 1.640, .560), (0, 1, .1), (-.85, .10, .40), 1.0, 'R', polo=(1.0, -.15, -.5)), puerta=(0, 0, 1, 1), **HI(), pieD=pie(.120, 0, .500, 0, 6), boca=0); h3 = GU(giro=(13, -24, 0), torso=(16, -18, 0), cadera=(.02, -.25, .40), cabeza=(-6, 10, 0), manoD=mano((-.140, 1.540, 1.340), (0, 1, .1), (-.95, .02, .20), 1.0, 'R', polo=(1.0, -.10, .30)), puerta=(-.05, -.05, 1, 1), **HI(), pieD=pie(.120, 0, .820, 0, 4), pieI=pie(-.140, 0, -.320, 44, -40), boca=28, labio=(1, 1), melena=.7, cola=(36, 0, 0))
    def suma(p, t): vive(T_ZAR)(p, t); susto(p, t, .96, 1.25); remece(p, t, G_ZAR[2], 1.2)
    return claves([(0, G0()), (.24, a), (.30, a), (G_ZAR[0], h1), (.48, e1), (.56, e1), (G_ZAR[1], h2), (.76, e2), (.90, a3), (.95, a3), (G_ZAR[2], h3), (1.16, con(h3, cadera=(.02, -.23, .37))), (T_ZAR, G0())], suma=suma, atraso=dict(cabeza=.02, manoD=0, giro=-.02, cadera=-.01, puerta=0))
def puerta_c(W, pos): e, R = E_['e'], E_['R']; return pos['Puerta'] + W['Puerta'] @ (R.trofeos.PUERTA['n']*.10 - R.trofeos.PUERTA['up']*.03)
def fx_zarpazos(t, W, pos):
    d = {}
    for n in ESTELAS:
        if n[:7] in ('EstelaZ', 'EstelaY'): d.update(ESTELAS[n](t))
    for i, g in enumerate(G_ZAR[:2]): x = fijo(f'zar{i}', t, g, palma_c(W, pos, 'D')[0] + V(0, 0, .22)); d.update(junta(estallido(t, g, x, .70, .20, i), esquirlas(t, g, x, ((-1.4, 1.4)[i], .6, .6), 6, 6*i, .36, 1.8, sem=i + 2)))
    c = fijo('porta', t, G_ZAR[2], puerta_c(W, pos)); return junta(d, estallido(t, G_ZAR[2], c, 1.10, .24, .1, nom='ChoqueV'), aro_p(t, G_ZAR[2], c, 1.5, .34, 0), tocs(t, (G_ZAR[2],), c, (0, .1, 1)), esquirlas(t, G_ZAR[2], c, (0, .7, 1.6), 8, 0, .42, 2.6, nom='Astilla'), polvo(t, G_ZAR[2], V(.12, .05, .95), 6, 1.2, .5, abre=.6))
def aro_p(t, t0, c, r, dura=.3, i=0, mira=(0, 0, 1)):
    """Onda parada, como la de un portazo."""
    u = (t - t0)/dura
    if not 0 < u < 1: return {}
    q = mz(.3, r, 1 - (1 - u)**2); return {f'Aro{i}': (np.asarray(c, float), lleva(Z_, uni(np.array(mira, float))) @ rz(2*u), V(q, q, 1)*(1 if u < .5 else suave((1 - u)/.5))*2)}

T_COM, G_COM = 3.10, 1.86
def _comerte():
    """«¡Qué orejas tan grandes!»: le crecen. «¡Qué ojos tan grandes!»: le crecen. «¡Y qué boca tan grande!»…"""
    HI = hacha((-.840, 1.240, -.180), (-.60, -.30, -.74), (-.60, -.72, .30), ug=.18, d=(-.35, -.65, .40), polo=(1.0, .10, -.70)); o = GU(cadera=(0, -.10, -.04), giro=(5, -10, 0), torso=(8, -4, 0), cabeza=(-4, 6, 10), manoD=palma('D', (.700, 2.230, .420), (-.05, 1, .10), (-.50, .05, .90), .25, polo=(1.0, -.5, -.3)), **HI, labio=(.2, .2), boca=0, melena=0, parpadoD=.30, parpadoI=.30, cejaD=.14, cejaI=.14, cenoD=-8, cenoI=-8, orejaD=(-6, -8, 20), orejaI=(-6, -8, 0)); oj = con(o, cabeza=(8, 0, -6), torso=(20, 0, 0), cadera=(0, -.15, .06), asoma=(.10, 0), manoD=mano((.640, 1.640, .820), (-.7, .6, .2), (-.10, .75, .55), .15, 'R', polo=(1.0, -.7, -.2)), parpadoD=-.15, parpadoI=-.15, cejaD=.24, cejaI=.24, boca=3, orejaD=(-4, 0, 0))
    bo = GU(cadera=(0, -.17, -.12), giro=(4, -12, 0), torso=(2, 0, 0), cabeza=(-12, 2, 0), asoma=(-.06, .03), boca=52, labio=(1, 1), lengua=(.7, .35), melena=.8, respira=3.2, panza=.35, parpadoD=.30, parpadoI=.30, cenoD=18, cenoI=18, orejaD=(-18, 0, 0), orejaI=(-18, 0, 0), manoD=mano((1.000, 1.700, .260), (.1, .55, .8), (.65, .30, .60), .35, 'R', polo=(1.0, -.3, -.6)), **HI); h = GU(cadera=(0, -.28, .48), giro=(16, -4, 0), torso=(28, 0, 0), cabeza=(2, 0, 0), asoma=(.26, -.04), boca=0, labio=(1, 1), melena=1.0, parpadoD=.55, parpadoI=.55, cenoD=20, cenoI=20, orejaD=(30, 10, 0), orejaI=(30, 10, 0), manoD=mano((1.020, 1.260, .020), (.1, .5, .8), (.60, -.45, -.40), .4, 'R', polo=(1.0, -.1, -.8)), **hacha((-.900, 1.100, -.100), (-.60, -.10, -.78), (-.55, -.80, .30), ug=.18, d=(-.35, -.75, .30), polo=(1.0, .10, -.70)), pieD=pie(.120, 0, .860, 0, 4), pieI=pie(-.140, 0, -.340, 50, -40), cola=(48, 0, 0))
    ch = lambda b, s: GU(cadera=(0, -.18, .06), torso=(12, 0, 0), giro=(7, -14, 0), cabeza=(-4, 6*s, 5*s), boca=b, labio=(.1, .1), parpadoD=.66, parpadoI=.66, cenoD=-4, cenoI=-4, melena=.2, pieD=pie(.120, 0, .420, 0, 8)); re = con(ch(4, 0), lengua=(.95, .10), boca=10, parpadoD=.40, parpadoI=.40)
    def suma(p, t):
        vive(T_COM)(p, t); susto(p, t, 1.10, 2.30); k = ps(t, .30, .42)*(1 + .25*campana(t, .46, .12))*(1 - ps(t, 1.92, 2.08)); p['orejaE'][0] = 1 + .55*k; k = ps(t, .80, .90)*(1 + .4*campana(t, .94, .10))*(1 - ps(t, 1.92, 2.08)); p['ojo'][0] += .16*k; remece(p, t, G_COM, 1.4)
    return claves([(0, G0()), (.30, o), (.68, o), (.86, oj), (1.18, oj), (1.46, bo), (1.70, con(bo, cadera=(0, -.20, -.17), boca=56, cabeza=(-15, 0, 0))), (G_COM, h), (2.02, h), (2.26, ch(3, 1)), (2.36, ch(15, 1)), (2.46, ch(2, -1)), (2.56, ch(14, -1)), (2.66, ch(2, 0)), (2.82, re), (T_COM, G0())], suma=suma, atraso=dict(cabeza=0, cadera=0, giro=0, manoD=.03, asoma=0))
def fx_comerte(t, W, pos):
    d = {}; k = ps(t, 1.22, 1.50)*(1 - suave((t - G_COM - .10)/.16)); b = V(0, 1.40, mz(.95, 2.15, suave((t - 1.62)/.24)))
    if k > .01: ab = math.radians(mz(6, 52, ps(t, 1.22, 1.62)) if t < G_COM - .09 else 52*(1 - suave((t - G_COM + .09)/.09))); q = 1.25*k*(1 + .05*math.sin(40*t)*(t < G_COM)); d['FauceA'] = (b + V(0, .02, -.70), rx(-ab), q); d['FauceB'] = (b + V(0, -.02, -.70), rx(ab*.72), q)
    x = V(0, 1.38, 2.35); L = [en_cab(W, pos, sg*.30, .62, -.05) for sg in (1, -1)]
    return junta(d, tocs(t, (.36,), L[0], (.5, .8, .2)), brillo(t, .36, L[0], 0, .9, .3), brillo(t, .38, L[1], 1, .9, .3), brillo(t, .86, en_cab(W, pos, .20, .12, .42), 2, .9, .3), brillo(t, .88, en_cab(W, pos, -.20, .12, .42), 3, .9, .3), estallido(t, G_COM, x, .95, .20, .2, nom='ChoqueV'), aro_p(t, G_COM, x, 1.5, .36, 1), esquirlas(t, G_COM, x, (0, .6, .8), 14, 0, .50, 3.4), polvo(t, G_COM, V(.12, .05, 1.0), 6, 1.3, .55, abre=.6), aullo(t, (1.50, 1.62, 1.74), W, pos, .55, .34, 2) if t < G_COM else {}, brillo(t, 2.90, boca_(W, pos, .72, -.18), 0, .8, .3) if t > 2 else {})


# ------------------------------------------------------------------------------ los especiales: el hielo, las piedras, la oveja y la manada
T_COL, G_COL, SACA = 3.60, 1.50, 2.72; CORRE_H = tuple(G_COL + .05 + .046*i for i in range(len(FILA))); LARGO_H = FILA[-1][0]
def _colmillos():
    """Le echa el aliento al filo hasta que se escarcha, entierra el hacha y el suelo muerde: una fila de colmillos de hielo que corre hacia el rival y se
    cierra encima. Cuando saca el hacha revienta todo, y él ni se da vuelta a mirar."""
    HF = hacha((-.42, 1.20, .98), (.42, .26, .87), (.20, .90, -.36), ug=-.06, d=(.15, .10, .95), polo=(1.0, -.55, -.45)); CU = lambda c=.25: palma('D', (.330, 1.800, 1.240), (-.55, .45, .70), (-.80, -.30, -.10), c, polo=(1.0, -.6, -.2))
    so = lambda pa, b, **k: GU(**{**dict(cadera=(-.01, -.11, -.05), giro=(6, -8, 0), torso=(12, -6, 0), cabeza=(15, -3, 3), boca=b, labio=(.05, .05), panza=pa, respira=pa, melena=.15, parpadoD=.46, parpadoI=.46, cenoD=4, cenoI=4, manoD=CU()), **HF, **k})
    a = GU(cadera=(0, -.12, -.14), giro=(1, -22, 0), torso=(-2, -20, 0), cabeza=(0, 8, 0), **hacha((-.980, 2.300, -.320), (.22, .22, -.95), (.10, .97, .22), ug=.25, d=(.10, .20, .90), polo=(1.0, .10, -.60)), manoD=palma('D', (.300, 1.780, 1.060), (-.05, .85, .45), (0, -.40, 1), .05, polo=(1.0, -.8, -.1)), boca=10, melena=.5, labio=(1, 1), pieD=pie(.120, 0, .380, 0, 8)); ap = con(a, cadera=(0, .02, .05), giro=(2, -8, 0), torso=(-4, -4, 0), cabeza=(-2, 2, 0), **hacha((-.780, 2.480, .260), (.08, .98, .10), (.05, -.12, .99), ug=.10, u2=-.42, d=(.10, .10, .95), d2=(-.70, .10, .60), polo=(1.0, 0, -.40), polo2=(1.0, -.2, -.4)), pieD=pie(.120, 0, .420, 20, 8), pieI=pie(-.140, 0, -.240, 26, -30), boca=22)
    me = GU(cadera=(0, -.18, .16), giro=(10, 2, 0), torso=(20, 4, 0), cabeza=(-4, -2, 0), asoma=(.03, 0), boca=30, labio=(1, 1), melena=.8, pieD=pie(.110, 0, .600, 0, 6), pieI=pie(-.140, 0, -.300, 24, -40), **hacha((-.420, 1.920, 1.060), (.14, .10, 1), (.02, -.98, .10), ug=.02, u2=-.48, d=(.20, .10, .95), d2=(-.70, -.10, .55), polo=(1.0, -.1, -.4), polo2=(1.0, -.3, -.4)))
    C = V(-.04, .47, 2.06); K = lambda ej, ug=-.10, **k: con(GU(cadera=(0, -.32, .22), giro=(13, 6, 0), torso=(31, 8, 0), cabeza=(-8, -4, 0), asoma=(.06, -.02), boca=26, labio=(1, 1), melena=.9, cenoD=20, cenoI=20, pieD=pie(.110, 0, .680, 0, 6), pieI=pie(-.140, 0, -.320, 40, -40), cola=(46, 0, 0)), **clavada(C, ej, (0, -.88, -.46), ug, -.60, d=(.35, .10, .60), d2=(-.45, .10, .60), polo=(1.0, -.2, -.5), polo2=(1.0, -.2, -.5)), **k)
    h = K((.11, -.45, .88)); em = K((.10, -.50, .86), cadera=(0, -.34, .26), torso=(33, 8, 0), cabeza=(-17, -4, 0), boca=44, melena=1.2, orejaD=(30, 8, 0), orejaI=(30, 8, 0), lengua=(.5, .1)); mi = K((.08, -.60, .79), cadera=(0, -.19, .04), torso=(16, 8, 0), cabeza=(-10, 2, 5), boca=5, melena=.5, parpadoD=.10, parpadoI=.10, cejaD=.12, cejaI=.12, cenoD=4, cenoI=4, labio=(1, 1), orejaD=(-6, 0, 0), orejaI=(-6, 0, 0)); ti = con(K((.06, -.70, .71), cadera=(0, -.24, -.06), torso=(20, 6, 0), giro=(6, 4, 0), cabeza=(4, -20, 0), boca=0, parpadoD=.55, parpadoI=.55, labio=(1, 1)), manoD=mano((.640, 1.260, .720), (-.8, .5, .1), (-.30, .10, .90), .45, 'R', polo=(1.0, -.5, -.3), pulgar=.2))
    HO = hacha((-1.040, 1.400, .420), (-.16, .74, -.64), (-.70, .42, .60), ug=.05, d=(.10, .60, .75), polo=(1.0, -.4, -.3)); va = GU(cadera=(-.02, -.07, -.10), giro=(1, -10, 0), torso=(0, -10, 0), cabeza=(-3, -34, 5), boca=0, labio=(1, 1), melena=.25, parpadoD=.52, parpadoI=.52, cejaD=.10, cejaI=.10, cenoD=-2, cenoI=-2, orejaD=(18, 8, 0), orejaI=(18, 8, 0), manoD=mano((.620, 1.480, .640), (-.8, .5, .1), (-.35, .50, .70), .60, 'R', polo=(1.0, -.7, -.2), pulgar=.1), pieD=pie(.120, 0, .240, 0, 14), pieI=pie(-.140, 0, -.220, 0, -34), cola=(20, 0, 10), **HO)
    def suma(p, t):
        vive(T_COL)(p, t); susto(p, t, 1.38, 3.30); remece(p, t, G_COL, 1.6); q = tramo(t, G_COL + .06, 2.10, .06, .20); mas(p, cabeza=(0, 1.6*math.sin(61*t)*q, 0), cadera=(.007*math.sin(83*t)*q, 0, 0), boca=3*math.sin(47*t)*q); k = tramo(t, .46, .92, .06, .06); mas(p, cabeza=(1.2*math.sin(26*t)*k, 0, 0))
    return claves([(0, G0()), (.30, so(.9, 3)), (.42, so(1.1, 4, cabeza=(3, -3, 3))), (.52, so(.4, 15)), (.92, so(-.35, 13, cabeza=(17, 3, 3))), (1.08, a), (1.15, con(a, cadera=(0, -.15, -.17), torso=(-5, -22, 0))), (1.38, ap), (1.455, me), (G_COL, h), (1.62, em), (2.06, em), (2.30, mi), (2.42, mi), (2.63, ti), (SACA + .06, con(va, cadera=(-.02, -.12, -.16), torso=(4, -8, 0))), (SACA + .20, va), (3.24, va), (T_COL, G0())], suma=suma, atraso=dict(cabeza=.02, manoD=0, manoI=0, giro=-.01, cadera=-.01))
def pegado(n, W, pos, padre, e=1.0): E = E_['e']; return {n: (pos[padre] + W[padre] @ (E.P[n] - E.P[padre]), W[padre], max(.002, e))}
def fx_colmillos(t, W, pos):
    d = {}; k = ps(t, .50, .92)*(1 - suave((t - 3.05)/.30))
    if k > .01: d.update(pegado('Escarcha', W, pos, 'Hacha', k*(1 + .12*campana(t, .94, .08))))
    f = en_h(W, pos, .38, 0); dr = uni(f - boca_(W, pos, .84, -.14)) if t < 1.05 else Z_
    if t < 1.2: d.update(soplo(t, .46, .92, W, pos, .80, .62, dire=dr)); d.update({f'Polvo{i}': (boca_(W, pos, .84, -.14) + dr*(.10 + .75*u) + V(.05*math.sin(9*u + i), .10*u, 0), ry(3*u + i), .42*nace(u, .25, .5)*(.5 + .8*u)) for i in range(5) for u in (((t - .48)*2.0 + i/5) % 1.0,) if .48 + .10*i < t < 1.0}); d.update(copos(t, .56, f, 6, .8, 7, .5, 0, .10, .8)); d.update(copos(t, .80, f, 6, .8, 8, .5, 6, .10, .8)); d.update(brillo(t, .94, en_h(W, pos, .50, .10), 0, 1.2, .3))
    m_ = tramo(t, .70, G_COL + .10, .30, .12); X0 = X_HAC + V(.02, 0, 0)
    if m_ > .01: d['MarcaL'] = (V(0, .02, 1.95), I3, V(1.55*m_, 1, (LARGO_H - 1.95 + .75)*suave((t - .70)/.45)))
    if 'EstelaC' in ESTELAS: d.update(ESTELAS['EstelaC'](t))
    L = suave((t - G_COL - .01)/(CORRE_H[-1] - G_COL + .04)); fin = suave((t - SACA - .10)/.35)
    if t > G_COL and fin < 1: d['GrietaL'] = (V(0, .012, 1.80), I3, V(1 - fin, 1 - fin*.9, max(.01, (LARGO_H - 1.80 + .25)*L)))
    r = random.Random(9)
    for i, ((z, h), t0) in enumerate(zip(FILA, CORRE_H)):                      # nace de un tirón, se pasa un poco y queda; al sacar el hacha revienta de adelante hacia atrás
        u = (t - t0)/.13; q = SACA + .02 + .022*(len(FILA) - 1 - i); g = r.uniform(-.10, .10)
        if u > 0 and t < q + .05: k = (1 - (1 - min(1, u))**2.6)*(1 + .16*campana(t, t0 + .13, .07)) + .012*math.sin(60*t)*tramo(t, SACA - .30, SACA, .2, .02); d[f'Colm{i}'] = (V(.05*(-1)**i, 0, z), ry(g), V(.55 + .45*min(1, k), max(.02, k), .55 + .45*min(1, k))*(1 if t < q else max(.02, 1 - (t - q)/.05)))
    if t < 2.4:
        for i in range(0, len(FILA), 2): d.update(polvo(t, CORRE_H[i], V(0, .06, FILA[i][0]), 3, 1.3 + .10*i, .60, int(1.5*i), abre=.65))
        d.update(estallido(t, G_COL, X0 + V(0, .12, 0), 1.25, .24, .3, nom='ChoqueV')); d.update(aro_(t, G_COL, X0, 2.2, .45, .35)); d.update(esquirlas(t, G_COL, X0, (0, 2.6, 1.2), 7, 0, .55, 2.6)); d.update(esquirlas(t, CORRE_H[-1], V(0, .3, LARGO_H), (0, 2.8, .2), 7, 7, .60, 2.4, sem=8)); d.update(estallido(t, CORRE_H[-1] + .07, V(0, 1.35, LARGO_H - .1), 1.3, .24, .1)); d.update(copos(t, CORRE_H[-1], V(0, 1.2, LARGO_H), 14, 1.2, 9, 1.4, 0, .5))
    else:                                                                       # revienta
        tr = SACA + .04; g_ = bipedo.G_
        for i in range(14):
            j = i % len(FILA); z, h = FILA[len(FILA) - 1 - j]; t1 = tr + .022*j; u = t - t1; a_, b_ = r.uniform(0, TAU), r.uniform(.8, 2.6); w = V(math.cos(a_)*b_, r.uniform(2.0, 4.6)*(.6 + .3*h), math.sin(a_)*b_ + .6); x = V(math.cos(a_)*.3, .35*h, z + math.sin(a_)*.2) + w*u - V(0, .5*g_*u*u, 0)
            if 0 < u < .80 and x[1] > -.05: d[f'Trozo{i}'] = (V(x[0], max(.06, x[1]), x[2]), rx(9*u + a_) @ ry(7*u + i), (.8 + .55*h)*r.uniform(.8, 1.2)*(1 if u < .55 else suave((.80 - u)/.25)))
        for i in range(4): z, h = FILA[7 - 2*i]; d.update(polvo(t, tr + .03*i, V(0, .25*h, z), 3, 1.6 + .5*h, .62, 3*i, abre=.80))
        d.update(estallido(t, tr, V(0, 1.1, LARGO_H), 1.55, .20, .2, nom='ChoqueV')); d.update(estallido(t, tr + .05, V(0, .7, FILA[4][0]), 1.2, .18, .7)); d.update(aro_(t, tr, V(0, .03, LARGO_H), 3.0, .5, .5)); d.update(aro_(t, tr + .03, V(0, .03, FILA[4][0]), 2.4, .55, .4, 'OndaP')); d.update(esquirlas(t, tr, V(0, .9, LARGO_H), (0, 2.6, .4), 14, 0, .62, 3.8, sem=5)); d.update(copos(t, tr + .04, V(0, 1.4, LARGO_H - .6), 14, 1.1, 6, 2.4, 0, .5))
    return d

T_PIE = 3.10; G_PIE = (1.05, 1.30, 1.50, 1.68, 1.84); V_PIE = .56; X_PIE = [V(.05, 0, 3.00), V(-.95, 0, 3.55), V(.95, 0, 3.35), V(.15, 0, 4.30), V(-.30, 0, 2.35)]
def _piedras():
    """Todavía le quedan piedras de aquella siesta junto al pozo. Se sacude la panza, le suenan, y las escupe todas. «Perdón».”"""
    BA = lambda y, **k: GU(**{**dict(cadera=(0, -.12 + y, -.03), giro=(4, -10, 0), torso=(9, 4, 0), cabeza=(18, 4, 0), panza=.35, manoD=palma('D', (.200, 1.300, .640), (-.90, .10, .10), (0, -.05, -1), .10, polo=(1.0, -.6, -.3)), boca=0, labio=(0, 0), parpadoD=.40, parpadoI=.40, cenoD=-6, cenoI=-6, cejaD=.12, cejaI=.12, melena=0), **k}); HI = hacha((-.860, 1.250, -.160), (-.60, -.30, -.74), (-.60, -.72, .30), ug=.18, d=(-.35, -.65, .40), polo=(1.0, .10, -.70)); b = lambda y: BA(y, **HI)
    up = GU(cadera=(0, -.10, -.14), giro=(0, -8, 0), torso=(-8, 0, 0), cabeza=(-30, 2, 0), boca=36, labio=(.8, .8), panza=.70, respira=2.0, melena=.6, parpadoD=.9, parpadoI=.9, manoD=mano((1.000, 1.480, .220), (.1, .5, .8), (.65, .0, .65), .35, 'R', polo=(1.0, -.3, -.6)), **HI); s = lambda r, yaw: GU(cadera=(0, -.20 - .02*r, .10), giro=(10, -8 + yaw*.3, 0), torso=(26, yaw*.4, 0), cabeza=(-2, yaw, 0), asoma=(.12, 0), boca=46, labio=(1, 1), lengua=(.6, .2), panza=.55 - .15*r, melena=.8, parpadoD=.35, parpadoI=.35, cenoD=14, cenoI=14, manoD=mano((1.020, 1.360, .040), (.1, .5, .8), (.60, -.40, -.30), .4, 'R', polo=(1.0, -.1, -.8)), **HI)
    r = lambda k: con(up, cabeza=(-20, 2, 0), torso=(4, 0, 0), boca=22, panza=.40 - .10*k, cadera=(0, -.13, -.05)); K = [(0, G0()), (.30, b(0)), (.42, b(-.05)), (.54, b(.02)), (.66, b(-.05)), (.90, up)]
    for i, g in enumerate(G_PIE): K += [(g, s(i, math.degrees(math.atan2(X_PIE[i][0], X_PIE[i][2]))))] + ([(g + .115 if i < 2 else g + .095, r(i))] if i < 4 else [])
    pe = GU(cadera=(0, -.09, -.05), giro=(3, -14, 0), torso=(6, 0, 0), cabeza=(10, 4, 0), manoD=palma('D', (.080, 2.010, 1.100), (-.55, .80, .05), (0, -.10, -1), .20, polo=(1.0, -.7, .1)), boca=0, labio=(0, 0), panza=-.30, melena=0, parpadoD=.02, parpadoI=.02, cejaD=.24, cejaI=.24, cenoD=-14, cenoI=-14, orejaD=(-10, 14, 0), orejaI=(-10, 14, 0), **HI)
    def suma(p, t): vive(T_PIE)(p, t); susto(p, t, 1.0, 2.30); p['cadera'][0] += .020*math.sin(56*t)*tramo(t, .36, .74, .05, .05); p['nariz'][0] += 6*math.sin(50*t)*tramo(t, .66, 1.0, .1, .05)
    return claves(K + [(2.02, s(4, 0)), (2.22, con(up, cabeza=(4, 0, 0), torso=(10, 0, 0), boca=20, panza=-.2, cadera=(0, -.12, 0))), (2.42, pe), (2.72, con(pe, cabeza=(8, 12, 4), mirada=(5, 0))), (T_PIE, G0())], suma=suma, atraso=dict(cabeza=0, manoD=.02))
def fx_piedras(t, W, pos):
    d = {}; az = random.Random(5)
    for j, g in enumerate((.42, .66)): d.update(tocs(t, (g,), V(0, 1.22, .60), (.2, .3, 1)))
    for i, (g, x) in enumerate(zip(G_PIE, X_PIE)):
        L = g + V_PIE; k = tramo(t, .72 + .07*i, L + .02, .14, .05); b = fijo(f'pie{i}', t, g, boca_(W, pos, .62, -.17)) if t < g + .02 else _FI.get(f'pie{i}', V(0, 1.9, 1.4)); az_ = i*1.3
        if k > .01: d[f'Marca{i}'] = (x + V(0, .02, 0), ry(.5*i + .5*t), 1.05*k*(1 + .06*math.sin(14*t + i)))
        r = 1.35 if i == 3 else 1.15
        if g <= t < L: u = (t - g)/V_PIE; d[f'Piedra{i}'] = (mz(b, x + V(0, .10, 0), u) + V(0, 4*(.32 + .10*(i % 2))*u*(1 - u), 0), rx(9*u + i) @ rz(4*u), r*suave(u*7 + .3))
        elif t >= L: v = t - L; q = 1 - math.exp(-7*v); y = .10 + .30*abs(math.sin(10*v))*math.exp(-6.5*v) - .5*suave((t - 2.62 - .03*i)/.20); d[f'Piedra{i}'] = (V(x[0]*(1 + .06*q), y, x[2] + .34*q), rx(9 + i + 3.2*q) @ rz(4), r); d.update(estallido(t, L, x + V(0, .18, 0), .72, .20, i, nom='ChoqueV' if i % 2 else 'Choque')); d.update(polvo(t, L, x + V(0, .05, 0), 2, 1.5, .5, 2*i, abre=.5)); d.update(esquirlas(t, L, x, (0, 2.0, .4), 4, (4*i) % 14 if (4*i) % 14 < 11 else 0, .34, 1.6, sem=i))
        d.update(brillo(t, g, b, i % 4, .8, .18))
    return junta(d, {f'Polvo{10 + i}': (boca_(W, pos, .80, -.14) + V(.04*(i*2 - 1), .20*u, .10 + .45*u), ry(3*u + i), .55*nace(u, .2, .5)) for i in range(2) for u in ((t - 2.20 - .05*i)/.55,) if 0 < u < 1})

T_OVE, G_OVE = 4.20, 2.52; VISTE, BALA, SALTA, SUELTA_ = .36, .80, 2.12, 2.24; ZO = .92
def _oveja():
    """Se pone el disfraz, se agacha y bala. Merienda no puede creer que alguien se lo trague. Entonces salta."""
    pl = GU(cadera=(-.02, -.05, -.01), giro=(3, -4, 0), torso=(8, -4, 0), cabeza=(6, -8, 0), boca=0, labio=(0, 0), melena=0, **hacha(**HA_IDLE), manoD=mano((.360, 1.120, .520), (-.7, .4, .5), (-.40, -.80, .30), .55, 'R', polo=(1.0, .1, -.5))); T4 = lambda dz=0, dy=0, **k: con(None, **{**dict(cadera=(0, -.330 + dy, -.160), giro=(48, 0, 0), torso=(20, 0, 0), cabeza=(-2, 0, 0), asoma=(.04, .02), careK=1, mundo=1, labio=(0, 0), boca=0, melena=0, parpadoD=.35, parpadoI=.35, cenoD=-12, cenoI=-12, cejaD=.20, cejaI=.20, orejaD=(-10, 30, 0), orejaI=(-10, 30, 0), cola=(-24, 0, 0), manoD=mano((.300, .115, 1.020 + dz), (-1, .05, .10), (0, -.12, 1), .10, 'R', polo=(.55, .45, -.90), pulgar=.1), manoI=mano((-.300, .115, 1.020 - dz), (1, .05, .10), (0, -.12, 1), .10, 'R', polo=(.55, .45, -.90), pulgar=.1), pieD=pie(.060, 0, .02 - dz*.6, 6, 10), pieI=pie(-.060, 0, .02 + dz*.6, 6, -10), hacL=HL), **k})
    be = lambda b: T4(cabeza=(-20, 0, 5), boca=b, parpadoD=.8, parpadoI=.8, lengua=(.4, .1)); ac = T4(cadera=(0, -.46, -.30), giro=(40, 0, 0), torso=(26, 0, 0), cabeza=(4, 0, 0), parpadoD=.44, parpadoI=.44, cenoD=18, cenoI=18, cejaD=0, cejaI=0, labio=(1, 1), orejaD=(30, 10, 0), orejaI=(30, 10, 0), pieD=pie(.060, 0, .10, 0, 10), pieI=pie(-.060, 0, -.06, 0, -10)); GA = lambda sg, x, y, z, d, c=.35: mano((sg*x, y, z), (-sg*.6, .7, .1), d, c, 'R', polo=(1.0, -.1, -.4), pulgar=.05)
    fl = con(None, mundo=1, hacL=HL, careK=0, raiz=(0, .78, .52), raiz_g=(6, 0, 0), cadera=(0, -.02, 0), giro=(24, 0, 0), torso=(4, 0, 0), cabeza=(-8, 0, 0), asoma=(.10, 0), boca=48, labio=(1, 1), lengua=(.8, .2), melena=1.0, cenoD=20, cenoI=20, parpadoD=.30, parpadoI=.30, manoD=GA(1, .860, 2.300, .640, (.1, .75, .65)), manoI=GA(-1, .860, 2.300, .640, (-.1, .75, .65)), pieD=pie(.080, .28, -.42, 40, 10, 30, 10, 1), pieI=pie(-.080, .10, -.62, 50, -10, 40, 20, 1), cola=(50, 0, 0), orejaD=(-10, 0, 0), orejaI=(-10, 0, 0)); la = con(fl, raiz=(0, 0, ZO), raiz_g=(0, 0, 0), cadera=(0, -.46, .02), giro=(34, 0, 0), torso=(30, 0, 0), cabeza=(-2, 0, 0), boca=0, manoD=GA(1, .360, .240, 1.080, (-.05, -.35, 1), .15), manoI=GA(-1, .360, .240, 1.080, (.05, -.35, 1), .15), pieD=pie(.150, 0, .22, 0, 14), pieI=pie(-.150, 0, -.10, 14, -20), cola=(60, 0, 0))
    hb = con(fl, raiz=(0, .34, .42), raiz_g=(-8, 0, 0), cadera=(0, -.16, 0), giro=(16, 0, 0), torso=(14, 0, 0), cabeza=(-6, 0, 0), boca=6, melena=.5, manoD=GA(1, .800, 1.500, .620, (.2, .1, .9)), manoI=GA(-1, .860, 1.480, .520, (-.2, .1, .9)), pieD=pie(.080, .16, .10, 0, 8, 16, 0, 1), pieI=pie(-.080, .10, .06, 0, -10, 10, 0, 1)); st = GU(cadera=(0, -.27, -.02), torso=(22, -4, 0), giro=(12, -8, 0), manoI=FR(-.86, 1.40, .42), hacL=HL, mundo=1, melena=.4, manoD=mano((.660, 1.400, .800), (-.80, .55, .10), (.10, .22, .97), .22, 'R', polo=(1.0, -.55, -.30), pulgar=.1)); ag = con(P0(), cadera=(-.01, -.10, -.02), torso=(12, -4, 0), cabeza=(0, 0, 0), melena=.3, hacL=HL, mundo=1, labio=(.6, .6))
    def suma(p, t):
        merienda(p, t, T_OVE, mira=.9*tramo(t, .5, 1.9, .2, .2)); k = tramo(t, .98, 1.74, .10, .12); p['ovC'][:] = p['ovC']*(1 - k) + k*np.array([4, 30*math.sin(TAU*2.6*(t - .98)), 0]); susto(p, t, 2.06, 2.95); p['veleta'][0] = gira(t, T_OVE); remece(p, t, G_OVE, 1.3); w = tramo(t, 1.80, 2.06, .06, .03); p['cadera'][0] += .040*math.sin(38*t)*w; p['giro'][2] += 5*math.sin(38*t)*w; b = tramo(t, .82, 1.12, .03, .05); p['cabeza'][1] += 3*math.sin(70*t)*b; p['cola'][1] += 26*math.sin(TAU*3*t)*tramo(t, 1.2, 1.75, .1, .1); q = tramo(t, 1.20, 1.76, .1, .1); p['cadera'][1] += .02*math.sin(TAU*4*t)*q; p['cabeza'][2] += 5*math.sin(TAU*2*t)*q
    return claves([(0, G0()), (.24, pl), (VISTE, con(pl, hacL=HL, mundo=1, careK=1)), (.56, T4()), (.70, con(T4(), cabeza=(6, 0, 0))), (BALA, be(20)), (.96, be(14)), (1.10, be(20)), (1.22, T4(.08, cabeza=(0, 24, 0), mirada=(6, 0))), (1.44, T4(-.08, cabeza=(0, -20, 0), mirada=(-6, 0))), (1.64, T4(.05, cabeza=(-2, 0, 0))), (1.82, ac), (2.06, con(ac, cadera=(0, -.50, -.36))), (SUELTA_, con(fl, raiz=(0, .44, .18), giro=(30, 0, 0), careK=1)), (2.36, fl), (G_OVE, la), (2.76, con(la, cadera=(0, -.42, 0), cabeza=(-6, 0, 0))), (2.98, hb), (3.16, st), (3.52, ag), (3.62, con(ag, hacL=HL)), (3.72, con(P0(), torso=(10, -4, 0), mundo=0, melena=.3)), (T_OVE, G0())], suma=suma, atraso=dict(raiz=0, raiz_g=0, cadera=0, manoD=0, manoI=0, cabeza=.01, careK=0, mundo=0, hacL=0))
def fx_oveja(t, W, pos):
    d = nieve_v(t, VISTE - .06, V(0, 1.0, .25), 12, 2.6, .55, 0, .55) if t < 1.5 else {}; x = V(0, .10, 1.98 + .1)
    if SUELTA_ - .02 < t < 3.2: d.update(polvo(t, SUELTA_, V(0, 1.45, .55), 5, 2.0, .5, 7, abre=.7)); d.update(copos(t, SUELTA_, V(0, 1.5, .4), 10, .85, 5, 1.6, 0, .5))
    return junta(d, aullo(t, (.82, .94, 1.06), W, pos, .50, .45), polvo(t, SALTA + .02, V(0, .05, -.2), 5, 1.4, .5, 0, abre=.7), estallido(t, G_OVE, x + V(0, .2, 0), 1.45, .25, .2, nom='ChoqueV'), grieta(t, G_OVE, x - V(0, .085, 0), 1.25, 1.1), aro_(t, G_OVE, x - V(0, .07, 0), 2.6, .50, .4), aro_(t, G_OVE + .02, x - V(0, .07, 0), 2.2, .62, .4, 'OndaP'), polvo(t, G_OVE, x, 7, 2.0, .65, 0, abre=.9) if t > 2.5 else {}, esquirlas(t, G_OVE, x, (0, 2.6, .5), 14, 0, .55, 3.0), polvo(t, 3.12, V(0, .05, 0), 5, 1.2, .5, 7, abre=.7) if t > 3 else {})

T_AUL, G_AUL = 4.00, .96; CORRE = tuple(1.26 + .17*i for i in range(5)); CARRIL = ((-1.30, -.5), (1.25, -.35), (-.55, -.9), (.62, -.75), (.05, -1.2)); PASA = 1.15
def _aullido():
    """Se le cae la capucha para atrás, sale la luna y aúlla. Le contesta la manada entera, hecha de nieve."""
    BP = lambda y, z, **k: baston(y, z, **k); pl = GU(cadera=(0, -.06, -.03), giro=(3, -8, 0), torso=(6, 0, 0), cabeza=(4, 2, 0), melena=.2, boca=0, manoD=mano((.840, 1.300, .360), (-.2, .4, .9), (.10, -.80, .55), .3, 'R', polo=(1.0, -.4, -.5)), **BP(0, .36)); inh = con(pl, cadera=(0, -.13, -.02), torso=(16, 0, 0), cabeza=(26, 0, 0), capucha=1, respira=2.6, parpadoD=.9, parpadoI=.9, melena=.35, manoD=mano((.760, 1.260, .520), (-.4, .5, .8), (-.10, -.70, .65), .6, 'R', polo=(1.0, -.4, -.5)))
    h = con(pl, cadera=(0, .02, .05), giro=(-3, -4, 0), torso=(-16, 0, 0), cabeza=(-50, 0, 0), capucha=0, boca=27, labio=(.3, .3), melena=1.0, parpadoD=.96, parpadoI=.96, cenoD=-10, cenoI=-10, orejaD=(-42, 6, 0), orejaI=(-42, 6, 0), cola=(16, 0, 0), manoD=mano((1.060, 1.360, -.120), (0, .4, .9), (.55, -.60, .10), .10, 'R', polo=(1.0, -.2, -.7), pulgar=.05), pieD=pie(.120, 0, .140, 0, 16), pieI=pie(-.120, 0, -.120, 0, -20), **BP(.03, .30)); g = GU(torso=(22, -4, 0), cabeza=(-2, 2, 0), melena=.6, boca=22, labio=(1, 1))
    def suma(p, t):
        merienda(p, t, T_AUL); p['ovC'][0] -= 26*tramo(t, 1.0, 2.7, .2, .3); k = tramo(t, 1.15, 2.60, .1, .2); p['ovH'][0] = k; p['ovC'][2] += 6*math.sin(9*t)*k; p['veleta'][0] = gira(t, T_AUL); q = tramo(t, G_AUL, 2.78, .08, .20); p['cabeza'][0] += 2.5*math.sin(TAU*1.1*(t - 1))*q; p['cabeza'][1] += 1.3*math.sin(50*t)*q; p['boca'][0] += 4*math.sin(TAU*1.4*t)*q; p['respira'][0] = 2.6 - 3.0*ps(t, G_AUL, 2.7) if G_AUL < t < 2.8 else p['respira'][0]
    return claves([(0, G0()), (.34, pl), (.66, inh), (.76, con(inh, cadera=(0, -.15, -.02))), (G_AUL, h), (2.70, h), (2.96, con(pl, cabeza=(-8, 0, 0), capucha=0, melena=.6, boca=5)), (3.16, con(pl, cabeza=(10, 0, 0), capucha=.35, torso=(12, 0, 0))), (3.32, con(pl, cabeza=(4, 0, 0), torso=(10, 0, 0))), (3.58, g), (T_AUL, G0())], suma=suma, atraso=dict(capucha=0, manoI=0, cabeza=0))
def manada(t, i, t0, x0, z0, x1, z1, y=.62, e=1.35, dura=PASA, salta=.16):
    """Un lobo de nieve que cruza corriendo de (x0, z0) a (x1, z1)."""
    u = (t - t0)/dura
    if not 0 < u < 1: return {}
    v = V(x1 - x0, 0, z1 - z0); a = TAU*(u*4.0 + .13*i); c = math.cos(a); R_ = lleva(Z_, uni(v)) @ rx(.20*c); x = V(x0, 0, z0) + v*u + V(0, y + salta*math.sin(a), 0); k = e*nace(u, .16, .26); b = 14 + 16*max(0, math.sin(a + .5)) + 22*campana(u, .62, .20); R2 = R_ @ rx(math.radians(b)); return {f'Manada{i}': (x, R_, k), f'ManadaQ{i}': (x + R_ @ V(0, -.0744, .0124)*k, R2, k)}
def fx_aullido(t, W, pos):
    d = {}; k = suave((t - G_AUL + .10)/.45)*(1 - suave((t - 2.85)/.45))
    if k > .01: d['LunaG'] = (V(0, mz(1.35, 2.60, suave((t - G_AUL + .10)/.70)), -1.55), I3, 1.62*k*(1 + .012*math.sin(9*t)))
    d.update(aullo(t, tuple(G_AUL + .04 + .22*i for i in range(7)), W, pos, 1.05, .75, 0) if False else {}); f = uni(W['Cabeza'] @ V(0, -.02, 1)); b = boca_(W, pos, .80, -.10)
    for i in range(5):
        T = .85; u = ((t - G_AUL - .02)/T + i/5) % 1.0; q = tramo(t, G_AUL, 2.75, .10, .15)
        if q > .02 and t - G_AUL > T*(1 - i/5) - .85 + .02: d[f'Aro{i}'] = (b + f*1.7*u, lleva(Z_, f) @ rz(1.5*u + i), V(1, 1, 1)*(.30 + 1.9*u)*q*(1 if u < .5 else suave((1 - u)/.5)))
    for i, (t0, (cx, zz)) in enumerate(zip(CORRE, CARRIL)):
        d.update(manada(t, i, t0, cx*1.15, -2.6 + zz*.4, cx*.62, 5.0 + .2*i))
        for j in range(2):                                    # la nieve que levantan
            s0 = t0 + .14 + .42*j; u = (s0 - t0)/PASA; d.update(polvo(t, s0, V(mz(cx*1.15, cx*.62, u), .05, mz(-2.6, 5.0, u)), 1, 2.0, .5, 2*i + j, abre=.2))
    return junta(d, brillo(t, G_AUL, b, 0, 1.2, .3), copos(t, G_AUL + .1, V(0, 3.0, .2), 14, 2.4, 6, 2.6, 0, .2))

T_FUR, G_FUR = 2.80, .74
def _furia():
    """Hasta aquí llegó el señor educado: se arranca la capucha, se le eriza todo y se le prenden los ojos."""
    a = GU(cadera=(0, -.30, -.04), giro=(12, -10, 0), torso=(34, 0, 0), cabeza=(30, 0, 0), melena=.1, boca=0, labio=(1, 1), parpadoD=.6, parpadoI=.6, cenoD=20, cenoI=20, manoD=mano((.260, 2.090, .860), (-.5, .2, -.8), (-.45, .60, -.50), .55, 'R', polo=(1.0, -.6, .2)), respira=1.5); t1 = con(a, torso=(-8, 10, 0), giro=(0, -4, 0), cadera=(0, -.08, .02), cabeza=(-14, 0, 0), capucha=0, manoD=mano((.780, 2.460, -.180), (-.4, .3, -.8), (.10, .55, -.75), .75, 'R', polo=(1.0, 0, -.3)), boca=20, melena=.7); h = GU(cadera=(0, -.12, .05), giro=(2, -6, 0), torso=(4, 0, 0), cabeza=(-22, 0, 0), capucha=0, boca=44, labio=(1, 1), lengua=(.6, .1), melena=1.25, cenoD=24, cenoI=24, parpadoD=.30, parpadoI=.30, orejaD=(-28, 0, 0), orejaI=(-28, 0, 0), manoD=mano((1.060, 1.560, .180), (-.1, .6, .75), (.70, .20, .55), .42, 'R', polo=(1.0, -.3, -.6), pulgar=.1), **hacha((-1.060, 1.520, .120), (-.62, .72, .10), (-.70, -.60, .20), ug=.15, d=(-.20, .10, .95), polo=(1.0, -.3, -.6)), pieD=pie(.200, 0, .260, 0, 16), pieI=pie(-.200, 0, -.160, 0, -34), cola=(56, 0, 0), respira=1.5)
    dn = con(h, cadera=(0, -.24, .06), torso=(22, 0, 0), cabeza=(2, 0, 0), boca=26, melena=1.0); vu = GU(capucha=.42, cabeza=(18, 0, 0), torso=(26, -6, 0), cadera=(0, -.22, 0), melena=.6, boca=8)
    def suma(p, t):
        vive(T_FUR)(p, t); susto(p, t, .40, 2.25); remece(p, t, G_FUR, 1.2); q = tramo(t, G_FUR, 1.92, .05, .25); mas(p, cabeza=(1.6*math.sin(83*t)*q, 3.0*math.sin(61*t)*q, 0), cadera=(.006*math.sin(97*t)*q, 0, 0), boca=4*math.sin(48*t)*q)
    return claves([(0, G0()), (.30, a), (.48, a), (.62, t1), (G_FUR, h), (1.75, h), (2.02, dn), (2.30, vu), (2.46, con(vu, capucha=1, cabeza=(8, 0, 0))), (T_FUR, G0())], suma=suma, atraso=dict(capucha=0, manoD=.0, cabeza=.01))
def brasas(t, t0, t1, W, pos, e=1.0):
    k = tramo(t, t0, t1, .10, .25)
    if k < .01: return {}
    E = E_['e']; return {f'Brasa{l}': (pos['Cabeza'] + W['Cabeza'] @ (E.P[f'Brasa{l}'] - E.P['Cabeza']), W['Cabeza'], e*k*(1 + .16*math.sin(37*t + (l == 'D')) + .10*math.sin(61*t))) for l in 'DI'}
def auras(t, t0, t1, n=6, r=1.0, h=1.0):
    d = {}
    for i in range(n):
        T = .80; u = ((t - t0)/T + i/n) % 1.0; k = tramo(t, t0, t1, .12, .25)
        if k > .02: d[f'Aura{i}'] = (V(0, .05 + 1.5*u*h, 0), ry(-6.5*t + i*2.1), V(r*(1.9 - .5*u), 1.1*h, r*(1.9 - .5*u))*k*nace(u, .2, .4))
    return d
def fx_furia(t, W, pos):
    c = V(0, .03, 0); return junta(brasas(t, .62, 2.36, W, pos, 1.25), auras(t, G_FUR, 2.10), estallido(t, G_FUR, pos['Cabeza'] + W['Cabeza'] @ V(0, .10, .20), 1.6, .26, .2, nom='ChoqueV') if t < 1.2 else {}, aro_(t, G_FUR, c, 3.0, .55, .4), aro_(t, G_FUR + .03, c, 2.6, .75, .4, 'OndaP'), grieta(t, G_FUR, c - V(0, .015, 0), 1.45, 1.3), aullo(t, (G_FUR, G_FUR + .14, G_FUR + .28, G_FUR + .46, G_FUR + .64), W, pos, .95, .55), polvo(t, G_FUR, c + V(0, .04, 0), 11, 2.0, .7, abre=1.1), copos(t, G_FUR, V(0, 1.2, 0), 14, 1.2, 8, 2.6, 0, .6), esquirlas(t, G_FUR, V(0, .2, .1), (0, 3.0, 0), 14, 0, .55, 2.8), aro_(t, 1.30, c, 2.4, .5, .4, 'OndaP') if t > 1.52 else {})


# ------------------------------------------------------------------------------ el soplido
T_SOP = 10.20; SOPLOS = ((1.15, 1.70), (2.85, 3.48), (5.35, 6.42)); G_SOP = 6.15; FFF, LOBITO = 8.06, 8.86
DICE = ((.44, (('o', .11, 9), ('la', .12, 24), ('re', .27, 17))), (1.84, (('i', .10, 5), ('o', .11, 9), ('la', .12, 24), ('re', .27, 17))), (3.48, (('i', .10, 5), ('bo', .14, 10), ('lar', .17, 24), ('te', .09, 14), ('a', .10, 20), ('re', .30, 17))))      # «¡soplaré… y soplaré… y volar te haré!»: cuándo empieza cada frase, y cada sílaba con lo que dura y cuánto abre la boca
AP_ = lambda: hacha((-.300, 1.835, .620), (-.03, -1, .03), (-.85, 0, .55), ug=-.60, uq=-.60, u2=-.72, d=(.55, -.15, .80), d2=(-.70, -.10, .70), polo=(.45, -1.0, -.2), polo2=(.45, -1.0, -.2))
def boca_dice(t):
    """Cuánto abre la boca para decirlo."""
    b = 0.0
    for t0, L in DICE:
        for _, d, a in L:
            u = (t - t0)/d
            if 0 < u < 1: b = max(b, a*math.sin(math.pi*u**.7)**.7)
            t0 += d
    return b
def _soplare():
    """«¡Soplaré… y soplaré… y VOLAR TE HARÉ!»: tres soplidos, cada uno más largo. El suelo avisa hasta dónde llega el que viene, los dos primeros empujan y
    el tercero sale con cabeza de lobo y manda a volar al que alcance. Queda sin aire un buen rato (es el momento de pegarle), y Merienda manda su
    propio soplidito."""
    AX = hacha(**HA_IDLE); LD = lambda x, y, z, d=(.15, .25, .95), a=(-.75, .60, .10), c=.18, pu=.1: mano((x, y, z), a, d, c, 'R', polo=(1.0, -.6, -.3), pulgar=pu); LI_ = lambda x, y, z, d=(-.15, .25, .95), a=(.75, .60, .10), c=.18: mano((x, y, z), a, d, c, 'R', polo=(1.0, -.6, -.3), pulgar=.1); PL = pie(.140, 0, .180, 0, 14); PI = pie(-.140, 0, -.140, 0, -24)
    r = GU(cadera=(-.01, -.05, -.03), giro=(3, -4, 0), torso=(5, 0, 0), cabeza=(-6, 2, 0), labio=(1, 1), boca=0, melena=.30, parpadoD=.40, parpadoI=.40, cenoD=14, cenoI=14, manoD=LD(.820, 1.240, .420, (-.1, -.6, .8)), pieD=PL, pieI=PI, **AX); q = con(r, hacL=HL, manoI=FR(-.74, 1.34, .46)); te = con(q, cadera=(0, -.08, .05), giro=(5, -10, 0), torso=(11, -12, 0), cabeza=(2, 2, -3), asoma=(.06, 0), manoD=LD(.160, 1.400, 1.200, (-.16, .10, 1), (-.10, 1, .05), .62, .75), parpadoD=.28, parpadoI=.40, cejaD=.12, cejaI=.04)
    i1 = con(q, cadera=(0, -.02, -.10), giro=(-1, -4, 0), torso=(-10, 0, 0), cabeza=(-16, 0, 0), boca=13, labio=(0, 0), panza=1.0, respira=2.2, cenoD=2, cenoI=2, cejaD=.12, cejaI=.12, hombroD=(12, 0), hombroI=(12, 0), manoD=palma('D', (.300, 1.380, .560), (-.80, .15, .20), (-.2, -.05, -1), .12, polo=(1.0, -.6, -.3)), manoI=LI_(-.86, 1.36, .32, (-.35, -.4, .8)))
    s1 = con(q, cadera=(0, -.17, .10), giro=(11, -4, 0), torso=(25, 0, 0), cabeza=(0, 0, 0), asoma=(.08, 0), boca=17, labio=(.15, .15), panza=0, respira=-.4, melena=.55, parpadoD=.50, parpadoI=.50, cenoD=12, cenoI=12, pieD=pie(.140, 0, .420, 0, 10), manoD=LD(.560, 1.760, 1.080, (-.05, .75, .60), (-.95, .10, .2), .22), manoI=LI_(-.98, 1.24, -.10, (-.45, -.6, -.3)), cola=(30, 0, 0), orejaD=(-20, 0, 0), orejaI=(-20, 0, 0)); i2 = con(i1, cadera=(0, .01, -.13), torso=(-14, 0, 0), cabeza=(-20, 0, 0), boca=17, panza=1.7, respira=2.8, hombroD=(16, 0), hombroI=(16, 0), manoI=palma('I', (-.300, 1.380, .560), (.80, .15, .20), (.2, -.05, -1), .12, polo=(1.0, -.6, -.3)))
    s2 = con(s1, cadera=(0, -.22, .16), torso=(29, 0, 0), boca=21, melena=.8, manoI=LI_(-.560, 1.760, 1.080, (.05, .75, .60), (.95, .10, .2), .22), pieD=pie(.140, 0, .520, 0, 8), pieI=pie(-.140, 0, -.200, 18, -30), orejaD=(-26, 0, 0), orejaI=(-26, 0, 0), cola=(36, 0, 0)); i3 = con(i2, cadera=(0, .075, -.15), giro=(-4, -4, 0), torso=(-19, 0, 0), cabeza=(-30, 0, 0), boca=24, panza=2.7, respira=3.6, parpadoD=.95, parpadoI=.95, melena=.3, hombroD=(22, 0), hombroI=(22, 0), manoD=LD(1.040, 1.740, .160, (.65, .55, .30), (-.4, .75, .4), .05), manoI=LI_(-1.040, 1.740, .160, (-.65, .55, .30), (.4, .75, .4), .05), pieD=pie(.140, 0, .180, 26, 14), pieI=pie(-.140, 0, -.140, 26, -24), capucha=0, orejaD=(8, 0, 0), orejaI=(8, 0, 0))
    m2 = con(te, cadera=(0, -.06, .02), torso=(8, -4, 0), cabeza=(0, 6, 5), manoD=LD(.620, 1.560, 1.000, (.05, .55, .85), (-.60, .75, .10), .10), parpadoD=.45, parpadoI=.25, cejaD=.02, cejaI=.14); v1 = con(q, cadera=(0, -.09, .02), giro=(4, -8, 0), torso=(10, -8, 0), cabeza=(2, 4, 0), asoma=(.04, 0), manoD=palma('D', (.420, 1.400, 1.060), (-.10, .15, 1), (0, -1, .15), .04, polo=(1.0, -.6, -.2)), parpadoD=.20, parpadoI=.20, cejaD=.10, cejaI=.10); v2 = con(v1, cadera=(0, -.01, -.03), torso=(-2, 4, 0), cabeza=(-13, 12, 0), manoD=palma('D', (.900, 2.480, .760), (.40, .80, .35), (.45, -.55, .55), .02, polo=(1.0, -.5, -.3)))          # «y volar te haré»: la mano despega
    s3 = con(s2, cadera=(0, -.30, .30), giro=(15, -2, 0), torso=(33, 0, 0), cabeza=(-4, 0, 0), asoma=(.18, .02), boca=40, labio=(1, 1), panza=-.2, melena=1.25, capucha=0, cenoD=22, cenoI=22, parpadoD=.42, parpadoI=.42, pieD=pie(.160, 0, .760, 0, 6), pieI=pie(-.160, 0, -.320, 46, -38), manoD=LD(1.060, 1.360, -.060, (.55, -.35, -.55), (-.1, .6, -.7), .10), manoI=LI_(-1.060, 1.360, -.060, (-.55, -.35, -.55), (.1, .6, -.7), .10), cola=(52, 0, 0), orejaD=(-38, 0, 0), orejaI=(-38, 0, 0), lengua=(.7, 0)); en = con(s3, boca=12, cabeza=(8, 0, 0), torso=(36, 0, 0), panza=-.7, melena=.4, manoD=LD(.760, .980, .560, (0, -1, .1)), manoI=LI_(-.760, .980, .560, (0, -1, .1)), parpadoD=.8, parpadoI=.8, orejaD=(20, 20, 0), orejaI=(20, 20, 0), cola=(-6, 0, 0))
    ca = con(P0(), cadera=(-.02, -.14, .02), torso=(18, 0, 0), cabeza=(14, 0, 0), capucha=0, boca=14, lengua=(.9, .5), parpadoD=.6, parpadoI=.6, hacL=HL); c2 = con(ca, hacL=(0, *HL[1:])); ex = con(B0(capucha=0, **AP_()), cadera=(-.05, -.20, .06), giro=(11, -4, 0), torso=(23, -4, 0), cabeza=(8, -10, 6), boca=16, lengua=(1.0, .85), panza=-.5, parpadoD=.46, parpadoI=.46, cenoD=-14, cenoI=-14, cejaD=.12, cejaI=.12, orejaD=(24, 26, 0), orejaI=(20, 24, 0), pieD=pie(.120, 0, .04, 0, 22), pieI=pie(-.060, 0, -.12, 12, -12), cola=(-8, 0, 0)); oye = con(ex, cabeza=(4, -40, 4), boca=8, lengua=(.5, .4), parpadoD=.20, parpadoI=.20, orejaI=(-10, 0, 0)); mira = con(ex, cabeza=(-2, 4, 0), torso=(18, 0, 0), boca=5, lengua=(0, 0), parpadoD=.06, parpadoI=.06, cejaD=.20, cejaI=.20, orejaD=(-10, 0, 0), orejaI=(-10, 0, 0)); plop = con(mira, cabeza=(-4, 4, 0), boca=20, parpadoD=-.08, parpadoI=-.08, cejaD=.26, cejaI=.26, orejaD=(-26, 14, 0), orejaI=(-26, 14, 0)); e2 = con(ex, cabeza=(-2, -42, 0), boca=0, lengua=(0, 0), parpadoD=.40, parpadoI=.40, cejaD=.02, cejaI=.14, cenoD=6, cenoI=2, labio=(.3, .3), capucha=1, torso=(18, -4, 0)); vu = GU(torso=(14, -4, 0), cadera=(0, -.12, 0), cabeza=(0, 0, 0), melena=.2, **hacha((-.880, 1.460, .300), (-.35, -.80, -.30), (-.80, .1, .4), ug=.10, d=(-.2, .1, .95), polo=(1.0, -.2, -.5)))
    def suma(p, t):
        vive(T_SOP, v=2)(p, t); susto(p, t, 5.06, 6.60); c0, c1 = SOPLOS[2]; p['boca'][0] += boca_dice(t)
        for (a, b), g in zip(SOPLOS, (1.0, 1.4, 2.4)): k = tramo(t, a, b, .05, .12); mas(p, cabeza=(0, .8*g*math.sin(57*t)*k, 0), torso=(.5*g*math.sin(71*t)*k, 0, 0), boca=1.5*g*math.sin(49*t)*k)
        k = tramo(t, 4.25, c0 - .13, .5, .04); p['cadera'][0] += .012*math.sin(88*t)*k; p['panza'][0] += .10*math.sin(60*t)*k; k = tramo(t, 6.86, FFF, .1, .1); mas(p, respira=1.6*math.sin(TAU*2.6*t)*k, boca=5*math.sin(TAU*2.6*t)*k, torso=(2.0*math.sin(TAU*2.6*t)*k, 0, 0)); k = campana(t, FFF - .10, .16); p['ovC'][0] -= 14*k; p['ovH'][0] = tramo(t, FFF - .02, FFF + .22, .03, .05); p['ovG'][0] = max(p['ovG'][0], float(LOBITO < t < T_SOP - .15)); p['veleta'][0] += 720*ps(t, 1.15, 2.0) + 1080*ps(t, 2.85, 4.0) + 2160*ps(t, c0, 7.9)
        if FFF - .25 < t < FFF + .35: p['ovC'][1] = -10
    return claves([(0, G0()), (.28, r), (.36, q), (.50, te), (.82, con(te, asoma=(.09, 0), cabeza=(4, 2, -3))), (1.02, i1), (1.10, i1), (SOPLOS[0][0] + .06, s1), (SOPLOS[0][1], s1), (1.96, m2), (2.34, con(m2, manoD=LD(.700, 1.660, .960, (.05, .75, .70), (-.60, .60, .10), .10))), (2.56, i2), (2.76, i2), (SOPLOS[1][0] + .06, s2), (SOPLOS[1][1], s2), (3.70, v1), (3.82, v1), (4.08, v2), (4.26, v2), (4.56, i2), (5.06, i3), (5.26, con(i3, panza=3.0, cabeza=(-32, 0, 0))), (SOPLOS[2][0] + .07, s3), (6.36, s3), (6.54, en), (6.74, ca), (6.82, c2), (7.12, ex), (7.92, con(ex, cabeza=(10, -8, 6))), (8.14, oye), (8.28, oye), (8.48, mira), (LOBITO - .03, mira), (LOBITO + .05, plop), (9.42, plop), (9.58, e2), (9.78, e2), (10.02, vu), (T_SOP, G0())], suma=suma, atraso=dict(capucha=0, hacL=0, manoI=0, manoD=0, cabeza=.01))
def rafaga(t, t0, t1, W, pos, largo, ancho, dire, e0=.10, aros=.8):
    """El soplido grande: un abanico de rayas finas que giran para los dos lados. Deja ver al que está adentro."""
    if not t0 < t < t1 + .22: return {}
    f = uni(np.array(dire, float)); c = boca_(W, pos, .84, -.14); k = suave((t - t0)/e0)*(1 - suave((t - t1)/.22)); d = {}; R0 = lleva(Z_, f)
    for i in range(3): L = largo*(.30 + .70*suave((t - t0)/(e0*2.4)))*(1 + .05*math.sin(23*t + 2*i)); d[f'Rafaga{i}'] = (c - f*.05, R0 @ rz((13, -17, 9)[i]*(t - t0) + 1.7*i), V(ancho*(1 + .04*math.sin(31*t + i)), ancho*(1 + .04*math.cos(27*t + i)), L)*max(.002, k))
    if aros:
        for i in range(5): u = ((t - t0)*2.2 + i/5) % 1.0; d[f'Aro{i}'] = (c + f*largo*u, R0 @ rz(12*t + i*1.3), V(1, 1, .7)*(.10 + .80*u**.85)*ancho*k*aros*(1 if u < .75 else suave((1 - u)/.25)))
    return d
def aspira(t, t0, t1, W, pos, largo=2.6, ancho=1.0, n=14, sem=8):
    """El aire que se traga: aros que se achican hacia la boca y copos que van para adentro."""
    k = tramo(t, t0, t1, .18, .10)
    if k < .02: return {}
    f = uni(W['Cabeza'] @ V(0, -.05, 1)); b = boca_(W, pos, .72, -.14); R0 = lleva(Z_, f); az = random.Random(sem); d = {}
    for i in range(5): u = ((t - t0)*1.5 + i/5) % 1.0; d[f'Aro{i}'] = (b + f*largo*(1 - u)**1.4, R0 @ rz(-9*t + i*1.3), V(1, 1, 1)*(.12 + 1.5*(1 - u)**1.2)*ancho*k*suave(u*5)*(1 if u < .85 else suave((1 - u)/.15)))
    for i in range(n): T, h, a, r, z = az.uniform(.45, .75), az.random(), az.uniform(0, TAU), az.uniform(.4, 1.2)*ancho, az.uniform(.6, 1.0)*largo; u = ((t - t0)/T + h) % 1.0; q = (1 - u**2.0); d[f'Copo{i % 14}'] = (b + R0 @ V(math.cos(a + 3*u)*r*q, math.sin(a + 3*u)*r*q, z*q), ry(6*u + a) @ rx(4*u), k*1.2*suave(u*5)*(1 if u < .9 else (1 - u)/.1))
    return d
def vuelan(t, t0, nom, n, x0, v, dura=1.1, abre=1.0, e=1.0, sem=2, g=2.2):
    """Los pedazos de la casa que se lleva el viento."""
    az = random.Random(sem); d = {}
    for i in range(n):
        dl = az.uniform(0, .14); u = t - t0 - dl; w = np.asarray(v, float)*az.uniform(.7, 1.25) + V(az.uniform(-1, 1), az.uniform(-.3, 1.0), az.uniform(-.4, .4))*abre; o = V(az.uniform(-.28, .28), az.uniform(-.2, .2), az.uniform(-.1, .1)); r1, r2 = az.uniform(4, 11), az.uniform(3, 9)
        if 0 < u < dura: x = np.asarray(x0, float) + o + w*u - V(0, .5*g*u*u, 0); x[1] = max(.08, x[1]); d[f'{nom}{i}'] = (x, rx(r1*u + i) @ ry(r2*u), e*az.uniform(.85, 1.2)*nace(u/dura, .06, .30))
    return d
def fx_soplare(t, W, pos):
    d = {}; f3 = V(0, -.10, 1); (a0, a1), (b0, b1), (c0, c1) = SOPLOS; (_, L1), (_, L2), (_, L3) = TRAMOS
    for i in range(3):                                            # el suelo avisa hasta dónde llega el soplido que viene
        for j, (ta, tb) in enumerate(((.46, a0), (1.90, b0), (3.56, c0))):
            if i <= j: k = suave((t - ta - .10*i)/.24)*(1 - suave((t - tb - .04 - .05*i)/.16)); d.update({f'MarcaV{i}': (V(0, .02, 0), I3, V(k, 1, k)*(1 + (.018*math.sin(15*t) if i == j else 0)))} if k > .02 else {})
    d.update(aspira(t, .84, 1.12, W, pos, 2.0, .7, 8)); d.update(aspira(t, 2.36, 2.80, W, pos, 2.6, .95, 12)); d.update(aspira(t, 4.28, 5.30, W, pos, 3.6, 1.35, 14))
    a, b = c0 + .06, G_SOP; u = (t - a)/(b - a); w = min(1, max(0, u)); q = 1 - (1 - w)**1.7; zc = mz(1.45, 4.55, q)
    if t > 1.1: d.update(rafaga(t, a0, a1, W, pos, L1 + .2, 1.7, f3)) if t < 2.2 else d.update(rafaga(t, b0, b1, W, pos, L2 + .2, 2.5, f3)) if t < 4.2 else d.update(rafaga(t, c0, c1, W, pos, max(.6, zc - .75), .72*max(.6, zc - .75), f3, aros=0)) if t > c0 - .05 else None      # el tercero empuja a la cabeza de lobo, que va adelante
    d.update(vuelan(t, a0 + .05, 'Trozo', 5, V(0, .9, 1.7), (0, .1, 4.2), .9, 1.1, .42)); d.update(vuelan(t, b0 + .05, 'Trozo', 8, V(0, .9, 1.8), (0, .3, 5.2), 1.0, 1.7, .50, 5)); d.update(vuelan(t, c0 + .06, 'Trozo', 14, V(0, 1.0, 1.8), (0, .7, 6.4), 1.1, 2.4, .75, 7, 3.0))
    for a, x, n, e, bs in ((a0 + .06, 2.0, 4, 1.4, 0), (a0 + .24, 2.8, 4, 1.6, 4), (b0 + .06, 2.4, 5, 1.8, 0), (b0 + .30, 3.8, 5, 2.1, 5), (c0 + .05, 2.2, 4, 2.2, 0), (c0 + .32, 3.6, 4, 2.6, 4), (G_SOP, 4.9, 4, 3.2, 8)): d.update(polvo(t, a, V(0, .08, x), n, e, .62, bs, abre=.9))
    if t > c0 - .05: d.update(copos(t, c0 + .05, V(0, 1.3, 2.6), 14, 1.5, 6, 2.8, 0, .5)); d.update(aro_(t, c0 + .04, V(0, .03, .3), 3.0, .55, .5, 'OndaP')) if t < c0 + .62 else d.update(aro_(t, G_SOP, V(0, .03, 4.9), 3.2, .55, .5, 'OndaP')); d.update(aro_(t, G_SOP, V(0, .03, 4.9), 3.8, .50, .5)); d.update(estallido(t, G_SOP, V(0, 1.35, 5.0), 2.2, .28, .2, nom='ChoqueV')); d.update(esquirlas(t, G_SOP, V(0, 1.2, 5.0), (0, 1.6, 1.6), 14, 0, .6, 4.2)); d.update(grieta(t, G_SOP, V(0, .015, 4.9), 1.7, 1.2))
    if 0 < u < 1.26:                                              # la cabeza de lobo: sale de la boca, crece y se cierra de un mordisco
        x = V(0, mz(1.75, 1.46, q) + .05*math.sin(20*t), zc); k = mz(.45, 3.0, q)*(1 if u < 1.07 else 1 - suave((u - 1.07)/.19))*suave(u*9); ab = mz(8, 46, suave(u/.55)) if u < .87 else 46*(1 - suave((u - .87)/.13)); sb = 14*suave(u/.6) if u < .87 else 14*(1 - suave((u - .87)/.13)); R_ = rz(.05*math.sin(13*t)) @ rx(-.02 - math.radians(sb)); d['CabezaV'] = (x, R_, max(.004, k)); d['QuijadaV'] = (x + R_ @ V(0, -.12, .02)*k, R_ @ rx(math.radians(ab)), max(.004, k))
        for i in range(5): v = (t*2.6 + i/5) % 1.0; d[f'Aro{i}'] = (x + V(0, 0, (-.30 - 1.0*v)*k), rz(9*t + 1.3*i), V(1, 1, .7)*(.95 - .35*v)*k*.8*suave(v*5)*(1 if v < .7 else (1 - v)/.3))           # la melena que se lleva el viento
    c_ = pos['OvCabeza'] + W['OvCabeza'] @ (E_['R'].oveja.OV['M'] @ V(0, .05, .10)); u = (t - FFF)/.42                    # Merienda sopla: a ella le sale un lobito
    if 0 < u < 1: dr = uni(W['OvCabeza'] @ (E_['R'].oveja.OV['M'] @ V(0, .1, 1))); d.update({f'Polvo{9 + i}': (c_ + dr*(.05 + (.35 + .10*i)*u) + V(0, .06*u, 0), ry(4*u + i), .26*nace(u, .15, .5)) for i in range(3)}); d['Aro0'] = (c_ + dr*(.10 + .30*u), lleva(Z_, dr), .30*nace(u, .2, .5))
    u = (t - FFF - .03)/(LOBITO - FFF - .03)
    if 0 < u < 1:
        p0 = fijo('lobito', t, FFF + .04, c_); f = lambda w: mz(p0, V(0, .92, 7.05), w) + V(0, .30*abs(math.sin(3*math.pi*w)), 0); x = f(u); v = uni(f(min(1, u + .02)) - f(max(0, u - .02))); R_ = lleva(Z_, uni(v*V(1, .6, 1))); k = (.13 + .72*u)*suave(u/.10); d.update({f'Soplo{i}': (x - R_ @ Z_*.55*k, R_ @ ry(math.pi) @ rz(9*t + i), V(.80, .80, 2.6 - .5*i)*k) for i in (0, 2)}); d['Manada0'] = (x, R_, k); d['ManadaQ0'] = (x + R_ @ V(0, -.0744, .0124)*k, R_ @ rx(math.radians(14 + 14*math.sin(30*t))), k)
        for i in range(3): w = u - .05 - .05*i; d[f'Copo{i}'] = (f(max(0, w)) + V(.04*(-1)**i, -.03, 0), ry(5*t + i), .5*suave(w*8)*(1 - .2*i)) if w > 0 else (x, I3, .002)
    d.update(brillo(t, LOBITO, V(0, .92, 7.15), 0, 1.3, .3)); d.update(copos(t, LOBITO, V(0, .9, 7.1), 6, .8, 5, .5, 3, .15, .8))
    return d

# ------------------------------------------------------------------------------ cuando le pegan
T_IMP = .60
def _impacto(): h = GU(torso=(5, -10, 7), giro=(6, -28, 3), cadera=(-.03, -.15, -.17), cabeza=(8, -16, -12), boca=16, parpadoD=.95, parpadoI=.85, melena=.55, orejaD=(-34, 14, 0), orejaI=(-34, 14, 0), labio=(.9, .6), manoD=mano((.660, 1.560, .620), (-.7, .6, .3), (-.20, .55, .75), .15, 'R', polo=(1.0, -.6, -.2))); return claves([(0, G0()), (.07, h), (.16, con(h, cadera=(-.03, -.17, -.19))), (.34, mezcla(h, G0(), .7)), (T_IMP, G0())], ritmo=.3, suma=lambda p, t: (vive(T_IMP)(p, t), mas(p, ovC=(-10*campana(t, .12, .14), 0, 0))))
def fx_impacto(t, W, pos): c = V(.05, 1.45, .95); return junta(estallido(t, .02, c, .80, .20), esquirlas(t, .02, c, (0, .7, .6), 9, 0, .40, 2.2), copos(t, .03, c, 4, .54, 6, .8, 0, .4), {f'Paja{i}': (V(.60, 1.85, .05) + V(.5 + .3*i, 1.6 - .3*i, .3*i)*u - V(0, 3.4*u*u, 0), rx(8*u + i) @ ry(5*u), .62*nace(u/.5, .1, .4)) for i in range(3) for u in (t - .03,) if 0 < u < .5})
T_FUE = 1.90
def _fuerte():
    """Lo tiran para atrás: trastabilla, se le cierra la capucha sobre los ojos, se la acomoda y vuelve."""
    BX = hacha((-.960, 1.260, -.080), (-.75, -.55, -.35), (-.60, .10, .75), ug=.18, d=(-.35, -.30, .85), polo=(1.0, .10, -.70)); a = GU(raiz=(0, .05, -.16), torso=(-14, 6, 0), giro=(-6, -14, 0), cadera=(0, -.06, -.12), cabeza=(-22, -8, 0), boca=30, melena=.8, parpadoD=-.1, parpadoI=-.1, ojo=1.05, cejaD=.2, cejaI=.2, orejaD=(-30, 10, 0), orejaI=(-30, 10, 0), manoD=mano((1.020, 1.820, .460), (-.1, .5, .85), (.45, .65, .55), .05, 'R', polo=(1.0, -.4, -.5), pulgar=.05), **BX, pieD=pie(.120, .10, .40, 0, 8, -26, -10, 1)); b = con(a, raiz=(0, 0, -.52), giro=(-2, -20, -6), torso=(4, -4, -6), cadera=(-.05, -.24, -.10), cabeza=(4, 6, -10), pieD=pie(.140, 0, .26, 0, 10), pieI=pie(-.200, 0, -.34, 0, -38), boca=16); c = con(b, raiz=(0, 0, -.60), giro=(8, -14, 5), torso=(20, -4, 6), cadera=(.05, -.22, -.02), cabeza=(20, 0, 10), parpadoD=.9, parpadoI=.9, boca=8, manoD=mano((.940, 1.180, .420), (-.3, .3, .9), (.30, -.80, .45), .2, 'R', polo=(1.0, -.4, -.5)))
    s = lambda y: con(c, giro=(6, -14, 0), torso=(16, -4, 0), cadera=(0, -.16, 0), cabeza=(8, 28*y, -8*y), boca=4, melena=.5, parpadoD=.95, parpadoI=.95); g = GU(raiz=(0, 0, -.60), boca=20, labio=(1, 1), melena=.6, cadera=(0, -.24, 0)); j = con(g, raiz=(0, .10, -.28), pieD=pie(.120, .12, .33, 0, 8, 10, 0), pieI=pie(-.140, .08, -.300, 0, -40, 20))
    def suma(p, t): vive(T_FUE)(p, t); susto(p, t, .06, .95)
    return claves([(0, G0()), (.09, a), (.28, b), (.50, c), (.74, s(1)), (.86, s(-1)), (.98, s(.8)), (1.08, s(-.5)), (1.26, g), (1.42, g), (1.56, j), (1.68, GU(cadera=(-.02, -.25, 0), torso=(24, -6, 0))), (T_FUE, G0())], suma=suma, atraso=dict(raiz=0, cadera=0))
def fx_fuerte(t, W, pos): c = V(.05, 1.5, .85); return junta(estallido(t, .02, c, 1.45, .26, .2, nom='ChoqueV'), esquirlas(t, .02, c, (0, .8, .8), 12, 0, .5, 3.0), aro_p(t, .02, c, 1.5, .34, 1), polvo(t, .27, V(-.1, .06, -.6), 7, 1.6, .55, abre=.8) if t < 1.4 else polvo(t, 1.68, V(0, .06, .1), 6, 1.2, .5, abre=.7), {f'Paja{i}': (V(.60, 1.9, -.1) + V(.3 + .35*(i % 3), 2.2 - .25*i, -.5 + .3*i)*u - V(0, 3.4*u*u, 0), rx(8*u + i) @ ry(5*u), .8*nace(u/.75, .1, .4)) for i in range(6) for u in (t - .03,) if 0 < u < .75}, copos(t, .76, V(0, 2.4, -.2), 9, 1.0, 6, 1.0, 0, .2) if t > .7 else {})
T_ATU = 2.40
def p_aturdido(t):
    """Mareado: colgado del hacha, la lengua afuera, y los tres chanchitos muertos de la risa dando vueltas."""
    a = TAU*t/T_ATU; s, c = math.sin(a), math.cos(a); p = con(B0(**AP_()), cadera=(-.05 + .05*s, -.22 + .02*math.cos(2*a), .06 + .02*c), giro=(9 + 3*c, -4, 5*s), torso=(20 + 4*c, -4, 6*math.sin(a - .5)), cabeza=(16 + 6*math.cos(a - .6), -4, 14*math.sin(a - .8)), parpadoD=.66, parpadoI=.40, cenoD=-8, cenoI=-8, boca=12 + 4*s, lengua=(.95, .8), orejaD=(20 + 8*s, 26, 0), orejaI=(20 - 8*s, 22, 0), mirada=(6*c, 5*s), pieD=pie(.120, 0, .04, 0, 22), pieI=pie(-.060, 0, -.12, 12, -12), cola=(-8, 4*s, 0), veleta=gira(t, T_ATU, 1, 30, 10)); merienda(p, t, T_ATU, mira=.6, contenta=1.0); return p
def chanchos(t, W, pos, k=1.0, w=2.0, T=T_ATU):
    c = en_cab(W, pos, 0, .74, .02); g = lambda i: TAU*(w*t/T + i/5); return {f'Vuelta{i}': (c + V(math.cos(g(i))*.78, .07*math.sin(TAU*3*t/T + i*2) + (.05*abs(math.sin(TAU*4*t/T + i)) if i % 2 == 0 else 0), math.sin(g(i))*.78), ry(-g(i) + (math.pi*.5 if i % 2 == 0 else 0)) @ rz(.25*math.sin(TAU*4*t/T + i)), k*(1.35 if i % 2 == 0 else 1.15)) for i in range(5)}
def fx_aturdido(t, W, pos): return chanchos(t, W, pos)

T_VIC = 5.20
def _victoria():
    """Ganó: aúlla con toda el alma… y no aúlla solo. Se miran. Él tose, se arregla la capucha, y sonríe para el otro lado."""
    a = B0(cabeza=(8, 0, 0), torso=(8, 0, 0), cadera=(0, -.06, 0), respira=2.2, parpadoD=.7, parpadoI=.7); h = B0(cabeza=(-46, 0, 0), torso=(-13, 0, 0), cadera=(0, .02, .03), boca=25, melena=.7, parpadoD=.95, parpadoI=.95, cenoD=-10, cenoI=-10, orejaD=(-40, 4, 0), orejaI=(-40, 4, 0), cola=(20, 0, 0), manoD=mano((1.020, 1.420, .200), (0, .4, .9), (.55, .10, .60), .10, 'R', polo=(1.0, -.3, -.6), pulgar=.05)); o = con(h, cabeza=(-36, -16, 0), boca=16, parpadoI=.20, parpadoD=.5, cejaI=.22); m_ = B0(cabeza=(4, -48, -4), torso=(4, -8, 0), mirada=(-4, 0), boca=5, cejaD=.18, cejaI=.18, parpadoD=.05, parpadoI=.05, cenoD=-10, cenoI=-10); so = con(m_, boca=0, parpadoD=.55, parpadoI=.55, labio=(.3, .3), cabeza=(6, -48, -10)); to = lambda b, c: B0(cabeza=(c, 14, 0), torso=(4 + c*.4, 0, 0), boca=b, parpadoD=.9, parpadoI=.9, manoD=mano((.180, 1.960, 1.130), (-.75, .60, .05), (-.55, .25, -.45), 1.0, 'R', polo=(1.0, -.7, .1), pulgar=.8)); fi = B0(cabeza=(-6, 34, 0), torso=(-2, 6, 0), parpadoD=.60, parpadoI=.60, labio=(.7, .2), cejaD=.12, cejaI=.12, mirada=(4, 0))
    def suma(p, t):
        merienda(p, t, T_VIC, mira=tramo(t, 2.62, 4.0, .15, .3)); k = tramo(t, 1.05, 2.52, .08, .10); p['ovC'][0] -= 26*k; p['ovC'][2] += 7*math.sin(9*t)*k; p['ovH'][0] = k; p['ovW'][0] = math.sin(13*t)*tramo(t, 3.0, 4.2, .1, .2); p['ovG'][0] = float(3.05 < t < 4.3); p['veleta'][0] = gira(t, T_VIC, 2); q = tramo(t, .80, 2.05, .05, .2); p['cabeza'][1] += 1.4*math.sin(52*t)*q; p['boca'][0] += 3.5*math.sin(TAU*1.3*t)*q; p['cola'][1] += 22*math.sin(TAU*2.2*t)*tramo(t, 2.9, 4.6, .2, .3)
    return claves([(0, P0()), (.42, a), (.60, a), (.80, h), (1.98, h), (2.22, o), (2.44, o), (2.62, m_), (2.98, m_), (3.12, so), (3.46, so), (3.66, to(6, -4)), (3.76, to(20, 8)), (3.84, to(6, -2)), (3.96, to(18, 8)), (4.06, to(4, 0)), (4.36, fi), (4.72, fi), (T_VIC, P0())], suma=suma)
def fx_victoria(t, W, pos):
    M = E_['R'].oveja.OV['M']; c_ = pos['OvCabeza'] + W['OvCabeza'] @ (M @ V(0, .05, .10)); dr = uni(W['OvCabeza'] @ (M @ V(0, .1, 1))); k = tramo(t, .80, 2.02, .06, .15); f = uni(W['Cabeza'] @ V(0, -.02, 1)); b = boca_(W, pos, .80, -.10); d = {}
    for i in range(3): u = ((t - .82)/.75 + i/3) % 1.0; d.update({f'Aro{i}': (b + f*1.4*u, lleva(Z_, f) @ rz(1.5*u + i), V(1, 1, 1)*(.28 + 1.5*u)*k*(1 if u < .5 else suave((1 - u)/.5)))} if k > .02 and t - .82 > .25*(2 - i) else {})
    q = tramo(t, 1.08, 2.48, .06, .10); [d.update({f'Aro{3 + i}': (c_ + dr*.45*u, lleva(Z_, dr) @ rz(1.5*u + i), (.10 + .45*u)*q*(1 if u < .5 else suave((1 - u)/.5)))}) for i in range(2) for u in (((t - 1.08)/.6 + i/2) % 1.0,) if q > .02]
    return junta(d, corazones(t, 3.10, pos['Ov'] + V(.05, .30, .15), 2, .8), brillo(t, 4.44, boca_(W, pos, .72, -.18), 1, .9, .35))

# ------------------------------------------------------------------------------ el final y el principio del cuento
T_MUE = 6.20; Y_MUE = -.70; Z_MUE = .55; REVIENTA = 1.02; CAE = 3.06; BARRIGA = V(0, 1.12, .62)
P_FIN = [V(.62, .15, 1.45), V(-.55, .15, 1.62), V(.10, .15, 1.95), V(1.12, .15, 1.05), V(-1.05, .15, 1.10)]
def _echado(): 
    BR = lambda sg, y, z, g: mano((sg*1.02, y, z), (0, .3, .9), (sg*.85, -.15, .1), g, 'T', polo=(1, 0, -.4)); return con(None, raiz=(0, Y_MUE, Z_MUE), raiz_g=(-86, 0, 0), mundo=1, giro=(0, 0, 0), torso=(-4, 0, 0), cabeza=(18, 28, 14), suelta=1.0, capucha=0, boca=24, lengua=(1.0, .9), labio=(0, 0), melena=.10, panza=-.55, parpadoD=1, parpadoI=1, cenoD=-8, cenoI=-8, cejaD=.06, cejaI=.06, orejaD=(-20, 30, 0), orejaI=(-20, 24, 0), cola=(-34, 24, 0), tela=(.4, 60), pieD=pie(.14, .10, .16, 0, 30, 20, 10, 1), pieI=pie(-.14, .04, .10, 0, -26, 10, 8, 1), manoD=BR(1, 1.40, .10, .15), manoI=BR(-1, 1.52, .06, .2), hacL=(1, -1.52, .13, .10, -.22, 0, 1, -1, .04, 0))
def _muerte():
    """No era tan duro: se le abre la costura y se le caen todas las piedras. Aguanta lo que puede… y Merienda baja, le pone el gorro de dormir y se le echa encima. Colorín colorado."""
    a = GU(torso=(-8, 8, 0), giro=(-2, -14, 0), cadera=(0, -.08, -.16), cabeza=(-18, 6, 0), boca=28, melena=.8, parpadoD=.02, parpadoI=.02, ojo=1.05, manoD=mano((1.000, 1.700, .440), (-.1, .5, .85), (.45, .55, .65), .05, 'R', polo=(1.0, -.4, -.5), pulgar=.05)); PB = palma('D', (.140, 1.260, .640), (-.88, .10, .12), (0, -.05, -1), .15, polo=(1.0, -.6, -.3)); AX = hacha((-.960, 1.400, .340), (-.10, -1, .04), (-.85, 0, .55), ug=.05, d=(-.10, 0, 1), polo=(1.0, -.30, -.70)); b = GU(torso=(24, 0, 0), giro=(9, -6, 0), cadera=(0, -.18, -.06), cabeza=(26, 4, 0), boca=6, parpadoD=.10, parpadoI=.10, cejaD=.24, cejaI=.24, cenoD=-14, cenoI=-14, melena=.1, panza=.35, manoD=PB, orejaD=(10, 20, 0), orejaI=(10, 20, 0), **AX)
    r = con(b, torso=(10, 0, 0), giro=(2, -4, 0), cadera=(0, -.12, -.10), cabeza=(30, 0, 0), panza=-.3, boca=14, manoD=mano((.860, 1.360, .560), (-.2, .6, .7), (.35, .10, .9), .05, 'R', polo=(1.0, -.5, -.4), pulgar=.05), parpadoD=-.12, parpadoI=-.12, ojo=1.04); ali = con(r, torso=(0, 0, 0), cadera=(0, -.06, -.04), cabeza=(-6, 0, 6), panza=-.55, boca=5, parpadoD=.55, parpadoI=.55, cejaD=.10, cejaI=.10, labio=(.4, .4), manoD=palma('D', (.170, 1.270, .560), (-.88, .10, .12), (0, -.05, -1), .15, polo=(1.0, -.6, -.3))); k = con(ali, torso=(18, 0, -8), giro=(8, 0, -6), cadera=(-.08, -.30, -.02), cabeza=(24, -4, -14), parpadoD=.75, parpadoI=.62, boca=10, orejaD=(24, 26, 0), orejaI=(24, 22, 0), manoD=mano((.880, 1.020, .360), (-.1, .3, .9), (.15, -.95, .2), .3, 'R', polo=(1.0, -.4, -.5)), lengua=(.5, .5)); ti = con(k, torso=(-6, 0, 10), giro=(-4, 0, 5), cadera=(.06, -.14, -.10), cabeza=(-16, 6, 12), parpadoD=.9, parpadoI=.8, manoD=mano((1.020, 1.560, .260), (-.1, .5, .85), (.60, .30, .60), .1, 'R', polo=(1.0, -.4, -.5)), manoI=mano((-1.000, 1.640, .260), (.1, .5, .85), (-.60, .30, .60), .1, 'R', polo=(1.0, -.4, -.5)), hacL=HL_M, capucha=.9)
    LD = _echado(); fa = con(LD, raiz=(0, Y_MUE + .34, Z_MUE*.55), raiz_g=(-46, 0, 0), manoD=mano((.900, 2.320, .340), (0, .3, .9), (.4, .85, .1), .1, 'T', polo=(1, 0, -.4)), manoI=mano((-.900, 2.320, .340), (0, .3, .9), (-.4, .85, .1), .1, 'T', polo=(1, 0, -.4)), pieD=pie(.10, .20, .36, 0, 14, -10, 0, 1), pieI=pie(-.10, .28, .30, 0, -14, -10, 0, 1), boca=26, cabeza=(-6, 0, 0), capucha=.4); ho = con(LD, raiz=(0, Y_MUE + .13, Z_MUE), cabeza=(24, 20, 8), pieD=pie(.14, .34, .10, 0, 30, -20, 0, 1), pieI=pie(-.14, .28, .06, 0, -26, -20, 0, 1)); gg = con(LD, gorroK=1)
    return claves([(0, G0()), (.12, a), (.34, con(a, torso=(-4, 0, 4), cadera=(-.02, -.12, -.20))), (.70, b), (REVIENTA - .06, con(b, panza=.9, cabeza=(28, 2, 0))), (REVIENTA + .08, r), (1.56, r), (1.80, ali), (2.02, ali), (2.34, k), (2.70, ti), (2.88, fa), (CAE, LD), (3.18, ho), (3.32, LD), (4.40, LD), (4.46, gg), (T_MUE, gg)], suma=_muerte_suma, atraso=dict(raiz=0, raiz_g=0, cadera=0, hacL=0, capucha=0, gorroK=0, ovL=0, mundo=0, panza=0))
HL_M = (1, -.960, 1.400, .340, -.10, -1, .04, -.85, 0, .55)
def _camino(t, L):
    """Merienda camina por estos puntos: L = [(segundo, x, y, z, rumbo, salto)]."""
    if t <= L[0][0]: return L[0][1:5]
    for q0, q1 in zip(L[:-1], L[1:]):
        if t < q1[0]: u = (t - q0[0])/(q1[0] - q0[0]); s = suave(u) if q1[5] else u; return tuple(mz(np.array(q0[1:5]), np.array(q1[1:5]), s) + np.array([0, q1[5]*4*u*(1 - u), 0, 0]))
    return L[-1][1:5]
CAMINO = [(3.42, -.98, .34, -.62, 60, 0), (3.72, -1.18, .02, .10, 30, .34), (3.80, -1.18, .02, .10, 200, 0), (4.18, -.98, .02, -.86, 170, 0), (4.30, -.90, .02, -.98, 95, 0), (4.60, -.90, .02, -.98, 95, 0), (4.96, -.03, .925, .20, 60, .30), (5.04, -.03, .925, .20, 30, 0), (5.24, -.03, .925, .20, -12, 0)]
def _muerte_suma(p, t):
    p['mundo'][0] = 1.0; q = p['hacL']; p['veleta'][0] = gira(0, T_MUE) + 26*math.sin(3*t)*math.exp(-.5*t)*(1 - suave((t - 4)/2))
    if t < 2.68: q[0] = suave((t - 2.33)/.05); q[1:] = HL_M[1:]                # la suelta parada y ella cae sola
    else: u = min(1, (t - 2.68)/.52); an = 1.50*u*u; b = max(0, t - 3.20); q[:] = (1, mz(-.96, -1.52, u), mz(1.40, .13, u*u) + .10*abs(math.sin(13*b))*math.exp(-6*b)*(b > 0), mz(.34, .10, u), mz(-.10, -.22, u), -max(.001, math.cos(an)), math.sin(an) + .04, mz(-.85, -1, u), .04*u, .55*(1 - u))
    merienda(p, t, T_MUE); susto(p, t, .06, 3.10); k = suave((t - 3.36)/.10); x, y, z, ru = _camino(t, CAMINO); p['ovL'][:] = (k, x, y, z, ru, 0, 0); an = tramo(t, 3.78, 4.30, .05, .05); p['ovF'][:] = ((t*3.6) % 1.0, 34*an + 30*tramo(t, 4.60, 4.94, .05, .05)); 
    if t > 3.42:
        w = ps(t, 5.22, 5.55); v = tramo(t, 4.30, 4.62, .06, .06); p['ovC'][:] = (mz(-12*v, 26, w), 20*math.sin(5*t)*tramo(t, 3.5, 3.78, .05, .05), 10*w); p['ovT'][1] = -.088*w; p['ovG'][0] = float(t > 5.40); p['ovO'][:] = 12 + 6*math.sin(4*t)*(1 - w); p['ovW'][0] = math.sin(14*t)*tramo(t, 4.45, 5.1, .1, .1); p['post'][:] = 1; p['ov'][0] = 1
def cae_piedra(t, i):
    """Una piedra que sale de la panza, rebota y rueda hasta su lugar."""
    t0 = REVIENTA + .05 + .085*i; u = t - t0
    if u <= 0: return None
    f = P_FIN[i]; T = .46; r = .15
    if u < T: q = u/T; x = mz(BARRIGA, V(mz(0, f[0], .55), r, mz(BARRIGA[2], f[2], .55)), q); x[1] = BARRIGA[1] + (r - BARRIGA[1])*q*q + .22*4*q*(1 - q)*.5
    else: v = u - T; q = 1 - math.exp(-4.5*v); x = V(mz(f[0]*.55, f[0], q), r + .22*abs(math.sin(9*v))*math.exp(-6*v), mz(BARRIGA[2], f[2], .55 + .45*q))
    return x, rx(7*min(u, 1.1) + i) @ rz(3*min(u, 1.1)), 1.1*suave(u*9 + .2)
def fx_muerte(t, W, pos):
    d = junta(estallido(t, .02, V(.05, 1.45, .95), 1.4, .25, .2, nom='ChoqueV'), esquirlas(t, .02, V(.05, 1.45, .95), (0, .8, .7), 10, 0, .5, 2.8), {})
    for i in range(5):
        q = cae_piedra(t, i)
        if q: d[f'Piedra{i}'] = q; L = REVIENTA + .05 + .085*i + .46; d.update(polvo(t, L, V(q[0][0], .05, q[0][2]), 1, 1.3, .45, i, abre=.2) if t < 2.2 else {}); d.update(estallido(t, L, V(P_FIN[i][0]*.55, .12, .62 + (P_FIN[i][2] - .62)*.55), .40, .16, i) if i % 2 == 0 else {})
    d.update(estallido(t, REVIENTA + .02, BARRIGA, .75, .20, .3)); d.update(tocs(t, (REVIENTA + .02,), BARRIGA + V(0, .1, .05), (.2, .5, 1)))
    if t > 2.6: d.update(polvo(t, CAE - .02, V(0, .06, -.35), 11, 2.4, .85, abre=1.2) if t < 4.3 else polvo(t, 4.40, pos['Cabeza'] + V(0, .25, 0), 4, .9, .45, 0, abre=.5)); d.update(aro_(t, CAE, V(0, .03, -.2), 2.6, .55, .5, 'OndaP')); d.update(copos(t, CAE, V(0, .6, -.3), 14, 1.6, 9, 2.0, 0, .7)); d.update(brillo(t, 4.42, pos['Cabeza'] + V(0, .3, .1), 0, 1.0, .35)); d.update(polvo(t, 3.21, V(-1.5, .05, .6), 3, 1.1, .5, 9 - 0, abre=.4) if t < 3.8 else {}); d.update(corazones(t, 5.42, pos['Ov'] + V(0, .24, 0), 1, .75))
    return d
T_DER = 3.6; _MU = {}
def p_derrotado(t):
    """Tendido, con el gorro puesto. Merienda duerme arriba y los dos respiran al mismo tiempo."""
    if 'f' not in _MU: _MU['f'] = _muerte()
    p = _MU['f'](T_MUE); b = .5 - .5*math.cos(TAU*t/T_DER); mas(p, respira=.9*b - .1, panza=.10*b); p['ovL'][2] += .012*b; p['ovC'][0] += 2.5*b; p['ovG'][0] = 1; p['ovW'][0] = 0; p['ovO'][:] = 12; return p
def fx_derrotado(t, W, pos): d = {f'Piedra{i}': cae_piedra(T_MUE, i) for i in range(5)}; c = pos['Ov'] + V(.06, .20, .10); d.update({f'Zeta{i}': (c + V(.10*u + .03*math.sin(6*u), .34*u, .04), rz(-.3*math.sin(5*u)), nace(u, .2, .4)*(.35 + .5*u)) for i in range(2) for u in ((t - .15 - 1.65*i)/1.70,) if 0 < u < 1}); return d

T_APA, G_APA = 4.40, 2.34; B_LI = V(0, .02, -1.42); E_LI = 1.42; ABRE, SALE, SALTO = .50, 1.22, 2.02
def _aparecer():
    """Cae del cielo un libro de cuentos, se abre solo, se le paran los pinitos de cartón… y del dibujo sale él. Todo cuento necesita un lobo."""
    AX = hacha(**HA_IDLE); up = lambda y, **k: B0(**{**dict(raiz=(0, y, B_LI[2]), manoD=mano((.700, 2.300, .500), (-.3, .4, .8), (.15, .75, .6), .3, 'R', polo=(1.0, -.4, -.4)), manoI=mano((-.700, 2.300, .500), (.3, .4, .8), (-.15, .75, .6), .3, 'R', polo=(1.0, -.4, -.4)), tela=(.9, 40), cola=(-30, 0, 0), tamH=.01), **k}); lo = up(-3.10, tam=.02); ca = up(-1.84, cabeza=(-4, 0, 0), parpadoD=.05, parpadoI=.05, cejaD=.12, cejaI=.12); ag = up(-2.02, cabeza=(6, 0, 0), parpadoD=.45, parpadoI=.45, cenoD=14, cenoI=14, labio=(1, 1))
    ju = con(P0(), raiz=(0, .62, -.72), giro=(-6, 0, 0), torso=(-6, 0, 0), cadera=(0, .02, 0), cabeza=(-14, 0, 0), boca=34, labio=(1, 1), melena=.8, tamH=1, **hacha((-.980, 2.300, .200), (-.15, .85, -.30), (-.8, .1, .6), ug=.12, d=(-.1, .3, .95), polo=(1.0, -.1, -.5)), manoD=mano((1.000, 2.080, .300), (-.2, .5, .8), (.50, .65, .40), .1, 'R', polo=(1.0, -.3, -.5), pulgar=.05), pieD=pie(.10, .10, .16, 0, 12, -10, 0, 1), pieI=pie(-.10, .22, .04, 0, -14, 20, 10, 1), cola=(30, 0, 0)); la = B0(cadera=(0, -.30, 0), torso=(26, 0, 0), giro=(12, 0, 0), cabeza=(-6, 0, 0), boca=18, labio=(1, 1), melena=.7, manoD=mano((.960, 1.060, .420), (-.2, .3, .9), (.35, -.55, .75), .1, 'R', polo=(1.0, -.4, -.5)), pieD=pie(.140, 0, .100, 0, 18), pieI=pie(-.140, 0, -.060, 0, -22)); sh = lambda s: B0(cabeza=(6, 26*s, 8*s), torso=(4, -6*s, 0), melena=.5, parpadoD=.9, parpadoI=.9); mo = lambda s: B0(manoD=mano((.250 + s, 1.560, .640), (-.5, .75, .1), (-.80, .30, -.20), .55, 'R', polo=(1.0, -.75, -.1), pulgar=.6), cabeza=(-10, 0, 3 + 20*s), parpadoD=.66, parpadoI=.66, cejaD=.12, cejaI=.12, cenoD=-8, cenoI=-8, labio=(.5, .5))
    def suma(p, t): merienda(p, t, T_APA); susto(p, t, -.2, 2.70); p['veleta'][0] = gira(t, T_APA) + 720*ps(t, 2.0, 3.0)
    return claves([(0, lo), (SALE - .02, lo), (SALE, up(-3.0, tam=1.0)), (1.40, ca), (1.52, con(ca, raiz=(0, -1.88, B_LI[2]))), (1.62, con(ca, cabeza=(0, 34, 0), mirada=(6, 0))), (1.74, con(ca, cabeza=(0, -30, 0), mirada=(-6, 0))), (1.86, ag), (SALTO - .04, con(ag, raiz=(0, -2.40, B_LI[2]))), (2.16, ju), (G_APA, la), (2.50, con(la, cadera=(0, -.24, 0))), (2.80, sh(0)), (2.90, sh(1)), (3.00, sh(-1)), (3.10, sh(1)), (3.20, sh(0)), (3.44, mo(0)), (3.56, mo(.05)), (3.68, mo(-.03)), (3.86, mo(.02)), (T_APA, P0())], suma=suma, atraso=dict(raiz=0, cadera=0, tam=0, tamH=0, cabeza=0, manoD=0, manoI=0, giro=0))
def fx_aparecer(t, W, pos):
    d = {}; R_ = E_['R']; ca = min(1, t/.20); y = 3.6*(1 - ca**2) + .16*abs(math.sin(14*(t - .20)))*math.exp(-9*(t - .20))*(t > .20); fin = suave((t - 3.02)/.24); ab = suave((t - ABRE)/.42) - suave((t - 2.62)/.30); k = E_LI*(1 - fin)*(1 + .07*campana(t, 3.0, .08)); cx = -.60*E_LI*(1 - max(0, min(1, ab))); C = B_LI + V(cx, y, 0); gi = ry(.0) @ rz(.10*math.sin(30*(t - .2))*math.exp(-8*max(0, t - .2))*(t > .2))
    if fin < 1: d['LibroA'] = (C + V(0, .05*k, 0), gi, k); d['LibroB'] = (C + V(0, .05*k + .215*k*max(0, 1 - ab), 0), gi @ rz(math.radians(-179*(1 - ab))), k)
    for i, t0 in enumerate((.74, .84, .95)):
        u = (t - t0)/.34
        if 0 < u < 1: d[f'Pagina{i}'] = (C + V(0, .07*k, 0), rz(math.radians(176*suave(u))), k)
    al = lambda t0: (lambda u: 0 if u <= 0 else 1 - math.exp(-7*u)*math.cos(17*u))((t - t0))*(1 - suave((t - 2.50)/.16))
    from lobo_feroz_efectos import LB
    for i, (x, z, kk) in enumerate(((.72, -.52, .95), (-.78, -.46, 1.15), (.92, .10, .70), (-.98, .14, .78))):
        q = al(.98 + .06*i)
        if q > .01 and t < 2.68: d[f'Pop{i}'] = (C + V(x, .09, z)*k, rx(math.radians(-88*(1 - q)) + .05*math.sin(24*t)*campana(t, G_APA + .05, .3)), k)
    q = al(1.04)
    if q > .01 and t < 2.68: d['PopLuna'] = (C + V(0, .09, -.70)*k, rx(math.radians(-88*(1 - q))), k)
    return junta(d, polvo(t, .20, B_LI + V(0, .06, 0), 9, 2.6, .60, abre=1.1) if t < 1.1 else polvo(t, G_APA, V(0, .06, 0), 9, 2.0, .65, abre=1.0) if t < 2.98 else polvo(t, 3.10, B_LI + V(0, .20, 0), 8, 1.8, .55, abre=.8), aro_(t, .20, B_LI + V(0, .01, 0), 2.6, .45, .8, 'OndaP') if t < 1 else aro_(t, G_APA, V(0, .03, 0), 2.6, .50, .4, 'OndaP'), brillo(t, .92, B_LI + V(0, .5, 0), 0, 2.4, .4), copos(t, .90, B_LI + V(0, .5, 0), 14, 1.9, 7, 1.7, 0, 1.4) if t < 2.3 else copos(t, 2.80, V(0, 2.2, .2), 12, 1.1, 5, 1.3, 0, .3), estallido(t, G_APA, V(0, .10, .1), 1.4, .24, .2, nom='ChoqueV'), grieta(t, G_APA, V(0, .015, .1), 1.2, 1.1), aullo(t, (SALTO + .14, SALTO + .28, SALTO + .42), W, pos, .9, .5) if t > 2 else {}, brillo(t, 3.80, boca_(W, pos, .72, -.18), 1, .9, .35))

def clips():
    GG = ('G', 'G')
    return [('Alerta', T_ALE, _alerta(), fx_alerta, 30, ('I', 'G')), ('Descansar', T_DSC, _descansar(), fx_descansar, 30, ('G', 'I')), ('Hachazo', T_HAC, _hachazo(), fx_hachazo, 60, GG), ('Barrido', T_BAR, _barrido(), fx_barrido, 60, GG), ('Zarpazos', T_ZAR, _zarpazos(), fx_zarpazos, 60, GG), ('Comerte', T_COM, _comerte(), fx_comerte, 60, GG),
            ('Colmillos', T_COL, _colmillos(), fx_colmillos, 60, GG), ('Piedras', T_PIE, _piedras(), fx_piedras, 60, GG), ('Oveja', T_OVE, _oveja(), fx_oveja, 60, GG), ('Aullido', T_AUL, _aullido(), fx_aullido, 60, GG), ('Furia', T_FUR, _furia(), fx_furia, 60, GG), ('Soplare', T_SOP, _soplare(), fx_soplare, 60, GG),
            ('Impacto', T_IMP, _impacto(), fx_impacto, 60, GG), ('Impacto_fuerte', T_FUE, _fuerte(), fx_fuerte, 60, GG), ('Aturdido_loop', T_ATU, p_aturdido, fx_aturdido, 30, '-'), ('Victoria', T_VIC, _victoria(), fx_victoria, 30, ('I', 'I')),
            ('Muerte', T_MUE, _muerte(), fx_muerte, 30, ('G', '-')), ('Derrotado_loop', T_DER, p_derrotado, fx_derrotado, 30, '-'), ('Aparecer', T_APA, _aparecer(), fx_aparecer, 60, ('-', 'I'))]
def estelas(m, e, solo=None):
    ine = Tieso(e); q = lambda n: solo is None or n in solo; en = lambda f, u: (lambda W, pos: en_h(W, pos, f, u))
    if q('Hachazo'): ESTELAS['EstelaH'] = estela(m, e, ine, 'EstelaH', _hachazo(), .49, G_HAC + .004, lambda W, pos: (en_h(W, pos, .50, .10), en_h(W, pos, -.05, -.05)), 16, .95, dura=.15)
    if q('Colmillos'): ESTELAS['EstelaC'] = estela(m, e, ine, 'EstelaC', _colmillos(), 1.34, G_COL + .004, lambda W, pos: (en_h(W, pos, .56, .16), en_h(W, pos, -.10, -.10)), 16, 1.15, dura=.17)
    if q('Barrido'): ESTELAS['EstelaB'] = estela(m, e, ine, 'EstelaB', _barrido(), .50, .80, lambda W, pos: (en_h(W, pos, .30, .40), en_h(W, pos, .10, -.22)), 20, .85, dura=.17)
    if q('Zarpazos'):
        U_ = lambda j: (lambda W, pos: (lambda c, n, d: (c + d*(.30 - .03*abs(j)) + cruz(n, d)*.115*j, c + d*.02 + cruz(n, d)*.115*j - V(0, 0, .16)))(*palma_c(W, pos, 'D')))
        for j in (-1, 0, 1): ESTELAS[f'EstelaZ{j + 1}_'] = estela(m, e, ine, f'EstelaZ{j + 1}_', _zarpazos(), .31 + .012*(j + 1), .47, U_(j), 8, .62, dura=.16); ESTELAS[f'EstelaY{j + 1}_'] = estela(m, e, ine, f'EstelaY{j + 1}_', _zarpazos(), .59 + .012*(j + 1), .76, U_(j), 8, .62, dura=.16)
