"""El gato negro jugable, peleando: la seguidilla de dagas (una mano y después la otra), los zarpazos cuando no las lleva, un gesto propio para cada una de sus quince
habilidades, y lo que le pasa cuando le pegan.

Los segundos salen del juego: pelea con dos armas, así que cada golpe normal entra dos veces, a los 0,145 s (la derecha, I) y a los 0,496 s (la izquierda, D); las habilidades, a los
0,20 s; las de varios golpes siguen cada .15, .25 o .30. SALE dice cuándo y de dónde sale cada una: lo leen los efectos, los sonidos y la película. Salen de Guardia y vuelven a Guardia.
"""
from negro_clips import *
import negro_clips as C

TG = .80                                                                                                                # lo que dura un golpe normal
G1, G2 = .145, .496                                                                                                     # cuándo entra cada mano
_e = V(-1, 1, 1)
SALE = {}                                                                                                               # clip: (segundos en que pega, de dónde)
def I_(c, d=(.30, .30, .92), n=(0, -.6, .8), ci=.12, w='R', polo=(1.0, -.6, -.4), pu=.1): return palma('I', alc('I', np.array(c, float)*_e), np.array(d, float)*_e, np.array(n, float)*_e, ci, w, polo=polo, pulgar=pu)          # la derecha abierta, con la x hacia su lado
PD, PI = lambda x=.060, z=.260, y=0.0, a=8, *r: pie(x, y, z, 0, a, *r), lambda x=-.100, z=-.220, y=0.0, t=20, a=-46, *r: pie(x, y, z, t, a, *r)
IRA = dict(grune=(1, 1), cenoD=14, cenoI=14, parpadoD=.26, parpadoI=.26)
def junto(*F):
    def suma(p, t): [f(p, t) for f in F if f]
    return suma
def tiembla(t0, t1, a=1.0, hz=17):
    def suma(p, t): k = tramo(t, t0, t1, .08, .06); mas(p, cabeza=(.7*a*k*math.sin(TAU*t*hz), .5*a*k*math.sin(TAU*t*(hz - 4)), 0), torso=(.5*a*k*math.sin(TAU*t*(hz - 2)), 0, 0), manoD=mm(0, .005*a*k*math.sin(TAU*t*(hz + 2)), 0), respira=.8*k)
    return suma
def golpe(n, T_, K, ts, suma=None, fx=None, fps=60, de='hoja', u=('G', 'G')):
    """Arma un gesto: K, las posturas; ts, cuándo pega."""
    SALE[n] = (ts if isinstance(ts, tuple) else (ts,), de); a, b = {'G': G0, 'I': P0}[u[0]], {'G': G0, 'I': P0}[u[1]]
    return (n, T_, claves([(0, a())] + K + [(T_, b())], suma=suma), fx, fps, u)
def giro_(t0, t1, n=1, ease=.10):
    """El cuerpo entero gira n vueltas entre t0 y t1."""
    def suma(p, t):
        u = min(1, max(0, (t - t0)/(t1 - t0))); p['raiz_g'][1] = 0 if u >= 1 else p['raiz_g'][1] + 360*n*(u - ease*math.sin(TAU*u))
    return suma
def brillo(W, pos, t, ts, l='D', x=.86, k=1.0, d=.16):
    """El destello que corre por el filo."""
    u = (t - ts)/d
    return {'Fulgor' + l: (filo_(W, pos, l, x), rz(2*u), 1.6*k*nace(u, .25, .6))} if 0 < u < 1 else {}
def jirones(t, t0, c, n=6, dura=.7, r=.45, y=.9, k=1.0, base=0):
    """Hilachas de sombra que se sueltan del cuerpo y suben."""
    d = {}
    for i in range(n):
        u = (t - t0 - .02*i)/(dura*(.75 + .1*(i % 4)))
        if 0 < u < 1: g = 2.4*i + base; q = 1 - (1 - u)**2; d[f'Hoja{(i + base) % 6}'] = (np.asarray(c, float) + V(math.cos(g + u)*r*(.5 + q), y*u*(.6 + .2*(i % 3)), math.sin(g + u)*r*(.5 + q)), rz(g + 2*u), V(1, 2.6, 1)*1.7*k*nace(u, .15, .6))
    return d
def tira(t, t0, x0, x1, T_, alto=.25):
    """Algo que vuela de x0 a x1 haciendo un arco: (lugar, avance) o None."""
    u = (t - t0)/T_; return (np.asarray(x0)*(1 - u) + np.asarray(x1)*u + V(0, alto*4*u*(1 - u), 0), u) if 0 <= u < 1 else (None, u)

# ------------------------------------------------------------------------------ la seguidilla: una mano y después la otra
def _ataque1():
    """La derecha tajea de afuera hacia adentro con la daga al revés; la izquierda entra derecho, a fondo."""
    a = GU(cadera=(-.020, -.150, -.030), giro=(4, -44, 0), torso=(4, -20, 0), **AR(((.300, 1.060, .560), (-.35, .55, .75), (-.1, -.7, .6)), ((.620, 1.420, .180), (.60, .35, -.72), (.30, .20, .90), 1)))
    g = GU(cadera=(.030, -.180, .080), giro=(12, 6, 0), torso=(16, 18, -4), cabeza=(2, 0, 0), grune=(.8, .8), boca=9, **AR(((.460, 1.060, .420), (.10, .55, .82), (.2, -.7, .6)), ((.100, 1.170, .860), (.82, .10, .56), (-.72, -.10, .68), 1)))
    s = con(g, torso=(17, 30, -5), boca=4, **AR(((.500, 1.050, .300), (.30, .45, .80), (.2, -.7, .6)), ((-.300, 1.060, .560), (.45, -.05, .90), (-.92, -.10, .30), 1)))
    b = GU(cadera=(.020, -.190, .000), giro=(8, 12, 0), torso=(10, 26, 0), grune=(.4, .4), **AR(((.560, 1.080, .060), (-.15, .12, .98), (.1, -1, .1)), ((.060, 1.140, .680), (.88, .10, .45), (-.4, .1, .9), 1)))
    e = GU(cadera=(0, -.205, .150), giro=(14, -20, 0), torso=(17, -30, 3), cabeza=(3, 0, 0), pieD=PD(.060, .400), pieI=PI(-.110, -.240, 0, 34), grune=(1, 1), boca=15, **AR(((.050, 1.190, .960), (-.04, .06, 1.0), (.1, -1, 0)), ((.420, 1.120, .260), (.85, .1, .5), (-.1, .2, .95), 1))); f = con(e, cadera=(0, -.20, .13), torso=(15, -26, 3), boca=5)
    return claves([(0, G0()), (.065, a), (G1, g), (.215, s), (.385, b), (G2, e), (.575, f), (TG, G0())])
def _ataque2():
    """La derecha sube de abajo; la izquierda baja en diagonal."""
    a = GU(cadera=(-.020, -.250, -.010), giro=(14, -40, 0), torso=(20, -14, 6), **AR(((.340, 1.080, .560), (-.35, .55, .75), (-.1, -.7, .6)), ((.560, .700, .160), (.40, -.55, -.72), (.2, -.75, .6), 1)))
    g = GU(cadera=(.020, -.110, .070), giro=(2, 2, 0), torso=(2, 16, 4), cabeza=(-3, 0, 0), grune=(.8, .8), boca=9, **AR(((.480, 1.040, .380), (.15, .5, .85), (.2, -.7, .6)), ((.130, 1.260, .860), (.70, -.62, .34), (-.20, .55, .82), 1)))
    s = con(g, torso=(-3, 26, 7), cabeza=(-6, 0, 0), boca=4, **AR(((.500, 1.000, .300), (.3, .4, .85), (.2, -.7, .6)), ((-.040, 1.640, .560), (.55, -.70, .45), (-.2, .82, .5), 1)))
    b = GU(cadera=(.020, -.100, -.010), giro=(2, 10, 0), torso=(-2, 26, -3), grune=(.5, .5), **AR(((.560, 1.640, .160), (.35, .80, -.48), (-.1, .5, .85)), ((.250, 1.240, .520), (.86, -.2, .45), (-.1, .3, .95), 1)))
    e = GU(cadera=(-.010, -.230, .110), giro=(16, -16, 0), torso=(22, -24, 3), cabeza=(-2, 0, 0), pieD=PD(.060, .360), grune=(1, 1), boca=15, **AR(((-.020, .960, .860), (-.55, -.30, .78), (-.35, -.86, .30)), ((.480, 1.120, .240), (.85, .1, .5), (-.1, .2, .95), 1))); f = con(e, boca=4, torso=(22, -34, 3), **AR(((-.300, .800, .560), (-.88, -.35, .30), (-.2, -.7, -.6)), ((.500, 1.110, .220), (.85, .1, .5), (-.1, .2, .95), 1)))
    return claves([(0, G0()), (.065, a), (G1, g), (.215, s), (.385, b), (G2, e), (.575, f), (TG, G0())])
