"""La Golden Retriever hembra de Guardiana: el girasol de escudo en el brazo izquierdo y un tutor de huerta de lanza. Armadura de greda, como un macetero.

Aquí va lo que cambia con esas armas (los clips con «_g»: el juego los pone en lugar de los de siempre) y las habilidades de Guardián, que son las de todos los guardianes.
Los golpes de lanza y de escudo entran a los 0,20 s (golpe_arma.gd); el golpe normal, a los 0,32; Cubrir llega a los 0,30. Todos salen de Guardia_g y vuelven a Guardia_g.

Cómo pelea: detrás de la flor. Apoya el tutor en los pétalos, como quien apunta por encima de un muro, y todo lo suyo es redondo: el molino, la ronda, el palo de mayo y el aro que
rueda. El macho se para adelante; ella planta algo y se queda ahí. Lo que ella planta no se mueve.
"""
from golden_retriever_hembra_clips import *
import golden_retriever_hembra_clips as C
import golden_retriever_hembra_pelea as PE
from golden_retriever_hembra_pelea import TG, FUERZA, TIERNA, RISA_, OYE, _salta, tierra, petalos, hojas, florece, ondas, ronda, al_suelo
T_LARGO = 1.36                                                                                                          # del puño a la punta de la lanza; hacia atrás, .94
def petalos_g(t, t0, c, n=8, r=1.0, dura=.80, base=0, sem=15, sube=.5): return _salta('PetG', 10, t, t0, c, n, r, dura, base, sem, sube, 1.9)      # pétalos del girasol

# ------------------------------------------------------------------------------ los reposos con lanza y girasol
G_ES = dict(c=(.300, .725, .620), N=(.10, .10, .98), U=(-.03, 1, -.10)); G_LA = dict(Q=(-.380, 1.050, .040), eje=(.44, .13, .89), filo=(0, 1, 0), d=(.10, -.62, .62), polo=(1.0, -.15, -.75))
def GS(**k):
    """En guardia: casi arrodillada detrás de la flor, con el tutor apoyado en los pétalos. Se le ven los ojos y nada más."""
    return con(GU(), **{**dict(cadera=(-.010, -.150, -.050), giro=(7, -20, 0), torso=(11, -6, 0), cabeza=(-3, 6, -4), pieD=pie(.045, 0, .200, 0, 14), pieI=pie(-.100, 0, -.210, 8, -44), abeja=(0, .30, 1.60, .60, 0, .2, 1)), **escudo(**G_ES), **espada(**G_LA), **k})
def p_guardia_g(t):
    """Respira, y la flor respira con ella. El tutor va y viene sobre los pétalos, midiendo."""
    T = T_GUA; a = TAU*t/T; b = .5 - .5*math.cos(a); w = math.sin(a); p = GS(); mas(p, cadera=(.012*w, -.018*b, .006*w), giro=(0, 1.4*w, .6*w), torso=(1.5*b, 0, .7*w), cabeza=(-1.3*b, -1.5*w, 1.2*w), respira=1.3*b, gola=.05*b, parpadoD=.75*campana(t, 1.10, .08), parpadoI=.75*campana(t, 1.10, .08), manoD=mm(.005*w, .010*b, .004*w), manoI=(.004*w, .012*b, .022*w, .02*w, .015*b, 0, *[0]*11), ala=(.5 + .2*w, .1)); return mece(p, t, T, .8)
def G0_(): return p_guardia_g(0.0)
def LLEVA(dy=0.0, dz=0.0):
    """Al andar: el tutor al hombro, como un azadón después de la huerta, y la flor colgando del brazo, mirando para afuera."""
    return {**escudo((.690, .790 + dy, .110 + dz), (.95, .10, .28), (-.10, 1, .03), polo=(.45, -.2, -1.0)), **espada((-.500, .985 + dy, .330 + dz), (-.24, .60, -.76), (.3, 1, .5), d=(-.05, .62, .78), polo=(1.0, -.55, -.55), w='T')}
def p_caminar_g(t): p, u, c, h, st = camina(t, **LLEVA()); mas(p, manoD=mm(.004*st, .010*h, .026*c), manoI=(.008*st, .012*h, -.014*c, 0, .02*c, 0, *[0]*11)); return p
def p_correr_g(t):
    """Corre con la flor por delante del hombro, contra el viento, y el tutor atrás, arrastrando el aire."""
    p, u, c, h, st = corre(t, abeja=(0, .30, 1.60, .60, 0, 1, 1)); m_ = {**escudo((.640 + .012*st, .860 + .028*h, .330 + .040*c), (.72, .10, .69), (-.12, 1, .06), polo=(.55, -.1, -1.0)), **espada((-.560, .850 + .030*h, -.050 - .070*c), (-.14, -.12 + .08*math.sin(TAU*u - .3), -.98), (0, 1, 0), d=(.05, -.95, .10), polo=(1.0, -.25, -.80))}
    for a, x in m_.items(): p[a][:] = x
    p['abeja'][:] = (0, .30, 1.60, .60, 0, 1, 1); return p
def AI_G(**k):
    """En el aire, la flor de paracaídas."""
    return aire_(**{**escudo((.560, 1.340, .240), (.42, .72, .46), (-.30, .60, -.70), d=(-.55, .70, .40), polo=(1.0, -.1, -.4)), **espada((-.600, 1.080, .160), (-.34, .88, .32), (.4, 0, .9), polo=(1.0, -.3, -.5)), 'abeja': (0, .30, 1.60, .60, 0, 1, 1), **k})
def p_salto_g(): return salta(AI_G)
def p_aire_g(t): p = flota(AI_G, t); p['abeja'][:] = (0, .30, 1.60, .60, 0, 1, 1); return p
PT_D = dict(d=(-.80, -.10, .55), polo=(1.0, -.2, -.5))
def p_aterriza_g():
    """Cae y planta las dos cosas: el tutor a un lado y la flor al otro."""
    g = QUI(**{**HONDO, **dict(cadera=(.010, -.250, -.040), manoD=palma('D', tuple(en_escudo(PTA, -.22, .42, -.10)), (.35, .25, .90), (.4, -.8, .2), .3, 'R'), abeja=(0, .30, 1.60, .60, 0, 0, 1))}); g['manoI'][:] = EN_BASTON(.02); m1 = con(AI_G(), cadera=(0, -.03, 0), giro=(9, 0, 0), falda=.6, **escudo((.800, .760, .200), (.55, .12, .83), (-.06, 1, -.10)), **espada((-.620, 1.000, .320), (-.10, .98, .10), (.35, 0, 1), polo=(1.0, -.3, -.5))); return cae_(AI_G, g, m1, lambda **k: QUI(P0(), **k) if k else P0())
def MO_G(**k): return monta_(**{**escudo((.720, .800, .280), (.93, .06, .36), (-.05, 1, .05), d=(.30, -.55, .75), polo=(.45, -.2, -1.0), w='T'), **espada((-.560, .900, .360), (-.02, .98, -.14), (.6, 0, .8), w='T', polo=(1.0, -.6, -.5)), **k})
def p_monta_g(t): return trota(MO_G, t)
def p_monta_corre_g(t): p = galopa(MO_G, t); p['abeja'][:] = (0, .30, 1.60, .60, 0, 1, 1); return p

# ------------------------------------------------------------------------------ la seguidilla
LADO = dict(c=(.640, .800, .260), N=(.88, .04, .48), U=(-.06, 1, -.02), polo=(.45, -.20, -1.0))                          # la flor a un costado
def _ataque1():
    """El taco: desliza el tutor por encima de los pétalos y pica derecho, sin salir de atrás de la flor."""
    a = GS(cadera=(-.030, -.165, -.100), giro=(5, -34, 0), torso=(8, -14, 2), cabeza=(-1, 28, -4), pieI=pie(-.105, 0, -.235, 0, -50), **escudo((.300, .740, .560), (.06, .08, .99), (-.03, 1, -.08)), **espada((-.480, 1.090, -.260), (.42, .07, .90), (0, 1, 0), d=(.1, -.45, .85), polo=(1.0, .05, -.7)), interes=(.6, .6))
    g = GS(cadera=(.020, -.150, .080), giro=(8, 8, 0), torso=(9, 14, -3), cabeza=(-7, -12, 2), pieD=pie(.045, 0, .330, 0, 10), pieI=pie(-.100, 0, -.205, 44, -34), **escudo((.350, .650, .690), (.16, .10, .98), (-.03, 1, -.10)), **espada((-.130, 1.070, .560), (.10, -.01, .99), (0, 1, 0), d=(.15, -.25, .95), polo=(1.0, -.15, -.5)), **{**FUERZA, 'grune': (.8, .8)}, boca=17); g2 = con(g, cadera=(.018, -.165, .065), boca=5, grune=(.3, .3)); r = GS(cadera=(-.010, -.160, -.020), **espada((-.330, 1.080, .180), (.36, .10, .92), (0, 1, 0), d=(.10, -.55, .70), polo=(1.0, -.15, -.7)))
    return claves([(0, G0_()), (.175, a), (.325, g), (.420, g2), (.620, r), (TG, G0_())])
