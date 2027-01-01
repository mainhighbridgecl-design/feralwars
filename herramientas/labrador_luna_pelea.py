"""Los golpes del Labrador, lo que le pasa cuando le pegan y las habilidades del Chamán. Se escriben con las medidas del Golden (labrador_luna_clips.py).

Pega como lo que es: un perro que pesa el doble que los demás. El primer golpe baja la luna del báculo como un martillo, el segundo es un barrigazo y el tercero, un mordisco de
verdad. Y lo que le pegan le duele en el hambre: se cae de cara y se queda pidiendo comida con una pata.
El Chamán trae de su maestro (el Golden) las técnicas de la lluvia y del roble, pero a su manera: reza masticando.
"""
from labrador_luna_clips import *
import labrador_luna_clips as C
PE = copia('golden_retriever_pelea', golden_retriever_clips=GC)
hojas, gotas, ronda, flores, en_bas, al_suelo = PE.hojas, PE.gotas, PE.ronda, PE.flores, PE.en_bas, PE.al_suelo
TG = .80                                                                                                                # lo que dura un golpe normal; pega a los 0,32 s
TIERNO = {**PE.TIERNO, 'boca': 4}
FUERZA = dict(cenoD=18, cenoI=18, cejaD=-.03, cejaI=-.03, parpadoD=.24, parpadoI=.24, grune=(.60, .60), sonrie=(0, 0))
PE.TIERNO, PE.FUERZA = TIERNO, FUERZA
def migas(t, t0, c, n=5, r=.6, dura=.60, base=0, alto=.45, hacia=(0, 0, 0), e=1.0):
    """Miguitas de luna que saltan: de lo que muerde siempre se le cae algo."""
    d = {}; hx = np.asarray(hacia, float)
    for i in range(n):
        u = (t - t0)/(dura*(1 + .12*(i % 3)))
        if 0 < u < 1: a = 2.4*i + .7*base; q = r*(.5 + .5*((i*7) % 5)/4); d[f'Miga{base + i}'] = (np.asarray(c, float) + hx*u + V(math.cos(a)*q*suave(u*1.3), alto*(3.2*u - 3.9*u*u)*(.7 + .3*(i % 3)/2), math.sin(a)*q*suave(u*1.3)), ry(4*u + i) @ rx(6*u), e*nace(u, .10, .35)*(1.15 - .12*(i % 3)))
    return d

# ------------------------------------------------------------------------------ golpes con el arma
def _ataque1():
    """El martillo: levanta la luna con los dos brazos y la deja caer con todo su peso."""
    a = GU(cadera=(-.010, -.040, -.060), giro=(-4, -24, 0), torso=(-12, -18, 3), cabeza=(-4, 34, 0), boca=8, manoD=palma('D', (.560, 1.130, .430), (.10, .50, .85), (-.5, -.3, .6), .3, 'R', polo=(1.0, -.2, -.4)), **espada((-.470, 1.450, .060), (-.06, .80, -.60), (.2, .5, 1), polo=(1.0, -.1, -.5))); a.update(con(a, **FUERZA))
    m = con(a, cadera=(.0, -.060, .040), giro=(4, -8, 0), torso=(4, -4, 0), cabeza=(-8, 10, 0), boca=16, **espada((-.580, 1.600, .360), (.02, .86, .50), (0, .5, 1), polo=(1.0, 0, -.5)))      # la luna pasa por afuera del hombro, no por adentro de la cabeza
    g = GU(cadera=(.010, -.185, .105), giro=(9, 8, 0), torso=(13, 10, 0), cabeza=(-5, -12, 0), pieD=pie(.090, 0, .330, 0, 12), pieI=pie(-.105, 0, -.185, 34, -34), boca=20, gola=.3, manoD=puño('D', (.640, .960, -.140), (.2, -.5, -.6), (.5, -.5, .5), 'R', polo=(1.0, .1, -.6)), **espada((-.510, 1.110, .600), (.15, -.42, .89), (0, -1, -.3), d=(.35, .50, .60), polo=(.9, -.9, -.25)), **{**FUERZA, 'grune': (1, 1)})
    return claves([(0, G0()), (.190, a), (.262, m), (.320, g), (.430, con(g, cadera=(.010, -.200, .110), boca=8)), (.580, GU(cadera=(0, -.130, .030), torso=(10, 4, 0), boca=4, **espada((-.780, 1.060, .260), (-.12, .98, .06), (.2, 0, 1), polo=(1.0, -.1, -.6)))), (TG, G0())])
