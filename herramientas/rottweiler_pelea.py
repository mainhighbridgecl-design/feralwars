"""El Rottweiler peleando: la seguidilla, sus golpes sin arma, las 15 habilidades de Berserker, lo que le pasa cuando le pegan y la victoria.

Pega como en el yunque: levanta, espera un pelo y baja con todo. Un hacha corta y el revés del mismo golpe es el martillo. Mientras más Furia, más al rojo.
Los golpes entran cuando manda el juego: la seguidilla con dos armas, a los 0,144 y 0,496 s; las habilidades a los 0,20; Doble hachazo a los 0,20 y 0,40; Torbellino a los 0,20, 0,45 y 0,70;
Ejecutar y la caída del Salto furioso a los 0,45.
"""
from rottweiler_clips import *
import rottweiler_clips as C
TG, P1, P2 = .80, .144, .496
HI0, HD0, DOS0 = HI, HD, DOS; HI, HD, DOS = HIL, HDL, DOSL                                                               # al pegar toma el hacha de la punta del mango; con el 0, del medio
ALTO = dict(Q=(-.530, 1.560, -.010), eje=(-.16, .60, -.78), filo=(0, .78, .60), d=(.10, .72, .55), polo=(1.0, .4, -.3))      # el hacha arriba y atrás, cargada
BAJO = dict(Q=(-.050, .780, 1.080), eje=(.26, -.10, .96), filo=(0, -1, -.10), d=(.35, -.50, .78), polo=(1.0, -.2, -.4))        # y donde pega
COSTADO = dict(Q=(-.640, .960, .060), eje=(-.46, .52, -.62), filo=(-.4, .4, .8), d=(.05, -.10, .92), polo=(1.0, .0, -.7))     # guardada al costado
def golpe(K, **kw): return claves([(t, al_torso(q)) for t, q in K], atraso=dict(manoD=.010, manoI=.010), **kw)                                                   # como claves, con los brazos siguiendo al hombro
e3 = espejo3
def esp(k): return {**k, 'Q': e3(k['Q']), 'eje': e3(k['eje']), 'filo': e3(k['filo']), 'd': e3(k['d'])}
def dos(k, **o): return {**HI(**{**k, **o}), **HD(**esp({**k, **o}))}
RABIA_ = dict(furia=.48, fuelle=1.35, rojo=(1, 1))

# ------------------------------------------------------------------------------ la seguidilla
def _ataque1():
    """Uno con la derecha, uno con la izquierda, de arriba abajo: como en el yunque."""
    a = GU(cadera=(-.035, -.105, -.030), giro=(1, -24, 0), torso=(-5, -18, 3), cabeza=(0, 30, 0), **{**APRIETA, 'furia': .34, 'rojo': (.7, .7)}, **HI(**ALTO), **HD(**esp(COSTADO)))
    g = GU(cadera=(.025, -.215, .090), giro=(16, 14, 0), torso=(20, 18, -3), cabeza=(-14, -20, 0), pieD=PZ(.130, .310, 16), pieI=PZ(-.150, -.200, -42, talon=32), **{**RUGE, 'boca': 12, 'furia': .40, 'rojo': (.8, .8)}, **HI(**BAJO), **HD(**esp({**ALTO, 'Q': (-.560, 1.430, .040)})))
    b = con(g, cadera=(.010, -.120, .040), giro=(4, 26, 0), torso=(-2, 22, -4), cabeza=(-4, -34, 0), **{**APRIETA}, **HI(**{**COSTADO, 'Q': (-.560, .900, .200)}), **HD(**esp(ALTO)))
    g2 = GU(cadera=(-.025, -.250, .110), giro=(18, -14, 0), torso=(24, -18, 3), cabeza=(-14, 22, 0), pieD=PZ(.130, .310, 14), pieI=PZ(-.150, -.190, -44, talon=36), **{**RUGE, 'furia': .46, 'rojo': (.9, .9)}, **HD(**esp({**BAJO, 'Q': (-.040, .700, 1.100)})), **HI(**COSTADO))
    return golpe([(0, G0()), (.074, a), (P1, g), (.205, con(g, cadera=(.025, -.205, .080), **HI((.140, .680, .980), (.62, -.40, .66), (-.3, -.9, -.2), d=(.70, -.45, .50)))), (.375, b), (P2, g2), (.570, con(g2, cadera=(-.025, -.238, .100))), (.690, GU(cadera=(0, -.170, .03))), (TG, G0())])
def fx_ataque1(t, W, pos): return junta(pega(t, P1, fijo('a1', t, P1 + .004, filoI(W, pos)), 0, .9, 1), pega(t, P2, fijo('a2', t, P2 + .004, filoD(W, pos)), 1, 1.1, 2))
def _ataque2():
    """La tijera: las dos se cruzan adelante y vuelven del revés, con el martillo."""
    a = GU(cadera=(0, -.150, -.040), giro=(6, 0, 0), torso=(2, 0, 0), cabeza=(-6, 0, 0), **{**APRIETA, 'furia': .34, 'rojo': (.7, .7)}, **DOS((-.780, 1.180, .000), (-.90, .10, -.42), (-.42, 0, .90), d=(-.40, -.05, .85), polo=(1.0, .2, -.5)))
    g = GU(cadera=(0, -.220, .100), giro=(15, 0, 0), torso=(20, 0, 0), cabeza=(-18, 0, 0), pieD=PZ(.130, .310, 18), pieI=PZ(-.150, -.200, -42, talon=32), **{**RUGE, 'boca': 12, 'furia': .40, 'rojo': (.8, .8)}, **HI((-.060, .930, .820), (.80, .10, .58), (.58, 0, -.80), d=(.62, -.20, .70)), **HD((.090, .790, .830), (-.80, -.04, .58), (-.58, 0, -.80), d=(-.62, -.25, .70)))
    c = con(g, cadera=(0, -.235, .070), giro=(18, 0, 0), torso=(26, 0, 0), cabeza=(-24, 0, 0), **{**APRIETA}, **HI((.040, 1.000, .640), (.94, .04, .20), (.20, 0, -.94), d=(.80, -.15, .40)), **HD((-.030, .800, .660), (-.94, -.04, .20), (-.20, 0, -.94), d=(-.80, -.20, .40)))
    g2 = GU(cadera=(0, -.150, .060), giro=(4, 0, 0), torso=(-6, 0, 0), cabeza=(-10, 0, 0), pieD=PZ(.130, .310, 22), pieI=PZ(-.150, -.200, -42, talon=20), **{**RUGE, 'furia': .48, 'rojo': (.9, .9), 'fuelle': 1.35}, **DOS((-.900, 1.240, .420), (-.86, .22, .46), (.46, 0, .86), d=(-.10, -.05, .95), polo=(1.0, .1, -.5)))
    return golpe([(0, G0()), (.070, a), (P1, g), (.215, c), (.400, con(c, cadera=(0, -.255, .060))), (P2, g2), (.580, con(g2, **DOS((-.960, 1.220, .200), (-.96, .16, .10), (.10, 0, .96), d=(-.30, -.05, .90), polo=(1.0, .1, -.5)))), (.700, GU(cadera=(0, -.150, .02))), (TG, G0())])
