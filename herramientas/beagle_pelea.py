"""El Beagle rastreador, disparando: la seguidilla con la escopeta (y con el rifle, que se toma igual) y con las dos pistolas, los zarpazos cuando no lleva arma y un gesto propio para cada una de sus
quince habilidades. Aquí está lo que hace el cuerpo; las balas, el humo, las hojas y los pétalos los dibuja el juego desde la boca del cañón (beagle_tiros.py).

Los segundos salen del juego: el golpe normal sale a los 0,32 s; las habilidades, a los 0,20 más su retraso: Ráfaga, cuatro desde los 0,35 cada 0,15; Aliento de dragón, a los 0,50; Lluvia de plomo,
cinco desde los 0,40 cada 0,20; Doble Eagle, seis desde los 0,20 cada 0,12; Danza de plomo, ocho desde los 0,20 cada 0,25. El Tiro a la cabeza se apunta antes, un segundo entero (Apunta).
SALE dice cuándo sale cada una y TIROS, todos los tiros: lo leen los efectos, los sonidos y la película. Salen de Guardia y vuelven a Guardia ('g', la de las pistolas).
"""
import beagle_clips as K
from beagle_clips import *
import esfinge_pelea as P
from esfinge_pelea import D_, PD, PI_, junto, tiembla, alc, fijo, TG
import esfinge_clips as C
SALE, TIROS, FORMA = {}, {}, {}                                                                                         # clip: cuándo sale · todos sus tiros, (segundo, mano) · con qué arma
CIERRA = dict(parpadoD=1, parpadoI=1)
OJO = dict(parpadoD=.86, parpadoI=.10, cenoD=10, cenoI=12, cejaD=-.05, cejaI=-.03, pupila=.70, sonrie=(.1, .1), grune=(.1, .1), boca=0)          # apunta con el derecho, el otro cerrado
BRAVO = dict(cenoD=13, cenoI=13, cejaD=-.04, cejaI=-.04, parpadoD=.20, parpadoI=.20, pupila=.70, grune=(.35, .35), sonrie=(.5, .5))
FELIZ_ = dict(sonrie=(1, 1), cejaD=.16, cejaI=.16, cenoD=-6, cenoI=-6, parpadoD=.0, parpadoI=.0, pupila=1.0)
def AR(Q, f, a=(0, 1, 0), x2=X2, **k): return ar(alc('I', Q), f, a, None if x2 is None else x2*(1 if not ELLA else .96), **k)
def DOS(QI, fI, QD, fD, aI=(0, 1, 0), aD=(0, 1, 0), **k): return dos(alc('I', QI), fI, alc('D', QD), fD, aI, aD, **k)

# ------------------------------------------------------------------------------ apuntar y patear
ENCARA = ((-.255, 1.215, .430), (.095, .010, 1), (-.16, 1, 0))
def APU(up=0.0, z=0.0, x2=X2, **k):
    """El arma al hombro, la mejilla contra la culata y un ojo cerrado."""
    Q, f, a = ENCARA; return GU(**{**dict(cadera=(.005, -.120, .030), giro=(4, -28, 0), torso=(7, -12, 3), cabeza=(4, 34, el(11, 9)), pieD=PD(.055, .275, 0, 8), pieI=PI_(-.085, -.215, t=9, a=-44), **OJO), **AR(V(*Q) + V(0, up, z), f, a, x2), **k})
def rodilla(**k):
    """Con una rodilla en el suelo."""
    return APU(**{**dict(cadera=(.010, -.330, .010), giro=(2, -30, 0), torso=(5, -10, 2), cabeza=(3, 34, el(10, 8)), pieD=PD(.085, .285, 0, 10), pieI=pie(-.095, .020, -.330, 52, -30)), **AR((-.245, .905, .440), (.095, .020, 1), (-.16, 1, 0)), **k})
def patea(p, k, sube=1.0, l='DI', **q_):
    """El culatazo del tiro: el arma se va para atrás y para arriba, él con ella, y las orejas se le vuelan."""
    q = con(p, **{**dict(boca=8, parpadoD=.85, parpadoI=.70), **q_}); R = rx(-rad(13*k*sube))
    for h in l: m_ = q['mano' + h]; m_[:3] += V(0, .030*k*sube + max(0, m_[2] - .30)*math.sin(rad(13*k*sube)), -.085*k); m_[3:6], m_[6:9] = R @ m_[3:6], R @ m_[6:9]
    mas(q, torso=(-8*k, 0, 0), cadera=(0, .010*k, -.050*k), cabeza=(-5*k, 0, 0), orejaD=(18*k, 22*k, 0), orejaI=(18*k, 22*k, 0), viento=1.2*k); return q
def brinca(p, l, k=1.0, **q_):
    """El salto de la pistola al tirar, en cada mano que tira."""
    q = con(p, **{**dict(boca=6), **q_}); R = rx(-rad(30*k))
    for h in l: m_ = q['mano' + h]; m_[:3] += V(0, .060*k, -.080*k); m_[3:6], m_[6:9] = R @ m_[3:6], R @ m_[6:9]
    mas(q, torso=(-3*k, (5 if l == 'D' else -5 if l == 'I' else 0)*k, 0), orejaD=(4*k, 14*k, 0), orejaI=(4*k, 14*k, 0)); return q
def bombea(a, t0, d=.16):
    """Con la izquierda corre la madera del cañón: cla-clac."""
    q = con(a, boca=2); b = con(q); b['dosm'][1] = .235; mas(b, manoI=mm(0, -.010, .012), cabeza=(2, 0, 0)); return [(t0, q), (t0 + d*.45, b), (t0 + d, q)]
def tiro(n, T, K_, L, forma=0, suma=None, fx=None, fps=60, u=None):
    """Arma un clip de tiros. L: [(segundo, mano)], 'I' la derecha suya (el arma), 'D' la otra pistola, 'DI' las dos."""
    SALE[n], TIROS[n], FORMA[n] = (L[0][0] if L else .20), L, forma; r = GP0 if forma == 1 else G0
    f = claves([(0, r())] + K_ + [(T, r())], suma=suma); return (n, T, f, fx, fps, u or (('g', 'g') if forma == 1 else ('G', 'G')))

