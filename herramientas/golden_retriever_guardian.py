"""El Golden Retriever de Guardián: el salvavidas de la playa. La lanza en la mano derecha, la tabla de surf de escudo en el brazo izquierdo, una toalla de capa y un silbato.

Aquí va lo que cambia con esas armas (los clips con «_g»: el juego los pone en lugar de los de siempre) y las habilidades de Guardián, que son las del Pastor alemán.
Los golpes de lanza y de escudo entran a los 0,20 s (golpe_arma.gd); lo demás, en el acto. Todos salen de Guardia_g y vuelven a Guardia_g.
Es el mismo buenazo: cuida a los demás. En serio de verdad se pone solo cuando alguien se está ahogando.
"""
from golden_retriever_clips import *
import golden_retriever_clips as C
import golden_retriever_pelea as PE
from golden_retriever_pelea import TG, FUERZA, TIERNO, OYE, gotas, hojas

# ------------------------------------------------------------------------------ los reposos con lanza y escudo
G_ES = dict(c=(.560, .860, .540), N=(.30, .03, .95), U=(-.03, 1, -.05)); G_LA = dict(Q=(-.530, .930, .060), eje=(.05, .12, .99), filo=(0, 1, 0))
def GS(**k):
    """En guardia: la tabla por delante, la lanza baja a la derecha, lista."""
    return con(GU(), **{**dict(cadera=(0, -.105, -.015), giro=(5, -22, 0), torso=(7, -6, 0), cabeza=(1, 8, -2), pieD=pie(.055, 0, .215, 0, 12), pieI=pie(-.085, 0, -.200, 6, -38)), **escudo(**G_ES), **espada(**G_LA, d=(.05, -.75, .55), polo=(1.0, -.1, -.7)), **k})
def p_guardia_g(t):
    T = T_GUA; a = TAU*t/T; b = .5 - .5*math.cos(a); w = math.sin(a); p = GS(); mas(p, cadera=(.012*w, -.022*b, .008*w), giro=(0, 1.6*w, 0), torso=(1.5*b, 0, .8*w), cabeza=(-1.4*b, -1.6*w, 1.0*w), respira=1.2*b, gola=.05*b, cola=(3*b, 13*w, 6*math.sin(a - .8)), parpadoD=.70*campana(t, 1.05, .08), parpadoI=.70*campana(t, 1.05, .08), manoD=mm(.006*w, .012*b, .008*w), manoI=(.006*w, .014*b, .012*w, .03*w, 0, 0, *[0]*11)); return p
def G0_(): return p_guardia_g(0.0)
def LLEVA(dy=0.0, dz=0.0):
    """Cómo las lleva al andar: la tabla bajo el brazo, de costado, y la lanza derecha en el puño."""
    return {**escudo((.800, .800 + dy, .060 + dz), (.94, .03, .34), (-.05, 1, .03), polo=(.45, -.2, -1.0)), **espada((-.680, .900 + dy, .240 + dz), (-.10, .985, .10), (.3, 0, 1), polo=(.95, -.55, -.6))}
def p_caminar_g(t): p, u, c, h, st = camina(t, **LLEVA()); mas(p, manoD=mm(.004*st, .012*h, .024*c), manoI=mm(0, .012*h, -.030*c)); return p
def p_correr_g(t):
    """Corre al rescate: la tabla por delante del hombro y la lanza pareja con el suelo."""
    p, u, c, h, st = corre(t, boca=16, lengua=(.8, .3)); m_ = {**escudo((.760 + .012*st, .870 + .028*h, .240 + .040*c), (.88, .05, .47), (-.10, 1, .16), polo=(.45, -.1, -1.0)), **espada((-.640, .850 + .030*h, .000 - .080*c), (-.06, .10 + .08*math.sin(TAU*u - .3), .99), (0, 1, 0), d=(.10, -.80, .30), polo=(1.0, -.20, -.80))}
    for a, x in m_.items(): p[a][:] = x
    return p
def AI_G(**k): return aire_(**{**escudo((.840, 1.030, .160), (.88, .10, .46), (-.24, 1, .04), polo=(1.0, .1, -.5)), **espada((-.690, 1.230, .180), (-.34, .90, .28), (.4, 0, .9), polo=(1.0, -.3, -.4)), **k})
def p_salto_g(): return salta(AI_G)
def p_aire_g(t): return flota(AI_G, t)
def p_aterriza_g():
    """Cae y clava la tabla en la arena, como quien llega."""
    g = QUI(cadera=(.008, -.250, -.040), giro=(19, 0, 0), torso=(17, 0, 0), cabeza=(-6, 0, 0), pieD=pie(.060, 0, .060, 0, 22), pieI=pie(-.060, 0, -.050, 0, -26), parpadoD=.55, parpadoI=.55, boca=10, lengua=(.6, .9), manoD=palma('D', tuple(en_escudo(PTA, -.20, .62, -.12)), (.2, .5, .8), (.5, 0, .8), .3, 'R'), cola=(18, 0, 0), orejaD=(0, 14, 0), orejaI=(0, 14, 0)); g['manoI'][:] = EN_BASTON(.05); m1 = con(AI_G(), cadera=(0, -.03, 0), giro=(9, 0, 0), falda=0, **escudo((.980, .820, .060), (.60, .03, .80), (-.06, 1, -.02)), **espada((-.740, 1.040, .360), (-.12, .98, .08), (.3, 0, 1), polo=(1.0, -.3, -.5)))
    return claves([(0, AI_G()), (.050, m1), (.090, g), (.140, g), (.30, QUI(cadera=(.008, .020, 0), torso=(-5, 0, 0))), (T_ATE, P0())])
