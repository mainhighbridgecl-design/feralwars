"""El Angora clérigo, peleando: la seguidilla de bastón (el tercero, con vuelta entera), los zarpazos cuando no lo lleva y un gesto propio para cada una de sus quince habilidades.

Los segundos salen del juego: el golpe normal suelta la luz a los 0,32 s; las habilidades con casteo, justo al terminarlo (0,80 la luz curativa; 1,50 la oración); las demás, a los 0,20.
SALE dice cuándo y de dónde sale cada una: lo leen los efectos, los sonidos y la película. Salen de Guardia y vuelven a Guardia.
Las alas cuentan la habilidad: se abren para dar, abrazan para proteger y baten hacia abajo para castigar.
"""
import angora2_clips as K
from angora2_clips import *
import esfinge_pelea as P
from esfinge_pelea import D_, B_, D2, PD, PI_, junto, tiembla, alc, fijo, TG
import esfinge_clips as C
SALE = {}                                                                                                               # clip: (segundo, de dónde)
CREE = dict(sonrie=(.8, .8), cejaD=.14, cejaI=.14, cenoD=-6, cenoI=-6, grune=(0, 0))                                     # la cara de quien da
FIRME = dict(sonrie=(0, 0), cejaD=0, cejaI=0, cenoD=11, cenoI=11, grune=(.0, .0), parpadoD=.18, parpadoI=.18, pupila=.45)  # la de quien castiga: seria, sin rabia
CIERRA = dict(parpadoD=1, parpadoI=1)

# ------------------------------------------------------------------------------ la magia que se le ve encima
def junta_luz(t0, ts, t1, llama=2.1, vueltas=1):
    """La luz del bastón crece mientras junta, late y se apaga después de soltarla."""
    def suma(p, t):
        k = suave(min(1, max(0, (t - t0)/max(.05, ts - t0))))*(1 - suave(min(1, max(0, (t - ts - .10)/max(.1, t1 - ts - .10))))); g = campana(t, ts, .09); p['llama'][0] += (llama - 1.25)*k + .5*g; p['gira'][0] += vueltas*ps(t, t0, ts + .12)
    return suma
def sellos(t, t0, ts, t1, W, pos, palma=None, r=.92, lej=.13, pp=1.0, en=None):
    """El sello de tulipanes del suelo crece mientras junta, se abre al soltar y se cierra. El de la palma, igual, mirando hacia donde sale."""
    d = {}; u = suave(min(1, max(0, (t - t0)/.24))); f = suave(min(1, max(0, (t - ts - .10)/max(.10, t1 - ts - .10)))); k = u*(1 + .16*campana(t, ts, .10))*(1 - f)
    if k > .01: c = (pos['PieD'] + pos['PieI'])*.5*V(1, 0, 1) if en is None else V(*en); c = fijo('sello', t, t0 + .12, c); d['SelloA'] = (c + V(0, .022, 0), ry(.7*t + 1.9*ps(t, ts - .06, ts + .30)), r*(.35 + .65*u)*max(0, k))
    if palma:
        n = palma_n(W, palma); c = palma_c(W, pos, palma, lej); k2 = suave(min(1, max(0, (t - t0 - .04)/.18)))*(1 - suave(min(1, max(0, (t - ts - .02)/.18))))*(1 + .5*campana(t, ts, .06))
        if k2 > .01: d['SelloM'] = (c, lleva(Z_, n) @ rz(2.4*t), pp*k2)
    return d
def plumas(t, t0, c, n=4, base=0, alto=.8, abre=.5, dura=.9, e=1.0, cae=.9, sem=3):
    """Unas plumitas que saltan de c y bajan meciéndose."""
    d = {}; az = random.Random(sem + base)
    for i in range(n):
        g, r, q = TAU*(i + az.random()*.6)/n, abre*az.uniform(.6, 1.1), az.uniform(.8, 1.15); u = (t - t0 - .02*i)/(dura*q); s_ = 1 - (1 - min(1, max(0, u)*2.4))**2
        if 0 < u < 1: x = np.asarray(c, float) + V(math.cos(g)*r*s_, alto*q*s_ - cae*max(0, u - .28)**1.4 + .03*math.sin(9*u + i), math.sin(g)*r*s_) + V(.08*math.sin(8*u + i)*u, 0, 0); x[1] = max(.05, x[1]); d[f'Plumita{(base + i) % 8}'] = (x, ry(g + 2*u) @ rz(1.2 + 1.3*math.sin(7*u + i)) @ rx(.5), e*nace(u, .10, .35))
    return d
def milagro(n, T, K_, ts, de, t0=.03, t1=None, palma=None, r=.92, suma=None, fx=None, llama=2.1, vueltas=1, lej=.13, pp=1.0, fps=60, en=None):
    """Arma una habilidad: K_, las posturas; ts, cuándo la suelta; de, de dónde sale."""
    SALE[n] = (ts, de); t1 = T - .22 if t1 is None else t1; f = claves([(0, G0())] + K_ + [(T, G0())], suma=junto(*([junta_luz(t0, ts, t1, llama, vueltas)] + ([suma] if suma else []))))
    def g(t, W, pos): d = sellos(t, t0, ts, t1, W, pos, palma, r, lej, pp, en); return junta(d, fx(t, W, pos)) if fx else d
    return (n, T, f, g, fps, ('G', 'G'))
def aletea(t0, t1, hz=5.0, a=14, al=14):
    def suma(p, t): k = tramo(t, t0, t1, .08, .10); w = math.sin(TAU*(t - t0)*hz); p['alita'][1] += a*k*w; p['alas'][1] += al*k*w
    return suma

