"""El Angora jugable, peleando: la seguidilla de cada clase, los zarpazos cuando no lleva arma y lo que le pasa cuando le pegan.

Los segundos salen del juego: el golpe normal suelta lo suyo a los 0,32 s; las habilidades sin casteo, a los 0,20; las que se cargan, cuando termina la carga. SALE dice cuándo y de dónde
sale cada una: lo leen los efectos, los sonidos y la película.

Cada clase pega con su manera de ser. El Clérigo no quiere hacerle daño a nadie: cierra los ojos justo cuando pega. El Mago escribe el hechizo en el aire, contento de probarlo. El Arquero
respira, suelta y no mira si acertó: ya lo sabe. Los tres salen de Guardia y vuelven a Guardia.
"""
from angora_clips import *
import angora_clips as C

TG = .80                                                                                                                # lo que dura un golpe normal
SALE = {}                                                                                                               # clip: (segundos en que suelta, de dónde)
PD, PI_ = lambda x=.050, z=.250, y=0.0, a=8, *r: pie(x, y, z, 0, a, *r), lambda x=-.085, z=-.220, y=0.0, t=20, a=-40, *r: pie(x, y, z, t, a, *r)
IRA = dict(grune=(1, 1), cenoD=14, cenoI=14, parpadoD=.26, parpadoI=.26)
REZA = dict(sereno=1.0, sonrie=(.35, .35), grune=(0, 0), cejaD=.06, cejaI=.06, orejaD=(6, 8, 0), orejaI=(8, 26, -14))          # los ojos cerrados y la cara tranquila
TIERNO = dict(parpadoD=.02, parpadoI=.02, parpB=(.45, .45), cejaD=.08, cejaI=.08, cenoD=-36, cenoI=-36, pupila=1.0, sonrie=(.8, .8), grune=(0, 0))
CURIOSO = dict(parpadoD=.0, parpadoI=.10, cejaD=.16, cejaI=.04, cenoD=-24, cenoI=-8, sonrie=(.8, .3), grune=(0, 0), pupila=.5)
_e = V(-1, 1, 1)
def D_(c, d=(.30, .30, .92), n=(0, -.6, .8), ci=.12, w='R', polo=(1.0, -.6, -.4), pu=.1): return palma('D', c, d, n, ci, w, polo=polo, pulgar=pu)
def I_(c, d=(.30, .30, .92), n=(0, -.6, .8), ci=.12, w='R', polo=(1.0, -.6, -.4), pu=.1): return palma('I', np.array(c, float)*_e, np.array(d, float)*_e, np.array(n, float)*_e, ci, w, polo=polo, pulgar=pu)          # la derecha, con la x hacia su lado
def PU_D(c, a, d, w='R', polo=(1.0, -.5, -.3), ci=1.0): return puño('D', c, a, d, w, polo, ci)
def B_(c, eje, ug=0.0, fr=None, **k):
    """El cayado o el bastón en una mano: c, dónde lo agarra (x hacia su lado); eje, hacia dónde apunta arriba; fr, hacia dónde mira el gancho o el aro."""
    return arma(np.array(c, float)*_e, np.array(eje, float)*_e, None if fr is None else np.array(fr, float)*_e, ug=ug, uq=ug, d=np.array(k.pop('d', (.42, .05, .90)), float)*_e*V(-1, 1, 1), polo=k.pop('polo', (1.0, -.55, -.45)), **k)
def B2(c, eje, ug=.10, u2=-.32, fr=None, **k):
    """Con las dos manos: la derecha arriba (ug) y la izquierda abajo (u2)."""
    return arma(np.array(c, float)*_e, np.array(eje, float)*_e, None if fr is None else np.array(fr, float)*_e, u2=u2, ug=ug, uq=ug, d=k.pop('d', (.45, -.1, .9)), d2=k.pop('d2', (-.45, -.1, .9)), polo=k.pop('polo', (1.0, -.50, -.45)), polo2=k.pop('polo2', (1.0, -.50, -.45)), **k)
def QUIETA(x=0.0, y=0.0, z=0.0, eje=None, k=1.0):
    """El arma parada sola, justo donde la mano la tenía en reposo: así se la puede soltar."""
    e = E_['e']
    if _PQ.get('e') is not e: p = con(); W, pos = e.resolver(p)[1:]; x_ = pos['Mandoble']; _PQ.update(e=e, x=x_ - ancho(x_), a=W['Mandoble'] @ e.ma['I']['a'], f=W['Mandoble'] @ e.frente)          # sin lo que resolver() le va a sumar
    a = _PQ['a'] if eje is None else uni(np.array(eje, float)); return dict(espL=(k, *(_PQ['x'] + V(x, y, z)), *a, *_PQ['f']))
_PQ = {}
def junto(*F):
    def suma(p, t): [f(p, t) for f in F if f]
    return suma
def tiembla(t0, t1, a=1.0, hz=17):
    def suma(p, t): k = tramo(t, t0, t1, .08, .06); mas(p, cabeza=(.7*a*k*math.sin(TAU*t*hz), .5*a*k*math.sin(TAU*t*(hz - 4)), 0), torso=(.5*a*k*math.sin(TAU*t*(hz - 2)), 0, 0), manoI=mm(0, .005*a*k*math.sin(TAU*t*(hz + 2)), 0), respira=.8*k)
    return suma
def niega(t0, t1, g=20, hz=6.6):
    """Sacude la cabeza para despejarse."""
    def suma(p, t): k = tramo(t, t0, t1, .06, .10); p['cabeza'][1] += g*k*math.sin(TAU*(t - t0)*hz); p['cabeza'][2] += .32*g*k*math.sin(TAU*(t - t0)*hz + 1)
    return suma

# ------------------------------------------------------------------------------ el arco: apuntar, soltar y buscar otra flecha
def TIRO(t=.46, Q=(.150, 1.205, .790), fr=(0, 0, 1), alto=(.70, .71, .05), **k):
    """Apuntando de verdad: de costado, el brazo del arco estirado, la mano de la cuerda bajo la mejilla y el codo atrás."""
    return GU(**{**dict(cadera=(0, -.095, 0), giro=(1, 50, 0), torso=(0, 22, 0), cabeza=(1, 0, -5), pieI=pie(-.020, 0, .270, 0, -4), pieD=pie(.090, 0, -.220, 0, 62), parpadoD=.30, parpadoI=.12, cenoD=6, cenoI=6, grune=(0, 0), orejaD=(4, 0, 0), cola=(6, -50, 0)), **tiro(V(*Q), fr, alto, t, True, polo=(1.0, -.30, -.30), poloD=(1.0, .30, -.6)), **k})
