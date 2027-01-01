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
    a = GU(cadera=(-.010, -.040, -.060), giro=(-4, -24, 0), torso=(-12, -18, 3), cabeza=(-4, 34, 0), boca=8, **espada((-.380, 1.440, .060), (-.30, .72, -.62), (.2, .5, 1), u2=-.26, d2=(.1, .2, .9), polo=(1.0, -.1, -.5), polo2=(1.0, .2, -.3))); a.update(con(a, **FUERZA))
    g = GU(cadera=(.010, -.190, .120), giro=(16, 12, 0), torso=(26, 14, -2), cabeza=(-10, -18, 0), pieD=pie(.090, 0, .330, 0, 12), pieI=pie(-.105, 0, -.185, 34, -34), boca=20, gola=.3, **espada((-.190, .900, .600), (.14, .10, .98), (0, -1, .1), u2=-.26, d2=(.3, -.4, .8), polo=(1.0, -.1, -.5), polo2=(1.0, -.2, -.3)), **{**FUERZA, 'grune': (1, 1)})
    return claves([(0, G0()), (.190, a), (.320, g), (.440, con(g, cadera=(.010, -.205, .110), boca=8)), (TG, G0())])
def fx_ataque1(t, W, pos): c = fijo('a1', t, .325, en_bas(W, pos)); return junta(polvo(t, .325, al_suelo(c), 5, .7, .40, base=0, abre=.45), migas(t, .325, c, 4, .5, .50))
def _ataque2():
    """El barrigazo: el báculo a un lado y toda la panza por delante. ¡Pum!"""
    a = GU(cadera=(0, -.130, -.110), giro=(-2, 10, 0), torso=(18, 6, 0), cabeza=(-6, -8, 0), manoD=puño('D', (.640, .900, -.060), (-.2, .6, .7), (.1, -.7, .6), 'R', polo=(1.0, 0, -.8)), **espada((-.690, .990, .020), (-.40, .88, -.20), (.3, 0, 1), polo=(1.0, 0, -.7)), **FUERZA)
    g = GU(cadera=(0, -.030, .290), giro=(-16, -6, 0), torso=(-16, -4, 0), cabeza=(14, 6, 0), pieD=pie(.085, 0, .380, 0, 12), pieI=pie(-.105, 0, -.100, 46, -30), boca=0, infla=1.0, parpadoD=.9, parpadoI=.9, gola=.25, falda=.35, manoD=puño('D', (.780, 1.020, -.060), (-.2, .6, .7), (.5, -.5, .5), 'R', polo=(1.0, .1, -.6)), **espada((-.800, 1.060, -.020), (-.56, .80, -.10), (.3, 0, 1), polo=(1.0, .1, -.6)), cenoD=14, cenoI=14)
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

def clips():
    GG, KK, II = ('G', 'G'), ('K', 'K'), ('I', 'I'); S = {q[0]: q for q in PE.clips()}
    C.DEL_CHAMAN.update(('Totem', 'Toque', 'Semilla', 'Circulo', 'Espiritu', 'Pez', 'Lluvia', 'Marea', 'Torrente', 'Tormenta', 'Raices', 'Roble', 'Espinas', 'Furia_roble', 'Bosque'))
    L = [('Ataque1', TG, _ataque1(), fx_ataque1, 60, GG), ('Ataque2', TG, _ataque2(), fx_ataque2, 60, GG), ('Ataque3', TG, _ataque3(), fx_ataque3, 60, GG), S['Zarpazo1'], S['Zarpazo2'],
         S['Impacto'], S['Impacto_fuerte'], ('Aturdido_loop', T_ATU, p_aturdido, PE.fx_aturdido, 30, '-'), S['Cae'], S['Caido_loop'], S['Levanta'], ('Herido_loop', T_HER, p_herido, None, 30, '-'), ('Victoria', T_VIC, _victoria(), PE.fx_victoria, 30, II)]
    return L + [S[n] for n in ('Totem', 'Toque', 'Semilla', 'Circulo', 'Espiritu', 'Pez', 'Lluvia', 'Marea', 'Torrente', 'Tormenta', 'Raices', 'Roble', 'Espinas', 'Furia_roble', 'Bosque')]