# ------------------------------------------------------------------------------ la seguidilla
def _ataque1():
    """El campanazo: la luz pasa por encima del hombro, y las alas de un lado acompañan."""
    a = GU(cadera=(-.040, -.110, -.070), giro=(-2, -34, 0), torso=(-6, -12, 5), cabeza=(2, 4, -4), pieD=PD(.045, .250), pieI=PI_(t=0, a=-46), manoD=D_((.330, 1.250, .600)), **B_((-.560, 1.390, .100), (-.30, .72, -.62), ug=-.16, d=(.30, .35, .80), polo=(1.0, .10, -.5)), alas=(.25, 10, -10), alita=(26, 26), cenoD=8, cenoI=8)
    b = GU(cadera=(.005, -.125, .030), giro=(6, -12, 0), torso=(8, -2, 0), cabeza=(2, 2, 0), pieD=PD(.050, .300), pieI=PI_(t=24, a=-36), manoD=D_((.420, 1.120, .420), (.2, .2, .95)), **B_((-.470, 1.340, .480), (-.20, .93, .30), ug=-.28, polo=(1.0, .05, -.6)), **{**FIRME, 'parpadoD': .5, 'parpadoI': .5}, boca=4, alas=(.35, 0, -10))
    g = GU(cadera=(.030, -.155, .070), giro=(8, 14, 0), torso=(12, 12, -3), cabeza=(4, 0, 3), pieD=PD(.050, .330, 0, 12), pieI=PI_(t=44, a=-30), manoD=D_((.640, 1.080, -.060), (.6, .1, .5)), **B_((-.300, 1.130, .800), (.02, .40, .92), ug=-.36, d=(.55, -.25, .60), polo=(.95, -.55, -.45)), **{**FIRME, **CIERRA}, boca=9, llama=2.1, alas=(.50, -20, -18), alita=(30, -6))
    s = con(g, giro=(9, 18, 0), torso=(13, 16, -3), **B_((-.280, 1.080, .820), (.06, .26, .96), ug=-.36, d=(.55, -.25, .60), polo=(.95, -.55, -.45)), boca=3, llama=1.0, alas=(.40, -26, -18)); r = GU(cadera=(.005, -.110, .010), giro=(5, -4, 0), torso=(8, 4, 0), **B_((-.470, 1.060, .600), (-.06, .80, .58), ug=-.14), alas=(.10, -10, 0), parpadoD=.05, parpadoI=.05)
    return claves([(0, G0()), (.15, a), (.245, b), (.32, g), (.42, s), (.61, r), (TG, G0())])
def _ataque2():
    """El revés: barre de su izquierda a su derecha con la capa abriéndose detrás."""
    a = GU(cadera=(.030, -.140, .010), giro=(6, 22, 0), torso=(10, 22, -4), cabeza=(3, -2, 0), pieD=PD(.050, .270, 0, 14), pieI=PI_(t=14, a=-34), **B_((-.060, 1.020, .720), (.90, .20, .32), ug=-.30, d=(.70, -.20, .30), polo=(1.0, -.30, -.5)), manoD=D_((.660, .980, -.060), (.3, -.4, .2), (0, -.4, -1)), cenoD=8, cenoI=8, alas=(.20, 0, 0))
    g = GU(cadera=(-.010, -.110, .070), giro=(5, -8, 0), torso=(7, -8, 3), cabeza=(2, 0, -3), pieD=PD(.050, .300, 0, 10), pieI=PI_(t=30, a=-36), manoD=D_((.640, 1.140, .100), (.6, .3, .6)), **B_((-.330, 1.180, .760), (-.02, .38, .925), ug=-.36, d=(.60, -.20, .45), polo=(.95, -.5, -.45)), **{**FIRME, **CIERRA}, boca=9, llama=2.1, alas=(.55, 6, -10), alita=(30, 20))
    s = con(g, giro=(2, -24, 0), torso=(-1, -18, 5), cadera=(-.030, -.090, .040), **B_((-.600, 1.180, .470), (-.66, .52, .54), ug=-.26, d=(.45, .10, .85), polo=(1.0, -.2, -.5)), manoD=D_((.480, 1.100, .440)), boca=3, llama=1.0, alas=(.50, 12, -8), parpadoD=.3, parpadoI=.3); r0 = GU(cadera=(.010, -.115, .010), giro=(5, 2, 0), torso=(9, 8, 0), **B_((-.300, 1.060, .720), (.22, .74, .63), ug=-.16), manoD=D_((.560, 1.040, .360)))
    return claves([(0, G0()), (.075, r0), (.155, a), (.32, g), (.42, s), (.55, con(s, alas=(.15, 0, 0), **B_((-.580, 1.120, .500), (-.42, .76, .50), ug=-.16))), (TG, G0())])
def _ataque3():
    """El remate: una vuelta entera en puntas de pie, la falda abierta como una flor, y empuja la luz con las dos manos."""
    a = GU(cadera=(0, -.190, 0), giro=(6, -26, 0), torso=(12, -20, 0), cabeza=(2, 22, 0), manoD=D_((.200, 1.020, .600), (-.7, .2, .6), ci=.3), **B_((-.560, 1.080, .240), (-.60, .60, -.30), ug=-.05, d=(.10, .10, .99), polo=(1.0, -.3, -.5)), alas=(.3, 0, 0))
    b = GU(raiz=(0, .120, 0), cadera=(0, -.030, 0), giro=(0, 0, 0), torso=(-2, 0, 0), cabeza=(0, 0, 0), pieD=pie(.050, .110, .060, 0, 10, 24, 0, .7), pieI=pie(-.050, .080, -.060, 0, -12, 34, 0, .7), manoD=D_((.700, 1.280, .240), (.8, .5, .3), ci=.1, w='T'), **B_((-.660, 1.280, .180), (-.55, .80, .16), ug=-.10, d=(.10, .10, .99), w='T', polo=(1.0, -.2, -.5)), **CREE, boca=6, tela=(.3, 88), alas=(.9, 10, 0), alita=(30, 24), parpadoD=.4, parpadoI=.4)
    g = GU(cadera=(.010, -.190, .080), giro=(10, 2, 0), torso=(14, 4, 0), cabeza=(4, 0, 0), pieD=PD(.055, .370, 0, 12), pieI=PI_(z=-.200, t=44, a=-30), **D2((-.170, 1.120, .780), (.06, .26, .96)), **{**FIRME, **CIERRA}, boca=14, llama=2.6, alas=(1, 24, -16), alita=(30, 26)); s = con(g, cadera=(.010, -.180, .060), torso=(10, 4, 0), **D2((-.175, 1.150, .700), (.04, .36, .93)), boca=5, llama=1.0, alas=(.9, 34, -10), parpadoD=.5, parpadoI=.5); r = GU(cadera=(0, -.120, .010), torso=(9, 0, 0), **B_((-.450, 1.060, .600), (-.05, .82, .56), ug=-.05), alas=(.25, -10, 0), parpadoD=.05, parpadoI=.05)
    def suma(p, t):
        if .075 < t < .29: p['raiz_g'][1] = -360*(1 - suave((t - .075)/.215))
    return claves([(0, G0()), (.085, a), (.19, b), (.32, g), (.46, s), (.64, r), (TG, G0())], suma=suma)
def fx_ataque3(t, W, pos): return junta(polvo(t, .30, V(.05, .05, .42), 4, .6, .36, base=0, abre=.45), plumas(t, .20, V(0, 1.0, 0), 5, 0, .5, .8, .55, .9))
for _n in ('Ataque1', 'Ataque2', 'Ataque3'): SALE[_n] = (.32, 'luz')

