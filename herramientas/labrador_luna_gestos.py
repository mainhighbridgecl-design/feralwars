"""El Labrador jugable, cuando no pelea: las emociones y lo que hace si lo dejan solo.

Todo le pasa por la guata. Olfatea rastros que terminan en un estornudo, entierra huesos «para después», pide comida con las dos patitas juntas, llora frente a la olla vacía y
baila con la panza. Y cuando cree que nadie lo ve, saca su último pedazo de luna para comérselo… y aparece un perrito que no existe, con cara de hambre. Siempre le da la mitad.
Como quieto ya tiene el báculo plantado, para todo esto le basta con soltarlo (el Rastreador deja el trabuco parado en la culata; las bizcocheras se quedan en su funda).
De sentarse, dormir, estirarse, sacudirse, saludar, reírse, enojarse, asustarse y querer, el oficio es el que le enseñó el Golden; la cara y las mañas son suyas.
"""
from labrador_luna_clips import *
import labrador_luna_clips as C
from labrador_luna_pelea import PE, migas, flores, hojas, gotas
GE = copia('golden_retriever_gestos', golden_retriever_clips=GC, golden_retriever_pelea=PE)
corazones, LI, orejas = GE.corazones, GE.LI, GE.orejas
def con_lengua(f, *L):
    """El mismo gesto, y en medio se relame: [(segundo, lados)]."""
    def g(t):
        p = f(t)
        for t0, la in L: se_relame(p, t, t0, la)
        return p
    return g
def mastica(p, t, k, hz=3.0): mas(p, infla=.55*k + .30*k*math.sin(TAU*t*hz), boca=3.5*k*max(0, -math.sin(TAU*t*hz)), cabeza=(0, 0, 2.2*k*math.sin(TAU*t*hz*.5))); return p
T_OLF = 4.40
def _olfatea():
    """Un rastro. Lo sigue por el suelo, a la izquierda, a la derecha, cada vez más cerca… era pimienta."""
    RO_ = palma('D', (.330, .640, .330), (-.15, -.45, .88), (-.2, -.9, -.35), .25, 'T', polo=(1.0, .2, -.5)); a = LI(cadera=(.010, -.270, -.030), giro=(14, 0, 0), torso=(34, 12, 0), cabeza=(4, 20, 0), asoma=(.050, -.010), pieD=pie(.110, 0, .190, 0, 22), pieI=pie(-.110, 0, -.110, 16, -28), manoD=RO_, manoI=EN_BASTON(-.10), boca=0, alza=(.6, .6), cejaD=.06, cejaI=.06, colaF=(.7, 0, 0, 0)); b = con(a, torso=(36, -14, 0), cabeza=(6, -22, 0), cadera=(-.030, -.280, -.020)); c = con(a, torso=(40, 2, 0), cabeza=(8, 2, 0), cadera=(0, -.320, .010), asoma=(.080, -.030), **{k: v for k, v in ANTOJO.items()})
    d = con(a, cadera=(.010, -.120, -.050), torso=(-4, 0, 0), cabeza=(-24, 0, 0), asoma=(0, .020), alza=(0, 0), parpadoD=.85, parpadoI=.85, cejaD=.12, cejaI=.12, boca=15, manoD=palma('D', (.330, 1.150, .520), (-.2, .7, .6), (-.4, -.2, -.9), .2, 'T')); e_ = con(a, cadera=(.010, -.220, .060), torso=(30, 0, 0), cabeza=(26, 0, 0), asoma=(.060, -.010), alza=(0, 0), parpadoD=1, parpadoI=1, boca=24, cenoD=14, cenoI=14, orejaD=(0, -50, 0), orejaI=(0, -50, 0), manoD=palma('D', (.300, 1.050, .560), (-.2, .7, .6), (-.4, -.2, -.9), .2, 'T')); f = LI(cadera=(0, -.050, 0), cabeza=(4, 8, 8), boca=0, parpadoD=.35, parpadoI=.15, manoD=palma('D', (.120, 1.440, .640), (-.50, .80, -.1), (-.5, 0, -.9), .5, 'C', polo=(1.0, -.5, -.2)))
    def suma(p, t): olfatea(p, t, 1.0*tramo(t, .35, 2.45, .15, .1), 3.4); menea(p, t, .6*tramo(t, .2, 2.6, .2, .1), 2.4, 26, 2)
    return claves([(0, P0()), (.50, a), (.85, con(a, cadera=(.030, -.280, 0))), (1.25, b), (1.60, con(b, cadera=(-.040, -.285, .010))), (1.95, c), (2.40, c), (2.62, d), (2.92, con(d, cabeza=(-28, 0, 0), torso=(-7, 0, 0))), (3.02, e_), (3.16, e_), (3.50, f), (3.95, f), (T_OLF, P0())], suma=suma)
