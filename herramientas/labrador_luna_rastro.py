"""El Labrador de Rastreador: detective de comida. Todo rastro termina en una cocina, y si no, lo sigue hasta que termine.

Lleva tres armas, y las tres están mordidas: el trabuco, que dispara galletas duras; las bizcocheras, dos pistolas con la cacha de hueso y el tambor de galleta; y el largo, que
tiene por mira su lupa. Lo que cambia con ellas va con «_r» (trabuco o largo, que se toman igual) y «_p» (bizcocheras). Las habilidades son las del Beagle, con los tiempos de
habilidades.json: los tiros entran a los 0,20 s; Ráfaga, cuatro desde los 0,15 cada 0,15; Aliento de dragón, a los 0,30; Lluvia de plomo, cinco desde los 0,20 cada 0,20; Doble
Eagle, seis cada 0,12; Danza de plomo, ocho cada 0,25 mientras gira. El Tiro a la cabeza se apunta antes (Apunta).

El manejo de las armas es el que aprendió del Golden. Lo suyo: las levanta más bajo, con la guata de apoyo; después de cada tiro se relame; y nunca guarda el arma sin olerle la boca.
"""
from labrador_luna_clips import *
import labrador_luna_clips as C, labrador_luna_pelea as LP
from labrador_luna_pelea import PE, TG, migas
RA = copia('golden_retriever_rastreador', golden_retriever_clips=GC, golden_retriever_pelea=PE)
tiro, boca_de, fogonazo, humito = RA.tiro, RA.boca_de, RA.fogonazo, RA.humito
CRUZADA = dict(Q=(-.370, .735, .440), eje=(.90, .30, .32), up=(-.36, .86, .36))      # más baja que la del Golden: su hocico es más ancho, y con el cañón parado se lo metía en la cara
def IR(**k): return con(P0(), **{**tiro(**CRUZADA, u2=.440, d2=(-.35, .85, .40), polo=(1.0, .15, -.6), polo2=(1.0, -.6, -.2)), **k})
def p_idle_r(t):
    """Con el trabuco acunado sobre la guata. Huele, se relame, se asoma a mirar el embudo: todavía quedan galletas."""
    q = p_idle(t); p = IR(); b = aire(t, T_IDLE/2, .45); s = S_(t, T_IDLE)
    for a in p:
        if a not in ('manoD', 'manoI', 'desliza', 'rueda', 'dosm', *RA.NO_ES): p[a] = q[a]
    mas(p, manoD=mm(.003*s, .012*b, .006*b), manoI=mm(.003*s, .012*b, .006*b)); return p
def GR(**k):
    """En guardia: patas abiertas y el arma a la altura de la guata, que le sirve de apoyo."""
    return con(GU(), **{**dict(cadera=(0, -.110, 0), giro=(6, -14, 0), torso=(8, -12, 0), cabeza=(0, 18, -3), pieD=pie(.085, 0, .220, 0, 12), pieI=pie(-.105, 0, -.200, 4, -38)), **tiro(**RA.CADERA_), **k})
RA.CRUZADA, RA.IR, RA.p_idle_r, RA.GR = CRUZADA, IR, p_idle_r, GR
I0, R0 = RA.I0, RA.R0
CR2 = dict(u2=.440, d2=(-.35, .85, .40), polo=(1.0, .15, -.6), polo2=(1.0, -.6, -.2))
def p_caminar_r(t): p, u, c, h, st = RA.camina(t, **tiro(CRUZADA['Q'], CRUZADA['eje'], CRUZADA['up'], **CR2)); RA._suma2(p, .012*st, .014*h, -.018*c); return p
def p_correr_r(t):
    """Corre con el trabuco atravesado, para que no se le caiga ni una galleta."""
    p, u, c, h, st = RA.corre(t, **tiro((-.400, .745, .400), (.88, .13, .46), (-.24, .94, .20), u2=.440, d2=(-.55, .75, .30), polo=(1.0, -.2, -.7), polo2=(1.0, -.6, -.2))); RA._suma2(p, .016*st, .026*h, -.030*c); return p
