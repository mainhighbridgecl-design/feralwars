"""Lo que hace el Cangrejo boxeador: 36 acciones, con técnica de boxeo de verdad.

Cómo pega: el golpe nace en el pie, sigue la cadera, después el tronco y el hombro, y el puño llega último y acelerando (cangrejo_actor.sec con
la forma "g"). La muñeca siempre derecha, la otra mano no abandona la guardia y los ojos no se despegan del rival. Entre golpe y golpe
vuelve a la guardia. Rebota en la punta de los pies: nunca está quieto.
"""
import math
import numpy as np
from prismas import *
from cangrejo_actor import *
from cangrejo_poses import *

PARA_JUEGO = False          # True (cangrejo_juego.py): los choques de los golpes los pone el juego, no el clip
G = GUARDIA; J, X, H, U, HI, E, P, CC = (GOLPES[k] for k in ('jab', 'directo', 'gancho', 'uppercut', 'higado', 'esquiva', 'pendulo', 'cerrada'))
IMP = {}          # dónde pega cada golpe, en el mundo (lo llena prep)
def prep(m):
    a = Actor(m)
    for n, l, q in (('jab', 'D', J), ('directo', 'I', X), ('gancho', 'D', GI), ('uppercut', 'I', UI), ('higado', 'D', HI), ('derecha', 'I', HR)): IMP[n] = nudillos(a.resolver(con(q)), l, .33)

def mas(p, **k):
    """Suma corrimientos a una postura: mas(p, cad=(..), torso=(..), D=(x, y, z), I=(..))  (D e I: las muñecas)."""
    q = dict(p); br = dict(q['brazos'])
    for n, v in k.items():
        if n in 'DI':
            f = lambda b: dict(b, p=tuple(np.asarray(b['p'], float) + v)); br[n] = f(br[n]) if isinstance(br[n], dict) else [(w, f(b)) for w, b in br[n]]
        elif n == 'pies': q['pies'] = {l: dict(q['pies'][l], **{a: q['pies'][l][a] + b for a, b in v.get(l, {}).items()}) for l in 'DI'}
        else: q[n] = tuple(np.asarray(q[n], float) + v) if isinstance(q[n], tuple) else q[n] + v
    q['brazos'] = br; return q
def parpadea(t, *cuando): return max([campana(t, c, .085) for c in cuando] + [0.0])
def vivo(p, t, k=1.0, f=1.875, blink=()):
    """Encima de cualquier postura: el rebote en la punta de los pies, la respiración y el parpadeo."""
    h = .5 - .5*math.cos(TAU*f*t); s1 = seno(t, 1.6); b = parpadea(t, *blink); a = p.get('parp', (0, 0))
    return mas(dict(p, respira=.35 + .35*seno(t, 1.6), parp=(a[0] + (1 - a[0])*b, a[1] + (1 - a[1])*b)), cad=(0, -.008*k + .020*h*k, .010*s1*k), torso=(1.2*s1*k, -2*s1*k, 1.2*seno(t, 3.2)*k), D=(.004*s1*k, (.010*seno(t, 1.6, .15) - .006*h)*k, .010*s1*k), I=(0, (.008*seno(t, 1.6, .3) - .006*h)*k, .006*s1*k), pies=dict(D=dict(talon=9*h*k), I=dict(talon=8*h*k)))

# ------------------------------------------------------------------------------ posturas de paso
JC = mas(G, cad=(-.010, -.018, -.018), torso=(2, 5, 0), D=(.012, -.012, -.055))                                                          # junta el jab, apenas
XC = g_(cad=(-.030, -.080, -.040), cadg=(3, -30, 0), torso=(7, -14, 4), brazos=dict(D=golpe((.235, .800, .430), do=(.80, .45, .10), codo=(.05, -1, .05)), I=golpe((-.215, .775, .365), do=(-.75, .35, .55), codo=(.30, -1, -.25), en='torso')), pies=dict(D=PIES['D'], I=dict(PIES['I'], talon=10)), ceno=(20, 20), boca=-2)
GC = g_(cad=(.045, -.085, .045), cadg=(4, 2, 0), torso=(9, 8, -5), brazos=dict(D=golpe((.500, .800, .330), do=(.55, .85, 0), codo=(1, .02, -.75), fijo=1), I=DER_G), pies=dict(D=dict(PIES['D'], talon=6), I=dict(PIES['I'], talon=26)), ceno=(22, 22), boca=-2)          # carga del gancho
GI = g_(pies=H['pies'], cad=(-.005, -.060, .040), cadg=(3, -34, 0), torso=(8, -13, -4), hombros=H['hombros'], brazos=dict(D=golpe((.225, .900, .625), do=(.10, .90, .30), codo=(1, .05, -.15), fijo=1), I=H['brazos']['I']), ceno=(26, 26), cejas=((-.010, 22), (-.010, 22)), boca=9)          # el gancho, justo cuando pega
UC = g_(cad=(-.045, -.185, -.010), cadg=(7, -30, 4), torso=(17, -14, 11), brazos=dict(D=golpe((.215, .840, .420), do=(.80, .45, .10), codo=(.05, -1, .05)), I=golpe((-.330, .560, .190), do=(-.45, .10, 1), codo=(.45, -.6, -.8))), pies=dict(D=PIES['D'], I=dict(PIES['I'], talon=30)), ve=(0, 1.15, 2.0), ceno=(22, 22), boca=-3, tallos=((-10, 4), (-10, 4)))          # se junta abajo
UI = con(U, brazos=dict(D=U['brazos']['D'], I=golpe((-.110, .845, .590), do=(0, -.05, 1), codo=(.35, -1, .15))), cad=(.005, -.045, .045), torso=(0, 16, 4), cadg=(0, 16, 0))
U2 = mas(U, raiz=(0, .045, .02), cad=(0, .015, 0), torso=(-5, 4, 0), I=(.010, .050, -.010), pies=dict(D=dict(y=.030, talon=22), I=dict(y=.045, talon=8)))
HC = g_(cad=(.085, -.165, .035), cadg=(8, 0, -4), torso=(20, 6, -16), brazos=dict(D=golpe((.440, .580, .270), do=(.60, .70, .20), codo=(1, -.25, -.9), fijo=1), I=golpe((-.225, .830, .250), do=(-.80, .10, .60), codo=(.05, -1, .15))), pies=dict(D=pie(x=.050, z=.215, giro_=-20), I=pie(x=-.03, z=-.140, talon=26, giro_=-20)), ve=(0, .75, 1.8), ceno=(24, 24), boca=-2)
HR = g_(pies=dict(D=pie(x=-.01, z=.190, giro_=-12), I=pie(x=.010, z=-.115, talon=50, giro_=26)), cad=(.015, -.060, .050), cadg=(4, 26, 0), torso=(9, 15, 5), hombros=dict(I=(-.020, .045, .035)), brazos=dict(I=golpe((-.210, .895, .625), do=(-.10, .90, .30), codo=(1, .05, -.15), fijo=1), D=golpe((.255, .800, .250), do=(.85, .15, .45), codo=(.10, -1, .05))), ceno=(26, 26), cejas=((-.010, 22), (-.010, 22)), boca=9)          # gancho de derecha
HR2 = mas(HR, cadg=(0, 10, 0), torso=(0, 6, 0), I=(.190, .010, -.030))
EI = g_(pies=dict(D=pie(x=.035, z=.170, giro_=-16), I=pie(x=-.02, z=-.145, talon=26, giro_=-20)), cad=(.085, -.085, .005), cadg=(3, -28, -5), torso=(10, -8, -20), brazos=dict(D=golpe((.330, .760, .390), do=(.85, .30, .20), codo=(.10, -1, 0)), I=golpe((-.130, .800, .290), do=(-.80, .10, .60), codo=(.10, -1, .1))), parp=(.05, .05), abre=(1.04, 1.04), tallos=((4, 14), (4, -6)), boca=3)          # esquiva a su izquierda
AB = g_(cad=(0, -.205, .010), cadg=(8, -14, 0), torso=(22, -2, 0), brazos=dict(D=golpe((.175, .830, .420), do=(.90, .15, .40), codo=(.10, -1, 0)), I=golpe((-.185, .825, .380), do=(-.90, .10, .45), codo=(.10, -1, 0))), ve=(0, 1.25, 2.0), parp=(.05, .0), tallos=((-14, 4), (-14, 4)), boca=2)          # abajo del todo
PI = con(P, cad=(-.095, -.150, .015), cadg=(9, -20, 5), torso=(20, -8, 14), brazos=dict(D=golpe((.140, .830, .410), do=(.90, .15, .40), codo=(.10, -1, 0)), I=golpe((-.270, .810, .340), do=(-.88, .10, .35), codo=(.10, -1, 0))))
SUELTO = g_(cadg=(1, -10, 0), torso=(1, -2, 2), cad=(0, -.018, 0), pies=dict(D=pie(x=.01, z=.080, giro_=-6), I=pie(x=-.02, z=-.070, giro_=-14)), brazos=dict(D=golpe((.400, .560, .330), do=(.90, .30, .10), codo=(.45, -1, -.3)), I=golpe((-.420, .550, .230), do=(-.90, .30, .10), codo=(.45, -1, -.3))), parp=(.40, .22), ceno=(8, 8), boca=4)          # manos abajo, descansado

# ------------------------------------------------------------------------------ efectos de los golpes
def rayas_(t, l, t0, t1, k=1.0, n=0):
    v = pulso(t, t0, t0 + .05, t1, t1 + .10)
    if v <= .02: return lambda e: {}
    return lambda e: {f'FxRecta{n}': dict(p=e.pos['Guante' + l] + e.W['Guante' + l] @ V(0, .16, 0) - e.W['Cuerpo'] @ V(0, 0, .26), g=e.W['Cuerpo'], s=np.array([1, 1, .4 + .6*v])*k*(.35 + .65*v))}
