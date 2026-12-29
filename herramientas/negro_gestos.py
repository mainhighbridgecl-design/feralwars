"""El gato negro jugable, él y ella, cuando no pelea: las emociones y lo que hace si lo dejan solo.

Cuando necesita las manos guarda las dagas en sus vainas, a la cadera, y después las saca con una vuelta. Los nombres y los segundos de las emociones son los de los Maine Coon,
para que el juego las dispare igual. Lo suyo: la moneda que le aparece y le desaparece entre los dedos, el malabar con las dagas (él) y el cascabel que no puede dejar quieto (ella).
"""
from negro_pelea import *
import negro_clips as C

def D_(c, d=(.30, .30, .92), n=(0, -.6, .8), ci=.12, w='R', polo=(1.0, -.6, -.4), pu=.1): return palma('D', alc('D', c), d, n, ci, w, polo=polo, pulgar=pu)
def LI(**k): return con(P0(), **{**dict(manoD=SUELTA_D, manoI=SUELTA_I, inv=(1, 1), vai=(1, 1)), **k})                 # las dos manos libres, las dagas en las vainas
def MI(**k): return con(P0(), **{**dict(manoI=SUELTA_I, inv=(0, 1), vai=(0, 1)), **k})                                 # la derecha libre, la izquierda con su daga
def _env(v=0, f=.10, **k): return con(P0(), **{**ENV(f, (v, v)), **k})
def guarda(t0, t1, de=None, a=None):
    """Las claves de guardar las dos dagas entre t0 y t1: arriba de la vaina, adentro, y la mano suelta el puño."""
    d = t1 - t0; return [(t0 + d*.45, _env(0, .42, torso=(3, -2, 0), cabeza=(5, 0, 0))), (t0 + d*.72, _env(1, 0.0, torso=(5, -2, 0), cabeza=(5, 0, 0)))]
def saca(t0, t1): d = t1 - t0; return [(t0 + d*.28, _env(1, 0.0, torso=(5, -2, 0), cabeza=(3, 0, 0))), (t0 + d*.55, _env(0, .42, torso=(3, -2, 0), cabeza=(1, 0, 0)))]
def gesto(K, T, suma=None, entra=.34, sale=.38, **k): return claves([(0, P0())] + guarda(0, entra) + K + saca(T - sale, T) + [(T, P0())], suma=suma, **k)
def media(K, T, suma=None, entra=.30, sale=.34, **k):
    """Lo mismo, pero solo la derecha."""
    e_ = lambda v, f: con(P0(), manoI=vaina_('I', fuera=f), vai=(0, v), torso=(4, -4, 0)); return claves([(0, P0()), (entra*.45, e_(0, .42)), (entra*.75, e_(1, 0.0))] + K + [(T - sale*.72, e_(1, 0.0)), (T - sale*.45, e_(0, .42)), (T, P0())], suma=suma, **k)
def corazones(t, t0, c, n=3, dura=1.0, e=1.0): return {f'Corazon{i}': (np.asarray(c, float) + V(.16*(i - 1) + .05*math.sin(6*u + i), .08 + .50*u, .05*i), ry(.6*math.sin(4*u + i)), e*nace(u, .15, .3)*(1.15 - .2*i)) for i in range(n) for u in ((t - t0 - .15*i)/dura,) if 0 < u < 1}
def cintura(): return daga('I', (.450, .985, .160), (.55, .25, -.80), (.55, -.60, .55), 1, 'T', (1.0, .10, -.75))

# ------------------------------------------------------------------------------ emociones
T_SAL_ = 1.90
def _saludo():
    """Dos dedos a la capucha, un guiño, y la daga que da una vuelta en la otra mano."""
    s = con(P0(), cadera=el((.020, -.030, 0), (-.030, -.030, 0)), giro=el((0, -4, -2), (0, -2, 3)), torso=el((-3, 4, 6), (-3, 2, -6)), cabeza=el((-5, 0, 8), (-5, 0, -9)), sonrie=(.7, 1), boca=5, parpB=(.5, .5), cejaI=.16, colaF=(.6, 0, 0, 0), orejaI=(0, 8, 0), **AR(((.610, .960, .300), (.60, -.10, .80), (.10, -1.0, .10)), ((.440, 1.770, .420), (.86, .10, .50), (-.45, .70, .55), 1, 'T', (1.0, -.5, -.2)))); g = con(s, parpadoI=1, parpB=(.6, 1), cabeza=el((-3, 0, 12), (-3, 0, -13)), sonrie=(.8, 1), boca=3); r = con(g, **AR(((.610, .960, .300), (.60, -.10, .80), (.10, -1.0, .10)), ((.660, 1.640, .560), (.80, .10, .60), (-.10, .50, .85), 1, 'T', (1.0, -.5, -.2))))
    def suma(p, t): gira(p, 'D', t, .55, .60, -2); k = tramo(t, .28, 1.50, .10, .14); p['cola'][1] += 12*math.sin(TAU*t*1.3)*k
    return claves([(0, P0()), (.28, s), (.62, s), (.76, g), (.98, g), (1.14, r), (1.46, con(r, parpadoI=.2))] + [(T_SAL_, P0())], suma=suma)
