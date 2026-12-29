"""El Mastín tibetano jugable, de Paladín: un gesto propio para cada una de sus habilidades (herramientas/paladin_datos.py). Portazo y Provocar están en mastin_tibetano_pelea.py,
con los golpes normales; ahí mismo quedan guardados los gestos de cuando era Tanque.

Los segundos salen del juego (lanzador.gd, golpe_arma.gd, paladin.gd): la Puerta voladora sale del brazo a los 0,30 y le vuelve a los 1,29; los Cinco portazos entran a los 0,20 y
después cada 0,26; el Mazazo en cruz, a los 0,20 y 0,42; el Pisotón, a los 0,35; la Gran cruz late a los 0,55 y después cada 0,35; la cumbre cae a los 1,10; el Canto tiene una
estrofa cada 1,5 desde los 0,60. Las demás, en el acto.

Quién es, peleando así: el cuidador de un refugio. No tiene un arma sagrada, tiene su puerta, su farol y una cuerda, y se los toma muy en serio.
"""
from mastin_tibetano_clips import *
import mastin_tibetano_clips as C
from mastin_tibetano_pelea import copos, nevada, rocas, suelo_maza, B_PTA, T_BAS, _bastion, fx_bastion

ABRE = escudo                                                                                                           # (la puerta se pide por su centro, su cara y su arriba)
def LADO_(**k): return ABRE((1.030, .925, .150), (.88, .02, .47), (-.06, 1, -.02), polo=(.35, -.20, -1.0), **k)                                  # la puerta a un costado, fuera del camino
ATRAS = dict(Q=(-.780, 1.150, -.120), eje=(-.52, .70, -.49), filo=(.6, 0, .7), polo=(1.0, 0, -.6))                                              # la maza atrás, esperando
def punta(p, u=.66, dx=0.0):
    """Dónde queda la cabeza de la maza en la postura p (sin contar lo que el brazo no alcance)."""
    e = E_['e']; q = p['manoI']; a, d = uni(q[3:6]), uni(q[6:9]); RM = M_(a, cruz(d, a)) @ e.ma['I']['M'].T; return q[:3] + RM @ e.agarre['I'] + a*(u + float(p['desliza'][0])) + d*dx

# ------------------------------------------------------------------------------ escudo
T_VOL, SALE, LLEGA = 1.75, .30, 1.29
def _voladora():
    """La lanza de revés, como un plato: se enrosca, la suelta acostada y se queda mirando. Vuelve, le pega en el brazo y lo hace retroceder medio paso. «Buena puerta.»"""
    M = lambda q=1.0: espada((-.860, 1.200, -.200), (-.66, .62, -.42), (.6, 0, .7), polo=(1.0, 0, -.6))
    a = GU(cadera=(-.050, -.235, -.070), giro=(9, -66, 2), torso=(12, -30, 5), cabeza=(4, -6, 0), pieD=pie(.060, 0, .260, 0, -4), pieI=pie(-.110, 0, -.240, 0, -58), **ABRE((-.020, 1.010, 1.150), (.10, .70, .71), (-.97, .12, .02), d=(-.80, -.12, .59), polo=(1.0, -.30, 0)),
           **espada((-.900, 1.050, -.300), (-.70, .30, -.64), (0, 1, .3), polo=(1.0, -.1, -.6)), grune=(.7, .8), parpadoD=.40, parpadoI=.40)
    b = GU(cadera=(.020, -.200, .090), giro=(10, -22, 0), torso=(12, -4, 0), cabeza=(-7, 0, 0), pieD=pie(.065, 0, .420, 0, 6), pieI=pie(-.110, 0, -.240, 24, -44), **ABRE((.280, 1.000, 1.520), (.04, .92, .40), (-.95, -.02, .10), d=(-.10, .02, 1), polo=(1.0, -.15, -.2)), **M(), grune=(1, 1), boca=18)
    g = GU(raiz=(0, 0, .040), cadera=(.060, -.175, .185), giro=(11, 16, -2), torso=(12, 26, -5), cabeza=(-4, 0, 0), pieD=pie(.065, 0, .520, 0, 8), pieI=pie(-.110, 0, -.240, 54, -34), **ABRE((.600, 1.080, 1.600), (-.04, .98, .16), (-.80, -.05, .60), d=(.30, .06, .95), polo=(1.0, -.10, -.4)), **M(), grune=(1, 1),
           boca=30, gola=.35, orejaD=(-8, -30, 0), orejaI=(-8, -30, 0))
    s = con(g, cadera=(.060, -.165, .150), giro=(7, 22, -2), torso=(7, 28, -5), manoD=palma('D', (.980, 1.260, .980), (.62, .22, .75), (.10, -.95, .20), .16, polo=(1.0, -.2, -.5)), boca=6, grune=(.2, .2), gola=.2)
    m = GU(cadera=(.010, -.110, .040), giro=(1, -6, 0), torso=(-3, 6, 0), cabeza=(-6, 0, 3), pieD=pie(.065, 0, .360, 0, 12), pieI=pie(-.110, 0, -.180, 10, -34), manoD=palma('D', (.860, 1.060, .640), (.40, .30, .86), (-.30, -.80, .40), .30, polo=(1.0, -.4, -.5)), **espada((-.720, 1.030, .260), (-.44, .88, .16), (.6, 0, .8), polo=(1.0, -.2, -.5)),
           sonrie=(.55, .20), grune=(0, 0), parpadoD=.26, parpadoI=.34, cenoD=4, cenoI=2, cejaD=.06, gola=.10)
    q = GU(cadera=(.030, -.190, .090), giro=(8, -14, 0), torso=(8, 2, 0), cabeza=(-2, 0, 0), pieD=pie(.065, 0, .380, 0, 10), pieI=pie(-.110, 0, -.230, 16, -38), manoD=palma('D', (.560, 1.240, 1.020), (.10, .74, .66), (-.10, -.62, .78), .06, polo=(1.0, -.4, -.3)), **M(), grune=(.5, .5), parpadoD=.18, parpadoI=.18, boca=8)
    h = GU(raiz=(0, 0, -.030), cadera=(-.040, -.230, -.170), giro=(-2, -34, 0), torso=(-6, 6, 4), cabeza=(4, 2, 4), pieD=pie(.060, 0, .260, 0, 8), pieI=pie(-.110, 0, -.330, 0, -44), **ABRE((.560, 1.020, .860), (.16, .10, .98), (.06, 1, -.12), d=(-.30, .20, .93), polo=(1.0, -.1, -.5)), **M(), parpadoD=.80, parpadoI=.80, cenoD=16, cenoI=16, grune=(1, 1), boca=10,
           gola=.45, orejaD=(0, -34, 0), orejaI=(0, -34, 0))
    return claves([(0, G0()), (.150, a), (.235, b), (SALE, g), (.430, s), (.680, m), (1.000, m), (1.180, q), (LLEGA, con(q, **ABRE((.560, 1.080, 1.060), (.10, .20, .97), (.10, .98, -.20), d=(-.12, .30, .95), polo=(1.0, -.2, -.4)))), (1.345, h), (1.480, con(h, cadera=(-.030, -.180, -.090), boca=0)), (T_VOL, G0())])