def _ataque2():
    """El molino: el tutor da la vuelta completa a su lado, como aspa, y baja de arriba."""
    ES = lambda k: escudo(tuple(mz(V(*G_ES['c']), V(.560, .790, .420), k)), tuple(mz(V(*G_ES['N']), V(.70, .06, .71), k)), (-.05, 1, -.05), d=None)
    a = GS(cadera=(-.030, -.150, -.060), giro=(3, -36, 0), torso=(5, -14, 3), cabeza=(0, 32, -4), pieI=pie(-.105, 0, -.225, 0, -50), **ES(.35), **espada((-.560, .900, .160), (-.10, -.62, .78), (0, 1, .5), d=(.05, -.80, .55), polo=(1.0, -.1, -.7)), interes=(.6, .6)); b = con(a, torso=(-2, -18, 5), **ES(.6), **espada((-.620, .960, .000), (-.26, -.30, -.92), (0, 1, -.3), d=(-.10, -.60, .60), polo=(1.0, 0, -.7))); c = GS(cadera=(-.010, -.110, .000), giro=(3, -24, 0), torso=(-3, -8, 4), cabeza=(0, 22, -2), pieD=pie(.045, .020, .260, 0, 10), pieI=pie(-.100, 0, -.210, 20, -42), **ES(.9), **espada((-.500, 1.420, .120), (-.18, .90, -.40), (.1, .4, .9), d=(.05, .55, .75), polo=(1.0, .10, -.5)), **{**FUERZA, 'boca': 8})
    g = GS(cadera=(.026, -.195, .085), giro=(12, 8, 0), torso=(16, 12, -3), cabeza=(-8, -10, 2), pieD=pie(.045, 0, .330, 0, 12), pieI=pie(-.100, 0, -.200, 46, -34), **ES(1), **espada((-.200, .960, .600), (.05, -.10, 1), (0, 1, 0), d=(.25, -.20, .92), polo=(1.0, -.15, -.5)), **{**FUERZA, 'grune': (.8, .8)}, boca=18); h = con(g, cadera=(.026, -.215, .090), torso=(23, 13, -3), **espada((-.190, .860, .590), (.06, -.36, .93), (0, 1, .3), d=(.25, -.35, .88), polo=(1.0, -.2, -.5)), boca=8)
    return claves([(0, G0_()), (.075, a), (.140, b), (.225, c), (.325, g), (.385, h), (.500, con(h, grune=(.2, .2), torso=(20, 12, -3))), (.670, GS(cadera=(-.010, -.160, -.020), **escudo((.360, .740, .580), (.20, .09, .97), (-.03, 1, -.09)), **espada((-.360, 1.000, .180), (.34, .10, .93), (0, 1, 0), d=(.10, -.55, .70), polo=(1.0, -.15, -.7)))), (TG, G0_())])
def fx_ataque2(t, W, pos): c = fijo('g2', t, .350, al_suelo(en_hoja(W, pos, 1.30))); return junta(tierra(t, .345, c, 6, .55, .40), petalos_g(t, .335, c, 5, .6, .40, sube=.8))
def _ataque3():
    """La garrocha: planta el tutor, se cuelga de él y patea con las dos patas a la vez. ¡Upa!"""
    a = GS(cadera=(-.020, -.220, -.030), giro=(9, -14, 0), torso=(13, -8, 0), cabeza=(-6, 14, -2), pieD=pie(.030, 0, .130, 0, 10), pieI=pie(-.060, 0, -.120, 14, -24), **escudo((.560, .800, .360), (.74, .06, .67), (-.05, 1, -.04)), **espada((-.400, 1.020, .470), (-.02, 1, -.12), (.3, 0, 1), polo=(1.0, -.3, -.5)), interes=(.6, .6))
    g = GS(raiz=(0, .330, .060), cadera=(-.050, -.030, .020), giro=(-44, -6, 0), torso=(8, -4, 0), cabeza=(26, 8, 0), pieD=pie(-.020, .150, .400, 0, 6, -42, 0, 1), pieI=pie(.020, .110, .360, 0, -6, -38, 0, 1), **escudo((.640, .860, .060), (.95, .20, .26), (-.20, 1, .02), polo=(.6, -.1, -1.0)), **{**espada((-.470, .880, .260), (-.04, .98, -.18), (.3, 0, 1), polo=(1.0, -.2, -.6)), 'desliza': -.24}, falda=.35, colaF=(.3, 0, 0, .3, 0), **{**RISA_, 'boca': 22}, orejaD=(0, -40, 0), orejaI=(0, -40, 0), gola=.2)
    m_ = con(a, raiz=(0, .150, .020), cadera=(-.030, -.120, -.020), giro=(-14, -10, 0), torso=(12, -6, 0), cabeza=(8, 10, 0), pieD=pie(.000, .220, .330, 0, 8, -10, 0, 1), pieI=pie(-.020, .160, .250, 0, -10, 0, 0, 1), **{**espada((-.440, .960, .400), (-.02, 1, -.14), (.3, 0, 1), polo=(1.0, -.3, -.5)), 'desliza': -.14})
    l = GS(cadera=(0, -.250, .020), giro=(15, -8, 0), torso=(17, -4, 0), cabeza=(-6, 6, 0), pieD=pie(.045, 0, .170, 0, 14), pieI=pie(-.070, 0, -.100, 10, -30), **escudo((.460, .760, .500), (.40, .08, .91), (-.03, 1, -.08)), **espada((-.480, .980, .300), (-.05, .98, .10), (.3, 0, 1), polo=(1.0, -.3, -.6)), falda=.4, boca=8, sonrie=(1, 1))
    return claves([(0, G0_()), (.130, a), (.225, m_), (.325, g), (.400, con(g, raiz=(0, .310, .070))), (.560, l), (TG, G0_())])
def fx_ataque3(t, W, pos): c = V(0, .85, 1.05); return junta(petalos_g(t, .325, c, 8, .8, .42, sube=.5), polvo(t, .555, V(0, .05, .10), 4, .6, .20, base=0, abre=.45), ondas(t, .320, c, 1, I3, .5, 3.6, .30))

# ------------------------------------------------------------------------------ lanza
T_EST = .85
def _estocada():
    """La paloma: se tira entera hacia adelante en una sola pata, estirada desde la punta del tutor hasta la punta de la cola."""
    a = GS(cadera=(-.030, -.190, -.120), giro=(6, -36, 0), torso=(10, -16, 3), cabeza=(-2, 34, -4), pieI=pie(-.105, 0, -.250, 0, -50), **espada((-.480, 1.060, -.290), (.30, .04, .95), (0, 1, 0), d=(.1, -.45, .85), polo=(1.0, .05, -.7)), **FUERZA)
    g = GS(raiz=(0, 0, .120), cadera=(.050, -.120, .300), giro=(48, 6, -4), torso=(6, 12, 0), cabeza=(-38, -10, 0), pieD=pie(-.060, 0, .330, 0, 4), pieI=pie(.020, .330, -.470, 0, -10, 52, 0, 1), **escudo((.660, .860, .420), (.90, .16, .38), (-.18, 1, .10), polo=(.5, -.1, -1.0)), **espada((-.130, 1.080, .960), (.04, .02, 1), (0, 1, 0), d=(.15, .0, .99), polo=(1.0, .05, -.4)), **{**FUERZA, 'grune': (1, 1)}, boca=24, gola=.2, falda=.25, colaF=(0, 0, 0, .7, 0), orejaD=(0, -20, 0), orejaI=(0, -20, 0))
    return claves([(0, G0_()), (.095, a), (.200, g), (.330, con(g, boca=8, cadera=(.050, -.130, .290))), (.560, GS(cadera=(0, -.190, .040), torso=(14, 0, 0), pieI=pie(-.090, .060, -.200, 20, -40))), (T_EST, G0_())])
