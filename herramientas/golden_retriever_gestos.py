"""El Golden Retriever jugable, cuando no pelea: las emociones y lo que hace si lo dejan solo.

Es el que trae todo de vuelta. Cree que cada cosa perdida tiene un dueño que la echa de menos, y le busca el suyo: por eso en la bolsa lleva un ovillo, un botón y una llave.
No le sale enojarse. Se sienta como perro, con las manos adelante; duerme de guata, con las patas estiradas para atrás, y en sueños corre.
Como quieto ya tiene el bastón plantado, para todo esto le basta con soltarlo (el Guardián, además, deja el escudo clavado en la arena; el Rastreador lleva todo a la espalda).
"""
from golden_retriever_clips import *
import golden_retriever_clips as C
from golden_retriever_pelea import TIERNO, flores, hojas, gotas

def corazones(t, t0, c, n=3, dura=1.0, e=1.0): return {f'Corazon{i}': (np.asarray(c, float) + V(.17*(i - 1) + .05*math.sin(6*u + i), .08 + .50*u, .05*i), ry(.6*math.sin(4*u + i)), e*nace(u, .15, .3)*(1.25 - .2*i)) for i in range(n) for u in ((t - t0 - .15*i)/dura,) if 0 < u < 1}
RELAJA_D, RELAJA_I = SUELTA_D, SUELTA
def LI(**k): return con(P0(), **{**dict(manoD=RELAJA_D, manoI=RELAJA_I), **k})                                          # las dos manos libres; el bastón, plantado
def orejas(p, k, ab=0.0, at=0.0): mas(p, orejaD=(at*k, ab*k, 0), orejaI=(at*k, ab*k, 0))

# ------------------------------------------------------------------------------ emociones
T_SAL_ = 1.80
def _saludo():
    """¡Hola, hola, hola! Levanta la patita, se le ven las almohadillas, y saluda con el cuerpo entero."""
    s = con(P0(), cadera=(-.010, -.010, 0), torso=(-4, -4, -5), cabeza=(-5, 0, -9), manoD=palma('D', (.700, 1.620, .260), (.12, 1, .05), (0, 0, 1), .02, 'T', polo=(1.0, -.5, -.3)), **FELIZ, parpB=(.4, .4)); g = con(s, feliz=1.0, cabeza=(-7, 0, -14), boca=24)
    def suma(p, t): k = tramo(t, .24, 1.45, .10, .14); w = math.sin(TAU*(t - .24)*2.8)*k; q = p['manoD']; R = rz(-math.radians(24*w)); q[3:6], q[6:9] = R @ q[3:6], R @ q[6:9]; q[0] += .080*w; mas(p, cadera=(0, .030*k*abs(math.sin(TAU*(t - .24)*1.4)), 0)); orejas(p, k*abs(math.sin(TAU*(t - .20)*1.4)), -18); menea(p, t, k, 3.4, 34, 5)
    return claves([(0, P0()), (.23, s), (.70, s), (.82, g), (1.16, g), (1.28, s), (1.45, s), (T_SAL_, P0())], suma=suma)
T_RIS = 2.30
def _risa():
    """Se ríe con la guata: la cabeza atrás, las orejas que le rebotan y una mano que se sujeta la panza."""
    a = con(P0(), cadera=(.01, -.040, 0), torso=(-11, 0, -2), cabeza=(-20, 0, 4), feliz=1.0, manoD=palma('D', (.130, .960, .460), (-.95, .10, .15), (0, 0, -1), .15, 'T', polo=(1.0, -.3, -.3)), **{**FELIZ, 'boca': 32, 'lengua': (.5, .2)}); b = con(a, torso=(18, 0, 2), cabeza=(10, 0, -5), cadera=(.01, -.100, 0), boca=26); c = con(P0(), torso=(2, 0, -3), cabeza=(4, 8, -6), feliz=1.0, sonrie=(1, 1), boca=9, lengua=(0, 0), manoD=palma('D', (.215, 1.500, .600), (-.45, .85, -.2), (-.3, 0, -1), .5, 'C', polo=(1.0, -.5, -.2)))
    def suma(p, t): k = tramo(t, .20, 1.70, .10, .20); w = math.sin(TAU*t*5.0); mas(p, boca=9*k*w, cadera=(0, .020*k*w, 0), torso=(3.0*k*math.sin(TAU*t*5.0 - .7), 0, 0), cabeza=(3.2*k*math.sin(TAU*t*5.0 - 1.1), 0, 0), respira=1.6*k*w, gola=.06*k*max(0, w)); orejas(p, k*max(0, math.sin(TAU*t*5.0 - 1.4)), -26); menea(p, t, .8*k, 2.6, 26, 0)
    return claves([(0, P0()), (.22, a), (.76, a), (1.06, b), (1.44, a), (1.70, a), (1.92, c), (2.08, con(c, cabeza=(4, 8, -8))), (T_RIS, P0())], suma=suma)
def fx_risa(t, W, pos): return {f'Gota{i}': (en_cab(W, pos, sg*.27, .08, .34) + V(sg*.42*u, .30*u - 1.05*u*u, .10*u), rz(-sg*(.9 - 1.9*u)), .90*nace(u, .12, .3)) for i, (t0, sg) in enumerate(((.55, 1), (.95, -1), (1.36, 1))) for u in ((t - t0)/.55,) if 0 < u < 1}
T_ENO = 2.60
def _enojo():
    """Intenta gruñir. Le sale una vez, chiquito. Se escucha a sí mismo, le da vergüenza y pide perdón con las orejas."""
    a = con(P0(), cadera=(.01, -.070, 0), giro=(4, 0, 0), torso=(9, 0, 0), cabeza=(8, 0, 0), boca=0, lengua=(0, 0), sonrie=(-.2, -.2), cenoD=20, cenoI=20, cejaD=-.05, cejaI=-.05, parpadoD=.32, parpadoI=.32, gola=.35, manoD=puño('D', (.600, .820, .160), (-.2, .3, .93), (0, -.98, .2), 'T', polo=(1.0, -.2, -.7)), orejaD=(0, 10, 0), orejaI=(0, 10, 0)); g = con(a, grune=(1, 1), boca=7, cabeza=(10, 0, 3), gola=.55); l = con(a, torso=(-2, 0, 0), cabeza=(-7, 0, 0), boca=26, grune=(1, 1), gola=.7, asoma=(.045, .010))
    q = con(P0(), torso=(-3, 0, 0), cabeza=(-4, 0, 0), boca=5, lengua=(0, 0), sonrie=(0, 0), parpadoD=-.06, parpadoI=-.06, cejaD=.12, cejaI=.12, cenoD=-8, cenoI=-8, pupila=.34); v = con(P0(), cadera=(.01, -.060, 0), giro=(5, 0, 0), torso=(12, 0, 0), cabeza=(14, 12, 9), boca=0, lengua=(0, 0), sonrie=(.5, .5), cenoD=-20, cenoI=-20, cejaD=.12, cejaI=.12, parpadoD=.02, parpadoI=.02, pupila=1.0, mirada=(0, 9), rubor=1.0, manoD=palma('D', (.150, 1.250, .560), (-.35, .90, .10), (-.6, 0, -.8), .4, 'T', polo=(1.0, -.6, -.2)), orejaD=(0, 6, 0), orejaI=(0, 6, 0), colaF=(0, .6, 0, 0))
    def suma(p, t): k = tramo(t, .34, .84, .06, .08); mas(p, cabeza=(1.2*k*math.sin(TAU*t*16), 0, 1.0*k*math.sin(TAU*t*13)), boca=1.6*k*math.sin(TAU*t*19)); mas(p, cola=(0, 14*tramo(t, 1.7, 2.6, .1, .1)*math.sin(TAU*t*2.6), 0))
    return claves([(0, P0()), (.22, a), (.42, g), (.80, g), (.92, l), (1.06, l), (1.20, q), (1.48, q), (1.74, v), (2.28, v), (T_ENO, P0())], suma=suma)
