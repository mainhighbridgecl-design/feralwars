"""El Mastín tibetano jugable, de Berserker: dos hachas hechas con las dos mitades de su puerta (mastin_tibetano_clases.py). Las habilidades son las del Rottweiler
(juego/datos/habilidades.json); acá va cómo las hace él.

Quién es, peleando así: el mismo que cuida cachorros, el día que no llegó a tiempo. No es malo: está furioso, le pesa todo y no sabe parar. Quieto resuella, con las hachas
apoyadas en el filo. Corre con ellas atrás, y pega con el cuerpo entero.

Los segundos salen del juego (golpe_arma.gd): los de arma entran a los 0,20 y cada 0,22 o 0,25; Ejecutar, a los 0,45; el Salto furioso cae a los 0,45. Las demás, en el acto.
El hacha derecha va en el hueso de la maza y la izquierda en el de la puerta: hacha() la pide por dónde queda el puño, hacia dónde va la cabeza y hacia dónde mira el filo.
"""
from mastin_tibetano_clips import *
import mastin_tibetano_clips as C
from mastin_tibetano_clips import _log
from mastin_tibetano_pelea import rocas, TG
import mastin_tibetano_pelea as PE

def hacha(l, Q, eje, filo=None, d=None, polo=(1.0, -.35, -.55), w='R'):
    """El hacha de la mano l: el puño en Q, la cabeza hacia eje y el filo hacia filo. Los nudillos van con el filo, salvo que se diga d."""
    e = E_['e']; Q, a = np.array(Q, float), uni(np.array(eje, float)); f = None if filo is None else np.array(filo, float); d1 = np.array(d if d is not None else f if f is not None else CL._dedos(l, Q, a, None), float); d1 = uni(d1 - a*np.dot(d1, a)); RM = M_(a, cruz(d1, a)) @ e.ma[l]['M'].T; r = {'mano' + l: mano(Q - RM @ e.agarre[l], a, d1, 1.0, w, polo)}
    an = 0.0
    if f is not None: f = uni(f - a*np.dot(f, a)); an = math.atan2(float(np.dot(cruz(d1, f), a)), float(np.dot(d1, f)))
    if l == 'I': r.update(desliza=0.0, rueda=math.degrees(an), dosm=(0, -.115, 0, 0, 1))
    else: r['asa'] = tuple(np.asarray(e.ma['D']['a'], float)*an)
    return r
def par(Q, eje, filo=None, d=None, **k):
    """Las dos a la vez, en espejo: se escribe la izquierda."""
    es = lambda v: None if v is None else (-v[0], v[1], v[2]); return {**hacha('D', Q, eje, filo, d, **k), **hacha('I', es(Q), es(eje), es(filo), es(d), **k)}
EN_MANO = dict(espL=SIN_MAZ, pta=SIN_PTA)
FURIA = dict(cenoD=16, cenoI=16, cejaD=-.03, cejaI=-.03, orejaD=(10, -10, 0), orejaI=(10, -10, 0))

# ------------------------------------------------------------------------------ los reposos
APOYO = dict(Q=(.775, .820, .330), eje=(.13, -.545, .83), d=(.06, -.83, -.55))                                            # apoyadas en el filo, adelante
def QB(**k): return con(**{**dict(cadera=(0, -.115, -.055), giro=(13, 0, 0), torso=(19, 0, 0), cabeza=(-13, 0, 0), parpadoD=.34, parpadoI=.34, grune=(.25, .35), sonrie=(-.1, -.1), pieD=pie(.125, 0, .040, 0, 26), pieI=pie(-.125, 0, -.030, 0, -28), gola=.22, cola=(2, 0, 0), **FURIA, **EN_MANO), **par(**APOYO), **k})
T_QB = 5.2
def p_quieto(t):
    """Resuella, con las hachas apoyadas en el filo. A mitad de camino levanta la derecha y se la pasa por el filo a la otra, mirando a alguien."""
    T = T_QB; b = aire(t, T/4, .42); s = seno(t, T); par_ = parpadeo(t, .9, 3.9); k = tramo(t, 1.75, 3.45, .30, .34); g = curva([(0, 0), (.6, 0), (1.15, 16), (1.7, 15), (2.1, -12), (3.2, -13), (3.8, 0), (T, 0)], t); u = (t - 2.05)/1.05; r = .5 - .5*math.cos(TAU*min(1, max(0, u))*2)
    p = QB(); q = hacha('I', (-.400 + .11*r, .970 + .015*r, .760 + .05*r), (.70, -.16, .70), (.30, -.72, -.62), polo=(1.0, -.2, -.5)); h = hacha('D', (.640, .945, .430), (.02, .02, 1), (-.10, -.99, 0), polo=(1.0, -.35, -.55))
    if k > 0: p = {a: v.copy() for a, v in _mezcla_manos(p, {**q, **h}, k).items()}
    mas(p, cadera=(.006*s, .016*b - .008, 0), giro=(-1.2*b, .8*s, 0), torso=(-4.5*b + 2.0 - 6*k, g*.16, .8*s), cabeza=(2.2*b - 1.0 + 7*k, g, 1.0*s), respira=2.4*b - .5, boca=5*(1 - b)*(1 - k) + 1.5*k, gola=.10*b + .12*k, parpadoD=.66*par_ + .10*k, parpadoI=.66*par_ + .22*k, grune=(.35*k, .45*k), mirada=(g*.25, -2*k), manoD=mm(0, .006*b, 0), manoI=mm(0, .006*b, 0), cola=(2*b, 5*s, 0),
        orejaD=(8*campana(t, 1.55, .12), -10*campana(t, 1.55, .12), 0), orejaI=(8*campana(t, 4.4, .12), -10*campana(t, 4.4, .12), 0), lengua=(.10*(1 - b)*(1 - k), 0)); return p
def _mezcla_manos(p, q, k):
    """La postura p con las manos de q, en la medida k: la mano viaja girando, no en línea recta."""
    o = dict(p)
    for a, v in q.items():
        v = np.atleast_1d(np.array(v, float))
        if a in ('manoD', 'manoI'):
            A, B = p[a], v; x = A*(1 - k) + B*k; R = mezcla_giro(M_(A[3:6], cruz(A[6:9], A[3:6])), M_(B[3:6], cruz(B[6:9], B[3:6])), k); x[3:6], x[6:9] = R[:, 0], R[:, 2]; o[a] = x
        else: o[a] = p[a]*(1 - k) + v*k
    return o
G_I = dict(Q=(-.700, 1.215, .130), eje=(-.34, .82, .46), filo=(-.05, -.48, .87)); G_D = dict(Q=(.665, .960, .500), eje=(.36, .24, .90), filo=(.08, -.97, .22))
def GB(**k):
    """En guardia: agazapado, una arriba y la otra adelante, como un toro por embestir."""
    return con(**{**dict(cadera=(0, -.175, .010), giro=(11, -10, 0), torso=(17, -5, 0), cabeza=(-9, 4, 0), parpadoD=.30, parpadoI=.30, grune=(.60, .70), pieD=pie(.110, 0, .170, 0, 20), pieI=pie(-.130, 0, -.170, 8, -36), gola=.32, cola=(6, 0, 0), **FURIA, **EN_MANO), **hacha('D', **G_D), **hacha('I', **G_I), **k})
T_GB = 1.30
def p_guardia_b(t):
    T = T_GB; a = TAU*t/T; b = .5 - .5*math.cos(a); w = math.sin(a); p = GB(); mas(p, cadera=(.020*w, -.030*b, .010*w), giro=(0, 2.5*w, 0), torso=(2.5*b, 0, 1.6*w), cabeza=(-2.4*b, -2.5*w, 2.0*w), respira=1.8*b, gola=.08*b, boca=4*b, cola=(3*b, 8*w, 0), manoD=mm(.010*w, .022*b, .016*w), manoI=mm(-.012*w, .026*(1 - b), -.016*w), parpadoD=.5*campana(t, .95, .07), parpadoI=.5*campana(t, .95, .07)); return p
def G0b(): return p_guardia_b(0.0)
def Q0b(): return p_quieto(0.0)

