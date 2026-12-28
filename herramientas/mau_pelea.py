"""El Mau egipcio jugable, peleando: la seguidilla de tres flechas, los zarpazos cuando no lleva el arco, un gesto propio para cada una de sus quince habilidades,
y lo que le pasa cuando le pegan.

Los segundos salen del juego: el golpe normal suelta la flecha a los 0,32 s; las habilidades, a los 0,20 s; el Disparo cargado, cuando el jugador suelta (la carga llena es 1,5 s:
el clip la suelta ahí, y Cargado_loop es para quedarse apuntando). SALE dice cuándo y de dónde sale cada una: lo leen los efectos, los sonidos y la película.
Después de cada tiro saca otra flecha del carcaj y la pone en la cuerda. Salen de Guardia y vuelven a Guardia.
"""
from mau_clips import *
import mau_clips as C

TG = .80                                                                                                                # lo que dura un golpe normal
SALE = {}                                                                                                               # clip: (segundos en que suelta, de dónde)
def alc(l, c): h = HOM[l]; return h + (np.array(c, float) - h)*KB                                                       # el mismo gesto con los brazos de ella
_e = V(-1, 1, 1)
def I_(c, d=(.30, .30, .92), n=(0, -.6, .8), ci=.12, w='R', polo=(1.0, -.6, -.4), pu=.1): return palma('I', alc('I', np.array(c, float)*_e), np.array(d, float)*_e, np.array(n, float)*_e, ci, w, polo=polo, pulgar=pu)          # la derecha, con la x hacia su lado
def PI_(c, a, d, w='R', polo=(1.0, -.5, -.3), ci=1.0): return puño('I', alc('I', np.array(c, float)*_e), np.array(a, float)*_e, np.array(d, float)*_e, w, polo, ci)
def B_(c, fr=(.12, -.12, .98), alto=(.10, .97, .12), **k): return arco(alc('D', c), fr, alto, **{**dict(polo=(1.0, -.55, -.45)), **k})
def TIRO(t=.46, Q=(-.160, 1.200, .800), fr=(0, 0, 1), alto=(-.80, .60, .05), **k):
    """Apuntando de verdad: de costado, el brazo del arco estirado, la mano de la cuerda bajo la mejilla y el codo atrás."""
    return GU(**{**dict(cadera=(0, -.100, 0), giro=(2, -50, 0), torso=(1, -22, 0), cabeza=(1, 0, 4), pieD=pie(.020, 0, .270, 0, 4), pieI=pie(-.090, 0, -.220, 0, -62), parpadoD=.16, parpadoI=.34, cenoD=8, cenoI=8, grune=(.25, .1), orejaD=(4, 0, 0), orejaI=(4, 0, 0), **arco(V(*Q)*V(KB, 1, KB), fr, alto, t, True)), **k})
def SUELTA(p, z=-.02, **k):
    """El cuerpo justo después de soltar: la mano se va atrás por la mejilla, abierta, y el arco se adelanta un dedo."""
    return con(p, **{**dict(manoI=palma('I', alc('I', (-.440, 1.420, -.140 + z)), (-.45, .55, -.70), (-.1, .55, .80), .10, 'R', polo=(1.0, .30, -.6)), tensa=0), **k})
def PASO(): return con(CARCAJ(), manoI=palma('I', alc('I', V(-.600, 1.330, .060)), (-.35, .80, -.45), (.60, .30, -.60), .35, 'T', polo=(1.0, .20, -.2)))                # la mano sube al carcaj por fuera del hombro
def CARCAJ(**k):
    """La mano en el carcaj, por encima del hombro; el arco baja a esperarla."""
    return GU(**{**dict(giro=(3, -36, 0), torso=(3, -10, 4), cabeza=(3, -4, -3), manoI=palma('I', V(-.285, 1.640, -.300), (.10, -.75, -.60), (.75, .30, -.25), .55, 'T', polo=(1.0, .85, .30), pulgar=.5), **{a: b for a, b in arco(V(.030, 1.060, .720)*V(KB, 1, KB), (.02, -.22, .97), (-.55, .80, .20), 0.0).items()}), **k})
PD, PA = lambda x=.050, z=.250, y=0.0, a=8, *r: pie(x, y, z, 0, a, *r), lambda x=-.085, z=-.220, y=0.0, t=20, a=-46, *r: pie(x, y, z, t, a, *r)
IRA = dict(grune=(1, 1), cenoD=14, cenoI=14, parpadoD=.26, parpadoI=.26)
def junto(*F):
    def suma(p, t): [f(p, t) for f in F if f]
    return suma
def tiembla(t0, t1, a=1.0, hz=17):
    def suma(p, t): k = tramo(t, t0, t1, .08, .06); mas(p, cabeza=(.7*a*k*math.sin(TAU*t*hz), .5*a*k*math.sin(TAU*t*(hz - 4)), 0), torso=(.5*a*k*math.sin(TAU*t*(hz - 2)), 0, 0), manoD=mm(0, .005*a*k*math.sin(TAU*t*(hz + 2)), 0), respira=.8*k)
    return suma
def cuerda_(ts, tq=None, tn=None, T=.8, pone=True):
    """Lo que hace la cuerda: tomada hasta ts, suelta y temblando después; en tq la mano saca otra flecha y en tn está puesta. pone=False: termina sin flecha."""
    def suma(p, t):
        if t < ts: return
        u = t - ts; w = suave((t - tn + .07)/.07) if tn else 0.0; g = GUARDIA['t']; p['dosm'][0] = w
        p['tensa'][0] = .030*math.sin(TAU*u*19)*math.exp(-u*11)*(1 - w) + w*mz(0, g, suave((t - tn)/max(.05, T - tn - .04))) if tn else .030*math.sin(TAU*u*19)*math.exp(-u*11)
        p['fle'][:] = (0, 1) if tq is None or t < tq else (suave((t - tq)/.05), w)
    return suma
def disparo(n, T, K, ts, tq=None, tn=None, suma=None, fx=None, fps=60, de='flecha', cuerda=True):
    """Arma un tiro: K, las posturas; ts, cuándo suelta; tq, cuándo saca otra flecha; tn, cuándo la pone."""
    SALE[n] = (ts if isinstance(ts, tuple) else (ts,), de); t0 = ts[-1] if isinstance(ts, tuple) else ts; s2 = cuerda_(t0, tq, tn, T) if cuerda else None
    return (n, T, claves([(0, G0())] + K + [(T, G0())], suma=junto(suma, s2)), fx, fps, ('G', 'G'))
def fulgor(c, t, ts, W, pos, k0=1.0, t0=0.0):
    """La luz en la punta de la flecha: crece mientras apunta y sale con ella."""
    k = suave((t - t0)/max(.05, ts - t0))
    if t >= ts: return {}
    x = punta_flecha(W, pos); d = W['Flecha'] @ E_['e'].arco.d0; return {'Fulgor' + c: (x, lleva(Z_, uni(d)) @ rz(5*t), k0*k*(1 + .12*math.sin(TAU*t*9)))}