def luna(t, l, t0, t1, plano='piso', n=0, c=(0, 0, .06), k=1.0):
    """Media luna que sigue al guante: la punta ancha va en el guante y la fina queda atrás."""
    v = pulso(t, t0, t0 + .06, t1, t1 + .13)
    if v <= .02: return lambda e: {}
    def f(e):
        q = e.pos['Guante' + l] + e.W['Guante' + l] @ V(0, .17, 0); o = np.asarray(c, float)
        if plano == 'piso': d = V(q[0] - o[0], 0, q[2] - o[2]); r = max(.30, np.linalg.norm(d)); a = math.degrees(math.atan2(d[2], d[0])); R = giro(x=90) @ giro(z=a - 62) if l == 'D' else giro(x=-90) @ giro(z=-a - 62); o = V(o[0], q[1], o[2])
        else: d = V(0, q[1] - o[1], q[2] - o[2]); r = max(.30, np.linalg.norm(d)); a = math.degrees(math.atan2(d[1], d[2])); R = giro(y=-90) @ giro(z=a - 62); o = V(q[0], o[1], o[2])
        return {f'FxLuna{n}': dict(p=o, g=R, s=np.array([r, r, .8 + .4*v])*k*(.75 + .25*v))}
    return f
def golpea(t, t0, donde, n=0, tam=.95, g=(0, 0, 0), dz=0.0): return (lambda e: {}) if PARA_JUEGO else (lambda e: estrella(t, t0, tuple(IMP[donde] + V(0, 0, dz)), n, tam, .30, g))
def avanza(p, dz): return mas(p, raiz=(0, 0, dz), pies=dict(D=dict(z=dz), I=dict(z=dz)))          # el cuerpo entero, con pies y todo
def polvito(t, t0, l, n0=0, k=.55, cuantos=3): return lambda e: polvo(t, t0, e.pos['Bota' + l]*V(1, 0, 1) + V(0, .01, 0), n0, cuantos, .16, k, .45, .05, semi=n0)
def gotas(t, t0, c, v=(0, 1.4, 1.0), n0=0, cuantas=3, abre=1.2, k=.7):
    """Gotas de transpiración que saltan."""
    o = {}; u = t - t0
    if 0 <= u < .62:
        for i in range(cuantas): a = TAU*(i + .37*n0)/cuantas; q = np.asarray(c, float) + (np.asarray(v, float) + V(math.sin(a)*abre*.6, .25*((i*3) % 4), math.cos(a)*abre*.5))*u - V(0, 4.4*u*u, 0); o.update({f'FxGota{n0 + i}': dict(p=q, g=(0, 0, math.degrees(math.atan2(-(v[0] + math.sin(a)*abre), 1.2))), s=k*lim((.62 - u)*6)*lim(u*30))} if q[1] > .02 else {})
    return o
def todo(*F): return lambda e: {a: b for f in F for a, b in (f(e) if callable(f) else f).items()}

# ------------------------------------------------------------------------------ en guardia
T_IDLE = 3.2
def p_idle(t):
    """En guardia: rebota en la punta de los pies, mueve los hombros, amaga un jab y vuelve a estudiar al rival."""
    fe = pulso(t, 1.98, 2.05, 2.10, 2.30); q = pulso(t, .55, .80, 1.35, 1.60); p = vivo(G, t, 1.0, 1.875, (.42, 2.62)); a = p['parp']
    return mas(dict(p, parp=(a[0] + .18*q - .15*fe, a[1] + .12*q - .10*fe), ceno=(13 + 9*fe, 15 + 9*fe), cejas=((-.002 - .006*fe, 12 + 6*fe), (.002 + .008*q, 12 - 8*q)), pulgar=(8*campana(t, 1.05, .10) + 8*campana(t, 1.28, .10), 0), patas=dict(onda=5, fase=t/1.6)), torso=(2*fe, -9*fe, 5*seno(t, 3.2)*(1 - fe)), cad=(.014*seno(t, 3.2), -.012*fe, .024*fe), D=(-.012*fe, .024*fe, .105*fe), I=(.01*q, .015*q, .01*q))

# ------------------------------------------------------------------------------ golpes
T_JAB = .70
def p_jab(t):
    """Jab: el paso corto y la izquierda en línea recta, con el puño girando al final."""
    return con(sec(t, (0, G), (.09, JC), (.20, J, 'g'), (.25, J), (.46, mas(G, D=(0, .01, -.02)), 'v'), (.70, G)), fx=todo(rayas_(t, 'D', .13, .23, .95), golpea(t, .195, 'jab', 0, .80, (0, 0, 10)), polvito(t, .17, 'D', 0, .42)))
T_UNO = 1.15
def p_unodos(t):
    """Uno-dos: jab y directo. Cuando una mano vuelve, la otra sale."""
    return con(sec(t, (0, G), (.08, JC), (.19, J, 'g'), (.23, J), (.33, XC, 's'), (.47, X, 'g'), (.54, X), (.82, mas(G, I=(0, .01, -.02)), 'v'), (1.15, G)), fx=todo(rayas_(t, 'D', .12, .21, .95, 0), rayas_(t, 'I', .40, .51, 1.15, 1), golpea(t, .185, 'jab', 0, .72, (0, 0, 10)), golpea(t, .465, 'directo', 1, 1.12, (0, 0, -20)), polvito(t, .44, 'I', 0, .60, 4)))
T_GANCHO = 1.10
def p_gancho(t):
    """Gancho de izquierda: carga en la pierna de adelante, sube el codo a la altura del hombro y gira todo junto."""
    return con(sec(t, (0, G), (.30, GC), (.44, GI, 'g'), (.47, GI), (.58, H, 'd'), (.64, H), (.88, mas(G, D=(.02, 0, -.02)), 'v'), (1.10, G)), fx=todo(luna(t, 'D', .36, .54), golpea(t, .435, 'gancho', 0, 1.08, (0, 0, 24)), polvito(t, .42, 'D', 0, .60, 4)))
T_UPPER = 1.40
def p_uppercut(t):
    """Uppercut: dobla las rodillas, junta todo abajo y sube con las piernas, el puño pegado al cuerpo."""
    return con(sec(t, (0, G), (.34, UC), (.42, UC), (.54, UI, 'g'), (.66, U2, 'd'), (.80, U2), (1.06, mas(G, cad=(0, -.03, 0)), 'v'), (1.40, G)), fx=todo(luna(t, 'I', .47, .70, 'alto', c=(0, .92, .18)), golpea(t, .55, 'uppercut', 0, 1.20, (0, 0, 8)), polvito(t, .50, 'I', 0, .70, 4), polvito(t, .98, 'D', 4, .6)))
T_HIGADO = 1.20
def p_higado(t):
    """Gancho al hígado: se mete por abajo y pega en el costado."""
    return con(sec(t, (0, G), (.14, E), (.32, HC), (.45, HI, 'g'), (.53, mas(HI, cadg=(0, -8, 0), torso=(-3, -6, 4), D=(-.05, .02, 0)), 'd'), (.60, mas(HI, cadg=(0, -8, 0), torso=(-3, -6, 4), D=(-.05, .02, 0))), (.92, G, 'v'), (1.20, G)), fx=todo(luna(t, 'D', .38, .54, k=.92), golpea(t, .445, 'higado', 0, 1.10, (0, 0, 30)), polvito(t, .43, 'D', 0, .6, 4)))
T_COMBO = 2.80
def p_combo(t):
    """La combinación entera: jab, jab, directo, gancho de izquierda y uppercut."""
    J2 = mas(J, cad=(0, 0, .02), D=(0, .01, .02)); d = .36; A = lambda p, w=1.0: avanza(p, d*w)          # los rectos, de lejos; para los curvos se mete adentro con un paso
    return con(sec(t, (0, G), (.08, JC), (.19, J, 'g'), (.23, J), (.34, JC, 's'), (.44, J2, 'g'), (.48, J2), (.57, XC), (.70, X, 'g'), (.76, X), (.96, A(GC), 's'), (1.08, A(GI), 'g'), (1.11, A(GI)), (1.21, A(H), 'd'), (1.26, A(H)), (1.52, A(UC), 's'), (1.60, A(UC)), (1.72, A(UI), 'g'), (1.85, A(U2), 'd'), (2.04, A(U2)), (2.26, A(mas(G, cad=(0, -.04, 0))), 'v'), (2.52, G), (2.80, G)),
               fx=todo(rayas_(t, 'D', .12, .21, .9, 0), rayas_(t, 'D', .38, .46, .9, 0), rayas_(t, 'I', .63, .73, 1.15, 1), luna(t, 'D', 1.00, 1.18, c=(0, 0, .06 + d)), luna(t, 'I', 1.65, 1.90, 'alto', 1, c=(0, .92, .18 + d)), golpea(t, .185, 'jab', 0, .70, (0, 0, 10)), golpea(t, .435, 'jab', 1, .74, (0, 0, 40)), golpea(t, .695, 'directo', 0, 1.05, (0, 0, -20)), golpea(t, 1.075, 'gancho', 1, 1.05, (0, 0, 24), d), golpea(t, 1.725, 'uppercut', 2, 1.45, (0, 0, 8), d), polvito(t, .67, 'I', 0, .55), polvito(t, 1.05, 'D', 3, .55), polvito(t, 1.70, 'I', 0, .75, 4), polvito(t, 2.18, 'D', 4, .6)))
T_CONTRA = 1.45
def p_contra(t):
    """Contragolpe: deja pasar el golpe por encima del hombro y contesta con la derecha."""
    return con(sec(t, (0, G), (.17, E), (.42, mas(E, cad=(-.01, -.01, 0))), (.52, XC, 's'), (.65, X, 'g'), (.74, X), (1.06, G, 'v'), (1.45, G)), fx=todo(rayas_(t, 'I', .58, .69, 1.2), golpea(t, .645, 'directo', 0, 1.25, (0, 0, -20)), polvito(t, .62, 'I', 0, .65, 4)))
T_ROLIDO = 2.95
def p_rolido(t):
    """Péndulo con ganchos: pasa por abajo de un lado al otro y sale pegando de cada lado."""
    return con(sec(t, (0, G), (.20, PI), (.38, AB), (.54, mas(GC, cad=(.03, -.03, 0))), (.67, GI, 'g'), (.77, H, 'd'), (.93, mas(P, cad=(0, -.02, 0))), (1.08, AB), (1.24, mas(XC, cad=(-.05, -.03, .03), torso=(4, 0, 6))), (1.37, HR, 'g'), (1.47, HR2, 'd'), (1.63, PI), (1.78, AB), (1.93, mas(GC, cad=(.03, -.03, 0))), (2.05, GI, 'g'), (2.15, H, 'd'), (2.28, AB), (2.42, HR, 'g'), (2.52, HR2, 'd'), (2.58, HR2), (2.82, G, 'v'), (2.95, G)),
               fx=todo(luna(t, 'D', .59, .73, n=0), luna(t, 'I', 1.29, 1.43, n=1), luna(t, 'D', 1.97, 2.11, n=0), luna(t, 'I', 2.35, 2.49, n=1), golpea(t, .665, 'gancho', 0, 1.0, (0, 0, 24)), golpea(t, 1.365, 'derecha', 1, 1.0, (0, 0, -24)), golpea(t, 2.045, 'gancho', 0, 1.0, (0, 0, 24)), golpea(t, 2.415, 'derecha', 1, 1.25, (0, 0, -24)), polvito(t, .64, 'D', 0, .5), polvito(t, 1.34, 'I', 3, .5), polvito(t, 2.02, 'D', 0, .5), polvito(t, 2.39, 'I', 3, .6)))