# ------------------------------------------------------------------------------ la seguidilla
def _ataque1(): a = APU(); r = patea(a, .80); return [(.170, a), (.320, a), (.365, r), (.480, con(a, boca=3))]
def _ataque2():
    """Desde la cadera, con el cuerpo encima."""
    a = GU(cadera=(.020, -.155, .060), giro=(8, -16, 0), torso=(10, -12, 0), cabeza=(-2, 14, el(-5, 5)), pieD=PD(.060, .330, 0, 8), **BRAVO, **AR((-.330, 1.000, .430), (.14, .05, 1))); return [(.160, a), (.320, a), (.365, patea(a, .95)), (.500, con(a, boca=4))]
def _ataque3():
    """Le da una vuelta entera en el dedo y dispara con una sola mano."""
    s = dict(cadera=(0, -.085, 0), giro=(3, -20, 0), torso=(-2, -10, 3), cabeza=(-3, 18, el(6, 5)), **FELIZ_); q = dict(manoD=D_((.700, 1.060, .060), (.80, .25, .45), (.1, -.9, .3), .20, polo=(1.0, -.5, -.6))); g = GU(**s, **AR((-.470, 1.120, .430), (-.05, .20, 1), x2=None), **q); a = GU(cadera=(0, -.110, .050), giro=(4, -30, 0), torso=(4, -16, 3), cabeza=(0, 36, el(6, 5)), **OJO, **AR((-.290, 1.270, .560), (.08, .01, 1), x2=None), **q)
    def suma(p, t): u = (t - .080)/.170; gira_mano(p, 'manoI', -360*suave(min(1, max(0, u)))) if 0 < u < 1 else None
    return [(.075, g), (.255, g), (.300, a), (.320, a), (.370, patea(a, 1.15, l='I')), (.520, a)], suma
GP_A = lambda l, **k: GP(**{**dict(cadera=(0, -.110, .035), giro=(5, {'D': 12, 'I': -18}.get(l, 0), 0), torso=(5, {'D': 12, 'I': -12}.get(l, 0), 0), cabeza=(1, {'D': -16, 'I': 22}.get(l, 0), {'D': -5, 'I': 6}.get(l, 0)), **{**OJO, 'parpadoD': .18}), **DOS((-.175, 1.270, .700) if 'I' in l else (-.420, .960, .360), (.09, .01, 1) if 'I' in l else (.10, .25, 1), (.175, 1.270, .700) if 'D' in l else (.420, .960, .360), (-.09, .01, 1) if 'D' in l else (-.10, .25, 1), (.35, 1, 0) if 'I' in l else (0, 1, 0), (-.35, 1, 0) if 'D' in l else (0, 1, 0)), **k})
def _ataque_p(l): a = GP_A(l); return [(.160, a), (.320, a), (.360, brinca(a, l)), (.500, a)]
def _ataque3_p():
    """Las hace girar a las dos en los dedos y tira con las dos."""
    g = GP(cadera=(0, -.060, 0), torso=(-4, 0, 0), cabeza=(-4, 4, el(8, -7)), **FELIZ_, boca=8, **DOS((-.440, 1.160, .420), (.02, .30, 1), (.440, 1.160, .420), (-.02, .30, 1))); a = GP_A('DI')
    def suma(p, t):
        u = suave(min(1, max(0, (t - .075)/.175)))
        if 0 < u < 1: gira_mano(p, 'manoI', -360*u); gira_mano(p, 'manoD', -360*u)
    return [(.070, g), (.250, g), (.300, a), (.320, a), (.365, brinca(a, 'DI')), (.520, a)], suma

# ------------------------------------------------------------------------------ con la escopeta
def escopetazo():
    """Un paso adelante, ladra y dispara, todo junto."""
    a = APU(cadera=(.010, -.165, .075), pieD=PD(.055, .360, 0, 6), torso=(10, -12, 3), **{**OJO, 'grune': (.5, .5)}); r = patea(a, 1.15, boca=22, grune=(.8, .8)); return tiro('Escopetazo', .95, [(.130, a), (.200, a), (.245, r), (.400, con(a, boca=6, cadera=(.010, -.145, .040)))] + bombea(APU(), .490), [(.200, 'I')])
def rafaga():
    """Cuatro seguidos sin bajarla: con cada uno pisa adelante con la otra pata, la lengua afuera, feliz."""
    a = lambda i: GU(cadera=(.016*(-1)**i, -.150, .050), giro=(8, -16, 0), torso=(12, -10, 0), cabeza=(-4, 14, 4*(-1)**i), pieD=PD(.060, .300, .060*(i % 2), 8), pieI=PI_(-.085, -.170, .060*((i + 1) % 2), 6, -36), **{**BRAVO, 'sonrie': (.9, .9)}, lengua=(.6, .5), boca=7, **AR((-.320, 1.030, .430), (.13, .03, 1))); L = [(.130, a(0)), (.345, a(0))]; S_ = []
    for i in range(4): t0 = .350 + .150*i; S_.append((t0, 'I')); L += ([(t0, a(i))] if i else []) + [(t0 + .042, patea(a(i), .62, boca=11))]
    return tiro('Rafaga', 1.40, L + [(.960, con(a(1), pieD=PD(), pieI=PI_()))] + bombea(GU(boca=6, lengua=(.5, .4), sonrie=(.9, .9)), 1.060), S_)
def doble():
    """Los dos cañones a la vez: lo sienta un metro más atrás. Las orejas llegan después que él, y le encanta."""
    a = GU(cadera=(.010, -.160, .070), giro=(8, -16, 0), torso=(11, -12, 0), cabeza=(-2, 14, 4), pieD=PD(.060, .330, 0, 8), **BRAVO, **AR((-.330, 1.010, .440), (.14, .03, 1)))
    v = con(patea(a, 1.5, boca=26, **CIERRA), raiz=(0, .120, -.170), cadera=(0, -.110, -.060), pieD=PD(.070, .260, .140, 12, -30), pieI=pie(-.090, .060, .060, 0, -14, -24)); c = GU(raiz=(0, 0, -.300), cadera=(0, -.390, -.110), giro=(-6, -10, 0), torso=(12, -8, 0), cabeza=(-4, 12, -6), pieD=PD(.130, .300, 0, 24, -10), pieI=pie(-.120, 0, .200, 0, -26, -10), orejaD=(60, 30, 0), orejaI=(60, 30, 0), **{**FELIZ_, 'pupila': .5, 'sonrie': (.3, .3)}, boca=14, **AR((-.360, .760, .330), (.10, .45, .90))); d = con(c, cadera=(0, -.360, -.100), orejaD=(0, 10, 0), orejaI=(0, 10, 0), cabeza=(-6, 12, 8), sonrie=(1, 1), pupila=1.0, boca=12, lengua=(.5, .4))
    return tiro('Doble', 1.30, [(.130, a), (.200, a), (.250, v), (.360, con(v, raiz=(0, .060, -.290))), (.440, c), (.560, d), (.820, d), (1.060, GU(boca=6, sonrie=(1, 1), pieD=PD(y=.05)))], [(.200, 'I')], suma=lambda p, t: p['colea'].__iadd__(1.0*tramo(t, .58, 1.16, .1, .12)))
