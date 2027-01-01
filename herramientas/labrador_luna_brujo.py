"""El Labrador de Brujo: se comió un pedazo de luna y desde entonces le salen hechizos por la boca.

Las quince habilidades son las de todos los brujos; cómo las hace, solo él: eructa el orbe, escarba las garras, aspira el vacío, se come la luna para que haya eclipse, arranca con
los dientes la página de la maldición, sella el piso de un sentón y llama a la manada golpeando la luna como quien avisa que está la comida.
La magia sale a los 0,18 o 0,20 s; Garras del abismo a los 0,35; Mirada de piedra a los 0,25; Eclipse a los 0,40; Maldición ancestral a los 0,50 (habilidades.json).
"""
from labrador_luna_clips import *
import labrador_luna_clips as C
from labrador_luna_pelea import migas, hojas, al_suelo, en_bas, FUERZA
Z3 = V(0, 0, 1); PLANO = rx(math.radians(90))
MAGIA = dict(boca=6, lengua=(0, 0), sonrie=(0, 0), cenoD=12, cenoI=12, cejaD=-.02, cejaI=-.02, parpadoD=.18, parpadoI=.18, pupila=1.0, grune=(0, 0), alza=(0, 0), relame=(0, 0))
RICO = dict(boca=0, sonrie=(1, 1), cenoD=-6, cenoI=-6, cejaD=.07, cejaI=.07, parpadoD=.10, parpadoI=.10, pupila=1.0, grune=(0, 0))
def boca_(W, pos, z=.52, y=-.17): return en_cab(W, pos, 0, y, z)
def DP(**k): return dict(polo=(1.0, -.5, -.3), **k)
def mano_d(c, d, n, cierra=.12, w='R', polo=(1.0, -.5, -.3)): return palma('D', c, d, n, cierra, w, polo=polo)
def ondas(t, t0, c, n=2, R_=I3, e0=.5, e1=4.5, dura=.45, cada=.07, base=0):
    """Anillos mordidos que se abren desde c. R_: hacia dónde miran."""
    d = {}
    for i in range(n):
        u = (t - t0 - cada*i)/dura
        if 0 < u < 1: d[f'AroL{(base + i) % 3}'] = (np.asarray(c, float), R_ @ rz(2.1*i + .8*u), (e0 + (e1 - e0)*(1 - (1 - u)**2))*min(1, (1 - u)/.35))
    return d
def brilla(t, t0, c, e=1.8, dura=.22, i=0): u = (t - t0)/dura; return {f'Destello{i}': (np.asarray(c, float), rz(2.0*u + i), e*nace(u, .25, .6))} if 0 < u < 1 else {}
def vuelan(t, t0, c, hacia, n=5, r=1.0, dura=.55, abre=.3, base=0, e=1.0, nom='Miga', hay=8, cae=0.0):
    d = {}; h = np.asarray(hacia, float); az = random.Random(7 + base)
    for i in range(n):
        u = (t - t0 - .018*i)/dura; v = h + V(az.uniform(-1, 1), az.uniform(-.6, 1), az.uniform(-.4, .4))*abre
        if 0 < u < 1: d[f'{nom}{(base + i) % hay}'] = (np.asarray(c, float) + v*r*(1 - (1 - u)**1.6) - Y1*cae*u*u, ry(5*u + i) @ rx(3*u), e*nace(u, .10, .30))
    return d
def _vuelve(k=.0): return GU(cadera=(0, -.125, 0))

# ------------------------------------------------------------------------------ mientras conjura
T_CAN = 1.20
def p_canta(t):
    """Conjura con la boca llena: se echa miguitas de luna, mastica el hechizo y la luna del báculo cada vez brilla más."""
    T = T_CAN; a = TAU*t/T; w = math.sin(a); m_ = math.sin(4*a); k = .5 - .5*math.cos(2*a); p = GU(cadera=(0, -.085, 0), giro=(4, -10, 0), torso=(4, -4, 0), cabeza=(4, 8, 4), viento=.9, **espada((-.480, 1.060, .430), (-.16, .97, .12), (.2, 0, 1), polo=(1.0, -.4, -.5)), **MAGIA)
    p['manoD'][:] = mano_d((.215, 1.300 + .055*k, .650 - .020*k), (-.60, .62, .30), (-.55, .35, -.70), .45, 'C', (1.0, -.6, -.05)); mas(p, infla=.35 + .30*m_, boca=-5 + 6*max(0, -m_)*.6, cabeza=(2.0*w - 3*k, 0, 2.6*math.sin(2*a)), torso=(1.2*w, 0, .8*w), cadera=(.010*w, .010*k, 0), sonrie=(.4, .4), falda=.06 + .05*w, cola=(4*w, 12*math.sin(2*a), 8*math.sin(2*a - .8)), parpadoD=.30*k, parpadoI=.30*k, gola=.04); return p
def fx_canta(t, W, pos):
    b = boca_(W, pos, .50); d = {}; L = en_bas(W, pos, 1.05)
    for i in range(6): u = (t/T_CAN + i/6) % 1.0; g = TAU*(i/6) + 4.2*u; r = .62*(1 - u)**.7; d[f'Miga{i}'] = (b + V(math.cos(g)*r, .10*math.sin(g*1.5 + i) + .06*(1 - u), .16 + math.sin(g)*r*.45), ry(g) @ rx(3*u), 1.05*nace(u, .18, .14))
    return d

