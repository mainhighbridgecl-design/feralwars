"""El Esfinge jugable, peleando: la seguidilla de tres golpes de bastón, los zarpazos cuando no lo lleva, un gesto propio para cada uno de sus quince hechizos,
y lo que le pasa cuando le pegan.

Los segundos salen del juego: el golpe normal sale del cubo a los 0,32 s; los hechizos con casteo, justo al terminarlo; los que no tienen, a los 0,20 s.
SALE dice cuándo y de dónde sale cada uno: lo leen los efectos, los sonidos y la película. Todo sale de él: del cubo, de su mano, de sus rayas de tinta o del
suelo que pisa. Salen de Guardia y vuelven a Guardia.
"""
from esfinge_clips import *
import esfinge_clips as C

TG = .80                                                                                                                # lo que dura un golpe normal
SALE = {}                                                                                                               # clip: (segundo, de dónde, magia)
def alc(l, c): h = HOM[l]; return h + (np.array(c, float) - h)*KB                                                       # el mismo gesto con los brazos de ella
def D_(c, d=(.30, .30, .92), n=(0, -.6, .8), ci=.12, w='R', polo=(1.0, -.6, -.4), pu=.1): return palma('D', alc('D', c), d, n, ci, w, polo=polo, pulgar=pu)
def B_(c, eje, ug=0.0, **k): return baston(alc('I', c), eje, k.pop('frente', (0, 0, 1)), ug=ug, uq=ug, d=k.pop('d', (.42, .05, .90)), polo=k.pop('polo', (1.0, -.55, -.45)), **k)
def D2(c, eje, ug=.10, u2=-.32, **k): return baston(np.array(c, float), eje, k.pop('frente', (0, 1, .3)), u2=u2, ug=ug, uq=ug, d=k.pop('d', (.45, -.1, .9)), d2=k.pop('d2', (-.45, -.1, .9)), polo=k.pop('polo', (1.0, -.50, -.45)), polo2=k.pop('polo2', (1.0, -.50, -.45)), **k)
PD, PI_ = lambda x=.050, z=.250, y=0.0, a=8, *r: pie(x, y, z, 0, a, *r), lambda x=-.085, z=-.220, y=0.0, t=20, a=-38, *r: pie(x, y, z, t, a, *r)
IRA = dict(grune=(1, 1), cenoD=14, cenoI=14, parpadoD=.26, parpadoI=.26)
FE = lambda t0, t1, a=.14, b=.20: (lambda t: tramo(t, t0, t1, a, b))
IM = {'Fuego': 0, 'Hielo': 1, 'Rayo': 2}

# ------------------------------------------------------------------------------ la magia que se le ve encima: la tinta, el sello del suelo y el de la palma
def enciende(q, t0, ts, t1, llama=1.9, vueltas=2):
    """La tinta de la piel se prende mientras junta la magia, late y se apaga después de soltarla; los aros del bastón dan `vueltas` de más."""
    i = IM[q]
    def suma(p, t):
        k = suave(min(1, max(0, (t - t0)/max(.05, ts - t0))))*(1 - suave(min(1, max(0, (t - ts - .10)/max(.1, t1 - ts - .10))))); g = campana(t, ts, .09); p['tinta'][i] += min(1.25, k*(.86 + .14*math.sin(TAU*t*5.5)) + .35*g); p['llama'][0] += (llama - 1.25)*k + .5*g; p['gira'][0] += vueltas*ps(t, t0, ts + .12); p['sello'][0] += .28*k + .20*g
    return suma
def junto(*F):
    def suma(p, t): [f(p, t) for f in F]
    return suma
def tiembla(t0, t1, a=1.0, hz=17):
    def suma(p, t): k = tramo(t, t0, t1, .08, .06); mas(p, cabeza=(.7*a*k*math.sin(TAU*t*hz), .5*a*k*math.sin(TAU*t*(hz - 4)), 0), torso=(.5*a*k*math.sin(TAU*t*(hz - 2)), 0, 0), manoD=mm(0, .006*a*k*math.sin(TAU*t*(hz + 2)), 0), respira=.8*k)
    return suma
def sellos(t, q, t0, ts, t1, W, pos, palma=None, r=.92, r2=None, lej=.13, pp=1.0):
    """El sello del suelo crece mientras junta, gira, se abre de golpe al soltar y se cierra. El de la palma, igual, mirando hacia donde sale."""
    d = {}; u = suave(min(1, max(0, (t - t0)/.24))); f = suave(min(1, max(0, (t - ts - .10)/max(.10, t1 - ts - .10)))); k = u*(1 + .16*campana(t, ts, .10))*(1 - f)
    if k > .01: c = (pos['PieD'] + pos['PieI'])*.5*V(1, 0, 1); c = fijo('sello', t, t0 + .12, c); d['Piso' + q] = (c + V(0, .022, 0), ry(.9*t + 2.2*ps(t, ts - .06, ts + .30)), r*(.35 + .65*u)*max(0, k))
    if palma:
        for l in palma:
            n = palma_n(W, l); c = palma_c(W, pos, l, lej); k2 = suave(min(1, max(0, (t - t0 - .04)/.18)))*(1 - suave(min(1, max(0, (t - ts - .02)/.16))))*(1 + .5*campana(t, ts, .06))
            if k2 > .01 and l == palma[0]: R = lleva(Z_, n); d['Palma' + q] = (c, R @ rz(2.4*t), pp*k2); d['PalmaB' + q] = (c + n*.07*pp, R @ rz(-3.4*t), pp*k2)
    return d
def hechizo(n, T, K, q, ts, de, t0=.03, t1=None, palma=None, r=.92, suma=None, fx=None, llama=1.9, vueltas=2, lej=.13, pp=1.0, fps=60):
    """Arma un hechizo: K, las posturas; q, la magia; ts, cuándo la suelta; de, de dónde sale."""
    SALE[n] = (ts, de, q); t1 = T - .22 if t1 is None else t1; su = [enciende(q, t0, ts, t1, llama, vueltas)] + ([suma] if suma else []); f = claves([(0, G0())] + K + [(T, G0())], suma=junto(*su))
    def g(t, W, pos): d = sellos(t, q, t0, ts, t1, W, pos, palma, r, lej=lej, pp=pp); return junta(d, fx(t, W, pos)) if fx else d
    return (n, T, f, g, fps, ('G', 'G'))

# ------------------------------------------------------------------------------ la seguidilla: el cubo tira a los 0,32
def _ataque1():
    """De atrás hacia adelante, como quien tira la caña: el cubo pasa por encima del hombro y suelta."""
    a = GU(cadera=(-.040, -.115, -.070), giro=(-2, -36, 0), torso=(-6, -12, 5), cabeza=(2, 4, -4), pieD=PD(.045, .250), pieI=PI_(t=0, a=-46), manoD=D_((.330, 1.250, .600)), **B_((-.560, 1.390, .100), (-.30, .72, -.62), ug=-.16, d=(.30, .35, .80), polo=(1.0, .10, -.5)), grune=(.4, .5), parpadoD=.30, parpadoI=.30)
    b = GU(cadera=(.005, -.130, .030), giro=(6, -12, 0), torso=(8, -2, 0), cabeza=(2, 2, 0), pieD=PD(.050, .300), pieI=PI_(t=24, a=-36), manoD=D_((.420, 1.120, .420), (.2, .2, .95)), **B_((-.470, 1.340, .480), (-.20, .93, .30), ug=-.28, polo=(1.0, .05, -.6)), grune=(.7, .8), boca=6)
    g = GU(cadera=(.030, -.160, .070), giro=(8, 14, 0), torso=(12, 12, -3), cabeza=(3, 0, 2), pieD=PD(.050, .330, 0, 12), pieI=PI_(t=44, a=-30), manoD=D_((.600, 1.020, .060), (.4, -.1, .7)), **B_((-.300, 1.130, .800), (.02, .40, .92), ug=-.36, d=(.55, -.25, .60), polo=(.95, -.55, -.45)), grune=(1, 1), boca=12, llama=1.9)
    s = con(g, giro=(9, 18, 0), torso=(13, 16, -3), **B_((-.280, 1.080, .820), (.06, .26, .96), ug=-.36, d=(.55, -.25, .60), polo=(.95, -.55, -.45)), boca=6, llama=.7)
    r = GU(cadera=(.005, -.120, .010), giro=(5, -4, 0), torso=(9, 4, 0), **B_((-.470, 1.060, .600), (-.06, .80, .58), ug=-.14), llama=1.0)
    return claves([(0, G0()), (.15, a), (.245, b), (.32, g), (.42, s), (.61, r), (TG, G0())])