def _ataque3():
    """El remate: tajea, da una vuelta en el aire y cae con las dos en cruz."""
    a = GU(cadera=(-.020, -.190, -.030), giro=(6, -46, 0), torso=(6, -22, 0), **AR(((.300, 1.060, .560), (-.35, .55, .75), (-.1, -.7, .6)), ((.640, 1.300, .140), (.60, .10, -.78), (.30, .10, .90), 1)))
    g = GU(cadera=(.030, -.180, .070), giro=(10, 8, 0), torso=(14, 20, -4), grune=(.8, .8), boca=9, **AR(((.520, 1.080, .360), (.35, .4, .82), (.2, -.7, .6)), ((.060, 1.140, .840), (.82, .02, .56), (-.72, 0, .68), 1)))
    v = GU(raiz=(0, .300, .020), cadera=(0, -.030, 0), giro=(2, 0, 0), torso=(4, 0, 0), cabeza=(2, 0, 0), pieD=pie(.060, .170, .050, 0, 10, 40, 0, .9), pieI=pie(-.060, .260, .060, 0, -14, 34, 0, .9), grune=(.8, .8), boca=6, viento=.8, **AR(((.700, 1.330, .160), (.92, .20, .30), (-.3, .1, .95)), ((.700, 1.330, .160), (.92, .10, -.30), (.3, .1, .95), 1)))
    w = con(v, raiz=(0, .260, .06), torso=(-10, 0, 0), **AR(((.420, 1.780, .180), (.35, .85, -.40), (0, .4, .9)), ((.420, 1.780, .180), (.55, .70, -.45), (0, -.4, -.9), 0)))
    e = GU(cadera=(0, -.340, .060), giro=(22, 0, 0), torso=(28, 0, 0), cabeza=(-14, 0, 0), pieD=PD(.110, .200, 0, 18), pieI=PI(-.120, -.160, 0, 20, -30), **IRA, boca=20, viento=.7, **AR(((-.040, .860, .860), (-.62, -.42, .66), (-.3, -.85, -.1)), ((-.040, .930, .930), (-.62, -.42, .66), (-.3, -.85, -.1), 0)))
    f = con(e, cadera=(0, -.360, .050), boca=8, **AR(((-.200, .760, .800), (-.88, -.25, .40), (-.2, -.8, -.5)), ((-.200, .820, .860), (-.88, -.25, .40), (-.2, -.8, -.5), 0)))
    return claves([(0, G0()), (.060, a), (G1, g), (.26, v), (.41, w), (G2, e), (.575, f), (.66, con(f, cadera=(0, -.32, .03), boca=2)), (TG, G0())], suma=giro_(.15, .44, 1, .04))
def fx_ataque1(t, W, pos): return junta(brillo(W, pos, t, G1 - .03, 'I', k=.8), brillo(W, pos, t, G2 - .03, 'D'))
def fx_ataque3(t, W, pos): return junta(brillo(W, pos, t, G1 - .03, 'I', k=.8), brillo(W, pos, t, G2 - .03, 'D', k=1.3), polvo(t, .49, V(.0, .05, .15), 6, .7, .40, base=0, abre=.55))
def _zarpazo(l):
    sg = 1 if l == 'D' else -1; o = 'I' if l == 'D' else 'D'; br = lambda q, c: HOM[q] + (np.array(c, float) - HOM[q])*KB; gd = {'mano' + o: palma(o, br(o, (-sg*.300, 1.130, .560)), (sg*.15, .80, .58), (sg*.3, -.5, .8), .45, 'T', polo=(1.0, -.9, -.2))}; pp = lambda c, d, n, ci=.38, po=(1.0, .1, -.4): {'mano' + l: palma(l, br(l, c), d, n, ci, 'R', polo=po, pulgar=.3)}
    a = GL(cadera=(sg*-.02, -.120, -.040), giro=(0, 10 + sg*20, 0), torso=(-2, sg*20, sg*-5), cabeza=(3, 0, 0), **pp((sg*.640, 1.560, .180), (sg*.10, .85, .50), (0, -.4, 1), po=(1.0, .1, -.5)), **gd, grune=(.4, .6)); g = GL(cadera=(sg*.03, -.165, .095), giro=(8, 10 - sg*14, 0), torso=(11, -sg*20, sg*4), cabeza=(5, 0, 0), pieI=pie(-.050, 0, .300, 0, -10), pieD=pie(.085, 0, -.220, 40, 32), **pp((sg*.020, 1.080, .820), (-sg*.45, -.35, .80), (-sg*.5, -.75, -.3), .50), **gd, grune=(1, 1), boca=13); s = con(g, torso=(11, -sg*24, sg*4), **pp((-sg*.240, .910, .680), (-sg*.80, -.45, .30), (-sg*.3, -.6, -.7), .45), boca=7)
    return a, g, s
def _zarpazos(orden): (a1, g1, s1), (a2, g2, s2) = _zarpazo(orden[0]), _zarpazo(orden[1]); return claves([(0, GL0()), (.075, a1), (.150, g1), (.215, s1), (.385, a2), (.500, g2), (.565, s2), (TG, GL0())])


# ------------------------------------------------------------------------------ Dagas
def doble_punalada():
    """Una y otra, tan seguidas que suenan como una."""
    b = dict(pieD=PD(.060, .380), pieI=PI(-.110, -.240, 0, 32), **IRA)
    a = GU(cadera=(0, -.200, -.040), giro=(10, -36, 0), torso=(8, -10, 0), **AR(((.540, 1.030, .040), (-.1, .1, 1), (.1, -1, 0)), ((.540, 1.080, .040), (-.1, .1, 1), (.1, -1, 0), 0)))
    g = GU(cadera=(0, -.200, .130), giro=(14, -16, 0), torso=(16, -34, 0), boca=12, **b, **AR(((.040, 1.150, .980), (-.10, .10, 1.0), (.1, -1, 0)), ((.500, 1.080, .060), (-.1, .1, 1), (.1, -1, 0), 0)))
    h = GU(cadera=(0, -.200, .150), giro=(14, 14, 0), torso=(16, 36, 0), boca=17, **b, **AR(((.480, 1.060, .140), (0, .1, 1), (.1, -1, 0)), ((.040, 1.210, .980), (-.10, .04, 1.0), (.1, -1, 0), 0)))
    x = con(h, giro=(8, 0, 0), torso=(10, 0, 0), boca=6, **AR(((.660, 1.060, .480), (.80, .25, .52), (.4, -.4, .8)), ((.660, 1.100, .480), (.80, .25, .52), (.4, -.4, .8), 0)))
    return golpe('Doble_punalada', .80, [(.09, a), (.20, g), (.262, con(g, torso=(15, -28, 0))), (.35, h), (.41, con(h, boca=9)), (.52, x)], (.20, .35), fx=lambda t, W, pos: junta(brillo(W, pos, t, .17, 'D', k=1.2), brillo(W, pos, t, .32, 'I', k=1.2)))