def perforante():
    """Hinca una rodilla, contiene la respiración y deja pasar una sola bala, derecha."""
    a = rodilla(); r = patea(a, 1.25, .55); return tiro('Perforante', 1.05, [(.140, a), (.200, a), (.245, r), (.440, con(a, parpadoD=.5)), (.620, con(a, parpadoD=.1, parpadoI=.06, cejaD=.12, cejaI=.12, cabeza=(-4, 30, 2), boca=3))], [(.200, 'I')])
def aliento():
    """Toma aire hasta el fondo y la escopeta sopla fuego: la sujeta con todo el cuerpo mientras barre de lado a lado. Al final le sopla la boca."""
    i_ = GU(cadera=(-.010, -.060, -.060), giro=(-3, -18, 0), torso=(-9, -14, 0), cabeza=(-14, 14, 3), respira=5.0, **{**BRAVO, 'sonrie': (0, 0)}, boca=12, **AR((-.350, 1.060, .330), (.14, .26, 1))); a = lambda g, **k: GU(**{**dict(cadera=(.010, -.190, .090), giro=(10, -16 + g*.4, 0), torso=(14, -12 + g*.5, 0), cabeza=(-8, 14 + g*.2, 0), pieD=PD(.065, .360, 0, 8), pieI=PI_(-.090, -.260, t=14, a=-36), cenoD=10, cenoI=10, cejaD=.06, cejaI=.06, parpadoD=.05, parpadoI=.05, pupila=.45, sonrie=(1, 1), grune=(.4, .4), boca=18, viento=2.0, orejaD=(-30, 26, 0), orejaI=(-30, 26, 0), **AR((-.325, 1.020, .440), (.13 + math.sin(rad(g)), .02, 1))), **k}); so = GU(cadera=(0, -.070, 0), torso=(4, -4, 0), cabeza=(10, 10, 6), boca=7, sonrie=(-.3, -.3), respira=2.0, parpadoD=.45, parpadoI=.45, **AR((-.230, .700, .440), (.10, .96, .26), (.1, .3, -.96)))
    def suma(p, t): k = tramo(t, .50, 1.08, .03, .10); mas(p, manoI=mm(.006*k*math.sin(TAU*t*19), .007*k*math.sin(TAU*t*23), 0), torso=(.8*k*math.sin(TAU*t*17), 0, 0), cabeza=(0, .8*k*math.sin(TAU*t*15), 0))
    return tiro('Aliento', 1.70, [(.300, i_), (.420, i_), (.490, a(-4)), (.540, a(-22)), (.780, a(14)), (1.000, a(-12)), (1.100, a(-4, boca=10, viento=.5, orejaD=(0, 10, 0), orejaI=(0, 10, 0))), (1.300, so), (1.440, so)], [(.500, 'I')], suma=suma)

# ------------------------------------------------------------------------------ con las dos pistolas
def rodilla_():
    """Se agacha hasta la altura de la rodilla del otro, apoya una muñeca en la otra y tira bajito."""
    a = GP(cadera=(0, -.300, .060), giro=(14, -12, 0), torso=(16, -8, 0), cabeza=(-14, 14, el(7, -6)), pieD=PD(.110, .300, 0, 18), pieI=PI_(-.110, -.160, t=16, a=-34), **OJO, **DOS((-.120, .900, .760), (.05, -.16, 1), (.130, .810, .560), (-.50, -.05, .86), (.1, 1, 0), (-.3, 1, 0))); return tiro('Rodilla', .95, [(.130, a), (.200, a), (.240, brinca(a, 'I', 1.1)), (.400, con(a, parpadoD=.1)), (.580, con(a, parpadoD=.05, parpadoI=.05, **HO_FELIZ))], [(.200, 'I')], 1)
HO_FELIZ = dict(sonrie=(.9, .9), cejaD=.10, cejaI=.10, cenoD=0, cenoI=0)
def plomo():
    """Las dos para arriba, una y otra, dando saltitos: que llueva."""
    a = lambda i: GP(raiz=(0, .0, 0), cadera=(.020*(-1)**i, -.120, 0), giro=(-2, 0, 0), torso=(-9, 0, 5*(-1)**i), cabeza=(-16, 0, -5*(-1)**i), pieD=PD(.100, .130, .050*(i % 2), 16), pieI=pie(-.100, .050*((i + 1) % 2), -.090, 0, -26), **{**FELIZ_, 'cenoD': 4, 'cenoI': 4}, boca=12, lengua=(.4, .3), **DOS((-.330, 1.440, .500), (.05, .78, .62), (.330, 1.440, .500), (-.05, .78, .62), (.1, .62, -.78), (-.1, .62, -.78))); L = [(.150, GP(cadera=(0, -.190, 0), torso=(8, 0, 0), cabeza=(-6, 0, 0), **BRAVO)), (.330, a(0))]; S_ = []
    for i in range(5): t0 = .400 + .200*i; l = 'ID'[i % 2]; S_.append((t0, l)); L += [(t0, a(i)), (t0 + .045, brinca(a(i), l, .9, boca=15)), (t0 + .110, con(a(i + 1), raiz=(0, .050, 0), pieD=PD(.100, .130, .050, 16, 14), pieI=pie(-.100, .050, -.090, 0, -26, 14)))] if i < 4 else [(t0, a(i)), (t0 + .045, brinca(a(i), l, .9, boca=15))]
    return tiro('Plomo', 1.70, L + [(1.420, GP(cadera=(0, -.060, 0), cabeza=(-12, 0, el(8, -7)), **FELIZ_, boca=8))], S_, 1)