def fx_voladora(t, W, pos): return junta(polvo(t, SALE, V(.10, .05, .55), 3, .8, .40, base=0, abre=.5), polvo(t, LLEGA + .02, V(-.10, .05, -.30), 4, .8, .45, base=3, abre=.5))
T_TRA = 1.30
def _tranca():
    """Cierra la puerta de un golpe y le cruza la maza por detrás, de tranca: ¡CLAC! La prueba con el hombro. No pasa nadie."""
    a = GU(cadera=(-.040, -.120, -.060), giro=(0, -34, 0), torso=(-2, -8, 0), cabeza=(-2, 4, 0), pieD=pie(.100, 0, .200, 0, 16), pieI=pie(-.120, 0, -.190, 0, -38), **ABRE((.700, .960, .640), (.70, .03, .71), (0, 1, -.03)), **espada((-.740, 1.020, .400), (-.62, -.20, .76), (0, 1, 0), d=(.55, .10, .83), polo=(1.0, -.3, -.5)), grune=(.5, .6))
    g = GU(cadera=(0, -.215, -.010), giro=(10, -4, 0), torso=(13, 0, 0), cabeza=(6, 0, 0), pieD=pie(.130, 0, .230, 0, 18), pieI=pie(-.140, 0, -.200, 6, -34), **ABRE((.080, .880, 1.090), (.02, .03, 1), (0, 1, -.03), d=(-.62, -.10, .78), polo=(1.0, -.35, -.3)), **espada((-.500, 1.060, .760), (.99, .03, .10), (0, 1, 0), d=(.35, .10, .93), polo=(1.0, -.35, -.3)), grune=(1, 1),
           boca=16, gola=.35, cenoD=16, cenoI=16)
    u = con(g, cadera=(.020, -.235, .050), giro=(14, -8, 0), torso=(16, -6, 0), boca=2, grune=(.4, .4), parpadoD=.72, parpadoI=.72); o = con(g, cadera=(.030, -.250, -.020), cabeza=(2, -3, 0), boca=0, grune=(0, 0), cenoD=2, cenoI=2, cejaD=.07, cejaI=.07, parpadoD=.05, parpadoI=.05, gola=.1)
    def suma(p, t): p['toca'][0] += 42*campana(t, .245, .06) + 14*campana(t, .52, .05)
    return claves([(0, G0()), (.120, a), (.215, g), (.330, con(g, boca=4)), (.420, con(g, cadera=(0, -.200, -.040), boca=0)), (.500, u), (.620, con(g, boca=0)), (.760, o), (.960, con(o, mirada=(8, 0))), (T_TRA, G0())], suma=suma)
def fx_tranca(t, W, pos): return junta(polvo(t, .205, V(.10, .05, .95), 6, .8, .45, base=0, abre=.55), polvo(t, .49, V(.05, .05, 1.0), 2, .6, .35, base=6, abre=.4))
T_ALD = 1.20
def _aldabazo():
    """Le muestra la cara de oro: la argolla se levanta sola y golpea, ¡TOC!, y él pone la misma cara que la aldaba."""
    a = GU(cadera=(-.030, -.170, -.090), giro=(2, -20, 0), torso=(-4, 8, 0), cabeza=(2, 0, 0), pieD=pie(.080, 0, .200, 0, 10), pieI=pie(-.120, 0, -.230, 0, -40), **ABRE((.500, 1.090, .780), (.16, -.04, .98), (.04, 1, .02), d=(-.30, .16, .94), polo=(1.0, -.1, -.5)), **espada(**ATRAS), grune=(.6, .6), boca=8, toca=20)
    g = GU(raiz=(0, 0, .030), cadera=(.030, -.170, .130), giro=(10, -20, 0), torso=(9, -8, 0), cabeza=(-8, 0, 0), pieD=pie(.080, 0, .420, 0, 10), pieI=pie(-.120, 0, -.230, 34, -34), **ABRE((.340, 1.030, 1.300), (.03, .13, .99), (.02, 1, -.13), d=(-.10, .12, .99), polo=(1.0, 0, -.4)), **espada(**ATRAS), grune=(1, 1), boca=34, gola=.7,
           cenoD=18, cenoI=18, parpadoD=.16, parpadoI=.16, orejaD=(-6, -26, 0), orejaI=(-6, -26, 0), lengua=(0, 0))
    def suma(p, t):
        p['toca'][0] = 96*suave(min(1, max(0, (t - .02)/.17))) if t < .235 else 96*max(0.0, 1 - ((t - .235)/.040)**2) if t < .275 else 34*campana(t, .345, .075) + 12*campana(t, .45, .05); k = tramo(t, .27, .70, .03, .20); mas(p, manoD=mm(.004*k*math.sin(TAU*t*27), .006*k*math.sin(TAU*t*31), 0), boca=2.5*k*math.sin(TAU*t*13), gola=.05*k*math.sin(TAU*t*11))
    return claves([(0, G0()), (.130, a), (.200, con(a, cadera=(-.030, -.180, -.100))), (.285, g), (.640, con(g, cadera=(.030, -.160, .110), boca=28)), (.860, GU(cadera=(.005, -.150, .040), giro=(6, -24, 0), torso=(8, -8, 0), grune=(.5, .5), boca=2)), (T_ALD, G0())], suma=suma)