T_RIS = 2.40
def _risa():
    """Se ríe con todo el cuerpo, agarrándose la panza. Ella primero se tapa la boca con el dorso."""
    pz = lambda y=0.0: AR(((.560, 1.000, .300), (.62, .10, .78), (.10, -1.0, .10)), ((.200, 1.020 + y, .470), (.92, .05, .38), (0, .1, .95), 1, 'T', (1.0, -.3, -.3))); a = con(P0(), cadera=(0, -.060, 0), giro=(2, 0, 0), torso=(-9, 0, 2), cabeza=(-17, 0, -3), boca=30, sonrie=(1, 1), feliz=1.0, cejaD=.2, cejaI=.2, colaF=(.4, 0, 0, 0), orejaD=(-4, 10, 0), orejaI=(-4, 10, 0), **pz()); b = con(a, torso=(15, 0, -2), cabeza=(9, 0, 4), cadera=(0, -.110, 0)); tapa = AR(((.560, 1.000, .300), (.62, .10, .78), (.10, -1.0, .10)), ((.130, 1.500, .620), (.92, .05, .38), (-.1, .5, .85), 1, 'T', (1.0, -.6, -.1))); c = con(P0(), torso=(2, 0, 3), cabeza=(4, -6, 6), feliz=1.0, sonrie=(1, 1), boca=6, **AR(((.590, .940, .240), (.62, -.20, .74), (.10, -1.0, .10)), ((.330, 1.640, .500), (.90, .05, .30), (-.3, .5, -.8), 1, 'T', (1.0, -.5, -.2))))
    d = con(P0(), torso=(-2, 0, -2), cabeza=(-2, 0, -3), boca=14, sonrie=(1, 1), feliz=1.0, **tapa)
    def suma(p, t): k = tramo(t, .22, 1.78, .10, .20); w = math.sin(TAU*t*5.6); mas(p, boca=11*k*w, cadera=(0, .018*k*w, 0), torso=(2.4*k*math.sin(TAU*t*5.6 - .7), 0, 0), cabeza=(2.8*k*math.sin(TAU*t*5.6 - 1.1), 0, 0), respira=1.0*k*w, manoD=mm(0, .014*k*w, 0)); p['cola'][1] += 10*math.sin(TAU*t*2.2)*k
    return claves([(0, P0()), (.24, a), (.80, a), (1.10, b), (1.50, a), (1.78, a), (2.00, c), (2.16, con(c, cabeza=(4, -6, 8))), (T_RIS, P0())] if not ELLA else [(0, P0()), (.26, d), (.74, d), (.96, a), (1.40, a), (1.62, b), (1.80, b), (2.02, c), (2.16, con(c, cabeza=(4, -6, 8))), (T_RIS, P0())], suma=suma)
def fx_risa(t, W, pos):
    d = {}
    for i, (t0, sg) in enumerate(((.55, 1), (.95, -1), (1.40, 1))):
        u = (t - t0)/.55
        if 0 < u < 1: d[f'Gota{i}'] = (en_cab(W, pos, sg*.27, .10, .33) + V(sg*.42*u, .30*u - 1.05*u*u, .10*u), rz(-sg*(.9 - 1.9*u)), .80*nace(u, .12, .3))
    return d
T_ENO = 2.20
def _enojo():
    """Se pica: dos pisotones, la cola como látigo, los pelos parados y la daga que apunta al cielo."""
    b0 = dict(cenoD=17, cenoI=17, parpadoD=.30, parpadoI=.30, parpB=(.4, .4), grune=(1, 1), sonrie=(-.4, -.4), orejaD=(-12, 24, -18), orejaI=(-12, 24, -18), eriza=1.0); P_ = lambda y=0.0, z=.40: AR(((.620, .960 + y*.4, .200), (.70, -.30, .60), (.10, -1.0, .10)), ((.560, 1.420 + y, z), (.75, -.30, -.50), (-.05, .85, .50), 1, 'T', (1.0, -.8, -.3)))
    a = con(P0(), cadera=(0, -.055, 0), giro=(3, 4, 0), torso=(8, 0, 0), cabeza=(5, 0, 0), boca=10, **b0, **P_()); p1 = con(a, cadera=(.030, -.030, 0), torso=(3, 0, 5), pieI=pie(-.060, .170, .110, 0, -20, -8), cabeza=(0, 0, 0), **P_(.08)); p2 = con(a, cadera=(-.020, -.125, 0), torso=(13, 0, -2), cabeza=(8, 0, 0), boca=20, **P_(-.14)); r = con(a, torso=(-4, 0, 0), cabeza=(-9, 0, 0), boca=30, **P_(.04))
    def suma(p, t): k = tramo(t, .20, 1.90, .15, .2); p['cola'][1] += 34*math.sin(TAU*t*2.5)*k; p['cola'][2] += 18*math.sin(TAU*t*2.5 - .8)*k; q = tramo(t, 1.22, 1.78, .06, .1); mas(p, cabeza=(1.6*q*math.sin(TAU*t*15), 0, 1.4*q*math.sin(TAU*t*12)), boca=2*q*math.sin(TAU*t*17), manoI=mm(0, .03*q*math.sin(TAU*t*9), 0))
    return claves([(0, P0()), (.20, a), (.38, p1), (.50, p2), (.66, con(p2, cadera=(0, -.09, 0))), (.82, p1), (.94, p2), (1.10, con(p2, cadera=(0, -.10, 0))), (1.24, r), (1.74, r), (T_ENO, P0())], suma=suma)
def fx_enojo(t, W, pos):
    c = V(-.26, .05, .20); d = junta(polvo(t, .495, c, 4, .70, .40, base=0, abre=.5), polvo(t, .935, c, 4, .70, .40, base=4, abre=.5)); u = (t - .28)/1.62
    if 0 < u < 1: d['Vena'] = (en_cab(W, pos, -.30, .50, .10), ry(-.25), nace(u, .10, .10)*(1.55 + .28*math.sin(TAU*t*3.2)))
    return d
