"""La Golden Retriever hembra de Rastreadora: impermeable, sombrero de lluvia y una regadera que dispara. Donde yerra, sale una flor. Escopeta de regadera, rifle de caña de
pescar flores o dos pistolas rociadoras.

Aquí va lo que cambia con esas armas: «_r» con la escopeta o el rifle, que se toman igual, y «_p» con las pistolas. Y sus habilidades, que son las del Rastreador.
Los tiempos salen del juego (habilidades.json): los tiros entran a los 0,20 s; Ráfaga, cuatro desde los 0,15 cada 0,15; Aliento, a los 0,30; Lluvia de plomo, cinco desde los
0,20 cada 0,20; Doble Eagle, seis cada 0,12; Danza de plomo, ocho cada 0,25 mientras gira. El Tiro a la cabeza se apunta antes (Apunta).

Cómo dispara: como quien riega. Lleva el arma al hombro igual que una caña de pescar, en guardia la toma baja, de manguera, y cada tiro la hace saltar en las patas. No es fría:
se ríe, se asusta del ruido, pide perdón a las plantas. Pero no yerra casi nunca, y si yerra florece.
"""
from golden_retriever_hembra_clips import *
import golden_retriever_hembra_clips as C
import golden_retriever_hembra_pelea as PE
from golden_retriever_hembra_pelea import TG, OYE, TIERNA, FUERZA, RISA_, hojas, petalos, gotas, florece, ondas, al_suelo, tierra, en_boca

APUNTA = dict(boca=0, punta=1, lengua=(0, 0), sonrie=(.35, .35), cenoD=14, cenoI=14, cejaD=-.05, cejaI=-.02, parpadoD=.12, parpadoI=.66, grune=(0, 0), interes=(.6, .6))      # un ojo casi cerrado y la puntita de la lengua afuera
NO_ES = dict(espL=SIN_BAS, pta=SIN_PTA, esco=0.0)
def tiro(Q, eje, up=(0, 1, 0), u2=.430, d2=(-.62, .60, .10), w='R', polo=(1.0, .1, -.7), polo2=(1.0, -.7, .1), **k):
    """El arma con la empuñadura en Q, el cañón hacia `eje` y la mira hacia `up`. La mano izquierda sostiene el cañón en u2 (None: queda libre)."""
    a = uni(np.array(eje, float)); up = np.array(up, float); up = uni(up - a*np.dot(up, a)); d = eje_giro(a, -math.radians(128.5)) @ up; r = {**espada(Q, a, None, d=d, u2=u2, d2=d2, w=w, polo=polo, polo2=polo2), **NO_ES}; r['rueda'] = 0; return r
def pistola(l, c, hacia, up=(0, 1, 0), w='R', polo=(1.0, -.35, -.45)):
    """Una pistola en la mano l: el puño en c, el cañón hacia `hacia` y la mira hacia `up`."""
    e = E_['e']; u0, m0 = e.R.ejes_pistola(l); u = uni(np.array(hacia, float)); up = np.array(up, float); up = uni(up - u*np.dot(up, u)); R = M_(u, up) @ M_(u0, m0).T; a, d = R @ e.ma[l]['a'], R @ e.ma[l]['d']; RM = M_(a, cruz(d, a)) @ e.ma[l]['M'].T; return mano(np.array(c, float) - RM @ e.agarre[l], a, d, 1.0, w, polo)
def boca_de(W, pos, u=1.0): return pos['Escopeta'] + W['Escopeta'] @ E_['e'].ma['I']['a']*u
def boca_p(W, pos, l): u, up = E_['e'].R.ejes_pistola(l); return pos['Pistola' + l] + W['Pistola' + l] @ (u*.36 + up*.05)
def _eje(W): return W['Escopeta'] @ E_['e'].ma['I']['a']
def brillo_(t, t0, c, i, e, hacia):
    u = (t - t0)/.13; return {f'Destello{i}': (c, lleva(Z_, uni(np.array(hacia, float))) @ rz(.8*i + u), e*(1 - (1 - min(1, u*3))**2)*(1 - max(0, (u - .3)/.7)**1.4))} if 0 < u < 1 else {}
def florazo(t, t0, c, hacia, n=5, base=0, k=1.0, sem=4, dura=.42):
    """Lo que sale del cañón además de la bala: pétalos y agua, en cono."""
    d = {}; h = uni(np.asarray(hacia, float)); S, N = marco(h, Y1); az = random.Random(sem + base)
    for i in range(n):
        u = (t - t0 - .012*i)/dura; g = TAU*(i/n) + az.uniform(-.4, .4); r = az.uniform(.12, .34)*k; L = az.uniform(.45, 1.15)*k; q = 1 - (1 - min(1, max(0, u)))**2; pt = np.asarray(c, float) + h*L*q + (S*math.cos(g) + N*math.sin(g))*r*q - Y1*.35*k*u*u if u > 0 else c
        if 0 < u < 1: d[f'PetF{(base + i) % 10}'] = (pt, ry(g + 4*u) @ rx(5*u + i), 1.45*nace(u, .08, .35)); d[f'Rocio{(base + i) % 10}'] = (pt + (S*math.sin(g) - N*math.cos(g))*.10*k + h*.12*k, lleva(Y1, -h), 1.6*nace(u, .06, .30))
    return d
def humito(t, t0, c, base=0, n=3, r=.36): return {k: v for k, v in humo(t, t0, c, n, r, .55, .35, .30, 23 + base, base, 'Polvo').items()}

# ------------------------------------------------------------------------------ con la escopeta o el rifle: los reposos
HOMBRO = dict(Q=(-.395, .905, .345), eje=(-.200, .700, -.685), up=(-.25, .60, .72))                                      # al hombro, como una caña de pescar
def IR(**k): return con(P0(), **{**tiro(**HOMBRO, u2=None, w='T', polo=(1.0, -.55, -.35)), 'manoD': CINTURA, **k})
def p_idle_r(t):
    """El arma al hombro y la mano en la cadera, como quien vuelve de la huerta. Le da golpecitos al hombro mientras espera."""
    q = p_idle(t); p = IR(); b = aire(t, T_IDLE/2, .45); s = S_(t, T_IDLE); g = sum(campana(t, x, .10) for x in (4.70, 4.95, 5.20))
    for a in p:
        if a not in ('manoI', 'desliza', 'rueda', 'dosm', *NO_ES): p[a] = q[a]
    mas(p, manoI=(.003*s, .010*b + .020*g, .003*b, 0, .03*g, .05*g, *[0]*11)); return p
MANGA = dict(Q=(-.300, .860, .270), eje=(.13, -.10, 1), up=(-.10, 1, .1))
def GR(**k):
    """En guardia: el arma baja, tomada como una manguera, las rodillas dobladas y el peso adelante, lista para saltar a cualquier lado."""
    return con(GU(), **{**dict(cadera=(.010, -.100, .010), giro=(6, -18, 0), torso=(8, -8, 0), cabeza=(-3, 14, -5), pieD=pie(.030, 0, .220, 0, 12), pieI=pie(-.095, 0, -.185, 14, -36)), **tiro(**MANGA), **suelta_(k)})
