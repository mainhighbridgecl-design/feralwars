"""El Husky siberiano de Brujo: un patín del trineo de báculo, con un frasco colgando donde guarda los secretos que no pudo aguantarse. De noche brillan como la aurora.

Aquí va lo que cambia con esa arma (los clips con «_b»: el juego los pone en lugar de los de siempre), las habilidades de Brujo, que son las de todos los brujos, y dos cosas que hace
cuando nadie lo mira. La magia sale a los 0,18 o 0,20 s; Garras del abismo a los 0,35; Mirada de piedra a los 0,25; Maldición ancestral a los 0,50; Eclipse a los 0,40.

Cómo pelea: susurrando. No grita conjuros: le cuenta un secreto al frasco y el frasco se encarga. Sus secretos tienen carita, se portan mal y le tienen cariño.
"""
from husky_siberiano_clips import *
import husky_siberiano_clips as C
from husky_siberiano_pelea import CALMA, OYE, ORGULLO, AULLIDO, impacto, impacto_fuerte, copitos, nieve, hielo, humitos, anillos, ronda_, PLANO, al_suelo, TG
Z3 = V(0, 0, 1)
MAGIA = dict(masc=0, boca=5, sonrie=(-.1, -.1), parpB=(0, 0), cenoD=15, cenoI=15, cejaD=-.02, cejaI=-.02, parpadoD=.22, parpadoI=.22, pupila=1.0)
SUSURRA = dict(masc=0, boca=4, sonrie=(.4, .1), parpB=(.2, .2), cenoD=-3, cenoI=6, cejaD=.06, cejaI=0, parpadoD=.30, parpadoI=.40)
BAC = dict(Q=(-.620, .895, .300), eje=(-.03, 1, .01), filo=(-.97, 0, .25), d=(.35, -.12, .90), polo=(1.0, -.5, -.6), w='R')                # plantado a su lado
def BA(Q=None, eje=None, filo=None, **k): return espada(Q or BAC['Q'], eje or BAC['eje'], filo or BAC['filo'], **{**{q: BAC[q] for q in ('d', 'polo', 'w')}, **k})
PALMA_S = lambda c=(.480, 1.050, .400), d=(.25, .10, .95), n=(0, 1, -.12), **k: palma('D', c, d, n, k.pop('cierra', .16), 'R', polo=k.pop('polo', (1.0, -.6, -.4)))
def en_frasco(W, pos): return pos['Frasco'] + W['Frasco'] @ V(0, -.150, 0) if 'Frasco' in pos else pos['Mandoble']
def QB(**k): return con(**{**dict(cadera=(.014, -.026, 0), giro=(1, 8, 0), torso=(1, 4, -2), cabeza=(0, 0, 4), pieD=PZ(.060, .060, 18), pieI=PZ(-.060, -.020, -26), manoD=PALMA_S(), shu=0, boca=0, parpadoD=.12, parpadoI=.16), **BA(), **k})
def p_idle_b(t):
    """Con un secreto en la palma. Le susurra algo, el secreto le contesta; se miran; los dos ponen cara de que aquí no pasó nada."""
    T = T_IDLE; b = aire(t, T/2, .45); s = S_(t, T); par = parpadeo(t, .60, 4.85); k = tramo(t, 1.30, 2.90, .30, .25); r = tramo(t, 3.05, 4.25, .20, .30); p = QB(); m_ = PALMA_S((.300, 1.200, .520), (-.10, .20, .97))
    mas(p, cadera=(.006*s, .008*b, 0), giro=(0, .8*s, .4*s), torso=(-1.6*b + 7*k, 5*k - 5*r, -.7*s - 3*k), cabeza=(5 + 10*k - .8*b - 9*r, 16*(1 - k) + 6*k - 34*r, 1.5*s + 9*k), respira=1.1*b - .2, gola=.03*b, parpadoD=.9*par + .24*k, parpadoI=.9*par + .24*k, boca=4.5*k*abs(math.sin(TAU*t*2.6)), sonrie=(-.5*r, -.25*r), mirada=(8*(1 - k)*(1 - r) + 6*r*math.sin(TAU*(t - 3.05)*.9), -5), cejaD=.07*r, dobla=(.55*r, 0), falda=.02*b)
    p['manoD'][:] = np.array(PALMA_S(), float)*(1 - k) + np.array(m_)*k + np.array(mm(.004*s, .010*b, 0)); mece(p, t, T/2, .85); return p
def fx_idle_b(t, W, pos):
    a = TAU*t/T_IDLE; k = tramo(t, 1.30, 2.90, .30, .25); r = tramo(t, 3.05, 4.25, .2, .3); c = palma_c(W, pos, 'D') + V(.010*math.sin(2*a), .115 + .016*math.sin(3*a), 0); return {'Secreto0': (c, ry(.10 + .8*(1 - k) - .9*r) @ rz(.10*math.sin(4*a) - .25*k), 1.05 + .06*math.sin(5*a) + .16*campana(t, 2.95, .10))}
G_BA = dict(Q=(-.420, .985, .420), eje=(-.16, .86, .48), filo=(-.20, -.45, .90), d=(.45, -.20, .85), polo=(1.0, -.4, -.5))
PAL_G = lambda dy=0.0: palma('D', (.480, 1.180 + dy, .470), (.05, .62, .78), (-.25, .75, -.55), .25, 'R', polo=(1.0, -.6, -.3))
def GB(**k): return con(**{**dict(cadera=(0, -.115, -.010), giro=(5, -18, 0), torso=(8, -5, 0), cabeza=(4, 18, -4), pieD=PZ(.100, .210, 18), pieI=PZ(-.140, -.200, -48, talon=4), gola=.08, cola=(4, 0, 0), manoD=PAL_G(), shu=0, **MAGIA), 'boca': 0, **BA(**G_BA), **k})
def p_guardia_b(t):
    """El báculo adelante, el frasco meciéndose, y los secretos dándole vueltas a la pata, impacientes."""
    T = T_GUA; a = TAU*t/T; w, c = math.sin(a), math.cos(a); b = .5 - .5*c; q = {**G_BA, 'Q': tuple(V(*G_BA['Q']) + V(.006*w, .012*c, .004*w)), 'eje': (-.16 + .03*w, .86, .48 + .02*c)}; p = GB(**BA(**q)); mas(p, cadera=(.012*w, -.016*b, .006*c), giro=(0, 1.8*w, .7*w), torso=(1.3*b, 0, .5*w), cabeza=(-1.2*b, -1.4*w, 1.0*w), respira=1.2*b, gola=.04*b, manoD=mm(.010*w, .012*c, .006*w), parpadoD=.75*campana(t, 1.10, .08), parpadoI=.75*campana(t, 1.10, .08), cola=(2*b, 5*w, 10*math.sin(2*a)), viento=.30); return p
def fx_guardia_b(t, W, pos): c = palma_c(W, pos, 'D') + W['ManoD'] @ (E_['e'].ma['D']['n']*.13); return {f'Secreto{i}': (c + V(.105*math.cos(g), .03*math.sin(2*g), .105*math.sin(g)), ry(-g) @ rz(.25), .62) for i in range(3) for g in (TAU*(t/T_GUA + i/3),)}
def I0(): return p_idle_b(0.0)
def G0b(): return p_guardia_b(0.0)
def p_caminar_b(t):
    """Usa el báculo de bastón, un paso sí y otro no, con aire de profeta. El otro brazo guarda algo bajo la capa."""
    p, u, c, h, st = camina(t, .25); k = suave(min(1, max(0, .5 + .75*c))); y = .055*(1 - abs(2*((u + .5) % 1.0) - 1)); z = .300 + .150*c; m_ = BA((-.600, .905 + y + .010*h, z), (-.04, 1, -.05*c - .02), (-.97, 0, .25))
    for a, x in m_.items(): p[a][:] = x
    p['shu'][0] = 0; p['manoD'][:] = palma('D', (.140, 1.010 + .010*h, .430 - .010*c), (-.85, .10, .35), (0, .1, -1), .30, 'T', polo=(1.0, -.6, -.4)); return p