# ------------------------------------------------------------------------------ andar: el paso es el de siempre; cambian los brazos
def _con_brazos(f, brazos, **mas_):
    """El movimiento f del Paladín, con otros brazos: brazos(t) -> manos."""
    def g(t):
        p = f(t)
        for a, v in {**EN_MANO, **brazos(t)}.items(): p[a][:] = v
        if mas_: mas(p, **{a: (v(t) if callable(v) else v) for a, v in mas_.items()})
        return p
    return g
def _camina(t): c = math.cos(TAU*t/T_CAM); o = lambda l, k: hacha(l, ((.835 if l == 'D' else -.835), .905 + .030*k*k, .140 + .190*k), ((.18 if l == 'D' else -.18), -.40 + .16*k, .90), None, d=(0, -.92, -.40)); return {**o('D', -c), **o('I', c)}
def _corre(t):
    c = math.cos(TAU*t/T_COR); w = math.sin(TAU*t/T_COR - .5); o = lambda l, k: (lambda s: hacha(l, (s*.830, 1.035 + .035*k, -.250 + .075*k), (s*.40, .44 + .10*w*s, -.80), None, d=(s*.10, -.86, -.48), polo=(1.0, .05, -.9)))(1 if l == 'D' else -1); return {**o('D', c), **o('I', -c)}
AIRE_B = lambda: par((.760, 1.480, .020), (.36, .74, -.56), (.10, .58, .80), polo=(1.0, .15, -.5))
def p_salto_b():
    a = con(p_salto_base(0.0), **EN_MANO, **par((.800, .800, .060), (.24, -.10, .96), None, d=(0, -1, -.1))); f = p_salto_base
    return lambda t: {**_mezcla_manos(f(t), {**{k: np.array(v, float) for k, v in EN_MANO.items()}, **AIRE_B()}, suave(min(1, t/.14))), **{k: np.array(v, float) for k, v in EN_MANO.items()}} if t > 0 else a
p_salto_base = p_salto()
def _aterriza_b():
    g = QB(cadera=(0, -.330, -.030), giro=(24, 0, 0), torso=(26, 0, 0), cabeza=(-14, 0, 0), parpadoD=.6, parpadoI=.6, boca=10, grune=(1, 1), gola=.6, pieD=pie(.140, 0, .080, 0, 26), pieI=pie(-.140, 0, -.060, 0, -28), **par((.700, .700, .480), (.22, -.32, .92), (.10, -.93, -.32))); ini = con(p_aire(0.0), **EN_MANO, **AIRE_B())
    return claves([(0, ini), (.075, g), (.150, con(g, cadera=(0, -.300, -.035))), (.32, QB(cadera=(0, -.150, -.045))), (T_ATE, Q0b())])
def _monta_b(t): s = seno(t, T_MON*2); return {**hacha('D', (.660, .960, .420), (.30, .84, .45), (.10, -.47, .88)), **hacha('I', (-.720, .900, .260 + .010*s), (-.30, -.30, .90), None, d=(0, -.95, -.30))}
def _monta_corre_b(t): h = math.sin(TAU*t/.56); return {**hacha('D', (.560, 1.000 + .02*h, .480), (.20, .70, .68), (.05, -.68, .72)), **hacha('I', (-.700, 1.500 + .03*h, .080), (-.30, .80, -.50), (0, .53, .85), polo=(1.0, .1, -.5))}

# ------------------------------------------------------------------------------ golpes: tres seguidos
ATRAS_D = dict(Q=(.800, 1.020, -.040), eje=(.52, .10, .84), filo=(.10, -.99, .06)); ATRAS_I = dict(Q=(-.800, 1.020, -.040), eje=(-.52, .10, .84), filo=(-.10, -.99, .06))
def _ataque1b():
    """La derecha, de arriba del hombro hacia abajo y adentro, con todo el lomo detrás."""
    a = GB(cadera=(-.050, -.150, -.080), giro=(-2, -46, 0), torso=(-9, -22, 9), cabeza=(6, 8, -5), pieD=pie(.080, 0, .260, 0, 8), pieI=pie(-.120, 0, -.250, 0, -48), **hacha('I', (-.690, 1.600, -.080), (-.30, .58, -.76), (-.05, .80, .60), polo=(1.0, .15, -.5)), **hacha('D', (.690, .960, .420), (.44, .10, .89), (.10, -.99, 0)), boca=6)
    b = GB(cadera=(-.010, -.160, .040), giro=(7, -14, 0), torso=(10, -8, 2), cabeza=(0, 4, 0), pieD=pie(.085, 0, .340, 0, 12), pieI=pie(-.120, 0, -.225, 26, -36), **hacha('I', (-.450, 1.490, .420), (-.20, .94, .28), (.05, -.30, .95), polo=(1.0, .05, -.55)), **hacha('D', **ATRAS_D), boca=16, grune=(1, 1))
    g = GB(cadera=(.045, -.235, .110), giro=(13, 18, 0), torso=(20, 18, -5), cabeza=(-4, -4, 2), pieD=pie(.085, 0, .390, 0, 14), pieI=pie(-.115, 0, -.215, 48, -30), **hacha('I', (-.130, 1.010, .760), (.18, -.16, .97), (.20, -.96, -.18), polo=(1.0, -.25, -.45)), **hacha('D', **ATRAS_D), boca=26, grune=(1, 1), gola=.6)
    h = con(g, cadera=(.055, -.265, .120), giro=(16, 26, 0), torso=(26, 24, -6), **hacha('I', (.020, .800, .770), (.48, -.50, .72), (-.30, -.84, -.42), polo=(1.0, -.35, -.40)), boca=12); s = con(h, cadera=(.050, -.240, .105), torso=(23, 24, -6), boca=6); r = GB(cadera=(.010, -.180, .020), giro=(10, -2, 0), **hacha('I', (-.460, .990, .480), (-.20, .44, .87), (.10, -.88, .46)), **hacha('D', (.730, .985, .300), (.42, .20, .88), (.10, -.98, .18)))
    return claves([(0, G0b()), (.155, a), (.250, b), (.325, g), (.395, h), (.500, s), (.660, r), (TG, G0b())])
def _ataque2b():
    """La izquierda, de costado: le pasa por delante como una puerta que se cierra."""
    a = GB(cadera=(.040, -.160, -.060), giro=(2, 34, 0), torso=(4, 26, -6), cabeza=(-4, -10, 4), pieD=pie(.110, 0, .150, 0, 30), pieI=pie(-.120, 0, -.130, 0, -20), **hacha('D', (.850, 1.210, -.140), (.86, .30, -.42), (.42, -.04, .91), polo=(1.0, 0, -.6)), **hacha('I', (-.560, .930, .480), (-.30, .16, .94), (0, -.99, .16)), boca=8)
    b = GB(cadera=(.010, -.180, .030), giro=(7, 8, 0), torso=(10, 8, -2), cabeza=(-4, -4, 0), pieD=pie(.110, 0, .230, 0, 24), pieI=pie(-.120, 0, -.180, 16, -26), **hacha('D', (.760, 1.170, .480), (.80, .12, .58), (-.58, -.06, .81), polo=(1.0, -.05, -.5)), **hacha('I', **ATRAS_I), boca=18, grune=(1, 1))
    g = GB(cadera=(-.025, -.210, .110), giro=(10, -22, 0), torso=(14, -20, 4), cabeza=(-4, 4, -2), pieD=pie(.105, 0, .330, 0, 12), pieI=pie(-.120, 0, -.215, 42, -36), **hacha('D', (.240, 1.090, .850), (.02, .02, 1), (-.99, -.10, .02), polo=(1.0, -.15, -.35)), **hacha('I', **ATRAS_I), boca=28, grune=(1, 1), gola=.6)
    h = con(g, cadera=(-.045, -.225, .105), giro=(11, -36, 0), torso=(16, -30, 6), **hacha('D', (-.080, .930, .820), (-.80, -.06, .60), (-.60, -.10, -.79), polo=(1.0, -.5, -.1)), boca=12); s = con(h, cadera=(-.040, -.205, .090), boca=6); r = GB(cadera=(0, -.180, .030), giro=(10, -16, 0), **hacha('D', (.400, .960, .660), (.10, .10, .99), (-.30, -.95, .10)), **hacha('I', (-.740, 1.090, .100), (-.42, .46, .78), (-.05, -.87, .49)))
    return claves([(0, G0b()), (.155, a), (.250, b), (.325, g), (.395, h), (.500, s), (.660, r), (TG, G0b())])