def p_guardia_r(t):
    """Rebota en las puntas de los pies, y la boca del arma dibuja un ocho: riega sin agua."""
    T = T_GUA; a = TAU*t/T; w, c = math.sin(a), math.cos(a); b = .5 - .5*math.cos(2*a); p = GR(**tiro(tuple(V(*MANGA['Q']) + V(.008*w, .012*b, .004*w)), (.13 + .055*w, -.10 + .035*math.sin(2*a), 1), (-.10, 1, .1))); mas(p, cadera=(.014*w, -.018*b, .006*w), giro=(0, 1.6*w, .8*w), torso=(1.2*b, .6*w, 0), cabeza=(-1.0*b, -1.8*w, 1.2*w), respira=1.2*b, gola=.05*b, pieI=(0, 0, 0, 5*b, 0, 0, 0, 0), parpadoD=.75*campana(t, 1.10, .08), parpadoI=.75*campana(t, 1.10, .08), ala=(.5 + .2*w, .1)); mece(p, t, T, .8); p['abeja'][1:4] += (.03*c, .035*math.sin(2*a), .03*w); return p
def I0(): return p_idle_r(0.0)
def R0(): return p_guardia_r(0.0)
def _suma2(p, x, y, z):
    for l in 'DI': mas(p, **{'mano' + l: mm(x, y, z)})
def p_caminar_r(t):
    """Camina con el arma al hombro y el otro brazo suelto."""
    p, u, c, h, st = camina(t, **tiro((-.440, .915, .340), (-.215, .690, -.690), (-.25, .60, .72), u2=None, w='T', polo=(1.0, -.55, -.35))); mas(p, manoI=(.008*st, .012*h, -.012*c, 0, .02*c, 0, *[0]*11)); p['manoD'][:] = _brazo(.5 - .40*c); return p
from golden_retriever_hembra_clips import _brazo, _bracea
def p_correr_r(t):
    """Corre con el arma cruzada abajo, con las dos manos, y el sombrero que se le quiere volar."""
    p, u, c, h, st = corre(t, **tiro((-.360, .800, .270), (.76, .28, .58), (-.30, .95, -.1), u2=.400, d2=(-.55, .75, .30), polo=(1.0, -.2, -.7), polo2=(1.0, -.6, -.2))); _suma2(p, .018*st, .028*h, -.030*c); return p
def AI_R(**k): return aire_(**{**tiro((-.500, 1.080, .280), (-.34, .84, .42), (.2, -.35, .9), u2=None, polo=(1.0, -.3, -.5)), 'manoD': palma('D', (.420, 1.560, .260), (-.45, .85, .10), (0, -.75, -.4), .35, 'T', polo=(1.0, -.2, -.1)), **k})      # la otra mano, en el sombrero
def p_salto_r(): return salta(AI_R)
def p_aire_r(t): return flota(AI_R, t)
def p_aterriza_r():
    g = IR(**{**HONDO, **tiro((-.395, .720, .400), (-.150, .700, -.700), (-.25, .60, .72), u2=None, w='T', polo=(1.0, -.4, -.4)), 'manoD': palma('D', (.360, .640, .240), (.10, -.80, .55), (-.60, -.30, .70), .2, 'T', polo=(1.0, 0, -.5))}); m1 = con(AI_R(), cadera=(0, -.03, 0), giro=(9, 0, 0), falda=.6); return cae_(AI_R, g, m1, lambda **k: IR(**k) if k else I0())
def MO_R(**k): return monta_(**{**tiro((-.430, .860, .380), (-.180, .740, -.650), (-.25, .60, .72), u2=None, polo=(1.0, -.5, -.4), w='T'), 'manoD': puño('D', (.140, .860, .470), (-.55, .60, .45), (-.35, -.25, .90), 'T', polo=(1.0, -.4, -.5)), **k})
def p_monta_r(t): return trota(MO_R, t)
def p_monta_corre_r(t): return galopa(MO_R, t)

# ------------------------------------------------------------------------------ tiros
def apunta(up=0.0, z=.0, **k):
    """El arma al hombro: el cachete aplastado contra la culata, un ojo cerrado y la lengua afuera."""
    return GR(**{**dict(cadera=(.010, -.100, .020), giro=(4, -34, 0), torso=(6, -12, 2), cabeza=(5, 40, 15), pieD=pie(.030, 0, .260, 0, 6), pieI=pie(-.095, 0, -.200, 10, -46)), **tiro((-.270, 1.085 + up, .380 + z), (.10, .02, 1), (-.12, 1, 0), u2=.430, polo=(1.0, .15, -.6), polo2=(1.0, -.7, .1)), **APUNTA, **suelta_(k)})
def patea(p, k, sube=1.0, salta_=1.0):
    """El culatazo: a ella la levanta del suelo. Salta con las dos patas para atrás, se le paran las orejas y abre los ojos."""
    q = con(p, boca=9, parpadoD=.05, parpadoI=.30, sonrie=(.5, .5), punta=0, orejaD=(0, -34*k, 0), orejaI=(0, -34*k, 0), gola=.25*k, cejaD=.06, cejaI=.06, falda=.12*k); R = rx(-math.radians(12*k*sube))
    for l in 'DI': m_ = q['mano' + l]; m_[:3] = V(*m_[:3]) + V(0, .035*k*sube + (m_[2] - .35)*math.sin(math.radians(12*k*sube)), -.075*k); m_[3:6], m_[6:9] = R @ m_[3:6], R @ m_[6:9]
    mas(q, raiz=(0, .045*k*salta_, 0), torso=(-9*k, 0, 0), cadera=(0, .015*k, -.050*k), cabeza=(-5*k, 0, 0)); return q
def _dispara(t0, T, k=1.0, pose=None, antes=.55, sigue=None):
    a = pose or apunta(); r = patea(a, k); c = con(a, cadera=a['cadera'] - V(0, .035*k, .025*k), torso=a['torso'] + V(3*k, 0, 0)); return claves([(0, R0()), (t0*antes, a), (t0, a), (t0 + .045, r), (t0 + .125, c), (t0 + .24, a)] + (sigue or [(T - .22, con(a, boca=6))]) + [(T, R0())])
def fx_tiro(t0, u=.96, e=1.6, k=1.0, n=5): return lambda t, W, pos: junta(brillo_(t, t0, boca_de(W, pos, u), 0, e, _eje(W)), humito(t, t0 + .02, fijo('hu', t, t0 + .03, boca_de(W, pos, u + .05))), florazo(t, t0 + .005, fijo('fl', t, t0 + .02, boca_de(W, pos, u)), fijo('fe', t, t0 + .02, _eje(W)), n, 0, k))
def _ataque1():
    """El chorro: desde la cadera, sin apuntar, como quien le tira agua al vecino."""
    a = GR(cadera=(.030, -.120, .040), giro=(6, -16, 3), torso=(4, -10, -4), cabeza=(-2, 18, 8), **{**APUNTA, 'parpadoI': .30, 'sonrie': (.9, .9)}, **tiro((-.330, .900, .330), (.10, .04, 1), (-.10, 1, 0))); return _dispara(.320, TG, .70, a, antes=.45)