def eagle():
    """Vacía los dos cargadores, una y otra, metiendo el hombro en cada tiro. Después le sopla el humo a una."""
    a = GP_A('DI', cadera=(0, -.160, .060), giro=(9, 0, 0), torso=(10, 0, 0), cabeza=(-2, 0, 0), **{**BRAVO, 'grune': (.9, .9)}); L = [(.130, a)]; S_ = []
    for i in range(6): t0 = .200 + .120*i; l = 'ID'[i % 2]; S_.append((t0, l)); q = con(a, torso=(10, (10 if l == 'I' else -10), 0), cabeza=(-2, (-6 if l == 'I' else 6), 0)); L += [(t0, q), (t0 + .040, brinca(q, l, .9, boca=9))]
    s = GP(cadera=(0, -.050, 0), torso=(-3, 0, 0), cabeza=(6, 8, 5), feliz=1.0, sonrie=(.2, .2), boca=6, **DOS((-.130, 1.290, .560), (.10, .95, .22), (.420, .900, .300), (-.10, -.30, 1), (.1, .25, -.95), (0, 1, .3))); return tiro('Eagle', 1.50, L + [(.930, a), (1.090, s), (1.270, s)], S_, 1)
def cegadora():
    """Dispara y, antes de que reviente, se tapa los ojos con sus propias orejas."""
    a = GP_A('I', boca=3); t_ = GP(cadera=(0, -.190, -.030), giro=(3, 0, 0), torso=(12, 0, 0), cabeza=(12, -6, el(-6, 6)), **CIERRA, orejaD=(74, -34, -20), orejaI=(74, -34, -20), cejaD=.1, cejaI=.1, boca=2, sonrie=(-.2, -.2), hombroD=(0, 14), hombroI=(0, 14), **DOS((-.430, .930, .330), (.10, .20, 1), (.430, .930, .330), (-.10, .20, 1))); m_ = con(t_, parpadoI=.25, cabeza=(8, 2, el(8, -8)), orejaI=(20, 10, 0), sonrie=(.5, .5)); return tiro('Cegadora', 1.20, [(.110, a), (.200, a), (.240, brinca(a, 'I', 1.2)), (.360, t_), (.720, t_), (.840, m_), (.960, m_)], [(.200, 'I')], 1)
def danza():
    """Da dos vueltas con los brazos abiertos, disparando a los dos lados, las orejas como hélice. Termina mareado y encantado."""
    X_a = lambda g, y=0.0, s=0: GP(raiz_g=(0, g, 0), cadera=(0, -.090 + y, 0), giro=(3, 0, 0), torso=(0, 0, 0), cabeza=(-4, 16, 0), **FELIZ_, boca=13, lengua=(.5, .3), orejaD=(0, 66, 0), orejaI=(0, 66, 0), alas=(.9, 10, 0), tela=(.2, 88), pieD=PD(.080, .060, .060 if s else 0, 22), pieI=pie(-.080, 0 if s else .060, -.040, 0, -24), **DOS((-.800, 1.250, .140), (-1, .02, .10), (.800, 1.250, .140), (1, .02, .10), w='T')); L = [(.100, X_a(18))]; S_ = []
    for i in range(8):
        t0 = .200 + .250*i; g = 45 + 90*i; S_.append((t0, 'DI')); L += [(t0, X_a(g, 0, i % 2)), (t0 + .045, brinca(X_a(g + 16, 0, i % 2), 'DI', .7, boca=15))] + ([(t0 + .150, X_a(g + 58, .035, (i + 1) % 2))] if i < 7 else [])
    f = GP(raiz_g=(0, 720, 0), cadera=(.035, -.110, 0), torso=(0, 0, -7), cabeza=(0, 8, 15), parpadoD=.40, parpadoI=.15, lengua=(.9, .7), boca=15, sonrie=(1, 1), mirada=(8, -6), **DOS((-.480, .860, .260), (-.10, -.80, .55), (.480, .860, .260), (.10, -.80, .55), (0, .6, .8), (0, .6, .8))); e_ = GP0(); e_['raiz_g'][1] = 720
    return tiro('Danza', 2.70, L + [(2.170, f), (2.300, con(f, cadera=(-.035, -.110, 0), torso=(0, 0, 7), cabeza=(0, 8, -13), mirada=(-8, 4))), (2.420, con(f, cadera=(.015, -.100, 0), torso=(0, 0, -3), cabeza=(0, 4, 5))), (2.6995, e_)], S_, 1)

# ------------------------------------------------------------------------------ con el rifle
T_APU = 1.60
def FR(**k): return rodilla(forma=2.0, **k)
def p_apunta(t):
    """Mientras carga el Tiro a la cabeza: rodilla al suelo, no respira. Solo se le mueve la punta de la cola."""
    a = TAU*t/T_APU; p = FR(); mas(p, torso=(.3*math.sin(a), 0, 0), cola=(4, 0, 16*math.sin(a)), orejaD=(0, 2*math.sin(a*2), 0), veleta=5*math.sin(a)); return p
def mira():
    """Encuentra la presa con la nariz primero y con la lupa después (ella, con la veleta) y la marca como los perros de muestra: una pata en el aire, la cola derecha y el brazo que señala."""
    o = GU(cadera=(0, -.090, .050), giro=(7, -12, 0), torso=(10, -8, 0), cabeza=(-8, 12, 0), boca=0, asoma=(.035, .010), nariz=-5, cejaD=.08, cejaI=.08, cenoD=4, cenoI=4, forma=2.0, **AR((-.330, 1.060, .380), (.14, .10, 1))); a = APU(forma=2.0, lupa=el(.6, 0)); m_ = GU(cadera=(0, -.050, .050), giro=(6, -24, 0), torso=(6, -10, 0), cabeza=(-2, 32, 0), pieD=PD(.050, .240, .260, 6, 40, 0, 1), colaF=(0, 0, 0, .9), cola=(10, 0, 0), lupa=1.0, forma=2.0, **{**BRAVO, 'parpadoD': .04, 'parpadoI': .30, 'grune': (0, 0)}, **AR((-.500, 1.020, .300), (-.20, .96, .10), (.10, .1, -1), x2=None), manoD=D_((.160, 1.300, .860), (.02, .06, 1), (-.2, -1, 0), .15))
    def suma(p, t): p['veleta'][0] += el(0, 1)*curva([(0, 0), (.06, 0), (.30, 380), (.42, 352), (.56, 360), (9, 360)], t)
    return tiro('Mira', 1.50, [(.110, o), (.200, a), (.420, a), (.620, m_), (1.080, m_)], [], 2, suma=suma)