# ------------------------------------------------------------------------------ defensa
T_ESQ = 2.60
def p_esquivas(t):
    """Esquiva a un lado, al otro y por abajo... y te dice que no con el guante."""
    NO = g_(cad=(0, -.020, -.010), cadg=(1, -14, 0), torso=(-3, -2, 4), brazos=dict(D=golpe((.235, .860, .430), do=(.10, .10, 1), codo=(.35, -1, .1)), I=golpe((-.300, .640, .230), do=(-.80, .10, .60), codo=(.10, -1, .1))), parp=(.42, .30), bajo=(.5, .5), cejas=((.008, 0), (.014, -4)), boca=7, tallos=((-4, 6), (-4, 6)))
    p = sec(t, (0, G), (.12, G), (.25, E, 'd'), (.44, E), (.62, EI), (.82, EI), (1.00, AB, 's'), (1.20, mas(PI, cad=(.02, 0, 0))), (1.40, G), (1.62, NO), (2.28, NO), (2.60, G)); w = pulso(t, 1.60, 1.72, 2.12, 2.28)
    if w > 0: s = math.sin(TAU*2.6*(t - 1.60))*w; b = p['brazos']; b = dict(b); b['D'] = b['D'] if isinstance(b['D'], list) else dict(b['D'], quiebra=(0, 24*s)); p = mas(dict(p, brazos=b), torso=(0, 0, -3*s), D=(-.020*s, 0, 0))
    return p
T_CUBRE = 1.80
def p_cubre(t):
    """Guardia cerrada: aguanta tres golpes en los guantes con los ojos asomados por arriba."""
    hs = (.40, .74, 1.08); k = sum(campana(t, h + .035, .075) for h in hs); b = sum(pulso(t, h - .03, h, h + .08, h + .16) for h in hs); aso = pulso(t, 1.24, 1.36, 1.50, 1.66); p = sec(t, (0, G), (.16, CC, 'd'), (1.42, CC), (1.62, G), (1.80, G)); a = p['parp']
    p = mas(dict(p, parp=(a[0] + (1 - a[0])*b*.9 - .2*aso, a[1] + (1 - a[1])*b*.9 - .1*aso), guantes=dict(D=(1 - .16*k, 1 + .10*k), I=(1 - .16*k, 1 + .10*k)), pulgar=(-10*k, -10*k)), cad=(0, -.018*k, -.040*k), torso=(-5*k, 0, 0), D=(0, -.012*k, -.055*k), I=(0, -.012*k, -.050*k), pies=dict(I=dict(z=-.02*k)))
    return con(p, fx=(lambda e: {}) if PARA_JUEGO else todo(*[estrella(t, h, (.06*(-1)**i, 1.05 - .05*i, .76), i, .62, .26, (0, 0, 30*i)) for i, h in enumerate(hs)]))
T_ESQD = .72
def p_esq_d(t): return sec(t, (0, G), (.14, E, 'd'), (.36, E), (.60, G), (.72, G))
def p_esq_i(t): return sec(t, (0, G), (.14, EI, 'd'), (.36, EI), (.60, G), (.72, G))

# ------------------------------------------------------------------------------ juego de piernas
def _paso(u, S, sw, alto=.045):
    """Pie en una marcha sin moverse del lugar: vuela adelante mientras u < sw y después retrocede apoyado. Devuelve (z, y, w del vuelo)."""
    if u < sw: w = u/sw; return S*(-.5 + suave(w)), alto*math.sin(math.pi*w), math.sin(math.pi*w)
    return S*(.5 - (u - sw)/(1 - sw)), 0.0, 0.0
T_CAM, V_CAM = .60, .90
def p_camina(t, s=1):
    """Avanza como en el ring: el pie de adelante da el paso y el de atrás lo sigue, sin cruzar nunca los pies."""
    u = (t/T_CAM) % 1.0; S = V_CAM*T_CAM; f = lambda q: _paso(q % 1.0 if s > 0 else (-q) % 1.0, S, .36)
    a, b = (f(u), f(u - .42)) if s > 0 else (f(u + .30), f(u)); h = .5 - .5*math.cos(TAU*2*u + .6)
    p = mas(G, cad=(0, -.008 + .016*h, 0), torso=(1.5*seno(u), -3*seno(u, 1, .1), 1.5*seno(u)), D=(0, .010*seno(u, 1, .2), .012*seno(u)), I=(0, .008*seno(u, 1, .4), 0))
    return dict(p, pies=dict(D=pie(x=-.015, z=.170 + a[0]*.5, y=a[1], giro_=-16, talon=10*a[2] + 4), I=pie(x=-.020, z=-.150 + b[0]*.5, y=b[1], giro_=-22, talon=20 + 14*b[2])), respira=.5 + .3*seno(t, T_CAM), patas=dict(onda=8, fase=u))
def p_retro(t): return p_camina(t, -1)
T_LAT, V_LAT = .56, .80
def p_lateral(t):
    """Gira alrededor del rival: pasos cortos de costado, siempre de frente."""
    u = (t/T_LAT) % 1.0; S = V_LAT*T_LAT; a, b = _paso(u, S, .36), _paso((u - .42) % 1.0, S, .36); h = .5 - .5*math.cos(TAU*2*u + .6)
    return dict(mas(G, cad=(0, -.008 + .018*h, 0), torso=(0, -3*seno(u), -4 + 2*seno(u)), D=(0, .010*seno(u, 1, .2), 0)), pies=dict(D=pie(x=-.015 + a[0]*.5, z=.165, y=a[1], giro_=-16, talon=8 + 8*a[2]), I=pie(x=-.020 + b[0]*.5, z=-.145, y=b[1], giro_=-22, talon=20 + 10*b[2])), patas=dict(onda=8, fase=u))
T_COR, V_COR = .46, 2.30
def p_corre(t):
    """Te persigue de costado, como cangrejo: galopa con las dos piernas, las patitas ayudan y la guardia no se baja."""
    u = (t/T_COR) % 1.0; S = V_COR*T_COR; sa, sb = .56, .56; a, b = _paso(u, S*.46, sa, .10), _paso((u - .34) % 1.0, S*.46, sb, .10); vuela_ = max(0, math.sin(TAU*(u - .06))); ap = max(0, -math.sin(TAU*(u - .06)))
    return g_(cad=(0, -.060 + .070*vuela_ - .020*ap, .045), cadg=(4, -58, 0), torso=(6 + 4*ap, -14, -15 + 4*seno(u, 1, .2)), pies=dict(D=pie(x=-.09, z=.235 + a[0], y=a[1], giro_=-54, talon=16*a[2]), I=pie(x=.10, z=-.225 + b[0], y=b[1], giro_=-34, talon=12 + 30*b[2])),
              brazos=dict(D=golpe((.200, .800 + .030*seno(u, 1, .1), .500 + .030*seno(u)), do=(.80, .45, .10), codo=(.10, -1, 0)), I=golpe((-.240, .790 + .030*seno(u, 1, .4), .250 - .030*seno(u)), do=(-.80, .10, .60), codo=(.10, -1, .1))), ceno=(22, 22), parp=(.20, .10), boca=5, tallos=((10, 0), (10, 0)), patas=dict(onda=30, fase=u*2, sube=8), viento=2.2, respira=.5 + .4*seno(u))
T_ALI = 2.10
def p_ali(t):
    """El cambio de pies más rápido del puerto: los pies van y vienen, los brazos sueltos, y te saca pica."""
    w = pulso(t, .26, .36, 1.42, 1.56); f = 5.0; c = math.cos(TAU*f*(t - .36)*.5)*w; h = abs(math.sin(TAU*f*(t - .36)*.5))*w; b = seno(t, .42)
    L_ = g_(cad=(0, .0, 0), cadg=(0, -4, 0), torso=(-5, 0, 0), brazos=dict(D=golpe((.440, .560, .300), do=(.90, .30, .10), codo=(.5, -1, -.3)), I=golpe((-.440, .560, .300), do=(-.90, .30, .10), codo=(.5, -1, -.3))), pies=dict(D=pie(x=-.03, z=.0, giro_=-6), I=pie(x=.03, z=.0, giro_=6)), parp=(.35, .25), feliz=(0, 0), boca=12, cejas=((.012, -6), (.012, -6)), tallos=((-6, 8), (-6, 8)))
    p = sec(t, (0, G), (.26, L_), (1.50, L_), (1.86, G), (2.10, G)); q = p['pies']
    if w > 0: p = mas(dict(p, pies={l: dict(q[l], z=q[l]['z'] + s_*.150*c, y=.045*h, talon=20*w) for l, s_ in LADOS}, patas=dict(onda=22*w, fase=t*2.5)), cad=(.014*b*w, .030*h, 0), torso=(0, 7*c, 6*b*w), D=(0, .045*b*w, .040*c), I=(0, -.045*b*w, -.040*c))
    return con(p, fx=lambda e: {} if not .36 < t < 1.5 else {f'FxPolvo{i}': dict(p=(.10*(-1)**i + .05*math.sin(i*9 + t*3), .03, .22*math.cos(i*2.1)), s=.35*abs(math.sin(TAU*(t*2.5 + i*.25)))) for i in range(4)})

# ------------------------------------------------------------------------------ personalidad y entrenamiento
def _simetrica(D, I=None, **k):
    """Los dos brazos en espejo: D = (p, do, codo, a)."""
    e = V(-1, 1, 1); f = lambda q: golpe(tuple(np.asarray(q[0])), tuple(q[1]), tuple(q[2]), a=tuple(q[3]) if len(q) > 3 and q[3] is not None else None); g = lambda q: golpe(tuple(np.asarray(q[0], float)*e), tuple(np.asarray(q[1], float)*e), tuple(q[2]), a=tuple(np.asarray(q[3], float)*e) if len(q) > 3 and q[3] is not None else None)
    return g_(brazos=dict(D=f(D), I=g(D if I is None else I)), **k)