def _ataque2(): return _dispara(.320, TG, .75, antes=.45)
def _ataque3():
    """Da una vuelta con el arma en el dedo del gatillo, como vaquera, y dispara casi sin mirar."""
    a = apunta(cadera=(.030, -.090, .030), cabeza=(-2, 34, 10), **{**APUNTA, 'sonrie': (1, 1)}) if False else con(apunta(), cadera=(.030, -.090, .030), sonrie=(1, 1)); T_ = lambda ax, up: tiro((-.440, 1.020, .400), ax, up, u2=None, w='T', polo=(1.0, -.2, -.5)); LI = palma('D', (.520, 1.150, .340), (.55, .75, .30), (0, -.4, .9), .10, 'T', polo=(1.0, -.4, -.4)); c = GR(cadera=(.050, -.060, .010), giro=(2, -14, 4), torso=(-2, -6, -5), cabeza=(-2, 14, 8), **{**RISA_, 'boca': 10}, **{**T_((-.05, .10, 1), (0, 1, 0)), 'manoD': LI}); gi = [con(c, **{**T_(ax, up), 'manoD': LI}) for ax, up in (((-.05, .95, .10), (0, -.1, -1)), ((-.05, .05, -1), (0, -1, 0)), ((-.05, -.95, .10), (0, .1, 1)))]
    return claves([(0, R0()), (.050, c), (.090, gi[2]), (.130, gi[1]), (.170, gi[0]), (.215, con(c, **{**T_((.02, .15, 1), (0, 1, 0)), 'manoD': LI})), (.285, a), (.320, a), (.365, patea(a, 1.0)), (.440, con(a, cadera=a['cadera'] - V(0, .03, .02))), (.560, a), (TG, R0())])
T_ESC, T_RAF, T_DOB, T_PRF, T_ALI = .85, 1.20, 1.05, .95, 1.25
def _escopetazo(): return _dispara(.200, T_ESC, 1.0)
def _rafaga():
    """Riega de lado a lado: cuatro tiros en abanico, y las caderas bailando para el otro lado."""
    X_ = lambda i: GR(cadera=(.045*(1 if i % 2 else -1), -.130, .030), giro=(7, -26 + 11*i, 4*(1 if i % 2 else -1)), torso=(8, -14 + 8*i, -5*(1 if i % 2 else -1)), cabeza=(-2, 30 - 14*i, 0), **{**APUNTA, 'parpadoI': .15, 'sonrie': (.8, .8)}, **tiro((-.300, .900, .330), (-.16 + .17*i, .03, 1), (-.10, 1, 0))); L = [(0, R0()), (.090, X_(0))]
    for i in range(4): t0 = .150*(i + 1); a = X_(i); L += [(t0, a), (t0 + .040, patea(a, .55, salta_=.5))]
    s = GR(cadera=(.040, -.070, .010), torso=(-3, 0, -5), cabeza=(-4, 4, 9), **{**RISA_, 'boca': 15}, **tiro((-.360, .980, .360), (.06, .55, .83), (-.10, .83, -.55))); return claves(L + [(.745, X_(3)), (.900, s), (1.020, s), (T_RAF, R0())])
def fx_rafaga(t, W, pos): return junta(*[brillo_(t, .150*(i + 1), boca_de(W, pos, .96), i % 3, 1.5, _eje(W)) for i in range(4)], *[florazo(t, .155 + .150*i, fijo(f'rf{i}', t, .150*(i + 1) + .02, boca_de(W, pos, .96)), fijo(f're{i}', t, .150*(i + 1) + .02, _eje(W)), 3, 3*i, .9, i) for i in range(4)], humito(t, .62, boca_de(W, pos, 1.0), n=4, r=.45))
def _doble():
    """Los dos caños a la vez: sale volando para atrás, se sienta de un porrazo y se ríe sola."""
    a = GR(cadera=(.010, -.150, .050), giro=(8, -14, 0), torso=(11, -8, 0), cabeza=(-2, 14, -2), pieD=pie(.030, 0, .280, 0, 10), **APUNTA, **tiro((-.310, .930, .330), (.10, .04, 1), (-.10, 1, 0))); r = con(patea(a, 1.4), raiz=(0, .180, -.100), giro=(-22, -10, 0), pieD=pie(-.030, .060, .240, 0, 10, -30, 0, 1), pieI=pie(.020, .020, .260, 0, -8, -26, 0, 1), boca=26, parpadoD=-.08, parpadoI=-.08, pupila=.36, sonrie=(0, 0), orejaD=(0, 18, 0), orejaI=(0, 18, 0), falda=.6)
    s = GR(cadera=(.010, -.545, -.120), giro=(-9, -8, 0), torso=(8, 0, 0), cabeza=(-4, 8, 8), pieD=pie(.100, .045, .340, 0, 24, -58), pieI=pie(-.120, .045, .340, 0, -26, -58), orejaD=(0, -64, 0), orejaI=(0, -64, 0), parpadoD=1, parpadoI=1, sonrie=(-.2, -.2), boca=8, falda=.4, **tiro((-.340, .560, .200), (.20, .52, .83), (-.10, .83, -.55))); j = con(s, orejaD=(0, 0, 0), orejaI=(0, 0, 0), feliz=1.0, boca=20, sonrie=(1, 1), punta=0, rubor=.6, torso=(-2, 0, 0), cabeza=(-10, 8, -8)); l = GR(cadera=(.010, -.260, .040), giro=(18, -10, 0), torso=(14, 0, 0), cabeza=(-8, 10, 0), sonrie=(1, 1), boca=8, **tiro((-.320, .720, .300), (.16, .20, .96), (-.10, 1, .1)))
    def suma(p, t): k = tramo(t, .50, .78, .04, .06); w = math.sin(TAU*t*8); mas(p, torso=(2.2*k*w, 0, 0), cabeza=(1.6*k*w, 0, 0), boca=3*k*w)
    return claves([(0, R0()), (.120, a), (.200, a), (.250, r), (.360, s), (.460, s), (.540, j), (.760, j), (.910, l), (T_DOB, R0())], suma=suma)