def p_correr_b(t):
    """Se arremanga el abrigo y corre con el báculo debajo del brazo, como si llegara tarde a contar algo."""
    p, u, c, h, st = corre(t); m_ = BA((-.500, .965 + .030*h, .040 - .040*c), (-.10, .20 + .05*math.sin(TAU*u), .97), (-.55, .75, .1), d=(.20, -.85, .15), polo=(1.0, -.25, -.9))
    for a, x in m_.items(): p[a][:] = x
    p['shu'][0] = 0; p['manoD'][:] = palma('D', (.430, .820 + .030*h, .260 + .200*c), (-.15, -.10, .95), (-.95, -.2, 0), .75, 'T', polo=(.8, -.3, -1.0)); return p
def AI_B(**k): return aire_(**{**dict(manoD=palma('D', (.700, 1.220, .060), (.92, .20, .10), (0, -.95, .2), .05, 'T', polo=(1.0, 0, -.5)), shu=0, falda=.8), **BA((-.600, 1.120, .180), (-.30, .90, .25), (-.8, -.2, .5), polo=(1.0, -.2, -.5)), **k})
def p_salto_b(): return salta(AI_B)
def p_aire_b(t): return flota(AI_B, t)
def p_aterriza_b():
    """Cae despacio, inflado como un paracaídas, y planta el báculo con dignidad. El sombrero le tapa los ojos un segundo."""
    g = QB(cadera=(0, -.240, -.030), giro=(12, 0, 0), torso=(15, 0, 0), cabeza=(10, 0, 0), pieD=PZ(.110, .120, 24), pieI=PZ(-.110, -.080, -30), manoD=palma('D', (.560, .980, .220), (.60, .20, .70), (0, -.95, .2), .05, 'R'), parpadoD=.7, parpadoI=.7, falda=.35); m1 = con(AI_B(), cadera=(0, -.04, 0), giro=(9, 0, 0), falda=.8, **BA((-.620, 1.000, .270), (-.10, 1, .08), (-.9, 0, .4))); return cae_(AI_B, g, m1, lambda **k: QB(manoD=I0()['manoD'], **k) if k else I0())
def MO_B(**k): return monta_(**{**dict(manoD=RIENDA(), shu=0), **BA((-.560, .900, .320), (-.10, .98, -.10), (-.9, 0, .4), w='T'), **k})
def p_monta_b(t): return trota(MO_B, t)
def p_monta_corre_b(t): return galopa(MO_B, t)

# ------------------------------------------------------------------------------ lo que suelta
def escapan(t, t0, c, hacia=(0, .4, 1), n=4, r=.9, dura=.70, base=0, abre=.45, cada=.03, e=1.0, onda=.10):
    """Secretos que salen volando del frasco hacia donde se les diga, haciendo eses y muy contentos."""
    d = {}; h = uni(np.asarray(hacia, float)); S, N = marco(h, Y1 if abs(h[1]) < .9 else Z3)
    for i in range(n):
        u = (t - t0 - cada*i)/dura; g = TAU*(i/n + .1)
        if 0 < u < 1: q = 1 - (1 - u)**2; d[f'Secreto{(base + i) % 8}'] = (np.asarray(c, float) + h*r*q + (S*math.cos(g) + N*math.sin(g))*abre*q*r*.5 + S*onda*math.sin(8*u + i), lleva(Y1, uni(-h + Y1*.6)) @ rz(.4*math.sin(7*u + i)), e*nace(u, .14, .30))
    return d
def orbita(t, a, b, c, n=5, r=.45, vel=.9, alto=.10, base=0, e=.8, cierra=0.0):
    k = tramo(t, a, b, .14, .10); q = (t - a)/(b - a)
    return {} if k < .02 else {f'Secreto{(base + i) % 8}': (np.asarray(c, float) + V(math.cos(g)*r*(1 - cierra*q), alto*math.sin(2*g + i), math.sin(g)*r*(1 - cierra*q)), ry(-g) @ rz(.3), e*k) for i in range(n) for g in (TAU*(t*vel + i/n),)}
def pulgas(t, t0, c, hacia, n=6, r=1.0, dura=.70, abre=.6, e=1.0, base=0):
    d = {}; h = np.asarray(hacia, float); az = random.Random(4)
    for i in range(n):
        u = (t - t0 - .03*i)/dura; v = h + V(az.uniform(-1, 1)*abre, az.uniform(0, 1)*abre*.4, az.uniform(-1, 1)*abre*.5)
        if 0 < u < 1: d[f'PulgaG{(base + i) % 6}'] = (np.asarray(c, float) + v*r*u + Y1*(1.6*u - 2.0*u*u)*.6*r, ry(math.atan2(v[0], v[2])) @ rx(4*u + i), e*nace(u, .12, .25))
    return d

# ------------------------------------------------------------------------------ la seguidilla
def _ataque1():
    """Un varillazo con el patín: el frasco se sacude y de ahí sale un secreto a los codazos."""
    a = GB(cadera=(-.030, -.110, -.070), giro=(0, -38, 0), torso=(-3, -16, 5), cabeza=(6, 42, -4), pieD=PZ(.100, .170, 12), **BA((-.500, 1.290, -.040), (-.40, .80, -.45), (.1, .45, .88), d=(.10, .55, .75), polo=(1.0, .1, -.5))); g = GB(cadera=(.030, -.180, .080), giro=(9, 6, 0), torso=(14, 12, -3), cabeza=(-4, -10, 2), pieD=PZ(.105, .300, 14), pieI=PZ(-.140, -.200, -40, talon=32), manoD=palma('D', (.560, .980, .000), (.4, -.4, -.6), (0, .8, -.4), .2, 'T', polo=(.9, .1, -.8)), **BA((-.200, 1.010, .560), (.10, .34, .93), (0, -.93, .34), d=(.35, -.40, .80), polo=(1.0, -.2, -.45)), **{**MAGIA, 'boca': 14}); h = con(g, cadera=(.030, -.200, .075), torso=(18, 14, -3), **BA((-.170, .920, .540), (.14, .10, .98), (0, -1, .1), d=(.35, -.45, .75), polo=(1.0, -.2, -.45)), boca=6)
    return claves([(0, G0b()), (.150, a), (.325, g), (.390, h), (.540, con(h, boca=2)), (.670, GB(cadera=(0, -.130, -.010))), (TG, G0b())])
def fx_ataque1(t, W, pos): c = fijo('b1', t, .315, en_frasco(W, pos)); return junta(fx_guardia_b(t, W, pos) if t < .18 or t > .70 else {}, escapan(t, .310, c, (0, .10, 1), 3, .9, .42, 3, .35, e=.95))
def _ataque2():
    """Otro, de vuelta: barre con la curva del patín y engancha al que esté cerca."""
    a = GB(cadera=(.030, -.150, -.020), giro=(6, 24, 0), torso=(10, 30, -4), cabeza=(0, -46, 3), **BA((.140, .990, .420), (.82, .42, .10), (.1, -.1, 1), d=(.55, -.10, .60), polo=(1.0, -.15, -.2)), manoD=palma('D', (.620, 1.060, -.080), (.7, .1, -.5), (0, -.9, .2), .1, 'T', polo=(.9, .1, -.8))); g = GB(cadera=(-.010, -.170, .080), giro=(7, -10, 0), torso=(10, -4, 2), cabeza=(-2, 12, 0), pieD=PZ(.105, .290, 10), pieI=PZ(-.140, -.200, -44, talon=28), manoD=palma('D', (.640, 1.100, .100), (.85, .2, .2), (0, -.9, .2), .1, 'T', polo=(1.0, 0, -.6)), **BA((-.230, 1.000, .560), (-.05, .22, .97), (-1, 0, 0), d=(.15, -.30, .92), polo=(1.0, -.15, -.45)), **{**MAGIA, 'boca': 14}); h = con(g, cadera=(-.040, -.150, .040), giro=(6, -34, 0), torso=(7, -26, 4), cabeza=(0, 48, -3), **BA((-.560, 1.040, .220), (-.88, .34, .10), (-.1, 0, -1), d=(-.25, -.10, .88), polo=(1.0, -.1, -.6)), boca=6)
    return claves([(0, G0b()), (.150, a), (.325, g), (.400, h), (.540, con(h, boca=2)), (.670, GB(cadera=(0, -.130, 0), giro=(5, -24, 0))), (TG, G0b())])