def fx_estocada(t, W, pos): c = fijo('es', t, .205, en_hoja(W, pos, 1.36)); return junta(petalos_g(t, .200, c, 7, .6, .50, sube=.4), ondas(t, .195, c, 1, I3, .3, 3.0, .28))
T_BAR = 1.00
def _barrido():
    """La siega: agachada, el tutor da la vuelta entera a la altura de los tobillos. Todos para atrás."""
    ES = escudo((.500, .900, .420), (.55, .60, .58), (-.30, .75, -.55), polo=(1.0, -.1, -.4)); L_ = lambda x, z: espada((-.420, .620, .400), (x, -.16, z), (0, 1, 0), d=(.10, -.70, .60), polo=(1.0, -.1, -.6)); B = dict(cadera=(0, -.330, -.020), giro=(14, 0, 0), torso=(20, 0, 0), cabeza=(-14, 0, 0), pieD=pie(.080, 0, .150, 10, 24), pieI=pie(-.120, 0, -.130, 24, -34))
    a = GS(**{**B, 'cadera': (-.020, -.260, -.040), 'giro': (10, -30, 0)}, raiz_g=(0, -20, 0), **ES, **L_(-.80, .30), **FUERZA); g = lambda y, **k: GS(**{**B, **k}, raiz_g=(0, y, 0), **ES, **L_(-.55, .82), **{**FUERZA, 'grune': (.8, .8)}, boca=16, falda=.20, colaF=(.2, 0, 0, .3, 0)); f = GS(raiz_g=(0, 360, 0), cadera=(0, -.200, -.010), torso=(14, 0, 0), **ES, **espada((-.420, .780, .340), (-.10, .02, .99), (0, 1, 0), d=(.10, -.65, .60), polo=(1.0, -.1, -.7))); e = G0_(); e['raiz_g'][1] = 360
    return claves([(0, G0_()), (.075, a), (.200, g(110, pieI=pie(-.110, .050, -.060, 20, -20))), (.300, g(235, pieD=pie(.080, .050, .080, 10, 20))), (.410, g(350)), (.520, con(g(360), grune=(.2, .2), boca=6)), (.720, f), (T_BAR, e)])
def fx_barrido(t, W, pos): return junta(ondas(t, .150, V(0, .10, 0), 2, rx(math.pi/2), 1.5, 9.0, .45, .12), petalos_g(t, .170, V(0, .15, 0), 10, 1.4, .60, sube=.25), hojas(t, .190, V(0, .12, 0), 6, 1.3, .55, sube=.3))
T_LAN, T_REC = 1.45, 1.06
def _lanzar():
    """La tira con todo el cuerpo, saltando. Después silba, y el abejorro se la trae de vuelta: pesa cien veces más que él."""
    a = GS(raiz=(0, .010, 0), cadera=(-.050, -.170, -.100), giro=(-4, -52, 0), torso=(-8, -18, 7), cabeza=(6, 52, -6), pieD=pie(.045, .080, .260, 0, 4, 6), pieI=pie(-.105, 0, -.240, 0, -58), **escudo((.420, 1.000, .620), (.16, .14, .98), (.02, 1, -.14), d=(-.55, .10, .82)), **espada((-.520, 1.420, -.320), (.10, .16, .98), (0, 1, 0), d=(.1, .6, .6), polo=(1.0, .25, -.6)), **FUERZA)
    g = GS(raiz=(0, .200, .120), cadera=(.030, .020, .080), giro=(8, 22, 0), torso=(16, 20, -4), cabeza=(-2, -30, 0), pieD=pie(-.020, .200, .190, 0, 8, 10, 0, 1), pieI=pie(.000, .330, -.330, 0, -12, 70, 0, 1), **escudo((.680, .860, -.060), (.96, .06, .26), (-.06, 1, .02), polo=(.5, -.2, -1.0)), **espada((-.160, 1.300, .660), (.04, .04, 1), (0, 1, 0), d=(.1, .3, .95), polo=(1.0, .1, -.4)), **{**FUERZA, 'grune': (.9, .9)}, boca=26, gola=.3, falda=.5, orejaD=(0, -30, 0), orejaI=(0, -30, 0))
    v = con(g, tamE=.002, manoI=palma('I', (.040, .960, .640), (.45, -.55, .70), (0, -.7, -.6), .1, 'R', polo=(1.0, -.3, -.4))); l = GS(tamE=.002, raiz=(0, 0, .100), cadera=(.010, -.250, .030), giro=(16, 8, 0), torso=(18, 8, 0), cabeza=(-10, -10, 0), pieD=pie(.045, 0, .240, 0, 12), pieI=pie(-.080, 0, -.160, 24, -34), **escudo((.620, .780, .300), (.80, .05, .60), (-.06, 1, -.02), polo=(.45, -.2, -1.0)), manoI=palma('I', (-.260, .640, .420), (.2, -.70, .60), (0, -.6, -.8), .1, 'R'), falda=.3)
    LA = lambda y, z, k=1.0: (k, -.500, y, z, -.05, .98, .15, .3, 0, 1); s = GS(tamE=.002, cadera=(.030, -.080, -.010), giro=(1, -18, 4), torso=(-2, -4, -5), cabeza=(-6, 12, 8), **escudo((.560, .760, .420), (.60, .06, .80), (-.05, 1, -.04)), manoI=palma('I', (-.110, 1.300, .720), (.55, .80, .10), (.1, .1, -1), .62, 'C', polo=(1.0, -.6, -.2)), punta=0, boca=2, sonrie=(-.6, -.6), cenoD=-4, cenoI=-4, cejaD=.10, cejaI=.10, interes=(.8, .8), rubor=.5, espL=LA(2.05, .30)); w_ = con(s, manoI=palma('I', (-.500, 1.420, .400), (-.05, .98, .15), (.3, 0, 1), .10, 'T', polo=(1.0, -.3, -.5)), cabeza=(-16, -10, 0), sonrie=(1, 1), boca=9); w1 = con(w_, tamE=.05); ag = GS(cadera=(.010, -.150, -.020), giro=(4, -16, 0), torso=(6, -2, -3), cabeza=(-4, -4, 6), **espada((-.500, 1.080, .400), (-.05, .98, .15), (.3, 0, 1), polo=(1.0, -.3, -.5)), **escudo((.480, .750, .480), (.40, .07, .91), (-.05, 1, -.05)), **{**TIERNA, 'boca': 12})
    def suma(p, t):
        if .60 < t < T_REC + .10: y = curva([(.60, 2.35), (.78, 2.12), (T_REC, 1.42)], t); p['espL'][2] = y - .30; k = tramo(t, .28, T_REC + .22, .10, .14); vuela(p, max(float(p['abeja'][0]), k), (-.50 + .02*math.sin(31*t), y + .02*math.sin(23*t) + .16, .30 + .02), 0, 1, 1)
    r_ = lambda t: None
    return claves([(0, G0_()), (.115, a), (.200, g), (.212, v), (.330, l), (.480, l), (.640, s), (.780, s), (.790, w1), (.800, con(w_, tamE=1.0, espL=LA(2.05, .30))), (T_REC - .02, con(w_, tamE=1.0, espL=LA(1.12, .40))), (T_REC, con(ag, espL=LA(1.08, .40), torso=(9, -2, -4))), (T_REC + .02, con(ag, espL=(0, *LA(1.08, .40)[1:]))), (1.22, con(ag, cabeza=(-8, -8, 8))), (T_LAN, G0_())], suma=suma)
def fx_lanzar(t, W, pos): return junta(petalos_g(t, .205, V(-.15, 1.35, .95), 6, .6, .55, sube=.4), polvo(t, .325, V(0, .05, .15), 4, .6, .40, base=0, abre=.45), {f'Nota{i}': (en_cab(W, pos, -.10 - .30*u, -.05 + .40*u, .60), rz(.3*math.sin(7*u + i)), 1.2*nace(u, .2, .4)) for i in range(2) for u in ((t - .62 - .09*i)/.40,) if 0 < u < 1})