def fx_enojo(t, W, pos): u = (t - .26)/.86; return junta({'Vena': (en_cab(W, pos, .35, .46, .10), ry(.25), nace(u, .10, .10)*(1.6 + .3*math.sin(TAU*t*3.2)))} if 0 < u < 1 else {}, {f'Gota{i}': (en_cab(W, pos, .34, .30 - .22*q, .30), I3, .9*nace(q, .2, .2)) for i in range(1) for q in ((t - 1.24)/.70,) if 0 < q < 1})
T_TRI = 3.40
def _tristeza():
    """Orejas, cola y cejas, todo para abajo. Los ojos, enormes. Suspira y mira de reojo, por si alguien lo consuela."""
    a = con(P0(), cadera=(-.030, -.100, 0), giro=(6, -4, -2), torso=(15, -6, -5), cabeza=(17, -8, -8), boca=0, lengua=(0, 0), parpadoD=.18, parpadoI=.18, cenoD=-24, cenoI=-24, cejaD=.13, cejaI=.13, pupila=1.0, sonrie=(-1, -1), orejaD=(10, 8, 0), orejaI=(10, 8, 0), manoD=palma('D', (-.300, 1.080, .480), (-.85, .20, .20), (0, 0, -1), .4, 'T', polo=(1.0, -.4, -.2)), colaF=(0, 1, 0, 0), gola=-.10); b = con(a, cabeza=(6, 12, -10), mirada=(8, 7), torso=(12, -4, -5), parpadoD=.02, parpadoI=.02); c = con(a, cabeza=(24, -12, -6), torso=(20, -6, -5), parpadoD=.90, parpadoI=.90)
    def suma(p, t): q = tramo(t, .70, 2.60, .2, .2); mas(p, boca=1.8*q*max(0, math.sin(TAU*t*6.0)), nariz=-4*q*campana(t, 1.95, .10)); h = tramo(t, 1.85, 2.08, .05, .08); mas(p, torso=(-5*h, 0, 0), respira=1.8*h); p['cola'][1] += 8*campana(t, 1.5, .25)
    return claves([(0, P0()), (.42, a), (1.00, a), (1.34, b), (2.02, b), (2.36, c), (2.82, c), (T_TRI, P0())], suma=suma)
def fx_tristeza(t, W, pos):
    d = {}; k = tramo(t, .35, 2.90, .30, .25); c = en_cab(W, pos, 0, 0, -.02)*V(1, 0, 1) + V(0, 2.62 + .03*math.sin(TAU*t*.7), 0)
    if k > .01:
        d['Nube'] = (c, I3, 1.7*k)
        for i in range(6): u = (t*1.1 + .37*i) % 1.0; d[f'Lluvia{i}'] = (c + V(-.26 + .104*i, -.12 - .95*u, .16*math.sin(i*2.4)), I3, 1.2*k*nace(u, .10, .20))
    for i, (t0, sg) in enumerate(((1.05, 1), (1.75, -1), (2.25, 1))):
        u = (t - t0)/.95
        if 0 < u < 1: d[f'Gota{i}'] = (en_cab(W, pos, sg*.19, -.045 - .15*min(1, u*1.7), .335 + .03*min(1, u*1.7)) - V(0, 1.7*max(0, u - .58)**2*3, 0), I3, .75*nace(u, .25, .12))
    return d
T_SOR = 1.60
def _sorpresa():
    """¡! Salta con las cuatro patas, y las orejas suben después que él. Era una hoja. Se ríe de sí mismo."""
    a = con(P0(), raiz=(0, .170, -.030), cadera=(.01, .030, 0), giro=(-6, 0, 0), torso=(-9, 0, 0), cabeza=(-5, 0, 0), boca=22, lengua=(.1, 0), parpadoD=-.14, parpadoI=-.14, cenoD=-16, cenoI=-16, cejaD=.15, cejaI=.15, sonrie=(-.3, -.3), pupila=.30, gola=.9, colaF=(1, 0, 0, 0), falda=.7, pieD=pie(.090, .110, .060, 0, 26, 24), pieI=pie(-.095, .080, -.020, 0, -26, 30), manoD=palma('D', (.760, 1.480, .200), (.50, .75, .35), (-.2, 0, 1), -.02, 'T'), manoI=palma('I', (-.700, 1.420, .300), (-.45, .75, .45), (.2, 0, 1), -.02, 'T'), orejaD=(0, 10, 0), orejaI=(0, 10, 0)); b = con(a, raiz=(0, 0, 0), cadera=(.01, -.130, -.030), torso=(2, 0, 0), falda=0, pieD=pie(.090, 0, .060, 0, 26), pieI=pie(-.095, 0, -.060, 0, -26), orejaD=(0, -74, 0), orejaI=(0, -74, 0), manoD=palma('D', (.300, 1.240, .560), (-.25, .85, .40), (-.3, 0, 1), .1, 'T', polo=(1.0, -.6, -.2)), manoI=palma('I', (-.300, 1.240, .560), (.25, .85, .40), (.3, 0, 1), .1, 'T', polo=(1.0, -.6, -.2)))
    c = con(P0(), cadera=(.01, -.060, .030), torso=(8, 6, 0), cabeza=(14, 16, 10), boca=0, lengua=(0, 0), pupila=.45, parpadoD=0, parpadoI=0, cejaD=.12, cejaI=.02, manoD=RELAJA_D, manoI=EN_BASTON(.02)); f = con(P0(), cabeza=(-6, 0, -7), torso=(-4, 0, 0), feliz=1.0, **{**FELIZ, 'boca': 22})
    def suma(p, t): k = tramo(t, .20, .52, .05, .10); mas(p, cabeza=(0, 1.2*k*math.sin(TAU*t*17), 0), torso=(0, 1.0*k*math.sin(TAU*t*17 + 1), 0)); menea(p, t, tramo(t, 1.05, 1.6, .1, .1), 3.4, 30, 3)
    return claves([(0, P0()), (.10, a), (.18, con(a, raiz=(0, .180, -.030), orejaD=(0, -40, 0), orejaI=(0, -40, 0))), (.29, b), (.50, con(b, orejaD=(0, -20, 0), orejaI=(0, -20, 0))), (.72, c), (.98, c), (1.14, f), (1.34, f), (T_SOR, P0())], suma=suma)