# ------------------------------------------------------------------------------ sanación
ATRAS = lambda **k: B_((-.600, 1.080, .080), (-.40, .86, -.20), ug=-.05, d=(.30, .10, .95), **k)                       # el bastón se aparta para dejarle lugar a la mano
def agarra(Q, eje, ug=0.0):
    """Clavado en el piso y con la mano ya cerrada donde va: al levantarlo no pega un salto."""
    Q, a = V(*Q), np.array(eje, float); a = a/np.linalg.norm(a); return {**baston(Q, a, (0, 0, 1), ug=ug, uq=-TA, d=(.45, .05, .90), polo=(1.0, -.60, -.45)), 'basL': (1, *(Q + a*TA), *a, 0, 0, 1)}
SOLO = lambda x=-.800, z=.260, eje=(-.05, 1, .02), k=1: (k, x, TA, z, *eje, 0, 0, 1)                                    # el bastón parado solo a su lado
def luz_curativa():
    """Junta la luz en el hueco de la mano, la mira con cariño, le da un soplido y la entrega."""
    cu = lambda y, z, ci=.30, x=.200: palma('D', V(x, y, z*KB), (-.45, .10, .88), (0, 1, .10), ci, 'R', polo=(1.0, -.7, -.4)); a = GU(cadera=(0, -.090, -.010), giro=(2, -6, 0), torso=(8, 0, 0), cabeza=(14, 4, -5), manoD=cu(1.060, .540), **B_((-.560, 1.060, .260), (-.12, .97, .10)), **{**CREE, 'parpadoD': .45, 'parpadoI': .45}, alas=(.12, -20, 20), alita=(8, 4)); b = con(a, torso=(3, 0, 0), cabeza=(10, 4, 5), manoD=cu(1.150, .560), respira=2.2, parpadoD=.8, parpadoI=.8, alas=(.3, -10, 10))
    g = GU(cadera=(.010, -.120, .100), giro=(6, -10, 0), torso=(7, -14, 0), cabeza=(2, 0, -4), pieD=PD(.050, .340, 0, 10), pieI=PI_(t=36, a=-32), manoD=palma('D', V(.270, 1.260, .880*KB), (-.05, .30, .95), (0, .95, -.30), .02, 'R', polo=(1.0, -.5, -.3)), **ATRAS(), **CREE, parpadoD=.05, parpadoI=.05, boca=7, alas=(.95, 26, -6), alita=(30, 26)); s = con(g, torso=(4, -12, 0), cabeza=(0, 0, 5), boca=2, feliz=1.0, alas=(.8, 34, -6))
    return milagro('Luz_curativa', 1.40, [(.24, a), (.62, b), (.80, g), (1.08, s)], .80, 'D', palma='D', r=.95, suma=aletea(.82, 1.12), fx=lambda t, W, pos: plumas(t, .80, palma_c(W, pos, 'D', .10), 4, 0, .35, .45, .6, .8))
def circulo_de_luz():
    """Da un golpecito con la contera, como quien toca una puerta, y el suelo le contesta."""
    q = lambda y: baston(V(-.330, y, .430), (-.02, 1, .03), (0, 0, 1), u2=-.10, ug=.10, uq=-TA, d=(.45, .05, .9), d2=(-.45, .05, .9), polo=(1.0, -.4, -.45), polo2=(1.0, -.4, -.45)); a = GU(cadera=(0, .010, 0), giro=(-2, 0, 0), torso=(-6, 0, 0), cabeza=(2, 0, 0), pieD=PD(.090, .120, 0, 20, 16), pieI=PI_(-.090, -.100, t=0, a=-24), **q(.250), **CREE, alas=(.4, 24, 0)); g = GU(cadera=(0, -.190, 0), giro=(8, 0, 0), torso=(12, 0, 0), cabeza=(6, 0, 0), pieD=PD(.110, .150, 0, 26), pieI=PI_(-.110, -.120, t=4, a=-30), **q(.010), **CREE, parpadoD=.7, parpadoI=.7, boca=5, tela=(.6, 80), alas=(.9, -18, 0), alita=(30, -8)); u = con(g, cadera=(0, -.060, 0), torso=(-4, 0, 0), cabeza=(-10, 0, 4), parpadoD=.05, parpadoI=.05, alas=(.7, 14, 0), alita=(26, 20))
    return milagro('Circulo_de_luz', 1.00, [(.11, a), (.20, g), (.36, con(g, cadera=(0, -.170, 0))), (.62, u)], .20, 'pies', t0=.0, r=1.15, en=(-.05, 0, .10), fx=lambda t, W, pos: polvo(t, .19, V(-.33, .05, .43), 4, .6, .36, base=0, abre=.5))
def bendicion():
    """Saca un puñado de plumas y lo tira al cielo."""
    a = GU(cadera=(.030, -.180, -.020), giro=(8, 14, 0), torso=(14, 16, -4), cabeza=(6, 0, 0), manoD=D_((.420, .780, .260), (-.1, -.3, .95), (0, .9, .1), .55, polo=(1.0, -.2, -.8)), **ATRAS(), sonrie=(.6, .6), alas=(.1, -20, 10)); g = con(P0(), raiz=(0, .050, 0), cadera=(-.010, .020, .010), giro=(-4, -6, 0), torso=(-13, -6, 3), cabeza=(-20, 0, -4), pieD=PD(.090, .150, .030, 18, 24), pieI=PI_(-.090, -.110, .020, 24, -28), manoD=D_((.500, 1.830, .420), (.10, .88, .46), (0, -.40, .9), 0, polo=(1.0, -.2, -.3)), **B_((-.640, 1.300, .200), (-.26, .95, .10), ug=-.10), **CREE, boca=16, alas=(1, 34, 0), alita=(30, 28)); s = con(g, raiz=(0, 0, 0), cadera=(-.010, -.040, .010), pieD=PD(.090, .150, 0, 24), pieI=PI_(-.090, -.110, t=4, a=-28), manoD=D_((.640, 1.560, .360), (.45, .70, .55), (0, .6, .4), .02, polo=(1.0, -.3, -.3)), boca=6, feliz=1.0, alas=(.9, 10, 0))
    return milagro('Bendicion', 1.10, [(.11, a), (.20, g), (.34, con(g, raiz=(0, .03, 0))), (.64, s)], .20, 'D', t0=.0, r=1.0, suma=aletea(.34, .80, 4.4), fx=lambda t, W, pos: plumas(t, .20, palma_c(W, pos, 'D', .10), 8, 0, .75, .75, .85, 1.1))