def SUELTA(p, z=-.02, **k):
    """El cuerpo justo después de soltar: la mano se va atrás por la mejilla, abierta como una pluma, y el arco se adelanta un dedo."""
    return con(p, **{**dict(manoD=palma('D', (.430, 1.440, -.150 + z), (.45, .60, -.66), (.1, .55, .80), .06, 'R', polo=(1.0, .30, -.6)), tensa=0, sereno=.0), **k})
def _bajo(**k): return {a: b for a, b in tiro(V(-.050, 1.060, .710), (-.02, -.22, .97), (.50, .84, .20), 0.0).items() if a not in ('manoD', 'dosm')}
def PASO(): return con(CARCAJ(), manoD=palma('D', (.560, 1.360, .080), (.30, .85, -.42), (-.60, .30, -.60), .35, 'T', polo=(1.0, .20, -.2)))                    # la mano sube al carcaj por fuera del hombro
def CARCAJ(**k):
    """La mano en el carcaj, que asoma por su hombro derecho: se cruza por detrás de la nuca. El arco baja a esperarla."""
    return GU(**{**dict(giro=(3, 36, 0), torso=(3, 10, -4), cabeza=(3, 4, 3), cola=(8, -38, 0), manoD=palma('D', (.215, 1.660, -.270), (-.42, -.35, -.80), (-.55, .60, .10), .55, 'T', polo=(1.0, .95, .20), pulgar=.5), **_bajo()), **k})
def cuerda_(ts, tq=None, tn=None, T=.8):
    """Lo que hace la cuerda: tomada hasta ts, suelta y temblando después; en tq la mano saca otra flecha y en tn está puesta. Sin tq, termina sin flecha."""
    def suma(p, t):
        if t < ts: return
        u = t - ts; k = 1 - suave(u/.07) if ts <= 0 else 0.0; w = suave((t - tn + .07)/.07) if tn else 0.0; g = GUARDIA['t']; p['dosm'][0] = w; p['tensa'][0] = .030*math.sin(TAU*u*19)*math.exp(-u*11)*(1 - w) + w*mz(0, g, suave((t - tn)/max(.05, T - tn - .04))) if tn else .030*math.sin(TAU*u*19)*math.exp(-u*11)
        p['fle'][:] = (0, 1, 0) if tq is None or t < tq else (suave((t - tq)/.05), w, 0)
        if k > 0: p['dosm'][0], p['tensa'][0], p['fle'][:] = max(w, k), mz(p['tensa'][0], g, k), (k, 1, 0)       # sin tirar: la mano deja la cuerda y se lleva la flecha
    return suma
def disparo(n, T, K, ts, tq=None, tn=None, suma=None, fx=None, fps=60, de_='flecha', cuerda=True, luz=0.0):
    """Arma un tiro: K, las posturas; ts, cuándo suelta; tq, cuándo saca otra flecha; tn, cuándo la pone; luz, cuánto brilla la punta mientras apunta."""
    ts = ts if isinstance(ts, tuple) else (ts,); SALE[n] = (ts, de_); t0 = ts[-1]; s2 = cuerda_(t0, tq, tn, T) if cuerda else None
    def br(p, t):
        if luz and t < ts[0]: p['fle'][2] = luz*suave(t/max(.05, ts[0]*.8))
    return (n, T, claves([(0, G0())] + K + [(T, G0())], suma=junto(suma, s2, br)), fx, fps, ('G', 'G'), CL)

# ------------------------------------------------------------------------------ la seguidilla
def ataque1_c():
    """El campanazo: el cayado pasa por encima del hombro y la estrella suelta su luz. Justo ahí cierra los ojos: perdón."""
    a = GU(cadera=(-.035, -.110, -.060), giro=(-2, -34, 0), torso=(-6, -14, 5), cabeza=(2, 6, -4), pieD=PD(.045, .245), pieI=PI_(t=0, a=-46), manoD=D_((.360, 1.260, .580), (.05, .75, .65)), **B_((.560, 1.380, .080), (.28, .74, -.60), -.12, (.80, 0, .60), d=(.30, .35, .80), polo=(1.0, .10, -.5)), parpadoD=.10, parpadoI=.10)
    b = GU(cadera=(.005, -.125, .030), giro=(6, -12, 0), torso=(8, -2, 0), cabeza=(2, 2, 0), pieD=PD(.050, .300), pieI=PI_(t=24, a=-36), manoD=D_((.420, 1.130, .420), (.2, .3, .93)), **B_((.470, 1.340, .460), (.20, .93, .30), -.24, (.90, 0, .43), polo=(1.0, .05, -.6)), parpadoD=.5, parpadoI=.5, boca=5)
    g = GU(cadera=(.030, -.155, .070), giro=(8, 14, 0), torso=(12, 12, -3), cabeza=(5, 0, 4), pieD=PD(.050, .330, 0, 12), pieI=PI_(t=44, a=-30), manoD=D_((.610, 1.030, .060), (.5, .1, .7)), **B_((.310, 1.130, .760), (-.02, .42, .91), -.32, (.96, 0, .28), d=(.55, -.25, .60), polo=(.95, -.55, -.45)), sereno=1, cejaD=.08, cejaI=.08, boca=7, llama=1.9, alas=(24, .10))
    s = con(g, giro=(9, 18, 0), torso=(13, 16, -3), **B_((.290, 1.080, .780), (-.06, .28, .96), -.32, (.96, 0, .28), d=(.55, -.25, .60), polo=(.95, -.55, -.45)), boca=2, llama=.7)
    r = GU(cadera=(.005, -.115, .010), giro=(5, -4, 0), torso=(9, 4, 0), **B_((.480, 1.060, .560), (.08, .82, .56), -.10, (.92, 0, .38)), parpadoD=.75, parpadoI=.05, cejaD=.02, cejaI=.12)                   # abre un ojo para ver cómo quedó
    return claves([(0, G0()), (.15, a), (.245, b), (.32, g), (.42, s), (.60, r), (TG, G0())])