def supresion():
    """Apoya el cañón en el antebrazo, suelta el aire y dispara sin despeinarse. Le corre el cerrojo."""
    a = APU(forma=2.0, cadera=(.005, -.090, .020), cabeza=(3, 34, el(11, 9))); r = patea(a, .95, .8); b = con(a, parpadoD=.2, cabeza=(0, 28, 4), **AR((-.300, 1.150, .410), (.11, .10, 1), (-.16, 1, 0))); c = con(b, **AR((-.300, 1.140, .410), (.11, .10, 1), (-.16, 1, 0), x2=.14)); return tiro('Supresion', 1.05, [(.130, a), (.200, a), (.245, r), (.430, a), (.560, b), (.650, c), (.740, b)], [(.200, 'I')], 2)
def culatazo():
    """La da vuelta y pega con la culata, de abajo hacia arriba, con la cadera entera."""
    a = GU(cadera=(-.030, -.170, -.050), giro=(5, -34, 0), torso=(9, -24, 0), cabeza=(0, 40, 0), forma=2.0, **BRAVO, **AR((-.420, .960, .220), (.10, .90, -.42), (-.1, -.42, -.9), x2=.34)); g = GU(cadera=(.025, -.120, .130), giro=(6, 16, 0), torso=(4, 26, -3), cabeza=(-2, -28, 0), pieD=PD(.055, .400, 0, 10), pieI=PI_(-.080, -.200, t=44, a=-30), forma=2.0, **{**BRAVO, 'grune': (1, 1)}, boca=22, **AR((-.330, 1.160, .560), (-.34, -.22, -.91), (-.1, .96, -.25), x2=.30, polo=(1.0, -.1, -.5))); return tiro('Culatazo', .95, [(.110, a), (.200, g), (.340, con(g, boca=8, cadera=(.025, -.110, .115))), (.620, GU(forma=2.0, **AR((-.360, .980, .360), (.20, .70, .70), (-.1, .7, -.7))))], [], 2, suma=None)
def alto_calibre():
    """Se planta con las patas bien abiertas: la bala es casi tan grande como él. El culatazo lo arrastra de espaldas por el suelo."""
    a = APU(forma=2.0, cadera=(.010, -.200, .070), pieD=PD(.075, .360, 0, 10), pieI=PI_(-.110, -.290, t=10, a=-50), torso=(11, -12, 3)); r = con(patea(a, 1.7, .9, boca=24, **CIERRA), raiz=(0, 0, -.160)); s = con(a, raiz=(0, 0, -.330), cadera=(.010, -.230, .020), parpadoD=-.02, parpadoI=-.02, cejaD=.2, cejaI=.2, cenoD=-8, cenoI=-8, pupila=.5, boca=12, orejaD=(50, 30, 0), orejaI=(50, 30, 0)); e_ = con(s, orejaD=(0, 6, 0), orejaI=(0, 6, 0), boca=8, sonrie=(1, 1), cabeza=(0, 26, -4), pupila=1.0, **AR((-.320, 1.060, .400), (.13, .16, 1))); return tiro('Alto_calibre', 1.35, [(.130, a), (.200, a), (.250, r), (.400, s), (.580, e_), (.820, e_), (1.120, GU(forma=2.0, pieD=PD(y=.05), raiz=(0, 0, -.06)))], [(.200, 'I')], 2)
def tiro_cabeza():
    """Ya apuntó. Aprieta; baja el rifle, levanta el hocico y aúlla como aúllan los beagles cuando encuentran."""
    a = FR(); r = patea(a, 1.5, .7); au = GU(cadera=(0, -.030, 0), giro=(-2, -8, 0), torso=(-8, -4, 0), cabeza=(-40, 8, 0), boca=17, sonrie=(-.4, -.4), **{**CIERRA}, cejaD=.14, cejaI=.14, orejaD=(-20, 10, 0), orejaI=(-20, 10, 0), colaF=(0, 0, 0, .3), forma=2.0, **AR((-.500, 1.000, .280), (-.20, .96, .10), (.10, .1, -1), x2=None), manoD=D_((.480, .880, .220), (.2, -.8, .5), (-.8, 0, .2), .4)); m_ = con(a, parpadoD=.05, parpadoI=.05, cejaD=.18, cejaI=.18, cabeza=(-5, 30, 0), boca=5, sonrie=(.6, .6), **AR((-.285, .880, .420), (.10, -.06, 1), (-.16, 1, 0)))
    def suma(p, t): k = tramo(t, .86, 1.46, .08, .14); mas(p, boca=3*k*math.sin(TAU*t*7), cabeza=(1.5*k*math.sin(TAU*t*7), 0, 0), respira=2.0*k)
    return tiro('Tiro_cabeza', 1.80, [(.150, a), (.200, a), (.245, r), (.430, m_), (.600, m_), (.860, au), (1.440, au)], [(.200, 'I')], 2, suma=suma, u=('-', 'G'))
HABILIDADES = (escopetazo, rafaga, doble, perforante, aliento, rodilla_, plomo, eagle, cegadora, danza, mira, supresion, culatazo, alto_calibre, tiro_cabeza)