# ------------------------------------------------------------------------------ Sombra
T_ORB = .95
def _orbe():
    """Le sube desde la panza: se le inflan los cachetes, abre la boca y ¡brrrp! sale el orbe. Perdón."""
    a = GU(cadera=(0, -.160, -.060), giro=(2, -8, 0), torso=(-6, -4, 0), cabeza=(-4, 8, 0), infla=1.0, manoD=panza(0, .03, .02, 'R'), **{**MAGIA, 'boca': 0, 'parpadoD': .85, 'parpadoI': .85}); g = GU(cadera=(0, -.170, .100), giro=(10, 0, 0), torso=(18, 0, 0), cabeza=(-12, 0, 0), asoma=(.080, .010), pieD=pie(.085, 0, .290, 0, 14), pieI=pie(-.105, 0, -.185, 20, -36), gola=.16, falda=.2, manoD=mano_d((.500, .980, .200), (.3, -.3, .9), (-.2, -.9, 0), .3, 'T', (1.0, .2, -.6)), **{**MAGIA, 'boca': 32, 'parpadoD': .6, 'parpadoI': .6})
    q = GU(cadera=(0, -.110, .010), torso=(3, 0, 0), cabeza=(6, 10, 0), manoD=mano_d((.060, 1.400, .720), (-.72, .60, .10), (0, -.1, -1), .15, 'C', (1.0, -.6, 0)), **{**RICO, 'rubor': .8, 'cejaD': .12, 'cejaI': .12, 'sonrie': (-.3, -.3), 'parpadoD': 0, 'parpadoI': 0}); return claves([(0, G0()), (.090, a), (.130, a), (.185, g), (.300, con(g, boca=22)), (.480, q), (.700, q), (T_ORB, G0())])
def fx_orbe(t, W, pos):
    b = boca_(W, pos, .66); f = fijo('orb', t, .19, b); u = t/.185; d = {'OrbeG': (b, rz(6*t) @ rx(2*t), 1.15*suave((u - .55)/.45))} if .55 < u < 1 else {}; return junta(d, ondas(t, .182, f, 2, I3, .5, 3.6, .36), vuelan(t, .184, f, (0, .05, .9), 6, .8, .45, .5), brilla(t, .180, f, 2.0))
T_GAR = 1.15
def _garras():
    """Escarba como si hubiera enterrado algo ahí. Tres paladas… y lo que estaba abajo sale antes que él, con las garras por delante."""
    PL = espada((-.640, .960, .060), (-.42, .88, -.18), (.3, 0, 1), polo=(1.0, 0, -.7)); P = lambda y, z, **k: GU(cadera=(0, -.330, -.010), giro=(18, 6, 0), torso=(30, 6, 0), cabeza=(-14, -6, 0), pieD=pie(.130, 0, .190, 0, 24), pieI=pie(-.130, 0, -.160, 16, -34), **{**dict(manoD=mano_d((.170, y, z), (0, -.75, .65) if y < .3 else (0, -.9, .1), (0, -.55, -.85), .45, 'R', (1.0, .25, -.5))), **PL, **MAGIA, 'boca': 12, 'lengua': (.4, .2)}, **k)
    a = P(.420, .700); b = P(.085, .560); c = P(.300, .190); h = GU(cadera=(0, -.090, -.060), giro=(-4, 0, 0), torso=(-10, 0, 0), cabeza=(2, 0, 0), pieD=pie(.110, 0, .200, 0, 20), manoD=mano_d((.330, 1.380, .560), (.05, .90, .35), (0, .4, -.9), .55, 'T', (1.0, -.2, -.3)), **{**MAGIA, 'boca': 22}, gola=.16, falda=.35, **PL)
    return claves([(0, G0()), (.070, a), (.120, b), (.165, c), (.215, a), (.260, b), (.300, c), (.370, h), (.600, con(h, boca=5, falda=.1)), (.880, _vuelve()), (T_GAR, G0())])
def fx_garras(t, W, pos):
    c = V(.10, .05, .62); q = V(0, .05, .95); return junta(*[vuelan(t, t0, c, (0, .55, -.75), 3, .85, .42, .35, 3*i, 1.1, 'Tierra', 6, .5) for i, t0 in enumerate((.125, .265))], polvo(t, .352, q, 6, .9, .45, base=0, abre=.55), {f'Brote{i}': (q + V((-.26, .04, .28)[i], -.10, (-.05, .22, .05)[i]), ry(.5*i) @ rx(.25), 1.5*nace((t - .345 - .03*i)/.60, .12, .35)) for i in range(3) if 0 < (t - .345 - .03*i)/.60 < 1}, ondas(t, .350, q, 2, PLANO, .6, 4.6, .42))
T_RAY = 1.05
def _rayo():
    """Agarra el báculo con las dos patas, lo clava delante, abre la boca y sale la luna que se comió. Toda junta y en línea recta."""
    PL = lambda y, z: espada((-.300, y, z), (-.10, 1, -.06), (0, 0, 1), u2=-.24, d=(.5, 0, .85), d2=(-.5, 0, .85), polo=(1.0, -.3, -.5), polo2=(1.0, -.4, -.4)); a = GU(cadera=(0, -.130, -.060), giro=(-2, -6, 0), torso=(-8, -2, 0), cabeza=(-10, 6, 0), infla=.9, **PL(1.060, .590), **{**MAGIA, 'boca': 0, 'parpadoD': .7, 'parpadoI': .7}); g = GU(cadera=(0, -.200, .080), giro=(12, 0, 0), torso=(20, 0, 0), cabeza=(-15, 0, 0), asoma=(.090, 0), pieD=pie(.100, 0, .310, 0, 16), pieI=pie(-.115, 0, -.215, 22, -38), gola=.16, falda=.4, viento=1.4, **PL(1.000, .640), **{**MAGIA, 'boca': 38, 'parpadoD': .15, 'parpadoI': .15, 'cenoD': 18, 'cenoI': 18})
    h = con(g, raiz=(0, 0, -.060))
    def suma(p, t): k = tramo(t, .19, .58, .03, .08); mas(p, cabeza=(.9*k*math.sin(TAU*t*21), 0, .8*k*math.sin(TAU*t*17)), orejaD=(0, -40*k, 0), orejaI=(0, -40*k, 0), boca=2*k*math.sin(TAU*t*19))
    return claves([(0, G0()), (.120, a), (.185, g), (.300, h), (.580, con(h, boca=30)), (.700, con(h, boca=4, cabeza=(-4, 0, 0), asoma=(0, 0))), (T_RAY, G0())], suma=suma)