def _ataque2():
    """El revés: el bastón cruza por delante, de su izquierda a su derecha."""
    a = GU(cadera=(.030, -.150, .010), giro=(6, 22, 0), torso=(10, 22, -4), cabeza=(3, -2, 0), pieD=PD(.050, .270, 0, 14), pieI=PI_(t=14, a=-34), **B_((-.040, 1.130, .700), (.72, .42, .42), ug=-.30, d=(.70, -.20, .30), polo=(1.0, -.30, -.5)), manoD=D_((.640, .980, -.060), (.3, -.4, .2), (0, -.4, -1)), grune=(.4, .6))
    g = GU(cadera=(-.010, -.115, .070), giro=(5, -8, 0), torso=(7, -8, 3), cabeza=(1, 0, -2), pieD=PD(.050, .300, 0, 10), pieI=PI_(t=30, a=-36), manoD=D_((.580, 1.040, .180), (.4, 0, .8)), **B_((-.330, 1.180, .760), (-.02, .38, .925), ug=-.36, d=(.60, -.20, .45), polo=(.95, -.5, -.45)), grune=(1, 1), boca=12, llama=1.9)
    s = con(g, giro=(2, -24, 0), torso=(-1, -18, 5), cadera=(-.030, -.095, .040), **B_((-.600, 1.180, .470), (-.66, .52, .54), ug=-.26, d=(.45, .10, .85), polo=(1.0, -.2, -.5)), manoD=D_((.420, 1.100, .440)), boca=5, llama=.7)
    r0 = GU(cadera=(.010, -.120, .010), giro=(5, 2, 0), torso=(9, 8, 0), **B_((-.300, 1.060, .720), (.22, .74, .63), ug=-.16), manoD=D_((.520, 1.040, .360)))
    return claves([(0, G0()), (.075, r0), (.155, a), (.32, g), (.42, s), (.55, con(s, **B_((-.580, 1.120, .500), (-.42, .76, .50), ug=-.16))), (TG, G0())])
def _ataque3():
    """El remate: lo hace girar entre las manos y empuja con las dos. El disparo sale el doble de grande."""
    a = GU(raiz=(0, .035, 0), cadera=(-.030, -.020, -.070), giro=(-6, -34, 0), torso=(-8, -16, 4), cabeza=(5, 4, -2), pieD=PD(.050, .180, .080, 10, 10), pieI=PI_(t=20, a=-38), **D2((-.330, 1.250, .420), (-.28, .72, -.30), frente=(0, 0, 1), d=(.35, .2, .9), d2=(-.3, .2, .95)), grune=(.6, .7), boca=8, parpadoD=.18, parpadoI=.18, llama=2.0, cubo=(.10, 1.15))
    g = GU(raiz=(0, 0, .070), cadera=(.010, -.190, .080), giro=(10, 2, 0), torso=(14, 4, 0), cabeza=(4, 0, 0), pieD=PD(.055, .370, 0, 12), pieI=PI_(z=-.200, t=44, a=-30), **D2((-.170, 1.120, .780), (.06, .26, .96)), grune=(1, 1), boca=22, llama=2.4, cubo=(.16, 1.25))
    s = con(g, cadera=(.010, -.180, .060), torso=(10, 4, 0), **D2((-.175, 1.150, .700), (.04, .36, .93)), boca=8, llama=.6, cubo=(0, 1)); r = GU(cadera=(0, -.130, .010), torso=(9, 0, 0), **B_((-.450, 1.060, .600), (-.05, .82, .56), ug=-.05), llama=1.0)
    def suma(p, t): p['gira'][0] += 3*ps(t, .04, .50); p['tinta'][0] += .7*tramo(t, .06, .44, .12, .18)
    return claves([(0, G0()), (.17, a), (.21, con(a, raiz=(0, .050, 0))), (.32, g), (.45, s), (.63, r), (TG, G0())], suma=suma)
def fx_ataque3(t, W, pos): return polvo(t, .30, V(.05, .05, .42), 4, .6, .36, base=0, abre=.45)
def _zarpazo(l):
    sg = 1 if l == 'D' else -1; o = 'I' if l == 'D' else 'D'; br = lambda q, c: HOM[q] + (np.array(c, float) - HOM[q])*KB; gd = {'mano' + o: palma(o, br(o, (-sg*.300, 1.130, .560)), (sg*.15, .80, .58), (sg*.3, -.5, .8), .45, 'T', polo=(1.0, -.9, -.2))}; pp = lambda c, d, n, ci=.38, po=(1.0, .1, -.4): {'mano' + l: palma(l, br(l, c), d, n, ci, 'R', polo=po, pulgar=.3)}
    a = GL(cadera=(sg*-.02, -.120, -.040), giro=(0, -10 + sg*20, 0), torso=(-2, sg*20, sg*-5), cabeza=(3, 0, 0), **pp((sg*.640, 1.560, .180), (sg*.10, .85, .50), (0, -.4, 1), po=(1.0, .1, -.5)), **gd, grune=(.4, .6)); g = GL(cadera=(sg*.03, -.165, .095), giro=(8, -10 - sg*14, 0), torso=(11, -sg*20, sg*4), cabeza=(5, 0, 0), pieD=PD(.050, .300, 0, 10), pieI=PI_(t=40, a=-32), **pp((sg*.020, 1.080, .820), (-sg*.45, -.35, .80), (-sg*.5, -.75, -.3), .50), **gd, grune=(1, 1), boca=13); s = con(g, torso=(11, -sg*24, sg*4), **pp((-sg*.240, .910, .680), (-sg*.80, -.45, .30), (-sg*.3, -.6, -.7), .45), boca=7)
    return a, g, s
def _zarpazos(orden): (a1, g1, s1), (a2, g2, s2) = _zarpazo(orden[0]), _zarpazo(orden[1]); return claves([(0, GL0()), (.075, a1), (.150, g1), (.215, s1), (.385, a2), (.500, g2), (.565, s2), (TG, GL0())])