def fx_ataque2(t, W, pos): c = fijo('b2', t, .320, en_frasco(W, pos)); return junta(fx_guardia_b(t, W, pos) if t < .16 or t > .70 else {}, escapan(t, .315, c, (-.3, .15, 1), 3, .9, .42, 0, .35, e=.95))
def _ataque3():
    """Golpea el suelo con el patín, como quien pide silencio en la sala, y todos los secretos saltan a la vez."""
    a = GB(cadera=(0, -.040, -.030), giro=(0, 0, 0), torso=(-7, 0, 0), cabeza=(2, 6, 0), pieD=PZ(.090, .150, 16), **BA((-.360, 1.300, .380), (-.06, 1, .06), (-.6, 0, .8), d=(.30, .35, .88), polo=(1.0, .1, -.4)), manoD=palma('D', (.380, 1.440, .330), (.10, .92, .30), (0, .3, -.95), .1, 'T', polo=(1.0, -.2, -.3))); g = GB(cadera=(0, -.230, .040), giro=(12, 0, 0), torso=(14, 0, 0), cabeza=(-8, 0, 0), pieD=PZ(.110, .240, 18), pieI=PZ(-.140, -.180, -40, talon=18), **BA((-.330, .930, .520), (-.04, 1, .05), (-.6, 0, .8), d=(.35, -.25, .88), polo=(1.0, -.3, -.4)), manoD=palma('D', (.480, 1.000, .560), (.30, .10, .95), (0, -.95, .1), .0, 'R', polo=(1.0, -.4, -.4)), gola=.35, falda=.4, **{**MAGIA, 'boca': 18})
    return claves([(0, G0b()), (.180, a), (.325, g), (.400, con(g, cadera=(0, -.215, .035))), (.560, con(g, cadera=(0, -.190, .020), boca=4, gola=.1, falda=.1)), (.690, GB(cadera=(0, -.140, 0))), (TG, G0b())])
def fx_ataque3(t, W, pos): c = V(-.30, .06, .62); return junta(fx_guardia_b(t, W, pos) if t < .18 or t > .70 else {}, anillos(t, .320, c, 2, PLANO, .6, 6.5, .40), escapan(t, .322, c, (0, 1, .5), 6, .9, .44, 0, 1.1, .01, 1.0), nieve(t, .322, c, 6, .6, .40))

# ------------------------------------------------------------------------------ Sombra
T_CAN = 1.20
def p_canta_b(t):
    """Conjura: le cuenta el secreto al frasco, bajito, con la pata al lado de la boca para que no lo lean los labios. El frasco se pone más y más brillante."""
    T = T_CAN; a = TAU*t/T; w = math.sin(a); p = GB(cadera=(-.030, -.080, 0), giro=(3, -14, 0), torso=(8, -10, 4), cabeza=(6, -22, 8), **BA((-.330, 1.010, .470), (-.10, 1, .02), (-.45, 0, .9), d=(.40, -.10, .90), polo=(1.0, -.4, -.4)), manoD=palma('D', (.050, 1.420, .680), (-.55, .80, .15), (-.75, -.3, -.55), .15, 'C', polo=(1.0, -.6, 0)), viento=1.0, **SUSURRA); mas(p, boca=5*abs(math.sin(2*a)) + 2*abs(math.sin(5*a)), cabeza=(1.5*w, 0, 1.2*w), torso=(.8*w, 0, 0), falda=.06 + .05*w, gola=.05 + .03*w, cola=(4*w, 4*w, 8*math.sin(2*a))); return p
def fx_canta_b(t, W, pos): c = en_frasco(W, pos); return {f'Secreto{i}': (c + V(.26*math.cos(g), .10*math.sin(2*g + i) + .04, .26*math.sin(g)), ry(-g) @ rz(.3), .70) for i in range(6) for g in (TAU*(t/T_CAN + i/6),)}
T_ORB = .92
def _orbe():
    """Junta los secretos en una bola entre las patas y la sopla: ¡fuuu! Se va temblando, que es como se va un secreto."""
    a = GB(cadera=(-.010, -.130, -.050), giro=(3, -20, 0), torso=(6, -12, 0), cabeza=(8, 24, 0), manoD=palma('D', (.200, 1.190, .460), (.05, .15, .98), (0, 1, -.1), .20, 'R', polo=(1.0, -.6, -.3)), **{**MAGIA, 'boca': 7, 'cejaD': .06, 'cejaI': .06}); g = GB(cadera=(.020, -.150, .080), giro=(7, 0, 0), torso=(11, 6, 0), cabeza=(-6, -4, 0), pieD=PZ(.105, .300, 14), pieI=PZ(-.140, -.205, -44, talon=26), manoD=palma('D', (.260, 1.220, .720), (.10, .75, .55), (0, -.55, .85), .05, 'R', polo=(1.0, -.4, -.3)), gola=.25, falda=.2, **{**MAGIA, 'boca': 13, 'parpadoD': .5, 'parpadoI': .5, 'sonrie': (-.6, -.6)})
    return claves([(0, G0b()), (.095, a), (.185, g), (.330, con(g, boca=9)), (.520, con(g, cadera=(.010, -.130, .040), boca=3)), (.720, GB(cadera=(0, -.125, 0))), (T_ORB, G0b())])
def fx_orbe(t, W, pos):
    c = palma_c(W, pos, 'D') + V(0, .13, .10); d = orbita(t, .0, .20, c, 6, .16, 3.0, .10, 0, .75) if t < .20 else {}; b = fijo('or', t, .188, c); return junta(d, anillos(t, .180, b, 2, I3, .5, 4.0, .36), copitos(t, .180, b, 6, .6, .45, sube=.3))
T_GAR = 1.12
def _garras():
    """Hunde el patín en la nieve, engancha algo que hay abajo y lo levanta de un tirón. Lo de abajo tiene garras."""
    a = GB(cadera=(0, -.060, -.030), giro=(-2, 0, 0), torso=(-6, 8, 0), cabeza=(2, 0, 0), **BA((-.300, 1.380, .340), (.10, -.90, .40), (0, .4, .9), d=(.35, .35, .85), polo=(1.0, .2, -.3)), manoD=palma('D', (.200, 1.300, .440), (-.7, .4, .4), (-.4, -.8, -.2), .4, 'R', polo=(1.0, -.2, -.3))); g = GB(cadera=(0, -.330, .050), giro=(18, 0, 0), torso=(22, 0, 0), cabeza=(-16, 0, 0), pieD=PZ(.130, .260, 20), pieI=PZ(-.150, -.180, -38, talon=26), **BA((-.180, .960, .560), (.10, -.86, .50), (0, .5, .86), d=(.45, -.10, .85), polo=(1.0, -.1, -.3)), manoD=palma('D', (.260, .620, .620), (.05, -.70, .70), (0, -.7, -.7), .35, 'R', polo=(1.0, 0, -.4)), **{**MAGIA, 'boca': 8})
    h = GB(cadera=(0, -.080, -.050), giro=(-6, 0, 0), torso=(-10, 0, 0), cabeza=(0, 0, 0), pieD=PZ(.120, .240, 18), **BA((-.360, 1.330, .420), (.05, .60, .80), (0, -.8, .6), d=(.30, .30, .90), polo=(1.0, .1, -.4)), manoD=palma('D', (.400, 1.440, .400), (.10, .85, .50), (0, .5, -.85), .55, 'T', polo=(1.0, -.2, -.3)), gola=.4, falda=.4, **{**MAGIA, 'boca': 20})
    return claves([(0, G0b()), (.100, a), (.200, g), (.280, g), (.370, h), (.620, con(h, boca=6, gola=.2, falda=.1)), (.880, GB(cadera=(0, -.125, 0))), (T_GAR, G0b())])