def fx_rayo(t, W, pos): b = boca_(W, pos, .66); f = fijo('ray', t, .19, b); return junta(ondas(t, .182, f, 3, I3, .4, 3.8, .34, .09), vuelan(t, .186, f, (0, 0, 1.3), 8, 1.1, .42, .35), brilla(t, .182, b, 2.6, .44), polvo(t, .20, V(0, .05, -.05), 4, .8, .40, base=0, abre=.4))
T_VAC = 1.35
def _vacio():
    """Tiene tanta hambre que aspira: abre la boca y todo lo que hay cerca empieza a irse hacia él. Después se golpea la guata, conforme."""
    a = GU(cadera=(0, -.060, -.060), giro=(-4, 0, 0), torso=(-10, 0, 0), cabeza=(-6, 4, 0), **{**MAGIA, 'boca': 4}); g = GU(cadera=(0, -.170, .060), giro=(8, 0, 0), torso=(10, 0, 0), cabeza=(-10, 0, 0), asoma=(.070, .010), pieD=pie(.110, 0, .250, 0, 18), pieI=pie(-.120, 0, -.190, 10, -38), manoD=mano_d((.560, 1.120, .420), (.45, .35, .80), (-.6, .1, .6), .25, 'R', (1.0, -.1, -.5)), viento=-1.2, falda=.15, **{**MAGIA, 'boca': 36, 'lengua': (-.3, 0), 'parpadoD': -.02, 'parpadoI': -.02})
    l = GU(cadera=(0, -.090, -.010), giro=(-2, 0, 0), torso=(-8, 0, 0), cabeza=(0, 0, 0), infla=1.0, manoD=panza(0, .02, .05, 'R'), respira=2.5, **{**RICO, 'boca': 0}); m_ = con(l, infla=.2, feliz=1.0, boca=5)
    def suma(p, t): k = tramo(t, .20, .68, .04, .05); q = tramo(t, .80, 1.12, .04, .06); mas(p, cabeza=(0, 0, 1.0*k*math.sin(TAU*t*15)), orejaD=(0, 0, 30*k), orejaI=(0, 0, 30*k), respira=3.0*suave((t - .2)/.45)*(1 - suave((t - .9)/.3)), manoD=mm(0, 0, .030*q*math.sin(TAU*t*6)))
    return claves([(0, G0()), (.100, a), (.200, g), (.660, con(g, cabeza=(-14, 0, 0), torso=(6, 0, 0))), (.740, l), (.840, m_), (1.080, m_), (T_VAC, G0())], suma=suma)
def fx_vacio(t, W, pos):
    b = boca_(W, pos, .60); d = {}; k = tramo(t, .16, .68, .05, .06)
    if k > .02:
        for i in range(8): u = (t*1.9 + i/8) % 1.0; g = TAU*(i*.381) + 1.6*u; r = 1.05*(1 - u); d[f'Sombrita{i}'] = (b + V(math.cos(g)*r, .75*math.sin(g)*r, 1.35*(1 - u)), rz(g + 4*u) @ ry(g), (1.0 - .45*u)*nace(u, .15, .10)*k)
        for i in range(3): u = (t*2.2 + i/3) % 1.0; d[f'AroL{i}'] = (b + V(0, 0, .95*(1 - u)), rz(2.1*i + 5*u), (3.4*(1 - u) + .3)*min(1, u*5)*k)
    return d
T_ECL = 1.80
def _eclipse():
    """Muestra la luna en alto con las dos patas, se estira entero… y se la come de un mordisco. De ahí la oscuridad. Mastica contento mientras todos gritan."""
    ar = lambda y, z, x=-.300: espada((x, y, z), (.02, 1, .10), (0, 0, 1), d=(.35, .2, .9), polo=(1.0, .1, -.3)); a = GU(cadera=(0, -.200, 0), giro=(10, 0, 0), torso=(14, 0, 0), cabeza=(4, -6, 0), manoD=mano_d((.260, 1.040, .560), (-.2, .5, .8), (-.5, .6, -.3), .3, 'R'), **ar(.960, .500, -.420), **{**MAGIA, 'parpadoD': .5, 'parpadoI': .5})
    u_ = GU(raiz=(0, .070, 0), cadera=(0, .040, 0), giro=(-3, 0, 0), torso=(-12, 0, 0), cabeza=(-34, 0, 0), asoma=(.020, .030), pieD=pie(.060, .060, .050, 0, 14, 44, 0, .7), pieI=pie(-.060, .050, -.060, 0, -14, 50, 0, .7), manoD=mano_d((.380, 1.960, .420), (-.20, .92, .20), (-.7, -.2, .3), .25, 'T', (1.0, .1, -.2)), **ar(1.420, .330, -.560), gola=.16, falda=.4, **{**MAGIA, 'boca': 38, 'alza': (1, 1), 'parpadoD': -.08, 'parpadoI': -.08}); g = con(u_, raiz=(0, .130, 0), cabeza=(-26, 0, 0), asoma=(.060, .050), boca=0, parpadoD=.95, parpadoI=.95)
    l = GU(cadera=(0, -.110, 0), giro=(0, 0, 0), torso=(-4, 0, 0), cabeza=(-4, 0, 3), infla=.9, manoD=panza(0, 0, .02, 'R'), **ar(1.000, .440, -.480), viento=1.0, **{**RICO, 'parpadoD': .6, 'parpadoI': .6, 'feliz': 1.0})
    def suma(p, t): k = tramo(t, .62, 1.40, .06, .10); mas(p, boca=5*k*max(0, math.sin(TAU*t*3.4)), infla=-.25*k*(.5 + .5*math.sin(TAU*t*3.4)), cabeza=(0, 0, 3*k*math.sin(TAU*t*1.7)))
    return claves([(0, G0()), (.140, a), (.200, a), (.330, u_), (.400, g), (.520, con(g, raiz=(0, .05, 0))), (.680, l), (1.420, l), (T_ECL, G0())], suma=suma)