def fx_ataque2(t, W, pos): c = (filoI(W, pos) + filoD(W, pos))/2; return junta(pega(t, P1, fijo('b1', t, P1 + .004, c), 0, 1.0, 3, (0, .6, 1)), pega(t, P2, fijo('b2', t, P2 + .004, en_hoja(W, pos, .60, -.20)), 1, .8, 4, (-.6, .4, .8)), chispitas(t, P2, fijo('b3', t, P2 + .004, en_hacha2(W, pos, .60, -.20)), (.6, .4, .8), 4, 2.6, .4, 22, .8, 1, 5))
def _ataque3():
    """Sube con los dos martillos y remata contra el suelo."""
    z = GU(cadera=(0, -.300, -.010), giro=(22, 0, 0), torso=(22, 0, 0), cabeza=(-22, 0, 0), **{**APRIETA, 'furia': .36, 'rojo': (.6, .6)}, **DOS((-.720, .860, .040), (-.88, -.32, -.30), (0, -.95, .30), d=(-.05, -.75, .55), polo=(1.0, .1, -.9)))
    y = GU(cadera=(0, -.060, .080), giro=(2, 0, 0), torso=(-4, 0, 0), cabeza=(-14, 0, 0), pieD=PZ(.130, .280, 20, talon=6), pieI=PZ(-.150, -.200, -42, talon=36), **{**RUGE, 'boca': 14, 'furia': .42, 'rojo': (.7, .7)}, **DOS((-.330, 1.320, .640), (-.14, .74, .66), (0, .66, -.74), d=(.20, .25, .92), polo=(1.0, .1, -.4)))
    a = GU(raiz=(0, .170, .030), cadera=(0, .000, -.030), giro=(-6, 0, 0), torso=(-14, 0, 0), cabeza=(2, 0, 0), pieD=pie(.060, .190, .160, 0, 18, 8, 0, 1), pieI=pie(-.060, .170, -.130, 0, -18, 48, 0, 1), **{**RUGE, 'furia': .55, 'rojo': (1, 1), 'fuelle': 1.4}, **dos(ALTO, Q=(-.420, 1.620, -.020)))
    g = GU(cadera=(0, -.330, .080), giro=(24, 0, 0), torso=(28, 0, 0), cabeza=(-30, 0, 0), pieD=PZ(.160, .250, 28), pieI=PZ(-.170, -.170, -40, talon=28), **{**RUGE, 'furia': .60, 'rojo': (1, 1), 'fuelle': .8}, **DOS((-.340, .680, 1.000), (.03, -.30, .95), (0, -.95, -.30), d=(.15, -.55, .80), polo=(1.0, -.1, -.5)))
    return golpe([(0, G0()), (.074, z), (P1, y), (.250, con(y, cadera=(0, -.250, 0), giro=(12, 0, 0), torso=(10, 0, 0), **dos(ALTO, Q=(-.560, 1.420, -.060)))), (.385, a), (P2, g), (.600, con(g, cadera=(0, -.315, .075))), (.715, GU(cadera=(0, -.200, .03), giro=(14, 0, 0))), (TG, G0())])
def fx_ataque3(t, W, pos): c = (filoI(W, pos) + filoD(W, pos))/2; return junta(destello(t, P1, fijo('c0', t, P1 + .004, c), 0, .5), chispitas(t, P1, fijo('c0', t, P1 + .004, c), (0, 1, .5), 6, 2.4, .35, 20, .8), pisa(t, P2, fijo('c1', t, P2 + .004, c), .9), pega(t, P2, fijo('c1', t, P2 + .004, c), 1, 1.2, 6))
def _zarpazo1():
    """Sin arma: un gancho largo, con la cadera."""
    a = GL(cadera=(-.040, -.130, -.050), giro=(4, -36, 0), torso=(2, -24, 3), cabeza=(-4, 50, 0), **{**APRIETA, 'furia': .4}, manoI=puño('I', (-.640, 1.080, -.120), (.30, .90, .20), (-.20, .0, .95), polo=(1.0, .2, -.6))); g = GL(cadera=(.035, -.185, .110), giro=(12, 24, 0), torso=(14, 26, -4), cabeza=(-8, -34, 0), pieD=PZ(.125, .310, 12), pieI=PZ(-.150, -.200, -40, talon=36), **{**RUGE, 'boca': 14, 'furia': .5}, manoI=puño('I', (.100, 1.160, 1.140), (.20, .95, .0), (.60, .10, .80), polo=(1.0, .2, -.2)), manoD=puño('D', (.420, 1.050, .340), (-.35, .92, .10), (-.20, .1, .95)))
    return golpe([(0, GL0()), (.170, a), (.245, con(a, cadera=(-.030, -.140, -.020))), (.320, g), (.385, con(g, manoI=puño('I', (.420, 1.120, .940), (.10, .98, .0), (.92, .05, .35), polo=(1.0, .2, -.2)))), (.600, GL(cadera=(0, -.150, .02))), (TG, GL0())])
def fx_zarpazo1(t, W, pos): return destello(t, .320, fijo('z1', t, .325, palma_c(W, pos, 'I')), 0, .55)
def _zarpazo2():
    """Los dos puños juntos, de martillo."""
    J = lambda c, a, d, po=(1.0, .2, -.2): dict(manoI=puño('I', (-.075, c[1], c[2]), a, d, polo=po), manoD=puño('D', (.075, c[1], c[2]), a, d, polo=po)); a = GL(cadera=(0, -.050, -.050), giro=(-6, 0, 0), torso=(-14, 0, 0), cabeza=(4, 0, 0), pieD=PZ(.120, .220, 20), **{**APRIETA, 'furia': .4}, **J((0, 1.930, .240), (0, -.2, -.98), (0, .98, -.2), (1.0, .8, .2))); g = GL(cadera=(0, -.300, .100), giro=(22, 0, 0), torso=(26, 0, 0), cabeza=(-28, 0, 0), pieD=PZ(.140, .300, 22), pieI=PZ(-.150, -.180, -40, talon=36), **{**RUGE, 'furia': .5}, **J((0, .820, .960), (0, .95, .3), (0, -.3, .95)))
    return golpe([(0, GL0()), (.180, a), (.255, con(a, cadera=(0, -.040, -.060))), (.320, g), (.430, con(g, cadera=(0, -.285, .090))), (.620, GL(cadera=(0, -.170, .02))), (TG, GL0())])
def fx_zarpazo2(t, W, pos): return destello(t, .320, fijo('z2', t, .325, (palma_c(W, pos, 'I') + palma_c(W, pos, 'D'))/2), 1, .7)

# ------------------------------------------------------------------------------ Hachas
T_DOB = .95
def _doble():
    """Dos golpes del mismo martillo, cada vez más adentro: tac… ¡TAC!"""
    a = GU(cadera=(-.040, -.090, -.050), giro=(-2, -34, 0), torso=(-8, -20, 4), cabeza=(2, 42, 0), pieD=PZ(.125, .200, 16), **{**APRIETA, **RABIA_}, **HI(**{**ALTO, 'Q': (-.500, 1.620, -.080)}), **HD(**esp({**ALTO, 'Q': (-.620, 1.330, .060)})))
    g = GU(cadera=(.035, -.250, .110), giro=(20, 18, 0), torso=(25, 22, -4), cabeza=(-16, -26, 0), pieD=PZ(.135, .350, 14), pieI=PZ(-.150, -.210, -42, talon=38), **{**RUGE, 'boca': 14, **RABIA_}, **HI(**{**BAJO, 'Q': (.040, .720, 1.140)}), **HD(**esp({**ALTO, 'Q': (-.560, 1.500, -.020)})))
    g2 = GU(cadera=(-.035, -.310, .150), giro=(22, -18, 0), torso=(29, -22, 4), cabeza=(-18, 28, 0), pieD=PZ(.135, .350, 10), pieI=PZ(-.150, -.200, -46, talon=44), **{**RUGE, **RABIA_, 'furia': .60}, **HD(**esp({**BAJO, 'Q': (.010, .620, 1.190), 'eje': (.18, -.24, .95)})), **HI(**{**COSTADO, 'Q': (-.620, .900, -.020)}))
    return golpe([(0, G0()), (.115, a), (.200, g), (.290, con(g, cadera=(.020, -.170, .080), giro=(8, 24, 0), torso=(8, 24, -4), **HI((-.640, .840, .420), (-.84, .26, .30), (-.3, -.9, .2), d=(.10, -.20, .95), polo=(1.0, .0, -.6)), **HD(**esp({**ALTO, 'Q': (-.480, 1.640, -.060)})))), (.400, g2), (.540, con(g2, cadera=(-.035, -.295, .140))), (.740, GU(cadera=(0, -.180, .03))), (T_DOB, G0())])
def fx_doble(t, W, pos): c2 = fijo('d2', t, .404, filoD(W, pos)); return junta(pega(t, .200, fijo('d1', t, .204, filoI(W, pos)), 0, 1.0, 7), pega(t, .400, c2, 1, 1.35, 8), pisa(t, .402, c2, .7))
T_TOR = 1.15
def _torbellino():
    """Gira con las dos abiertas y todo lo que está cerca se arrepiente. No se marea: frena clavando un hacha."""
    a = GU(raiz_g=(0, -40, 0), cadera=(0, -.210, 0), giro=(10, -18, 0), torso=(12, -26, 0), cabeza=(-6, 40, 0), **{**APRIETA, **RABIA_}, **DOS((-.420, .980, .340), (-.70, .30, .60), (0, -.3, 1), d=(.10, -.30, .92)))
    g = lambda y, **k: GU(**{**dict(raiz_g=(0, y, 0), cadera=(0, -.185, 0), giro=(5, 0, 5), torso=(5, 0, 0), cabeza=(-6, 0, 0), pieD=PZ(.130, .110, 34, talon=18), pieI=PZ(-.130, -.100, -34, talon=18), viento=1.0), **RUGE, **RABIA_, 'furia': .60, 'llama': .55, **DOS((-.760, 1.130, .060), (-.98, .06, .16), (-.16, 0, .98), d=(-.45, .0, .88), polo=(1.0, .0, -.6)), **k})
    f = GU(raiz_g=(0, 1080, 0), cadera=(-.020, -.330, .030), giro=(18, -14, 0), torso=(24, -16, 0), cabeza=(-18, 28, 0), pieD=PZ(.170, .230, 30), pieI=PZ(-.170, -.190, -40, talon=14), **{**APRIETA, **RABIA_, 'boca': 8}, **HD((.420, .640, .560), (.10, -.42, .90), (0, -.90, -.42), d=(-.10, -.60, .78)), **HI((-.700, 1.060, -.060), (-.60, .60, -.50), (-.4, .4, .8), d=(-.10, .10, .90), polo=(1.0, .1, -.7)))
    e = G0(); e['raiz_g'][1] = 1080; r = GU(cadera=(0, -.170, .02)); r['raiz_g'][1] = 1080; return golpe([(0, G0()), (.085, a), (.200, g(190)), (.450, g(560)), (.700, g(930)), (.810, f), (.930, con(f, cadera=(-.020, -.315, .025))), (1.040, r), (T_TOR, e)])