def MO_G(**k): return monta_(**{**escudo((.840, .880, .250), (.94, .04, .34), (-.05, 1, .10), d=(.30, -.55, .75), polo=(.45, -.2, -1.0), w='T'), **espada((-.560, .960, .400), (-.20, .96, .14), (.6, 0, .8), w='T', polo=(1.0, -.6, -.5)), **k})
def p_monta_g(t): return trota(MO_G, t)
def p_monta_corre_g(t): return galopa(MO_G, t)

# ------------------------------------------------------------------------------ la seguidilla
LADO = dict(c=(.800, .860, .160), N=(.92, .02, .38), U=(-.06, 1, -.02), polo=(.45, -.20, -1.0))                          # la tabla a un costado, para que pase la lanza
def _ataque1():
    """La estocada corta: el codo atrás y toda la pierna de atrás empujando."""
    a = GS(cadera=(-.030, -.130, -.085), giro=(2, -38, 0), torso=(3, -14, 3), cabeza=(2, 32, -3), pieD=pie(.050, 0, .200, 0, 8), pieI=pie(-.085, 0, -.240, 0, -48), **escudo((.560, .880, .520), (.34, .02, .94), (-.02, 1, -.04)), **espada((-.560, 1.030, -.300), (.12, .04, .99), (0, 1, 0), d=(.1, -.5, .8), polo=(1.0, .05, -.7)), grune=(.3, .3))
    g = GS(cadera=(.030, -.180, .120), giro=(9, 12, 0), torso=(12, 16, -3), cabeza=(3, -18, 2), pieD=pie(.055, 0, .390, 0, 10), pieI=pie(-.080, 0, -.210, 48, -32), **escudo(**LADO), **espada((-.180, 1.060, .690), (.05, .00, 1), (0, 1, 0), d=(.15, -.2, .95), polo=(1.0, -.2, -.5)), grune=(.9, .9), boca=20); g2 = con(g, cadera=(.028, -.170, .105), boca=6, grune=(.3, .3)); r = GS(cadera=(0, -.130, .010), torso=(9, 0, 0), **escudo((.680, .860, .400), (.55, .03, .83), (-.03, 1, -.04)), **espada((-.440, .980, .240), (.05, .08, .99), (0, 1, 0), d=(.05, -.6, .7), polo=(1.0, -.1, -.65)))
    return claves([(0, G0_()), (.175, a), (.325, g), (.440, g2), (.630, r), (TG, G0_())])
def _ataque2():
    """El barrido: la lanza pasa de derecha a izquierda, a la altura de la cintura."""
    a = GS(cadera=(-.030, -.130, -.040), giro=(2, -40, 0), torso=(4, -22, 4), cabeza=(2, 40, -3), pieI=pie(-.090, 0, -.210, 0, -50), **escudo((.600, .890, .460), (.50, .02, .87), (-.02, 1, -.04)), **espada((-.660, 1.080, .100), (-.88, .16, .44), (.4, 0, .9), d=(-.2, -.2, .95), polo=(1.0, -.1, -.5)), grune=(.3, .3))
    g = GS(cadera=(.020, -.165, .075), giro=(8, 8, 0), torso=(12, 12, -3), cabeza=(3, -10, 2), pieD=pie(.055, 0, .320, 0, 12), pieI=pie(-.080, 0, -.190, 42, -30), **escudo((.830, .880, .080), (.95, .02, .28), (-.06, 1, -.02), polo=(.45, -.2, -1.0)), **espada((-.250, 1.020, .640), (.10, -.06, .99), (1, 0, 0), d=(.3, -.2, .9), polo=(1.0, -.25, -.45)), grune=(.9, .9), boca=20); h = con(g, giro=(8, 20, 0), torso=(12, 24, -4), cabeza=(3, -26, 3), **escudo((.800, .880, -.080), (.99, .02, .05), (-.06, 1, -.02), polo=(.45, -.2, -1.0)), **espada((-.060, .980, .640), (.72, -.10, .69), (.7, 0, -.7), d=(.5, -.1, .8), polo=(1.0, -.3, -.4)), boca=8)
    r = GS(cadera=(0, -.130, .010), **escudo((.720, .860, .360), (.62, .03, .78), (-.03, 1, -.04)), **espada((-.400, .980, .380), (.25, .06, .96), (0, 1, 0), d=(.15, -.5, .8), polo=(1.0, -.2, -.6))); return claves([(0, G0_()), (.180, a), (.325, g), (.410, h), (.500, con(h, grune=(.2, .2))), (.660, r), (TG, G0_())])
def _ataque3():
    """Tablazo y lanzazo: abre camino con el escudo y clava por encima."""
    a = GS(raiz=(0, .025, 0), cadera=(.010, -.100, .040), giro=(4, -36, 0), torso=(4, -20, 4), cabeza=(2, 34, -2), pieD=pie(.055, .020, .300, 0, 10), pieI=pie(-.085, 0, -.200, 20, -40), **escudo((.440, .940, .760), (.10, .06, .99), (.02, 1, -.06), d=(-.6, .05, .8), polo=(1.0, 0, -.4)), **espada((-.520, 1.560, -.060), (.16, .10, .98), (0, 1, 0), d=(.1, .7, .6), polo=(1.0, .2, -.5)), grune=(.7, .7), boca=14)
    g = GS(raiz=(0, 0, .050), cadera=(.020, -.200, .110), giro=(12, 10, 0), torso=(20, 12, -3), cabeza=(4, -14, 2), pieD=pie(.055, 0, .400, 0, 12), pieI=pie(-.080, 0, -.190, 48, -30), **escudo((.800, .840, .140), (.92, .02, .38), (-.08, 1, .02), polo=(.45, -.2, -1.0)), **espada((-.180, 1.240, .680), (.05, -.40, .92), (0, .9, .4), d=(.2, .1, .95), polo=(1.0, 0, -.5)), grune=(1, 1), boca=26, gola=.3, orejaD=(0, -36, 0), orejaI=(0, -36, 0)); g2 = con(g, cadera=(.020, -.215, .105), **espada((-.170, 1.140, .660), (.05, -.48, .88), (0, .9, .4), d=(.2, -.05, .95), polo=(1.0, 0, -.5)), boca=8, orejaD=(0, 6, 0), orejaI=(0, 6, 0)); r = GS(cadera=(0, -.140, .010), torso=(10, 0, 0), **escudo((.680, .860, .400), (.55, .03, .83), (-.03, 1, -.04)), **espada((-.440, .990, .300), (.05, .04, .99), (0, 1, 0), d=(.05, -.6, .7), polo=(1.0, -.1, -.65)))
    return claves([(0, G0_()), (.190, a), (.325, g), (.420, g2), (.630, r), (TG, G0_())])