def fx_garras(t, W, pos): c = V(-.10, .05, .85); return junta(nieve(t, .200, c, 6, .5, .40), nieve(t, .355, c, 12, 1.0, .55, 0, 9, 1.4), hielo(t, .355, c, 8, .9, .50), anillos(t, .350, c, 2, PLANO, .5, 4.5, .40), humitos(t, .355, c, 6, .8, .55, sube=.7))
T_RAY = 1.02
def _rayo():
    """Apunta el patín como un trineo cuesta abajo y suelta todo de una vez. El culatazo le corre los pies en la nieve."""
    L = lambda z, y=1.080, dy=0: dict(BA((-.250, y, z), (.02, .06 + dy, 1), (0, -1, .05), d=(.35, -.30, .88), polo=(1.0, -.3, -.6)), manoD=palma('D', (.080, y - .060, z + .340), (-.80, .25, .45), (0, 1, 0), .55, 'R', polo=(1.0, -.6, -.3))); a = GB(cadera=(0, -.150, -.040), giro=(4, -16, 0), torso=(8, -8, 0), cabeza=(4, 18, -8), **L(.180), **{**MAGIA, 'parpadoI': .85}); g = GB(cadera=(0, -.190, .040), giro=(9, -4, 0), torso=(12, 0, 0), cabeza=(-6, 2, -4), pieD=PZ(.115, .310, 14), pieI=PZ(-.150, -.230, -46, talon=18), **L(.400), gola=.4, falda=.3, **{**MAGIA, 'boca': 20}); h = con(g, raiz=(0, 0, -.070), cadera=(0, -.170, -.050), torso=(2, -4, 0), giro=(3, -8, 0), **L(.270, 1.130, .12))
    def suma(p, t): k = tramo(t, .19, .56, .03, .08); mas(p, manoI=mm(0, .006*k*math.sin(TAU*t*26), 0), manoD=mm(0, .006*k*math.sin(TAU*t*26), 0), cabeza=(0, 0, .8*k*math.sin(TAU*t*20)))
    return claves([(0, G0b()), (.110, a), (.185, g), (.270, h), (.540, con(h, boca=14)), (.760, GB(cadera=(0, -.130, 0))), (T_RAY, G0b())], suma=suma)
def fx_rayo(t, W, pos): c = en_hoja(W, pos, 1.10); b = fijo('ra', t, .188, c); return junta(anillos(t, .180, b, 3, I3, .4, 3.6, .34, .07), escapan(t, .185, c, (0, .02, 1), 8, 1.7, .50, 0, .25, .025, .9, .05), nieve(t, .20, V(0, .05, .1), 8, .8, .45))
T_VAC = 1.25
def _vacio():
    """Se lleva un dedo al hocico: shhh. Y el mundo le hace caso: todo se calla, hasta la luz."""
    a = GB(cadera=(0, -.050, -.010), giro=(0, -10, 0), torso=(-3, -4, 0), cabeza=(-2, 12, 0), manoD=palma('D', (.420, 1.420, .480), (.10, .85, .50), (0, .4, -.9), .1, 'T', polo=(1.0, -.4, -.3)), **MAGIA); g = GB(cadera=(0, -.120, .030), giro=(6, -4, 0), torso=(10, 0, 0), cabeza=(4, 4, 6), manoD=palma('D', (.045, 1.330, .720), (-.15, .98, .10), (-.7, 0, -.7), .78, 'C', polo=(1.0, -.6, 0)), viento=1.6, **{**SUSURRA, 'boca': 3, 'parpadoD': .45, 'parpadoI': .45, 'pupila': 1.0, 'sonrie': (-.5, -.5)}); h = GB(cadera=(0, -.110, .010), torso=(6, 0, 0), cabeza=(0, 8, 0), manoD=palma('D', (.360, 1.180, .620), (.05, .30, .95), (-.95, .2, 0), .95, 'R', polo=(1.0, -.5, -.3)), **MAGIA)
    return claves([(0, G0b()), (.110, a), (.200, g), (.640, g), (.800, h), (.960, h), (T_VAC, G0b())])
def fx_vacio(t, W, pos): c = V(0, 1.0, .85); u = (t - .20)/.60; d = {f'Copito{i}': (c + (V(math.cos(g), .5*math.sin(2.3*g), math.sin(g)*.6))*1.1*(1 - suave(u)), rz(5*u) @ ry(g), 1.2*nace(u, .15, .10)) for i in range(10) for g in (TAU*i/10 + 3*u,)} if 0 < u < 1 else {}; k = tramo(t, .20, .62, .06, .16); return junta(d, {f'Anillo{i}': (c, I3 @ rz(i), (5.0 - 4.6*q)*min(1, q*6)*k) for i in range(3) for q in ((t*1.6 + i/3) % 1.0,)} if k > .02 else {})
T_ECL = 1.75
def _eclipse():
    """Levanta el báculo con las dos manos, tapa la luna con el frasco y la noche se cae encima. Flota un poco. Le gusta esta parte."""
    ar = lambda y, z: BA((-.090, y, z), (0, 1, .02), (0, 0, 1), u2=-.230, d=(.80, .20, .55), d2=(-.80, .20, .55), polo=(1.0, .1, -.3), polo2=(1.0, .1, -.3)); a = GB(cadera=(0, -.200, 0), giro=(9, 0, 0), torso=(12, 0, 0), cabeza=(10, 0, 0), **ar(.960, .500), **{**SUSURRA, 'parpadoD': .9, 'parpadoI': .9}); g = GB(raiz=(0, .120, 0), cadera=(0, .010, 0), giro=(-3, 0, 0), torso=(-10, 0, 0), cabeza=(-24, 0, 0), pieD=pie(.010, .120, .040, 0, 10, 50, 0, 1), pieI=pie(-.010, .080, -.080, 0, -10, 58, 0, 1), **ar(1.560, .360), gola=.4, falda=.7, viento=1.4, **{**AULLIDO, 'boca': 16, 'parpadoD': .1, 'parpadoI': .1, 'pupila': 1.0})
    def suma(p, t): k = tramo(t, .24, 1.30, .1, .2); p['raiz'][1] += .035*k*math.sin(TAU*t*1.3)
    return claves([(0, G0b()), (.150, a), (.200, a), (.340, g), (1.200, g), (1.440, GB(cadera=(0, -.190, 0), torso=(12, 0, 0), falda=.3, **ar(1.050, .480))), (T_ECL, G0b())], suma=suma)
def fx_eclipse(t, W, pos): c = en_frasco(W, pos); return junta(orbita(t, .25, 1.30, V(0, 1.25, 0), 8, .95, .55, .22, 0, 1.0), anillos(t, .34, c, 3, I3, .8, 7.0, .70, .20))

# ------------------------------------------------------------------------------ Maldiciones
T_PUL = 1.00
def _pulgas():
    """Se rasca detrás de la oreja, encuentra una, se la presenta al enemigo… y le presenta a toda la familia."""
    a = GB(cadera=(.020, -.090, -.020), giro=(2, 4, 6), torso=(6, 8, -8), cabeza=(8, -4, -20), manoD=palma('D', (.240, 1.650, .120), (-.75, .30, -.20), (-.4, -.6, -.5), .45, 'T', polo=(1.0, .2, -.2)), **{**SUSURRA, 'parpadoD': .85, 'parpadoI': .5, 'sonrie': (1, .4)}); g = GB(cadera=(.020, -.130, .060), giro=(6, 4, 0), torso=(8, 14, 0), cabeza=(-4, -12, 6), manoD=palma('D', (.420, 1.240, .680), (.10, .35, .93), (-.3, .9, -.3), .05, 'R', polo=(1.0, -.3, -.3)), **{**SUSURRA, 'boca': 14, 'sonrie': (1, .7)})
    return claves([(0, G0b()), (.060, a), (.125, a), (.195, g), (.420, g), (.700, GB(cabeza=(4, 14, 6), sonrie=(.9, .4))), (T_PUL, G0b())], suma=lambda p, t: mas(p, manoD=mm(0, .022*tramo(t, .02, .15, .03, .03)*math.sin(TAU*t*22), 0)))