def fx_ataque1(t, W, pos): c = fijo('a1', t, .325, en_bas(W, pos)); return junta(polvo(t, .325, al_suelo(c), 5, .7, .40, base=0, abre=.45), migas(t, .325, c, 4, .5, .50))
def _ataque2():
    """El barrigazo: el báculo a un lado y toda la panza por delante. ¡Pum!"""
    a = GU(cadera=(0, -.130, -.110), giro=(-2, 10, 0), torso=(18, 6, 0), cabeza=(-6, -8, 0), manoD=puño('D', (.640, .900, -.060), (-.2, .6, .7), (.1, -.7, .6), 'R', polo=(1.0, 0, -.8)), **espada((-.720, .990, .020), (-.20, .96, -.20), (.3, 0, 1), polo=(1.0, 0, -.7)), **FUERZA)
    g = GU(cadera=(0, -.030, .290), giro=(-16, -6, 0), torso=(-16, -4, 0), cabeza=(14, 6, 0), pieD=pie(.085, 0, .380, 0, 12), pieI=pie(-.105, 0, -.100, 46, -30), boca=0, infla=1.0, parpadoD=.9, parpadoI=.9, gola=.25, falda=.35, manoD=puño('D', (.780, 1.020, -.060), (-.2, .6, .7), (.5, -.5, .5), 'R', polo=(1.0, .1, -.6)), **espada((-.820, 1.060, -.020), (-.26, .96, -.06), (.3, 0, 1), polo=(1.0, .1, -.6)), cenoD=14, cenoI=14)
    return claves([(0, G0()), (.190, a), (.320, g), (.420, con(g, cadera=(0, -.050, .250), boca=6, infla=.3, parpadoD=.2, parpadoI=.2)), (TG, G0())])
def fx_ataque2(t, W, pos): c = V(0, .95, .78); u = (t - .315)/.26; return junta({f'AroL{i}': (c + V(0, .02*i, .10*u), rz(2.1*i + .6), (1.2 + 2.6*u)*nace(u, .25, .6)) for i in range(2)} if 0 < u < 1 else {}, polvo(t, .320, V(.1, .04, .40), 3, .6, .36, base=0, abre=.4))
def muerde(c=0.0): return dict(boca=36*(1 - c), grune=(1, 1), sonrie=(0, 0), cenoD=17, cenoI=17)
def _ataque3():
    """El mordisco: abre una boca del porte de su hambre, avanza y cierra. Después mastica."""
    a = GU(cadera=(0, -.170, -.080), giro=(8, -8, 0), torso=(4, -6, 0), cabeza=(-24, 4, 0), asoma=(-.030, .020), manoD=palma('D', (.560, .960, .420), (.10, .55, .80), (-.5, -.4, .6), .4, 'R', polo=(1.0, -.2, -.4)), **espada((-.660, 1.000, .120), (-.40, .88, -.10), (.3, 0, 1), polo=(1.0, 0, -.7)), **muerde(0))
    g = GU(cadera=(0, -.190, .240), giro=(18, 6, 0), torso=(24, 4, 0), cabeza=(-16, -6, 0), asoma=(.110, -.010), pieD=pie(.085, 0, .400, 0, 12), pieI=pie(-.105, 0, -.130, 46, -30), manoD=palma('D', (.480, .860, .640), (.10, -.10, .98), (-.9, .1, .2), .5, 'R', polo=(1.0, .1, -.5)), **espada((-.740, 1.000, .040), (-.50, .84, -.16), (.3, 0, 1), polo=(1.0, .1, -.6)), boca=0, parpadoD=.6, parpadoI=.6, gola=.35, cenoD=19, cenoI=19, grune=(1, 1)); b = con(g, cadera=(0, -.190, .170), asoma=(.080, .010), **muerde(0))
    def suma(p, t): k = tramo(t, .42, .74, .05, .05); mas(p, infla=.9*k, boca=5*k*(.5 - .5*math.cos(TAU*t*7)), cabeza=(0, 0, 2.5*k*math.sin(TAU*t*3.5)))
    return claves([(0, G0()), (.185, a), (.285, b), (.320, g), (.420, con(g, cadera=(0, -.160, .130), cabeza=(-6, -2, 0), asoma=(.030, 0), parpadoD=.1, parpadoI=.1, grune=(0, 0))), (TG, G0())], suma=suma)