# ------------------------------------------------------------------------------ girasol
T_EMB = .85
def _embate():
    """El caderazo: se pone de costado, la flor pegada a la cadera, y pega con todo lo que tiene atrás, que no es poco."""
    a = GS(cadera=(-.090, -.200, -.120), giro=(4, -52, -8), torso=(8, -10, 10), cabeza=(0, 58, -4), pieD=pie(.020, .050, .120, 0, -20), pieI=pie(-.100, 0, -.240, 0, -62), **escudo((.420, .760, .480), (.30, .08, .95), (.02, 1, -.08), d=(-.60, -.10, .80)), **espada((-.560, .980, -.180), (-.30, .82, -.48), (.6, 0, .7), polo=(1.0, -.1, -.6)), **FUERZA)
    g = GS(raiz=(0, .020, .060), cadera=(.020, -.170, .330), giro=(-2, -84, 14), torso=(-2, -6, -20), cabeza=(-4, 86, 6), pieD=pie(.060, 0, .480, 0, -40), pieI=pie(-.060, 0, -.150, 34, -76), **escudo((.160, .860, .840), (.02, .06, 1), (.10, 1, -.05), d=(-.25, .55, .80), polo=(1.0, .10, -.2)), **espada((-.560, 1.160, -.120), (-.55, .70, -.46), (.6, 0, .7), polo=(1.0, .1, -.6)), **{**FUERZA, 'grune': (1, 1)}, boca=26, gola=.3, falda=.25, orejaD=(0, 16, 0), orejaI=(0, 16, 0), cola=(4, 62, 20)); h = con(g, cadera=(.020, -.180, .290), boca=9, sonrie=(.8, .8), grune=(0, 0))
    return claves([(0, G0_()), (.105, a), (.200, g), (.340, h), (.590, GS(cadera=(0, -.165, .010), giro=(6, -30, 0), cabeza=(-3, 18, -4))), (T_EMB, G0_())])
def fx_embate(t, W, pos): c = V(.10, .85, 1.10); return junta(petalos_g(t, .200, c, 10, 1.1, .55, sube=.5), polvo(t, .20, V(.05, .05, .50), 4, .7, .42, base=0, abre=.5), ondas(t, .195, c, 1, I3, .6, 5.0, .32))
M_PTA = plantada((.050, .470, .800), (0, .04, 1), (0, 1, -.04))
def EN_FLOR(dz=0.0, a=.62, y=.16, h=.0):
    """Las dos palmas apoyadas en el revés de la flor plantada."""
    o = {}
    for l, sg in (('D', 1), ('I', -1)): o['mano' + l] = palma(l, tuple(en_escudo(M_PTA, sg*.20, y + h, -.10 + dz)), (0, a, .55), (0, -.45, .90), .05, 'R', polo=(1.0, -.5, -.3))
    return o
T_MUR = 1.70
def _muro():
    """Entierra el tallo y empuja con las dos manos. Tac, tac, que peguen. Se asoman dos orejas; después, por un lado, ella, con la lengua afuera."""
    B = dict(pta=M_PTA, espL=(1, -.660, .900, -.020, -.03, 1, .02, .3, 0, 1)); D0_ = escudo(M_PTA[1:4], M_PTA[4:7], M_PTA[7:10], **PT_D); pr = GS(cadera=(0, -.200, .010), giro=(12, 0, 0), torso=(14, 0, 0), **D0_, **espada((-.600, .960, .100), (-.03, 1, .02), (.3, 0, 1), polo=(1.0, -.3, -.6)), **FUERZA)
    m1 = GS(cadera=(.010, -.340, -.060), giro=(20, 0, 0), torso=(18, 0, 0), cabeza=(-12, 0, 0), pieD=pie(.060, 0, .060, 0, 18), pieI=pie(-.080, 0, -.300, 34, -26), **B, **{**FUERZA, 'interes': (1, 1)}); m1 = con(m1, **EN_FLOR()); as_ = con(m1, cadera=(-.150, -.300, -.050), giro=(12, 0, 10), torso=(8, 0, 18), cabeza=(0, 10, 16), pieI=pie(-.200, 0, -.120, 10, -36), punta=1, sonrie=(1, 1), parpB=(.6, .6), parpadoD=1.0, parpadoI=.05, cejaD=.02, cejaI=.12, cenoD=0, cenoI=-6, grune=(0, 0), manoI=palma('I', (-.500, .840, .360), (.10, .95, .25), (0, -.2, .95), .10, 'T', polo=(1.0, -.6, -.4)))
    def suma(p, t):
        for c_ in (.42, .62): k = campana(t, c_, .07); mas(p, cadera=(0, 0, -.034*k), torso=(3*k, 0, 0), cabeza=(-3*k, 0, 0)); p['pta'][6] += 0; p['pta'][5] += .10*k
        k = tramo(t, 1.02, 1.34, .06, .08); p['manoI'][0] += .05*k*math.sin(TAU*t*4.2)
    return claves([(0, G0_()), (.100, con(pr, cadera=(0, -.090, 0), torso=(4, 0, 0), **escudo((.080, .640, .760), (.02, .06, 1), (0, 1, -.06), **PT_D))), (.180, pr), (.195, con(pr, pta=M_PTA)), (.300, m1), (.800, m1), (1.000, as_), (1.340, as_), (1.500, con(pr, pta=M_PTA)), (1.515, con(pr, pta=(0, *M_PTA[1:]))), (T_MUR, G0_())], suma=suma)
def fx_muro(t, W, pos): c = V(.05, .03, .82); return junta(tierra(t, .185, c, 8, .7, .50), polvo(t, .185, c, 4, .8, .42, abre=.5), florece(t, .235, c + V(0, 0, -.02), 5, .52, 1.15, fase=.3), {f'Destello{i}': (V(.05 + .30*(i - .5), .62 - .2*i, .93), rz(i), 1.6*nace(u, .2, .5)) for i, t0 in enumerate((.42, .62)) for u in ((t - t0)/.22,) if 0 < u < 1})
T_CUB = 1.35
def _cubrir():
    """Llega resbalando de rodillas y le abre la flor encima al amigo, como sombrilla. «Aquí abajo no te pasa nada.»"""
    a = GS(raiz=(0, .050, 0), cadera=(0, -.150, .060), giro=(18, -10, 0), torso=(8, 0, 0), pieD=pie(.045, .100, .260, 0, 10, -8, 0, .5), pieI=pie(-.080, .080, -.260, 0, -16, 40, 0, .5), **escudo((.440, .980, .560), (.30, .40, .86), (-.10, .90, -.42)), **FUERZA, falda=.2)
    g = GS(cadera=(.010, -.400, -.020), giro=(-4, -12, 0), torso=(-6, -4, 0), cabeza=(-10, 10, 4), pieD=pie(.040, 0, .250, 0, 14), pieI=pie(-.070, .030, -.330, 80, -10), **escudo((.330, 1.300, .460), (.04, .93, .36), (-.02, .36, -.93), d=(-.70, .30, .60), polo=(1.0, -.35, .1)), **espada((-.560, .640, .100), (-.40, .60, -.68), (.3, 0, 1), polo=(1.0, 0, -.7)), **FUERZA, boca=16, falda=.4); m_ = con(g, cabeza=(2, 40, 10), **{**TIERNA, 'boca': 11, 'grune': (0, 0)})
    return claves([(0, G0_()), (.080, a), (.200, a), (.300, g), (.480, g), (.700, m_), (1.02, m_), (T_CUB, G0_())])