def ataque2_c():
    """El revés: barre de su izquierda a su derecha, con la capa abriéndose detrás."""
    a = GU(cadera=(.030, -.120, -.030), giro=(3, 24, 0), torso=(6, 28, -5), cabeza=(2, -34, 3), pieD=PD(.060, .200, 0, 16), pieI=PI_(-.080, -.170, 0, 0, -30), manoD=D_((.690, .960, -.040), (.70, -.10, .50), (0, -.9, .3), .3, 'T'), **B_((-.040, 1.060, .540), (-.70, .60, .10), -.08, (.55, 0, .83), d=(.60, .10, .50), polo=(1.0, -.2, -.3)), parpadoD=.15, parpadoI=.15)
    b = GU(cadera=(.010, -.140, .030), giro=(6, 4, 0), torso=(9, 6, -3), cabeza=(3, -8, 1), pieD=PD(.050, .260, 0, 12), pieI=PI_(-.075, -.180, 0, 20, -28), manoD=D_((.710, 1.000, .100), (.75, .05, .55), (0, -.9, .3), .3, 'T'), **B_((.080, 1.090, .650), (-.46, .56, .69), -.20, (.80, 0, .60), d=(.40, -.05, .85), polo=(1.0, -.25, -.4)), parpadoD=.6, parpadoI=.6, boca=5)
    g = GU(cadera=(-.030, -.155, .070), giro=(8, -18, 0), torso=(10, -18, 4), cabeza=(5, 18, -2), pieD=PD(.050, .320), pieI=PI_(-.080, -.195, 0, 42, -36), manoD=D_((.630, 1.130, .280), (.55, .55, .60), (-.4, -.2, .8), .25, 'T'), **B_((.360, 1.110, .660), (.10, .42, .90), -.40, (.95, 0, .30), d=(.40, -.10, .85), polo=(1.0, -.25, -.45)), sereno=1, cejaD=.08, cejaI=.08, boca=7, llama=1.9, alas=(30, .12))
    h = con(g, giro=(6, -30, 0), torso=(8, -28, 5), cabeza=(3, 28, -3), **B_((.600, 1.110, .440), (.60, .46, .64), -.42, (.50, 0, -.86), d=(-.05, -.05, 1), polo=(1.0, -.2, -.5)), boca=2, llama=.8)
    r = GU(cadera=(0, -.115, .010), giro=(5, -26, 0), torso=(8, -10, 0), cabeza=(1, 10, -2), **B_((.560, 1.060, .420), (.36, .86, .34), -.06, (.90, 0, .30), polo=(1.0, -.3, -.55)), parpadoD=.05, parpadoI=.05)
    return claves([(0, G0()), (.14, a), (.235, b), (.32, g), (.41, h), (.60, r), (TG, G0())])
def ataque3_c():
    """El remate: levanta el cayado con las dos manos y lo clava en el suelo. La estrella se enciende entera y la capa se le abre como lo que es."""
    a = GU(cadera=(0, -.050, -.020), giro=(-3, -10, 0), torso=(-10, 0, 0), cabeza=(-10, 6, 0), pieD=PD(.070, .160, 0, 14), pieI=PI_(-.080, -.140, 0, 0, -30), **B2((.120, 1.440, .420), (.10, .99, .06), .12, -.26, (.96, 0, .28), polo=(1.0, -.2, -.4), polo2=(1.0, -.2, -.4)), parpadoD=.05, parpadoI=.05, cejaD=.10, cejaI=.10, alas=(30, .10), colaF=(.6, 0, 0, 0))
    g = GU(cadera=(0, -.230, .040), giro=(10, 0, 0), torso=(16, 0, 0), cabeza=(2, 0, 0), pieD=PD(.090, .220, 0, 16), pieI=PI_(-.100, -.180, 0, 12, -34), **B2((.100, .930, .560), (.02, .985, .17), .02, -.30, (.98, 0, .20)), sereno=1, cejaD=-.02, cejaI=-.02, boca=9, llama=2.2, alas=(40, .45), viento=-.8)
    s = con(g, cadera=(0, -.215, .035), boca=3, llama=1.2, alas=(44, .40), viento=0); r = GU(cadera=(0, -.130, .010), giro=(6, -10, 0), torso=(9, 0, 0), cabeza=(0, 0, 0), manoD=D_((.420, 1.050, .520), (.2, .4, .9)), **B_((.440, 1.030, .480), (.10, .95, .28), 0, (.92, 0, .38)), alas=(22, .12), parpadoD=.10, parpadoI=.10)
    return claves([(0, G0()), (.15, a), (.215, con(a, raiz=(0, .050, 0))), (.32, g), (.46, s), (.64, r), (TG, G0())])