def fx_sorpresa(t, W, pos): u = (t - .07)/.80; v = (t - .52)/.75; return junta({'Admira': (en_cab(W, pos, 0, .90 + .10*math.sin(math.pi*min(1, u*3)), .05), rz(-.10), nace(u, .10, .2)*(1.6 + .55*campana(u, .10, .10)))} if 0 < u < 1 else {}, {'HojaF1': (V(.26 + .10*math.sin(5*v), 1.45 - 1.38*v, .72), ry(4*v) @ rz(1.2*math.sin(5*v)), 1.9*nace(v, .1, .15))} if 0 < v < 1 else {})
T_CAR = 3.20
def _carino():
    """Abre los brazos, junta al amigo que haya y lo aprieta. La cola le mueve el cuerpo entero."""
    ab = LI(cadera=(.01, -.030, 0), torso=(-6, 0, 0), cabeza=(-6, 0, -5), parpB=(.4, .4), pupila=1.0, manoD=palma('D', (.840, 1.180, .400), (.70, .25, .65), (-.6, .1, .7), .08, 'T'), manoI=palma('I', (-.840, 1.180, .400), (-.70, .25, .65), (.6, .1, .7), .08, 'T'), **FELIZ); a = LI(cadera=(.01, -.060, 0), giro=(3, 0, 0), torso=(5, 0, 0), cabeza=(2, 0, 10), feliz=1.0, sonrie=(1, 1), rubor=1.0, boca=5, lengua=(0, 0), manoD=palma('D', (-.090, 1.090, .540), (-.95, .20, .10), (0, 0, -1), .20, 'T', polo=(1.0, -.4, .0)), manoI=palma('I', (.090, .960, .560), (.95, .20, .10), (0, 0, -1), .20, 'T', polo=(1.0, -.4, .0)))
    def suma(p, t): k = tramo(t, .25, 2.90, .20, .25); q = tramo(t, .95, 2.50, .15, .2); a_ = TAU*(t - .9)*.9; mas(p, torso=(0, 0, 6*q*math.sin(a_)), cadera=(.026*q*math.sin(a_), 0, 0), cabeza=(0, 0, 7*q*math.sin(a_ - .4)), respira=.8*q); menea(p, t, k, 3.6, 40, 6)
    return claves([(0, P0()), (.42, ab), (.68, ab), (.92, a), (2.38, a), (2.66, con(ab, manoD=palma('D', (.700, 1.140, .400), (.50, .45, .65), (-.6, .1, .7), .1, 'T'), manoI=palma('I', (-.700, 1.140, .400), (-.50, .45, .65), (.6, .1, .7), .1, 'T'))), (T_CAR, P0())], suma=suma)
def fx_carino(t, W, pos): c = en_cab(W, pos, 0, .46, .20); return junta({}, *[corazones(t, t0, c + V(dx, 0, 0), 3, 1.0, 1.15) for t0, dx in ((.96, .10), (1.95, -.10))])
T_ORG = 2.90
def _orgullo():
    """Levanta su bastón como el que por fin lo trajo de vuelta. El palo se acuerda de cuando era árbol, y florece."""
    a = con(P0(), espL=SIN_BAS, cadera=(0, -.090, 0), giro=(5, 0, 0), torso=(8, 0, 0), cabeza=(6, 0, 0), boca=6, lengua=(0, 0), **espada((-.420, 1.000, .460), (-.10, .99, .06), (.3, 0, 1), polo=(1.0, -.4, -.5))); g = con(P0(), espL=SIN_BAS, cadera=(0, .010, .020), giro=(-3, 0, 0), torso=(-12, 0, 0), cabeza=(-15, -12, 0), manoD=palma('D', (.640, .860, .120), (.55, -.70, .45), (-.2, -.3, -.95), .1, 'T', polo=(1.0, -.1, -.6)), pieD=pie(.050, 0, .110, 0, 22), pieI=pie(-.050, 0, -.080, 14, -26), colaF=(.9, 0, 0, 0), viento=1.0, **{**FELIZ, 'parpadoD': .20, 'parpadoI': .20, 'boca': 10, 'lengua': (0, 0)}, **espada((-.560, 1.560, .220), (-.12, .99, .04), (.3, 0, 1), d=(.1, .6, .8), polo=(1.0, 0, -.3))); m_ = con(g, cabeza=(-22, -24, 6), parpadoD=-.05, parpadoI=-.05, cejaD=.13, cejaI=.13, boca=16); f = con(g, cabeza=(-12, 0, -8), feliz=1.0, boca=24, lengua=(.7, .5))
    def suma(p, t): k = tramo(t, .35, 2.4, .3, .3); mas(p, respira=1.2*k, gola=.05*k*math.sin(TAU*t*1.7)); menea(p, t, .7*k, 2.2, 30, 0)
    return claves([(0, P0()), (.20, a), (.46, g), (1.00, g), (1.22, m_), (1.62, m_), (1.82, f), (2.32, f), (2.60, con(a, boca=14, lengua=(.5, .5), torso=(3, 0, 0), cabeza=(0, 0, 0))), (T_ORG, P0())], suma=suma)
def fx_orgullo(t, W, pos): c = en_bas_(W, pos); return junta(flores(t, 1.02, c, 5, .15, 1.45, alto=.10), hojas(t, 1.02, c, 6, .8, 1.3, sube=.25), {f'Destello{i}': (c + V(.22*math.cos(2.1*i), .16*math.sin(3*i) + .05, .16), rz(i + 1.6*u), 1.5*nace(u, .30, .55)) for i in range(3) for u in ((t - .60 - .20*i)/.55,) if 0 < u < 1})
def en_bas_(W, pos, u=1.05): return en_hoja(W, pos, u)
T_BAI = 1.92
def p_baile(t):
    """Baila de pata en pata, con las manos arriba y las orejas al compás, y en cada vuelta mueve la cola para el otro lado."""
    T = T_BAI; f = t/T*4; b = abs(math.sin(math.pi*f)); w = math.sin(TAU*t/T); k = .5 + .5*math.sin(TAU*t/T + .3); k = suave(suave(k)); A = lambda l, u: palma(l, mz(V((1 if l == 'D' else -1)*.440, .980, .480), V((1 if l == 'D' else -1)*.780, 1.640, .200), u), mz(V((1 if l == 'D' else -1)*-.30, .50, .80), V((1 if l == 'D' else -1)*.35, .92, .10), u), (0, -.1, 1), .30 - .28*u, 'T', polo=(1.0, -.6, -.3))
    p = LI(cadera=(.010 + .060*w, -.100 + .070*b, 0), giro=(2, 13*w, 8*w), torso=(-2, -17*w, -12*w), cabeza=(-6 + 8*(1 - b), 9*w, -10*w), feliz=float(.25 < t/T < .75), parpadoD=0, parpadoI=0, manoD=A('D', k), manoI=A('I', 1 - k), pieD=pie(.080, 0, .050, 26*max(0, -w), 26), pieI=pie(-.085, 0, -.010, 26*max(0, w), -26), colaF=(.5, 0, 0, 0), orejaD=(0, -34*b, 0), orejaI=(0, -34*b, 0), gola=.06*b, **{**FELIZ, 'boca': 13 + 10*b}); menea(p, t, 1.0, 4/T*1.5, 34, 0); return p