def fx_cubrir(t, W, pos): c = pos['Escudo'] + V(0, .05, .1); return junta(polvo(t, .230, V(-.05, .05, .20), 5, .8, .45, abre=.5), petalos_g(t, .300, c, 9, .8, .90, sube=.35), ondas(t, .295, c, 1, rx(-.9), .6, 4.2, .40))
F_PTA = plantada((.060, .470, .820), (0, .06, 1), (0, 1, -.06))
T_FOR = 1.75
def _fortin():
    """Planta el girasol, le aprieta la tierra con las dos patas y se para a mostrarlo: ¡ta-rán! De aquí no se mueve nadie."""
    a = GS(cadera=(0, -.020, -.010), giro=(-3, 0, 0), torso=(-10, 0, 0), cabeza=(-6, 0, 0), pieD=pie(.050, .050, .120, 0, 18, 12), pieI=pie(-.060, 0, -.100, 16, -28), **escudo((.200, 1.120, .660), (.04, .10, 1), (0, 1, -.10), d=(-.45, .50, .72), polo=(1.0, .0, -.4)), **espada((-.560, 1.040, .180), (-.14, .98, .10), (.3, 0, 1), polo=(1.0, -.1, -.6)), **FUERZA, boca=12); g = GS(cadera=(0, -.270, .030), giro=(17, 0, 0), torso=(20, 0, 0), cabeza=(-8, 0, 0), pieD=pie(.070, 0, .120, 0, 20), pieI=pie(-.080, 0, -.110, 8, -30), **escudo(F_PTA[1:4], F_PTA[4:7], F_PTA[7:10], **PT_D), pta=F_PTA, **espada((-.600, .900, .180), (-.04, 1, .02), (.3, 0, 1), polo=(1.0, -.3, -.6)), **{**FUERZA, 'grune': (.6, .6)}, boca=20)
    B = dict(pta=F_PTA, espL=(1, -.600, .900, .180, -.04, 1, .02, .3, 0, 1)); pa = GS(cadera=(0, -.330, -.080), giro=(30, 0, 0), torso=(26, 0, 0), cabeza=(-14, 0, 0), pieD=pie(.080, 0, .100, 10, 22), pieI=pie(-.080, 0, -.060, 14, -26), **B, **TIERNA); pa = con(pa, manoD=palma('D', (.400, .210, .640), (-.30, -.30, .90), (0, -1, -.1), .05, 'R', polo=(1.0, .3, -.4)), manoI=palma('I', (-.330, .210, .640), (.30, -.30, .90), (0, -1, -.1), .05, 'R', polo=(1.0, .3, -.4)))
    l = con(P0(), cadera=(.050, -.040, -.050), giro=(0, 0, 5), torso=(-7, 0, -8), cabeza=(-6, 0, 9), pieD=pie(.030, 0, -.040, 0, 14), pieI=pie(-.030, 0, .040, 0, -24), **B, **{**FELIZ, 'boca': 20}, manoD=palma('D', (.700, 1.260, .300), (.80, .45, .35), (-.1, .55, .80), .02, 'T', polo=(1.0, -.5, -.3)), manoI=palma('I', (-.560, 1.060, .420), (-.70, .45, .50), (.1, .55, .80), .02, 'T', polo=(1.0, -.5, -.3)), interes=(.6, .6))
    def suma(p, t): k = tramo(t, .46, .74, .04, .05); w = math.sin(TAU*(t - .46)*7.0); mas(p, manoD=mm(0, .06*k*max(0, w), 0), manoI=mm(0, .06*k*max(0, -w), 0), torso=(1.5*k*abs(w), 0, 0)); menea(p, t, tramo(t, .80, 1.42, .1, .12), 2.6, 22, 2)
    return claves([(0, G0_()), (.100, a), (.185, con(g, pta=(0, *F_PTA[1:]))), (.200, g), (.300, con(g, cadera=(0, -.255, .025), boca=8)), (.450, pa), (.740, pa), (.920, l), (1.320, l), (1.500, g), (1.515, con(g, pta=(0, *F_PTA[1:]))), (T_FOR, G0_())], suma=suma)
def fx_fortin(t, W, pos): c = V(.06, .03, .84); return junta(tierra(t, .190, c, 9, .8, .50), polvo(t, .190, c, 4, .9, .45, abre=.5), florece(t, .400, V(.03, .02, .30), 6, .95, 1.10, fase=.5, cada=.06, e=2.3), petalos_g(t, .820, c + V(0, .5, 0), 8, .9, .80, sube=.6), ondas(t, .190, V(0, .06, .3), 2, rx(math.pi/2), .6, 7.0, .55, .16))
T_BAN = 1.70
PM = V(-.330, 0, .520)                                                                                                  # el palo de mayo, dónde queda clavado
def _bandera():
    """El palo de mayo: clava el tutor y se cuelga de él para dar la vuelta entera. ¡Todos a la ronda!"""
    a = GS(cadera=(0, .000, -.020), giro=(-4, 0, 0), torso=(-12, 0, 0), cabeza=(-8, 0, 0), pieD=pie(.050, .060, .110, 0, 16, 12), pieI=pie(-.060, 0, -.100, 18, -28), **escudo((.620, .840, .260), (.86, .06, .50), (-.06, 1, -.02), polo=(.45, -.2, -1.0)), **espada((PM[0], 1.330, PM[2] - .06), (-.02, 1, .03), (.3, 0, 1), polo=(1.0, 0, -.4)), **FUERZA, boca=12); LZ = (1, PM[0], .960, PM[2], 0, 1, .01, .3, 0, 1); g = GS(cadera=(0, -.220, .010), giro=(11, 0, 0), torso=(14, 0, 0), cabeza=(-4, 0, 0), pieD=pie(.060, 0, .130, 0, 20), pieI=pie(-.070, 0, -.100, 0, -28), **escudo((.620, .790, .240), (.88, .06, .47), (-.06, 1, -.02), polo=(.45, -.2, -1.0)), **espada((PM[0], .960, PM[2]), (0, 1, .01), (.3, 0, 1), polo=(1.0, -.3, -.5)), espL=LZ, mundo=1, **{**FUERZA, 'grune': (.8, .8)}, boca=20)
    A0, A1 = .34, 1.24; r0 = V(0, 0, 0) - PM; ra = math.hypot(r0[0], r0[2]); f0 = math.atan2(r0[0], r0[2])
    def orb(k):
        """La vuelta alrededor del palo, que queda siempre a su derecha: k de 0 a 1. Devuelve el lugar y hacia dónde mira."""
        an = f0 - TAU*k; return PM + V(math.sin(an), 0, math.cos(an))*ra, math.degrees(an) - 90
    y0 = (orb(0)[1] + 180) % 360 - 180
    o = GS(cadera=(.030, -.020, .010), giro=(6, 0, 10), torso=(-2, -10, 6), cabeza=(-6, -18, -6), pieD=pie(0, 0, .040, 0, 6), pieI=pie(0, 0, -.040, 0, -6), espL=LZ, mundo=1, **escudo((.760, .960, .100), (.92, .36, .16), (-.36, .93, .05), polo=(.7, -.1, -1.0)), falda=.55, **{**FELIZ, 'boca': 22}, colaF=(.5, 0, 0, .3, 0)); o['manoI'][:] = puño('I', (-.400, 1.180, .440), (0, 1, 0), (.5, .05, .86), 'R', polo=(1.0, -.5, -.3))
    f = GS(raiz_g=(0, -360, 0), cadera=(.040, -.060, -.010), giro=(1, 0, 4), torso=(-5, 0, -6), cabeza=(-6, 0, 8), espL=LZ, mundo=1, **escudo((.600, .800, .280), (.84, .06, .53), (-.06, 1, -.02), polo=(.45, -.2, -1.0)), **{**FELIZ, 'boca': 16}); f['manoI'][:] = espada((PM[0], .960, PM[2]), (0, 1, .01), (.3, 0, 1), polo=(1.0, -.3, -.5))['manoI']; e = G0_(); e['raiz_g'][1] = -360
    def suma(p, t):
        if A0 - .10 < t < A1 + .14:
            u = min(1, max(0, (t - A0)/(A1 - A0))); s = u*u*(3 - 2*u)*.35 + u*.65; x, y = orb(s); y = y0 - 360*s; k = tramo(t, A0 - .10, A1 + .14, .10, .14); p['raiz'][0], p['raiz'][2] = x[0]*k, x[2]*k; ge = 0.0 if t < (A0 + A1)/2 else -360.0; p['raiz_g'][1] = mz(ge, y, k); h = abs(math.sin(TAU*(t - A0)*2.4)); q = (t - A0)*2.4*TAU
            p['raiz'][1] += .075*h*k; mas(p, pieD=(0, .10*k*max(0, math.sin(q)), .14*k*math.cos(q), 0, 0, 30*k*max(0, math.sin(q)), 0, 0), pieI=(0, .10*k*max(0, -math.sin(q)), -.14*k*math.cos(q), 0, 0, 30*k*max(0, -math.sin(q)), 0, 0))
            w0, R = p['raiz'].copy(), ry(math.radians(p['raiz_g'][1])); c = R.T @ (PM + V(0, 1.18, 0) - w0); p['manoI'][:] = np.asarray(p['manoI'])*(1 - k) + np.asarray(puño('I', tuple(c), (0, 1, 0), tuple(R.T @ uni(PM*V(1, 0, 1) - w0*V(1, 0, 1)) + V(.35, .05, .25)), 'R', polo=(1.0, -.5, -.3)))*k
    return claves([(0, G0_()), (.095, a), (.185, con(g, espL=(0, *LZ[1:]))), (.200, g), (.290, con(g, cadera=(0, -.190, .008), boca=8)), (A0 + .05, o), (A1 - .02, o), (A1 + .12, f), (1.46, con(f, mundo=1)), (1.50, con(f, espL=(0, *LZ[1:]))), (T_BAN, e)], suma=suma)
