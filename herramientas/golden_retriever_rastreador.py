"""El Golden Retriever de Rastreador: el perro de caza que dispara y después va corriendo a buscar la bala. Escopeta, rifle (con el catalejo de mira) o dos pistolas.

Aquí va lo que cambia con esas armas: «_r» con la escopeta o el rifle, que se toman igual, y «_p» con las pistolas. Y sus habilidades, que son las del Beagle.
Los tiempos salen del juego (habilidades.json): los tiros entran a los 0,20 s; Ráfaga, cuatro desde los 0,15 cada 0,15; Aliento de dragón, a los 0,30; Lluvia de plomo, cinco
desde los 0,20 cada 0,20; Doble Eagle, seis cada 0,12; Danza de plomo, ocho cada 0,25 mientras gira. El Tiro a la cabeza se apunta antes (Apunta).
En los gestos usa la escopeta de bastón, tomada del cañón y parada en la culata; las pistolas esperan en su funda. Su compañero es un pato de madera: lo sacó del agua creyendo
que se ahogaba.
"""
from golden_retriever_clips import *
import golden_retriever_clips as C
import golden_retriever_pelea as PE
from golden_retriever_pelea import TG, OYE, TIERNO, hojas

APUNTA = dict(boca=0, lengua=(0, 0), sonrie=(.1, .1), cenoD=18, cenoI=18, cejaD=-.07, cejaI=-.07, parpadoD=.14, parpadoI=.62, grune=(0, 0))      # un ojo casi cerrado
NO_ES = dict(espL=SIN_BAS, pta=SIN_PTA, esco=0.0)
def tiro(Q, eje, up=(0, 1, 0), u2=.470, d2=(-.62, .60, .10), w='R', polo=(1.0, .1, -.7), polo2=(1.0, -.7, .1), **k):
    """La escopeta con la empuñadura en Q, el cañón hacia `eje` y la mira hacia `up`. La mano izquierda sostiene el cañón en u2 (None: queda libre)."""
    a = uni(np.array(eje, float)); up = np.array(up, float); up = uni(up - a*np.dot(up, a)); d = eje_giro(a, -math.radians(128.5)) @ up; return {**espada(Q, a, None, d=d, u2=u2, d2=d2, w=w, polo=polo, polo2=polo2), **NO_ES}
def pistola(l, c, hacia, up=(0, 1, 0), w='R', polo=(1.0, -.35, -.45)):
    """Una pistola en la mano l: el puño en c, el cañón hacia `hacia` y la mira hacia `up`."""
    e = E_['e']; u0, m0 = e.R.ejes_pistola(l); u = uni(np.array(hacia, float)); up = np.array(up, float); up = uni(up - u*np.dot(up, u)); R = M_(u, up) @ M_(u0, m0).T; a, d = R @ e.ma[l]['a'], R @ e.ma[l]['d']; RM = M_(a, cruz(d, a)) @ e.ma[l]['M'].T; return mano(np.array(c, float) - RM @ e.agarre[l], a, d, 1.0, w, polo)
def boca_de(W, pos, u=1.0): return pos['Escopeta'] + W['Escopeta'] @ E_['e'].ma['I']['a']*u
def boca_p(W, pos, l): u, up = E_['e'].R.ejes_pistola(l); return pos['Pistola' + l] + W['Pistola' + l] @ (u*.34 + up*.05)
def fogonazo(t, t0, c, hacia=(0, 0, 1), i=0, e=1.6): return brillo_(t, t0, c, i, e, hacia)
def brillo_(t, t0, c, i, e, hacia):
    u = (t - t0)/.13; return {f'Destello{i}': (c, lleva(Z_, uni(np.array(hacia, float))) @ rz(.8*i + u), e*(1 - (1 - min(1, u*3))**2)*(1 - max(0, (u - .3)/.7)**1.4))} if 0 < u < 1 else {}
def humito(t, t0, c, base=0, n=3, r=.40): return {k: v for k, v in humo(t, t0, c, n, r, .55, .35, .30, 23 + base, base, 'Polvo').items()}

# ------------------------------------------------------------------------------ con la escopeta o el rifle: los reposos
CRUZADA = dict(Q=(-.330, .850, .420), eje=(.83, .54, .14), up=(-.50, .75, .45))
def IR(**k): return con(P0(), **{**tiro(**CRUZADA, u2=.440, d2=(-.35, .85, .40), polo=(1.0, -.3, -.6), polo2=(1.0, -.6, -.2)), **k})
def p_idle_r(t):
    """Con el arma cruzada al pecho, jadea y mira a todos lados. De pronto huele algo: la nariz se le va sola."""
    q = p_idle(t); p = IR(); b = aire(t, T_IDLE/3, .45); s = seno(t, T_IDLE); k = tramo(t, 2.75, 4.35, .10, .16)
    for a in p:
        if a not in ('manoD', 'manoI', 'desliza', 'rueda', 'dosm', *NO_ES): p[a] = q[a]
    mas(p, manoD=mm(.003*s, .012*b, .004*b), manoI=mm(.003*s, .012*b, .004*b), olfatea=.9*k, vuela=t*2.0); return p