def fx_torbellino(t, W, pos): c = fijo('t9', t, .816, filoD(W, pos)); return junta(*(chispitas(t, x, fijo(f't{i}', t, x + .004, filoI(W, pos) if i % 2 else filoD(W, pos)), (math.sin(i*2.1), .3, math.cos(i*2.1)), 5, 3.0, .35, 5*(i % 3), .6, 1, i) for i, x in enumerate((.20, .32, .45, .58, .70))), pega(t, .812, c, 1, 1.0, 9), polvareda(t, .812, c, 5, .7))
T_LAD = 1.00
def _de_lado():
    """Un barrido con las dos en paralelo, a la altura de las rodillas: como segar."""
    def P_(Q, ej, d, d2, s=1, o=(.30, .14, .02)): fi = uni(cruz(Y1, uni(V(ej[0], 0, ej[2])))); return dict(HI(Q, ej, fi*s, d=d, polo=(1.0, -.1, -.5)), **HD((Q[0] + o[0], Q[1] + o[1], Q[2] + o[2]), ej, fi*s, d=d2, polo=(1.0, -.3, -.2)))
    a = GU(cadera=(-.060, -.230, -.040), giro=(10, -46, 0), torso=(14, -36, 4), cabeza=(-6, 70, -3), pieD=PZ(.120, .170, 8), **{**APRIETA, **RABIA_}, **P_((-.640, .840, .020), (-.90, -.04, -.40), (-.80, -.15, .50), (-.85, -.05, .45), o=(.06, .19, .26)))
    g = GU(cadera=(.020, -.270, .100), giro=(14, 0, 0), torso=(19, 0, 0), cabeza=(-14, 0, 0), pieD=PZ(.135, .340, 12), pieI=PZ(-.155, -.220, -44, talon=38), **{**RUGE, 'boca': 16, **RABIA_}, **P_((-.200, .800, .980), (.04, -.10, 1), (.25, -.35, .90), (-.30, -.30, .90), o=(.50, .16, -.18)))
    h = con(g, cadera=(.060, -.230, .060), giro=(10, 34, 0), torso=(12, 42, -5), cabeza=(-8, -66, 4), **P_((.500, .860, .960), (.94, .12, -.05), (.75, -.15, .50), (.10, -.15, .95), o=(.36, .18, -.84)), boca=16)
    return golpe([(0, G0()), (.115, a), (.200, g), (.290, h), (.520, con(h, boca=6)), (.760, GU(cadera=(0, -.160, .01))), (T_LAD, G0())])
def fx_de_lado(t, W, pos): c = fijo('l1', t, .204, filoI(W, pos)); return junta(pega(t, .200, c, 0, 1.1, 10, (.9, .5, .4)), polvareda(t, .200, c*V(1, 0, 1), 6, .7, .5, 0, .6))
T_VOL = 1.40; VUELO = (.200, .930)
def _voladora():
    """Lanza un hacha. Vuelve sola a la mano: la forjó él y ella lo sabe."""
    a = GU(cadera=(-.045, -.120, -.110), giro=(-4, -42, 0), torso=(-10, -22, 6), cabeza=(4, 60, -5), pieD=pie(.125, .080, .240, 0, 8, 2), pieI=PZ(-.155, -.240, -56), **{**APRIETA, **RABIA_}, **HI((-.560, 1.500, -.240), (-.10, .50, -.86), (0, .86, .50), d=(.10, .72, .45), polo=(1.0, .4, -.5)), **HD((.480, 1.180, .420), (.30, .84, .40), (0, -.4, .9), d=(-.35, .0, .92)))
    g = GU(cadera=(.035, -.190, .110), giro=(13, 14, 0), torso=(18, 20, -3), cabeza=(-8, -24, 0), pieD=PZ(.130, .360, 10), pieI=PZ(-.155, -.210, -40, talon=42), **{**RUGE, 'boca': 14, **RABIA_}, **HI((-.100, 1.240, 1.060), (.02, .26, .96), (0, -.96, .26), d=(.10, .10, .98), polo=(1.0, .1, -.3)), **HD(**esp(COSTADO)))
    v = GU(cadera=(.010, -.140, .060), giro=(6, 2, 0), torso=(4, 6, 0), cabeza=(-6, -6, 0), **{**SERIO, 'grune': (.4, .2), 'furia': .6, 'rojo': (1, .6)}); v['manoI'][:] = palma('I', (-.560, 1.130, .620), (-.02, .45, .89), (.1, -.86, .5), .15, 'R', polo=(1.0, 0, -.4))
    c = GU(cadera=(-.035, -.215, -.050), giro=(2, -20, 0), torso=(-2, -14, 3), cabeza=(-6, 28, 0), **{**APRIETA, 'furia': .7, 'rojo': (1, .6)}, **HI((-.640, 1.220, .440), (-.24, .90, .36), (0, -.3, .95), d=(.10, .40, .90), polo=(1.0, .0, -.4)))
    f = golpe([(0, G0()), (.120, a), (.200, g), (.320, v), (.780, v), (.905, con(c, **HI((-.620, 1.260, .560), (-.24, .90, .36), (0, -.3, .95), d=(.10, .40, .90), polo=(1.0, .0, -.4)))), (.985, c), (1.12, con(c, cadera=(-.030, -.175, -.040))), (T_VOL, G0())]); PL = [None, None]
    def h(t):
        """El hacha sale girando, da la vuelta a cuatro bloques y vuelve. En el juego la lleva el proyectil: el clip solo la esconde."""
        p = f(t); t0, t1 = VUELO
        if t0 <= t < t1:
            u = (t - t0)/(t1 - t0); z = 4.6*math.sin(math.pi*u**.92) - .62*u; x = -.10 - .66*u - .75*math.sin(TAU*u)*.35; y = 1.26 - .02*u + .10*math.sin(math.pi*u); g_ = TAU*6*u; ej = (0, math.cos(g_ - 1.3), math.sin(g_ - 1.3)*-1); p['espL'][:] = (1, x, y, 1.10 + z*.94, *ej, 0, ej[2], -ej[1])
        return p
    return h
def fx_voladora(t, W, pos): return junta(chispitas(t, .200, fijo('v0', t, .204, en_hoja(W, pos, .3)), (0, .2, 1), 6, 3.2, .35, 0, .5), destello(t, .560, fijo('v1', t, .565, pos['Mandoble']), 0, .6), chispitas(t, .560, fijo('v1', t, .565, pos['Mandoble']), (0, .5, 1), 8, 3, .4, 6, .9), destello(t, .934, fijo('v2', t, .940, palma_c(W, pos, 'I')), 1, .4), chispitas(t, .934, fijo('v2', t, .940, palma_c(W, pos, 'I')), (0, 1, .2), 5, 1.8, .3, 14, .9))
T_EJE = 1.40
def _ejecutar():
    """Las dos arriba. Se queda quieto. Los filos pasan de rojo a blanco… y baja."""
    a = GU(cadera=(0, -.040, -.050), giro=(-6, 0, 0), torso=(-16, 0, 0), cabeza=(8, 0, 0), pieD=PZ(.125, .200, 18), pieI=PZ(-.150, -.190, -40, talon=6), **{**APRIETA, 'boca': 0, 'furia': .8, 'rojo': (.6, .6), 'fuelle': 1.4}, **DOS((-.250, 1.700, .060), (.10, .62, -.78), (0, .78, .62), d=(.30, .80, .40), polo=(1.0, .6, .0)))
    b = con(a, cadera=(0, -.020, -.060), torso=(-18, 0, 0), furia=1.0, rojo=(1.6, 1.6), llama=.6, fuelle=1.5); g = GU(cadera=(0, -.370, .120), giro=(25, 0, 0), torso=(32, 0, 0), cabeza=(-32, 0, 0), pieD=PZ(.155, .330, 22), pieI=PZ(-.165, -.190, -40, talon=44), **{**RUGE, 'furia': 1.0, 'rojo': (1.4, 1.4), 'fuelle': .65, 'llama': .6}, **DOS((-.240, .670, 1.100), (.08, -.30, .95), (0, -.95, -.30), d=(.20, -.55, .78), polo=(1.0, -.1, -.4)))
    return golpe([(0, G0()), (.190, a), (.380, b), (.450, g), (.570, con(g, cadera=(0, -.350, .110))), (.900, con(g, cadera=(0, -.355, .110), boca=6, gola=.2, furia=.6, rojo=(.8, .8), llama=.1)), (1.130, GU(cadera=(0, -.200, .03))), (T_EJE, G0())])