def oracion():
    """Deja el bastón parado solo, junta las palmas y baja la cabeza, con las alas cerradas alrededor. Al terminar abre todo de una vez: los brazos, las alas y los ojos."""
    JU = lambda y=1.170, z=.520: dict(manoD=palma('D', V(.034, y, z*KB), (0, .90, .42), (-1, 0, 0), 0, 'T', polo=(1.0, -.75, .1)), manoI=palma('I', V(-.034, y, z*KB), (0, .90, .42), (1, 0, 0), 0, 'T', polo=(1.0, -.75, .1))); s0 = con(G0(), **agarra(np.array(K.V(*PLANTADO['Q'])) + V(-.05, 0, 0), PLANTADO['eje']), cadera=(0, -.050, 0))
    r = dict(basL=SOLO(), dosm=(0, .15, 0, 0, 1)); a = con(P0(), cadera=(0, -.170, 0), giro=(6, 0, 0), torso=(10, 0, 0), cabeza=(21, 0, 0), pieD=PD(.050, .110, 0, 12), pieI=PI_(-.050, -.090, t=16, a=-14), **JU(), **r, **CIERRA, sonrie=(.5, .5), abraza=.80, alita=(-6, -14), colaF=(0, 0, 1, 0), orejaD=(6, 8, 0), orejaI=(6, 8, 0)); a2 = con(a, cabeza=(16, 0, 0), torso=(7, 0, 0), cadera=(0, -.150, 0), manoD=JU(1.215, .53)['manoD'], manoI=JU(1.215, .53)['manoI'], sonrie=(.8, .8))
    AB = lambda x, y, z: dict(manoD=palma('D', alc('D', (x, y, z)), (.55, .80, .25), (-.10, .45, .88), 0, 'T', polo=(1.0, -.4, -.3)), manoI=palma('I', alc('I', (-x, y, z)), (-.55, .80, .25), (.10, .45, .88), 0, 'T', polo=(1.0, -.4, -.3))); g = con(P0(), raiz=(0, .140, 0), cadera=(0, .030, 0), giro=(-4, 0, 0), torso=(-14, 0, 0), cabeza=(-20, 0, 0), pieD=pie(.050, .110, .040, 0, 14, 34), pieI=pie(-.050, .070, -.040, 0, -14, 44), **AB(.740, 1.720, .180), **r, **CREE, parpadoD=-.08, parpadoI=-.08, boca=18, alas=(1, 40, 0), alita=(30, 30), colaF=(.8, 0, 0, 0)); h = con(g, raiz=(0, .100, 0), cabeza=(-12, 0, 0), boca=5, feliz=1.0, alas=(1, 22, 0)); z = con(s0, cadera=(.020, -.090, -.030), torso=(4, -5, -3), cabeza=(-2, 6, 8))
    def suma(p, t): k = tramo(t, .50, 1.44, .2, .1); mas(p, cabeza=(1.2*k*math.sin(TAU*t*1.1), 0, 1.6*k*math.sin(TAU*t*.55)), boca=1.8*k*max(0, math.sin(TAU*t*4.2)), respira=k*math.sin(TAU*t*1.1)); aletea(1.52, 2.0, 3.6, 12, 18)(p, t)
    return milagro('Oracion', 2.45, [(.12, s0), (.42, a), (1.38, a2), (1.50, g), (1.86, h), (2.20, z), (2.34, con(G0(), torso=(2, -4, -2), cabeza=(0, 4, 5), **B_((-.500, 1.060, .360), (-.17, .97, .08))))], 1.50, 'cielo', suma=suma, r=1.25, llama=2.6, vueltas=1, fx=lambda t, W, pos: junta(plumas(t, 1.50, V(0, 1.7, .1), 8, 0, .7, 1.1, .85, 1.1)))
def renacer():
    """Se despega del suelo, abre las alas enteras y las cierra despacio hacia adelante, como quien abraza a alguien que se cayó."""
    AB = lambda x, y, z, d, n: dict(manoD=palma('D', alc('D', (x, y, z)), d, n, .02, 'T', polo=(1.0, -.4, -.3)), manoI=None); a = GU(cadera=(0, -.220, 0), giro=(12, 0, 0), torso=(16, 0, 0), cabeza=(4, 0, 0), manoD=D_((.360, .760, .460), (-.1, -.3, .95), (0, .95, .1), .1), **B_((-.480, .980, .400), (-.14, .96, .22)), alas=(.4, -50, 20), alita=(4, -14), parpadoD=.4, parpadoI=.4)
    g = GU(raiz=(0, .200, 0), cadera=(0, .040, 0), giro=(-6, 0, 0), torso=(-12, 0, 0), cabeza=(-6, 0, 0), pieD=pie(.050, .150, .050, 0, 14, 38), pieI=pie(-.050, .100, -.060, 0, -14, 50), manoD=D_((.820, 1.620, .160), (.70, .62, .30), (-.1, .4, .9), 0, 'T'), **B_((-.700, 1.480, .180), (-.36, .92, .10), ug=-.10, polo=(1.0, 0, -.35)), **CREE, boca=14, alas=(1, 44, 0), alita=(32, 32), llama=2.6, colaF=(.8, 0, 0, 0)); h = con(g, raiz=(0, .230, 0), alas=(1, 30, 6), boca=6)
    j = GU(raiz=(0, .100, 0), cadera=(0, -.020, 0), giro=(4, 0, 0), torso=(10, 0, 0), cabeza=(8, 0, -5), pieD=pie(.050, .070, .060, 0, 14, 24), pieI=pie(-.050, .040, -.060, 0, -14, 34), manoD=D_((.330, 1.160, .700), (-.62, .30, .70), (-.6, .1, -.7), .15), **B_((-.420, 1.120, .560), (.06, .97, .20)), **CREE, feliz=1.0, alas=(1, 6, 50), abraza=.55, alita=(20, 8))
    return milagro('Renacer', 1.45, [(.11, a), (.20, g), (.42, h), (.74, j), (.98, con(j, raiz=(0, .02, 0)))], .20, 'cuerpo', t0=.0, r=1.1, llama=2.6, fx=lambda t, W, pos: plumas(t, .20, V(0, 1.5, -.1), 8, 0, .5, 1.1, 1.0, 1.1))

