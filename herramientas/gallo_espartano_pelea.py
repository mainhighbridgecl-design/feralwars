"""La pelea del Gallo Espartano: golpes, especiales y lo que le pasa cuando le pegan. Las posturas base y las ayudas están en gallo_espartano_clips.py.

Los segundos en que pega cada ataque son los G_*; de ahí salen los efectos, los sonidos y, en el juego, el daño.
"""
from gallo_espartano_clips import *
from gallo_espartano_clips import ESTELAS, E_

def baston(x=-.640, y=1.355, z=.250, e=(-.02, 1, .03), **k): return lanza((x, y, z), e, (.25, -.10, 1), **k)          # la lanza parada, como bastón
def aro3(t, t0, c, r, dura=.3, i=0, mira=(0, 0, 1)):
    """Onda parada, como la de un gong."""
    u = (t - t0)/dura
    if not 0 < u < 1: return {}
    q = mz(.3, r, 1 - (1 - u)**2)/.33; return {f'Grito{i}': (np.asarray(c, float), lleva(Z_, uni(np.array(mira, float))) @ rz(u), V(q, q, .8)*(1 if u < .5 else suave((1 - u)/.5)))}
def vueltas(t, t0, t1, c, r=.62):
    """Estrellas y pollitos que dan vueltas sobre la cabeza."""
    k = tramo(t, t0, t1, .2, .2); return {f'Vuelta{i}': (np.asarray(c, float) + V(math.cos(5.2*t + TAU*i/5)*r, .07*math.sin(7*t + i*2), math.sin(5.2*t + TAU*i/5)*r), ry(-5.2*t - TAU*i/5), k*(1 if i % 2 else 1.1)) for i in range(5)} if k > .01 else {}
MEDIA = lambda **k: GU(**{**dict(arma=90, manoI=lanza((-.72, 1.80, .12), (.02, .75, -.70), (.02, .70, .75), polo=(1, -.4, -.3))), **k})     # la lanza a medio girar en la palma, de bastón a estoque: gira por el costado, nunca a través de la cabeza
def empuna(Q, a, d, polo=(1, -.4, .2)):
    """La mano del arma cerrada en el puño de la espada: Q = el puño, a = hacia dónde sale la hoja."""
    e = E_['e']; a = uni(np.array(a, float)); RM = M_(a, cruz(np.array(d, float), a)) @ e.ma['I']['M'].T; return mano(np.array(Q, float) - RM @ e.agarre, a, d, 1.0, 'R', polo)
def del_cinto(p, saca=0.0):
    """La mano en la espada envainada (saca: cuánto salió ya la hoja), con la cadera donde la pone la postura p."""
    e, h, B = E_['e'], *(E_['R'].EJES['Espada'][k] for k in (0, 3)); Rg = giro(*p['giro']); k0 = e.P['Cadera']; f = -(Rg @ h); return empuna(k0 + p['cadera'] + Rg @ (B - k0) - f*(.055 + saca), f, Rg @ V(.80, .10, -.30))

# ------------------------------------------------------------------------------ de la calma a la pelea y de vuelta
T_ALE, G_ALE = 2.0, (.66, .90)
def _alerta():
    """Ve al enemigo, clava la lanza («¡toc!»), el casco se cierra solo («¡clanc!») y ya está detrás del escudo."""
    s = B0(cabeza=(-9, 0, 0), torso=(-7, 0, 0), cadera=(0, .02, -.03), ojo=1.06, parpadoD=0, parpadoI=0, cejaD=.18, cejaI=.18, cenoD=4, cenoI=4, golilla=.55, cresta=(1.08, 0)); u = con(s, manoI=baston(y=1.62), torso=(-9, 0, 0), cadera=(0, .04, 0), cenoD=20, cenoI=20, parpadoD=.30, parpadoI=.30, cejaD=0, cejaI=0, ojo=1.0); k = con(u, manoI=baston(y=1.343, z=.28), torso=(9, 0, 0), cadera=(0, -.08, .02), cabeza=(2, 0, 0), boca=24)
    c1 = con(k, casco=(1, .10), cabeza=(6, 0, 0), boca=6); c2 = con(k, casco=(1, 1), cabeza=(17, 0, 0), torso=(12, 0, 0), brasas=.9, boca=0); m_ = MEDIA(torso=(-2, -12, 0), cabeza=(-4, 24, 0), brasas=.5, cadera=(0, -.03, 0)); g = GU(boca=24, golilla=.75, torso=(11, -6, 0), cadera=(0, -.12, .03))
    return claves([(0, P0()), (.12, s), (.40, s), (.56, u), (G_ALE[0], k), (.80, c1), (G_ALE[1], c2), (1.18, m_), (1.40, g), (1.55, g), (T_ALE, G0())], atraso=dict(cabeza=0, arma=0))
def fx_alerta(t, W, pos): x = V(-.64, .02, .29); return junta(admira(t, .06, W, pos, .60), polvo(t, G_ALE[0], x + V(0, .05, 0), 6, 1.3, .5, abre=.55), aro_(t, G_ALE[0], x, .95, .42, .1), estallido(t, G_ALE[1] - .01, pos['Cabeza'] + W['Cabeza'] @ V(0, .20, .42), .62, .22), esquirlas(t, G_ALE[1], pos['Cabeza'] + W['Cabeza'] @ V(0, .20, .36), (0, .6, 1), 8, 0, .40, 1.8), grito(t, (1.40,), W, pos, .7, .45))
T_DES = 1.90
def _descansar():
    """Pasó el peligro: resopla, abre el casco y vuelve a ser el de siempre."""
    a = GU(torso=(-4, -8, 0), cadera=(0, -.02, -.01), cabeza=(-9, 26, 0), respira=2.0, golilla=.35); b = con(a, torso=(10, -6, 0), cabeza=(12, 20, 0), respira=-.4, boca=14, golilla=.08, cadera=(0, -.05, 0), parpadoD=.8, parpadoI=.8); d = MEDIA(torso=(0, -4, 0), cabeza=(2, 10, 0), golilla=.05); e_ = B0(manoI=baston(y=1.40), casco=(1, 1), torso=(-1, 0, 0), cabeza=(-6, 0, 0)); f = con(e_, casco=(0, 0), manoI=baston(), cabeza=(-12, 0, 0), cenoD=6, cenoI=6)
    return claves([(0, G0()), (.40, a), (.72, b), (1.05, d), (1.32, e_), (1.50, f), (T_DES, P0())], atraso=dict(casco=0))
def fx_descansar(t, W, pos): u = (t - .62)/.5; return junta(brillo(t, 1.50, pos['Cabeza'] + W['Cabeza'] @ V(.10, .34, .30), 0, .7, .3), {f'Polvo{i}': (boca_(W, pos) + V(.06*(i - 1), -.05*u, .10 + .35*u), ry(2*u + i), .36*nace(u, .3, .5)*(.6 + .7*u)) for i in range(3)} if 0 < u < 1 else {})

# ------------------------------------------------------------------------------ golpes
T_EST, G_EST = 1.15, .42
def _estocada():
    """La lanza por arriba del hombro, un paso largo y la punta que baja sobre el enemigo."""
    a = GU(torso=(0, -24, 0), giro=(3, -36, 0), cadera=(-.02, -.060, -.07), cabeza=(-4, 40, 0), manoI=lanza((-.660, 2.110, -.340), (.18, -.26, 1), (-.10, 1, -.10), inv=True, polo=(1.0, -.10, -.70)), golilla=.35); h = GU(torso=(20, 22, 0), giro=(9, -4, 0), cadera=(0, -.215, .330), cabeza=(-11, -10, 0), boca=20, golilla=.55, pieD=pie(.010, 0, .800, 0, 4), pieI=pie(-.070, 0, -.300, 44, -44), manoI=lanza((-.250, 1.800, .840), (.10, -.42, 1), (-.10, .7, .6), inv=True, polo=(1.0, -.10, -.30)), **escu((.680, 1.360, .360), (.80, .06, .60), (-.45, -.20, .85), polo=(1, -.2, -1)), cola=(20, 16, -8))
    return claves([(0, G0()), (.22, a), (.32, con(a, torso=(-1, -28, 0))), (G_EST, h), (.54, con(h, torso=(20, 22, 0))), (.72, mezcla(h, G0(), .45)), (T_EST, G0())], atraso=dict(cabeza=.02, manoD=.02, manoI=0, giro=-.02, cadera=-.02))
def fx_estocada(t, W, pos): x = fijo('est', t, G_EST, en_l(W, pos, 1.50)); return junta(punzada(t, G_EST - .05, en_l(W, pos, 1.05), W['Lanza'] @ Y1, 1.15, .17), estallido(t, G_EST, x, .75, .20, .2), esquirlas(t, G_EST, x, (0, .4, 1), 7, 0, .35, 2.0), polvo(t, G_EST - .02, V(.22, .05, .92), 5, 1.1, .45, abre=.5))