def fx_ataque3(t, W, pos): c = fijo('g3', t, .345, PE.al_suelo(en_hoja(W, pos, 1.25))); return polvo(t, .340, c, 5, .65, .40, base=0, abre=.45)

# ------------------------------------------------------------------------------ lanza
T_EST = .85
def _estocada():
    a = GS(cadera=(-.030, -.150, -.110), giro=(2, -40, 0), torso=(3, -16, 3), cabeza=(2, 36, -3), pieI=pie(-.085, 0, -.260, 0, -50), **escudo((.560, .880, .520), (.34, .02, .94), (-.02, 1, -.04)), **espada((-.560, 1.030, -.320), (.12, .04, .99), (0, 1, 0), d=(.1, -.5, .8), polo=(1.0, .05, -.7)), **FUERZA); g = GS(raiz=(0, 0, .080), cadera=(.030, -.230, .180), giro=(11, 16, 0), torso=(14, 20, -3), cabeza=(2, -24, 2), pieD=pie(.055, 0, .520, 0, 8), pieI=pie(-.080, 0, -.260, 54, -30), **escudo((.800, .840, .060), (.96, .02, .28), (-.06, 1, -.02), polo=(.45, -.2, -1.0)), **espada((-.120, 1.060, .720), (.03, .00, 1), (0, 1, 0), d=(.15, -.1, .98), polo=(1.0, -.1, -.5)), **{**FUERZA, 'grune': (1, 1)}, boca=24, gola=.3)
    return claves([(0, G0_()), (.100, a), (.200, g), (.360, con(g, boca=8, cadera=(.030, -.220, .165))), (.600, GS(cadera=(0, -.130, .010), **escudo((.680, .860, .400), (.55, .03, .83), (-.03, 1, -.04)))), (T_EST, G0_())])
T_BAR = 1.00
def _barrido():
    """Media vuelta de lanza, con el cuerpo entero: todos para atrás."""
    a = GS(cadera=(-.030, -.170, -.040), giro=(4, -56, 0), torso=(6, -28, 4), cabeza=(2, 56, -3), pieI=pie(-.090, 0, -.200, 0, -60), **escudo((.560, .880, .520), (.50, .02, .87), (-.02, 1, -.04)), **espada((-.680, 1.000, -.060), (-.90, .06, -.42), (.3, 0, .95), d=(-.3, -.3, .9), polo=(1.0, 0, -.5)), **FUERZA); m_ = GS(cadera=(.010, -.200, .050), giro=(8, -6, 0), torso=(12, 0, -3), cabeza=(3, 4, 2), pieD=pie(.060, 0, .300, 0, 14), pieI=pie(-.080, 0, -.180, 30, -30), **escudo((.830, .880, .080), (.95, .02, .28), (-.06, 1, -.02), polo=(.45, -.2, -1.0)), **espada((-.340, .960, .620), (-.10, -.04, .99), (1, 0, 0), d=(.2, -.2, .95), polo=(1.0, -.25, -.45)), **{**FUERZA, 'grune': (1, 1)}, boca=24, gola=.3); h = con(m_, giro=(7, 34, 0), torso=(10, 34, -4), cabeza=(3, -42, 3), **escudo((.700, .880, -.260), (.86, .02, -.50), (-.06, 1, .02), polo=(.5, -.2, -1.0)), **espada((.020, .960, .620), (.88, -.02, .47), (.5, 0, -.85), d=(.6, -.1, .7), polo=(1.0, -.3, -.4)), boca=10)
    return claves([(0, G0_()), (.110, a), (.200, m_), (.290, h), (.420, h), (.680, GS(cadera=(0, -.130, .010), **escudo((.720, .860, .360), (.62, .03, .78), (-.03, 1, -.04)))), (T_BAR, G0_())])