# ------------------------------------------------------------------------------ protección
def escudo_de_luz():
    """Se encoge, se tapa entero con las alas y se asoma: ya está adentro de la burbuja."""
    a = GU(cadera=(0, -.110, -.020), torso=(-3, 0, 0), manoD=D_((.760, 1.380, .220), (.6, .6, .4)), alas=(1, 30, -6), alita=(30, 26), **B_((-.640, 1.180, .240), (-.24, .95, .16))); g = GU(cadera=(0, -.250, 0), giro=(10, -4, 0), torso=(18, 0, 0), cabeza=(14, 0, 0), manoD=palma('D', V(-.060, 1.180, .480*KB), (-.90, .40, .10), (0, .1, -1), .1, 'T', polo=(1.0, -.6, .0)), **B_((-.380, 1.060, .480), (.04, .98, .16)), **CIERRA, sonrie=(.3, .3), abraza=1, alita=(4, -8), llama=2.4, colaF=(0, 0, 1, 0)); g2 = con(g, cadera=(0, -.260, 0)); u = con(g, cadera=(0, -.120, 0), torso=(6, 0, 0), cabeza=(0, 0, 9), parpadoD=0, parpadoI=.45, sonrie=(.9, .5), cejaD=.2, abraza=.55, alita=(16, 10))
    return milagro('Escudo_de_luz', 1.00, [(.10, a), (.20, g), (.40, g2), (.66, u)], .20, 'cuerpo', t0=.0, r=1.1)
def purificar():
    """Mete los dedos en el frasco de la cintura y sacude el agua: una salpicadura, y otra por si acaso."""
    a = GU(cadera=(-.020, -.140, -.010), giro=(5, 16, 0), torso=(10, 20, -5), cabeza=(8, -4, 6), manoD=palma('D', V(-.120, .930, .470*KB), (-.50, -.70, .40), (0, -.5, -.9), .55, 'T', polo=(1.0, .0, -.4), pulgar=.7), **ATRAS(), sonrie=(.5, .5), parpadoD=.4, parpadoI=.4); g = GU(cadera=(.010, -.130, .080), giro=(6, -18, 0), torso=(7, -20, 0), cabeza=(2, 0, -3), pieD=PD(.050, .310, 0, 10), pieI=PI_(t=30, a=-36), manoD=D_((.500, 1.330, .800), (.30, .30, .90), (.55, -.75, .10), .02, polo=(1.0, -.2, -.3)), **ATRAS(), **CREE, boca=8, alas=(.55, 14, -8), alita=(26, 20)); s = con(g, giro=(5, -8, 0), torso=(6, -4, 0), manoD=D_((.260, 1.240, .640), (-.30, .75, .55), (-.5, -.2, .8), .45, pu=.6), boca=2); g2 = con(g, manoD=D_((.560, 1.250, .780), (.42, .10, .90), (.55, -.75, .10), .02, polo=(1.0, -.2, -.3)), boca=5)
    return milagro('Purificar', 1.05, [(.115, a), (.20, g), (.36, s), (.45, g2), (.68, con(g2, feliz=1.0, boca=1))], .20, 'D', t0=.0, r=.85)
def luz_cegadora():
    """Levanta el bastón, da vuelta la cara, se tapa los ojos y ¡zas!"""
    a = GU(cadera=(0, -.180, 0), giro=(8, 0, 0), torso=(12, 0, 0), **B_((-.500, 1.040, .420), (-.10, .97, .20)), manoD=D_((.440, 1.160, .500), (-.2, .8, .5)), parpadoD=.3, parpadoI=.3, alas=(.3, -30, 0)); g = con(P0(), cadera=(.030, -.040, 0), giro=(-3, 18, 0), torso=(-6, 14, -6), cabeza=(6, 34, -8), pieD=PD(.100, .150, 0, 24), pieI=PI_(-.100, -.120, t=0, a=-28), manoD=palma('D', V(.250, 1.720, .600), (-.85, .50, -.10), (-.1, .0, -1), .05, 'C', polo=(1.0, -.4, -.1)), **B_((-.560, 1.660, .300), (-.10, .98, .14), ug=-.20, polo=(1.0, 0, -.35)), **CIERRA, sonrie=(-.1, -.1), boca=5, orejaD=(12, 26, 0), orejaI=(12, 26, 0), alas=(1, 30, 0), alita=(30, 26), llama=3.0, colaF=(.7, 0, 0, 0)); s = con(g, cadera=(.030, -.070, 0)); u = con(g, torso=(2, 4, 0), cabeza=(4, 10, 6), manoD=palma('D', V(.330, 1.560, .640), (-.60, .75, .10), (-.1, .0, -1), .15, 'C', polo=(1.0, -.5, -.1)), parpadoI=.10, parpadoD=.8, cejaI=.24, alas=(.5, 0, 0), llama=1.2, **B_((-.580, 1.360, .340), (-.10, .97, .18), ug=-.12))
    return milagro('Luz_cegadora', 1.10, [(.11, a), (.20, g), (.46, s), (.74, u)], .20, 'luz', t0=.0, r=1.1, llama=3.0)
def barrera_sagrada():
    """Con la luz dibuja un círculo en el aire, alrededor suyo, y lo cierra."""
    A = lambda g, y=0.0: GU(cadera=(.020*math.cos(g), -.110, .020*math.sin(g)), giro=(2, 10*math.cos(g), 0), torso=(-2, 12*math.cos(g), 6*math.cos(g)), cabeza=(-6, 0, 0), pieD=PD(.090, .180, 0, 18), pieI=PI_(-.090, -.150, t=4, a=-30), manoD=D_((.660, 1.160, .280), (.6, .3, .7)), **B_((-.460 + .10*math.cos(g), 1.480 + y, .420 + .10*math.sin(g)), (.62*math.cos(g), .74, .55*math.sin(g)), ug=-.16, polo=(1.0, -.1, -.4)), parpadoD=.12, parpadoI=.12, sonrie=(.4, .4), alas=(.6, 16, 0), alita=(26, 20)); g = GU(cadera=(0, -.180, 0), giro=(6, 0, 0), torso=(8, 0, 0), cabeza=(2, 0, 0), pieD=PD(.120, .160, 0, 26), pieI=PI_(-.120, -.130, t=0, a=-30), manoD=D_((.560, 1.080, .560), (.35, .75, .55), (0, -.5, .85), 0), **B_((-.500, 1.080, .440), (-.06, .98, .16)), **{**FIRME, 'sonrie': (.3, .3)}, boca=6, alas=(1, 10, 30), alita=(22, 14))
    L = [(.10 + .32*i/6, A(math.pi*.5 + TAU*i/6)) for i in range(7)]; return milagro('Barrera_sagrada', 1.15, L + [(.54, g), (.82, con(g, boca=1))], .20, 'luz', t0=.0, r=1.1, vueltas=2)