def fx_ataque3(t, W, pos): c = fijo('a3', t, .325, en_cab(W, pos, 0, -.16, .60)); return migas(t, .322, c, 6, .55, .55, hacia=(0, 0, .2))
T_IMP, T_IMF = PE.T_IMP, PE.T_IMF
T_MAS = 1.5
T_CAE, T_CAI, T_LEV, T_ATU, T_HER, T_VIC = PE.T_CAE, PE.T_CAI, PE.T_LEV, PE.T_ATU, PE.T_HER, PE.T_VIC
def p_aturdido(t): p = PE.p_aturdido(t); mas(p, relame=(.8*campana(t, .6, .16), .8*campana(t, 1.75, .16))); return p
def p_herido(t): p = PE.p_herido(t); p['manoD'][:] = panza(0, .01*math.sin(TAU*t/T_HER*2), 0); return p
def _victoria():
    """Los dos brazos arriba, el barrigazo al aire y a relamerse: se ganó la comida."""
    f = PE._victoria()
    def g(t): p = f(t); se_relame(p, t, 1.25); return p
    return g

# ------------------------------------------------------------------------------ las del Golden que a él, más ancho y con más cabeza, le pasaban el bastón por adentro
def AFUERA(): return espada((-.680, .940, .200), (-.16, .98, -.10), (.2, 0, 1), polo=(1.0, -.1, -.6))      # el bastón parado al costado, lejos de la pierna
def _impacto_fuerte(): return PE.impacto_fuerte(GU, G0, manoD=palma('D', (.640, 1.180, .260), (.75, .55, .30), (0, -.5, .85), .05), **espada((-.740, 1.010, .180), (-.22, .93, .30), (0, 0, 1), polo=(1.0, -.2, -.6)))
def _circulo():
    """Dibuja el círculo: da una vuelta entera con la punta del bastón rozando el suelo, y cierra con un golpecito."""
    a = GU(cadera=(0, -.150, 0), giro=(6, 0, 0), torso=(9, -16, 0), cabeza=(4, 12, 0), pieD=pie(.080, 0, .080, 0, 24), pieI=pie(-.090, 0, -.060, 0, -28), manoD=palma('D', (.760, 1.180, .120), (.92, .35, .10), (0, -.4, .9), .05, 'T', polo=(1.0, -.3, -.4)), **espada((-.680, .980, .340), (-.40, .74, -.52), (.3, 0, 1), d=(0, -.8, .5), polo=(1.0, -.2, -.6)), **{**TIERNO, 'boca': 10})
    g = con(a, raiz_g=(0, 180, 0), pieD=pie(.080, .060, .060, 20, 24), pieI=pie(-.090, 0, -.060, 26, -28)); g2 = con(a, raiz_g=(0, 360, 0)); f = GU(raiz_g=(0, 360, 0), cadera=(0, -.050, 0), giro=(0, -6, 0), torso=(-6, 0, 0), cabeza=(-8, 0, 6), manoD=palma('D', (.620, 1.420, .380), (.35, .90, .25), (0, -.3, .95), .05, 'T'), **espada((-.640, 1.030, .330), (-.06, 1, .02), (.3, 0, 1), polo=(1.0, -.3, -.55)), **{**TIERNO, 'boca': 18, 'lengua': (.6, .4)})
    return claves([(0, G0()), (.090, a), (.330, g), (.560, g2), (.760, f), (1.05, f), (PE.T_CIR, PE.GU_360())])