def fx_pulgas(t, W, pos): b = fijo('pu', t, .198, palma_c(W, pos, 'D') + V(0, .06, .05)); k = 1 if .13 < t < .20 else 0; return junta({'PulgaG0': (palma_c(W, pos, 'D') + V(0, .02, .02), I3, 1.0)} if k else {}, pulgas(t, .195, b, (0, .15, 1.1), 6, 1.0, .60))
T_MIR = 1.10
def _mirada():
    """Los ojos, uno celeste y uno miel, muy abiertos y sin pestañear. Nadie le ha ganado nunca. Después le lloran."""
    a = GB(cadera=(0, -.110, -.040), giro=(0, 0, 0), torso=(2, 0, 0), cabeza=(14, 6, 0), **{**MAGIA, 'parpadoD': 1, 'parpadoI': 1}); g = GB(cadera=(0, -.170, .070), giro=(8, 0, 0), torso=(16, 0, 0), cabeza=(-12, 2, 0), asoma=(.050, .010), pieD=PZ(.105, .290, 14), pieI=PZ(-.140, -.200, -42, talon=22), manoD=palma('D', (.300, 1.500, .420), (-.35, .90, .10), (-.5, -.2, .8), .1, 'T', polo=(1.0, -.3, -.2)), gola=.5, **{**MAGIA, 'boca': 0, 'parpadoD': -.16, 'parpadoI': -.16, 'cejaD': .02, 'cejaI': .02, 'cenoD': 22, 'cenoI': 22}); d = GB(cadera=(0, -.110, 0), cabeza=(8, 10, 0), manoD=palma('D', (.150, 1.560, .420), (-.80, .50, -.05), (0, -.1, -1), .5, 'C', polo=(1.0, -.2, 0)), **{**SUSURRA, 'parpadoD': 1, 'parpadoI': 1})
    return claves([(0, G0b()), (.120, a), (.240, g), (.620, g), (.760, d), (.920, d), (T_MIR, G0b())], suma=lambda p, t: mas(p, cabeza=(0, 0, .7*tramo(t, .26, .62, .04, .04)*math.sin(TAU*t*18)), manoD=mm(.020*tramo(t, .76, .94, .04, .04)*math.sin(TAU*t*7), 0, 0)))
def fx_mirada(t, W, pos):
    d = {}; k = tramo(t, .22, .62, .05, .08)
    if k > .02: d['Destello0'] = (en_cab(W, pos, .118, .035, .36), rz(3*t), 1.3*k); d['Destello1'] = (en_cab(W, pos, -.118, .035, .36), rz(-3*t), 1.3*k)
    return junta(d, *(anillos(t, .245 + .08*i, en_cab(W, pos, .118 if i % 2 else -.118, .035, .40), 1, I3, .3, 2.6, .30, 0, i) for i in range(3)))
T_MAL = .98
def _mal_ojo():
    """Cierra un ojo y con el otro apunta. Del báculo se abre un ojo de aurora, de lado, que pestañea una vez."""
    a = GB(cadera=(-.010, -.110, -.040), giro=(2, -26, 0), torso=(4, -12, 0), cabeza=(6, 34, -8), **BA((-.480, 1.120, .200), (-.10, .98, .10), (-.3, 0, .95), d=(.30, 0, .92), polo=(1.0, -.3, -.5)), **{**MAGIA, 'parpadoI': .98}); g = GB(cadera=(.010, -.140, .060), giro=(6, -8, 0), torso=(9, 2, 0), cabeza=(-2, 8, -10), pieD=PZ(.105, .280, 14), **BA((-.260, 1.170, .600), (-.05, .80, .60), (0, -.6, .8), d=(.30, .05, .94), polo=(1.0, -.2, -.4)), manoD=palma('D', (.420, 1.100, .560), (.05, .50, .85), (-.4, .6, -.5), .75, 'R', polo=(1.0, -.5, -.3)), **{**MAGIA, 'parpadoI': .98, 'boca': 9, 'sonrie': (.6, 0)})
    return claves([(0, G0b()), (.110, a), (.190, g), (.500, g), (.720, GB(cadera=(0, -.125, 0))), (T_MAL, G0b())])
def fx_mal_ojo(t, W, pos): c = V(-.18, 1.72, .95); u = (t - .15)/.62; return junta({'OjoF': (c + V(0, .06*u, .25*u), I3, np.array([1.5, 1.5*max(.06, 1 - .95*campana(t, .42, .045)), 1.5])*nace(u, .16, .22))} if 0 < u < 1 else {}, anillos(t, .190, c, 2, I3, .8, 3.6, .40))
T_PLA = 1.25
def _plaga():
    """Abre el abrigo y sacude: de ahí salen todas las pulgas del invierno. A él le da un escalofrío de gusto."""
    a = GB(cadera=(0, -.150, -.020), giro=(5, 0, 0), torso=(10, 0, 0), cabeza=(12, 0, 0), manoD=palma('D', (.070, 1.080, .460), (-.55, -.10, .80), (0, 0, -1), .6, 'R', polo=(1.0, -.4, -.1)), **{**SUSURRA, 'parpadoD': .6, 'parpadoI': .6}); g = GB(cadera=(0, -.110, .060), giro=(2, 0, 0), torso=(-4, 10, 0), cabeza=(-6, -8, 0), pieD=PZ(.115, .270, 18), manoD=palma('D', (.720, 1.150, .330), (.70, .20, .68), (0, .1, 1), .4, 'R', polo=(1.0, -.1, -.5)), falda=.9, gola=.3, **{**SUSURRA, 'boca': 18, 'sonrie': (1, 1), 'parpadoD': .05, 'parpadoI': .05}); h = con(g, falda=.4, boca=6, feliz=1.0)
    return claves([(0, G0b()), (.120, a), (.200, g), (.400, g), (.560, h), (.900, h), (T_PLA, G0b())], suma=lambda p, t: mas(p, torso=(0, 5*tramo(t, .54, .92, .05, .08)*math.sin(TAU*t*9), 0), cabeza=(0, 0, 4*tramo(t, .54, .92, .05, .08)*math.sin(TAU*t*9 + 1))))