CADERA_ = dict(Q=(-.330, .960, .330), eje=(.12, .08, 1), up=(-.10, 1, -.05))
def GR(**k):
    """En guardia: las patas abiertas y el arma a la altura de la cadera, apuntando."""
    return con(GU(), **{**dict(cadera=(0, -.090, 0), giro=(5, -14, 0), torso=(6, -12, 0), cabeza=(0, 18, -3), pieD=pie(.050, 0, .220, 0, 10), pieI=pie(-.085, 0, -.200, 6, -36)), **tiro(**CADERA_), **k})
def p_guardia_r(t):
    T = T_GUA; a = TAU*t/T; b = .5 - .5*math.cos(a); w = math.sin(a); p = GR(); mas(p, cadera=(.010*w, -.020*b, .006*w), giro=(0, 1.4*w, 0), torso=(1.4*b, 0, .7*w), cabeza=(-1.2*b, -1.6*w, 1.0*w), respira=1.2*b, gola=.05*b, cola=(3*b, 13*w, 6*math.sin(a - .8)), parpadoD=.70*campana(t, 1.05, .08), parpadoI=.70*campana(t, 1.05, .08))
    for l in 'DI': mas(p, **{'mano' + l: mm(.006*w, .012*b, .006*w)})
    return p
def I0(): return p_idle_r(0.0)
def R0(): return p_guardia_r(0.0)
def _suma2(p, x, y, z):
    for l in 'DI': mas(p, **{'mano' + l: mm(x, y, z)})
def p_caminar_r(t): p, u, c, h, st = camina(t, **tiro((-.330, .860, .400), (.83, .54, .14), (-.50, .75, .45), u2=.440, d2=(-.35, .85, .40), polo=(1.0, -.3, -.6), polo2=(1.0, -.6, -.2))); _suma2(p, .012*st, .014*h, -.018*c); return p
def p_correr_r(t):
    p, u, c, h, st = corre(t, **tiro((-.360, .840, .300), (.80, .36, .48), (-.40, .90, .1), u2=.440, d2=(-.55, .75, .30), polo=(1.0, -.2, -.7), polo2=(1.0, -.6, -.2))); _suma2(p, .016*st, .026*h, -.030*c); return p
def AI_R(**k): return aire_(**{**tiro((-.520, 1.060, .330), (-.36, .84, .42), (.2, -.35, .9), u2=None, polo=(1.0, -.3, -.5)), 'manoD': palma('D', (.800, 1.420, .180), (.74, .62, .20), (.10, -.45, .88), .12, 'T', polo=(1.0, -.3, -.4)), **k})
def p_salto_r(): return salta(AI_R)
def p_aire_r(t): return flota(AI_R, t)
def p_aterriza_r():
    g = IR(cadera=(.008, -.250, -.040), giro=(19, 0, 0), torso=(17, 0, 0), cabeza=(-6, 0, 0), pieD=pie(.060, 0, .060, 0, 22), pieI=pie(-.060, 0, -.050, 0, -26), parpadoD=.55, parpadoI=.55, boca=10, lengua=(.6, .9), cola=(18, 0, 0), orejaD=(0, 14, 0), orejaI=(0, 14, 0), **tiro((-.330, .690, .480), (.83, .52, .18), (-.50, .75, .45), u2=.440, d2=(-.35, .85, .40), polo=(1.0, -.3, -.6), polo2=(1.0, -.6, -.2)))
    return claves([(0, AI_R()), (.080, g), (.140, g), (.30, IR(cadera=(.008, .020, 0), torso=(-5, 0, 0))), (T_ATE, I0())])
def MO_R(**k): return monta_(**{**tiro((-.350, .880, .400), (.80, .50, .34), (-.45, .85, .3), u2=None, polo=(1.0, -.4, -.5), w='T'), 'manoD': puño('D', (.170, .930, .520), (-.55, .60, .45), (-.35, -.25, .90), 'T', polo=(1.0, -.4, -.5)), **k})
def p_monta_r(t): return trota(MO_R, t)
def p_monta_corre_r(t): return galopa(MO_R, t)