def _raices():
    """Escarba con la izquierda, agarra algo allá abajo y tira para arriba: lo que sale, sale lejos, a los pies del otro."""
    a = GU(cadera=(.030, -.400, .020), giro=(20, 10, 0), torso=(26, 14, 0), cabeza=(-10, -10, 0), pieD=pie(.100, 0, .260, 0, 26), pieI=pie(-.085, 0, -.200, 44, -30), manoD=palma('D', (.360, .110, .600), (.05, -.80, .60), (0, -.55, -.8), .45, 'R', polo=(1.0, .1, -.4)), **AFUERA(), **FUERZA)
    u_ = GU(cadera=(.010, -.150, .030), giro=(4, -10, 0), torso=(-2, -8, 0), cabeza=(-4, 12, 0), pieD=pie(.080, 0, .260, 0, 20), pieI=pie(-.085, 0, -.190, 26, -32), manoD=puño('D', (.470, 1.260, .660), (-.75, .20, -.10), (.05, .85, .52), 'R', polo=(1.0, -.4, -.3)), **AFUERA(), **{**FUERZA, 'grune': (.8, .8)}, boca=16, gola=.25)
    def suma(p, t): k = tramo(t, .12, .44, .04, .04); mas(p, manoD=mm(.008*k*math.sin(TAU*t*19), 0, .008*k*math.sin(TAU*t*23))); q = tramo(t, .53, .94, .06, .12); mas(p, manoD=mm(0, .008*q*math.sin(TAU*t*13), 0))
    return claves([(0, G0()), (.125, a), (.400, con(a, cadera=(.030, -.425, .020), torso=(29, 15, 0))), (.500, u_), (.92, u_), (PE.T_RAI, G0())], suma=suma)
def _furia():
    """Salta con la luna en alto y, a los 0,60, cae con todo lo que pesa: lo que baja atrás de él es el hueso gigante."""
    libre = lambda x, y, z, d=(.1, .8, .5): palma('D', (x, y, z), d, (-.4, -.3, .8), .35, 'R', polo=(1.0, -.1, -.4))
    a = GU(cadera=(0, -.240, -.040), giro=(18, -6, 0), torso=(20, -4, 0), cabeza=(-6, 0, 0), manoD=libre(.600, .760, .300, (.2, -.5, .8)), **espada((-.700, .900, .160), (-.20, .94, -.22), (.2, 0, 1), polo=(1.0, -.2, -.6)), **FUERZA)
    b = aire_(raiz=(0, .270, .010), cadera=(0, .020, 0), giro=(-12, -4, 0), torso=(-18, -4, 0), cabeza=(8, 0, 0), pieD=pie(.055, .200, .130, 0, 14, 26, 0, 1), pieI=pie(-.060, .150, -.160, 0, -16, 56, 0, 1), falda=.8, lengua=(0, 0), manoD=libre(.600, 1.560, .200), **espada((-.620, 1.560, .040), (-.10, .92, -.36), (0, .5, .8), polo=(1.0, .1, -.4)), **{**FUERZA, 'grune': (.8, .8)}, boca=16, gola=.4)
    c_ = con(b, raiz=(0, .150, .030), giro=(6, -2, 0), torso=(10, 0, 0), manoD=libre(.600, 1.360, .500), **espada((-.640, 1.420, .420), (-.02, .84, .54), (0, -.5, .8), polo=(1.0, 0, -.5)))
    g = GU(cadera=(0, -.330, .050), giro=(24, 0, 0), torso=(31, 0, 0), cabeza=(-8, 0, 0), pieD=pie(.110, 0, .260, 0, 26), pieI=pie(-.110, 0, -.120, 20, -34), manoD=palma('D', (.520, .420, .700), (.10, -.50, .85), (0, -.85, -.50), .2, 'R', polo=(1.0, .1, -.4)), **espada((-.560, .860, .600), (.22, -.10, .97), (0, -1, -.1), polo=(1.0, -.1, -.5)), **{**FUERZA, 'grune': (1, 1)}, boca=28, gola=.5, orejaD=(0, 12, 0), orejaI=(0, 12, 0))
    return claves([(0, G0()), (.120, a), (.320, b), (.480, con(b, raiz=(0, .310, .010))), (.545, c_), (.600, g), (.86, con(g, cadera=(0, -.310, .040), boca=7, gola=.2)), (1.10, GU(cadera=(0, -.140, .010), torso=(12, 0, 0))), (PE.T_FRO, G0())])