def fx_olfatea(t, W, pos):
    u = (t - 1.98)/.55; b = fijo('es', t, 3.02, en_cab(W, pos, 0, -.10, .58)); return junta({'Admira': (en_cab(W, pos, 0, .62, .0), I3, 1.1*nace(u, .12, .3))} if 0 < u < 1 else {}, polvo(t, 3.02, b + V(0, -.10, .25), 5, .7, .36, base=0, abre=.45), {f'Gota{i}': (b + V(.16*(i - 1)*q*3, -.5*q*q, .75*q), rx(1.4), .8*nace(q, .1, .3)) for i in range(3) for q in ((t - 3.02)/.45,) if 0 < q < 1})
T_CAV = 5.20
def _cava():
    """Mira que no venga nadie, escarba, encuentra el hueso que enterró ayer, lo huele… y lo vuelve a enterrar, para después. Lo tapa a palmaditas."""
    M = lambda y, z, x=.190: palma('D', (x, y, z), (0, -.75, .65) if y < .3 else (0, -.9, .1), (0, -.55, -.85), .45, 'R', polo=(1.0, .25, -.5)); K = dict(cadera=(.010, -.330, -.010), giro=(18, 4, 0), torso=(30, 6, 0), cabeza=(0, 0, 0), pieD=pie(.120, 0, .190, 0, 24), pieI=pie(-.120, 0, -.140, 18, -30), manoI=EN_BASTON(-.14), boca=5, lengua=(.5, .3), colaF=(.8, 0, 0, 0), cejaD=.05, cejaI=.05); a, b, c = (LI(**{**K, 'manoD': M(y, z)}) for y, z in ((.420, .700), (.085, .570), (.300, .200)))
    v1 = LI(cadera=(0, -.130, 0), torso=(8, 0, 0), cabeza=(-2, 34, 0), boca=0, mirada=(6, 0), alza=(1, 1)); v2 = con(v1, cabeza=(-2, -34, 0), mirada=(-6, 0)); h = LI(**{**K, 'cadera': (.010, -.260, -.010), 'torso': (18, 0, 0), 'cabeza': (10, 0, 0), 'boca': 0, 'lengua': (0, 0), 'manoD': palma('D', (.140, 1.150, .680), (-.55, .45, .65), (-.3, .75, -.55), .75, 'R', polo=(1.0, -.5, -.2)), **ANTOJO}); ta = LI(**{**K, 'manoD': palma('D', (.140, .130, .640), (-.1, -.1, 1), (0, -1, 0), .05, 'R', polo=(1.0, .25, -.5)), 'boca': 0, 'lengua': (0, 0), 'sonrie': (1, 1)}); tb = con(ta, manoD=palma('D', (.140, .040, .640), (-.1, -.1, 1), (0, -1, 0), .05, 'R', polo=(1.0, .25, -.5)))
    L = [(0, P0()), (.28, v1), (.55, v1), (.78, v2), (1.00, v2)]
    for i in range(4): t0 = 1.22 + .24*i; L += [(t0, a), (t0 + .09, b), (t0 + .16, c)]
    L += [(2.30, b), (2.62, h), (3.30, h), (3.62, b)] + [(3.80 + .17*i, ta if i % 2 == 0 else tb) for i in range(5)] + [(4.75, LI(cadera=(0, -.040, 0), cabeza=(-4, 0, 3), feliz=1.0, sonrie=(1, 1))), (T_CAV, P0())]
    def suma(p, t): olfatea(p, t, tramo(t, 2.70, 3.25, .08, .08), 3.4); menea(p, t, tramo(t, 1.1, 4.9, .2, .3), 3.0, 28, 3.5)
    return con_lengua(claves(L, suma=suma), (4.66, 'D'))