def MO_R(**k):
    """Montado lo lleva en alto, al costado: cruzado, la culata se le metía en la canilla."""
    return RA.monta_(**{**tiro((-.600, 1.140, .330), (-.30, .86, .40), (.2, -.35, .9), u2=None, polo=(1.0, -.3, -.5), w='T'), 'manoD': puño('D', (.170, .930, .520), (-.55, .60, .45), (-.35, -.25, .90), 'T', polo=(1.0, -.4, -.5)), **k})
def SUELTA(**k):
    """Cuando le pegan fuerte abre los brazos: el arma se le va para afuera, lejos de la cara."""
    return GR(**{**tiro((-.610, 1.060, .300), (-.36, .84, .42), (.2, -.35, .9), u2=None, polo=(1.0, -.3, -.5)), 'manoD': palma('D', (.640, 1.180, .260), (.75, .55, .30), (0, -.5, .85), .05), **k})
def p_aterriza_r():
    """Cae, y el trabuco baja con él, lejos del hocico."""
    g = IR(cadera=(.008, -.250, -.040), giro=(19, 0, 0), torso=(13, 0, 0), cabeza=(-10, 0, 0), pieD=pie(.075, 0, .060, 0, 22), pieI=pie(-.075, 0, -.050, 0, -26), parpadoD=.55, parpadoI=.55, boca=10, lengua=(.6, .9), cola=(18, 0, 0), orejaD=(0, 14, 0), orejaI=(0, 14, 0), **tiro((-.400, .600, .520), (.90, .18, .38), (-.30, .90, .30), **CR2))
    return claves([(0, AI_R()), (.080, g), (.140, g), (.30, IR(cadera=(.008, .020, 0), torso=(-5, 0, 0))), (RA.T_ATE, I0())])
AI_R = RA.AI_R
RA.p_caminar_r, RA.p_correr_r, RA.MO_R, RA.p_aterriza_r = p_caminar_r, p_correr_r, MO_R, p_aterriza_r
def rico(f, t0, lados='D'):
    """Lo mismo, y de paso se relame."""
    def g(t): return se_relame(f(t), t, t0, lados, .40)
    return g
def con_galletas(fx, t0, u=1.0, n=3):
    """Con cada tiro vuelan galletas: las que dispara y las que se le caen."""
    def g(t, W, pos):
        c = fijo('ga', t, t0 + .01, boca_de(W, pos, u)); d = {}
        for i in range(n):
            k = (t - t0 - .01*i)/.42
            if 0 < k < 1: d[f'GalletaG{i}'] = (c + V(.10*(i - 1)*k, .10*(i % 2) + .45*k - 1.1*k*k, (.9 - .25*i)*k), ry(7*k + i) @ rx(9*k), .9*nace(k, .10, .30))
        return junta(fx(t, W, pos) if fx else {}, d)
    return g
