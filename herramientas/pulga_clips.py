"""Qué hace la Pulga luchadora cuando no pelea: reposos, gracias, marchas, reacciones y la despedida. Los ataques están en pulga_ataques.py.

Los chistes que se repiten: nunca le han contado hasta tres (levanta el hombro en el dos, hasta dormida); Roncha pide el relevo y nadie se lo da; nadie le ha visto la cara.
Se cierran en la muerte: Roncha cuenta uno, dos... y no quiere decir tres.

    python3 herramientas/pulga.py salida.glb Idle_loop,Te_vio      arma el modelo solo con esos clips
"""
from pulga_actor import *
from pulga_actor import _lista
from pulga_fx import *
import multiprocessing as mp, os, pickle, sys

HC = C.HC; TIR = B.TIR
# ------------------------------------------------------------------------------ posturas de base
CINT = {'1D': mano((.250, .575, .110), 'cadera', (-.55, -.30, .78), (-.85, -.3, -.5), (1, .1, -.35), .72), '1I': mano((-.250, .575, .110), 'cadera', (.55, -.30, .78), (.85, -.3, -.5), (-1, .1, -.35), .72)}          # manos en la cintura
CRUZ = {'2D': mano((.110, .705, .165), 'pecho', (-.95, .10, .10), (0, .1, -1), (.9, -.7, .1), .30), '2I': mano((-.100, .690, .172), 'pecho', (.95, .15, .10), (0, .1, -1), (-.9, -.7, .1), .30)}          # las de abajo, cruzadas
ABRE = {'1D': mano((.40, 1.02, -.04), 'cuerpo', (.75, .65, .1), (0, 0, 1), (.4, 0, -1), 0), '1I': mano((-.40, 1.02, -.04), 'cuerpo', (-.75, .65, .1), (0, 0, 1), (-.4, 0, -1), 0), '2D': mano((.345, .66, -.01), 'cuerpo', (1, -.1, .1), (0, 0, 1), (.3, 0, -1), 0), '2I': mano((-.345, .66, -.01), 'cuerpo', (-1, -.1, .1), (0, 0, 1), (-.3, 0, -1), 0)}          # como un avión
GARRA = {'1D': mano((.270, .830, .290), 'cuerpo', (.05, .62, .78), (-.55, .1, .75), (1, -.6, -.2), .12), '1I': mano((-.350, .890, .190), 'cuerpo', (-.10, .75, .60), (.5, .1, .75), (-1, -.6, -.2), .12), '2D': mano((.190, .640, .250), 'cuerpo', (-.25, .35, .9), (-.8, .2, .1), (1, -.5, -.3), .9), '2I': mano((-.200, .640, .200), 'cuerpo', (.25, .35, .9), (.8, .2, .1), (-1, -.5, -.3), .9)}
FLEX = {'1D': mano((.285, 1.02, .02), 'cuerpo', (-.45, .75, .1), (-.8, -.4, 0), (1, .1, 0), 1.0), '1I': mano((-.285, 1.02, .02), 'cuerpo', (.45, .75, .1), (.8, -.4, 0), (-1, .1, 0), 1.0), '2D': mano((.205, .800, .175), 'cuerpo', (-.35, .85, .1), (-.8, -.4, 0), (1, -.2, .1), 1.0), '2I': mano((-.205, .800, .175), 'cuerpo', (.35, .85, .1), (.8, -.4, 0), (-1, -.2, .1), 1.0)}
ATRAS = {'1D': mano((.33, .56, -.22), 'cuerpo', (.25, -.5, -.85), None, (1, .2, -.3), .9), '1I': mano((-.33, .56, -.22), 'cuerpo', (-.25, -.5, -.85), None, (-1, .2, -.3), .9), '2D': mano((.25, .49, -.12), 'cuerpo', (.25, -.5, -.85), None, (1, .2, -.3), .9), '2I': mano((-.25, .49, -.12), 'cuerpo', (-.25, -.5, -.85), None, (-1, .2, -.3), .9)}          # tomando vuelo
CUELGA = {'1D': mano((.30, .52, .06), 'pecho', (.1, -1, .15), None, None, .15), '1I': mano((-.30, .52, .06), 'pecho', (-.1, -1, .15), None, None, .15), '2D': mano((.24, .47, .08), 'pecho', (.1, -1, .15), None, None, .15), '2I': mano((-.24, .47, .08), 'pecho', (-.1, -1, .15), None, None, .15)}
REPOSO = con(None, pecho=(-5, 0, 0), cab=(-3, -3, 0), parp=(.28, .24), ceno=(6, 2), cejas=((0, 6), (.008, -4)), mira=(0, 0), manos={**CINT, **CRUZ}, gaster=(4, 0))
GUARDIA = con(None, cad=(0, -.085, -.01), cadg=(16, 0, 0), panza=(6, 6, 0), pecho=(6, 12, 0), cab=(4, 0, 0), cabp=(0, 0, .03), parp=(.10, .10), bajo=(.35, .35), ceno=(16, 16), cejas=((-.004, 14), (-.004, 14)), mira=(0, 4), pies=dict(D=pie(.05, 0, .16, giro=14), I=pie(-.07, 0, -.14, talon=16, giro=-24)), manos=GARRA, gaster=(10, 0))
AGACHA = con(GUARDIA, cad=(0, -.235, -.03), cadg=(32, 0, 0), panza=(8, 0, 0), pecho=(14, 0, 0), cab=(-4, 0, 0), aplasta=.93, pies=dict(D=pie(.03, 0, .02, giro=10), I=pie(-.03, 0, .02, giro=-10)), manos=ATRAS, antenas=((-30, -6), (-30, -6)), gaster=(26, 0))
VUELO = con(None, cadg=(4, 0, 0), pecho=(-6, 0, 0), aplasta=1.05, parp=(.0, .0), ceno=(16, 16), cejas=((0, 14), (0, 14)), boca=12, manos=ABRE, pies=dict(D=pata(-.04, -.20, .02, 40, 14), I=pata(.04, -.20, .02, 40, 14)), gaster=(-10, 0))          # estirada en el aire
OVILLO = con(VUELO, cadg=(22, 0, 0), panza=(18, 0, 0), pecho=(24, 0, 0), cab=(26, 0, 0), aplasta=.96, manos={'1D': mano((.20, .44, .27), 'cuerpo', (-.8, -.3, .2), None, (1, .3, 0), .5), '1I': mano((-.20, .44, .27), 'cuerpo', (.8, -.3, .2), None, (-1, .3, 0), .5), '2D': mano((.17, .37, .24), 'cuerpo', (-.8, -.3, .2), None, (1, 0, 0), .5), '2I': mano((-.17, .37, .24), 'cuerpo', (.8, -.3, .2), None, (-1, 0, 0), .5)}, pies=dict(D=pata(-.06, .24, .10, 30), I=pata(.06, .24, .10, 30)), gaster=(-46, 0))          # hecha bolita, para dar vueltas
T_ID, T_GU = 6.0, 1.6
CR = lugar('cabeza', HC + V(-.02, .235, -.185))          # la última cerda de la cresta: de ahí se cuelga Roncha cuando ella vuela
def colgado(d=(0, .12, 1), mira=(-.85, -.45, .1), L=.27, s=1.25, cara='grito', **k):
    """Roncha agarrado de la cresta con las dos manos, flameando. d: hacia dónde tiran sus brazos (ejes de la cabeza)."""
    d = uni(np.asarray(d, float)); return dict(en=lugar('cabeza', HC + V(-.02, .235, -.185) - d*L, ejes(d, mira), s), brazos=dict(D=CR, I=CR), cara=cara, **k)
SENTADO = dict(en=R_HOMBRO)
def rlug(x, z, gy=0.0, y=0.0, s=1.45, gx=0.0, en='mundo'): return lugar(en, (x, y, z), ry(math.radians(gy)) @ rx(math.radians(gx)), s)          # Roncha en el piso
def brinca(t, a, b, A, B_, alto=.35):
    """Roncha salta de un lugar a otro (dos lugares; el salto va por arriba)."""
    w = lim((t - a)/(b - a))
    if w <= 0: return A
    if w >= 1: return B_
    L = lambda Q, k: [(q*k, dict(l, p=_mas(l, 4*alto*w*(1 - w)))) for q, l in _lista(Q)]; q = suave(w); return L(A, 1 - q) + L(B_, q)
def _mas(l, y): p = np.asarray(l['p'], float); return tuple(p + V(0, y, 0)) if l['en'] in ('mundo', 'suelo') else tuple(p + V(0, y, 0))
def une_r(p, **k): return con(p, roncha=k)
def late(t, T_, p, b=1.0, n=2):
    """Respiración y resorte: la cadera sube y baja apenas, el pecho se llena, las antenas siguen."""
    w = TAU*n*t/T_; return con(p, respira=.5 + .5*math.sin(w), cad=tuple(np.asarray(p['cad'], float) + V(0, .010*math.sin(w - .4)*b, 0)), pecho=tuple(np.asarray(p['pecho'], float) + V(-1.4*math.sin(w)*b, 0, 0)), cab=tuple(np.asarray(p['cab'], float) + V(1.2*math.sin(w - .8)*b, 0, .8*math.sin(w/n)*b)))
def guino(t, *K, c=.07, a=.13): return max([0.0] + [pulso(t, k - c, k, k + .03, k + .03 + a) for k in K])
def con_parp(p, k): a, b = p['parp']; return con(p, parp=(a + (1 - a)*k, b + (1 - b)*k))
def mano_de(p, *K):
    """Reemplaza algunas manos con peso: mano_de(p, ('1D', w, mano(...)), ...)."""
    M = dict(p['manos'])
    for i, w, h in K: M[i] = mezcla(M[i], h, lim(w))
    return con(p, manos=M)

def idle(t):
    """Orgullosa. Roncha pide el relevo; ella le mira la mano, dice que no, y sigue."""
    k = pulso(t, 1.55, 1.85, 2.75, 3.10); no = math.sin(TAU*(t - 2.05)/.30)*pulso(t, 2.05, 2.15, 2.60, 2.70); pi = .5*pulso(t, 1.15, 1.35, 2.55, 2.80); tr = pulso(t, 2.65, 2.95, 3.9, 4.4); ta = [pulso(t, a, a + .07, a + .10, a + .17) for a in (4.55, 4.85, 5.15)]; cr = pulso(t, 3.35, 3.5, 3.85, 4.1)
    p = con(REPOSO, cab=(-3 + 7*k, -3 - 40*k + 11*no, -7*k), mira=(-16*k, -8*k), parp=(.28 + .10*k, .24 + .10*k), cejas=((0, 6 - 6*k), (.008 + .010*k, -4 - 6*k)), pecho=(-5, -7*k, 0), pies=dict(D=pie(0, 0, 0, talon=0, punta=-26*max(ta), giro=0), I=pie()), cresta=1 + .10*cr*math.sin(t*46), antenas=((6*cr, 0), (6*cr, 0)))
    h = V(-.050 - .040*pi, -.030 + .085*pi, .050 + .035*pi); s = 1 if t < 2.7 else 0; p = late(t, T_ID, con_parp(p, guino(t, .75, 3.05, 5.60)), n=3); return con(p, roncha=dict(en=R_HOMBRO, mira=(26*k - 0*tr, 14*k - 10*tr), cara='puchero' if 2.55 < t < 4.1 else ('grito' if 1.2 < t < 2.5 else 'risa'), brazos=dict(I=tuple(h*(1 - tr) + V(-.045, -.050, .020)*tr + V(0, .012*math.sin(t*22), 0)*pi), D=(.045, -.045, .030)), aplasta=1 - .10*tr + .06*pi*math.sin(t*22), cejas=(-.002*tr + .005*pi, -14*tr), ojos='cierra' if guino(t, 1.0, 4.6) > .5 else 'abre'))