def _ataque3b():
    """Las dos juntas, de arriba: las clava en el suelo."""
    a = GB(cadera=(0, -.040, -.070), giro=(-6, 0, 0), torso=(-16, 0, 0), cabeza=(8, 0, 0), pieD=pie(.115, 0, .160, 14, 20), pieI=pie(-.125, 0, -.170, 20, -28), **par((.420, 1.730, .000), (.16, .52, -.84), (.02, .85, .52), polo=(1.0, .3, -.35)), boca=16, grune=(1, 1), gola=.4)
    b = GB(cadera=(0, -.110, .050), giro=(6, 0, 0), torso=(6, 0, 0), cabeza=(-2, 0, 0), pieD=pie(.115, 0, .260, 0, 18), pieI=pie(-.125, 0, -.190, 26, -28), **par((.360, 1.580, .520), (.10, .92, .38), (0, -.38, .92), polo=(1.0, .1, -.5)), boca=26, grune=(1, 1))
    g = GB(cadera=(0, -.330, .100), giro=(22, 0, 0), torso=(28, 0, 0), cabeza=(-14, 0, 0), pieD=pie(.120, 0, .340, 0, 18), pieI=pie(-.130, 0, -.200, 44, -28), **par((.470, .800, .900), (-.05, -.36, .93), (.02, -.93, -.36), polo=(1.0, -.2, -.45)), boca=34, grune=(1, 1), gola=.9, orejaD=(26, 0, 0), orejaI=(26, 0, 0))
    h = con(g, cadera=(0, -.350, .100), boca=16); s = con(h, cadera=(0, -.310, .085), torso=(26, 0, 0), boca=8); r = GB(cadera=(0, -.200, .030), giro=(13, -4, 0), torso=(20, 0, 0), **par((.560, .900, .600), (.20, .20, .96), (.05, -.97, .20)))
    return claves([(0, G0b()), (.170, a), (.255, b), (.325, g), (.400, h), (.520, s), (.670, r), (TG, G0b())])
def fx_ataque3b(t, W, pos): return junta(polvo(t, .325, V(0, .05, 1.25), 7, 1.0, .5, base=0, abre=.6), rocas(t, .325, V(0, .04, 1.25), 5, .9, .5))

# ------------------------------------------------------------------------------ hachas
T_DOB = .92
def _doble():
    """Dos hachazos cruzados sin tomar aire: baja una, baja la otra."""
    a = GB(cadera=(-.030, -.130, -.050), giro=(0, -30, 0), torso=(-4, -16, 6), pieD=pie(.090, 0, .260, 0, 8), pieI=pie(-.120, 0, -.230, 0, -44), **hacha('I', (-.660, 1.600, .000), (-.34, .66, -.67), (0, .71, .70), polo=(1.0, .1, -.5)), **hacha('D', (.830, 1.250, .020), (.62, .66, -.42), (.15, .42, .90), polo=(1.0, 0, -.5)), boca=10, grune=(1, 1))
    g1 = GB(cadera=(.030, -.225, .100), giro=(12, 12, 0), torso=(18, 14, -4), cabeza=(-5, -4, 0), pieD=pie(.090, 0, .400, 0, 14), pieI=pie(-.115, 0, -.215, 44, -32), **hacha('I', (-.120, 1.030, .780), (.24, -.10, .96), (.34, -.93, -.18), polo=(1.0, -.2, -.45)), **hacha('D', (.800, 1.540, .060), (.50, .74, -.45), (.10, .46, .88), polo=(1.0, .1, -.5)), boca=26, grune=(1, 1), gola=.6)
    m = con(g1, cadera=(.045, -.215, .090), giro=(10, 24, 0), torso=(12, 24, -6), **hacha('I', (.030, .830, .790), (.58, -.36, .73), (-.20, -.92, -.35), polo=(1.0, -.35, -.35)), **hacha('D', (.740, 1.640, .130), (.36, .80, -.48), (.05, .50, .86), polo=(1.0, .15, -.5)), boca=14)
    g2 = GB(cadera=(-.020, -.240, .130), giro=(14, -18, 0), torso=(20, -16, 4), cabeza=(-6, 4, 0), pieD=pie(.090, 0, .420, 0, 10), pieI=pie(-.115, 0, -.205, 50, -38), **hacha('D', (.110, 1.010, .840), (-.24, -.12, .96), (-.34, -.92, -.20), polo=(1.0, -.2, -.4)), **hacha('I', (-.560, .850, .480), (-.30, -.36, .88), (.10, -.92, -.36), polo=(1.0, -.2, -.5)), boca=30, grune=(1, 1), gola=.7)
    h = con(g2, cadera=(-.040, -.255, .120), giro=(15, -28, 0), torso=(23, -24, 6), **hacha('D', (-.040, .820, .790), (-.58, -.40, .71), (.20, -.90, -.38), polo=(1.0, -.35, -.35)), boca=12)
    return claves([(0, G0b()), (.095, a), (.200, g1), (.305, m), (.420, g2), (.490, h), (.590, con(h, boca=6, cadera=(-.035, -.225, .100))), (T_DOB, G0b())])
T_TOR = 1.18
def _torbellino():
    """Tres vueltas con las dos afuera. La última lo deja medio mareado."""
    g = GB(cadera=(0, -.200, 0), giro=(6, 0, 0), torso=(12, 0, 0), cabeza=(-4, 0, 0), pieD=pie(.130, 0, .060, 0, 30), pieI=pie(-.130, 0, -.060, 20, -30), **par((.900, 1.110, .260), (.97, .06, .22), (.20, -.10, .97), polo=(1.0, -.05, -.5)), boca=26, grune=(1, 1), gola=.7, colaF=(0, 0, 0, .9), orejaD=(-6, -40, 0), orejaI=(-6, -40, 0), tela=(.7, 78))
    a = con(g, raiz_g=(0, 50, 0), cadera=(0, -.215, -.030), torso=(14, 22, 0), boca=10, **hacha('D', (.840, 1.150, -.080), (.88, .20, -.43), (.44, -.05, .90), polo=(1.0, 0, -.6)), **hacha('I', (-.420, 1.030, .640), (-.10, .06, .99), (-.95, -.30, .05), polo=(1.0, -.1, -.4)))
    en = lambda gr, **k: con(g, raiz_g=(0, gr, 0), **k); z = GB(raiz_g=(0, -1080, 0), cadera=(.050, -.130, 0), giro=(8, -6, 6), torso=(14, 4, -8), cabeza=(-2, 6, 10), grune=(0, 0), sonrie=(-.3, .3), parpadoD=.42, parpadoI=.16, cenoD=-6, cenoI=-8, lengua=(.5, .5), boca=10)
    def suma(p, t):
        k = tramo(t, .12, .90, .05, .10); a_ = TAU*(t - .10)/.25; p['pieD'][1] += .070*k*max(0, math.sin(a_)); p['pieI'][1] += .070*k*max(0, -math.sin(a_)); mas(p, cadera=(0, .015*k*math.sin(a_*2), 0))
    sale = con(G0b(), raiz_g=(0, -1080, 0)); return claves([(0, G0b()), (.110, a), (.200, en(-60)), (.450, en(-420, torso=(10, 0, 0))), (.700, en(-780)), (.830, en(-990)), (.930, con(z, raiz_g=(0, -1090, 0))), (1.030, z), (T_TOR, sale)], suma=suma)