def fx_aldabazo(t, W, pos): return polvo(t, .275, V(.20, .05, .80), 5, .9, .45, base=0, abre=.5)
T_CIN = 1.98
def _cinco():
    """Cinco portazos seguidos: de frente, de un lado, del otro, desde abajo y de lleno. Cada uno sale del anterior; el último lo entierra."""
    M = lambda: espada((-.820, 1.180, -.220), (-.58, .66, -.48), (.6, 0, .7), polo=(1.0, 0, -.6)); P = dict(grune=(1, 1), orejaD=(-8, -28, 0), orejaI=(-8, -28, 0))
    a = GU(cadera=(-.030, -.210, -.100), giro=(8, -6, 0), torso=(12, 14, 0), cabeza=(4, -4, 0), pieD=pie(.060, 0, .200, 0, 8), pieI=pie(-.110, 0, -.260, 0, -46), **ABRE((.720, .920, .430), (.32, .05, .95), (.05, 1, -.06), d=(-.40, -.20, .90)), **M(), grune=(.8, .9))
    g1 = GU(raiz=(0, 0, .040), cadera=(.035, -.190, .170), giro=(14, -30, 0), torso=(14, -22, 0), cabeza=(-3, 6, -4), pieD=pie(.070, 0, .500, 0, 8), pieI=pie(-.115, 0, -.250, 46, -32), **ABRE((.250, .990, 1.430), (.02, .12, .99), (.03, 1, -.14), d=(-.05, .08, 1), polo=(1.0, .10, -.4)), **M(), boca=26, gola=.35, **P)
    c1 = GU(raiz=(0, 0, .050), cadera=(.060, -.200, .080), giro=(8, 12, -2), torso=(8, 20, -4), cabeza=(0, 0, 2), pieD=pie(.075, 0, .470, 0, 12), pieI=pie(-.120, 0, -.220, 20, -34), **ABRE((.900, 1.010, .900), (.62, .04, .78), (0, 1, -.04), d=(.20, .05, .98), polo=(1.0, 0, -.6)), **M(), boca=10, **P)
    g2 = GU(raiz=(0, 0, .070), cadera=(-.020, -.200, .160), giro=(12, -52, 2), torso=(12, -28, 4), cabeza=(-2, 8, -5), pieD=pie(.075, 0, .500, 0, 0), pieI=pie(-.120, 0, -.230, 46, -46), **ABRE((-.060, .960, 1.390), (-.46, .06, .89), (.03, 1, -.05), d=(-.48, -.06, .87), polo=(1.0, -.3, -.2)), **M(), boca=26, gola=.35, **P)
    g3 = GU(raiz=(0, 0, .080), cadera=(.070, -.190, .150), giro=(10, 18, -3), torso=(10, 26, -5), cabeza=(-2, -6, 5), pieD=pie(.080, 0, .500, 0, 14), pieI=pie(-.120, 0, -.220, 40, -28), **ABRE((.760, 1.040, 1.260), (.58, .08, .81), (-.02, 1, -.08), d=(.36, .06, .93), polo=(1.0, .05, -.5)), **M(), boca=26, gola=.35, **P)
    c3 = GU(raiz=(0, -.010, .085), cadera=(.020, -.330, .040), giro=(18, -8, 0), torso=(20, 0, 0), cabeza=(-6, 0, 0), pieD=pie(.085, 0, .470, 0, 14), pieI=pie(-.125, 0, -.200, 20, -32), **ABRE((.420, .690, 1.170), (.06, .16, .98), (.02, .98, -.16), d=(-.16, -.46, .87), polo=(1.0, -.4, -.4)), **M(), boca=8, **P)
    g4 = GU(raiz=(0, .050, .095), cadera=(.030, .020, .130), giro=(-4, -16, 0), torso=(-8, -8, 0), cabeza=(-14, 0, 0), pieD=pie(.085, .020, .480, 26, 12), pieI=pie(-.125, .020, -.160, 46, -30), **ABRE((.250, 1.360, 1.230), (.02, .46, .89), (.02, .89, -.46), d=(-.08, .62, .78), polo=(1.0, .1, -.4)), **M(), boca=34, gola=.6, **P)
    c4 = GU(raiz=(0, .110, .110), cadera=(0, .050, .060), giro=(-8, -8, 0), torso=(-16, 0, 0), cabeza=(-10, 0, 0), pieD=pie(.085, .080, .440, 30, 14, 10), pieI=pie(-.125, .070, -.150, 50, -30), **ABRE((.340, 1.660, .860), (.04, .10, .99), (.02, .99, -.10), d=(-.06, .90, .43), polo=(1.0, .3, -.3)), **espada((-.620, 1.600, .360), (-.44, .88, .16), (.6, 0, .8), polo=(1.0, .2, -.3)), boca=30, gola=.7, **P)
    g5 = GU(raiz=(0, 0, .120), cadera=(.010, -.360, .130), giro=(26, -4, 0), torso=(30, 0, 0), cabeza=(4, 0, 0), pieD=pie(.090, 0, .480, 0, 14), pieI=pie(-.130, 0, -.190, 52, -30), **ABRE((.300, .690, 1.410), (.04, -.30, .95), (.02, .95, .30), d=(-.10, -.55, .83), polo=(1.0, -.2, -.4)), **espada((-.860, 1.120, .000), (-.62, .66, -.42), (.6, 0, .7), polo=(1.0, 0, -.6)), boca=36, gola=.8, **P)
    def suma(p, t):
        for c in (.20, .46, .72, .98, 1.24): p['toca'][0] += 34*campana(t, c + .035, .05)
        k = campana(t, 1.33, .12); mas(p, cabeza=(0, 1.6*k*math.sin(TAU*t*22), 0))
    return claves([(0, G0()), (.100, a), (.200, g1), (.330, c1), (.460, g2), (.590, con(g2, giro=(8, -58, 2), cadera=(-.040, -.215, .090), cabeza=(-10, 5, -3), boca=8, **ABRE((-.110, .860, 1.310), (-.58, .04, .81), (0, 1, -.04), d=(-.55, -.08, .83), polo=(1.0, -.3, -.2)))), (.720, g3), (.855, c3), (.980, g4), (1.110, c4), (1.180, con(c4, raiz=(0, .050, .115), cadera=(.004, -.130, .095), giro=(8, -6, 0), torso=(4, 0, 0), cabeza=(-6, 0, 0), pieD=pie(.088, .030, .460, 12, 14, 4), pieI=pie(-.128, .020, -.170, 50, -30), **ABRE((.380, 1.270, 1.340), (.06, -.12, .99), (.02, .99, .12), d=(-.02, .10, .99), polo=(1.0, .1, -.4)))), (1.240, g5), (1.420, con(g5, cadera=(.010, -.335, .110), boca=12)),
                   (1.680, GU(cadera=(0, -.180, .030), giro=(9, -14, 0), torso=(14, 0, 0), grune=(.5, .5), boca=8, lengua=(.2, .3))), (T_CIN, G0())], suma=suma)
