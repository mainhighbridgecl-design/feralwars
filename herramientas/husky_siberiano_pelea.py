"""El Husky siberiano jugable, peleando de Ninja: la seguidilla de ninjatō, los copos que lanza de lejos, los zarpazos cuando no lleva arma, una animación para cada habilidad y lo
que le pasa cuando le pegan.

Los segundos salen del juego (lanzador.gd, golpe_arma.gd, ninja.gd), los mismos para todos: el golpe normal entra a los 0,32 s; las habilidades de arma, a los 0,20; Corte rápido pega a
los 0,20 y 0,35; Clones cuatro veces cada 0,20; Danza de la luna seis veces cada 0,33 y Lluvia de mil estrellas doce cada 0,25, las dos desde los 0,20. Todos salen de Guardia y vuelven a
Guardia.

Cómo pelea: callado, con la máscara arriba. Un solo gesto, corto y perfecto, y quieto después, esperando que alguien lo haya visto. Pelea con lo que había en el trineo: la cuerda roja,
un clavo hecho kunai, los copos de acero, el sapo del frasco y Don Tronco, que recibe los golpes por él y nunca se queja.
"""
from husky_siberiano_clips import *
import husky_siberiano_clips as C
from golden_retriever_hembra_pelea import _salta as _salta_

TG = .80                                                                                                                # lo que dura un golpe normal
FUERZA = dict(masc=1.0, boca=0, cenoD=20, cenoI=20, cejaD=-.06, cejaI=-.06, parpadoD=.30, parpadoI=.30, sonrie=(0, 0), parpB=(0, 0), dobla=(0, 0), gola=.18)
CALMA = dict(masc=1.0, boca=0, cenoD=6, cenoI=6, cejaD=0, cejaI=0, parpadoD=.98, parpadoI=.98, sonrie=(0, 0), dobla=(0, 0))                                            # después del golpe: los ojos cerrados
OYE = dict(boca=12, masc=0, lengua=(0, 0), cenoD=-13, cenoI=-13, cejaD=.10, cejaI=.10, sonrie=(-.4, -.4), grune=(0, 0), parpB=(0, 0))
ORGULLO = dict(masc=0, boca=0, sonrie=(1, .7), parpB=(.4, .4), cejaD=.06, cejaI=.02, cenoD=4, cenoI=8, parpadoD=.40, parpadoI=.40)

# ------------------------------------------------------------------------------ lo que suelta: nieve, hielo, burbujas, humo y anillos
def _salta(nom, N, t, t0, c, n, r, dura, base, sem, sube, e, cae=1.9, demora=.08): return _salta_(nom, N, t, t0, c, n, r, dura, base, sem, sube, e, cae, demora)
def copitos(t, t0, c, n=8, r=1.0, dura=.85, base=0, sem=5, sube=.45, e=1.25): return _salta('Copito', 12, t, t0, c, n, r, dura, base, sem, sube, e, .95)
def nieve(t, t0, c, n=8, r=.7, dura=.55, base=0, sem=7, sube=1.0, e=1.7): return _salta('Nieve', 12, t, t0, c, n, r, dura, base, sem, sube, e, 2.4, .03)
def hielo(t, t0, c, n=6, r=.8, dura=.55, base=0, sem=9, sube=.9, e=1.1): return _salta('Esquirla', 8, t, t0, c, n, r, dura, base, sem, sube, e, 2.1, .03)
def burbujas(t, t0, c, n=6, r=.5, dura=.80, base=0, sem=3, sube=.55, e=1.0): return _salta('Burbuja', 8, t, t0, c, n, r, dura, base, sem, sube, e, .35, .18)
def humitos(t, t0, c, n=6, r=.6, dura=.60, base=0, sem=11, sube=.35, e=1.6): return _salta('Humito', 8, t, t0, c, n, r, dura, base, sem, sube, e, .12, .05)
def anillos(t, t0, c, n=1, R_=I3, r0=.5, r1=4.0, dura=.50, cada=.10, base=0):
    d = {}
    for i in range(n):
        u = (t - t0 - cada*i)/dura
        if 0 < u < 1: d[f'Anillo{base + i}'] = (np.asarray(c, float), R_, (r0 + (r1 - r0)*(1 - (1 - u)**2))*min(1, (1 - u)*3))
    return d
PLANO = rx(math.pi/2)                                                                                                   # un anillo o una luna, acostados
def al_suelo(x): return np.asarray(x, float)*V(1, 0, 1) + V(0, .04, 0)
def lunazo(t, t0, c, R_, r=1.0, dura=.22, i=0, gira=0.0, crece=.25):
    """La luna que deja el tajo: aparece entera y se afina."""
    u = (t - t0)/dura
    if not 0 < u < 1: return {}
    return {f'Luna{i}': (np.asarray(c, float), R_ @ rz(gira*u), r*(1 + crece*u)*(np.array([1, 1, 1.0]))*min(1, u*8, (1 - u)*2.2))}
def vuela(t, a, b, p0, p1, i=0, vueltas=5.0, plano=I3, arco=0.0, e=1.0, nom='CopoF'):
    """Un copo (u otra cosa) que vuela girando de p0 a p1 entre los segundos a y b."""
    u = (t - a)/(b - a)
    if not 0 < u < 1: return {}
    p = mz(np.asarray(p0, float), np.asarray(p1, float), u) + Y*arco*4*u*(1 - u); return {f'{nom}{i}': (p, plano @ rz(TAU*vueltas*u), e*min(1, u*12, (1 - u)*6))}

# ------------------------------------------------------------------------------ la seguidilla con la espada
def COPO(p, a, d, **k): return mano(p, a, d, .62, k.get('w', 'R'), polo=k.get('polo', (1.0, -.6, -.4)))
ATRAS_D = COPO((.560, .960, -.140), (-.20, .55, .80), (.20, -.85, -.30), polo=(.8, .1, -1))                              # la otra mano, escondida atrás
def _ataque1():
    """El primero: de arriba a la derecha hasta abajo a la izquierda, un solo tajo, y la espada se queda donde terminó."""
    a = GU(cadera=(-.040, -.110, -.070), giro=(0, -40, 0), torso=(-4, -16, 5), cabeza=(4, 42, -4), pieD=PZ(.110, .170, 14, y=.02), pieI=PZ(-.150, -.230, -58), manoD=COPO((.420, 1.020, .420), (-.30, .72, .60), (-.4, .35, .82)), **espada((-.520, 1.360, -.080), (-.50, .72, -.50), (-.4, .1, .9), d=(.10, .60, .70), polo=(1.0, .15, -.5)))
    b = GU(cadera=(-.005, -.140, .020), giro=(6, -18, 0), torso=(6, -4, 0), cabeza=(2, 18, 0), pieD=PZ(.115, .260, 14), pieI=PZ(-.150, -.215, -50, talon=16), **espada((-.360, 1.330, .360), (-.30, .82, .48), (.45, -.40, .80), d=(.35, .30, .88), polo=(1.0, .05, -.5)), **FUERZA)
    g = GU(cadera=(.035, -.215, .090), giro=(11, 10, 0), torso=(16, 16, -4), cabeza=(-6, -18, 3), pieD=PZ(.120, .330, 14), pieI=PZ(-.150, -.205, -38, talon=44), manoD=ATRAS_D, **espada((-.060, .980, .590), (.36, -.22, .90), (.72, -.55, -.35), d=(.55, -.20, .80), polo=(1.0, -.20, -.45)), **FUERZA)
    h = con(g, cadera=(.045, -.235, .080), giro=(12, 22, 0), torso=(18, 28, -6), cabeza=(-6, -38, 4), **espada((.170, .800, .440), (.72, -.52, .28), (.30, -.70, -.65), d=(.75, -.30, .50), polo=(1.0, -.15, -.3)))
    s = con(h, parpadoD=.6, parpadoI=.6, cadera=(.045, -.225, .070)); r = GU(cadera=(.005, -.150, -.010), giro=(6, -10, 0), torso=(9, 2, 0), cabeza=(0, -2, -2), **espada((-.300, .960, .330), (-.10, .42, .90), (.2, -.8, .4), d=(.30, -.20, .90), polo=(1.0, -.25, -.6)))
    return claves([(0, G0()), (.150, a), (.245, b), (.325, g), (.385, h), (.500, s), (.655, r), (TG, G0())])
def fx_ataque1(t, W, pos): c = fijo('a1', t, .345, en_hoja(W, pos, .62)); return copitos(t, .325, c, 5, .55, .42, sube=.5)
def _ataque2():
    """La vuelta: de izquierda a derecha, a la altura de la cintura, con todo el cuerpo girando detrás del filo."""
    a = GU(cadera=(.035, -.170, -.020), giro=(7, 24, 0), torso=(12, 32, -4), cabeza=(-2, -46, 3), pieD=PZ(.120, .230, 24), pieI=PZ(-.150, -.200, -30, talon=20), manoD=ATRAS_D, **espada((.200, .930, .420), (.86, .10, -.18), (-.1, -.2, 1), d=(.60, -.10, .55), polo=(1.0, -.15, -.2)))
    b = con(a, cadera=(.030, -.190, .040), giro=(8, 8, 0), torso=(12, 18, -2), cabeza=(-2, -22, 2), **espada((.080, .930, .560), (.80, .02, .50), (-.45, -.05, .85), d=(.55, -.15, .80), polo=(1.0, -.15, -.25)), **FUERZA)
    g = GU(cadera=(-.010, -.200, .090), giro=(8, -14, 0), torso=(11, -8, 2), cabeza=(-4, 14, 0), pieD=PZ(.110, .300, 10), pieI=PZ(-.150, -.200, -44, talon=34), manoD=COPO((.540, .930, .220), (-.3, .6, .7), (.5, -.3, .8)), **espada((-.250, .950, .600), (-.04, .0, 1), (-1, 0, 0), d=(.10, -.25, .95), polo=(1.0, -.15, -.45)), **FUERZA)
    h = con(g, cadera=(-.045, -.180, .040), giro=(7, -38, 0), torso=(8, -30, 4), cabeza=(-2, 50, -3), **espada((-.560, 1.010, .200), (-.90, .16, .02), (0, 0, -1), d=(-.30, -.10, .85), polo=(1.0, -.1, -.7)))
    s = con(h, cadera=(-.045, -.170, .020), parpadoD=.6, parpadoI=.6, **espada((-.570, 1.040, .150), (-.84, .36, -.20), (0, -.2, -1), d=(-.30, .10, .85), polo=(1.0, -.1, -.7))); r = GU(cadera=(0, -.145, -.010), giro=(5, -26, 0), cabeza=(2, 12, -3), **espada((-.570, 1.060, .110), (-.70, .66, -.22), (-.6, -.7, 0), d=(.2, .2, .9), polo=(1.0, -.4, -.5)))
    w1 = GU(cadera=(.015, -.165, -.010), giro=(6, 4, 0), torso=(10, 12, -2), cabeza=(-3, -18, 2), manoD=ATRAS_D, **espada((-.160, .980, .600), (.50, .22, .84), (-.3, -.5, .8), d=(.50, -.05, .80), polo=(1.0, -.15, -.4)))
    return claves([(0, G0()), (.070, w1), (.150, a), (.235, b), (.325, g), (.390, h), (.500, s), (.655, r), (TG, G0())])