def guardia(t):
    """Rebota de un pie al otro, como en el centro del ring."""
    w = TAU*t/T_GU; s = math.sin(w); a = abs(math.cos(w)); y = -.105 + .050*a; M = lambda i, dx, dy, dz: mano(tuple(np.asarray(GARRA[i]['p'], float) + V(dx, dy, dz)), 'cuerpo', GARRA[i]['d'], GARRA[i]['n'], GARRA[i]['codo'], GARRA[i]['puno'])
    p = con(GUARDIA, cad=(.030*s, y, -.01), cadg=(16, 0, -4*s), pecho=(6, 12 + 7*s, 3*s), cab=(4 - 3*a, -3*s, 2*s), aplasta=.97 + .05*a, pies=dict(D=pie(.05, .035*max(0, -s)**.7*(s < 0), .16, talon=14*max(0, -s), giro=14), I=pie(-.07, .035*max(0, s)**.7*(s > 0), -.14, talon=16 + 12*max(0, s), giro=-24)),
        manos={'1D': M('1D', 0, .030*math.sin(w + .8), .030*s), '1I': M('1I', 0, .030*math.sin(w + 2.4), -.030*s), '2D': M('2D', 0, .020*math.sin(w*2), .035*s), '2I': M('2I', 0, .020*math.sin(w*2 + 1), -.035*s)}, gaster=(10 + 5*a, 7*s))
    return con(con_parp(p, guino(t, 1.10)), respira=.5 + .5*math.sin(2*w), roncha=dict(en=R_HOMBRO, aplasta=1 + .07*(a - .5), brazos=dict(I=(-.045, .020 + .02*s, .070), D=(.050, .020 - .02*s, .070)), mira=(10*s, 4), cejas=(0, 10)))

# ------------------------------------------------------------------------------ marchas
def _paso(u, v, T_, apoya=.62, alto=.13, z0=.0, taco=14, empuja=34):
    """Dónde va un pie en la marcha: plantado mientras el cuerpo avanza, y vuelve por el aire. Devuelve z, y, talón."""
    L = v*T_*apoya
    if u < apoya: q = u/apoya; return z0 + L*(.5 - q), 0.0, -taco*(1 - lim(q/.18)) + empuja*lim((q - .62)/.38)**1.5
    q = (u - apoya)/(1 - apoya); e = suave(q); return z0 - L*(.5 - e), alto*math.sin(math.pi*q)**.85, empuja*(1 - lim(q/.55)) - taco*lim((q - .45)/.55)
T_CA, V_CA = 1.2, .80
def caminar(t):
    """Entra al ring aunque no haya ring: cadera, pera arriba y la capa barriendo el suelo."""
    u = t/T_CA; w = TAU*u; s, c = math.sin(w), math.cos(w); F_ = {}
    for l, f in (('D', 0.0), ('I', .5)): z, y, ta = _paso((u + f) % 1, V_CA, T_CA, alto=.12, z0=.0); g = LAD[l]; F_[l] = pie(-.055*g, y, z, talon=ta, giro=7*g, punta=max(0, ta)*-.2)
    k = math.cos(w - TAU*.31); p = con(REPOSO, cad=(.038*math.sin(w - .55)*-1 + 0, -.012 + .022*math.cos(2*w - 1.0), .02), cadg=(3, 13*k, 9*math.sin(w - .55)), pecho=(-9, -20*k, -6*math.sin(w - .55)), cab=(-7 + 2*math.cos(2*w), -5*k, 4*math.sin(w - .3)), pies=F_, parp=(.40, .40), cejas=((.004, 2), (.010, -6)), gaster=(8 + 5*math.cos(2*w), 16*math.sin(w - 1.2)), viento=(0, .1, -1.0),
        manos={'1D': mano((.325, .560 + .03*abs(k), .06 - .24*k), 'pecho', (.12, -.86, .30 - .55*k), None, (1, .1, -.6), .35), '1I': mano((-.325, .560 + .03*abs(k), .06 + .24*k), 'pecho', (-.12, -.86, .30 + .55*k), None, (-1, .1, -.6), .35),
               '2D': mano((.175, .585, .105), 'cadera', (-.55, -.45, .7), (-.85, -.3, -.4), (1, .1, -.3), .7), '2I': mano((-.175, .585, .105), 'cadera', (.55, -.45, .7), (.85, -.3, -.4), (-1, .1, -.3), .7)})
    return con(con_parp(p, guino(t, .62)), respira=.5 + .5*math.sin(2*w), roncha=dict(en=R_HOMBRO, aplasta=1 - .06*math.cos(2*w), mira=(8*s, 4), brazos=dict(I=(-.055, .050 + .018*math.sin(2*w), .030), D=(.050, -.030, .045)), cara='risa'))
T_CO, V_CO, AP_CO = .70, 3.4, .36
def correr(t):
    """No corre: salta. Un brinco de más de dos bloques, y otro, y otro."""
    u = (t/T_CO) % 1; L = V_CO*T_CO*AP_CO
    if u < AP_CO: q = u/AP_CO; y = -.150*math.sin(math.pi*q)**1.0; z = L*(.5 - q); fy = 0.0; ta = 6 + 58*lim((q - .45)/.55)**1.6; pu = -30*lim((q - .45)/.55); ca = 34 - 22*math.cos(math.pi*q)*-1; est = 1 - .10*math.sin(math.pi*q); br = -math.cos(math.pi*q)
    else: q = (u - AP_CO)/(1 - AP_CO); y = 4*.46*q*(1 - q); e = suave(q); z = L*(-.5 + e) + .10*math.sin(math.pi*q)*0; fy = y + .16*math.sin(math.pi*q)**.8 - .06*0; ta = 64*(1 - e) - 4*e; pu = -30*(1 - q); ca = 12 + 22*math.cos(math.pi*q)*-1 + 10; est = 1 + .07*math.sin(math.pi*min(1, q*1.6)); br = math.cos(math.pi*q)
    lean = float(np.interp(u, (0, .18, .36, .52, .80, 1.0), (4, 26, 34, 24, 8, 4))); a = lambda s: mano((s*(.30 + .06*abs(br)), .66 + .10*max(0, -br), -.06 - .30*br), 'cuerpo', (s*.2, -.2 + .4*max(0, -br), -br*.9 + .1), None, (s*1, .1, -.4*1), .55); b = lambda s: mano((s*.25, .56 + .08*max(0, -br), -.02 - .22*br), 'cuerpo', (s*.2, -.2 + .4*max(0, -br), -br*.9 + .1), None, (s*1, .1, -.4), .55)
    p = con(GUARDIA, raiz=(0, y, 0), cad=(0, -.050, 0), cadg=(lean, 0, 0), panza=(6, 0, 0), pecho=(8, 0, 0), cab=(6, 0, 0), aplasta=est, pies=dict(D=pie(-.04, fy, z, talon=ta, punta=pu), I=pie(.04, fy, z, talon=ta, punta=pu)), manos={'1D': a(1), '1I': a(-1), '2D': b(1), '2I': b(-1)}, parp=(.05, .05), antenas=((-26 + 16*br, 0), (-26 + 16*br, 0)), gaster=(10 - 26*(y > .1)*0 + 18*br, 0), viento=(0, 0, -6.5), boca=5)
    return con(p, roncha=colgado((0, .10 - .25*br, 1), (-.85, -.35, .3), .25, 1.2))

# ------------------------------------------------------------------------------ te vio
def salto(t, a, b, alto): u = lim((t - a)/(b - a)); return 4*alto*u*(1 - u), u
CAE = con(GUARDIA, cad=(0, -.285, .02), cadg=(30, 0, 0), panza=(10, 0, 0), pecho=(18, 10, 0), cab=(26, 0, 0), aplasta=.94, pies=dict(D=pie(.10, 0, .22, giro=22), I=pie(-.04, 0, -.20, talon=52, giro=-14)), manos={'1D': mano((.185, .085, .420), 'mundo', (-.1, -1, .1), (-.8, 0, -.4), (1, .3, .2), 1.0), '1I': mano((-.46, .74, -.24), 'mundo', (-.75, .45, -.35), None, (-1, .2, -.4), .1), '2D': mano((.20, .30, .30), 'mundo', (-.3, -.7, .5), None, (1, .2, .1), .9), '2I': mano((-.36, .46, -.18), 'mundo', (-.75, .2, -.4), None, (-1, .2, -.4), .1)}, ceno=(20, 20), cejas=((-.006, 18), (-.006, 18)), gaster=(34, 0), mira=(0, 14))          # la caída clásica
SENALA = con(GUARDIA, cad=(0, -.040, .02), cadg=(4, 0, 0), pecho=(-6, -10, 0), cab=(-2, 0, 0), manos={'1D': mano((.17, .90, .42), 'cuerpo', (-.12, .04, 1), (-.3, -.9, 0), (1, -.4, -.2), .15), '1I': mano((-.250, .575, .110), 'cadera', (.55, -.30, .78), (.85, -.3, -.5), (-1, .1, -.35), .72), '2D': mano((.14, .72, .38), 'cuerpo', (-.10, .06, 1), (-.3, -.9, 0), (1, -.4, -.2), .15), '2I': mano((-.13, .72, .36), 'cuerpo', (.10, .06, 1), (.3, -.9, 0), (-1, -.4, -.2), .15)}, boca=9)
def te_vio(t):
    """Una oreja escucha. ¿Un rival? Mortal hacia atrás, la caída clásica y te apunta con todo lo que tiene."""
    S_ = con(REPOSO, cad=(0, .035, 0), cab=(-6, 0, 0), cabp=(0, .01, 0), parp=(-.30, -.30), bajo=(-.1, -.1), ceno=(0, 0), pup=.62, abre=1.10, cejas=((.026, -8), (.026, -8)), antenas=((16, -12), (16, -12)), cresta=1.35, boca=6); O_1 = con(REPOSO, cab=(-2, 30, 10), mira=(22, 4), parp=(.45, .10), cejas=((-.002, 4), (.018, -12)), antenas=((14, 6), (-10, 0)))
    a, b = .86, 1.62; y, u = salto(t, a, b, .98); gi = -360*FORMA['s'](lim((u - .06)/.86)); G2 = con(GUARDIA)
    p = sec(t, (0, REPOSO), (.06, REPOSO), (.24, O_1), (.42, O_1), (.52, S_, 'r'), (.66, S_), (a - .02, AGACHA, 's'), (a + .06, VUELO, 'd'), (a + .24, OVILLO), (b - .20, OVILLO), (b - .02, con(VUELO, manos=ABRE), 'd'), (b + .07, CAE, 'a'), (b + .30, CAE), (b + .58, SENALA, 'r'), (b + 1.02, SENALA), (b + 1.38, GUARDIA)); p = con(p, raiz=(0, y, -.10*math.sin(math.pi*u)), girar=(gi, 0, 0))
    w = pulso(t, a - .05, a + .08, b - .05, b + .10); ap = pulso(t, b + .36, b + .52, b + 1.0, b + 1.25); R0 = dict(en=R_HOMBRO, brazos=dict(I=(-.045, .010, .072 + .012*ap), D=(.046, -.030, .046)), cara='grito' if .5 < t < b + .2 or ap > .5 else 'risa', cejas=(0, 14*ap), mira=(0, 6))
    p = con(p, roncha=mezcla({**RO0, **R0}, {**RO0, **colgado((0, -.35, 1), (-.9, 0, .4), .24, 1.2)}, w) if w > 0 else R0)
    return con(p, fx=une({'FxExclama': dict(p=(0, 1.72, .05), s=.95*pulso(t, .46, .54, .72, .84))} if .46 < t < .84 else {}, onda(0, t, b + .02, 0, .05, .95, .40, alto=.8), grieta(0, t, b + .03, b + 1.2, .18, .42, .34)))