def fx_bandera(t, W, pos): c = PM + V(0, .03, 0); return junta(tierra(t, .185, c, 8, .7, .50), polvo(t, .185, c, 4, .8, .42, abre=.5), ronda(t, .30, 1.45, PM + V(0, 1.75, 0), 8, .42, -1.15, .06, 0, 1.9, 'PetG'), florece(t, .240, c, 6, .80, 1.20, fase=.2, cada=.10, e=2.2))

# ------------------------------------------------------------------------------ lo demás
S_PTA = plantada((.780, .470, .160), (.62, .06, .78), (-.05, 1, -.05))
def _con_flor(P_, G=GS, **k): return con(G(**k), pta=P_, **escudo(P_[1:4], P_[4:7], P_[7:10]))
T_SIL = 1.25
def _silbato():
    """El chiflido: dos dedos en la boca y un silbido de esos que paran micros. Y con el dedo le muestra al abejorro a quién."""
    a = GS(pta=S_PTA, cadera=(0, -.070, 0), giro=(0, -8, 0), torso=(-5, 0, 0), cabeza=(-8, 6, 0), manoD=palma('D', (.140, 1.300, .690), (-.62, .74, .10), (-.2, .1, -1), .62, 'C', polo=(1.0, -.6, -.1)), **espada((-.560, .940, .240), (-.04, 1, .02), (.3, 0, 1), polo=(1.0, -.4, -.6)), **FUERZA); g = con(a, cadera=(.010, -.120, .050), giro=(6, -6, 0), torso=(9, 0, 0), cabeza=(-4, 4, 0), pieD=pie(.050, 0, .210, 0, 14), boca=3, sonrie=(-.5, -.5), parpadoD=.70, parpadoI=.70, rubor=1.0, grune=(0, 0), gola=.35, interes=(1, 1), orejaD=(0, -16, 0), orejaI=(0, -16, 0)); s = GS(pta=S_PTA, cadera=(.030, -.110, .070), giro=(6, -16, 0), torso=(8, -10, 0), cabeza=(0, 16, -4), pieD=pie(.045, 0, .250, 0, 14), manoD=palma('D', (.380, 1.180, .800), (-.05, .06, 1), (-.6, -.8, 0), .55, 'R', polo=(1.0, -.4, -.3)), **espada((-.560, .940, .240), (-.04, 1, .02), (.3, 0, 1), polo=(1.0, -.4, -.6)), **FUERZA, boca=16)
    def suma(p, t):
        k = tramo(t, .14, .46, .03, .05); mas(p, cabeza=(1.2*k*math.sin(TAU*t*19), 0, 1.4*k*math.sin(TAU*t*16))); q = tramo(t, .44, 1.14, .12, .14)
        if q > 0: x, g = ruta([(.40, (.66, 1.10, .50)), (.58, (.50, 1.50, .95)), (.72, (.25, 1.25, 1.50)), (.86, (.15, 1.35, 1.35)), (1.00, (.40, 1.45, .85)), (1.16, (.66, 1.05, .48))], t); vuela(p, q, x, g)
    b = _con_flor(S_PTA); return claves([(0, G0_()), (.075, _con_flor((0, *S_PTA[1:]))), (.090, con(a, manoD=mz(np.array(b['manoD']), np.array(a['manoD']), .35))), (.145, g), (.440, g), (.600, s), (.900, s), (1.02, _con_flor(S_PTA)), (1.05, _con_flor((0, *S_PTA[1:]))), (T_SIL, G0_())], suma=suma)
def fx_silbato(t, W, pos): c = en_cab(W, pos, 0, -.15, .62); return {f'Onda{i}': (c + V(0, .02*u, .05 + .85*u), I3, (.35 + 2.6*u)*nace(u, .10, .5)) for i in range(3) for k in range(2) for u in ((t - .14 - .10*i - .32*k)/.40,) if 0 < u < 1}
T_CAG = 1.00
def _persecucion():
    """El aro: suelta la flor a rodar y sale corriendo detrás, arreándola con el tutor. El juego la corre seis bloques."""
    L_ = lambda y=.0: espada((-.340, .960 + y, .330), (.42, -.42, .80), (0, 1, 0), d=(.15, -.60, .75), polo=(1.0, -.2, -.7)); BR = palma('D', (.560, 1.200, .160), (.60, .72, .30), (0, -.5, .85), .10, 'T', polo=(1.0, -.3, -.5)); X0 = V(.170, .465, 1.020)
    a = GS(cadera=(0, -.230, -.060), giro=(20, -8, 0), torso=(16, 0, 0), cabeza=(-8, 6, 0), pieD=pie(.045, 0, .180, 0, 10), pieI=pie(-.080, 0, -.240, 34, -34), **escudo((.260, .520, .760), (.95, .02, .30), (0, 1, 0), d=(.15, -.85, .50), polo=(.8, -.1, -.6)), **FUERZA)
    co = lambda s, **k: GS(cadera=(0, -.110 + .03*s, .050), giro=(20, -6*s, 0), torso=(8, 6*s, 0), cabeza=(-4, 0, 0), manoD=BR, **L_(.02*s), falda=.3, colaF=(0, 0, 0, .9, 0), orejaD=(20, -36, 0), orejaI=(20, -36, 0), viento=1.6, tela=(.35, 46), pta=(1, *X0, .98, .05, .18, 0, 1, 0), **{**FELIZ, 'boca': 20}, **k); c1 = co(1, pieD=pie(.020, .060, .400, 0, 10, -14, 0, .5), pieI=pie(-.040, .150, -.380, 0, -14, 56, 0, .5)); c2 = co(-1, pieD=pie(.020, .170, -.360, 0, 10, 60, 0, .5), pieI=pie(-.040, .050, .380, 0, -14, -14, 0, .5))
    g = GS(cadera=(0, -.250, .130), giro=(18, -8, 0), torso=(12, -4, 0), cabeza=(-8, 8, 0), pieD=pie(.050, 0, .420, 0, 10), pieI=pie(-.090, 0, -.190, 36, -36), **escudo((.230, .640, .900), (.10, .10, .98), (0, 1, -.10), d=(-.55, -.10, .82)), **L_(), **{**FUERZA, 'grune': (.9, .9)}, boca=26, gola=.3)
    def suma(p, t):
        if .045 < t < .56: k = 1.0 if t > .075 else 0; an = 13.5*(t - .06); p['pta'][0] = float(p['pta'][0]); N = uni(V(.98, .05, .18*math.cos(6*t))); u = V(0, math.cos(an), math.sin(an)); u = uni(u - N*np.dot(u, N)); p['pta'][1:4] = X0 + V(0, .015*abs(math.sin(9*t)), .10*suave((t - .06)/.15)); p['pta'][4:7] = N; p['pta'][7:10] = u
    pt = (0, *X0, .98, .05, .18, 0, 1, 0); return claves([(0, G0_()), (.060, con(a, pta=pt)), (.075, con(a, pta=(1, *pt[1:]))), (.130, c1), (.220, c2), (.310, c1), (.400, c2), (.480, con(c1, pieD=pie(.020, .02, .400, 0, 10, -8))), (.545, con(g, pta=(1, *X0, .98, .05, .18, 0, 1, 0), **escudo(tuple(X0 + V(0, 0, .02)), (.98, .05, .18), (0, 1, 0), d=(.10, .75, .65)))), (.560, con(g, pta=(0, *X0, .98, .05, .18, 0, 1, 0), **escudo(tuple(X0 + V(0, 0, .02)), (.98, .05, .18), (0, 1, 0), d=(.10, .75, .65)))), (.640, g), (.740, g), (T_CAG, G0_())], suma=suma)
def fx_persecucion(t, W, pos):
    k = tramo(t, .05, .58, .05, .12); return {} if k < .01 else junta({f'PetG{i}': (V(.17 + sg*(.05 + .30*u), .10 + .60*u - .3*u*u, .85 - 1.5*u), ry(i + 3*u) @ rx(5*u), 1.9*k*nace(u, .15, .45)) for i in range(8) for u in ((t*2.6 + i/8) % 1.0,) for sg in (1 if i % 2 else -1,)}, {f'Polvo{i}': (V(sg*(.10 + .25*u), .05 + .25*u, .75 - 1.1*u), ry(i + 3*u), .9*k*nace(u, .15, .45)) for i in range(4) for u in ((t*3.2 + i/4) % 1.0,) for sg in (1 if i % 2 else -1,)})