def fx_ataque2(t, W, pos): c = fijo('a2', t, .335, en_hoja(W, pos, .60)); return copitos(t, .320, c, 6, .60, .42, 5, 6, sube=.4)
def _ataque3():
    """La hoz: gira en el aire, más alto de lo necesario, y baja con la espada partiendo la nieve. Se queda agachado, con los ojos cerrados. Que alguien aplauda."""
    a = GU(cadera=(-.010, -.260, -.020), giro=(14, -40, 0), torso=(16, -20, 0), cabeza=(-6, 40, -2), pieD=PZ(.110, .140, 20), pieI=PZ(-.140, -.150, -40, talon=14), manoD=COPO((.560, .860, -.060), (-.3, .6, .7), (.3, -.7, .2), polo=(.8, 0, -1)), **espada((-.560, .930, -.120), (-.60, .10, -.76), (-.3, -.9, 0), d=(-.10, -.55, .60), polo=(1.0, 0, -.8)), **FUERZA)
    b = GU(raiz=(0, .340, .060), raiz_g=(0, 200, 0), cadera=(0, .010, 0), giro=(2, 0, 10), torso=(-6, 0, 0), cabeza=(6, 24, 0), pieD=pie(-.010, .260, .110, 0, 8, 20, 0, 1), pieI=pie(.010, .340, -.180, 0, -12, 66, 0, 1), manoD=COPO((.640, 1.120, -.060), (-.2, .6, .7), (.8, .3, 0)), **espada((-.330, 1.620, .120), (-.10, .88, -.45), (.2, .45, .88), d=(.15, .75, .50), polo=(1.0, .35, -.2)), falda=.4, colaF=(0, 0, 0, .7, 0), **FUERZA)
    g = GU(raiz=(0, .040, .090), raiz_g=(0, 360, 0), cadera=(.010, -.260, .060), giro=(20, 4, 0), torso=(22, 6, 0), cabeza=(-14, -6, 0), pieD=PZ(.130, .290, 16), pieI=PZ(-.150, -.180, -36, talon=30), manoD=COPO((.600, 1.060, -.260), (-.2, .3, .9), (.5, .3, -.7), polo=(.8, .4, -.6)), **espada((-.090, .900, .620), (.10, -.10, 1), (0, -1, 0), d=(.35, -.20, .90), polo=(1.0, -.15, -.4)), falda=.3, colaF=(.4, 0, 0, .3, 0), **FUERZA)
    h = con(g, raiz=(0, 0, .080), cadera=(.010, -.390, .050), giro=(24, 8, 0), torso=(26, 10, 0), cabeza=(-14, -10, 0), pieI=PZ(-.150, -.150, -30, talon=40), **espada((-.040, .560, .600), (.14, -.42, .90), (0, -1, -.3), d=(.40, -.40, .80), polo=(1.0, -.2, -.4)), falda=.1)
    s = con(h, **CALMA); s['colaF'][:] = 0; r = GU(raiz_g=(0, 360, 0), cadera=(0, -.200, 0), giro=(9, -8, 0), torso=(12, 0, 0), **espada((-.360, .900, .300), (-.20, .40, .88), (0, -.9, .4), d=(.25, -.25, .90), polo=(1.0, -.25, -.6))); e = G0(); e['raiz_g'][1] = 360
    return claves([(0, G0()), (.110, a), (.215, b), (.325, g), (.390, h), (.560, s), (.690, r), (TG, e)])
def fx_ataque3(t, W, pos): c = fijo('a3', t, .370, al_suelo(en_hoja(W, pos, .72))); return junta(nieve(t, .350, c, 9, .70, .42), copitos(t, .345, c, 5, .8, .44, sube=.8), polvo(t, .355, c, 4, .7, .40, base=0, abre=.5))

# ------------------------------------------------------------------------------ de lejos: los copos
SUELTA_C = .215                                                                                                         # cuándo sale el copo de su mano: vuela lo que falta para los 0,32
def trae(p, t, t0, t1):
    """El copo ya voló: la mano queda vacía hasta que saca otro de la manga."""
    if t0 <= t < t1: p['shu'][0] = 0.0
    elif t >= t1: p['shu'][0] = min(1.0, (t - t1)/.05)
    return p
def _lanza1():
    """Un copo, de revés: la mano sale del hombro contrario y se abre como quien reparte cartas."""
    a = GU(cadera=(-.020, -.150, -.050), giro=(5, -34, 0), torso=(8, -26, 2), cabeza=(2, 46, -3), pieD=PZ(.110, .200, 16), manoD=COPO((.060, 1.200, .440), (-.10, .20, .97), (-.96, .10, -.15), polo=(1.0, -.1, .3)))
    g = GU(cadera=(.020, -.150, .050), giro=(6, -6, 0), torso=(7, 14, -2), cabeza=(0, -4, 0), pieD=PZ(.115, .290, 10), pieI=PZ(-.150, -.210, -46, talon=18), manoD=COPO((.420, 1.190, .660), (-.55, .20, .80), (.30, .05, .95), polo=(1.0, -.3, -.2)), **FUERZA)
    h = con(g, cadera=(.030, -.145, .040), giro=(5, 4, 0), torso=(5, 30, -3), cabeza=(0, -28, 1), manoD=COPO((.760, 1.220, .380), (-.40, .30, .85), (.88, .10, .40), polo=(1.0, -.3, -.4))); r = GU(cadera=(0, -.135, 0), manoD=COPO((.560, 1.020, .400), (-.3, .7, .6), (.2, .2, .95)))
    f = claves([(0, G0()), (.125, a), (SUELTA_C, g), (.300, h), (.430, con(h, parpadoD=.5, parpadoI=.5)), (.620, r), (TG, G0())]); return lambda t: trae(f(t), t, SUELTA_C, .600)
def fx_lanza1(t, W, pos): c = fijo('l1', t, SUELTA_C - .001, en_copo(W, pos)); return junta(anillos(t, SUELTA_C, c, 1, I3, .3, 1.8, .20), copitos(t, SUELTA_C, c, 3, .35, .35, sube=.3, e=.8))
def _lanza2():
    """Otro, por encima del hombro, con un paso largo: el brazo entero es la honda."""
    a = GU(cadera=(.020, -.140, -.090), giro=(-2, 28, 0), torso=(-8, 26, -4), cabeza=(4, -44, 3), pieD=pie(.110, .070, .180, 0, 14, -10), pieI=PZ(-.150, -.200, -36), manoD=COPO((.440, 1.480, -.220), (-.30, -.10, .95), (.15, .95, -.30), polo=(1.0, .5, -.2)))
    g = GU(cadera=(.030, -.175, .100), giro=(12, 2, 0), torso=(14, -4, 2), cabeza=(-8, 2, 0), pieD=PZ(.120, .340, 8), pieI=PZ(-.150, -.210, -44, talon=38), manoD=COPO((.250, 1.340, .660), (-.80, .10, .55), (-.05, .15, 1), polo=(1.0, .1, -.2)), **FUERZA)
    h = con(g, cadera=(.035, -.195, .100), giro=(14, -10, 0), torso=(18, -22, 3), cabeza=(-8, 30, -1), manoD=COPO((.020, .900, .580), (-.60, .60, .50), (-.45, -.70, .55), polo=(1.0, -.2, 0))); r = GU(cadera=(0, -.140, 0), manoD=COPO((.440, 1.040, .460), (-.3, .7, .6), (.1, .2, .95)))
    f = claves([(0, G0()), (.125, a), (SUELTA_C, g), (.310, h), (.430, h), (.620, r), (TG, G0())]); return lambda t: trae(f(t), t, SUELTA_C, .600)
def fx_lanza2(t, W, pos): c = fijo('l2', t, SUELTA_C - .001, en_copo(W, pos)); return junta(anillos(t, SUELTA_C, c, 1, I3, .3, 1.8, .20), copitos(t, SUELTA_C, c, 3, .35, .35, sube=.3, e=.8))

# ------------------------------------------------------------------------------ sin arma
GARRA = lambda l, c, d, n, **k: palma(l, c, d, n, .42, 'T', polo=k.get('polo', (1.0, -.2, -.5)))
def _escarba():
    """Escarba nieve en la cara del que tenga adelante: rasca, rasca, rasca. Es lo que mejor le sale."""
    a = GL(cadera=(0, -.150, -.050), giro=(4, -16, 0), torso=(4, -14, 0), cabeza=(0, 26, 0), manoD=GARRA('D', (.420, 1.080, .180), (.0, .85, .5), (0, -.4, .9)), manoI=GARRA('I', (-.340, 1.420, .200), (0, .85, .5), (0, -.4, .9)))
    b = GL(cadera=(-.010, -.190, .080), giro=(11, 12, 0), torso=(14, 14, 0), cabeza=(-6, -18, 0), pieD=PZ(.110, .300, 14), pieI=PZ(-.150, -.200, -42, talon=26), manoI=GARRA('I', (-.130, .900, .660), (.20, -.55, .80), (.2, -.8, -.5)), manoD=GARRA('D', (.340, 1.400, .280), (0, .8, .6), (0, -.4, .9)), **FUERZA)
    g = con(b, giro=(12, -14, 0), torso=(15, -14, 0), cabeza=(-6, 20, 0), manoD=GARRA('D', (.130, .880, .680), (-.20, -.55, .80), (-.2, -.8, -.5)), manoI=GARRA('I', (-.340, 1.340, .260), (0, .8, .6), (0, -.4, .9))); h = con(b, manoI=GARRA('I', (-.080, .760, .620), (.20, -.75, .60), (.2, -.6, -.8)), manoD=GARRA('D', (.360, 1.060, .300), (0, .4, .9), (0, -.8, .4)))
    return claves([(0, GL0()), (.120, a), (.215, b), (.325, g), (.430, h), (.600, GL(cadera=(0, -.140, 0))), (TG, GL0())])
def fx_escarba(t, W, pos): return junta(nieve(t, .205, V(-.12, .75, .72), 6, .55, .45, 0, 3), nieve(t, .315, V(.12, .75, .75), 6, .65, .45, 6, 4))
def _patada():
    """Una patada giratoria, con sello de manos y todo. Ensayada frente al hielo, que hace de espejo."""
    a = GL(cadera=(.020, -.230, 0), giro=(10, -60, 0), torso=(12, -10, 0), cabeza=(-4, 64, 0), pieD=PZ(.090, .120, 24), pieI=PZ(-.120, -.140, -60, talon=20)); g = GL(raiz=(0, .110, .040), raiz_g=(0, 300, 0), cadera=(.050, -.030, -.020), giro=(-8, 40, 26), torso=(6, -16, -10), cabeza=(4, 0, -14), pieD=PZ(.000, .020, 10, y=0, talon=30), pieI=pie(.080, .700, .560, 0, 30, -50, 0, 1), manoD=palma('D', (.560, 1.200, .120), (.6, .6, .3), (-.5, 0, .8), .3, 'T'), falda=.3, colaF=(0, 0, 0, .6, 0), **FUERZA); h = con(g, raiz_g=(0, 350, 0), pieI=pie(-.100, .420, .300, 0, -10, 10, 0, 1), giro=(0, 10, 10)); e = GL0(); e['raiz_g'][1] = 360; b = con(g, raiz=(0, .060, 0), raiz_g=(0, 170, 0), pieI=pie(-.060, .360, -.120, 0, -20, 40, 0, 1), giro=(0, 0, 10))
    return claves([(0, GL0()), (.130, a), (.230, b), (.325, g), (.420, h), (.560, GL(raiz_g=(0, 360, 0), cadera=(0, -.190, 0))), (TG, e)])
def fx_patada(t, W, pos): c = fijo('pt', t, .330, pos['PieI']); return junta(anillos(t, .320, c, 1, I3, .3, 2.4, .26), copitos(t, .320, c, 6, .6, .42))

# ------------------------------------------------------------------------------ Veneno de sapo
ENV = dict(enfu=1.0)                                                                                                    # la espada en su vaina: las dos manos libres
LEJOS_I = palma('I', (-.560, .980, -.080), (-.10, -.75, .40), (.9, 0, .3), .30, 'T', polo=(1.0, 0, -.8))
T_ABA = .95
def _abanico():
    """Cinco copos de una vez, abiertos como una mano de naipes, y los reparte todos con un solo revés."""
    a = GU(cadera=(-.030, -.190, -.050), giro=(6, -48, 0), torso=(10, -34, 3), cabeza=(2, 66, -4), pieD=PZ(.110, .180, 10), manoD=COPO((-.020, 1.190, .400), (.10, .60, .78), (-.90, .30, -.10), polo=(1.0, -.2, .3)), **FUERZA)
    g = GU(cadera=(.025, -.190, .070), giro=(7, 0, 0), torso=(9, 14, -2), cabeza=(-2, -8, 0), pieD=PZ(.120, .320, 10), pieI=PZ(-.150, -.210, -46, talon=26), manoD=COPO((.440, 1.160, .640), (-.40, .55, .72), (.20, .0, .98), polo=(1.0, -.3, -.2)), **FUERZA)
    h = con(g, cadera=(.045, -.175, .040), giro=(6, 14, 0), torso=(6, 40, -4), cabeza=(-2, -48, 2), manoD=COPO((.780, 1.200, .180), (-.30, .60, .70), (.90, .05, .05), polo=(1.0, -.2, -.6))); s = con(h, **CALMA); r = GU(cadera=(0, -.140, 0), manoD=COPO((.560, 1.000, .380), (-.3, .7, .6), (.2, .2, .95)))
    f = claves([(0, G0()), (.110, a), (.200, g), (.290, h), (.560, s), (.770, r), (T_ABA, G0())]); return lambda t: trae(f(t), t, .02, .740)