T_TRI = 3.60
def _tristeza():
    """Se le cae el mundo: las orejas abajo, el labio que tiembla, las dagas arrastrando y su nubecita encima."""
    a = con(P0(), cadera=(0, -.110, -.030), giro=(6, 0, 0), torso=(17, 0, 0), cabeza=(20, 0, -5), parpadoD=.30, parpadoI=.30, cenoD=-17, cenoI=-17, cejaD=.16, cejaI=.16, pupila=1.15, sonrie=(-1, -1), orejaD=(14, 42, 0), orejaI=(14, 42, 0), colaF=(0, 1, 0, 0), cola=(0, 0, 0), **AR(((.560, .860, .180), (.30, -.72, .60), (.10, -.6, -.75), 0, 'T', (1.0, -.2, -.7)), ((.560, .860, .160), (.45, -.80, .20), (.10, .2, .95), 1, 'T', (1.0, -.2, -.7)))); b = con(a, cabeza=(7, -4, -8), torso=(12, 0, 0), parpadoD=.16, parpadoI=.16); c = con(a, cabeza=(25, 4, 5), torso=(21, 0, 0), parpadoD=.85, parpadoI=.85)
    def suma(p, t): q = tramo(t, .75, 2.75, .2, .2); mas(p, boca=2.2*q*max(0, math.sin(TAU*t*6.5)), nariz=-4*q*campana(t, 2.05, .10)); h = tramo(t, 1.95, 2.15, .05, .08); mas(p, torso=(-5*h, 0, 0), respira=1.6*h)
    return claves([(0, P0()), (.42, a), (1.05, a), (1.40, b), (2.10, b), (2.45, c), (2.95, c), (T_TRI, P0())], suma=suma)
def fx_tristeza(t, W, pos):
    d = {}; k = tramo(t, .35, 3.05, .30, .25); c = en_cab(W, pos, 0, 0, 0)*V(1, 0, 1) + V(.06, 2.74 + .03*math.sin(TAU*t*.7), .02)
    if k > .01:
        d['Nube'] = (c, I3, 1.65*k)
        for i in range(6): u = (t*1.55 + i/6*1.0 + .37*i) % 1.0; d[f'Lluvia{i}'] = (c + V(-.27 + .108*i, -.10 - 1.25*u, .10*math.sin(i*2.4)), I3, 1.15*k*nace(u, .12, .18))
    for i, (t0, sg) in enumerate(((1.10, 1), (1.85, -1), (2.40, 1))):
        u = (t - t0)/.95; x0 = V(sg*.185, -.055, .330)
        if 0 < u < 1: d[f'Gota{i}'] = (en_cab(W, pos, x0[0], x0[1] - .16*min(1, u*1.7), x0[2] + .03*min(1, u*1.7)) - V(0, 1.7*max(0, u - .58)**2*3, 0), I3, .62*nace(u, .25, .12))
    return d
T_SOR = 1.60
def _sorpresa():
    """¡! Salta para atrás con la cola hecha un escobillón. Después hace como que no pasó nada y se mira la daga."""
    a = con(P0(), raiz=(0, .140, -.050), cadera=(0, .030, 0), giro=(-6, 0, 0), torso=(-9, 0, 0), cabeza=(-5, 0, 0), boca=26, parpadoD=-.14, parpadoI=-.14, cenoD=-9, cenoI=-9, cejaD=.32, cejaI=.32, sonrie=(-.3, -.3), pupila=.002, eriza=1.0, colaF=(1, 0, 0, 0), pieD=pie(.110, .070, -.020, 0, 26, 30), pieI=pie(-.110, .100, .060, 0, -26, 24), orejaD=(-10, -6, 0), orejaI=(-10, -6, 0), **AR(((.740, 1.300, .240), (.55, .70, .40), (.1, -.5, .85), 0, 'T'), ((.740, 1.380, .220), (.75, -.30, -.50), (.1, .7, .7), 1, 'T'))); b = con(a, raiz=(0, 0, -.050), cadera=(0, -.130, -.030), torso=(2, 0, 0), pieD=pie(.110, 0, -.060, 0, 26), pieI=pie(-.110, 0, .060, 0, -26)); c = con(b, cadera=(0, -.075, -.030), torso=(-4, 0, 0), boca=16); d = con(P0(), torso=(3, 4, 0), cabeza=(8, 14, -4), parpadoD=.55, parpadoI=.60, boca=0, sonrie=(.2, -.1), **AR(((.420, 1.220, .580), (.15, .94, .20), (-.6, -.1, .8), 0, 'T'), QI))
    def suma(p, t): k = tramo(t, .22, .86, .05, .15); mas(p, cabeza=(0, 1.2*k*math.sin(TAU*t*17), 0), torso=(0, 1.0*k*math.sin(TAU*t*17 + 1), 0))
    return claves([(0, P0()), (.10, a), (.18, con(a, raiz=(0, .150, -.050))), (.29, b), (.40, c), (.84, c), (1.06, d), (1.26, d), (T_SOR, P0())], suma=suma)