T_ESO = 1.10
def _esposas():
    """La cadena de margaritas: la saca de atrás, la tira de revés, como quien lanza un platillo, y se sacude las manos. Listo."""
    P_ = (1, -.660, .900, .060, -.03, 1, 0, .3, 0, 1); a = GS(espL=P_, cadera=(.020, -.150, -.040), giro=(4, 24, 0), torso=(8, 20, -3), cabeza=(0, -38, 2), manoI=palma('I', (.180, .960, .480), (.90, -.10, .40), (0, 1, 0), .55, 'R', polo=(1.0, -.2, -.1)), **escudo((.620, .760, .180), (.86, .04, .50), (-.05, 1, -.02), polo=(.45, -.2, -1.0)), **FUERZA); g = GS(espL=P_, cadera=(-.020, -.150, .090), giro=(6, -20, 0), torso=(9, -20, 2), cabeza=(0, 32, 0), pieD=pie(.045, 0, .320, 0, 10), pieI=pie(-.090, 0, -.200, 44, -36), manoI=palma('I', (-.420, 1.080, .660), (-.30, .10, .95), (0, 1, 0), .05, 'R', polo=(1.0, -.3, -.4)), **escudo((.560, .770, .420), (.70, .05, .71), (-.05, 1, -.03), polo=(.45, -.2, -1.0)), **{**FUERZA, 'grune': (.7, .7)}, boca=18); h = con(g, manoI=palma('I', (-.640, 1.120, .360), (-.75, .15, .62), (0, 1, 0), .05, 'R', polo=(1.0, -.3, -.4)), boca=8); s = GS(espL=P_, cadera=(.030, -.060, 0), giro=(1, -12, 4), torso=(0, 0, -5), cabeza=(-2, 10, 7), **{**TIERNA, 'parpadoD': .30, 'parpadoI': .30, 'boca': 5}, manoI=palma('I', (.150, .960, .560), (.55, .40, .60), (.5, -.2, -.8), .10, 'T', polo=(1.0, -.4, -.2)), **escudo((.440, .800, .460), (.50, .06, .86), (-.05, 1, -.04)))
    def suma(p, t): k = tramo(t, .50, .82, .05, .06); w = math.sin(TAU*(t - .50)*5.5); mas(p, manoI=mm(0, .05*k*w, .02*k*w))
    return claves([(0, G0_()), (.020, GS(espL=(0, *P_[1:]), **espada(P_[1:4], P_[4:7], (.3, 0, 1), polo=(1.0, -.3, -.7)))), (.035, GS(espL=P_, **espada(P_[1:4], P_[4:7], (.3, 0, 1), polo=(1.0, -.3, -.7)), ) if False else con(GS(espL=P_), manoI=espada(P_[1:4], P_[4:7], (.3, 0, 1), polo=(1.0, -.3, -.7))['manoI'])), (.110, a), (.195, g), (.270, h), (.500, s), (.820, s), (.950, GS(espL=P_, manoI=espada(P_[1:4], P_[4:7], (.3, 0, 1), polo=(1.0, -.3, -.7))['manoI'])), (.970, GS(espL=(0, *P_[1:]), **espada(P_[1:4], P_[4:7], (.3, 0, 1), polo=(1.0, -.3, -.7)))), (T_ESO, G0_())], suma=suma)
def fx_esposas(t, W, pos):
    """La rueda de margaritas que sale volando."""
    u = (t - .185)/.34; c = V(-.30, 1.10, .80); return junta({f'Florcita{i}': (c + V(.5*u, .05*math.sin(3*u), 1.9*u) + V(math.cos(g), 0, math.sin(g))*(.15 + .10*u), ry(-g), 1.7*nace(u, .06, .2)) for i in range(6) for g in (TAU*i/6 + 14*u,)} if 0 < u < 1 else {}, _salta('PetM', 8, t, .56, V(.05, 1.0, .60), 6, .35, .50, 0, 19, .3, 1.9))
T_RED = 1.45
def _redada():
    """Marca la ronda: gira sobre un talón y con la punta del tutor dibuja un círculo en la tierra. El que quedó adentro, quedó adentro. Y lo firma con un golpe de flor en el suelo."""
    L_ = lambda k=0.0: espada((-.480, .860, .420), (-.30, -.60, .74), (0, 1, 0), d=(.05, -.70, .65), polo=(1.0, -.1, -.6)); ES = escudo((.500, 1.180, .420), (.40, .70, .58), (-.20, .70, -.70), d=(-.65, .55, .50), polo=(1.0, -.2, -.3)); B = lambda y, s=0: GS(raiz_g=(0, y, 0), cadera=(-.020, -.110, .010), giro=(8, 0, -5), torso=(8, 0, 4), cabeza=(4, -26, -4), pieD=pie(-.030, .070 if s else 0, .070, 0, 10), pieI=pie(-.020, 0 if s else .050, -.040, 0, -14), **L_(), **ES, **FUERZA, falda=.35, colaF=(.3, 0, 0, .2, 0)); U_ = GS(raiz_g=(0, 360, 0), raiz=(0, .110, 0), cadera=(0, .020, 0), giro=(-8, 0, 0), torso=(-14, 0, 0), cabeza=(-6, 0, 0), pieD=pie(.020, .110, -.020, 0, 12, 40, 0, 1), pieI=pie(-.020, .120, -.080, 0, -14, 44, 0, 1), **escudo((.200, 1.400, .420), (.06, .55, .83), (0, .83, -.55), d=(-.45, .70, .50), polo=(1.0, .2, -.2)), **espada((-.620, 1.080, .100), (-.36, .80, -.48), (.3, 0, 1), polo=(1.0, 0, -.6)), **{**FUERZA, 'grune': (.9, .9)}, boca=24, falda=.5)
    z = GS(raiz_g=(0, 360, 0), cadera=(0, -.360, .010), giro=(26, 0, 0), torso=(26, 0, 0), cabeza=(-18, 0, 0), pieD=pie(.080, 0, .120, 6, 22), pieI=pie(-.090, 0, -.120, 20, -30), **escudo((.150, .230, .860), (0, -.93, .36), (0, .36, .93), d=(-.45, .10, .89), polo=(1.0, .2, -.3)), **espada((-.620, .700, .060), (-.42, .72, -.55), (.3, 0, 1), polo=(1.0, 0, -.6)), **{**FUERZA, 'grune': (1, 1)}, boca=26, gola=.4, orejaD=(0, -34, 0), orejaI=(0, -34, 0)); f = G0_(); f['raiz_g'][1] = 360
    return claves([(0, G0_()), (.080, B(20)), (.200, B(110, 1)), (.320, B(200)), (.440, B(290, 1)), (.560, B(350)), (.690, U_), (.790, z), (1.02, con(z, boca=8, cadera=(0, -.345, .010), orejaD=(0, 6, 0), orejaI=(0, 6, 0))), (T_RED, f)])
def fx_redada(t, W, pos):
    d = {}
    for i in range(10): t0 = .10 + .046*i; g = math.radians(20 + 330*i/9 - 18); u = (t - t0)/.42; d.update({f'Tierra{i}': (V(math.sin(g)*1.15, .06 + .50*u - .55*u*u, math.cos(g)*1.15), ry(3*u + i), 2.6*nace(u, .10, .4))} if 0 < u < 1 else {})
    return junta(d, florece(t, .30, V(0, .02, 0), 6, 1.15, .95, cada=.05, e=2.3), polvo(t, .785, V(.10, .05, .85), 6, 1.2, .50, abre=.6), petalos_g(t, .785, V(.10, .10, .85), 10, 1.2, .55, sube=.7), ondas(t, .780, V(0, .06, .5), 2, rx(math.pi/2), .8, 8.0, .50, .10))