def fx_cinco(t, W, pos): return junta(*[polvo(t, c, V(x, .05, .85), 2, .7, .36, base=b, abre=.45) for c, x, b in ((.20, .15, 0), (.46, -.05, 2), (.72, .35, 4))], polvo(t, 1.235, V(.12, .05, 1.10), 8, 1.25, .60, base=0, abre=.75), rocas(t, 1.235, V(.12, .04, 1.05), 6, 1.2, .55))

# ------------------------------------------------------------------------------ gran cruz
T_CRU = 1.00
def _cruz():
    """Dos mazazos: uno de arriba abajo y, sin parar, otro de lado a lado. Queda la cruz dibujada en el aire."""
    a = GU(raiz=(0, .020, 0), cadera=(-.030, -.040, -.070), giro=(-6, -30, 0), torso=(-12, -16, 6), cabeza=(6, 6, 0), pieD=pie(.060, .050, .200, 0, 10, 8), pieI=pie(-.110, 0, -.230, 16, -42), **LADO_(), **espada((-.520, 1.720, .100), (-.12, .74, -.66), (.2, .7, .6), d=(.15, .80, .50), polo=(1.0, .25, -.35)), grune=(.9, .9), boca=14, gola=.35)
    g1 = GU(raiz=(0, 0, .050), cadera=(.010, -.240, .110), giro=(15, 0, 0), torso=(20, 4, 0), cabeza=(2, 0, 0), pieD=pie(.070, 0, .400, 0, 12), pieI=pie(-.110, 0, -.220, 40, -30), **LADO_(), **espada((-.140, .930, .760), (.04, -.36, .93), (0, -.93, -.36), d=(.35, -.42, .55), polo=(1.0, -.25, -.45)), grune=(1, 1), boca=28, gola=.5)
    b = GU(raiz=(0, 0, .055), cadera=(.050, -.190, .100), giro=(9, 26, -2), torso=(12, 26, -5), cabeza=(0, 0, 3), pieD=pie(.070, 0, .400, 0, 14), pieI=pie(-.110, 0, -.210, 34, -26), **LADO_(), **espada((.100, 1.120, .740), (.72, .26, .64), (.6, 0, -.7), d=(.60, .05, .40), polo=(1.0, -.1, -.5)), grune=(1, 1), boca=12)
    g2 = GU(raiz=(0, 0, .060), cadera=(-.010, -.200, .130), giro=(11, -14, 0), torso=(13, -10, 2), cabeza=(0, 0, -3), pieD=pie(.070, 0, .420, 0, 8), pieI=pie(-.110, 0, -.220, 44, -36), **LADO_(), **espada((-.260, 1.130, .860), (-.30, .02, .95), (-.95, 0, -.30), d=(.10, .05, 1), polo=(1.0, -.1, -.45)), grune=(1, 1), boca=30, gola=.5)
    h = GU(raiz=(0, 0, .055), cadera=(-.040, -.190, .100), giro=(8, -42, 2), torso=(10, -22, 4), cabeza=(0, 0, -4), pieD=pie(.070, 0, .400, 0, 4), pieI=pie(-.110, 0, -.220, 36, -44), **LADO_(), **espada((-.640, 1.120, .560), (-.93, .06, .20), (-.2, 0, -1), d=(-.20, .05, .95), polo=(1.0, 0, -.5)), grune=(.8, .8), boca=14, gola=.3)
    return claves([(0, G0()), (.110, a), (.200, g1), (.310, b), (.420, g2), (.500, h), (.620, con(h, cadera=(-.030, -.170, .070), boca=4)), (T_CRU, G0())])
T_FAR = 1.45
def _farol():
    """Descuelga el farol con la maza y lo levanta bien alto, con cuidado, como quien alumbra el camino a los que vienen atrás."""
    L = lambda: ABRE((.800, .900, .540), (.46, .02, .89), (0, 1, -.04)); K = dict(pieD=pie(.090, 0, .170, 0, 16), pieI=pie(-.120, 0, -.140, 0, -32), grune=(0, 0))
    a = GU(cadera=(.030, -.150, .010), giro=(6, 0, 0), torso=(12, 14, -3), cabeza=(8, 14, -4), **L(), **espada((-.140, .910, .640), (.80, .36, .48), (0, 0, 1), d=(.50, .05, .60), polo=(1.0, -.4, -.4)), **K, parpadoD=.40, parpadoI=.40, cenoD=2, cenoI=2)
    b = GU(cadera=(-.030, -.030, 0), giro=(-3, -10, 0), torso=(-9, -6, 3), cabeza=(-13, -24, 6), **L(), **espada((-.740, 1.560, .320), (-.44, .76, .48), (.2, -.60, .77), d=(-.18, .42, .89), polo=(1.0, .10, -.4)), **K, parpadoD=.12, parpadoI=.12, cenoD=-7, cenoI=-7, cejaD=.10, cejaI=.10, pupila=.90, sonrie=(.50, .50), boca=6, gola=.15, orejaD=(2, -16, 4), orejaI=(2, -16, 4), colaF=(.6, 0, 0, 0))
    b2 = con(b, cadera=(-.030, -.040, 0), cabeza=(-10, 6, 3)); c = GU(cadera=(.010, -.110, 0), giro=(4, -10, 0), torso=(8, 6, 0), cabeza=(6, 10, 0), **L(), **espada((-.240, 1.120, .580), (.58, .72, .38), (0, 0, 1), d=(.40, .20, .80), polo=(1.0, -.3, -.4)), **K, sonrie=(.4, .4), parpadoD=.30, parpadoI=.30)
    def suma(p, t):
        k = suave((t - .13)/.09)*suave((1.17 - t)/.10); x = punta(p, .70) + V(0, -.150, .020); q = tramo(t, .40, .98, .10, .10); p['far'][:] = (k, *x); mas(p, manoI=(0, .012*q*math.sin(TAU*t*1.7), 0, *[0]*14), cola=(0, 16*q*math.sin(TAU*t*2.4), 0))
    va = con(a, cadera=(.015, -.155, .005), torso=(10, 4, -1), cabeza=(5, 6, -2), **espada((-.420, .950, .680), (.02, .46, .89), (.2, 0, 1), d=(.45, .08, .89), polo=(1.0, -.4, -.4)))      # la maza cruza por delante del hocico
    return claves([(0, G0()), (.070, va), (.150, a), (.200, a), (.380, b), (.940, b2), (1.110, c), (1.180, c), (1.310, GU(cadera=(0, -.120, 0), giro=(4, -18, 0), torso=(8, 0, 0), cabeza=(3, 4, 0), **L(), **espada((-.740, 1.080, .380), (-.46, .82, .34), (.6, 0, .8), polo=(1.0, -.2, -.5)), sonrie=(.2, .2))), (T_FAR, G0())], suma=suma)