# ------------------------------------------------------------------------------ lo que le pasa
T_IMP, T_IMF, T_ATU, T_CAE, T_CAI, T_LEV, T_HER, T_VIC = .42, .72, 1.60, 1.05, 3.2, 1.10, 2.2, 2.0
def _impacto(GU_, G0_): g = GU_(cadera=(0, -.140, -.090), giro=(-6, -18, 0), torso=(-14, 8, 6), cabeza=(-15, 16, 12), parpadoD=.80, parpadoI=.60, cenoD=6, cenoI=6, grune=(1, .5), boca=14, orejaD=(34, 26, 0), orejaI=(34, 26, 0), pieI=pie(-.090, 0, -.270, 8, -40)); return claves([(0, G0_()), (.055, g), (.13, con(g, cabeza=(-9, 12, 8), torso=(-9, 6, 4))), (T_IMP, G0_())])
def _impacto_fuerte(GU_, G0_, lleva_):
    """De los que duelen: se dobla entero, las orejas se le van para adelante y se sacude la cabeza."""
    g = GU_(cadera=(0, -.200, -.150), giro=(10, -14, 0), torso=(24, 6, 0), cabeza=(-6, 10, 10), parpadoD=-.08, parpadoI=.05, cenoD=-8, cenoI=-8, cejaD=.2, cejaI=.2, grune=(.6, .6), boca=26, lengua=(.5, .2), orejaD=(60, 20, 0), orejaI=(60, 20, 0), pieD=pie(.050, .040, .160, 0, 10), pieI=pie(-.090, 0, -.300, 10, -40), eriza=.6, **lleva_); b = GU_(cadera=(0, -.130, -.110), torso=(2, -6, 0), cabeza=(8, 0, 0), **CIERRA, grune=(1, 1), pieD=PD(.050, .170, 0, 10), pieI=pie(-.090, 0, -.300, 6, -40))
    def suma(p, t): k = tramo(t, .30, .58, .05, .08); w = math.sin(TAU*(t - .30)*7.2); p['cabeza'][1] += 22*k*w; p['cabeza'][2] += 7*k*math.sin(TAU*(t - .30)*7.2 + 1); mas(p, orejaD=(0, 34*k + 20*k*w, 0), orejaI=(0, 34*k - 20*k*w, 0))
    return claves([(0, G0_()), (.075, g), (.17, con(g, torso=(20, 4, 0), cadera=(0, -.18, -.17))), (.32, b), (.56, b), (T_IMF, G0_())], suma=suma)
COLGANDO = lambda: dict(ar(alc('I', (-.500, .880, .230)), (-.10, -.86, .50), (0, .50, .86)))
COLGANDO_P = lambda: DOS((-.500, .880, .200), (-.08, -.88, .46), (.500, .880, .200), (.08, -.88, .46), (0, .46, .88), (0, .46, .88))
def _aturdido(lleva_, p2=False):
    def f(t):
        """Mareado: el arma le cuelga, una oreja para cada lado y las estrellas encima."""
        T = T_ATU; a = TAU*t/T; s, c = math.sin(a), math.cos(a); p = GU(cadera=(0, -.130, 0), giro=(4, -6, 0), torso=(12, 0, 0), cabeza=(10, 0, 0), parpadoD=.44, parpadoI=.20, cenoD=-6, cenoI=-12, cejaD=.1, cejaI=.05, grune=(0, 0), sonrie=(-.3, .3), boca=11, lengua=(.9, .7), pieD=pie(.090, 0, .100, 0, 20), pieI=pie(-.090, 0, -.090, 0, -24), **{**dict(manoD=D_((.440, 1.020, .420), (.05, -.50, .86), (0, -.86, -.5), .35)), **lleva_()}, colaF=(0, .6, 0, 0), cola=(0, 0, 0))
        mas(p, cadera=(.060*s, .012*c, .022*c), giro=(2*c, 6*s, 4*s), torso=(3*c, 5*s, -7*math.sin(a - .4)), cabeza=(6*math.cos(a - .6), 10*math.sin(a - .5), 12*math.sin(a - .7)), mirada=(11*math.cos(2*a), 8*math.sin(2*a)), manoD=mm(.05*math.sin(a - .8), 0, .04*c), manoI=mm(.05*math.sin(a - .8), 0, .03*c), orejaD=(0, 12 + 10*s, 0), orejaI=(0, 12 - 10*s, 0), veleta=720*t/T); return p
    return f
# ---- cuando cae: guatita al suelo, las patas para atrás y el hocico apoyado, como se echan los perros cuando no dan más. De espaldas no puede: lleva el cuerno (ella, la estrella)
EN_PISO = suelta(-.900, .085, .160, (.20, .02, .98), (-.98, .16, .20))
def _ECHADO(**k): return con(**{**dict(cadera=(0, -.640, -.120), giro=(80, 0, 0), torso=(-16, 0, 0), cabeza=(6, 14, 10), **CIERRA, sonrie=(-.4, .2), boca=7, lengua=(1.0, 1.0), pieD=pie(.130, .090, -.700, 86, 12, 0, 0, 0), pieI=pie(-.130, .090, -.720, 86, -12, 0, 0, 0), manoD=palma('D', (.560*KB, .060, .640), (.40, 0, .92), (0, -1, 0), .20, polo=(1.0, .4, -.3)), manoI=palma('I', (-.620*KB, .060, .560), (-.50, 0, .86), (0, -1, 0), .25, polo=(1.0, .4, -.3)), basL=EN_PISO, orejaD=(0, 40, 0), orejaI=(0, 40, 0), colaF=(0, 0, 0, .6), cola=(-20, 0, 0), tela=(.2, 88)), **k})
def _cae(G0_, lleva_):
    """Un ladrido, le fallan las patas y se va de hocico. Rebota una vez y queda echado con la lengua afuera."""
    a = GU(cadera=(0, -.190, -.110), giro=(-10, -10, 0), torso=(-20, 6, 8), cabeza=(-22, 12, 14), parpadoD=-.05, parpadoI=-.05, cenoD=-10, cenoI=-10, cejaD=.2, cejaI=.2, boca=24, grune=(.4, .4), **{'manoD': D_((.780, 1.360, .180), (.7, .6, .3), (0, 0, 1), .1), **lleva_}); b = con(_ECHADO(), cadera=(0, -.330, -.060), giro=(34, 0, -4), torso=(14, 0, -3), cabeza=(4, 4, -6), parpadoD=.30, parpadoI=.30, cenoD=-14, cenoI=-14, boca=18, lengua=(.2, 0), pieD=pie(.110, 0, .050, 0, 20), pieI=pie(-.110, 0, -.160, 20, -24), manoD=palma('D', alc('D', (.560, .640, .560)), (.5, .1, .86), (0, -1, 0), .1), manoI=palma('I', alc('I', (-.560, .620, .520)), (-.5, .1, .86), (0, -1, 0), .2), basL=suelta(-.960, .620, .320, (.60, .50, .62), (-.5, .8, 0)), orejaD=(10, 50, 0), orejaI=(10, 50, 0)); d = _ECHADO(); r = con(d, cadera=(0, -.575, -.110), giro=(72, 0, 0), cabeza=(-8, 14, 6), boca=12, orejaD=(0, 64, 0), orejaI=(0, 64, 0), basL=suelta(-.910, .190, .170, (.20, .18, .96), (-.9, .4, .1)))
    return claves([(0, G0_()), (.10, a), (.26, con(a, cadera=(.04, -.290, -.060), giro=(6, -6, 0), torso=(6, 0, -4), cabeza=(-6, -6, -8), boca=12)), (.42, b), (.58, con(d, cabeza=(10, 14, 10), boca=3)), (.70, r), (.84, d), (T_CAE, d)])