CHOCA = _simetrica(((.288, .765, .440), (0, .75, .65), (1, -.55, 0), (-1, .02, .10)), cadg=(2, -4, 0), torso=(9, 0, 0), cad=(0, -.050, 0), ceno=(26, 26), cejas=((-.010, 22), (-.010, 22)), parp=(.24, .18), boca=-3, pies=dict(D=pie(x=.03, z=.060, giro_=-4), I=pie(x=-.03, z=-.030, giro_=2)))
ABRE = con(CHOCA, brazos=_simetrica(((.600, .800, .310), (0, .75, .65), (1, -.40, -.2), (-.35, .45, .80)))['brazos'], torso=(-5, 0, 0), cad=(0, -.015, 0), boca=6)
SUSTO = g_(cadg=(0, -6, 0), torso=(-11, 0, 0), brazos=_simetrica(((.520, .800, .240), (.8, .2, .4), (.9, -.7, 0)))['brazos'], pies=dict(D=pie(x=.03, z=.050, giro_=-4), I=pie(x=-.03, z=-.040, giro_=2)), abre=(1.16, 1.16), parp=(-.28, -.28), ceno=(0, 0), pup=.52, cejas=((.026, -14), (.026, -14)), tallos=((-12, 8), (-12, 8)), boca=19)
def orbita(t, w=1.0, c=None, r=.27, n=3, T=1.2, k=.34):
    """Estrellitas que dan vueltas alrededor de los ojos."""
    def f(e):
        o = np.asarray(c, float) if c is not None else (e.pos['Tallo2D'] + e.pos['Tallo2I'])/2 + e.W['Torso'] @ V(0, .20, .02)
        return {f'FxEstrella{i}': dict(p=o + V(math.cos(TAU*(t/T + i/n))*r, .035*math.sin(TAU*(2*t/T + i/n)), math.sin(TAU*(t/T + i/n))*r*.75), g=(0, 0, 120*t), s=k*w) for i in range(n)}
    return f if w > .02 else (lambda e: {})

T_VIO = 1.80
def p_te_vio(t):
    """Te vio: suena la campana, salta del susto, choca los guantes dos veces y se pone en guardia."""
    y = max(0, .11*4*((t - .03)/.32)*(1 - (t - .03)/.32)) if .03 < t < .35 else 0; k = campana(t, .755, .05) + campana(t, 1.055, .05); p = sec(t, (0, SUELTO), (.10, SUSTO, 'd'), (.40, SUSTO), (.60, ABRE), (.74, CHOCA, 'a'), (.78, CHOCA), (.92, ABRE, 'd'), (1.04, CHOCA, 'a'), (1.10, CHOCA), (1.42, G, 'r'), (1.80, G), antes={})
    p = mas(dict(p, guantes=dict(D=(1 - .22*k, 1 + .13*k), I=(1 - .22*k, 1 + .13*k)), raiz=(0, y, 0)), torso=(5*k, 0, 0)); c = (0, .84, .66)
    return con(p, fx=todo(estrella(t, .73, c, 0, .85, .24, (0, 0, 10)), estrella(t, 1.03, c, 1, 1.15, .28, (0, 0, 40)), polvito(t, .35, 'D', 0, .5), polvito(t, .35, 'I', 3, .5)))
T_CUERDA = 1.60
def p_cuerda(t):
    """Salta la cuerda: ocho vueltas parejas, cambiando de pie."""
    n = int(t/.4); u = (t/.4) % 1.0; h = 4*.085*(u - .22)/.60*(1 - (u - .22)/.60) if .22 < u < .82 else 0.0; ap = campana(u, .02, .20) + campana(u, 1.02, .20); al = 1 if n % 2 == 0 else -1; w = math.sin(math.pi*lim((u - .15)/.75)); th = 360*(t/.4 - .52) + 180; a = TAU*t/.4
    m_ = lambda s: golpe((s*(.455 + .010*math.cos(a)), .640 + .020*math.sin(a), .150 + .020*math.cos(a)), do=(s*.35, .9, .3), codo=(.55, -1, -.6), a=(s*.60, -.22, .78)); yc = .72 + h; ab = .5 - .5*math.cos(math.radians(th)); ky = ((yc - .016)/.86)*ab + .94*(1 - ab)
    return g_(raiz=(0, h, 0), cad=(0, -.012 - .040*ap, 0), cadg=(0, 0, 0), torso=(3 + 4*ap, 0, 2*al*w), pies=dict(D=pie(x=-.050, z=.0 + (.055*w if al > 0 else -.02*w), y=(.055*w if al > 0 else 0), talon=24*w + 8, giro_=-4), I=pie(x=.050, z=.0 + (.055*w if al < 0 else -.02*w), y=(.055*w if al < 0 else 0), talon=24*w + 8, giro_=4)),
              brazos=dict(D=m_(1), I=m_(-1)), parp=(.32, .20), ceno=(6, 6), boca=5 + 5*(n % 2 == 1)*campana(u, .5, .3), cejas=((.004, 4), (.004, 4)), tallos=((3, 4), (3, 4)), patas=dict(onda=6, fase=t/.4), respira=.5 + .4*seno(t, .8), fx=lambda e: dict(FxSoga=dict(p=(0, yc, .33), g=(th, 0, 0), s=(1.10, ky, 1.0))))
T_SOMBRA = 3.60
def p_sombra(t):
    """Hace sombra: tira combinaciones al aire, esquiva a un rival que no existe y afloja los hombros."""
    j = lambda p: con(p, fx=None); p = sec(t, (0, G), (.22, JC), (.32, J, 'g'), (.36, J), (.48, JC), (.57, J, 'g'), (.61, J), (.80, E), (.98, E), (1.10, XC), (1.21, X, 'g'), (1.27, X), (1.44, GC), (1.56, GI, 'g'), (1.65, H, 'd'), (1.95, G), (2.15, G), (2.35, EI), (2.50, AB), (2.66, mas(PI, cad=(0, .02, 0))), (2.82, UC), (2.95, UI, 'g'), (3.06, U2, 'd'), (3.16, U2), (3.45, G), (3.60, G)); return con(p, fx=todo(rayas_(t, 'D', .25, .34, .8, 0), rayas_(t, 'D', .50, .59, .8, 0), rayas_(t, 'I', 1.14, 1.24, 1.0, 1), luna(t, 'D', 1.48, 1.62, k=.95), luna(t, 'I', 2.88, 3.08, 'alto', 1, c=(0, .92, .18), k=.95)))
T_ESQUINA = 4.0
def p_esquina(t):
    """Descanso entre rounds: sentado en su banquito, jadeando, mientras las patitas le dan aire con la toalla."""
    r = .5 - .5*math.cos(TAU*t/1.333); s = seno(t, T_ESQUINA); ab = math.sin(TAU*1.5*t)
    fx = lambda e: dict(FxBanquito=dict(p=(0, 0, -.045)), FxBalde=dict(p=(-.60, 0, .30), g=(0, 30, 0)), FxToalla=dict(p=e.pos['PuaD0'] + V(.14, .10, .10), g=(20 + 14*ab, 64, 30 + 22*ab), s=.92), **{f'FxGota{i}': (lambda u: dict(p=(( .30 if i % 2 else -.32) + .05*i, 1.18 - .9*u*u*1.6, .20 + .06*i), s=.55*lim(u*8)*lim((.86 - u)*8)))((t/1.333 + i/3) % 1.0) for i in range(3)})
    return g_(cad=(0, -.188 + .006*r, -.055), cadg=(-2, 0, 0), torso=(15 - 7*r, 2*s, 1.5*s), pies=dict(D=pie(x=.045, z=.235, talon=-8, giro_=8), I=pie(x=-.050, z=.215, talon=-4, giro_=-10)), brazos=_simetrica(((.262, .530, .330), (.85, .50, .10), (1, -.10, -.4), (-.25, -.55, .80)))['brazos'], parp=(.72 - .10*r, .62 - .10*r), bajo=(.5, .5), ceno=(-6, -6), cejas=((.004 + .006*r, -12), (.004 + .006*r, -12)),
              boca=8 + 9*r, lengua=1.0, tallos=((6 + 4*r, 10), (8 + 4*r, 12)), respira=r, patas=dict(onda=20, fase=1.5*t, abre=10), fx=fx, ve=(0, .75, 2.4))
T_PROV = 2.70
def p_provoca(t):
    """Te provoca: baja las manos, saca la pera, se la toca con el guante («pegame acá») y te llama."""
    A = con(SUELTO, cad=(0, -.045, .055), cadg=(6, -8, 0), torso=(15, 0, 4), pies=dict(D=pie(x=.0, z=.130, giro_=-10), I=pie(x=-.02, z=-.110, giro_=-18, talon=10)), parp=(.44, .30), bajo=(.45, .45), boca=9, cejas=((.010, 2), (.016, -6)), tallos=((-10, 8), (-10, 8)), ve=(0, 1.05, 2.4))
    B_ = con(A, brazos=dict(D=SUELTO['brazos']['D'], I=golpe((-.300, .650, .500), do=(-.4, .1, 1), codo=(1, -.6, 0), a=(.75, .45, -.35)))); C_ = con(A, torso=(6, -8, -3), cad=(0, -.030, .020), brazos=dict(D=golpe((.290, .760, .480), do=(.15, -.85, .60), codo=(.30, -1, 0), a=(-.05, .72, .72)), I=SUELTO['brazos']['I']), feliz=(0, 0), boca=12)
    p = sec(t, (0, G), (.28, A), (.50, B_), (1.12, B_), (1.36, C_), (2.22, C_), (2.70, G), antes={}); tp = campana(t, .66, .07) + campana(t, .90, .07); ll = (campana(t, 1.58, .16) + campana(t, 1.94, .16)); br = dict(p['brazos'])
    if ll > 0 and isinstance(br['D'], dict): br['D'] = dict(br['D'], quiebra=(-46*ll, 0)); p = dict(p, brazos=br)
    p = mas(p, I=(.028*tp, .010*tp, -.030*tp), torso=(-3*tp - 2*ll, 0, 0)); return dict(p, boca=p.get('boca', 0) + 4*abs(math.sin(TAU*2.6*t))*pulso(t, 1.3, 1.5, 2.1, 2.3))