# ------------------------------------------------------------------------------ tiros
def apunta(up=0.0, z=.0, **k):
    """El arma al hombro: la cara pegada a la culata y un ojo cerrado."""
    return GR(**{**dict(cadera=(0, -.100, .020), giro=(4, -30, 0), torso=(6, -12, 2), cabeza=(6, 36, 13), pieD=pie(.050, 0, .270, 0, 6), pieI=pie(-.085, 0, -.210, 8, -44)), **tiro((-.300, 1.170 + up, .400 + z), (.10, .02, 1), (-.12, 1, 0), u2=.470, polo=(1.0, .15, -.6), polo2=(1.0, -.7, .1)), **APUNTA, **k})
def patea(p, k, sube=1.0):
    """El culatazo del tiro: el arma se va para atrás y para arriba, y él con ella."""
    q = con(p, boca=9, parpadoD=.60, parpadoI=.80, orejaD=(0, -30*k, 0), orejaI=(0, -30*k, 0), gola=.25*k, sonrie=(-.2, -.2)); R = rx(-math.radians(11*k*sube))
    for l in 'DI': m_ = q['mano' + l]; m_[:3] = V(*m_[:3]) + V(0, .035*k*sube + (m_[2] - .35)*math.sin(math.radians(11*k*sube)), -.085*k); m_[3:6], m_[6:9] = R @ m_[3:6], R @ m_[6:9]
    mas(q, torso=(-9*k, 0, 0), cadera=(0, .010*k, -.050*k), cabeza=(-5*k, 0, 0)); return q
def _dispara(t0, T, k=1.0, pose=None, antes=.55, sigue=None):
    a = pose or apunta(); r = patea(a, k); return claves([(0, R0()), (t0*antes, a), (t0, a), (t0 + .045, r), (t0 + .20, con(a, cadera=a['cadera'] - V(0, 0, .010)))] + (sigue or [(T - .26, con(a, boca=6))]) + [(T, R0())])
def fx_tiro(t0, u=1.0, e=1.7): return lambda t, W, pos: junta(fogonazo(t, t0, boca_de(W, pos, u), W['Escopeta'] @ E_['e'].ma['I']['a'], 0, e), humito(t, t0 + .02, fijo('hu', t, t0 + .03, boca_de(W, pos, u + .05))))
def _ataque1(): return _dispara(.320, TG, .75, antes=.45)
def _ataque2(): return _dispara(.320, TG, .75, GR(cadera=(.010, -.110, .030), giro=(6, -10, 0), torso=(7, -8, 0)), antes=.45)
def _ataque3():
    """Amartilla con una mano, como si nada, y dispara."""
    a = apunta(); c = con(a, torso=(2, -10, 4), cabeza=(2, 30, 4), **tiro((-.330, 1.100, .330), (.16, .34, .93), (-.12, 1, 0), u2=.300, polo=(1.0, .15, -.6), polo2=(1.0, -.7, .1))); c2 = con(c, manoD=tiro((-.330, 1.100, .330), (.16, .34, .93), (-.12, 1, 0), u2=.500, polo2=(1.0, -.7, .1))['manoD']); return claves([(0, R0()), (.090, c), (.160, c2), (.260, a), (.320, a), (.365, patea(a, 1.0)), (.540, a), (TG, R0())])
T_ESC, T_RAF, T_DOB, T_PRF, T_ALI = .85, 1.20, 1.05, .95, 1.25
def _escopetazo(): return _dispara(.200, T_ESC, 1.0)
def _rafaga():
    a = GR(cadera=(0, -.130, .030), giro=(7, -12, 0), torso=(9, -8, 0), cabeza=(2, 14, -2), **APUNTA); L = [(0, R0()), (.090, a)]
    for i in range(4): t0 = .150*(i + 1); L += [(t0, a), (t0 + .040, patea(a, .62))]
    return claves(L + [(.760, a), (T_RAF, R0())])