def fx_baile(t, W, pos): return {f'Nota{i}': (en_cab(W, pos, 0, 0, 0)*V(1, 0, 1) + V(sg*(.64 + .14*u) + .05*math.sin(TAU*u*1.5), 1.90 + .62*u, .05), rz(-.32*math.sin(TAU*u*1.5)), 1.5*nace(u, .16, .30)) for i in range(3) for u in ((t/T_BAI + i/3) % 1.0,) for sg in (1 if i % 2 else -1,)}

# ------------------------------------------------------------------------------ cuando lo dejan solo
T_SAC = 2.90
def _sacude():
    """Se sacude el agua como todo perro, del hocico a la punta de la cola, y queda despeinado y feliz."""
    a = LI(cadera=(.01, -.140, 0), giro=(10, 0, 0), torso=(15, 0, 0), cabeza=(8, 0, 0), pieD=pie(.095, 0, .080, 0, 24), pieI=pie(-.105, 0, -.040, 0, -28), manoD=mano((.660, .740, .260), (-.24, .10, .96), (.20, -.94, .24), .30, 'T', polo=(1.0, -.1, -.7)), manoI=mano((-.660, .740, .260), (.24, .10, .96), (-.20, -.94, .24), .30, 'T', polo=(1.0, -.1, -.7)), parpadoD=1, parpadoI=1, cenoD=0, cenoI=0, boca=6, lengua=(.3, 0), sonrie=(.4, .4)); f = LI(cadera=(.01, -.020, 0), torso=(-7, 0, 0), cabeza=(-9, 0, 5), gola=.55, voltea=.8, orejaI=(0, -10, 0), **FELIZ)
    def suma(p, t):
        k = tramo(t, .36, 1.70, .12, .30); w = lambda d: math.sin(TAU*(t - d)*5.4); mas(p, cabeza=(0, 32*k*w(0), 18*k*w(.02)), torso=(0, 15*k*w(.035), 7*k*w(.035)), giro=(0, 9*k*w(.07), 5*k*w(.07)), cola=(0, 36*k*w(.10), 22*k*w(.13)), gola=.35*k, orejaD=(0, -62*k*abs(w(.03)), 0), orejaI=(0, -62*k*abs(w(.03)), 0), boca=6*k*max(0, w(.05)), lengua=(.6*k*max(0, w(.05)), 0), falda=.25*k)
        for l, sg in (('D', 1), ('I', -1)): p['mano' + l][0] += sg*.06*k*abs(w(.05)); p['mano' + l][1] += .05*k*w(.06)*sg
        menea(p, t, tramo(t, 1.9, 2.7, .1, .2), 3.2, 32, 4)
    return claves([(0, P0()), (.32, a), (1.60, a), (1.92, f), (2.38, f), (T_SAC, P0())], suma=suma)
def fx_sacude(t, W, pos):
    d = {}
    for i in range(10):
        for q in range(4):
            t0 = .40 + .05*i + .30*q; u = (t - t0)/.55; g = TAU*(i*.381 + q*.27)
            if 0 < u < 1 and t0 < 1.65: ve = V(math.sin(g)*.9, .75 - 2.2*u, math.cos(g)*.8); d[f'Salpica{i}'] = (V(math.sin(g)*(.34 + .95*u), 1.15 + .42*math.sin(3*i) + .42*u - 1.15*u*u, math.cos(g)*(.30 + .80*u)), lleva(Z_, uni(ve)), 2.0*nace(u, .12, .4))
    return d
T_PER = 5.60
def _perdidas():
    """Mete la pata en la bolsa y saca un ovillo. ¿Es tuyo? ¿Y tuyo? Nada. Saca un botón: se lo prueba de ojo, le queda igual. Se ríe solo y guarda todo: ya aparecerá el dueño."""
    B = (.330, .800, .370); saca = con(P0(), torso=(8, 6, 2), cabeza=(22, 18, 6), boca=6, lengua=(.35, .4), sonrie=(.8, .8), manoD=palma('D', B, (-.10, -.90, .25), (-.9, .1, .1), .7, 'R', polo=(1.0, -.1, -.6))); OF = lambda x, y, z: palma('D', (x, y, z), (.05 + .3*x, .10, .95), (0, 1, 0), .25, 'R', polo=(1.0, -.6, -.3))
    q1 = con(P0(), cadera=(.02, -.040, .010), torso=(4, 14, 0), cabeza=(-2, 16, 14), boca=0, lengua=(0, 0), sonrie=(.7, .7), cejaD=.13, cejaI=.05, cenoD=-8, cenoI=-6, pupila=1.0, manoD=OF(.560, 1.080, .560)); q2 = con(q1, torso=(4, -16, 0), cabeza=(-2, -20, -14), cejaD=.05, cejaI=.13, manoD=OF(.120, 1.060, .680)); no = con(P0(), torso=(6, 0, 0), cabeza=(12, 0, 4), boca=0, lengua=(0, 0), sonrie=(-.4, -.4), cenoD=-16, cenoI=-16, cejaD=.08, cejaI=.08, manoD=palma('D', (.420, 1.000, .480), (-.2, .10, .95), (0, 1, 0), .5, 'R', polo=(1.0, -.4, -.4)))
    mira = con(P0(), torso=(2, 0, 0), cabeza=(8, 8, -6), boca=0, lengua=(0, 0), pupila=.8, cejaD=.12, cejaI=.12, manoD=palma('D', (.250, 1.260, .680), (-.25, .95, .1), (0, 0, -1), .55, 'R', polo=(1.0, -.6, -.2))); ojo = con(P0(), torso=(-4, 0, 0), cabeza=(-4, 0, 9), manoD=palma('D', (.400, 1.490, .560), (-.62, .74, .25), (-.35, -.05, -.9), .62, 'C', polo=(1.0, -.5, -.1)), **{**FELIZ, 'boca': 14, 'lengua': (0, 0)}); r = con(ojo, cabeza=(-10, 0, -6), boca=28, lengua=(.6, .4), cejaD=.12, cejaI=.12)
    def suma(p, t): menea(p, t, .55*tramo(t, .1, 5.4, .2, .3), 2.6, 26, 2); k = tramo(t, .34, .62, .06, .06) + tramo(t, 2.62, 2.88, .06, .06); mas(p, manoD=mm(.018*k*math.sin(TAU*t*7), .014*k*math.sin(TAU*t*9), 0)); q = tramo(t, 4.10, 4.80, .08, .1); mas(p, boca=6*q*math.sin(TAU*t*5), torso=(2.4*q*math.sin(TAU*t*5), 0, 0))
    return claves([(0, P0()), (.34, saca), (.62, saca), (.92, q1), (1.36, q1), (1.62, q2), (2.04, q2), (2.32, no), (2.64, saca), (2.90, saca), (3.16, mira), (3.52, mira), (3.78, ojo), (4.12, ojo), (4.28, r), (4.80, r), (5.10, saca), (5.24, saca), (T_PER, P0())], suma=suma)