def ataque1_m():
    """Una coma: el bastón pinta en el aire, de abajo a la derecha hasta adelante, y la chispa sale volando de la punta."""
    a = GU(cadera=(-.030, -.120, -.050), giro=(2, -36, 0), torso=(4, -20, 6), cabeza=(2, 20, -6), pieD=PD(.045, .240), pieI=PI_(t=0, a=-46), manoD=D_((.420, 1.170, .500), (.1, .6, .8), ci=.3), **B_((.600, 1.030, .120), (.70, .30, -.64), -.10, (.60, 0, .80), d=(.10, .10, .99), polo=(1.0, -.3, -.5)), **CURIOSO)
    b = GU(cadera=(0, -.120, .020), giro=(5, -14, 0), torso=(6, -4, 0), cabeza=(0, 6, -2), pieD=PD(.050, .290), pieI=PI_(t=22, a=-38), manoD=D_((.500, 1.080, .380), (.3, .4, .85), ci=.3), **B_((.570, 1.200, .460), (.52, .80, .30), -.20, (.86, 0, .50), polo=(1.0, -.15, -.6)), cejaD=.1, cejaI=.1, grune=(.2, 0))
    g = GU(cadera=(.030, -.140, .060), giro=(7, 12, 0), torso=(10, 12, -3), cabeza=(2, -4, 3), pieD=PD(.050, .320, 0, 12), pieI=PI_(t=42, a=-30), manoD=D_((.620, 1.020, .020), (.6, .1, .7), ci=.2), **B_((.250, 1.200, .770), (-.12, .44, .89), -.30, (.97, 0, .20), d=(.55, -.25, .60), polo=(.95, -.50, -.45)), parpadoD=.0, parpadoI=.0, cejaD=.18, cejaI=.18, sonrie=(1, .7), grune=(0, 0), boca=11, llama=2.0, gorro=(-14, 0))
    s = con(g, **B_((.200, 1.150, .790), (-.34, .34, .88), -.30, (.92, 0, .38), d=(.60, -.25, .55), polo=(.95, -.50, -.45)), boca=5, llama=.7, gorro=(10, 0)); r = GU(cadera=(0, -.110, .010), giro=(4, -6, 0), torso=(7, 2, 0), cabeza=(-1, 0, 5), **B_((.480, 1.080, .560), (.10, .86, .50), -.10), sonrie=(.8, .4))
    return claves([(0, G0()), (.14, a), (.235, b), (.32, g), (.42, s), (.60, r), (TG, G0())])
def ataque2_m():
    """Le da una vuelta al bastón entre los dedos, como un lápiz, y lo apunta."""
    a = GU(cadera=(.010, -.105, -.020), giro=(4, -26, 0), torso=(3, -12, 0), cabeza=(1, 6, 7), manoD=D_((.470, 1.060, .420), (.2, .5, .85), ci=.3), **B_((.520, 1.230, .420), (.30, .20, -.93), 0, (.90, 0, .30), d=(.30, .20, .93), polo=(1.0, -.4, -.5)), sonrie=(.9, .4), cejaD=.12, parpadoI=.35)
    b = con(a, **B_((.480, 1.230, .500), (.30, -.93, -.20), 0, (.90, .25, 0), d=(.30, .30, .90), polo=(1.0, -.4, -.5))); c = con(a, giro=(5, -10, 0), torso=(6, -2, 0), **B_((.400, 1.200, .600), (.15, -.20, .97), -.10, (.95, 0, .10), d=(.45, .10, .88), polo=(1.0, -.4, -.5)))
    g = GU(cadera=(.020, -.150, .080), giro=(7, 16, 0), torso=(11, 14, -3), cabeza=(3, -8, 4), pieD=PD(.050, .340, 0, 12), pieI=PI_(t=44, a=-30), manoD=D_((.640, 1.060, -.060), (.7, .2, .5), ci=.15), **B_((.190, 1.200, .800), (-.05, .28, .96), -.34, (.98, 0, .10), d=(.55, -.20, .60), polo=(.95, -.55, -.45)), cejaD=.18, cejaI=.18, sonrie=(1, .8), boca=11, llama=2.0, parpadoD=0, parpadoI=0)
    s = con(g, cadera=(.018, -.140, .060), **B_((.200, 1.230, .740), (-.02, .48, .88), -.34, (.98, 0, .10), d=(.55, -.20, .60), polo=(.95, -.55, -.45)), boca=4, llama=.7); r = GU(cadera=(0, -.110, .010), giro=(4, -4, 0), torso=(7, 2, 0), cabeza=(-1, 0, 5), **B_((.470, 1.090, .560), (.10, .88, .46), -.10), sonrie=(.8, .4))
    return claves([(0, G0()), (.075, a), (.135, b), (.205, c), (.32, g), (.43, s), (.61, r), (TG, G0())])
def ataque3_m():
    """El remate, con vuelta entera: la túnica se abre, el sombrero se queda atrás y todo sale por la punta del bastón."""
    a = GU(cadera=(0, -.190, 0), giro=(6, -30, 0), torso=(12, -26, 0), cabeza=(2, 24, 0), manoD=D_((.200, 1.020, .560), (-.7, .2, .6), ci=.3), **B_((.560, 1.080, .200), (.72, .52, -.46), -.05, (.60, 0, .80), d=(.10, .10, .99), polo=(1.0, -.3, -.5)), sonrie=(.9, .9), cejaD=.1, cejaI=.1)
    b = GU(raiz=(0, .120, 0), cadera=(0, -.030, 0), giro=(0, 0, 0), torso=(-2, 0, 0), cabeza=(0, 0, 0), pieD=pie(.050, .110, .060, 0, 10, 24, 0, .7), pieI=pie(-.050, .080, -.060, 0, -12, 34, 0, .7), manoD=D_((.640, 1.250, .240), (.8, .5, .3), ci=.1, w='T'), **B_((.640, 1.260, .160), (.70, .70, .16), -.10, (.60, 0, .80), w='T', polo=(1.0, -.2, -.5)), feliz=1.0, sonrie=(1, 1), boca=8, viento=0, tela=(.3, 88))
    g = GU(cadera=(.020, -.215, .080), giro=(9, 16, 0), torso=(14, 14, -3), cabeza=(0, -8, 4), pieD=PD(.060, .360, 0, 12), pieI=PI_(-.100, -.240, 0, 40, -34), manoD=D_((.680, 1.200, -.140), (.75, .55, .1), ci=.08), **B_((.200, 1.160, .800), (-.05, .36, .93), -.32, (.98, 0, .10), d=(.55, -.25, .60), polo=(.95, -.55, -.45)), parpadoD=0, parpadoI=0, cejaD=.2, cejaI=.2, sonrie=(1, 1), boca=17, llama=2.4, gorro=(-20, 0))
    s = con(g, cadera=(.018, -.200, .060), boca=8, llama=.8, gorro=(12, 0)); r = GU(cadera=(0, -.125, .010), giro=(5, -4, 0), torso=(8, 2, 0), cabeza=(-2, 0, 6), **B_((.470, 1.080, .560), (.10, .88, .46), -.10), sonrie=(1, .6), parpB=(.4, .4))
    return claves([(0, G0()), (.085, a), (.19, b), (.32, g), (.46, s), (.63, r), (TG, G0())], suma=lambda p, t: p['raiz_g'].__setitem__(1, -360*(1 - suave((t - .075)/.215)) if .075 < t < .29 else 0))