te_vio.previo, te_vio.vuelve = (idle, T_ID), (guardia, T_GU)

# ------------------------------------------------------------------------------ gracias
def corazon(i, t, t0, p, s=.62, dura=.95, alto=.34):
    u = (t - t0)/dura; return {f'FxCorazon{i}': dict(p=np.asarray(p, float) + V(.03*math.sin(u*8), alto*u, 0), g=(0, -24, 8*math.sin(u*9)), s=s*math.sin(math.pi*lim(u))**.5)} if 0 < u < 1 else {}
def posa(t):
    """Cuatro bíceps, cuatro besos. Roncha también saca el suyo."""
    P = con(REPOSO, cad=(0, .030, 0), cadg=(-5, 0, 0), pecho=(-11, 0, 0), cab=(-5, 0, 0), parp=(.42, .42), pies=dict(D=pie(.05, 0, .02, giro=20), I=pie(-.05, 0, .02, giro=-20)), manos=FLEX, cejas=((.006, 0), (.006, 0)), gaster=(14, 0)); be = lambda y, x, dx, dy: con(P, cab=(x, y, 0), cabp=(dx, dy, .03), parp=(.95, .95), paz=.0, boca=0, cejas=((.010, -10), (.010, -10)))
    K = [(.98, be(58, 12, .050, -.030)), (1.62, be(-58, 12, -.050, -.030)), (2.18, be(44, 36, .035, -.030)), (2.62, be(-44, 36, -.035, -.030))]; M_ = con(P, cab=(8, -46, -4), mira=(-14, -10), parp=(.30, .10), cejas=((-.002, 6), (.020, -14))); R_ = con(P, cab=(-6, -8, 4), feliz=1.0, boca=12); S = [(0, REPOSO), (.34, P, 'r'), (.72, P)]
    for h, q in K: S += [(h, q, 'r'), (h + .20, q)]
    S += [(3.05, M_), (3.85, M_), (4.10, R_, 'r'), (4.75, R_), (5.30, REPOSO)]; p = sec(t, *S); ks_ = sum(campana(t, h + .05, .10) for h, _ in K); r = pulso(t, 2.95, 3.15, 4.70, 5.0); be_ = pulso(t, 3.42, 3.52, 3.66, 3.76); fx = {}
    for i, ((h, _), (x, y, z)) in enumerate(zip(K, ((.30, .96, .10), (-.30, .96, .10), (.22, .80, .22), (-.22, .80, .22)))): fx.update(corazon(i, t, h + .04, (x, y, z)))
    fx.update(corazon(0, t, 3.55, (-.34, 1.10, .04), .40) if t > 3 else {}); dd = pulso(t, 4.16, 4.24, 4.30, 4.48); fx.update({'FxDestello': dict(p=(-.05, .985, .30), g=(0, -14, 90*(t - 4.1)), s=.34*dd)} if dd > .02 else {})
    p = con(p, cabs=1 + .02*ks_, roncha=dict(en=R_HOMBRO, brazos=dict(I=(-.042, .062*r - .030*(1 - r), .010*r + .050*(1 - r)), D=(.042, .062*r - .030*(1 - r), .010*r + .050*(1 - r))), mira=(-30*be_ + 24*pulso(t, 2.9, 3.05, 3.3, 3.42), 2), cara='grito' if .9 < t < 2.9 or t > 4.0 else 'risa', ojos='feliz' if be_ > .5 or 4.1 < t < 4.9 else 'abre', aplasta=1 + .10*r*math.sin(t*20)*(3.0 < t < 3.4))); return con(p, fx=fx)
posa.previo = posa.vuelve = (idle, T_ID)

def relevo_sola(t):
    """¡Por fin el relevo! Estira la mano hacia Roncha... y se lo da ella misma, con otra de las suyas."""
    h = 1.72; O1 = con(REPOSO, cab=(4, -44, -6), mira=(-14, -6), parp=(.15, .15), cejas=((.012, -8), (.012, -8)), boca=6); O2 = con(O1, manos={**REPOSO['manos'], '1I': mano((-.430, .950, .135), 'cuerpo', (-.35, .85, .20), (.85, 0, -.35), (-1, -.7, .1), .0)}, feliz=.0, parp=(.05, .05)); O3 = con(O2, manos={**O2['manos'], '2I': mano((-.255, .740, .260), 'cuerpo', (-.55, .75, .10), (-.80, .2, -.4), (-1, -.8, .3), .0)}); O4 = con(O2, manos={**O2['manos'], '1I': mano((-.425, .945, .130), 'cuerpo', (-.35, .85, .20), (.85, 0, -.35), (-1, -.7, .1), .0), '2I': mano((-.380, .900, .165), 'cuerpo', (-.20, .95, .05), (-.85, 0, .35), (-1, -.8, .3), .0)}); F1 = con(GUARDIA, cad=(0, .02, .03), pecho=(-10, 14, 0), cab=(-6, 10, 0), manos=FLEX, boca=10)
    p = sec(t, (0, REPOSO), (.40, O1), (.70, O1), (1.15, O2, 's'), (1.42, O3), (1.56, O3), (h, O4, 'a'), (h + .12, O4), (h + .42, F1, 'r'), (h + 1.15, F1), (3.55, REPOSO)); es = pulso(t, .15, .40, h, h + .02); tr = sube(t, h + .55, h + .95)*(1 - sube(t, 3.2, 3.5)); te = .006*math.sin(t*60)*pulso(t, .9, 1.1, h - .05, h); k = 1 - .7*tr
    return con(p, roncha=dict(en=R_HOMBRO, brazos=dict(I=tuple(V(-.052, .070, .080)*max(es, (1 - tr)*(t >= h)*(t < 3.4)) + V(-.050, -.030 - .02*tr, .050)*(1 - max(es, (1 - tr)*(t >= h)*(t < 3.4))) + V(te, te, 0)), D=(.045, -.040, .035)), cara='grito' if .25 < t < h else ('muda' if t < h + .6 else ('puchero' if t < 3.3 else 'risa')), ojos='cierra' if h + .42 < t < h + .52 or h + .62 < t < h + .70 else 'abre', mira=(-14*es + 16*pulso(t, h + .1, h + .3, h + .9, h + 1.2), 16*es - 12*tr), cejas=(.006*es, -10 + 0*es - 6*tr), agua=.0 if t < h + .9 else pulso(t, h + .9, h + 1.0, 3.2, 3.35), aplasta=1 + .07*math.sin(t*24)*pulso(t, .2, .4, .9, 1.1) - .10*tr, pup=1 + .18*es), fx=une(estalla(0, t, h, (-.41, .99, .17), .42), palabra('FxZas', t, h, h + .60, (-.42, 1.30, .10), .50, (0, -26, 0), .008)))
relevo_sola.previo = relevo_sola.vuelve = (idle, T_ID)

SILLON = con(REPOSO, cad=(0, -.255, -.06), cadg=(-34, 0, 0), panza=(6, 0, 0), pecho=(4, 0, 0), cab=(-8, 0, 0), gaster=(24, 0), panzon=1.10, pies=dict(D=pie(.05, 0, .42, giro=16, talon=-34), I=pie(-.02, 0, .30, giro=-22, talon=-6)))
def se_rasca(t):
    """Hasta a las pulgas les pica. Se rasca como perro, con cara de cielo... y era una admiradora."""
    a, b = .72, 2.55; r = pulso(t, a, a + .18, b - .10, b + .10); v = math.sin(TAU*6.0*t); I_ = con(REPOSO, cab=(2, 6, 12), parp=(.10, .75), cejas=((.014, -8), (-.006, 10)), boca=0, antenas=((0, 0), (-18, 20))); X1 = con(SILLON, cab=(8, 22, 22), paz=1.0, boca=8, lengua=.75, cejas=((.008, -12), (.008, -12)), pies=dict(D=pie(.05, 0, .40, giro=16, talon=-20), I=pie(-.02, .62, .10, giro=-30, talon=40)), manos={'1D': mano((.36, .10, -.16), 'mundo', (.6, -.5, -.3), (0, -1, 0), (1, .2, -.3), 0), '1I': mano((-.34, .10, -.20), 'mundo', (-.6, -.5, -.3), (0, -1, 0), (-1, .2, -.3), 0), **CRUZ}); M1 = con(SILLON, cab=(16, 0, 0), mira=(0, -14), parp=(.05, .05), pup=.80, cejas=((.016, -10), (.016, -10)), manos={**X1['manos']}); G1 = con(M1, parp=(1.0, .0), cejas=((-.004, 8), (.012, -8)), boca=8)
    p = sec(t, (0, REPOSO), (.18, I_), (.42, I_), (a, X1), (b, X1), (b + .30, M1), (b + .80, M1), (b + .90, G1), (b + 1.15, G1), (4.35, REPOSO))
    if r > 0: p = con(p, pies=dict(D=p['pies']['D'], I=[(1 - r, q) if 0 else (w*(1 - r), q) for q, w in ((l, ww) for ww, l in _lista(p['pies']['I']))] + [(r, pie(-.035 + .010*v, .165 + .040*v, -.080 + .030*v, talon=-70, giro=-10, en='cabeza_pie'))]), cab=tuple(np.asarray(p['cab'], float) + V(2.5*v, 0, 3.0*v)*r), gaster=(24 + 3*v*r, 3*v*r))
    j0, j1, j2 = b - .02, b + .42, b + 1.18; P0, P1 = V(.02, 1.18, -.10), V(.02, 0, .72); fx = {}
    if j0 < t < j2 + .40:
        if t < j1: q = lim((t - j0)/(j1 - j0)); x = salto_(P0, P1, q, .35); g = (-360*q, 180*(1 - q), 0)
        elif t < j2: q = (t - j1)/(j2 - j1); x = P1 + V(0, .09*abs(math.sin(math.pi*3*q)), 0); g = (0, 150, 0)
        else: q = lim((t - j2)/.36); x = salto_(P1, V(.10, .80, -.18), q, .40); g = (360*q, 180, 0)
        fx['FxPulguita1'] = dict(p=x, g=g, s=1.7*min(1, (t - j0)/.06)*(1 - sube(t, j2 + .32, j2 + .38)))
    for i in range(3):
        u = ((t - .16 - .13*i)/.40) if t < 1 else ((t - a - .1)/.42 + i/3) % 1
        if (0 < u < 1) and (t < .9 or r > .5): fx[f'FxRas{i}'] = dict(p=V(-.26 - .05*i + .02*i*i, 1.12 + .10*i + .10*u, -.02), g=(0, -30, 20*i), s=.95*math.sin(math.pi*u))
    fx.update(corazon(0, t, b + .55, (.02, .16, .72), .34, .8, .22)); sa = brinca(t, .50, .80, R_HOMBRO, lugar('cabeza', HC + V(.03, .205, -.02), (0, -14, 0), 1.14)); en = brinca(t, 3.75, 4.10, lugar('cabeza', HC + V(.03, .205, -.02), (0, -14, 0), 1.14), R_HOMBRO) if t > 3.2 else sa
    return con(p, fx=fx, roncha=dict(en=en, cara='grito' if .5 < t < b + .2 else 'risa', ojos='feliz' if r > .5 else 'abre', mira=(0, -14*pulso(t, b, b + .2, 3.7, 3.9) + 6*v*r), brazos=dict(D=(.050, .035 + .02*v*r, .040), I=(-.050, .035 - .02*v*r, .040)) if t < b else dict(D=(.045, -.045, .030), I=(-.045, -.045, .030))))