T_BAR, G_BAR = 1.55, .62
def _barrido():
    """Da vuelta la lanza en la palma y barre a la altura de las patas."""
    a = GU(arma=0, torso=(6, -44, 0), giro=(4, -38, 0), cadera=(-.05, -.12, -.04), cabeza=(-2, 60, 0), manoI=lanza((-.980, 1.320, -.180), (-.62, -.06, -.55), (-.75, -.2, -.3), polo=(1, -.4, -.6)), golilla=.35, alaI=(.55, .2, -1, -.3, .5)); h = GU(arma=0, torso=(20, 6, 0), giro=(8, -6, 0), cadera=(.02, -.20, .12), cabeza=(-6, 4, 0), manoI=lanza((-.360, 1.130, .720), (.12, -.30, 1), (.05, -.3, 1), polo=(1, -.4, -.4)), boca=18, golilla=.55, pieD=pie(.02, 0, .40, 0, 8), **escu((.700, 1.440, .120), (.90, .08, .30), (.10, .10, 1), polo=(.8, -.1, -1)), alaI=(.8, .4, -1, -.3, .5), cola=(16, 14, 22))
    f = con(h, torso=(18, 46, 0), giro=(6, 16, 0), cabeza=(-6, -36, 0), manoI=lanza((.300, 1.160, .700), (.90, -.16, .42), (.75, -.2, .6), polo=(.8, -.6, .2)), boca=6, cola=(14, 12, 34))
    return claves([(0, G0()), (.34, a), (.46, con(a, torso=(6, -50, 0))), (G_BAR, h), (.76, f), (.94, con(f, torso=(16, 50, 0))), (1.24, MEDIA()), (T_BAR, G0())], atraso=dict(manoI=0, arma=0))
def fx_barrido(t, W, pos): x = V(.10, .75, 2.05); return junta(ESTELAS['EstelaB'](t) if 'EstelaB' in ESTELAS else {}, estallido(t, G_BAR + .01, x, .70, .22, .4), polvo(t, G_BAR - .04, V(-.5, .05, 1.7), 4, 1.1, .5, 0, abre=.6), polvo(t, G_BAR + .06, V(.8, .05, 1.6), 4, 1.1, .5, 4, abre=.6), esquirlas(t, G_BAR, x, (1.6, .6, .2), 7, 0, .38, 1.8))

T_ESC, G_ESC = 1.25, .44
def _escudazo():
    """Golpe de escudo, con el hombro y todo el peso."""
    a = GU(torso=(2, 26, 0), giro=(2, -14, 0), cadera=(.04, -.10, -.10), cabeza=(-2, -6, 0), **escu((.500, 1.460, .340), (.50, .06, .86), (-.86, .04, .50)), golilla=.35); h = GU(torso=(16, -30, 0), giro=(9, -26, 0), cadera=(.03, -.19, .36), cabeza=(-12, 46, 0), pieD=pie(.02, 0, .78, 0, 0), pieI=pie(-.070, 0, -.290, 44, -44), **escu((.180, 1.340, 1.140), (.04, -.10, 1), (-1, .06, .10), polo=(1, -.3, .1)), manoI=lanza((-.700, 1.980, -.320), (.22, -.10, 1), (-.10, 1, -.10), inv=True, polo=(1.0, -.20, -.70)), boca=20, golilla=.55)
    return claves([(0, G0()), (.24, a), (.33, con(a, torso=(1, 30, 0))), (G_ESC, h), (.58, con(h, cadera=(.03, -.17, .34))), (.82, mezcla(h, G0(), .5)), (T_ESC, G0())], atraso=dict(manoD=0, cabeza=.02))
def fx_escudazo(t, W, pos): c = fijo('esc', t, G_ESC, centro_e(W, pos) + V(0, 0, .26)); return junta(estallido(t, G_ESC, c, 1.0, .24, .1, nom='ChoqueV'), aro3(t, G_ESC, c, 1.15, .30), esquirlas(t, G_ESC, c, (0, .5, 1.4), 12, 0, .42, 2.6), polvo(t, G_ESC, V(.2, .05, .88), 5, 1.0, .45, abre=.5))

T_DOB, G_DOB = 1.75, (.42, .88)
def _doble():
    """Una arriba y otra más larga abajo."""
    e1 = _estocada(); a, h = e1(.32), e1(G_DOB[0]); a2 = GU(torso=(8, -20, 0), giro=(6, -30, 0), cabeza=(-6, 38, 0), pieD=pie(.010, 0, .70, 0, 4), cadera=(0, -.15, .16), manoI=lanza((-.640, 1.960, -.060), (.16, -.34, 1), (-.10, 1, -.10), inv=True, polo=(1.0, -.10, -.60)), boca=0); h2 = con(h, torso=(27, 24, 0), cadera=(0, -.30, .42), giro=(12, -2, 0), cabeza=(-18, -12, 0), pieD=pie(.010, 0, .960, 0, 4), pieI=pie(-.070, 0, -.300, 52, -44), **escu((.70, 1.10, .24), (.80, .10, .50), (-.30, -.45, .80), polo=(1, -.1, -1)), manoI=lanza((-.200, 1.560, 1.000), (.08, -.56, 1), (-.10, .6, .7), inv=True, polo=(1.0, 0, -.30)), boca=26, golilla=.7)
    return claves([(0, G0()), (.20, a), (.31, a), (G_DOB[0], h), (.50, h), (.68, a2), (.78, con(a2, torso=(7, -26, 0))), (G_DOB[1], h2), (1.04, h2), (1.30, mezcla(h2, G0(), .5)), (T_DOB, G0())], atraso=dict(cabeza=.02, manoD=.02, manoI=0, giro=-.02, cadera=-.02))
def fx_doble(t, W, pos):
    d = {}
    for i, g in enumerate(G_DOB): x = fijo(f'dob{i}', t, g, en_l(W, pos, 1.50)); d.update(junta(punzada(t, g - .05, en_l(W, pos, 1.05), W['Lanza'] @ Y1, 1.1 + .2*i, .16), estallido(t, g, x, .65 + .25*i, .20, .2 + i, nom='ChoqueV' if i else 'Choque'), esquirlas(t, g, x, (0, .4, 1), 7, 7*i, .35, 2.0, sem=3 + i)))
    return junta(d, polvo(t, G_DOB[1], V(.22, .05, 1.06), 5, 1.0, .45, abre=.5))

# ------------------------------------------------------------------------------ los especiales
T_PAT, G_PAT = 2.35, 1.12
def _patada():
    """«¡Este… es… MI CORRAL!»: clava la lanza, infla el pecho, y la patada."""
    a = GU(arma=0, manoI=baston(-.80, 1.355, .16), torso=(-8, -8, 0), giro=(0, -14, 0), cadera=(0, -.01, 0), cabeza=(-14, 14, 0), casco=(0, 0), golilla=.8, boca=0, respira=2.2, **escu((.720, 1.480, .160), (.92, .06, .30), (.10, .10, 1), polo=(.8, -.1, -1))); g1 = con(a, boca=32, torso=(4, -8, 0), cabeza=(-6, 14, 0), golilla=1.0, respira=1.0); g2 = con(a, boca=20, torso=(-3, -8, 0), golilla=.9); g3 = con(a, boca=38, torso=(9, -8, 0), cabeza=(-10, 14, 0), golilla=1.0, cadera=(0, -.05, .04))
    ca = con(a, boca=0, casco=(1, 1), torso=(-6, 6, 0), giro=(-2, 0, 4), cadera=(.09, -.035, -.02), cabeza=(-2, -4, 0), pieI=pie(.03, .66, .30, 0, -4, -30, -30), pieD=pie(.015, 0, .140, 0, 10), golilla=.7); h = con(ca, torso=(-24, 14, 0), giro=(-13, 6, 6), cadera=(.08, -.01, .10), cabeza=(14, -14, 0), pieI=pie(.10, .80, 1.02, 0, -2, -84, -20), boca=30, golilla=1.0, brasas=.8, cola=(24, 10, 0)); st = con(ca, torso=(16, 4, 0), giro=(8, -6, 0), cadera=(-.02, -.18, .14), cabeza=(-10, 4, 0), pieI=pie(-.03, 0, .42, 0, -14), pieD=pie(.02, 0, -.10, 14, 24), boca=14)
    return claves([(0, G0()), (.26, a), (.34, g1), (.44, g2), (.52, g1), (.60, g2), (.72, g3), (.84, con(g3, boca=30)), (.98, ca), (1.05, con(ca, torso=(-4, 0, 0))), (G_PAT, h), (1.27, con(h, torso=(-22, 14, 0))), (1.50, st), (1.72, con(st, torso=(14, 4, 0))), (2.02, MEDIA()), (T_PAT, G0())], atraso=dict(casco=0, cabeza=.01, manoI=0, arma=0))
def fx_patada(t, W, pos): c = V(-.08, 1.02, 1.42); return junta(grito(t, (.33, .52, .70, .78), W, pos, .8, .42) if t < 1.08 else aro3(t, G_PAT, c, 1.9, .42, 1), polvo(t, .26, V(-.80, .05, .16), 4, .9, .4, abre=.4), estallido(t, G_PAT, c, 1.35, .26, .2, nom='ChoqueV'), esquirlas(t, G_PAT, c, (0, .6, 2.0), 14, 0, .5, 3.0), polvo(t, 1.48, V(-.24, .05, .52), 7, 1.5, .6, 4, abre=.8), grieta(t, 1.49, V(-.24, .015, .54), .95, .78), plumas(t, G_PAT, c, 6, 1.1, 5, 1.2))