# ------------------------------------------------------------------------------ fuego
ATRAS = lambda **k: B_((-.600, 1.080, .080), (-.40, .86, -.20), ug=-.05, d=(.30, .10, .95), **k)                       # el bastón se aparta para dejarle lugar a la mano
def bola_de_fuego():
    """Junta la llama en la mano, abajo y atrás, y la empuja con todo el cuerpo."""
    a = GU(cadera=(.045, -.150, -.070), giro=(3, 26, 0), torso=(6, 24, -5), cabeza=(5, 6, 3), pieD=PD(.060, .230, 0, 14), pieI=PI_(t=4, a=-40), manoD=D_((.640, .960, .090), (.35, .10, .94), (-.10, .98, -.10), .18, polo=(1.0, -.3, -.8)), **B_((-.420, 1.060, .560), (-.16, .92, .36)), parpadoD=.20, parpadoI=.20, sonrie=(.5, .2), grune=(.2, .2)); a2 = con(a, cadera=(.055, -.175, -.090), torso=(7, 28, -6), manoD=D_((.640, .930, .040), (.35, .10, .94), (-.10, .98, -.10), .10, polo=(1.0, -.3, -.8)))
    g = GU(cadera=(-.010, -.190, .130), giro=(9, -30, 0), torso=(10, -22, 2), cabeza=(4, 0, -2), pieD=PD(.050, .400, 0, 8), pieI=PI_(z=-.240, t=46, a=-30), manoD=D_((.170, 1.230, .900), (.06, .98, .18), (0, -.12, 1), 0, polo=(1.0, -.3, -.3)), **ATRAS(), **IRA, boca=20); s = con(g, cadera=(-.010, -.170, .110), manoD=D_((.190, 1.260, .860), (.06, .96, .28), (0, -.2, 1), .05, polo=(1.0, -.3, -.3)), boca=8)
    return hechizo('Bola_de_fuego', 1.15, [(.24, a), (.50, a2), (.60, g), (.78, s)], 'Fuego', .60, 'D', palma='D', suma=tiembla(.18, .52))
def muro_de_llamas():
    """Barre el suelo con la mano y lo levanta, como quien corre una cortina hacia arriba."""
    a = GU(cadera=(-.030, -.270, .010), giro=(16, -20, 0), torso=(24, -22, 4), cabeza=(-4, 2, -3), pieD=PD(.110, .260, 0, 20), pieI=PI_(-.110, -.160, t=20, a=-34), manoD=D_((.030, .690, .620), (-.62, -.30, .72), (-.10, -.98, -.10), .15), **B_((-.560, .960, .260), (-.46, .82, .20)), parpadoD=.20, parpadoI=.20, grune=(.4, .4)); b = con(a, cadera=(.045, -.270, .020), giro=(16, 14, 0), torso=(22, 22, -4), manoD=D_((.690, .700, .400), (.62, -.20, .75), (.10, -.98, .05), .10))
    g = con(P0(), cadera=(.010, -.045, .020), giro=(-4, 4, 0), torso=(-13, 4, 0), cabeza=(-8, 0, 0), pieD=PD(.100, .150, 0, 24), pieI=PI_(-.100, -.120, t=0, a=-26), manoD=D_((.660, 1.720, .330), (.35, .75, .55), (-.10, .72, -.65), 0, polo=(1.0, -.2, -.3)), **B_((-.640, 1.480, .260), (-.24, .96, .16), ug=-.12, polo=(1.0, -.1, -.4)), **IRA, boca=24, orejaD=(6, 0, 0), orejaI=(6, 0, 0), colaF=(.5, 0, 0, 0)); s = con(g, torso=(-10, 4, 0), boca=10)
    return hechizo('Muro_de_llamas', 1.20, [(.18, a), (.44, b), (.60, g), (.86, s)], 'Fuego', .60, 'suelo', palma='D', r=1.0)
def dardo_de_fuego():
    """Se lo saca de la manga y lo tira de revés, como una carta."""
    a = GU(cadera=(-.010, -.120, -.030), giro=(3, 6, 0), torso=(6, 18, 0), cabeza=(3, 0, 0), manoD=D_((-.060, 1.260, .420), (-.80, .45, .35), (-.2, .1, -1), .55, polo=(1.0, -.1, -.2)), **ATRAS(), grune=(.3, .5), parpadoD=.34, parpadoI=.34); g = GU(cadera=(.010, -.150, .080), giro=(6, -20, 0), torso=(8, -22, 0), cabeza=(3, 0, 0), pieD=PD(.050, .310, 0, 10), pieI=PI_(t=30, a=-36), manoD=D_((.430, 1.330, .820), (.20, .20, .96), (.75, -.62, .10), .02, polo=(1.0, -.2, -.3)), **ATRAS(), **IRA, boca=12); s = con(g, manoD=D_((.560, 1.300, .700), (.48, .12, .86), (.6, -.75, 0), .05), boca=5)
    return hechizo('Dardo_de_fuego', .72, [(.115, a), (.20, g), (.34, s)], 'Fuego', .20, 'D', t0=.0, r=.70, llama=1.6, vueltas=1)
def columna_de_fuego():
    """Apunta al suelo con el cubo, a las dos manos, escribe un círculo en el aire y lo arranca hacia arriba."""
    A = lambda x, y, z, ex=0.0: GU(cadera=(.010, -.180, .030), giro=(10, 0, 0), torso=(17, 2 - 22*x, 0), cabeza=(8, 0, 0), pieD=PD(.080, .280, 0, 14), pieI=PI_(-.090, -.200, t=26, a=-34), **D2((-.180 + .4*x, 1.040 + y, .700 + z), (.05 + 1.0*x + ex, -.42 + 1.3*y, .90), ug=.05, u2=-.40), grune=(.3, .3), parpadoD=.24, parpadoI=.24, boca=3)
    g = GU(cadera=(0, -.020, -.030), giro=(-4, -6, 0), torso=(-14, -2, 0), cabeza=(-14, 0, 0), pieD=PD(.080, .200, 0, 14), pieI=PI_(-.090, -.180, t=0, a=-38), **D2((-.250, 1.500, .500), (-.06, .97, .16), ug=-.02, u2=-.44, frente=(0, 0, 1)), **IRA, boca=30, cubo=(.12, 1.2)); s = con(g, torso=(-11, -2, 0), boca=10)
    def suma(p, t): p['cubo'][0] += .10*tramo(t, .2, .95, .2, .05)
    return hechizo('Columna_de_fuego', 1.65, [(.22, A(0, 0, 0)), (.38, A(-.10, .02, .02)), (.52, A(.02, .10, 0)), (.66, A(.12, .02, -.02)), (.82, A(.02, -.05, .02)), (.90, con(A(0, -.07, .02), cadera=(.010, -.230, .040))), (1.0, g), (1.30, s)], 'Fuego', 1.0, 'suelo', suma=suma, r=1.0, vueltas=3)