def fx_perdidas(t, W, pos):
    d = {}; c = palma_c(W, pos, 'D'); n = uni(W['ManoD'] @ E_['e'].ma['D']['n']); dd = uni(W['ManoD'] @ E_['e'].ma['D']['d'])
    k = suave((t - .60)/.10)*(1 - suave((t - 2.62)/.08))
    if k > .01: d['OvilloG'] = (c + n*.100, rx(.4*math.sin(3*t)) @ rz(.5*math.sin(2.3*t)), 1.0*k)
    k = suave((t - 2.88)/.10)*(1 - suave((t - 5.10)/.08))
    if k > .01: h = -n; q = tramo(t, 3.62, 5.02, .16, .10); C_ = W['Cabeza']; x = mz(c + dd*.105 + n*.02, pos['OjoD'] + C_ @ uni(V(.34, .03, 1))*.150, q); d['BotonG'] = (x, mezcla_giro(lleva(Z_, uni(V(0, .05, 1))), C_ @ ry(.34), q) @ rz(.2*math.sin(3*t)), 1.05*k)
    for i in range(2):                                                                                                  # se le ocurre lo del ojo
        u = (t - 3.74 - .14*i)/.5
        if 0 < u < 1: d[f'Destello{i}'] = (en_cab(W, pos, .42, .26 + .12*i, .40), rz(1.6*u + i), 1.4*nace(u, .3, .5))
    return d
T_PAL = 4.60
def _palo():
    """¿Me lo tiras? Ofrece su bastón con las dos manos, el trasero en alto y los ojos enormes. Nadie lo toma. No importa: lo abraza, que igual es suyo."""
    D2 = dict(u2=.300, ug=-.200, uq=.05); of = lambda y=.940, z=.640, **k: espada((0, y, z), (1, .03, 0), (0, .2, 1), d=(.25, .1, .95), d2=(-.25, .1, .95), polo=(1.0, -.6, -.4), polo2=(1.0, -.6, -.4), **D2)
    t1 = con(P0(), espL=SIN_BAS, cadera=(0, -.060, 0), torso=(6, 0, 0), cabeza=(6, 0, 0), **of(1.000, .480)); o = con(P0(), espL=SIN_BAS, cadera=(0, -.130, -.060), giro=(14, 0, 0), torso=(16, 0, 0), cabeza=(-9, 0, 0), pieD=pie(.080, 0, .100, 0, 22), pieI=pie(-.080, 0, -.080, 0, -24), pupila=1.0, colaF=(.7, 0, 0, 0), **{**FELIZ, 'boca': 12, 'cejaD': .13, 'cejaI': .13}, **of(.880, .720)); o2 = con(o, cabeza=(-8, 14, 16), boca=0, lengua=(0, 0), sonrie=(.6, .6)); o3 = con(o, cabeza=(-8, -14, -16), boca=0, lengua=(0, 0), sonrie=(.4, .4)); no = con(t1, torso=(9, 0, 0), cabeza=(14, 0, 0), boca=0, lengua=(0, 0), sonrie=(-.6, -.6), cenoD=-20, cenoI=-20, cejaD=.10, cejaI=.10, pupila=1.0, colaF=(0, .6, 0, 0))
    ab = con(P0(), espL=SIN_BAS, cadera=(0, -.040, 0), torso=(-3, 0, 4), cabeza=(4, -10, -14), feliz=1.0, sonrie=(1, 1), rubor=1.0, boca=5, lengua=(0, 0), manoD=palma('D', (-.080, 1.170, .500), (-.92, .30, .15), (0, 0, -1), .3, 'T', polo=(1.0, -.5, .0)), **espada((-.200, .950, .520), (-.10, .99, .04), (.3, 0, 1), d=(.9, .1, .3), polo=(1.0, -.6, -.2)))
    def suma(p, t): menea(p, t, tramo(t, .4, 2.6, .2, .2), 3.4, 36, 6); k = tramo(t, .62, 1.24, .05, .08); mas(p, raiz=(0, .050*k*abs(math.sin(TAU*(t - .62)*1.6)), 0)); orejas(p, k*abs(math.sin(TAU*(t - .56)*1.6)), -30); q = tramo(t, 3.2, 4.1, .1, .1); mas(p, torso=(0, 0, 5*q*math.sin(TAU*t*.9))); menea(p, t, .5*q, 2.6, 24, 0)
    return claves([(0, P0()), (.24, t1), (.54, o), (1.26, o), (1.46, o2), (1.90, o2), (2.08, o3), (2.44, o3), (2.68, no), (2.94, no), (3.24, ab), (4.02, ab), (4.30, con(P0(), espL=SIN_BAS, **espada((-.560, .990, .400), (-.05, 1, .03), (.3, 0, 1), polo=(1.0, -.4, -.5)))), (T_PAL, P0())], suma=suma)
def fx_palo(t, W, pos): return corazones(t, 3.18, en_cab(W, pos, -.05, .46, .20), 3, .95, 1.0)
T_JUE = 3.00
def _juega():
    """¡A jugar! El pecho al suelo, el trasero arriba y la cola como un ventilador. Dos ladridos, un brinco al lado y otro."""
    M = lambda sg, z=.62: palma('D' if sg > 0 else 'I', (sg*.300, .070, z), (sg*.12, -.15, .98), (0, -1, -.1), .05, 'R', polo=(1.0, .5, -.6)); h = LI(cadera=(.01, -.090, -.140), giro=(46, 0, 0), torso=(34, 0, 0), cabeza=(-14, 0, 0), manoD=M(1), manoI=M(-1), pieD=pie(.090, 0, -.080, 0, 20), pieI=pie(-.095, 0, -.140, 0, -22), colaF=(.8, 0, 0, 0), cola=(16, 0, 0), pupila=.9, **FELIZ); lad = con(h, cabeza=(-24, 0, 0), boca=34, asoma=(.03, .03), lengua=(.2, 0)); s = lambda sg: LI(raiz=(sg*.10, .150, 0), cadera=(.01, -.060, -.040), giro=(14, sg*20, 0), torso=(14, 0, 0), cabeza=(-14, 0, sg*-8), manoD=palma('D', (.560, .900, .480), (.2, .2, .95), (0, -1, 0), .2, 'T'), manoI=palma('I', (-.560, .900, .480), (-.2, .2, .95), (0, -1, 0), .2, 'T'), pieD=pie(.080, .080, .060, 0, 22, 20), pieI=pie(-.085, .050, -.040, 0, -24, 26), orejaD=(0, -60, 0), orejaI=(0, -60, 0), falda=.6, **{**FELIZ, 'boca': 26})
    b = lambda sg: con(h, raiz=(sg*.10, 0, 0), giro=(46, sg*14, 0), cabeza=(-14, 0, sg*-10))
    def suma(p, t): menea(p, t, tramo(t, .2, 2.7, .1, .25), 4.4, 40, 0)
    return claves([(0, P0()), (.30, h), (.52, h), (.60, lad), (.70, h), (.80, lad), (.92, h), (1.16, s(1)), (1.34, b(1)), (1.58, b(1)), (1.80, s(-1)), (1.98, b(-1)), (2.10, con(b(-1), cabeza=(-24, 0, 10), boca=34)), (2.22, b(-1)), (2.44, b(-1)), (T_JUE, P0())], suma=suma)