se_rasca.previo = se_rasca.vuelve = (idle, T_ID)

def peine(t):
    """Roncha se peina la crestita con un peine para pulgas. Ella lo ve. Sale de cuadro. Vuelve a caer. «¿Qué peine?»"""
    j, c = 1.92, 3.12; G_ = rlug(-.66, .30, 26); y = 0.0 if t < j else (4.6*(1 - (1 - lim((t - j)/.50))**2) if t < c - .46 else 4.6*(1 - lim((t - c + .46)/.46)**2)); aire = pulso(t, j, j + .05, c - .04, c + .02)
    V1 = con(REPOSO, cab=(6, -40, -4), mira=(-12, -12), parp=(.22, .22), cejas=((.004, 0), (.010, -8))); S1 = con(V1, cab=(2, -34, 0), parp=(-.35, -.35), bajo=(-.2, -.2), ceno=(-6, -6), pup=.42, abre=1.16, cejas=((.030, -14), (.030, -14)), boca=22, lengua=.3, cresta=1.55, antenas=((14, -16), (14, -16)), manos={**CRUZ, '1D': mano((.150, 1.00, .300), 'cuerpo', (-.45, .85, 0), (0, 0, -1), (1, -.3, 0), .1), '1I': mano((-.150, 1.00, .300), 'cuerpo', (.45, .85, 0), (0, 0, -1), (-1, -.3, 0), .1)}); L_ = con(S1, cadg=(0, 0, 0), manos=ABRE, pies=dict(D=pata(-.02, -.10, .10, 30), I=pata(.02, -.10, -.10, 30)))
    AB_ = con(REPOSO, cad=(0, -.030, 0), pecho=(10, 0, 0), cab=(4, -22, 0), mira=(-10, -8), parp=(-.2, -.2), pup=.6, ceno=(-10, -10), cejas=((.020, -18), (.020, -18)), boca=8, cresta=1.35, pies=dict(D=pie(-.08, 0, .02, talon=30), I=pie(.08, 0, -.02, talon=30)), manos={'1D': mano((-.110, .800, .190), 'pecho', (-.75, .55, .2), (0, 0, -1), (1, -.6, .4), .1), '1I': mano((.110, .770, .195), 'pecho', (.75, .55, .2), (0, 0, -1), (-1, -.6, .4), .1), '2D': mano((-.075, .660, .175), 'pecho', (-.95, .1, .1), (0, 0, -1), (1, -.6, .3), .1), '2I': mano((.075, .645, .180), 'pecho', (.95, .1, .1), (0, 0, -1), (-1, -.6, .3), .1)}); AP = con(REPOSO, cab=(6, -36, 0), mira=(-14, -14), parp=(.05, .25), cejas=((-.006, 14), (.014, -8)), manos={**REPOSO['manos'], '1I': mano((-.42, .80, .30), 'cuerpo', (-.55, -.55, .55), (0, -1, 0), (-1, -.2, -.3), .15)}, boca=6)
    p = sec(t, (0, REPOSO), (1.00, REPOSO), (1.28, V1), (1.54, V1), (1.70, S1, 'r'), (j - .10, S1), (j - .01, con(S1, cad=(0, -.13, 0), aplasta=.94)), (j + .06, L_), (c - .05, L_), (c + .03, con(AB_, cad=(0, -.16, 0), aplasta=.90)), (c + .22, AB_), (c + .72, AB_), (c + .98, AP), (c + 1.36, AP), (4.88, REPOSO)); te = .006*math.sin(t*88)*pulso(t, c + .15, c + .25, c + .70, c + .85); w = math.sin(t*31)
    if aire > 0: p = con(p, raiz=(0, y, 0), pies={l: [(1 - aire, q) for _, q in _lista(p['pies'][l])] + [(aire, pata(-.02*g, -.10, .16*w*g, 30))] for l, g in (('D', 1), ('I', -1))}, manos={i: [(1 - aire, q) for _, q in _lista(p['manos'][i])] + [(aire, mano(tuple(np.asarray(ABRE[i]['p'], float) + V(0, .10*w*LAD[i[1]], 0)), 'cuerpo', ABRE[i]['d'], (0, 0, 1), ABRE[i]['codo'], 0))] for i in BR})
    p = con(p, raiz=(te, y, 0)); en = brinca(t, .06, .42, R_HOMBRO, G_) if t < 2 else brinca(t, 4.40, 4.80, G_, R_HOMBRO); pe = pulso(t, .42, .60, 2.30, 2.52); cp = math.sin(TAU*1.7*(t - .5)); inoc = pulso(t, 2.45, 2.65, 4.2, 4.4); no = math.sin(TAU*3*(t - 4.05))*pulso(t, c + .92, c + 1.0, c + 1.28, c + 1.36)
    ha = V(-.030, .135 + .010*cp, .050 - .055*cp)*pe + V(-.040, -.030, -.055)*(1 - pe)*(.42 < t < 4.4) + V(-.045, -.045, .030)*(1 - pe)*(not .42 < t < 4.4)
    def fx(e):
        if not .44 < t < 4.35: return {}
        q = e.pos['RoManoI']; R = e.W['Roncha']; k = pe; return {'FxPeine': dict(p=q + R @ (V(.030, .016, 0)*k + V(.0, -.02, -.010)*(1 - k)), g=R @ giro(x=-26*k*cp, z=(4*k + 70*(1 - k))), s=1.15*min(1, (t - .44)/.10)*(1 - sube(t, 4.2, 4.33)))}
    si = pulso(t, 2.6, 2.75, 4.0, 4.1)
    return con(p, fx=lambda e: une(fx(e), {'FxExclama': dict(p=(0, y + 1.78, .05), s=pulso(t, 1.60, 1.67, 1.80, 1.90))} if 1.60 < t < 1.90 else {}, onda(0, t, c, 0, .05, .7, .35, alto=.6)), roncha=dict(en=en, brazos=dict(I=tuple(ha), D=(.045, -.040, .030) if t < 2.4 or t > 4.4 else (.046, -.028, -.050)), mira=(14*inoc*math.sin(t*2.6)*(t < c + .7) + 22*no + 10*(t < 1.6)*(t > .5), 30*pulso(t, j + .02, j + .14, c - .4, c - .1) + 8*inoc*(t > c + .7)), cara='risa' if t < j else ('muda' if t < 4.4 else 'risa'), ojos='cierra' if .9 < t < 1.45 and cp > -.6 else 'abre', cejas=(.006*inoc, -8*inoc), aplasta=1 + .05*math.sin(t*9)*si))
peine.previo = peine.vuelve = (idle, T_ID)