T_PIS, CAE = 1.05, .35
def _pisoton():
    """Levanta una pata hasta el pecho, abre los brazos y la baja con todo su peso. La montaña no salta: pisa."""
    B = lambda: {**ABRE((1.080, 1.060, .220), (.90, .14, .41), (-.24, .97, 0), polo=(.40, 0, -1.0)), **espada((-.900, 1.300, .180), (-.62, .76, .18), (.6, 0, .8), polo=(1.0, 0, -.5))}
    a = GU(cadera=(.090, -.090, -.010), giro=(-2, -4, -5), torso=(-8, 0, -9), cabeza=(2, 0, 2), pieD=pie(.120, 0, .080, 0, 24), pieI=pie(-.150, .270, .160, 0, -24, -24, 0, .4), **B(), grune=(.9, .9), boca=14, gola=.4)
    b = con(a, cadera=(.100, -.060, -.030), torso=(-12, 0, -11), pieI=pie(-.160, .400, .200, 0, -24, -30, 0, .4), boca=20, gola=.5)
    g = GU(cadera=(-.030, -.330, .050), giro=(15, 0, 2), torso=(19, 0, 4), cabeza=(-6, 0, 0), pieD=pie(.140, 0, .060, 0, 26), pieI=pie(-.160, 0, .230, 0, -24), **{**ABRE((1.090, .800, .240), (.92, -.04, .39), (-.10, .99, .10), polo=(.40, -.3, -1.0)), **espada((-.900, .960, .260), (-.70, .68, .22), (.6, 0, .8), polo=(1.0, -.3, -.5))}, grune=(1, 1), boca=36, gola=1.0,
           orejaD=(24, 0, 0), orejaI=(24, 0, 0))
    def suma(p, t): k = campana(t, .43, .16); mas(p, cabeza=(1.6*k*math.sin(TAU*t*19), 0, 1.2*k*math.sin(TAU*t*23)))
    return claves([(0, G0()), (.160, a), (.275, b), (CAE, g), (.560, con(g, cadera=(-.025, -.300, .045), boca=12, gola=.4)), (.780, GU(cadera=(0, -.170, .010), giro=(7, -14, 0), torso=(12, 0, 0), grune=(.4, .4))), (T_PIS, G0())], suma=suma)
def fx_pisoton(t, W, pos): c = V(-.36, .05, .40); return junta(polvo(t, CAE - .005, c, 8, 1.2, .55, base=0, abre=.65), rocas(t, CAE - .005, c, 6, 1.1, .55))
T_GRA = 2.40
def _gran_cruz():
    """Planta la puerta, hinca una rodilla y baja la cabeza detrás de las tablas. La luz del farol pasa por la mirilla; con cada latido se le levanta todo el pelo. Cuesta: al final jadea."""
    a = GU(raiz=(0, .030, 0), cadera=(0, .000, -.030), giro=(-6, -6, 0), torso=(-13, 0, 0), cabeza=(-6, 0, 0), pieD=pie(.110, .040, .140, 0, 20, 12), pieI=pie(-.120, 0, -.130, 18, -30), **ABRE((.560, 1.340, .880), (.08, .08, 1), (0, 1, -.08), d=(-.20, .66, .66), polo=(1.0, .1, -.5)), **espada((-.720, 1.300, .180), (-.46, .88, .06), (.6, 0, .8), polo=(1.0, 0, -.5)), grune=(.7, .7), boca=12, gola=.3)
    g = GU(cadera=(.020, -.300, .000), giro=(12, 0, 0), torso=(16, 0, 0), cabeza=(-2, 0, 0), pieD=pie(.150, 0, .230, 0, 18), pieI=pie(-.120, 0, -.260, 20, -20), **ABRE(**B_PTA, d=(-.45, -.25, .85)), pta=plantada(**B_PTA), **espada((-.720, 1.000, .450), (-.50, .24, .83), (0, 1, 0), d=(.5, .1, .85), polo=(1.0, -.3, -.5)), grune=(.6, .6), boca=12, gola=.3)
    MZ = (1, -.780, .838, .400, .03, -1, -.02, .55, 0, .83); k_ = con(g, cadera=(.030, -.455, -.120), giro=(9, 0, 0), torso=(19, 0, 0), cabeza=(26, 0, 0), pieD=pie(.170, 0, .250, 0, 16), pieI=pie(-.100, 0, -.420, 62, -14), manoD=palma('D', (.450, .960, 1.000), (.06, .98, .18), (0, .10, 1), .04, polo=(1.0, -.5, -.3)), espL=MZ,
             manoI=puño('I', (-.779, .800, .400), (.03, 1, -.02), (.55, 0, .83), polo=(1.0, -.4, -.5)), parpadoD=1, parpadoI=1, cenoD=-4, cenoI=-4, grune=(0, 0), boca=0, gola=.1, sonrie=(-.1, -.1), orejaD=(14, 0, 0), orejaI=(14, 0, 0))
    l_ = con(k_, torso=(19, 0, 0), cabeza=(17, 0, 0), gola=.95, viento=-1.6, cenoD=10, cenoI=10, orejaD=(6, -30, 0), orejaI=(6, -30, 0)); fin = con(k_, cadera=(.030, -.420, -.120), torso=(16, 0, 0), cabeza=(6, 0, 4), parpadoD=.40, parpadoI=.46, cenoD=-8, cenoI=-6, boca=16, lengua=(.5, .5), gola=.1)
    P = [.55 + .35*i for i in range(4)]; K = [(0, G0()), (.120, a), (.220, g), (.420, k_)]
    for i, c in enumerate(P): K += [(c + .050, l_), (c + .230, con(k_, gola=.35, cabeza=(21, 0, 0)))]
    def suma(p, t):
        q = tramo(t, P[0], P[-1] + .20, .04, .2); r = tramo(t, 1.88, 2.24, .06, .10); mas(p, manoD=(0, .003*q*math.sin(TAU*t*29), 0, *[0]*14), cabeza=(.6*q*math.sin(TAU*t*24), 0, 0), respira=1.6*r*math.sin(TAU*t*3.4), boca=5*r*math.sin(TAU*t*3.4), torso=(1.6*r*math.sin(TAU*t*3.4), 0, 0))
    return claves(K + [(1.900, fin), (1.965, con(fin, cadera=(.028, -.400, -.105), espL=(0, *MZ[1:]), **espada((-.830, .860, .660), (-.22, -.97, .08), (.55, 0, .83), d=(.15, .1, .98), polo=(1.0, -.4, -.5)))), (2.050, con(fin, cadera=(.026, -.370, -.080), espL=(0, *MZ[1:]), **ABRE(**B_PTA, d=(-.45, -.25, .85)), **espada((-.800, .900, .700), (-.97, .02, .20), (0, 1, 0), d=(.15, .1, .98), polo=(1.0, -.4, -.5)))), (2.140, con(fin, cadera=(.020, -.300, -.020), pta=(0, *plantada(**B_PTA)[1:]), espL=(0, *MZ[1:]), **ABRE((.420, .800, 1.100), (.14, .03, .99), (.01, 1, -.03), d=(-.36, -.15, .92)), **espada((-.800, .960, .480), (-.76, .62, .18), (.6, 0, .8), polo=(1.0, -.2, -.5)), pieI=pie(-.110, 0, -.250, 20, -30))), (T_GRA, G0())], suma=suma)