def fx_barrido(t, W, pos): return gotas(t, .190, V(.10, .45, .95), 8, .9, .45, alto=.4)
T_LAN, T_REC = 1.45, 1.00
def _lanzar():
    """La jabalina: tres pasos en uno y la suelta. Después chasquea los dedos, y la lanza vuelve a su mano hecha luz."""
    a = GS(raiz=(0, .010, 0), cadera=(-.040, -.110, -.110), giro=(-6, -56, 0), torso=(-10, -20, 6), cabeza=(6, 58, -6), pieD=pie(.055, .070, .260, 0, 4, 6), pieI=pie(-.085, 0, -.240, 0, -60), **escudo((.440, 1.020, .640), (.18, .12, .98), (.02, 1, -.12), d=(-.55, .10, .82)), **espada((-.560, 1.480, -.330), (.10, .18, .98), (0, 1, 0), d=(.1, .6, .6), polo=(1.0, .25, -.6)), **FUERZA); g = GS(raiz=(0, 0, .070), cadera=(.030, -.200, .140), giro=(12, 16, 0), torso=(20, 20, -4), cabeza=(-2, -26, 0), pieD=pie(.055, 0, .440, 0, 10), pieI=pie(-.080, 0, -.200, 52, -30), **escudo((.800, .840, -.060), (.97, .02, .22), (-.06, 1, .02), polo=(.5, -.2, -1.0)), **espada((-.160, 1.280, .720), (.04, .02, 1), (0, 1, 0), d=(.1, .2, .97), polo=(1.0, .1, -.4)), **{**FUERZA, 'grune': (1, 1)}, boca=26, gola=.35)
    v = con(g, tamE=.002, manoI=palma('I', (.060, .900, .620), (.45, -.55, .70), (0, -.7, -.6), .1, 'R', polo=(1.0, -.3, -.4)), torso=(24, 26, -5), boca=8); e = GS(tamE=.002, cadera=(0, -.090, -.010), giro=(2, -24, 0), torso=(0, -4, 0), cabeza=(-4, 18, -4), **escudo((.680, .860, .400), (.55, .03, .83), (-.03, 1, -.04)), manoI=palma('I', (-.560, 1.340, .460), (-.10, .95, .20), (.3, 0, 1), .15, 'T'), **{**TIERNO, 'pupila': .7}); r = GS(cadera=(0, -.100, -.010), **espada((-.560, 1.200, .420), (-.05, .98, .15), (.3, 0, 1), polo=(1.0, -.3, -.5)), sonrie=(.7, .7), **escudo((.680, .860, .400), (.55, .03, .83), (-.03, 1, -.04)))
    return claves([(0, G0_()), (.115, a), (.200, g), (.212, v), (.420, v), (.720, e), (.900, e), (.912, con(e, tamE=.05)), (T_REC, r), (1.16, r), (T_LAN, G0_())])
def fx_lanzar(t, W, pos): u = (t - .84)/.40; return {f'Destello{i}': (pos['ManoI'] + V(0, -.5 + .6*i, .05), rz(1.6*u + i), 1.8*nace(u, .25, .5)) for i in range(3) if 0 < u < 1}

# ------------------------------------------------------------------------------ escudo
T_EMB = .85
def _embate():
    """¡Tablazo! Se recoge detrás de la tabla y empuja con el hombro."""
    a = GS(cadera=(-.020, -.180, -.100), giro=(8, -2, 0), torso=(12, 14, 0), cabeza=(4, -8, 0), pieI=pie(-.085, 0, -.250, 0, -46), **escudo((.580, .840, .420), (.32, .05, .95), (.04, 1, -.06), d=(-.60, -.10, .80)), **espada((-.620, 1.000, -.160), (-.30, .70, -.64), (.6, 0, .7), polo=(1.0, -.1, -.6)), **FUERZA); g = GS(raiz=(0, 0, .050), cadera=(.030, -.170, .180), giro=(16, -28, 0), torso=(15, -22, 0), cabeza=(-6, 28, -4), pieD=pie(.055, 0, .500, 0, 8), pieI=pie(-.085, 0, -.240, 50, -30), **escudo((.230, .960, 1.080), (.02, .14, .99), (.04, 1, -.16), d=(-.35, .15, .92), polo=(1.0, .10, -.4)), **espada((-.660, 1.120, -.240), (-.40, .68, -.61), (.6, 0, .7), polo=(1.0, .1, -.6)), **{**FUERZA, 'grune': (1, 1)}, boca=28, gola=.35, orejaD=(0, 14, 0), orejaI=(0, 14, 0))
    return claves([(0, G0_()), (.105, a), (.205, g), (.360, con(g, cadera=(.030, -.165, .170), boca=9)), (.600, GS(cadera=(0, -.130, .030))), (T_EMB, G0_())])
def fx_embate(t, W, pos): return gotas(t, .200, V(.20, .60, 1.35), 10, .8, .50, alto=.7, hacia=(0, 0, .7))
FIRME = dict(c=(.080, .780, .960), N=(.02, .04, 1), U=(0, 1, -.05), d=(-.75, -.05, .65))
T_MUR = 1.70
def _muro():
    """Nadie pasa: la tabla al frente, las patas bien puestas y un ojo que asoma por el canto."""
    m1 = GS(cadera=(0, -.330, -.050), giro=(4, 0, 0), torso=(6, 0, 0), cabeza=(6, 0, 0), pieD=pie(.110, 0, .180, 0, 22), pieI=pie(-.110, 0, -.160, 6, -34), **escudo(**FIRME), **espada((-.560, .840, .180), (-.18, .96, .20), (.3, 0, 1), polo=(1.0, -.2, -.6)), **FUERZA); as_ = con(m1, cadera=(.110, -.300, -.040), torso=(5, 0, -8), cabeza=(2, -12, 10), cejaD=.10, cejaI=.02, cenoD=0, cenoI=4, parpadoD=-.02, parpadoI=.05, pupila=.5)
    def suma(p, t):
        for c_ in (.42, .62): k = campana(t, c_, .07); mas(p, cadera=(0, 0, -.030*k), manoD=mm(0, 0, -.030*k), torso=(2*k, 0, 0))
    return claves([(0, G0_()), (.090, con(m1, cadera=(0, -.140, .020))), (.190, m1), (.78, m1), (.98, as_), (1.32, as_), (T_MUR, G0_())], suma=suma)