def fx_juega(t, W, pos): return junta(polvo(t, .285, V(.26, .05, .62), 3, .6, .36, base=0, abre=.35), polvo(t, .285, V(-.26, .05, .62), 3, .6, .36, base=3, abre=.35), {f'Nota{i}': (en_cab(W, pos, .30 - .6*i, .10, .55) + V((.30 - .6*i)*u, .30*u, .05), rz(-.3*math.sin(6*u)), 1.3*nace(u, .18, .35)) for i, t0 in enumerate((.60, .80)) for u in ((t - t0)/.55,) if 0 < u < 1})
T_MAR_ = 5.20
def _mariposa():
    """Una mariposa se le para en la nariz. No respira. La mira con los dos ojos. No… no… ¡achís!"""
    v = lambda x, y, **k: con(P0(), cabeza=(y, x, 0), mirada=(x*.35, -y*.4), boca=5, lengua=(.2, 0), cejaD=.10, cejaI=.10, parpadoD=-.04, parpadoI=-.04, pupila=.8, **k); q = con(P0(), cabeza=(-6, 0, 0), torso=(-2, 0, 0), boca=0, lengua=(0, 0), sonrie=(.2, .2), parpadoD=-.08, parpadoI=-.08, cejaD=.15, cejaI=.15, cenoD=-8, cenoI=-8, pupila=.36, mirada=(0, -14), manoD=palma('D', (.560, .900, .420), (.3, .1, .95), (0, -1, 0), .0, 'T')); q2 = con(q, cabeza=(-6, 0, 9), sonrie=(1, 1), rubor=1.0); u_ = con(q, torso=(-10, 0, 0), cabeza=(-20, 0, 0), boca=14, parpadoD=.75, parpadoI=.75, sonrie=(-.4, -.4), cenoD=-14, cenoI=-14); ac = con(P0(), cadera=(.01, -.160, 0), giro=(12, 0, 0), torso=(26, 0, 0), cabeza=(26, 0, 0), boca=30, parpadoD=1, parpadoI=1, sonrie=(-.3, -.3), gola=.6, manoD=palma('D', (.700, .860, -.120), (.6, -.4, -.5), (0, -.8, .3), .1, 'T'), manoI=EN_BASTON(-.02), orejaD=(0, -70, 0), orejaI=(0, -70, 0)); f = con(P0(), torso=(2, 0, 0), cabeza=(-4, 0, 8), boca=0, lengua=(0, 0), parpadoD=-.05, parpadoI=-.05, cejaD=.10, cejaI=.10, pupila=.5); ad = con(P0(), torso=(-6, -4, 0), cabeza=(-18, -14, 0), manoD=palma('D', (.620, 1.560, .320), (.1, 1, .05), (0, 0, 1), .05, 'T', polo=(1.0, -.5, -.3)), **FELIZ)
    def suma(p, t):
        k = tramo(t, 1.35, 2.75, .1, .1); mas(p, cabeza=(0, 0, .5*k*math.sin(TAU*t*8)), cola=(8*k, 0, 0)); h = tramo(t, 2.80, 3.36, .1, .04); mas(p, nariz=-5*h*abs(math.sin(TAU*t*5)), torso=(-2*h*math.sin(TAU*t*2.5), 0, 0)); menea(p, t, tramo(t, 4.1, 5.0, .1, .2), 3.2, 32, 3); z = tramo(t, 4.12, 4.70, .06, .1); w = math.sin(TAU*t*3)*z; q_ = p['manoD']; R = rz(-math.radians(20*w)); q_[3:6], q_[6:9] = R @ q_[3:6], R @ q_[6:9]
    return claves([(0, P0()), (.30, v(24, -8)), (.62, v(-18, -14)), (.92, v(8, -8)), (1.22, q), (1.95, q), (2.15, q2), (2.70, q2), (2.92, u_), (3.34, con(u_, torso=(-14, 0, 0), cabeza=(-24, 0, 0), boca=22)), (3.44, ac), (3.58, ac), (3.80, f), (4.04, f), (4.22, ad), (4.72, ad), (T_MAR_, P0())], suma=suma)
def fx_mariposa(t, W, pos):
    na = pos['Nariz'] + W['Nariz'] @ V(0, .075, -.010); pv = [(0, V(1.10, 1.95, .60)), (.34, V(.62, 1.72, .95)), (.66, V(-.55, 1.95, .92)), (.96, V(.22, 1.86, 1.02))]; X_v = lambda s: curva(pv, min(s, .96))
    if t < 1.22: k = suave((t - .92)/.28); x = X_v(t)*(1 - k) + na*k; al = 10; e = suave(t/.2)
    elif t < 3.40: x, al, e = na, 1.1, 1.0
    else: u = (t - 3.40)/1.55; x = na*(1 - suave(u*2)) + (V(-.10, 1.75, 1.0) + V(-.9*u, .75*u + .10*math.sin(9*u), .3*u))*suave(u*2); al, e = 11, 1 - suave((u - .75)/.25)
    if e < .01: return {}
    ho = t < 1.22 or t >= 3.40; ab = (18 + 48*math.sin(TAU*t*al)) if ho else (30 + 34*math.sin(TAU*t*al)); R = ry(.5*math.sin(2.1*t) + (math.pi if 1.1 < t < 3.4 else 0)) @ rx(-.25); y = V(0, .02*math.sin(TAU*t*al), 0) if ho else V(0, 0, 0); d = {'Mariposa': (x + y, R, 1.55*e)}
    for l, sg in (('D', 1), ('I', -1)): d['Mala' + l] = (x + y + R @ V(sg*.006, .004, .005)*1.55*e, R @ rz(sg*math.radians(ab)), 1.55*e)
    return junta(d, gotas(t, 3.43, en_cab(W, pos, 0, -.10, .62), 10, .55, .45, alto=.3, hacia=(0, -.1, .8)))