def fx_abanico(t, W, pos):
    d = {}; k = nace(min(1, max(0, (t - .02)/.18)), .35, .01) if t < .2 else 0
    if k > .02:
        c, F = pos['ManoD'], W['ManoD']; e = E_['e'].ma['D']
        for i in range(5): x = (i - 2)*.42*min(1, t/.09); u = F @ (e['d']*math.cos(x) + e['s']*math.sin(x)); n = F @ cruz(e['d'], e['s']); d[f'CopoF{i}'] = (c + F @ (e['d']*.10) + u*.15 + n*.012*(i - 2), M_(n, u) @ M_(V(0, 0, 1), Y1).T, .78*k)
    c = fijo('ab', t, .205, en_copo(W, pos)); return junta(d, anillos(t, .200, c, 1, I3, .6, 3.2, .26), copitos(t, .200, c, 6, .7, .45, sube=.3))
T_BSA = 1.10
def SAPO_M(c, d=(.0, .2, .95), n=(0, 1, 0), **k): return palma('D', c, d, n, .30, k.get('w', 'R'), polo=k.get('polo', (1.0, -.5, -.5)))
def _bomba_sapo():
    """Saca al sapo, lo balancea y lo lanza por abajo, con cariño. Después lo despide: buen viaje, compañero."""
    a = GU(cadera=(.010, -.180, -.060), giro=(6, 14, 0), torso=(9, 14, 0), cabeza=(4, -18, 0), pieD=PZ(.110, .180, 18), manoD=SAPO_M((.560, .760, -.240), (.1, -.85, -.5), (0, -.3, .95), polo=(.8, .3, -1)), shu=0, **{**FUERZA, 'parpadoD': .15, 'parpadoI': .15})
    g = GU(cadera=(.010, -.150, .090), giro=(6, -6, 0), torso=(6, -4, 0), cabeza=(-8, 4, 0), pieD=PZ(.120, .310, 10), pieI=PZ(-.150, -.210, -44, talon=30), manoD=SAPO_M((.330, 1.060, .720), (0, .35, .94), (0, .94, -.35)), shu=0, **{**FUERZA, 'parpadoD': .05, 'parpadoI': .05}); h = con(g, cadera=(.010, -.120, .070), cabeza=(-14, 2, 0), manoD=SAPO_M((.340, 1.480, .560), (0, .85, .5), (0, .3, .95), w='T'))
    s = GU(cadera=(0, -.050, 0), giro=(0, -4, 0), torso=(-2, 0, 0), cabeza=(-4, 0, 6), pieD=PZ(.090, .120, 16), pieI=PZ(-.100, -.080, -24), shu=0, manoD=palma('D', (.290, 1.560, .330), (-.62, .75, .25), (-.2, -.3, .9), .05, 'C', polo=(1.0, -.2, -.3)), **{**SERIO, 'parpadoD': .10, 'parpadoI': .10, 'cenoD': -4, 'cenoI': -4, 'cejaD': .08, 'cejaI': .08})
    f = claves([(0, G0()), (.100, a), (.200, g), (.290, h), (.500, s), (.760, s), (T_BSA, G0())]); return lambda t: trae(f(t), t, .01, T_BSA - .10)
def en_palma(W, pos, l='D', a=.06): e = E_['e'].ma[l]; return palma_c(W, pos, l) + W['Mano' + l] @ (e['n']*a)
def fx_bomba_sapo(t, W, pos):
    k = min(1, max(0, (t - .01)/.05)) if t < .205 else 0; c = en_palma(W, pos, a=.085); d = {'SapoG': (c, ry(.25), .78*k)} if k > .02 else {}
    return junta(d, burbujas(t, .200, fijo('bs', t, .202, c), 5, .35, .50, sube=.4))
T_DAR = .92
def _dardo():
    """Toma al sapo por la panza, cierra un ojo, apunta… y aprieta. El sapo hace el resto."""
    M1_ = lambda z=.560, y=1.200: palma('D', (.170, y, z), (-.70, .10, .70), (-.55, .55, .25), .42, 'R', polo=(1.0, -.4, -.2)); M2_ = lambda z=.500, y=1.210: palma('I', (-.075, y, z), (.70, .10, .70), (.55, .55, .25), .42, 'R', polo=(1.0, -.4, -.2)); OJO = dict(masc=1, boca=0, cenoD=14, cenoI=18, cejaD=-.02, cejaI=-.08, parpadoD=.18, parpadoI=.98, sonrie=(0, 0), dobla=(0, 0))
    a = GU(cadera=(0, -.190, -.030), giro=(4, -14, 0), torso=(6, 4, 0), cabeza=(6, 8, -10), manoD=M1_(), manoI=M2_(), shu=0, **{**ENV, **OJO}); g = con(a, cadera=(0, -.175, -.070), giro=(0, -14, 0), torso=(0, 4, 0), cabeza=(2, 8, -10), manoD=M1_(.480, 1.240), manoI=M2_(.420, 1.250), gola=.25); h = con(a, cadera=(0, -.185, -.045), cabeza=(5, 8, -10))
    s = GU(cadera=(0, -.090, 0), giro=(2, -10, 0), torso=(3, 4, 0), cabeza=(10, 6, 8), manoD=palma('D', (.190, 1.120, .500), (-.60, .10, .75), (-.3, .9, .1), .35, 'R', polo=(1.0, -.4, -.2)), manoI=palma('I', (-.030, 1.330, .480), (.65, -.10, .70), (.2, -.97, .1), .1, 'R', polo=(1.0, .1, -.2)), shu=0, **{**ENV, **SERIO, 'parpadoD': .3, 'parpadoI': .3, 'cenoD': -4, 'cenoI': -4})
    f = claves([(0, G0()), (.115, a), (.175, a), (.200, g), (.290, h), (.480, s), (.700, s), (T_DAR, G0())], suma=lambda p, t: mas(p, manoI=mm(0, .030*tramo(t, .48, .72, .05, .05)*abs(math.sin(TAU*(t - .48)*5)), 0))); return lambda t: trae(f(t), t, .01, T_DAR - .10)
def fx_dardo(t, W, pos):
    k = min(1, max(0, (t - .02)/.06))*min(1, max(0, (T_DAR - .10 - t)/.05)); c = (palma_c(W, pos, 'D') + palma_c(W, pos, 'I'))/2 + V(0, .02, .05); c = c if t < .40 else palma_c(W, pos, 'D') + V(0, .085, .01); ap = 1 + .22*campana(t, .200, .030) - .18*campana(t, .165, .030); d = {'SapoG': (c, rx(-.10), np.array([.80/ap, .80*ap, .80])*k)} if k > .02 else {}
    b = fijo('da', t, .203, c + V(0, .02, .16)); return junta(d, burbujas(t, .195, b, 5, .30, .45, sube=.3), anillos(t, .198, b, 1, I3, .15, 1.6, .22))
T_NIE = 1.35
def _niebla():
    """Agita al sapo como botella de bebida, le abre la boca hacia el enemigo y mira para otro lado. Hasta él se tapa la nariz."""
    TQ = lambda y=0, z=0: dict(manoD=palma('D', (.140, 1.120 + y, .540 + z), (-.55, .10, .80), (-.80, .10, -.40), .45, 'R', polo=(1.0, -.4, -.3)), manoI=palma('I', (-.140, 1.120 + y, .540 + z), (.55, .10, .80), (.80, .10, -.40), .45, 'R', polo=(1.0, -.4, -.3)))
    a = GU(cadera=(0, -.130, -.02), giro=(2, 0, 0), torso=(4, 0, 0), cabeza=(8, 0, 0), shu=0, **TQ(), **{**ENV, **SERIO, 'parpadoD': .05, 'parpadoI': .05}); g = GU(cadera=(0, -.190, .070), giro=(8, 0, 0), torso=(12, 0, 0), cabeza=(-10, 0, 0), pieD=PZ(.120, .280, 14), pieI=PZ(-.150, -.200, -40, talon=20), shu=0, **TQ(.02, .13), **{**ENV, **FUERZA})
    TAPA_ = palma('I', (-.045, 1.500, .560), (.90, .35, .10), (0, .05, -1), .35, 'C', polo=(1.0, -.6, .05)); h = GU(cadera=(-.020, -.150, .010), giro=(0, 10, 0), torso=(-3, 8, 4), cabeza=(-6, 0, 6), pieD=PZ(.120, .280, 14), shu=0, manoD=palma('D', (.300, 1.130, .700), (-.30, .20, .93), (-.3, .9, 0), .30, 'R', polo=(1.0, -.4, -.4)), manoI=TAPA_, **{**ENV, **SERIO, 'parpadoD': .75, 'parpadoI': .95, 'cenoD': -8, 'cenoI': -8, 'cejaD': .06, 'cejaI': .06})
    def suma(p, t): k = tramo(t, .03, .17, .03, .03); w = math.sin(TAU*t*18); mas(p, manoD=mm(0, .055*k*w, 0), manoI=mm(0, .055*k*w, 0)); k = tramo(t, .50, 1.05, .08, .10); mas(p, cabeza=(0, 5*k*math.sin(TAU*(t - .5)*4), 0))
    f = claves([(0, G0()), (.055, a), (.150, a), (.200, g), (.340, g), (.500, h), (1.050, h), (T_NIE, G0())], suma=suma); return lambda t: trae(f(t), t, .01, T_NIE - .12)
def fx_niebla(t, W, pos):
    k = min(1, max(0, (t - .01)/.05))*min(1, max(0, (T_NIE - .14 - t)/.05)); c = (palma_c(W, pos, 'D') + palma_c(W, pos, 'I'))/2 if t < .40 else mz((palma_c(W, pos, 'D') + palma_c(W, pos, 'I'))/2, en_palma(W, pos, a=.085), suave((t - .40)/.08)); g = 1 + .30*campana(t, .200, .05) + .10*tramo(t, .22, 1.0, .05, .1)*math.sin(TAU*t*7); d = {'SapoG': (c, I3, .80*k*np.array([g, 1, g]))} if k > .02 else {}
    return junta(d, *(burbujas(t, .200 + .16*i, c + V(0, .02, .16), 4, .55, .75, base=4*(i % 2), sem=3 + i, sube=.45) for i in range(5)))