T_CUELLO = 2.80
def p_cuello(t):
    """Afloja: gira los hombros, estira las antenas y sacude los brazos antes de seguir."""
    w = pulso(t, .10, .35, 2.30, 2.60); a = TAU*(t - .2)/1.0; k = pulso(t, 1.45, 1.55, 2.15, 2.30); s = math.sin(TAU*7*t)*k; p = sec(t, (0, G), (.35, SUELTO), (2.35, SUELTO), (2.80, G), antes={}); g1 = pulso(t, .15, .40, 1.20, 1.45)
    return mas(dict(p, hombros=dict(D=(0, .045*math.sin(a)*g1, .040*math.cos(a)*g1), I=(0, .045*math.sin(a)*g1, .040*math.cos(a)*g1)), tallos=((14*math.cos(a)*g1, 18*math.sin(a)*g1), (14*math.cos(a)*g1, -18*math.sin(a)*g1)), parp=(lim(p.get('parp', (0, 0))[0] + .4*g1), lim(p.get('parp', (0, 0))[1] + .5*g1)), patas=dict(onda=16*k, fase=t*4)), cad=(.012*seno(t, .5)*k, .018*abs(seno(t, .5))*k, 0), torso=(3*math.cos(a)*g1, 0, 6*math.sin(a)*g1 + 3*seno(t, .5)*k), D=(.020*s, .030*math.cos(TAU*7*t)*k, .015*s), I=(.020*s, -.030*math.cos(TAU*7*t)*k, .015*s), pies=dict(D=dict(talon=14*abs(seno(t, 1.0))*k), I=dict(talon=14*abs(math.cos(TAU*t))*k)))
T_VICT = 4.20
def p_victoria(t):
    """Gana: salta con los brazos en alto, levanta su cinturón de campeón y le da un beso al guante."""
    AR = _simetrica(((.400, 1.150, .120), (.2, .1, 1), (1, -.2, -.2), (-.05, 1, .05)), cadg=(-3, 0, 0), torso=(-9, 0, 0), cad=(0, -.005, 0), pies=dict(D=pie(x=.05, z=.03), I=pie(x=-.05, z=.03)), feliz=(1, 1), boca=18, cejas=((.014, -10), (.014, -10)), tallos=((-8, 8), (-8, 8)))
    AG = con(AR, brazos=_simetrica(((.480, .600, .240), (.8, .3, .4), (.8, -1, -.4)))['brazos'], cad=(0, -.130, 0), torso=(14, 0, 0)); CB = con(AR, brazos=_simetrica(((.360, .620, .380), (.3, .9, .2), (1, -.6, -.2), (-.20, .25, .95)))['brazos'], cad=(0, -.080, 0), torso=(10, 0, 0)); CA = con(AR, brazos=_simetrica(((.405, 1.140, .200), (.2, .1, 1), (1, .0, -.1), (0, 1, .10)))['brazos'])
    BE = g_(cadg=(2, -14, 0), torso=(4, -4, 6), brazos=dict(D=SUELTO['brazos']['D'], I=golpe((-.245, .640, .470), do=(-.7, .2, .7), codo=(.8, -1, 0), a=(.55, .70, -.10))), feliz=(1, 1), boca=-3, cejas=((.010, -8), (.010, -8)), pies=dict(D=pie(x=.02, z=.10, giro_=-8), I=pie(x=-.02, z=-.08, giro_=-12)))
    salto = lambda a, b, h: 4*h*(t - a)/(b - a)*(1 - (t - a)/(b - a)) if a < t < b else 0.0; y = salto(.40, .82, .20) + salto(.96, 1.30, .13); f = pulso(t, 2.05, 2.25, 3.00, 3.20); p = sec(t, (0, G), (.28, AG), (.46, AR, 'd'), (.80, AR), (.90, mas(AR, cad=(0, -.09, 0), torso=(8, 0, 0))), (1.02, AR, 'd'), (1.28, AR), (1.40, mas(AR, cad=(0, -.08, 0), torso=(8, 0, 0))), (1.66, CB), (2.02, CA, 'r'), (3.02, CA), (3.26, BE), (3.62, BE), (3.95, G), (4.20, G), antes={})
    vis = float(ks(t, (0, 0), (1.52, 0), (1.70, 1.15), (3.05, 1.15), (3.22, 0), (4.2, 0))); gi = 10*math.sin(TAU*(t - 2.1)/1.0)*f; bs = campana(t, 3.50, .12)
    def fx(e):
        o = {}
        if vis > .02: a, b = nudillos(e, 'D', .20), nudillos(e, 'I', .20); c = (a + b)/2; o['FxCampeon'] = dict(p=c + V(0, .02, .06), g=e.W['Torso'] @ giro(x=8), s=vis)
        if .82 <= t < 1.4 or 1.30 <= t < 1.8: o.update(polvo(t, .82 if t < 1.30 else 1.30, (0, .02, .05), 0, 6, .34, .75, .5, .06))
        if 2.05 < t < 3.0: u = (t - 2.05)/.95; o['FxEstrella0'] = dict(p=c + V(-.10 + .20*u, .10, .14), g=(0, 0, 200*u), s=.55*math.sin(math.pi*u)) if vis > .02 else dict(s=.002)
        return o
    return con(mas(dict(p, raiz=(0, y, 0)), cadg=(0, gi, 0), torso=(0, .4*gi, .3*gi), I=(.030*bs, .012*bs, -.045*bs)), fx=fx)

T_SALUDA, SALUDA_GRITA = 3.20, .58
FIRME = _simetrica(((.272, .640, .440), (0, .75, .65), (1, -.55, 0), (-.95, .26, .12)), cadg=(0, 0, 0), torso=(-5, 0, 0), cad=(0, .0, 0), pies=dict(D=pie(x=-.015, z=.010, giro_=8), I=pie(x=.015, z=.0, giro_=-8)), abre=(1.14, 1.14), parp=(-.26, -.26), ceno=(-6, -6), pup=1.10, cejas=((.022, -12), (.022, -12)), tallos=((-8, 4), (-8, 4)), boca=2, ve=(0, 1.95, 2.4))
def p_saluda(t):
    """Ve a su maestro (el Cangrejo gigante): da un salto, se cuadra, junta los guantes, grita «¡Master!» y se inclina hasta abajo."""
    BA = con(FIRME, cadg=(16, 0, 0), torso=(30, 0, 0), cad=(0, -.035, -.060), tallos=((26, 0), (26, 0)), parp=(1, 1), abre=(1, 1), boca=0, ve=(0, .3, 1.5)); FE = con(FIRME, torso=(-3, 0, 4), feliz=(1, 1), boca=13)
    y = max(0, .13*4*((t - .06)/.30)*(1 - (t - .06)/.30)) if .06 < t < .36 else 0; p = sec(t, (0, G), (.12, SUSTO, 'd'), (.34, SUSTO), (.52, FIRME, 'r'), (1.12, FIRME), (1.44, BA), (2.06, BA), (2.42, FE, 'r'), (2.86, FE), (3.20, G), antes={})
    gr = campana(t, .68, .12) + .9*campana(t, .93, .13); w = pulso(t, 2.36, 2.46, 2.78, 2.90); h = abs(math.sin(TAU*1.7*t))*w; k = campana(t, .545, .05)
    return con(mas(dict(p, raiz=(0, y, 0), boca=p.get('boca', 0) + 21*gr, guantes=dict(D=(1 - .16*k, 1 + .10*k), I=(1 - .16*k, 1 + .10*k)), patas=dict(onda=16*w, fase=t*3)), torso=(-5*gr, 0, 0), cad=(0, .022*h, 0), pies=dict(D=dict(talon=16*h), I=dict(talon=16*h))), fx=todo(polvito(t, .36, 'D', 0, .5), polvito(t, .36, 'I', 3, .5)))

# ------------------------------------------------------------------------------ cuando le pegan
PEGADO = g_(cadg=(-4, -10, 0), torso=(-17, 8, 8), cad=(-.010, -.035, -.055), brazos=dict(D=golpe((.330, .740, .380), do=(.80, .45, .10), codo=(.4, -1, 0)), I=golpe((-.330, .760, .200), do=(-.80, .10, .60), codo=(.4, -1, 0))), parp=(1, .95), ceno=(16, 16), cejas=((-.012, -12), (-.012, -12)), boca=14, tallos=((-34, 10), (-30, 14)), ve=(-.4, 1.6, 2.0), fija=.0)
T_GOLPE = .62
def p_golpe(t): return con(sec(t, (0, mas(G, torso=(-6, 2, 3))), (.05, PEGADO, 'd'), (.13, PEGADO), (.40, G, 'r'), (.62, G), antes={}), fx=lambda e: gotas(t, .02, (0, 1.22, .20), (-.5, 1.3, -.4), 0, 3))
T_FUERTE = 1.90
def p_golpe_fuerte(t):
    """Un golpe de los que duelen: se va para atrás, se sacude la cabeza, choca los guantes y vuelve."""
    AT = con(PEGADO, torso=(-24, 12, 12), cad=(-.03, -.060, -.150), brazos=dict(D=golpe((.560, .800, .260), do=(.2, .9, .3), codo=(1, -.5, 0)), I=golpe((-.580, .720, .120), do=(-.2, .9, .3), codo=(1, -.5, 0))), pies=dict(D=pie(x=.02, z=.02, giro_=-10, talon=-14), I=pie(x=-.06, z=-.300, talon=20, giro_=-26)), equis=0, boca=18)
    A2 = con(AT, torso=(-4, -8, -10), cad=(.03, -.090, -.170), pies=dict(D=pie(x=.03, z=-.030, giro_=-8), I=pie(x=-.06, z=-.300, talon=10, giro_=-26)), parp=(.5, .4)); S_ = g_(cad=(0, -.060, -.130), torso=(10, 0, 0), pies=dict(D=pie(x=.02, z=.0, giro_=-10), I=pie(x=-.04, z=-.290, talon=16, giro_=-24)), parp=(.95, .95), boca=3)
    p = sec(t, (0, PEGADO), (.12, AT, 'd'), (.34, A2), (.56, S_), (.98, S_), (1.16, mas(ABRE, cad=(0, 0, -.10))), (1.30, mas(CHOCA, cad=(0, 0, -.06)), 'a'), (1.35, mas(CHOCA, cad=(0, 0, -.06))), (1.66, G), (1.90, G), antes={}); w = pulso(t, .52, .60, .88, 1.0); s = math.sin(TAU*6.2*t)*w; k = campana(t, 1.315, .05)
    return con(mas(dict(p, tallos=tuple((a, b + 26*s*(1 if i == 0 else -1)) for i, (a, b) in enumerate(p.get('tallos', ((0, 0), (0, 0))))), guantes=dict(D=(1 - .2*k, 1 + .12*k), I=(1 - .2*k, 1 + .12*k))), torso=(0, 13*s, 0)), fx=todo(gotas(t, .02, (0, 1.24, .20), (-.8, 1.7, -.8), 0, 6, 1.8, .9), gotas(t, .62, (0, 1.24, .10), (.9, 1.0, .2), 0, 3) if t > .64 else {}, estrella(t, 1.29, (0, .84, .54), 0, .95, .26), polvito(t, .12, 'I', 0, .6, 4)))