T_ESTI = 3.20
def _estira():
    """Se despereza como perro: primero para adelante, con el pecho abajo; después para atrás, con un bostezo enorme."""
    M = lambda sg: palma('D' if sg > 0 else 'I', (sg*.260, .420, .800), (sg*.05, -.05, 1), (0, -1, 0), .0, 'R', polo=(1.0, .3, -.6)); a = LI(cadera=(.01, -.040, -.120), giro=(38, 0, 0), torso=(34, 0, 0), cabeza=(-6, 0, 0), manoD=M(1), manoI=M(-1), parpadoD=.85, parpadoI=.85, boca=4, lengua=(0, 0), sonrie=(1, 1), colaF=(.8, 0, 0, 0), cola=(20, 0, 0)); g = LI(cadera=(.01, .025, .040), giro=(-6, 0, 0), torso=(-19, 0, 0), cabeza=(-24, 0, 6), pieD=pie(.050, 0, .050, 22, 20), pieI=pie(-.050, 0, -.030, 22, -24), manoD=puño('D', (.720, 1.740, -.040), (-.2, .1, -.95), (.1, .97, .1), 'T', polo=(1.0, -.1, -.3)), manoI=puño('I', (-.720, 1.700, -.080), (.2, .1, -.95), (-.1, .97, .1), 'T', polo=(1.0, -.1, -.3)), parpadoD=1, parpadoI=1, cenoD=0, cenoI=0, boca=44, lengua=(.55, -.4), gola=.25, orejaD=(20, 0, 0), orejaI=(20, 0, 0)); r = LI(cadera=(.01, -.040, 0), torso=(6, 0, 0), cabeza=(8, 0, -5), parpadoD=.55, parpadoI=.65, boca=3, lengua=(0, 0), sonrie=(.8, .8))
    def suma(p, t): k = tramo(t, .50, .98, .10, .10) + tramo(t, 1.45, 2.10, .10, .10); w = math.sin(TAU*t*13); mas(p, manoD=mm(0, .008*k*w, 0), manoI=mm(0, -.008*k*w, 0), cabeza=(0, 0, 1.0*k*w), cola=(0, 5*k*w, 0)); q = tramo(t, 2.35, 2.80, .08, .08); mas(p, boca=8*q*max(0, math.sin(TAU*t*3.4)), lengua=(.6*q*max(0, math.sin(TAU*t*3.4)), 0))
    return claves([(0, P0()), (.44, a), (1.00, a), (1.40, g), (2.10, con(g, cabeza=(-26, 0, -5))), (2.34, r), (2.78, r), (T_ESTI, P0())], suma=suma)

# ------------------------------------------------------------------------------ sentarse como perro y dormir de guata
def SEN(**k):
    """Sentado como perro: la cola echada a un lado y las dos manos apoyadas adelante, entre las patas."""
    return con(P0(), **{**dict(cadera=(.010, -.500, -.130), giro=(12, 0, 0), torso=(6, 0, 0), cabeza=(-18, 0, 2), pieD=pie(.120, .010, .260, 0, 34, -6), pieI=pie(-.120, .010, .260, 0, -34, -6), manoD=palma('D', (.130, .075, .440), (.10, -.20, .97), (0, -1, -.1), .10, 'R', polo=(1.0, .2, -.6)), manoI=palma('I', (-.130, .075, .440), (-.10, -.20, .97), (0, -1, -.1), .10, 'R', polo=(1.0, .2, -.6)), colaF=(0, 0, 1, 0), tela=(.2, 86)), **k})
T_SEN, T_SENL, T_PAR_ = 1.10, 5.0, 1.00
def _sienta():
    """Da una vueltecita sobre el lugar, como corresponde, y se deja caer."""
    a = LI(cadera=(.01, -.120, 0), giro=(8, 0, 0), torso=(10, 0, 0), cabeza=(6, 24, 0), raiz_g=(0, 90, 0), pieD=pie(.070, .060, .060, 20, 20), pieI=pie(-.070, 0, -.030, 0, -20)); b = con(a, raiz_g=(0, 230, 0), pieD=pie(.070, 0, .060, 0, 20), pieI=pie(-.070, .060, -.030, 20, -20)); s = SEN(raiz_g=(0, 360, 0), cadera=(.010, -.360, -.150), giro=(20, 0, 0), torso=(18, 0, 0), cabeza=(-10, 0, 0), manoD=palma('D', (.300, .420, .520), (.10, -.50, .85), (0, -1, -.1), .1, 'R'), manoI=palma('I', (-.300, .420, .520), (-.10, -.50, .85), (0, -1, -.1), .1, 'R'), colaF=(0, .4, .5, 0)); f = p_sentado(0.0); f['raiz_g'][1] = 360
    for q in (a, b): q['espL'][:] = P0()['espL']
    return claves([(0, P0()), (.22, a), (.44, b), (.72, s), (.90, con(f, cadera=(.010, -.520, -.130), torso=(12, 0, 0), parpadoD=.6, parpadoI=.6)), (T_SEN, f)])
def fx_sienta(t, W, pos): return polvo(t, .82, V(0, .05, -.30), 4, .7, .4, base=0, abre=.6)
def p_sentado(t):
    """Espera. Barre el suelo con la cola, mira a un lado y al otro, y ladea la cabeza si oye algo."""
    T = T_SENL; b = aire(t, T/2); k = tramo(t, 2.75, 3.85, .10, .16); gi = curva([(0, 0), (.7, -20), (1.9, -22), (2.65, 6), (2.85, 18), (3.9, 18), (4.5, 2), (5.0, 0)], t); p = SEN(); mas(p, torso=(-2.0*b, gi*.10, 0), cabeza=(-1.0*b, gi, 17*k), respira=1.3*b, mirada=(gi*.25, 0), parpadoD=.9*parpadeo(t, 1.1, 4.4), parpadoI=.9*parpadeo(t, 1.1, 4.4), boca=-13*k, lengua=(-.62*k, -.55*k), cejaD=.10*k, orejaD=(0, -12*k, 0), orejaI=(0, -8*k + 9*campana(t, 2.2, .14), 0)); jadea(p, t, 1 - k, 17/T); mas(p, cola=(0, 13*(1 - .8*k)*math.sin(TAU*t*8/T), 8*(1 - .8*k)*math.sin(TAU*t*8/T - .9))); return p
T_DUE, T_DOR, T_DES = 2.60, 4.0, 1.20
def DOR(**k):
    """De guata, con la pera en las manos y las patas estiradas para atrás."""
    return con(P0(), **{**dict(cadera=(.010, -.585, -.260), giro=(82, 0, 0), torso=(-4, 0, 3), cabeza=(2, 8, 6), pieD=pie(.060, .075, -.830, 0, 26, 88), pieI=pie(-.060, .075, -.830, 0, -26, 88), manoD=palma('D', (.170, .055, .860), (-.35, 0, .94), (0, -1, 0), .15, 'R', polo=(1.0, .3, .1)), manoI=palma('I', (-.170, .055, .820), (.35, 0, .94), (0, -1, 0), .15, 'R', polo=(1.0, .3, .1)), parpadoD=1, parpadoI=1, duerme=1.0, boca=1, lengua=(0, 0), sonrie=(.9, .9), cenoD=0, cenoI=0, colaF=(0, .8, 0, 0), tela=(.1, 20)), **k})