def fx_eclipse(t, W, pos):
    d = {}; c = V(0, 2.75, .62); u = (t - .10)/.30
    if 0 < u < 1: d['LunaG'] = (c + V(0, .25*(1 - suave(u)), 0), rz(.2), 2.1*suave(u*1.8))
    return junta(d, migas(t, .398, c, 8, 1.1, .85, alto=.25, e=1.5), ondas(t, .400, c, 3, I3, 1.0, 9.0, .60, .10), brilla(t, .395, c, 3.0, .26))

# ------------------------------------------------------------------------------ Maldiciones
T_PUL = 1.10
def _pulgas():
    """Se sacude entero, como recién salido del agua. Las pulgas salen disparadas; él queda con una sola, la regalona."""
    a = GU(cadera=(0, -.170, 0), giro=(12, 0, 0), torso=(18, 0, 0), cabeza=(8, 0, 0), **{**MAGIA, 'parpadoD': .9, 'parpadoI': .9, 'boca': 3}); g = GU(cadera=(0, -.140, .020), giro=(10, 0, 0), torso=(14, 0, 0), cabeza=(2, 0, 0), manoD=mano_d((.600, .900, .300), (.3, -.4, .8), (-.2, -.9, 0), .3, 'T', (1.0, 0, -.6)), **{**MAGIA, 'parpadoD': .9, 'parpadoI': .9, 'boca': 7, 'lengua': (.5, .2), 'sonrie': (.6, .6)}); r = GU(cadera=(.010, -.100, 0), cabeza=(6, -6, -16), manoD=mano_d((.270, 1.600, .100), (-.70, .35, -.20), (-.5, -.6, -.5), .45, 'T', (1.0, .2, -.2)), **{**RICO, 'parpadoD': .9, 'parpadoI': .4, 'boca': 5})
    def suma(p, t): k = tramo(t, .05, .50, .05, .12); w = math.sin(TAU*t*9.5); v = math.sin(TAU*t*9.5 - .9); q = tramo(t, .66, .90, .05, .06); mas(p, torso=(0, 13*k*w, 5*k*w), cabeza=(0, 15*k*v, 15*k*v), giro=(0, 7*k*w, 0), orejaD=(0, -46*k - 20*k*v, 0), orejaI=(0, -46*k + 20*k*v, 0), cola=(0, 30*k*v, 20*k*w), falda=.35*k, manoD=mm(0, .020*q*math.sin(TAU*t*18), 0))
    return claves([(0, G0()), (.060, a), (.180, g), (.480, g), (.660, r), (.880, r), (T_PUL, G0())], suma=suma)
def fx_pulgas(t, W, pos): c = V(0, 1.15, .35); return junta(vuelan(t, .190, c, (0, .15, 1.15), 5, 1.25, .60, .55, 0, 1.9, 'PulgaG', 5, .35), vuelan(t, .120, c, (0, .3, 0), 8, .9, .45, .9, 0, .8, 'Miga', 8, .5))
T_MIR = 1.25
def _mirada():
    """La mirada de debajo de la mesa: las dos patitas juntas, las orejas caídas y los ojos enormes. Nadie ha podido moverse con eso."""
    a = GU(cadera=(0, -.090, -.030), cabeza=(14, 2, 0), **{**MAGIA, 'parpadoD': 1, 'parpadoI': 1}); CO = dict(espL=BAS)
    g = GU(cadera=(0, -.300, .050), giro=(8, 0, 0), torso=(4, 0, 0), cabeza=(-14, 0, 11), pieD=pie(.110, 0, .190, 0, 22), pieI=pie(-.120, 0, -.140, 20, -30), manoD=mano_d((.085, 1.080, .560), (-.05, -.35, .94), (0, -1, -.3), .65, 'T', (1.0, -.9, -.3)), **{**MAGIA, 'boca': 0, 'parpadoD': -.14, 'parpadoI': -.14, 'cejaD': .16, 'cejaI': .16, 'cenoD': -18, 'cenoI': -18, 'sonrie': (-.55, -.55), 'rubor': .8}); g['espL'][:] = BAS; g['manoI'][:] = palma('I', (-.085, 1.080, .560), (.05, -.35, .94), (0, -1, -.3), .65, 'T', polo=(1.0, -.9, -.3))
    def suma(p, t): k = tramo(t, .26, .80, .05, .08); mas(p, manoD=mm(0, .010*k*math.sin(TAU*t*9), 0), manoI=mm(0, .010*k*math.sin(TAU*t*9), 0), cola=(-6*k, 26*k*math.sin(TAU*t*3.2), 0), cabeza=(0, 0, 2*k*math.sin(TAU*t*2)))
    return claves([(0, G0()), (.090, a), (.240, g), (.820, g), (1.000, GU(cadera=(0, -.140, 0), **RICO)), (T_MIR, G0())], suma=suma)
def fx_mirada(t, W, pos):
    d = {}; k = tramo(t, .22, .78, .06, .10)
    if k > .02: [d.__setitem__(f'Destello{i}', (en_cab(W, pos, sg*.300, .200, .30), rz(sg*2.4*t + i), (.55 + .15*math.sin(TAU*t*3 + i))*k)) for i, sg in enumerate((1, -1))]
    return junta(d, ondas(t, .245, en_cab(W, pos, 0, .02, .55), 3, I3, .4, 3.6, .42, .11), {'Corazon0': (en_cab(W, pos, .18, .30, .55) + V(0, .3*u, .9*u), ry(.5*math.sin(6*u)), 1.1*nace(u, .15, .3)) for u in ((t - .26)/.7,) if 0 < u < 1})