def fx_ejecutar(t, W, pos): c = fijo('e1', t, .454, (filoI(W, pos) + filoD(W, pos))/2); return junta(pega(t, .450, c, 0, 1.8, 11), pisa(t, .450, c, 1.35), chispitas(t, .455, c, (0, 1, .9), 11, 3.6, .55, 11, 1.1, 1.3, 12))

# ------------------------------------------------------------------------------ Furia
T_RAB = 1.60
def _rabia():
    """Se encoge sobre el fuelle, aspira… y ruge con los brazos abiertos. Ahí se le encienden todas las brasas."""
    a = GU(cadera=(0, -.270, 0), giro=(18, 0, 0), torso=(24, 0, 0), cabeza=(12, 0, 0), fuelle=.55, **{**APRIETA, 'parpadoD': .85, 'parpadoI': .85, 'furia': .5}, **DOS((-.360, .860, .440), (.50, .40, .76), (0, -.8, .5), d=(.40, -.40, .80)))
    g = GU(cadera=(0, -.090, 0), giro=(-6, 0, 0), torso=(-14, 0, 0), cabeza=(-20, 0, 0), pieD=PZ(.180, .080, 32), pieI=PZ(-.180, -.050, -34), fuelle=1.65, **{**RUGE, 'boca': 27, 'gola': 1.0, 'furia': 1.0, 'rojo': (1.2, 1.2), 'llama': 1.15}, **DOS((-.930, 1.270, .180), (-.42, .90, -.08), (-.88, -.30, .36), d=(-.10, .10, .95), polo=(1.0, -.4, -.4)))
    q = lambda t: tramo(t, .50, 1.22, .05, .12); return golpe([(0, G0()), (.180, a), (.400, con(a, cadera=(0, -.290, 0), fuelle=.45, furia=.7)), (.500, g), (1.200, g), (1.400, GU(gola=.4, furia=.9, llama=.7, rojo=(.8, .8)))
        , (T_RAB, G0())], suma=lambda p, t: mas(p, cabeza=(0, 1.0*q(t)*math.sin(TAU*t*6), 1.5*q(t)*math.sin(TAU*t*15)), boca=2.5*q(t)*math.sin(TAU*t*9), torso=(.5*q(t)*math.sin(TAU*t*17), 0, .7*q(t)*math.sin(TAU*t*13)), fuelle=.10*q(t)*math.sin(TAU*t*8)))
def fx_rabia(t, W, pos): c = en_cab(W, pos, 0, -.16, .52); return junta(onda(t, .500, V(0, .06, 0), 0, 2.0, .55), polvareda(t, .500, V(0, .02, 0), 10, 1.3, .7, 0, .8), piedras(t, .500, V(0, 0, 0), 8, 2.0), *(chispitas(t, .50 + .16*i, V(.25*math.sin(i*2.4), 1.2, .1), (math.sin(i*2.4), 1.6, math.cos(i*2.4)), 6, 2.6, .55, 6*i, 1.0, 1, i + 20) for i in range(4)))
T_SFU = 1.40
def _salto_furioso():
    """Se hunde, sube y cae con las dos al rojo. El piso ya lo sabe."""
    a = GU(cadera=(0, -.350, -.050), giro=(24, 0, 0), torso=(22, 0, 0), cabeza=(-28, 0, 0), pieD=PZ(.140, .150, 24, talon=10), pieI=PZ(-.160, -.170, -38, talon=30), **{**APRIETA, **RABIA_}, **DOS((-.710, .900, -.040), (-.76, .04, -.65), (0, -.9, .1), d=(-.05, -.60, .60), polo=(1.0, .2, -.9)))
    v = GU(raiz=(0, .460, 0), cadera=(0, .000, 0), giro=(4, 0, 0), torso=(-14, 0, 0), cabeza=(0, 0, 0), pieD=pie(.080, .300, .200, 0, 22, 10, 0, 1), pieI=pie(-.080, .260, -.200, 0, -22, 56, 0, 1), **{**RUGE, **RABIA_, 'furia': 1.0, 'llama': .8, 'fuelle': 1.6}, **DOS((-.560, 1.640, .160), (-.30, .86, -.40), (-.16, .40, .90), d=(.35, .30, .85), polo=(1.0, .3, .2)))
    g = GU(cadera=(0, -.390, .080), giro=(26, 0, 0), torso=(30, 0, 0), cabeza=(-32, 0, 0), pieD=PZ(.180, .250, 30), pieI=PZ(-.180, -.160, -40, talon=34), **{**RUGE, **RABIA_, 'furia': 1.0, 'llama': .8, 'fuelle': .6, 'rojo': (1.3, 1.3)}, **DOS((-.360, .690, 1.060), (.02, -.34, .94), (0, -.94, -.34), d=(.15, -.55, .80), polo=(1.0, -.1, -.5)))
    return golpe([(0, G0()), (.095, a), (.250, v), (.355, con(v, raiz=(0, .350, 0), giro=(12, 0, 0), torso=(-4, 0, 0))), (.450, g), (.580, con(g, cadera=(0, -.370, .070))), (.880, con(g, boca=10, gola=.3, furia=.7, llama=.2, fuelle=1.2, rojo=(.8, .8))), (1.110, GU(cadera=(0, -.210, .03))), (T_SFU, G0())])
def fx_salto_furioso(t, W, pos): c = fijo('s1', t, .454, (filoI(W, pos) + filoD(W, pos))/2)*V(1, 0, 1); return junta(polvareda(t, .110, V(0, .02, 0), 4, .8, .45, 8, .5), pisa(t, .450, c, 1.6), pega(t, .450, c + Y1*.1, 0, 1.6, 13), chispitas(t, .452, c + Y1*.1, (0, 1, .3), 12, 3.8, .6, 11, 1.4, 1.2, 14))
T_CAB = 1.10
def _cabezazo():
    """La cornada: baja la cabeza, entra con los dos cuernos y levanta."""
    a = GU(cadera=(0, -.190, -.110), giro=(4, 0, 0), torso=(2, 0, 0), cabeza=(22, 0, 0), pieD=PZ(.125, .230, 18), **{**APRIETA, 'furia': .7, 'fuelle': .7}, **dos(COSTADO, Q=(-.700, .900, -.080)))
    g = GU(cadera=(0, -.260, .160), giro=(28, 0, 0), torso=(34, 0, 0), cabeza=(52, 0, 0), asoma=(.060, 0), pieD=PZ(.130, .360, 12), pieI=PZ(-.155, -.210, -42, talon=46), **{**APRIETA, 'furia': .9, 'fuelle': 1.4}, **dos(COSTADO, Q=(-.700, .900, -.200), eje=(-.40, .30, -.86)))
    s = con(g, cadera=(0, -.120, .120), giro=(4, 0, 0), torso=(-4, 0, 0), cabeza=(-24, 0, 0), asoma=(.040, .020), **{**RUGE, 'furia': .9}); return golpe([(0, G0()), (.120, a), (.200, g), (.300, s), (.440, con(s, cabeza=(-20, 0, 0))), (.700, GU(cadera=(0, -.140, .02), cabeza=(-6, 13, 0))), (T_CAB, G0())], suma=lambda p, t: mas(p, cabeza=(0, 0, 3.0*tramo(t, .56, .74, .05, .06)*math.sin(TAU*(t - .56)*9))))