def fx_rafaga(t, W, pos): return junta(*[fogonazo(t, .150*(i + 1), boca_de(W, pos), W['Escopeta'] @ E_['e'].ma['I']['a'], i % 3, 1.6) for i in range(4)], humito(t, .62, boca_de(W, pos, 1.05), n=4, r=.5))
def _doble():
    """Los dos cañones a la vez: lo manda para atrás un paso entero, y las orejas llegan después."""
    a = GR(cadera=(0, -.150, .050), giro=(8, -12, 0), torso=(11, -8, 0), cabeza=(2, 14, -2), pieD=pie(.055, 0, .280, 0, 10), **APUNTA); r = con(patea(a, 1.5), pieD=pie(.055, .040, .120, 0, 10), pieI=pie(-.085, 0, -.290, 0, -36), cadera=(0, -.130, -.090), boca=26, parpadoD=1, parpadoI=1, orejaD=(0, 16, 0), orejaI=(0, 16, 0)); s = con(r, orejaD=(0, -60, 0), orejaI=(0, -60, 0), parpadoD=-.05, parpadoI=-.05, cejaD=.12, cejaI=.12, cenoD=-6, cenoI=-6, pupila=.4, pieD=pie(.055, 0, .120, 0, 10)); return claves([(0, R0()), (.120, a), (.200, a), (.250, r), (.380, s), (.560, s), (.760, GR(boca=10, sonrie=(.7, .7))), (T_DOB, R0())])
def fx_doble(t, W, pos): return junta(fogonazo(t, .200, boca_de(W, pos), W['Escopeta'] @ E_['e'].ma['I']['a'], 0, 2.6), humito(t, .215, fijo('dob', t, .23, boca_de(W, pos, 1.05)), n=6, r=.7), polvo(t, .26, V(0, .05, .10), 2, .7, .4, base=6))
def _perforante(): return _dispara(.200, T_PRF, 1.25, apunta(cadera=(0, -.150, .040)))
def _aliento():
    """Aliento de dragón: apunta, se asusta de lo que hizo y le encanta."""
    a = GR(cadera=(0, -.170, .050), giro=(9, -14, 0), torso=(12, -8, 0), cabeza=(2, 16, -2), pieD=pie(.060, 0, .290, 0, 10), **APUNTA); f = con(patea(a, .7), parpadoD=-.08, parpadoI=-.08, cejaD=.14, cejaI=.14, cenoD=-6, cenoI=-6, boca=24, pupila=.45, sonrie=(.8, .8), viento=1.6)
    def suma(p, t): k = tramo(t, .32, .80, .03, .12); _suma2(p, .006*k*math.sin(TAU*t*19), .006*k*math.sin(TAU*t*23), 0); mas(p, orejaD=(20*k, -30*k, 0), orejaI=(20*k, -30*k, 0))
    return claves([(0, R0()), (.140, a), (.300, a), (.345, f), (.78, f), (T_ALI, R0())], suma=suma)
def fx_aliento(t, W, pos): return junta(fogonazo(t, .300, boca_de(W, pos), W['Escopeta'] @ E_['e'].ma['I']['a'], 0, 2.6), humito(t, .74, boca_de(W, pos, 1.05), n=5, r=.6))

# ------------------------------------------------------------------------------ rifle
T_APU = 1.60
def p_apunta(t):
    """Mientras carga el Tiro a la cabeza: no respira. Solo se le mueve la punta de la cola."""
    a = TAU*t/T_APU; p = apunta(); mas(p, torso=(.3*math.sin(a), 0, 0), cola=(4, 0, 14*math.sin(a)), orejaD=(0, 3*math.sin(a*2), 0)); return p
T_MIR, T_SUP, T_CUL, T_CAL, T_TIR = 1.30, .95, .85, 1.15, 1.30
def _mira():
    """Encuentra la presa con la nariz primero y con el catalejo después. Y la señala con una pata, como los de muestra."""
    o = GR(cadera=(0, -.080, .030), giro=(6, -14, 0), torso=(8, -10, 0), cabeza=(-8, 16, 0), boca=0, lengua=(0, 0), asoma=(.030, .010), olfatea=1.0, cejaD=.06, cejaI=.06); a = apunta(); m_ = con(a, cadera=(0, -.050, .040), pieD=pie(.050, .240, .260, 0, 6, 40, 0, 1), colaF=(0, 0, 0, .8))
    return claves([(0, R0()), (.090, o), (.170, a), (.360, a), (.560, m_), (.960, m_), (T_MIR, R0())])