SIN_CARA = ('Ojo', 'Globo', 'Pupila', 'Destello', 'Parpado', 'Bajo', 'Ceja', 'Nariz', 'Mandibula', 'Lengua', 'Risa', 'Paz', 'Aprieta', 'Equis', 'Mareo', 'Agua', 'Lazo')
def lava_la_mascara(t):
    """La máscara se lava a mano, con una bolsa de papel en la cabeza: nadie le ha visto la cara. Roncha se tapa los ojos por respeto. Casi."""
    g1, g2 = (1.02, 1.66), (6.02, 6.66); vuelta = lambda a, b: 720*FORMA['s'](lim((t - a)/(b - a))); c1, c2 = g1[0] + .375*(g1[1] - g1[0]), g2[0] + .375*(g2[1] - g2[0]); bol = c1 < t < c2; gi = pulso(t, g1[0], g1[0] + .15, g1[1] - .12, g1[1] + .05) + pulso(t, g2[0], g2[0] + .15, g2[1] - .12, g2[1] + .05); fr = pulso(t, 1.95, 2.25, 5.15, 5.40); q = TAU*2.6*t; mi = lambda y, x=0: con(REPOSO, cab=(x, y, 0), mira=(.4*y, 0), parp=(.10, .10), cejas=((-.004, 8), (-.004, 8)))
    G_ = con(REPOSO, cad=(0, -.05, 0), aplasta=1.02, manos={'1D': mano((.115, .93, .215), 'pecho', (-.75, .5, .2), (0, 0, -1), (1, -.4, .3), .9), '1I': mano((-.115, .90, .220), 'pecho', (.75, .5, .2), (0, 0, -1), (-1, -.4, .3), .9), **CRUZ}, pies=dict(D=pie(-.10, 0, .0, talon=34), I=pie(.10, .06, .02, talon=40))); LV = con(REPOSO, cab=(13, 0, 0), pecho=(2, 0, 0), manos={'1D': mano((.118, .715 + .022*math.sin(q), .285), 'cuerpo', (-.75, .10, .45), (0, .2, -1), (1, -.5, .1), .45), '1I': mano((-.118, .715 - .022*math.sin(q), .285), 'cuerpo', (.75, .10, .45), (0, .2, -1), (-1, -.5, .1), .45), '2D': MANOS0['1D'], '2I': MANOS0['1I']})
    LV = con(LV, manos={**LV['manos'], '2D': mano((.205, .600, .090), 'cadera', (-.55, -.35, .75), (-.85, -.3, -.5), (1, .1, -.35), .72), '2I': mano((-.205, .600, .090), 'cadera', (.55, -.35, .75), (.85, -.3, -.5), (-1, .1, -.35), .72)}); ALTO_ = con(LV, cab=(-6, 0, 0), manos={**LV['manos'], '1D': mano((.300, .990, .245), 'cuerpo', (-.4, .7, .3), (0, .2, -1), (1, -.4, .1), .5), '1I': mano((-.300, .990, .245), 'cuerpo', (.4, .7, .3), (0, .2, -1), (-1, -.4, .1), .5)}); PR = con(REPOSO, cab=(-8, -14, 4), parp=(.42, .46), cejas=((.004, 0), (.016, -10)), boca=5)
    p = sec(t, (0, REPOSO), (.24, mi(38)), (.42, mi(38)), (.62, mi(-38)), (.80, mi(-38)), (g1[0], G_), (g1[1], G_), (g1[1] + .34, LV), (3.05, LV), (3.25, con(LV, cab=(8, 34, 0))), (3.55, con(LV, cab=(8, 34, 0))), (3.78, LV), (4.32, LV), (4.50, con(LV, cab=(-14, -14, 6))), (4.95, con(LV, cab=(-14, -14, 6))), (5.15, LV), (5.70, LV), (g2[0], G_), (g2[1], G_), (g2[1] + .25, PR, 'r'), (7.45, PR), (7.95, REPOSO)); p = con(p, girar=(0, vuelta(*g1) + vuelta(*g2), 0))
    sac = math.sin(TAU*9*t)*pulso(t, 5.30, 5.36, 5.62, 5.68)
    if fr > 0: p = con(p, manos={**p['manos'], **{i: [(ww, dict(l, p=tuple(np.asarray(l['p'], float) + V(0, .030*sac, .02*sac)) if l['en'] == 'cuerpo' else l['p'])) for ww, l in _lista(p['manos'][i])] for i in ('1D', '1I')}})
    ARR = lugar('cabeza', HC + V(-.135, .292, .03), (0, -4, 0), 1.25); en = brinca(t, g1[1] + .06, g1[1] + .42, R_HOMBRO, ARR, .30) if t < 4 else brinca(t, 5.62, 5.94, ARR, R_HOMBRO, .30)
    es = pulso(t, g1[1] + .30, g1[1] + .50, 5.55, 5.75); ab = pulso(t, 3.98, 4.10, 4.44, 4.50); R_t = dict(D=tuple(V(.045, -.045, .030)*(1 - es) + (V(-.026, .045, .066) + V(.050, -.010, .01)*ab)*es), I=tuple(V(-.050, -.030, .050)*(1 - es) + V(.026, .042, .068)*es))
    def final(e, o):
        if bol:
            for n in e.m.orden:
                if n.startswith(SIN_CARA) and n in o: o[n] = dict(o[n], s=.002)
    def fx(e):
        out = une(estalla(5, t, c1 - .07, (0, 1.10, .05), 1.15, .30), estalla(6, t, c2 - .07, (0, 1.10, .05), 1.15, .30))
        if bol:
            W_, x = e.W['Cabeza'], e.pos['Cabeza']; k = 1.07*(1 + .02*sac); ce = x + W_ @ (HC - e.P['Cabeza']); out['FxBolsa'] = dict(p=ce, g=W_, s=k); cie = guino(t, 2.35, 2.95, 4.05, 5.0) > .4; lx = .018*math.sin(t*2.1)*(not 3.2 < t < 3.6)*(not 4.45 < t < 5.0) + (.020 if 3.2 < t < 3.6 else 0); ly = -.016*fr*(not 3.15 < t < 3.65)*(not 4.45 < t < 5.0) + .022*(4.45 < t < 5.0); out['FxCierraB' if cie else 'FxOjoB'] = dict(p=ce + W_ @ V(lx*k*(not cie) - .010*(4.45 < t < 5.0), ly*(not cie), 0), g=W_, s=k)
            a, b = e.pos['Mano1D'], e.pos['Mano1I']; m_ = (a + b)/2 + e.R0 @ V(0, .000, .060); ap = sube(t, g1[1] + .10, g1[1] + .35)*(1 - sube(t, 5.80, 5.96)); (out.update({'FxMascara': dict(p=m_, g=e.R0 @ giro(x=-14 + 10*math.sin(q)*fr + 26*sac, y=-10 + 7*math.sin(q*.5)*fr, z=7*math.sin(q)*fr), s=(1.10*ap, 1.10*ap*(1 - .10*abs(math.sin(q))*fr + .10*abs(sac)), 1.10*ap))}) if ap > .02 else None)
        dd = pulso(t, 6.92, 7.0, 7.06, 7.26); out.update({'FxDestello': dict(p=(-.12, 1.22, .34), g=(0, -14, 80*(t - 6.9)), s=.36*dd)} if dd > .02 else {}); return out
    return con(p, fx=fx, final=final, roncha=dict(en=en, brazos=R_t, mira=(-4 + 10*ab, -10*es - 16*ab), cara='muda' if es > .4 else 'risa', ojos='abre' if es < .5 or ab > .3 else 'cierra', cejas=(.006*ab, 0)))
lava_la_mascara.previo = lava_la_mascara.vuelve = (idle, T_ID)
CO_ = B.CO - 1

LOMO = lambda y=.775, s=1.45: lugar('pecho', (0, y, -.175), ejes((0, .05, -1), (0, 1, .1)), s)
def entrena(t):
    """Lagartijas con Roncha de pesa. Él cuenta: uno, dos, uno, dos... Más no se sabe."""
    BA = (1.10, 1.80, 2.50, 3.20); y = -.265 - .145*sum(pulso(t, b - .30, b - .04, b + .04, b + .30) for b in BA); a, b = 3.62, 4.42; F1 = lambda s: mano((s*.235, .040, .235), 'mundo', (s*.15, -.1, 1), (0, -1, 0), (s*1, .5, -.4), 0.0); F2 = lambda s: mano((s*.190, .038, .055), 'mundo', (s*.2, -.1, 1), (0, -1, 0), (s*1, .5, -.4), 0.0); PL_ = con(REPOSO, girar=(80, 0, 0), raiz=(0, -.265, 0), cadg=(-4, 0, 0), panza=(0, 0, 0), pecho=(-4, 0, 0), cab=(-52, 0, 0), parp=(.10, .10), ceno=(14, 14), cejas=((-.004, 12), (-.004, 12)), pies=dict(D=pie(-.10, 0, -.80, talon=72, punta=0), I=pie(.10, 0, -.80, talon=72, punta=0)), manos={'1D': F1(1), '1I': F1(-1), '2D': F2(1), '2I': F2(-1)}, gaster=(24, 0))
    p = sec(t, (0, REPOSO), (.20, con(AGACHA, manos={**ATRAS})), (.70, PL_), (a - .12, PL_), (a, con(PL_, aplasta=1)), (a + .30, con(OVILLO, girar=(20, 0, 0), raiz=(0, .40, -.10))), (b - .04, con(VUELO, girar=(0, 0, 0), raiz=(0, .12, 0), manos=FLEX)), (b + .08, con(REPOSO, cad=(0, -.16, 0), aplasta=.93, manos=FLEX)), (b + .32, con(REPOSO, manos=FLEX, cab=(-6, -8, 0), pecho=(-10, 0, 0), boca=10)), (b + .85, con(REPOSO, manos=FLEX, cab=(-6, -8, 0), pecho=(-10, 0, 0), boca=10)), (5.75, REPOSO))
    if .70 < t < a: p = con(p, raiz=(0, y, 0), cab=(-52 + 6*(y + .265)/-.145, 0, 0), aprieta=float(any(abs(t - q) < .10 for q in BA[2:])), boca=6 + 6*(-(y + .265)/.145), parp=(.10, .10))
    y_ = 4*.42*lim((t - a)/(b - a))*(1 - lim((t - a)/(b - a))); p = con(p, raiz=tuple(np.asarray(p['raiz'], float) + V(0, y_, 0)))
    en = brinca(t, .34, .86, R_HOMBRO, LOMO()) if t < 2 else (brinca(t, a - .02, b + .10, LOMO(), R_HOMBRO)); cu = [pulso(t, q - .10, q - .02, q + .14, q + .24) for q in BA]; k = max(cu); par = cu[1] + cu[3] > cu[0] + cu[2]; fx = une(*[palabra('FxN1' if i % 2 == 0 else 'FxN2', t, q - .04, q + .42, (-.10, 1.18, .10), .62, (0, -30, 0), .003) for i, q in enumerate(BA)], onda(0, t, b, 0, .05, .7, .35, alto=.6))
    return con(p, fx=fx, roncha=dict(en=en, brazos=dict(D=(.030, .080*k*par + .040, .040), I=(-.030, .080*k + .040, .040)), cara='grito' if k > .3 or t > a else 'risa', ojos='feliz' if t > a else 'abre', cejas=(.004*k, 0), mira=(0, 10*k), aplasta=1 - .10*k))
entrena.previo = entrena.vuelve = (idle, T_ID)