T_ESP, G_ESP = 2.65, (1.02, 1.20, 1.44)
def _espolonazo():
    """Salta batiendo las alas y, colgado del aire, corta tres veces con los espolones. Así pelean los gallos."""
    al = lambda y, z=-.10, ab=1.0, co=(.10, -1, .06): dict(manoD=mano((1.02, y, z), (0, .95, .25), (.96, .20, -.10), 1.0, 'R', polo=(1, -.42, -.6)), manoI=lanza((-1.04, y, z), (-.30, .25, 1), (-.96, .20, -.10), polo=(1, -.42, -.6)), alaD=(ab, *co, .55), alaI=(ab, *co, .55), escudo=(.45, .1, -.9), recto=0.0)
    a = GU(arma=0, cadera=(0, -.30, -.04), torso=(26, 0, 0), giro=(12, -6, 0), cabeza=(-24, 6, 0), **{**al(1.20, -.42, .5), 'golilla': .6}); R_ = lambda x, y, z, inc, de=0: pie(x, y, z, 0, 6 if x > 0 else -6, inc, de, 1)
    v = lambda yy, zz, wy, wz, pd, pi, **k: con(GU(arma=0, **al(wy, wz)), raiz=(0, yy, zz), pieD=pd, pieI=pi, **{**dict(golilla=1.0, cola=(26, 34, 0), giro=(-10, 0, 0), torso=(8, 0, 0), cabeza=(8, 0, 0), cadera=(0, 0, 0)), **k})
    AR, RE, AT_ = (lambda s: R_(s*.03, .70, .92, -98, -30)), (lambda s: R_(s*.02, .24, .06, 16, 10)), (lambda s: R_(s*.03, .02, -.24, 46, 26))          # arriba, recogida y atrás
    j1 = v(.55, .15, .98, .15, R_(.02, -.10, -.10, 40, 20), R_(-.02, -.10, -.12, 44, 20), giro=(4, 0, 0), torso=(2, 0, 0)); j2 = v(1.05, .30, 2.02, -.20, AT_(1), RE(-1)); k1 = v(1.12, .36, 1.30, .22, AR(1), AT_(-1), giro=(-20, 10, 0)); k2 = v(1.09, .40, 1.96, -.16, AT_(1), AR(-1), giro=(-20, -12, 0)); m3 = v(1.06, .42, 1.90, -.10, AT_(1), AT_(-1), giro=(6, 0, 0)); k3 = v(1.00, .46, 1.30, .24, AR(1), AR(-1), giro=(-34, 0, 0), torso=(14, 0, 0), boca=30)
    ca = v(.36, .46, 1.90, -.10, R_(.02, .04, .10, -10, -10), R_(-.02, .02, .02, -6, -10), giro=(-4, 0, 0)); la = GU(arma=0, raiz=(0, 0, .46), cadera=(0, -.30, 0), torso=(26, 0, 0), giro=(12, -8, 0), cabeza=(-24, 8, 0), **{**al(1.36, -.10, .8), 'golilla': .6, 'boca': 12}); b1 = MEDIA(raiz=(0, 0, .22), pieD=pie(.01, .10, .20, 0, 4, 10))
    return claves([(0, G0()), (.34, a), (.46, con(a, cadera=(0, -.34, -.04))), (.62, j1), (.84, j2), (G_ESP[0], k1), (G_ESP[1], k2), (1.32, m3), (G_ESP[2], k3), (1.58, con(k3, giro=(-28, 0, 0), raiz=(0, .92, .48))), (1.78, ca), (1.90, la), (2.06, con(la, cadera=(0, -.27, 0))), (2.32, b1), (T_ESP, G0())], atraso=dict(cadera=0, giro=0, cabeza=.02, manoD=0, manoI=0, alaD=.02, alaI=.02))
def fx_espolonazo(t, W, pos):
    d = junta(polvo(t, .52, V(0, .05, 0), 7, 1.5, .55, abre=.8) if t < 1.2 else polvo(t, 1.89, V(0, .05, .46), 8, 1.7, .6, abre=.9), aro_(t, .53, V(0, .02, 0), 1.3, .4, .2, 'OndaP'), grieta(t, 1.90, V(0, .015, .50), .9, .70))
    for i, (g, n) in enumerate(zip(G_ESP, ('EstelaS', 'EstelaT', 'EstelaU'))): d.update(ESTELAS[n](t) if n in ESTELAS else {}); l = 'DID'[i]; x = fijo(f'esp{i}', t, g, pos['Pie' + l] + W['Garra' + l] @ V(0, -.06, .46) - (V(.21, 0, 0) if i == 2 else 0)); d.update(estallido(t, g, x, .70 + .28*(i == 2), .20, i, nom='ChoqueV' if i == 2 else 'Choque')); d.update(esquirlas(t, g, x, (0, .4, 1.2), 5, 5*(i % 2), .34, 2.2, sem=4 + i))
    return junta(d, plumas(t, .66, V(0, 1.7, .1), 6, 1.5, 3, 1.4), plumas(t, 1.20, V(0, 1.6, .5), 6, 1.3, 8, 1.4, 6))

T_FAL, G_FAL = 3.50, (1.20, 1.95, 2.70)
def _falange():
    """«¡A mí!»: a sus costados se forma la falange entera, de luz. Tres pasos, tres empujones, tres lanzas."""
    c0 = GU(arma=0, manoI=lanza((-.70, 1.98, .28), (-.02, 1, .08), (.2, .5, .8)), torso=(-6, 0, 0), giro=(0, -8, 0), cadera=(0, .01, 0), cabeza=(-14, 8, 0), boca=34, golilla=.9); lo = GU(giro=(6, -14, 0), torso=(8, 0, 0), cadera=(0, -.11, .02), cabeza=(-8, 14, 0), **escu((.330, 1.440, .640), (.04, .04, 1), (-1, .04, .08))); K = [(0, G0()), (.32, c0), (.58, con(c0, boca=24)), (.86, lo)]
    for i, g in enumerate(G_FAL):
        s = i % 2 == 0; pre = con(lo, cadera=(0, -.06, -.04), torso=(3, -12, 0), manoI=lanza((-.62, 2.10, -.26), (.17, -.24, 1), (-.10, 1, -.10), inv=True, polo=(1, -.1, -.6)), pieD=pie(.010, .20 if s else 0, .30, 0, 4, -8), pieI=pie(-.07, 0 if s else .20, -.12, 0, -36, -8)); h = con(lo, cadera=(0, -.19, .16), torso=(17, 12, 0), giro=(10, -8, 0), cabeza=(-16, 0, 0), boca=26, golilla=.6, manoI=lanza((-.30, 1.88, .66), (.12, -.42, 1), (-.10, .7, .6), inv=True, polo=(1, -.1, -.3)), **escu((.300, 1.400, .900), (.03, -.04, 1), (-1, .04, .08)), pieD=pie(.010, 0, .46 if s else .24, 0, 4), pieI=pie(-.07, 0, -.24 if s else -.02, 12, -36)); K += [(g - .22, pre), (g, h), (g + .16, h)]
    return claves(K + [(3.10, lo), (T_FAL, G0())], atraso=dict(manoI=0, manoD=.01, arma=0))