T_MAL = 1.02
def _mal_ojo():
    """Cierra un ojo y mira por el mordisco de la luna, como por una cerradura. Del otro lado, algo lo mira a uno."""
    a = GU(cadera=(0, -.110, -.040), giro=(2, -20, 0), torso=(4, -10, 0), cabeza=(4, 26, -6), **espada((-.400, .960, .300), (-.10, .98, .16), (.1, 0, 1), polo=(1.0, -.3, -.5)), **{**MAGIA, 'parpadoI': .98}); g = GU(cadera=(.010, -.160, .050), giro=(8, -6, 0), torso=(12, 0, 0), cabeza=(0, 6, -9), asoma=(.040, 0), pieD=pie(.085, 0, .270, 0, 14), **espada((-.300, .860, .600), (.05, .95, .30), (0, 0, 1), d=(.3, .1, .9), polo=(1.0, -.2, -.4)), manoD=mano_d((.400, 1.060, .560), (.05, .45, .88), (-.4, .6, -.5), .75, 'R'), **{**MAGIA, 'parpadoI': .98, 'parpadoD': -.05, 'boca': 7, 'sonrie': (.7, 0)})
    return claves([(0, G0()), (.110, a), (.190, g), (.540, g), (.760, _vuelve()), (T_MAL, G0())])
def fx_mal_ojo(t, W, pos): c = fijo('mo', t, .19, en_bas(W, pos, 1.05)) + V(.05, .02, .30); u = (t - .15)/.66; return junta({'OjoF': (c + V(0, .05*u, .30*u), I3, np.array([1.7, 1.7*max(.06, 1 - .95*campana(t, .44, .045)), 1.7])*nace(u, .14, .22))} if 0 < u < 1 else {}, ondas(t, .190, c, 2, I3, .8, 3.8, .40), migas(t, .19, c, 4, .5, .5))
T_PLA = 1.25
def _plaga():
    """Le tira la olla a alguien: el guiso de la semana pasada. Él todavía se lo comería."""
    a = GU(cadera=(.020, -.150, -.070), giro=(0, 26, 0), torso=(-2, 22, -3), cabeza=(2, -40, 0), manoD=mano_d((.640, .940, -.060), (.3, .3, -.8), (.1, .95, .2), .5, 'T', (1.0, .1, -.9)), **{**MAGIA, 'sonrie': (.7, .7)}); g = GU(cadera=(.020, -.130, .100), giro=(8, -2, 0), torso=(8, -8, 0), cabeza=(-6, 8, 0), pieD=pie(.090, 0, .320, 0, 12), pieI=pie(-.105, 0, -.185, 30, -36), manoD=mano_d((.240, 1.320, .720), (-.05, .55, .85), (0, .8, -.6), .35, 'R', (1.0, 0, -.3)), falda=.25, **{**MAGIA, 'boca': 15, 'sonrie': (1, 1)}); n_ = GU(cadera=(0, -.100, 0), cabeza=(2, 4, 8), manoD=mano_d((.060, 1.440, .700), (-.60, .78, 0), (-.2, 0, -1), .5, 'C', (1.0, -.6, 0)), **{**RICO, 'parpadoD': .5, 'parpadoI': .5, 'sonrie': (-.5, -.5), 'grune': (.5, .5)})
    return claves([(0, G0()), (.110, a), (.195, g), (.340, con(g, boca=8)), (.560, n_), (.820, n_), (T_PLA, G0())])
def fx_plaga(t, W, pos):
    m_ = palma_c(W, pos, 'D') + V(0, .05, .06); f = fijo('pl', t, .20, m_); k = 0 if t < .05 else min(1, (t - .05)/.05) if t < .30 else max(0, 1 - (t - .30)/.15); return junta({'OllaG': (m_, lleva(Y1, uni(V(0, 1 - suave((t - .14)/.08)*1.4, suave((t - .14)/.08)))), 1.0*k)} if k > .02 else {}, vuelan(t, .195, f, (0, .30, 1.1), 5, 1.2, .55, .30, 0, 1.3, 'Caldo', 5, .5))
T_ANC = 1.75
def _ancestral():
    """Abre el libro, busca la peor página, la arranca con los dientes y se la traga. La maldición sale igual, pero con hipo."""
    LI_ = lambda y=1.120, z=.520, ci=.25: mano_d((.260, y, z), (-.55, .10, .80), (-.1, 1, -.1), ci, 'R', (1.0, -.5, -.4)); a = GU(cadera=(0, -.070, 0), giro=(2, 0, 0), torso=(8, 4, 0), cabeza=(22, -12, 4), manoD=LI_(), **{**MAGIA, 'boca': 2, 'parpadoD': .35, 'parpadoI': .35}); b = con(a, cabeza=(34, -16, 2), asoma=(.050, -.030), boca=16); c_ = con(b, boca=0); r = GU(cadera=(0, -.070, -.050), giro=(-4, 0, 0), torso=(-10, -4, 0), cabeza=(-22, 10, -6), boca=0, manoD=LI_(1.060, .500), gola=.16, **{k: v for k, v in MAGIA.items() if k != 'boca'})
    g = GU(raiz=(0, .050, 0), cadera=(0, .010, 0), giro=(-2, 0, 0), torso=(-10, 0, 0), cabeza=(-16, 0, 0), pieD=pie(.080, .030, .160, 0, 16, 34, 0, .5), manoD=mano_d((.720, 1.340, .200), (.75, .60, .20), (0, .1, 1), .0, 'T', (1.0, -.1, -.4)), falda=.6, viento=1.6, **{**MAGIA, 'boca': 30, 'parpadoD': -.04, 'parpadoI': -.04}); h = GU(cadera=(0, -.100, 0), cabeza=(2, 0, 0), manoD=mano_d((.060, 1.400, .720), (-.72, .60, .10), (0, -.1, -1), .15, 'C', (1.0, -.6, 0)), **{**RICO, 'rubor': .6, 'parpadoD': 0, 'parpadoI': 0, 'cejaD': .14, 'cejaI': .14, 'sonrie': (-.2, -.2)})
    def suma(p, t): hi = campana(t, 1.22, .05) + campana(t, 1.44, .05); mas(p, cadera=(0, .040*hi, 0), cabeza=(-9*hi, 0, 0), respira=1.5*hi, infla=.6*hi + .8*tramo(t, .34, .46, .04, .04))
    return claves([(0, G0()), (.130, a), (.210, b), (.240, c_), (.330, r), (.430, con(r, infla=.8)), (.505, g), (.920, g), (1.120, h), (1.480, h), (T_ANC, G0())], suma=suma)