def fx_doble(t, W, pos): b = fijo('dob', t, .22, boca_de(W, pos, .96)); return junta(brillo_(t, .200, boca_de(W, pos, .96), 0, 2.5, _eje(W)), florazo(t, .205, b, fijo('doe', t, .22, _eje(W)), 10, 0, 1.35, 2, .55), humito(t, .215, b, n=5, r=.6), polvo(t, .355, V(0, .05, -.10), 3, .8, .45, base=5, abre=.5))
def _perforante():
    """Respira, apunta bajito y dispara parada en una pata: la otra se le va para atrás del puro culatazo."""
    a = apunta(cadera=(.010, -.150, .040)); r = con(patea(a, 1.2), pieI=pie(-.060, .200, -.360, 0, -30, 60, 0, .8)); return claves([(0, R0()), (.110, a), (.200, a), (.245, r), (.340, con(r, orejaD=(0, 8, 0), orejaI=(0, 8, 0))), (.500, a), (.720, con(a, boca=6)), (T_PRF, R0())])
def _aliento():
    """El aliento de primavera: cierra los ojos, da vuelta la cara y dispara un jardín entero. Después mira lo que hizo."""
    a = GR(cadera=(.010, -.180, .050), giro=(9, -16, 0), torso=(12, -8, 0), cabeza=(-2, 18, -2), pieD=pie(.040, 0, .290, 0, 10), **APUNTA, **tiro((-.310, .900, .340), (.10, .05, 1), (-.10, 1, 0))); f = con(patea(a, .7, salta_=.3), parpadoD=1, parpadoI=1, cabeza=(2, -34, 12), cenoD=-12, cenoI=-12, boca=6, sonrie=(-.3, -.3), viento=1.6); m_ = con(a, cadera=(.010, -.120, .010), torso=(4, -6, 0), cabeza=(-6, 16, 6), parpadoD=-.08, parpadoI=-.08, cejaD=.13, cejaI=.13, cenoD=-6, cenoI=-6, boca=18, pupila=.8, sonrie=(1, 1), interes=(1, 1), punta=0)
    def suma(p, t): k = tramo(t, .32, .74, .03, .10); _suma2(p, .006*k*math.sin(TAU*t*19), .006*k*math.sin(TAU*t*23), 0); mas(p, orejaD=(20*k, -30*k, 0), orejaI=(20*k, -30*k, 0))
    return claves([(0, R0()), (.140, a), (.300, a), (.345, f), (.70, f), (.84, m_), (1.02, m_), (T_ALI, R0())], suma=suma)
def fx_aliento(t, W, pos): return junta(brillo_(t, .300, boca_de(W, pos, .96), 0, 2.4, _eje(W)), *[florazo(t, .305 + .09*i, boca_de(W, pos, .98), _eje(W), 3, 3*i, 1.5, i, .46) for i in range(4)], humito(t, .74, boca_de(W, pos, 1.0), n=4, r=.5))

# ------------------------------------------------------------------------------ rifle
T_APU = 1.60
def p_apunta(t):
    """Mientras carga el Tiro a la cabeza: no respira. El abejorro se le para en el cañón, y ella ni lo mira."""
    a = TAU*t/T_APU; p = apunta(); mas(p, torso=(.3*math.sin(a), 0, 0), cola=(4, 0, 12*math.sin(a)), orejaD=(0, 3*math.sin(a*2), 0)); vuela(p, 1, (-.115 + .004*math.sin(a), 1.245 + .004*math.cos(2*a), 1.020), 180, .15 + .15*math.sin(a)); return p
T_MIR, T_SUP, T_CUL, T_CAL, T_TIR = 1.30, .95, .85, 1.15, 1.30
def _mira():
    """Manda al abejorro a ver, se hace un catalejo con la mano, y cuando lo encuentra lo señala con el dedo: ¡ahí!"""
    H_ = tiro((-.420, .880, .360), (-.200, .700, -.685), (-.25, .60, .72), u2=None, w='T', polo=(1.0, -.55, -.35)); v = GR(cadera=(.030, -.050, .030), giro=(4, -10, 4), torso=(6, -4, -4), cabeza=(-6, 6, 6), pieI=pie(-.060, 0, -.150, 30, -30), **{**H_, 'manoD': palma('D', (.165, 1.470, .640), (-.25, .95, -.05), (-.95, -.25, -.10), .74, 'C', polo=(1.0, -.5, -.1))}, interes=(1, 1), boca=0, punta=1, cejaD=.08, cejaI=.0, parpadoD=.0, parpadoI=1.0, cenoD=4, cenoI=8, sonrie=(.3, .3)); s = GR(cadera=(.010, -.130, .090), giro=(8, -26, 0), torso=(10, -18, 2), cabeza=(-4, 34, -4), pieD=pie(.030, 0, .310, 0, 8), pieI=pie(-.095, 0, -.190, 34, -40), **{**H_, 'manoD': palma('D', (.300, 1.180, .820), (-.05, .04, 1), (-.6, -.8, 0), .62, 'R', polo=(1.0, -.4, -.3))}, **{**FUERZA, 'grune': (0, 0)}, boca=18)
    def suma(p, t): k = tramo(t, .14, 1.10, .10, .14); x, g = ruta([(.10, (.44, 1.95, .20)), (.24, (.30, 1.80, 1.10)), (.40, (-.35, 1.65, 1.60)), (.56, (.30, 1.50, 1.70)), (.80, (.10, 1.40, 1.60)), (1.00, (.40, 1.80, .70)), (1.14, (.44, 1.95, .20))], t); vuela(p, 1, mz(V(*VUELO_G), x, k), g*k)
    return claves([(0, R0()), (.060, con(v, **{**tiro((-.480, .930, .420), (-.52, .48, .70), (-.3, .8, 0), u2=None, w='T', polo=(1.0, -.5, -.4)), 'manoD': palma('D', (.250, 1.180, .600), (-.20, .80, .50), (-.9, -.2, .1), .74, 'R', polo=(1.0, -.5, -.1))})), (.120, v), (.170, v), (.500, con(v, cabeza=(-6, -12, 6))), (.640, s), (1.000, s), (T_MIR, R0())], suma=suma)
def fx_mira(t, W, pos): c = palma_c(W, pos, 'D') + V(0, .04, .16); u = (t - .66)/.34; return junta({'Destello0': (c, rz(1.4*u), 1.4*nace(u, .25, .5))} if 0 < u < 1 else {}, ondas(t, .180, V(0, 1.55, .55), 1, I3, .3, 3.6, .45))
def _supresion():
    """Vacía el cargador al aire bajo, a saltitos: que nadie levante la cabeza."""
    a = apunta(); L = [(0, R0()), (.110, a), (.200, a), (.240, patea(a, .8)), (.310, a), (.345, patea(a, .6)), (.415, a), (.450, patea(a, .6)), (.560, a)]; return claves(L + [(.740, con(a, boca=6)), (T_SUP, R0())])