T_MIL = 3.60
def _mil():
    """Salta, se queda girando en el aire como un copo de verdad y llueven estrellas de sus dos manos. Al caer está mareado, pero nadie lo va a saber."""
    B = lambda **k: GU(**{**dict(raiz=(0, .620, 0), cadera=(0, 0, 0), giro=(-3, 0, 0), torso=(-2, 0, 0), cabeza=(4, 0, 0), pieD=pie(.000, .220, .160, 0, 8, 34, 0, 1), pieI=pie(.010, .060, -.060, 0, -8, 62, 0, 1), falda=.4, colaF=(.2, 0, 0, .5, 0), shu=1, **ENV), **FUERZA, **k}); ab = lambda l, y, z, x=.76: mano((x, y, z), (0, .55, .83), (.95, .10, .25), .55, 'T', polo=(1.0, -.3, -.4)); ci = lambda y=1.22: mano((.150, y, .430), (.10, .55, .83), (-.90, .20, .20), .55, 'T', polo=(1.0, -.3, .2))
    esp = lambda q: espejo_(q); a = GU(cadera=(0, -.300, 0), giro=(12, 0, 0), torso=(16, 0, 0), cabeza=(-14, 0, 0), manoD=ci(1.10), manoI=esp(ci(1.16)), pieD=PZ(.110, .120, 24), pieI=PZ(-.130, -.110, -34, talon=20), **ENV, **FUERZA); K = [(0, G0()), (.110, a)]
    for i in range(13): t = .200 + .25*i; D_ = i % 2 == 0; K.append((t, B(raiz_g=(0, 90.0*i, 0), torso=(-2, 26 if D_ else -26, -6 if D_ else 6), manoD=ab('D', 1.30, .05) if D_ else ci(), manoI=esp(ci()) if D_ else esp(ab('D', 1.30, .05)))))
    l = GU(raiz_g=(0, 1080, 0), cadera=(0, -.360, 0), giro=(18, 0, 0), torso=(20, 0, 0), cabeza=(-12, 0, 0), pieD=PZ(.130, .150, 26), pieI=PZ(-.140, -.120, -34, talon=18), manoD=palma('D', (.340, .080, .520), (.10, -.10, .98), (0, -1, 0), .10, 'R', polo=(1.0, .2, -.5)), manoI=palma('I', (-.620, 1.060, -.260), (-.6, .3, -.7), (0, -.8, -.4), .1, 'R', polo=(.8, .4, -.6)), **ENV, **FUERZA); m_ = GU(raiz_g=(0, 1080, 0), cadera=(.030, -.120, 0), giro=(4, 0, 4), torso=(5, 0, -4), cabeza=(2, 0, 8), **{**SERIO, 'parpadoD': .35, 'parpadoI': .55}); e = G0(); e['raiz_g'][1] = 1080
    K = K[:-1] + [(3.05, con(K[-1][1], raiz_g=(0, 1060, 0), raiz=(0, .30, 0))), (3.14, l), (3.24, l), (3.42, m_), (T_MIL, e)]
    def suma(p, t): p['raiz'][1] += .04*tramo(t, .4, 2.9, .2, .1)*math.sin(TAU*t*1.1); p['cola'][1] += 12*math.sin(TAU*t*2)
    f = claves(K, suma=suma); return lambda t: trae(f(t), t, .20, 3.35)
def fx_mil(t, W, pos):
    d = {}
    for i in range(12):
        t0 = .200 + .25*i; l = 'D' if i % 2 == 0 else 'I'; c = fijo(f'mi{i}', t, t0 + .005, pos['Mano' + l]); r = fijo(f'mr{i}', t, t0 + .005, W[NOMBRE_][:, 0]*(1 if l == 'D' else -1)); u = (t - t0)/.24
        if 0 < u < 1: d[f'CopoF{i % 5}'] = (c + uni(r*V(1, 0, 1) - Y1*.25)*(.10 + 1.6*u), PLANO @ rz(TAU*4*u), .85*min(1, u*10, (1 - u)*4))
    return junta(d, *(copitos(t, .25 + .5*i, V(0, 1.0, 0), 4, 1.4, .9, base=4*(i % 3), sem=i, sube=.2) for i in range(6)), nieve(t, 3.13, V(0, .05, 0), 10, .9, .40), anillos(t, .18, V(0, .10, 0), 2, PLANO, 1, 6, .5))
NOMBRE_ = H.HU.NOMBRE if hasattr(H.HU, 'NOMBRE') else __import__('husky_siberiano').NOMBRE

# ------------------------------------------------------------------------------ Ninjatō
T_REL = 1.00
def _relampago():
    """Se agacha con la espada baja, atrás… y ya está del otro lado, de espaldas, con la hoja afuera. La nieve cae después."""
    a = GU(cadera=(-.010, -.300, -.030), giro=(22, -24, 0), torso=(18, -14, 0), cabeza=(-26, 32, 0), pieD=PZ(.110, .240, 10), pieI=PZ(-.150, -.260, -50, talon=30), manoD=ATRAS_D, **espada((-.500, .800, -.160), (-.40, .06, -.92), (-.5, -.85, 0), d=(-.10, -.80, .40), polo=(1.0, .1, -.9)), **FUERZA)
    g = GU(cadera=(0, -.280, .100), giro=(34, 6, 0), torso=(12, 16, 0), cabeza=(-34, -18, 0), pieD=PZ(.090, .400, 6, y=.02), pieI=pie(-.100, .170, -.440, 0, -14, 60, 0, 1), manoD=ATRAS_D, **espada((-.560, .880, .300), (-.80, .10, .56), (-.5, -.1, -.85), d=(-.30, -.30, .85), polo=(1.0, .1, -.6)), colaF=(0, 0, 0, .9, 0), viento=2.0, falda=.3, **FUERZA)
    h = GU(cadera=(.010, -.270, .050), giro=(12, 22, 0), torso=(12, 26, 0), cabeza=(-10, -32, 0), pieD=PZ(.130, .340, 14), pieI=PZ(-.150, -.300, -50, talon=26), manoD=ATRAS_D, **espada((-.640, 1.080, .060), (-.97, .16, -.10), (0, 0, -1), d=(-.50, .10, .75), polo=(1.0, 0, -.8)), **CALMA)
    s = con(h, cadera=(.010, -.255, .045)); c = con(h, cadera=(.010, -.200, .020), **espada((-.560, .860, .260), (-.40, -.62, .66), (-.3, -.7, -.5), d=(-.05, -.55, .80), polo=(1.0, -.2, -.6)))
    return claves([(0, G0()), (.055, a), (.140, g), (.250, g), (.320, h), (.600, s), (.700, c), (.780, c), (T_REL, G0())])
def fx_relampago(t, W, pos): c = pos['Torso']; return junta(copitos(t, .06, V(0, .30, -.30), 6, .9, .60, sube=.4), copitos(t, .60, V(0, 1.0, -.55), 6, 1.2, .38, 6, 8, sube=.5), nieve(t, .03, V(0, .05, -.30), 7, .8, .45), lunazo(t, .600, V(0, .95, -.55), ry(math.pi/2) @ rz(.5), 1.7, .30, 0))
T_IAI, T_IAC = 1.55, .80
def IAI(**k):
    """La mano en la empuñadura, sobre el hombro; la otra adelante, abierta. Los ojos cerrados: escucha."""
    return GU(**{**dict(cadera=(-.010, -.210, -.030), giro=(6, -26, 0), torso=(8, -14, 0), cabeza=(6, 34, -2), pieD=PZ(.120, .250, 14), pieI=PZ(-.150, -.220, -54), shu=0, manoD=palma('D', (.330, 1.140, .640), (-.10, .72, .68), (-.1, -.60, .78), .05, 'T', polo=(1.0, -.5, -.3)), manoI=mano((-.440, 1.560, -.080), (-.60, .72, -.10), (.30, .30, -.90), 1.0, 'T', polo=(1.0, .5, .1)), enfu=1.0), **CALMA, **k})
def _saca(t0, fin):
    """El tajo de Iaidō, desde la vaina: t0 es cuando la hoja pega."""
    p = IAI(cadera=(-.010, -.240, -.040), parpadoD=.10, parpadoI=.10, cenoD=20, cenoI=20); g = GU(cadera=(.030, -.230, .100), giro=(11, 14, 0), torso=(16, 20, -3), cabeza=(-8, -26, 2), pieD=PZ(.125, .370, 10), pieI=PZ(-.150, -.215, -42, talon=36), shu=0, manoD=palma('D', (.560, .960, -.180), (.1, -.5, -.8), (0, .8, -.5), .2, 'T', polo=(.8, .2, -1)), **espada((-.020, .990, .620), (.42, -.10, .90), (.80, -.45, -.30), d=(.55, -.10, .85), polo=(1.0, -.15, -.4)), **FUERZA)
    m1 = con(g, cadera=(.005, -.225, .040), torso=(6, 0, 0), cabeza=(-2, 4, 0), **espada((-.300, 1.420, .300), (-.40, .86, .10), (.4, .1, .9), d=(.20, .50, .80), polo=(1.0, .3, -.3))); h = con(g, cadera=(.045, -.230, .080), giro=(10, 26, 0), torso=(16, 36, -5), cabeza=(-6, -50, 3), **espada((.260, .860, .400), (.90, -.34, .05), (.1, -.5, -.85), d=(.80, -.25, .40), polo=(1.0, -.1, -.25))); s = con(h, **CALMA); r = GU(cadera=(0, -.160, 0), giro=(5, -8, 0), manoD=COPO((.520, 1.020, .360), (-.3, .7, .6), (.2, .2, .95)))
    m2 = con(r, giro=(6, 8, 0), torso=(8, 8, 0), cabeza=(-4, -18, 0), **espada((-.060, 1.000, .620), (.36, .30, .88), (0, -.8, .5), d=(.45, 0, .85), polo=(1.0, -.15, -.4))); return [(t0 - .060, p), (t0 - .030, m1), (t0, g), (t0 + .055, h), (t0 + .230, s), (fin - .250, m2), (fin - .13, r), (fin, G0())]
def _iaido():
    q = IAI(); f = claves([(0, G0()), (.140, q), (.900, q)] + _saca(1.000, T_IAI), suma=lambda p, t: mas(p, torso=(-1.0*aire(t, .9), 0, 0), orejaD=(0, 26*campana(t, .45, .06), 0), orejaI=(0, 26*campana(t, .62, .06), 0), cola=(0, 0, 16*tramo(t, .2, .9, .1, .1)*math.sin(TAU*t*3))))
    return lambda t: trae(f(t), t, .03, T_IAI - .16)
def fx_iaido(t, W, pos): c = fijo('ia', t, 1.005, V(0, 1.05, .75)); return junta(ronda_(t, .20, .97, V(0, .55, .05), 6, .85, .55), lunazo(t, .985, c, rz(-.55) @ PLANO @ rz(-math.pi/2 + math.pi), 1.9, .26, 0), copitos(t, 1.000, c, 6, 1.0, .45, 6, sube=.4), anillos(t, .10, V(0, .06, 0), 1, PLANO, 5.5, 1.0, .55))
def _iaido_contra():
    f = claves([(0, IAI())] + _saca(.075, T_IAC)); return lambda t: trae(f(t), t, -1, T_IAC - .16)
def fx_iaido_contra(t, W, pos): c = V(0, 1.05, .75); return junta(lunazo(t, .060, c, rz(-.55) @ PLANO @ rz(math.pi/2), 2.1, .30, 0), copitos(t, .070, c, 8, 1.2, .55, sube=.5), hielo(t, .075, c, 6, .9, .45), anillos(t, .070, c, 1, I3, .6, 5.0, .32))
def ronda_(t, a, b, c, n=6, r=.80, vel=.5, base=0, e=1.1, alto=.10, nom='Copito'):
    """Copitos que dan vueltas despacio alrededor de él, entre los segundos a y b."""
    k = tramo(t, a, b, .15, .10)
    return {} if k < .02 else {f'{nom}{base + i}': (np.asarray(c, float) + V(math.cos(g)*r, alto*math.sin(2*g + i) + .06*i, math.sin(g)*r), ry(-g) @ rz(t*2), e*k) for i in range(n) for g in (TAU*(t*vel + i/n),)}
T_COR2 = .82
def _corte_rapido():
    """Una cruz: dos tajos en lo que uno alcanza a pestañear."""
    a = GU(cadera=(-.030, -.140, -.040), giro=(2, -34, 0), torso=(0, -16, 4), cabeza=(4, 40, -2), manoD=ATRAS_D, **espada((-.500, 1.380, .020), (-.40, .80, -.40), (0, .2, .95), d=(.15, .55, .75), polo=(1.0, .2, -.4)), **FUERZA)
    g = GU(cadera=(.020, -.190, .080), giro=(9, 6, 0), torso=(13, 14, -3), cabeza=(-4, -14, 0), pieD=PZ(.120, .320, 12), pieI=PZ(-.150, -.205, -42, talon=32), manoD=ATRAS_D, **espada((-.030, .960, .600), (.46, -.26, .85), (.7, -.6, -.4), d=(.55, -.15, .80), polo=(1.0, -.15, -.4)), **FUERZA)
    m1 = con(g, cadera=(.035, -.210, .070), giro=(10, 20, 0), torso=(15, 28, -5), cabeza=(-4, -40, 2), **espada((.190, .780, .460), (.78, -.52, .20), (.3, .7, -.6), d=(.75, -.20, .50), polo=(1.0, -.15, -.25))); g2 = con(g, cadera=(.000, -.170, .090), giro=(6, -2, 0), torso=(5, 4, 0), cabeza=(-2, 2, 0), **espada((-.160, 1.130, .640), (.02, .34, .94), (-.75, .60, 0), d=(.25, .05, .95), polo=(1.0, 0, -.4)))
    h = con(g, cadera=(-.030, -.140, .040), giro=(2, -26, 0), torso=(-2, -20, 4), cabeza=(2, 36, -2), pieI=PZ(-.150, -.205, -46, talon=12), **espada((-.560, 1.400, .200), (-.70, .70, -.05), (-.5, -.6, -.6), d=(-.10, .50, .80), polo=(1.0, .1, -.5))); s = con(h, parpadoD=.7, parpadoI=.7)
    return claves([(0, G0()), (.110, a), (.200, g), (.262, m1), (.350, g2), (.415, h), (.560, s), (T_COR2, G0())])