def abanico_de_dagas():
    """Saca de la bandolera seis cuchillos entre los dedos, gira y los suelta para todos lados."""
    a = GU(cadera=(0, -.230, 0), giro=(10, -10, 0), torso=(18, -10, 0), cabeza=(8, 0, 0), **AR(((-.040, 1.180, .600), (-.78, .28, .56), (-.3, -.2, .9)), ((-.040, 1.100, .670), (-.74, .28, .60), (-.3, -.2, .9), 0)))
    g = GU(raiz=(0, .110, 0), cadera=(0, -.070, 0), giro=(0, 0, 0), torso=(-4, 0, 0), cabeza=(-3, 0, 0), pieD=pie(.080, .060, .100, 0, 16, 26, 0, .7), pieI=pie(-.090, .100, -.060, 0, -20, 34, 0, .7), **IRA, boca=16, viento=1.0, **AR(((.780, 1.270, .160), (.92, .20, .32), (.2, -.5, .85)), ((.780, 1.270, .160), (.92, .20, .32), (.2, -.5, .85), 0)))
    c = GU(cadera=(0, -.330, 0), giro=(16, -10, 0), torso=(22, -6, 0), cabeza=(-10, 0, 0), pieD=PD(.120, .180, 0, 20), pieI=PI(-.130, -.200, 0, 12), sonrie=(.2, .8), viento=.5, **AR(((.740, .960, -.120), (.60, .25, -.75), (.2, -.9, .2)), ((.740, .960, -.120), (.60, .25, -.75), (.2, -.9, .2), 0)))
    def fx(t, W, pos):
        if t < .05 or t >= .20: return {}
        k = suave((t - .05)/.06); return {f'DagaX{i}': (palma_c(W, pos, l, .035, .06), lleva(Z_, uni(W['Mano' + l] @ E_['e'].ma[l]['d'] + W['Mano' + l] @ E_['e'].ma[l]['a']*(.55*j))), .9*k) for i, (l, j) in enumerate((l, j) for l in 'DI' for j in (-1, 0, 1))}
    return golpe('Abanico_de_dagas', 1.05, [(.085, a), (.20, g), (.34, con(g, boca=8)), (.52, c), (.72, con(c, viento=0))], .20, suma=giro_(.07, .46, 1, .06), fx=lambda t, W, pos: junta(fx(t, W, pos), polvo(t, .47, V(0, .05, .05), 6, .8, .4, base=0, abre=.6)))
def corte_bajo():
    """Se tira al suelo sobre una pierna y barre a la altura de los tobillos."""
    b = dict(cadera=(-.060, -.470, .020), pieD=pie(.330, 0, .420, 0, 34), pieI=pie(-.060, 0, -.040, 26, -26))
    a = GU(cadera=(-.040, -.330, -.040), giro=(16, 24, 0), torso=(26, 26, 0), cabeza=(-12, 0, 0), **AR(((.700, .620, .000), (.70, .05, -.70), (.6, -.2, .7)), ((.470, 1.150, .160), (.8, .2, -.5), (.1, .3, .9), 1)))
    g = GU(giro=(24, -14, 0), torso=(34, -14, 0), **{'cabeza': (-20, 0, 0)}, **b, **IRA, boca=13, **AR(((.120, .330, .960), (-.35, -.06, .94), (-.94, -.1, -.3)), ((.600, 1.080, -.160), (.7, .3, -.65), (.1, .3, .9), 1)))
    s = con(g, giro=(22, -34, 0), torso=(30, -34, 0), boca=5, **AR(((-.420, .400, .700), (-.95, 0, .1), (-.2, -.2, -.95)), ((.640, 1.100, -.200), (.7, .3, -.65), (.1, .3, .9), 1)))
    return golpe('Corte_bajo', .85, [(.10, a), (.20, g), (.29, s), (.46, con(s, boca=2))], .20, fx=lambda t, W, pos: junta(brillo(W, pos, t, .16, 'D', k=1.2), polvo(t, .20, V(.20, .05, .60), 5, .8, .36, base=0, abre=.6)))
T_ACE = 1.45; ACERO = (.20, .45, .70, .95)
def tormenta_de_acero():
    """Un trompo de filos: cuatro vueltas, las dagas arriba, al medio y abajo."""
    B0 = dict(cadera=(0, -.150, 0), giro=(4, 0, 0), torso=(4, 0, 0), cabeza=(2, 0, 0), pieD=pie(.080, .030, .060, 14, 14), pieI=pie(-.080, .030, -.060, 14, -14), grune=(.7, .7), cenoD=12, cenoI=12, parpadoD=.3, parpadoI=.3, viento=1.2, tela=(.5, 86))
    q = lambda y1, y2, c=0: GU(**{**B0, 'cadera': (0, -.150 + c, 0)}, **AR(((.790, y1, .120), (.95, .06, .25), (-.2, -.2, .95)), ((.790, y2, .120), (.95, -.06, -.25), (.2, .2, .95), 1)))
    a = GU(cadera=(0, -.230, 0), giro=(10, -30, 0), torso=(14, -24, 0), **AR(((-.080, 1.120, .520), (-.8, .1, .5), (-.4, -.3, .8)), ((.520, 1.050, .200), (.8, .1, -.5), (.1, .3, .9), 1)))
    c = GU(cadera=(0, -.350, 0), giro=(18, 0, 0), torso=(22, 0, 0), cabeza=(-14, 0, 0), pieD=PD(.130, .180, 0, 22), pieI=PI(-.140, -.190, 0, 10, -36), sonrie=(.3, .9), viento=.6, **AR(((.700, .960, .220), (.88, -.1, .45), (.2, -.8, .5)), ((.360, .620, .560), (.93, .1, .3), (0, -.3, .95), 1)))
    return golpe('Tormenta_de_acero', T_ACE, [(.10, a), (.20, q(1.24, 1.24)), (.45, q(1.55, 1.02, .05)), (.70, q(1.02, 1.55, -.03)), (.95, q(1.24, 1.24, .03)), (1.12, c), (1.27, con(c, viento=0))], ACERO, suma=giro_(.10, 1.08, 4, .02), fx=lambda t, W, pos: junta(*[brillo(W, pos, t, x - .04, 'DI'[i % 2], k=1.1) for i, x in enumerate(ACERO)], polvo(t, 1.05, V(0, .05, 0), 6, .9, .42, base=0, abre=.7)))