def fx_supresion(t, W, pos): return junta(*[brillo_(t, t0, boca_de(W, pos, 1.22), i, 1.8 - .3*(i > 0), _eje(W)) for i, t0 in enumerate((.200, .312, .417))], *[florazo(t, t0 + .005, fijo(f'su{i}', t, t0 + .02, boca_de(W, pos, 1.22)), _eje(W), 3, 3*i, .9, i) for i, t0 in enumerate((.200, .312, .417))], humito(t, .50, boca_de(W, pos, 1.25), n=3))
def _culatazo():
    """El palazo: toma el arma del caño, como una pala, y pega de plano con la culata, de lado a lado."""
    T_ = lambda Q, ax, up=(0, 1, 0): tiro(Q, ax, up, u2=.360, d2=(-.4, .2, .9), polo=(1.0, 0, -.7), polo2=(1.0, -.4, -.2)); a = GR(cadera=(-.040, -.150, -.050), giro=(4, -44, 0), torso=(8, -30, 3), cabeza=(0, 56, 0), **T_((-.560, .900, -.060), (.62, .50, .60)), **FUERZA); g = GR(cadera=(.030, -.150, .100), giro=(8, 14, 0), torso=(9, 24, -3), cabeza=(-2, -26, 0), pieD=pie(.030, 0, .340, 0, 12), pieI=pie(-.095, 0, -.200, 46, -32), **T_((-.080, 1.010, .600), (.30, .28, -.91), (-.9, .2, -.2)), **{**FUERZA, 'grune': (.9, .9)}, boca=22, gola=.3); h = con(g, giro=(7, 30, 0), torso=(8, 34, -4), cabeza=(-2, -46, 3), **T_((.120, 1.030, .520), (-.45, .30, -.84), (-.5, .2, .8)), boca=9)
    return claves([(0, R0()), (.105, a), (.200, g), (.290, h), (.380, h), (.500, GR(**{**tiro((-.430, .930, .400), (-.90, .05, .42), (0, 1, 0), u2=None, polo=(1.0, -.3, -.6)), 'manoD': palma('D', (.280, .960, .480), (-.40, .20, .90), (-.6, -.6, .3), .4, 'R', polo=(1.0, -.3, -.4))}, boca=6)), (.630, GR(**tiro((-.330, .940, .330), (.40, .50, .76), (-.4, .8, 0)))), (T_CUL, R0())])
def fx_culatazo(t, W, pos): c = V(-.02, 1.02, 1.10); return junta(petalos(t, .200, c, 8, .8, .50, sube=.5), hojas(t, .205, c, 4, .7, .45, sube=.5), ondas(t, .195, c, 1, I3, .4, 3.8, .32))
def _alto():
    """El cañón grande. Hinca una rodilla para aguantarlo, y aun así la da vuelta para atrás."""
    a = apunta(cadera=(.010, -.360, .010), giro=(6, -30, 0), torso=(6, -12, 2), pieD=pie(.050, 0, .240, 0, 8), pieI=pie(-.070, .030, -.320, 80, -14), **tiro((-.270, .850, .380), (.10, .05, 1), (-.12, 1, 0), polo=(1.0, .15, -.6), polo2=(1.0, -.7, .1))) if False else con(apunta(), cadera=(.010, -.350, .010), giro=(6, -30, 0), pieD=pie(.050, 0, .240, 0, 8), pieI=pie(-.070, .030, -.320, 80, -14), **{k: v for k, v in tiro((-.270, .860, .380), (.10, .05, 1), (-.12, 1, 0), polo=(1.0, .15, -.6), polo2=(1.0, -.7, .1)).items()}); r = con(patea(a, 1.7, salta_=.4), giro=(-16, -26, 0), cabeza=(-18, 34, 10), boca=24, parpadoD=-.06, parpadoI=-.06, pupila=.40, pieD=pie(.030, .140, .420, 0, 10, -34, 0, .4)); return claves([(0, R0()), (.120, a), (.200, a), (.250, r), (.380, con(r, cabeza=(-10, 34, 10))), (.580, con(a, boca=7, sonrie=(.8, .8))), (.800, con(a, boca=4)), (T_CAL, R0())])
def fx_alto(t, W, pos): b = fijo('alt', t, .22, boca_de(W, pos, 1.22)); return junta(brillo_(t, .200, boca_de(W, pos, 1.22), 0, 2.6, _eje(W)), florazo(t, .205, b, fijo('ale', t, .22, _eje(W)), 8, 0, 1.3, 3, .5), humito(t, .215, b, n=5, r=.55), ondas(t, .200, b, 1, lleva(Z_, _eje(W)), .3, 3.4, .34), polvo(t, .21, V(0, .05, -.05), 3, .9, .45, base=5, abre=.45))
def _tiro_cabeza():
    """Ya apuntó. Dispara, baja el arma, sopla el humo y le sale una flor del caño."""
    a = apunta(); r = patea(a, 1.4); m_ = GR(cadera=(.030, -.040, .020), giro=(2, -14, 4), torso=(0, -8, -5), cabeza=(6, 10, -4), boca=4, sonrie=(-.5, -.5), punta=0, cejaD=.08, cejaI=.08, parpadoD=.45, parpadoI=.45, rubor=.5, **tiro((-.380, .640, -.060), (.30, .64, .71), (-.30, .70, -.65), u2=.36, d2=(-.55, .50, .60), polo=(1.0, -.1, -.8), polo2=(1.0, -.6, -.2))); f = con(m_, cabeza=(-2, 12, 9), feliz=1.0, sonrie=(1, 1), boca=8); return claves([(0, a), (.030, a), (.075, r), (.170, con(a, cadera=a['cadera'] - V(0, .03, .02))), (.300, a), (.520, m_), (.720, m_), (.840, f), (1.040, f), (T_TIR, R0())])
def fx_tiro_cabeza(t, W, pos): b = fijo('tc', t, .05, boca_de(W, pos, 1.22)); u = (t - .70)/.50; return junta(brillo_(t, .030, boca_de(W, pos, 1.22), 0, 2.5, _eje(W)), florazo(t, .035, b, fijo('tce', t, .05, _eje(W)), 6, 0, 1.2, 3, .45), humito(t, .30, boca_de(W, pos, 1.24), n=4, r=.3), {'Florcita1': (boca_de(W, pos, 1.24), lleva(Y1, _eje(W)) @ ry(u*1.5), 1.6*nace(u, .18, .25))} if 0 < u < 1 else {})

# ------------------------------------------------------------------------------ pistolas
def pis_(D=None, I=None, **k):
    """Las dos pistolas en las manos. D, I: (puño, hacia dónde apunta[, hacia dónde la mira])."""
    D, I = D or ((.330, .930, .560), (-.08, .03, 1)), I or ((-.520, 1.270, .400), (-.16, .85, .50), (0, .5, -.85)); return {**dict(manoD=pistola('D', *D), manoI=pistola('I', *I), pis=(0, 0), espL=SIN_BAS, pta=SIN_PTA, dosm=(0, -.115, 0, 0, 1), desliza=0, rueda=0), **k}
def GP(**k):
    """En guardia: una pistola adelante, a la altura de la cintura, y la otra parada al lado de la cara."""
    return con(GU(), **{**dict(cadera=(.030, -.085, 0), giro=(4, -10, 4), torso=(4, -4, -6), cabeza=(-2, 10, 6), pieD=pie(.040, 0, .170, 0, 16), pieI=pie(-.070, 0, -.150, 18, -30), sonrie=(.6, .6)), **pis_(), **k})