def FLOTAR(y=.26, **k): return con(P0(), **{**dict(raiz=(0, y, 0), cadera=(0, .020, 0), giro=(-3, 0, 0), torso=(-10, 0, 0), cabeza=(-14, 0, 0), pieD=pie(.050, .0, .040, 0, 14, 40), pieI=pie(-.050, .055, -.060, 0, -14, 52), colaF=(.55, 0, 0, 0)), **k})
def meteoro():
    """Se despega del suelo, junta el cielo entre el cubo y la mano, y lo baja de un solo golpe."""
    a = GU(cadera=(0, -.230, 0), giro=(12, 0, 0), torso=(20, 0, 0), cabeza=(10, 0, 0), pieD=PD(.100, .120, 0, 24), pieI=PI_(-.100, -.100, t=0, a=-28), manoD=D_((.420, .820, .420), (-.2, -.3, .9), (0, 1, 0), .2), **B_((-.440, 1.030, .460), (-.12, .96, .22)), parpadoD=.9, parpadoI=.9); b = FLOTAR(.30, manoD=D_((.660, 1.830, .200), (.30, .85, -.30), (-.15, .45, .85), .05, polo=(1.0, -.2, -.3)), **B_((-.610, 1.660, .230), (-.16, .98, .06), ug=-.10, polo=(1.0, -.1, -.4)), parpadoD=-.05, parpadoI=-.05, boca=8, grune=(.4, .4), cubo=(.30, 1.45), tela=(.3, 88)); b2 = con(b, raiz=(0, .36, 0), torso=(-14, 0, 0), cabeza=(-20, 0, 0), boca=16, cubo=(.36, 1.7))
    g = GU(raiz=(0, 0, .040), cadera=(.010, -.260, .070), giro=(14, -4, 0), torso=(22, -4, 0), cabeza=(2, 0, 0), pieD=PD(.070, .340, 0, 12), pieI=PI_(-.090, -.200, t=44, a=-30), manoD=D_((.560, .980, .640), (.25, -.35, .90), (0, -.95, -.2), 0), **B_((-.300, 1.110, .800), (.08, -.06, 1), ug=-.36, frente=(0, 1, 0), d=(.55, -.35, .5)), **IRA, boca=30); s = con(g, cadera=(.010, -.220, .050), torso=(15, -6, 0), manoD=D_((.500, 1.320, .640), (.1, .9, .4), (0, .3, .95), .1), boca=8, **B_((-.330, 1.150, .760), (.05, .20, .98), ug=-.34, frente=(0, 1, 0), d=(.55, -.3, .5)))
    def suma(p, t): k = tramo(t, .45, 1.42, .2, .06); mas(p, raiz=(0, .025*k*math.sin(TAU*t*1.3), 0), pieD=(0, .012*k*math.sin(TAU*t*1.3), 0, *[0]*5)); tiembla(1.0, 1.44, 1.4)(p, t); p['viento'][0] += .5*k
    return hechizo('Meteoro', 2.30, [(.24, a), (.62, b), (1.34, b2), (1.50, g), (1.70, con(g, boca=14)), (1.94, s)], 'Fuego', 1.50, 'cielo', suma=suma, r=1.20, vueltas=5, llama=2.4, fx=lambda t, W, pos: junta(polvo(t, 1.47, V(.10, .05, .30), 6, .9, .5, base=0, abre=.7)))

# ------------------------------------------------------------------------------ hielo
def lanza_de_hielo():
    """El bastón es el arco: lo adelanta, estira la cuerda que no está y suelta la lanza."""
    ar = lambda x=0.0: B_((-.130, 1.250, .860 + x), (-.20, .96, .08), ug=.02, d=(.62, .10, .60), polo=(1.0, -.30, -.2), frente=(1, 0, .2)); base = dict(cadera=(-.020, -.130, .010), giro=(1, 46, 0), torso=(1, 20, 0), cabeza=(2, 0, 4), pieD=PD(.130, -.150, 0, 50), pieI=PI_(-.060, .280, t=0, a=0), parpadoD=.52, parpadoI=.14, cenoD=8, cenoI=5, grune=(0, 0), sonrie=(.1, .2))
    t_ = lambda z, y=1.330, ci=.75: palma('D', V(.080, y, z), (-.65, .10, .75), (-.60, .35, -.70), ci, 'R', polo=(1.0, .25, -.6), pulgar=.8); a = GU(**{**base, **ar(), 'manoD': t_(.560, ci=.3)}); b = con(a, manoD=t_(.060), torso=(-1, 24, -2)); b2 = con(b, manoD=t_(.030, 1.335), torso=(-2, 25, -3))
    g = con(b, manoD=palma('D', V(.360, 1.400, -.300), (.35, .60, -.70), (.2, .6, .7), 0, 'R', polo=(1.0, .2, -.6)), torso=(-3, 34, -3), **ar(.03), parpadoD=.10, parpadoI=.10, boca=7, grune=(.4, .4)); s = con(g, torso=(0, 28, 0), boca=2)
    return hechizo('Lanza_de_hielo', 1.12, [(.20, a), (.46, b), (.57, b2), (.62, g), (.80, s)], 'Hielo', .60, 'arco', suma=tiembla(.40, .58, .5))
def nova_helada():
    """Un salto corto y clava la contera: el hielo sale de ahí en redondo."""
    q = lambda y: baston(V(-.330, y, .400), (-.02, 1, .03), (0, 0, 1), u2=-.10, ug=.10, uq=-TA, d=(.45, .05, .9), d2=(-.45, .05, .9), polo=(1.0, -.4, -.45), polo2=(1.0, -.4, -.45)); a = GU(raiz=(0, .130, 0), cadera=(0, .020, 0), giro=(-4, 0, 0), torso=(-8, 0, 0), cabeza=(4, 0, 0), pieD=pie(.100, .060, .080, 0, 22, 34), pieI=pie(-.100, .020, -.100, 0, -22, 44), **q(.330), grune=(.5, .5)); g = GU(raiz=(0, 0, 0), cadera=(0, -.280, -.020), giro=(12, 0, 0), torso=(16, 0, 0), cabeza=(0, 0, 0), pieD=PD(.140, .130, 0, 30), pieI=PI_(-.130, -.110, t=10, a=-32), **q(.010), **IRA, boca=22, tela=(.6, 80), colaF=(.7, 0, 0, 0)); g2 = con(g, cadera=(0, -.255, -.020), boca=10)
    return hechizo('Nova_helada', .95, [(.115, a), (.20, g), (.52, g2), (.70, GU(cadera=(0, -.150, 0), **B_((-.480, 1.030, .420), (-.08, .97, .20))))], 'Hielo', .20, 'pies', t0=.0, r=1.15, vueltas=1, fx=lambda t, W, pos: polvo(t, .19, V(-.33, .05, .40), 4, .7, .4, base=0, abre=.5))
def fragmentos_de_hielo():
    """Un revés abierto: la mano barre de un hombro al otro y las esquirlas salen en abanico."""
    a = GU(cadera=(-.030, -.140, -.040), giro=(4, 24, 0), torso=(8, 30, 0), cabeza=(3, -4, 0), manoD=D_((-.160, 1.180, .480), (-.80, .20, .50), (-.5, -.2, -.8), .20, polo=(1.0, -.1, -.2)), **ATRAS(), grune=(.4, .5)); m_ = GU(cadera=(0, -.165, .050), giro=(6, -4, 0), torso=(8, -2, 0), cabeza=(3, 0, 0), pieD=PD(.050, .300), pieI=PI_(t=24, a=-36), manoD=D_((.200, 1.190, .900), (.05, .20, .98), (.55, -.10, .85), 0, polo=(1.0, -.2, -.3)), **ATRAS(), **IRA, boca=16); g = con(m_, giro=(5, -26, 0), torso=(5, -28, 2), manoD=D_((.840, 1.180, .420), (.88, .16, .45), (.30, -.3, -.9), 0, polo=(1.0, -.2, -.5)), boca=10)
    return hechizo('Fragmentos_de_hielo', .82, [(.115, a), (.20, m_), (.29, g), (.46, con(g, boca=3))], 'Hielo', .20, 'D', t0=.0, r=.80, vueltas=1, palma='D')