DANZA = tuple(round(.20 + .30*i, 2) for i in range(10)); T_DAN = 3.55
def danza_de_cuchillas():
    """La definitiva: diez cortes sin repetir el paso. Baila entre todos, de punta, con vueltas y saltitos, y termina de rodillas con las dagas en cruz."""
    H_ = dict(**IRA, viento=.9, tela=(.5, 84)); up = lambda x=.06, y=.12: dict(pieD=pie(x, y, .080, 0, 12, 34, 0, .8), pieI=pie(-x, y*1.5, -.020, 0, -16, 38, 0, .8))
    A = [dict(cadera=(0, -.190, .110), giro=(12, -18, 0), torso=(14, -30, 0), pieD=PD(.06, .36), **AR(((.040, 1.150, .950), (-.1, .1, 1), (.1, -1, 0)), ((.560, 1.120, .020), (.7, .3, -.6), (.1, .3, .9), 1))),
         dict(cadera=(0, -.130, .060), giro=(4, 18, 0), torso=(4, 32, 4), **AR(((.560, 1.080, .100), (.5, .3, .8), (.2, -.7, .6)), ((-.120, 1.420, .720), (.55, -.6, .55), (-.4, .7, .6), 1))),
         dict(raiz=(0, .260, 0), cadera=(0, -.020, 0), giro=(0, 0, 0), torso=(-4, 0, 0), **up(), **AR(((.780, 1.340, .120), (.92, .25, .3), (-.2, -.3, .9)), ((.780, 1.340, .120), (.92, .1, -.3), (.2, .3, .9), 1))),
         dict(cadera=(-.040, -.420, .020), giro=(20, -10, 0), torso=(28, -10, 0), pieD=pie(.300, 0, .360, 0, 30), pieI=pie(-.070, 0, -.060, 24, -28), **AR(((.020, .440, .920), (-.5, 0, .86), (-.86, -.1, -.4)), ((.640, 1.060, -.140), (.7, .3, -.65), (.1, .3, .9), 1))),
         dict(cadera=(0, -.080, .040), giro=(-4, 0, 0), torso=(-9, 0, 0), pieI=PI(-.09, -.20, 0, 34), **AR(((.380, 1.760, .420), (-.35, .80, .5), (.3, .5, .8)), ((.380, 1.760, .420), (-.35, .80, .5), (.3, .5, .8), 0)))]
    K = []
    for i, t in enumerate(DANZA): p = GU(**{**H_, 'boca': 6 + 5*(i % 3)}, **A[(i*2 + (i//5)) % 5]); K += [(t, p), (t + .085, con(p, boca=2))]
    f = GU(cadera=(0, -.440, .020), giro=(16, 0, 0), torso=(22, 0, 0), cabeza=(6, 0, 0), pieD=pie(.110, 0, .330, 0, 14), pieI=pie(-.110, 0, -.260, 46, -14), parpadoD=.9, parpadoI=.9, viento=.4, **AR(((.120, 1.100, .760), (-.62, .74, .25), (-.2, -.2, .95)), ((.120, 1.050, .830), (-.62, .74, .25), (-.2, -.2, .95), 0)))
    f2 = con(f, parpadoD=.12, parpadoI=.12, cabeza=(-6, 0, 0), sonrie=(.4, 1), viento=0)
    def suma(p, t):
        for j in range(5): giro_x = min(1, max(0, (t - (.32 + .6*j))/.24)); p['raiz_g'][1] += (360*suave(giro_x) if giro_x < 1 else 0)*(1 if j % 2 == 0 else -1)
    return golpe('Danza_de_cuchillas', T_DAN, [(.09, GU(cadera=(0, -.27, 0), torso=(18, -8, 0)))] + K + [(3.08, f), (3.20, f2), (3.36, f2)], DANZA, suma=suma, fx=lambda t, W, pos: junta(*[brillo(W, pos, t, x - .04, 'DI'[i % 2], k=1.2) for i, x in enumerate(DANZA) if abs(t - x) < .2], brillo(W, pos, t, 3.18, 'D', k=1.6, d=.3)))

# ------------------------------------------------------------------------------ Sombras
HUNDE = -2.75                                                    # así de abajo no queda ni una oreja a la vista
def paso_sombrio():
    """Se hunde en su propia sombra y sale detrás del otro, daga por delante. El juego lo corre a los 0,20."""
    a = GU(cadera=(0, -.300, 0), giro=(12, -10, 0), torso=(22, 0, 0), cabeza=(-6, 0, 0), sonrie=(.2, .9), **AR(((.300, 1.180, .520), (-.7, .6, .3), (0, -.3, .9)), ((.300, 1.180, .520), (.8, -.2, .5), (0, .3, .9), 1)))
    z = con(a, raiz=(0, HUNDE, 0)); g = GU(raiz=(0, -.10, 0), cadera=(0, -.110, .100), giro=(-2, -14, 0), torso=(-2, -26, 0), cabeza=(-6, 0, 0), **IRA, boca=16, viento=1.0, **AR(((.060, 1.420, .880), (-.10, .55, .83), (.1, .7, -.5)), ((.560, 1.040, .040), (.7, .2, -.6), (.1, .3, .9), 1))); h = con(g, raiz=(0, 0, 0), cadera=(0, -.160, .090), boca=6, torso=(6, -30, 0), viento=.3)
    return golpe('Paso_sombrio', .95, [(.055, a), (.165, z), (.205, z), (.275, g), (.36, h), (.55, con(h, boca=2))], .20, de='sombra', fx=lambda t, W, pos: jirones(t, .22, V(0, .1, .05), 6, .6, .5, 1.5))
def invisible():
    """Se cruza las dagas delante de la cara, cierra un ojo y se borra."""
    a = GU(cadera=(0, -.130, -.010), giro=(2, -14, 0), torso=(4, -4, 0), cabeza=(3, 0, 0), parpadoD=.10, parpadoI=.10, **AR(((.120, 1.360, .660), (-.55, .80, .15), (-.2, -.1, .97)), ((.120, 1.320, .720), (-.55, .80, .15), (-.2, -.1, .97), 0))); b = con(a, parpadoI=1, sonrie=(.6, 1), cabeza=(3, 0, 8), cejaD=.12); c = GU(cadera=(0, -.310, 0), giro=(14, -20, 0), torso=(20, -6, 0), cabeza=(-8, 16, 0), parpadoD=.2, parpadoI=.2, viento=.4, orejaD=(-8, 0, 14), orejaI=(-8, 0, 14)); d = con(c, cabeza=(-8, -18, 0))
    return golpe('Invisible', 1.30, [(.10, a), (.20, a), (.32, b), (.50, b), (.70, c), (.84, c), (.98, d), (1.10, d)], .01, de='sombra', fx=lambda t, W, pos: junta(jirones(t, .06, V(0, .2, .05), 6, .9, .55, 1.5), brillo(W, pos, t, .30, 'D', k=1.2, d=.3)))
def garra_sombria():
    """Tres dedos abiertos y un manotazo de abajo arriba a la altura de los ojos; la sombra pone el resto."""
    a = GU(cadera=(-.030, -.250, -.030), giro=(12, -40, 0), torso=(16, -20, 6), **AR(((.360, 1.100, .540), (-.35, .5, .8), (-.1, -.7, .6)), ((.640, .760, .020), (.3, -.5, -.8), (.3, -.7, .6), 1))); g = GU(cadera=(.030, -.120, .100), giro=(2, 10, 0), torso=(2, 24, 5), cabeza=(-4, 0, 0), pieI=pie(-.070, 0, .260, 0, -10), pieD=pie(.080, 0, -.120, 30, 30), **IRA, boca=18, viento=.6, **AR(((.580, 1.000, .160), (.4, .2, .9), (.2, -.7, .6)), ((.080, 1.420, .900), (.55, -.62, -.45), (-.25, .35, .90), 1))); s = con(g, torso=(-4, 34, 8), boca=7, **AR(((.600, .980, .120), (.4, .2, .9), (.2, -.7, .6)), ((-.160, 1.780, .520), (.45, -.80, .10), (-.35, .75, .55), 1)))
    return golpe('Garra_sombria', .85, [(.095, a), (.20, g), (.285, s), (.47, con(s, boca=2, viento=0))], .20, de='garra', fx=lambda t, W, pos: jirones(t, .16, pos['ManoI'], 6, .5, .18, .5, .9))
def emboscada():
    """Se deshace en humo; cuando el otro lo busca, le cae de arriba con las dos dagas al revés."""
    a = GU(cadera=(0, -.330, 0), giro=(18, 0, 0), torso=(28, 0, 0), cabeza=(-8, 0, 0), **AR(((.400, .820, .420), (.8, .1, .5), (0, -.5, .85), 1), ((.400, .820, .420), (.8, .1, .5), (0, -.5, .85), 1)))
    z = con(a, raiz=(0, HUNDE, 0)); al = dict(pieD=pie(.080, .330, .060, 0, 14, 44, 0, 1), pieI=pie(-.080, .400, .000, 0, -16, 52, 0, 1))
    v = GU(raiz=(0, .900, -.120), cadera=(0, 0, 0), giro=(12, 0, 0), torso=(-8, 0, 0), cabeza=(14, 0, 0), **al, **IRA, boca=20, viento=.4, tela=(.12, 40), **AR(((.300, 1.800, .260), (.15, .62, -.75), (0, .7, .7), 1), ((.300, 1.800, .260), (.15, .62, -.75), (0, .7, .7), 1)))
    g = GU(raiz=(0, .100, .060), cadera=(0, -.280, .080), giro=(22, 0, 0), torso=(30, 0, 0), cabeza=(-12, 0, 0), pieD=PD(.130, .220, 0, 22), pieI=PI(-.130, -.080, 0, 14, -26), **IRA, boca=14, viento=.5, tela=(.12, 40), **AR(((.170, 1.020, .880), (-.05, -.80, .58), (0, .35, .9), 1), ((.170, 1.020, .880), (-.05, -.80, .58), (0, .35, .9), 1))); h = con(g, raiz=(0, 0, .060), cadera=(0, -.400, .060), torso=(34, 0, 0), cabeza=(-18, 0, 0), boca=5, viento=.2, **AR(((.180, .800, .800), (-.05, -.86, .50), (0, .35, .9), 1), ((.180, .800, .800), (-.05, -.86, .50), (0, .35, .9), 1)))
    return golpe('Emboscada', 1.10, [(.055, a), (.120, z), (.140, z), (.162, v), (.215, g), (.30, h), (.56, con(h, boca=1)), (.80, GU(cadera=(0, -.2, 0)))], .20, de='sombra', fx=lambda t, W, pos: junta(jirones(t, .15, V(0, 1.0, .05), 6, .6, .6, .6), polvo(t, .27, V(0, .05, .10), 6, .8, .42, base=0, abre=.7)))
def mil_sombras():
    """Clava la mirada, abre los brazos, y la sombra que tiene en el suelo se levanta tres veces."""
    a = GU(cadera=(0, -.260, .010), giro=(16, 0, 0), torso=(24, 0, 0), cabeza=(10, 0, 0), parpadoD=.9, parpadoI=.9, **AR(((-.040, 1.120, .620), (-.8, .18, .57), (-.2, -.2, .95)), ((-.040, 1.050, .690), (-.8, .18, .57), (-.2, -.2, .95), 0)), pieD=pie(.110, 0, .060, 0, 22), pieI=pie(-.110, 0, -.030, 0, -24))
    g = GU(raiz=(0, .060, 0), cadera=(0, -.010, -.010), giro=(-6, 0, 0), torso=(-14, 0, 0), cabeza=(-10, 0, 0), parpadoD=-.05, parpadoI=-.05, pupila=.002, cenoD=14, cenoI=14, grune=(1, 1), boca=20, viento=1.6, tela=(.3, 88), colaF=(.8, 0, 0, 0), eriza=.6, pieD=pie(.120, .030, .050, 16, 24, 10), pieI=pie(-.120, .030, -.040, 16, -24, 10), **AR(((.740, 1.560, .180), (.55, .82, .15), (.2, -.2, .95)), ((.740, 1.560, .180), (.55, .82, .15), (.2, -.2, .95), 0)))
    h = con(g, raiz=(0, 0, 0), cadera=(0, -.050, 0), pieD=pie(.120, 0, .060, 0, 24), pieI=pie(-.120, 0, -.050, 0, -24), boca=9, viento=.9); k_ = GU(cadera=(0, -.190, .060), giro=(8, -10, 0), torso=(10, -8, 0), cabeza=(0, 0, 0), **IRA, boca=14, eriza=.3, **AR(((.160, 1.260, .920), (-.05, .05, 1.0), (.1, -1, 0)), ((.560, 1.120, .100), (.7, .2, -.6), (.1, .3, .9), 1)))
    return golpe('Mil_sombras', 1.60, [(.10, a), (.20, g), (.36, h), (.80, h), (1.00, k_), (1.28, con(k_, boca=3))], .20, de='sombra', suma=tiembla(.30, .80, .7), fx=lambda t, W, pos: jirones(t, .16, V(0, .1, 0), 6, 1.0, .8, 1.7, 1.2))

# ------------------------------------------------------------------------------ Trucos
def dagas_envenenadas():
    """Raspa una hoja con la otra, mira cómo gotea y se relame."""
    X_ = lambda s=0.0: AR(((.060 + s, 1.170, .700), (-.62, .74, .20), (-.2, -.2, .95)), ((.060 + s, 1.120, .770), (-.62, .74, .20), (-.2, -.2, .95), 0)); a = GU(cadera=(0, -.120, 0), giro=(4, -10, 0), torso=(6, -4, 0), cabeza=(9, 0, 0), parpadoD=.35, parpadoI=.35, **X_(-.06)); b = con(a, **X_(.22), grune=(.6, .6), boca=5); c = GU(cadera=(0, -.090, -.010), giro=(0, -14, 0), torso=(-2, -8, 0), cabeza=(0, 16, -8), parpadoD=.30, parpadoI=.42, sonrie=(.7, 1), cenoD=6, cenoI=6, **AR(((.330, 1.300, .640), (-.10, .96, .22), (-.6, -.1, .8)), ((.520, 1.000, .240), (.84, -.1, .5), (-.1, .2, .95), 1))); d = GU(cadera=(0, -.200, .060), torso=(14, -14, 0), **IRA, boca=9)
    def suma(p, t): k = campana(t, .78, .16); p['lengua'][0] += 1.2*k; p['lengua'][1] -= .4*k; p['boca'][0] += 6*k
    return golpe('Dagas_envenenadas', 1.40, [(.10, a), (.20, b), (.30, a), (.40, b), (.60, c), (.96, c), (1.14, d)], .01, de='hojas', suma=suma)
def bomba_de_humo():
    """La saca del cinto, la revienta contra el suelo y ya se está riendo."""
    a = GU(cadera=(0, -.090, -.020), giro=(-2, -34, 0), torso=(-6, -20, 0), cabeza=(6, 0, 0), **AR(((.420, 1.060, .480), (.2, .5, .85), (.1, -.7, .6)), ((.520, 1.700, .160), (.6, .5, -.6), (0, .5, .85), 1))); g = GU(cadera=(0, -.290, .050), giro=(16, 6, 0), torso=(26, 16, 0), cabeza=(-6, 0, 0), grune=(.8, .8), boca=14, **AR(((.600, 1.040, .160), (.5, .3, .8), (.2, -.7, .6)), ((.160, .640, .840), (.90, .28, .20), (0, -.75, .65), 1))); h = GU(raiz=(0, 0, -.060), cadera=(0, -.230, -.090), giro=(6, -20, 0), torso=(12, -6, 0), cabeza=(-2, 0, -6), sonrie=(1, 1), feliz=1.0, boca=9, **AR(((.180, 1.440, .620), (-.86, .30, .40), (-.2, -.3, .9)), ((.560, 1.000, .200), (.8, .1, .5), (-.1, .2, .95), 1)))
    def fx(t, W, pos):
        if t < .05: return {}
        if t < .175: return {'Bomba': (palma_c(W, pos, 'I', .070, .02), W['ManoI'], suave((t - .05)/.05))}
        x, u = tira(t, .175, fijo('bo', t, .175, palma_c(W, pos, 'I', .070, .02)), V(-.05, .08, .95), .045, .0); return {'Bomba': (x, rx(12*t), 1.0)} if x is not None else {}
    return golpe('Bomba_de_humo', 1.00, [(.11, a), (.185, g), (.25, con(g, cadera=(0, -.31, .05))), (.44, h), (.74, con(h, cabeza=(-2, 0, 4), boca=5))], .20, de='bomba', fx=fx)
def saco_de_pimienta():
    """Un sacudón del saco a la cara del otro, y él se tapa la nariz con la bufanda y mira para otro lado."""
    a = GU(cadera=(0, -.140, -.040), giro=(2, 20, 0), torso=(4, 24, 0), cabeza=(2, -10, 0), **AR(((.620, 1.000, .000), (.5, .2, -.85), (.2, -.6, .8), 1), ((.360, 1.120, .420), (.84, -.1, .5), (-.1, .2, .95), 1))); g = GU(cadera=(0, -.170, .110), giro=(8, -22, 0), torso=(10, -28, 0), cabeza=(0, 0, 0), pieD=PD(.06, .34), grune=(.6, .6), boca=12, **AR(((.060, 1.340, .920), (.6, .5, -.6), (-.1, .55, .82), 1), ((.500, 1.080, .220), (.84, -.1, .5), (-.1, .2, .95), 1))); s = con(g, torso=(12, -36, 0), **AR(((-.200, 1.300, .800), (.5, .5, -.7), (-.7, .3, .65), 1), ((.500, 1.080, .220), (.84, -.1, .5), (-.1, .2, .95), 1)))
    h = GU(cadera=(-.020, -.180, -.060), giro=(2, -40, 0), torso=(8, -14, -4), cabeza=(6, -46, -8), parpadoD=1, parpadoI=1, parpB=(.6, .6), orejaD=(14, 26, 0), orejaI=(14, 26, 0), **AR(((.620, 1.080, .260), (.7, .3, .6), (.1, -.7, .6)), ((.140, 1.470, .560), (.90, .10, .40), (-.2, .3, .92), 1)))
    def suma(p, t): k = campana(t, .74, .10); mas(p, cabeza=(9*k, 0, 0), torso=(5*k, 0, 0), nariz=-5*k, respira=1.2*k)
    def fx(t, W, pos):
        if t < .05: return {}
        if t < .34: q = palma_c(W, pos, 'D', .075, .02); return {'Saco': (q, W['ManoD'] @ rx(-1.2), .95*suave((t - .05)/.05)*(1 - suave((t - .27)/.07)))}
        return {}
    return golpe('Saco_de_pimienta', 1.15, [(.11, a), (.20, g), (.285, s), (.50, h), (.92, h)], .20, de='saco', suma=suma, fx=fx)
def cascabel_trampa():
    """Lo deja en el suelo con dos dedos, sin que suene, y pide silencio."""
    b = dict(cadera=(0, -.460, .040), pieD=PD(.120, .240, 0, 16), pieI=PI(-.120, -.180, 0, 36, -26)); a = GU(cadera=(0, -.300, .010), giro=(16, -6, 0), torso=(26, 4, 0), cabeza=(-4, 0, 0), **AR(((.560, .980, .160), (.4, .4, .8), (.2, -.7, .6)), ((.260, .760, .620), (.85, .2, -.3), (0, -.6, .8), 1))); g = GU(giro=(26, 0, 0), torso=(38, 10, 0), cabeza=(-14, 0, 0), sonrie=(.2, .8), lengua=(.3, 0), **b, **AR(((.660, .820, .060), (.6, .4, .7), (.2, -.7, .6)), ((.080, .300, .920), (.92, .32, .10), (0, -.55, .83), 1)))
    h = GU(cadera=(0, -.330, -.060), giro=(10, -14, 0), torso=(14, -6, 0), cabeza=(2, 0, -9), parpadoD=.05, parpadoI=.80, sonrie=(1, .6), cejaD=.16, **AR(((.520, 1.040, .420), (.3, .4, .85), (.2, -.7, .6)), ((.010, 1.420, .640), (.90, .25, .25), (0, .55, .83), 1)))
    def fx(t, W, pos):
        if t < .05: return {}
        if t < .185: return {'Cascabel': (palma_c(W, pos, 'I', .070, .06), ry(.4), suave((t - .05)/.05))}
        x, u = tira(t, .185, fijo('ca', t, .185, palma_c(W, pos, 'I', .070, .06)), V(-.05, .08, 1.15), .05, .02); return {'Cascabel': (x, ry(.4), 1.0)} if x is not None else {}
    return golpe('Cascabel_trampa', 1.35, [(.10, a), (.195, g), (.32, g), (.60, h), (.98, con(h, cabeza=(2, 0, -5)))], .20, de='suelo', fx=fx)
def golpe_de_suerte():
    """Una puñalada con toda la suerte del mundo. Después le cae una moneda del cielo, la caza sin mirar y la muerde."""
    a = GU(cadera=(0, -.220, -.050), giro=(6, 24, 0), torso=(8, 22, 0), sonrie=(.3, .9), **AR(((.580, 1.060, -.060), (-.1, .1, 1), (.1, -1, 0)), ((.300, 1.200, .460), (.86, -.15, .45), (-.1, .25, .95), 1))); g = GU(cadera=(0, -.230, .170), giro=(14, -26, 0), torso=(18, -36, 0), pieD=PD(.050, .440), pieI=PI(-.110, -.280, 0, 40), **IRA, boca=20, viento=.9, **AR(((-.020, 1.190, 1.000), (-.05, .10, 1.0), (.1, -1, 0)), ((.560, 1.120, .040), (.8, .1, -.5), (-.1, .2, .95), 1)))
    h = GU(cadera=(0, -.080, -.010), giro=(0, -12, 0), torso=(-5, 0, 0), cabeza=(-24, -8, 0), boca=5, sonrie=(.8, 1), parpadoD=0, parpadoI=0, cenoD=-4, cenoI=-4, **AR(((.560, 1.000, .280), (.5, .2, .85), (.2, -.8, .5)), ((.460, 1.460, .440), (.90, .10, .20), (0, .85, .50), 1))); c = con(h, cabeza=(0, 10, 6), torso=(-2, 0, 0), feliz=1.0, **AR(((.560, 1.000, .280), (.5, .2, .85), (.2, -.8, .5)), ((.420, 1.420, .460), (.90, .10, .20), (0, .85, .50), 1))); m_ = con(h, cabeza=(4, 0, -6), parpadoD=.3, parpadoI=.95, boca=6, **AR(((.560, 1.000, .280), (.5, .2, .85), (.2, -.8, .5)), ((.090, 1.460, .560), (.92, .15, .10), (-.35, .45, .80), 1)))
    def fx(t, W, pos):
        d = junta(brillo(W, pos, t, .17, 'D', k=1.8, d=.24)); mano_ = lambda: palma_c(W, pos, 'I', .040, .115)
        if .50 < t < .96: u = (t - .50)/.46; d['Moneda'] = (mz(V(-.36, 3.10, .52), mano_(), u*u) + V(0, 0, 0), rx(26*t), suave(u*6))
        elif .96 <= t < 1.52: d['Moneda'] = (mano_(), W['ManoI'] @ ry(.3), 1.0 - suave((t - 1.46)/.06))
        return d
    return golpe('Golpe_de_suerte', 1.75, [(.10, a), (.20, g), (.33, con(g, boca=8, viento=.2)), (.62, h), (.94, h), (1.03, c), (1.22, m_), (1.44, m_)], .20, de='suerte', fx=fx)

# ------------------------------------------------------------------------------ cuando le pegan
T_IMP, T_IMF = .42, .72
def _impacto(): g = GU(cadera=(0, -.190, -.090), giro=(-6, -18, 0), torso=(-12, 4, 6), cabeza=(-15, 16, 12), parpadoD=.80, parpadoI=.60, cenoD=6, cenoI=6, grune=(1, .5), boca=12, orejaD=(-22, 14, 0), orejaI=(-22, 14, 0), pieI=pie(-.100, 0, -.290, 10, -48), **AR(((.480, 1.160, .480), (.1, .6, .75), (.1, -.7, .6)), ((.360, 1.290, .420), (.86, .1, .5), (-.1, .3, .95), 1))); return claves([(0, G0()), (.055, g), (.13, con(g, cabeza=(-9, 12, 8), torso=(-7, 0, 4))), (T_IMP, G0())])
def _impacto_fuerte():
    """De los que duelen: se dobla entero, se agarra la panza con el puño de la daga y sacude la cabeza."""
    g = GU(cadera=(0, -.220, -.150), giro=(12, -14, 0), torso=(26, 6, 0), cabeza=(-6, 10, 10), parpadoD=-.08, parpadoI=.05, cenoD=-8, cenoI=-8, cejaD=.2, cejaI=.2, grune=(.6, .6), boca=26, lengua=(.5, .2), orejaD=(-26, 16, 0), orejaI=(-26, 16, 0), pieD=pie(.050, .040, .160, 0, 10), pieI=pie(-.100, 0, -.300, 10, -48), eriza=.8, **AR(((.660, 1.080, .280), (.6, .3, .75), (.1, -.7, .6)), ((.180, 1.000, .520), (.90, .10, .40), (0, .1, .95), 1))); b = con(g, cadera=(0, -.180, -.110), torso=(6, -6, 0), cabeza=(8, 0, 0), parpadoD=1, parpadoI=1, grune=(1, 1), boca=0, lengua=(0, 0), pieD=PD(.060, .190, 0, 10), cenoD=11, cenoI=11, cejaD=0, cejaI=0, eriza=.2)
    def suma(p, t): k = tramo(t, .30, .58, .05, .08); p['cabeza'][1] += 20*k*math.sin(TAU*(t - .30)*7.2); p['cabeza'][2] += 6*k*math.sin(TAU*(t - .30)*7.2 + 1)
    return claves([(0, G0()), (.075, g), (.17, con(g, torso=(20, 4, 0), cadera=(0, -.18, -.17))), (.34, b), (.56, b), (T_IMF, G0())], suma=suma)
T_ATU = 1.60
def p_aturdido(t):
    """Mareado: las rodillas flojas, las dagas apuntando para cualquier lado y las estrellas encima."""
    T_ = T_ATU; a = TAU*t/T_; s, c = math.sin(a), math.cos(a); p = GU(cadera=(0, -.150, 0), giro=(4, 6, 0), torso=(12, 0, 0), cabeza=(10, 0, 0), parpadoD=.44, parpadoI=.20, cenoD=-6, cenoI=-12, grune=(0, 0), sonrie=(-.3, .3), boca=11, lengua=(.9, .6), orejaD=(8, 30, 0), orejaI=(6, 20, 0), pieD=pie(.100, 0, .100, 0, 20), pieI=pie(-.100, 0, -.090, 0, -24), colaF=(0, .7, 0, 0), cola=(0, 0, 0), **AR(((.640, .880, .240), (.45, -.45, .78), (.1, -.9, -.4)), ((.620, .900, .220), (.70, -.40, -.55), (0, -1, .1), 1)))
    mas(p, cadera=(.055*s, .012*c, .020*c), giro=(2*c, 6*s, 4*s), torso=(3*c, 5*s, -7*math.sin(a - .4)), cabeza=(6*math.cos(a - .6), 10*math.sin(a - .5), 11*math.sin(a - .7)), mirada=(11*math.cos(2*a), 8*math.sin(2*a)), manoI=mm(.05*math.sin(a - .8), .02*c, .04*c), manoD=mm(.05*math.sin(a - .6), -.02*c, .04*s)); return p
def fx_aturdido(t, W, pos): c = en_cab(W, pos, 0, .56, -.02); return {f'Estrella{i}': (c + V(.44*math.cos(g), .045*math.sin(3*g), .44*math.sin(g)), ry(-g*2) @ rx(.2), .95 + .15*math.sin(2*g)) for i in range(5) for g in (TAU*(t/T_ATU + i/5),)}
T_CAE, T_CAI, T_LEV = 1.05, 3.2, 1.10
PISO_D, PISO_I = (1, 1.020, .055, .120, .35, .02, .94, 0, 1, 0), (1, -.980, .055, .200, -.55, .02, .84, 0, 1, 0)
TUM = [-.470, 14]
def _TUMBADO(**k): return con(**{**dict(raiz=(0, 0, 0), raiz_g=(0, 0, 0), cadera=(0, TUM[0], -.050), giro=(-80, 0, TUM[1]), torso=(8, -14, -4), cabeza=(-66, 14, 0), parpadoD=1, parpadoI=1, sonrie=(-.4, .2), boca=14, lengua=(1.0, 1.0), pieD=pie(.130, .020, .600, 0, 30, -84), pieI=pie(-.150, .040, .560, 0, -34, -78), manoI=palma('I', (-.820, .080, -.420), (-.92, 0, -.35), (0, 1, 0), .30, polo=(.6, 1, 0)), manoD=palma('D', (.700, .080, -.640), (.70, 0, -.70), (0, 1, 0), .35, polo=(.6, 1, 0)), sueD=PISO_D, sueI=PISO_I, orejaD=(0, 26, 0), orejaI=(0, 26, 0), colaF=(0, 0, 1, 0), tela=(.2, 88)), **k})
def _cae():
    """Le fallan las piernas, las dagas se le escapan de las manos y cae de espaldas."""
    a = GU(cadera=(0, -.210, -.110), giro=(-10, -12, 0), torso=(-20, 6, 8), cabeza=(-22, 12, 14), parpadoD=-.05, parpadoI=-.05, cenoD=-10, cenoI=-10, cejaD=.2, cejaI=.2, boca=24, grune=(.4, .4), **AR(((.720, 1.360, .240), (.5, .6, .6), (.1, -.7, .6)), ((.740, 1.360, .180), (.7, .3, -.6), (.1, .4, .9), 1)))
    b = con(_TUMBADO(), cadera=(0, -.380, -.160), giro=(-44, 0, -6), torso=(8, 0, -4), cabeza=(-14, -6, -6), parpadoD=.30, parpadoI=.30, cenoD=-14, cenoI=-14, boca=18, lengua=(.2, 0), pieD=pie(.110, 0, .300, 0, 26, -10), pieI=pie(-.110, 0, .380, 0, -26, -20), manoI=palma('I', (-.840, .760, .200), (-.9, .2, .3), (0, -1, 0), .1), manoD=palma('D', (.840, .740, .060), (.9, .2, .3), (0, -1, 0), .2), sueD=(1, 1.060, 1.050, .240, .75, -.55, .35, 0, .4, 1), sueI=(1, -1.040, 1.120, .280, -.70, .50, .50, 0, .4, 1)); b2 = con(b, cadera=(0, -.430, -.120), giro=(-62, 0, 4), sueD=(1, 1.090, .420, .190, .55, -.80, .25, 0, .2, 1), sueI=(1, -1.050, .480, .260, -.50, -.80, .30, 0, .2, 1)); d = _TUMBADO(); r = con(d, cadera=(0, -.500, -.050), giro=(-76, 0, 6), cabeza=(-52, 14, 0), pieD=pie(.130, .110, .580, 0, 30, -66), pieI=pie(-.150, .140, .540, 0, -34, -60), sueD=(1, 1.050, .130, .150, .45, .25, .86, 0, 1, -.2), sueI=(1, -1.020, .120, .220, -.60, .22, .78, 0, 1, -.2))
    return claves([(0, G0()), (.10, a), (.26, con(a, cadera=(-.04, -.300, -.120), torso=(-14, 0, -4), cabeza=(-6, -6, -8), boca=12)), (.40, b), (.50, b2), (.58, con(d, cabeza=(-72, 14, 0))), (.70, r), (.84, d), (T_CAE, d)])
def fx_cae(t, W, pos): return junta(polvo(t, .56, V(.30, .05, -.60), 4, .9, .5, base=0, abre=.6), polvo(t, .56, V(.70, .05, .30), 4, .9, .5, base=4, abre=.6))
def p_caido(t): T_ = T_CAI; b = aire(t, T_/2); p = _TUMBADO(); mas(p, respira=1.6*b, torso=(-1.2*b, 0, 0), cola=(0, -3*seno(t, T_), -14*campana(t, 1.9, .3))); return p
def fx_caido(t, W, pos): c = en_cab(W, pos, 0, .10, .40) + V(0, .34, .10); return {f'Estrella{i}': (c + V(.30*math.cos(g), .035*math.sin(3*g), .30*math.sin(g)), ry(-g*2), .80 + .12*math.sin(2*g)) for i in range(4) for g in (TAU*(t/T_CAI + i/4),)}
def _levanta():
    """Se sienta, tantea hasta encontrar las dagas y se para sacudiéndose."""
    d = _TUMBADO(); a = con(d, cadera=(0, -.540, -.060), giro=(-30, 0, 0), torso=(22, 0, 0), cabeza=(8, 10, 0), parpadoD=.50, parpadoI=.60, boca=4, lengua=(0, 0), sonrie=(-.3, -.3), manoI=palma('I', (-.860, .160, .160), (-.5, -.3, .7), (0, -1, 0), .3, polo=(1.0, -.1, -.3)), manoD=palma('D', (.880, .160, .080), (.5, -.3, .7), (0, -1, 0), .3, polo=(1.0, -.1, -.3)), pieD=pie(.110, 0, .180, 0, 26), pieI=pie(-.110, 0, .420, 0, -26, -30))
    b = con(P0(), cadera=(0, -.340, 0), giro=(18, 0, 0), torso=(20, 0, 0), cabeza=(4, 0, 0), parpadoD=1, parpadoI=1, pieD=pie(.090, 0, -.060, 0, 24), pieI=pie(-.090, 0, .220, 0, -24), **AR(((.620, .560, .300), (.45, -.35, .80), (.1, -.9, 0)), ((.600, .580, .240), (.8, .1, -.55), (.1, -1, 0), 1))); c = con(P0(), cadera=(0, -.060, 0), torso=(-3, 0, 0), parpadoD=1, parpadoI=1)
    def suma(p, t): k = tramo(t, .56, .90, .07, .10); p['cabeza'][1] += 22*k*math.sin(TAU*(t - .56)*6.2); p['cabeza'][2] += 7*k*math.sin(TAU*(t - .56)*6.2 + 1)
    return claves([(0, d), (.24, a), (.44, b), (.66, c), (.90, con(P0(), cabeza=(-3, 0, 0))), (T_LEV, P0())], suma=suma)
T_HER = 2.2
def p_herido(t):
    """Con poca vida: encorvado, una daga colgando y la otra mano apretando las costillas."""
    T_ = T_HER; b = aire(t, T_/2); s = seno(t, T_); p = con(cadera=(-.010, -.180, -.020), giro=(12, -4, 0), torso=(21, 4, -3), cabeza=(8, 0, -5), parpadoD=.34, parpadoI=.42, cenoD=-7, cenoI=-9, sonrie=(-.5, -.6), boca=9, lengua=(.35, .25), orejaD=(12, 26, 0), orejaI=(12, 26, 0), pieD=pie(.090, 0, -.120, 0, 24), pieI=pie(-.090, 0, .070, 0, -24), colaF=(0, .85, 0, 0), **AR(((.590, .800, .260), (.40, -.62, .66), (.1, -.7, -.7), 0, 'T'), ((.140, .985, .420), (.90, -.05, .42), (0, .1, .95), 1, 'T', (1.0, -.3, -.4))))
    mas(p, cadera=(0, -.022*b, 0), torso=(-5.5*b, 0, .8*s), cabeza=(-4*b, 1.5*s, 1.2*s), boca=5*b, respira=2.6*b, cola=(0, 4*s, 0), manoD=mm(.01*s, .02*b, .015*s), parpadoD=.6*parpadeo(t, 1.7), parpadoI=.6*parpadeo(t, 1.7)); return p
T_VIC = 2.0
def _victoria():
    """Subió de nivel: tira las dos dagas al aire, dan dos vueltas y las caza cruzadas."""
    a = con(P0(), cadera=(0, -.220, 0), giro=(10, 0, 0), torso=(16, 0, 0), cabeza=(6, 0, 0), sonrie=(1, 1), parpadoD=.5, parpadoI=.5, **AR(((.520, .840, .360), (.2, .3, .93), (0, -1, .1)), ((.520, .840, .360), (.2, .3, .93), (0, -1, .1), 0)))
    g = con(P0(), raiz=(0, .110, 0), cadera=(0, .040, 0), giro=(-4, 0, 0), torso=(-9, 0, 0), cabeza=(-22, 0, 0), boca=30, sonrie=(1, 1), parpadoD=-.05, parpadoI=-.05, pieD=pie(.090, .040, -.060, 0, 24, 40), pieI=pie(-.090, .080, .060, 0, -24, 30), colaF=(1, 0, 0, 0), **AR(((.560, 1.700, .260), (.1, .5, .85), (0, .8, -.5)), ((.560, 1.700, .260), (.1, .5, .85), (0, .8, -.5), 0)))
    h = con(g, raiz=(0, 0, 0), cadera=(0, -.080, 0), pieD=pie(.100, 0, -.060, 0, 24), pieI=pie(-.100, 0, .070, 0, -24), cabeza=(-26, 0, 0), boca=16); x = con(h, cadera=(0, -.060, 0), torso=(-6, 0, 0), cabeza=(-8, 0, 7), feliz=1.0, boca=20, **AR(((.200, 1.440, .600), (-.62, .76, .10), (-.2, -.1, .97)), ((.200, 1.390, .670), (-.62, .76, .10), (-.2, -.1, .97), 0)))
    def suma(p, t):
        for i, (l, sg) in enumerate((('D', 1), ('I', -1))):
            u = (t - .36)/.64
            if 0 < u < 1: k = suave(min(1, u/.06, (1 - u)/.06)); y = 1.86 + 1.15*4*u*(1 - u) - .16*u; an = TAU*2*u; p['sue' + l][:] = (k, sg*(.46*(1 - u) + .10*u), y, .40 + .20*u, 0, math.cos(an), math.sin(an), 0, -math.sin(an), math.cos(an))
        k = tramo(t, 1.06, 1.45, .06, .10); mas(p, cabeza=(0, 0, 6*k*math.sin(TAU*(t - 1.06)*2.6)), cadera=(0, .02*k*math.sin(TAU*t*5), 0))
    return claves([(0, P0()), (.20, a), (.36, g), (.56, h), (.84, h), (1.00, x), (1.42, x), (1.66, con(P0(), sonrie=(1, .8), cabeza=(-6, 0, 4))), (T_VIC, P0())], suma=suma)
def fx_victoria(t, W, pos):
    d = {}; az = random.Random(9)
    for i in range(6):
        g, r = TAU*i/6 + .3, az.uniform(.75, 1.05); u = (t - .40 - .03*i)/1.05
        if 0 < u < 1: q = 1 - (1 - min(1, u*2.2))**2; d[f'Estrella{i}'] = (V(math.cos(g)*r*q, 1.55 + .75*q + .35*math.sin(g) - .55*u*u, math.sin(g)*r*q), ry(3*u + g), 1.5*nace(u, .12, .35))
    return d

HABILIDADES = (doble_punalada, abanico_de_dagas, corte_bajo, tormenta_de_acero, danza_de_cuchillas, paso_sombrio, invisible, garra_sombria, emboscada, mil_sombras, dagas_envenenadas, bomba_de_humo, saco_de_pimienta, cascabel_trampa, golpe_de_suerte)
for _n in ('Ataque1', 'Ataque2', 'Ataque3'): SALE[_n] = ((G1, G2), 'hoja')
def clips():
    GG, KK, II = ('G', 'G'), ('K', 'K'), ('I', 'I')
    return [('Ataque1', TG, _ataque1(), fx_ataque1, 60, GG), ('Ataque2', TG, _ataque2(), fx_ataque1, 60, GG), ('Ataque3', TG, _ataque3(), fx_ataque3, 60, GG), ('Zarpazo1', TG, _zarpazos('ID'), None, 60, KK), ('Zarpazo2', TG, _zarpazos('DI'), None, 60, KK)] + [f() for f in HABILIDADES] + [
            ('Impacto', T_IMP, _impacto(), None, 60, GG), ('Impacto_fuerte', T_IMF, _impacto_fuerte(), None, 60, GG), ('Aturdido_loop', T_ATU, p_aturdido, fx_aturdido, 30, '-'), ('Cae', T_CAE, _cae(), fx_cae, 60, ('G', '-')), ('Caido_loop', T_CAI, p_caido, fx_caido, 30, '-'), ('Levanta', T_LEV, _levanta(), None, 30, ('-', 'I')), ('Herido_loop', T_HER, p_herido, None, 30, '-'), ('Victoria', T_VIC, _victoria(), fx_victoria, 30, II)]