def fx_torbellino(t, W, pos): return junta(*[polvo(t, c, V(math.sin(i*2.1)*.5, .05, math.cos(i*2.1)*.5), 3 - i//2, .9, .45, base=3*i, abre=.6) for i, c in enumerate((.20, .45, .70))])
T_LAD = .95
def _lado():
    """Las dos hachas para el mismo lado, de derecha a izquierda, a la altura de la panza. No deja nada en pie."""
    a = GB(cadera=(-.060, -.190, -.040), giro=(4, -50, 2), torso=(8, -34, 6), cabeza=(-4, 12, -4), pieD=pie(.120, 0, .160, 0, 2), pieI=pie(-.130, 0, -.180, 0, -56), **hacha('I', (-.780, 1.080, -.260), (-.80, .20, -.56), (-.56, -.10, .82), polo=(1.0, -.05, -.7)), **hacha('D', (.060, .900, .780), (-.92, .10, .38), (.38, -.10, .92), polo=(1.0, -.65, -.1)), boca=10, grune=(1, 1))
    g = GB(cadera=(.050, -.225, .110), giro=(10, 12, -2), torso=(14, 14, -3), cabeza=(-6, -4, 2), pieD=pie(.120, 0, .300, 0, 20), pieI=pie(-.125, 0, -.215, 40, -30), **hacha('I', (-.160, .990, .800), (.12, -.04, .99), (.99, -.10, -.12), polo=(1.0, -.2, -.4)), **hacha('D', (.700, 1.060, .640), (.70, .06, .71), (.70, -.10, -.70), polo=(1.0, -.1, -.5)), boca=32, grune=(1, 1), gola=.7)
    h = con(g, cadera=(.075, -.215, .080), giro=(8, 34, -3), torso=(12, 30, -6), **hacha('I', (.130, .900, .830), (.84, -.02, .54), (.54, -.10, -.84), polo=(1.0, -.55, -.1)), **hacha('D', (.880, 1.100, .120), (.93, .16, -.32), (-.30, -.10, -.95), polo=(1.0, 0, -.6)), boca=16)
    return claves([(0, G0b()), (.110, a), (.200, g), (.290, h), (.420, con(h, cadera=(.070, -.200, .070), boca=8)), (.640, GB(cadera=(.020, -.190, .030), giro=(10, 8, 0), torso=(17, 8, 0))), (T_LAD, G0b())])
T_VOLH, SALE_H, VUELVE_H = 1.30, .20, .92
def _voladora():
    """Tira la derecha girando por encima de la cabeza. Mientras vuela, bufa y golpea el piso con la otra; le vuelve sola a la mano, tirada por su pedazo de cadena."""
    a = GB(cadera=(-.050, -.160, -.110), giro=(-2, -48, 0), torso=(-10, -26, 8), cabeza=(4, 10, -4), pieD=pie(.080, .060, .280, 0, 6, 10), pieI=pie(-.120, 0, -.250, 0, -50), **hacha('I', (-.700, 1.560, -.190), (-.24, .44, -.87), (0, .89, .45), polo=(1.0, .1, -.5)), **hacha('D', (.560, 1.060, .640), (.20, .30, .93), (.05, -.95, .30)), boca=8, grune=(1, 1))
    g = GB(cadera=(.040, -.205, .150), giro=(13, 18, 0), torso=(20, 20, -4), cabeza=(-8, -4, 0), pieD=pie(.085, 0, .450, 0, 12), pieI=pie(-.115, 0, -.230, 52, -32), **hacha('I', (-.240, 1.310, .860), (-.06, .30, .95), (0, -.95, .30), polo=(1.0, 0, -.45)), **hacha('D', **ATRAS_D), boca=34, grune=(1, 1), gola=.7)
    s = con(g, cadera=(.050, -.230, .150), giro=(14, 26, 0), torso=(25, 26, -5), manoI=palma('I', (-.020, 1.000, .840), (.20, -.45, .87), (-.10, -.88, -.45), .20, polo=(1.0, -.2, -.45)), boca=16)
    m = GB(cadera=(.010, -.180, .060), giro=(9, 0, 0), torso=(14, 4, 0), cabeza=(-10, -4, 0), pieD=pie(.090, 0, .360, 0, 14), pieI=pie(-.120, 0, -.200, 10, -36), manoI=palma('I', (-.560, 1.060, .640), (-.10, .10, .99), (.30, -.93, .10), .55, polo=(1.0, -.3, -.5)), **hacha('D', (.740, .900, .420), (.24, -.30, .92), (.06, -.95, -.30)), grune=(1, .7), boca=4)
    q = GB(cadera=(.010, -.190, .070), giro=(8, -10, 0), torso=(12, -6, 0), cabeza=(-8, 2, 0), pieD=pie(.090, 0, .360, 0, 12), pieI=pie(-.120, 0, -.210, 12, -38), manoI=palma('I', (-.700, 1.260, .560), (-.20, .80, .56), (.20, -.55, .80), .05, polo=(1.0, -.1, -.5)), **hacha('D', (.700, .940, .420), (.30, .10, .95), (.06, -.99, .10)), boca=14)
    r = GB(cadera=(-.040, -.200, -.060), giro=(4, -36, 0), torso=(6, -18, 4), cabeza=(-4, 8, 0), pieD=pie(.090, 0, .300, 0, 10), pieI=pie(-.120, 0, -.250, 0, -44), **hacha('I', (-.760, 1.330, -.020), (-.40, .80, -.44), (-.05, .46, .88), polo=(1.0, .05, -.6)), boca=20, grune=(1, 1), gola=.4)
    def suma(p, t): p['manoD'][1] += -.10*campana(t, .52, .05) - .10*campana(t, .70, .05)
    return claves([(0, G0b()), (.110, a), (SALE_H, g), (.290, s), (.440, m), (.760, m), (.870, q), (VUELVE_H, con(q, **hacha('I', (-.730, 1.230, .520), (-.34, .88, .34), (0, -.36, .93), polo=(1.0, -.1, -.5)))), (1.010, r), (T_VOLH, G0b())], suma=suma)
T_EJE, CAE_E = 1.30, .45
def _ejecutar():
    """Las junta arriba, se queda un instante mirándolo desde allá, y baja con todo."""
    a = GB(cadera=(0, -.250, -.060), giro=(14, 0, 0), torso=(20, 0, 0), cabeza=(-14, 0, 0), pieD=pie(.120, 0, .160, 0, 20), pieI=pie(-.130, 0, -.170, 10, -30), **par((.620, .760, .360), (.20, -.40, .89), (.02, -.91, -.41)), grune=(1, 1), boca=4)
    b = GB(raiz=(0, .060, 0), cadera=(0, .010, -.070), giro=(-8, 0, 0), torso=(-20, 0, 0), cabeza=(16, 0, 0), pieD=pie(.120, .040, .150, 26, 20), pieI=pie(-.130, .040, -.160, 34, -28), **par((.300, 1.800, .010), (.06, .60, -.80), (0, .80, .60), polo=(1.0, .35, -.3)), grune=(1, 1), boca=26, gola=.8, parpadoD=.10, parpadoI=.10, orejaD=(-4, -30, 0), orejaI=(-4, -30, 0))
    b2 = con(b, cadera=(0, .020, -.080), torso=(-23, 0, 0)); c = GB(raiz=(0, .030, .060), cadera=(0, -.110, .060), giro=(8, 0, 0), torso=(8, 0, 0), cabeza=(-2, 0, 0), pieD=pie(.120, .020, .320, 0, 18), pieI=pie(-.130, 0, -.190, 40, -28), **par((.280, 1.560, .560), (.05, .88, .47), (0, -.47, .88), polo=(1.0, .1, -.4)), grune=(1, 1), boca=36)
    g = GB(raiz=(0, 0, .080), cadera=(0, -.390, .120), giro=(27, 0, 0), torso=(34, 0, 0), cabeza=(-16, 0, 0), pieD=pie(.125, 0, .380, 0, 18), pieI=pie(-.135, 0, -.210, 50, -28), **par((.520, .720, .960), (-.08, -.40, .91), (0, -.91, -.40), polo=(1.0, -.2, -.4)), grune=(1, 1), boca=40, gola=1.0, orejaD=(30, 0, 0), orejaI=(30, 0, 0))
    def suma(p, t): k = campana(t, .53, .12); mas(p, cabeza=(1.6*k*math.sin(TAU*t*20), 0, 1.4*k*math.sin(TAU*t*23)))
    return claves([(0, G0b()), (.110, a), (.250, b), (.345, b2), (.400, c), (CAE_E, g), (.560, con(g, cadera=(0, -.405, .120), boca=18)), (.760, con(g, cadera=(0, -.360, .100), torso=(30, 0, 0), boca=8, gola=.5)), (.980, GB(cadera=(0, -.230, .040), giro=(15, -4, 0), torso=(20, 0, 0), **par((.600, .860, .560), (.20, .04, .98), (.05, -.99, .04)))), (T_EJE, G0b())], suma=suma)
def fx_ejecutar(t, W, pos): c = V(0, .05, 1.45); return junta(polvo(t, CAE_E, c, 8, 1.3, .60, base=0, abre=.8), rocas(t, CAE_E, c, 6, 1.35, .6))

# ------------------------------------------------------------------------------ furia
T_RAB = 1.45
def _rabia():
    """Se le junta desde los pies. Se golpea el pecho dos veces con los puños y abre los brazos al cielo."""
    a = GB(cadera=(0, -.310, -.030), giro=(18, 0, 0), torso=(30, 0, 0), cabeza=(10, 0, 0), pieD=pie(.150, 0, .040, 0, 28), pieI=pie(-.150, 0, -.040, 0, -30), **par((.560, .820, .380), (.55, -.40, .73), (.05, -.88, -.47)), parpadoD=.9, parpadoI=.9, grune=(1, 1), gola=.2)
    P = lambda l, k: hacha(l, ((.150 + .16*k)*(1 if l == 'D' else -1), 1.050, .510 + .13*k), ((.62 if l == 'D' else -.62), .44, .65), None, d=((-.62 if l == 'D' else .62), .30, -.72), polo=(1.0, -.4, -.2)); K = dict(cadera=(0, -.150, 0), giro=(4, 0, 0), torso=(-2, 0, 0), cabeza=(-4, 0, 0), pieD=pie(.150, 0, .040, 0, 28), pieI=pie(-.150, 0, -.040, 0, -30), grune=(1, 1), gola=.7)
    c1 = GB(**K, **P('D', 0), **P('I', 1), boca=14); c2 = GB(**{**K, 'giro': (4, -10, 0)}, **P('D', 1), **P('I', 0), boca=18); c3 = GB(**{**K, 'giro': (4, 10, 0)}, **P('D', 0), **P('I', 1), boca=18)
    g = GB(raiz=(0, .010, 0), cadera=(0, -.060, .010), giro=(-6, 0, 0), torso=(-20, 0, 0), cabeza=(-24, 0, 0), pieD=pie(.165, 0, .040, 0, 30), pieI=pie(-.165, 0, -.040, 0, -32), **par((.980, 1.300, .160), (.72, .64, .26), (.10, -.42, .90), polo=(1.0, -.2, -.5)), grune=(1, 1), boca=46, gola=1.2, colaF=(.7, 0, 0, 0), orejaD=(-10, -40, 0), orejaI=(-10, -40, 0), parpadoD=.55, parpadoI=.55, lengua=(.1, 0))
    def suma(p, t): k = tramo(t, .62, 1.12, .05, .15); mas(p, cabeza=(1.6*k*math.sin(TAU*t*15), 0, 1.4*k*math.sin(TAU*t*11)), boca=4*k*math.sin(TAU*t*13), manoD=mm(.010*k*math.sin(TAU*t*16), .010*k*math.sin(TAU*t*19), 0), manoI=mm(.010*k*math.sin(TAU*t*17), .010*k*math.sin(TAU*t*18), 0), gola=.10*k*math.sin(TAU*t*14))
    return claves([(0, G0b()), (.150, a), (.255, con(a, cadera=(0, -.325, -.030))), (.350, c1), (.425, c2), (.515, c3), (.640, g), (1.080, con(g, torso=(-18, 0, 0))), (T_RAB, G0b())], suma=suma)
def fx_rabia(t, W, pos): return junta(polvo(t, .625, V(0, .05, .05), 8, 1.2, .5, base=0, abre=.8), rocas(t, .64, V(0, .04, .10), 6, 1.1, .7))
T_SALF, CAE_S = 1.05, .45
def _salto_furioso():
    """Se le tira encima de un salto, con las dos arriba, y cae clavándolas. (Hasta allá lo lleva el juego.)"""
    a = GB(cadera=(0, -.340, -.030), giro=(24, 0, 0), torso=(28, 0, 0), cabeza=(-16, 0, 0), pieD=pie(.120, 0, .100, 0, 20), pieI=pie(-.130, 0, -.140, 20, -28), **par((.780, .740, -.060), (.30, -.10, .95), (.05, -.99, -.10)), grune=(1, 1), boca=6)
    b = GB(raiz=(0, .420, 0), cadera=(0, 0, 0), giro=(-4, 0, 0), torso=(-18, 0, 0), cabeza=(6, 0, 0), pieD=pie(.110, .160, .170, 0, 18, 30, 0, 1), pieI=pie(-.120, .060, -.230, 0, -20, 58, 0, 1), **par((.440, 1.700, -.040), (.20, .52, -.83), (0, .85, .53), polo=(1.0, .3, -.4)), grune=(1, 1), boca=34, gola=.8, orejaD=(-4, -46, 6), orejaI=(-4, -46, 6), colaF=(0, 0, 0, .8), viento=1.6)
    b2 = con(b, raiz=(0, .500, 0), giro=(4, 0, 0), torso=(-14, 0, 0)); c = con(b, raiz=(0, .200, 0), giro=(18, 0, 0), torso=(12, 0, 0), cabeza=(-8, 0, 0), pieD=pie(.130, .080, .260, 0, 20, -10, 0, 1), pieI=pie(-.140, .080, -.060, 0, -24, 10, 0, 1), **par((.360, 1.500, .560), (.10, .86, .50), (0, -.50, .86), polo=(1.0, .1, -.5)))
    g = GB(cadera=(0, -.420, .060), giro=(24, 0, 0), torso=(34, 0, 0), cabeza=(-16, 0, 0), pieD=pie(.170, 0, .220, 0, 28), pieI=pie(-.180, 0, -.060, 0, -32), **par((.540, .690, .900), (-.05, -.38, .92), (.02, -.92, -.38), polo=(1.0, -.2, -.4)), grune=(1, 1), boca=40, gola=1.1, orejaD=(30, 0, 0), orejaI=(30, 0, 0))
    return claves([(0, G0b()), (.095, a), (.210, b), (.310, b2), (.400, c), (CAE_S, g), (.560, con(g, cadera=(0, -.430, .060), boca=18)), (.760, GB(cadera=(0, -.260, .030), giro=(15, 0, 0), torso=(24, 0, 0), **par((.560, .820, .600), (.20, 0, .98), (.05, -1, 0)))), (T_SALF, G0b())])
def fx_salto_furioso(t, W, pos): c = V(0, .05, 1.0); return junta(polvo(t, .10, V(0, .05, -.1), 3, .7, .33, base=0, abre=.5), polvo(t, CAE_S, c, 8, 1.35, .6, base=0, abre=.9), rocas(t, CAE_S, c, 6, 1.25, .6))
T_CAB = .82
def _cabezazo():
    """Baja los cuernos y embiste. Los cuernos están para algo."""
    e = lambda: par((.860, 1.040, -.280), (.50, .20, -.84), None, d=(.10, -.86, -.50), polo=(1.0, 0, -.9)); a = GB(cadera=(0, -.190, -.130), giro=(-8, 0, 0), torso=(-14, 0, 0), cabeza=(-14, 0, 0), pieD=pie(.110, 0, .150, 0, 16), pieI=pie(-.120, 0, -.260, 0, -36), **e(), grune=(1, 1), boca=10, asoma=(-.02, 0))
    g = GB(raiz=(0, 0, .100), cadera=(0, -.230, .260), giro=(30, 0, 0), torso=(30, 0, 0), cabeza=(26, 0, 0), pieD=pie(.110, 0, .460, 0, 14), pieI=pie(-.120, 0, -.250, 58, -30), **e(), grune=(1, 1), boca=0, parpadoD=.86, parpadoI=.86, gola=.5, asoma=(.10, -.02), orejaD=(-20, 20, 0), orejaI=(-20, 20, 0), viento=1.2)
    h = con(g, cadera=(0, -.215, .220), torso=(26, 0, 0), cabeza=(6, 0, 0)); r = GB(raiz=(0, 0, .050), cadera=(0, -.190, .120), giro=(16, 0, 0), torso=(18, 0, 0), cabeza=(-10, 0, 0), pieD=pie(.110, 0, .360, 0, 18), pieI=pie(-.125, 0, -.210, 20, -34), **par((.760, .980, .200), (.40, .20, .89), (.05, -.98, .2)), boca=14, grune=(1, 1))
    def suma(p, t): k = campana(t, .46, .13); mas(p, cabeza=(0, 9*k*math.sin(TAU*t*8), 5*k*math.sin(TAU*t*8 + 1)))
    return claves([(0, G0b()), (.105, a), (.200, g), (.285, h), (.430, r), (T_CAB, G0b())], suma=suma)
T_PISF = 1.00
def _pisoton():
    """Pisa como quien rompe una puerta."""
    B = lambda y=0.0: par((.900, 1.190 + y, .180), (.66, .66, .36), (.10, -.52, .85), polo=(1.0, -.1, -.5)); a = GB(cadera=(.100, -.080, -.040), giro=(-4, -2, -6), torso=(-14, 0, -12), cabeza=(2, 0, 3), pieD=pie(.130, 0, .080, 0, 24), pieI=pie(-.160, .420, .220, 0, -24, -30, 0, .4), **B(.10), grune=(1, 1), boca=22, gola=.6)
    g = GB(cadera=(-.040, -.350, .060), giro=(17, 0, 2), torso=(24, 0, 5), cabeza=(-14, 0, 0), pieD=pie(.150, 0, .060, 0, 28), pieI=pie(-.170, 0, .260, 0, -24), **B(-.26), grune=(1, 1), boca=40, gola=1.1, orejaD=(28, 0, 0), orejaI=(28, 0, 0))
    def suma(p, t): k = campana(t, .28, .14); mas(p, cabeza=(1.8*k*math.sin(TAU*t*19), 0, 1.4*k*math.sin(TAU*t*23)))
    return claves([(0, G0b()), (.125, a), (.200, g), (.330, con(g, cadera=(-.035, -.365, .060), boca=22)), (.540, con(g, cadera=(-.020, -.290, .045), torso=(21, 0, 2), boca=10, gola=.5)), (T_PISF, G0b())], suma=suma)
def fx_pisoton(t, W, pos): c = V(-.38, .05, .42); return junta(polvo(t, .195, c, 8, 1.35, .6, base=0, abre=.75), rocas(t, .195, c, 6, 1.25, .6))
T_FRE = 1.60
def _frenesi():
    """Se golpea las hachas arriba de la cabeza, cada vez más rápido, con la lengua afuera y los ojos dados vuelta. Ya no hay quien lo pare."""
    X = lambda k, y=1.62: {**hacha('D', (.360 + .20*k, y, .420), (-.42 + .30*k, .88, .22), (-.80, -.40, .45), polo=(1.0, .1, -.4)), **hacha('I', (-.360 - .20*k, y - .03, .440), (.42 - .30*k, .88, .22), (.80, -.40, .45), polo=(1.0, .1, -.4))}; K = dict(cadera=(0, -.130, 0), giro=(0, 0, 0), torso=(-8, 0, 0), cabeza=(-10, 0, 0), pieD=pie(.150, 0, .060, 0, 28), pieI=pie(-.150, 0, -.060, 0, -30), grune=(.6, .6), sonrie=(.6, .3), boca=26, lengua=(.60, .60), gola=.8, colaF=(.6, 0, 0, 0))
    a = GB(cadera=(0, -.250, 0), giro=(12, 0, 0), torso=(18, 0, 0), pieD=K['pieD'], pieI=K['pieI'], **par((.760, .900, .360), (.50, -.10, .86), (.05, -.99, -.1)), grune=(1, 1)); T = (.30, .52, .70, .85, .98); L = [(0, G0b()), (.150, a)]
    for i, c in enumerate(T): L += [(c - (.075 if i else .10), GB(**{**K, 'cabeza': (-10, 8*(-1)**i, 6*(-1)**i)}, **X(1))), (c, GB(**{**K, 'cadera': (0, -.170, 0), 'cabeza': (-14, 0, -6*(-1)**i)}, **X(0, 1.64)))]
    z = GB(cadera=(0, -.100, 0), giro=(-4, 0, 0), torso=(-18, 0, 0), cabeza=(-24, 0, 0), pieD=K['pieD'], pieI=K['pieI'], **par((.860, 1.520, .160), (.60, .78, .16), (.10, -.28, .95), polo=(1.0, 0, -.5)), grune=(1, 1), boca=44, lengua=(.5, .3), gola=1.1, colaF=(.7, 0, 0, 0))
    def suma(p, t): k = tramo(t, .24, 1.30, .08, .2); mas(p, cabeza=(0, 3*k*math.sin(TAU*t*9), 4*k*math.sin(TAU*t*7)), mirada=(9*k*math.sin(TAU*t*5), 7*k*math.cos(TAU*t*5)), cola=(0, 14*k*math.sin(TAU*t*4), 0))
    return claves(L + [(1.12, z), (1.34, con(z, boca=30)), (T_FRE, G0b())], suma=suma)

# ------------------------------------------------------------------------------ aguante
T_GRU = 1.40
def _grunido():
    """Se agacha hasta que la mandíbula le queda a la altura de las rodillas, muestra todos los dientes y avanza un paso arrastrando los filos."""
    A = lambda z=0.0: par((.800, .690, .300 + z), (.20, -.34, .92), (.05, -.93, -.34)); a = GB(cadera=(0, -.300, -.020), giro=(22, 0, 0), torso=(28, 0, 0), cabeza=(-6, 0, 0), pieD=pie(.140, 0, .140, 0, 22), pieI=pie(-.145, 0, -.160, 6, -34), **A(), grune=(1, 1), boca=9, gola=.8, parpadoD=.42, parpadoI=.42, asoma=(.05, -.03))
    b = con(a, raiz=(0, 0, .050), cadera=(.020, -.330, .050), torso=(31, 6, 0), cabeza=(-8, -6, -4), pieI=pie(-.145, 0, .080, 0, -24), **A(.05), asoma=(.10, -.05)); c = con(b, cadera=(-.010, -.320, .040), cabeza=(-8, 6, 5))
    def suma(p, t): k = tramo(t, .16, 1.10, .08, .2); mas(p, cabeza=(.9*k*math.sin(TAU*t*21), .6*k*math.sin(TAU*t*17), 0), boca=2.0*k*math.sin(TAU*t*23), gola=.05*k*math.sin(TAU*t*19), manoD=mm(0, 0, .010*k*math.sin(TAU*t*8)), manoI=mm(0, 0, -.010*k*math.sin(TAU*t*8)))
    return claves([(0, G0b()), (.200, a), (.420, a), (.640, b), (.900, c), (1.060, c), (T_GRU, G0b())], suma=suma)
T_AIRE2 = 1.60
def _segundo_aire():
    """Una rodilla al suelo, colgado de las hachas. Traga aire hasta que no le cabe más, lo suelta todo junto y se levanta."""
    A = lambda: par((.640, .960, .520), (.12, -.66, .74), (.05, -.74, -.66)); a = GB(cadera=(0, -.430, -.040), giro=(16, 0, 0), torso=(34, 0, 4), cabeza=(16, 0, 6), pieD=pie(.130, 0, .240, 0, 16), pieI=pie(-.150, 0, -.300, 58, -20), **A(), parpadoD=.95, parpadoI=.95, grune=(0, 0), sonrie=(-.5, -.5), boca=14, lengua=(.5, .7), gola=0, cenoD=-8, cenoI=-8)
    b = con(a, cadera=(0, -.360, -.050), torso=(6, 0, 0), cabeza=(-16, 0, 0), respira=4.2, boca=22, lengua=(0, 0), parpadoD=.98, parpadoI=.98, gola=.5, sonrie=(0, 0)); c = con(b, cadera=(0, -.350, -.050), torso=(2, 0, 0), respira=4.8, boca=0, cenoD=10, cenoI=10)
    g = GB(cadera=(0, -.120, .040), giro=(4, 0, 0), torso=(-10, 0, 0), cabeza=(-18, 0, 0), pieD=pie(.140, 0, .240, 0, 20), pieI=pie(-.140, 0, -.130, 0, -30), **par((.900, 1.080, .200), (.60, .50, .62), (.10, -.80, .60)), grune=(1, 1), boca=40, gola=1.0, respira=0, parpadoD=.12, parpadoI=.12, colaF=(.5, 0, 0, 0))
    return claves([(0, G0b()), (.190, a), (.330, con(a, cadera=(0, -.440, -.040))), (.620, b), (.760, c), (.930, g), (1.200, con(g, boca=22)), (T_AIRE2, G0b())])
def fx_segundo_aire(t, W, pos): return polvo(t, .92, V(0, 1.45, .75), 5, .9, .5, base=0, abre=.35)
T_RET = 1.40
def _reto():
    """Choca las hachas adelante, ¡CLANG!, y le grita en la cara a todo el que mire."""
    X = lambda z=0.0: {**hacha('D', (.370, 1.000, .780 + z), (-.40, .74, .54), (-.70, -.60, .30), polo=(1.0, -.35, -.4)), **hacha('I', (-.370, .985, .820 + z), (.40, .74, .54), (.70, -.60, .30), polo=(1.0, -.35, -.4))}; a = GB(cadera=(0, -.170, -.080), giro=(0, 0, 0), torso=(-10, 0, 0), cabeza=(-2, 0, 0), pieD=pie(.120, 0, .160, 0, 20), pieI=pie(-.130, 0, -.180, 0, -34), **par((.880, 1.260, .180), (.50, .80, .32), (-.60, .05, .80)), grune=(1, 1), boca=8)
    g = GB(cadera=(0, -.200, .060), giro=(10, 0, 0), torso=(12, 0, 0), cabeza=(-10, 0, 0), pieD=pie(.125, 0, .240, 0, 20), pieI=pie(-.130, 0, -.180, 10, -34), **X(), grune=(1, 1), boca=14, gola=.5, parpadoD=.8, parpadoI=.8); r = GB(raiz=(0, 0, .060), cadera=(0, -.190, .170), giro=(16, 0, 0), torso=(8, 0, 0), cabeza=(-20, 0, 0), pieD=pie(.130, 0, .420, 0, 20), pieI=pie(-.135, 0, -.180, 34, -32), **par((.960, 1.020, .140), (.62, .20, .76), (.10, -.97, .22)), grune=(1, 1), boca=48, gola=1.2, asoma=(.09, .02), orejaD=(-14, -30, 0), orejaI=(-14, -30, 0), parpadoD=.20, parpadoI=.20, lengua=(.15, 0))
    def suma(p, t): k = tramo(t, .36, .98, .05, .15); mas(p, cabeza=(1.4*k*math.sin(TAU*t*16), 0, 1.6*k*math.sin(TAU*t*12)), boca=4*k*math.sin(TAU*t*14), gola=.10*k*math.sin(TAU*t*13))
    return claves([(0, G0b()), (.110, a), (.200, g), (.270, con(g, **X(-.03), boca=8)), (.400, r), (.920, con(r, cadera=(0, -.180, .150))), (T_RET, G0b())], suma=suma)
T_HIE = 1.30
def _hierro():
    """Cruza las hachas adelante y se planta: que le peguen. Le pegan, y ni se corre."""
    X = lambda: {**hacha('D', (.330, .860, .800), (-.46, .80, .38), (-.30, -.52, .80), polo=(1.0, -.45, -.3)), **hacha('I', (-.330, .850, .850), (.46, .80, .38), (.30, -.52, .80), polo=(1.0, -.45, -.3))}; g = GB(cadera=(0, -.290, .010), giro=(12, 0, 0), torso=(18, 0, 0), cabeza=(2, 0, 0), pieD=pie(.160, 0, .180, 0, 26), pieI=pie(-.165, 0, -.170, 0, -34), **X(), grune=(1, 1), boca=0, gola=.7, parpadoD=.46, parpadoI=.46, cenoD=20, cenoI=20)
    a = GB(cadera=(0, -.130, -.050), giro=(0, 0, 0), torso=(-4, 0, 0), pieD=pie(.150, 0, .170, 0, 24), pieI=pie(-.155, 0, -.160, 0, -34), **par((.700, 1.180, .420), (.10, .94, .32), (-.20, -.32, .92)), grune=(1, 1)); q = con(g, cadera=(0, -.310, -.050), giro=(9, 0, 0), torso=(14, 0, 0), parpadoD=.8, parpadoI=.8, gola=1.0)
    def suma(p, t): k = campana(t, .30, .07) + campana(t, .62, .07); mas(p, cabeza=(0, 0, 1.6*k*math.sin(TAU*t*21)), manoD=mm(0, 0, -.018*k), manoI=mm(0, 0, -.018*k))
    return claves([(0, G0b()), (.110, a), (.215, g), (.300, q), (.430, g), (.620, q), (.760, g), (.960, con(g, cadera=(0, -.270, .020), gola=.5)), (T_HIE, G0b())], suma=suma)
def fx_hierro(t, W, pos): return polvo(t, .21, V(0, .05, .1), 6, .9, .45, base=0, abre=.7)
T_IMPA = 1.50
def _imparable():
    """Dos pisotones y para adelante. Le pueden tirar la montaña encima."""
    A = lambda: par((.880, 1.000, .220), (.50, .34, .80), (.10, -.93, .36)); K = dict(grune=(1, 1), gola=.8); a = GB(cadera=(.080, -.140, -.010), giro=(8, 8, -4), torso=(12, 4, -8), cabeza=(-6, -6, 4), pieD=pie(.140, 0, .100, 0, 24), pieI=pie(-.150, .240, .140, 0, -24, -10, 0, .4), **A(), boca=10, **K)
    b = GB(cadera=(-.030, -.280, .030), giro=(16, 4, 3), torso=(20, 0, 5), cabeza=(-10, 0, 0), pieD=pie(.140, 0, .100, 0, 24), pieI=pie(-.160, 0, .160, 0, -26), **A(), boca=26, **K); c = GB(cadera=(-.090, -.140, .060), giro=(8, -8, 4), torso=(12, -4, 8), cabeza=(-6, 6, -4), pieD=pie(.150, .240, .260, 0, 24, -10, 0, .4), pieI=pie(-.160, 0, .160, 0, -26), **A(), boca=10, **K)
    d = GB(cadera=(.030, -.300, .110), giro=(18, 0, -2), torso=(22, 0, -4), cabeza=(-12, 0, 0), pieD=pie(.160, 0, .300, 0, 26), pieI=pie(-.160, 0, .100, 4, -26), **A(), boca=30, **K); g = GB(cadera=(0, -.150, .080), giro=(4, 0, 0), torso=(-8, 0, 0), cabeza=(-16, 0, 0), pieD=pie(.160, 0, .260, 0, 26), pieI=pie(-.160, 0, .020, 0, -30), **par((.940, 1.120, .080), (.66, .52, .54), (.10, -.80, .60)), boca=42, **{**K, 'gola': 1.2}, colaF=(.5, 0, 0, 0))
    return claves([(0, G0b()), (.130, a), (.235, b), (.400, c), (.510, d), (.720, g), (1.060, con(g, boca=26)), (T_IMPA, G0b())])
def fx_imparable(t, W, pos): return junta(polvo(t, .23, V(-.36, .05, .30), 4, .9, .45, base=0, abre=.6), polvo(t, .505, V(.36, .05, .44), 4, .9, .45, base=4, abre=.6), rocas(t, .505, V(.36, .04, .44), 4, .9, .5))

# ------------------------------------------------------------------------------ recibir golpes: los de siempre, con las hachas en las manos
def _recibe(f): return _con_brazos(f, lambda t: {**hacha('D', **G_D), **hacha('I', **G_I)})
def _entra_y_sale(f, T, brazos):
    """Un golpe recibido parte y termina en la guardia de él: el cuerpo se mezcla con la suya en las puntas."""
    def g(t): p = _con_brazos(f, brazos)(t); k = suave(min(1, t/.09))*suave(min(1, (T - t)/.16)); q = p_guardia_b(0.0); r = {a: q[a]*(1 - k) + p[a]*k for a in p}; return r
    return g
# ------------------------------------------------------------------------------ cuando se cae, y cuando gana
PISO_I, PISO_D = (-1.020, .062, .300, -.10, 0, .99, -.99, 0, -.10), dict(Q=(1.060, .062, .230), abajo=(.16, 0, .99), filo=(.99, 0, -.16))                 # las hachas, tiradas de costado con el filo hacia afuera
def _izq(Q, abajo, filo, k=1):
    import mastin_tibetano_clases as QL; return QL.hacha_clavada(Q, abajo, filo, k)
def _cae_b():
    """Se le van de las manos: una para cada lado."""
    f = PE._cae(); k_ = claves([(0, G0b()), (.12, GB(**par((.840, 1.210, .180), (.50, .82, .30), (.05, -.35, .93)))), (.32, GB(**par((.900, .830, .300), (.72, .48, .50), (.10, -.72, .68)))), (.50, GB(**par((.960, .520, .280), (.80, .10, .60), (.05, -.98, .10))))])
    def g(t):
        p = f(t); q = k_(t); k = 1 - suave((t - .30)/.18); u = suave((t - .34)/.32); r = .055*campana(t, .73, .045); m = lambda a, b: tuple(x*(1 - u) + y*u for x, y in zip(a, b)); p['espL'][1:] = np.array(m((-.940, .560, .260, -.62, .30, .72, -.15, -.92, .35), PISO_I)) + np.array([0, r, 0, 0, .8*r, 0, 0, 0, 0]); p['pta'][1:] = _izq((1.060*u + .950*(1 - u), .062*u + .540*(1 - u) + r, .230*u + .300*(1 - u)), m((.62, .30, .72), PISO_D['abajo']), m((.15, -.92, .35), PISO_D['filo']))[1:]
        if k > 0:
            for a in ('manoI', 'manoD', 'rueda', 'desliza', 'asa', 'dosm'): p[a] = q[a]*k + p[a]*(1 - k)
        return p
    return g
def p_caido_b(t): p = PE.p_caido(t); p['espL'][:] = (1, *PISO_I); p['pta'][:] = _izq(**PISO_D); return p
def _levanta_b():
    """Se sienta, tantea el suelo hasta que las encuentra y se para apoyado en las dos."""
    f = PE._levanta(); T_ = PE.T_LEV; q0 = p_quieto(0.0); AGA = QB(cadera=(0, -.330, .020), giro=(24, 0, 0), torso=(30, 0, 0), cabeza=(-16, 0, 0), parpadoD=.6, parpadoI=.6, **par((.800, .520, .420), (.30, -.42, .86), None, d=(.05, -.86, -.50)))
    def g(t):
        p = f(t); w = suave((t - .30)/.24); r = suave((t - .66)/.34); k = 1 - suave((t - .44)/.16); p['espL'][:] = (k, *PISO_I); p['pta'][:] = _izq(**PISO_D, k=k)
        for a in ('manoD', 'manoI', 'rueda', 'desliza', 'asa', 'dosm'): p[a] = p[a]*(1 - w) + (AGA[a]*(1 - r) + q0[a]*r)*w
        for a in ('cadera', 'giro', 'torso', 'pieD', 'pieI'): x = suave((t - .40)/.16)*(1 - suave((t - .60)/.34)); p[a] = p[a]*(1 - x) + AGA[a]*x
        z = suave((t - T_ + .32)/.32); return {a: p[a]*(1 - z) + q0[a]*z for a in p}
    return g
def _victoria_b():
    """Las dos hachas al cielo, y salta con ellas."""
    f = PE._victoria(); T_ = PE.T_VIC
    def g(t):
        p = f(t); q = p_quieto(0.0); y = min(1.56, float(p['manoD'][1])); h = suave((y - 1.10)/.40); B = {**par((.700 - .06*h, y, .260 - .06*h), (.30 + .06*h, .45 + .47*h, .84 - .70*h), (.10, -.80 + .50*h, .55 + .35*h), polo=(1.0, 0, -.45))}; k = suave((t - .10)/.24)*suave((1.90 - t)/.30)
        for a, v in B.items(): p[a] = np.atleast_1d(np.array(q[a], float))*(1 - k) + np.atleast_1d(np.array(v, float))*k
        p['espL'][:] = SIN_MAZ; p['pta'][:] = SIN_PTA; r = suave((t - T_ + .30)/.30) + 1 - suave(t/.16); return {a: p[a]*(1 - r) + q[a]*r for a in p}
    return g

def clips():
    GG, II = ('G', 'G'), ('I', 'I'); im = lambda t: {**hacha('D', (.760, 1.020, .340), (.46, .34, .82), (.08, -.92, .38)), **hacha('I', (-.800, 1.180, -.020), (-.52, .70, .49), (-.05, -.57, .82))}; at = lambda t: {**hacha('D', (.720, .800, .260), (.16, -.50, .85), None, d=(0, -.86, -.50)), **hacha('I', (-.720, .800, .230), (-.16, -.50, .85), None, d=(0, -.86, -.50))}
    return [('Idle_loop', T_QB, p_quieto, None, 30, '-'), ('Guardia_loop', T_GB, p_guardia_b, None, 30, '-'), ('Caminar_loop', T_CAM, _con_brazos(p_caminar, _camina, giro=(5, 0, 0), torso=(8, 0, 0), cabeza=(-9, 0, 0), grune=(.2, .3), sonrie=(-.15, -.15), cenoD=10, cenoI=10), None, 30, '-'), ('Correr_loop', T_COR, _con_brazos(p_correr, _corre, torso=(6, 0, 0), cabeza=(-6, 0, 0), grune=(.8, .9), sonrie=(-.5, -.5), lengua=(-.5, 0), cenoD=10, cenoI=10), None, 30, '-'),
            ('Salto', T_SAL, p_salto_b(), None, 30, '-'), ('Aire_loop', T_AIR, _con_brazos(p_aire, lambda t: AIRE_B()), None, 30, '-'), ('Aterriza', T_ATE, _aterriza_b(), C.fx_aterriza, 60, ('-', 'I')), ('Monta_loop', T_MON*2, _con_brazos(p_monta, _monta_b), None, 30, '-'), ('Monta_corre_loop', .56, _con_brazos(p_monta_corre, _monta_corre_b), None, 30, '-'),
            ('Ataque1', TG, _ataque1b(), None, 60, GG), ('Ataque2', TG, _ataque2b(), None, 60, GG), ('Ataque3', TG, _ataque3b(), fx_ataque3b, 60, GG),
            ('Doble_hachazo', T_DOB, _doble(), None, 60, GG), ('Torbellino_h', T_TOR, _torbellino(), fx_torbellino, 60, GG), ('Hachazo_lado', T_LAD, _lado(), None, 60, GG), ('Hacha_voladora', T_VOLH, _voladora(), None, 60, GG), ('Ejecutar', T_EJE, _ejecutar(), fx_ejecutar, 60, GG),
            ('Rabia', T_RAB, _rabia(), fx_rabia, 60, GG), ('Salto_furioso', T_SALF, _salto_furioso(), fx_salto_furioso, 60, GG), ('Cabezazo', T_CAB, _cabezazo(), None, 60, GG), ('Pisoton_furioso', T_PISF, _pisoton(), fx_pisoton, 60, GG), ('Frenesi', T_FRE, _frenesi(), None, 60, GG),
            ('Grunido', T_GRU, _grunido(), None, 60, GG), ('Segundo_aire', T_AIRE2, _segundo_aire(), fx_segundo_aire, 60, GG), ('Reto', T_RET, _reto(), None, 60, GG), ('Hierro', T_HIE, _hierro(), fx_hierro, 60, GG), ('Imparable', T_IMPA, _imparable(), fx_imparable, 60, GG),
            ('Impacto', PE.T_IMP, _entra_y_sale(PE._impacto(), PE.T_IMP, im), None, 60, GG), ('Impacto_fuerte', PE.T_IMF, _entra_y_sale(PE._impacto_fuerte(), PE.T_IMF, im), None, 60, GG), ('Aturdido_loop', PE.T_ATU, _con_brazos(PE.p_aturdido, at), PE.fx_aturdido, 30, '-'), ('Herido_loop', PE.T_HER, _con_brazos(PE.p_herido, at), None, 30, '-'),
            ('Cae', PE.T_CAE, _cae_b(), PE.fx_cae, 60, ('G', '-')), ('Caido_loop', PE.T_CAI, p_caido_b, PE.fx_caido, 30, '-'), ('Levanta', PE.T_LEV, _levanta_b(), None, 60, ('-', 'I')), ('Victoria', PE.T_VIC, _victoria_b(), PE.fx_victoria, 30, ('I', 'I'))]