def fx_corte_rapido(t, W, pos): c = V(0, 1.02, .85); return junta(lunazo(t, .190, c, rz(-.75) @ PLANO @ rz(math.pi/2), 1.45, .24, 0), lunazo(t, .340, c, rz(.75) @ PLANO @ rz(math.pi/2), 1.45, .24, 1), copitos(t, .350, c, 6, .8, .42, sube=.5))
T_VNO = 1.15
def _viento_norte():
    """Con las dos manos y el cuerpo entero: barre de lado a lado y el viento del norte sale detrás del filo. Hasta a él le vuela la bufanda."""
    D2 = dict(u2=-.150); a = GU(cadera=(-.050, -.210, -.060), giro=(8, -52, 0), torso=(12, -34, 5), cabeza=(0, 72, -4), pieD=PZ(.110, .180, 6), pieI=PZ(-.160, -.250, -60), shu=0, **espada((-.480, .980, -.120), (-.80, .20, -.56), (-.2, -.4, .9), d=(-.10, -.40, .70), polo=(1.0, 0, -.8), **D2), **FUERZA)
    g = GU(cadera=(.020, -.230, .100), giro=(9, 0, 0), torso=(13, 6, -2), cabeza=(-6, -4, 0), pieD=PZ(.130, .360, 12), pieI=PZ(-.160, -.230, -46, talon=38), shu=0, **espada((-.070, 1.000, .740), (.06, .02, 1), (1, 0, 0), d=(.35, -.25, .90), polo=(1.0, -.15, -.4), **D2), **FUERZA)
    h = con(g, cadera=(.050, -.210, .060), giro=(7, 30, 0), torso=(9, 40, -6), cabeza=(-4, -64, 4), **espada((.280, 1.080, .360), (.94, .22, -.10), (0, .2, -1), d=(.75, .05, .40), polo=(1.0, .1, -.2))); s = con(h, cadera=(.050, -.190, .050), **espada((.260, 1.180, .340), (.88, .44, -.20), (0, .4, -1), d=(.70, .20, .45), polo=(1.0, .1, -.2)), **CALMA)
    r = GU(cadera=(.010, -.150, 0), giro=(5, 0, 0), shu=0, **espada((-.300, 1.080, .380), (-.20, .80, .50), (0, -.5, .8), d=(.3, .1, .9), polo=(1.0, -.2, -.5)))
    def suma(p, t): p['viento'][0] += 3.0*tramo(t, .16, .80, .05, .2); p['gola'][0] += .35*tramo(t, .18, .60, .05, .2)
    f = claves([(0, G0()), (.115, a), (.200, g), (.280, h), (.600, s), (.735, con(r, giro=(6, 12, 0), torso=(8, 14, -2), cabeza=(-4, -26, 2), **espada((-.030, 1.040, .620), (.36, .40, .84), (0, -.8, .5), d=(.45, 0, .85), polo=(1.0, -.15, -.4)))), (.870, r), (T_VNO, G0())], suma=suma); return lambda t: trae(f(t), t, .01, T_VNO - .22)
def fx_viento_norte(t, W, pos):
    u = (t - .185)/.45; d = {} if not 0 < u < 1 else {f'Luna{i}': (V(0, .62 + .32*i, .55 + (1.15 + .35*(i == 1))*suave(u)), rz(.10*(i - 1)) @ PLANO @ rz(math.pi/2), (1.5 + .8*u)*min(1, u*9, (1 - u)*1.8)) for i in range(3)}
    return junta(d, copitos(t, .190, V(0, .9, .75), 12, 1.7, .75, sube=.35, e=1.6), nieve(t, .190, V(0, .06, .60), 12, 1.3, .55, sube=.8))
T_DLU = 2.55
def _danza_luna():
    """Seis tajos, seis fases de la luna. No pelea: baila. En el último se queda en un pie, con la luna detrás, y cuenta hasta tres."""
    P_ = lambda y, **k: GU(**{**dict(raiz_g=(0, y, 0), manoD=COPO((.660, 1.080, -.040), (-.2, .6, .75), (.8, .1, .1)), falda=.25, colaF=(0, 0, 0, .35, 0), viento=1.2), **FUERZA, **k}); a = GU(cadera=(-.020, -.200, -.040), giro=(6, -44, 0), torso=(8, -24, 0), cabeza=(0, 58, 0), manoD=ATRAS_D, **espada((-.540, .960, -.140), (-.70, .20, -.60), (0, -.3, 1), d=(-.10, -.40, .70), polo=(1.0, 0, -.8)), **FUERZA)
    g1 = P_(60, cadera=(.020, -.190, .060), torso=(10, 12, 0), pieD=PZ(.120, .280, 16), pieI=PZ(-.150, -.190, -40, talon=26), **espada((-.040, .980, .620), (.40, .04, .92), (.9, 0, -.4), d=(.45, -.15, .85), polo=(1.0, -.1, -.4)))
    g2 = P_(230, raiz=(0, .060, 0), cadera=(0, -.040, .0), torso=(-6, 0, 0), cabeza=(-2, 0, 0), pieD=PZ(.030, .040, 10, talon=34), pieI=pie(-.030, .320, -.120, 0, -16, 40, 0, 1), **espada((-.260, 1.560, .340), (.10, .92, .30), (.2, -.3, .9), d=(.20, .60, .70), polo=(1.0, .4, -.2)))
    g3 = P_(380, cadera=(0, -.330, .020), giro=(12, 0, 0), torso=(14, 0, 0), cabeza=(-12, 0, 0), pieD=PZ(.140, .220, 20), pieI=PZ(-.150, -.180, -34, talon=30), **espada((-.420, .560, .420), (-.55, -.10, .82), (-.8, 0, -.5), d=(-.10, -.60, .75), polo=(1.0, -.1, -.6)))
    g4 = P_(560, raiz=(0, .240, 0), cadera=(0, .010, 0), giro=(-6, 0, 14), torso=(-4, 14, 0), cabeza=(4, -10, 0), pieD=pie(.000, .260, .120, 0, 10, 10, 0, 1), pieI=pie(.010, .300, -.180, 0, -14, 60, 0, 1), **espada((-.560, 1.280, .260), (-.86, .46, .10), (-.3, -.5, -.8), d=(-.30, .20, .85), polo=(1.0, .1, -.6)))
    g5 = P_(800, cadera=(.030, -.220, .070), giro=(9, 10, 0), torso=(13, 20, 0), cabeza=(-6, -24, 0), pieD=PZ(.120, .300, 14), pieI=PZ(-.150, -.200, -40, talon=30), **espada((.120, .860, .580), (.74, -.40, .52), (.4, -.8, -.4), d=(.70, -.20, .60), polo=(1.0, -.1, -.3)))
    g6 = P_(1080, cadera=(0, .010, 0), giro=(-2, 0, -3), torso=(-6, 0, 3), cabeza=(-4, 0, 2), pieD=PZ(.010, .010, 8, talon=10), pieI=pie(.040, .330, .060, 0, -30, 26, 0, .8), manoD=palma('D', (.160, 1.180, .560), (-.10, .97, .20), (-.95, 0, .3), .30, 'R', polo=(1.0, -.6, -.2)), falda=.1, colaF=(.5, 0, 0, 0, 0), **espada((-.300, 1.660, .060), (.72, .68, -.05), (.4, -.4, .8), d=(.30, .70, .50), polo=(1.0, .5, .0)), **{'masc': 1})
    for k, v in CALMA.items(): g6[k][:] = v
    e = G0(); e['raiz_g'][1] = 1080; r = GU(raiz_g=(0, 1080, 0), cadera=(0, -.130, 0)); return claves([(0, G0()), (.090, a)] + [(.200 + .33*i, g) for i, g in enumerate((g1, g2, g3, g4, g5))] + [(1.700, P_(950, cadera=(.010, -.090, .030), torso=(4, 6, 0), **espada((-.480, 1.200, .400), (.02, .74, .66), (.3, -.5, .6), d=(.20, .30, .90), polo=(1.0, .1, -.4)))), (1.850, g6)] + [(2.200, con(g6, cadera=(0, .004, 0))), (2.36, r), (T_DLU, e)])
def fx_danza_luna(t, W, pos):
    d = {}
    for i, R_ in enumerate((PLANO, rx(1.15), PLANO @ ry(.35), rx(.9) @ ry(.5), rz(.6) @ PLANO, I3)): c = fijo(f'dl{i}', t, .205 + .33*i, V(0, (.95, 1.10, .55, 1.15, .90, 1.2)[i], 0)); G_ = fijo(f'dg{i}', t, .205 + .33*i, W[NOMBRE_]); d.update(lunazo(t, .190 + .33*i, c, G_ @ R_ @ rz(math.pi/2), 2.1 if i < 5 else .01, .32, i % 3, .9))
    k = tramo(t, 1.86, 2.36, .12, .10)
    if k > .02: d['Luna0'] = (V(0, 1.42, -.62), rz(2.5), 2.7*k)
    return junta(d, *(copitos(t, .20 + .33*i, V(0, .8, 0), 4, 1.5, .8, base=4*(i % 3), sem=20 + i, sube=.3) for i in range(6)))

# ------------------------------------------------------------------------------ Sombra
SELLO = lambda y=1.180, z=.560, **k: dict(manoD=palma('D', (.034, y, z), (.04, .99, .10), (-1, 0, .05), .42, 'R', polo=(1.0, -.6, -.1)), manoI=palma('I', (-.034, y - .075, z + .010), (-.04, .99, .10), (1, 0, .05), .42, 'R', polo=(1.0, -.6, -.1)))
T_KAW, T_KAS = 1.20, .95
TRO = lambda k, c, mira=(0, 0, 1), arriba=(0, 1, 0), tam=1.0: (k, *c, *mira, *arriba, tam)
def _kawarimi():
    """Se saca a Don Tronco de la espalda, lo para adelante y le da las instrucciones al oído. Don Tronco entiende. Don Tronco siempre entiende."""
    AB = dict(manoD=palma('D', (.165, 1.010, .560), (-.35, .10, .90), (-.95, 0, -.20), .16, 'R', polo=(1.0, -.4, -.4)), manoI=palma('I', (-.165, .930, .560), (.35, .10, .90), (.95, 0, -.20), .16, 'R', polo=(1.0, -.4, -.4))); O_ = dict(shu=0, enfu=1.0)
    a = QUI(cadera=(0, -.060, 0), giro=(2, 14, 0), torso=(6, 14, 0), cabeza=(2, -16, 0), manoD=palma('D', (.420, 1.260, -.200), (-.5, .1, -.8), (-.6, 0, .6), .2, 'T', polo=(1.0, .3, -.6)), tro=TRO(.6, (.45, 1.26, -.10), (.6, 0, -.6)), masc=1.0, **O_); b = QUI(cadera=(0, -.090, -.010), giro=(4, 0, 0), torso=(8, 0, 0), cabeza=(8, 0, 10), tro=TRO(1, (0, .960, .640), (.18, 0, .98)), masc=1.0, sonrie=(.2, 0), cejaD=.10, cejaI=.02, **AB, **O_)
    c = con(b, cadera=(.045, -.110, .010), giro=(8, -4, -4), torso=(14, -4, -4), cabeza=(14, -12, -14), manoD=palma('D', (.240, 1.340, .600), (-.75, .30, .55), (-.4, -.1, -.9), .1, 'C', polo=(1.0, -.3, -.2)), parpadoD=.35, parpadoI=.35); d = con(b, cadera=(0, -.060, -.010), torso=(4, 0, 0), cabeza=(10, 0, 0), parpadoD=.98, parpadoI=.98, manoD=palma('D', (.105, 1.290, .640), (-.60, .10, .75), (0, -1, .1), .1, 'R', polo=(1.0, -.2, -.3)))
    def suma(p, t): mas(p, cabeza=(0, 0, 3*tramo(t, .42, .78, .05, .05)*math.sin(TAU*t*7))); k = campana(t, .93, .04) + campana(t, 1.02, .04); mas(p, manoD=mm(0, -.025*k, 0)); p['tro'][2] -= .012*k; p['tro'][10] *= 1 - .998*suave((t - 1.050)/.060)      # ¡puf!: desaparece con el humo, no se queda en el aire
    return claves([(0, G0()), (.180, a), (.330, b), (.440, c), (.760, c), (.880, d), (1.040, d), (T_KAW, GU(**{**ENV}, cadera=(0, -.110, 0), shu=0, tro=TRO(1, (0, .960, .640), tam=.90)))], suma=suma)