def fx_mira(t, W, pos): u = (t - .19)/.55; return {'Destello0': (boca_de(W, pos, .30) + W['Escopeta'] @ V(0, 0, 0) + V(0, .14, .10), rz(1.4*u), 1.7*nace(u, .25, .5))} if 0 < u < 1 else {}
def _supresion(): return _dispara(.200, T_SUP, .9)
def _culatazo():
    """Da vuelta el arma y pega con la culata, de abajo hacia arriba."""
    a = GR(cadera=(-.020, -.150, -.050), giro=(4, -30, 0), torso=(8, -22, 0), cabeza=(2, 36, 0), **tiro((-.340, .880, .300), (.20, .96, -.20), (-.6, .2, .75), u2=.420, d2=(-.4, .2, .9), polo=(1.0, 0, -.7), polo2=(1.0, -.4, -.2)), **PE.FUERZA); g = GR(cadera=(.020, -.140, .110), giro=(8, 14, 0), torso=(8, 22, -3), cabeza=(0, -24, 0), pieD=pie(.055, 0, .380, 0, 10), pieI=pie(-.080, 0, -.200, 46, -30), **tiro((-.130, 1.060, .640), (.02, .42, -.91), (0, .9, .42), u2=.330, d2=(-.3, -.2, .9), polo=(1.0, -.1, -.5), polo2=(1.0, -.4, -.2)), **{**PE.FUERZA, 'grune': (1, 1)}, boca=22, gola=.3); return claves([(0, R0()), (.105, a), (.200, g), (.330, con(g, boca=8, cadera=(.020, -.130, .100))), (.600, GR(**tiro((-.320, .940, .350), (.30, .70, .60), (-.4, .8, 0)))), (T_CUL, R0())])
def _alto(): return _dispara(.200, T_CAL, 1.6, apunta(cadera=(0, -.170, .050), pieD=pie(.055, 0, .310, 0, 6), pieI=pie(-.090, 0, -.260, 8, -44)))
def _tiro_cabeza():
    """Ya apuntó. Aprieta, el retroceso le vuela las orejas, baja el arma y mira a lo lejos: ¿voy a buscarla?"""
    a = apunta(); r = patea(a, 1.5); m_ = GR(cadera=(0, -.020, .020), giro=(2, -10, 0), torso=(-2, -8, 0), cabeza=(-6, 16, 9), boca=0, lengua=(0, 0), cejaD=.13, cejaI=.05, cenoD=-4, cenoI=-4, parpadoD=-.03, parpadoI=-.03, pupila=.8, **tiro((-.330, .850, .430), (.86, .42, .30), (-.42, .82, .38), u2=.44, d2=(-.35, .85, .40), polo=(1.0, -.3, -.6), polo2=(1.0, -.6, -.2))); return claves([(0, a), (.030, a), (.075, r), (.260, a), (.480, m_), (.940, m_), (T_TIR, R0())])

# ------------------------------------------------------------------------------ pistolas
def pis_(D=None, I=None, **k):
    """Las dos pistolas en las manos. D, I: (puño, hacia dónde apunta[, hacia dónde la mira])."""
    D, I = D or ((.300, 1.060, .560), (-.06, .02, 1)), I or ((-.300, 1.060, .540), (.06, .02, 1)); return {**dict(manoD=pistola('D', *D), manoI=pistola('I', *I), pis=(0, 0), espL=SIN_BAS, pta=SIN_PTA, dosm=(0, -.115, 0, 0, 1), desliza=0, rueda=0), **k}
def GP(**k): return con(GU(), **{**dict(cadera=(0, -.090, 0), giro=(5, -6, 0), torso=(5, -4, 0), cabeza=(0, 8, -3), pieD=pie(.070, 0, .180, 0, 16), pieI=pie(-.080, 0, -.160, 0, -30)), **pis_(), **k})
def p_guardia_p(t):
    T = T_GUA; a = TAU*t/T; b = .5 - .5*math.cos(a); w = math.sin(a); p = GP(); mas(p, cadera=(.012*w, -.022*b, .006*w), giro=(0, 1.6*w, 0), torso=(1.4*b, 0, .8*w), cabeza=(-1.2*b, -1.6*w, 1.0*w), respira=1.2*b, gola=.05*b, cola=(3*b, 13*w, 6*math.sin(a - .8)), parpadoD=.70*campana(t, 1.05, .08), parpadoI=.70*campana(t, 1.05, .08), manoD=mm(.006*w, .012*b, .010*w), manoI=mm(.006*w, .012*(1 - b), -.010*w)); return p
def GP0(): return p_guardia_p(0.0)
def brinca(p, l, k=1.0):
    """El salto de la pistola al tirar."""
    q = con(p, boca=7); R = rx(-math.radians(26*k))
    for x in l: m_ = q['mano' + x]; m_[:3] += V(0, .055*k, -.075*k); m_[3:6], m_[6:9] = R @ m_[3:6], R @ m_[6:9]
    mas(q, torso=(-3*k, (3 if l == 'D' else -3 if l == 'I' else 0)*k, 0), orejaD=(0, -16*k, 0), orejaI=(0, -16*k, 0)); return q