def fx_sorpresa(t, W, pos): u = (t - .07)/.95; return {'Admira': (en_cab(W, pos, -.02, .74 + .10*math.sin(math.pi*min(1, u*3)), .05), rz(.10), nace(u, .10, .2)*(1.45 + .55*campana(u, .10, .10)))} if 0 < u < 1 else {}
T_CAR = 3.40
def _carino():
    """Guarda las dagas, amasa el aire con las dos zarpas y ronronea."""
    A = lambda l, y, z, ci: palma(l, V((1 if l == 'D' else -1)*.170, 1.080 + y, .560*KB + z), (0, .35, .94), (0, -1, .35), ci, 'T', polo=(1.0, -.6, -.4)); a = LI(cadera=(0, -.070, 0), giro=(2, 0, 0), torso=(5, 0, 0), cabeza=(-3, 0, -8), feliz=1.0, sonrie=(1, 1), rubor=1.0, manoD=A('D', 0, 0, .3), manoI=A('I', 0, 0, .3), colaF=(1, 0, 0, 0), orejaD=(4, 12, 0), orejaI=(4, 12, 0)); fin = LI(cabeza=(-2, 0, 4), sonrie=(.6, 1), rubor=.6)
    def suma(p, t):
        k = tramo(t, .50, 2.86, .20, .20); a_ = TAU*(t - .50)*1.45; s = math.sin(a_)
        for l, w in (('D', s), ('I', -s)): mas(p, **{'mano' + l: (0, -.075*k*w, .035*k*w, *[0]*6, .34*k*w, *[0]*6, .2*k*w)})
        mas(p, cadera=(.022*k*s, .010*k*abs(s), 0), torso=(0, 4*k*s, -3.0*k*s), cabeza=(1.5*k*math.cos(2*a_), 0, 6*k*math.sin(a_*.5)), cola=(0, 10*k*math.sin(a_*.5), 22*k*math.sin(a_*.5 + .6)), respira=.9*k*math.sin(TAU*t*9))
    return gesto([(.54, a), (2.78, con(a, cabeza=(-6, 0, 7))), (2.94, fin)], T_CAR, suma=suma)
def fx_carino(t, W, pos): c = en_cab(W, pos, 0, .46, .10); return junta({}, *[corazones(t, t0, c + V(dx, 0, 0), 3, 1.0, .95) for t0, dx in ((.75, .10), (2.00, -.10))])
T_ORG = 2.90
def _orgullo():
    """La pose de los afiches de se busca: de lado, la daga al hombro, el puño en la cintura y la capa al viento."""
    a = con(P0(), cadera=el((.040, -.010, 0), (-.050, -.010, 0)), giro=el((-2, -12, -3), (-2, -14, 4)), torso=el((-10, -6, 5), (-9, -6, -6)), cabeza=el((-9, -20, -3), (-8, -20, 4)), pieD=pie(.060, 0, -.060, 0, 22), pieI=pie(-.110, 0, .200, 0, -26), sonrie=(.35, 1), parpadoD=.32, parpadoI=.26, cejaI=.14, colaF=(.3, 0, 0, 0), manoD=daga('D', (.640, 1.420, .420), (.30, .92, -.20), (-.2, .25, .95), 0, 'T', (1.0, -.7, -.3)), manoI=cintura(), inv=(0, 1)); b = con(a, cabeza=el((-8, 10, 3), (-7, 10, -4)), sonrie=(.8, 1), boca=3, grune=(0, .55), parpadoD=.34, parpadoI=.20)
    def suma(p, t): k = tramo(t, .35, 2.45, .35, .30); p['viento'][0] += 1.35*k*(1 + .35*math.sin(TAU*t*1.1)); mas(p, respira=1.5*k, cola=(0, 8*k*math.sin(TAU*t*.7), 10*k*math.sin(TAU*t*.7 + 1)))
    return claves([(0, P0()), (.36, a), (1.25, a), (1.50, b), (2.35, b), (T_ORG, P0())], suma=suma)
def fx_orgullo(t, W, pos): u = (t - 1.58)/.62; return {'Destello0': (en_cab(W, pos, -.066, -.205, .455), rz(1.6*u), 1.45*nace(u, .30, .55))} if 0 < u < 1 else {}
T_BAI, T_PLA, T_REC = 2.00, .40, .46
def _planta(): return claves([(0, P0()), (.15, _env(0, .30, torso=(5, 0, 0))), (.26, _env(1, 0.0, cadera=(0, -.075, 0), torso=(5, 0, 0))), (T_PLA, p_baile(0.0))])
def _recoge(): return claves([(0, p_baile(0.0)), (.18, _env(1, 0.0, cadera=(0, -.075, 0), torso=(4, 0, 0))), (.30, _env(0, .36, torso=(3, 0, 0))), (T_REC, P0())])
def p_baile(t):
    """Baila de puntillas, como quien cruza un techo: los codos arriba, las manos que caminan solas y la cadera que va y viene. A la mitad, cambia de lado."""
    T_ = T_BAI; f = t/T_*4; b = abs(math.sin(math.pi*f)); g = TAU*t/T_; w = suave(suave(.5 + .5*math.sin(g + .25))); s = 2*w - 1; q = math.sin(2*g*2 + .4); sg = {'D': 1, 'I': -1}
    def A(l):
        u = w if l == 'D' else 1 - w; z = math.sin(2*g + (0 if l == 'D' else math.pi)); return palma(l, alc(l, V(sg[l]*mz(.400, .620, u), 1.360 + .17*z + .10*u, mz(.560, .300, u))), (sg[l]*mz(.05, .55, u), .35 + .45*z, .75), (0, -.85 + .2*z, .4), .28 + .25*max(0, -z), 'T', polo=(1.0, .25, -.25), pulgar=.2)
    p = LI(cadera=(.060*s, -.130 + .060*b, 0), giro=(5, 16*s, 4*s), torso=(6, 14*s, -8*s), cabeza=(-4 + 3*(1 - b), -20*s, 5*s), parpadoD=.22, parpadoI=.22, feliz=float(.30 < t/T_ < .70), sonrie=(.8, 1), boca=4 + 6*b, manoD=A('D'), manoI=A('I'), pieD=pie(.100, .10*max(0, s)*b, .050*s, 26*max(0, s)*b + 12*b, 24), pieI=pie(-.100, .10*max(0, -s)*b, -.050*s, 26*max(0, -s)*b + 12*b, -24), colaF=(.75, 0, 0, 0), cola=(0, 26*s, 28*math.sin(g - .8)), orejaD=(-6*b, 0, 0), orejaI=(-6*b, 0, 0), asoma=(.030*q, 0)); return p