# ------------------------------------------------------------------------------ la seguidilla: la flecha sale a los 0,32
def _ataque1():
    """El tiro de libro: sube, estira hasta la mejilla y suelta."""
    a = TIRO(.26, Q=(-.080, 1.150, .760), giro=(3, -42, 0), torso=(3, -16, 0)); g = TIRO(.47); s = SUELTA(TIRO(0, Q=(-.165, 1.195, .820), alto=(-.74, .66, .12)), boca=4)
    return claves([(0, G0()), (.13, a), (.255, g), (.32, con(g, torso=(0, -24, 0), tensa=.48)), (.40, s), (.55, CARCAJ()), (.70, GU()), (TG, G0())], suma=cuerda_(.32, .56, .71, TG))
def _ataque2():
    """De la cadera, con el arco acostado: agachado y rápido."""
    q = dict(Q=(-.130, 1.010, .830), alto=(-.985, .12, .12)); b = dict(cadera=(.020, -.215, .030), giro=(8, -40, 0), torso=(10, -18, -5), cabeza=(5, 0, 6), pieD=PD(.050, .340, 0, 4), pieI=PA(-.120, -.230, 0, 26, -52))
    a = TIRO(.25, Q=(-.060, 1.000, .780), alto=(-.90, .40, .15), **{**b, 'cadera': (.010, -.165, 0)}); g = TIRO(.45, **q, **b); s = SUELTA(TIRO(0, Q=(-.130, 1.020, .850), alto=(-.985, .12, .12), **b), boca=5, manoI=I_((.520, 1.180, -.080), (.55, .20, -.80), (0, .3, .9), .1))
    return claves([(0, G0()), (.13, a), (.255, g), (.32, con(g, tensa=.47)), (.41, s), (.56, CARCAJ(cadera=(.010, -.130, 0))), (.70, GU()), (TG, G0())], suma=cuerda_(.32, .57, .71, TG))
def _ataque3():
    """El remate: salta, tira desde arriba con la cuerda a fondo y cae agachado."""
    a = GU(cadera=(0, -.210, -.020), giro=(9, -40, 0), torso=(14, -14, 0), cabeza=(-4, 0, 0), grune=(.5, .5), **arco(V(.02, 1.02, .70)*V(KB, 1, KB), (.02, -.1, 1), (-.6, .78, .1), .22, True)); al = dict(raiz=(0, .300, 0), cadera=(0, .010, 0), giro=(-4, -52, 0), torso=(-6, -22, 0), cabeza=(8, 0, 4), pieD=pie(.050, .100, .230, 0, 4, 24, 0, .75), pieI=pie(-.080, .190, -.200, 0, -52, 52, 0, .75))
    g = TIRO(.48, Q=(-.160, 1.200, .800), fr=(0, -.16, 1), **al, **{k: v for k, v in IRA.items() if k[:4] != 'parp'}, boca=10); s = SUELTA(TIRO(0, Q=(-.160, 1.180, .820), fr=(0, -.16, 1), **{**al, 'raiz': (0, .250, 0)}), boca=6); c = CARCAJ(cadera=(0, -.225, -.020), giro=(8, -38, 0), torso=(12, -12, 3), pieD=PD(.060, .300), pieI=PA(-.110, -.230, 0, 10))
    return claves([(0, G0()), (.10, a), (.22, con(g, raiz=(0, .210, 0), tensa=.42)), (.32, g), (.39, s), (.48, con(c, manoI=SUELTA(G0())['manoI'])), (.60, c), (.71, GU()), (TG, G0())], suma=cuerda_(.32, .60, .72, TG))
def fx_ataque3(t, W, pos): return junta(polvo(t, .47, V(.05, .05, .25), 4, .6, .36, base=0, abre=.45), fulgor('V', t, .32, W, pos, .8, .08))
def _zarpazo(l):
    sg = 1 if l == 'D' else -1; o = 'I' if l == 'D' else 'D'; br = lambda q, c: HOM[q] + (np.array(c, float) - HOM[q])*KB; gd = {'mano' + o: palma(o, br(o, (-sg*.300, 1.130, .560)), (sg*.15, .80, .58), (sg*.3, -.5, .8), .45, 'T', polo=(1.0, -.9, -.2))}; pp = lambda c, d, n, ci=.38, po=(1.0, .1, -.4): {'mano' + l: palma(l, br(l, c), d, n, ci, 'R', polo=po, pulgar=.3)}
    a = GL(cadera=(sg*-.02, -.120, -.040), giro=(0, 10 + sg*20, 0), torso=(-2, sg*20, sg*-5), cabeza=(3, 0, 0), **pp((sg*.640, 1.560, .180), (sg*.10, .85, .50), (0, -.4, 1), po=(1.0, .1, -.5)), **gd, grune=(.4, .6)); g = GL(cadera=(sg*.03, -.165, .095), giro=(8, 10 - sg*14, 0), torso=(11, -sg*20, sg*4), cabeza=(5, 0, 0), pieI=pie(-.050, 0, .300, 0, -10), pieD=pie(.085, 0, -.220, 40, 32), **pp((sg*.020, 1.080, .820), (-sg*.45, -.35, .80), (-sg*.5, -.75, -.3), .50), **gd, grune=(1, 1), boca=13); s = con(g, torso=(11, -sg*24, sg*4), **pp((-sg*.240, .910, .680), (-sg*.80, -.45, .30), (-sg*.3, -.6, -.7), .45), boca=7)
    return a, g, s
def _zarpazos(orden): (a1, g1, s1), (a2, g2, s2) = _zarpazo(orden[0]), _zarpazo(orden[1]); return claves([(0, GL0()), (.075, a1), (.150, g1), (.215, s1), (.385, a2), (.500, g2), (.565, s2), (TG, GL0())])

# ------------------------------------------------------------------------------ Puntería
T_CAR_, T_LLENA = 2.15, 1.50
APUNTA = lambda t=.46, **k: TIRO(t, **{**dict(Q=(-.160, 1.190, .800), cadera=(0, -.165, -.010), giro=(3, -52, 0), torso=(1, -24, 0), pieD=pie(.020, 0, .330, 0, 2), pieI=pie(-.110, 0, -.270, 0, -64), parpadoI=.80, cejaD=.05), **k})
def disparo_cargado():
    """Se planta, cierra un ojo y estira la cuerda de a poco; al final tiembla entero. Al soltar, el culatazo le vuela la capa."""
    a = APUNTA(.16, cadera=(0, -.130, 0)); b = APUNTA(.36); c = APUNTA(.48, torso=(-1, -25, -1), grune=(.7, .5)); s = SUELTA(APUNTA(0, Q=(-.165, 1.205, .820), alto=(-.62, .74, .22)), cadera=(0, -.120, -.070), giro=(-3, -46, 0), torso=(-6, -18, 0), cabeza=(-3, 0, 3), parpadoI=.05, parpadoD=.05, boca=12, viento=1.6, orejaD=(-14, 0, 0), orejaI=(-14, 0, 0)); s2 = con(s, cadera=(0, -.110, -.040), torso=(-2, -20, 0), boca=5, viento=.3)
    return disparo('Disparo_cargado', T_CAR_, [(.18, a), (.70, b), (1.30, c), (1.50, con(c, tensa=.48)), (1.57, s), (1.76, s2), (1.92, CARCAJ()), (2.04, GU())], T_LLENA, 1.92, 2.05, suma=tiembla(.85, 1.49, 1.1), fx=lambda t, W, pos: fulgor('V', t, T_LLENA, W, pos, 1.9, .15))