ALTO_D, ALTO_I = ((.200, 1.240, .700), (-.10, .0, 1)), ((-.200, 1.240, .700), (.10, .0, 1))
def apunta_p(l='DI', **k): return GP(**{**dict(cadera=(0, -.100, .030), giro=(5, {'D': 14, 'I': -16}.get(l, 0), 0), torso=(5, {'D': 12, 'I': -14}.get(l, 0), 0), cabeza=(2, {'D': -20, 'I': 24}.get(l, 0), {'D': -6, 'I': 6}.get(l, 0)), **{**APUNTA, 'parpadoI': .20}), **pis_(ALTO_D if 'D' in l else ((.420, .940, .420), (-.10, .20, 1)), ALTO_I if 'I' in l else ((-.420, .940, .420), (.10, .20, 1))), **k})
def fx_pis(L): return lambda t, W, pos: junta(*[fogonazo(t, t0, boca_p(W, pos, x), W['Pistola' + x] @ E_['e'].R.ejes_pistola(x)[0], (i*2 + j) % 3, 1.25) for i, (t0, l) in enumerate(L) for j, x in enumerate(l)])
def _ataque_p(l): a = apunta_p(l); return claves([(0, GP0()), (.170, a), (.320, a), (.360, brinca(a, l)), (.500, a), (TG, GP0())])
def _ataque3_p():
    """Las hace girar en los dedos y dispara las dos."""
    a = apunta_p('DI'); g = GP(cadera=(0, -.060, 0), torso=(-3, 0, 0), cabeza=(-4, 8, 6), sonrie=(.9, .9), boca=8, **pis_(((.440, 1.260, .420), (-.05, .95, .2), (0, .2, -1)), ((-.440, 1.260, .420), (.05, .95, .2), (0, .2, -1)))); return claves([(0, GP0()), (.130, g), (.260, a), (.320, a), (.365, brinca(a, 'DI')), (.520, a), (TG, GP0())])
T_ROD, T_PLO, T_EAG, T_CEG, T_DAN = .90, 1.50, 1.15, 1.00, 2.45
def _rodilla(): a = apunta_p('I', cabeza=(10, 24, 4), **{'manoI': pistola('I', (-.200, 1.120, .720), (.10, -.26, .96))}); return claves([(0, GP0()), (.100, a), (.195, a), (.240, brinca(a, 'I', 1.2)), (.420, a), (T_ROD, GP0())])
def _plomo():
    """Las dos para arriba y para adelante, por turnos: que llueva."""
    a = GP(cadera=(0, -.110, 0), giro=(0, 0, 0), torso=(-5, 0, 0), cabeza=(-6, 0, 0), **pis_(((.300, 1.360, .600), (-.05, .50, .86)), ((-.300, 1.360, .600), (.05, .50, .86))), **{**APUNTA, 'parpadoI': .14}); L = [(0, GP0()), (.120, a)]
    for i in range(5): t0 = .200*(i + 1); L += [(t0, a), (t0 + .045, brinca(a, 'DI'[i % 2], 1.1))]
    return claves(L + [(1.16, a), (T_PLO, GP0())])
def _eagle():
    """Vacía los dos cargadores, una y una y una, con los dientes apretados. Después sopla el humo."""
    a = apunta_p('DI', cadera=(0, -.150, .050), giro=(9, 0, 0), torso=(9, 0, 0), grune=(.7, .7)); L = [(0, GP0())]
    L += [(.040, a)]
    for i in range(6): t0 = .060 + .120*i; L += [(t0, a), (t0 + .040, brinca(a, 'DI'[i % 2], .9))]
    s = GP(cadera=(0, -.040, 0), torso=(-3, 0, 0), cabeza=(4, -10, 6), feliz=1.0, sonrie=(1, 1), boca=4, **pis_(((.170, 1.360, .700), (-.05, .92, .30), (0, .3, -.95)), ((-.420, .960, .420), (.10, .10, 1)))); return claves(L + [(.780, a), (.900, s), (.990, s), (T_EAG, GP0())])