T_INV = 5.20
def _investiga():
    """Saca la lupa y estudia el piso: una miga. ¿De qué será? Mira para los dos lados, se la come, y caso cerrado."""
    LU = lambda x, y, z: palma('D', (x, y, z), (-.25, -.30, .92), (.90, -.10, .2), .85, 'R', polo=(1.0, -.3, -.5)); LI = lambda **k: con(P0(), **k)
    a = LI(cadera=(.010, -.290, -.020), giro=(14, 6, 0), torso=(26, 8, 0), cabeza=(8, 4, 6), asoma=(.040, -.010), pieD=pie(.120, 0, .200, 0, 24), pieI=pie(-.110, 0, -.120, 18, -28), manoD=LU(.250, .760, .640), boca=0, parpadoI=.85, parpadoD=-.05, cejaD=.12, cenoI=10, alza=(.5, .5), colaF=(.5, 0, 0, 0)); b = con(a, cabeza=(10, -16, -4), manoD=LU(.120, .740, .660), cadera=(-.030, -.300, -.010)); m_ = con(a, cabeza=(12, 2, 0), asoma=(.060, -.020), **{k: v for k, v in ANTOJO.items() if k != 'parpadoI'}, parpadoI=-.06)
    c1 = LI(cadera=(.005, -.140, -.020), torso=(10, 0, 0), cabeza=(-2, 34, 0), manoD=LU(.330, .900, .480), alza=(1, 1), boca=0, mirada=(6, 0)); c2 = con(c1, cabeza=(-2, -34, 0), mirada=(-6, 0)); co = con(a, cabeza=(30, 0, 0), asoma=(.080, -.040), cadera=(.010, -.340, .010), boca=18, parpadoI=.2); mk = LI(cadera=(-.010, -.040, 0), cabeza=(-6, 0, 3), manoD=LU(.420, .960, .420), infla=.7, feliz=1.0, sonrie=(1, 1), boca=0); fin = con(mk, infla=.1, feliz=0, **FELIZ)
    def suma(p, t): k = tramo(t, .55, 1.95, .1, .1); q = tramo(t, 3.62, 4.40, .06, .1); olfatea(p, t, .8*k); menea(p, t, .35 + .65*q, 2.2, 24, 2.5); mas(p, infla=-.3*q*(.5 + .5*math.sin(TAU*t*3)), boca=3*q*max(0, math.sin(TAU*t*3)))
    return claves([(0, P0()), (.50, a), (1.05, b), (1.60, a), (1.95, m_), (2.25, m_), (2.55, c1), (2.80, c1), (3.02, c2), (3.20, c2), (3.45, co), (3.62, mk), (4.30, mk), (4.60, fin), (T_INV, P0())], suma=suma)
def fx_investiga(t, W, pos):
    c = palma_c(W, pos, 'D'); k = tramo(t, .22, 4.75, .12, .12); d = {}
    if k > .02: M = E_['e'].ma['D']; d['LupaG'] = (c, W['ManoD'] @ M_(M['a'], M['d']) @ M_(Y1, V(0, 0, 1)).T, 1.0*k)
    q = tramo(t, .30, 3.48, .15, .04)
    if q > .02: d['Miga0'] = (V(.16, .035, .78), ry(.7), 1.6*q)
    u = (t - 1.95)/.60; return junta(d, {'Admira': (en_cab(W, pos, 0, .62, .05), I3, 1.0*nace(u, .12, .3))} if 0 < u < 1 else {}, brillito(t, 1.95, V(.16, .10, .78)))
def brillito(t, t0, c): u = (t - t0)/.5; return {'Destello0': (np.asarray(c, float), rz(1.5*u), .8*nace(u, .25, .5))} if 0 < u < 1 else {}

def clips():
    S = {q[0]: q for q in RA.clips()}; del S['Pato']; C.DEL_RASTREADOR.update(('Escopetazo', 'Rafaga', 'Doble', 'Perforante', 'Aliento', 'Apunta', 'Mira', 'Supresion', 'Culatazo', 'Alto_calibre', 'Tiro_cabeza', 'Rodilla', 'Plomo', 'Eagle', 'Cegadora', 'Danza', 'Investiga'))
    S['Impacto_fuerte_r'] = (*S['Impacto_fuerte_r'][:2], PE.impacto_fuerte(SUELTA, R0), *S['Impacto_fuerte_r'][3:])
    def con_(n, f=None, fx=None): a = S[n]; S[n] = (a[0], a[1], f(a[2]) if f else a[2], fx(a[3]) if fx else a[3], *a[4:])
    con_('Escopetazo', lambda f: rico(f, .36), lambda x: con_galletas(x, .200)); con_('Perforante', lambda f: rico(f, .44, 'I'), lambda x: con_galletas(x, .200, n=1)); con_('Doble', None, lambda x: con_galletas(x, .200)); con_('Aliento', lambda f: rico(f, .80), None); con_('Ataque3_r', lambda f: rico(f, .36, 'I'), lambda x: con_galletas(x, .320, n=2)); con_('Ataque1_r', None, lambda x: con_galletas(x, .320, n=1)); con_('Ataque2_r', None, lambda x: con_galletas(x, .320, n=1)); con_('Tiro_cabeza', lambda f: rico(f, .62, 'DI'), lambda x: con_galletas(x, .030, 1.22, 1))
    return list(S.values()) + [('Investiga', T_INV, _investiga(), fx_investiga, 30, ('I', 'I'))]