T_CGD = 1.2
def p_cargado(t): a = TAU*t/T_CGD; p = APUNTA(.48, torso=(-1, -25, -1), grune=(.7, .5)); mas(p, cabeza=(.5*math.sin(a*14), .4*math.sin(a*12), 0), torso=(.4*math.sin(a*13), 0, 0), respira=.6 + .3*math.sin(a), cola=(0, 7*math.sin(a), 8*math.sin(a + .7)), viento=.35 + .2*math.sin(a)); return p
def fx_cargado(t, W, pos): x = punta_flecha(W, pos); return {'FulgorV': (x, lleva(Z_, uni(W['Flecha'] @ E_['e'].arco.d0)) @ rz(TAU*t/T_CGD), 1.9*(1 + .12*math.sin(TAU*t/T_CGD*8)))}
def flecha_perforante():
    """Una rodilla casi al suelo, la flecha a la altura del corazón del otro."""
    b = dict(cadera=(0, -.330, .030), giro=(6, -50, 0), torso=(4, -20, 0), cabeza=(3, 0, 4), pieD=pie(.040, 0, .420, 0, 4), pieI=pie(-.110, 0, -.300, 34, -50)); g = TIRO(.48, Q=(-.150, .960, .830), alto=(-.86, .50, .08), **b, **{k: v for k, v in IRA.items() if k[:4] != 'parp'}); s = SUELTA(TIRO(0, Q=(-.150, .970, .855), alto=(-.86, .50, .08), **b), manoI=I_((.560, 1.120, -.200), (.55, .25, -.80), (0, .3, .9), 0), boca=11, viento=.8)
    return disparo('Flecha_perforante', .95, [(.095, con(g, tensa=.34, cadera=(0, -.24, .02))), (.175, g), (.20, g), (.27, s), (.46, con(s, boca=3, viento=0)), (.67, CARCAJ()), (.83, GU())], .20, .68, .84, fx=lambda t, W, pos: junta(fulgor('B', t, .20, W, pos, 1.3), polvo(t, .20, V(-.10, .05, -.30), 3, .55, .32, base=0, abre=.4)))
def tiro_rapido():
    """Sin pensarlo: sube el arco, suelta y sonríe de lado."""
    g = TIRO(.36, Q=(-.080, 1.150, .800), giro=(3, -42, 0), torso=(3, -14, 0), alto=(-.74, .66, .1), sonrie=(.2, .7), grune=(0, 0)); s = SUELTA(TIRO(0, Q=(-.080, 1.155, .820), giro=(3, -40, 0), torso=(3, -10, 0), alto=(-.70, .70, .12), sonrie=(.2, .8), grune=(0, 0)), manoI=I_((.480, 1.300, .060), (.45, .60, -.60), (0, .4, .9), .1))
    return disparo('Tiro_rapido', .62, [(.11, con(g, tensa=.24)), (.18, g), (.20, g), (.27, s), (.41, CARCAJ()), (.54, GU())], .20, .42, .55)
def flecha_explosiva():
    """Tira y se tapa una oreja: ya sabe lo que viene. Después mira, contento."""
    g = TIRO(.46, Q=(-.150, 1.230, .790), fr=(0, .06, 1), cadera=(0, -.130, -.010), grune=(.4, .4)); s = SUELTA(TIRO(0, Q=(-.150, 1.235, .810), fr=(0, .06, 1)), boca=5); t_ = GU(cadera=(-.020, -.210, -.060), giro=(8, -30, 0), torso=(15, 6, -6), cabeza=(8, -14, -10), parpadoD=1, parpadoI=1, grune=(.6, .6), orejaD=(16, 30, 0), orejaI=(16, 30, 0), manoI=palma('I', V(-.440, 1.830, .080), (.30, .90, -.10), (.95, -.2, .1), .25, 'C', polo=(1.0, .1, .1)), **B_((.560, .980, .500), (-.1, -.5, .86), (.25, .84, .45))); m_ = con(t_, cadera=(0, -.130, 0), torso=(4, 0, 0), cabeza=(0, 2, 6), parpadoD=.0, parpadoI=.55, cejaD=.18, sonrie=(1, .7), grune=(0, 0), orejaD=(0, 0, 0), orejaI=(0, 10, 0))
    return disparo('Flecha_explosiva', 1.40, [(.11, con(g, tensa=.30)), (.18, g), (.20, g), (.27, s), (.44, t_), (.72, con(t_, cadera=(-.02, -.23, -.06))), (.90, m_), (1.06, con(m_, cabeza=(0, 2, 2))), (1.20, CARCAJ()), (1.32, GU())], .20, 1.21, 1.33, fx=lambda t, W, pos: fulgor('F', t, .20, W, pos, 1.5))
def ojo_del_halcon():
    """Se abre el ojo con dos dedos, como un halcón que mira de lejos. Desde ahí no falla."""
    a = GU(cadera=(0, -.080, 0), giro=(2, -14, 0), torso=(-3, -4, 0), cabeza=(-4, 0, 0), manoI=palma('I', V(-.330, 1.720, .520), (.35, .60, .10), (.55, 0, -.85), .30, 'C', polo=(1.0, -.4, -.1), pulgar=0), **B_((.420, 1.000, .520)), cenoD=12, cenoI=12, parpadoD=.55, parpadoI=.0, pupila=.6, grune=(.5, .5)); b = con(a, cadera=(0, -.030, 0), torso=(-8, 0, 0), cabeza=(-9, 0, 0), manoI=I_((.760, 1.600, .160), (.70, .65, .25), (0, 0, 1), .0, polo=(1.0, -.1, -.3)), parpadoD=-.1, parpadoI=-.1, pupila=.002, boca=16, grune=(1, 1), colaF=(.8, 0, 0, 0), viento=1.2, **B_((.560, 1.260, .420), (.2, 0, 1), (.28, .95, .05))); c = con(b, boca=6, viento=.5, parpadoD=.2, parpadoI=.2)
    return disparo('Ojo_del_halcon', 1.55, [(.13, a), (.20, a), (.40, b), (.86, b), (1.06, c), (1.24, CARCAJ()), (1.42, GU())], .02, 1.25, 1.43, de='ojo')