def _cegadora(): a = apunta_p('D', boca=4); return claves([(0, GP0()), (.100, a), (.195, a), (.240, brinca(a, 'D', 1.3)), (.420, con(a, parpadoD=.9, parpadoI=.9, cabeza=(4, -44, 4))), (.620, con(a, parpadoD=.9, parpadoI=.9, cabeza=(4, -44, 4))), (T_CEG, GP0())])
def _danza():
    """Gira con los brazos abiertos, disparando a los dos lados, y termina mareado y encantado."""
    X_a = lambda g, y=0.0, s=0: GP(raiz_g=(0, g, 0), cadera=(0, -.100 + y, 0), giro=(3, 0, 0), torso=(0, 0, 0), cabeza=(-2, 14, 0), falda=.5, voltea=.5, sonrie=(.8, .8), boca=12, lengua=(.4, .1), cejaD=0, cejaI=0, pieD=pie(.075, .055 if s else 0, .060, 0, 24), pieI=pie(-.075, 0 if s else .055, -.040, 0, -24), **pis_(((.780, 1.230, .180), (1, .02, .10)), ((-.780, 1.230, .180), (-1, .02, .10)))); L = [(0, GP0()), (.110, X_a(40))]
    for i in range(8): t0 = .125 + .250*i; g = 45 + 90*i; L += [(t0, X_a(g, 0, i % 2)), (t0 + .045, brinca(X_a(g + 14, 0, i % 2), 'DI', .8)), (t0 + .150, X_a(g + 58, .035, (i + 1) % 2))] if i < 7 else [(t0, X_a(g, 0, 1)), (t0 + .045, brinca(X_a(g + 10), 'DI', .8))]
    f = GP(raiz_g=(0, 720, 0), cadera=(.030, -.110, 0), torso=(0, 0, -6), cabeza=(0, 8, 14), parpadoD=.35, parpadoI=.10, lengua=(.8, .7), boca=16, sonrie=(1, 1), mirada=(8, -6)); e = GP0(); e['raiz_g'][1] = 720; return claves(L + [(2.10, f), (2.20, con(f, cadera=(-.030, -.110, 0), torso=(0, 0, 6), cabeza=(0, 8, -12))), (T_DAN, e)])

# ------------------------------------------------------------------------------ el pato
T_PAT = 5.00
def _pato():
    """Saca su pato de madera y lo hace nadar por el aire. Le aprieta la guata: cuac. Le contesta. Le da un beso en la cabeza y lo guarda."""
    LI = lambda **k: con(P0(), **k); B = (.350, .800, .330); PA = lambda x, y, z, ci=.55: palma('D', (x, y, z), (-.55, .20, .80), (-.35, .85, .1), ci, 'R', polo=(1.0, -.5, -.3)); s = LI(torso=(8, 6, 2), cabeza=(20, 20, 6), boca=5, lengua=(.3, .4), manoD=palma('D', B, (-.10, -.90, .25), (-.9, .1, .1), .7, 'R', polo=(1.0, -.1, -.6))); n = lambda x, y, r: LI(torso=(2, 10*x, 0), cabeza=(6, 40*x, r), sonrie=(1, 1), boca=10, lengua=(.3, .2), cejaD=.10, cejaI=.10, pupila=.9, manoD=PA(.10 + x, y, .640)); m_ = LI(torso=(3, 0, 0), cabeza=(6, 0, 6), sonrie=(.8, .8), boca=0, lengua=(0, 0), pupila=1.0, manoD=PA(.120, 1.120, .660)); q = con(m_, manoD=PA(.120, 1.110, .660, .85), cejaD=.13, cejaI=.13); h = con(m_, cabeza=(4, 0, -10), boca=20, cejaD=.08, cejaI=.08); be = LI(torso=(4, 0, 0), cabeza=(16, 4, 4), feliz=1.0, sonrie=(1, 1), rubor=1.0, boca=0, lengua=(0, 0), manoD=PA(.090, 1.230, .760))
    def suma(p, t): menea(p, t, .6*tramo(t, .3, 4.7, .3, .3), 2.8, 28, 2); k = tramo(t, .95, 2.05, .1, .1); mas(p, manoD=mm(0, .030*k*math.sin(TAU*t*2.2), 0)); h_ = tramo(t, 2.72, 3.14, .05, .06); mas(p, boca=7*h_*math.sin(TAU*t*5), cabeza=(2*h_*math.sin(TAU*t*5), 0, 0))
    return claves([(0, P0()), (.36, s), (.60, s), (.94, n(.34, 1.02, 8)), (1.40, n(-.14, 1.12, -8)), (1.88, n(.26, 1.06, 6)), (2.14, m_), (2.26, q), (2.36, m_), (2.46, q), (2.56, m_), (2.74, h), (3.12, h), (3.36, m_), (3.60, be), (3.96, be), (4.26, s), (4.46, s), (T_PAT, P0())], suma=suma)