def prision_de_hielo():
    """Estira la mano, va cerrando los dedos de a poco y, cuando cierra el puño, el otro ya no se mueve."""
    A = lambda ci, y=0.0, z=0.0: D_((.330, 1.300 + y, .830 + z), (.05, .82, .56), (-.05, -.50, .86), ci, polo=(1.0, -.4, -.2), pu=ci); a = GU(cadera=(0, -.130, .020), giro=(4, -26, 0), torso=(6, -14, 0), cabeza=(4, 0, -5), manoD=A(0), **B_((-.520, 1.040, .360), (-.12, .97, .18)), parpadoD=.44, parpadoI=.44, cenoD=9, cenoI=9, sonrie=(.3, .1), grune=(0, 0)); b = con(a, manoD=A(.45, .01, -.02), torso=(4, -15, 0), parpadoD=.52, parpadoI=.52); c = con(a, manoD=A(.62, .02, -.04), torso=(2, -16, 0), grune=(.5, .5))
    g = con(a, cadera=(.010, -.180, -.010), torso=(9, -6, 0), cabeza=(6, 0, 0), manoD=puño('D', alc('D', (.340, 1.120, .680)), (-.55, .75, .30), (-.25, -.20, .95), polo=(1.0, -.5, -.3)), **IRA, boca=14); s = con(g, cadera=(.010, -.165, -.010), boca=4)
    return hechizo('Prision_de_hielo', 1.50, [(.24, a), (.62, b), (.90, c), (1.0, g), (1.24, s)], 'Hielo', 1.0, 'blanco', suma=tiembla(.55, .96, .8), palma='D', lej=.17, vueltas=3)
def ventisca():
    """Revuelve el cielo con el bastón, cada vez más rápido, y lo baja apuntando."""
    def rev(g, y=0.0, r=.34): return con(P0(), cadera=(.030*math.cos(g), -.060, .030*math.sin(g)), giro=(-2, 4*math.sin(g), 0), torso=(-9, 8*math.sin(g), 5*math.cos(g)), cabeza=(-13, 0, 0), pieD=PD(.110, .130, 0, 26), pieI=PI_(-.110, -.120, t=0, a=-28), manoD=D_((.640, 1.200, .420), (.50, .20, .84), (0, -.95, .3), .05), **B_((-.500 + .05*math.cos(g), 1.690 + y, .240 + .06*math.sin(g)), (r*math.cos(g), .94, r*math.sin(g)), ug=-.16, polo=(1.0, 0, -.3)), parpadoD=.16, parpadoI=.16, grune=(.3, .3), boca=4, colaF=(.5, 0, 0, 0))
    a = GU(cadera=(0, -.170, 0), torso=(12, 0, 0), **B_((-.500, 1.080, .440), (-.10, .97, .20))); K = [(.20, a)]; g0, t = 0.0, .42
    for i in range(13): K.append((t, rev(-g0, .01*i/2, .28 + .012*i))); g0 += TAU/4.5; t += .095 if i > 6 else .115 - .002*i
    K = [k for k in K if k[0] < 1.40]; g = GU(cadera=(.010, -.190, .080), giro=(8, -6, 0), torso=(12, -4, 0), cabeza=(2, 0, 0), pieD=PD(.050, .340, 0, 10), pieI=PI_(t=42, a=-32), manoD=D_((.560, 1.180, .560), (.35, .35, .87), (0, -.8, .5), 0), **B_((-.300, 1.180, .800), (.05, .16, .98), ug=-.36, frente=(0, 1, 0), d=(.55, -.35, .5)), **IRA, boca=26); s = con(g, cadera=(.010, -.180, .070), boca=14)
    return hechizo('Ventisca', 2.35, K + [(1.50, g), (2.00, s)], 'Hielo', 1.50, 'cielo', suma=junto(tiembla(1.52, 2.0, 1.0), lambda p, t: p['viento'].__iadd__(.7*tramo(t, .5, 1.95, .3, .2))), r=1.10, vueltas=5)

# ------------------------------------------------------------------------------ electricidad
def chispa():
    """Un chasquido de dedos y ya está."""
    a = GU(cadera=(0, -.110, -.010), torso=(5, -4, 0), cabeza=(4, 0, -4), manoD=D_((.420, 1.340, .600), (.05, .92, .38), (-.55, -.1, .83), .62, pu=.9), **ATRAS(), parpadoD=.40, parpadoI=.16, sonrie=(.8, .3), grune=(0, 0)); g = con(a, cadera=(.005, -.135, .050), torso=(8, -10, 0), manoD=D_((.380, 1.370, .800), (.02, .60, .80), (-.35, -.65, .67), .10, pu=.2), parpadoD=.10, parpadoI=.10, sonrie=(1, .5), boca=6); s = con(g, manoD=D_((.420, 1.390, .720), (.05, .85, .52), (-.35, -.45, .82), .05), boca=2)
    return hechizo('Chispa', .66, [(.13, a), (.175, con(a, manoD=D_((.420, 1.350, .610), (.05, .90, .42), (-.55, -.1, .83), .80, pu=1.0))), (.20, g), (.36, s)], 'Rayo', .20, 'D', t0=.0, r=.66, llama=1.5, vueltas=1)
T_TEL = .80
def teletransporte():
    """Se envuelve en las mangas, desaparece encogido y del otro lado se abre de golpe."""
    a = GU(cadera=(0, -.250, 0), giro=(12, 0, 0), torso=(22, 0, 0), cabeza=(20, 0, 0), pieD=PD(.080, .060, 0, 16), pieI=PI_(-.080, -.060, t=0, a=-20), manoD=puño('D', (-.140, 1.140, .420), (.55, .75, .30), (-.85, .3, .4), 'T', polo=(1.0, -.5, .1)), **B_((-.180, 1.150, .520), (.18, .95, .06), w='T', polo=(1.0, -.6, 0)), parpadoD=1, parpadoI=1, tela=(.3, 60)); g = con(P0(), cadera=(0, -.090, .020), giro=(-3, 0, 0), torso=(-13, 0, 0), cabeza=(-10, 0, 0), pieD=PD(.130, .120, 0, 28), pieI=PI_(-.130, -.110, t=0, a=-30), manoD=D_((.900, 1.420, .200), (.90, .35, .25), (0, -.1, 1), 0, polo=(1.0, -.2, -.4)), **B_((-.860, 1.320, .160), (-.34, .93, .08), polo=(1.0, -.2, -.4)), boca=14, sonrie=(1, .8), parpadoD=0, parpadoI=0, colaF=(.8, 0, 0, 0), tela=(.7, 80))
    return hechizo('Teletransporte', T_TEL, [(.12, a), (.26, con(a, cadera=(0, -.290, 0))), (.40, g), (.56, con(g, torso=(-9, 0, 0), boca=6))], 'Rayo', .20, 'cuerpo', t0=.0, t1=.60, r=.80, vueltas=2)
def descarga():
    """El cubo sale de los aros, engorda entre las dos manos y sale empujado. El culatazo lo echa atrás."""
    a = GU(cadera=(-.020, -.160, -.090), giro=(4, -30, 0), torso=(7, -14, 0), cabeza=(4, 2, 0), pieD=PD(.050, .190), pieI=PI_(z=-.250, t=0, a=-46), **D2((-.330, 1.030, .420), (.16, .48, .86), ug=-.10, u2=-.46), grune=(.6, .6), parpadoD=.36, parpadoI=.36, cubo=(.22, 1.35)); a2 = con(a, cadera=(-.020, -.185, -.110), cubo=(.32, 1.8)); g = GU(cadera=(.010, -.190, .130), giro=(9, 0, 0), torso=(12, 2, 0), cabeza=(3, 0, 0), pieD=PD(.050, .390, 0, 10), pieI=PI_(z=-.230, t=46, a=-30), **D2((-.170, 1.120, .800), (.05, .20, .98), ug=-.10, u2=-.46), **IRA, boca=26, cubo=(.05, .3)); s = con(g, cadera=(0, -.150, .010), giro=(0, -6, 0), torso=(-6, 0, 0), cabeza=(-4, 0, 0), pieD=PD(.050, .360, 0, 10), **D2((-.190, 1.260, .620), (.02, .52, .85), ug=-.10, u2=-.46), boca=12, cubo=(0, .7))
    return hechizo('Descarga', 1.20, [(.22, a), (.50, a2), (.60, g), (.72, s), (.92, con(s, torso=(4, 0, 0), cubo=(0, 1)))], 'Rayo', .60, 'cubo', suma=tiembla(.2, .55, 1.2, 21), vueltas=4)