def fx_baile(t, W, pos):
    d = {}
    for i in range(3): u = (t/T_BAI + i/3) % 1.0; sg = 1 if i % 2 else -1; d[f'Nota{i}'] = (en_cab(W, pos, 0, 0, 0)*V(1, 0, 1) + V(sg*(.50 + .14*u) + .05*math.sin(TAU*u*1.5), 2.05 + .62*u, .05), rz(-.32*math.sin(TAU*u*1.5)), 1.35*nace(u, .16, .30))
    return d

# ------------------------------------------------------------------------------ cuando lo dejan solo
T_LAM = 3.60
def _lamer():
    """Guarda una daga, se lame la zarpa y se la pasa por la oreja, como todo gato limpio."""
    a = MI(torso=(6, -6, 0), cabeza=(17, -10, -4), parpadoD=.62, parpadoI=.62, boca=10, sonrie=(.3, .3), manoI=palma('I', V(-.080, 1.480, .610), (.45, .80, .30), (0, .25, -1), .30, 'C', polo=(1.0, -.9, .1))); b = con(a, cabeza=(16, 8, -15), manoI=palma('I', V(-.350, 1.900, .300), (.50, .75, -.35), (.25, -.35, -.9), .30, 'C', polo=(1.0, -.4, .2)), boca=0, parpadoI=.95, parpadoD=.70); b2 = con(b, cabeza=(20, 4, -19), manoI=palma('I', V(-.300, 1.690, .440), (.55, .70, -.35), (.25, -.35, -.9), .30, 'C', polo=(1.0, -.5, .2)), orejaI=(28, 10, 0)); f = MI(torso=(-2, 0, 0), cabeza=(-4, 0, -5), sonrie=(.7, .9), parpadoD=.45, parpadoI=.45, manoI=I_((.420, 1.120, .440), (.1, .7, .6), (0, -.5, .8), .3))
    def suma(p, t):
        for c in (.60, .95, 1.30): k = campana(t, c, .17); p['lengua'][0] += 1.3*k; p['lengua'][1] += .5*k; mas(p, cabeza=(-9*campana(t, c + .05, .17), 0, 0), boca=8*k)
        k = tramo(t, 2.80, 3.10, .06, .10); mas(p, cabeza=(0, 7*k*math.sin(TAU*t*8), 0))
    return media([(.46, a), (1.48, a), (1.72, b), (1.95, b2), (2.18, b), (2.42, b2), (2.70, f), (3.14, f)], T_LAM, suma=suma)
T_MOD = 4.20
def _moneda():
    """Le sale una moneda de la nada, se la pasa por los dedos, la tira, la caza y, cuando abre la mano, ya no está. La tenía detrás de la oreja."""
    H_ = lambda x=.200, y=1.290, z=.640, n=(0, .95, -.25), ci=.35: palma('I', alc('I', V(-x, y, z)), (.45, .25, .85), n, ci, 'R', polo=(1.0, -.8, -.2), pulgar=.3)
    a = MI(cabeza=(9, -10, -4), torso=(3, -4, 0), manoI=H_(), parpadoD=.35, parpadoI=.35, sonrie=(.3, .7)); u = MI(cabeza=(-26, -6, 0), torso=(-4, 0, 0), manoI=H_(y=1.360), boca=4, parpadoD=0, parpadoI=0, sonrie=(.4, .6)); c = MI(cabeza=(8, -10, 0), torso=(3, -4, 0), manoI=H_(y=1.240, n=(.2, -.9, .3), ci=1.0), sonrie=(.3, .9)); v = MI(cabeza=(7, -12, 9), torso=(2, -4, 0), manoI=H_(y=1.270, ci=0), cejaD=.22, cejaI=.22, parpadoD=-.05, parpadoI=-.05, sonrie=(-.1, .2), boca=6)
    o_ = MI(cabeza=(0, 14, 6), manoI=palma('I', V(-.380, 1.900, .160), (.35, .85, -.2), (.9, 0, .3), .5, 'C', polo=(1.0, -.3, .1), pulgar=.6), sonrie=(.5, 1), parpadoD=.3, parpadoI=.4, orejaI=(10, 16, 0)); f = MI(cabeza=(-3, -4, 9), torso=(-2, 0, 0), manoI=palma('I', V(-.420, 1.560, .620), (.10, .92, .35), (.2, -.3, .9), .55, 'T', polo=(1.0, -.6, -.2), pulgar=.8), sonrie=(1, 1), feliz=1.0)
    def suma(p, t): k = tramo(t, .55, 1.22, .1, .1); mas(p, manoI=(.014*k*math.sin(TAU*t*3), 0, 0, *[0]*6, .16*k*math.sin(TAU*t*3), *[0]*7), mirada=(5*k*math.sin(TAU*t*3), -5*k))
    return media([(.46, a), (1.24, a), (1.40, con(a, manoI=H_(y=1.180))), (1.50, u), (1.98, u), (2.10, c), (2.34, c), (2.50, v), (2.92, v), (3.14, o_), (3.26, o_), (3.44, f), (3.84, f)], T_MOD, suma=suma)
def fx_moneda(t, W, pos):
    m_ = lambda y=.045, z=.10: palma_c(W, pos, 'I', y, z); R = W['ManoI']
    if .46 < t < 1.44: return {'Moneda': (m_() + R @ E_['e'].ma['I']['a']*(.055*math.sin(TAU*t*1.5)), R @ rx(5*t), suave((t - .46)/.10))}
    if 1.44 <= t < 2.10: u = (t - 1.44)/.66; return {'Moneda': (mz(fijo('mo', t, 1.44, m_()), m_(), u) + V(0, 1.45*4*u*(1 - u), 0), rx(TAU*5*u), 1.0)}
    if 2.10 <= t < 2.30: return {'Moneda': (m_(), R, 1.0 - suave((t - 2.18)/.08))}
    if 3.18 < t < 4.0: return {'Moneda': (palma_c(W, pos, 'I', .05, .13), ry(.4*math.sin(6*t)), suave((t - 3.18)/.08)*(1 - suave((t - 3.86)/.12)))}
    return {}