def fx_gran_cruz(t, W, pos): return junta(polvo(t, .210, V(-.05, .05, 1.05), 6, .9, .45, base=0, abre=.55))
T_CUM, CLAVA = 1.75, 1.10
def _cumbre():
    """Llama a la cumbre: la maza al cielo, en puntas de pie, y aguanta. A los 1,10 la baja apuntando, y con ella la montaña."""
    a = GU(cadera=(-.010, -.030, -.020), giro=(-5, -14, 0), torso=(-14, -4, 0), cabeza=(-24, 0, 0), pieD=pie(.110, 0, .150, 0, 20), pieI=pie(-.120, 0, -.140, 0, -30), **ABRE((.940, .960, .380), (.78, .04, .62), (-.06, 1, -.02), polo=(.35, -.20, -1.0)), **espada((-.480, 1.800, .260), (-.02, .99, .12), (.6, 0, .8), d=(.1, .6, .8), polo=(1.0, .1, -.3)), grune=(.6, .6), boca=20, gola=.5,
           parpadoD=.10, parpadoI=.10, cenoD=8, cenoI=8)
    b = con(a, raiz=(0, .040, .020), cadera=(-.010, .040, 0), torso=(-19, -4, 0), cabeza=(-30, 0, 0), pieD=pie(.110, .015, .150, 24, 20), pieI=pie(-.120, .015, -.120, 30, -30), **espada((-.460, 1.900, .220), (0, 1, .04), (.6, 0, .8), d=(.1, .7, .7), polo=(1.0, .15, -.3)), boca=30, gola=.9, viento=.8)
    c = GU(raiz=(0, .010, .050), cadera=(.010, -.080, .070), giro=(8, -2, 0), torso=(12, 2, 0), cabeza=(-6, 0, 0), pieD=pie(.080, .020, .380, 0, 12, -6), pieI=pie(-.110, 0, -.180, 32, -32), **LADO_(), **espada((-.330, 1.570, .560), (-.06, .72, .69), (.1, -.7, .7), d=(.25, .35, .90), polo=(1.0, .15, -.5)), grune=(1, 1), boca=30, gola=.7)
    g = GU(raiz=(0, 0, .070), cadera=(.010, -.340, .120), giro=(22, 4, 0), torso=(28, 6, 0), cabeza=(-10, 0, 0), pieD=pie(.080, 0, .460, 0, 12), pieI=pie(-.115, 0, -.220, 52, -30), **LADO_(), **espada((-.130, .860, .900), (.05, -.20, .98), (0, -.98, -.20), d=(.35, -.30, .80), polo=(1.0, -.25, -.45)), grune=(1, 1), boca=38, gola=1.0, orejaD=(-8, -30, 0), orejaI=(-8, -30, 0))
    def suma(p, t): k = tramo(t, .24, .96, .10, .06); mas(p, manoI=(.008*k*math.sin(TAU*t*17), .006*k*math.sin(TAU*t*23), 0, *[0]*14), cabeza=(.8*k*math.sin(TAU*t*15), 0, 0), gola=.05*k*math.sin(TAU*t*9))
    return claves([(0, G0()), (.200, a), (.420, con(a, cadera=(-.010, -.040, -.020))), (.900, b), (1.000, c), (CLAVA, g), (1.360, con(g, cadera=(.010, -.310, .105), boca=14, gola=.35)), (T_CUM, G0())], suma=suma)
def fx_cumbre(t, W, pos): c = fijo('cum', t, CLAVA + .01, suelo_maza(W, pos)); return junta(polvo(t, CLAVA, c, 7, 1.0, .50, base=0, abre=.55), copos(t, .30, V(-.35, 2.35, .2), 8, .8, .9, sube=.25))