def fx_falange(t, W, pos):
    d = grito(t, (.30, .44), W, pos, .8, .45)
    for i in range(6):
        s = (1, -1)[i % 2]*(1 + i//2); a = suave((t - .55 - .07*i)/.22)*(1 - suave((t - 2.95 - .04*i)/.35)); em = sum(campana(t, g, .20) for g in G_FAL)
        if a > .01: d[f'Egida{i}'] = (V(.30 + 1.02*s, 1.42 + .10*(1 - a), .60 + .34*em - .10*abs(s)), I3, a*(1 + .06*em))
    for i, g in enumerate(G_FAL): x = V(.0, 1.12, 2.05); d.update(junta(estallido(t, g, x, .95, .22, i, nom='ChoqueV'), punzada(t, g - .05, en_l(W, pos, 1.0), W['Lanza'] @ Y1, 1.1, .16), esquirlas(t, g, V(.2, 1.3, 1.3), (0, .5, 1.4), 7, 7*(i % 2), .40, 2.6, sem=i), polvo(t, g, V(.1, .05, .55), 6, 1.4, .5, 6*(i % 2), abre=.9), aro_(t, g, V(0, .02, .6), 1.9, .45, .3)))
    return d

T_LLU, G_LLU = 3.30, tuple(1.66 + .13*i for i in range(7)); LUGAR_LLU = [V(.10, 0, 2.05), V(-.85, 0, 2.30), V(.95, 0, 2.60), V(-.25, 0, 3.00), V(-1.35, 0, 3.10), V(1.40, 0, 1.90), V(.50, 0, 3.45)]
def _lluvia():
    """Apunta al cielo: «¡Fuego!». La tropa tira todo lo que tiene, y él, por las dudas, se tapa con el escudo."""
    a = GU(arma=0, manoI=lanza((-.70, 1.92, .30), (.05, 1, .30), (.2, .5, .8)), torso=(-6, 4, 0), giro=(0, -10, 0), cadera=(0, .01, -.02), cabeza=(-18, 10, 0), boca=0, golilla=.7); f = con(a, manoI=lanza((-.52, 1.66, .80), (.08, .10, 1), (.10, .1, .8), polo=(.9, -.5, -.5)), torso=(10, 14, 0), cabeza=(-10, -4, 0), cadera=(0, -.07, .08), boca=36, golilla=1.0); TE = lambda c, n: escu(c, n, (-.90, .10, .40), polo=(1, .2, .1), a=(.2, 0, -1), recto=0.0)
    w = GU(arma=0, manoI=baston(-.76, 1.355, .20), torso=(12, 0, 0), giro=(4, -8, 0), cadera=(0, -.18, 0), cabeza=(-10, 8, 0), **{**TE((.080, 2.700, .260), (.05, 1, .22)), 'golilla': .2, 'parpadoD': .55, 'parpadoI': .55}); m_ = con(w, cabeza=(-24, 12, 0), parpadoD=.30, parpadoI=.40, cadera=(0, -.12, 0), torso=(4, 0, 0), **TE((.200, 2.600, .200), (.35, 1, .10)))
    def suma(p, t):
        for g in G_LLU: q = campana(t, g + .03, .07); p['cadera'][1] -= .016*q; p['cabeza'][0] += 3*q
    return claves([(0, G0()), (.36, a), (.62, con(a, torso=(-9, 0, 0))), (.78, f), (1.06, f), (1.42, w), (2.50, w), (2.72, m_), (2.98, MEDIA()), (T_LLU, G0())], suma=suma, atraso=dict(manoI=0, arma=0))
def fx_lluvia(t, W, pos):
    d = grito(t, (.76, .90), W, pos, .9, .45)
    for i, (g, x) in enumerate(zip(G_LLU, LUGAR_LLU)):
        k = suave((t - .92 - .05*i)/.16)*(1 - suave((t - g)/.12))
        if k > .01: d[f'Marca{i}'] = (x + V(0, .02, 0), ry(.4*i + .6*t), k*(1 + .06*math.sin(14*t + i)))
        L = uni(V(.10*math.sin(i*2.3), -1, .30 + .10*math.cos(i))); u = (t - g + .30)/.30; R_ = lleva(-Y1, L)
        if 0 < u < 1: d[f'Jab{i}'] = (x + V(0, .40, 0) - L*5.2*(1 - u), R_, 1.35)
        elif u >= 1 and t < 2.95 + .05*i: v_ = t - g; d[f'Jab{i}'] = (x + V(0, .40, 0), R_ @ rx(.16*math.sin(46*v_)*math.exp(-9*v_)) @ rz(.12*math.sin(39*v_)*math.exp(-9*v_)), 1.35*(1 - suave((t - 2.80 - .05*i)/.15)))
        if i < 6: d.update(polvo(t, g, x + V(0, .06, 0), 2, .9, .45, 2*i, abre=.4))
        d.update(estallido(t, g, x + V(0, .25, 0), .60, .18, i, nom='ChoqueV' if i % 2 else 'Choque'))
    return d

T_JAB, G_JAB = 3.25, (.94, 1.88); SUELTA, CLAVA, VUELVE, ATAJA = .84, 1.02, 2.40, 2.80; ESPADA = (1.33, 2.44)
def _jabalina():
    """Tira la lanza con todo, desenvaina, da un tajo, envaina... y sus pollitos se la devuelven por el aire."""
    a = GU(torso=(-10, -40, 0), giro=(-2, -34, 0), cadera=(-.03, -.05, -.12), cabeza=(-4, 58, 0), manoI=lanza((-.92, 2.16, -.52), (.18, .02, 1), (-.50, .8, -.10), inv=True, polo=(1, 0, -.8)), manoD=mano((.52, 1.72, .72), (0, .95, .2), (.05, .2, 1), .1, 'R', polo=(1, -.3, 0)), escudo=(.9, .2, .1), recto=0.0, pieD=pie(.01, 0, .42, 0, 2), golilla=.5, alaD=(.6, .3, -1, -.3, .5)); LADO = escu((.720, 1.420, .020), (.95, .06, .20), (.10, .10, 1), polo=(.8, -.1, -1))
    su = GU(torso=(14, 14, 0), giro=(8, -6, 0), cadera=(0, -.12, .12), cabeza=(-10, 0, 0), pieD=pie(.01, 0, .50, 0, 2), manoI=lanza((-.34, 2.12, .56), (.10, -.12, 1), (-.10, .8, .5), inv=True, polo=(1, 0, -.5)), boca=30, golilla=.7, **LADO); th = GU(torso=(24, 34, 0), giro=(12, 6, 0), cadera=(.02, -.18, .24), cabeza=(-16, -30, 0), manoI=mano((.10, 1.70, .98), (0, .4, -.9), (.15, -.25, 1), .1, 'R', polo=(1, 0, -.3)), pieD=pie(.01, 0, .56, 0, 2), pieI=pie(-.07, 0, -.26, 40, -40), **{**LADO, 'boca': 32, 'golilla': .8, 'cola': (22, 18, 0)})
    s0 = GU(torso=(14, 26, 0), giro=(6, 4, 0), cadera=(0, -.10, .06), cabeza=(-2, -20, 0), **LADO); sa = con(s0, manoI=del_cinto(s0)); sm = con(sa, manoI=del_cinto(s0, .50), torso=(8, 18, 0)); sb = con(sa, manoI=empuna((-.80, 2.02, -.10), (.05, .80, -.60), (-.45, .60, .50), polo=(1, -.1, -.6)), torso=(-4, -34, 0), giro=(2, -20, 0), cadera=(0, -.07, -.02), cabeza=(-4, 42, 0)); sh = con(sb, manoI=empuna((-.06, 1.42, 1.02), (.25, .02, 1), (.75, -.55, .15), polo=(1, -.1, -.2)), torso=(20, 20, 0), giro=(9, 2, 0), cadera=(0, -.20, .26), cabeza=(-14, -18, 0), boca=22, golilla=.6, pieD=pie(.01, 0, .66, 0, 2)); sf = con(sh, manoI=empuna((.46, 1.06, .66), (.85, -.40, .25), (.35, -.75, -.30), polo=(1, -.4, 0)), torso=(18, 42, 0), cabeza=(-12, -38, 0))
    ca = GU(manoI=mano((-.72, 1.98, .50), (.10, .95, .2), (.1, .4, .9), .1, 'R', polo=(1, -.4, -.3)), torso=(-4, -6, 0), cabeza=(-20, 6, 0), cadera=(0, -.04, 0), giro=(2, -16, 0)); ag = con(ca, manoI=lanza((-.70, 1.92, .40), (.05, 1, .10), (.2, .4, .9)))
    return claves([(0, G0()), (.40, a), (.66, con(a, torso=(-12, -46, 0))), (SUELTA, su), (.92, th), (1.04, th), (1.28, sa), (1.35, sa), (1.50, sm), (1.70, sb), (G_JAB[1], sh), (2.00, sf), (2.10, sf), (2.28, sm), (2.42, sa), (2.47, sa), (2.62, ca), (ATAJA, ag), (T_JAB, G0())], atraso=dict(manoI=0, arma=0, lanL=0, esp=0, manoD=.01), suma=_jab_suma)
def _jab_suma(p, t):
    q = p['lanL']
    if SUELTA <= t < CLAVA: u = (t - SUELTA)/(CLAVA - SUELTA); q[:] = (1, *mz(V(-.32, 2.10, .72), V(.02, .62, 4.3), u), .06, -.20 - .22*u, 1, 720*u)
    elif CLAVA <= t < VUELVE: v_ = t - CLAVA; q[:] = (1, .02, .62, 4.3, .02 + .10*math.sin(40*v_)*math.exp(-7*v_), -.42 + .12*math.sin(47*v_)*math.exp(-7*v_), 1, 0)
    elif VUELVE <= t < ATAJA: u = (t - VUELVE)/(ATAJA - VUELVE); an = mz(-.40, TAU + math.pi/2, u); q[:] = (1, *(mz(V(.02, .62, 4.3), V(-.70, 1.92, .40), u) + V(0, 2.0*math.sin(math.pi*u), 0)), .02, math.sin(an), math.cos(an), 0)
    else: q[0] = 0
    p['esp'][0] = 1.0 if ESPADA[0] <= t < ESPADA[1] else 0.0; p['arma'][0] = 180 if t < CLAVA else (0 if t < ATAJA + .02 else 180*suave((t - ATAJA - .02)/.32))
def fx_jabalina(t, W, pos): return junta(punzada(t, SUELTA + .01, V(-.1, 1.72, 1.7), (.06, -.30, 1), 1.9, .20), estallido(t, G_JAB[0], V(.0, 1.25, 2.9), .95, .22, .2, nom='ChoqueV'), polvo(t, CLAVA, V(.02, .06, 4.9), 7, 1.4, .6, abre=.6), grieta(t, CLAVA, V(.02, .015, 5.0), .6, 1.4), brillo(t, 1.52, pos['Espada'] + W['Espada'] @ (-E_['R'].EJES['Espada'][0]*.45), 0, 1.2, .35), ESTELAS['EstelaE'](t) if 'EstelaE' in ESTELAS else {}, estallido(t, G_JAB[1], V(.12, 1.25, 1.72), .80, .20, .5), esquirlas(t, G_JAB[1], V(.12, 1.25, 1.72), (1, .5, .6), 8, 0, .36, 2.0), brillo(t, ATAJA, V(-.70, 1.95, .42), 1, 1.0, .3))

T_VOL, G_VOL = 2.55, (.98, 1.42); LANZA_E, REBOTA, AGARRA = .78, 1.20, 1.82
def _escudo_volador():
    """Da una vuelta entera, como los que tiran el disco, y el escudo sale girando, pega, y vuelve solo."""
    a = GU(torso=(6, 44, 0), giro=(6, 0, 0), cadera=(.03, -.16, -.02), cabeza=(-4, -34, 0), manoD=mano((1.02, 1.30, -.42), (.1, .9, .2), (.75, -.1, -.6), 1.0, 'R', polo=(1, -.4, -.8)), escudo=(.25, 1.0, .10), recto=0.0, alaD=(.6, .2, -1, -.3, .5), golilla=.4); b = con(a, raiz_g=(0, -150, 0), torso=(8, 36, 0), pieI=pie(-.05, .10, .10, 0, -20, 6), pieD=pie(.02, 0, .05, 10, 0)); h = GU(raiz_g=(0, -360, 0), torso=(16, -38, 0), giro=(8, -22, 0), cadera=(0, -.17, .20), cabeza=(-12, 48, 0), manoD=mano((.30, 1.46, 1.02), (-.2, .9, .1), (-.35, .05, 1), .1, 'R', polo=(1, -.3, 0)), escudo=(.0, 1, .1), recto=0.0, boca=26, golilla=.7, pieD=pie(.01, 0, .50, 0, 2), pieI=pie(-.07, 0, -.26, 34, -40), alaD=(.8, .4, -1, -.3, .5), cola=(20, 18, -14))
    w = con(h, torso=(6, -26, 0), cadera=(0, -.10, .08), manoD=mano((.56, 1.58, .66), (0, .95, .1), (.05, .3, 1), .15, 'R', polo=(1, -.3, -.2)), boca=0, cabeza=(-8, 38, 0)); ca = con(w, torso=(-6, 6, 0), cadera=(.02, -.07, -.10), cabeza=(-4, 14, 0), **escu((.500, 1.500, .420), (.30, .08, 1), (-.86, .04, .30)), pieI=pie(-.07, 0, -.34, 0, -40))
    return claves([(0, G0()), (.30, a), (.44, con(a, torso=(6, 50, 0))), (.62, b), (LANZA_E, h), (.95, h), (1.20, w), (1.76, w), (1.86, ca), (2.02, con(ca, torso=(-3, 2, 0))), (T_VOL, con(G0(), raiz_g=(0, -360, 0)))], suma=_vol_suma, atraso=dict(manoD=0, raiz_g=0, escL=0))
def _vol_suma(p, t):
    q = p['escL']
    if LANZA_E <= t < AGARRA:
        A, B_ = V(.30, 1.46, 1.05), V(.05, 1.05, 4.6)
        if t < REBOTA: u = (t - LANZA_E)/(REBOTA - LANZA_E); x = mz(A, B_, u) + V(-.55, .10, 0)*math.sin(math.pi*u)
        else: u = min(1, (t - REBOTA)/(AGARRA - REBOTA)); x = mz(B_, V(.50, 1.50, .45), suave(u)*.5 + u*.5) + V(.95, .45, 0)*math.sin(math.pi*u)
        q[:] = (1.0 if t < AGARRA - .06 else 1 - suave((t - AGARRA + .06)/.06), *x, .30*math.sin(9*t), 1, .20 + .2*math.cos(7*t), 2600*(t - LANZA_E))
    else: q[0] = 0
def fx_volador(t, W, pos):
    d = junta(polvo(t, .62, V(0, .05, 0), 5, 1.3, .5, abre=.8), aro_(t, .60, V(0, .02, 0), 1.2, .4, .3, 'OndaP'))
    for i, g in enumerate(G_VOL): x = V((-.52, .86)[i], (1.35, 1.72)[i], (3.0, 2.9)[i]); d.update(junta(estallido(t, g, x, .85, .22, i, nom='ChoqueV'), esquirlas(t, g, x, (0, .5, (1.2, -1.2)[i]), 7, 7*i, .38, 2.2, sem=i)))
    if LANZA_E + .02 < t < AGARRA: d['Onda'] = (centro_e(W, pos), W['Escudo'] @ rx(math.pi/2), V(.62, .5, .62)*tramo(t, LANZA_E + .02, AGARRA, .08, .1))
    return junta(d, estallido(t, 1.85, V(.50, 1.50, .55), .70, .20, .2), aro3(t, 1.85, V(.50, 1.50, .55), .9, .3, 2))

T_TES, G_TES = 3.70, 2.72
def _testudo():
    """La tortuga: rodilla en tierra detrás del escudo, un domo de luz encima, y cuando nadie lo espera, revienta hacia afuera."""
    a = GU(arma=0, cadera=(0, -.46, -.02), torso=(22, 0, 0), giro=(10, -12, 0), cabeza=(-10, 10, 0), pieD=pie(.03, 0, .32, 0, 6), pieI=pie(-.05, 0, -.36, 52, -20), manoI=baston(-.62, 1.355, .02), **{**escu((.150, .98, .74), (.04, .16, 1), (-1, .05, .08), polo=(1, -.3, 0)), 'golilla': .1, 'parpadoD': .55, 'parpadoI': .55}); b = con(a, cadera=(0, -.52, -.03), torso=(28, 0, 0), cabeza=(2, 10, 0), parpadoD=.75, parpadoI=.75); p_ = con(b, cadera=(0, -.56, -.04), torso=(32, 0, 0), parpadoD=.3, parpadoI=.3, brasas=.6)
    h = CA(casco=(1, 1), golilla=1.0, llamas=(0,)*7, brasas=1.0, cabeza=(-14, 0, 0), torso=(-10, 0, 0), boca=36, cadera=(0, .02, .06), pieD=pie(.08, 0, .26, 0, 14), pieI=pie(-.08, 0, -.12, 0, -26), escudo=(.6, .1, .8)); r = con(h, torso=(2, 0, 0), cadera=(0, -.07, .06), cabeza=(-6, 0, 0), boca=8, golilla=.7, alaD=(.7, .2, -1, 0, .55), alaI=(.7, .2, -1, 0, .55))
    def suma(p, t):
        for g in (1.05, 1.42, 1.66, 2.02): q = campana(t, g, .09); p['cadera'][2] -= .03*q; p['torso'][0] += 3*q; p['manoD'][2] -= .03*q
        p['cadera'][0] += .010*math.sin(90*t)*tramo(t, 2.20, 2.66, .3, .02)
    return claves([(0, G0()), (.42, a), (.80, b), (2.10, b), (2.58, p_), (G_TES, h), (2.95, h), (3.25, r), (T_TES, G0())], suma=suma, atraso=dict(cadera=0, manoD=0, manoI=0))
def fx_testudo(t, W, pos):
    d = polvo(t, .40, V(0, .05, 0), 6, 1.4, .5, abre=.8) if t < 1.2 else {}; k = suave((t - .55)/.30)*(1 - suave((t - 2.66)/.10)); p = .5 + .5*math.sin(TAU*1.6*t)
    if k > .01: d['Domo'] = (V(0, .02, .16), ry(.5*t), V(1.32, 1.72, 1.32)*(k*(1 + .02*p) if t < 2.2 else mz(1, .62, suave((t - 2.2)/.45))*k))
    for i, (g, x) in enumerate(((1.05, V(.5, 1.3, 1.15)), (1.42, V(-.7, 1.0, 1.05)), (1.66, V(.1, 1.75, .60)), (2.02, V(.9, .8, .75)))): d.update(junta(estallido(t, g, x, .50, .18, i), esquirlas(t, g, x, (0, .6, 1), 5, 5*(i % 2), .3, 1.8, sem=i)))
    return junta(d, aro_(t, G_TES, V(0, .03, .1), 3.4, .60, .5, 'Onda', 1.6), aro_(t, G_TES + .02, V(0, .03, .1), 2.9, .75, .4, 'OndaP', 1.4), estallido(t, G_TES, V(0, 1.2, .35), 2.0, .28, .2, nom='ChoqueV'), esquirlas(t, G_TES, V(0, 1.2, .4), (0, 1, .6), 14, 0, .6, 4.2, sem=9), plumas(t, G_TES, V(0, 1.6, .2), 10, .84, 5, 1.8), grito(t, (G_TES, G_TES + .12, G_TES + .24), W, pos, 1.1, .5), grieta(t, G_TES, V(0, .015, .15), 1.5, .90))

T_CAN, G_CAN = 6.20, 3.80; PRENDE = tuple(1.10 + .34*i for i in range(7)); BARRE_T = (4.10, 5.30); R_RAYO = 3.3
def rayo_ang(t): return mz(-46, 46, suave((t - BARRE_T[0])/(BARRE_T[1] - BARRE_T[0])))
def _canto():
    """El canto del alba. La cresta se enciende punta por punta (se puede contar); cuando arde entera, canta, sale el sol, y con el escudo de
    espejo barre el campo con un rayo."""
    a = GU(arma=0, manoI=baston(-.78, 1.355, .20), casco=(0, 0), torso=(6, 0, 0), giro=(2, -6, 0), cadera=(0, -.05, 0), cabeza=(12, 6, 0), golilla=.1, **escu((.70, 1.26, .26), (.70, .04, .70), (-.10, -.70, .60), polo=(1, -.2, -.6)), pieD=pie(.05, 0, .16, 0, 18), pieI=pie(-.05, 0, -.06, 0, -24)); m1 = con(a, torso=(0, 0, 0), cabeza=(4, 0, 0), golilla=.35, cadera=(0, -.02, 0), respira=.8, manoI=lanza((-.90, 1.48, .22), (-.04, 1, .04), (-.4, .05, .8)), manoD=mano((.84, 1.30, .28), (0, .95, .1), (.6, -.1, .7), 1.0, 'R', polo=(1, -.4, -.5)), escudo=(.75, .1, .3), alaD=(.45, .1, -1, 0, .55), alaI=(.45, .1, -1, 0, .55)); NO = (0,)*7
    m2 = CA(cabeza=(20, 0, 0), torso=(16, 0, 0), cadera=(0, -.14, -.04), giro=(4, 0, 0), boca=0, golilla=.55, llamas=NO, alaD=(.75, .5, -1, -.5, .55), alaI=(.75, .5, -1, -.5, .55), manoD=mano((.86, 1.18, .34), (0, .95, 0), (.7, -.35, .4), 1.0, 'R', polo=(1, -.42, -.55)), manoI=lanza((-.88, 1.24, .34), (-.06, 1, .10), (-.7, -.35, .4), polo=(1, -.42, -.55)), respira=3.2, parpadoD=.8, parpadoI=.8); h = CA(cabeza=(-34, 0, 0), torso=(-15, 0, 0), boca=42, llamas=NO, cadera=(0, .035, .04), parpadoD=.80, parpadoI=.80)
    q = CA(**{**dict(cabeza=(-10, 0, 0), torso=(-4, -8, 0), boca=10, llamas=NO, parpadoD=.30, parpadoI=.30, alaD=(.55, .3, -1, -.3, .5)), **escu((.34, 1.76, .80), (-.70, -.42, 1), (-1, .10, -.50), polo=(1, -.3, .1), recto=0.0)}); q2 = con(q, torso=(-4, 10, 0), cabeza=(-10, 10, 0), **escu((.44, 1.76, .76), (.70, -.42, 1), (-1, .10, .50), polo=(1, -.3, .1), recto=0.0)); z = GU(arma=0, manoI=baston(-.74, 1.355, .24), casco=(0, 0), torso=(14, 0, 0), cadera=(0, -.10, 0), cabeza=(14, 6, 0), golilla=.1, boca=14, parpadoD=.7, parpadoI=.7)
    def suma(p, t):
        for i in range(7): p['llamas'][i] = suave((t - PRENDE[i])/.10)*(1 + .55*campana(t, PRENDE[i] + .08, .14))*(1 - suave((t - 5.42 - .03*i)/.16))*(1 + .30*tramo(t, G_CAN - .05, 5.2, .1, .3))
        for g in PRENDE: k = campana(t, g + .03, .10); p['cabeza'][0] -= 5*k; p['cadera'][1] += .018*k; p['golilla'][0] += .05*k
        k = tramo(t, G_CAN, 4.02, .06, .1); p['cabeza'][1] += 2.2*math.sin(60*t)*k; p['boca'][0] += 5*math.sin(48*t)*k; p['asoma'][1] = .03*k
    return claves([(0, G0()), (.55, a), (1.05, a), (2.20, m1), (3.10, con(m1, golilla=.6, alaD=(.6, .1, -1, 0, .55), alaI=(.6, .1, -1, 0, .55))), (3.52, m2), (3.68, con(m2, cadera=(0, -.16, -.05))), (G_CAN, h), (4.02, h), (BARRE_T[0] + .04, q), (4.55, mezcla(q, q2, .30)), (4.90, mezcla(q, q2, .74)), (BARRE_T[1], q2), (5.62, z), (5.80, z), (T_CAN, G0())], suma=suma, atraso=dict(manoD=0, escudo=0, casco=0))
def fx_canto(t, W, pos):
    d = {}
    for i, g in enumerate(PRENDE): d.update(brillo(t, g, puntas(pos, i), i % 4, .9, .30))                          # cada punta que prende, un fogonazo
    d.update(brasitas(t, PRENDE[0], 5.3, lambda i: puntas(pos, i), 10, .95, 1.0)); s = suave((t - (G_CAN - .06))/.42)*(1 - suave((t - 5.30)/.40))
    if s > .01: y = mz(-.6, 2.35, suave((t - G_CAN + .10)/.55)) - 2.6*suave((t - 5.30)/.45); c = V(0, y, -1.75); d['SolN'] = (c, I3, 1.38*s); d['SolR'] = (c - V(0, 0, .04), rz(.35*t), 1.38*s*(1 + .04*math.sin(11*t)))
    d.update(grito(t, (G_CAN, G_CAN + .13, G_CAN + .26), W, pos, 1.6, .62)); d.update(aro_(t, G_CAN, V(0, .03, 0), 2.6, .55, .3)); d.update(plumas(t, G_CAN + .02, V(0, 1.9, 0), 8, 1.4, 6, 1.6))
    if BARRE_T[0] < t < BARRE_T[1] + .08:
        k = tramo(t, BARRE_T[0], BARRE_T[1] + .08, .07, .08); c = centro_e(W, pos); en = lambda t_: V(math.sin(math.radians(rayo_ang(t_)))*R_RAYO, 0, math.cos(math.radians(rayo_ang(t_)))*R_RAYO); x = en(t) + V(0, .06, 0); d['Rayo'] = (c, lleva(Z_, uni(x - c)) @ rz(6*t), V(k, k, np.linalg.norm(x - c))); d['Quema'] = (x, ry(5*t), 1.25*k); d.update(brillo(t, BARRE_T[0] - .02, c, 3, 2.0, .35))
        for i in range(6):
            t1 = t - .12 - .13*i
            if t1 > BARRE_T[0]: d[f'Flama{i}'] = (en(t1) + V(0, .02, 0), ry(i + 3*t), (1 - i/7)*k*(1 + .15*math.sin(17*t + i)))
        n = int((t - BARRE_T[0])/.30); d.update(esquirlas(t, BARRE_T[0] + .30*n - .001, en(BARRE_T[0] + .30*n), (0, 1.4, .3), 8, 0, .30, 1.8, sem=n))
    if t > 5.42: d.update(humo(t, 5.45, pos['Cabeza'] + V(0, .45, 0), 6, .9, .60, .6, .3, nom='Polvo'))
    return d

T_FUR, G_FUR = 2.70, (.42, .68, .94, 1.34)
def _furia():
    """Golpea el escudo con la lanza: tac, tac, tac. A la cuarta, arde."""
    a = GU(arma=0, manoI=lanza((-.42, 1.62, .72), (.55, .55, .55), (.35, .25, .75), polo=(1, -.4, -.2)), torso=(2, -10, 0), giro=(3, -18, 0), cabeza=(-4, 20, 0), **{**escu((.360, 1.440, .580), (-.10, .10, 1), (-1, .04, .10)), 'golilla': .4}); b = con(a, manoI=lanza((-.20, 1.54, .84), (.75, .20, .55), (.35, .25, .75), polo=(1, -.4, -.1)), torso=(8, 2, 0), cadera=(0, -.12, .02), cabeza=(2, 14, 0)); s = GU(arma=0, manoI=lanza((-.70, 1.40, .40), (-.1, .9, .4), (.2, -.1, 1)), torso=(26, 0, 0), cadera=(0, -.24, -.02), cabeza=(16, 6, 0), golilla=.1, giro=(8, -10, 0)); h = CA(casco=(1, 1), cabeza=(-26, 0, 0), torso=(-13, 0, 0), boca=42, golilla=1.0, cadera=(0, .02, .04)); g = GU(golilla=.7, boca=14, torso=(12, -4, 0))
    def suma(p, t): p['cabeza'][1] += 2.0*math.sin(70*t)*tramo(t, G_FUR[3], 2.05, .05, .3); p['llamas'][:] = suave((t - G_FUR[3] + .04)/.10)*(1 - suave((t - 2.38)/.30))*(1.25 + .25*campana(t, G_FUR[3] + .08, .25)); p['brasas'][0] = 1.2*suave((t - .94)/.3)*(1 - suave((t - 2.40)/.28))
    return claves([(0, G0()), (.30, a), (G_FUR[0], b), (.55, a), (G_FUR[1], b), (.81, a), (G_FUR[2], b), (1.16, s), (1.26, s), (G_FUR[3], h), (1.95, h), (2.30, g), (T_FUR, G0())], suma=suma, atraso=dict(manoI=0, arma=0))
def fx_furia(t, W, pos):
    d = {}
    for i, g in enumerate(G_FUR[:3]): x = centro_e(W, pos) + V(-.10, .10, .26); d.update(junta(estallido(t, g, x, .55 + .1*i, .18, i), esquirlas(t, g, x, (0, .5, 1), 6, 6*(i % 2), .3, 1.8, sem=i), aro3(t, g, x, .8 + .15*i, .26, i)))
    g = G_FUR[3]; return junta(d, estallido(t, g, pos['Cabeza'] + V(0, .3, 0), 1.7, .28, .2, nom='ChoqueV'), aro_(t, g, V(0, .03, 0), 2.6, .55, .4), aro_(t, g, V(0, .03, 0), 2.2, .7, .4, 'OndaP'), grito(t, (g, g + .14, g + .28), W, pos, 1.2, .55) if t > 1.25 else {}, brasitas(t, g, 2.5, lambda i: puntas(pos, i), 10, 1.0, 1.2), grieta(t, g, V(0, .015, 0), 1.2, 1.0), plumas(t, g, V(0, 1.7, 0), 8, 1.2, 5, 1.6))

# ------------------------------------------------------------------------------ cuando le pegan
T_IMP = .62
def _impacto(): h = GU(torso=(-8, 12, -4), giro=(-3, -20, -3), cadera=(.02, -.10, -.15), cabeza=(8, 22, -8), **{**escu((.380, 1.500, .440), (.20, .20, 1), (-1, .06, .20)), 'golilla': .6, 'parpadoD': .85, 'parpadoI': .85, 'boca': 14}, manoI=lanza((-.66, 1.98, -.22), (.30, -.05, 1), (-.10, 1, -.10), inv=True, polo=(1, -.2, -.6))); return claves([(0, G0()), (.07, h), (.17, con(h, cadera=(.02, -.12, -.17))), (.36, mezcla(h, G0(), .7)), (T_IMP, G0())], ritmo=.3)
def fx_impacto(t, W, pos): c = centro_e(W, pos) + V(0, .05, .24); return junta(estallido(t, .02, c, .70, .20), esquirlas(t, .02, c, (0, .7, .6), 9, 0, .40, 2.2), aro3(t, .02, c, .9, .28), plumas(t, .04, V(0, 1.6, .2), 3, .46, 6, .9))
T_FUE = 3.00
def _fuerte():
    """Sale despedido, cae sentado y el casco le queda girando como un trompo."""
    a = GU(arma=0, torso=(-16, 6, 0), giro=(-10, -10, 0), cadera=(0, -.02, -.20), cabeza=(-20, 10, 0), golilla=.9, boca=30, parpadoD=0, parpadoI=0, ojo=1.06, manoI=lanza((-.98, 1.80, -.02), (-.3, .9, .3), (-.8, .4, .3), polo=(1, -.3, -.4)), manoD=mano((.96, 1.84, .10), (0, .9, -.2), (.8, .4, .3), 1.0, 'R', polo=(1, -.3, -.4)), escudo=(.7, .3, .6)); fl = con(a, raiz=(0, .36, -.55), raiz_g=(-24, 0, 0), pieD=pie(.04, .10, .34, 0, 8, -40, -10, 1), pieI=pie(-.04, .20, .26, 0, -8, -30, -10, 1)); se = con(a, raiz=(0, 0, -.95), raiz_g=(0, 0, 0), cadera=(0, -.76, -.16), giro=(-20, 0, 0), torso=(6, 0, 0), cabeza=(12, 0, 0), pieD=pie(.10, .02, .42, 0, 26, -34, -14), pieI=pie(-.10, .02, .44, 0, -26, -34, -14), golilla=.3, boca=8, manoI=lanza((-.80, .92, -.30), (-.92, .16, .40), (-.3, -.8, -.2), polo=(1, .2, -.6)), manoD=mano((.78, .62, -.24), (0, .3, 1), (.3, -.9, -.2), .1, 'R', polo=(1, .2, -.6)), escudo=(.8, .5, .2), recto=0.0, parpadoD=.5, parpadoI=.2)
    s2 = con(se, cabeza=(6, 0, 10), torso=(9, 0, 4)); st = con(s2, cabeza=(10, 0, 0), manoD=mano((.46, 1.60, .34), (-.6, .7, .2), (-.6, .7, .3), .1, 'R', polo=(1, -.2, -.2)), escudo=(1.0, .1, -.25)); up = GU(arma=0, raiz=(0, 0, -.55), manoI=baston(-.72, 1.355, .30), cadera=(0, -.34, .02), torso=(30, 0, 0), giro=(8, -6, 0), cabeza=(-14, 0, 0), pieD=pie(.02, 0, .26, 0, 6)); u2 = MEDIA(raiz=(0, 0, -.26), pieD=pie(.02, .10, .20, 0, 6, 10))
    def suma(p, t):
        k = min(1, max(0, (t - .10)/1.66)); g = 1440*(1 - (1 - k)**2.2)
        if .10 < t < 1.80: p['capacete'][:] = (7*math.sin(9*t)*(1 - k), g % 360 - (360 if g % 360 > 180 else 0), 9*math.cos(8*t)*(1 - k) + 6*k)
        elif 1.80 <= t < 1.92: p['capacete'][:] = (0, 0, 6*(1 - (t - 1.80)/.12))
        else: p['capacete'][:] = 0
        w = tramo(t, .62, 1.70, .1, .2); p['cabeza'][2] += 7*math.sin(8*t)*w; p['torso'][2] += 4*math.sin(8*t - .7)*w
    return claves([(0, G0()), (.10, a), (.28, fl), (.50, se), (.62, con(se, cadera=(0, -.70, -.16))), (.76, se), (1.10, s2), (1.55, se), (1.80, st), (1.92, con(st, cabeza=(16, 0, -6))), (2.15, up), (2.45, u2), (T_FUE, G0())], suma=suma, atraso=dict(capacete=0, raiz=0, raiz_g=0, cadera=0))
def fx_fuerte(t, W, pos): c = V(0, 1.35, .45); return junta(estallido(t, .02, c, 1.4, .26, .2, nom='ChoqueV'), esquirlas(t, .02, c, (0, .7, 1), 10, 0, .5, 3.0), polvo(t, .49, V(0, .06, -1.0), 9, 1.8, .7, abre=1.0) if t > .3 else {}, aro_(t, .50, V(0, .03, -1.0), 1.7, .45, .3, 'OndaP'), plumas(t, .06, V(0, 1.6, .1), 6, 1.4, 5, 1.5), plumas(t, .52, V(0, .9, -.9), 6, 1.4, 7, 1.2, 6), vueltas(t, .70, 1.80, pos['Cabeza'] + V(0, .72, 0)), estallido(t, 1.80, pos['Cabeza'] + V(.30, .25, .1), .45, .16, .3) if t > 1.7 else {})
T_ATU = 2.40
def p_aturdido(t):
    """Mareado: el casco de lado, colgado de la lanza, viendo pollitos."""
    a = TAU*t/T_ATU; s, c = math.sin(a), math.cos(a); return GU(**{**dict(arma=0, manoI=baston(-.70 + .02*s, 1.355, .30, (-.10 - .05*s, 1, -.06)), cadera=(.05*s, -.17 + .02*math.cos(2*a), .02*c), giro=(6 + 3*c, -6, 5*s), torso=(13 + 4*c, 0, 6*math.sin(a - .5)), cabeza=(15 + 6*math.cos(a - .6), 0, 13*math.sin(a - .8)), parpadoD=.72, parpadoI=.46, cenoD=-6, cenoI=-6, casco=(.8, .75), capacete=(8, -16 + 5*s, 15), golilla=.05, boca=9 + 4*s, cresta=(.55, 4*s), mirada=(6*c, 5*s)), **escu((.740, 1.05, .20), (.85, .02, .45), (0, -.95, .30), polo=(1, -.1, -.5), recto=1.0)})
def fx_aturdido(t, W, pos): c = pos['Cabeza'] + V(0, .74, 0); g = lambda i: TAU*(2*t/T_ATU + i/5); return {f'Vuelta{i}': (c + V(math.cos(g(i))*.64, .07*math.sin(TAU*3*t/T_ATU + i*2), math.sin(g(i))*.64), ry(-g(i)), 1.1) for i in range(5)}

T_VIC = 5.2
def _victoria():
    """Abre el casco, levanta la lanza tres veces con su tropa y canta cortito, como quien no quiere."""
    a = B0(cabeza=(-10, 0, 0), torso=(-7, 0, 0), manoI=baston(y=1.36)); u = con(a, manoI=lanza((-.70, 2.06, .20), (-.04, 1, .05), (.1, .5, .8), polo=(1, -.3, -.3)), cadera=(0, .04, 0), torso=(-10, 0, 0), cabeza=(-16, 0, 0), boca=32, golilla=.8, alaI=(.35, .2, -1, -.1, .5)); d = con(a, manoI=lanza((-.68, 1.70, .26), (-.04, 1, .05), (.15, .2, .9), polo=(1, -.4, -.3)), cadera=(0, -.05, 0), torso=(0, 0, 0), cabeza=(-6, 0, 0), golilla=.4); K = [(0, P0()), (.45, d)]
    for i in range(3): K += [(.66 + .42*i, u), (.88 + .42*i, d)]
    ca = CA(llamas=(0,)*7, boca=0, cabeza=(14, 0, 0), torso=(10, 0, 0), cadera=(0, -.08, 0), alaD=(.7, .3, -1, -.3, .55), alaI=(.7, .3, -1, -.3, .55), golilla=.4); h = CA(llamas=(0,)*7, cabeza=(-30, 0, 0), torso=(-14, 0, 0), boca=40, parpadoD=.9, parpadoI=.9)
    return claves(K + [(2.30, ca), (2.55, h), (3.35, h), (3.70, B0(cabeza=(-6, 0, 0), torso=(-6, 0, 0), golilla=.3)), (4.10, B0(cabeza=(4, -30, 0), cejaI=.16, parpadoD=.5)), (T_VIC, P0())], suma=lambda p, t: mas(p, cabeza=(0, 2*math.sin(55*t)*tramo(t, 2.58, 3.30), 0)))
def fx_victoria(t, W, pos): return junta(*[grito(t, (.66 + .42*i,), W, pos, .7, .36) for i in range(3)], *[brillo(t, .66 + .42*i, en_l(W, pos, 1.42), i, 1.0, .3) for i in range(3)], grito(t, (2.56, 2.74, 2.92), W, pos, 1.1, .6) if t > 2.4 else {}, plumas(t, 2.58, V(0, 1.8, 0), 8, 1.8, 5, 1.4))

T_MUE = 5.60; Y_MUE = -.76; ESC_MUE = V(.69, .10, -.36)
def _muerte():
    """Con el escudo o sobre el escudo: aguanta de pie lo que puede, saluda, y cae sobre él."""
    a = GU(torso=(-14, 8, 0), giro=(-8, -14, 0), cadera=(0, -.05, -.18), cabeza=(-18, 14, 0), boca=26, golilla=.7, parpadoD=.05, parpadoI=.05, ojo=1.05); b = GU(arma=0, manoI=baston(-.62, 1.355, .34, (-.04, 1, -.05)), torso=(28, 0, 4), giro=(8, -6, 2), cadera=(.02, -.20, -.06), cabeza=(26, 4, 6), golilla=.05, boca=12, parpadoD=.60, parpadoI=.60, cresta=(.5, 0), casco=(.55, .35), **escu((.80, 1.02, .16), (.9, .02, .4), (0, -.95, .3), polo=(1, -.1, -.5)))
    k = con(b, cadera=(0, -.50, -.02), torso=(20, 0, 0), giro=(6, 0, 0), cabeza=(14, 0, 0), pieD=pie(.04, 0, .30, 0, 8), pieI=pie(-.04, 0, -.40, 56, -14), casco=(0, 0), manoI=baston(-.56, 1.355, .36)); sa = con(k, cabeza=(-4, 0, 0), torso=(2, 0, 0), manoD=mano((.330, 1.720, .30), (-.2, .95, .1), (-.75, .60, .15), .06, 'R', polo=(1, -.1, .1)), cenoD=-6, cenoI=-6, cejaD=.14, cejaI=.14, parpadoD=.42, parpadoI=.42, boca=0, cresta=(.7, 0)); ti = con(sa, torso=(-12, 0, 0), giro=(-8, 0, 0), cabeza=(-20, 0, 6), parpadoD=.85, parpadoI=.85, cadera=(0, -.44, -.14), manoI=baston(-.70, 1.30, .22, (-.30, 1, -.10)))
    BR = lambda sg, g: mano((sg*.98, 1.44, -.12), (0, .3, .9), (sg*.85, -.4, .1), g, 'T', polo=(1, 0, -.4)); LD = con(None, raiz=(.12, Y_MUE, -.34), raiz_g=(-88, -55, 0), giro=(0, 14, 0), torso=(-4, 6, 0), cabeza=(14, 34, 4), suelta=1.0, golilla=.25, boca=14, parpadoD=1, parpadoI=1, cresta=(.35, 0), cola=(-30, 26, 0), tela=(.4, 60), pieD=pie(.10, .06, .10, 0, 26, 14, 10, 1), pieI=pie(-.10, .10, .22, 0, -22, 8, 8, 1), casco=(0, 0), cejaD=.05, cejaI=.05, cenoD=-8, cenoI=-8, manoD=mano((.300, 1.470, .640), (.25, .95, .10), (-.93, .30, -.10), .12, 'T', polo=(1, -.75, .10)), manoI=BR(-1, .15), alaD=(.10, 0, -1, -.1, .5), alaI=(.8, .15, -1, 0, .5))          # muere con la mano en el pecho, y así se ve el escudo que lo lleva
    ho = con(LD, raiz=(.12, Y_MUE + .10, -.33), cabeza=(24, 26, 4)); th = con(LD, manoI=mano((-.62, 1.66, .56), (-.1, 1, .1), (.55, .1, .8), 1.0, 'T', polo=(1, -.4, 0), pulgar=0), cabeza=(26, 24, 0), parpadoD=.55, parpadoI=.98); fi = con(LD, casco=(1, 1), cabeza=(14, 38, 6))
    return claves([(0, G0()), (.14, a), (.34, con(a, cadera=(.03, -.10, -.22), torso=(-8, 0, 6))), (.80, b), (1.35, k), (1.62, k), (2.10, sa), (2.70, sa), (3.05, ti), (3.45, LD), (3.58, ho), (3.72, LD), (4.10, LD), (4.40, th), (4.72, th), (4.95, LD), (5.08, fi), (T_MUE, fi)], suma=_muerte_suma, atraso=dict(raiz=0, raiz_g=0, cadera=0, escL=0, lanL=0, casco=0))
def _muerte_suma(p, t):
    q = p['escL']; p['mundo'][0] = 1
    if t < 1.36: q[0] = 0
    elif t < 1.80: u = (t - 1.36)/.44; q[:] = (suave(u*8), *(mz(V(.80, 1.02, .16), ESC_MUE, suave(u)) + V(.25, .12, -.10)*math.sin(math.pi*u)), *uni(mz(V(.9, .02, .4), V(0, 1, .02), suave(u*1.15))), 20)
    else: v_ = t - 1.80; q[:] = (1, ESC_MUE[0], ESC_MUE[1] + .04*abs(math.sin(16*v_))*math.exp(-6*v_), ESC_MUE[2], .10*math.sin(20*v_)*math.exp(-5*v_), 1, .08*math.cos(20*v_)*math.exp(-5*v_), 20)
    q = p['lanL']
    if t < 3.06: q[0] = 0
    else: u = min(1, (t - 3.06)/.56); an = 1.53*u*u; b = max(0, t - 3.62); q[:] = (suave(u*8), -.70 - .62*u, mz(1.30, .05, u*u) + .10*abs(math.sin(13*b))*math.exp(-6*b)*(b > 0), .22 - .32*u, -.30 - .25*u, max(.02, math.cos(an)), .84*math.sin(an) + .001, 40*u)
def fx_muerte(t, W, pos): return junta(estallido(t, .02, V(0, 1.35, .45), 1.3, .25, .2, nom='ChoqueV'), plumas(t, .05, V(0, 1.7, .1), 6, 1.6, 5, 1.4) if t < 3 else plumas(t, 3.46, V(.5, .8, -.6), 10, 2.0, 9, 1.5, 0, .9), polvo(t, 1.34, V(-.1, .05, -.3), 5, 1.1, .5, abre=.6) if t < 1.79 else polvo(t, 1.80, ESC_MUE, 6, 1.2, .55, abre=.8) if t < 3.0 else polvo(t, 3.44, V(.5, .06, -.6), 10, 1.8, .8, abre=1.1), aro_(t, 3.44, V(.45, .03, -.55), 1.9, .5, .4, 'OndaP'), estallido(t, 5.07, pos['Cabeza'] + V(0, .3, .1), .45, .18, .3) if t > 5 else {})
T_DER = 3.6; _MU = {}
def p_derrotado(t):
    """Tendido sobre su escudo. Respira apenas."""
    if 'f' not in _MU: _MU['f'] = _muerte()
    p = _MU['f'](T_MUE); b = .5 - .5*math.cos(TAU*t/T_DER); mas(p, respira=.5*b - .1, torso=(-1.0*b, 0, 0)); return p

T_APA, G_APA = 3.20, 1.46
def _aparecer():
    """Vuelve como vino al mundo: de un huevo. Tres sacudidas, una grieta y sale con los brazos en alto."""
    a = GU(arma=0, cadera=(0, -.62, 0), torso=(52, 0, 0), giro=(24, 0, 0), cabeza=(50, 0, 0), manoI=lanza((-.34, 1.30, .30), (-.04, 1, -.06), (.3, .1, .9), polo=(1, -.3, -.6)), **{**escu((.36, .90, .42), (.35, .05, 1), (-.7, -.4, .3), polo=(1, 0, -.4)), 'golilla': 0, 'parpadoD': 1, 'parpadoI': 1, 'casco': (0, 0), 'pieD': pie(.0, 0, .05, 0, 10), 'pieI': pie(0, 0, -.05, 0, -10), 'cola': (-40, 0, 0), 'tela': (.9, 40), 'tam': .56}); NO = (0,)*7; h = CA(llamas=NO, cabeza=(-22, 0, 0), boca=40, raiz=(0, .30, 0), pieD=pie(.02, -.05, .02, 0, 10, 30, 20, 1), pieI=pie(-.02, -.05, -.02, 0, -10, 30, 20, 1))
    la = CA(llamas=NO, cadera=(0, -.24, 0), torso=(10, 0, 0), cabeza=(-12, 0, 0), boca=20, golilla=.7, manoD=mano((.96, 1.52, .20), (0, .96, -.1), (.9, 0, .2), 1.0, 'R', polo=(1, -.42, -.55)), manoI=lanza((-1.00, 1.50, .22), (-.06, 1, .05), (-.9, 0, .2), polo=(1, -.42, -.55))); sh = B0(cabeza=(0, 0, 0), torso=(-2, 0, 0)); s1, s2 = con(sh, cabeza=(4, 26, 8), golilla=.5), con(sh, cabeza=(4, -26, -8), golilla=.5)
    return claves([(0, con(a, tam=.01)), (.09, con(a, tam=.01)), (.20, a), (1.30, a), (G_APA - .05, con(a, cadera=(0, -.68, 0), tam=.54)), (1.54, mezcla(a, h, .7)), (1.64, h), (1.84, la), (2.02, con(la, cadera=(0, -.18, 0))), (2.40, sh), (2.52, s1), (2.62, s2), (2.72, s1), (2.82, sh), (T_APA, P0())], atraso=dict(raiz=0, cadera=0, tam=0))
def fx_aparecer(t, W, pos):
    d = {}; g = G_APA; sac = sum(math.sin(46*(t - s))*campana(t, s + .10, .16)*k for s, k in ((.42, .7), (.78, 1.0), (1.10, 1.4))); k = suave(t/.16)*(1 + .16*campana(t, .18, .14))
    if t < g: R_ = rz(.075*sac); d['HuevoA'] = (V(.03*sac, 0, 0), R_, V(1, 1, 1)*k); d['HuevoB'] = (V(.03*sac, 0, 0) + R_ @ (V(0, 1.42*.92 + .10, 0)*k), R_ @ rx(.03*sac), V(1, 1, 1)*k)
    else:
        u = t - g; az = random.Random(3); d['HuevoB'] = (V(.4*u, 1.41 + 5.0*u - 5.2*u*u, -1.6*u), rx(-5*u) @ rz(2*u), 1.0*(1 - suave((u - .60)/.25)))
        if u < .42: d['HuevoA'] = (V(0, 0, 0), I3, V(1 + .30*u, 1 - 1.4*u, 1 + .30*u)*(1 - suave((u - .22)/.20)))
        for i in range(9):
            a = TAU*i/9; v = V(math.cos(a)*az.uniform(1.4, 2.8), az.uniform(1.6, 3.6), math.sin(a)*az.uniform(1.4, 2.8)); x = V(math.cos(a)*.9, .9, math.sin(a)*.9) + v*u - V(0, 5.2*u*u, 0); x[1] = max(.04, x[1]); d[f'Trozo{i}'] = (x, rx(8*min(u, .7) + i) @ rz(6*min(u, .7)), 1.5*(1 - suave((t - 2.4 - .03*i)/.3)))
        if t < 2.74: b = max(0, t - 2.52); d['Trozo8'] = (pos['Cabeza'] + W['Cabeza'] @ V(.10, .62, -.02) + V(1.4, 1.2, .3)*b - V(0, 6, 0)*b*b, W['Cabeza'] @ rx(.2) @ rz(.3 + 9*b), 1.35)          # un pedazo le queda de sombrero hasta que se sacude
    return junta(d, polvo(t, .02, V(0, .06, 0), 7, 1.6, .55, abre=1.0) if t < 1 else polvo(t, 1.83, V(0, .06, 0), 8, 1.7, .6, abre=1.1), *[brillo(t, s + .05, V(.45*(-1)**i, 1.6 + .2*i, .85), i, .9, .3) for i, s in enumerate((.42, .78, 1.10))], estallido(t, g, V(0, 1.4, 0), 2.4, .30, .2, nom='ChoqueV'), aro_(t, g, V(0, .03, 0), 2.8, .55, .8), grito(t, (1.62, 1.78), W, pos, 1.0, .5) if t > 1.5 else {}, plumas(t, g + .05, V(0, 1.9, 0), 10, 1.55, 5, 1.7))