def fx_ancestral(t, W, pos):
    m_ = palma_c(W, pos, 'D') + V(0, .07, .04); d = {}; k = tramo(t, .06, .46, .05, .06)
    if k > .02: d['LibroG'] = (m_, ry(-.3) @ rx(-.35), 1.25*k)
    if .235 < t < .44: d['PaginaG'] = (boca_(W, pos, .58), W['Cabeza'] @ rx(.9) @ rz(.6*math.sin(t*30)), 1.25*min(1, (.44 - t)/.06))
    return junta(d, ondas(t, .500, V(0, .07, .10), 3, PLANO, .8, 8.5, .60, .11), vuelan(t, .500, V(0, 1.1, .3), (0, .9, .3), 8, 1.1, .85, .9, 0, 1.3, 'Sombrita', 8), brilla(t, .498, boca_(W, pos, .6), 2.6, .3))

# ------------------------------------------------------------------------------ Espíritus
T_HUF = 1.20
def _hueso():
    """Lanza su hueso fantasma con toda el alma… y en el mismo segundo se arrepiente: estira la pata y se le va el corazón detrás."""
    a = GU(cadera=(.020, -.130, -.090), giro=(-2, 30, 0), torso=(-8, 26, -4), cabeza=(2, -46, 3), pieD=pie(.085, .050, .150, 0, 14, -8), manoD=mano_d((.560, 1.470, -.220), (-.10, .85, -.40), (-.2, .3, .9), .6, 'T', (1.0, .5, -.3)), **{**MAGIA, 'sonrie': (.6, .6)}); g = GU(cadera=(.020, -.180, .110), giro=(12, 2, 0), torso=(16, -6, 2), cabeza=(-10, 2, 0), pieD=pie(.085, 0, .330, 0, 10), pieI=pie(-.105, 0, -.185, 36, -36), manoD=mano_d((.230, 1.240, .740), (-.05, .15, 1), (-.2, -.95, .1), .1, 'R', (1.0, 0, -.2)), **{**MAGIA, 'boca': 18, 'sonrie': (1, 1)})
    r = con(g, cadera=(.010, -.160, .140), cabeza=(-16, 0, 0), asoma=(.060, .010), manoD=mano_d((.160, 1.420, .840), (0, .45, .9), (0, -.8, .5), .0, 'R', (1.0, 0, -.2)), **{**RICO, 'boca': 14, 'cejaD': .16, 'cejaI': .16, 'cenoD': -16, 'cenoI': -16, 'sonrie': (-.7, -.7), 'parpadoD': -.06, 'parpadoI': -.06}); d = GU(cadera=(0, -.120, 0), torso=(12, 0, 0), cabeza=(20, 0, 4), manoD=mano_d((.560, .800, .260), (.1, -.9, .4), (-.9, 0, -.2), .4, 'T'), **{**RICO, 'parpadoD': .5, 'parpadoI': .5, 'cejaD': .12, 'cejaI': .12, 'cenoD': -14, 'cenoI': -14, 'sonrie': (-.6, -.6)})
    return claves([(0, G0()), (.110, a), (.190, g), (.300, g), (.400, r), (.680, r), (.860, d), (.980, d), (T_HUF, G0())])
def fx_hueso(t, W, pos): c = palma_c(W, pos, 'D') + V(0, .03, .04); k = min(1, t/.08) if t < .192 else 0; b = fijo('hu', t, .194, c); return junta({'HuesoF': (c, ry(.6) @ rz(8*t), 1.25*k)} if k > .02 else {}, ondas(t, .190, b, 1, I3, .4, 2.8, .30), vuelan(t, .190, b, (0, .1, .7), 5, .7, .45, .35))
T_SEL = 1.15
def _sello():
    """Salta y cae sentado. El piso queda sellado, y él también un poco. Después se soba."""
    a = GU(raiz=(0, .260, 0), cadera=(0, .010, 0), giro=(-4, 0, 0), torso=(4, 0, 0), cabeza=(6, 0, 0), pieD=pie(.120, .260, .200, 0, 24, 6, 0, 1), pieI=pie(-.120, .250, .120, 0, -24, 10, 0, 1), manoD=mano_d((.700, 1.420, .120), (.70, .68, .10), (0, -.3, .95), .0, 'T', (1.0, 0, -.4)), falda=.9, **espada((-.740, 1.300, .120), (-.45, .88, .05), (.3, 0, 1), polo=(1.0, 0, -.5)), **{**MAGIA, 'infla': .9, 'boca': 0})
    g = GU(cadera=(0, -.520, -.090), giro=(-10, 0, 0), torso=(16, 0, 0), cabeza=(-2, 0, 0), pieD=pie(.240, .030, .420, 0, 30, -50), pieI=pie(-.240, .030, .400, 0, -30, -50), manoD=mano_d((.620, .500, .200), (.5, -.6, .5), (0, -1, 0), .1, 'T', (1.0, .2, -.6)), colaF=(0, 0, .55, 0), falda=.5, **espada((-.720, .880, .200), (-.30, .95, .02), (.3, 0, 1), polo=(1.0, 0, -.6)), **{**MAGIA, 'parpadoD': .9, 'parpadoI': .9, 'boca': 12}); s_ = GU(cadera=(-.020, -.110, .030), giro=(4, 10, -4), torso=(8, 12, 4), cabeza=(4, 22, 8), manoD=mano_d((.330, .800, -.330), (-.5, -.5, .1), (-.1, .1, 1), .2, 'T', (1.0, .1, -.9)), **{**RICO, 'parpadoD': .7, 'parpadoI': .5, 'cejaD': .10, 'sonrie': (-.4, -.4)})
    def suma(p, t): mas(p, manoD=mm(0, .018*tramo(t, .68, .92, .05, .06)*math.sin(TAU*t*7), 0))
    return claves([(0, G0()), (.120, a), (.200, g), (.420, con(g, falda=.1, boca=4, parpadoD=.2, parpadoI=.2)), (.660, s_), (.900, s_), (T_SEL, G0())], suma=suma)