def firma(t):
    """Una firma para la afición: ella escribe, Roncha pone el timbre, y un beso."""
    e1, e2, st = 1.05, 2.10, 2.55; tz = lim((t - e1)/(e2 - e1)); K_ = con(REPOSO, cab=(14, -10, 4), mira=(-4, -18), parp=(.30, .30), cejas=((.004, 2), (.010, -6)), manos={**REPOSO['manos'], '1I': mano((-.150, .800, .275), 'cuerpo', (.70, .25, .55), (0, .1, -1), (-1, -.5, .1), .55), '1D': mano((.135, .845, .330), 'cuerpo', (-.75, -.25, .30), (0, -.6, -.8), (1, -.2, .1), .75), '2D': MANOS0['1D'], '2I': MANOS0['1I']})
    CIN2 = {'2D': mano((.205, .600, .090), 'cadera', (-.55, -.35, .75), (-.85, -.3, -.5), (1, .1, -.35), .72), '2I': mano((-.205, .600, .090), 'cadera', (.55, -.35, .75), (.85, -.3, -.5), (-1, .1, -.35), .72)}; K_ = con(K_, manos={**K_['manos'], **CIN2}); w1, w2 = math.sin(TAU*3.4*t), math.cos(TAU*2.3*t); E_ = con(K_, manos={**K_['manos'], '1D': mano((.085 + .035*w2 + .05*tz, .835 + .030*w1, .345), 'cuerpo', (-.75, -.25, .30), (0, -.6, -.8), (1, -.2, .1), .75)}, lengua=.5, boca=4)
    MU = con(REPOSO, cab=(-2, -8, 0), parp=(.12, .12), boca=8, cejas=((.010, -6), (.010, -6)), manos={**REPOSO['manos'], **CIN2, '1I': mano((-.200, .940, .380), 'cuerpo', (.55, .45, .45), (0, .1, -1), (-1, -.5, .1), .55)}); BE = con(MU, cab=(6, -22, 0), cabp=(-.02, -.02, .04), parp=(.95, .95), boca=0, manos={**MU['manos'], '1I': mano((-.140, .880, .330), 'cuerpo', (.55, .45, .45), (0, .1, -1), (-1, -.5, .1), .55)}); TI = con(MU, cad=(0, 0, .04), pecho=(4, -16, 0), cab=(0, 0, 0), feliz=1.0, boca=12, manos={**MU['manos'], '1I': mano((-.16, .90, .46), 'cuerpo', (.05, .25, 1), (.2, .9, 0), (-1, -.3, .1), .0)}); AT_ = con(TI, manos={**TI['manos'], '1I': mano((-.36, 1.02, .02), 'cuerpo', (-.3, .8, -.3), (.2, .3, .9), (-1, -.1, -.2), .5)}, feliz=0.0, pecho=(-2, 18, 0))
    p = sec(t, (0, REPOSO), (.60, K_), (e1 - .10, K_), (e1, E_), (e2, E_), (e2 + .18, K_), (3.05, K_), (3.30, MU, 'r'), (3.62, MU), (3.80, BE), (4.00, BE), (4.18, AT_), (4.32, TI, 'a'), (4.70, TI), (5.35, REPOSO)); tv = 4.30
    def tarj(e):
        W_, x = e.W['Mano1I'], e.pos['Mano1I']; F_ = e.R0 @ giro(x=-24 + 20*sube(t, 3.05, 3.35), y=-14, z=4); return x + e.R0 @ V(.105, .085, .050), F_
    def fx(e):
        o = {}
        if .40 < t < tv + .75:
            c, F_ = tarj(e); s_ = 1.25*min(1, (t - .40)/.14)
            if t > tv: u = t - tv; c = c0[0] if 0 else V(-.05, 1.0, .52) + V(.10*u, 1.1*u - 1.5*u*u, 3.4*u); F_ = giro(x=-10 + 90*u, y=-14, z=900*u); s_ *= 1 - sube(t, tv + .55, tv + .74)
            o['FxTarjeta'] = dict(p=c, g=F_, s=s_); fi = lim((t - e1)/(e2 - e1))
            if fi > .02: o['FxFirma'] = dict(p=c, g=F_, s=(s_*fi, s_, s_)) if fi < 1 else dict(p=c, g=F_, s=s_)
        if .45 < t < 2.60: W_, x = e.W['Mano1D'], e.pos['Mano1D']; pu = x + W_ @ (V(0, 0, 0)) + e.R0 @ V(-.045, -.010, .055); o['FxLapiz'] = dict(p=pu, g=e.R0 @ giro(x=-38, z=-34 + 8*w1*(e1 < t < e2)), s=1.25*min(1, (t - .45)/.12)*(1 - sube(t, 2.45, 2.58)))
        return une(o, corazon(0, t, 3.88, (-.10, 1.02, .42), .55), corazon(1, t, 4.36, (.05, 1.25, .30), .45), estalla(5, t, st, (-.02, .90, .42), .22))
    sal = pulso(t, 2.22, st, st + .04, st + .34); en = lugar('pecho', tuple(np.asarray(R_HOMBRO['p'], float) + V(.10, .10*math.sin(math.pi*sal) - .02*sal, .22)*sal), (28*sal, -10 + 20*sal, 4), 1.14)
    return con(con_parp(p, guino(t, .8, 3.45)), fx=fx, roncha=dict(en=en, brazos=dict(I=tuple(V(-.050, -.030, .050)*(1 - sal) + V(-.010, .010, .095)*sal), D=tuple(V(.045, -.040, .035)*(1 - sal) + V(.030, .010, .095)*sal)), cara='grito' if 2.3 < t < 3.0 or t > 4.2 else 'risa', ojos='feliz' if 2.62 < t < 3.2 or 4.3 < t < 5.0 else 'abre', mira=(16*pulso(t, .5, .8, 2.2, 2.4), -8*pulso(t, .5, .8, 2.2, 2.4))))
firma.previo = firma.vuelve = (idle, T_ID)

T_DU = 6.0
DORMIDA = con(SILLON, cadg=(-40, 0, 0), cab=(-12, -10, 14), cabp=(0, 0, .01), paz=1.0, cejas=((.004, -8), (.004, -8)), gaster=(30, 0), pies=dict(D=pie(.05, 0, .44, giro=16, talon=-38), I=pie(-.02, 0, .30, giro=-22, talon=-6)), manos={'1D': mano((.170, 1.04, -.130), 'pecho', (-.75, .5, -.2), None, (1, .5, .1), .1), '1I': mano((-.40, .14, .10), 'mundo', (-.5, -.7, .5), None, None, .1), '2D': mano((.110, .665, .155), 'pecho', (-.95, .1, .1), (0, 0, -1), (1, -.4, .3), .15), '2I': mano((-.110, .650, .160), 'pecho', (.95, -.10, .1), (0, 0, -1), (-1, -.4, .3), .15)})
def duerme(t):
    """Duerme en su propia panza. Roncha, dormido, cuenta en sueños: uno... dos... y ella levanta el hombro, también dormida."""
    w = TAU*t/3.0; r = .5 - .5*math.cos(w); a, b = 3.35, 4.05; ho = pulso(t, b + .10, b + .20, b + .55, b + .95); g = [pulso(t, h - .14, h - .02, h + .03, h + .22) for h in (a, b)]; al = max(pulso(t, h - .34, h - .16, h - .10, h) for h in (a, b)); br_ = mano((-.33, .96, .10), 'pecho', (-.35, .9, .15), None, (-1, -.1, -.2), .85)
    p = con(DORMIDA, respira=1.8*r, cad=(0, -.255 + .010*r, -.06), cadg=(-40 + 1.5*r, 0, -5*ho), pecho=(4 - 2.5*r - 8*ho, 12*ho, -10*ho), panzon=1.10 + .035*r, cab=(-12 - 2.5*r + 6*ho, -10, 14 - 8*ho), boca=2 + 7*r, gaster=(30 + 2*r, 0), hombros=(0, 1.4*ho), manos={**DORMIDA['manos'], '1I': mezcla(DORMIDA['manos']['1I'], br_, ho)}, antenas=((-14 + 4*r, 6), (-16 + 4*r, 6)))
    fx = une(palabra('FxN1', t, a, a + .55, (-.42, .92, .20), .46, (0, -30, 0)), palabra('FxN2', t, b, b + .55, (-.42, .92, .20), .46, (0, -30, 0)))
    for i in range(3):
        u = (t/3.0 + i/3) % 1.0
        if not (a - .2 < t < b + .9): fx[f'FxZeta{i}'] = dict(p=(.22 + .16*u + .03*math.sin(u*9), 1.02 + .50*u, .10), g=(0, -20, 14*math.sin(u*6)), s=1.15*math.sin(math.pi*u)**.7*(1 - pulso(t, a - .5, a - .2, b + .9, b + 1.2)))
    k = max(g); return con(p, fx=fx, roncha=dict(en=lugar('pecho', (.02, .795, .150 + .006*r), ejes((0, .55, .85), (-.35, -.6, .75)), 1.2), ojos='cierra', cara='muda' if k < .3 and al < .3 else 'grito', aplasta=1 + .06*r, brazos=dict(D=(.050, -.030, .020), I=tuple(V(-.050, -.030, .020)*(1 - max(k, al)) + V(-.045, .070, .030)*al*(1 - k) + V(-.045, -.055, .050)*k)), late=.8))

ALZA_C = lambda y=1.44, s=1.7: lugar('cuerpo', (0, y, .02), (-14, 0, 0), s)
def victoria(t):
    """¡Campeona otra vez! Levanta el cinturón, salta, y se lo pasa a Roncha para la foto. Pesa más que Roncha."""
    j = (1.15, 1.75); y1, _ = salto(t, j[0], j[0] + .46, .34); y2, _ = salto(t, j[1], j[1] + .46, .40); y = y1 + y2; ar = pulso(t, .55, .85, 2.55, 2.85); su = lambda s, dx=0: mano((s*.235 + dx, 1.355, .015), 'cuerpo', (-s*.1, 1, .0), (0, 0, -1), (s*1, -.1, -.1), .8)
    TO_ = con(REPOSO, cab=(20, 0, 0), mira=(0, -16), manos={**CRUZ, '1D': mano((.150, .610, .150), 'cuerpo', (-.5, -.1, .6), (-.9, 0, 0), (1, -.1, -.3), .7), '1I': mano((-.150, .610, .150), 'cuerpo', (.5, -.1, .6), (.9, 0, 0), (-1, -.1, -.3), .7)}); AL = con(REPOSO, cad=(0, .02, 0), cadg=(-4, 0, 0), pecho=(-8, 0, 0), cab=(-10, 0, 0), feliz=1.0, boca=16, cejas=((.010, -8), (.010, -8)), manos={'1D': su(1), '1I': su(-1), '2D': FLEX['2D'], '2I': FLEX['2I']}); PA_ = con(REPOSO, cab=(8, -34, 0), mira=(-14, -12), pecho=(6, -14, 0), parp=(.2, .2), cejas=((.012, -6), (.012, -6)), boca=6, manos={**CRUZ, '1D': mano((.02, .56, .42), 'cuerpo', (-.5, -.2, .8), (0, .5, 0), (1, -.1, -.2), .5), '1I': mano((-.33, .56, .36), 'cuerpo', (-.1, -.2, .9), (0, .5, 0), (-1, .1, -.2), .5)}); OP = con(REPOSO, cab=(12, -36, 0), mira=(-14, -18), parp=(-.2, -.2), pup=.7, cejas=((.024, -14), (.024, -14)), boca=12, manos={**REPOSO['manos'], '1D': mano((.03, .93, .235), 'pecho', (-.6, .7, .1), (0, 0, -1), (1, -.4, .2), .1)})
    p = sec(t, (0, REPOSO), (.35, TO_), (.55, TO_), (.90, AL, 'r'), (2.50, AL), (2.95, PA_), (3.20, PA_), (3.42, OP, 'r'), (4.20, OP), (4.95, REPOSO)); la = 14*math.sin(TAU*(t - .9)/.60)*pulso(t, .9, 1.1, 2.3, 2.5); aire = lim(y/.06)
    if y > 0 or .95 < t < 2.4: p = con(p, raiz=(0, y, 0), cadg=(-4, 0, .5*la), cab=(-10, 0, -.6*la), pies=dict(D=[(1 - aire, pie(0, 0, 0)), (aire, pata(-.03, -.12, .02, 34))], I=[(1 - aire, pie(0, 0, 0)), (aire, pata(.03, -.02, -.12, 60))]), aplasta=1 - .07*sum(campana(t, q, .08) for q in (j[0], j[0] + .48, j[1], j[1] + .48)))
    P0 = lugar('cadera', tuple(B.V(0, .603, 0)), (0, 0, 0), 1.0); G0 = rlug(-.52, .46, 24, s=1.5); RP = V(-.52, 0, .46); ho = tuple(RP + V(0, .52, .02)); ca = float(ks(t, (3.22, 0), (3.50, 1, 'a'))); reb = .05*campana(t, 3.58, .08); PI = lugar('mundo', (RP[0] + .03, .085 + reb, RP[2] + .06), (-84, 24, 0), 1.7); ci = cadena(t, P0, (.55, .85, ALZA_C()), (2.55, 2.95, lugar('mundo', ho, (-60, 0, 0), 1.7)), (3.24, 3.46, PI), (4.25, 4.62, P0)) if t > .5 else None
    en = brinca(t, 2.30, 2.75, R_HOMBRO, G0) if t < 3.6 else (brinca(t, 4.36, 4.78, G0, R_HOMBRO)); ap = float(ks(t, (3.24, 1.0), (3.46, .24, 'a'), (3.60, .34), (3.72, .30), (4.20, .30), (4.32, 1.25, 'd'), (4.46, 1.0))); ha = pulso(t, 2.75, 2.92, 3.24, 3.34); al = pulso(t, .8, 1.0, 2.2, 2.35); fuera = pulso(t, 3.50, 3.62, 4.2, 4.3)
    return con(p, cinturon=ci if .5 < t < 4.66 else None, fx=une(onda(0, t, j[0] + .46, 0, .05, .6, .3, alto=.5), onda(1, t, j[1] + .46, 0, .05, .7, .3, alto=.5), palabra('FxPlop', t, 3.46, 3.95, (-.50, .62, .50), .36, (0, -12, 0)), {'FxDestello': dict(p=(-.05, 1.50 + y, .22), g=(0, -20, 90*t), s=.42*pulso(t, .95, 1.03, 1.10, 1.3))} if .95 < t < 1.3 else {}),
        roncha=dict(en=en, aplasta=ap, brazos=dict(D=tuple(V(.040, .105, .010)*max(al, ha) + V(.085, -.020, .050)*fuera + V(.045, -.040, .035)*(1 - max(al, ha, fuera))), I=tuple(V(-.040, .105, .010)*max(al, ha) + V(-.085, -.020, .050)*fuera + V(-.045, -.040, .035)*(1 - max(al, ha, fuera)))), cara='grito' if t < 3.24 or 3.46 < t < 3.9 else ('puchero' if t < 4.25 else 'risa'), ojos='feliz' if .8 < t < 2.3 else ('cierra' if 3.42 < t < 3.75 else 'abre'), mira=(0, 24*ha)))