def p_guardia_p(t):
    """Baila en el lugar, de una cadera a la otra; la de arriba lleva el compás."""
    T = T_GUA; a = TAU*t/T; b = .5 - .5*math.cos(2*a); w = math.sin(a); c = math.cos(a); p = GP(); mas(p, cadera=(.022*w, -.016*b, .004*w), giro=(0, 1.8*w, 2.2*w), torso=(1.2*b, 0, -2.6*w), cabeza=(-1.0*b, -1.8*w, 2.0*w), respira=1.2*b, gola=.05*b, pieI=(0, 0, 0, 8*max(0, w), 0, 0, 0, 0), parpadoD=.75*campana(t, 1.10, .08), parpadoI=.75*campana(t, 1.10, .08), manoD=mm(.008*w, .012*b, .012*w), manoI=mm(.006*c, .020*b, -.006*w), ala=(.5 + .2*w, .1)); mece(p, t, T, .9); p['abeja'][1:4] += (.03*c, .035*math.sin(2*a), .03*w); return p
def GP0(): return p_guardia_p(0.0)
def brinca(p, l, k=1.0):
    """El salto de la pistola al tirar."""
    q = con(p, boca=8, punta=0); R = rx(-math.radians(28*k))
    for x in l: m_ = q['mano' + x]; m_[:3] += V(0, .055*k, -.075*k); m_[3:6], m_[6:9] = R @ m_[3:6], R @ m_[6:9]
    mas(q, raiz=(0, .018*k, 0), torso=(-3*k, (3 if l == 'D' else -3 if l == 'I' else 0)*k, 0), orejaD=(0, -18*k, 0), orejaI=(0, -18*k, 0)); return q
ALTO_D, ALTO_I = ((.190, 1.130, .700), (-.10, .0, 1)), ((-.190, 1.130, .700), (.10, .0, 1))
def apunta_p(l='DI', **k):
    """Con un brazo estirado de costado, como en un duelo; el otro espera en alto."""
    g = {'D': 26, 'I': -30}.get(l, 0); return GP(**{**dict(cadera=(.020*(1 if l == 'D' else -1), -.095, .030), giro=(4, g, 0), torso=(4, {'D': 14, 'I': -14}.get(l, 0), 0), cabeza=(-1, {'D': -34, 'I': 38}.get(l, 0), {'D': -7, 'I': 7}.get(l, 0)), **{**APUNTA, 'parpadoI': .20 if l != 'I' else .55, 'parpadoD': .12 if l != 'D' else .50}), **pis_(ALTO_D if 'D' in l else ((.520, 1.240, .360), (.16, .85, .50), (0, .5, -.85)), ALTO_I if 'I' in l else ((-.520, 1.240, .360), (-.16, .85, .50), (0, .5, -.85))), **k})
def _ep(W, x): return W['Pistola' + x] @ E_['e'].R.ejes_pistola(x)[0]
def fx_pis(L, k=.75, n=2): return lambda t, W, pos: junta(*[junta(brillo_(t, t0, boca_p(W, pos, x), (i*2 + j) % 3, 1.2, _ep(W, x)), florazo(t, t0 + .005, fijo(f'pi{i}{x}', t, t0 + .02, boca_p(W, pos, x)), fijo(f'pe{i}{x}', t, t0 + .02, _ep(W, x)), n, (i*2 + j)*n, k, i + j, .36)) for i, (t0, l) in enumerate(L) for j, x in enumerate(l)])
def _ataque_p(l): a = apunta_p(l); return claves([(0, GP0()), (.170, a), (.320, a), (.360, brinca(a, l)), (.460, a), (.560, a), (TG, GP0())])
def _ataque3_p():
    """Salta con los brazos cruzados y dispara una por debajo de la otra."""
    X_ = pis_(((-.110, 1.060, .640), (-.42, .04, .90)), ((.110, 1.170, .620), (.42, .04, .90))); h = GP(cadera=(0, -.190, 0), giro=(10, 0, 0), torso=(12, 0, 0), cabeza=(-8, 0, 0), **X_, **{**APUNTA, 'parpadoI': .15}); a = GP(raiz=(0, .170, .030), cadera=(0, .020, 0), giro=(0, 0, 0), torso=(2, 0, 0), cabeza=(-2, 0, 8), pieD=pie(-.060, .220, -.060, 0, 8, 40, 0, 1), pieI=pie(.050, .160, .080, 0, -6, 16, 0, 1), falda=.5, **X_, **{**RISA_, 'boca': 12}); l = GP(cadera=(0, -.200, 0), giro=(10, 0, 0), torso=(12, 0, 0), cabeza=(-6, 0, 0), sonrie=(1, 1), falda=.3); return claves([(0, GP0()), (.130, h), (.260, a), (.320, a), (.365, brinca(a, 'DI')), (.520, l), (TG, GP0())])
T_ROD, T_PLO, T_EAG, T_CEG, T_DAN = .90, 1.50, 1.15, 1.00, 2.45
def _rodilla():
    """De revés y para abajo, a la rodilla, por debajo del brazo, mirando para otro lado y silbando."""
    a = apunta_p('I', cadera=(.040, -.130, .020), giro=(6, -40, 4), torso=(8, -14, -4), **{'manoI': pistola('I', (-.210, .960, .680), (.10, -.42, .90))}); r = con(brinca(a, 'I', 1.2), cabeza=(-6, -10, 10), parpadoD=.5, parpadoI=.5, sonrie=(-.5, -.5), boca=3, cejaD=.10, cejaI=.10); return claves([(0, GP0()), (.100, a), (.195, a), (.240, r), (.420, con(r, **{'manoI': a['manoI'], 'manoD': a['manoD']})), (.600, con(a, cabeza=(-6, -12, 10), sonrie=(-.5, -.5), parpadoI=.4)), (T_ROD, GP0())])
def _plomo():
    """Mira al cielo y dispara para arriba, una y una, saltando de un pie al otro como bajo la lluvia."""
    a = lambda s: GP(raiz=(0, .035, 0), cadera=(.040*s, -.080, 0), giro=(-3, 0, 6*s), torso=(-9, 0, -8*s), cabeza=(-15, 0, 6*s), pieD=pie(.030, .110 if s < 0 else 0, .080, 0, 16, 0), pieI=pie(-.030, .110 if s > 0 else 0, -.030, 0, -20, 0), falda=.25, **pis_(((.330, 1.390 + .05*s, .520), (-.03, .62, .78)), ((-.330, 1.390 - .05*s, .520), (.03, .62, .78))), **{**RISA_, 'boca': 16}); L = [(0, GP0()), (.120, a(1))]
    for i in range(5): t0 = .200*(i + 1); s = 1 if i % 2 == 0 else -1; L += [(t0, a(s)), (t0 + .045, brinca(a(s), 'DI'[i % 2], 1.1))]
    return claves(L + [(1.180, a(-1)), (T_PLO, GP0())])