def fx_cae(t, W, pos): return junta(polvo(t, .56, V(.45, .05, .50), 4, .9, .5, base=0, abre=.6), polvo(t, .56, V(-.45, .05, .40), 4, .9, .5, base=4, abre=.6))
def p_caido(t): T = T_CAI; b = aire(t, T/2); p = _ECHADO(); mas(p, respira=1.8*b, cadera=(0, .008*b, 0), cola=(0, 3*seno(t, T), 14*campana(t, 1.9, .3)), orejaD=(0, 3*b, 0), orejaI=(0, 3*b, 0), nariz=-2*campana(t, 2.5, .2)); return p
def fx_caido(t, W, pos): c = en_cab(W, pos, 0, .42, .05); return {f'Estrella{i}': (c + V(.42*math.cos(g), .05*math.sin(3*g), .42*math.sin(g)), ry(-g*2), .85 + .12*math.sin(2*g)) for i in range(4) for g in (TAU*(t/T_CAI + i/4),)}
def _levanta(P0_, lleva_):
    """Abre un ojo, se empuja con las dos manos, recoge el arma y se sacude desde la nariz hasta la cola, que es como se arregla todo."""
    d = _ECHADO(); a = con(d, cadera=(0, -.520, -.120), giro=(56, 0, 0), torso=(-10, 0, 0), cabeza=(-4, 0, 0), parpadoD=.55, parpadoI=.50, boca=4, lengua=(0, 0), sonrie=(-.2, -.2), orejaD=(0, 6, 0), orejaI=(0, 6, 0), manoD=palma('D', (.400*KB, .070, .480), (.20, 0, .98), (0, -1, 0), .05, polo=(1.0, .3, -.5)), manoI=palma('I', (-.420*KB, .070, .460), (-.20, 0, .98), (0, -1, 0), .05, polo=(1.0, .3, -.5)), pieD=pie(.130, .050, -.460, 60, 16), pieI=pie(-.130, .050, -.480, 60, -16))
    b = con(P0_(), cadera=(0, -.380, -.020), giro=(22, 0, 0), torso=(20, 0, 0), cabeza=(0, 0, 0), **CIERRA, pieD=pie(.110, 0, .140, 0, 24), pieI=pie(-.110, 0, -.120, 12, -24), orejaD=(0, 10, 0), orejaI=(0, 10, 0), **lleva_); c = con(P0_(), cadera=(0, -.040, 0), torso=(-3, 0, 0), **CIERRA)
    def suma(p, t): k = tramo(t, .58, .96, .06, .10); w = math.sin(TAU*(t - .58)*7.0); p['cabeza'][1] += 26*k*w; p['cabeza'][2] += 9*k*math.sin(TAU*(t - .58)*7.0 + 1); p['torso'][1] += 8*k*math.sin(TAU*(t - .58)*7.0 - .8); mas(p, orejaD=(0, 44*k + 26*k*w, 0), orejaI=(0, 44*k - 26*k*w, 0), cola=(0, 0, 20*k*math.sin(TAU*(t - .58)*7.0 - 2)), veleta=60*k*w)
    return claves([(0, d), (.24, a), (.44, b), (.66, c), (.92, con(P0_(), cabeza=(-3, 0, 0))), (T_LEV, P0_())], suma=suma)
def _herido(lleva_):
    def f(t):
        """Con poca vida: encorvado, el arma colgando, una mano en las costillas y las orejas gachas."""
        T = T_HER; b = aire(t, T/2); s = seno(t, T); p = con(cadera=(.010, -.150, -.020), giro=(10, 4, 0), torso=(19, -4, 3), cabeza=(8, 0, 5), parpadoD=.42, parpadoI=.34, cenoD=-9, cenoI=-7, sonrie=(-.6, -.5), boca=9, lengua=(.45, .35), orejaD=(8, -6, 0), orejaI=(8, -6, 0), pieD=pie(.080, 0, .070, 0, 24), pieI=pie(-.080, 0, -.120, 0, -24), **{**dict(manoD=D_((.150, .980, .330), (-.90, .10, .30), (-.1, .1, -1), .25, polo=(1.0, -.2, -.4))), **lleva_()}, colaF=(0, .85, 0, 0), cola=(0, 0, 0))
        mas(p, cadera=(0, -.022*b, 0), torso=(-5.5*b, 0, .8*s), cabeza=(-4*b, 1.5*s, 1.2*s), boca=5*b, respira=2.6*b, cola=(0, 4*s, 0), manoI=mm(0, -.012*b, 0), parpadoD=.6*parpadeo(t, 1.7), parpadoI=.6*parpadeo(t, 1.7)); return p
    return f