def fx_muro(t, W, pos): return junta(polvo(t, .185, V(.05, .05, .90), 6, .9, .45, base=0, abre=.55), {f'Destello{i}': (V(.10 + .30*(i - .5), 1.0 - .3*i, .98), rz(i), 1.6*nace(u, .2, .5)) for i, t0 in enumerate((.42, .62)) for u in ((t - t0)/.22,) if 0 < u < 1})
T_CUB = 1.35
def _cubrir():
    """Llega de un salto y mete la tabla entre el amigo y el golpe. «Detrás de mí.»"""
    a = AI_G(raiz=(0, .100, 0), giro=(12, 0, 0), torso=(8, 0, 0), **escudo((.700, 1.060, .420), (.60, .10, .79), (-.10, 1, -.06)), **FUERZA); g = GS(cadera=(.040, -.270, .040), giro=(12, -30, 0), torso=(12, -14, 0), cabeza=(-2, 40, 4), pieD=pie(.120, 0, .330, 0, 20), pieI=pie(-.100, 0, -.190, 10, -44), **escudo((.330, .840, .830), (.10, .05, .99), (.02, 1, -.05), d=(-.60, 0, .80)), **espada((-.660, .930, -.020), (-.40, .88, -.25), (.3, 0, 1), polo=(1.0, 0, -.7)), **FUERZA, boca=18); m_ = con(g, cadera=(.030, -.230, .030), cabeza=(-6, 62, 8), **{**TIERNO, 'boca': 12, 'grune': (0, 0)})
    return claves([(0, G0_()), (.080, a), (.200, a), (.300, g), (.480, g), (.700, m_), (1.02, m_), (T_CUB, G0_())])
def fx_cubrir(t, W, pos): return polvo(t, .295, V(.20, .05, .40), 6, .9, .45, abre=.55)
F_PTA = plantada((.060, .700, .860), (0, .03, 1), (0, 1, -.03))
T_FOR = 1.75
def _fortin():
    """Clava la tabla en la arena como quien pone la sombrilla: aquí se está bien. Y llama a todos con la mano."""
    a = GS(raiz=(0, .030, 0), cadera=(0, .000, -.020), giro=(-5, 0, 0), torso=(-12, 0, 0), cabeza=(-6, 0, 0), pieD=pie(.090, .060, .120, 0, 20, 12), pieI=pie(-.090, 0, -.120, 16, -30), **escudo((.300, 1.250, .700), (.05, .08, 1), (0, 1, -.08), d=(-.35, .55, .75), polo=(1.0, .1, -.5)), **espada((-.640, 1.080, .180), (-.18, .97, .14), (.3, 0, 1), polo=(1.0, -.1, -.6)), **FUERZA, boca=12); g = GS(cadera=(0, -.270, .030), giro=(16, 0, 0), torso=(20, 0, 0), cabeza=(-6, 0, 0), pieD=pie(.110, 0, .160, 0, 24), pieI=pie(-.110, 0, -.120, 8, -34), **escudo((.060, .700, .860), (0, .03, 1), (0, 1, -.03), d=(-.75, -.20, .62)), pta=F_PTA, **espada((-.580, .860, .260), (-.16, .97, .20), (.3, 0, 1), polo=(1.0, -.2, -.6)), **{**FUERZA, 'grune': (.8, .8)}, boca=22, gola=.3)
    l = GS(pta=F_PTA, cadera=(.020, -.040, 0), giro=(0, -8, 0), torso=(-6, 0, -4), cabeza=(-6, 6, -8), manoD=palma('D', (.700, 1.560, .240), (.20, .96, .10), (0, .1, 1), .05, 'T', polo=(1.0, -.4, -.3)), **espada((-.640, .930, .280), (-.06, 1, .02), (.3, 0, 1), polo=(1.0, -.4, -.6)), **{**FELIZ, 'grune': (0, 0)})
    def suma(p, t): k = tramo(t, .62, 1.24, .10, .12); w = math.sin(TAU*(t - .62)*2.6)*k; q = p['manoD']; R = rx(math.radians(26*w)); q[3:6], q[6:9] = R @ q[3:6], R @ q[6:9]; menea(p, t, k, 3.0, 28, 3)
    return claves([(0, G0_()), (.100, a), (.190, g), (.320, con(g, cadera=(0, -.250, .025), boca=8)), (.62, l), (1.24, l), (1.46, GS(pta=(1, *F_PTA[1:]), manoD=escudo((.060, .700, .860), (0, .03, 1), (0, 1, -.03), d=(-.75, -.20, .62))['manoD'], asa=escudo((.060, .700, .860), (0, .03, 1), (0, 1, -.03), d=(-.75, -.20, .62))['asa'], cadera=(0, -.200, .020), torso=(14, 0, 0))), (1.50, GS(pta=(0, *F_PTA[1:]), **escudo((.080, .720, .850), (0, .03, 1), (0, 1, -.03), d=(-.75, -.20, .62)), cadera=(0, -.190, .020), torso=(13, 0, 0))), (T_FOR, G0_())], suma=suma)