def fx_kawarimi(t, W, pos): c = V(0, .95, .62); return junta(humitos(t, 1.00, c, 8, .7, .22, sube=.3), anillos(t, .32, c, 1, PLANO, 1.0, 3.0, .35), ronda_(t, .40, 1.05, c, 5, .42, 1.0, e=.9))
def _kawarimi_sale():
    """Ya no está ahí. Sale rodando para atrás, se queda agachado, espera la explosión y se ríe callado, con los hombros."""
    a = GU(raiz=(0, .260, 0), raiz_g=(-200, 0, 0), cadera=(0, -.100, 0), giro=(50, 0, 0), torso=(34, 0, 0), cabeza=(30, 0, 0), pieD=pie(.000, .420, .260, 0, 8, 10, 0, 1), pieI=pie(.010, .420, .220, 0, -8, 14, 0, 1), manoD=palma('D', (.260, .640, .400), (-.3, -.3, .9), (-.8, 0, .5), .3, 'T'), manoI=palma('I', (-.260, .640, .400), (.3, -.3, .9), (.8, 0, .5), .3, 'T'), shu=0, enfu=1, tro=TRO(0, (0, 1, .6), tam=.002)); z = con(a, raiz=(0, .02, 0), raiz_g=(-20, 0, 0)); g = GU(raiz_g=(-360, 0, 0), cadera=(0, -.380, 0), giro=(16, 0, 0), torso=(18, 0, 0), cabeza=(-8, 0, 0), pieD=PZ(.130, .160, 28), pieI=PZ(-.130, -.110, -34, talon=16), manoD=palma('D', (.300, .075, .540), (.10, -.10, .98), (0, -1, 0), .10, 'R', polo=(1.0, .2, -.5)), shu=0, enfu=1, tro=TRO(0, (0, 1, .6), tam=.002), manoI=palma('I', (-.045, 1.120, .640), (.90, .35, .10), (0, .05, -1), .35, 'C', polo=(1.0, -.6, .05)), masc=1.0, parpadoD=.05, parpadoI=.05, cejaD=.10, cejaI=.10); h = con(g, cabeza=(-4, 0, 4), feliz=1.0)
    f_ = con(G0()); f_['raiz_g'][0] = -360; f_['tro'][10] = 1.0
    def suma(p, t): k = tramo(t, .40, .74, .05, .05); mas(p, hombroD=(6*k*abs(math.sin(TAU*t*6)), 0), hombroI=(6*k*abs(math.sin(TAU*t*6)), 0), torso=(2*k*math.sin(TAU*t*12), 0, 0))
    return claves([(0, z), (.110, a), (.260, g), (.380, g), (.460, h), (.740, h), (T_KAS, f_)], suma=suma)
def fx_kawarimi_sale(t, W, pos): return junta(humitos(t, .0, V(0, .6, .2), 8, 1.0, .55, sube=.4), nieve(t, .24, V(0, .05, .1), 8, .8, .45))
T_KUN = 1.15
def _kunai():
    """Tira el clavo con la cuerda y después jala con todo el cuerpo, como en el trineo. ¡Hop, hop!"""
    a = GU(cadera=(.020, -.150, -.090), giro=(-2, 30, 0), torso=(-8, 26, -4), cabeza=(4, -46, 3), pieD=pie(.110, .060, .170, 0, 14, -8), pieI=PZ(-.150, -.210, -36), manoD=palma('D', (.560, 1.480, -.240), (-.20, .80, -.45), (-.3, .4, .9), .55, 'T', polo=(1.0, .4, -.4)), shu=0, **ENV, **FUERZA); g = GU(cadera=(.030, -.180, .100), giro=(12, 0, 0), torso=(14, -6, 2), cabeza=(-8, 4, 0), pieD=PZ(.120, .340, 8), pieI=PZ(-.150, -.210, -44, talon=36), manoD=palma('D', (.220, 1.260, .740), (-.05, .10, 1), (-.2, -.97, 0), .15, 'R', polo=(1.0, .1, -.2)), manoI=palma('I', (-.300, .980, .440), (.3, .0, .9), (.6, -.6, 0), .8, 'T'), shu=0, **ENV, **FUERZA)
    T_ = lambda z, y, zc, tx, l: GU(cadera=(0, -.260, zc), giro=(tx, 0, 0), torso=(-4, 14 if l else -14, 0), cabeza=(-tx*.6, -10 if l else 10, 0), pieD=PZ(.120, .330, 16), pieI=PZ(-.150, -.100, -34), manoD=puño('D', (.060, y, z if l else z + .26), (-.10, .20, .98), (-.45, -.70, .15), 'R', polo=(1.0, -.4, -.4)), manoI=puño('I', (-.060, y, z + .26 if l else z), (.10, .20, .98), (.45, -.70, .15), 'R', polo=(1.0, -.4, -.4)), shu=0, **ENV, **{**FUERZA, 'cenoD': 22, 'cenoI': 22, 'gola': .3}); t1, t2, t3 = T_(.40, 1.02, -.060, -6, 1), T_(.36, 1.00, -.140, -13, 0), T_(.34, .98, -.170, -16, 1); r = GU(cadera=(0, -.130, 0), shu=0)
    f = claves([(0, G0()), (.120, a), (.200, g), (.330, con(g, cadera=(.030, -.190, .080))), (.430, t1), (.580, t2), (.730, t3), (.880, con(t3, cadera=(0, -.24, -.12), giro=(-10, 0, 0))), (1.02, r), (T_KUN, G0())]); return lambda t: trae(f(t), t, .01, T_KUN - .12)
def fx_kunai(t, W, pos):
    d = {}; m_ = palma_c(W, pos, 'D')
    if t < .205: k = min(1, max(0, (t - .01)/.05)); d['KunaiG'] = (m_, W['ManoD'] @ M_(E_['e'].ma['D']['d'], E_['e'].ma['D']['n']) @ M_(V(0, 0, 1), Y1).T, k) if k > .02 else (m_, I3, .002)
    k = tramo(t, .02, 1.02, .06, .06)
    if k > .02:                                                                                                         # el rollo de cuerda que le cuelga de la otra mano
        b = palma_c(W, pos, 'I'); [d.update({f'Soga{i}': (b + V(.02*math.sin(i), -.10 + .085*math.cos(g), .085*math.sin(g)), rx(-g) , .62*k)}) for i in range(8) for g in (TAU*i/8,)]
    return junta(d, copitos(t, .200, fijo('ku', t, .202, m_), 3, .3, .3, e=.8), nieve(t, .43, V(0, .04, .35), 5, .5, .4), nieve(t, .58, V(0, .04, .30), 5, .6, .4, 5, 4))
T_HUM = 1.35
def _humo():
    """Una bomba de humo contra el suelo. El humo pica, y un husky no fue hecho para no estornudar."""
    a = GU(cadera=(0, -.040, 0), giro=(-2, 0, 0), torso=(-8, 8, 0), cabeza=(-4, 0, 0), manoD=palma('D', (.340, 1.660, .180), (-.1, .85, .3), (0, .1, 1), .5, 'T', polo=(1.0, .3, -.2)), shu=0, **FUERZA); g = GU(cadera=(0, -.310, .020), giro=(18, 0, 0), torso=(22, 0, 0), cabeza=(-10, 0, 0), pieD=PZ(.130, .200, 22), pieI=PZ(-.150, -.150, -36, talon=18), manoD=palma('D', (.180, .640, .560), (-.05, -.75, .60), (0, -.7, -.7), .1, 'R', polo=(1.0, 0, -.4)), shu=0, **FUERZA)
    s = GU(cadera=(0, -.270, -.010), giro=(12, 0, 0), torso=(12, 0, 0), cabeza=(-6, 0, 6), pieD=PZ(.130, .200, 22), pieI=PZ(-.150, -.150, -36, talon=14), shu=0, manoD=palma('D', (.050, 1.310, .690), (-.20, .97, .10), (-.7, 0, -.7), .75, 'C', polo=(1.0, -.6, 0)), **{**SERIO, 'parpadoD': .30, 'parpadoI': .30}); i_ = con(s, torso=(2, 0, 0), cabeza=(-22, 0, 0), parpadoD=.85, parpadoI=.85, cejaD=.12, cejaI=.12, nariz=-6, manoD=palma('D', (.260, 1.180, .560), (-.3, .8, .5), (0, -.3, .9), .3, 'T')); e_ = con(s, cadera=(0, -.300, .010), torso=(26, 0, 0), cabeza=(24, 0, 0), parpadoD=1, parpadoI=1, gola=.4, dobla=(.7, .7), manoD=palma('D', (.300, .960, .480), (-.3, .3, .9), (0, -.8, -.3), .3, 'T')); d = GU(cadera=(0, -.150, 0), shu=0, **{**SERIO, 'parpadoD': .02, 'parpadoI': .02, 'cejaD': .10, 'cejaI': .10, 'mirada': (9, 0)})
    f = claves([(0, G0()), (.095, a), (.180, g), (.300, s), (.620, s), (.760, i_), (.860, i_), (.905, e_), (1.00, e_), (1.13, d), (T_HUM, G0())]); return lambda t: trae(f(t), t, .01, T_HUM - .12)
def fx_humo(t, W, pos):
    k = min(1, max(0, (t - .01)/.05)) if t < .180 else 0; d = {'Nieve0': (palma_c(W, pos, 'D'), I3, 1.5*k)} if k > .02 else {}
    return junta(d, humitos(t, .185, V(0, .10, .45), 8, 1.5, .85, sube=.45, e=2.6), nieve(t, .185, V(0, .05, .45), 6, .8, .4, 1), copitos(t, .905, en_cab(W, pos, 0, -.12, .62), 5, .5, .4, sube=.2))
T_CLO = 1.30
def _clones():
    """Un sello con las dos manos y de su sombra salen los otros. Uno le pregunta algo; él, que siga, que siga."""
    a = GU(cadera=(0, -.180, 0), giro=(6, 0, 0), torso=(8, 0, 0), cabeza=(8, 0, 0), pieD=PZ(.120, .180, 22), pieI=PZ(-.140, -.140, -34), shu=0, **SELLO(), **ENV, **{**FUERZA, 'parpadoD': .95, 'parpadoI': .95}); g = con(a, cadera=(0, -.215, .020), torso=(11, 0, 0), cabeza=(-4, 0, 0), parpadoD=.18, parpadoI=.18, gola=.35, falda=.3, viento=1.5, **SELLO(1.215, .580)); q = GU(cadera=(.010, -.150, .040), giro=(5, 6, 0), torso=(6, 10, 0), cabeza=(-2, -12, 0), pieD=PZ(.120, .270, 14), pieI=PZ(-.150, -.190, -44, talon=14), shu=0, manoD=palma('D', (.280, 1.260, .760), (0, .06, 1), (-1, 0, 0), .55, 'R', polo=(1.0, -.2, -.3)), manoI=palma('I', (-.120, 1.120, .420), (.1, .95, .2), (.9, 0, .4), .4, 'R', polo=(1.0, -.6, -.2)), **ENV, **FUERZA)
    f = claves([(0, G0()), (.120, a), (.180, a), (.215, g), (.480, g), (.620, q), (.960, q), (T_CLO, G0())]); return lambda t: trae(f(t), t, .01, T_CLO - .12)