# ------------------------------------------------------------------------------ Lluvia
def abanico(t, ts, W, pos, n=4, ab=.13):
    """Las otras flechas del abanico: en la misma cuerda, abiertas entre los dedos."""
    if t >= ts or t < .015: return {}
    k = suave((t - .015)/.06); x = pos['Flecha']; e = E_['e']; d = uni(W['Flecha'] @ e.arco.d0); a = W['Arco'] @ e.arco.a; L = [i for i in range(-(n//2), n//2 + 1) if i]; return {f'FlechaX{j}': (x, lleva(Z_, uni(d + a*ab*i*k)), 1.0) for j, i in enumerate(L)}
def flecha_multiple():
    """El arco acostado y cinco flechas entre los dedos."""
    b = dict(cadera=(0, -.180, .020), giro=(6, -36, 0), torso=(7, -14, 0), cabeza=(3, 0, 0), pieD=PD(.050, .330, 0, 4), pieI=PA(-.110, -.230, 0, 20)); g = TIRO(.44, Q=(-.130, 1.080, .820), alto=(-.99, .08, .05), **b, **{k: v for k, v in IRA.items() if k[:4] != 'parp'}); s = SUELTA(TIRO(0, Q=(-.130, 1.090, .845), alto=(-.99, .08, .05), **b), manoI=I_((.620, 1.230, .020), (.80, .25, -.40), (0, .3, .9), 0), boca=12, viento=.6)
    return disparo('Flecha_multiple', .90, [(.10, con(g, tensa=.26)), (.18, g), (.20, g), (.28, s), (.44, con(s, boca=4, viento=0)), (.64, CARCAJ()), (.79, GU())], .20, .65, .80, fx=lambda t, W, pos: abanico(t, .20, W, pos))
T_SAT = 1.0
def salto_atras():
    """Brinca hacia atrás, tira en el aire y da la vuelta completa antes de caer. El juego lo corre los cuatro bloques."""
    al = dict(raiz=(0, .420, 0), cadera=(0, .020, 0), giro=(-10, -46, 0), torso=(-6, -20, 0), cabeza=(12, 0, 4), pieD=pie(.050, .220, .330, 0, 4, -10, 0, .8), pieI=pie(-.080, .160, .120, 0, -48, 20, 0, .8)); g = TIRO(.45, Q=(-.150, 1.170, .800), **al, sonrie=(.4, .6), grune=(0, 0), boca=6); s = SUELTA(TIRO(0, Q=(-.150, 1.170, .810), **al), boca=8, sonrie=(.6, .8)); v = GU(raiz=(0, .620, 0), cadera=(0, -.130, 0), giro=(24, -20, 0), torso=(30, 0, 0), cabeza=(26, 0, 0), pieD=pie(.060, .420, .220, 0, 8, 10, 0, 1), pieI=pie(-.060, .400, .160, 0, -14, 14, 0, 1), manoI=I_((.360, .980, .400), (-.3, -.3, .9), (-.9, 0, 0), .4, 'T'), colaF=(0, 0, 0, .3), **B_((.520, 1.060, .260), (.2, -.2, .95), (.25, .95, .1), w='T')); c = GU(cadera=(0, -.300, -.020), giro=(14, -26, 0), torso=(20, -6, 0), cabeza=(-6, 0, 0), pieD=PD(.090, .240), pieI=PA(-.110, -.200, 0, 8), manoI=I_((.560, .760, .260), (.3, -.5, .8), (0, -1, 0), .05), **B_((.560, .960, .420), (.2, -.2, .95), (.3, .92, .1)))
    def suma(p, t):
        u = suave((t - .23)/.36); p['raiz_g'][0] = -360*(u + .10*math.sin(TAU*u)*-.5) if t < T_SAT - .001 else 0
    return disparo('Salto_atras', T_SAT, [(.06, GU(cadera=(0, -.200, 0), torso=(12, -10, 0))), (.17, g), (.20, g), (.26, s), (.42, v), (.62, c), (.69, con(c, cadera=(0, -.25, 0))), (.74, PASO()), (.80, CARCAJ()), (.92, GU())], .20, .81, .92, suma=suma, fx=lambda t, W, pos: polvo(t, .61, V(0, .05, .05), 6, .8, .4, base=0, abre=.6))
def disparo_de_retirada():
    """Se barre hacia atrás levantando polvo, con tres flechas en la cuerda."""
    b = dict(cadera=(0, -.270, -.090), giro=(-4, -40, 0), torso=(12, -18, 0), cabeza=(6, 0, 2), pieD=pie(.060, 0, .420, 0, 4, 0, 14), pieI=PA(-.120, -.180, 0, 0, -58)); g = TIRO(.44, Q=(-.150, 1.020, .790), fr=(0, -.05, 1), alto=(-.95, .30, .05), **b, grune=(.6, .4)); s = SUELTA(TIRO(0, Q=(-.150, 1.030, .815), alto=(-.95, .30, .05), **b), manoI=I_((.560, 1.120, -.080), (.7, .1, -.7), (0, .3, .9), 0), boca=9, viento=-.8)
    return disparo('Disparo_de_retirada', .90, [(.09, con(g, tensa=.24, cadera=(0, -.18, -.04))), (.175, g), (.20, g), (.28, s), (.46, con(s, boca=3, viento=0)), (.64, CARCAJ()), (.79, GU())], .20, .65, .80, fx=lambda t, W, pos: junta(abanico(t, .20, W, pos, 2, .20), polvo(t, .10, V(.10, .05, .48), 4, .70, .40, base=0, abre=.45), polvo(t, .24, V(-.10, .05, .20), 4, .8, .45, base=4, abre=.6)))
OLAS = (.20, .50, .80, 1.10, 1.40); T_TOR = 2.0
def tormenta_de_flechas():
    """Apunta al cielo y suelta cinco seguidas, tan rápido que la mano no se le ve. Tiene las otras flechas entre los dedos."""
    b = dict(cadera=(0, -.110, -.020), giro=(-6, -46, 0), torso=(-12, -18, 0), cabeza=(-22, 0, 6), pieD=PD(.060, .270, 0, 6), pieI=PA(-.100, -.200, 0, 0), grune=(.5, .5), cenoD=10, cenoI=10, parpadoD=.18, parpadoI=.30); q = dict(Q=(-.170, 1.400, .690), fr=(0, .80, .62), alto=(-.86, -.30, .40)); g = TIRO(.44, **q, **b); K = [(.12, con(g, tensa=.25))]
    for i, t in enumerate(OLAS): K += [(t - .025, con(g, torso=(-13, -20 - i, 0))), (t, g), (t + .09, con(g, tensa=.03, torso=(-10, -14, 0), boca=6)), (t + .16, con(g, tensa=.06, torso=(-11, -15, 0)))][:4 if i < 4 else 2]
    s = SUELTA(TIRO(0, **q, **b), manoI=I_((.620, 1.560, -.020), (.55, .70, -.4), (0, 0, 1), 0), boca=16)
    def suma(p, t):
        for a, c in zip(OLAS[:-1], OLAS[1:]):
            if a <= t < c: u = t - a; p['fle'][:] = (suave((u - .10)/.05), 1); p['tensa'][0] = p['tensa'][0] if u > .10 else mz(.0, p['tensa'][0], u/.10); p['dosm'][0] = 1.0
    return disparo('Tormenta_de_flechas', T_TOR, K + [(1.49, s), (1.64, con(s, boca=5)), (1.76, CARCAJ()), (1.90, GU())], OLAS, 1.77, 1.90, suma=suma)
def lluvia_de_flechas():
    """La definitiva: apunta derecho arriba, suelta un puñado al cielo y baja la mano. El cielo le hace caso."""
    b = dict(cadera=(0, -.060, -.030), giro=(-8, -44, 0), torso=(-18, -16, 0), cabeza=(-34, 0, 4), pieD=PD(.090, .200, 0, 14), pieI=PA(-.110, -.170, 0, 0, -40), colaF=(.7, 0, 0, 0)); q = dict(Q=(-.170, 1.560, .540), fr=(0, .95, .30), alto=(-.88, -.12, .42)); g = TIRO(.46, **q, **b, **{k: v for k, v in IRA.items() if k[:4] != 'parp'}); s = SUELTA(TIRO(0, **q, **b), manoI=I_((.640, 1.720, .080), (.35, .92, .05), (0, 0, 1), 0, polo=(1.0, -.1, -.3)), boca=20, viento=1.0)
    m_ = GU(cadera=(0, -.030, -.020), giro=(-4, -22, 0), torso=(-13, -4, 0), cabeza=(-16, 0, 0), manoI=I_((.560, 1.860, .160), (.15, .98, .10), (0, 0, 1), 0, polo=(1.0, -.1, -.3)), **B_((.560, 1.180, .400), (.15, .1, .98), (.24, .96, 0)), boca=8, colaF=(.8, 0, 0, 0)); d = GU(cadera=(0, -.200, .040), giro=(9, -10, 0), torso=(14, 6, 0), cabeza=(0, 0, 0), pieD=PD(.060, .320, 0, 8), pieI=PA(-.110, -.210, 0, 30), manoI=I_((.260, .990, .780), (.05, -.10, .99), (0, -1, 0), 0, polo=(1.0, -.3, -.3)), **B_((.620, 1.080, .240), (.3, -.2, .93), (.36, .92, -.05)), **IRA, boca=22, viento=.9)
    return disparo('Lluvia_de_flechas', 1.85, [(.10, con(g, tensa=.24)), (.18, g), (.20, g), (.28, s), (.52, m_), (.70, con(m_, torso=(-15, -4, 0))), (.84, d), (1.16, con(d, boca=10)), (1.50, CARCAJ()), (1.72, GU())], .20, 1.51, 1.73, suma=tiembla(.86, 1.2, .8), fx=lambda t, W, pos: junta(abanico(t, .20, W, pos, 4, .07), fulgor('V', t, .20, W, pos, 1.3)))

# ------------------------------------------------------------------------------ Naturaleza
def flecha_de_enredadera():
    """Suelta la flecha y cierra el puño como quien aprieta un nudo: allá, las ramas aprietan."""
    g = TIRO(.44, Q=(-.130, 1.150, .800), fr=(0, -.06, 1)); s = SUELTA(TIRO(0, Q=(-.130, 1.155, .820), fr=(0, -.06, 1)), boca=4); p1 = GU(cadera=(0, -.130, .010), giro=(4, -24, 0), torso=(6, -6, 0), cabeza=(4, 0, -3), manoI=I_((.260, 1.260, .720), (.05, .75, .60), (-.05, -.55, .83), .05, polo=(1.0, -.5, -.2)), **B_((.500, 1.020, .480)), parpadoD=.35, parpadoI=.35, sonrie=(.2, .6)); p2 = con(p1, cadera=(.010, -.180, -.030), torso=(3, 10, 0), manoI=PI_((.380, 1.080, .460), (-.9, .2, .3), (.1, .3, .95)), grune=(.8, .8), boca=9)
    return disparo('Flecha_de_enredadera', 1.20, [(.11, con(g, tensa=.28)), (.18, g), (.20, g), (.27, s), (.44, p1), (.56, p2), (.80, con(p2, boca=2)), (.98, CARCAJ()), (1.11, GU())], .20, .99, 1.12, fx=lambda t, W, pos: fulgor('S', t, .20, W, pos, 1.2))
def trampa_de_espinas():
    """Saca una semilla de la bolsa, la planta de un palmazo y se lleva un dedo a la boca: silencio."""
    a = GU(cadera=(.010, -.300, .010), giro=(18, -10, 0), torso=(26, -8, 0), cabeza=(-6, 0, 0), manoI=PI_((.200, .900, .560), (-.6, .3, .7), (0, -.6, .8)), **B_((.780, 1.020, .260), (-.1, -.2, .97), (.52, .85, .05)), pieD=PD(.080, .240, 0, 14), pieI=PA(-.110, -.200, 0, 30)); g = con(a, cadera=(.010, -.440, .070), giro=(24, -6, 0), torso=(36, 0, 0), cabeza=(-14, 0, 0), manoI=I_((.150, .250, .780), (0, -.25, .97), (0, -1, -.1), 0, polo=(1.0, -.1, -.2)), grune=(.6, .6), boca=6); h = GU(cadera=(0, -.290, -.060), giro=(8, -10, 0), torso=(12, -4, 3), cabeza=(4, 0, 9), manoI=palma('I', V(-.050, 1.520, .640), (.10, .98, .05), (.6, 0, -.8), .55, 'C', polo=(1.0, -.6, 0), pulgar=.8), **B_((.700, 1.000, .330), (-.2, -.2, .95), (.42, .90, .05)), pieD=PD(.080, .240, 0, 14), pieI=PA(-.110, -.200, 0, 24), sonrie=(.9, .5), parpadoD=.05, parpadoI=.75, cejaD=.16)
    return disparo('Trampa_de_espinas', 1.45, [(.10, a), (.20, g), (.34, con(g, boca=0)), (.62, h), (.98, con(h, cabeza=(4, 0, 4))), (1.18, CARCAJ()), (1.33, GU())], .01, 1.19, 1.34, de='suelo', fx=lambda t, W, pos: polvo(t, .19, V(-.15, .05, .80), 4, .55, .34, base=0, abre=.4))
def flecha_de_savia():
    """La tira por arriba, suave, y se queda con la mano en el corazón hasta que llega."""
    g = TIRO(.38, Q=(-.140, 1.320, .740), fr=(0, .42, .91), alto=(-.84, .46, -.18), torso=(-5, -20, 0), cabeza=(-8, 0, 6), grune=(0, 0), sonrie=(.7, .7), cenoD=-4, cenoI=-4, parpadoD=.10, parpadoI=.10); s = SUELTA(TIRO(0, Q=(-.140, 1.330, .750), fr=(0, .42, .91), alto=(-.84, .46, -.18), torso=(-5, -18, 0), cabeza=(-8, 0, 6), grune=(0, 0), sonrie=(.8, .8), cenoD=-4, cenoI=-4), boca=2); h = GU(cadera=(0, -.050, 0), giro=(0, -12, 0), torso=(-3, 0, 2), cabeza=(-4, 0, 7), manoI=palma('I', V(-.020, 1.190, .400), (.85, .30, .10), (.10, 0, -1), .10, 'T', polo=(1.0, -.6, -.1)), **B_((.560, 1.000, .400)), feliz=1.0, sonrie=(1, 1), rubor=.7, grune=(0, 0), colaF=(.7, 0, 0, 0))
    return disparo('Flecha_de_savia', 1.30, [(.11, con(g, tensa=.24)), (.18, g), (.20, g), (.28, s), (.52, h), (.86, con(h, cabeza=(-4, 0, 2))), (1.06, CARCAJ()), (1.20, GU())], .20, 1.07, 1.21, fx=lambda t, W, pos: junta(fulgor('S', t, .20, W, pos, 1.4), {f'Corazon{i}': (en_cab(W, pos, 0, .40, .10) + V(.14*(i - .5), .10 + .42*u, .04), ry(.5*math.sin(4*u + i)), .9*nace(u, .2, .3)) for i in range(2) for u in ((t - .56 - .14*i)/.62,) if 0 < u < 1}))
def enjambre_de_escarabajos():
    """Junta aire, abre la mano y sopla: de la palma salen los escarabajos."""
    P_ = lambda z, y=1.330: palma('I', alc('I', (-.060, y, z)), (.10, .10, .99), (0, .95, -.30), .05, 'R', polo=(1.0, -.6, -.2)); a = GU(cadera=(0, -.090, -.040), giro=(-2, -18, 0), torso=(-9, 0, 0), cabeza=(-9, 0, 0), manoI=P_(.620), **B_((.560, 1.020, .360)), respira=2.6, parpadoD=.6, parpadoI=.6); g = con(a, cadera=(0, -.130, .050), torso=(9, 0, 0), cabeza=(5, 0, 0), manoI=P_(.720, 1.300), respira=-.6, boca=9, sonrie=(-.8, -.8), rubor=.5, parpadoD=.35, parpadoI=.35); s = con(g, boca=8, torso=(11, 0, 0), respira=-.9); f = con(a, torso=(-2, 0, 0), cabeza=(-4, -10, 4), respira=.3, sonrie=(1, .8), manoI=I_((.480, 1.360, .560), (.35, .60, .72), (0, .4, .9), .05), parpadoD=.05, parpadoI=.05)
    return disparo('Enjambre', 1.45, [(.13, a), (.20, g), (.62, s), (.86, f), (1.06, f), (1.22, CARCAJ()), (1.35, GU())], .01, 1.23, 1.36, de='I')
def halcon_companero():
    """Silba con dos dedos, levanta el brazo del arco y lo busca en el cielo. Cuando pasa, lo sigue con la mirada."""
    s0 = GU(cadera=(0, -.080, 0), giro=(0, -12, 0), torso=(-4, 0, 0), cabeza=(-7, 0, 0), manoI=palma('I', V(-.130, 1.500, .600), (.55, .55, -.45), (.2, .3, -.9), .55, 'C', polo=(1.0, -.5, 0), pulgar=.6), **B_((.560, 1.040, .360)), boca=4, sonrie=(-.6, -.6), parpadoD=.30, parpadoI=.30, rubor=.4, respira=1.6); b = GU(cadera=(0, -.020, -.020), giro=(-4, -30, 0), torso=(-13, -8, 0), cabeza=(-30, -8, 0), manoI=palma('I', V(-.240, 2.010, .390), (.78, .30, .30), (.10, -.95, .25), .02, 'C', polo=(1.0, .10, .1)), **B_((.720, 1.600, .340), (-.25, .1, .96), (.55, .83, .05), polo=(1.0, -.3, -.3)), boca=12, sonrie=(1, 1), parpadoD=-.05, parpadoI=-.05, cejaD=.15, cejaI=.15, colaF=(.9, 0, 0, 0)); c = con(b, cabeza=(-14, 26, 0), torso=(-6, 6, 0), boca=5, viento=1.4); d = GU(cadera=(0, -.170, .050), giro=(7, -8, 0), torso=(9, 8, 0), cabeza=(2, 0, 0), manoI=I_((.170, 1.250, .860), (.02, .10, .99), (-.7, -.7, 0), .55, polo=(1.0, -.3, -.3), pu=.6), **B_((.680, 1.060, .330), (-.2, -.1, .97), (.36, .93, 0)), **IRA, boca=18)
    return disparo('Halcon_companero', 1.95, [(.11, s0), (.36, con(s0, cabeza=(-12, 0, 0))), (.60, b), (.88, b), (1.10, c), (1.28, d), (1.50, con(d, boca=6)), (1.60, PASO()), (1.73, CARCAJ()), (1.85, GU())], .01, 1.73, 1.86, de='cielo')

# ------------------------------------------------------------------------------ cuando le pegan
T_IMP, T_IMF = .42, .72
def _impacto(): g = GU(cadera=(0, -.130, -.090), giro=(-6, -26, 0), torso=(-14, 4, 6), cabeza=(-15, 16, 12), parpadoD=.80, parpadoI=.60, cenoD=6, cenoI=6, grune=(1, .5), boca=12, orejaD=(-22, 14, 0), orejaI=(-22, 14, 0), pieI=pie(-.090, 0, -.270, 8, -48)); return claves([(0, G0()), (.055, g), (.13, con(g, cabeza=(-9, 12, 8), torso=(-9, 0, 4))), (T_IMP, G0())])
def _impacto_fuerte():
    """De los que duelen: se dobla entero, la cuerda se le escapa y sacude la cabeza."""
    g = GU(cadera=(0, -.190, -.150), giro=(10, -14, 0), torso=(24, 6, 0), cabeza=(-6, 10, 10), parpadoD=-.08, parpadoI=.05, cenoD=-8, cenoI=-8, cejaD=.2, cejaI=.2, grune=(.6, .6), boca=26, lengua=(.5, .2), orejaD=(-26, 16, 0), orejaI=(-26, 16, 0), pieD=pie(.050, .040, .160, 0, 10), pieI=pie(-.090, 0, -.300, 10, -48), manoI=I_((.200, 1.000, .460), (-.75, .35, .55), (0, 0, -1), .2), **B_((.560, 1.010, .300), (.3, -.4, .86), (.34, .86, .3)), eriza=.6); b = GU(cadera=(0, -.130, -.110), torso=(2, -6, 0), cabeza=(8, 0, 0), parpadoD=1, parpadoI=1, grune=(1, 1), pieD=PD(.050, .170, 0, 10), pieI=pie(-.090, 0, -.300, 6, -48))
    def suma(p, t): k = tramo(t, .30, .58, .05, .08); p['cabeza'][1] += 20*k*math.sin(TAU*(t - .30)*7.2); p['cabeza'][2] += 6*k*math.sin(TAU*(t - .30)*7.2 + 1)
    return claves([(0, G0()), (.075, g), (.17, con(g, torso=(20, 4, 0), cadera=(0, -.18, -.17))), (.34, b), (.56, b), (T_IMF, G0())], suma=junto(suma, lambda p, t: p['fle'].__setitem__(0, 1.0)))
T_ATU = 1.60
def p_aturdido(t):
    """Mareado: apoyado en el arco, los ojos dando vueltas y las estrellas encima."""
    T_ = T_ATU; a = TAU*t/T_; s, c = math.sin(a), math.cos(a); p = GU(cadera=(0, -.120, 0), giro=(4, 6, 0), torso=(12, 0, 0), cabeza=(10, 0, 0), parpadoD=.44, parpadoI=.20, cenoD=-6, cenoI=-12, grune=(0, 0), sonrie=(-.3, .3), boca=11, lengua=(.9, .6), orejaD=(8, 30, 0), orejaI=(6, 20, 0), pieD=pie(.090, 0, .100, 0, 20), pieI=pie(-.090, 0, -.090, 0, -24), manoI=I_((.560, .860, .220), (.1, -.9, .4), (-1, 0, 0), .3), **al_lado(.02 + .03*s, 0, 0), colaF=(0, .7, 0, 0), cola=(0, 0, 0)); p['fle'][:] = (0, 1)
    mas(p, cadera=(.055*s, .012*c, .020*c), giro=(2*c, 6*s, 4*s), torso=(3*c, 5*s, -7*math.sin(a - .4)), cabeza=(6*math.cos(a - .6), 10*math.sin(a - .5), 11*math.sin(a - .7)), mirada=(11*math.cos(2*a), 8*math.sin(2*a)), manoI=mm(.05*math.sin(a - .8), 0, .04*c)); return p
def fx_aturdido(t, W, pos): c = en_cab(W, pos, 0, .56, -.02); return {f'Estrella{i}': (c + V(.44*math.cos(g), .045*math.sin(3*g), .44*math.sin(g)), ry(-g*2) @ rx(.2), .95 + .15*math.sin(2*g)) for i in range(5) for g in (TAU*(t/T_ATU + i/5),)}
T_CAE, T_CAI, T_LEV = 1.05, 3.2, 1.10
EN_PISO = (1, 1.060, .060, -.050, .30, .0, .95, .95, 0, -.30)
TUM = [-.470, 14]
def _TUMBADO(**k): return con(**{**dict(raiz=(0, 0, 0), raiz_g=(0, 0, 0), cadera=(0, TUM[0], -.050), giro=(-80, 0, TUM[1]), torso=(8, -14, -4), cabeza=(-66, 14, 0), parpadoD=1, parpadoI=1, sonrie=(-.4, .2), boca=14, lengua=(1.0, 1.0), pieD=pie(.130, .020, .600, 0, 30, -84), pieI=pie(-.150, .040, .560, 0, -34, -78), manoI=palma('I', (-.820, .080, -.420), (-.92, 0, -.35), (0, 1, 0), .30, polo=(.6, 1, 0)), manoD=palma('D', (.700, .080, -.640), (.70, 0, -.70), (0, 1, 0), .35, polo=(.6, 1, 0)), arcL=EN_PISO, dosm=0, tensa=0, fle=(0, 1), orejaD=(0, 26, 0), orejaI=(0, 26, 0), colaF=(0, 0, 1, 0), tela=(.2, 88)), **k})
def _cae():
    """Le fallan las piernas, el arco se le va de la mano y cae de espaldas."""
    a = GU(cadera=(0, -.190, -.110), giro=(-10, -16, 0), torso=(-20, 6, 8), cabeza=(-22, 12, 14), parpadoD=-.05, parpadoI=-.05, cenoD=-10, cenoI=-10, cejaD=.2, cejaI=.2, boca=24, grune=(.4, .4), manoI=I_((.780, 1.360, .180), (.7, .6, .3), (0, 0, 1), .1), **B_((.640, 1.200, .240), (.4, 0, .9), (.40, .88, -.15)))
    b = con(_TUMBADO(), cadera=(0, -.380, -.160), giro=(-44, 0, -6), torso=(8, 0, -4), cabeza=(-14, -6, -6), parpadoD=.30, parpadoI=.30, cenoD=-14, cenoI=-14, boca=18, lengua=(.2, 0), pieD=pie(.110, 0, .300, 0, 26, -10), pieI=pie(-.110, 0, .380, 0, -26, -20), manoI=palma('I', (-.840, .760, .200), (-.9, .2, .3), (0, -1, 0), .1), manoD=palma('D', (.840, .740, .060), (.9, .2, .3), (0, -1, 0), .2), arcL=(1, 1.220, .640, .060, .30, .40, .86, .90, .1, -.35)); d = _TUMBADO(); r = con(d, cadera=(0, -.500, -.050), giro=(-76, 0, 6), cabeza=(-52, 14, 0), pieD=pie(.130, .110, .580, 0, 30, -66), pieI=pie(-.150, .140, .540, 0, -34, -60), arcL=(1, 1.060, .130, -.050, .30, .08, .95, .95, 0, -.30))
    return claves([(0, G0()), (.10, a), (.26, con(a, cadera=(-.04, -.300, -.120), torso=(-14, 0, -4), cabeza=(-6, -6, -8), boca=12)), (.42, b), (.58, con(d, cabeza=(-72, 14, 0))), (.70, r), (.84, d), (T_CAE, d)], suma=lambda p, t: p['fle'].__setitem__(0, 1 - suave(t/.12)))
def fx_cae(t, W, pos): return junta(polvo(t, .56, V(.30, .05, -.60), 4, .9, .5, base=0, abre=.6), polvo(t, .56, V(.70, .05, .30), 4, .9, .5, base=4, abre=.6))
def p_caido(t): T_ = T_CAI; b = aire(t, T_/2); p = _TUMBADO(); mas(p, respira=1.6*b, torso=(-1.2*b, 0, 0), cola=(0, -3*seno(t, T_), -14*campana(t, 1.9, .3))); return p
def fx_caido(t, W, pos): c = en_cab(W, pos, 0, .10, .40) + V(0, .34, .10); return {f'Estrella{i}': (c + V(.30*math.cos(g), .035*math.sin(3*g), .30*math.sin(g)), ry(-g*2), .80 + .12*math.sin(2*g)) for i in range(4) for g in (TAU*(t/T_CAI + i/4),)}
def CLAVADO(x=.700, z=.260, y=.870, k=1, alto=(.10, 1, -.05), fr=(.20, 0, .98)): return (k, x, y, z, *alto, *fr)
def _levanta():
    """Se sienta, busca el arco a tientas, se apoya en él y se para sacudiéndose."""
    d = _TUMBADO(); a = con(d, cadera=(0, -.540, -.060), giro=(-30, 0, 0), torso=(22, 0, 0), cabeza=(8, 10, 0), parpadoD=.50, parpadoI=.60, boca=4, lengua=(0, 0), sonrie=(-.3, -.3), manoI=palma('I', (-.560, .120, -.300), (-.6, 0, .6), (0, -1, 0), .1), manoD=palma('D', (.800, .240, .060), (.6, -.4, .5), (0, -1, 0), .2, polo=(1.0, -.1, -.3)), pieD=pie(.110, 0, .180, 0, 26), pieI=pie(-.110, 0, .420, 0, -26, -30), arcL=(1, .900, .100, .040, .30, .10, .95, .95, 0, -.30))
    b = con(P0(), cadera=(0, -.340, 0), giro=(18, 0, 0), torso=(20, 0, 0), cabeza=(4, 0, 0), manoI=palma('I', alc('I', (-.300, .700, .420)), (.2, -.5, .8), (0, -1, 0), .2), parpadoD=1, parpadoI=1, pieD=pie(.090, 0, -.060, 0, 24), pieI=pie(-.090, 0, .220, 0, -24), **al_lado(.030, .10, .05)); c = con(P0(), cadera=(0, -.040, 0), torso=(-3, 0, 0), parpadoD=1, parpadoI=1)
    def suma(p, t): k = tramo(t, .56, .90, .07, .10); p['cabeza'][1] += 22*k*math.sin(TAU*(t - .56)*6.2); p['cabeza'][2] += 7*k*math.sin(TAU*(t - .56)*6.2 + 1)
    return claves([(0, d), (.24, a), (.44, b), (.66, c), (.90, con(P0(), cabeza=(-3, 0, 0))), (T_LEV, P0())], suma=suma)
T_HER = 2.2
def p_herido(t):
    """Con poca vida: encorvado sobre el arco, la otra mano en las costillas."""
    T_ = T_HER; b = aire(t, T_/2); s = seno(t, T_); p = con(cadera=(-.010, -.150, -.020), giro=(10, -4, 0), torso=(19, 4, -3), cabeza=(8, 0, -5), parpadoD=.34, parpadoI=.42, cenoD=-7, cenoI=-9, sonrie=(-.5, -.6), boca=9, lengua=(.35, .25), orejaD=(12, 26, 0), orejaI=(12, 26, 0), pieD=pie(.080, 0, -.120, 0, 24), pieI=pie(-.080, 0, .070, 0, -24), manoI=palma('I', V(-.060, .990, .330), (.90, .15, .15), (.15, 0, -1), .20, 'T', polo=(1.0, -.5, -.1)), **al_lado(.030, -.02, .150, alto=(.20, .97, .12)), colaF=(0, .85, 0, 0))
    mas(p, cadera=(0, -.022*b, 0), torso=(-5.5*b, 0, .8*s), cabeza=(-4*b, 1.5*s, 1.2*s), boca=5*b, respira=2.6*b, cola=(0, 4*s, 0), parpadoD=.6*parpadeo(t, 1.7), parpadoI=.6*parpadeo(t, 1.7)); return p
T_VIC = 2.0
def _victoria():
    """Subió de nivel: el arco al cielo, un brinco y la cola en alto."""
    a = con(P0(), cadera=(0, -.200, 0), giro=(10, 0, 0), torso=(16, 0, 0), cabeza=(6, 0, 0), **B_((.480, 1.020, .420)), manoI=PI_((.420, .960, .480), (-.2, .6, .5), (.2, -.1, .95)), sonrie=(1, 1), parpadoD=.5, parpadoI=.5); g = con(P0(), raiz=(0, .110, 0), cadera=(0, .040, 0), giro=(-4, 0, 0), torso=(-11, 0, 0), cabeza=(-18, 0, 0), boca=32, sonrie=(1, 1), feliz=1.0, **B_((.680, 1.720, .200), (-.2, .05, 1), (.72, .69, 0), polo=(1.0, 0, -.35)), manoI=PI_((.620, 1.700, .160), (-.3, .2, .9), (.2, .97, 0), polo=(1.0, -.2, -.3)), pieD=pie(.090, .040, -.060, 0, 24, 40), pieI=pie(-.090, .080, .060, 0, -24, 30), colaF=(1, 0, 0, 0)); h = con(g, raiz=(0, 0, 0), cadera=(0, -.080, 0), pieD=pie(.100, 0, -.060, 0, 24), pieI=pie(-.100, 0, .070, 0, -24), cabeza=(-14, 0, 6), boca=20); k_ = con(h, cadera=(0, -.030, 0), cabeza=(-14, 0, -6))
    return claves([(0, P0()), (.20, a), (.38, g), (.58, h), (.76, k_), (.92, h), (1.10, k_), (1.30, h), (1.62, con(P0(), sonrie=(1, .8), cabeza=(-6, 0, 4))), (T_VIC, P0())])
def fx_victoria(t, W, pos):
    d = {}; az = random.Random(9)
    for i in range(6):
        g, r = TAU*i/6 + .3, az.uniform(.75, 1.05); u = (t - .40 - .03*i)/1.05
        if 0 < u < 1: q = 1 - (1 - min(1, u*2.2))**2; d[f'Estrella{i}'] = (V(math.cos(g)*r*q, 1.55 + .75*q + .35*math.sin(g) - .55*u*u, math.sin(g)*r*q), ry(3*u + g), 1.5*nace(u, .12, .35))
    return d

HABILIDADES = (disparo_cargado, flecha_perforante, tiro_rapido, flecha_explosiva, ojo_del_halcon, flecha_multiple, salto_atras, disparo_de_retirada, tormenta_de_flechas, lluvia_de_flechas, flecha_de_enredadera, trampa_de_espinas, flecha_de_savia, enjambre_de_escarabajos, halcon_companero)
for _n in ('Ataque1', 'Ataque2', 'Ataque3'): SALE[_n] = ((.32,), 'flecha')
def clips():
    GG, KK, II = ('G', 'G'), ('K', 'K'), ('I', 'I')
    return [('Ataque1', TG, _ataque1(), None, 60, GG), ('Ataque2', TG, _ataque2(), None, 60, GG), ('Ataque3', TG, _ataque3(), fx_ataque3, 60, GG), ('Zarpazo1', TG, _zarpazos('ID'), None, 60, KK), ('Zarpazo2', TG, _zarpazos('DI'), None, 60, KK)] + [f() for f in HABILIDADES] + [('Cargado_loop', T_CGD, p_cargado, fx_cargado, 30, '-'),
            ('Impacto', T_IMP, _impacto(), None, 60, GG), ('Impacto_fuerte', T_IMF, _impacto_fuerte(), None, 60, GG), ('Aturdido_loop', T_ATU, p_aturdido, fx_aturdido, 30, '-'), ('Cae', T_CAE, _cae(), fx_cae, 60, ('G', '-')), ('Caido_loop', T_CAI, p_caido, fx_caido, 30, '-'), ('Levanta', T_LEV, _levanta(), None, 30, ('-', 'I')), ('Herido_loop', T_HER, p_herido, None, 30, '-'), ('Victoria', T_VIC, _victoria(), fx_victoria, 30, II)]