def campo_estatico():
    """Llama a la tormenta con el bastón en alto, la recibe con la mano y la descarga en el suelo."""
    a = con(P0(), cadera=(-.020, -.050, 0), giro=(-3, -8, 0), torso=(-11, -4, 0), cabeza=(-20, 0, 0), pieD=PD(.100, .150, 0, 24), pieI=PI_(-.100, -.120, t=0, a=-28), manoD=D_((.560, 1.080, .460), (.4, .1, .9), (0, 1, 0), .15), **B_((-.560, 1.760, .200), (-.08, .99, .10), ug=-.20, polo=(1.0, 0, -.35)), parpadoD=.05, parpadoI=.05, boca=10, grune=(.5, .5), colaF=(.8, 0, 0, 0)); b = con(a, manoD=D_((.560, 1.860, .220), (.05, .98, -.10), (0, .15, 1), .15, polo=(1.0, -.1, -.3)), torso=(-14, 4, 0), boca=16, eriza=.9)
    g = GU(cadera=(.020, -.300, .040), giro=(18, 0, 0), torso=(28, 4, 0), cabeza=(-8, 0, 0), pieD=PD(.120, .230, 0, 24), pieI=PI_(-.110, -.170, t=30, a=-32), manoD=D_((.300, .600, .700), (.05, -.35, .93), (0, -1, -.1), 0, polo=(1.0, -.2, -.3)), **B_((-.600, 1.060, .160), (-.34, .90, -.06), polo=(1.0, -.3, -.5)), **IRA, boca=26, eriza=1.0); s = con(g, cadera=(.020, -.270, .030), boca=10)
    return hechizo('Campo_estatico', 1.75, [(.26, a), (.60, b), (.88, con(b, torso=(-16, 4, 0))), (1.0, g), (1.32, s)], 'Rayo', 1.0, 'cielo', suma=tiembla(.55, .92, 1.6, 23), palma='D', vueltas=4, r=1.05, fx=lambda t, W, pos: polvo(t, .985, V(.28, .05, .62), 4, .7, .4, base=0, abre=.5))
T_TOR = 2.35
def LOTO(y=.34, **k):
    """Flota sentado con las piernas cruzadas; el bastón se sostiene solo a su lado."""
    return con(P0(), **{**dict(raiz=(0, y, 0), cadera=(0, -.500, 0), giro=(-2, 0, 0), torso=(2, 0, 0), cabeza=(2, 0, 0), pieD=pie(-.300, .115, .345, 0, -62, 6, 0, 0), pieI=pie(.300, .060, .330, 0, 62, 6, 0, 0), manoD=palma('D', alc('D', (.560, .900, .400)), (.30, .20, .93), (0, 1, -.1), .20, 'T', polo=(1.0, -.6, -.4)), manoI=palma('I', alc('I', (-.560, .900, .400)), (-.30, .20, .93), (0, 1, -.1), .20, 'T', polo=(1.0, -.6, -.4)), basL=(1, -.900, 1.080, .080, -.03, 1, .02, 0, 0, 1), dosm=(0, .15, 0, 0, 1), desliza=0, rueda=0, colaF=(.8, 0, 0, 0), tela=(.2, 88), sonrie=(.4, .2)), **k})
def tormenta_electrica():
    """Se sienta en el aire, cierra los ojos y junta la tormenta entre las manos. Cuando los abre, cae."""
    s0 = GU(cadera=(0, -.200, 0), giro=(8, 0, 0), torso=(12, 0, 0), manoD=D_((.420, .980, .520), (-.2, .1, .97), (0, 1, 0), .2), **B_((-.640, 1.060, .200), (-.10, .99, .04))); a = LOTO(.30, parpadoD=1, parpadoI=1); b = LOTO(.40, parpadoD=1, parpadoI=1, manoD=palma('D', alc('D', (.250, 1.090, .500)), (-.72, .20, .66), (0, .2, -1), .30, 'T', polo=(1.0, -.7, -.2)), manoI=palma('I', alc('I', (-.250, 1.090, .500)), (.72, .20, .66), (0, .2, -1), .30, 'T', polo=(1.0, -.7, -.2)), eriza=.8, cabeza=(6, 0, 0)); g = LOTO(.52, manoD=palma('D', alc('D', (.760, 1.760, .160)), (.50, .85, .15), (-.1, .1, 1), 0, 'T', polo=(1.0, -.2, -.3)), manoI=palma('I', alc('I', (-.760, 1.760, .160)), (-.50, .85, .15), (.1, .1, 1), 0, 'T', polo=(1.0, -.2, -.3)), torso=(-13, 0, 0), cabeza=(-12, 0, 0), parpadoD=-.12, parpadoI=-.12, **{k: v for k, v in IRA.items() if k[:4] != 'parp'}, boca=30, eriza=1.0, pupila=0); h = con(g, raiz=(0, .46, 0), torso=(-9, 0, 0), boca=12)
    z = GU(cadera=(0, -.230, .010), giro=(10, 0, 0), torso=(14, 0, 0), pieD=PD(.080, .160, 0, 18), pieI=PI_(-.080, -.150, t=6, a=-30), **B_((-.620, 1.060, .220), (-.12, .98, .08)))
    def suma(p, t): k = tramo(t, .45, 1.95, .2, .12); mas(p, raiz=(0, .022*k*math.sin(TAU*t*1.1), 0)); p['basL'][2] += .03*k*math.sin(TAU*t*1.1 + 1); tiembla(1.05, 1.46, 1.3, 22)(p, t)
    return hechizo('Tormenta_electrica', T_TOR, [(.14, s0), (.42, a), (.95, b), (1.40, con(b, raiz=(0, .44, 0))), (1.50, g), (1.80, h), (2.06, z)], 'Rayo', 1.50, 'cielo', suma=suma, r=1.15, vueltas=5)

# ------------------------------------------------------------------------------ cuando le pegan
T_IMP, T_IMF = .42, .72
def _impacto(): g = GU(cadera=(0, -.130, -.090), giro=(-6, -18, 0), torso=(-14, 8, 6), cabeza=(-15, 16, 12), parpadoD=.80, parpadoI=.60, cenoD=6, cenoI=6, grune=(1, .5), boca=12, orejaD=(-22, 14, 0), orejaI=(-22, 14, 0), pieI=pie(-.090, 0, -.270, 8, -40), llama=.5); return claves([(0, G0()), (.055, g), (.13, con(g, cabeza=(-9, 12, 8), torso=(-9, 6, 4))), (T_IMP, G0())])
def _impacto_fuerte():
    """De los que duelen: se dobla entero, el cubo se le sale de los aros y sacude la cabeza."""
    g = GU(cadera=(0, -.190, -.150), giro=(10, -14, 0), torso=(24, 6, 0), cabeza=(-6, 10, 10), parpadoD=-.08, parpadoI=.05, cenoD=-8, cenoI=-8, cejaD=.2, cejaI=.2, grune=(.6, .6), boca=26, lengua=(.5, .2), orejaD=(-26, 16, 0), orejaI=(-26, 16, 0), pieD=pie(.050, .040, .160, 0, 10), pieI=pie(-.090, 0, -.300, 10, -40), manoD=D_((.260, 1.000, .480), (-.75, .35, .55), (0, 0, -1), .2), **B_((-.540, 1.010, .260), (-.40, .85, .34)), cubo=(.34, .8), llama=.2, eriza=.6); b = GU(cadera=(0, -.130, -.110), torso=(2, -6, 0), cabeza=(8, 0, 0), parpadoD=1, parpadoI=1, grune=(1, 1), pieD=PD(.050, .170, 0, 10), pieI=pie(-.090, 0, -.300, 6, -40), cubo=(.10, .9))
    def suma(p, t): k = tramo(t, .30, .58, .05, .08); p['cabeza'][1] += 20*k*math.sin(TAU*(t - .30)*7.2); p['cabeza'][2] += 6*k*math.sin(TAU*(t - .30)*7.2 + 1)
    return claves([(0, G0()), (.075, g), (.17, con(g, torso=(20, 4, 0), cadera=(0, -.18, -.17))), (.32, b), (.56, b), (T_IMF, G0())], suma=suma)