def _victoria():
    """Subió de nivel: dispara al cielo, aúlla con todo y llueven hojas (en ella, pétalos)."""
    a = con(P0(), cadera=(0, -.220, 0), giro=(10, 0, 0), torso=(16, 0, 0), cabeza=(6, 0, 0), manoD=D_((.420, .900, .440), (-.2, .3, .9), (0, 1, 0), .5), sonrie=(1, 1), parpadoD=.5, parpadoI=.5, **AR((-.480, .860, .380), (-.10, .80, .55), (.1, .55, -.8), x2=None)); g = con(P0(), raiz=(0, .150, 0), cadera=(0, .040, 0), giro=(-4, 0, 0), torso=(-9, 0, 4), cabeza=(-30, 0, 0), boca=22, sonrie=(.6, .6), feliz=1.0, **AR((-.560, 1.700, .150), (-.10, .99, .04), (.1, .05, -1), x2=None, polo=(1.0, 0, -.35)), manoD=D_((.660, 1.640, .200), (.35, .90, .20), (0, 0, 1), .6, polo=(1.0, -.2, -.3)), pieD=pie(.110, .110, .060, 0, 24, 30), pieI=pie(-.110, .060, -.060, 0, -24, 40), orejaD=(-10, 60, 0), orejaI=(-10, 60, 0), cola=(24, 0, 0), alas=(.7, 20, 0)); h = con(g, raiz=(0, 0, 0), cadera=(0, -.080, 0), pieD=pie(.110, 0, .070, 0, 24), pieI=pie(-.110, 0, -.060, 0, -24), cabeza=(-36, 0, 6), boca=17, sonrie=(-.2, -.2), alas=(0, 0, 0), orejaD=(-16, 12, 0), orejaI=(-16, 12, 0)); k_ = con(h, cadera=(0, -.030, 0), cabeza=(-36, 0, -6))
    def suma(p, t): k = tramo(t, .58, 1.50, .10, .2); mas(p, boca=3*k*math.sin(TAU*t*6), veleta=360*ps(t, .20, 1.30)); p['colea'][0] += 1.0*tramo(t, .3, 1.8, .1, .15); w = campana(t, .42, .05); mas(p, manoI=mm(0, -.060*w, 0))
    return claves([(0, P0()), (.20, a), (.38, g), (.58, h), (.76, k_), (.92, h), (1.10, k_), (1.30, h), (1.62, con(P0(), sonrie=(1, .9), cabeza=(-6, 0, 4))), (T_VIC, P0())], suma=suma)
def lluvia(t, t0, c, n=8, abre=1.1, alto=1.1, dura=1.5, e=1.0, sem=5):
    """Hojas de roble (en ella, pétalos) que suben de golpe y bajan hamacándose."""
    d = {}; az = random.Random(sem)
    for i in range(n):
        g, r, q = TAU*(i + az.random()*.6)/n, abre*az.uniform(.45, 1.0), az.uniform(.8, 1.15); u = (t - t0 - .015*i)/(dura*q)
        if 0 < u < 1: s_ = 1 - (1 - min(1, u*3.2))**2; y = alto*q*s_ - (alto + .9)*max(0, u - .25)**1.25; x = np.asarray(c, float) + V(math.cos(g)*r*s_ + .10*math.sin(7*u + i), y, math.sin(g)*r*s_); x[1] = max(.04, x[1]); d[f'Hoja{i}'] = (x, ry(g + 2*u) @ rz(.9*math.sin(7*u + i)) @ rx(.8*math.cos(6*u + 2*i)), e*nace(u, .08, .25))
    return d
def fx_victoria(t, W, pos): return junta(lluvia(t, .42, fijo('vic', t, .44, boca_de(W, pos)), 8), P.fx_victoria(t*.95, W, pos))
def clips():
    GG, gg, KK, II = ('G', 'G'), ('g', 'g'), ('K', 'K'), ('I', 'I'); k3, s3 = _ataque3(); p3, sp3 = _ataque3_p(); UNA = AR((-.540, 1.010, .260), (-.20, .70, .60), (.1, .6, -.75), x2=None); DP = DOS((-.480, 1.000, .300), (-.20, .30, .90), (.480, 1.000, .300), (.20, .30, .90)); EP = en_pistolas
    BAJA = dict(ar(alc('I', (-.460, .560, .340)), (.05, -.20, 1)), manoD=palma('D', alc('D', (.300, .600, .420)), (-.2, -.5, .8), (0, -1, 0), .2)); BP = DOS((-.420, .600, .340), (.05, -.20, 1), (.420, .600, .340), (-.05, -.20, 1))
    return [tiro('Ataque1', TG, _ataque1(), [(.320, 'I')]), tiro('Ataque2', TG, _ataque2(), [(.320, 'I')]), tiro('Ataque3', TG, k3, [(.320, 'I')], suma=s3), tiro('Ataque1_p', TG, _ataque_p('I'), [(.320, 'I')], 1), tiro('Ataque2_p', TG, _ataque_p('D'), [(.320, 'D')], 1), tiro('Ataque3_p', TG, p3, [(.320, 'DI')], 1, suma=sp3), ('Zarpazo1', TG, P._zarpazos('ID'), None, 60, KK), ('Zarpazo2', TG, P._zarpazos('DI'), None, 60, KK)] + [f() for f in HABILIDADES] + [('Apunta_loop', T_APU, p_apunta, None, 30, '-'),
            ('Impacto', T_IMP, _impacto(GU, G0), None, 60, GG), ('Impacto_p', T_IMP, _impacto(GP, GP0), None, 60, gg), ('Impacto_fuerte', T_IMF, _impacto_fuerte(GU, G0, {**UNA, 'manoD': D_((.260, 1.000, .480), (-.75, .35, .55), (0, 0, -1), .2)}), None, 60, GG), ('Impacto_fuerte_p', T_IMF, _impacto_fuerte(GP, GP0, DP), None, 60, gg),
            ('Aturdido_loop', T_ATU, _aturdido(COLGANDO), P.fx_aturdido, 30, '-'), ('Aturdido_p_loop', T_ATU, _aturdido(COLGANDO_P), P.fx_aturdido, 30, '-'), ('Cae', T_CAE, _cae(G0, UNA), fx_cae, 60, ('G', '-')), ('Caido_loop', T_CAI, p_caido, fx_caido, 30, '-'), ('Levanta', T_LEV, _levanta(P0, BAJA), None, 30, ('-', 'I')),
            ('Cae_p', T_CAE, EP(_cae(GP0, DP)), fx_cae, 60, ('g', '-')), ('Caido_p_loop', T_CAI, EP(p_caido), fx_caido, 30, '-'), ('Levanta_p', T_LEV, EP(_levanta(I0, BP)), None, 30, ('-', 'i')), ('Herido_loop', T_HER, _herido(COLGANDO), None, 30, '-'), ('Herido_p_loop', T_HER, _herido(COLGANDO_P), None, 30, '-'), ('Victoria', T_VIC, _victoria(), fx_victoria, 30, II)]