def fx_cava(t, W, pos):
    d = {}; c = V(.15, .05, .55); q = palma_c(W, pos, 'D')
    for i in range(6):
        t0 = 1.22 + .24*(i % 4) + .11; u = (t - t0 - .03*(i // 2))/.42
        if 0 < u < 1: d[f'Tierra{i}'] = (c + V(.22*(i % 3 - 1)*u, 1.9*u - 2.1*u*u, -1.1*u), ry(4*u + i) @ rx(5*u), 1.25*nace(u, .1, .3))
    k = tramo(t, 2.34, 3.66, .06, .06); k2 = tramo(t, 1.30, 4.9, .2, .25)
    if k > .02: d['HuesoF'] = (q + W['ManoD'] @ (E_['e'].ma['D']['a']*.10), W['ManoD'] @ lleva(V(1, 0, 0), E_['e'].ma['D']['a']), 1.1*k)
    return junta(d, polvo(t, 2.30, c, 3, .6, .35, base=0, abre=.35), polvo(t, 4.00, c, 3, .5, .30, base=3, abre=.35))
T_COM = 6.20
def _comparte():
    """Saca su último pedazo de luna, lo mira, abre la boca… y ahí está el perrito. Se lo piensa mucho. Le da la mitad, y la suya le sabe mejor."""
    ML = lambda x, y, z, ci=.30: palma('D', (x, y, z), (-.45, .25, .85), (-.15, .95, -.25), ci, 'R', polo=(1.0, -.6, -.3)); a = LI(cadera=(0, -.040, 0), torso=(4, 0, 0), cabeza=(14, -8, 4), manoD=ML(.250, 1.090, .540), boca=0, **ANTOJO); b = con(a, torso=(0, 0, 0), cabeza=(-8, -6, 4), manoD=ML(.190, 1.330, .680), boca=28, lengua=(.2, .1), parpadoD=.5, parpadoI=.5); s = con(a, torso=(6, 10, 0), cabeza=(16, 24, 4), manoD=ML(.240, 1.200, .600), boca=10, cejaD=.14, cejaI=.06, parpadoD=-.04, parpadoI=-.04); o = con(s, torso=(-2, -8, 0), cabeza=(-4, -24, -5), boca=0, mirada=(8, 4), parpadoD=.35, parpadoI=.35, sonrie=(-.6, -.6), cenoD=6, cenoI=6, alza=(0, 0)); w = con(s, torso=(8, 10, 0), cabeza=(18, 24, 10), boca=0, cenoD=-16, cenoI=-16, cejaD=.14, cejaI=.14, sonrie=(-.3, -.3))
    g = LI(cadera=(.010, -.280, .010), giro=(12, 8, 0), torso=(20, 10, 0), cabeza=(6, 8, 6), pieD=pie(.120, 0, .200, 0, 24), pieI=pie(-.110, 0, -.130, 20, -30), manoD=ML(.420, .640, .700, .05), boca=4, sonrie=(1, 1), parpB=(.4, .4)); e_ = con(g, cadera=(.010, -.230, .010), torso=(12, 6, 0), cabeza=(2, 10, 8), manoD=ML(.170, 1.240, .660, .4), boca=12); m_ = con(g, cadera=(.010, -.200, 0), torso=(8, 6, 0), cabeza=(6, 18, 8), feliz=1.0, boca=0, manoD=panza(0, 0, .01))
    def suma(p, t): mastica(p, t, tramo(t, 4.66, 5.60, .08, .15)); menea(p, t, .9*tramo(t, 3.4, 6.1, .3, .2), 2.6, 28, 3); mas(p, manoD=mm(.006*tramo(t, 2.0, 3.1, .1, .1)*math.sin(TAU*t*8), 0, 0))
    return con_lengua(claves([(0, P0()), (.45, a), (.95, a), (1.25, b), (1.50, b), (1.75, s), (2.15, s), (2.45, o), (2.85, o), (3.10, w), (3.35, w), (3.75, g), (4.15, g), (4.45, e_), (4.62, con(e_, boca=0)), (4.75, m_), (5.60, m_), (T_COM, P0())], suma=suma), (.62, 'D'))
def fx_comparte(t, W, pos):
    q = palma_c(W, pos, 'D'); d = {}; k = tramo(t, .28, 4.02, .10, .05); u = (t - 1.50)/4.30; gr = V(.55, 0, .98)
    if k > .02: d['LunaG'] = (q + V(0, .10, .03), rz(.3) @ ry(.5*math.sin(t*2)), .66*k*(1 - .25*suave((t - 3.9)/.1)))
    k2 = tramo(t, 4.10, 4.62, .05, .05)
    if k2 > .02: d['Miga0'] = (q + V(0, .07, .02), ry(t), 2.2*k2)
    if 0 < u < 1:
        s = abs(math.sin(TAU*t*1.6)); fe = suave((t - 4.0)/.3); d['PerritoF0'] = (gr + V(0, .26 + .05*s*(1 + fe), 0), ry(-2.55) @ rz(.10*math.sin(TAU*t*1.6*(1 + fe))) @ rx(-.25*(1 - fe)), 1.15*nace(u, .08, .10))
    return junta(d, corazones(t, 4.25, gr + V(0, .75, 0), 3, 1.0, .9), migas(t, 4.62, en_cab(W, pos, 0, -.20, .55), 3, .3, .5, 2))
T_PID = 3.60
def _pide():
    """Las patitas juntas, los ojos de debajo de la mesa y la cola que no miente. «¿Te vas a comer eso?»"""
    J = lambda y=0: dict(manoD=palma('D', (.080, 1.110 + y, .520), (-.05, -.45, .9), (0, -1, -.4), .6, 'T', polo=(1.0, -.9, -.3)), manoI=palma('I', (-.080, 1.110 + y, .520), (.05, -.45, .9), (0, -1, -.4), .6, 'T', polo=(1.0, -.9, -.3))); a = LI(cadera=(0, -.170, 0), giro=(2, 0, 0), torso=(-3, 0, 0), cabeza=(-10, 0, 13), pieD=pie(.100, 0, .060, 0, 24), pieI=pie(-.100, 0, .010, 0, -26), boca=0, pupila=1.0, parpadoD=-.12, parpadoI=-.12, cejaD=.15, cejaI=.15, cenoD=-17, cenoI=-17, sonrie=(-.3, -.3), rubor=.6, **J()); b = con(a, cabeza=(-10, 0, -13), **J(.030))
    def suma(p, t): k = tramo(t, .4, 3.1, .15, .2); mas(p, manoD=mm(0, .020*k*math.sin(TAU*t*3), 0), manoI=mm(0, .020*k*math.sin(TAU*t*3), 0), cadera=(0, .012*k*math.sin(TAU*t*3), 0)); menea(p, t, .9*k, 3.0, 32, 4)
    return con_lengua(claves([(0, P0()), (.35, a), (1.30, a), (1.55, b), (2.40, b), (2.65, a), (3.05, a), (T_PID, P0())], suma=suma), (1.85, 'DI'))
T_TRI = 3.80
def _tristeza():
    """La olla, vacía. La da vuelta, por si queda una gota. Nada. El mundo es un lugar cruel."""
    O = lambda y=1.040, d=(-.50, .1, .85), n=(-.1, 1, -.1): palma('D', (.230, y, .560), d, n, .30, 'R', polo=(1.0, -.5, -.3)); a = LI(cadera=(-.020, -.080, 0), giro=(4, 0, 0), torso=(12, -2, -2), cabeza=(22, -12, 4), boca=0, manoD=O(), pupila=1.0, cejaD=.12, cejaI=.12, cenoD=-22, cenoI=-22, sonrie=(-1, -1), colaF=(0, 1, 0, 0)); b = con(a, torso=(6, 0, 0), cabeza=(6, -6, -4), manoD=O(1.330, (-.45, -.55, .70), (-.2, -.7, -.7)), parpadoI=.6); c = con(a, cadera=(-.030, -.130, 0), torso=(20, -4, -4), cabeza=(26, -10, -8), parpadoD=.90, parpadoI=.90, manoD=O(.900))
    def suma(p, t): q = tramo(t, .9, 3.0, .2, .2); mas(p, boca=1.8*q*max(0, math.sin(TAU*t*6.0))); h = tramo(t, 2.35, 2.62, .05, .08); mas(p, torso=(-6*h, 0, 0), respira=2.0*h, manoD=mm(0, .020*tramo(t, 1.40, 1.95, .05, .05)*math.sin(TAU*t*6), 0))
    return claves([(0, P0()), (.45, a), (1.05, a), (1.38, b), (1.95, b), (2.35, c), (3.15, c), (T_TRI, P0())], suma=suma)
def fx_tristeza(t, W, pos):
    M = E_['e'].ma['D']; q = palma_c(W, pos, 'D'); k = tramo(t, .22, 3.40, .12, .15); n = -W['ManoD'] @ M['n'] if 'n' in M else Y1; d = {}; n = W['ManoD'] @ np.asarray(M['n'], float)
    if k > .02: d['OllaG'] = (q + n*.06, lleva(Y1, n), 1.1*k)
    for i, (t0, sg) in enumerate(((1.55, 1), (2.25, -1), (2.75, 1))):
        u = (t - t0)/.95
        if 0 < u < 1: d[f'Gota{i}'] = (en_cab(W, pos, sg*.19, -.045 - .15*min(1, u*1.7), .335 + .03*min(1, u*1.7)) - V(0, 1.7*max(0, u - .58)**2*3, 0), I3, .75*nace(u, .25, .12))
    return d
T_BAI = 1.92
def p_baile(t):
    """El baile de la guata: las patas detrás de la cabeza, no: una en la panza y la otra al cielo, y las caderas que van solas."""
    T = T_BAI; a = TAU*t/T; w = math.sin(2*a); b = abs(math.sin(2*a)); k = suave(.5 + 1.6*math.sin(a)); A = lambda l: palma(l, *( ((.560, 1.560, .260), (.25, .95, .10), (0, .1, 1)) if l == 'D' else ((-.560, 1.560, .260), (-.25, .95, .10), (0, .1, 1))), .05, 'T', polo=(1.0, -.2, -.3)); p = LI(cadera=(0, -.110, 0), giro=(2, 0, 0), torso=(-5, 0, 0), cabeza=(-5, 0, 0), pieD=pie(.110, 0, .060, 0, 28), pieI=pie(-.110, 0, .010, 0, -28), **{**FELIZ, 'boca': 15}); up = A('D'); ab = panza(0, 0, .03, 'T'); p['manoD'][:] = np.array(up)*k + np.array(ab)*(1 - k); ui = A('I'); ai = palma('I', (-.170, .905, .405), (.90, -.10, .38), (.20, -.10, -1), .06, 'T', polo=(1.0, -.30, -.25)); p['manoI'][:] = np.array(ui)*(1 - k) + np.array(ai)*k
    for l in 'DI':                                                                                                      # la mano sube por fuera, no a través del pecho
        h = k*(1 - k)*4; q = p['mano' + l]; q[0] += (1 if l == 'D' else -1)*.24*h; q[2] += .10*h; q[3:6] = uni(q[3:6]); q[6:9] = uni(q[6:9] - q[3:6]*np.dot(q[6:9], q[3:6]))
    mas(p, cadera=(.105*w, -.045*b, .030*math.cos(2*a)), giro=(0, 9*math.cos(2*a), 7*w), torso=(0, -7*math.cos(2*a), -11*w), cabeza=(-3*b, 0, 7*w), orejaD=(0, -22*b, 0), orejaI=(0, -22*b, 0), falda=.18, feliz=1.0 if math.sin(a) > 0 else 0.0, respira=.8*b); menea(p, t, 1.0, 2/T*2, 34, 0); return p
def fx_baile(t, W, pos): return {f'Nota{i}': (en_cab(W, pos, 0, 0, 0)*V(1, 0, 1) + V(sg*(.64 + .14*u) + .05*math.sin(TAU*u*1.5), 1.90 + .62*u, .05), rz(-.32*math.sin(TAU*u)), 1.1*nace(u, .15, .25)) for i, sg in enumerate((1, -1, 1)) for u in ((t/T_BAI + i/3) % 1.0,)}
T_ORG = 2.80
def _orgullo():
    """Saca la guata, se da dos palmadas que suenan a tambor y muestra los dientes: nadie come como él."""
    a = con(P0(), cadera=(0, .010, .050), giro=(-8, 0, 0), torso=(-9, 0, 0), cabeza=(-4, 0, 0), boca=0, sonrie=(1, 1), cejaD=.10, cejaI=.10, cenoD=-4, cenoI=-4, parpadoD=.30, parpadoI=.30, gola=.10, manoD=palma('D', (.420, .960, .480), (-.60, .10, .70), (-.55, -.1, -.8), .05, 'C', polo=(1.0, -.2, -.3)), respira=2.0); g = con(a, manoD=panza(0, .01, .05), respira=.6, feliz=1.0); f = con(a, boca=16, grune=(.5, .5), parpadoD=.1, parpadoI=.1, manoD=puño('D', (.620, .860, .060), (.2, .5, .8), (-.8, -.2, .5), 'T', polo=(1.0, .1, -.7)))
    return con_lengua(claves([(0, P0()), (.35, a), (.62, a), (.72, g), (.86, a), (.98, g), (1.12, a), (1.40, f), (1.75, f), (2.45, f), (T_ORG, P0())], suma=lambda p, t: menea(p, t, tramo(t, .6, 2.6, .2, .2), 2.4, 28, 3)), (1.85, 'DI'))
def fx_orgullo(t, W, pos): return junta(*[{f'AroL{i}': (V(.02, .92, .46), rz(2*i), (1.0 + 2.6*u)*nace(u, .2, .5))} if 0 < u < 1 else {} for i, t0 in enumerate((.72, .98)) for u in ((t - t0)/.34,)], {f'Destello{i}': (en_cab(W, pos, .12*(1 - 2*i), -.15, .52), rz(1.5*u), .9*nace(u, .25, .5)) for i in range(2) for u in ((t - 1.44 - .12*i)/.5,) if 0 < u < 1})

def clips():
    II = ('I', 'I'); S = {q[0]: q for q in GE.clips()}; L = lambda n, *r: (S[n][0], S[n][1], con_lengua(S[n][2], *r), *S[n][3:])
    return [L('Saludo', (1.30, 'D')), L('Risa', (1.72, 'D')), L('Enojo'), ('Tristeza', T_TRI, _tristeza(), fx_tristeza, 30, II), L('Sorpresa', (1.10, 'D')), L('Carino', (2.45, 'DI')), ('Orgullo', T_ORG, _orgullo(), fx_orgullo, 30, II), ('Baile_loop', T_BAI, p_baile, fx_baile, 30, '-'), S['Se_sacude'], S['Se_estira'],
            ('Olfatea', T_OLF, _olfatea(), fx_olfatea, 30, II), ('Cava', T_CAV, _cava(), fx_cava, 30, II), ('Comparte', T_COM, _comparte(), fx_comparte, 30, II), ('Pide', T_PID, _pide(), None, 30, II),
            S['Se_sienta'], L('Sentado_loop', (1.25, 'D')), S['Se_para'], S['Se_duerme'], L('Dormido_loop', (.55, 'D')), S['Despierta']]