def fx_cabezazo(t, W, pos): c = fijo('q1', t, .204, en_cab(W, pos, 0, .42, .30)); return junta(destello(t, .200, c, 0, .9), chispitas(t, .200, c, (0, .6, 1), 9, 3.0, .4, 0, .9), bufido(t, .62, en_cab(W, pos, 0, -.10, .54), W['Cabeza'] @ Z_, 0))
T_PIS = 1.20
def _pisoton():
    """Levanta la pata con su herradura y la baja como un martinete."""
    a = GU(cadera=(-.070, -.030, -.020), giro=(-6, 0, 7), torso=(-10, 0, -9), cabeza=(2, 0, 4), pieD=pie(.100, .400, .260, 0, 18, -14, 0, .8), pieI=PZ(-.090, -.030, -32), **{**APRIETA, 'furia': .7}, **dos(COSTADO, Q=(-.740, 1.120, .080), eje=(-.60, .74, .10)))
    g = GU(cadera=(.035, -.330, .050), giro=(17, 0, 0), torso=(22, 0, 0), cabeza=(-24, 0, 0), pieD=PZ(.180, .280, 28), pieI=PZ(-.170, -.150, -40, talon=18), **{**RUGE, 'furia': .9, 'fuelle': .7}, **DOS((-.720, .880, .180), (-.52, .26, .80), (0, -.9, .3), d=(-.05, -.40, .90), polo=(1.0, .1, -.6)))
    return golpe([(0, G0()), (.125, a), (.200, g), (.440, con(g, cadera=(.035, -.315, .045))), (.660, con(g, boca=4, gola=.2, fuelle=1.2, furia=.5)), (.930, GU(cadera=(0, -.190, .02))), (T_PIS, G0())])
def fx_pisoton(t, W, pos): c = fijo('p1', t, .204, pos['PieD'] + W['PieD'] @ V(0, -.10, .06)); return junta(pisa(t, .200, c, 1.45), chispitas(t, .200, c + Y1*.03, (0, .7, .2), 14, 3.0, .5, 0, 1.5))
T_FRE = 1.50
FREN = (.180, .400, .580, .720, .840, .940)
def _frenesi():
    """Golpea un hacha con el martillo de la otra, cada vez más rápido, hasta que las dos quedan blancas."""
    K = [(0, G0())]
    for i, t in enumerate(FREN):
        k = (i + 1)/len(FREN); dt = (t - (FREN[i - 1] if i else 0))*.52; F = dict(furia=.5 + .5*k, rojo=(.4 + 1.0*k, .4 + 1.0*k), fuelle=1.15 + .4*(i % 2), llama=.7*max(0, k - .4)); B_ = dict(cadera=(0, -.130 - .02*(i % 2), .020), giro=(9, 0, 0), torso=(12, 0, 0), cabeza=(6, 0, 0), pieD=PZ(.140, .150, 26), pieI=PZ(-.150, -.120, -34))
        fijo_ = HD0((.400, .860, .520), (-.62, .10, .78), (.10, .98, .0), d=(-.35, -.30, .88), polo=(1.0, -.3, -.6)); arr = HI0((-.640, 1.300 + .06*k, .340), (-.16, .95, .20), (-.2, .25, -.94), d=(.10, .35, .92), polo=(1.0, .1, -.5)); ab = HI0((-.420, 1.060, .540), (.56, -.02, .83), (0, .98, .1), d=(.35, -.25, .90), polo=(1.0, -.1, -.6))
        K += [(t - dt, GU(**B_, **{**APRIETA, **F}, **fijo_, **arr)), (t, GU(**{**B_, 'cadera': (0, -.165, .030), 'torso': (17, 0, 0)}, **{**APRIETA, 'boca': 6, **F}, **fijo_, **ab))]
    g = GU(cadera=(0, -.080, 0), giro=(-2, 0, 0), torso=(-10, 0, 0), cabeza=(-14, 0, 0), pieD=PZ(.160, .130, 30), pieI=PZ(-.160, -.110, -36), **{**RUGE, 'furia': 1.0, 'rojo': (1.5, 1.5), 'llama': .9, 'fuelle': 1.6}, **DOS0((-.720, 1.440, .200), (-.34, .93, .10), (-.3, -.1, .95), d=(-.05, .40, .90), polo=(1.0, .1, -.4)))
    return golpe(K + [(1.080, g), (1.260, g), (T_FRE, G0())])
def fx_frenesi(t, W, pos): return junta(*(junta(destello(t, x, fijo(f'f{i}', t, x + .004, en_hacha2(W, pos, .60, .0)), i % 2, .40 + .07*i, .12), chispitas(t, x, fijo(f'f{i}', t, x + .004, en_hacha2(W, pos, .60, .0)), (.2*math.sin(i*2), 1, .5), 8, 2.4 + .25*i, .38, 8*(i % 3), .9, 1, i)) for i, x in enumerate(FREN)), onda(t, 1.075, V(0, .05, 0), 0, 1.3, .4))

# ------------------------------------------------------------------------------ Aguante
T_GRU = 1.20
def _grunido():
    """Baja la cabeza, muestra el colmillo de fierro y gruñe desde el fuelle. A los demás se les quitan las ganas."""
    g = GU(cadera=(0, -.240, .070), giro=(20, 0, 0), torso=(22, 0, 0), cabeza=(-14, 0, 4), asoma=(.050, 0), pieD=PZ(.150, .260, 26), pieI=PZ(-.160, -.180, -42, talon=14), orejaD=(-20, 0, 0), orejaI=(-20, 0, 0), **{**AVISA, 'boca': 7, 'grune': (1, 1), 'gola': 1.0, 'furia': .7, 'fuelle': 1.3}, **DOS((-.740, .860, .080), (-.60, .06, .66), (0, -.8, .5), d=(-.05, -.45, .88), polo=(1.0, .1, -.7)))
    q = lambda t: tramo(t, .14, .90, .05, .1); return golpe([(0, G0()), (.160, g), (.880, con(g, cabeza=(-12, 0, -4))), (T_GRU, G0())], suma=lambda p, t: mas(p, cabeza=(0, .7*q(t)*math.sin(TAU*t*24), .9*q(t)*math.sin(TAU*t*19)), boca=1.8*q(t)*math.sin(TAU*t*16), fuelle=.08*q(t)*math.sin(TAU*t*11)))
def fx_grunido(t, W, pos): c, h = en_cab(W, pos, 0, -.10, .54), W['Cabeza'] @ Z_; return junta(bufido(t, .20, c, h, 0, 2), {k.replace('Bufido', 'Humo'): v for k, v in bufido(t, .52, c, h, 0, 2).items()})
T_SEG = 1.90
def _segundo_aire():
    """Abre la puerta del horno, le echa un carbón, la cierra de un palmazo y el fuelle hace el resto."""
    HS = (1, *PLANTA_D); hs = lambda p: (p['hacL'].__setitem__(slice(None), HS), p)[1]; CP = (-.300, .800, .330)
    a = hs(GU(cadera=(0, -.090, 0), giro=(4, 0, 0), torso=(10, 0, 0), cabeza=(26, -6, 0), puerta=1.0, fuelle=.8, **{**SERIO, 'furia': .15}, manoD=palma('D', (.300, 1.190, .520), (-.55, .10, .82), (-.6, .1, -.8), .30, 'T', polo=(1.0, -.3, -.4)))); a['manoI'][:] = HI0((-.640, .980, .200), (-.40, .80, -.44), (-.5, 0, .85), d=(.30, .0, .95))['manoI']
    b = con(a, cabeza=(28, 14, 0), manoD=palma('D', (-.270, .960, .430), (-.70, -.45, .50), (-.2, -.9, -.3), .60, 'T', polo=(1.0, -.2, .1))); c = con(a, cabeza=(26, 0, 0), manoD=palma('D', (.040, 1.230, .620), (-.45, .30, -.84), (-.3, -.7, .4), .25, 'T', polo=(1.0, -.2, .3)), furia=.35); d = con(a, puerta=0, cabeza=(10, 0, 0), furia=.8, fuelle=.6, **{**APRIETA}, manoD=palma('D', (.090, 1.200, .500), (-.80, .45, -.1), (0, .1, -1), .10, 'T', polo=(1.0, -.2, .1)))
    g = GU(cadera=(0, -.060, 0), giro=(-4, 0, 0), torso=(-14, 0, 0), cabeza=(-18, 0, 0), fuelle=1.65, **{**RUGE, 'boca': 14, 'furia': 1.0, 'llama': .7, 'rojo': (.8, .8)}, **DOS0((-.780, 1.080, .160), (-.40, .88, .10), (-.4, -.2, .9), d=(-.05, .0, .95), polo=(1.0, -.2, -.6)))
    return golpe([(0, G0()), (.260, a), (.460, b), (.560, con(b, manoD=palma('D', (-.280, .930, .420), (-.70, -.55, .40), (-.2, -.9, -.3), .95, 'T', polo=(1.0, -.2, .1)))), (.780, con(c, manoD=palma('D', (.080, 1.280, .720), (-.45, .20, -.84), (-.3, -.8, .3), .85, 'T', polo=(1.0, -.2, .3)))), (.880, c), (1.050, con(a, manoD=palma('D', (-.200, 1.260, .640), (.20, .55, .80), (.9, .1, -.3), .10, 'T', polo=(1.0, .0, .2)))), (1.180, d), (1.300, con(d, fuelle=.5)), (1.440, g), (1.660, g), (T_SEG, G0())])