victoria.previo = victoria.vuelve = (idle, T_ID)

# ------------------------------------------------------------------------------ reacciones
TUMBA = con(None, girar=(-84, 0, 0), raiz=(0, -.455, 0), cadg=(6, 0, 0), panza=(0, 0, 0), pecho=(0, 0, 0), cab=(16, 0, 0), aprieta=1.0, boca=8, cejas=((.006, -8), (.006, -8)), gaster=(62, 0), manos={'1D': mano((.46, .93, -.06), 'cuerpo', (.8, .5, .1), (0, 0, 1), (.3, -.2, .9), .1), '1I': mano((-.46, .93, -.06), 'cuerpo', (-.8, .5, .1), (0, 0, 1), (-.3, -.2, .9), .1), '2D': mano((.34, .52, -.02), 'cuerpo', (.7, -.6, .1), (0, 0, 1), (.3, -.1, .9), .1), '2I': mano((-.34, .52, -.02), 'cuerpo', (-.7, -.6, .1), (0, 0, 1), (-.3, -.1, .9), .1)}, pies=dict(D=pata(.05, .02, .10, 6), I=pata(-.05, -.06, .02, 6)))
def golpe(t):
    H_ = con(GUARDIA, cad=(0, -.06, -.06), cadg=(-6, 0, 0), pecho=(-16, 10, 4), cab=(-26, 16, 8), aprieta=1.0, boca=12, cejas=((.010, -10), (.010, -10)), cresta=1.12, antenas=((-24, 8), (-24, 8)), manos={**GARRA, '1D': mano((.36, .90, .10), 'cuerpo', (.4, .8, .2), None, (1, -.4, -.2), .1), '1I': mano((-.42, .92, .02), 'cuerpo', (-.4, .8, .2), None, (-1, -.4, -.2), .1)}); p = sec(t, (0, GUARDIA), (.10, H_, 'd'), (.17, H_), (.58, GUARDIA)); r = pulso(t, .02, .08, .18, .45)
    return con(p, roncha=dict(en=lugar('pecho', tuple(np.asarray(R_HOMBRO['p'], float) + V(0, .10*r, -.03*r)), (0, -10, 4 + 20*r), 1.14), cara='grito' if t < .4 else 'risa', brazos=dict(I=tuple(V(-.045, .020, .070)*(1 - r) + V(-.050, .075, -.010)*r), D=tuple(V(.050, .020, .070)*(1 - r) + V(.050, .075, -.010)*r)), cejas=(0, 10 - 20*r)), fx=estalla(0, t, .02, (-.03, 1.08, .40), .50))
golpe.previo = golpe.vuelve = (guardia, T_GU)
def golpe_fuerte(t):
    """De espaldas a la lona. Y se para de un salto, sin manos: tiene resortes en vez de rodillas."""
    a, b, c = .52, .92, 1.34; H1 = con(GUARDIA, girar=(-26, 0, 0), raiz=(0, .10, -.10), pecho=(-18, 0, 0), cab=(-20, 0, 0), aprieta=1.0, boca=20, lengua=.4, manos=ABRE, pies=dict(D=pata(-.02, .02, .22, -20), I=pata(.02, -.06, .10, -20)), cresta=1.2); T_ = TUMBA; O_1 = con(OVILLO, girar=(-112, 0, 0), raiz=(0, -.34, 0), gaster=(20, 0), parp=(.1, .1), boca=0); V1 = con(VUELO, girar=(-30, 0, 0), raiz=(0, .10, .02)); y, u = salto(t, b, c, .26)
    p = sec(t, (0, GUARDIA), (.13, H1, 'd'), (.22, H1), (a, T_, 'a'), (.68, T_), (b, O_1), (b + .16, V1, 'd'), (c - .05, con(VUELO, girar=(6, 0, 0), raiz=(0, 0, 0), manos=GARRA)), (c + .06, con(GUARDIA, cad=(0, -.17, 0), aplasta=.93)), (1.60, GUARDIA)); re = .045*campana(t, a + .09, .08); p = con(p, raiz=tuple(np.asarray(p['raiz'], float) + V(0, y + re, 0))); w = pulso(t, .04, .16, c - .10, c + .06)
    return con(p, viento=(0, .4*w, 0), roncha=mezcla({**RO0, 'en': R_HOMBRO, 'cara': 'grito', 'brazos': dict(I=(-.045, .020, .070), D=(.050, .020, .070))}, {**RO0, **colgado((0, -.9, .5), (-.8, .3, .6), .22, 1.2)}, w), fx=une(estalla(0, t, .02, (-.03, 1.06, .42), .78), onda(0, t, a, 0, -.35, .95, .38, alto=.7), terrones(t, a, (0, .04, -.35), 0, 6, .55), onda(1, t, c, 0, .05, .7, .35, alto=.6)))
golpe_fuerte.previo = golpe_fuerte.vuelve = (guardia, T_GU)
T_AT = 1.8
def aturdido(t):
    w = TAU*t/T_AT; s, c = math.sin(w), math.cos(w); M = {i: mano(tuple(np.asarray(CUELGA[i]['p'], float) + V(.03*s, 0, .05*c)), 'pecho', CUELGA[i]['d'], None, None, .1) for i in BR}
    p = con(REPOSO, cad=(.050*s, -.055 + .015*math.cos(2*w), .02*c), cadg=(6 + 4*c, 0, -5*s), pecho=(8 + 6*c, 8*s, 9*s), cab=(8 + 9*c, 8*s, 15*s), mareo=1.0, parp=(-.2, -.2), boca=12, lengua=.8, cejas=((.012, -14), (.012, -14)), antenas=((20*c, 14*s), (-20*c, 14*s)), manos=M, pies=dict(D=pie(-.02, 0, .06 + .0*c, giro=26, talon=0), I=pie(.03, 0, -.02, giro=-30, talon=10 + 8*s)), gaster=(8*c, 14*s))
    return con(p, fx={'FxMareo': dict(p=(.05*s, 1.44, .04), g=(6, 360*t/T_AT, 0), s=1.05)}, roncha=dict(en=lugar('pecho', tuple(R_HOMBRO['p']), (0, -10, 4 + 10*s), 1.14), cara='muda', mira=(24*s, 10*c), brazos=dict(I=(-.050, -.020 + .02*s, .040), D=(.050, -.020 - .02*s, .040))))