T_ATUR = 2.40
def p_aturdido(t):
    """Piernas de gelatina: las rodillas se le van para adentro y para afuera, y ve estrellas."""
    a = TAU*t/1.2; s, c = math.sin(a), math.cos(a); s2 = seno(t, 2.4)
    return g_(cad=(.055*s, -.075 + .020*math.cos(2*a), -.02 + .020*c), cadg=(0, -8 + 8*s2, 6*s), torso=(4 + 7*c, 5*s, -13*s), pies=dict(D=pie(x=.03, z=.10, giro_=-10 - 20*s, talon=10 + 10*c), I=pie(x=-.05, z=-.09, giro_=-4 + 20*s, talon=14 - 10*c)), brazos=dict(D=golpe((.390 + .04*s, .520, .300 + .05*c), do=(.8, .4, .2), codo=(.5, -1, -.4), a=(.10 + .2*s, -.75, .60)), I=golpe((-.400 + .04*s, .515, .260 - .05*c), do=(-.8, .4, .2), codo=(.5, -1, -.4), a=(-.10 + .2*s, -.75, .60))),
              mareo=1.0, fija=.3, parp=(-.05, -.05), ceno=(0, 0), boca=11 + 3*s, lengua=1.0, cejas=((.008, -14), (.004, 10)), tallos=((6 + 8*c, -14*s), (6 - 8*c, 14*s)), patas=dict(onda=12, fase=t/1.2), respira=.5 + .5*c, fx=orbita(t))
T_CUENTA = 3.90
def p_cuenta(t):
    """Lo tiran, pero no lo ganan: rodilla a la lona, escucha la cuenta y a los ocho está de pie, más enojado."""
    KN = g_(cad=(.01, -.255, -.02), cadg=(12, -14, 0), torso=(23, -4, -5), pies=dict(D=pie(x=.0, z=.205, giro_=-8), I=pie(x=-.02, z=-.170, talon=64, giro_=-8)), brazos=dict(D=golpe((.250, .640, .370), do=(.6, .7, .2), codo=(1, -.2, -.2), a=(-.35, -.25, .90)), I=golpe((-.300, .575, .270), do=(-.3, .2, 1), codo=(1, .1, -.4), a=(.0, -1, .10))), parp=(.92, .92), ceno=(-4, -4), boca=10, tallos=((26, 12), (26, 12)), ve=(0, .2, 1.2))
    K2 = con(KN, parp=(.30, .20), ceno=(28, 28), cejas=((-.012, 24), (-.012, 24)), boca=-4, tallos=((-6, 4), (-6, 4)), torso=(16, -4, -3), ve=(0, 1.0, 3.0))
    p = sec(t, (0, PEGADO), (.10, con(PEGADO, torso=(-22, 10, 10), cad=(0, -.05, -.06))), (.34, mas(UC, cad=(.03, -.03, 0), torso=(4, 0, -6))), (.62, KN, 'a'), (.74, mas(KN, cad=(0, .012, 0))), (.84, KN), (2.02, KN), (2.26, K2), (2.60, K2), (2.92, mas(G, cad=(0, -.03, 0)), 'd'), (3.12, ABRE), (3.26, CHOCA, 'a'), (3.32, CHOCA), (3.62, G, 'r'), (3.90, G), antes={}); r = .5 - .5*math.cos(TAU*(t - .8)/.62); w = pulso(t, .80, .95, 2.0, 2.2); k = campana(t, 3.275, .05)
    return con(mas(dict(p, guantes=dict(D=(1 - .2*k, 1 + .12*k), I=(1 - .2*k, 1 + .12*k)), respira=r), torso=(5*r*w, 0, 0), cad=(0, .008*r*w, 0)), fx=todo(gotas(t, .02, (0, 1.22, .2), (-.7, 1.6, -.6), 0, 6, 1.6, .85), orbita(t, pulso(t, .70, .90, 1.95, 2.15)), lambda e: polvo(t, .62, (-.10, .02, -.05), 0, 6, .30, .75, .5, .06), estrella(t, 3.255, (0, .84, .62), 0, 1.0, .26) if t > 2.3 else {}))
T_MUERTE = 3.60
ESPALDA = (0, .0, -.12)          # gira sobre los talones al caer
def _tirado(balanceo=0.0, t=0.0, aire=1.0):
    """De espaldas sobre el caparazón, que es redondo: se mece."""
    b = balanceo; tw = lambda f, a=0.0: math.sin(TAU*(f*t + a))
    return dict(raiz=(0, .098 + .00020*b*b, .30), girar=(-88 + b, 0, 0), cad=(0, -.020, 0), cadg=(8, 0, 0), torso=(4, 0, 2*tw(.3125)), pies=dict(D=pie(x=.10, z=.235, y=.085 + .012*tw(.625), talon=26, giro_=18, en='pelea'), I=pie(x=-.10, z=.205, y=.060 - .012*tw(.625, .2), talon=34, giro_=-16, en='pelea')),
                brazos=dict(D=golpe((.690, .860, .060), do=(.1, .2, 1), codo=(.6, -1, .2), a=(.92, .30, -.12)), I=golpe((-.690, .820, .050), do=(-.1, .2, 1), codo=(.6, -1, .2), a=(-.95, .18, -.10))), hombros={}, equis=1.0, parp=(1, 1), ceno=(0, 0), bajo=(0, 0), pup=1.0, abre=(1, 1), cejas=((.008, -16), (.008, -16)), boca=15 + 2*tw(.3125), lengua=1.0, tallos=((-20, 34), (-14, 30)), patas=dict(sube=-34, abre=-24, onda=5, fase=t*.625), ve=None, fija=0.0, mira=(0, 0), ojog=((0, 0, 0), (0, 0, 0)), respira=.5 + .5*tw(.3125))
def p_muerte(t):
    """Nocaut: se le vuela el protector bucal, las piernas no le responden, cae derecho de espaldas, se queda meciéndose y tiran la toalla."""
    K0 = con(PEGADO, torso=(-26, 14, 14), cad=(-.02, -.030, -.060), brazos=dict(D=golpe((.560, .900, .200), do=(.2, .9, .3), codo=(1, -.3, 0)), I=golpe((-.560, .820, .060), do=(-.2, .9, .3), codo=(1, -.3, 0))), boca=22, parp=(1, 1))
    fl = dict(brazos=dict(D=golpe((.400, .520, .260), do=(.8, .4, .2), codo=(.5, -1, -.4), a=(.10, -.80, .50)), I=golpe((-.410, .515, .230), do=(-.8, .4, .2), codo=(.5, -1, -.4), a=(-.10, -.80, .50))), mareo=0, parp=(.62, .55), ceno=(-8, -8), boca=12, lengua=1.0)
    K1 = g_(cad=(.050, -.120, -.03), torso=(10, 6, -14), cadg=(0, -4, -4), pies=dict(D=pie(x=.03, z=.070, giro_=-34), I=pie(x=-.05, z=-.120, giro_=14, talon=26)), tallos=((14, 20), (20, 10)), **fl); K2 = g_(cad=(-.050, -.090, -.02), torso=(-4, -6, 13), cadg=(0, -4, 4), pies=dict(D=pie(x=.03, z=.070, giro_=10, talon=18), I=pie(x=-.05, z=-.120, giro_=-30)), tallos=((-10, 10), (-6, 24)), **fl)
    TI = con(g_(cadg=(-2, 0, 0), torso=(-7, 0, 0), cad=(0, -.01, 0), pies=dict(D=pie(x=.0, z=.0), I=pie(x=.0, z=-.0)), **{**fl, 'boca': 14}), parp=(1, 1), equis=1.0, tallos=((-14, 12), (-12, 14)))
    b = 0.0 if t < 1.62 else 17*math.exp(-1.15*(t - 1.62))*math.sin(TAU*.9*(t - 1.62)); T0 = con(None, **_tirado(b, t)); caida = float(ks(t, (0, 0), (1.14, 0), (1.62, 1, 'a'), (4, 1))); p = sec(t, (0, K0), (.10, K0), (.38, K1), (.66, K2), (.94, mas(K1, cad=(0, .05, 0))), (1.12, TI), (1.30, TI), antes={})
    p = dict(p); q = {k: mezcla(p.get(k, BASE.get(k, PREDET.get(k))), v, suave(lim((t - 1.24)/.38)) if k in ('brazos', 'pies', 'patas', 'tallos', 'torso', 'cadg', 'cad', 'boca') else caida) for k, v in T0.items() if k not in ('ve', 'fx', 'eje', 'piezas')}; reb = .055*abs(math.sin(math.pi*lim((t - 1.62)/.26)))*(t > 1.62) + .018*abs(math.sin(math.pi*lim((t - 1.88)/.18)))*(t > 1.88)
    p = con(p, **q); p['ve'] = None if t > 1.0 else (0, 1.0, 3.0); p['eje'] = ESPALDA; r = p['raiz']; p['raiz'] = (r[0], r[1] + reb, r[2]); im = campana(t, 1.64, .07)
    if im: p = mas(p, D=(0, 0, .05*im), I=(0, 0, .05*im))
    def fx(e):
        o = gotas(t, .01, (0, 1.24, .2), (-.9, 1.9, -.7), 0, 6, 1.8, 1.0); q = cae(t, .02, (0, 1.02, .34), (.95, 2.1, .85), (0, 40, 0), piso=.024, tarda=1.3, giro_=(640, 300, 0)) if t >= .02 else None
        if q: o['FxProtector'] = dict(p=q[0], g=q[1], s=1.25)
        o.update(polvo(t, 1.62, (0, .02, -.55), 0, 8, .62, 1.25, .75, .12)); o.update(estrella(t, .0, (0, 1.12, .40), 0, 1.5, .28, (0, 0, 20)) if t < .3 else {})
        o.update(orbita(t, pulso(t, 1.75, 2.0, 9, 10), (0, .62, -1.02), .25)(e) if t > 1.7 else {}); o.update(_toalla(t, 2.02)(e)); return o
    return con(p, fx=fx)