def fx_clones(t, W, pos): return junta(humitos(t, .200, V(0, .15, 0), 8, 1.3, .55, sube=.35, e=1.8), anillos(t, .195, V(0, .06, 0), 2, PLANO, 1.0, 7.0, .50), ronda_(t, .20, .95, V(0, .9, 0), 8, .75, .9))
T_PAC = 1.45
def _pacto():
    """Clava la espada, apoya la pata y jura, muy serio, no contarle esto a nadie. La sombra le sube por las patas y los ojos se le encienden."""
    ES = dict(espL=(1, -.030, .770, .520, 0, -1, .06, 0, .1, 1)); K_ = dict(cadera=(0, -.400, 0), giro=(12, 0, 0), torso=(16, 0, 0), pieD=PZ(.150, .240, 16), pieI=PZ(-.130, -.170, -20, talon=54), shu=0); MN = dict(manoI=puño('I', (-.030, .850, .505), (0, 1, 0), (.75, 0, .65), 'R', polo=(1.0, -.3, -.4)), manoD=palma('D', (.030, .960, .520), (-.75, .30, .55), (0, -.95, .2), .35, 'R', polo=(1.0, -.4, -.3)))
    a = GU(cadera=(0, -.060, 0), torso=(-6, 0, 0), cabeza=(-4, 0, 0), manoD=palma('D', (.200, 1.080, .560), (-.75, .30, .55), (0, -.95, .2), .35, 'R', polo=(1.0, -.3, -.3)), shu=0, **espada((-.400, 1.480, .420), (.30, -.93, .22), (.2, .1, 1), d=(.5, .1, .85), polo=(1.0, .1, -.4)), **FUERZA); g = GU(cabeza=(16, 0, 0), **K_, **ES, **MN, **{**FUERZA, 'parpadoD': 1, 'parpadoI': 1}); h = con(g, cadera=(0, -.385, 0), torso=(10, 0, 0), cabeza=(-6, 0, 0), parpadoD=.30, parpadoI=.30, cenoD=24, cenoI=24, pupila=1.0, gola=.45, viento=2.0, falda=.3, orejaD=(-12, 0, 0), orejaI=(-12, 0, 0))
    r = GU(cadera=(0, -.150, 0), shu=0, gola=.3, **espada((-.480, 1.100, .300), (-.40, .86, .30), (-.6, -.3, .7), d=(.35, .25, .9), polo=(1.0, -.4, -.4)))
    f = claves([(0, G0()), (.110, a), (.200, g), (.560, g), (.700, h), (1.060, h), (1.240, r), (T_PAC, G0())], suma=lambda p, t: mas(p, torso=(0, 0, .7*tramo(t, .60, 1.05, .05, .1)*math.sin(TAU*t*22)))); return lambda t: trae(f(t), t, .01, T_PAC - .12)
def fx_pacto(t, W, pos): return junta(nieve(t, .205, V(0, .05, .52), 6, .5, .4), *(humitos(t, .24 + .22*i, V(0, .05, .10), 4, .85, .80, base=4*(i % 2), sem=30 + i, sube=.9, e=1.3) for i in range(4)), anillos(t, .200, V(0, .06, .3), 2, PLANO, .6, 5.0, .55), {'Destello0': (en_cab(W, pos, .115, .03, .33), rz(t*3), 1.1*campana(t, .74, .10)), 'Destello1': (en_cab(W, pos, -.115, .03, .33), rz(t*3), 1.1*campana(t, .78, .10))} if .60 < t < 1.0 else {})

# ------------------------------------------------------------------------------ cuando le pegan
T_IMP, T_IMF = .44, .80
def impacto(G, G0_):
    """Le duele y no lo dice: un ojo cerrado y la oreja doblada. G: la guardia de la clase que sea."""
    g = G(cadera=(.020, -.135, -.080), giro=(-6, -34, 3), torso=(-10, 6, -7), cabeza=(-8, 14, -15), **{**OYE, 'masc': 1 if G is GU else 0, 'boca': 0 if G is GU else 11, 'parpadoD': .55, 'parpadoI': .98, 'dobla': (.9, .1), 'gola': .30}, pieI=PZ(-.150, -.260, -52, talon=8)); return claves([(0, G0_()), (.055, g), (.14, con(g, cabeza=(-5, 10, -8), torso=(-5, 4, -4))), (T_IMP, G0_())])
def impacto_fuerte(G, G0_, **lleva_):
    """De los que duelen: se le sale la máscara y se le sale el grito. Después se sacude la nieve de la cabeza y hace como que nada."""
    g = G(cadera=(.045, -.190, -.110), giro=(6, -36, 7), torso=(15, 10, -15), cabeza=(6, 16, -20), pieD=PZ(.115, .150, 10), pieI=PZ(-.150, -.280, -50, y=.02, talon=10), **{**OYE, 'boca': 26, 'parpadoD': -.05, 'parpadoI': .05, 'gola': .5, 'pupila': .30, 'dobla': (.8, .8)}, **lleva_); s = G(cadera=(0, -.140, -.040), torso=(10, 0, 0), cabeza=(6, 0, 0), masc=0, parpadoD=1, parpadoI=1, cenoD=0, cenoI=0)
    def suma(p, t): k = tramo(t, .32, .66, .06, .10); w = math.sin(TAU*(t - .32)*6.0); p['cabeza'][1] += 24*k*w; p['cabeza'][2] += 9*k*math.sin(TAU*(t - .32)*6.0 + 1); p['gola'][0] += .3*k; mas(p, orejaD=(0, -22*k*abs(w), 0), orejaI=(0, -22*k*abs(w), 0))
    return claves([(0, G0_()), (.060, g), (.16, con(g, cadera=(.050, -.175, -.130), torso=(13, 8, -12))), (.36, s), (.60, s), (T_IMF, G0_())], suma=suma)
def fx_impacto_fuerte(t, W, pos): return copitos(t, .40, en_cab(W, pos, 0, .20, 0), 7, .8, .40, sube=.4)
def _impacto_fuerte(): return impacto_fuerte(GU, G0, manoD=COPO((.660, 1.180, .160), (-.2, .4, .9), (.6, .5, .5)), **espada((-.560, .900, .160), (-.50, .30, .80), (0, -.8, .4), polo=(1.0, -.2, -.6)))
T_ATU, T_CAE, T_CAI, T_LEV = 2.4, 1.05, 3.6, 1.60
def p_aturdido(t):
    """Mareado: las rodillas se le juntan, la lengua cuelga y cada ojo mira para donde quiere. Los copos le dan vueltas en la cabeza."""
    T = T_ATU; a = TAU*t/T; w, c = math.sin(a), math.cos(a); p = QUI(cadera=(.040*w, -.150 - .02*math.cos(2*a), .020*c), giro=(5 + 4*c, -4, 6*w), torso=(9 + 3*c, 0, 6 - 8*math.sin(a - .4)), cabeza=(6 + 9*math.cos(a - .8), 0, -4 + 14*math.sin(a - .8)), boca=13, lengua=(.7, .8), sonrie=(.3, -.4), parpB=(0, 0), parpadoD=.10, parpadoI=.42, cenoD=-8, cenoI=-12, cejaD=.11, cejaI=.06, pupila=.34, mirada=(10*math.cos(a*2), 8*math.sin(a*2)), dobla=(.5 + .3*w, .5 - .3*w), pieD=PZ(-.010, .080, -16), pieI=PZ(.010, -.040, 14), cola=(-14, 12*w, 10*c), colaF=(0, .55, 0, 0, 0), manoD=CON_COPO)
    mas(p, manoD=mm(.02*w, -.06 + .02*c, .03), manoI=mm(.02*w, -.03 + .015*c, .02)); return p
def fx_aturdido(t, W, pos): c = en_cab(W, pos, 0, .40, .0); return {f'Copito{i}': (c + V(.40*math.cos(g), .05*math.sin(2*g), .40*math.sin(g)), ry(-g*2) @ rx(.5), 1.35 + .15*math.sin(3*g)) for i in range(5) for g in (TAU*(t/T_ATU*2 + i/5),)}
def _TUMBADO(**k):
    """De costado, hecho una rosca como duermen los huskies en la nieve, pero con la lengua afuera."""
    return con(**{**dict(cadera=(.190, -.440, -.020), giro=(4, 0, 84), torso=(12, -4, 4), cabeza=(14, 0, 74), masc=0, parpadoD=1, parpadoI=1, cenoD=-8, cenoI=-8, sonrie=(-.1, -.1), parpB=(0, 0), boca=9, lengua=(.7, .6), dobla=(.9, .3), pieD=pie(-.100, .200, .200, 0, 4, 6, 0, 1), pieI=pie(.040, .080, .250, 0, -4, 16, 0, 1), manoD=palma('D', (.260, .920, .520), (-.70, .30, .60), (0, -.8, -.5), .35, 'T', polo=(1.0, -.6, .2)), manoI=palma('I', (-.400, 1.190, .400), (.40, .80, .10), (.7, -.3, 0), .20, 'T', polo=(.8, -.8, .3)), colaF=(0, 0, .55, 0, 0), cola=(-20, 30, 0)), **GUARDA('suelo'), **k})
def _cae():
    """Cae como en las películas: gira, se lleva la pata al pecho, estira la otra hacia el cielo… se queda un rato así, por si alguien lo aplaude, y recién entonces se cae."""
    a = QUI(cadera=(.010, -.110, -.070), giro=(-6, -8, 0), torso=(-13, 4, -8), cabeza=(-14, 6, -14), shu=0, manoD=palma('D', (.060, 1.170, .520), (-.90, .30, .1), (0, 0, -1), .25, 'T', polo=(1.0, -.6, -.1)), **{**OYE, 'boca': 24, 'parpadoD': -.05, 'parpadoI': -.05, 'pupila': .30, 'gola': .4, 'dobla': (.8, .8)}); b = con(a, cadera=(.020, -.330, -.060), giro=(-4, 0, 6), torso=(-14, 0, -6), cabeza=(-22, 0, 10), parpadoD=.35, parpadoI=.55, boca=14, gola=.1, pieD=PZ(.090, .150, 14, talon=20), pieI=PZ(-.110, -.110, -20, talon=46), manoD=palma('D', (.260, 1.700, .340), (.05, .95, .30), (0, -.3, .95), .10, 'T', polo=(1.0, 0, -.2)), **GUARDA('suelo'))
    c = con(_TUMBADO(), cadera=(.120, -.420, -.030), giro=(6, 0, 40), torso=(4, 0, 10), cabeza=(-4, 0, 34), parpadoD=.80, parpadoI=.80, pieD=pie(.060, 0, .180, 10, 6, 0, 0, .3), pieI=pie(-.020, .040, .020, 20, -6, 0, 0, .3), manoD=palma('D', (.560, 1.240, .300), (.60, .70, .30), (0, -.3, .95), .15)); d = _TUMBADO(); r = con(d, giro=(4, 0, 80), cadera=(.185, -.425, -.020), cabeza=(14, 0, 66))
    return claves([(0, G0()), (.12, a), (.32, b), (.52, con(b, manoD=palma('D', (.270, 1.720, .330), (.05, .95, .30), (0, -.3, .95), .30, 'T', polo=(1.0, 0, -.2)))), (.67, c), (.78, con(d, cabeza=(14, 0, 82))), (.86, r), (.95, d), (T_CAE, d)])