def _pez():
    """Como quien lanza la caña: el bastón va atrás y vuelve, y de la punta sale la raspa."""
    a = GU(cadera=(-.030, -.120, -.060), giro=(-2, -36, 0), torso=(-6, -14, 5), cabeza=(2, 26, 0), manoD=palma('D', (.480, 1.180, .520), (.05, .75, .66), (0, -.2, 1), .1, 'T'), **espada((-.560, 1.430, .020), (-.08, .80, -.60), (.2, .6, .8), d=(.2, .6, .7), polo=(1.0, .1, -.4)), **FUERZA)
    g = GU(cadera=(.020, -.150, .090), giro=(9, 8, 0), torso=(12, 10, 0), cabeza=(-2, -4, 0), pieD=pie(.050, 0, .320, 0, 10), pieI=pie(-.080, 0, -.190, 44, -30), manoD=palma('D', (.700, 1.000, .040), (.80, .10, .40), (0, -.8, .4), .1, 'T'), **espada((-.480, 1.110, .580), (.24, .16, .96), (0, -1, .1), d=(.35, .10, .8), polo=(1.0, -.2, -.45)), **{**FUERZA, 'grune': (.8, .8)}, boca=20, gola=.25)
    return claves([(0, G0()), (.090, a), (.175, g), (.330, con(g, boca=8, cadera=(.020, -.140, .080))), (.470, GU(cadera=(0, -.125, .050), torso=(10, 4, 0), **AFUERA())), (.620, GU(cadera=(0, -.110, .020), torso=(9, 0, 0))), (PE.T_PEZ, G0())])
def _marea():
    """La ola: junta el agua con los dos brazos desde atrás y la empuja con el cuerpo entero, como cuando se sacude al salir del río."""
    a = GU(cadera=(.050, -.170, -.050), giro=(6, 24, 0), torso=(10, 24, -5), cabeza=(2, -34, 0), pieD=pie(.075, 0, .150, 0, 26), pieI=pie(-.080, 0, -.130, 0, -20), manoD=palma('D', (.700, .800, -.220), (.45, -.45, -.60), (-.3, -.3, .9), .1, 'R', polo=(1.0, 0, -.7)), **espada((-.340, .830, .600), (.74, .26, .46), (0, 0, 1), d=(.3, -.2, .7), polo=(1.0, -.3, -.4)), **FUERZA)
    g = GU(cadera=(-.020, -.140, .100), giro=(9, -20, 0), torso=(10, -24, 3), cabeza=(-2, 22, 0), pieD=pie(.055, 0, .330, 0, 6), pieI=pie(-.080, 0, -.190, 46, -34), manoD=palma('D', (.240, 1.180, .760), (-.30, .50, .80), (-.35, -.10, .93), .05, 'R', polo=(1.0, -.4, -.2)), **espada((-.680, 1.080, .400), (-.34, .62, .70), (-.2, 0, 1), d=(.10, .05, 1), polo=(1.0, -.2, -.6)), **{**FUERZA, 'grune': (.7, .7)}, boca=22, gola=.3)
    return claves([(0, G0()), (.085, a), (.185, g), (.340, con(g, giro=(8, -28, 0), torso=(9, -28, 3), boca=9)), (.500, GU(cadera=(0, -.125, .050), giro=(4, -14, 0), torso=(6, -10, 2), **AFUERA())), (.70, GU(cadera=(0, -.110, .020))), (PE.T_MAR, G0())])
def _torrente():
    """Bastón al frente, patas firmes, y que salga el río: el chorro lo empuja para atrás y él aguanta."""
    D2 = dict(u2=.250, ug=.020)
    a = GU(cadera=(-.020, -.150, -.070), giro=(6, -24, 0), torso=(9, -10, 0), cabeza=(4, 22, 0), pieD=pie(.060, 0, .220, 0, 10), pieI=pie(-.085, 0, -.220, 0, -44), **espada((-.500, 1.040, .280), (.16, .28, .94), (0, 1, 0), d=(.1, -.7, .6), d2=(-.5, -.3, .7), polo=(1.0, -.2, -.7), polo2=(1.0, -.4, -.3), **D2), **FUERZA)
    g = GU(cadera=(0, -.190, .040), giro=(9, -24, 0), torso=(12, -8, 0), cabeza=(-2, 22, 0), pieD=pie(.065, 0, .330, 0, 8), pieI=pie(-.090, 0, -.260, 20, -44), **espada((-.480, 1.060, .470), (.20, .05, .98), (0, 1, 0), d=(.2, -.6, .7), d2=(-.6, -.2, .7), polo=(1.0, -.3, -.6), polo2=(1.0, -.5, -.2), **D2), **{**FUERZA, 'grune': (.9, .9), 'parpadoD': .40, 'parpadoI': .40}, boca=16, gola=.35, viento=1.8, orejaD=(20, -30, 0), orejaI=(20, -30, 0))
    def suma(p, t): k = tramo(t, .18, .84, .04, .12); w = math.sin(TAU*t*17); mas(p, cadera=(.004*k*w, 0, -.050*k*suave((t - .18)/.6)), manoI=mm(.006*k*w, .006*k*math.sin(TAU*t*21), 0), cabeza=(.8*k*w, 0, 0)); p['pieD'][2] -= .03*k*suave((t - .18)/.6)
    return claves([(0, G0()), (.090, a), (.180, g), (.82, g), (.98, GU(cadera=(0, -.110, 0), boca=4)), (PE.T_TOR, G0())], suma=suma)