def _toalla(t, t0):
    """La toalla que tiran desde el rincón: llega volando, abierta, y le cae en la cara (y ahí se queda, pegada al cuerpo)."""
    def f(e):
        if t < t0: return {}
        R, o = e.W['Torso'], e.pos['Torso']; b = o + R @ (V(.02, .955, .285) - e.P['Torso']); Rb = R @ giro(x=90) @ giro(y=20); u = lim((t - t0)/.72); q = V(1.9, 1.05, .9)*(1 - u) + b*u + V(0, 1.6*u*(1 - u), 0); k = suave(lim((u - .7)/.3))
        return dict(FxToalla=dict(p=q, g=mezcla_giro(giro(260*u + 40, 300*u, 90*u), Rb, k), s=np.array([1.12, 1 - .55*k, 1.12])))
    return f
T_TIRADO = 3.20
def p_tirado(t): return con(None, **_tirado(3.2*seno(t, T_TIRADO), t), eje=ESPALDA, fx=todo(orbita(t, 1.0, (0, .62, -1.02), .25, T=1.6), _toalla(9, 0)))
T_SALE = 2.10
def p_sale(t):
    """Aparece como cangrejo: asoma los ojos por la arena, mira a los dos lados y sale de un uppercut."""
    y = float(ks(t, (0, -1.46), (.16, -1.045, 'd'), (.90, -1.045), (1.02, -1.20), (1.30, .20, 'd'), (1.33, .21), (1.54, 0, 'a'), (2.1, 0))); lo = float(ks(t, (0, 0), (.30, 0), (.40, 1.0, 'd'), (.60, 1.0), (.70, -1.0, 'd'), (.88, -1.0), (.98, 0), (2.1, 0))); p = sec(t, (0, SUELTO), (.92, SUELTO), (1.04, UC), (1.22, U2, 'd'), (1.40, U2), (1.54, mas(G, cad=(0, -.08, 0))), (1.80, G, 'r'), (2.10, G), antes={}); en = lim((1.02 - t)*12)
    p = mas(dict(p, raiz=(0, y, 0)), torso=(-p['torso'][0]*en, 0, 0)); p = dict(p, ve=(3.2*lo, 1.0 + y + .28*0, 2.4) if t < 1.0 else (0, 1.0, 3.0), parp=(.30, .18) if t < 1.0 else p['parp'], tallos=((0, 0), (0, 0)) if t < 1.0 else p['tallos'])
    w = lim((t - 1.47)/.07); ai = pulso(t, 1.04, 1.16, 1.36, 1.50); q = p['pies']          # hasta que cae, las piernas cuelgan del cuerpo
    if w < 1: p['pies'] = {l: [(1 - w, dict(pie(x=(.02 if l == 'D' else -.02), z=(.11 if l == 'D' else -.09)*(1 - .4*ai), y=.03 + .05*ai*(l == 'D'), talon=16 + 22*ai, giro_=(-12 if l == 'D' else -20)), en='pelea')), (w, q[l])] if w > 0 else dict(pie(x=(.02 if l == 'D' else -.02), z=(.11 if l == 'D' else -.09)*(1 - .4*ai), y=.03 + .05*ai*(l == 'D'), talon=16 + 22*ai, giro_=(-12 if l == 'D' else -20)), en='pelea') for l in 'DI'}
    return con(p, fx=todo(polvo(t, .02, (0, .02, .08), 0, 6, .22, .70, .5, .06), (lambda e: polvo(t, 1.04, (0, .03, 0), 0, 8, .55, 1.35, .65, .30)) if t > .7 else {}, (lambda e: polvo(t, 1.52, (0, .02, .02), 0, 8, .40, .85, .5, .06)) if t > 1.50 else {}, luna(t, 'I', 1.06, 1.26, 'alto', 0, c=(0, .92 + y, .18))))

# ------------------------------------------------------------------------------ los tres especiales
def en_pelea(e, p): return e._en('pelea')[1](p)
T_ARPON, ARPON_SALE = 2.95, 1.24; LATE_ARPON = (.46, .70, .92)          # segundos en que el guante late mientras carga
APUNTA = g_(cad=(-.045, -.130, -.080), cadg=(4, -44, 3), torso=(8, -24, 8), pies=dict(D=pie(x=-.02, z=.200, giro_=-14), I=pie(x=-.06, z=-.215, giro_=-34)), hombros=dict(D=(.03, .02, .02)), brazos=dict(D=golpe((.090, .930, .600), do=(.20, 1, 0), codo=(.55, -.60, -1), fijo=1), I=golpe((-.430, .650, -.540), do=(-.55, .80, .10), codo=(1, .30, .35), fijo=1)), ceno=(27, 27), cejas=((-.011, 24), (-.011, 24)), parp=(.26, .20), bajo=(.4, .4), pup=.82, boca=-4, tallos=((10, 2), (10, 2)))          # apunta con la izquierda y junta todo atrás
ARCO = g_(cad=(.0, -.095, .040), cadg=(4, -4, 0), torso=(9, 2, 5), pies=dict(D=pie(x=-.02, z=.300, giro_=-12), I=pie(x=-.02, z=-.180, talon=34, giro_=-6)), brazos=dict(D=golpe((.250, .800, .330), do=(.85, .15, .45), codo=(.20, -1, 0)), I=golpe((-.700, .840, .200), do=(-.30, .90, .20), codo=(1, .10, -.6), fijo=1)), ceno=(28, 28), cejas=((-.011, 24), (-.011, 24)), boca=10)          # el gancho viene abierto, por afuera
LANZA = g_(cad=(.020, -.095, .150), cadg=(5, 32, 0), torso=(15, 26, 4), hombros=dict(I=(-.035, .030, .065)), pies=dict(D=pie(x=-.02, z=.330, giro_=-8), I=pie(x=.015, z=-.090, talon=58, giro_=26)), brazos=dict(I=golpe((-.020, .890, 1.010), do=(-.10, 1, 0), codo=(.55, -.45, -1), fijo=1), D=golpe((.235, .780, .200), do=(.85, .15, .45), codo=(.10, -1, .05))), ceno=(28, 28), cejas=((-.012, 26), (-.012, 26)), parp=(.18, .12), boca=17)          # y termina derecho, como una lanza
SOPLA = g_(cadg=(2, -14, 0), torso=(3, -2, 5), cad=(0, -.020, 0), brazos=dict(D=SUELTO['brazos']['D'], I=golpe((-.215, .640, .500), do=(-.7, .2, .7), codo=(.8, -1, 0), a=(.42, .80, .02))), parp=(.55, .45), bajo=(.4, .4), ceno=(2, 2), cejas=((.010, 0), (.014, -4)), boca=4, tallos=((8, -6), (8, -6)))
CADERAZO = g_(cad=(-.020, -.075, -.020), cadg=(3, -26, 1), torso=(6, -14, 5), pies=dict(D=pie(x=-.01, z=.100, giro_=-14), I=pie(x=-.03, z=-.110, giro_=-32)), brazos=dict(D=golpe((.150, .860, .480), do=(.60, .70, .10), codo=(.50, -.80, -.6), fijo=1), I=golpe((-.500, .640, -.060), do=(-1, .10, .10), codo=(.8, .10, -1), a=(-.10, -.95, .10), fijo=1)), ceno=(22, 22), cejas=((-.008, 20), (-.008, 20)), boca=-2)
def tiembla(t, a, b, k=1.0, f=17):
    w = lim((t - a)/max(.01, b - a))*(a < t < b); return V(math.sin(TAU*f*t), math.sin(TAU*f*1.13*t + 1), math.sin(TAU*f*.91*t + 2))*.0085*k*w
def p_arpon(t):
    """Gancho arpón: apunta con la izquierda, carga la derecha atrás hasta que tiembla y tira el gancho: la fuerza sale disparada como una lanza. Después sopla el guante, que echa humo."""
    p = sec(t, (0, G), (.15, CADERAZO, 'a'), (.34, APUNTA, 'd'), (1.00, mas(APUNTA, cad=(-.015, -.062, -.040), cadg=(0, -6, 0), torso=(4, -9, 3), I=(.020, .010, -.030), D=(0, .035, .02))), (1.13, ARCO, 'a'), (1.24, LANZA, 'd'), (1.34, mas(LANZA, cad=(0, 0, -.035), torso=(-3, 0, 0))), (1.58, mas(LANZA, cad=(0, 0, -.040), torso=(-3, 0, 0))), (1.90, SOPLA), (2.50, SOPLA), (2.80, G), (2.95, G), antes={}); v = tiembla(t, .32, 1.02); g = float(ks(t, (0, 1), (.30, 1), (1.02, 1.24), (1.24, 1.30), (1.34, .94, 'd'), (1.55, 1), (3, 1))) + .10*sum(campana(t, a, .07) for a in LATE_ARPON); so = campana(t, 2.04, .13) + campana(t, 2.36, .13)
    return mas(dict(p, guantes=dict(I=(g, g)), boca=p.get('boca', 0) + 13*so, parp=tuple(a + .35*so for a in p.get('parp', (0, 0))), patas=dict(onda=12*lim((t - .3)*2)*(t < 1.1), fase=t*5, sube=14*pulso(t, .3, .9, 1.1, 1.3))), cad=tuple(v), I=tuple(v*2.2), D=tuple(v*.8), torso=(8*so - 3*pulso(t, 1.92, 2.0, 2.36, 2.5)*(1 - so), 0, 0))
T_PERLA, PERLA_SALE = 2.30, 1.22
PERLA0 = V(-.350, .640, .110)          # dónde la junta, al costado
def _junta(ab):
    """Los dos guantes sosteniendo la perla: el derecho desde atrás, el izquierdo de costado; ab: cuánto se separan."""
    d, i = uni(V(-.86, -.26, -.30)), uni(V(.30, .20, .93)); return dict(D=golpe(tuple(PERLA0 - d*ab), do=(-.05, .80, -.55), codo=(1, -.35, .1), a=tuple(d), fijo=1), I=golpe(tuple(PERLA0 - i*ab), do=(-.80, -.20, .30), codo=(.7, .25, -1), a=tuple(i), fijo=1))