def santuario():
    """Un salto corto, clava el bastón y lo suelta: queda de pilar. Él abre los brazos y las alas adentro de su propia cúpula."""
    q = lambda y: baston(V(-.300, y, .430), (-.01, 1, .02), (0, 0, 1), u2=-.10, ug=.10, uq=-TA, d=(.45, .05, .9), d2=(-.45, .05, .9), polo=(1.0, -.4, -.45), polo2=(1.0, -.4, -.45)); a = GU(raiz=(0, .150, 0), cadera=(0, .020, 0), giro=(-4, 0, 0), torso=(-8, 0, 0), cabeza=(4, 0, 0), pieD=pie(.100, .080, .080, 0, 22, 34), pieI=pie(-.100, .040, -.100, 0, -22, 44), **q(.340), **CREE, alas=(1, 40, 0), alita=(30, 30)); g = GU(cadera=(0, -.270, -.010), giro=(12, 0, 0), torso=(16, 0, 0), cabeza=(2, 0, 0), pieD=PD(.140, .130, 0, 30), pieI=PI_(-.130, -.110, t=10, a=-32), **q(.010), **FIRME, boca=12, tela=(.6, 80), alas=(1, -20, 0), alita=(30, -10), colaF=(.7, 0, 0, 0))
    su = (1, -.300 - .01*TA, .010 + TA, .430 + .02*TA, -.01, 1, .02, 0, 0, 1); u = con(P0(), cadera=(0, -.040, -.020), giro=(-2, 0, 0), torso=(-9, 0, 0), cabeza=(-12, 0, 0), pieD=PD(.130, .130, 0, 28), pieI=PI_(-.130, -.110, t=0, a=-30), manoD=palma('D', alc('D', (.860, 1.420, .220)), (.86, .40, .30), (0, .5, .85), 0, 'T', polo=(1.0, -.3, -.4)), manoI=palma('I', alc('I', (-.860, 1.420, .220)), (-.86, .40, .30), (0, .5, .85), 0, 'T', polo=(1.0, -.3, -.4)), basL=su, **CREE, boca=8, alas=(1, 40, 0), alita=(32, 32), llama=2.8); u2 = con(u, cabeza=(-6, 0, 5), boca=2, feliz=1.0, alas=(1, 26, 0)); v = con(G0(), **agarra((-.300, 0, .430), (-.01, 1, .02)), cadera=(.020, -.130, -.040), torso=(5, -6, -3), cabeza=(-2, 6, 8))
    return milagro('Santuario', 1.55, [(.115, a), (.20, g), (.36, con(g, cadera=(0, -.250, -.010), basL=(0, *su[1:]))), (.58, u), (1.04, u2), (1.28, v), (1.42, con(G0(), torso=(2, -4, -2), cabeza=(0, 4, 5), **B_((-.500, 1.060, .360), (-.17, .97, .08))))], .20, 'baston', t0=.0, r=1.25, llama=2.8, suma=aletea(.60, 1.10, 3.4, 10, 14), en=(-.10, 0, .16), fx=lambda t, W, pos: junta(polvo(t, .19, V(-.30, .05, .43), 5, .8, .42, base=0, abre=.55), plumas(t, .42, V(0, 1.5, 0), 8, 0, .4, 1.1, .9, 1.0)))

# ------------------------------------------------------------------------------ castigo
def rayo_sagrado():
    """El bastón de lanza: apunta con un ojo cerrado y la luz sale derecho por la punta."""
    a = GU(cadera=(-.030, -.150, -.080), giro=(3, -34, 0), torso=(3, -12, 0), cabeza=(3, 2, -5), pieD=PD(.050, .210), pieI=PI_(z=-.250, t=0, a=-46), **D2((-.360, 1.170, .340), (.10, .22, .95), ug=-.16, u2=-.48), **FIRME, alas=(.4, -20, -20)); g = GU(cadera=(.010, -.170, .110), giro=(7, -8, 0), torso=(9, -4, 0), cabeza=(3, 0, -5), pieD=PD(.050, .380, 0, 10), pieI=PI_(z=-.230, t=44, a=-30), **D2((-.200, 1.200, .760), (.05, .10, .99), ug=-.16, u2=-.50), **{**FIRME, 'parpadoD': .9, 'parpadoI': .1}, boca=12, llama=2.8, alas=(.95, 6, -26), alita=(30, 10)); s = con(g, cadera=(0, -.140, .010), giro=(1, -12, 0), torso=(-3, -4, 0), **D2((-.220, 1.240, .620), (.03, .26, .96), ug=-.16, u2=-.50), boca=5, llama=1.4, alas=(.9, 20, -14))
    return milagro('Rayo_sagrado', .90, [(.115, a), (.20, g), (.36, con(g, boca=8)), (.50, s)], .20, 'luz', t0=.0, r=.85, llama=2.8, suma=tiembla(.20, .42, 1.0, 21))
def martillo_de_luz():
    """Lo levanta con las dos manos hasta atrás de la cabeza y lo baja con todo el cuerpo: el martillo grande baja con él."""
    a = GU(cadera=(0, -.030, -.030), giro=(-6, 0, 0), torso=(-16, 0, 0), cabeza=(-4, 0, 0), pieD=PD(.080, .170, 0, 14), pieI=PI_(-.090, -.150, t=0, a=-32), **D2((-.120, 1.780, .240), (.04, .93, -.36), ug=.02, u2=-.30, frente=(1, 0, .2), polo=(1.0, .1, .1), polo2=(1.0, .1, .1)), **FIRME, boca=6, alas=(1, 44, 0), alita=(32, 32), llama=2.6); a2 = con(a, raiz=(0, .070, 0), torso=(-20, 0, 0), pieD=PD(.080, .170, .050, 14, 24), pieI=PI_(-.090, -.150, .040, 32, -32)); g = GU(cadera=(.010, -.290, .070), giro=(16, 0, 0), torso=(26, 0, 0), cabeza=(-6, 0, 0), pieD=PD(.110, .330, 0, 20), pieI=PI_(-.110, -.190, t=42, a=-32), **D2((-.110, .880, .800), (.05, -.12, .99), ug=.02, u2=-.32, frente=(0, 1, .1)), **{**FIRME, **CIERRA}, boca=24, alas=(1, -36, -10), alita=(30, -16), llama=2.4); s = con(g, cadera=(.010, -.270, .060), boca=8)
    return milagro('Martillo_de_luz', 1.30, [(.18, a), (.40, a2), (.60, g), (.84, s), (1.02, con(s, parpadoD=.05, parpadoI=.30, cadera=(0, -.18, .03), torso=(14, 0, 0), cejaD=.2))], .20, 'blanco', t0=.0, r=1.0, t1=1.0, llama=2.6, fx=lambda t, W, pos: polvo(t, .60, V(0, .05, .95), 6, .9, .45, base=0, abre=.6))