def fx_plaga(t, W, pos): return junta(pulgas(t, .195, V(.20, 1.0, .45), (0, .25, 1.2), 6, 1.1, .75, .9), humitos(t, .195, V(.1, .8, .5), 6, .9, .6, sube=.4))
T_ANC = 1.70
def _ancestral():
    """Clava el báculo y llama a los abuelos de los abuelos: los primeros lobos que tiraron de algo. Llegan. Son muchos y también son chismosos."""
    PL = dict(espL=(1, -.010, .893, .560, 0, 1, 0, 0, 0, 1)); a = GB(cadera=(0, -.050, -.020), torso=(-6, 0, 0), cabeza=(-6, 0, 0), **BA((-.060, 1.330, .470), (0, 1, .02), (0, 0, 1), u2=-.230, d=(.80, .10, .60), d2=(-.80, .10, .60), polo=(1.0, 0, -.3), polo2=(1.0, 0, -.3)), **MAGIA); g = GB(cadera=(0, -.260, .010), giro=(12, 0, 0), torso=(16, 0, 0), cabeza=(8, 0, 0), pieD=PZ(.120, .170, 22), pieI=PZ(-.130, -.140, -34, talon=14), **BA((-.010, .900, .560), (0, 1, 0), (0, 0, 1), u2=-.230, d=(.80, 0, .60), d2=(-.80, 0, .60), polo=(1.0, -.2, -.3), polo2=(1.0, -.2, -.3)), gola=.3, falda=.3, **{**MAGIA, 'parpadoD': .98, 'parpadoI': .98})
    h = GB(cadera=(0, -.040, -.040), giro=(-3, 0, 0), torso=(-10, 0, 0), cabeza=(-18, 0, 0), manoD=palma('D', (.700, 1.360, .180), (.75, .60, .20), (0, .1, 1), .0, 'T', polo=(1.0, -.1, -.4)), gola=.5, falda=.6, viento=1.6, **{**MAGIA, 'boca': 22, 'parpadoD': 0, 'parpadoI': 0}); h['manoI'][:] = palma('I', (-.700, 1.360, .180), (-.75, .60, .20), (0, .1, 1), .0, 'T', polo=(1.0, -.1, -.4)); h['espL'][:] = PL['espL']; r = con(h, falda=.2, gola=.1, boca=4, cabeza=(0, 0, 0), torso=(0, 0, 0)); r['manoI'][:] = palma('I', (-.360, 1.050, .500), (.60, -.10, .75), (.4, 0, .9), .2, 'R', polo=(1.0, -.3, -.4))
    return claves([(0, G0b()), (.140, a), (.200, a), (.300, g), (.420, g), (.520, h), (1.120, h), (1.360, r), (T_ANC, G0b())])
def fx_ancestral(t, W, pos):
    c = V(-.01, .05, .56); d = {}
    for i in range(2):
        u = (t - .48 - .14*i)/.90; g = math.pi*i + 5.2*u
        if 0 < u < 1: d[f'LoboF{i}'] = (V(math.cos(g)*.85, .55 + .95*u, math.sin(g)*.85), ry(-g) , 1.25*nace(u, .16, .30))
    return junta(d, anillos(t, .295, c, 3, PLANO, .8, 8.5, .60, .10), nieve(t, .295, c, 10, .9, .5), escapan(t, .500, V(0, .2, .2), (0, 1, 0), 8, 1.5, .90, 0, 1.0))

# ------------------------------------------------------------------------------ Espíritus
T_HUF = 1.05
def _hueso():
    """Lanza el hueso fantasma. ¡Ve! …Sus patas ya partieron detrás. Se frena, tose, disimula."""
    a = GB(cadera=(.020, -.100, -.080), giro=(-2, 28, 0), torso=(-8, 24, -4), cabeza=(4, -42, 3), pieD=pie(.100, .060, .160, 0, 14, -8), manoD=palma('D', (.520, 1.500, -.200), (-.10, .85, -.40), (-.2, .3, .9), .6, 'T', polo=(1.0, .5, -.3)), **{**MAGIA, 'sonrie': (.6, .6)}); g = GB(cadera=(.020, -.160, .090), giro=(10, 2, 0), torso=(13, -4, 2), cabeza=(-8, 2, 0), pieD=PZ(.110, .310, 8), pieI=PZ(-.140, -.200, -42, talon=34), manoD=palma('D', (.230, 1.270, .720), (-.05, .15, 1), (-.2, -.95, .1), .1, 'R', polo=(1.0, 0, -.2)), **{**MAGIA, 'boca': 18, 'sonrie': (1, 1)}); r = GB(raiz=(0, 0, .060), cadera=(0, -.110, .080), giro=(14, 0, 0), torso=(6, 0, 0), cabeza=(-14, 0, 0), pieD=PZ(.090, .160, 10), pieI=pie(-.080, .140, .100, 0, -8, -6), boca=16, lengua=(.5, .2), sonrie=(1, 1), cenoD=-6, cenoI=-6, parpadoD=0, parpadoI=0, cejaD=.12, cejaI=.12, cola=(6, 0, 0)); d = GB(cadera=(0, -.070, 0), giro=(0, -8, 0), torso=(-2, 0, 0), cabeza=(-6, 26, 4), **{**ORGULLO, 'parpadoD': .8, 'parpadoI': .8}, manoD=palma('D', (.120, 1.330, .620), (-.85, .40, .10), (0, .1, -1), .7, 'C', polo=(1.0, -.5, 0)))
    return claves([(0, G0b()), (.110, a), (.190, g), (.330, g), (.450, r), (.560, r), (.700, d), (.860, d), (T_HUF, G0b())], suma=lambda p, t: se_le_escapa(p, t, tramo(t, .34, .62, .05, .05), 5, 22))
def fx_hueso(t, W, pos): c = palma_c(W, pos, 'D') + V(0, .03, .04); k = min(1, max(0, t/.08)) if t < .192 else 0; b = fijo('hu', t, .194, c); return junta({'HuesoF': (c, ry(.6) @ rz(8*t), 1.0*k)} if k > .02 else {}, anillos(t, .190, b, 1, I3, .4, 2.8, .30), copitos(t, .190, b, 5, .5, .4, sube=.3))
T_SEL = 1.10
def _sello():
    """Salta y firma el suelo con la pata: aquí mando yo. Queda la huella."""
    a = GB(raiz=(0, .200, 0), cadera=(0, .010, 0), giro=(-3, 0, 0), torso=(-8, 0, 0), cabeza=(6, 0, 0), pieD=pie(.010, .240, .100, 0, 10, 20, 0, 1), pieI=pie(-.010, .200, -.060, 0, -10, 40, 0, 1), manoD=palma('D', (.300, 1.680, .260), (.0, .85, .45), (0, .45, -.85), .0, 'T', polo=(1.0, .2, -.2)), falda=.6, **MAGIA); g = GB(cadera=(0, -.390, .010), giro=(20, 0, 0), torso=(24, 0, 0), cabeza=(-14, 0, 0), pieD=PZ(.150, .160, 28), pieI=PZ(-.150, -.110, -36, talon=18), manoD=palma('D', (.180, .055, .620), (0, -.05, 1), (0, -1, 0), .0, 'R', polo=(1.0, .2, -.4)), **BA((-.600, .980, .120), (-.35, .90, -.25), (-.8, 0, .5), polo=(1.0, .1, -.6)), gola=.4, falda=.5, **{**MAGIA, 'boca': 12})
    return claves([(0, G0b()), (.110, a), (.200, g), (.480, con(g, cadera=(0, -.380, .010), falda=.1, gola=.2)), (.780, GB(cadera=(0, -.160, 0))), (T_SEL, G0b())])
def fx_sello(t, W, pos): c = V(.18, .05, .62); return junta(anillos(t, .195, c, 3, PLANO, .6, 7.0, .50, .08), nieve(t, .195, c, 10, .8, .50), hielo(t, .200, c, 8, .9, .50), escapan(t, .21, c, (0, 1, 0), 4, .7, .60, 0, 1.2, .02, .9))
T_GUD = 1.25
def _guardian():
    """Un silbido corto y baja a cuidarlo el primer lobo de la manada. Le da una vuelta, le lame la oreja y se queda."""
    a = GB(cadera=(0, -.050, -.010), torso=(-4, 0, 0), cabeza=(-8, 8, 0), manoD=palma('D', (.040, 1.420, .690), (-.65, .72, .1), (-.3, -.1, -.95), .5, 'C', polo=(1.0, -.6, 0)), **{**SUSURRA, 'boca': 3, 'sonrie': (-.6, -.6)}); g = GB(cadera=(0, -.090, 0), giro=(2, 0, 0), torso=(4, 0, 0), cabeza=(4, 0, 6), manoD=palma('D', (.090, 1.140, .480), (-.90, .20, .05), (0, 0, -1), .1, 'T', polo=(1.0, -.5, -.1)), gola=.2, **{**SUSURRA, 'feliz': 0, 'parpadoD': .95, 'parpadoI': .95, 'sonrie': (.9, .9)}); l = con(g, cabeza=(4, 6, -14), feliz=1.0, orejaI=(0, -20, 0), boca=8)
    return claves([(0, G0b()), (.110, a), (.190, a), (.340, g), (.700, g), (.820, l), (.980, l), (T_GUD, G0b())])