def fx_cae(t, W, pos): return junta(nieve(t, .770, V(.45, .05, -.10), 6, .8, .26), nieve(t, .780, V(.95, .05, .10), 6, .8, .26, 6, 4), polvo(t, .770, V(.70, .05, 0), 4, .8, .26, base=0, abre=.5))
def p_caido(t):
    """Está en el suelo, pero abre un ojo para ver si alguien viene. Lo cierra rápido."""
    T = T_CAI; b = aire(t, T/2); k = tramo(t, 1.70, 2.60, .06, .08); p = _TUMBADO(); mas(p, respira=1.9*b, torso=(-1.0*b, 0, 0), cola=(2*b, 0, 14*campana(t, .9, .30)), parpadoD=-.72*k, cejaD=.08*k, lengua=(-.5*k, 0), mirada=(8*k*math.sin(TAU*(t - 1.7)*1.4), 0)); return p
def fx_caido(t, W, pos):
    d = {}
    for i in range(5): u = (t/T_CAI + i/5) % 1.0; d[f'Copito{i}'] = (V(.30 + .22*i - .10*math.sin(TAU*u), 1.15*(1 - u) + .12, .05 + .16*math.sin(i*2.4)), ry(3*u + i) @ rx(.6), 1.2*nace(u, .15, .15))
    return d
def _levanta():
    """Se sienta de golpe, se sacude la nieve entero, desde el hocico hasta la cola, y se levanta como si lo hubiera planeado."""
    d = _TUMBADO(); a = con(d, cadera=(.130, -.420, -.030), giro=(4, 0, 44), torso=(10, 0, -4), cabeza=(6, 0, 18), parpadoD=.55, parpadoI=.40, sonrie=(-.2, -.2), lengua=(0, 0), boca=4, manoD=palma('D', (.640, .230, .300), (.30, -.30, .90), (0, -1, 0), .05, 'R', polo=(1.0, .3, -.5)), manoI=palma('I', (-.180, .740, .420), (.2, -.5, .8), (0, -.8, -.5), .2, 'T')); g = GUARDA('suelo')
    b = con(P0(), cadera=(0, -.330, -.030), giro=(16, 0, 0), torso=(20, 0, 0), cabeza=(10, 0, 0), parpadoD=1, parpadoI=1, pieD=PZ(.130, .140, 26), pieI=PZ(-.130, -.100, -30), manoD=palma('D', (.300, .420, .470), (.10, -.60, .75), (0, -.8, -.6), .10, 'R', polo=(1.0, .2, -.4)), manoI=palma('I', (-.300, .420, .470), (-.10, -.60, .75), (0, -.8, -.6), .10, 'R', polo=(1.0, .2, -.4)), gola=.4, **g)
    c = QUI(cadera=(0, -.130, 0), giro=(9, 0, 0), torso=(12, 0, 0), cabeza=(6, 0, 0), **{**g, 'shu': 0}); l = QUI(cadera=(.020, -.010, 0), torso=(-5, 0, -4), cabeza=(-6, 0, 6), **ORGULLO)
    def suma(p, t):
        k = tramo(t, .56, 1.04, .07, .12); w = math.sin(TAU*(t - .56)*6.2); mas(p, cabeza=(0, 26*k*w, 10*k*math.sin(TAU*(t - .56)*6.2 + .8)), torso=(0, 14*k*math.sin(TAU*(t - .56)*6.2 - .9), 0), giro=(0, 8*k*math.sin(TAU*(t - .56)*6.2 - 1.6), 0), cola=(0, 26*k*math.sin(TAU*(t - .56)*6.2 - 2.4), 14*k*w), orejaD=(0, -20*k*abs(w), 0), orejaI=(0, -20*k*abs(w), 0)); p['gola'][0] += .4*k
    return claves([(0, d), (.24, a), (.50, b), (1.00, b), (1.16, c), (1.34, l), (T_LEV, P0())], suma=suma)
def fx_levanta(t, W, pos): return junta(*(nieve(t, .60 + .10*i, V(0, .70, .10), 6, 1.0, .50, 6*(i % 2), i, .5) for i in range(4)), copitos(t, .62, V(0, .9, .1), 8, 1.1, .60, sube=.4))
T_HER = 2.2
def p_herido(t):
    """Con poca vida: la espada de bastón, la lengua afuera y una oreja caída. «Estoy bien». No está bien."""
    T = T_HER; b = aire(t, T/2); s = S_(t, T); p = QUI(cadera=(-.030, -.180, .020), giro=(12, -6, -4), torso=(19, -10, 5), cabeza=(8, 0, -8), masc=0, boca=14, lengua=(.6, .5), sonrie=(-.4, -.4), parpB=(0, 0), parpadoD=.45, parpadoI=.60, cenoD=-15, cenoI=-15, cejaD=.08, cejaI=.08, dobla=(1.0, .25), pieD=PZ(.060, .110, 18), pieI=PZ(-.080, -.060, -30), colaF=(0, .85, 0, 0, 0), shu=0, manoD=palma('D', (.170, .980, .420), (-.80, -.10, .30), (-.3, 0, -1), .20, 'T', polo=(1.0, -.6, -.3)))
    mas(p, cadera=(0, -.020*b, 0), torso=(-5.0*b, 0, .8*s), cabeza=(-4*b, 1.5*s, 1.2*s), boca=5*b, respira=2.8*b, lengua=(0, .12*b), cola=(0, 5*S_(t, T, .1), 0), parpadoD=.5*parpadeo(t, 1.7), parpadoI=.4*parpadeo(t, 1.7), manoI=mm(0, -.05 - .010*b, .03)); return p
T_VIC = 2.6
AULLIDO = dict(masc=0, boca=33, lengua=(0, -.2), sonrie=(.2, .2), parpB=(.2, .2), parpadoD=.97, parpadoI=.97, cejaD=.12, cejaI=.12, cenoD=-10, cenoI=-10, orejaD=(-14, 0, 0), orejaI=(-14, 0, 0), dobla=(0, 0))
def _victoria():
    """Subió de nivel: iba a hacer algo discreto. Aguanta, aguanta… ¡AÚÚÚ! Le sale con aurora y todo."""
    PU = lambda y: dict(manoD=puño('D', (.230, y, .440), (-.40, .85, .20), (-.3, 0, .95), 'T', polo=(1.0, -.6, -.2)), manoI=puño('I', (-.230, y, .440), (.40, .85, .20), (.3, 0, .95), 'T', polo=(1.0, -.6, -.2))); L = GUARDA(); a = QUI(cadera=(0, -.100, 0), giro=(7, 0, 0), torso=(8, 0, 0), cabeza=(8, 0, 0), **PU(1.060), **L); b = con(a, cadera=(0, -.190, 0), giro=(11, 0, 0), torso=(14, 0, 0))
    U_ = lambda x, y: dict(manoD=palma('D', (x, y, .120), (.35, .92, .10), (0, .2, 1), .0, 'T', polo=(1.0, -.1, -.3)), manoI=palma('I', (-x, y, .120), (-.35, .92, .10), (0, .2, 1), .0, 'T', polo=(1.0, -.1, -.3))); g = QUI(raiz=(0, .200, 0), cadera=(0, .030, 0), torso=(-14, 0, 0), cabeza=(-34, 0, 0), pieD=pie(-.010, .230, -.020, 0, 8, 56, 0, .8), pieI=pie(.010, .090, .030, 0, -8, 26, 0, .8), falda=.4, gola=.5, colaF=(.6, 0, 0, 0, 0), **U_(.560, 1.640), **AULLIDO, **L); h = con(g, raiz=(0, 0, 0), cadera=(0, -.110, 0), pieD=PZ(.120, .080, 22), pieI=PZ(-.120, -.060, -28), falda=.3); z = con(h, cadera=(0, -.020, 0), torso=(-13, 0, 4), cabeza=(-38, 0, 5)); f = QUI(cadera=(0, -.030, 0), torso=(3, 0, 0), cabeza=(6, 0, 0), **{**OYE, 'boca': 0, 'parpadoD': -.05, 'parpadoI': -.05, 'mirada': (9, 0), 'dobla': (.5, .5)}, manoD=palma('D', (.045, 1.520, .640), (-.96, .22, .10), (0, .05, -1), .12, 'C', polo=(1.0, -.75, .05)), manoI=SUELTA, **L)
    def suma(p, t): k = tramo(t, .24, .70, .06, .04); secreto(p, t, k*.9); se_le_escapa(p, t, tramo(t, .80, 2.0, .10, .20), 3.4, 22); w = tramo(t, .95, 1.85, .10, .10); mas(p, cabeza=(1.5*w*math.sin(TAU*t*5.5), 4*w*math.sin(TAU*t*.9), 0), boca=2.5*w*math.sin(TAU*t*5.5))
    return claves([(0, P0()), (.22, a), (.62, a), (.72, b), (.86, g), (1.02, h), (1.20, z), (1.82, z), (2.02, f), (2.28, f), (T_VIC, P0())], suma=suma)
def fx_victoria(t, W, pos):
    d = {}; b = fijo('vi', t, .90, V(0, 1.55, .35))
    for i in range(8):
        u = (t - .88 - .10*i)/1.05; g = TAU*(i*.382)
        if 0 < u < 1: d[f'Secreto{i}'] = (b + V(math.sin(g + 1.6*u)*(.15 + .75*u), .15 + 1.25*suave(u), math.cos(g + 1.6*u)*(.15 + .55*u)), rz(.35*math.sin(5*u + i)), 1.35*nace(u, .16, .30))
    return junta(d, copitos(t, .86, V(0, 1.2, .1), 12, 1.4, 1.2, sube=.6, e=1.4), nieve(t, 1.00, V(0, .05, .05), 8, .8, .45))

def clips():
    GG, KK, II = ('G', 'G'), ('K', 'K'), ('I', 'I')
    return [('Ataque1', TG, _ataque1(), fx_ataque1, 60, GG), ('Ataque2', TG, _ataque2(), fx_ataque2, 60, GG), ('Ataque3', TG, _ataque3(), fx_ataque3, 60, GG), ('Lanza1', TG, _lanza1(), fx_lanza1, 60, GG), ('Lanza2', TG, _lanza2(), fx_lanza2, 60, GG), ('Zarpazo1', TG, _escarba(), fx_escarba, 60, KK), ('Zarpazo2', TG, _patada(), fx_patada, 60, KK),
            ('Abanico', T_ABA, _abanico(), fx_abanico, 60, GG), ('Bomba_sapo', T_BSA, _bomba_sapo(), fx_bomba_sapo, 60, GG), ('Dardo', T_DAR, _dardo(), fx_dardo, 60, GG), ('Niebla', T_NIE, _niebla(), fx_niebla, 60, GG), ('Mil_estrellas', T_MIL, _mil(), fx_mil, 60, GG),
            ('Relampago', T_REL, _relampago(), fx_relampago, 60, GG), ('Iaido', T_IAI, _iaido(), fx_iaido, 60, GG), ('Iaido_contra', T_IAC, _iaido_contra(), fx_iaido_contra, 60, ('-', 'G')), ('Corte_rapido', T_COR2, _corte_rapido(), fx_corte_rapido, 60, GG), ('Viento_norte', T_VNO, _viento_norte(), fx_viento_norte, 60, GG), ('Danza_luna', T_DLU, _danza_luna(), fx_danza_luna, 60, GG),
            ('Kawarimi', T_KAW, _kawarimi(), fx_kawarimi, 60, ('G', '-')), ('Kawarimi_sale', T_KAS, _kawarimi_sale(), fx_kawarimi_sale, 60, ('-', 'G')), ('Kunai', T_KUN, _kunai(), fx_kunai, 60, GG), ('Humo', T_HUM, _humo(), fx_humo, 60, GG), ('Clones', T_CLO, _clones(), fx_clones, 60, GG), ('Pacto', T_PAC, _pacto(), fx_pacto, 60, GG),
            ('Impacto', T_IMP, impacto(GU, G0), None, 60, GG), ('Impacto_fuerte', T_IMF, _impacto_fuerte(), fx_impacto_fuerte, 60, GG), ('Aturdido_loop', T_ATU, p_aturdido, fx_aturdido, 30, '-'), ('Cae', T_CAE, _cae(), fx_cae, 60, ('G', '-')), ('Caido_loop', T_CAI, p_caido, fx_caido, 30, '-'), ('Levanta', T_LEV, _levanta(), fx_levanta, 60, ('-', 'I')), ('Herido_loop', T_HER, p_herido, None, 30, '-'), ('Victoria', T_VIC, _victoria(), fx_victoria, 30, II)]