def fx_fortin(t, W, pos): return junta(polvo(t, .185, V(.06, .05, .90), 6, .9, .45, abre=.5), gotas(t, .19, V(.06, .05, .95), 8, .9, .55))
T_BAN = 1.70
def _bandera():
    """Clava la lanza y se cuadra a su lado, el pecho afuera: ahí está la bandera, aquí nos juntamos."""
    a = GS(raiz=(0, .040, 0), cadera=(0, .010, -.020), giro=(-5, 0, 0), torso=(-13, 0, 0), cabeza=(-10, 0, 0), pieD=pie(.080, .070, .120, 0, 18, 12), pieI=pie(-.080, 0, -.110, 18, -30), **escudo((.760, .900, .180), (.86, .03, .50), (-.06, 1, -.02), polo=(.45, -.2, -1.0)), **espada((-.300, 1.480, .420), (-.02, 1, .03), (.3, 0, 1), polo=(1.0, 0, -.4)), **FUERZA, boca=14); g = GS(cadera=(0, -.210, .010), giro=(11, 0, 0), torso=(14, 0, 0), cabeza=(-4, 0, 0), pieD=pie(.095, 0, .140, 0, 22), pieI=pie(-.095, 0, -.110, 0, -30), **escudo((.780, .820, .160), (.88, .03, .47), (-.06, 1, -.02), polo=(.45, -.2, -1.0)), **espada((-.300, .910, .600), (0, 1, .01), (.3, 0, 1), polo=(1.0, -.3, -.5)), **{**FUERZA, 'grune': (.9, .9)}, boca=24, gola=.3)
    o = GS(cadera=(0, .010, .000), giro=(-3, 0, 0), torso=(-13, 0, 0), cabeza=(-12, 0, 0), pieD=pie(.070, 0, .080, 0, 24), pieI=pie(-.070, 0, -.060, 0, -28), **escudo((.780, .840, .160), (.88, .03, .47), (-.06, 1, -.02), polo=(.45, -.2, -1.0)), **espada((-.300, .910, .600), (0, 1, .01), (.3, 0, 1), polo=(1.0, -.3, -.5)), viento=1.4, gola=.25, boca=8, lengua=(0, 0), sonrie=(1, 1), parpadoD=.25, parpadoI=.25, cenoD=6, cenoI=6, colaF=(.9, 0, 0, 0)); l = con(o, cabeza=(-20, 0, 0), boca=32, sonrie=(.4, .4), asoma=(.02, .02))
    def suma(p, t): menea(p, t, .7*tramo(t, .45, 1.5, .1, .1), 2.6, 30, 0)
    return claves([(0, G0_()), (.095, a), (.185, g), (.300, con(g, cadera=(0, -.190, .008), boca=8)), (.560, o), (.760, o), (.840, l), (.960, l), (1.060, o), (1.300, o), (T_BAN, G0_())], suma=suma)
def fx_bandera(t, W, pos): return polvo(t, .180, V(-.30, .05, .60), 6, .8, .45, abre=.5)

# ------------------------------------------------------------------------------ silbato
T_SIL = 1.25
def _silbato():
    """¡Piiii! Se lleva el silbato a la boca, se le inflan los cachetes, y señala: ¡tú, afuera del agua!"""
    P_ = plantada((.820, .700, .180), (.70, .03, .71), (-.05, 1, -.04)); a = GS(pta=P_, cadera=(0, -.060, 0), giro=(0, -8, 0), torso=(-5, 0, 0), cabeza=(-8, 6, 0), manoD=palma('D', (.130, 1.440, .700), (-.60, .75, .10), (-.2, .1, -1), .72, 'C', polo=(1.0, -.6, -.2)), **espada((-.640, .930, .260), (-.06, 1, .02), (.3, 0, 1), polo=(1.0, -.4, -.6)), **FUERZA); g = con(a, cadera=(.010, -.110, .050), giro=(6, -6, 0), torso=(8, 0, 0), cabeza=(2, 4, 0), pieD=pie(.080, 0, .240, 0, 16), boca=1, sonrie=(-.5, -.5), parpadoD=.60, parpadoI=.60, rubor=1.0, grune=(0, 0), gola=.35, orejaD=(0, -30, 0), orejaI=(0, -30, 0)); s = GS(pta=P_, cadera=(.020, -.100, .060), giro=(6, -14, 0), torso=(8, -8, 0), cabeza=(0, 14, -3), pieD=pie(.080, 0, .260, 0, 16), manoD=palma('D', (.420, 1.260, .860), (-.05, .10, .99), (-.6, -.8, 0), .55, 'R', polo=(1.0, -.4, -.3)), **espada((-.640, .930, .260), (-.06, 1, .02), (.3, 0, 1), polo=(1.0, -.4, -.6)), **FUERZA, boca=16)
    def suma(p, t): k = tramo(t, .14, .46, .03, .05); mas(p, cabeza=(1.2*k*math.sin(TAU*t*19), 0, 1.4*k*math.sin(TAU*t*16)), manoD=mm(0, .004*k*math.sin(TAU*t*19), 0))
    return claves([(0, G0_()), (.090, a), (.150, g), (.460, g), (.640, s), (.920, s), (1.02, con(GS(), pta=(1, *P_[1:]), **escudo((.820, .700, .180), (.70, .03, .71), (-.05, 1, -.04)))), (1.05, con(GS(), pta=(0, *P_[1:]), **escudo((.810, .710, .190), (.69, .03, .72), (-.05, 1, -.04)))), (T_SIL, G0_())], suma=suma)