T_ATU = 1.60
def p_aturdido(t):
    """Mareado: colgado del bastón, los ojos dando vueltas y las estrellas encima."""
    T = T_ATU; a = TAU*t/T; s, c = math.sin(a), math.cos(a); p = GU(cadera=(0, -.120, 0), giro=(4, -10, 0), torso=(12, 0, 0), cabeza=(10, 0, 0), parpadoD=.44, parpadoI=.20, cenoD=-6, cenoI=-12, grune=(0, 0), sonrie=(-.3, .3), boca=11, lengua=(.9, .6), orejaD=(8, 30, 0), orejaI=(6, 20, 0), pieD=pie(.090, 0, .100, 0, 20), pieI=pie(-.090, 0, -.090, 0, -24), manoD=D_((.560, .860, .220), (.1, -.9, .4), (-1, 0, 0), .3), **plantado(.02 + .03*s, 0, 0, ug=.02), colaF=(0, .7, 0, 0), cola=(0, 0, 0), llama=.35, cubo=(0, .9))
    mas(p, cadera=(.055*s, .012*c, .020*c), giro=(2*c, 6*s, 4*s), torso=(3*c, 5*s, -7*math.sin(a - .4)), cabeza=(6*math.cos(a - .6), 10*math.sin(a - .5), 11*math.sin(a - .7)), mirada=(11*math.cos(2*a), 8*math.sin(2*a)), manoD=mm(.05*math.sin(a - .8), 0, .04*c)); return p
def fx_aturdido(t, W, pos): c = en_cab(W, pos, 0, .56, -.02); return {f'Estrella{i}': (c + V(.44*math.cos(g), .045*math.sin(3*g), .44*math.sin(g)), ry(-g*2) @ rx(.2), .95 + .15*math.sin(2*g)) for i in range(5) for g in (TAU*(t/T_ATU + i/5),)}
T_CAE, T_CAI, T_LEV = 1.05, 3.2, 1.10
EN_PISO = (1, -.920, .075, .000, .22, .02, .97, 0, 1, 0)
def _TUMBADO(**k): return con(**{**dict(raiz=(0, 0, 0), raiz_g=(0, 0, 0), cadera=(0, -.600, -.050), giro=(-84, 0, 0), torso=(-2, 0, 4), cabeza=(-68, 16, 0), parpadoD=1, parpadoI=1, sonrie=(-.4, .2), boca=14, lengua=(1.0, 1.0), pieD=pie(.150, .040, .560, 0, 34, -78), pieI=pie(-.130, .020, .600, 0, -30, -84), manoD=palma('D', (.820, .080, -.420), (.92, 0, -.35), (0, 1, 0), .30, polo=(.6, 1, 0)), manoI=palma('I', (-.740, .080, -.600), (-.80, 0, -.60), (0, 1, 0), .35, polo=(.6, 1, 0)), basL=EN_PISO, orejaD=(0, 26, 0), orejaI=(0, 26, 0), colaF=(0, 0, 1, 0), tela=(.2, 88), llama=.002, cubo=(0, .85), sello=.002), **k})
def _cae():
    """Le fallan las piernas, el bastón se le va de la mano y cae de espaldas. El cubo se apaga."""
    a = GU(cadera=(0, -.190, -.110), giro=(-10, -10, 0), torso=(-20, 6, 8), cabeza=(-22, 12, 14), parpadoD=-.05, parpadoI=-.05, cenoD=-10, cenoI=-10, cejaD=.2, cejaI=.2, boca=24, grune=(.4, .4), manoD=D_((.780, 1.360, .180), (.7, .6, .3), (0, 0, 1), .1), **B_((-.640, 1.200, .240), (-.40, .88, .20)), llama=.5, sello=.5); b = con(_TUMBADO(), cadera=(0, -.380, -.160), giro=(-44, 0, 6), torso=(8, 0, 4), cabeza=(-14, 6, 6), parpadoD=.30, parpadoI=.30, cenoD=-14, cenoI=-14, boca=18, lengua=(.2, 0), pieD=pie(.110, 0, .380, 0, 26, -20), pieI=pie(-.110, 0, .300, 0, -26, -10), manoD=palma('D', (.840, .760, .200), (.9, .2, .3), (0, -1, 0), .1), manoI=palma('I', (-.840, .740, .060), (-.9, .2, .3), (0, -1, 0), .2), basL=(1, -.980, .700, .200, -.30, .72, .62, 0, 1, 0), llama=.3); d = _TUMBADO(); r = con(d, cadera=(0, -.555, -.050), giro=(-78, 0, 0), cabeza=(-52, 16, 0), pieD=pie(.150, .140, .540, 0, 34, -60), pieI=pie(-.130, .110, .580, 0, -30, -66), basL=(1, -.920, .150, .000, .22, .07, .97, 0, 1, 0))
    return claves([(0, G0()), (.10, a), (.26, con(a, cadera=(.04, -.300, -.120), torso=(-14, 0, -4), cabeza=(-6, -6, -8), boca=12)), (.42, b), (.58, con(d, cabeza=(-74, 16, 0))), (.70, r), (.84, d), (T_CAE, d)])
def fx_cae(t, W, pos): return junta(polvo(t, .56, V(.30, .05, -.60), 4, .9, .5, base=0, abre=.6), polvo(t, .56, V(-.70, .05, .30), 4, .9, .5, base=4, abre=.6))
def p_caido(t): T = T_CAI; b = aire(t, T/2); p = _TUMBADO(); mas(p, respira=1.6*b, torso=(-1.2*b, 0, 0), cola=(0, 3*seno(t, T), 14*campana(t, 1.9, .3))); return p
def fx_caido(t, W, pos): c = en_cab(W, pos, 0, .10, .40) + V(0, .34, .10); return {f'Estrella{i}': (c + V(.30*math.cos(g), .035*math.sin(3*g), .30*math.sin(g)), ry(-g*2), .80 + .12*math.sin(2*g)) for i in range(4) for g in (TAU*(t/T_CAI + i/4),)}
def _levanta():
    """Se sienta, estira la mano y el bastón vuelve volando solo. Se apoya en él y el cubo prende de nuevo."""
    d = _TUMBADO(); a = con(d, cadera=(0, -.540, -.060), giro=(-30, 0, 0), torso=(22, 0, 0), cabeza=(8, 0, 0), parpadoD=.60, parpadoI=.50, boca=4, lengua=(0, 0), sonrie=(-.3, -.3), manoD=palma('D', (.560, .120, -.300), (.6, 0, .6), (0, -1, 0), .1), manoI=palma('I', (-.640, .800, .300), (-.4, .5, .75), (.5, 0, .85), .1, polo=(1.0, -.3, -.3)), pieD=pie(.110, 0, .420, 0, 26, -30), pieI=pie(-.110, 0, .180, 0, -26), basL=(1, -.900, .420, .200, -.10, .60, .75, 0, 1, 0), llama=.3)
    q = dict(plantado(-.030, .050, 0, ug=-.24)); b = con(P0(), cadera=(0, -.340, 0), giro=(18, 0, 0), torso=(20, 0, 0), cabeza=(4, 0, 0), manoD=palma('D', alc('D', (.300, .700, .420)), (-.2, -.5, .8), (0, -1, 0), .2), parpadoD=1, parpadoI=1, pieD=pie(.090, 0, .220, 0, 24), pieI=pie(-.090, 0, -.060, 0, -24), **q, basL=(0, *PLANTADO['Q'][:1], 1.05, .33, -.09, 1, .015, 0, 0, 1), llama=.8); c = con(P0(), cadera=(0, -.040, 0), torso=(-3, 0, 0), parpadoD=1, parpadoI=1, llama=1.4)
    def suma(p, t): k = tramo(t, .56, .90, .07, .10); p['cabeza'][1] += 22*k*math.sin(TAU*(t - .56)*6.2); p['cabeza'][2] += 7*k*math.sin(TAU*(t - .56)*6.2 + 1)
    return claves([(0, d), (.24, a), (.44, b), (.66, c), (.90, con(P0(), cabeza=(-3, 0, 0))), (T_LEV, P0())], suma=suma)