def _totem():
    """Levanta el bastón a dos manos y lo clava, ¡toc!, bien adelante de la guata. Le da una palmadita al suelo, para que crezca, y se relame."""
    D2 = dict(u2=-.300, ug=.040); a = GU(raiz=(0, .035, 0), cadera=(0, .000, -.020), giro=(-4, -8, 0), torso=(-10, 0, 0), cabeza=(-8, 0, 0), pieD=pie(.070, .060, .120, 0, 18, 10), pieI=pie(-.075, .020, -.110, 16, -28), **espada((-.330, 1.380, .620), (-.14, 1, .10), (.2, 0, 1), polo=(1.0, -.1, -.4), polo2=(1.0, -.2, -.1), **D2), boca=10, sonrie=(.5, .5))
    g = GU(cadera=(0, -.175, .010), giro=(9, -4, 0), torso=(12, 0, 0), cabeza=(-8, 0, 0), pieD=pie(.080, 0, .140, 0, 20), pieI=pie(-.085, 0, -.100, 0, -28), **espada((-.190, .945, .700), (0, 1, .02), (.1, 0, 1), polo=(1.0, -.4, -.5), polo2=(1.0, -.4, -.4), **D2), boca=22, sonrie=(.8, .8), gola=.25, orejaD=(0, 12, 0), orejaI=(0, 12, 0), **{k: v for k, v in TIERNO.items() if k not in ('boca', 'sonrie')})
    pa = lambda y: con(g, cadera=(.020, -.300, .020), giro=(16, 6, 0), torso=(22, 10, 0), cabeza=(-4, 6, 0), manoD=palma('D', (.400, y, .640), (.05, -.95, .30), (0, -.3, .95), .05, 'R', polo=(1.0, .1, -.4)), **espada((-.420, .945, .520), (-.06, 1, -.04), (.2, 0, 1), polo=(1.0, -.2, -.6)), boca=8)
    up = con(g, cadera=(0, -.060, 0), giro=(2, -6, 0), torso=(-4, 0, 0), cabeza=(-9, 0, 5), manoD=palma('D', (.560, 1.000, .440), (.55, .60, .55), (0, -.4, .9), .05, 'T'), **espada((-.560, 1.000, .380), (-.05, 1, .02), (.3, 0, 1), polo=(1.0, -.3, -.55)), boca=14, sonrie=(1, 1), gola=.05, orejaD=(0, 0, 0), orejaI=(0, 0, 0))
    f = claves([(0, G0()), (.095, a), (.185, g), (.270, con(g, cadera=(0, -.150, .005), torso=(9, 0, 0))), (.420, pa(.300)), (.500, pa(.170)), (.580, pa(.300)), (.760, up), (.900, up), (PE.T_TOT, G0())]); return lambda t: se_relame(f(t), t, .70, 'D', .36)
def _lluvia():
    """Revuelve el cielo con el bastón, como la olla de la abuela, y abre la boca para probar la primera gota."""
    g = GU(cadera=(0, -.020, 0), giro=(-2, -8, 0), torso=(-9, 0, 0), cabeza=(-14, 6, 0), pieD=pie(.065, 0, .110, 8, 18), pieI=pie(-.070, 0, -.100, 8, -28), manoD=palma('D', (.720, 1.230, .420), (.60, .10, .80), (0, 1, 0), .12, 'T', polo=(1.0, -.6, -.3)), **espada((-.660, 1.620, .260), (-.06, .98, .05), (.3, 0, 1), d=(.1, .6, .8), polo=(1.0, .1, -.3)), **{**TIERNO, 'boca': 14, 'sonrie': (1, 1)})
    def suma(p, t):
        k = tramo(t, .08, 1.00, .08, .16); f = TAU*(t - .08)*2.4; q = p['manoI']; R = rx(.24*k*math.sin(f)) @ rz(.24*k*math.cos(f)); q[3:6], q[6:9] = R @ q[3:6], R @ q[6:9]; q[0] += .05*k*math.cos(f); q[2] += .07*k*math.sin(f); mas(p, cadera=(.014*k*math.cos(f), 0, 0), torso=(0, 0, -3*k*math.cos(f))); menea(p, t, .8*k, 2.6, 24, 1)
    l = con(g, cabeza=(-22, 10, 6), boca=26, lengua=(.95, .2), feliz=1.0); return claves([(0, G0()), (.140, g), (.72, g), (.86, l), (1.08, l), (PE.T_LLU, G0())], suma=suma)