def fx_silbato(t, W, pos): c = en_cab(W, pos, 0, -.13, .66); return {f'Onda{i}': (c + V(0, -.02, .10 + .95*u), rz(TAU*i/3 + k), V(1, 1, .8)*(1.0 + 2.4*u)*nace(u, .10, .5)) for i in range(3) for k in range(2) for u in ((t - .14 - .10*i - .32*k)/.40,) if 0 < u < 1}
T_CAG = 1.00
def _persecucion():
    """¡Voy! La tabla por delante, la cabeza baja y las patas a todo lo que dan. El juego lo corre seis bloques."""
    E_P = escudo((.300, .760, 1.000), (.08, .16, .98), (0, 1, -.16), d=(-.65, 0, .76)); L_ = espada((-.600, .900, -.120), (-.10, .10, .99), (0, 1, 0), d=(.10, -.80, .30), polo=(1.0, -.1, -.8)); a = GS(cadera=(0, -.230, -.070), giro=(22, -4, 0), torso=(14, 0, 0), cabeza=(-4, 0, 0), pieD=pie(.060, 0, .190, 0, 10), pieI=pie(-.080, 0, -.260, 34, -34), **E_P, **L_, **FUERZA, boca=12); c1 = GS(cadera=(0, -.170, .050), giro=(24, -4, 0), torso=(9, 0, 0), cabeza=(0, 0, 0), pieD=pie(.060, .060, .400, 0, 10, -14), pieI=pie(-.080, .130, -.380, 0, -20, 56), **E_P, **L_, **FUERZA, boca=22, gola=.2, colaF=(0, 0, 0, 1), orejaD=(30, -46, 0), orejaI=(30, -46, 0), viento=2.2, tela=(.45, 56)); c2 = con(c1, cadera=(0, -.130, .050), pieD=pie(.060, .150, -.360, 0, 10, 60), pieI=pie(-.080, .050, .380, 0, -20, -14)); g = GS(raiz=(0, 0, .040), cadera=(0, -.210, .170), giro=(17, -8, 0), torso=(9, -4, 0), cabeza=(-6, 8, 0), pieD=pie(.070, 0, .440, 0, 10), pieI=pie(-.085, 0, -.180, 36, -36), **escudo((.230, .930, 1.090), (0, .14, .99), (0, 1, -.16), d=(-.35, .10, .93), polo=(1.0, 0, -.4)), **L_, **{**FUERZA, 'grune': (1, 1)}, boca=28, gola=.4)
    return claves([(0, G0_()), (.050, a), (.125, c1), (.220, c2), (.310, con(c1, pieD=pie(.060, .03, .400, 0, 10, -8))), (.400, g), (.540, g), (T_CAG, G0_())])
def fx_persecucion(t, W, pos):
    k = tramo(t, .05, .58, .05, .12); return {} if k < .01 else {f'Polvo{i}': (V(sg*(.20 + .35*u), .06 + .35*u, .10 - 1.2*u), ry(i + 3*u), 1.2*k*nace(u, .15, .45)) for i in range(8) for u in ((t*3.2 + i/8) % 1.0,) for sg in (1 if i % 2 else -1,)}
T_ESO = 1.10
def _esposas():
    """El lazo del salvavidas: lo hace girar una vez y lo lanza por abajo."""
    P_ = (1, -.720, .905, .080, -.03, 1, 0, .3, 0, 1); a = GS(espL=P_, cadera=(-.030, -.130, -.050), giro=(2, -40, 0), torso=(3, -14, 4), cabeza=(2, 38, -2), manoI=palma('I', (-.600, 1.080, -.300), (-.25, .30, -.92), (.4, -.9, 0), .65, 'R', polo=(1.0, .1, -.8)), **FUERZA); g = GS(espL=P_, cadera=(.020, -.150, .100), giro=(8, 6, 0), torso=(12, 12, -2), cabeza=(0, -10, 0), pieD=pie(.055, 0, .360, 0, 10), pieI=pie(-.080, 0, -.200, 44, -30), manoI=palma('I', (-.080, 1.160, .800), (.10, .20, .97), (0, -.95, .2), .05, 'R', polo=(1.0, -.4, -.4)), **escudo((.760, .860, .260), (.80, .03, .60), (-.05, 1, -.02), polo=(.45, -.2, -1.0)), **{**FUERZA, 'grune': (.8, .8)}, boca=20); t_ = con(g, cadera=(.010, -.140, .010), torso=(2, -6, 2), giro=(2, -14, 0), manoI=puño('I', (-.280, 1.020, .460), (.2, .75, -.6), (.3, .3, .9), 'R', polo=(1.0, -.2, -.6)), boca=10)
    return claves([(0, G0_()), (.020, GS(espL=(0, *P_[1:]))), (.050, con(a, manoI=G0_()['manoI'])), (.110, a), (.195, g), (.340, g), (.500, t_), (.700, t_), (.900, GS(espL=P_, manoI=espada(P_[1:4], P_[4:7], (.3, 0, 1), polo=(1.0, -.3, -.7))['manoI'])), (.930, GS(espL=(0, *P_[1:]), **espada(P_[1:4], P_[4:7], (.3, 0, 1), polo=(1.0, -.3, -.7)))), (T_ESO, G0_())])
T_RED = 1.45
def _redada():
    """Da una vuelta entera ladrando a los cuatro lados: ¡todos quietos! Y cierra con un golpe de la lanza en el suelo."""
    LA = {**escudo((.760, .860, .260), (.80, .03, .60), (-.05, 1, -.02), polo=(.45, -.2, -1.0)), **espada((-.620, 1.060, .260), (-.20, .96, .18), (.3, 0, 1), polo=(1.0, -.2, -.6))}; a = lambda g, f=0: GS(raiz_g=(0, g, 0), raiz=(0, .050, 0), cadera=(0, -.060, 0), giro=(6, 0, 0), torso=(8, 0, 0), cabeza=(-10, 0, 0), pieD=pie(.080, .070 if f else 0, .100, 0, 22), pieI=pie(-.080, 0 if f else .070, -.080, 0, -28), **LA, **FUERZA, boca=30, gola=.45, asoma=(.03, .01), orejaD=(0, -34, 0), orejaI=(0, -34, 0)); b = lambda g: con(a(g), raiz=(0, 0, 0), cadera=(0, -.150, 0), boca=6, pieD=pie(.080, 0, .100, 0, 22), pieI=pie(-.080, 0, -.080, 0, -28), orejaD=(0, 8, 0), orejaI=(0, 8, 0)); z = GS(raiz_g=(0, 360, 0), cadera=(0, -.220, .010), giro=(12, 0, 0), torso=(15, 0, 0), cabeza=(-6, 0, 0), pieD=pie(.095, 0, .140, 0, 22), pieI=pie(-.095, 0, -.110, 0, -30), **LA, **{**FUERZA, 'grune': (1, 1)}, boca=26, gola=.5); z = con(z, **espada((-.560, .890, .420), (-.04, 1, .04), (.3, 0, 1), polo=(1.0, -.3, -.5))); f = G0_(); f['raiz_g'][1] = 360
    return claves([(0, G0_()), (.070, a(45)), (.160, b(120)), (.260, a(165, 1)), (.360, b(240)), (.460, a(285)), (.560, b(360)), (.700, con(a(360), pieI=pie(-.080, .070, -.080, 0, -28))), (.790, z), (1.02, con(z, boca=8, cadera=(0, -.200, .010))), (T_RED, f)])