def chispas_santas():
    """Pone la luz delante, le da un papirotazo con la uña, ¡tin!, y la chispa sale a saltar de uno en uno."""
    BA = B_((-.230, .900, .640), (.10, .98, .02), ug=-.10, d=(.5, .1, .8), polo=(1.0, -.5, -.4)); a = GU(cadera=(0, -.110, 0), giro=(3, -10, 0), torso=(5, -4, 0), cabeza=(-4, -8, -6), **BA, manoD=palma('D', V(.310, 1.440, .680), (-.80, .45, .30), (-.5, -.5, -.6), .55, 'R', polo=(1.0, -.4, -.3), pulgar=.8), sonrie=(.9, .4), parpadoI=.35, parpadoD=.05, cejaD=.18); g = con(a, cadera=(0, -.125, .050), torso=(7, -12, 0), manoD=palma('D', V(.170, 1.480, .760), (-.70, .50, .45), (-.5, -.6, -.6), .0, 'R', polo=(1.0, -.4, -.3)), boca=6, llama=2.6, alas=(.4, 10, 0), alita=(26, 22)); s = con(g, manoD=palma('D', V(.480, 1.420, .640), (.10, .85, .50), (-.3, -.3, .9), .05, 'R', polo=(1.0, -.4, -.3)), feliz=1.0, boca=3, llama=1.3)
    return milagro('Chispas_santas', .85, [(.125, a), (.17, con(a, manoD=palma('D', V(.330, 1.440, .670), (-.80, .45, .30), (-.5, -.5, -.6), .75, 'R', polo=(1.0, -.4, -.3), pulgar=1.0))), (.20, g), (.42, s)], .20, 'luz', t0=.0, r=.75, llama=2.4)
def estrella_fugaz():
    """Elige una estrella, la agarra con la mano y se la trae de un tirón."""
    a = con(P0(), cadera=(-.020, -.020, 0), giro=(-3, -10, 0), torso=(-13, -8, 4), cabeza=(-24, 0, -4), pieD=PD(.090, .160, 0, 20), pieI=PI_(-.090, -.120, t=0, a=-28), manoD=D_((.420, 1.860, .380), (.10, .92, .30), (-.1, -.3, .95), .05, polo=(1.0, -.1, -.3)), **B_((-.640, 1.120, .180), (-.26, .95, .10)), **CREE, boca=8, alas=(.8, 34, 0), alita=(28, 26), parpadoD=-.05, parpadoI=-.05); b = con(a, manoD=D_((.420, 1.880, .360), (.10, .92, .30), (-.1, -.3, .95), .95, polo=(1.0, -.1, -.3), pu=1.0), torso=(-15, -8, 4), boca=3, sonrie=(1, .6))
    g = GU(cadera=(.010, -.230, .070), giro=(12, -12, 0), torso=(20, -14, 0), cabeza=(0, 0, 0), pieD=PD(.070, .340, 0, 12), pieI=PI_(-.090, -.200, t=42, a=-30), manoD=puño('D', alc('D', (.420, .800, .640)), (-.80, .45, .20), (.2, -.75, .60), polo=(1.0, -.3, -.4)), **ATRAS(), **FIRME, boca=18, alas=(1, -34, -14), alita=(30, -14)); s = con(g, cadera=(.010, -.210, .060), boca=5)
    return milagro('Estrella_fugaz', 1.65, [(.20, a), (.40, a), (.52, b), (.86, con(b, torso=(-17, -6, 4), raiz=(0, .02, 0))), (1.00, g), (1.26, s)], .20, 'cielo', t0=.0, r=1.05, t1=1.35, llama=2.2, suma=tiembla(.58, .86, .9), fx=lambda t, W, pos: polvo(t, .99, V(0, .05, .5), 4, .7, .4, base=0, abre=.5))
def juicio():
    """Los dos brazos al cielo, las alas arriba, un segundo de silencio… y baja la palma."""
    a = con(P0(), raiz=(0, .060, 0), cadera=(0, .020, -.010), giro=(-4, 0, 0), torso=(-14, 0, 0), cabeza=(-16, 0, 0), pieD=PD(.110, .150, .040, 26, 24), pieI=PI_(-.110, -.120, .030, 34, -28), manoD=D_((.560, 1.880, .180), (.15, .95, -.05), (0, .35, .95), 0, polo=(1.0, -.1, -.3)), **B_((-.560, 1.740, .200), (-.12, .98, .08), ug=-.20, polo=(1.0, 0, -.35)), **FIRME, boca=8, alas=(1, 50, 0), alita=(32, 34), llama=3.0, colaF=(.8, 0, 0, 0)); a2 = con(a, raiz=(0, .090, 0), torso=(-16, 0, 0))
    g = GU(cadera=(.010, -.260, .060), giro=(14, -4, 0), torso=(22, -4, 0), cabeza=(-4, 0, 0), pieD=PD(.110, .280, 0, 20), pieI=PI_(-.110, -.180, t=36, a=-32), manoD=D_((.400, .820, .800), (.05, -.10, .99), (0, -1, 0), 0, polo=(1.0, -.2, -.3)), **B_((-.560, 1.100, .260), (-.24, .96, .02), polo=(1.0, -.3, -.5)), **FIRME, boca=22, alas=(1, -40, -6), alita=(32, -18), llama=2.4); s = con(g, cadera=(.010, -.240, .050), boca=6, alas=(1, -24, -6)); u = GU(cadera=(0, -.130, .010), torso=(8, 0, 0), alas=(.4, -10, 0), **CIERRA, sonrie=(.3, .3))
    return milagro('Juicio', 1.65, [(.20, a), (.52, a2), (.70, g), (1.02, s), (1.36, u)], .20, 'cielo', t0=.0, r=1.2, t1=1.35, llama=3.0, vueltas=2, suma=tiembla(.70, 1.0, 1.1), fx=lambda t, W, pos: junta(polvo(t, .70, V(.05, .05, .6), 5, .9, .45, base=0, abre=.6), plumas(t, .70, V(0, 1.2, 0), 8, 0, .5, 1.2, .8, 1.0)))
MILAGROS = (luz_curativa, circulo_de_luz, bendicion, oracion, renacer, escudo_de_luz, purificar, luz_cegadora, barrera_sagrada, santuario, rayo_sagrado, martillo_de_luz, chispas_santas, estrella_fugaz, juicio)

# ------------------------------------------------------------------------------ cuando le pegan, y cuando gana
T_IMP, T_IMF, T_ATU, T_CAE, T_CAI, T_LEV, T_HER, T_VIC = P.T_IMP, P.T_IMF, P.T_ATU, P.T_CAE, P.T_CAI, P.T_LEV, P.T_HER, 2.2
def con_alas(f, *L):
    """El mismo gesto, con lo que hacen las alas encima: L, (segundo, alas, alita)."""
    def g(t):
        p = f(t); T_ = [q[0] for q in L]; i = max(0, sum(t >= x for x in T_) - 1); j = min(len(L) - 1, i + 1); u = suave((t - T_[i])/max(1e-6, T_[j] - T_[i])) if j > i else 0.0; p['alas'][:] = mz(np.array(L[i][1], float), np.array(L[j][1], float), u); p['alita'][:] = mz(np.array(L[i][2], float), np.array(L[j][2], float), u); return p
    return g