def _roble():
    """Se encoge abrazado a su bastón, como si enterrara algo, y se estira entero golpeándose la guata: lo que tiene enterrado sale a cuidarlo."""
    a = GU(cadera=(0, -.260, .000), giro=(14, 0, 0), torso=(20, 0, 0), cabeza=(12, 0, 0), pieD=pie(.070, 0, .110, 0, 18), pieI=pie(-.075, 0, -.090, 0, -26), manoD=palma('D', (.100, .880, .700), (-.92, .30, .15), (0, 0, -1), .3, 'T', polo=(1.0, -.5, .0)), **espada((-.260, .960, .700), (.02, .98, .10), (.2, 0, 1), d=(.9, .1, .3), polo=(1.0, -.6, -.1)), parpadoD=1, parpadoI=1)
    g = GU(cadera=(0, .000, 0), giro=(-3, 0, 0), torso=(-13, 0, 0), cabeza=(-8, 0, 0), pieD=pie(.110, 0, .100, 0, 24), pieI=pie(-.115, 0, -.080, 0, -30), manoD=puño('D', (.720, 1.180, .340), (-.35, .30, -.88), (.10, .90, .30), 'T', polo=(1.0, -.4, -.4)), **espada((-.660, 1.060, .330), (-.10, .99, .02), (.3, 0, 1), polo=(1.0, -.2, -.5)), **{**FUERZA, 'sonrie': (.6, .6), 'grune': (.2, .2)}, gola=.45, boca=6, viento=.4)
    def suma(p, t): k = tramo(t, .20, .95, .05, .25); mas(p, respira=1.8*k); p['homb'][1] += .010*k; p['homb'][4] += .010*k
    return claves([(0, G0()), (.110, a), (.215, g), (.92, con(g, cabeza=(-8, 6, 3))), (PE.T_ROB, G0())], suma=suma)
def clips():
    GG, KK, II = ('G', 'G'), ('K', 'K'), ('I', 'I'); S = {q[0]: q for q in PE.clips()}; [S.update({n: (*S[n][:2], f(), *S[n][3:])}) for n, f in (('Impacto_fuerte', _impacto_fuerte), ('Circulo', _circulo), ('Raices', _raices), ('Furia_roble', _furia), ('Pez', _pez), ('Marea', _marea), ('Torrente', _torrente), ('Totem', _totem), ('Lluvia', _lluvia), ('Roble', _roble))]
    C.DEL_CHAMAN.update(('Totem', 'Toque', 'Semilla', 'Circulo', 'Espiritu', 'Pez', 'Lluvia', 'Marea', 'Torrente', 'Tormenta', 'Raices', 'Roble', 'Espinas', 'Furia_roble', 'Bosque'))
    L = [('Ataque1', TG, _ataque1(), fx_ataque1, 60, GG), ('Ataque2', TG, _ataque2(), fx_ataque2, 60, GG), ('Ataque3', TG, _ataque3(), fx_ataque3, 60, GG), S['Zarpazo1'], S['Zarpazo2'],
         S['Impacto'], S['Impacto_fuerte'], ('Aturdido_loop', T_ATU, p_aturdido, PE.fx_aturdido, 30, '-'), S['Cae'], S['Caido_loop'], S['Levanta'], ('Herido_loop', T_HER, p_herido, None, 30, '-'), ('Victoria', T_VIC, _victoria(), PE.fx_victoria, 30, II)]
    return L + [S[n] for n in ('Totem', 'Toque', 'Semilla', 'Circulo', 'Espiritu', 'Pez', 'Lluvia', 'Marea', 'Torrente', 'Tormenta', 'Raices', 'Roble', 'Espinas', 'Furia_roble', 'Bosque')]