def fx_sello(t, W, pos):
    c = V(0, .05, -.02); u = (t - .195)/.80; return junta({'SelloF': (c + V(0, .02, 0), ry(.5*u), 3.4*suave(min(1, u*7))*min(1, (1 - u)/.25))} if 0 < u < 1 else {}, ondas(t, .195, c, 3, PLANO, .8, 7.5, .50, .08), polvo(t, .195, c, 8, 1.1, .50, base=0, abre=.7), vuelan(t, .20, c, (0, .9, 0), 6, .8, .50, .8, 0, 1.2, 'Tierra', 6, .7))
T_GUD = 1.55
def _guardian():
    """Parte en dos su último pedazo de luna y le da la mitad a un perrito que solo ve él. El perrito, en agradecimiento, no deja que nadie lo toque."""
    M_D = lambda c, d=(-.10, .10, .98), ci=.30: mano_d(c, d, (-.05, 1, -.1), ci, 'R', (1.0, -.6, -.3)); a = GU(cadera=(0, -.080, 0), giro=(2, 0, 0), torso=(4, 0, 0), cabeza=(12, -10, 4), manoD=M_D((.220, 1.160, .520)), **{**RICO, 'boca': 0}); g = GU(cadera=(0, -.300, .020), giro=(12, 6, 0), torso=(18, 8, 0), cabeza=(6, -14, 8), pieD=pie(.110, 0, .200, 0, 22), pieI=pie(-.120, 0, -.160, 22, -32), manoD=M_D((.380, .680, .700), (.05, -.05, 1), .05), **{**RICO, 'boca': 6, 'parpB': (.4, .4)}); l = con(g, cadera=(0, -.290, .020), manoD=mano_d((.430, .800, .660), (-.05, -.1, 1), (0, -1, 0), .15, 'R', (1.0, -.5, -.3)), feliz=1.0, boca=10)
    def suma(p, t): k = tramo(t, .78, 1.18, .05, .08); mas(p, manoD=mm(.035*k*math.sin(TAU*t*3.5), 0, 0)); menea(p, t, .9*tramo(t, .4, 1.3, .1, .1), 3.0, 30, 3)
    return claves([(0, G0()), (.140, a), (.220, a), (.460, g), (.680, g), (.800, l), (1.180, l), (T_GUD, G0())], suma=suma)
def fx_guardian(t, W, pos):
    m_ = palma_c(W, pos, 'D'); d = {}; u = (t - .30)/1.10
    if t < .66: d['LunaG'] = (m_ + V(0, .11, .04), rz(.3) @ ry(t*2), .62*min(1, t/.12)*min(1, (.66 - t)/.08))
    if 0 < u < 1: q = suave(u*1.9); s = V(1.15 - .72*q, .30 + .05*abs(math.sin(TAU*t*3))*(1 - q), .90 + .05*q); d['PerritoF0'] = (s, ry(-1.9 + .5*q) @ rz(.10*math.sin(TAU*t*3)), 1.25*nace(u, .14, .16))
    return junta(d, ondas(t, .200, V(0, .06, 0), 2, PLANO, 1.0, 6.0, .55, .10), {f'Corazon{i}': (V(.42, .95 + .5*w, .85) + V(.1*i - .1, 0, 0), ry(.5*math.sin(6*w)), .9*nace(w, .15, .3)) for i in range(2) for w in ((t - .84 - .16*i)/.60,) if 0 < w < 1})
T_AUF = 1.65
def _aullido():
    """Le aúlla a la luna que se comió. Ella contesta, desde la guata."""
    a = GU(cadera=(0, -.190, 0), giro=(10, 0, 0), torso=(16, 0, 0), cabeza=(16, 0, 0), manoD=panza(0, 0, .02, 'R'), **{**MAGIA, 'parpadoD': 1, 'parpadoI': 1, 'boca': 0}); g = GU(cadera=(0, .000, -.020), giro=(-4, 0, 0), torso=(-16, 0, 0), cabeza=(-40, 0, 0), asoma=(.030, .030), pieD=pie(.100, 0, .160, 0, 20), manoD=mano_d((.640, 1.180, -.060), (.60, -.30, -.50), (.2, .5, -.8), .0, 'T', (.9, .1, -.7)), **espada((-.700, 1.120, .060), (-.42, .90, -.08), (.3, 0, 1), polo=(1.0, 0, -.7)), gola=.16, falda=.5, viento=1.2, **{**MAGIA, 'boca': 26, 'parpadoD': .96, 'parpadoI': .96, 'sonrie': (-.5, -.5)}); h = GU(cadera=(0, -.100, 0), torso=(8, 0, 0), cabeza=(26, 0, 4), manoD=panza(0, 0, .02, 'R'), **{**RICO, 'parpadoD': 0, 'parpadoI': 0, 'cejaD': .15, 'cejaI': .15, 'sonrie': (-.3, -.3)})
    def suma(p, t): k = tramo(t, .2, 1.00, .05, .1); q = tramo(t, 1.14, 1.40, .05, .05); mas(p, boca=-8*k*(.5 - .5*math.cos(TAU*(t - .2)/.40)), cabeza=(1.6*k*math.sin(TAU*t*6), 0, 0), manoD=mm(0, .012*q*math.sin(TAU*t*11), 0), respira=1.5*q*abs(math.sin(TAU*t*5)))
    return claves([(0, G0()), (.120, a), (.190, g), (1.000, g), (1.160, h), (1.420, h), (T_AUF, G0())], suma=suma)