T_MAL = 3.80
def _malabar():
    """Él: tira las dagas de una mano a la otra, cada vez más alto, y a la última le erra por un pelo."""
    B2 = AR(((.400, 1.060, .560), (-.05, .35, .93), (0, -.93, .35)), ((.400, 1.060, .560), (-.05, .35, .93), (0, -.93, .35), 0)); a = con(P0(), cadera=(0, -.070, 0), giro=(3, 0, 0), torso=(3, 0, 0), cabeza=(-10, 0, 0), sonrie=(.3, .8), parpadoD=.05, parpadoI=.05, colaF=(.5, 0, 0, 0), **B2); z = con(a, raiz=(0, 0, -.03), cadera=(0, -.140, -.04), torso=(-8, 0, 4), cabeza=(2, 0, 8), parpadoD=-.12, parpadoI=-.12, pupila=.002, cejaD=.3, cejaI=.3, boca=14, sonrie=(-.4, -.4), orejaD=(-8, 20, 0), orejaI=(-8, 20, 0)); f = con(P0(), cabeza=(-4, -10, 6), sonrie=(.6, 1), parpadoD=.45, parpadoI=.45)
    TI = ((.62, 'D', .55, .55), (.92, 'I', .55, .55), (1.32, 'D', .66, .85), (1.68, 'I', .66, .85), (2.16, 'D', .74, 1.2))         # (cuándo, de qué mano sale, cuánto vuela, cuán alto)
    def suma(p, t):
        for t0, l, d, h in TI:
            u = (t - t0)/d; sg = 1 if l == 'D' else -1; p['mano' + l][1] += .16*campana(t, t0 - .02, .12); mas(p, mirada=(-5*sg*campana(t, t0 + d*.5, d*.6), 5*campana(t, t0 + d*.5, d*.6)))
            if 0 < u < 1: k = suave(min(1, u/.08, (1 - u)/.10)); an = TAU*round(1 + h*1.2)*u + .36; x = alc(l, V(sg*(.400), 1.10, .60)); p['sue' + l][:] = (k, x[0] - sg*.10*math.sin(math.pi*u), x[1] + h*4*u*(1 - u), x[2] + .05 + .22*math.sin(math.pi*u)**.6, 0, math.sin(an), math.cos(an), 0, -math.cos(an), math.sin(an))
    return claves([(0, P0()), (.40, a), (2.60, a), (2.84, con(a, cabeza=(-4, 0, 0))), (2.98, z), (3.26, z), (3.48, f), (T_MAL, P0())], suma=suma)
T_CAB = 3.80
def _juega():
    """Ella: suelta el cascabel del cinto, le da un toquecito, otro, lo persigue con la nariz y lo atrapa con las dos zarpas."""
    a = LI(torso=(4, 0, 0), cabeza=(8, 0, 0), pupila=1.2, parpadoD=-.05, parpadoI=-.05, cejaD=.12, cejaI=.12, colaF=(.8, 0, 0, 0), orejaD=(-10, -6, 12), orejaI=(-10, -6, 12), manoD=palma('D', alc('D', V(.170, 1.440, .600)), (-.2, .75, .6), (0, -.6, .8), .4, 'R', polo=(1.0, -.7, -.2)), manoI=palma('I', alc('I', V(-.240, 1.200, .560)), (.2, .5, .8), (0, -.7, .7), .4, 'R', polo=(1.0, -.7, -.2)))
    t1 = con(a, manoI=palma('I', alc('I', V(-.060, 1.330, .820)), (.35, .55, .75), (.75, -.4, .4), .25, 'R', polo=(1.0, -.7, -.2))); t2 = con(a, manoD=palma('D', alc('D', V(.060, 1.330, .820)), (-.35, .55, .75), (-.75, -.4, .4), .25, 'R', polo=(1.0, -.7, -.2))); J = lambda l: palma(l, V((1 if l == 'D' else -1)*.105, 1.330, .690), ((-.1 if l == 'D' else .1), .55, .82), ((-1 if l == 'D' else 1), -.1, 0), .45, 'R', polo=(1.0, -.8, -.2)); c = con(a, cadera=(0, -.140, .030), torso=(8, 0, 0), manoD=J('D'), manoI=J('I'), boca=10, sonrie=(1, 1)); e = con(c, cadera=(0, -.050, 0), torso=(0, 0, 0), cabeza=(6, 0, 10), feliz=1.0, rubor=.8, boca=3)
    def suma(p, t): x = _pendulo(t); k = tramo(t, .70, 2.35, .12, .12); mas(p, cabeza=(0, 70*k*x[0], 0), mirada=(26*k*x[0], 0)); q = tramo(t, 2.62, 3.14, .08, .08); mas(p, manoD=mm(0, .018*q*math.sin(TAU*t*7), 0), manoI=mm(0, .018*q*math.sin(TAU*t*7), 0))
    return gesto([(.62, a), (.94, a), (1.04, t1), (1.16, a), (1.46, a), (1.56, t2), (1.70, a), (2.10, a), (2.30, c), (2.46, c), (2.68, e), (3.20, e)], T_CAB, suma=suma)
def _pendulo(t):
    """Dónde está el cascabel, colgado de su cinta: cada toquecito lo manda para un lado."""
    f = lambda t0, s: s*.26*math.sin(TAU*(t - t0)*.95)*math.exp(-1.0*(t - t0)) if t > t0 else 0.0; k = 1 - suave((t - 2.16)/.14); x = (f(1.04, 1) + f(1.56, -1))*k; return V(x, 1.40 - .10*(1 - k) + .5*x*x, .84*KB)