def fx_redada(t, W, pos): return junta(*[polvo(t, t0, V(math.sin(g)*.30, .05, math.cos(g)*.30), 2, .8, .40, base=2*i, abre=.5) for i, (t0, g) in enumerate(((.155, 2.1), (.355, 4.2), (.555, 0)))], polvo(t, .785, V(-.55, .05, .42), 2, 1.1, .45, base=6, abre=.55))
T_ARR = 1.35
def _arresto():
    """«Quieto.» La palma adelante, la lanza que apunta y la mirada de papá. Es la única vez que da un poco de miedo."""
    P_ = plantada((.860, .700, .120), (.76, .03, .65), (-.05, 1, -.04)); g = GS(pta=P_, cadera=(.010, -.130, .070), giro=(6, -14, 0), torso=(8, -10, 0), cabeza=(6, 18, 0), pieD=pie(.060, 0, .310, 0, 12), pieI=pie(-.080, 0, -.190, 24, -34), manoD=palma('D', (.300, 1.200, .840), (.02, .98, .18), (0, -.15, .99), -.02, 'R', polo=(1.0, -.4, -.2)), **espada((-.560, 1.060, -.080), (.18, .02, .98), (0, 1, 0), d=(.1, -.6, .7), polo=(1.0, .05, -.7)), **FUERZA, boca=18, gola=.35, orejaD=(0, 12, 0), orejaI=(0, 12, 0)); s = con(g, boca=0, cabeza=(9, 18, 0), parpadoD=.36, parpadoI=.36, cenoD=20, cenoI=20)
    return claves([(0, G0_()), (.020, con(G0_(), **escudo((.700, .760, .400), (.50, .03, .86), (-.04, 1, -.04)))), (.080, con(g, manoD=palma('D', (.500, 1.000, .480), (.1, .8, .5), (-.3, 0, .9), .1, 'R'), cadera=(0, -.110, -.030), torso=(0, 0, 0))), (.180, g), (.360, s), (.860, s), (1.06, con(GS(), pta=(1, *P_[1:]), **escudo((.860, .700, .120), (.76, .03, .65), (-.05, 1, -.04)))), (1.09, con(GS(), pta=(0, *P_[1:]), **escudo((.850, .710, .130), (.75, .03, .66), (-.05, 1, -.04)))), (T_ARR, G0_())])
def _impacto_fuerte_g(): return PE.impacto_fuerte(GS, G0_, **escudo((.660, .800, .420), (.46, .02, .89), (.10, 1, -.02)), **espada((-.660, .920, .080), (-.50, .60, .62), (0, 0, 1), polo=(1.0, -.2, -.6)))

def clips():
    GG = ('g', 'g')
    return [('Guardia_g_loop', T_GUA, p_guardia_g, None, 30, '-'), ('Caminar_g_loop', T_CAM, p_caminar_g, None, 30, '-'), ('Correr_g_loop', T_COR, p_correr_g, None, 30, '-'), ('Salto_g', T_SAL, p_salto_g(), None, 30, '-'), ('Aire_g_loop', T_AIR, p_aire_g, None, 30, '-'), ('Aterriza_g', T_ATE, p_aterriza_g(), fx_aterriza, 60, ('-', 'I')), ('Monta_g_loop', T_MON*2, p_monta_g, None, 30, '-'), ('Monta_corre_g_loop', .56, p_monta_corre_g, None, 30, '-'),
            ('Impacto_g', PE.T_IMP, PE.impacto(GS, G0_), None, 60, GG), ('Impacto_fuerte_g', PE.T_IMF, _impacto_fuerte_g(), None, 60, GG), ('Ataque1_g', TG, _ataque1(), None, 60, GG), ('Ataque2_g', TG, _ataque2(), None, 60, GG), ('Ataque3_g', TG, _ataque3(), fx_ataque3, 60, GG),
            ('Estocada', T_EST, _estocada(), None, 60, GG), ('Barrido', T_BAR, _barrido(), fx_barrido, 60, GG), ('Lanzar', T_LAN, _lanzar(), fx_lanzar, 60, GG), ('Embate', T_EMB, _embate(), fx_embate, 60, GG), ('Muro', T_MUR, _muro(), fx_muro, 30, GG), ('Cubrir', T_CUB, _cubrir(), fx_cubrir, 60, GG), ('Fortin', T_FOR, _fortin(), fx_fortin, 60, GG), ('Bandera', T_BAN, _bandera(), fx_bandera, 60, GG),
            ('Silbato', T_SIL, _silbato(), fx_silbato, 60, GG), ('Persecucion', T_CAG, _persecucion(), fx_persecucion, 60, GG), ('Esposas', T_ESO, _esposas(), None, 60, GG), ('Redada', T_RED, _redada(), fx_redada, 60, GG), ('Arresto', T_ARR, _arresto(), None, 60, GG)]