QU = (0, 0, 0)
def p_aturdido(t): p = P.p_aturdido(t); a = TAU*t/T_ATU; p['alita'][:] = (4, -16 + 8*math.sin(a)); p['llama'][0] = .4; p['cubo'][:] = (0, 1); return p
def p_herido(t): p = P.p_herido(t); p['alita'][:] = (0, -20 + 3*seno(t, T_HER)); p['cubo'][:] = (0, 1); p['llama'][0] = min(1.0, p['llama'][0]); return p
def p_caido(t): p = P.p_caido(t); p['alita'][:] = (10, -10); p['cubo'][:] = (0, 1); return p
def _victoria():
    """Subió de nivel: el bastón al cielo, un brinco con las alas enteras y las plumas que le llueven."""
    a = con(P0(), cadera=(0, -.200, 0), giro=(10, 0, 0), torso=(16, 0, 0), cabeza=(6, 0, 0), **B_((-.480, 1.020, .420), (-.10, .97, .22)), manoD=D_((.420, .960, .480), (-.2, .3, .9), (0, 1, 0), .3), sonrie=(1, 1), parpadoD=.5, parpadoI=.5, alas=(.4, -40, 10), alita=(6, -10)); g = con(P0(), raiz=(0, .260, 0), cadera=(0, .040, 0), giro=(-4, 0, 0), torso=(-11, 0, 0), cabeza=(-14, 0, 0), boca=26, sonrie=(1, 1), feliz=1.0, **B_((-.560, 1.760, .200), (-.14, .98, .08), ug=-.20, polo=(1.0, 0, -.35)), manoD=D_((.660, 1.720, .200), (.35, .90, .20), (0, 0, 1), 0, polo=(1.0, -.2, -.3)), pieD=pie(.060, .200, .060, 0, 24, 30), pieI=pie(-.060, .140, -.060, 0, -24, 40), colaF=(1, 0, 0, 0), llama=3.0, alas=(1, 40, 0), alita=(32, 32)); h = con(g, raiz=(0, .02, 0), cadera=(0, -.080, 0), pieD=pie(.100, 0, .070, 0, 24), pieI=pie(-.100, 0, -.060, 0, -24), cabeza=(-14, 0, 6), boca=14, alas=(1, 10, 0)); k_ = con(h, cadera=(0, -.030, 0), cabeza=(-14, 0, -6), alas=(1, 34, 0))
    def suma(p, t): k = tramo(t, .25, 1.75, .15, .3); p['gira'][0] += 3*ps(t, .20, 1.80); q = p['manoD']; R = rz(-math.radians(12*math.sin(TAU*t*2.2)*k)); q[3:6], q[6:9] = R @ q[3:6], R @ q[6:9]; p['alita'][1] += 10*k*math.sin(TAU*t*4.4)
    return claves([(0, P0()), (.20, a), (.42, g), (.64, h), (.86, k_), (1.06, h), (1.28, k_), (1.50, h), (1.82, con(P0(), sonrie=(1, .8), cabeza=(-6, 0, 4), alas=(.3, -10, 0), alita=(14, 8))), (T_VIC, P0())], suma=suma)
def fx_victoria(t, W, pos): return junta(plumas(t, .42, V(0, 1.9, 0), 8, 0, .7, 1.2, 1.5, 1.2, 1.5), P.fx_victoria(t*.95, W, pos), sellos(t, .22, .55, 1.80, W, pos, None, 1.1, en=(0, 0, 0)))
def _levanta():
    """El de siempre, pero la cola sube antes de que la cadera gire: es tan larga que, si no, pasaba por debajo del piso."""
    f = P._levanta()
    def g(t): p = f(t); p['colaF'] = p['colaF']*(1 - ps(t, .02, .14)); p['cola'][0] += 74*tramo(t, .10, .36, .10, .16); p['cola'][1] += 105*tramo(t, .02, .24, .07, .12); return p
    return g
def clips():
    GG, KK, II = ('G', 'G'), ('K', 'K'), ('I', 'I'); PL = (0, 0); al = lambda f, *L: con_alas(f, (0, QU, (16, 12)), *L)
    return [('Ataque1', TG, _ataque1(), None, 60, GG), ('Ataque2', TG, _ataque2(), None, 60, GG), ('Ataque3', TG, _ataque3(), fx_ataque3, 60, GG), ('Zarpazo1', TG, P._zarpazos('ID'), None, 60, KK), ('Zarpazo2', TG, P._zarpazos('DI'), None, 60, KK)] + [f() for f in MILAGROS] + [
            ('Impacto', T_IMP, al(P._impacto(), (.06, (.30, 24, -10), (28, 28)), (.20, (.1, 0, 0), (20, 14)), (T_IMP, QU, (16, 12))), lambda t, W, pos: plumas(t, .02, V(-.1, 1.35, .1), 3, 0, .35, .5, .38, .8), 60, GG), ('Impacto_fuerte', T_IMF, al(P._impacto_fuerte(), (.08, (.7, 30, 20), (30, 30)), (.30, (.3, -20, 0), (10, -6)), (T_IMF, QU, (16, 12))), lambda t, W, pos: plumas(t, .04, V(0, 1.35, 0), 6, 0, .5, .8, .62, 1.0), 60, GG),
            ('Aturdido_loop', T_ATU, p_aturdido, P.fx_aturdido, 30, '-'), ('Cae', T_CAE, al(P._cae(), (.10, (.6, 34, 0), (30, 30)), (.42, (.5, 10, 0), (20, 0)), (.70, QU, (10, -10)), (T_CAE, QU, (10, -10))), lambda t, W, pos: junta(P.fx_cae(t, W, pos), plumas(t, .10, V(0, 1.5, -.1), 8, 0, .5, .9, .95, 1.0, 1.4)), 60, ('G', '-')), ('Caido_loop', T_CAI, p_caido, P.fx_caido, 30, '-'), ('Levanta', T_LEV, con_alas(_levanta(), (0, QU, (10, -10)), (.44, QU, (4, -14)), (.66, (.35, 20, 0), (28, 26)), (.90, QU, (8, 4)), (T_LEV, QU, PL)), None, 30, ('-', 'I')), ('Herido_loop', T_HER, p_herido, None, 30, '-'), ('Victoria', T_VIC, _victoria(), fx_victoria, 30, II)]