def _eagle():
    """Vacía los dos cargadores con los ojos apretados. Abre uno a ver qué quedó."""
    a = con(apunta_p('DI', cadera=(0, -.160, .050), giro=(9, 0, 0), torso=(9, 0, 0), cabeza=(2, 0, 0)), parpadoD=1, parpadoI=1, cenoD=-10, cenoI=-10, sonrie=(-.3, -.3), punta=0); L = [(0, GP0()), (.040, con(a, parpadoD=.6, parpadoI=.6))]
    for i in range(6): t0 = .060 + .120*i; L += [(t0, a), (t0 + .040, brinca(a, 'DI'[i % 2], .9))]
    s = con(a, cadera=(0, -.090, .010), torso=(2, 0, 0), cabeza=(-4, 0, 10), parpadoD=.02, parpadoI=.90, cejaD=.13, cejaI=.02, boca=5, sonrie=(.4, .4)); return claves(L + [(.780, a), (.880, s), (.990, s), (T_EAG, GP0())])
def _cegadora():
    """Una bengala de polen: la dispara, se tapa los ojos con el ala del sombrero y espía."""
    a = apunta_p('D'); r = brinca(a, 'D', 1.3); c = GP(cadera=(-.020, -.130, -.040), giro=(4, -20, 0), torso=(6, -16, 4), cabeza=(24, -26, -4), parpadoD=1, parpadoI=1, sonrie=(.2, .2), **pis_(((.440, 1.040, .420), (.10, .50, .86)), ((-.250, 1.470, .480), (.70, .60, -.20), (0, .3, -.9)))); return claves([(0, GP0()), (.100, a), (.195, a), (.240, r), (.360, c), (.620, c), (.740, con(c, parpadoI=.2, cabeza=(8, -4, 8), cejaI=.10)), (T_CEG, GP0())])
def fx_cegadora(t, W, pos): c = fijo('ceg', t, .215, boca_p(W, pos, 'D')); return junta(fx_pis([(.195, 'D')], 1.1, 5)(t, W, pos), ondas(t, .200, c + V(0, 0, .15), 2, I3, .3, 4.6, .42, .10))
def _danza():
    """Zapatea en redondo con la enagua inflada: dos vueltas, disparando a los dos lados en cada golpe de taco. Termina con una reverencia."""
    U_ = lambda s: (((.660, 1.180 + .10*s, .180), (1, .06*s, .10)), ((-.660, 1.180 - .10*s, .180), (-1, -.06*s, .10))); X_a = lambda g, y=0.0, s=0: GP(raiz=(0, max(0, y)*1.6, 0), raiz_g=(0, g, 0), cadera=(.030*(1 if s else -1), -.100 + y, 0), giro=(2, 0, 5*(1 if s else -1)), torso=(-3, 0, -7*(1 if s else -1)), cabeza=(-3, 12, 6*(1 if s else -1)), falda=.55, **{**RISA_, 'boca': 14}, pieD=pie(.010, .090 if s else 0, .030, 0, 14), pieI=pie(-.010, 0 if s else .090, -.010, 0, -14), **pis_(*U_(1 if s else -1))); L = [(0, GP0()), (.105, X_a(38))]
    for i in range(8): t0 = .125 + .250*i; g = 45 + 90*i; L += [(t0, X_a(g, 0, i % 2)), (t0 + .045, brinca(X_a(g + 14, 0, i % 2), 'DI', .8)), (t0 + .150, X_a(g + 58, .035, (i + 1) % 2))] if i < 7 else [(t0, X_a(g, 0, 1)), (t0 + .045, brinca(X_a(g + 10), 'DI', .8))]
    f = GP(raiz_g=(0, 720, 0), cadera=(0, -.180, -.020), giro=(12, 0, 0), torso=(16, 0, 0), cabeza=(10, 0, 5), pieD=pie(-.020, 0, .120, 0, 8), pieI=pie(.030, 0, -.170, 34, -20), feliz=1.0, sonrie=(1, 1), boca=5, falda=.3, **pis_(((.620, .860, -.040), (.60, -.20, -.70)), ((-.300, .960, .470), (.85, .20, .40)))); e = GP0(); e['raiz_g'][1] = 720; return claves(L + [(2.050, f), (2.240, f), (T_DAN, e)])
def fx_danza(t, W, pos): return junta(fx_pis([(.125 + .250*i, 'DI') for i in range(8)], .7, 1)(t, W, pos), {f'PetM{i}': (V(math.cos(g)*(.75 + .25*math.sin(2*g)), .25 + .9*((t*.7 + i/8) % 1.0), math.sin(g)*(.75 + .25*math.sin(2*g))), ry(-g) @ rx(3*t + i), 1.7*tramo(t, .15, 2.1, .15, .2)) for i in range(8) for g in (-TAU*t*.9 + TAU*i/8,)})