# ------------------------------------------------------------------------------ despedida
GY_ = 58.0
def muerte(t):
    """Cae de espaldas. Roncha corre a contar: uno... dos... y ella no levanta el hombro. La mano le tiembla en el aire. El tres no lo dice.
    La tapa con la capa y le levanta el brazo: invicta."""
    ca = 1.42; n1, n2 = 3.00, 3.80; TB = con(TUMBA, girar=(-84, GY_, 0), aprieta=0, paz=1.0, boca=5, cab=(24, -42, -12), cejas=((.004, -10), (.004, -10)), antenas=((-40, -14), (-40, -14)), cresta=.92); H1 = con(GUARDIA, cad=(0, -.02, -.10), cadg=(-14, 0, 0), pecho=(-22, 0, 0), cab=(-34, 10, 8), aprieta=1.0, boca=18, manos=ABRE, cresta=1.15); q = math.sin(t*15); S1 = con(REPOSO, girar=(-10, 26, 0), raiz=(0, .02, -.14), cadg=(-6, 0, 0), pecho=(-10, 0, 8*math.sin(t*9)), cab=(-6, 0, 12*math.sin(t*9)), mareo=1.0, boca=14, manos={i: mano(tuple(np.asarray(ABRE[i]['p'], float) + V(0, .10*q*LAD[i[1]], .10*math.cos(t*15))), 'cuerpo', ABRE[i]['d'], (0, 0, 1), ABRE[i]['codo'], 0) for i in BR}, pies=dict(D=pie(-.08, .02 + .05*max(0, q), -.10 + .05*q, talon=44), I=pie(.08, .02 + .05*max(0, -q), -.10 - .05*q, talon=44)))
    p = sec(t, (0, GUARDIA), (.14, H1, 'd'), (.28, H1), (.50, S1), (1.02, S1), (ca, con(TB, paz=0, mareo=1.0), 'a'), (ca + .5, TB), (9.8, TB)); re = .05*campana(t, ca + .10, .09); ho = .5*pulso(t, 4.22, 4.42, 4.46, 4.62) + .75*pulso(t, 4.66, 4.92, 4.98, 5.22)          # el hombro lo intenta dos veces
    R_T = ry(math.radians(GY_)); aP = lambda x, y, z: tuple(R_T @ V(x, y, z)); br_ = mano(aP(-.320, .36, -.42), 'mundo', aP(-.35, .9, .1), None, aP(-1, .3, .2), .6); arr = pulso(t, 7.30, 7.85, 20, 21); toq = pulso(t, 8.55, 8.72, 20, 21); ALZ = mano(aP(.130, .610 + .012*math.sin(t*7)*(1 - toq), -.190), 'mundo', aP(.05, 1, .10), aP(-1, .2, 0), aP(.6, .2, .8), .85*(1 - toq) + .05*toq)
    p = con(p, raiz=tuple(np.asarray(p['raiz'], float) + V(0, re, 0)), pecho=tuple(np.asarray(p['pecho'], float) + V(0, 13*ho, -9*ho)), hombros=(0, 1.2*ho), boca=5 + 3*ho)
    if t > 4.2: p = con(p, manos={**p['manos'], '1I': mezcla(p['manos']['1I'], br_, .75*ho), '1D': mezcla(p['manos']['1D'], ALZ, arr)})
    # ---- Roncha
    s_ = 1.5; L0 = aP(-.80, 0, .34); LA_ = aP(-.56, 0, .06); LB_ = aP(-.40, 0, .54); PE_ = aP(-.03, .225, .030); fr = lambda P, hacia: rlug(P[0], P[2], hacia, P[1], s_); mira_a = lambda P, Q: math.degrees(math.atan2(Q[0] - P[0], Q[2] - P[2])); HO = aP(.10, 0, -.20)
    gA = -86.0; en = brinca(t, 1.08, 1.66, R_HOMBRO, fr(L0, mira_a(L0, HO) + 40), .55); en = en if t < 1.75 else brinca(t, 1.70, 1.92, fr(L0, mira_a(L0, HO) + 40), fr(L0, mira_a(L0, HO)), .06); en = en if t < 2.10 else brinca(t, 2.12, 2.34, fr(L0, mira_a(L0, HO)), fr(tuple((np.asarray(L0) + np.asarray(LA_))/2), gA), .10); en = en if t < 2.34 else brinca(t, 2.34, 2.56, fr(tuple((np.asarray(L0) + np.asarray(LA_))/2), gA), fr(LA_, gA), .10)
    en = en if t < 5.8 else brinca(t, 5.82, 6.22, fr(LA_, gA), fr(LB_, mira_a(LB_, aP(0, 0, .3))), .14); en = en if t < 6.35 else brinca(t, 6.40, 7.00, fr(LB_, mira_a(LB_, aP(0, 0, .3))), lugar('mundo', PE_, ry(math.radians(-26)), s_), .34)
    gm = [pulso(t, h - .16, h - .02, h + .05, h + .24) for h in (n1, n2)]; al = pulso(t, 2.58, 2.78, n1 - .14, n1 - .02) + pulso(t, n1 + .14, n1 + .42, n2 - .14, n2 - .02) + pulso(t, n2 + .16, n2 + .50, 5.18, 5.72); du = pulso(t, 4.25, 4.5, 5.2, 5.4); k = max(gm); pena = pulso(t, 4.55, 4.90, 7.4, 7.8); te = .007*math.sin(t*50)*du; sost = pulso(t, 7.15, 7.45, 20, 21); cap = pulso(t, 6.15, 6.32, 6.90, 7.05)
    bI = V(-.050, -.035, .035)*(1 - min(1, al + k)) + V(-.030, .120, .020)*al + V(-.020, -.050, .080)*k + V(te, te, 0); mu = lugar('Mano1D', tuple(A_MANO))
    BRA = dict(I=tuple(bI), D=(.046, -.030, .040))
    if cap > .02: BRA = dict(I=tuple(V(-.030, .075, .050)*cap + np.asarray(BRA['I'])*(1 - cap)), D=tuple(V(.030, .075, .050)*cap + np.asarray(BRA['D'])*(1 - cap)))
    if t > 7.05: BRA = dict(D=[(1 - sost, lugar('roncha', tuple(O.O_ + V(.075, .06, .07)))), (sost, mu)], I=tuple(V(-.046, -.030, .040)*(1 - sost) + V(-.045, .085, .010)*sost))
    # ---- la capa la tapa: las dos puntas de abajo pasan por encima de ella
    toma = {}
    if 5.95 < t:
        w = sube(t, 6.0, 6.3); u = sube(t, 6.15, 7.05); 
        for cc, x0 in ((0, .24), (B.CO - 1, -.24), (B.CO//2, 0.0)): P0 = V(-.52 + .5*x0, .06, .50); P1 = V(x0, .245 - .10*abs(x0), .30 + .10*(cc == B.CO//2)); toma[12, cc] = (w, lugar('mundo', aP(*(P0*(1 - u) + P1*u + V(0, .26*math.sin(math.pi*u), 0)))))
    fx = une(estalla(0, t, .02, (-.03, 1.06, .42), .80), onda(0, t, ca, *aP(0, 0, -.25)[::2], 1.05, .42, alto=.8), terrones(t, ca, aP(0, .05, -.25), 0, 9, .6), palabra('FxN1', t, n1, n1 + .60, aP(-.56, .62, .06), .56, (0, -24, 0)), palabra('FxN2', t, n2, n2 + .60, aP(-.56, .62, .06), .56, (0, -24, 0)), estalla(5, t, 8.62, aP(.11, .70, -.16), .26), corazon(0, t, 8.70, aP(.08, .80, -.14), .55, 1.1), corazon(1, t, 8.95, aP(.20, .72, -.14), .42, 1.1))
    p = con(p, viento=tuple(R_T @ V(4.5, 0, -3.0)*pulso(t, .15, .40, 1.45, 1.75)))
    return con(p, fx=fx, capa=dict(toma=toma, libre=t > 2.2), roncha=dict(en=en, brazos=BRA, cara='grito' if t < 1.7 or k > .3 or t > 8.65 else ('puchero' if 4.55 < t < 8.5 else 'muda'), ojos='cierra' if 1.62 < t < 1.80 or 5.42 < t < 5.72 else ('feliz' if t > 8.65 else 'abre'), agua=pena, mira=(30*pulso(t, 3.28, 3.45, 3.60, 3.72) + 34*pulso(t, 4.05, 4.25, 5.25, 5.5), -8*pulso(t, 2.0, 2.2, 5.6, 5.9) - 12*pulso(t, 5.25, 5.5, 5.8, 6.0) + 22*sost), cejas=(.004*pena, -16*pena), aplasta=1 - .07*pulso(t, 5.2, 5.6, 5.8, 6.0) - .12*campana(t, 1.67, .08) - .06*k, late=1.0))
A_MANO = V(.314, .508, .052)
muerte.previo = (guardia, T_GU)

# ------------------------------------------------------------------------------ lista
LISTA = [('Idle_loop', T_ID, 'idle'), ('Guardia_loop', T_GU, 'guardia'), ('Caminar_loop', 1.2, 'caminar'), ('Correr_loop', .70, 'correr'), ('Te_vio', 3.0, 'te_vio'), ('Posa', 5.35, 'posa'), ('Relevo_sola', 3.6, 'relevo_sola'), ('Se_rasca', 4.4, 'se_rasca'), ('Peine', 4.9, 'peine'), ('Lava_la_mascara', 8.0, 'lava_la_mascara'), ('Entrena', 5.8, 'entrena'), ('Firma', 5.4, 'firma'), ('Duerme_loop', 6.0, 'duerme'), ('Victoria', 5.0, 'victoria'),
         ('Golpe', .60, 'golpe'), ('Golpe_fuerte', 1.60, 'golpe_fuerte'), ('Aturdido_loop', 1.8, 'aturdido'), ('Muerte', 9.8, 'muerte')]
CLIPS = [(n, d, globals()[f] if n.endswith('_loop') else empalma(globals()[f], d, *((.05,) if n.startswith(('Golpe', 'Muerte')) else ()))) for n, d, f in LISTA if f in globals()]
_G = {}
def todos():
    try: import pulga_ataques as AT; return CLIPS + AT.CLIPS
    except ImportError: return CLIPS
def _llave(n):
    """Archivo donde queda guardado un clip ya horneado: cambia si cambia su función, las posturas, el actor, los efectos o el modelo."""
    import hashlib, inspect, tempfile
    aqui = os.path.dirname(os.path.abspath(__file__)); h = hashlib.md5(); f = next(q[2] for q in todos() if q[0] == n); fuente = lambda g: inspect.getsource(inspect.unwrap(g)); h.update(fuente(f).encode()); h.update(repr(next(q[1] for q in todos() if q[0] == n)).encode())
    for a in ('previo', 'vuelve'): q = getattr(f, a, None); h.update((fuente(q[0]) + repr(q[1])).encode() if q else b'-')
    AT = sys.modules.get('pulga_ataques'); src = open(os.path.join(aqui, 'pulga_clips.py'), encoding='utf-8').read(); h.update(src[:src.index('def idle(t)')].encode()); h.update(repr(sorted(AT.GOLPES.items())).encode() if AT and f in [q[2] for q in AT.CLIPS] else b'')
    if AT and f in [q[2] for q in AT.CLIPS]: h.update(open(os.path.join(aqui, 'pulga_ataques.py'), encoding='utf-8').read().split('# === ATAQUES')[0].encode()); h.update(inspect.getsource(AT.RIVAL[n]).encode() if n in AT.RIVAL else b'')
    for a in ('pulga_actor.py', 'pulga.py', 'pulga_cuerpo.py', 'pulga_formas.py', 'pulga_roncha.py', 'pulga_fx.py', 'blando.py', 'pano.py', 'pulga_arcos.json'): r = os.path.join(aqui, a); h.update(open(r, 'rb').read() if os.path.exists(r) else b'')
    return os.path.join(tempfile.gettempdir(), 'pulga_horneado', f'{n}_{h.hexdigest()[:12]}.pkl')
def _uno(n):
    m, res = _G['m'], _G['res']; nom, T_, f = next(q for q in todos() if q[0] == n); return hornear(m, res, nom, T_, f)
def animar(m, solo=None, procesos=2):
    a = Actor(m); _G['m'], _G['res'] = m, Resortes(a); L = [q[0] for q in sorted([q for q in todos() if solo is None or q[0] in solo], key=lambda q: -q[1])]; R, faltan = [], []
    for n in L: f_ = _llave(n); (R.append(pickle.load(open(f_, 'rb'))) if os.path.exists(f_) else faltan.append(n))          # lo que no cambió no se vuelve a hornear
    if len(faltan) > 2: preparar(_G['res'], (idle, T_ID), (guardia, T_GU))
    if procesos > 1 and len(faltan) > 1:
        with mp.get_context('fork').Pool(procesos) as p: N_ = p.map(_uno, faltan, 1)
    else: N_ = [_uno(n) for n in faltan]
    for r in N_: f_ = _llave(r[0]); os.makedirs(os.path.dirname(f_), exist_ok=True); pickle.dump(r, open(f_ + '.tmp', 'wb')); os.replace(f_ + '.tmp', f_)
    R += N_; o = [q[0] for q in todos()]; [guardar_clip(m, r) for r in sorted(R, key=lambda r: o.index(r[0]))]