T_HER = 2.2
def p_herido(t):
    """Con poca vida: encorvado, las dos manos en el bastón, la tinta casi apagada."""
    T = T_HER; b = aire(t, T/2); s = seno(t, T); Q = V(el(-.340, -.400), 0, .490); p = con(cadera=(.010, -.150, -.020), giro=(10, 4, 0), torso=(19, -4, 3), cabeza=(8, 0, 5), parpadoD=.42, parpadoI=.34, cenoD=-9, cenoI=-7, sonrie=(-.6, -.5), boca=9, lengua=(.35, .25), orejaD=(12, 26, 0), orejaI=(12, 26, 0), pieD=pie(.080, 0, .070, 0, 24), pieI=pie(-.080, 0, -.120, 0, -24), **baston(Q, (.05, 1, .03), (0, 0, 1), u2=-.16, ug=.06, uq=-TA, d=(.45, .05, .9), d2=(-.45, .05, .9), polo=(1.0, -.6, -.4), polo2=(1.0, -.6, -.4)), colaF=(0, .85, 0, 0), llama=.45, sello=.45, cubo=(0, .92))
    mas(p, cadera=(0, -.022*b, 0), torso=(-5.5*b, 0, .8*s), cabeza=(-4*b, 1.5*s, 1.2*s), boca=5*b, respira=2.6*b, cola=(0, 4*s, 0), parpadoD=.6*parpadeo(t, 1.7), parpadoI=.6*parpadeo(t, 1.7), llama=.25*max(0, math.sin(TAU*t/T*5))*max(0, math.sin(TAU*t/T*3))); return p
T_VIC = 2.0
def _victoria():
    """Subió de nivel: el bastón al cielo, los aros a toda velocidad y las tres tintas encendidas a la vez."""
    a = con(P0(), cadera=(0, -.200, 0), giro=(10, 0, 0), torso=(16, 0, 0), cabeza=(6, 0, 0), **B_((-.480, 1.020, .420), (-.10, .97, .22)), manoD=D_((.420, .960, .480), (-.2, .3, .9), (0, 1, 0), .3), sonrie=(1, 1), parpadoD=.5, parpadoI=.5); g = con(P0(), raiz=(0, .110, 0), cadera=(0, .040, 0), giro=(-4, 0, 0), torso=(-11, 0, 0), cabeza=(-18, 0, 0), boca=32, sonrie=(1, 1), feliz=1.0, **B_((-.560, 1.780, .180), (-.14, .98, .08), ug=-.20, polo=(1.0, 0, -.35)), manoD=D_((.660, 1.720, .200), (.35, .90, .20), (0, 0, 1), 0, polo=(1.0, -.2, -.3)), pieD=pie(.090, .080, .060, 0, 24, 30), pieI=pie(-.090, .040, -.060, 0, -24, 40), colaF=(1, 0, 0, 0), cubo=(.24, 1.4), llama=2.0); h = con(g, raiz=(0, 0, 0), cadera=(0, -.080, 0), pieD=pie(.100, 0, .070, 0, 24), pieI=pie(-.100, 0, -.060, 0, -24), cabeza=(-14, 0, 6), boca=20); k_ = con(h, cadera=(0, -.030, 0), cabeza=(-14, 0, -6))
    def suma(p, t): k = tramo(t, .25, 1.55, .15, .3); p['gira'][0] += 5*ps(t, .20, 1.70); w = [max(0, math.sin(TAU*(t*1.4 + i/3))) for i in range(3)]; p['tinta'] += np.array(w)*k*1.1; p['sello'][0] += .4*k; q = p['manoD']; R = rz(-math.radians(12*math.sin(TAU*t*2.2)*k)); q[3:6], q[6:9] = R @ q[3:6], R @ q[6:9]
    return claves([(0, P0()), (.20, a), (.38, g), (.58, h), (.76, k_), (.92, h), (1.10, k_), (1.30, h), (1.62, con(P0(), sonrie=(1, .8), cabeza=(-6, 0, 4))), (T_VIC, P0())], suma=suma)
def fx_victoria(t, W, pos):
    d = {}; az = random.Random(9)
    for i in range(6):
        g, r = TAU*i/6 + .3, az.uniform(.75, 1.05); u = (t - .40 - .03*i)/1.05
        if 0 < u < 1: q = 1 - (1 - min(1, u*2.2))**2; d[f'Estrella{i}'] = (V(math.cos(g)*r*q, 1.55 + .75*q + .35*math.sin(g) - .55*u*u, math.sin(g)*r*q), ry(3*u + g), 1.5*nace(u, .12, .35))
    return d

HECHIZOS = (bola_de_fuego, muro_de_llamas, dardo_de_fuego, columna_de_fuego, meteoro, lanza_de_hielo, nova_helada, fragmentos_de_hielo, prision_de_hielo, ventisca, chispa, teletransporte, descarga, campo_estatico, tormenta_electrica)
for _n in ('Ataque1', 'Ataque2', 'Ataque3'): SALE[_n] = (.32, 'cubo', 'Fuego')
def clips():
    GG, KK, II = ('G', 'G'), ('K', 'K'), ('I', 'I')
    return [('Ataque1', TG, _ataque1(), None, 60, GG), ('Ataque2', TG, _ataque2(), None, 60, GG), ('Ataque3', TG, _ataque3(), fx_ataque3, 60, GG), ('Zarpazo1', TG, _zarpazos('ID'), None, 60, KK), ('Zarpazo2', TG, _zarpazos('DI'), None, 60, KK)] + [f() for f in HECHIZOS] + [
            ('Impacto', T_IMP, _impacto(), None, 60, GG), ('Impacto_fuerte', T_IMF, _impacto_fuerte(), None, 60, GG), ('Aturdido_loop', T_ATU, p_aturdido, fx_aturdido, 30, '-'), ('Cae', T_CAE, _cae(), fx_cae, 60, ('G', '-')), ('Caido_loop', T_CAI, p_caido, fx_caido, 30, '-'), ('Levanta', T_LEV, _levanta(), None, 30, ('-', 'I')), ('Herido_loop', T_HER, p_herido, None, 30, '-'), ('Victoria', T_VIC, _victoria(), fx_victoria, 30, II)]