# ------------------------------------------------------------------------------ devoción
T_COR = 1.60
def _cordada():
    """Hace girar la cuerda por encima de la cabeza, la suelta hacia los suyos y se la amarra al pecho de un puñetazo: a mí me tiran, a ustedes no."""
    LA = lambda: ABRE((.960, .930, .330), (.80, .03, .60), (-.06, 1, -.02), polo=(.35, -.20, -1.0)); K = dict(pieD=pie(.120, 0, .150, 0, 22), pieI=pie(-.130, 0, -.120, 0, -30))
    a = GU(cadera=(-.020, -.090, -.010), giro=(0, -12, 0), torso=(-6, 0, 2), cabeza=(-8, 0, 0), **K, **LA(), **espada((-.520, 1.680, .240), (-.10, .97, .20), (.6, 0, .8), d=(.1, .6, .8), polo=(1.0, .1, -.3)), grune=(.4, .4), boca=10, sonrie=(.2, .2))
    g = GU(cadera=(.040, -.130, .060), giro=(4, 22, 0), torso=(6, 24, -4), cabeza=(-4, -4, 3), pieD=pie(.120, 0, .260, 0, 20), pieI=pie(-.130, 0, -.130, 24, -26), **LA(), **espada((-.340, 1.380, .820), (-.20, .80, .56), (.6, 0, -.3), d=(.20, -.08, .97), polo=(1.0, 0, -.4)), grune=(.7, .7), boca=26, gola=.35)
    t_ = GU(cadera=(-.040, -.200, -.120), giro=(-6, -26, 0), torso=(-10, -10, 5), cabeza=(-2, 6, 0), pieD=pie(.120, 0, .160, 0, 20), pieI=pie(-.130, 0, -.230, 0, -36), **LA(), **espada((-.560, 1.190, .420), (-.40, .86, .30), (.6, 0, .8), d=(.55, .10, .82), polo=(1.0, -.4, -.5)), grune=(1, 1), boca=10, cenoD=16, cenoI=16, parpadoD=.60, parpadoI=.60)
    h = GU(cadera=(0, -.130, .010), giro=(3, -8, 0), torso=(5, 0, 0), cabeza=(-4, 0, 0), **K, **LA(), **espada((-.130, 1.130, .620), (-.66, .74, .14), (.3, 0, 1), d=(.74, .62, .24), polo=(1.0, -.5, -.2)), grune=(.3, .3), cenoD=9, cenoI=9, parpadoD=.34, parpadoI=.34, gola=.45, sonrie=(.3, .3))
    def suma(p, t):
        k = tramo(t, .12, .61, .08, .08); f = TAU*(t - .12)*3.4; q = p['manoI']; R = rx(.42*k*math.sin(f)) @ rz(.42*k*math.cos(f)); q[3:6], q[6:9] = R @ q[3:6], R @ q[6:9]; q[0] += .07*k*math.cos(f); q[2] += .07*k*math.sin(f); mas(p, torso=(1.6*k*math.sin(f), 0, 1.6*k*math.cos(f)))
    return claves([(0, G0()), (.140, a), (.610, a), (.680, con(a, cadera=(.010, -.110, .030), giro=(2, 8, 0), torso=(0, 12, -1), **espada((-.500, 1.660, .620), (-.15, .86, .48), (.6, 0, .4), d=(.15, .35, .92), polo=(1.0, .1, -.3)), boca=20)), (.740, g), (.860, con(g, boca=10)), (.960, t_), (1.060, con(h, cadera=(0, -.100, -.020), torso=(-2, 0, 0))), (1.120, h), (1.330, con(h, cabeza=(4, 0, 0))), (T_COR, G0())], suma=suma)
T_REF = T_BAS
def _refugio(): return _bastion()
T_SAC = 1.50
def _sacrificio():
    """Se golpea el pecho con el puño de la maza, dos veces, como late un corazón. Después abre los brazos: lo que venga."""
    LA = lambda: ABRE((.980, .930, .300), (.82, .03, .57), (-.06, 1, -.02), polo=(.35, -.20, -1.0)); K = dict(pieD=pie(.120, 0, .150, 0, 22), pieI=pie(-.130, 0, -.130, 0, -32))
    a = GU(cadera=(-.010, -.080, -.030), giro=(-2, -10, 0), torso=(-9, -4, 2), cabeza=(-6, 0, 0), **K, **LA(), **espada((-.560, 1.240, .560), (-.02, .96, .26), (.3, 0, 1), d=(.70, .05, .60), polo=(1.0, -.4, -.4)), grune=(.4, .5), boca=8, gola=.2)
    g = GU(cadera=(0, -.150, .000), giro=(4, -6, 0), torso=(7, 0, 0), cabeza=(10, 0, 0), **K, **LA(), **espada((-.130, 1.130, .610), (-.64, .75, .16), (.3, 0, 1), d=(.75, .60, .26), polo=(1.0, -.5, -.2)), grune=(.7, .7), parpadoD=1, parpadoI=1, cenoD=8, cenoI=8, gola=.5)
    a2 = con(g, torso=(1, 0, 0), cabeza=(6, 0, 0), **espada((-.360, 1.190, .640), (-.56, .80, .22), (.3, 0, 1), d=(.68, .46, .56), polo=(1.0, -.5, -.3)), gola=.3)
    z = GU(cadera=(0, -.110, .020), giro=(-3, -4, 0), torso=(-14, 0, 0), cabeza=(-20, 0, 0), pieD=pie(.150, 0, .180, 0, 26), pieI=pie(-.160, 0, -.110, 0, -32), **ABRE((1.080, 1.000, .180), (.88, .10, .47), (-.22, .97, .06), polo=(.40, 0, -1.0)), **espada((-.880, 1.080, .240), (-.70, .60, .38), (.6, 0, .8), polo=(1.0, -.1, -.5)), grune=(1, 1), boca=40, gola=1.0, cenoD=18, cenoI=18,
           parpadoD=.05, parpadoI=.05, orejaD=(16, -44, 8), orejaI=(16, -44, 8))
    def suma(p, t): k = tramo(t, .72, 1.10, .05, .16); mas(p, cabeza=(1.0*k*math.sin(TAU*t*16), 1.0*k*math.sin(TAU*t*13), 0), boca=2.5*k*math.sin(TAU*t*18), gola=.06*k*math.sin(TAU*t*9))
    return claves([(0, G0()), (.140, a), (.240, g), (.360, a2), (.470, g), (.600, con(g, cadera=(0, -.170, 0))), (.740, z), (1.080, con(z, boca=30)), (1.260, GU(cadera=(0, -.130, 0), torso=(4, 0, 0), grune=(.7, .7), gola=.4)), (T_SAC, G0())], suma=suma)