def ataque1_a():
    """El tiro de libro: sube, estira hasta la mejilla, bota el aire y suelta. La mano se le abre como una pluma."""
    a = TIRO(.26, Q=(.070, 1.150, .750), giro=(3, 42, 0), torso=(3, 16, 0)); g = TIRO(.47); s = SUELTA(TIRO(0, Q=(.155, 1.200, .810), alto=(.64, .76, .12)), parpadoD=.8, parpadoI=.8)
    return claves([(0, G0()), (.13, a), (.255, g), (.32, con(g, torso=(0, 24, 0), tensa=.48)), (.40, s), (.55, CARCAJ()), (.70, GU()), (TG, G0())], suma=cuerda_(.32, .56, .71, TG))
def ataque2_a():
    """Una rodilla abajo y el arco acostado: pasa por debajo de lo que venga."""
    q = dict(Q=(.120, 1.010, .820), alto=(.985, .12, .12)); b = dict(cadera=(-.020, -.250, .030), giro=(8, 40, 0), torso=(9, 18, 5), cabeza=(4, 0, -6), pieI=pie(-.050, 0, .350, 0, -4), pieD=pie(.120, 0, -.260, 30, 50))
    a = TIRO(.25, Q=(.060, 1.010, .770), alto=(.88, .44, .15), **{**b, 'cadera': (-.010, -.180, 0)}); g = TIRO(.45, **q, **b); s = SUELTA(TIRO(0, Q=(.120, 1.020, .840), alto=(.985, .12, .12), **b), manoD=D_((.540, 1.200, -.080), (.55, .25, -.80), (0, .3, .9), .06), parpadoD=.8, parpadoI=.8)
    return claves([(0, G0()), (.13, a), (.255, g), (.32, con(g, tensa=.47)), (.41, s), (.56, CARCAJ(cadera=(-.010, -.150, 0))), (.70, GU()), (TG, G0())], suma=cuerda_(.32, .57, .71, TG))
def ataque3_a():
    """El remate: da un paso largo y tira a fondo, con el cuerpo entero detrás de la flecha. La capa le vuela."""
    b = dict(cadera=(0, -.235, .080), giro=(5, 54, 0), torso=(3, 24, 0), cabeza=(3, 0, -6), pieI=pie(-.030, 0, .480, 0, -4), pieD=pie(.110, 0, -.330, 26, 58))
    a = TIRO(.18, Q=(.060, 1.120, .720), giro=(2, 40, 0), torso=(3, 14, 0), cadera=(0, -.040, -.050), pieI=pie(-.030, .150, .240, 0, -4, 18), pieD=pie(.090, 0, -.180, 0, 60), alto=(.55, .82, .14)); g = TIRO(.52, Q=(.165, 1.140, .830), alto=(.74, .67, .05), **b, grune=(.5, .3), cenoD=11, cenoI=11); s = SUELTA(TIRO(0, Q=(.165, 1.150, .855), alto=(.66, .74, .14), **b), z=-.08, boca=5, viento=1.6, parpadoD=.5, parpadoI=.5); c = CARCAJ(cadera=(0, -.190, .030), giro=(6, 42, 0), pieI=pie(-.040, 0, .360, 0, -5), pieD=pie(.100, 0, -.280, 16, 54))
    return claves([(0, G0()), (.13, a), (.24, con(g, tensa=.40)), (.32, g), (.39, s), (.49, con(s, viento=.3, boca=0)), (.60, c), (.71, GU()), (TG, G0())], suma=cuerda_(.32, .60, .72, TG))
def fx_ataque3(t, W, pos): c = ((pos['PieD'] + pos['PieI'])*.5)*V(1, 0, 1); return polvo(t, .30 if CL != 'mago' else .29, c + V(0, .05, .12), 6, .75, .42, base=0, abre=.5)

# ------------------------------------------------------------------------------ sin arma: zarpazos (de todos)
def _zarpazo(l):
    """La garra pasa de arriba abajo y cruza. Ahí se le olvida lo sereno."""
    sg = 1 if l == 'D' else -1; o = 'I' if l == 'D' else 'D'; gd = {'mano' + o: palma(o, (-sg*.300, 1.130, .540), (sg*.15, .80, .58), (sg*.3, -.5, .8), .45, 'T', polo=(1.0, -.9, -.2))}; pp = lambda c, d, n, ci=.38, po=(1.0, .1, -.4): {'mano' + l: palma(l, c, d, n, ci, 'R', polo=po, pulgar=.3)}
    a = GL(cadera=(-sg*.02, -.115, -.040), giro=(0, sg*20 - 10, 0), torso=(-2, sg*20, -sg*5), cabeza=(3, 0, 0), **pp((sg*.620, 1.550, .180), (sg*.10, .85, .50), (0, -.4, 1), po=(1.0, .1, -.5)), **gd, grune=(.5, .5)); g = GL(cadera=(sg*.03, -.160, .095), giro=(8, -10 - sg*14, 0), torso=(11, -sg*20, sg*4), cabeza=(5, 0, 0), pieD=PD(.050, .320, 0, 10), pieI=PI_(-.085, -.220, 0, 40, -32), **pp((sg*.020, 1.080, .790), (-sg*.45, -.35, .80), (-sg*.5, -.75, -.3), .50), **gd, grune=(1, 1), boca=13, cenoD=12, cenoI=12); s = con(g, torso=(11, -sg*24, sg*4), **pp((-sg*.240, .910, .650), (-sg*.80, -.45, .30), (-sg*.3, -.6, -.7), .45), boca=7)
    return a, g, s
def _zarpazos(orden): (a1, g1, s1), (a2, g2, s2) = _zarpazo(orden[0]), _zarpazo(orden[1]); return claves([(0, GL0()), (.075, a1), (.150, g1), (.215, s1), (.385, a2), (.500, g2), (.565, s2), (TG, GL0())])