def fx_aullido(t, W, pos): b = boca_(W, pos, .62); f = fijo('af', t, .20, b); return junta(ondas(t, .190, V(0, .9, 0), 3, PLANO, 1.5, 9.5, .80, .24), vuelan(t, .195, f, (0, 1.1, .5), 8, 1.3, .95, .7, 0, 1.2, 'Sombrita', 8), ondas(t, 1.16, V(0, .95, .50), 1, I3, .3, 2.2, .30))
T_MAN = 1.90
def _manada():
    """¡A comer! Golpea la luna con el hueso, como quien toca la campana. Llegan todos los que alguna vez tuvieron hambre."""
    LU = lambda Q=(-.380, .960, .480), e=(.14, .97, .18): espada(Q, e, (.0, 0, 1), d=(.35, .1, .9), polo=(1.0, -.3, -.5)); a = GU(cadera=(0, -.060, -.030), giro=(-2, 16, 0), torso=(-6, 20, 0), cabeza=(-4, -26, 0), manoD=mano_d((.560, 1.760, .420), (-.2, .9, .2), (-.9, -.2, .2), .8, 'T', (1.0, .2, -.3)), **LU(), **{**MAGIA, 'boca': 12, 'sonrie': (.8, .8)}); g = con(a, torso=(0, -4, 0), cabeza=(-10, 0, 0), manoD=mano_d((.120, 1.720, .700), (-.85, .45, .2), (-.3, -.3, .9), .8, 'T', (1.0, 0, -.2)), boca=24, parpadoD=.4, parpadoI=.4); b = con(a, manoD=mano_d((.420, 1.760, .560), (-.5, .8, .2), (-.8, -.3, .3), .8, 'T', (1.0, .1, -.3)))
    f = GU(cadera=(0, -.060, 0), giro=(0, 0, 0), torso=(-6, 0, 0), cabeza=(-14, 0, 0), manoD=mano_d((.720, 1.560, .250), (.45, .88, .10), (0, .1, 1), .0, 'T', (1.0, 0, -.4)), **LU(), viento=1.2, falda=.3, **{**RICO, 'boca': 26, 'lengua': (.8, .3)}); return claves([(0, G0()), (.120, a), (.200, g), (.300, b), (.380, g), (.480, b), (.560, g), (.760, f), (1.320, f), (T_MAN, G0())], suma=lambda p, t: (menea(p, t, tramo(t, .6, 1.5, .1, .15), 3.4, 32, 4), mas(p, orejaD=(0, -30*tramo(t, .66, 1.3, .1, .2), 0), orejaI=(0, -30*tramo(t, .66, 1.3, .1, .2), 0))))
def fx_manada(t, W, pos):
    c = palma_c(W, pos, 'D'); L = fijo('mn', t, .20, en_bas(W, pos, 1.05)) + V(.05, 0, .10); d = {}; k = tramo(t, .03, .66, .05, .08)
    if k > .02: d['HuesoF'] = (c + W['ManoD'] @ (E_['e'].ma['D']['a']*.12), W['ManoD'] @ lleva(Z3, E_['e'].ma['D']['a']), 1.15*k)
    for i in range(2):
        u = (t - .30 - .12*i)/1.30; sg = (1, -1)[i]
        if 0 < u < 1: q = suave(u*1.6); d[f'PerritoF{i}'] = (V(sg*(1.35 - .45*q), .32 + .10*abs(math.sin(TAU*t*2.4 + i)), -.55 + 1.15*q), ry(-sg*.2) @ rx(.12*math.sin(TAU*t*2.4)), 1.35*nace(u, .14, .18))
    return junta(d, *[ondas(t, t0, L, 1, I3, .4, 3.2, .26, 0, i) for i, t0 in enumerate((.200, .380, .560))], migas(t, .200, L, 4, .6, .45, base=0), migas(t, .560, L, 4, .6, .45, base=4), ondas(t, .62, V(0, .06, 0), 2, PLANO, 1.0, 9.0, .70, .14))

def clips():
    GG = ('G', 'G')
    return [('Canta_loop', T_CAN, p_canta, fx_canta, 30, '-'), ('Orbe', T_ORB, _orbe(), fx_orbe, 60, GG), ('Garras', T_GAR, _garras(), fx_garras, 60, GG), ('Rayo', T_RAY, _rayo(), fx_rayo, 60, GG), ('Vacio', T_VAC, _vacio(), fx_vacio, 60, GG), ('Eclipse', T_ECL, _eclipse(), fx_eclipse, 60, GG),
            ('Pulgas', T_PUL, _pulgas(), fx_pulgas, 60, GG), ('Mirada', T_MIR, _mirada(), fx_mirada, 60, GG), ('Mal_ojo', T_MAL, _mal_ojo(), fx_mal_ojo, 60, GG), ('Plaga', T_PLA, _plaga(), fx_plaga, 60, GG), ('Ancestral', T_ANC, _ancestral(), fx_ancestral, 60, GG),
            ('Hueso', T_HUF, _hueso(), fx_hueso, 60, GG), ('Sello', T_SEL, _sello(), fx_sello, 60, GG), ('Guardian', T_GUD, _guardian(), fx_guardian, 60, GG), ('Aullido', T_AUF, _aullido(), fx_aullido, 60, GG), ('Manada', T_MAN, _manada(), fx_manada, 60, GG)]