T_ARR = 1.35
def _arresto():
    """«¡Sentado!» Señala el suelo con el dedo, la patita que golpea y una ceja arriba. Funciona hasta con los que no son perros."""
    P_ = S_PTA; g = GS(pta=P_, cadera=(-.040, -.070, .050), giro=(6, -14, -4), torso=(12, -10, 6), cabeza=(12, 18, -4), pieD=pie(.045, 0, .280, 0, 14), pieI=pie(-.090, 0, -.170, 6, -34), manoD=palma('D', (.270, .930, .740), (-.05, -.88, .45), (-.95, .0, -.1), .62, 'R', polo=(1.0, .1, -.4)), **espada((-.560, .940, .160), (-.04, 1, .02), (.3, 0, 1), polo=(1.0, -.4, -.6)), **FUERZA, boca=20, gola=.3, orejaD=(0, 14, 0), orejaI=(0, 14, 0)); s = con(g, boca=0, cabeza=(8, 18, 4), parpadoD=.40, parpadoI=.24, cenoD=20, cenoI=2, cejaD=-.05, cejaI=.13, sonrie=(-.3, -.3))
    def suma(p, t): k = tramo(t, .34, .88, .05, .06); w = max(0, math.sin(TAU*(t - .34)*3.7)); p['pieD'][2] += 0; p['pieD'][5] -= 22*k*w; p['pieD'][1] += .018*k*w; mas(p, manoD=mm(0, .022*tramo(t, .16, .40, .02, .1)*math.sin(TAU*(t - .18)*9), 0))
    b = _con_flor(P_); return claves([(0, G0_()), (.050, _con_flor((0, *P_[1:]))), (.065, b), (.105, con(g, manoD=palma('D', (.440, 1.250, .500), (.1, .90, .3), (-.8, 0, -.4), .55, 'R'), cadera=(-.020, -.060, -.020), torso=(-3, -4, 2), cabeza=(-2, 14, 0))), (.185, g), (.360, s), (.880, s), (1.06, b), (1.09, _con_flor((0, *P_[1:]))), (T_ARR, G0_())], suma=suma)
def fx_arresto(t, W, pos): c = V(.22, .04, 1.05); return junta(ondas(t, .185, c + V(0, .02, 0), 2, rx(math.pi/2), .5, 4.2, .45, .13), tierra(t, .185, c, 4, .4, .35))
def _impacto_fuerte_g(): return PE.impacto_fuerte(GS, G0_, **escudo((.560, .720, .480), (.42, .02, .90), (.14, 1, -.02)), **espada((-.560, .900, .080), (-.44, .62, .65), (0, 0, 1), polo=(1.0, -.2, -.6)))

# ------------------------------------------------------------------------------ su gracia de Guardiana
T_GIR = 6.40
def _girasol():
    """El girasol plantado se da vuelta solo, buscando el sol. Ella lo endereza. Se da vuelta de nuevo. Lo endereza y lo reta con el dedo. A la tercera mira para allá, y se quedan los dos tomando sol."""
    c0, N0_, U0_ = V(*PTA[1:4]), V(*PTA[4:7]), V(*PTA[7:10]); az0 = math.degrees(math.atan2(N0_[0], N0_[2])); B = lambda **k: QUI(P0(), **{**dict(abeja=(0, .30, 1.60, .60, 0, 0, 1)), **k}); mi = B(giro=(2, 10, 3), torso=(4, 16, -2), cabeza=(8, 44, 8), interes=(.8, .2), cejaD=.10, cejaI=.04, mirada=(8, -4)); ma = B(cadera=(.070, -.120, .020), giro=(8, 16, 2), torso=(12, 18, -4), cabeza=(8, 40, 2), manoD=palma('D', (.760, .900, .250), (.55, -.10, .80), (.5, -.8, -.1), .15, 'R', polo=(1.0, -.2, -.5)), **TIERNA); re = B(cadera=(.050, -.060, .010), giro=(4, 14, 3), torso=(10, 14, -2), cabeza=(12, 38, -6), manoD=palma('D', (.480, 1.200, .420), (.30, .90, .30), (-.8, .2, .3), .62, 'T', polo=(1.0, -.5, -.3)), punta=0, boca=8, cenoD=10, cenoI=10, cejaD=.02, cejaI=.10, sonrie=(-.1, -.1)); q_ = B(cadera=(.040, -.030, 0), giro=(0, -4, 5), torso=(-3, -4, -7), cabeza=(-14, -26, 6), cejaD=.12, cejaI=.12, interes=(1, 1), punta=1, mirada=(-6, 8)); so = B(cadera=(.050, -.020, 0), giro=(-1, -8, 5), torso=(-9, -8, -6), cabeza=(-20, -24, 9), feliz=1.0, sonrie=(1, 1), rubor=.8, boca=5, lengua=(.2, .1), manoD=palma('D', (.680, 1.010, .260), (.45, .15, .85), (.2, .95, 0), .10, 'T', polo=(1.0, -.4, -.4)))
    GI = [(0, 0), (.45, 0), (1.05, -62), (1.55, -62), (2.05, 4), (2.30, 0), (2.62, 0), (3.12, -60), (3.42, -60), (3.80, 5), (4.02, 0), (4.20, 0), (4.75, -66), (5.80, -66), (6.25, 0), (T_GIR, 0)]
    def suma(p, t):
        g = curva(GI, t); w = 3.0*math.sin(TAU*t*.62)*tramo(t, 4.8, 5.8, .2, .2); R = ry(math.radians(g)) @ rz(math.radians(w)); al = tramo(t, 4.4, 5.9, .3, .3); N = uni(R @ N0_ + V(0, .22*al, 0)); p['pta'][4:7] = N; u = R @ U0_; p['pta'][7:10] = uni(u - N*np.dot(u, N)); k = tramo(t, 4.8, 5.8, .2, .2); mas(p, giro=(0, 0, 3.0*k*math.sin(TAU*t*.62)), torso=(0, 0, -4*k*math.sin(TAU*t*.62 - .3)), cabeza=(0, 0, 4*k*math.sin(TAU*t*.62 - .5))); d_ = tramo(t, 3.92, 4.28, .06, .08); mas(p, manoD=mm(.04*d_*math.sin(TAU*t*4.5), 0, 0))
        for a, b in ((1.62, 2.12), (3.46, 3.86)):
            h = tramo(t, a, b, .06, .08)
            if h > 0: x = c0 + R @ (V(.0, .43, -.06)); p['manoD'][:3] = mz(np.asarray(p['manoD'][:3], float), np.asarray(palma('D', tuple(x), (.55, -.10, .80), (.3, -.9, -.1), .15, 'R', polo=(1.0, -.2, -.5))[:3], float), h)
    return claves([(0, P0()), (.95, P0()), (1.25, mi), (1.50, mi), (1.66, ma), (2.10, ma), (2.45, B(cabeza=(-2, 6, 5), **{k: v for k, v in TIERNA.items() if k != 'punta'})), (3.00, P0()), (3.26, mi), (3.40, mi), (3.50, ma), (3.84, ma), (3.96, re), (4.28, re), (4.72, q_), (4.98, so), (5.70, so), (T_GIR, P0())], suma=suma)

def clips():
    GG = ('g', 'g')
    return [('Guardia_g_loop', T_GUA, p_guardia_g, None, 30, '-'), ('Caminar_g_loop', T_CAM, p_caminar_g, None, 30, '-'), ('Correr_g_loop', T_COR, p_correr_g, None, 30, '-'), ('Salto_g', T_SAL, p_salto_g(), None, 30, '-'), ('Aire_g_loop', T_AIR, p_aire_g, None, 30, '-'), ('Aterriza_g', T_ATE, p_aterriza_g(), fx_aterriza, 60, ('-', 'I')), ('Monta_g_loop', T_MON*2, p_monta_g, None, 30, '-'), ('Monta_corre_g_loop', .56, p_monta_corre_g, None, 30, '-'),
            ('Impacto_g', PE.T_IMP, PE.impacto(GS, G0_), None, 60, GG), ('Impacto_fuerte_g', PE.T_IMF, _impacto_fuerte_g(), None, 60, GG), ('Ataque1_g', TG, _ataque1(), None, 60, GG), ('Ataque2_g', TG, _ataque2(), fx_ataque2, 60, GG), ('Ataque3_g', TG, _ataque3(), fx_ataque3, 60, GG),
            ('Estocada', T_EST, _estocada(), fx_estocada, 60, GG), ('Barrido', T_BAR, _barrido(), fx_barrido, 60, GG), ('Lanzar', T_LAN, _lanzar(), fx_lanzar, 60, GG), ('Embate', T_EMB, _embate(), fx_embate, 60, GG), ('Muro', T_MUR, _muro(), fx_muro, 30, GG), ('Cubrir', T_CUB, _cubrir(), fx_cubrir, 60, GG), ('Fortin', T_FOR, _fortin(), fx_fortin, 60, GG), ('Bandera', T_BAN, _bandera(), fx_bandera, 60, GG),
            ('Silbato', T_SIL, _silbato(), fx_silbato, 60, GG), ('Persecucion', T_CAG, _persecucion(), fx_persecucion, 60, GG), ('Esposas', T_ESO, _esposas(), fx_esposas, 60, GG), ('Redada', T_RED, _redada(), fx_redada, 60, GG), ('Arresto', T_ARR, _arresto(), fx_arresto, 60, GG), ('Girasol', T_GIR, _girasol(), None, 30, ('I', 'I'))]