JUNTA = g_(cad=(-.025, -.125, -.045), cadg=(5, -34, 2), torso=(11, -20, 7), pies=dict(D=pie(x=.0, z=.200, giro_=-14), I=pie(x=-.05, z=-.190, giro_=-30, talon=8)), brazos=_junta(.36), ceno=(20, 20), cejas=((-.006, 18), (-.006, 18)), parp=(.24, .16), boca=-4, tallos=((8, 2), (8, 2)))
EMPUJA = g_(cad=(.0, -.095, .110), cadg=(5, -4, 0), torso=(17, 0, 0), hombros=dict(D=(0, 0, .055), I=(0, 0, .055)), pies=dict(D=pie(x=.0, z=.320, giro_=-10), I=pie(x=-.02, z=-.110, talon=44, giro_=-14)), brazos=dict(D=golpe((.185, .800, .800), do=(1, .25, .10), codo=(.8, -1, -.4), a=(-.22, .06, .97)), I=golpe((-.185, .800, .800), do=(-1, .25, .10), codo=(.8, -1, -.4), a=(.22, .06, .97))), ceno=(27, 27), cejas=((-.011, 24), (-.011, 24)), parp=(.18, .12), boca=20, tallos=((12, 2), (12, 2)))
PERLA1 = V(.0, .815, 1.330)          # de dónde sale
def p_perla(t):
    """Perla de marea: junta los guantes al costado, el agua gira y se hace una perla de luz, y la empuja hacia adelante con las dos manos."""
    c = float(ks(t, (0, 0), (.28, 0), (1.02, 1), (3, 1))); J_ = lambda k: con(JUNTA, brazos=_junta(.355 + .125*k)); p = sec(t, (0, G), (.28, J_(0)), (1.00, J_(1)), (1.08, mas(J_(1), cad=(-.01, -.020, -.030), torso=(2, -5, 2))), (1.22, EMPUJA, 'g'), (1.32, mas(EMPUJA, cad=(0, 0, -.030), torso=(-3, 0, 0))), (1.58, mas(EMPUJA, cad=(0, 0, -.035), torso=(-3, 0, 0))), (1.98, G, 'v'), (2.30, G), antes={}); v = tiembla(t, .40, 1.06, .7, 15)
    def fx(e):
        if PARA_JUEGO or not .30 < t < 1.09: return {}          # solo la carga: el tiro lo ponen el video y el juego
        q = en_pelea(e, PERLA0) + v; r = (.10 + .90*c)*(1 + .05*math.sin(TAU*7*t)); return dict(FxPerla=dict(p=q, g=(200*t, 300*t, 0), s=r), FxRemolino=dict(p=q, g=(20*math.sin(3*t), -900*t, 12), s=r*(1.0 + .18*(1 - c))))
    return con(mas(dict(p, patas=dict(onda=14*c*(t < 1.2), fase=t*4, sube=12*c*(t < 1.2))), cad=tuple(v), D=tuple(v*1.4), I=tuple(-v*1.4)), fx=fx)
T_FUEGO, FUEGO_GOLPE, FUEGO_ALTO, FUEGO_CAE = 2.70, .74, 1.85, 1.80
RASPA0 = g_(cad=(.0, -.215, .010), cadg=(8, -8, 2), torso=(20, -4, 9), brazos=dict(D=golpe((.230, .830, .400), do=(.80, .45, .10), codo=(.05, -1, .05)), I=golpe((-.260, .560, .330), do=(-.3, .3, 1), codo=(1, .15, -.5), a=(.05, -.93, .36))), pies=dict(D=pie(x=.0, z=.180, giro_=-14), I=pie(x=-.03, z=-.170, talon=34, giro_=-20)), ve=(0, .8, 2.0), ceno=(18, 18), boca=-2)          # apoya el guante en la lona, adelante
RASPA1 = g_(cad=(-.035, -.245, -.020), cadg=(9, -38, 4), torso=(21, -20, 13), brazos=dict(D=golpe((.200, .850, .420), do=(.80, .45, .10), codo=(.05, -1, .05)), I=golpe((-.440, .585, -.130), do=(-.6, .35, .6), codo=(1, .30, -.8), a=(-.18, -.90, -.38))), pies=dict(D=pie(x=.0, z=.180, giro_=-14), I=pie(x=-.03, z=-.170, talon=30, giro_=-26)), ve=(0, 1.2, 2.0), ceno=(26, 26), cejas=((-.010, 22), (-.010, 22)), boca=-4, tallos=((-10, 4), (-10, 4)))          # y lo arrastra hacia atrás: se prende como un fósforo
_AIRE = dict(D=pie(x=.0, z=.13, y=.15, talon=20, giro_=-6, en='pelea'), I=pie(x=.01, z=-.10, y=-.03, talon=46, giro_=-10, en='pelea'))
SUBE_ = g_(cad=(0, .0, 0), cadg=(-3, 14, 0), torso=(-11, 18, 7), hombros=dict(I=(0, .075, .02)), brazos=dict(D=golpe((.330, .570, .110), do=(.8, .3, .4), codo=(.6, -1, -.6)), I=golpe((-.225, 1.300, .100), do=(-.10, .05, 1), codo=(1, -.25, .15), a=(.10, 1, .06))), pies=_AIRE, ve=(0, 4.0, 1.6), ceno=(24, 24), cejas=((-.006, 22), (-.006, 22)), boca=19, tallos=((-14, 6), (-14, 6)))
BAJA_ = con(SUBE_, torso=(4, 4, -4), brazos=dict(D=golpe((.560, .860, .160), do=(.2, .9, .3), codo=(1, -.4, -.2)), I=golpe((-.560, .900, .160), do=(-.2, .9, .3), codo=(1, -.4, -.2))), ve=(0, .2, 1.6), boca=6)
CAE_ = g_(cad=(0, -.215, .02), cadg=(8, -8, 0), torso=(20, -2, 0), brazos=dict(D=golpe((.430, .660, .330), do=(.6, .8, .1), codo=(1, -.5, -.2)), I=golpe((-.440, .660, .260), do=(-.6, .8, .1), codo=(1, -.5, -.2))), boca=2)
def p_fuego(t):
    """Uppercut de fuego: raspa el guante en el piso, se le prende y sube girando con el puño en alto dentro de una columna de llamas."""
    p = sec(t, (0, G), (.20, RASPA0), (.26, RASPA0), (.44, RASPA1, 'l'), (.62, mas(RASPA1, cad=(0, -.012, 0), torso=(1, -3, 1))), (.74, UI, 'g'), (.90, SUBE_, 'd'), (1.42, SUBE_), (1.62, BAJA_), (1.80, CAE_, 'a'), (1.90, mas(CAE_, cad=(0, -.02, 0))), (2.16, SUELTO), (2.44, SUELTO), (2.70, G), antes={})
    y = float(ks(t, (0, 0), (.74, 0), (1.26, FUEGO_ALTO, 'd'), (1.36, FUEGO_ALTO), (FUEGO_CAE, 0, 'a'), (3, 0))); gi = float(ks(t, (0, 0), (.72, 0), (1.30, 720, 'd'), (3, 720))) % 360; w = pulso(t, .74, .80, FUEGO_CAE - .05, FUEGO_CAE); v = tiembla(t, .44, .72, .8); ap = pulso(t, 2.08, 2.18, 2.38, 2.50); s = math.sin(TAU*5*t)*ap
    q = p['pies']; pl = {l: (q[l] if w <= 0 else [(1 - w, dict((q[l] if isinstance(q[l], dict) and q[l]['en'] == 'mundo' else (UI if t < 1.3 else CAE_)['pies'][l]))), (w, _AIRE[l])]) for l in 'DI'}
    vx, vy, vz = p['ve']; a = math.radians(gi); ve = (vx*math.cos(a) + vz*math.sin(a), vy + y, vz*math.cos(a) - vx*math.sin(a))          # en el aire la mirada gira con el cuerpo
    return mas(dict(p, pies=pl, ve=ve, raiz=(0, y, .10*pulso(t, .72, .95, 1.5, 1.8)), girar=(0, gi, 0)), cad=tuple(v), I=tuple(v*1.5 + V(.10*s, .05*abs(s), 0)), torso=(0, 0, 3*s))

# ------------------------------------------------------------------------------ la lista
CLIPS = [('Idle_loop', T_IDLE, p_idle), ('Jab', T_JAB, p_jab), ('Uno_dos', T_UNO, p_unodos), ('Gancho', T_GANCHO, p_gancho), ('Uppercut', T_UPPER, p_uppercut), ('Higado', T_HIGADO, p_higado), ('Combo', T_COMBO, p_combo), ('Contragolpe', T_CONTRA, p_contra), ('Pendulo', T_ROLIDO, p_rolido),
         ('Esquivas', T_ESQ, p_esquivas), ('Esquiva_D', T_ESQD, p_esq_i), ('Esquiva_I', T_ESQD, p_esq_d), ('Cubre', T_CUBRE, p_cubre), ('Caminar_loop', T_CAM, p_camina), ('Retrocede_loop', T_CAM, p_retro), ('Lateral_loop', T_LAT, p_lateral), ('Correr_loop', T_COR, p_corre), ('Cambio_de_pies', T_ALI, p_ali),
         ('Te_vio', T_VIO, p_te_vio), ('Cuerda_loop', T_CUERDA, p_cuerda), ('Sombra', T_SOMBRA, p_sombra), ('Esquina_loop', T_ESQUINA, p_esquina), ('Provoca', T_PROV, p_provoca), ('Afloja', T_CUELLO, p_cuello), ('Victoria', T_VICT, p_victoria), ('Saluda', T_SALUDA, p_saluda),
         ('Golpe', T_GOLPE, p_golpe), ('Golpe_fuerte', T_FUERTE, p_golpe_fuerte), ('Aturdido_loop', T_ATUR, p_aturdido), ('Cuenta', T_CUENTA, p_cuenta), ('Muerte', T_MUERTE, p_muerte), ('Nocaut_loop', T_TIRADO, p_tirado), ('Sale', T_SALE, p_sale),
         ('Gancho_arpon', T_ARPON, p_arpon), ('Perla_de_marea', T_PERLA, p_perla), ('Uppercut_de_fuego', T_FUEGO, p_fuego)]
def animar(m, solo=None):
    prep(m); a = Actor(m); r = Cuelga(a)
    for n, T, f in CLIPS:
        if solo is None or n in solo: hornear(m, r, n, T, lambda t, f=f: con(None, **f(t)))