def fx_segundo_aire(t, W, pos):
    R = E_['R']; c = pos['Puerta'] + W['Puerta'] @ (np.array(R.PUE['c']) - E_['e'].P['Puerta']); n = W['Puerta'] @ np.array(R.PUE['n']); m_ = palma_c(W, pos, 'D'); d = {}
    if .555 < t < .960: k = suave((t - .860)/.10); d = {'Tizon0': (mz(m_, c, k), ry(9*t), 1.5*(1 - .9*suave((t - .92)/.04)))}
    return junta(d, chispitas(t, .930, fijo('h1', t, .934, c), n + Y1*.8, 12, 1.9, .55, 0, .8, .9), destello(t, 1.180, fijo('h2', t, 1.184, c + n*.05), 0, .45, mira=n), chispitas(t, 1.440, en_cab(W, pos, 0, .1, -.2), (0, 1, -.4), 12, 2.4, .6, 12, 1.0))
T_RET = 1.65
def _reto():
    """Golpea su propio yunque dos veces, clang, clang, y te apunta con el hacha: tú."""
    b = dict(cadera=(0, -.090, 0), giro=(2, 10, 0), torso=(-2, 12, 0), pieD=PZ(.130, .150, 24), pieI=PZ(-.140, -.110, -36)); A = HD0((.700, .800, .300), (.20, -.62, .76), (.1, -.7, -.6), d=(-.10, -.50, .85), polo=(1.0, -.2, -.6))
    o = GU(**b, cabeza=(-2, -14, -4), **{**SERIO, 'grune': (.6, .4), 'cenoD': 24, 'cenoI': 24, 'furia': .25}, **A, **HI0((-.040, 1.080, .640), (.70, .62, .36), (-.30, -.2, .93), d=(.55, .05, .83), polo=(1.0, .0, -.3))); y = GU(**{**b, 'cadera': (0, -.105, .010)}, cabeza=(-2, -20, -7), **{**APRIETA, 'furia': .35}, **A, **HI0((.060, 1.110, .560), (.58, .66, -.48), (-.2, .45, .87), d=(.65, .05, .75), polo=(1.0, .1, -.2)))
    s = GU(cadera=(-.010, -.130, .050), giro=(6, -14, 0), torso=(4, -10, 0), cabeza=(-4, 14, 0), pieD=PZ(.130, .210, 20), pieI=PZ(-.150, -.170, -42), **{**AVISA, 'grune': (1, 1), 'furia': .45, 'fuelle': 1.35}, **HI0((-.500, 1.150, .600), (.16, .02, 1), (0, -1, .02), d=(.05, .0, .99), polo=(1.0, -.1, -.5)), **A)
    return golpe([(0, G0()), (.120, o), (.220, y), (.330, o), (.430, y), (.540, con(y, cabeza=(-2, 0, -4))), (.740, s), (1.320, con(s, cabeza=(0, 14, 0))), (T_RET, G0())], suma=lambda p, t: mas(p, manoI=mm(0, .012*tramo(t, .76, 1.3, .06, .1)*math.sin(TAU*t*3.2), 0)))
def fx_reto(t, W, pos):
    c = pos['HombreraD'] + W['HombreraD'] @ V(.10, .26, .02); return junta(*(junta(destello(t, x, fijo(f'r{i}', t, x + .004, c), i, .55), chispitas(t, x, fijo(f'r{i}', t, x + .004, c), (.3, 1, .3), 10, 2.6, .42, 11*i, .9, 1, i + 3)) for i, x in enumerate((.220, .430))))
T_HIE = 1.50
def _hierro():
    """Cruza las hachas, clava los pies y cierra los ojos. Que peguen: es fierro sobre fierro."""
    g = GU(cadera=(0, -.290, -.020), giro=(10, 0, 0), torso=(16, 0, 0), cabeza=(4, 0, 0), pieD=PZ(.170, .110, 32), pieI=PZ(-.170, -.080, -36), fuelle=.55, **{**APRIETA, 'boca': 0, 'gola': .9, 'parpadoD': 1.0, 'parpadoI': 1.0, 'furia': .6}, **HI0((-.360, .900, .560), (.80, .56, .22), (-.35, .15, .92), d=(.35, -.25, .88), polo=(1.0, -.4, -.5)), **HD0((.360, .900, .660), (-.80, .56, .22), (.35, .15, .92), d=(-.35, -.25, .88), polo=(1.0, -.4, -.5)))
    return golpe([(0, G0()), (.180, g), (.240, con(g, cadera=(0, -.315, -.020))), (1.020, g), (1.250, GU(parpadoD=.5, parpadoI=.5)), (T_HIE, G0())], suma=lambda p, t: mas(p, cadera=(0, 0, -.022*(campana(t, .45, .06) + campana(t, .70, .06) + campana(t, .92, .06))), torso=(1.6*(campana(t, .45, .06) + campana(t, .70, .06) + campana(t, .92, .06)), 0, 0)))
def fx_hierro(t, W, pos): c = (en_hoja(W, pos, .45) + en_hacha2(W, pos, .45))/2; return junta(polvareda(t, .185, V(0, .02, 0), 8, 1.0, .5, 0, .6), *(junta(destello(t, x, c + V(.16*s, .10*s, .06), i % 2, .6), chispitas(t, x, c + V(.16*s, .10*s, .06), (.8*s, .6, 1), 8, 2.8, .4, 8*i, .8, 1, i + 7)) for i, (x, s) in enumerate(((.42, 1), (.67, -1), (.89, .4)))))
T_IMB = 1.60
def _imparable():
    """Escarba el piso con la herradura, como toro; resopla; y ya no lo frena nadie."""
    a = GU(cadera=(.045, -.230, .050), giro=(24, 0, 0), torso=(22, 0, 0), cabeza=(26, 0, 0), pieD=PZ(.140, .160, 26), pieI=pie(-.130, .050, .160, 0, -22, 6), **{**APRIETA, 'gola': .7, 'furia': .7, 'fuelle': 1.3}, **DOS((-.700, .880, -.080), (-.42, .10, -.90), (-.2, -.9, .2), d=(-.05, -.60, .70), polo=(1.0, .2, -.9))); b = con(a, pieI=pie(-.140, .012, -.270, 24, -26), cadera=(.045, -.245, .060)); g = GU(cadera=(0, -.070, .020), giro=(-2, 0, 0), torso=(-14, 0, 0), cabeza=(-20, 0, 0), pieD=PZ(.170, .170, 30), pieI=PZ(-.170, -.130, -38), **{**RUGE, 'boca': 25, 'gola': 1.0, 'furia': 1.0, 'llama': 1.0, 'fuelle': 1.65, 'rojo': (1, 1)}, **DOS((-.560, 1.680, .100), (-.34, .93, .05), (-.2, 0, .95), d=(.05, .75, .60), polo=(1.0, .5, -.1)))
    return golpe([(0, G0()), (.140, a), (.260, b), (.390, a), (.510, b), (.640, a), (.800, g), (1.220, g), (1.420, GU(furia=.8, llama=.5)), (T_IMB, G0())], suma=lambda p, t: mas(p, boca=2.5*tramo(t, .80, 1.22, .05, .1)*math.sin(TAU*t*8), cabeza=(0, 0, 1.3*tramo(t, .80, 1.22, .05, .1)*math.sin(TAU*t*14))))
def fx_imparable(t, W, pos): c, h = en_cab(W, pos, 0, -.10, .54), W['Cabeza'] @ Z_; f = V(-.13, .02, -.05); return junta(*(junta(chispitas(t, x, f, (-.1, .55, -1), 7, 2.4, .4, 7*i, .5), polvareda(t, x, f, 4, .6, .45, 4*i, .5)) for i, x in enumerate((.20, .45))), bufido(t, .28, c, h, 0, 2), {k.replace('Bufido', 'Humo'): v for k, v in bufido(t, .53, c, h, 0, 2).items()}, onda(t, .790, V(0, .05, 0), 0, 1.9, .5), chispitas(t, .80, V(0, 1.1, 0), (0, 1.4, 0), 11, 3.0, .6, 14, 1.5))