def fx_cascabel(t, W, pos):
    if t < .40 or t > 3.42: return {}
    x = _pendulo(t); k = suave((t - .40)/.16)*(1 - suave((t - 3.28)/.12))
    if t > 2.30: x = mz(x, (palma_c(W, pos, 'D', .05, .06) + palma_c(W, pos, 'I', .05, .06))/2, suave((t - 2.30)/.12))
    return {'Cascabel': (x, rz(2.2*x[0]) @ ry(.3 + 3*x[0]), 1.15*k)}
T_ESTI = 3.20
def _estira():
    """Un bostezo gigante con estirón: se le ve hasta la última muela."""
    a = LI(cadera=(0, -.050, 0), torso=(6, 0, 0), cabeza=(6, 0, 0), manoD=puño('D', V(.340, 1.300, .280), (-.2, .4, -.9), (-.1, .9, .2), 'T'), manoI=puño('I', V(-.340, 1.300, .280), (.2, .4, -.9), (.1, .9, .2), 'T'), parpadoD=.7, parpadoI=.7, boca=10); g = LI(cadera=(0, .030, .040), giro=(-6, 0, 0), torso=(-18, 0, 0), cabeza=(-20, 0, -6), pieD=pie(.050, 0, -.030, 22, 20), pieI=pie(-.070, 0, .060, 22, -22), manoD=puño('D', alc('D', (.600, 1.750, -.100)), (-.2, .1, -.95), (.1, .97, .1), 'T', polo=(1.0, -.1, -.3)), manoI=puño('I', alc('I', (-.560, 1.820, -.060)), (.2, .1, -.95), (-.1, .97, .1), 'T', polo=(1.0, -.1, -.3)), parpadoD=1, parpadoI=1, boca=44, lengua=(.5, -.4), sonrie=(0, 0), orejaD=(-6, 30, 0), orejaI=(-6, 30, 0), colaF=(.25, 0, 0, .35), cola=(6, 0, -20)); r = LI(cadera=(0, -.060, 0), torso=(8, 0, 0), cabeza=(10, 0, 4), parpadoD=.70, parpadoI=.60, sonrie=(.5, .5))
    def suma(p, t): k = tramo(t, .95, 1.80, .10, .10); w = math.sin(TAU*t*13); mas(p, manoD=mm(0, .010*k*w, 0), manoI=mm(0, -.010*k*w, 0), cabeza=(0, 0, 1.2*k*w), torso=(0, 0, .8*k*w)); q = tramo(t, 2.15, 2.62, .08, .08); mas(p, boca=7*q*max(0, math.sin(TAU*t*3.6)), lengua=(.5*q*max(0, math.sin(TAU*t*3.6)), 0))
    return gesto([(.48, a), (.92, g), (1.82, con(g, cabeza=(-22, 0, 5))), (2.14, r), (2.66, r)], T_ESTI, suma=suma)

# ------------------------------------------------------------------------------ sentarse y dormir
def SEN(**k):
    """Sentado como los gatos en la cornisa: la espalda derecha, las manos juntas adelante y la cola alrededor de los pies."""
    pa = lambda l: palma(l, V((1 if l == 'D' else -1)*.095, .075, el(.470, .455)), ((.10 if l == 'D' else -.10), -.12, .99), (0, -1, -.12), .05, 'R', polo=(1.0, .1, -.5), pulgar=.1)
    return LI(**{**dict(cadera=(0, -.560, -.130), giro=(-6, 0, 0), torso=(10, 0, 0), cabeza=(-2, 0, 0), pieD=pie(.120, 0, .200, 0, 26), pieI=pie(-.120, 0, .200, 0, -26), manoD=pa('D'), manoI=pa('I'), colaF=(0, 0, 1, 0), sonrie=(.4, .4), parpadoD=.18, parpadoI=.18, tela=(.2, 88)), **k})
T_SEN, T_SENL, T_PAR_ = 1.10, 5.0, .95
AG = lambda **k: LI(**{**dict(cadera=(0, -.260, -.060), giro=(10, 0, 0), torso=(20, 0, 0), cabeza=(2, 0, 0), pieD=pie(.110, 0, .110, 0, 24), pieI=pie(-.110, 0, .110, 0, -24), manoD=palma('D', V(.330, .640, .420), (.1, -.5, .85), (0, -1, 0), .1), manoI=palma('I', V(-.330, .640, .420), (-.1, -.5, .85), (0, -1, 0), .1), colaF=(.3, 0, .5, 0)), **k})
def _sienta(): return claves([(0, P0())] + guarda(0, .30) + [(.42, AG()), (.68, SEN(cadera=(0, -.585, -.130), torso=(17, 0, 0), cabeza=(5, 0, 0))), (.88, SEN(torso=(8, 0, 0))), (T_SEN, p_sentado(0.0))])
def p_sentado(t):
    """Quieto como una estatua, salvo las orejas, la punta de la cola y un pestañeo lento."""
    T_ = T_SENL; b = aire(t, T_/2); s = seno(t, T_); gi = curva([(0, 0), (.7, -18), (1.9, -20), (2.6, 16), (3.9, 18), (5.0, 0)], t); p = SEN(); le = tramo(t, 2.75, 3.75, .30, .35); mas(p, torso=(-1.8*b, gi*.10, .5*s), cabeza=(-1.0*b, gi, 1.5*s), respira=1.2*b, mirada=(gi*.25, 0), parpadoD=.85*parpadeo(t, 1.1, 4.6) + .62*le, parpadoI=.85*parpadeo(t, 1.1, 4.6) + .62*le, sonrie=(.4*le, .4*le), cola=(0, 0, 14*campana(t, 1.5, .4) + 12*campana(t, 3.6, .4)), orejaI=(0, 0, 22*campana(t, 2.3, .15)), orejaD=(0, 0, 20*campana(t, .5, .15))); return p