def fx_guardian(t, W, pos):
    u = (t - .18)/.95; d = {}
    if 0 < u < 1: g = 1.2 - 6.6*suave(u); d['LoboF0'] = (V(math.cos(g)*.72, .45 + .95*suave(u), math.sin(g)*.72), ry(-g + math.pi), 1.15*nace(u, .14, .24))
    return junta(d, anillos(t, .200, V(0, .06, 0), 2, PLANO, 1.0, 5.5, .55), copitos(t, .22, V(0, 1.0, 0), 8, 1.0, .8, sube=.4))
T_AUF = 1.55
def _aullido():
    """El aullido que se aguantó todo el invierno. Le sale con colores."""
    a = GB(cadera=(0, -.170, 0), giro=(8, 0, 0), torso=(14, 0, 0), cabeza=(16, 0, 0), manoD=palma('D', (.240, 1.020, .440), (-.45, .20, .80), (-.4, .6, -.5), .8, 'T', polo=(1.0, -.5, -.3)), **{**MAGIA, 'parpadoD': 1, 'parpadoI': 1, 'boca': 0}); g = GB(cadera=(0, .000, 0), giro=(-3, 0, 0), torso=(-16, 0, 0), cabeza=(-36, 0, 0), pieD=PZ(.090, .150, 20), manoD=palma('D', (.640, 1.220, -.040), (.60, -.20, -.50), (.2, .5, -.8), .0, 'T', polo=(.9, .1, -.7)), gola=.6, falda=.5, viento=1.2, **AULLIDO)
    return claves([(0, G0b()), (.120, a), (.190, g), (1.020, g), (1.240, GB(cadera=(0, -.110, 0), cabeza=(0, 10, 0), **{**MAGIA, 'boca': 3})), (T_AUF, G0b())], suma=lambda p, t: mas(p, boca=-7*tramo(t, .2, 1.02, .05, .1)*(.5 - .5*math.cos(TAU*(t - .2)/.41)), cabeza=(1.4*tramo(t, .2, 1.02, .05, .1)*math.sin(TAU*t*6), 0, 0)))
def fx_aullido(t, W, pos): c = en_cab(W, pos, 0, -.14, .50); b = fijo('af', t, .20, c); return junta(anillos(t, .190, V(0, .5, 0), 3, PLANO, 1.5, 9.5, .75, .22), escapan(t, .195, b, (0, 1, .4), 8, 1.4, .95, 0, .8, .07, 1.1), copitos(t, .20, b, 6, .9, .7))
T_MAN = 1.85
def _manada():
    """Abre la capa de par en par y silba. De entre las estrellas salen, uno por uno, los lobos de su manada. Los cuenta. Falta uno. No, están todos."""
    a = GB(cadera=(0, -.140, 0), giro=(5, 0, 0), torso=(10, 0, 0), cabeza=(6, 0, 0), manoD=palma('D', (.040, 1.420, .700), (-.65, .72, .1), (-.3, -.1, -.95), .5, 'C', polo=(1.0, -.6, 0)), **{**SUSURRA, 'boca': 3, 'sonrie': (-.6, -.6)}); g = GB(cadera=(0, -.020, .010), giro=(-2, 0, 0), torso=(-10, 0, 0), cabeza=(-12, 0, 0), pieD=PZ(.115, .200, 20), manoD=palma('D', (.720, 1.460, .060), (.85, .45, .10), (0, .1, 1), .0, 'T', polo=(1.0, 0, -.4)), **BA((-.640, 1.160, .200), (-.30, .94, .10), (-.8, 0, .5), polo=(1.0, 0, -.5)), gola=.5, falda=.7, viento=1.8, **{**MAGIA, 'boca': 18, 'parpadoD': 0, 'parpadoI': 0}); cu = lambda x, y: GB(cadera=(0, -.060, 0), torso=(0, 0, 0), cabeza=(2, x, 0), manoD=palma('D', (.300 + .004*x*-1, 1.180 + y, .620), (-.006*x, .10, 1), (-.9, .2, 0), .72, 'R', polo=(1.0, -.4, -.3)), **{**SUSURRA, 'parpadoD': .1, 'parpadoI': .1})
    return claves([(0, G0b()), (.110, a), (.170, a), (.260, g), (.860, g), (1.060, cu(26, 0)), (1.180, cu(10, .03)), (1.300, cu(-10, 0)), (1.420, cu(-26, .03)), (1.560, cu(0, 0)), (T_MAN, G0b())])
def fx_manada(t, W, pos):
    d = {}
    for i in range(2):
        u = (t - .24 - .16*i)/.75; s = 1 if i == 0 else -1
        if 0 < u < 1: d[f'LoboF{i}'] = (V(s*(.30 + .95*u), .75 + .30*math.sin(math.pi*u), -.40 + 1.8*u), ry(s*.35), 1.3*nace(u, .18, .25))
    return junta(d, anillos(t, .24, V(0, .06, 0), 3, PLANO, 1.0, 8.0, .65, .14), escapan(t, .26, V(0, 1.2, -.3), (0, .6, .5), 6, 1.4, .8, 0, 1.6), nieve(t, .26, V(0, .05, 0), 10, 1.1, .5))

# ------------------------------------------------------------------------------ cuando nadie lo mira
T_FRA = 4.60
def _frasco():
    """Cuenta los secretos del frasco. Falta uno. Lo busca. Lo tiene parado en la cabeza. Lo pilla con el gorro y lo guarda, retándolo con el dedo."""
    L = GUARDA_B(); a = QB(cadera=(-.030, -.060, 0), giro=(4, -16, 0), torso=(9, -16, 0), cabeza=(10, -26, 6), manoD=palma('D', (-.120, 1.180, .620), (-.45, .30, .85), (-.6, .3, .2), .72, 'R', polo=(1.0, -.4, -.1)), **SUSURRA); b = QB(cadera=(0, -.030, 0), torso=(-2, 0, 0), cabeza=(-2, 30, 0), manoD=palma('D', (.420, 1.120, .420), (.4, .4, .8), (0, 1, 0), .1, 'T'), **{**OYE, 'boca': 7, 'parpadoD': -.04, 'parpadoI': -.04}); c = con(b, cabeza=(-4, -34, 0), torso=(-2, -10, 0)); q = QB(cadera=(0, -.050, 0), torso=(2, 0, 0), cabeza=(6, 0, 0), mirada=(0, 12), manoD=palma('D', (.420, 1.120, .420), (.4, .4, .8), (0, 1, 0), .1, 'T'), **{**SUSURRA, 'boca': 0, 'parpadoD': 0, 'parpadoI': 0}); p_ = QB(cadera=(0, -.110, 0), torso=(5, 0, 0), cabeza=(10, 0, 0), manoD=palma('D', (.060, 1.950, .160), (-.60, .10, .60), (0, -1, 0), .35, 'T', polo=(1.0, .5, -.1)), parpadoD=1, parpadoI=1, dobla=(.6, .6)); r = QB(cadera=(0, -.040, 0), torso=(4, -6, 0), cabeza=(8, -6, 8), manoD=palma('D', (.240, 1.220, .600), (-.20, .95, .20), (-.8, 0, .5), .78, 'R', polo=(1.0, -.5, -.2)), **{**SUSURRA, 'cenoD': 10, 'cenoI': 10})
    def suma(p, t): k = tramo(t, .50, 1.20, .05, .05); mas(p, manoD=mm(.03*k*math.sin(TAU*t*3), .02*k*abs(math.sin(TAU*t*3)), 0), boca=3*k*abs(math.sin(TAU*t*3))); k = tramo(t, 3.36, 4.10, .06, .06); w = math.sin(TAU*t*3.4); mas(p, manoD=mm(.028*k*w, 0, .02*k*w), boca=4*k*abs(w))
    return claves([(0, I0()), (.40, a), (1.22, a), (1.48, b), (1.74, b), (2.00, c), (2.24, c), (2.46, q), (2.76, q), (2.92, p_), (3.10, p_), (3.34, r), (4.12, r), (T_FRA, I0())], suma=suma)