T_CAN = 6.60
CAN_P = dict(c=(1.370, .764, .060), N=(.34, .02, .94), U=(-.02, 1, -.02)); CAN_M = (1, -.350, .838, .530, .02, -1, .03, .55, 0, .83)
def _canto():
    """Planta la puerta, para la maza delante como un atril, se pone la mano en el corazón y canta con la voz de abajo de la garganta. En cada estrofa golpea el suelo con la maza:
    así llamaba el mazo de la campana. Lo hace con toda la seriedad del mundo."""
    M_y = lambda y=0.0: dict(espL=(1, CAN_M[1], CAN_M[2] + y, *CAN_M[3:]), manoI=puño('I', (-.349, .885 + y, .528), (-.02, 1, -.03), (.55, 0, .83), polo=(1.0, -.6, -.3)))
    K = dict(pieD=pie(.130, 0, .110, 0, 24), pieI=pie(-.140, 0, .010, 0, -28), pta=plantada(**CAN_P), manoD=palma('D', (.130, 1.090, .560), (-.80, .28, .10), (-.10, .05, -1), .16, polo=(1.0, -.7, -.1)), cenoD=-6, cenoI=-6, cejaD=.07, cejaI=.07, grune=(0, 0), sonrie=(-.3, -.3), parpadoD=1, parpadoI=1, colaF=(.55, 0, 0, 0))
    a = GU(cadera=(0, -.140, -.010), giro=(6, -4, 0), torso=(9, 0, 0), cabeza=(6, 0, 0), **{**K, 'parpadoD': .4, 'parpadoI': .4}, **M_y()); q = GU(cadera=(0, -.040, 0), giro=(0, 0, 0), torso=(-5, 0, 0), cabeza=(-6, 0, 0), **K, **M_y(), boca=10, gola=.30); P = [.60 + 1.5*i for i in range(4)]
    arriba = lambda k=1.0: GU(cadera=(0, -.020, -.010), giro=(-2, 0, 0), torso=(-9, 0, 0), cabeza=(-4, 0, 0), **K, **M_y(.090*k), boca=6, gola=.25)
    toc = lambda k=1.0: GU(cadera=(0, -.090, .010), giro=(3, 0, 0), torso=(2, 0, 0), cabeza=(-15 - 3*k, 0, 0), **K, **M_y(), boca=30, gola=.85)
    larga = GU(cadera=(0, -.040, 0), giro=(-1, 0, 0), torso=(-9, 0, 0), cabeza=(-19, 0, 0), **K, **M_y(), boca=22, gola=.55)
    ida = GU(cadera=(0, -.150, -.010), giro=(5, -14, 0), torso=(8, -4, 0), cabeza=(4, 0, 0), **ABRE((1.020, .900, .300), (.66, .02, .75), (0, 1, -.02)), **espada((-.760, 1.000, .440), (-.52, .10, .85), (0, 1, 0), d=(.5, .1, .85), polo=(1.0, -.3, -.5)))
    L = [(0, G0()), (.130, ida), (.215, con(ida, pta=plantada(**CAN_P), **ABRE((1.120, .830, .240), (.50, .02, .87), (0, 1, -.02)))), (.330, a), (.440, arriba())]
    vu = con(a, pta=(0, *plantada(**CAN_P)[1:]), espL=(0, *CAN_M[1:]), **ABRE((1.060, .860, .330), (.60, .02, .80), (0, 1, -.02)), **espada((-.740, 1.000, .540), (-.97, .16, .18), (0, 1, 0), d=(.25, .1, .96), polo=(1.0, -.4, -.5)))
    for i, c in enumerate(P): L += [(c, toc()), (c + .30, larga), (c + .92, q)] + ([(c + 1.30, arriba())] if i < 3 else [])
    def suma(p, t):
        k = tramo(t, .55, 6.05, .10, .30); w = math.sin(TAU*(t - .60)/3.0); v = math.sin(TAU*t*5.6); mas(p, cadera=(.020*k*w, 0, 0), giro=(0, 0, -1.6*k*w), torso=(0, 2.0*k*w, -2.4*k*w), cabeza=(1.0*k*v*.5, 3.0*k*w, 3.4*k*w), boca=2.4*k*v, gola=.05*k*v, respira=.9*k*math.sin(TAU*(t - .60)/1.5), cola=(0, 14*k*math.sin(TAU*(t - .6)/1.5), 0))
        if p['boca'][0] < 0: p['boca'][0] = 0
    return claves(L + [(6.120, con(q, boca=0, gola=.1, cabeza=(8, 0, 0))), (6.240, con(vu, pta=plantada(**CAN_P), **ABRE((1.120, .830, .240), (.50, .02, .87), (0, 1, -.02)), **espada((-.640, .940, .660), (-.72, -.66, .20), (0, 0, 1), d=(.2, .05, .98), polo=(1.0, -.4, -.5)))), (6.340, vu), (6.440, con(vu, **ABRE((.860, .880, .500), (.40, .02, .92), (0, 1, -.02)), **espada((-.780, 1.040, .360), (-.52, .76, .38), (.6, 0, .8), polo=(1.0, -.2, -.5)))), (T_CAN, G0())], suma=suma)
def fx_canto(t, W, pos): return junta(*[polvo(t, .60 + 1.5*i - .005, V(-.30, .05, .66), 4, .8, .42, base=4*(i % 2), abre=.50) for i in range(4)])

def clips():
    GG = ('G', 'G')
    return [('Voladora', T_VOL, _voladora(), fx_voladora, 60, GG), ('Tranca', T_TRA, _tranca(), fx_tranca, 60, GG), ('Aldabazo', T_ALD, _aldabazo(), fx_aldabazo, 60, GG), ('Cinco', T_CIN, _cinco(), fx_cinco, 60, GG),
            ('Cruz', T_CRU, _cruz(), None, 60, GG), ('Farol', T_FAR, _farol(), None, 60, GG), ('Pisoton', T_PIS, _pisoton(), fx_pisoton, 60, GG), ('Gran_cruz', T_GRA, _gran_cruz(), fx_gran_cruz, 60, GG), ('Cumbre', T_CUM, _cumbre(), fx_cumbre, 60, GG),
            ('Cordada', T_COR, _cordada(), None, 60, GG), ('Refugio', T_REF, _refugio(), fx_bastion, 60, GG), ('Sacrificio', T_SAC, _sacrificio(), None, 60, GG), ('Canto', T_CAN, _canto(), fx_canto, 30, GG)]