def fx_pato(t, W, pos):
    d = {}; k = suave((t - .56)/.10)*(1 - suave((t - 4.42)/.08)); c = palma_c(W, pos, 'D')
    if k > .01: g = curva([(0, .3), (.9, 1.2), (1.35, -1.2), (1.85, 1.0), (2.14, 0), (5, 0)], t); d['PatoG'] = (c + V(0, .125, .04), ry(g) @ rz(.16*math.sin(TAU*t*2.2)), .98*k*(1 - .10*(campana(t, 2.26, .06) + campana(t, 2.46, .06)))); d['Pato'] = (pos['Pato'], W['Pato'], .002)
    for i, t0 in enumerate((2.24, 2.44)):
        u = (t - t0)/.60
        if 0 < u < 1: d[f'Nota{i}'] = (c + V(.20 + .20*u, .24 + .40*u, .10), rz(-.3*math.sin(6*u)), 1.2*nace(u, .18, .35))
    u = (t - 3.62)/.95; d.update({'Corazon0': (en_cab(W, pos, .12, .46, .24) + V(.05*math.sin(6*u), .45*u, 0), ry(.5*math.sin(4*u)), 1.1*nace(u, .15, .3))} if 0 < u < 1 else {}); return d

def clips():
    RR, PP, II = ('r', 'r'), ('p', 'p'), ('I', 'I'); A, B = 'DIDIDI', 'DIDID'
    return [('Idle_r_loop', T_IDLE, p_idle_r, None, 30, '-'), ('Guardia_r_loop', T_GUA, p_guardia_r, None, 30, '-'), ('Guardia_p_loop', T_GUA, p_guardia_p, None, 30, '-'), ('Caminar_r_loop', T_CAM, p_caminar_r, None, 30, '-'), ('Correr_r_loop', T_COR, p_correr_r, None, 30, '-'), ('Salto_r', T_SAL, p_salto_r(), None, 30, '-'), ('Aire_r_loop', T_AIR, p_aire_r, None, 30, '-'), ('Aterriza_r', T_ATE, p_aterriza_r(), fx_aterriza, 60, ('-', 'i')), ('Monta_r_loop', T_MON*2, p_monta_r, None, 30, '-'), ('Monta_corre_r_loop', .56, p_monta_corre_r, None, 30, '-'),
            ('Impacto_r', PE.T_IMP, PE.impacto(GR, R0), None, 60, RR), ('Impacto_fuerte_r', PE.T_IMF, PE.impacto_fuerte(GR, R0), None, 60, RR), ('Impacto_p', PE.T_IMP, PE.impacto(GP, GP0), None, 60, PP), ('Impacto_fuerte_p', PE.T_IMF, PE.impacto_fuerte(GP, GP0), None, 60, PP),
            ('Ataque1_r', TG, _ataque1(), fx_tiro(.320), 60, RR), ('Ataque2_r', TG, _ataque2(), fx_tiro(.320), 60, RR), ('Ataque3_r', TG, _ataque3(), fx_tiro(.320), 60, RR), ('Ataque1_p', TG, _ataque_p('D'), fx_pis([(.320, 'D')]), 60, PP), ('Ataque2_p', TG, _ataque_p('I'), fx_pis([(.320, 'I')]), 60, PP), ('Ataque3_p', TG, _ataque3_p(), fx_pis([(.320, 'DI')]), 60, PP),
            ('Escopetazo', T_ESC, _escopetazo(), fx_tiro(.200, e=2.2), 60, RR), ('Rafaga', T_RAF, _rafaga(), fx_rafaga, 60, RR), ('Doble', T_DOB, _doble(), fx_doble, 60, RR), ('Perforante', T_PRF, _perforante(), fx_tiro(.200, e=2.0), 60, RR), ('Aliento', T_ALI, _aliento(), fx_aliento, 60, RR),
            ('Apunta_loop', T_APU, p_apunta, None, 30, '-'), ('Mira', T_MIR, _mira(), fx_mira, 60, RR), ('Supresion', T_SUP, _supresion(), fx_tiro(.200, 1.22), 60, RR), ('Culatazo', T_CUL, _culatazo(), None, 60, RR), ('Alto_calibre', T_CAL, _alto(), fx_tiro(.200, 1.22, 2.4), 60, RR), ('Tiro_cabeza', T_TIR, _tiro_cabeza(), fx_tiro(.030, 1.22, 2.6), 60, ('-', 'r')),
            ('Rodilla', T_ROD, _rodilla(), fx_pis([(.195, 'I')]), 60, PP), ('Plomo', T_PLO, _plomo(), fx_pis([(.200*(i + 1), x) for i, x in enumerate(B)]), 60, PP), ('Eagle', T_EAG, _eagle(), fx_pis([(.060 + .120*i, x) for i, x in enumerate(A)]), 60, PP), ('Cegadora', T_CEG, _cegadora(), fx_pis([(.195, 'D')]), 60, PP), ('Danza', T_DAN, _danza(), fx_pis([(.125 + .250*i, 'DI') for i in range(8)]), 60, PP),
            ('Pato', T_PAT, _pato(), fx_pato, 30, II)]