T_DUE, T_DOR, T_DES = 2.20, 4.0, .90
def DOR(**k):
    """Hecho un pan: el pecho sobre las patas y la cabeza en los brazos."""
    br = lambda l: palma(l, V((1 if l == 'D' else -1)*.200, .080, el(.610, .590)), ((-.55 if l == 'D' else .55), 0, .83), (0, -1, 0), .25, 'R', polo=(1.0, .3, -.3)); return SEN(**{**dict(cadera=(0, -.600, -.140), giro=(8, 0, 0), torso=(52, 0, 0), cabeza=(17, 14, 15), pieD=pie(.170, 0, .160, 0, 34), pieI=pie(-.170, 0, .160, 0, -34), manoD=br('D'), manoI=br('I'), parpadoD=1, parpadoI=1, sonrie=(.5, .5), boca=2, orejaD=(6, 14, 0), orejaI=(6, 14, 0)), **k})
def _duerme(): a = SEN(cabeza=(12, 4, -6), parpadoD=.78, parpadoI=.72); return claves([(0, p_sentado(0.0)), (.50, a), (.85, SEN(cabeza=(24, 5, -10), parpadoD=.96, parpadoI=.96, torso=(18, 0, -3))), (1.00, SEN(cabeza=(2, -4, -2), parpadoD=.10, parpadoI=.10, cejaD=.1, cejaI=.1)), (1.28, a), (1.75, DOR(torso=(40, 0, 0), cabeza=(14, 8, 8), parpadoD=.9, parpadoI=.9)), (T_DUE, p_dormido(0.0))])
def p_dormido(t): T_ = T_DOR; b = aire(t, T_/2, .45); p = DOR(); mas(p, torso=(-2.6*b, 0, 0), cabeza=(-1.0*b, 0, 1.0*b), respira=2.4*b, boca=4*b, orejaD=(0, 0, 24*campana(t, 2.6, .14)), cola=(0, 0, 10*campana(t, 3.2, .3))); return p
def fx_dormido(t, W, pos): return {f'Zeta{i}': (en_cab(W, pos, .34, .30, .30) + V(.30*u + .07*math.sin(TAU*u), .85*u, .08), rz(-.35*math.sin(TAU*u)), nace(u, .2, .4)*(1.1 + 1.4*u)) for i in range(3) for u in ((t/T_DOR*2 + i/3) % 1.0,)}
def _despierta():
    """Se despierta de un salto, mira para los dos lados y se vuelve a sentar con toda la dignidad que le queda."""
    z = SEN(raiz=(0, .100, 0), torso=(-2, 0, 0), cabeza=(-8, -8, 0), parpadoD=-.12, parpadoI=-.12, cejaD=.3, cejaI=.3, eriza=1.0, pupila=.002, boca=16, orejaD=(-10, -4, 0), orejaI=(-10, -4, 0), colaF=(.4, 0, .6, 0)); y = con(z, raiz=(0, 0, 0)); return claves([(0, p_dormido(0.0)), (.13, z), (.24, con(y, cabeza=(-4, 18, 0), boca=8)), (.46, con(y, cabeza=(-4, -18, 0), boca=6)), (.68, SEN(cabeza=(-6, 0, 0), parpadoD=.5, parpadoI=.5)), (T_DES, p_sentado(0.0))])
def fx_despierta(t, W, pos): return polvo(t, .20, V(0, .05, .02), 6, .8, .40, base=0, abre=.6)
def _para(): return claves([(0, p_sentado(0.0)), (.22, SEN(torso=(20, 0, 0), cadera=(0, -.520, -.080))), (.44, AG()), (.62, _env(1, 0.0, cadera=(0, -.05, 0), torso=(4, 0, 0))), (.76, _env(0, .36, torso=(1, 0, 0))), (T_PAR_, P0())])

def clips():
    II = ('I', 'I')
    return [('Saludo', T_SAL_, _saludo(), None, 30, II), ('Risa', T_RIS, _risa(), fx_risa, 30, II), ('Enojo', T_ENO, _enojo(), fx_enojo, 30, II), ('Tristeza', T_TRI, _tristeza(), fx_tristeza, 30, II), ('Sorpresa', T_SOR, _sorpresa(), fx_sorpresa, 60, II), ('Carino', T_CAR, _carino(), fx_carino, 30, II), ('Orgullo', T_ORG, _orgullo(), fx_orgullo, 30, II), ('Baile_loop', T_BAI, p_baile, fx_baile, 30, '-'), ('Planta', T_PLA, _planta(), None, 30, ('I', '-')), ('Recoge', T_REC, _recoge(), None, 30, ('-', 'I')),
            ('Se_lame', T_LAM, _lamer(), None, 30, II), ('Moneda', T_MOD, _moneda(), fx_moneda, 30, II), ('Cascabel', T_CAB, _juega(), fx_cascabel, 30, II) if ELLA else ('Malabar', T_MAL, _malabar(), None, 60, II), ('Se_estira', T_ESTI, _estira(), None, 30, II), ('Se_sienta', T_SEN, _sienta(), None, 30, ('I', '-')), ('Sentado_loop', T_SENL, p_sentado, None, 30, '-'), ('Se_para', T_PAR_, _para(), None, 30, ('-', 'I')), ('Se_duerme', T_DUE, _duerme(), None, 30, '-'), ('Dormido_loop', T_DOR, p_dormido, fx_dormido, 30, '-'), ('Despierta', T_DES, _despierta(), fx_despierta, 30, '-')]