# ------------------------------------------------------------------------------ cuando le pegan
def impacto(A, F, T=.44):
    """Le pegan y casi no se mueve: se le cierra un ojo y mira de dónde vino."""
    g = A(cadera=(.010, -.150, -.045), giro=(1, 8, 2), torso=(-5, 10, 4), cabeza=(-6, -12, 7), **{**APRIETA, 'parpadoD': .95, 'parpadoI': .60, 'furia': .45}); return golpe([(0, F()), (.055, g), (.150, con(g, cadera=(.005, -.145, -.030))), (.290, A(cadera=(0, -.140, .01), **{**AVISA})), (T, F())])
def _impacto_fuerte():
    """Este sí lo sintió. Retrocede un paso, arrastrando la herradura, y levanta la cara."""
    g = GU(cadera=(.020, -.190, -.150), giro=(-10, 12, 3), torso=(-14, 14, 6), cabeza=(-14, -22, 10), pieD=PZ(.130, .060, 20), pieI=PZ(-.150, -.320, -46, talon=4), **{**DUELE, 'boca': 12, 'parpadoD': .9, 'parpadoI': .5}, **DOS((-.660, .980, .140), (-.50, .56, .60), (0, -.7, .6), d=(-.05, -.30, .92))); b = GU(cadera=(0, -.260, -.090), giro=(18, 0, 0), torso=(20, 0, 0), cabeza=(6, 0, 0), pieD=PZ(.130, .090, 22), pieI=PZ(-.150, -.300, -46, talon=12), **{**APRIETA, 'furia': .6}, **DOS((-.600, .800, .260), (-.30, .10, .90), (0, -.9, .1), d=(0, -.55, .82)))
    return golpe([(0, G0()), (.070, g), (.170, con(g, cadera=(.020, -.185, -.165))), (.360, b), (.560, con(b, cabeza=(-10, 0, 0), **AVISA)), (.86, G0())])
def fx_impacto_fuerte(t, W, pos): return junta(chispitas(t, .070, V(-.15, .03, -.20), (0, .6, 1), 6, 1.8, .35, 0, .6), polvareda(t, .060, V(-.15, .02, -.24), 4, .6), bufido(t, .56, en_cab(W, pos, 0, -.10, .54), W['Cabeza'] @ Z_, 0, 2))
T_ATU = 1.60
def p_aturdido(t):
    a = TAU*t/T_ATU; w, c = math.sin(a), math.cos(a); return con(cadera=(.045*w, -.090 - .010*c, .010*c), giro=(4, 4*w, 5*w), torso=(8 + 2*c, 0, -7*w), cabeza=(10 + 5*c, 10*w, 12*c), pieD=PZ(.130, .070, 26), pieI=PZ(-.130, -.050, -30), mirada=(9*w, 5*c), fuelle=.75, orejaD=(5*w, 0, 0), orejaI=(-5*w, 0, 0), cola=(-10, 8*w, 6*w), **{**DUELE, 'boca': 5, 'parpadoD': .55, 'parpadoI': .40}, **DOS0((-.720, .800, .140), (-.20, -.62, .72), (0, -.7, -.6), d=(0, -.85, .5), polo=(1.0, -.2, -.7)))
def fx_aturdido(t, W, pos): q = en_cab(W, pos, 0, .62, 0); return {f'Estrella{i}': (q + V(.42*math.cos(g), .05*math.sin(2*g), .42*math.sin(g)), ry(-g + 1.57), .95) for i in range(5) for g in (TAU*(t/T_ATU + i/5),)}
T_CAE, T_CAI, T_LEV = 1.55, 3.2, 1.45
SUELO_H = dict(espL=(1, -.900, .060, .560, -.55, 0, .84, .84, 0, .55), hacL=(1, .960, .060, .420, .70, 0, .70, -.70, 0, .70))      # donde quedan las hachas
CAIDO = lambda **k: con(**{**dict(raiz=(0, 0, 0), cadera=(0, -.560, .060), giro=(18, 0, 0), torso=(22, 0, 3), cabeza=(44, 6, 8), pieD=pie(.150, .030, -.100, 62, 24, 0), pieI=pie(-.150, .030, -.140, 62, -26, 0), fuelle=.45, furia=0, **SUELO_H, manoD=palma('D', (.330, .060, .640), (.10, -.15, .98), (0, -1, 0), .25, 'R', polo=(1.0, .1, -.4)), manoI=palma('I', (-.350, .060, .600), (-.10, -.15, .98), (0, -1, 0), .25, 'R', polo=(1.0, .1, -.4)), colaF=(0, .9, 0, 0), orejaD=(8, 0, 0), orejaI=(8, 0, 0)), **{**SERIO, 'parpadoD': 1.0, 'parpadoI': 1.0, 'cenoD': 4, 'cenoI': 4}, **k})
def _cae():
    """Cae de rodillas, se apoya en las manos y se le va apagando el fuego. No se acuesta: hasta el final hace fuerza."""
    a = GU(cadera=(.020, -.120, -.090), giro=(-8, 6, 2), torso=(-16, 6, 4), cabeza=(-22, -8, 8), furia=.5, **{**DUELE, 'boca': 14}, **DOS0((-.760, 1.060, .220), (-.60, .50, .60), (0, -.6, .7), d=(-.05, .0, .95))); r = con(CAIDO(), cadera=(0, -.420, -.020), giro=(4, 0, 0), torso=(4, 0, 0), cabeza=(12, 0, 6), pieD=pie(.150, .020, -.060, 52, 24, 0), pieI=pie(-.150, .020, -.100, 52, -26, 0), manoD=mano((.640, .720, .280), (-.30, .30, .90), (.10, -.80, .60), .35, 'R', polo=(1.0, 0, -.5)), manoI=mano((-.640, .720, .280), (.30, .30, .90), (-.10, -.80, .60), .35, 'R', polo=(1.0, 0, -.5)), furia=.35, fuelle=1.1, **{**DUELE, 'parpadoD': .5, 'parpadoI': .5})
    r['espL'][0] = r['hacL'][0] = 1; f = claves([(0, G0()), (.110, a), (.420, r), (.620, con(r, cadera=(0, -.440, .000))), (.900, CAIDO(cabeza=(20, 0, 4), parpadoD=.6, parpadoI=.6, furia=.2, fuelle=.9)), (1.250, CAIDO(cabeza=(26, 4, 6), parpadoD=.7, parpadoI=.7, furia=.10)), (T_CAE, CAIDO())])
    return f
def fx_cae(t, W, pos): return junta(polvareda(t, .400, V(0, .02, -.05), 7, .9, .6, 0, .6), chispitas(t, .33, V(-.8, .06, .5), (-.3, .8, .3), 5, 1.5, .35, 0), chispitas(t, .36, V(.9, .06, .4), (.3, .8, .3), 5, 1.5, .35, 5), {f'Humo{i}': (en_cab(W, pos, .10*(i - 1), .30, -.10) + V(0, .55*u, 0), ry(i), (.6 + .8*u)*(1 - u)**.7*min(1, u*5)) for i in range(4) for u in ((t - .95 - .10*i)/.65,) if 0 < u < 1})
def p_caido(t): a = TAU*t/T_CAI; b = aire(t, T_CAI, .45); p = CAIDO(); mas(p, cadera=(0, .006*b, 0), torso=(-2.0*b, 0, 0), cabeza=(-2.0*b, 0, 0), respira=1.2*b - .4, fuelle=.10*b, furia=.05 + .05*math.sin(a)); return p
def _levanta():
    """Una rodilla, la otra, agarra las hachas y se para. El fuego vuelve con él."""
    r = con(CAIDO(), cadera=(.020, -.400, .000), giro=(16, 0, 0), torso=(18, 0, 0), cabeza=(-10, 0, 0), pieD=PZ(.150, .240, 24), pieI=pie(-.150, .020, -.200, 50, -26, 0), furia=.3, fuelle=1.2, **{**APRIETA}); s = QI(cadera=(0, -.200, 0), giro=(14, 0, 0), torso=(16, 0, 0), cabeza=(-10, 0, 0), furia=.7, fuelle=1.4, **{**APRIETA}, **DOS0((-.640, .680, .420), (-.30, -.60, .74), (0, -.75, -.6), d=(0, -.80, .55), polo=(1.0, 0, -.6)))
    g = QI(cadera=(0, -.030, 0), giro=(-2, 0, 0), torso=(-8, 0, 0), cabeza=(-10, 0, 0), furia=.6, fuelle=1.5, **{**SERIO, 'grune': (.6, .6)}, **DOS0((-.760, 1.060, .160), (-.40, .86, .10), (-.4, -.2, .9), d=(-.05, .0, .95), polo=(1.0, -.2, -.6))); return claves([(0, CAIDO()), (.300, CAIDO(cabeza=(14, 0, 0), parpadoD=.5, parpadoI=.5, furia=.2, cadera=(0, -.540, .050))), (.560, r), (.800, s), (1.060, g), (T_LEV, P0())])