def GUARDA_B(): return {}
def fx_frasco(t, W, pos):
    d = {}; c = en_frasco(W, pos); k = tramo(t, .30, 1.30, .15, .15)
    if k > .02: d.update({f'Secreto{i + 1}': (c + V(.20*math.cos(g), .06*math.sin(3*g) + .20, .20*math.sin(g)), ry(-g), .60*k) for i in range(4) for g in (TAU*(t*.4 + i/4),)})
    if t < 1.30: e = fx_idle_b(0, W, pos)['Secreto0']; d['Secreto0'] = (e[0], e[1], e[2]*(1 - suave((t - .10)/.2)))
    k = tramo(t, 1.40, 3.02, .10, .05)
    if k > .02: d['Secreto5'] = (en_cab(W, pos, .02*math.sin(t*4), .40 + .03*abs(math.sin(TAU*t*1.4)), .02), ry(.5*math.sin(t*2)), 1.0*k)
    if 3.05 < t < 3.40: d['Secreto5'] = (palma_c(W, pos, 'D') + V(0, .08, 0), I3, .8)
    elif 3.40 <= t < 3.70: u = (t - 3.40)/.30; d['Secreto5'] = (mz(fijo('fr', t, 3.41, palma_c(W, pos, 'D') + V(0, .08, 0)), c, suave(u)) + Y1*.25*math.sin(math.pi*u), rz(5*u), .8*(1 - u) + .002)
    if t > 4.30: e = fx_idle_b(0, W, pos)['Secreto0']; d['Secreto0'] = (e[0], e[1], e[2]*suave((t - 4.30)/.22))
    return d
T_CUA = 4.40
def _cuaderno():
    """Anota un secreto en el cuaderno, muy contento. Va a cerrarlo con candado. La llave… ¿la llave? Se palpa por todos lados. La llave estaba en el cuaderno."""
    HO = dict(manoD=palma('D', (.140, 1.110, .520), (-.45, .40, .75), (-.2, .85, -.5), .15, 'R', polo=(1.0, -.6, -.3))); a = QB(cadera=(0, -.050, 0), giro=(3, 0, 0), torso=(8, 4, 0), cabeza=(20, 6, 6), **HO, **{**SUSURRA, 'lengua': (.2, 0), 'boca': 6, 'sonrie': (1, .8)}); b = con(a, cabeza=(2, 0, 0), torso=(-2, 0, 0), **{**OYE, 'boca': 6, 'parpadoD': -.04, 'parpadoI': -.04}); q = lambda c, d, n, g: QB(cadera=(0, -.030, 0), giro=(2, g*.3, 0), torso=(6, g*.5, 0), cabeza=(18, g*.6, 0), manoD=palma('D', c, d, n, .2, 'T', polo=(1.0, -.2, -.6)), **{**OYE, 'boca': 6, 'parpadoD': 0, 'parpadoI': 0}); c1, c2, c3 = q((.260, .860, .330), (-.3, -.8, .3), (-.4, 0, -.9), 10), q((.090, 1.200, .440), (-.9, .2, .1), (0, 0, -1), -6), q((.360, .850, -.120), (-.3, -.8, -.4), (-.7, 0, .6), 30); f = con(a, cabeza=(26, 0, -6), **{**OYE, 'boca': 0, 'parpadoD': .45, 'parpadoI': .45, 'dobla': (1, 1)})
    def suma(p, t): k = tramo(t, .50, 1.50, .06, .06); mas(p, manoD=mm(.012*k*math.sin(TAU*t*5), 0, .012*k*math.cos(TAU*t*5)), cabeza=(0, 2.5*k*math.sin(TAU*t*2.5), 0)); se_le_escapa(p, t, k*.5, 3, 16)
    return claves([(0, I0()), (.42, a), (1.52, a), (1.74, b), (2.02, b), (2.24, c1), (2.44, c1), (2.60, c2), (2.80, c2), (2.98, c3), (3.18, c3), (3.46, f), (3.96, f), (T_CUA, I0())], suma=suma)
def fx_cuaderno(t, W, pos):
    e = fx_idle_b(0, W, pos)['Secreto0']; k = max(1 - suave((t - .10)/.25), suave((t - 4.05)/.25)); d = {'Secreto0': (e[0], e[1], e[2]*k)} if k > .02 else {}
    for i in range(3):
        u = (t - .62 - .34*i)/.65
        if 0 < u < 1: d[f'Estrella{i}'] = (palma_c(W, pos, 'D') + V(-.10 + .10*i, .12 + .35*u, .05), rz(3*u), .55*nace(u, .2, .3))
    k = tramo(t, 3.44, 3.98, .06, .08); d.update({'Gota1': (en_cab(W, pos, .30, .16, .16), rz(.3), .8*k)} if k > .02 else {}); return d

def clips():
    BB, II = ('h', 'h'), ('b', 'b')
    return [('Idle_b_loop', T_IDLE, p_idle_b, fx_idle_b, 30, '-'), ('Guardia_b_loop', T_GUA, p_guardia_b, fx_guardia_b, 30, '-'), ('Caminar_b_loop', T_CAM, p_caminar_b, None, 30, '-'), ('Correr_b_loop', T_COR, p_correr_b, None, 30, '-'), ('Salto_b', T_SAL, p_salto_b(), None, 30, '-'), ('Aire_b_loop', T_AIR, p_aire_b, None, 30, '-'), ('Aterriza_b', T_ATE, p_aterriza_b(), fx_aterriza, 60, ('-', 'b')), ('Monta_b_loop', T_MON*2, p_monta_b, None, 30, '-'), ('Monta_corre_b_loop', .56, p_monta_corre_b, None, 30, '-'),
            ('Impacto_b', .44, impacto(GB, G0b), None, 60, BB), ('Impacto_fuerte_b', .80, impacto_fuerte(GB, G0b, **BA((-.560, 1.000, .200), (-.35, .85, .40), (-.8, 0, .5), polo=(1.0, -.2, -.6))), None, 60, BB), ('Ataque1_b', TG, _ataque1(), fx_ataque1, 60, BB), ('Ataque2_b', TG, _ataque2(), fx_ataque2, 60, BB), ('Ataque3_b', TG, _ataque3(), fx_ataque3, 60, BB), ('Canta_loop', T_CAN, p_canta_b, fx_canta_b, 30, '-'),
            ('Orbe', T_ORB, _orbe(), fx_orbe, 60, BB), ('Garras', T_GAR, _garras(), fx_garras, 60, BB), ('Rayo', T_RAY, _rayo(), fx_rayo, 60, BB), ('Vacio', T_VAC, _vacio(), fx_vacio, 60, BB), ('Eclipse', T_ECL, _eclipse(), fx_eclipse, 60, BB),
            ('Pulgas', T_PUL, _pulgas(), fx_pulgas, 60, BB), ('Mirada', T_MIR, _mirada(), fx_mirada, 60, BB), ('Mal_ojo', T_MAL, _mal_ojo(), fx_mal_ojo, 60, BB), ('Plaga', T_PLA, _plaga(), fx_plaga, 60, BB), ('Ancestral', T_ANC, _ancestral(), fx_ancestral, 60, BB),
            ('Hueso', T_HUF, _hueso(), fx_hueso, 60, BB), ('Sello', T_SEL, _sello(), fx_sello, 60, BB), ('Guardian', T_GUD, _guardian(), fx_guardian, 60, BB), ('Aullido', T_AUF, _aullido(), fx_aullido, 60, BB), ('Manada', T_MAN, _manada(), fx_manada, 60, BB),
            ('Cuenta_secretos', T_FRA, _frasco(), fx_frasco, 30, II), ('Cuaderno_g', T_CUA, _cuaderno(), fx_cuaderno, 30, II)]