# ------------------------------------------------------------------------------ cuando le pegan
T_IMP, T_IMF = .42, .72
def _corrida(x=0.0, y=0.0, z=0.0, inc=(0, 0, 0)):
    """El arma de la guardia, corrida: el golpe se le va también a las manos."""
    g = GUARDIA; d = V(x, y, z)
    if ARCO: return tiro(V(*g['Q']) + d, V(*g['fr']) + V(*inc), g['alto'], .02, True)
    return arma(V(*g['Q']) + d, V(*g['eje']) + V(*inc), g['frente'], d=(.42, .1, .90), polo=(1.0, -.70, -.40))
def _impacto():
    """El golpe le da vuelta la cara y se le paran los pelos de un lado; vuelve enseguida."""
    g = GU(**{**dict(cadera=(0, -.125, -.085), giro=(-6, de(-26, -28, 26), 0), torso=(-13, 4, 6), cabeza=(-14, de(16, 16, -16), 11), parpadoD=.85, parpadoI=.65, cenoD=6, cenoI=6, grune=(.8, .4), boca=10, orejaD=(-20, 14, 0), orejaI=(-18, 30, 0), gola=.45, aro=(-10, 8, .015), gorro=(-24, 6), llama=.4), **_corrida(-.030, .030, -.080, (-.05, 0, -.10))})
    return claves([(0, G0()), (.055, g), (.13, con(g, cabeza=(-8, de(12, 12, -12), 8), torso=(-8, 0, 4), gola=.3)), (T_IMP, G0())])
def _impacto_fuerte():
    """De los que duelen: se dobla entero, se le va el aire y sacude la cabeza. La aureola le salta."""
    g = GU(**{**dict(cadera=(0, -.180, -.145), giro=(10, de(-14, -16, 14), 0), torso=(23, 6, 0), cabeza=(-6, 10, 10), parpadoD=-.05, parpadoI=.0, cenoD=-10, cenoI=-10, cejaD=.22, cejaI=.22, grune=(.4, .4), boca=26, lengua=(.5, .2), pupila=.9, orejaD=(-26, 16, 0), orejaI=(-22, 34, 0), pieD=pie(.050, .040, .160, 0, 10), pieI=pie(-.090, 0, -.290, 10, -48), gola=.9, eriza=.8, aro=(16, 6, .110), gorro=(-34, 0), llama=.2), **_corrida(-.020, -.050, -.090, (-.12, 0, .22)), 'manoD': D_((.200, 1.000, .430), (-.75, .35, .55), (0, 0, -1), .2)}); b = GU(**{**dict(cadera=(0, -.125, -.105), torso=(2, 6, 0), cabeza=(8, 0, 0), parpadoD=1, parpadoI=1, grune=(.6, .6), pieD=PD(.050, .170, 0, 10), pieI=pie(-.090, 0, -.290, 6, -48), gola=.4, aro=(6, -8, 0), gorro=(10, 0), llama=.6)})
    if ARCO: b['fle'][:] = (0, 1, 0)
    nf = (lambda p, t: p['fle'].__setitem__(0, 1 - suave(t/.05) + suave((t - .60)/.08))) if ARCO else None
    return claves([(0, G0()), (.075, g), (.17, con(g, torso=(19, 4, 0), cadera=(0, -.17, -.16))), (.34, b), (.56, b), (T_IMF, G0())], suma=junto(niega(.30, .58), nf))
T_ATU = 2.4
def p_aturdido(t):
    """Mareado: los ojos dando vueltas y las estrellas encima. Trata de quedarse digno, con una mano en el arma, y no le sale. La aureola le da vueltas como un plato."""
    T = T_ATU; a = TAU*t/T; s, c = math.sin(a), math.cos(a); p = con(cadera=(0, -.115, 0), giro=(4, -6, 0), torso=(12, 0, 0), cabeza=(10, 0, 0), parpadoD=.42, parpadoI=.18, cenoD=-6, cenoI=-12, sonrie=(-.3, .3), boca=11, lengua=(.9, .6), orejaD=(8, 30, 0), orejaI=(6, 34, -18), pieD=pie(.090, 0, .100, 0, 20), pieI=pie(-.090, 0, -.090, 0, -24), colaF=(0, .7, 0, 0), cola=(0, 0, 0), pupila=.4)
    mas(p, cadera=(.055*s, .012*c, .020*c), giro=(2*c, 6*s, 4*s), torso=(3*c, 5*s, -7*math.sin(a - .4)), cabeza=(6*math.cos(a - .6), 10*math.sin(a - .5), 11*math.sin(a - .7)), mirada=(11*math.cos(2*a), 8*math.sin(2*a)), aro=(9*math.cos(2*a), 9*math.sin(2*a), .02), gorro=(0, 14*math.sin(a - 1))); p['manoD'][:] = D_((.560 + .06*s, 1.330, .260 + .05*c), (.40, .80, .30), (-.2, -.4, .9), .25, polo=(1.0, -.4, -.4)); p['manoI'][:] = arma(V(*PLANTADO['Q']) + V(.045*s, 0, .012*c), V(*PLANTADO['eje']) + V(.050*s, 0, .02*c), PLANTADO['fr'], ug=.02, uq=-TA, d=(.45, 0, 1))['manoI']
    return p