def _duerme():
    """Se le cierran los ojos, las manos se le van para adelante solas, y ahí se queda."""
    a = SEN(cabeza=(-4, -4, 8), parpadoD=.76, parpadoI=.82, boca=4, lengua=(0, 0)); w = SEN(cabeza=(-22, 6, 0), parpadoD=.10, parpadoI=.10, cejaD=.06, cejaI=.06, boca=3, lengua=(0, 0)); m1 = con(SEN(), cadera=(.010, -.520, -.180), giro=(46, 0, 0), torso=(14, 0, 0), cabeza=(-14, 0, 4), manoD=palma('D', (.200, .065, .700), (0, -.10, 1), (0, -1, 0), .1, 'R', polo=(1.0, .3, -.3)), manoI=palma('I', (-.200, .065, .700), (0, -.10, 1), (0, -1, 0), .1, 'R', polo=(1.0, .3, -.3)), parpadoD=.6, parpadoI=.6, boca=3, lengua=(0, 0), pieD=pie(.150, .030, -.080, 0, 40, 30), pieI=pie(-.150, .030, -.080, 0, -40, 30), colaF=(0, .4, .5, 0)); m2 = con(DOR(), duerme=0.0, parpadoD=.8, parpadoI=.8, cabeza=(-6, 6, 4), pieD=pie(.100, .060, -.520, 0, 32, 76), pieI=pie(-.100, .060, -.520, 0, -32, 76), cadera=(.010, -.560, -.230))
    return claves([(0, p_sentado(0.0)), (.44, a), (.70, SEN(cabeza=(4, -5, 11), parpadoD=.98, parpadoI=.98, torso=(12, 0, 0), boca=2, lengua=(0, 0))), (.88, w), (1.16, con(a, cabeza=(0, 0, 4))), (1.62, m1), (2.10, m2), (T_DUE, p_dormido(0.0))])
def p_dormido(t):
    """Respira hondo. De pronto sueña que persigue algo: las patas le corren solas y la cola golpea el suelo."""
    T = T_DOR; b = aire(t, T/2, .45); k = tramo(t, 1.55, 2.75, .12, .25); w = math.sin(TAU*t*5); p = DOR(); mas(p, torso=(-2.6*b, 0, 0), cabeza=(1.6*b, 0, 1.2*b), respira=2.2*b, boca=3*b + 3*k*max(0, w), sonrie=(.1*k, .1*k), orejaD=(0, -10*campana(t, 1.3, .14) - 8*k*abs(w), 0), orejaI=(0, -8*k*abs(w), 0), cola=(10*k*max(0, math.sin(TAU*t*3)), 0, 0), pieD=(0, .040*k*max(0, w), .060*k*w, 0, 0, 0, 0, 0), pieI=(0, .040*k*max(0, -w), -.060*k*w, 0, 0, 0, 0, 0), manoD=mm(0, .018*k*max(0, w), .020*k*w), manoI=mm(0, .018*k*max(0, -w), -.020*k*w), nariz=-3*k*abs(math.sin(TAU*t*2.5)), gola=.03*b); return p
def fx_dormido(t, W, pos): return {f'Zeta{i}': (en_cab(W, pos, -.30, .30, .30) + V(-.30*u + .07*math.sin(TAU*u), .85*u, .08), rz(.35*math.sin(TAU*u)), nace(u, .2, .4)*(1.3 + 1.6*u)) for i in range(3) for u in ((t/T_DOR*2 + i/3) % 1.0,)}
def _despierta():
    """Levanta la cabeza de golpe, con una oreja dada vuelta: ¿ya es hora? ¡Ya es hora!"""
    z = DOR(cabeza=(-24, 0, 0), torso=(-14, 0, 0), parpadoD=-.12, parpadoI=-.12, duerme=0.0, cejaD=.14, cejaI=.14, pupila=.34, boca=6, sonrie=(0, 0), voltea=1.0, gola=.4); m1 = con(SEN(), cadera=(.010, -.520, -.180), giro=(46, 0, 0), torso=(10, 0, 0), cabeza=(-16, 0, 0), voltea=.6, manoD=palma('D', (.220, .065, .660), (0, -.10, 1), (0, -1, 0), .1, 'R', polo=(1.0, .3, -.3)), manoI=palma('I', (-.220, .065, .660), (0, -.10, 1), (0, -1, 0), .1, 'R', polo=(1.0, .3, -.3)), pieD=pie(.150, .030, -.080, 0, 40, 30), pieI=pie(-.150, .030, -.080, 0, -40, 30), colaF=(0, .4, .5, 0)); return claves([(0, p_dormido(0.0)), (.10, z), (.36, z), (.74, m1), (T_DES, p_sentado(0.0))])
def _para():
    a = SEN(cadera=(.010, -.420, .020), giro=(30, 0, 0), torso=(26, 0, 0), cabeza=(-8, 0, 0), pieD=pie(.080, 0, .120, 0, 24), pieI=pie(-.080, 0, .060, 0, -26), manoD=palma('D', (.230, .120, .520), (.10, -.20, .97), (0, -1, -.1), .10, 'R'), manoI=palma('I', (-.230, .120, .520), (-.10, -.20, .97), (0, -1, -.1), .10, 'R'), colaF=(0, .3, .4, 0)); b = LI(cadera=(.01, -.170, .010), giro=(14, 0, 0), torso=(18, 0, 0), cabeza=(-8, 0, 0)); c = QUI(cadera=(.008, .012, 0), torso=(-7, 0, 0), cabeza=(-6, 0, 0), boca=20); return claves([(0, p_sentado(0.0)), (.28, a), (.54, b), (.78, c), (T_PAR_, P0())])

def clips():
    II = ('I', 'I')
    return [('Saludo', T_SAL_, _saludo(), None, 30, II), ('Risa', T_RIS, _risa(), fx_risa, 30, II), ('Enojo', T_ENO, _enojo(), fx_enojo, 30, II), ('Tristeza', T_TRI, _tristeza(), fx_tristeza, 30, II), ('Sorpresa', T_SOR, _sorpresa(), fx_sorpresa, 60, II), ('Carino', T_CAR, _carino(), fx_carino, 30, II), ('Orgullo', T_ORG, _orgullo(), fx_orgullo, 30, II), ('Baile_loop', T_BAI, p_baile, fx_baile, 30, '-'),
            ('Se_sacude', T_SAC, _sacude(), fx_sacude, 30, II), ('Perdidas', T_PER, _perdidas(), fx_perdidas, 30, II), ('Palo', T_PAL, _palo(), fx_palo, 30, II), ('Juega', T_JUE, _juega(), fx_juega, 30, II), ('Mariposa', T_MAR_, _mariposa(), fx_mariposa, 30, II), ('Se_estira', T_ESTI, _estira(), None, 30, II),
            ('Se_sienta', T_SEN, _sienta(), fx_sienta, 30, ('I', '-')), ('Sentado_loop', T_SENL, p_sentado, None, 30, '-'), ('Se_para', T_PAR_, _para(), None, 30, ('-', 'I')), ('Se_duerme', T_DUE, _duerme(), None, 30, '-'), ('Dormido_loop', T_DOR, p_dormido, fx_dormido, 30, '-'), ('Despierta', T_DES, _despierta(), None, 30, '-')]