# ------------------------------------------------------------------------------ su gracia de Rastreadora
T_MAP = 6.20
def _mapa():
    """El mapa del tesoro: ahí está marcado dónde enterró cada hueso. Lo mira al revés. Lo da vuelta. Sigue sin entender. La X está justo donde ella está parada."""
    LI = lambda **k: con(P0(), **{**dict(espL=BAS), **k}); MA = lambda y=1.02, z=.640, x=0.0, g=0.0, w=.24: dict(manoD=palma('D', (x + w*math.cos(g), y + w*math.sin(g), z), (-.30, .10, .90), (-.9, .1, -.3), .72, 'R', polo=(1.0, -.6, -.2)), manoI=palma('I', (x - w*math.cos(g), y - w*math.sin(g), z), (.30, .10, .90), (.9, .1, -.3), .72, 'R', polo=(1.0, -.6, -.2)))
    B = dict(cadera=(.030, -.030, 0), giro=(0, 0, 4), torso=(3, 0, -5), cabeza=(16, 0, 5), mirada=(0, -5)); m_ = LI(**{**B, **MA()}); h = LI(**{**B, 'cabeza': (15, 0, -20), 'cejaD': .12, 'cejaI': .0, 'cenoD': -5, 'cenoI': 8, **MA()}); g_ = LI(**{**B, 'cabeza': (14, 0, 22), 'cejaD': .0, 'cejaI': .12, 'cenoD': 8, 'cenoI': -5, **MA(1.03, .640, 0, .5)}); o = LI(cadera=(.030, -.030, 0), giro=(0, 26, 4), torso=(-2, 14, -5), cabeza=(-6, 22, 4), punta=1, interes=(1, .5), cejaD=.08, cejaI=.08, **MA(.98, .600)); o2 = LI(cadera=(.030, -.030, 0), giro=(0, -24, 4), torso=(-2, -14, -5), cabeza=(-6, -24, 4), punta=1, interes=(.5, 1), cejaD=.08, cejaI=.08, **MA(.98, .600)); k_ = LI(**{**B, 'cabeza': (18, 0, 0), 'cejaD': .13, 'cejaI': .13, 'parpadoD': -.06, 'parpadoI': -.06, 'pupila': .45, 'interes': (1, 1), 'boca': 9, 'punta': 0, **MA(1.04, .620)}); ab = LI(cadera=(.010, -.060, -.040), giro=(4, 0, 0), torso=(8, 0, 0), cabeza=(36, 0, 0), pieD=pie(.040, .100, .120, 0, 20, 0), cejaD=.13, cejaI=.13, pupila=.5, interes=(1, 1), boca=11, punta=0, **MA(1.10, .560)); f = LI(cadera=(.050, -.010, 0), giro=(0, 0, 5), torso=(-7, 0, -8), cabeza=(-8, 0, 9), feliz=1.0, sonrie=(1, 1), rubor=.7, boca=18, punta=0, manoD=palma('D', (.300, 1.560, .420), (-.40, .85, -.10), (-.3, -.3, -.8), .35, 'T', polo=(1.0, -.4, -.1)), manoI=mano((-.460, .860, .260), (.30, .20, .93), (-.16, -.98, .14), .72, 'T', polo=(1.0, -.2, -.7)))
    def suma(p, t): k = tramo(t, 5.0, 5.7, .1, .12); mas(p, manoD=mm(.02*k*math.sin(TAU*t*4), .02*k*math.cos(TAU*t*4), 0)); menea(p, t, k, 2.8, 20, 2)
    return claves([(0, P0()), (.40, LI(cabeza=(6, 14, 0), manoD=palma('D', (.300, .820, .300), (-.2, -.8, .5), (-.8, 0, .5), .6, 'T'))), (.72, m_), (1.10, h), (1.62, g_), (1.96, con(m_, **MA(1.04, .620, 0, 1.0))), (2.10, con(m_, **MA(1.03, .640))), (2.45, h), (2.90, o), (3.25, o), (3.55, o2), (3.80, o2), (4.10, k_), (4.36, k_), (4.56, ab), (4.86, ab), (5.10, f), (5.65, f), (T_MAP, P0())], suma=suma)
def fx_mapa(t, W, pos):
    k = suave((t - .55)/.12)*(1 - suave((t - 4.98)/.10)); d = {}
    if k > .01: D, I = palma_c(W, pos, 'D'), palma_c(W, pos, 'I'); c = (D + I)/2; X = uni(D - I); gi = math.pi*(1 - suave((t - 1.86)/.22)); N_ = uni(cruz(X, Y1)); N_ = uni(N_ + Y1*.35); d['MapaG'] = (c + V(0, .02, .015), np.stack([X, uni(cruz(N_, X)), N_], 1) @ rz(gi), 1.05*k)
    u = (t - 4.40)/.75; d.update({'Admira0': (en_cab(W, pos, .02, .52, .05), rz(.15*math.sin(20*u)*(1 - u)), 1.2*nace(u, .12, .25))} if 0 < u < 1 else {}); return junta(d, florece(t, 4.62, V(.04, .0, .22), 4, .20, 1.3, cada=.10, e=1.9))

def clips():
    RR, PP, II = ('r', 'r'), ('p', 'p'), ('I', 'I'); A, B = 'DIDIDI', 'DIDID'
    return [('Idle_r_loop', T_IDLE, p_idle_r, None, 30, '-'), ('Guardia_r_loop', T_GUA, p_guardia_r, None, 30, '-'), ('Guardia_p_loop', T_GUA, p_guardia_p, None, 30, '-'), ('Caminar_r_loop', T_CAM, p_caminar_r, None, 30, '-'), ('Correr_r_loop', T_COR, p_correr_r, None, 30, '-'), ('Salto_r', T_SAL, p_salto_r(), None, 30, '-'), ('Aire_r_loop', T_AIR, p_aire_r, None, 30, '-'), ('Aterriza_r', T_ATE, p_aterriza_r(), fx_aterriza, 60, ('-', 'i')), ('Monta_r_loop', T_MON*2, p_monta_r, None, 30, '-'), ('Monta_corre_r_loop', .56, p_monta_corre_r, None, 30, '-'),
            ('Impacto_r', PE.T_IMP, PE.impacto(GR, R0), None, 60, RR), ('Impacto_fuerte_r', PE.T_IMF, PE.impacto_fuerte(GR, R0), None, 60, RR), ('Impacto_p', PE.T_IMP, PE.impacto(GP, GP0), None, 60, PP), ('Impacto_fuerte_p', PE.T_IMF, PE.impacto_fuerte(GP, GP0), None, 60, PP),
            ('Ataque1_r', TG, _ataque1(), fx_tiro(.320), 60, RR), ('Ataque2_r', TG, _ataque2(), fx_tiro(.320), 60, RR), ('Ataque3_r', TG, _ataque3(), fx_tiro(.320), 60, RR), ('Ataque1_p', TG, _ataque_p('D'), fx_pis([(.320, 'D')], .8, 4), 60, PP), ('Ataque2_p', TG, _ataque_p('I'), fx_pis([(.320, 'I')], .8, 4), 60, PP), ('Ataque3_p', TG, _ataque3_p(), fx_pis([(.320, 'DI')], .8, 4), 60, PP),
            ('Escopetazo', T_ESC, _escopetazo(), fx_tiro(.200, e=2.1, k=1.2, n=7), 60, RR), ('Rafaga', T_RAF, _rafaga(), fx_rafaga, 60, RR), ('Doble', T_DOB, _doble(), fx_doble, 60, RR), ('Perforante', T_PRF, _perforante(), fx_tiro(.200, e=1.9, k=1.3, n=4), 60, RR), ('Aliento', T_ALI, _aliento(), fx_aliento, 60, RR),
            ('Apunta_loop', T_APU, p_apunta, None, 30, '-'), ('Mira', T_MIR, _mira(), fx_mira, 60, RR), ('Supresion', T_SUP, _supresion(), fx_supresion, 60, RR), ('Culatazo', T_CUL, _culatazo(), fx_culatazo, 60, RR), ('Alto_calibre', T_CAL, _alto(), fx_alto, 60, RR), ('Tiro_cabeza', T_TIR, _tiro_cabeza(), fx_tiro_cabeza, 60, ('-', 'r')),
            ('Rodilla', T_ROD, _rodilla(), fx_pis([(.195, 'I')], .8, 4), 60, PP), ('Plomo', T_PLO, _plomo(), fx_pis([(.200*(i + 1), x) for i, x in enumerate(B)], .8, 2), 60, PP), ('Eagle', T_EAG, _eagle(), fx_pis([(.060 + .120*i, x) for i, x in enumerate(A)], .7, 2), 60, PP), ('Cegadora', T_CEG, _cegadora(), fx_cegadora, 60, PP), ('Danza', T_DAN, _danza(), fx_danza, 60, PP),
            ('Mapa', T_MAP, _mapa(), fx_mapa, 30, II)]