def fx_aturdido(t, W, pos): c = en_cab(W, pos, 0, .62, -.02); return {f'Estrella{i}': (c + V(.50*math.cos(g), .045*math.sin(3*g), .50*math.sin(g)), ry(-g*2) @ rx(.2), .95 + .15*math.sin(2*g)) for i in range(5) for g in (TAU*(t*1.25/T_ATU*1.0*2/2.5 + i/5),)}
T_CAE, T_CAI, T_LEV = 1.05, 3.6, 1.30
EN_PISO = (1, -1.020, .090, -.100, -.30, .105, .95, .95, 0, .30)                                                          # el arma tirada en el suelo, a su derecha
def TUMBADO(**k): return con(**{**dict(raiz=(0, 0, 0), raiz_g=(0, 0, 0), cadera=(0, -.500, -.050), giro=(-80, 0, -14), torso=(8, 14, 4), cabeza=(-64, -14, 0), parpadoD=1, parpadoI=1, sonrie=(-.2, .2), boca=12, lengua=(1.0, 1.0), pieD=pie(.150, .040, .560, 0, 34, -78), pieI=pie(-.130, .020, .600, 0, -30, -84), manoD=palma('D', (.800, .150, -.420), (.92, 0, -.35), (0, 1, 0), .30, polo=(.6, 1, 0)), manoI=palma('I', (-.700, .140, -.620), (-.70, 0, -.70), (0, 1, 0), .35, polo=(.6, 1, 0)), espL=EN_PISO, dosm=(0, .15, 0, 0, 1), orejaD=(0, 26, 0), orejaI=(0, 34, -10), colaF=(0, 1, 0, 0), cola=(0, -75, 0), tela=(.2, 88), llama=.12, aro=(-26, 10, 0)), **k})
def _cae():
    """Le fallan las piernas, el arma se le va de la mano y cae de espaldas. Las velas se le apagan."""
    a = con(cadera=(0, -.180, -.105), giro=(-10, -14, 0), torso=(-19, -6, -8), cabeza=(-20, -12, -13), espL=(0, -1.140, .760, .000, -.30, .40, .86, .90, .1, .35), parpadoD=-.05, parpadoI=-.05, cenoD=-12, cenoI=-12, cejaD=.24, cejaI=.24, boca=22, pupila=1, manoD=D_((.760, 1.360, .180), (.7, .6, .3), (0, 0, 1), .1), **{k: v for k, v in B_((.640, 1.180, .220), (.42, .86, -.18), 0, (.80, 0, .60)).items() if k != 'espL'}, aro=(-14, 6, .06), gorro=(-26, 0), llama=.6)
    b = con(TUMBADO(), cadera=(0, -.390, -.160), giro=(-44, 0, 6), torso=(8, 0, 4), cabeza=(-14, 6, 6), parpadoD=.30, parpadoI=.30, cenoD=-14, cenoI=-14, boca=16, lengua=(.2, 0), pieD=pie(.110, 0, .380, 0, 26, -20), pieI=pie(-.110, 0, .300, 0, -26, -10), manoD=palma('D', (.820, .760, .200), (.9, .2, .3), (0, -1, 0), .1), manoI=palma('I', (-.820, .740, .060), (-.9, .2, .3), (0, -1, 0), .2), espL=(1, -1.140, .760, .000, -.30, .40, .86, .90, .1, .35), llama=.4); d = TUMBADO(); r = con(d, cadera=(0, -.470, -.050), giro=(-76, 0, -6), cabeza=(-50, -14, 0), pieD=pie(.150, .140, .540, 0, 34, -60), pieI=pie(-.130, .110, .580, 0, -30, -66), espL=(1, -1.020, .130, -.100, -.30, .08, .95, .95, 0, .30))
    return claves([(0, G0() if False else con()), (.10, a), (.26, con(a, cadera=(.04, -.290, -.120), torso=(-14, 0, 4), cabeza=(-6, 6, 8), boca=12, colaF=(0, .75, 0, 0), cola=(0, -58, 0))), (.42, b), (.58, con(d, cabeza=(-70, -14, 0))), (.70, r), (.84, d), (T_CAE, d)])
def fx_cae(t, W, pos): return junta(polvo(t, .56, V(-.30, .05, -.60), 4, .9, .5, base=0, abre=.6), polvo(t, .56, V(-.70, .05, .30), 4, .9, .5, base=4, abre=.6))
def p_caido(t):
    T = T_CAI; b = aire(t, T/2); p = TUMBADO(); mas(p, respira=1.6*b, torso=(-1.2*b, 0, 0), cola=(0, -3*seno(t, T), -14*campana(t, 1.9, .3)), orejaD=(0, 0, 14*campana(t, 2.6, .12))); return p
def fx_caido(t, W, pos): c = en_cab(W, pos, 0, .10, .40) + V(0, .36, .10); return {f'Estrella{i}': (c + V(.32*math.cos(g), .035*math.sin(3*g), .32*math.sin(g)), ry(-g*2), .80 + .12*math.sin(2*g)) for i in range(4) for g in (TAU*(t/T_CAI + i/4),)}
def _levanta():
    """Se sienta, se acomoda la aureola, busca el arma a tientas, se apoya en ella y se para sacudiéndose."""
    d = TUMBADO(); a = con(d, cadera=(0, -.560, -.060), giro=(-28, 0, 0), torso=(20, 0, 0), cabeza=(6, -8, 0), parpadoD=.50, parpadoI=.60, boca=4, lengua=(0, 0), sonrie=(-.3, -.3), manoD=palma('D', (.440, 1.560, .160), (-.45, .85, .10), (-.8, -.2, .4), .30, 'T', polo=(1.0, .3, -.2)), manoI=palma('I', (-.700, .260, .000), (-.6, -.4, .5), (0, -1, 0), .2, polo=(1.0, -.1, -.3)), pieD=pie(.110, 0, .420, 0, 26, -30), pieI=pie(-.110, 0, .180, 0, -26), espL=(1, -.850, .100, .040, -.30, .10, .95, .95, 0, .30), aro=(-8, 6, .02), llama=.5, colaF=(0, .80, 0, 0), cola=(0, -60, 0))
    q = QUIETA()['espL']; b = con(cadera=(0, -.330, 0), giro=(18, 0, 0), torso=(20, 0, 0), cabeza=(4, 0, 0), manoD=D_((.300, .700, .400), (-.2, -.5, .8), (0, -1, 0), .2), parpadoD=1, parpadoI=1, pieD=pie(.090, 0, .220, 0, 24), pieI=pie(-.090, 0, -.060, 0, -24), llama=.8); c = con(cadera=(0, -.040, 0), torso=(-3, 0, 0), parpadoD=1, parpadoI=1)
    def pone(p, t):                                                                                                    # el arma se para sola justo antes de que se apoye
        k = suave((t - .24)/.26); w = 1 - suave((t - .46)/.12); x = mz(np.array(p['espL'][1:4]) if t < .24 else np.array([-.850, .100, .040]), np.array(q[1:4]), k); ax = uni(mz(np.array([-.30, .10, .95]), np.array(q[4:7]), k)) if t > .20 else np.array(p['espL'][4:7]); fr = mz(np.array([.95, 0, .30]), np.array(q[7:10]), k)
        if t > .20: p['espL'][:] = (w, *x, *ax, *fr)
    return claves([(0, d), (.26, a), (.48, b), (.76, c), (1.05, con(cabeza=(-3, 0, 0), sonrie=(.2, .2)))] + [(T_LEV, P0())], suma=junto(niega(.66, 1.02, 22, 6.2), pone))