def fx_levanta(t, W, pos): return junta(chispitas(t, .74, en_cab(W, pos, 0, .1, -.2), (0, 1, 0), 10, 2.0, .6, 0, 1.0), bufido(t, 1.04, en_cab(W, pos, 0, -.10, .54), W['Cabeza'] @ Z_, 0, 2))
T_HER = 2.2
def p_herido(t):
    """Le queda poco. Se apoya en las dos hachas y el fuelle suena roto, pero no baja la vista."""
    a = TAU*t/T_HER; b = aire(t, T_HER/2, .40); p = con(cadera=(.010*math.sin(a), -.170, .040), giro=(20, 0, 2*math.sin(a)), torso=(18, 0, 0), cabeza=(2, 0, 4), pieD=PZ(.150, .060, 28), pieI=PZ(-.150, -.110, -34), furia=.15 + .12*b, **{**SERIO, 'boca': 7, 'parpadoD': .55, 'parpadoI': .48, 'cenoD': 18, 'cenoI': 18, 'grune': (.4, .2)}, **DOS0((-.560, .900, .520), (-.10, -.99, .06), (-.5, 0, .85), d=(.35, -.10, .90), polo=(1.0, -.2, -.5))); mas(p, cadera=(0, .014*b, 0), torso=(-5*b, 0, 0), cabeza=(-3*b, 0, 0), respira=2.6*b - .6, fuelle=.38*b - .15, boca=3*b, hombroD=(6*b, 0), hombroI=(6*b, 0)); return p
T_VIC = 2.80
def _victoria():
    """Clava un hacha, levanta la otra y ruge al cielo. Una sola vez: ya está."""
    a = QI(cadera=(0, -.160, 0), giro=(12, 0, 0), torso=(16, 0, 0), cabeza=(-4, 0, 0), furia=.5, fuelle=.7, **{**APRIETA}, **DOS0((-.620, .860, .300), (-.30, .30, .90), (0, -.9, .3), d=(0, -.4, .9))); g = QI(cadera=(0, -.010, 0), giro=(-6, 0, 0), torso=(-14, 0, 0), cabeza=(-34, 0, 0), pieD=PZ(.150, .100, 28), pieI=PZ(-.150, -.060, -34), furia=1.0, llama=1.0, fuelle=1.65, rojo=(1.4, .3), **{**RUGE, 'boca': 27, 'gola': .9}, **HI0((-.560, 1.830, .060), (-.14, .98, .06), (-.2, 0, .98), d=(.10, .80, .55), polo=(1.0, .7, -.1)), **HD0((.780, .876, .250), (.10, -1, .06), (.62, 0, .80), d=(-.55, -.05, .85), polo=(1.0, -.3, -.6))); s = QI(cabeza=(8, 0, 0), furia=.3, **{**SERIO, 'cenoD': 8, 'cenoI': 8, 'sonrie': (.2, .1)})
    q = lambda t: tramo(t, .52, 1.50, .06, .14); return claves([(0, P0()), (.300, a), (.500, g), (1.480, g), (1.900, s), (2.250, con(s, cabeza=(2, 0, 0))), (T_VIC, P0())], suma=lambda p, t: mas(p, boca=2.5*q(t)*math.sin(TAU*t*8), cabeza=(0, 0, 1.2*q(t)*math.sin(TAU*t*13)), manoI=mm(0, .020*q(t)*math.sin(TAU*t*3), 0)))
def fx_victoria(t, W, pos): return junta(*(chispitas(t, .52 + .22*i, fijo(f'vi{i}', t, .525 + .22*i, filoI(W, pos)), (math.sin(i*2.2), 1.2, math.cos(i*2.2)), 6, 2.2, .6, 6*i, 1.0, 1, i + 30) for i in range(4)), onda(t, .500, V(0, .05, 0), 0, 1.6, .5), bufido(t, 1.98, en_cab(W, pos, 0, -.10, .54), W['Cabeza'] @ Z_, 0, 2))
RASTROS = dict(                                                 # (desde, hasta, mano[, cuál, ancho, largo]): por dónde deja fuego cada filo
    Ataque1=((.085, .185, 'I', 0), (.420, .545, 'D', 1)), Ataque2=((.082, .200, 'I', 0), (.082, .200, 'D', 1)), Ataque3=((.405, .520, 'I', 0), (.405, .520, 'D', 1)),
    Doble_hachazo=((.130, .245, 'I', 0, .55, 1.7), (.315, .430, 'D', 1, .60, 1.9)), Torbellino=((.110, .800, 'I', 0, .56, 2.6), (.110, .800, 'D', 1, .56, 2.6)), De_lado=((.130, .315, 'I', 0, .52, 2.0), (.130, .315, 'D', 1, .52, 2.0)),
    Voladora=((.130, .200, 'I', 0),), Ejecutar=((.385, .470, 'I', 0, .62, 2.0), (.385, .470, 'D', 1, .62, 2.0)), Salto_furioso=((.340, .470, 'I', 0, .62, 2.0), (.340, .470, 'D', 1, .62, 2.0)))
RASTROS2 = dict(Ataque2=((.415, .540, 'I', 0), (.415, .540, 'D', 1)), Ataque3=((.085, .200, 'I', 0), (.085, .200, 'D', 1)))      # y el segundo golpe del mismo clip
def clips():
    L = _clips()
    for k, (n, T, f, fx, fps, u) in enumerate(L):
        q = RASTROS.get(n, ()) + RASTROS2.get(n, ())
        if q: L[k] = (n, T, f, con_tajos(n, f, fx, *q), fps, u)
    return L
def _clips():
    GG, KK, II = ('G', 'G'), ('K', 'K'), ('I', 'I')
    return [('Ataque1', TG, _ataque1(), fx_ataque1, 60, GG), ('Ataque2', TG, _ataque2(), fx_ataque2, 60, GG), ('Ataque3', TG, _ataque3(), fx_ataque3, 60, GG), ('Zarpazo1', TG, _zarpazo1(), fx_zarpazo1, 60, KK), ('Zarpazo2', TG, _zarpazo2(), fx_zarpazo2, 60, KK),
            ('Doble_hachazo', T_DOB, _doble(), fx_doble, 60, GG), ('Torbellino', T_TOR, _torbellino(), fx_torbellino, 60, GG), ('De_lado', T_LAD, _de_lado(), fx_de_lado, 60, GG), ('Voladora', T_VOL, _voladora(), fx_voladora, 60, GG), ('Ejecutar', T_EJE, _ejecutar(), fx_ejecutar, 60, GG),
            ('Rabia', T_RAB, _rabia(), fx_rabia, 60, GG), ('Salto_furioso', T_SFU, _salto_furioso(), fx_salto_furioso, 60, GG), ('Cabezazo', T_CAB, _cabezazo(), fx_cabezazo, 60, GG), ('Pisoton', T_PIS, _pisoton(), fx_pisoton, 60, GG), ('Frenesi', T_FRE, _frenesi(), fx_frenesi, 60, GG),
            ('Grunido', T_GRU, _grunido(), fx_grunido, 60, GG), ('Segundo_aire', T_SEG, _segundo_aire(), fx_segundo_aire, 60, GG), ('Reto', T_RET, _reto(), fx_reto, 60, GG), ('Hierro', T_HIE, _hierro(), fx_hierro, 60, GG), ('Imparable', T_IMB, _imparable(), fx_imparable, 60, GG),
            ('Impacto', .44, impacto(GU, G0), None, 60, GG), ('Impacto_fuerte', .86, _impacto_fuerte(), fx_impacto_fuerte, 60, GG), ('Aturdido_loop', T_ATU, p_aturdido, fx_aturdido, 30, '-'), ('Cae', T_CAE, _cae(), fx_cae, 60, ('G', '-')), ('Caido_loop', T_CAI, p_caido, None, 30, '-'), ('Levanta', T_LEV, _levanta(), fx_levanta, 60, ('-', 'I')), ('Herido_loop', T_HER, p_herido, None, 30, '-'), ('Victoria', T_VIC, _victoria(), fx_victoria, 60, II)]