T_HER = 2.4
def p_herido(t):
    """Con poca vida: encorvado sobre el arma, la otra mano en las costillas. Las velas, chiquitas."""
    T = T_HER; b = aire(t, T/2); s = seno(t, T); p = con(cadera=(-.010, -.145, -.020), giro=(10, -4, 0), torso=(19, 4, -3), cabeza=(8, 0, -5), parpadoD=.36, parpadoI=.44, cenoD=-8, cenoI=-10, sonrie=(-.5, -.6), boca=9, lengua=(.35, .25), orejaD=(12, 26, 0), orejaI=(12, 38, -16), pieD=pie(.080, 0, .070, 0, 24), pieI=pie(-.080, 0, -.120, 0, -24), manoD=palma('D', V(.090, .990, .320), (-.90, .15, .15), (-.15, 0, -1), .20, 'T', polo=(1.0, -.5, -.1)), colaF=(0, .85, 0, 0), llama=.45, aro=(8, -7, -.010), gorro=(16, 8), **plantado(.060, .100, eje=(-.12, .97, -.02), ug=.03, d=(.35, 0, 1)))
    mas(p, cadera=(0, -.022*b, 0), torso=(-5.5*b, 0, .8*s), cabeza=(-4*b, 1.5*s, 1.2*s), boca=5*b, respira=2.6*b, cola=(0, 4*s, 0), parpadoD=.6*parpadeo(t, 1.7), parpadoI=.6*parpadeo(t, 1.7), llama=.10*math.sin(TAU*t/T*3)); return p
T_VIC = 2.2
def _victoria():
    """Subió de nivel: el arma al cielo, un brinco, y por un segundo parece un ángel de verdad."""
    ar = lambda c, e, **k: arma(np.array(c, float)*_e, np.array(e, float)*_e, (.95, 0, .30), polo=(1.0, 0, -.35), **k); a = con(cadera=(0, -.190, 0), giro=(10, 0, 0), torso=(16, 0, 0), cabeza=(6, 0, 0), **ar((.480, 1.020, .400), (.10, .97, .20)), manoD=PU_D((.420, .960, .460), (-.2, .6, .5), (.2, -.1, .95)), sonrie=(.8, .8), parpadoD=.6, parpadoI=.6)
    g = con(raiz=(0, .130, 0), cadera=(0, .040, 0), giro=(-4, 0, 0), torso=(-11, 0, 0), cabeza=(-17, 0, 0), boca=26, sonrie=(1, 1), feliz=1.0, **ar((.560, 1.700, .180), (.34, .94, .05)), manoD=D_((.600, 1.700, .160), (.35, .93, .10), (0, .1, 1), .04, polo=(1.0, -.1, -.3)), pieD=pie(.090, .080, .060, 0, 24, 30), pieI=pie(-.090, .040, -.060, 0, -24, 40), colaF=(1, 0, 0, 0), alas=(38, .35), alaz=(1, 12), llama=2.0, aro=(0, 0, .050), gorro=(-26, 0)); h = con(g, raiz=(0, 0, 0), cadera=(0, -.075, 0), pieD=pie(.100, 0, .070, 0, 24), pieI=pie(-.100, 0, -.060, 0, -24), cabeza=(-13, 0, 6), boca=16, alaz=(1, -9)); k_ = con(h, cadera=(0, -.030, 0), cabeza=(-13, 0, -6), alaz=(1, 13))
    return claves([(0, P0()), (.20, a), (.38, g), (.58, h), (.78, k_), (.96, h), (1.16, k_), (1.44, con(h, boca=6, alaz=(1, 6))), (1.82, con(sonrie=(1, .8), cabeza=(-6, 0, 4), alas=(16, .06), alaz=(.0, 0), parpB=(.5, .5))), (T_VIC, P0())])
def fx_victoria(t, W, pos):
    """Plumas de luz: suben de golpe y bajan planeando."""
    d = {}; az = random.Random(9)
    for i in range(6):
        g, r = TAU*i/6 + .3, az.uniform(.75, 1.05); u = (t - .40 - .03*i)/1.25
        if 0 < u < 1: q = 1 - (1 - min(1, u*2.2))**2; d[f'Estrella{i}'] = (V(math.cos(g)*r*q, 1.55 + .75*q + .35*math.sin(g) - .55*u*u, math.sin(g)*r*q), ry(3*u + g), 1.5*nace(u, .12, .35))
    return d

SALE.update({suyo(n): ((.32,), de('estrella', 'chispa', 'flecha')) for n in ('Ataque1', 'Ataque2', 'Ataque3')})
def clips():
    GG, KK, II, T = ('G', 'G'), ('K', 'K'), ('I', 'I'), 'todos'; A_ = de((ataque1_c, ataque2_c, ataque3_c), (ataque1_m, ataque2_m, ataque3_m), (ataque1_a, ataque2_a, ataque3_a)); L = [(suyo(f'Ataque{i + 1}'), TG, f(), fx_ataque3 if i == 2 else None, 60, GG, CL) for i, f in enumerate(A_)] + [(suyo('Impacto'), T_IMP, _impacto(), None, 60, GG, CL), (suyo('Impacto_fuerte'), T_IMF, _impacto_fuerte(), None, 60, GG, CL)]
    if CL != 'clerigo': return L
    return L + [('Zarpazo1', TG, _zarpazos('DI'), None, 60, KK, T), ('Zarpazo2', TG, _zarpazos('ID'), None, 60, KK, T), ('Aturdido_loop', T_ATU, p_aturdido, fx_aturdido, 30, '-', T), ('Cae', T_CAE, _cae(), fx_cae, 60, ('I', '-'), T), ('Caido_loop', T_CAI, p_caido, fx_caido, 30, '-', T), ('Levanta', T_LEV, _levanta(), None, 30, ('-', 'I'), T), ('Herido_loop', T_HER, p_herido, None, 30, '-', T), ('Victoria', T_VIC, _victoria(), fx_victoria, 30, II, T)]
