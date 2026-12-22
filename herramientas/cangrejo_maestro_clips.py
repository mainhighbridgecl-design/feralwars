"""Lo que hace el Cangrejo gigante, el maestro: los golpes de su alumno (cangrejo_clips.py), más lentos y más pesados, y lo que es solo suyo.

En calma es puro maestro: espera con las manos atrás, se acaricia la barba, lustra su cinturón, muestra un gancho en cámara lenta y a veces se
queda dormido parado. Cuando su alumno lo saluda («¡Master!»), lo mira desde arriba con una ceja alzada y asiente.
Pelea con UNA sola mano: la otra sigue atrás. Recién con la mitad de la vida saca la izquierda y se pone serio. De ahí los clips van de a dos:
los que terminan en «_una» son con una mano. Cuando pierde no lo noquean: se arrodilla, te reconoce y se inclina.
"""
import math
import numpy as np
from prismas import *
import actor, cangrejo as C, cangrejo_clips as K
from cangrejo_actor import *
from cangrejo_poses import *
from cangrejo_clips import mas, parpadea, _simetrica, todo, polvito, luna, rayas_, golpea, tiembla, en_pelea, gotas, SUSTO, SUELTO, PEGADO, G, HR, HR2, UI, U2, X, UC, CHOCA, ABRE

# ------------------------------------------------------------------------------ el cuerpo: el mismo, y lo que le cuelga
PELOS = ('Barba', 'Barba1', 'BigoteD', 'Bigote2D', 'BigoteI', 'Bigote2I', 'Mono')
class ActorM(Actor):
    def resolver(s, p, t=0.0):
        super().resolver(p, t); s._pon('Carne'); s._pon('Mandibula', s.g['Mandibula']['r']); pe = p.get('pelo') or {}
        for n in PELOS: s._pon(n, giro(*pe.get(n, (0, 0, 0))))
        a = math.sin(math.radians(max(0.0, p.get('boca', 0) or 0.0))); s.W['Barba'] = s.W['Carne'] @ giro(*pe.get('Barba', (0, 0, 0))); s.pos['Barba'] = s.pos['Carne'] + s.W['Carne'] @ (s.P['Barba'] - s.P['Carne'] + V(0, -.150*a, .030*a))          # al abrir la boca la barba baja con el mentón, pero no gira con él: si no, se mete en la panza
        s.W['Barba1'] = s.W['Barba'] @ giro(*pe.get('Barba1', (0, 0, 0))); s.pos['Barba1'] = s.pos['Barba'] + s.W['Barba'] @ (s.P['Barba1'] - s.P['Barba']); return s
class CuelgaM(Cuelga):
    #                      pieza       Hz  freno tope aire peso piso
    G1 = Cuelga.G1 + [('Barba', 2.3, .38, 44, 1.0, 3.0, .02), ('BigoteD', 3.8, .36, 20, .8, 2.2, .02), ('BigoteI', 3.8, .36, 20, .8, 2.2, .02), ('Mono', 5.5, .30, 16, .4, .2, .02)]
    G2 = Cuelga.G2 + [('Barba1', 2.0, .30, 40, 1.3, 1.2, .01), ('Bigote2D', 2.7, .30, 34, 1.1, 2.6, .01), ('Bigote2I', 2.7, .30, 34, 1.1, 2.6, .01)]
    PANZA = dict(Barba=.05, Barba1=.16, BigoteD=.05, BigoteI=.05, Bigote2D=.10, Bigote2I=.10)          # cuánto pueden irse para atrás antes de topar con la panza
    def _paso(s, g, Wp, x, R, viento, dt):
        o = super()._paso(g, Wp, x, R, viento, dt); z = s.a.W['Torso'][:, 2]
        for i, n in enumerate(g['n']):
            if n not in s.PANZA: continue
            W0 = Wp[i] @ R[i]; w0 = W0 @ g['v'][i]; w = g['q'][i] - x[i]; k = float(np.dot(w0 - w, z)) - s.PANZA[n]*g['L'][i]
            if k > 0: w = w + z*k; w *= g['L'][i]/np.linalg.norm(w); g['u'][i] = g['u'][i]*.6; g['q'][i] = x[i] + w; o[i] = lleva(w0, w) @ W0
        return o

# ------------------------------------------------------------------------------ posturas de maestro
def cara_(parp=.52, bajo=.45, ceno=-4, ceja=(-.016, -3), **k): return dict(parp=(parp, parp), bajo=(bajo, bajo), ceno=(ceno, ceno), cejas=(ceja, ceja), **k)
PLANTA = dict(D=pie(x=.045, z=.030, giro_=10), I=pie(x=-.045, z=.0, giro_=-10))
D_ATRAS = golpe((.200, .625, -.298), do=(.15, .30, -1), codo=(1, -.20, -.25), a=(-.86, -.36, -.42), en='torso'); I_ATRAS = golpe((-.186, .588, -.330), do=(-.15, .30, -1), codo=(1, -.20, -.25), a=(.86, -.32, -.46), en='torso')
ATRAS = dict(D=D_ATRAS, I=I_ATRAS)          # las dos manos juntas, atrás
MANOS_ATRAS = g_(cadg=(0, 0, 0), torso=(-5, 0, 0), cad=(0, -.012, 0), pies=PLANTA, brazos=ATRAS, tallos=((2, 2), (2, 2)), boca=0, **cara_())
MAESTRO = con(MANOS_ATRAS, torso=(-6, 0, 3), parp=(.26, .62), bajo=(.45, .60), ceno=(-6, 10), cejas=((.014, -14), (-.020, 8)), tallos=((-4, 6), (5, -2)))          # la cara de maestro: una ceja arriba
def acaricia(u, x=0.0): return golpe((-.250 + x, .800 - .165*u, .430 + .030*u), do=(.10, .10 + .25*u, 1), codo=(1, -.60, -.05), a=(.92, .16 - .46*u, .02), en='torso')          # el guante derecho baja por la barba: u de 0 a 1
PIENSA = con(MANOS_ATRAS, cadg=(0, 6, 0), torso=(-1, 5, 3), brazos=dict(D=D_ATRAS, I=acaricia(.75)), parp=(.34, .60), cejas=((.006, -10), (-.018, 4)))
def una(p, **k): return con(p, brazos=dict(p['brazos'], D=D_ATRAS), hombros={**p.get('hombros', {}), 'D': (0, 0, 0)}, **k)          # la misma postura con la izquierda guardada atrás
GM = g_(cadg=(0, 10, 0), torso=(-3, 8, 0), cad=(0, -.024, 0), pies=dict(D=pie(x=.030, z=-.050, giro_=18), I=pie(x=-.030, z=.115, giro_=-6)), brazos=dict(D=D_ATRAS, I=golpe((-.300, .690, .500), do=(-.45, -.45, .78), codo=(.22, -1, -.1), a=(.10, .86, .50))), tallos=((4, 0), (4, 0)), boca=0, **cara_(.42, .45, 6, (-.014, 2)))          # en guardia, con una mano
LLAMA = con(GM, torso=(-5, 12, 2), brazos=dict(D=D_ATRAS, I=golpe((-.270, .690, .600), do=(-.15, -.82, .58), codo=(.22, -1, 0), a=(.05, .60, .80))), parp=(.30, .56), cejas=((.012, -12), (-.018, 6)))
GS = con(G, torso=(5, -5, 0), brazos=dict(D=golpe((.285, .715, .470), do=(.80, .45, .10), codo=(.05, -1, .05)), I=golpe((-.300, .735, .240), do=(-.80, .10, .60), codo=(.08, -1, .15))), boca=0, **cara_(.12, .35, 24, (-.014, 18)))          # en serio, con las dos
RIE = con(MANOS_ATRAS, torso=(-13, 0, 4), feliz=(1, 1), boca=16, cejas=((.012, -8), (.012, -8)), tallos=((-8, 6), (-8, 6)))
DORMIDO = con(MANOS_ATRAS, torso=(11, 0, 6), cad=(.012, -.030, 0), parp=(1, 1), bajo=(.25, .25), tallos=((24, 12), (26, 8)), boca=5, ve=(0, .3, 2.0))
# ---- golpes con una mano, saliendo de GM (el pie derecho va adelante)
P0 = mas(GM, cad=(0, -.014, -.022), torso=(3, -12, 0), I=(-.01, -.01, -.105))
P1 = g_(cadg=(3, 26, 0), torso=(6, 20, 2), cad=(0, -.045, .075), hombros=dict(I=(-.030, .025, .055)), pies=dict(D=pie(x=.020, z=-.060, giro_=18, talon=20), I=pie(x=-.020, z=.235, giro_=-2)), brazos=dict(D=D_ATRAS, I=golpe((-.030, .860, .925), do=(-.10, 1, 0), codo=(.55, -.55, -1), fijo=1)), tallos=((6, 0), (6, 0)), boca=3, **cara_(.34, .4, 14, (-.014, 10)))
GP0 = g_(cadg=(3, -20, 0), torso=(5, -16, 4), cad=(-.035, -.070, -.010), pies=GM['pies'], brazos=dict(D=D_ATRAS, I=golpe((-.530, .780, .270), do=(-.55, .85, 0), codo=(1, .02, -.75), fijo=1)), boca=0, **cara_(.34, .4, 14, (-.014, 10)))
GP1 = una(HR, pies=dict(D=pie(x=.020, z=-.070, talon=24, giro_=30), I=pie(x=-.020, z=.170, giro_=20, talon=10)), boca=5, **cara_(.26, .4, 18, (-.014, 14))); GP2 = mas(una(HR2, pies=GP1['pies'], boca=5, **cara_(.26, .4, 18, (-.014, 14))), torso=(0, 4, 0))
UP0 = g_(cadg=(6, -20, 4), torso=(14, -12, 9), cad=(-.040, -.165, -.010), pies=GM['pies'], brazos=dict(D=D_ATRAS, I=golpe((-.330, .560, .190), do=(-.45, .10, 1), codo=(.45, -.6, -.8))), ve=(0, 1.15, 2.0), tallos=((-10, 4), (-10, 4)), boca=0, **cara_(.30, .4, 16, (-.014, 12)))
UP1 = una(UI, pies=dict(D=pie(x=.020, z=-.060, talon=20, giro_=24), I=pie(x=-.020, z=.150, giro_=4, talon=16)), boca=5, **cara_(.26, .4, 18, (-.014, 14))); UP2 = una(U2, pies=dict(D=pie(x=.020, z=-.060, talon=26, giro_=24), I=pie(x=-.020, z=.150, giro_=4, talon=26)), raiz=(0, 0, 0), boca=6, **cara_(.20, .4, 16, (-.010, 10)))
EV = con(GM, cad=(.075, -.070, -.050), cadg=(-2, 4, -5), torso=(-12, 12, -19), brazos=ATRAS, tallos=((2, 12), (2, -8)), **cara_(.55, .45, -4, (-.012, -4)))          # se corre, con las dos manos atrás
# ---- el golpe de una pulgada
PU0 = g_(cadg=(0, 22, 0), torso=(1, 16, 0), cad=(0, -.050, .035), hombros=dict(I=(-.02, .01, .03)), pies=dict(D=pie(x=.045, z=-.110, giro_=26), I=pie(x=-.030, z=.200, giro_=-2)), brazos=dict(D=D_ATRAS, I=golpe((-.050, .800, .800), do=(-.85, .50, .10), codo=(.30, -1, -.6), a=(.05, .10, 1), fijo=1)), tallos=((6, 0), (6, 0)), boca=0, **cara_(.55, .5, 2, (-.016, -2)))
PU1 = mas(PU0, cad=(0, -.012, -.018), torso=(0, -4, 0), I=(0, 0, -.045))
PU2 = con(mas(PU0, cad=(0, -.012, .075), torso=(8, 9, 0), cadg=(3, 8, 0), I=(.010, .015, .150)), boca=16, tallos=((14, 2), (14, 2)), **cara_(-.05, .3, 26, (-.012, 20)))

# ------------------------------------------------------------------------------ dónde pega cada uno (para las estrellas del visor)
GOLPE_DE = dict(palmazo=('I', P1), gancho_una=('I', GP1), upper_una=('I', UP1), pulgada=('I', PU2))
def prep(m):
    K.prep(m); a = ActorM(m)
    for n, (l, q) in GOLPE_DE.items(): K.IMP[n] = nudillos(a.resolver(con(q)), l, .33)

# ------------------------------------------------------------------------------ tranquilo
T_IDLE = 6.4
def p_idle(t):
    """Espera con las manos atrás: respira hondo, se balancea de los talones a las puntas, mueve los bigotes y mira a un lado y a otro sin apuro."""
    lo = float(ks(t, (0, 0), (.9, 0), (1.6, 1), (2.7, 1), (3.5, -.8), (5.0, -.8), (5.8, 0), (6.4, 0))); ta = pulso(t, 3.7, 4.05, 4.35, 4.62); re = campana(t, 4.68, .10); b = max(parpadea(t, 1.15, 5.35), campana(t, 3.1, .16)); r = seno(t, 3.2); bi = campana(t, 2.05, .13) - .7*campana(t, 2.30, .13) + .4*campana(t, 2.52, .13); a, c = MANOS_ATRAS['parp']
    p = dict(MANOS_ATRAS, respira=.5 + .5*r, ve=(2.0*lo, .95, 3.0), parp=(a + (1 - a)*b, c + (1 - c)*b), pelo=dict(BigoteD=(0, 0, 9*bi), BigoteI=(0, 0, -9*bi)), patas=dict(onda=4, fase=t/3.2))
    return mas(p, cad=(.006*seno(t, 6.4), .003*r + .020*ta - .010*re, .010*ta), torso=(-1.2*r - 2*ta + 2.5*re, 3*lo, 1.0*seno(t, 6.4, .2)), D=(0, .004*r, 0), I=(0, .004*r, 0), pies=dict(D=dict(talon=15*ta), I=dict(talon=15*ta)))
def _marcha(u, S, sw=.42, alto=.055, punta=26, taco=12):
    """Un pie que camina de verdad: despega la punta al final, vuela y apoya el talón primero. Devuelve (z, y, talón)."""
    u %= 1.0
    if u < sw: w = u/sw; return S*(-.5 + suave(w)), alto*math.sin(math.pi*w)**.8, punta*(1 - suave(lim(w*1.6))) - taco*suave(lim((w - .55)/.45))
    w = (u - sw)/(1 - sw); return S*(.5 - w), 0.0, -taco*(1 - suave(lim(w/.16))) + punta*suave(lim((w - .68)/.32))
T_CAM, S_CAM = 1.16, .34
def p_camina(t):
    """Pasea con las manos atrás: pasos lentos, la panza va de un lado a otro y los ojos ni se mueven."""
    u = t/T_CAM; a, b = _marcha(u, S_CAM), _marcha(u + .5, S_CAM); s, c = seno(u, 1, -.21), math.cos(TAU*2*(u - .21))
    return mas(dict(MANOS_ATRAS, pies=dict(D=pie(x=.030, z=.010 + a[0], y=a[1], talon=a[2], giro_=9), I=pie(x=-.030, z=.010 + b[0], y=b[1], talon=b[2], giro_=-9)), respira=.5 + .4*seno(t, T_CAM*2), patas=dict(onda=7, fase=u)), cad=(-.020*s, -.006 + .009*c, 0), cadg=(0, 6*seno(u, 1, .04), -2.4*s), torso=(1.0*c, -9*seno(u, 1, .04), 4.4*s))
T_COR, S_COR = .36, .21
def p_corre(t):
    """Los pasitos del maestro: las piernas van a mil y de la cintura para arriba no se mueve nada, con las manos atrás."""
    u = t/T_COR; a, b = _marcha(u, S_COR, .48, .055, 20, 5), _marcha(u + .5, S_COR, .48, .055, 20, 5); c = math.cos(TAU*2*(u - .2))
    return mas(con(MANOS_ATRAS, cad=(0, -.062, .010), torso=(9, 0, 0), pies=dict(D=pie(x=.0, z=.0 + a[0], y=a[1], talon=a[2], giro_=4), I=pie(x=.0, z=.0 + b[0], y=b[1], talon=b[2], giro_=-4)), viento=2.6, tallos=((8, 0), (8, 0)), patas=dict(onda=12, fase=u), respira=.6, **cara_(.48, .45, 6, (-.016, 2))), cad=(0, .006*c, 0), torso=(0, 0, 1.0*seno(u)))
T_ACA = 4.0
def p_acaricia(t):
    """Se acaricia la barba dos veces, de arriba abajo. «Mmm...»"""
    A = lambda u: con(PIENSA, brazos=dict(D=D_ATRAS, I=acaricia(u)), torso=(-3 + 5*u, 4 + 2*u, 3)); mm = pulso(t, .95, 1.1, 1.5, 1.7) + .7*pulso(t, 2.1, 2.25, 2.7, 2.9)
    p = sec(t, (0, MANOS_ATRAS), (.62, A(-.15)), (.80, A(-.15)), (1.55, A(1.05), 's'), (1.95, con(A(-.10), brazos=dict(D=D_ATRAS, I=acaricia(-.10, -.05)))), (2.75, A(1.10), 's'), (3.00, A(1.0)), (3.65, MANOS_ATRAS), (4.0, MANOS_ATRAS), antes={})
    ab = pulso(t, .85, .95, 1.50, 1.70) + pulso(t, 2.05, 2.15, 2.70, 2.95); return dict(p, boca=2.5*mm*(.6 + .4*math.sin(TAU*3*t)), respira=.5 + .5*seno(t, 2.0), pelo=dict(Barba=(-5*ab, 0, 0), Barba1=(-12*ab, 0, 0), BigoteI=(0, 0, -4*ab)))
T_LUS = 4.2
def p_lustra(t):
    """Le echa el aliento al guante, le saca brillo a la perla de su cinturón y se queda mirándola."""
    BO = con(MANOS_ATRAS, torso=(2, 6, -2), brazos=dict(D=D_ATRAS, I=golpe((-.260, .770, .480), do=(-.25, .20, 1), codo=(1, -.8, 0), a=(.80, .52, -.10), en='torso')), parp=(.70, .70)); a = TAU*1.7*(t - 1.35); w = pulso(t, 1.30, 1.45, 2.65, 2.80)
    LU = con(MANOS_ATRAS, torso=(9, 8, 0), cad=(0, -.018, -.02), brazos=dict(D=D_ATRAS, I=golpe((-.235, .540, .400), do=(-.10, .35, 1), codo=(1, -.25, .1), a=(.90, -.18, -.12), en='pelea')), ve=(-.05, .30, .75), tallos=((16, 2), (16, 2)), parp=(.44, .44)); OR = con(MAESTRO, torso=(-9, 0, 0), feliz=(0, 0), ve=(0, 1.0, 3.0), tallos=((-4, 4), (-4, 4)), parp=(.60, .60), cejas=((.006, -8), (.006, -8)), ceno=(-8, -8))
    p = sec(t, (0, MANOS_ATRAS), (.50, BO), (1.02, BO), (1.32, LU), (2.80, LU), (3.05, mas(LU, I=(-.10, -.02, -.02))), (3.30, OR), (3.80, OR), (4.2, MANOS_ATRAS), antes={}); ha = campana(t, .78, .20)
    def fx(e): q = e.pos['Elastico'] + e.W['Elastico'] @ (V(0, .556 + C.SUBE, .30) - e.P['Elastico']) if 'Elastico' in e.pos else V(0, .60, .32); u = t - 2.86; return {'FxEstrella0': dict(p=q + V(.03, .03, .06), g=(0, 0, 160*u), s=.42*math.sin(math.pi*lim(u/.55)))} if 0 < u < .55 else {}
    return con(mas(dict(p, boca=p.get('boca', 0) + 13*ha), I=(.042*math.cos(a)*w, .030*math.sin(a)*w, .012*w), torso=(3*ha, 0, 1.2*math.sin(a)*w)), fx=fx)
T_DOR = 7.2
def p_dormita(t):
    """Se queda dormido parado: cabecea, le sale una burbuja de la nariz, revienta, y hace como si nada."""
    w = pulso(t, .3, 1.6, 4.55, 4.62); r = .5 - .5*math.cos(TAU*(t - .6)/1.5); D2 = con(DORMIDO, torso=(15, 0, -5), cad=(-.012, -.040, 0), tallos=((30, 8), (28, 14))); SU = con(MANOS_ATRAS, torso=(-10, 0, 0), cad=(0, .004, 0), abre=(1.10, 1.10), boca=8, tallos=((-10, 6), (-10, 6)), **cara_(-.15, .1, -6, (.018, -12)))
    p = sec(t, (0, MANOS_ATRAS), (.6, con(MANOS_ATRAS, parp=(.80, .80))), (1.5, DORMIDO), (2.3, DORMIDO), (3.1, D2), (4.52, D2), (4.64, SU, 'd'), (4.98, SU), (5.35, con(MANOS_ATRAS, ve=(1.6, .95, 3.0))), (5.80, con(MANOS_ATRAS, ve=(-1.6, .95, 3.0))), (6.30, con(MANOS_ATRAS, **cara_(.62, .5, -6, (-.012, -6)))), (7.2, MANOS_ATRAS), antes={}); tos = campana(t, 6.40, .09) + campana(t, 6.66, .09)
    def fx(e):
        c = e.pos['Carne'] + e.W['Carne'] @ (V(.040, .905 + C.SUBE, .335) - e.P['Carne']); u = t - 1.7
        if 0 < u < 2.86: s = lim(u/1.2)*(.55 + .45*(.5 - .5*math.cos(TAU*(t - .6)/1.5)))*(1 + .35*lim((u - 2.2)/.6)); return {'FxMoco': dict(p=c + e.W['Carne'] @ (V(.35, -.10, 1.0)*.090*s), s=max(.02, s))}
        if 0 <= u - 2.86 < .30: return {f'FxGota{i}': dict(p=c + V(.05 + .5*(u - 2.86)*math.sin(i*1.26), .5*(u - 2.86)*math.cos(i*1.26) - 3*(u - 2.86)**2, .10 + .5*(u - 2.86)), s=.6*(1 - (u - 2.86)/.30)) for i in range(5)}
        return {}
    return con(mas(dict(p, respira=(r if w > .5 else .5 + .4*seno(t, 3.2)), boca=p.get('boca', 0) + 3*r*w + 7*tos), torso=(3.0*r*w + 5*tos, 0, 0), cad=(0, .006*r*w, 0)), fx=fx)
T_ENS = 5.6
def p_ensena(t):
    """Muestra un gancho perfecto en cámara lenta, corrige el codo y asiente: «así»."""
    Q = con(GP1, tallos=((2, 4), (2, 4)), **cara_(.40, .45, 0, (-.010, -4))); Q2 = mas(Q, I=(0, .055, 0), torso=(-2, 0, 0)); p = sec(t, (0, MANOS_ATRAS), (.55, GM), (1.15, GP0), (1.45, GP0), (2.45, Q, 's'), (2.85, Q), (3.05, Q2, 'd'), (3.20, mas(Q, I=(0, .010, 0))), (3.40, Q2, 'd'), (3.75, Q2), (4.45, con(MAESTRO, ve=(0, .75, 2.4))), (5.05, con(MAESTRO, ve=(0, .75, 2.4))), (5.6, MANOS_ATRAS), antes={})
    si = campana(t, 4.66, .16) + campana(t, 5.00, .16); return con(mas(dict(p, boca=3*pulso(t, 4.3, 4.4, 5.1, 5.2)*(.5 + .5*math.sin(TAU*3.2*t))), torso=(8*si, 0, 0)), fx=luna(t, 'I', 1.70, 2.44, n=0, k=.95))

# ------------------------------------------------------------------------------ con su alumno
T_MIRA = 4.6
def p_mira(t):
    """Lo saluda su alumno: baja la mirada, levanta una ceja, lo mide un buen rato... y asiente despacio."""
    ab = (0, .50, 1.5); A = con(MANOS_ATRAS, ve=ab); B = con(MAESTRO, ve=ab); p = sec(t, (0, MANOS_ATRAS), (.30, A), (.62, B, 'd'), (1.75, B), (2.75, B), (3.10, con(PIENSA, brazos=dict(D=D_ATRAS, I=acaricia(.0)), ve=ab)), (3.75, con(PIENSA, brazos=dict(D=D_ATRAS, I=acaricia(1.05)), ve=ab)), (4.25, MANOS_ATRAS), (4.6, MANOS_ATRAS), antes={})
    si = campana(t, 2.02, .24) + .8*campana(t, 2.50, .22); a, c = p['parp']; ab_ = pulso(t, 3.1, 3.2, 3.7, 3.9)
    return mas(dict(p, parp=(a + (1 - a)*.8*si, c + (1 - c)*.8*si), boca=p.get('boca', 0) + 2.5*pulso(t, 1.8, 1.9, 2.7, 2.8)*(.5 + .5*math.sin(TAU*2.6*t)), respira=.5 + .4*seno(t, 2.3), pelo=dict(Barba=(-5*ab_, 0, 0), Barba1=(-12*ab_, 0, 0))), torso=(11*si, 0, 0), cad=(0, -.008*si, 0))

# ------------------------------------------------------------------------------ te ve
T_VIO = 2.60
def p_te_vio(t):
    """Te vio: abre un ojo, levanta la ceja, saca UNA mano y te llama: «ven»."""
    V1 = con(MAESTRO, parp=(-.05, .70), torso=(-7, 0, 2), cejas=((.022, -16), (-.020, 8))); p = sec(t, (0, MANOS_ATRAS), (.16, con(MANOS_ATRAS, parp=(.9, .9))), (.38, V1, 'd'), (.85, V1), (1.20, LLAMA, 'd'), (2.05, LLAMA), (2.35, GM), (2.60, GM), antes={}); ll = campana(t, 1.48, .15) + campana(t, 1.82, .15); br = dict(p['brazos'])
    if ll > 0 and isinstance(br['I'], dict): br['I'] = dict(br['I'], quiebra=(-44*ll, 0)); p = dict(p, brazos=br)
    return mas(p, torso=(-2*ll, 0, 0), I=(0, .015*ll, -.02*ll))
T_GU = 3.6
def p_guardia(t):
    """En guardia con una mano: el guante flota adelante, respira y de vez en cuando te llama."""
    r, s = seno(t, 3.6), seno(t, 1.8); ll = campana(t, 2.30, .15) + campana(t, 2.62, .15); b = parpadea(t, .9); a, c = GM['parp']; br = dict(GM['brazos']); br['I'] = dict(br['I'], quiebra=(-34*ll, 0))
    return mas(dict(GM, brazos=br, respira=.5 + .5*s, parp=(a + (1 - a)*b, c + (1 - c)*b), patas=dict(onda=5, fase=t/1.8)), cad=(.008*r, .004*s, .006*seno(t, 3.6, .25)), torso=(-1.2*s, 2*r, 1.2*r), I=(.020*seno(t, 3.6, .1), .016*seno(t, 3.6, .35), .012*s), D=(0, .004*s, 0))
def _lateral(base, T, amp, p_talon=(8, 14)):
    """Pasos cortos de costado, siempre de frente, encima de cualquier guardia."""
    def f(t):
        u = (t/T) % 1.0; a, b = K._paso(u, amp*2, .40, .040), K._paso((u - .46) % 1.0, amp*2, .40, .040); h = .5 - .5*math.cos(TAU*2*u + .6); q = base['pies']
        return dict(mas(base, cad=(0, -.012 + .014*h, 0), torso=(0, -2*seno(u), -3 + 2*seno(u)), I=(0, .010*seno(u, 1, .2), 0)), pies=dict(D=dict(q['D'], x=q['D']['x'] + a[0]*.5, y=a[1], talon=p_talon[0] + 8*a[2]), I=dict(q['I'], x=q['I']['x'] + b[0]*.5, y=b[1], talon=p_talon[1] + 8*b[2])), patas=dict(onda=7, fase=u))
    return f
def _retro(base, T, amp):
    def f(t):
        u = (t/T) % 1.0; a, b = K._paso((-u + .30) % 1.0, amp*2, .40, .045), K._paso((-u) % 1.0, amp*2, .40, .045); h = .5 - .5*math.cos(TAU*2*u + .6); q = base['pies']
        return dict(mas(base, cad=(0, -.012 + .014*h, 0), torso=(-2 + 1.5*seno(u), -2*seno(u), 1.5*seno(u)), I=(0, .010*seno(u, 1, .2), .010*seno(u))), pies=dict(D=dict(q['D'], z=q['D']['z'] + a[0]*.5, y=a[1], talon=10*a[2] + 8), I=dict(q['I'], z=q['I']['z'] + b[0]*.5, y=b[1], talon=10*b[2] + 8)), patas=dict(onda=7, fase=u))
    return f
T_LAT, A_LAT, T_RET, A_RET = .74, .20, .70, .20

# ------------------------------------------------------------------------------ pega con una mano
T_PAL = .85
def p_palmazo(t):
    """Un directo corto, sin despeinarse: la otra mano ni se entera."""
    return con(sec(t, (0, GM), (.13, P0), (.25, P1, 'g'), (.31, P1), (.58, mas(GM, I=(0, .01, -.02)), 'v'), (.85, GM)), fx=todo(rayas_(t, 'I', .17, .29, 1.1), golpea(t, .245, 'palmazo', 0, 1.0, (0, 0, 10)), polvito(t, .22, 'I', 0, .55)))
T_GAN = 1.20
def p_gancho_una(t): return con(sec(t, (0, GM), (.34, GP0), (.48, GP1, 'g'), (.51, GP1), (.62, GP2, 'd'), (.70, GP2), (.96, mas(GM, I=(-.02, 0, -.02)), 'v'), (1.20, GM)), fx=todo(luna(t, 'I', .40, .58), golpea(t, .475, 'gancho_una', 0, 1.15, (0, 0, -24)), polvito(t, .46, 'I', 0, .7, 4)))
T_UPU = 1.40
def p_upper_una(t): return con(sec(t, (0, GM), (.34, UP0), (.43, UP0), (.55, UP1, 'g'), (.67, UP2, 'd'), (.82, UP2), (1.10, GM, 'v'), (1.40, GM)), fx=todo(luna(t, 'I', .48, .71, 'alto', c=(0, .92, .18)), golpea(t, .56, 'upper_una', 0, 1.3, (0, 0, 8)), polvito(t, .52, 'D', 0, .75, 4)))
T_PUL, PUL_GOLPE = 2.40, 1.24
def p_pulgada(t):
    """El golpe de una pulgada: te apoya el guante en el pecho, cierra los ojos, y con un empujón de nada te manda lejos."""
    p = sec(t, (0, GM), (.46, PU0), (.70, PU0), (1.05, con(PU0, parp=(1, 1), respira=1.0)), (1.17, con(PU1, parp=(1, 1)), 's'), (1.25, PU2, 'g'), (1.34, mas(PU2, I=(0, 0, .015))), (1.66, mas(PU2, cad=(0, 0, -.015))), (2.08, GM, 'v'), (2.40, GM), antes=dict(cad=.02, torso=.015)); v = tiembla(t, .72, 1.20, .5, 13); k = campana(t, 1.30, .16)
    return con(mas(dict(p, guantes=dict(I=(1 - .10*k, 1 + .08*k)), viento=-7.0*pulso(t, 1.24, 1.30, 1.42, 1.7)), I=tuple(v), cad=tuple(v*.4)), fx=todo(golpea(t, 1.24, 'pulgada', 0, 1.7, (0, 0, 14)), polvito(t, 1.23, 'I', 0, 1.0, 4), polvito(t, 1.23, 'D', 4, .9, 4)))
T_ESQ = .85
def p_esquiva(t):
    """Se corre lo justo, con las manos atrás y cara de aburrido."""
    return sec(t, (0, GM), (.15, EV, 'd'), (.44, EV), (.70, GM), (.85, GM))
T_CON, CON_GOLPE = 1.35, .665
def p_contra(t): return con(sec(t, (0, GM), (.15, EV, 'd'), (.42, EV), (.55, P0), (.67, P1, 'g'), (.76, P1), (1.06, GM, 'v'), (1.35, GM)), fx=todo(rayas_(t, 'I', .59, .71, 1.2), golpea(t, .665, 'palmazo', 0, 1.3, (0, 0, -20)), polvito(t, .64, 'I', 0, .7, 4)))
T_PAR = 1.90
def p_para(t):
    """Le tiran de todo y él lo desvía con una mano... mientras bosteza."""
    hs = (.34, .72, 1.10); PA = lambda s: con(GM, torso=(-3, 8 + 8*s, 2*s), brazos=dict(D=D_ATRAS, I=golpe((-.200 + .150*s, .800, .520), do=(-.30 - .5*s, -.10, .90), codo=(.20 + .3*lim(-s), -1, 0), a=(.12*s, .95, .30)))); bo = pulso(t, .55, .85, 1.25, 1.50); k = sum(campana(t, h + .03, .07) for h in hs)
    p = sec(t, (0, GM), (.18, PA(-.9), 'd'), (.34, PA(.9), 'g'), (.56, PA(.9)), (.72, PA(-.9), 'g'), (.94, PA(-.9)), (1.10, PA(1.0), 'g'), (1.36, PA(.6)), (1.66, GM), (1.90, GM), antes={}); a, c = p['parp']
    return con(mas(dict(p, boca=17*bo, parp=(a + (1 - a)*.9*bo, c + (1 - c)*.9*bo), cejas=tuple((q[0] + .020*bo, q[1] - 10*bo) for q in p['cejas']), guantes=dict(I=(1 - .10*k, 1 + .08*k))), torso=(-4*bo - 2*k, 0, 0), cad=(0, -.008*k, -.012*k)), fx=(lambda e: {}) if K.PARA_JUEGO else todo(*[estrella(t, h, (.10*(-1)**(i + 1), 1.05, .72), i, .6, .26, (0, 0, 30*i)) for i, h in enumerate(hs)]))
def _entre(base, f, T, a=.12, b=.30):
    """Un golpe del alumno, entrando y saliendo de otra guardia."""
    def g(t):
        p = con(None, **f(t)); w = pulso(t, 0, a, T - b, T); return con(mezcla(con(None, **base), p, w), fx=p.get('fx'), ve=p.get('ve')) if w < .999 else p
    return g
def p_arpon_una(t): return una(K.p_arpon(t))
JU = golpe((-.420, .640, -.180), do=(-.80, -.20, .30), codo=(.7, .25, -1), a=(.28, .18, .94), fijo=1)          # la perla flota delante del guante, al costado
PJ = lambda k: g_(cadg=(4, -30, 2), torso=(8, -20, 6), cad=(-.025, -.105, -.045), pies=dict(D=pie(x=.045, z=-.150, giro_=24, talon=8), I=pie(x=-.030, z=.170, giro_=-8)), brazos=dict(D=D_ATRAS, I=dict(JU, p=(-.420 - .020*k, .640, -.150 - .060*k))), tallos=((8, 2), (8, 2)), boca=0, **cara_(.26, .4, 14, (-.012, 10)))
PE = g_(cadg=(4, 26, 0), torso=(12, 20, 0), cad=(0, -.085, .100), hombros=dict(I=(-.02, 0, .060)), pies=dict(D=pie(x=.030, z=-.080, giro_=26, talon=34), I=pie(x=-.020, z=.300, giro_=-4)), brazos=dict(D=D_ATRAS, I=golpe((-.040, .815, .880), do=(-1, .25, .10), codo=(.6, -1, -.5), a=(.04, .04, 1), fijo=1)), tallos=((12, 2), (12, 2)), boca=16, **cara_(.10, .35, 24, (-.012, 18)))
PERLA_M = V(-.330, .700, .230)          # dónde la junta: delante de la palma
def p_perla_una(t):
    """Perla de marea con una sola mano: la junta delante de la palma y la empuja como quien cierra una puerta."""
    c = float(ks(t, (0, 0), (.28, 0), (1.02, 1), (3, 1))); p = sec(t, (0, GM), (.28, PJ(0)), (1.00, PJ(1)), (1.08, mas(PJ(1), cad=(-.01, -.018, -.025), torso=(2, -5, 2))), (1.22, PE, 'g'), (1.32, mas(PE, cad=(0, 0, -.025), torso=(-3, 0, 0))), (1.58, mas(PE, cad=(0, 0, -.030), torso=(-3, 0, 0))), (1.98, GM, 'v'), (2.30, GM), antes={}); v = tiembla(t, .40, 1.06, .6, 15)
    def fx(e):
        if K.PARA_JUEGO or not .30 < t < 1.09: return {}
        q = e.pos['GuanteI'] + e.W['GuanteI'] @ V(0, .40, 0); r = (.10 + .90*c)*(1 + .05*math.sin(TAU*7*t)); return dict(FxPerla=dict(p=q, g=(200*t, 300*t, 0), s=r), FxRemolino=dict(p=q, g=(20*math.sin(3*t), -900*t, 12), s=r*(1.0 + .18*(1 - c))))
    return con(mas(dict(p, patas=dict(onda=14*c*(t < 1.2), fase=t*4, sube=12*c*(t < 1.2))), cad=tuple(v), I=tuple(v*1.4)), fx=fx)

# ------------------------------------------------------------------------------ se pone serio
T_SER, SER_PISA = 2.90, 1.32
def p_serio(t):
    """Se acabó el juego: cierra los ojos, saca la izquierda de atrás, cruza los brazos y pisa tan fuerte que tiembla el suelo."""
    BA = con(MANOS_ATRAS, torso=(9, 0, 0), brazos=dict(D=D_ATRAS, I=golpe((-.440, .580, .200), do=(-.9, .3, .1), codo=(.45, -1, -.3))), tallos=((14, 2), (14, 2)), **cara_(1.0, .4, 6, (-.020, 4))); SA = con(BA, torso=(8, -10, 0), brazos=dict(D=golpe((.500, .640, .120), do=(.9, .3, .1), codo=(.6, -1, -.4)), I=BA['brazos']['I']), parp=(.55, 1.0), ceno=(14, 14))
    CR = con(BA, cad=(0, -.070, 0), torso=(15, 0, 0), brazos=dict(D=golpe((-.030, .800, .480), do=(.2, .5, .8), codo=(1, -.5, 0), a=(-.72, .62, .10)), I=golpe((.030, .740, .520), do=(-.2, .5, .8), codo=(1, -.5, 0), a=(.72, .62, .10))), pies=dict(D=pie(x=.045, z=.030, giro_=10), I=pie(x=-.050, z=.060, y=.150, talon=8, giro_=-10)), parp=(1.0, 1.0), ceno=(16, 16))
    AB_ = con(BA, cad=(0, -.115, .0), torso=(-11, 0, 0), brazos=_simetrica(((.520, .560, .210), (.55, .80, .20), (1, .15, -.5), (.30, -.62, .72)))['brazos'], pies=dict(D=pie(x=.100, z=.040, giro_=16), I=pie(x=-.110, z=.060, giro_=-16)), abre=(1.10, 1.10), pup=.62, boca=21, tallos=((-6, 6), (-6, 6)), **cara_(-.12, .25, 27, (-.010, 24)))
    p = sec(t, (0, GM), (.34, BA), (.62, BA), (.86, SA), (1.12, CR), (1.32, AB_, 'a'), (1.46, mas(AB_, cad=(0, .022, 0), torso=(-2, 0, 0))), (2.18, mas(AB_, cad=(0, .012, 0), torso=(-1, 0, 0))), (2.55, GS), (2.90, GS), antes={}); g = pulso(t, 1.30, 1.36, 2.0, 2.3); v = V(math.sin(TAU*19*t), math.sin(TAU*22*t + 1), 0)*.0050*g
    return con(mas(dict(p, viento=-9.0*g, patas=dict(sube=18*g, abre=12*g, onda=10*g, fase=t*6), respira=.5 + .5*g), cad=tuple(v)), fx=todo(*[(lambda e, i=i: polvo(t, SER_PISA, (.16*(-1)**i, .02, .06), 4*i, 4, .62, 1.4, .7, .10)) for i in range(2)]) if t > 1.2 else {})
T_G2 = 2.4
def p_guardia2(t):
    """En serio: las dos manos arriba, las cejas juntas y todo el peso en los pies."""
    s, r = seno(t, 1.2), seno(t, 2.4); h = .5 - .5*math.cos(TAU*t/1.2); b = parpadea(t, 1.7); a, c = GS['parp']
    return mas(dict(GS, respira=.5 + .5*s, parp=(a + (1 - a)*b, c + (1 - c)*b), patas=dict(onda=7, fase=t/1.2)), cad=(.014*r, -.006 + .012*h, .008*s), torso=(1.0*s, -3*r, 3*r), D=(.004*s, .010*seno(t, 1.2, .15), .012*s), I=(0, .010*seno(t, 1.2, .3), .008*s), pies=dict(D=dict(talon=5*h), I=dict(talon=5*h)))
T_COR2 = .80
def p_corre2(t): return K.p_corre(t*K.T_COR/T_COR2)          # la carrera de costado del alumno, con el peso de un gigante

# ------------------------------------------------------------------------------ cuando le pegan
PEGADO_M = con(PEGADO, torso=(-15, 8, 7), brazos=dict(D=golpe((.420, .700, .300), do=(.80, .45, .10), codo=(.5, -1, 0)), I=golpe((-.420, .720, .200), do=(-.80, .10, .60), codo=(.5, -1, 0))))
T_GOL = .62
def p_golpe(t):
    """Le duele, pero no lo va a admitir."""
    PG = mas(con(GM, parp=(.95, .95), boca=7, tallos=((-20, 8), (-18, 10)), fija=.0), torso=(-9, 6, 4), cad=(-.006, -.018, -.030)); return con(sec(t, (0, mas(GM, torso=(-3, 1, 2))), (.05, PG, 'd'), (.13, PG), (.40, GM, 'r'), (.62, GM), antes={}), fx=lambda e: gotas(t, .02, (0, 1.22, .20), (-.5, 1.3, -.4), 0, 3))
T_FUE = 2.20
def p_golpe_fuerte(t):
    """Un golpe de los buenos: retrocede dos pasos, se arregla el bigote y asiente: «nada mal»."""
    AT = con(PEGADO_M, torso=(-19, 10, 10), cad=(-.02, -.050, -.130), brazos=dict(D=golpe((.540, .760, .200), do=(.2, .9, .3), codo=(1, -.5, 0)), I=golpe((-.560, .700, .120), do=(-.2, .9, .3), codo=(1, -.5, 0))), pies=dict(D=pie(x=.03, z=-.04, giro_=8, talon=-14), I=pie(x=-.06, z=-.270, talon=20, giro_=-20)))
    A2 = con(MANOS_ATRAS, cad=(.02, -.070, -.120), torso=(3, -4, -5), pies=dict(D=pie(x=.04, z=-.060, giro_=8), I=pie(x=-.06, z=-.240, giro_=-16)), brazos=dict(D=D_ATRAS, I=golpe((-.440, .600, .200), do=(-.9, .3, .1), codo=(.45, -1, -.3))), **cara_(.9, .4, 4, (-.018, 0))); B1 = con(MAESTRO, cad=(0, -.020, -.060), brazos=dict(D=D_ATRAS, I=golpe((-.280, .780, .430), do=(-.10, .30, 1), codo=(1, -.6, 0), a=(.86, .42, .02), en='torso'))); B2 = mas(B1, I=(-.070, -.095, .02))
    p = sec(t, (0, PEGADO_M), (.12, AT, 'd'), (.34, AT), (.62, A2), (.86, A2), (1.12, B1), (1.42, B2, 's'), (1.52, B2), (1.92, GM), (2.20, GM), antes={}); si = campana(t, 1.66, .16); return con(mas(dict(p), torso=(7*si, 0, 0)), fx=todo(gotas(t, .02, (0, 1.24, .20), (-.8, 1.7, -.8), 0, 6, 1.8, .9), polvito(t, .12, 'I', 0, .8, 4), polvito(t, .30, 'D', 4, .6, 4)))

# ------------------------------------------------------------------------------ ganar y perder, con clase
PALMAS = dict(D=golpe((.268, .780, .430), do=(0, .75, .65), codo=(1, -.55, 0), a=(-.95, .26, .16)), I=golpe((-.268, .780, .430), do=(0, .75, .65), codo=(1, -.55, 0), a=(.95, .26, .16)))          # los guantes juntos delante del pecho
SALUDO = con(MANOS_ATRAS, brazos=PALMAS, torso=(-2, 0, 0), pies=dict(D=pie(x=.010, z=.010, giro_=8), I=pie(x=-.010, z=.0, giro_=-8)), **cara_(.45, .45, -2, (-.012, -4)))
INCLINA = con(SALUDO, cadg=(12, 0, 0), torso=(22, 0, 0), cad=(0, -.030, -.055), tallos=((16, 0), (16, 0)), ve=(0, .35, 1.6), **cara_(1.0, .4, -4, (-.014, -4)))
T_VICT = 3.9
def p_victoria(t):
    """Gana sin alardear: junta los guantes, te hace una reverencia y vuelve a poner las manos atrás."""
    return sec(t, (0, GM), (.50, SALUDO), (.95, SALUDO), (1.55, INCLINA), (2.25, INCLINA), (2.80, SALUDO), (3.05, SALUDO), (3.55, MANOS_ATRAS), (3.9, MANOS_ATRAS), antes={})
T_BUR = 2.8
def p_burla(t):
    """Te fuiste: dice que no con la cabeza y mira para otro lado."""
    p = sec(t, (0, GM), (.45, MAESTRO), (1.9, con(MAESTRO, parp=(.8, .8))), (2.4, MANOS_ATRAS), (2.8, MANOS_ATRAS), antes={}); w = pulso(t, .55, .7, 1.6, 1.8); s = math.sin(TAU*1.7*(t - .55))*w; return mas(dict(p, boca=2.5*w*(.5 + .5*math.sin(TAU*3*t))), torso=(0, 9*s, 1.5*s))
T_MUERTE = 4.4
RODILLA = g_(cadg=(8, 0, 0), torso=(8, 0, 0), cad=(0, -.262, -.02), pies=dict(D=pie(x=.03, z=.200, giro_=4), I=pie(x=-.02, z=-.180, talon=66, giro_=-6)), brazos=dict(D=golpe((.300, .610, .330), do=(.6, .7, .2), codo=(1, -.2, -.2), a=(-.35, -.30, .88)), I=golpe((-.350, .560, .240), do=(-.3, .2, 1), codo=(1, .1, -.4), a=(.0, -1, .10))), tallos=((10, 6), (10, 6)), boca=6, ve=(0, .9, 2.4), **cara_(.70, .5, -8, (-.014, -10)))
def p_muerte(t):
    """Pierde con dignidad: trastabilla, apoya una rodilla, te mira, te reconoce con el guante y agacha la cabeza."""
    K0 = con(PEGADO_M, torso=(-20, 10, 9), cad=(-.02, -.040, -.080)); K1 = con(MANOS_ATRAS, cad=(.035, -.110, -.03), torso=(9, 4, -10), pies=dict(D=pie(x=.05, z=.080, giro_=-6), I=pie(x=-.06, z=-.130, giro_=6, talon=20)), brazos=dict(D=golpe((.470, .560, .260), do=(.8, .4, .2), codo=(.6, -1, -.4)), I=golpe((-.480, .560, .230), do=(-.8, .4, .2), codo=(.6, -1, -.4))), boca=9, tallos=((12, 14), (14, 8)), **cara_(.75, .4, -6, (-.012, -10)))
    MI = con(RODILLA, torso=(-2, 0, 0), tallos=((-10, 4), (-10, 4)), ve=(0, 1.35, 2.4), boca=0, **cara_(.40, .5, -6, (-.004, -8))); RE = con(MI, brazos=dict(D=RODILLA['brazos']['D'], I=golpe((-.260, .800, .430), do=(-.6, .1, .8), codo=(.5, -1, 0), a=(.30, .88, .20)))); FI = con(RODILLA, cadg=(14, 0, 0), torso=(27, 0, 0), brazos=dict(D=RODILLA['brazos']['D'], I=golpe((-.220, .700, .400), do=(-.3, .4, .9), codo=(.8, -.8, 0), a=(.80, .30, .20))), tallos=((26, 4), (26, 4)), ve=(0, .1, 1.0), **cara_(1.0, .3, -8, (-.014, -10)))
    p = sec(t, (0, K0), (.12, K0), (.46, K1), (.72, mas(K1, cad=(-.06, .03, .02), torso=(0, -6, 16))), (1.12, RODILLA, 'a'), (1.22, mas(RODILLA, cad=(0, .012, 0))), (1.32, RODILLA), (1.72, MI), (2.02, RE, 'd'), (2.62, RE), (3.10, FI), (4.4, FI), antes={}); r = .5 - .5*math.cos(TAU*(t - 1.3)/.8); w = pulso(t, 1.30, 1.45, 1.7, 2.0)
    return con(mas(dict(p, respira=.4 + .5*r*w), torso=(4*r*w, 0, 0)), fx=todo(gotas(t, .01, (0, 1.24, .2), (-.7, 1.6, -.6), 0, 5, 1.6, .9), lambda e: polvo(t, 1.12, (-.10, .02, -.10), 0, 8, .46, 1.05, .6, .08)))
T_SALE = 2.80
def p_sale(t):
    """Aparece subiendo de la arena como en un ascensor: derecho, con las manos atrás y los ojos cerrados."""
    y = float(ks(t, (0, -1.50), (1.90, 0, 's'), (2.8, 0))); p = con(MANOS_ATRAS, raiz=(0, y, 0), pies={l: dict(q, en='pelea') for l, q in PLANTA.items()}, **cara_(1.0, .4, -4, (-.016, -3))) if t < 1.95 else sec(t, (1.95, con(MANOS_ATRAS, **cara_(1.0, .4, -4, (-.016, -3)))), (2.25, con(MAESTRO), 'd'), (2.55, MAESTRO), (2.80, MANOS_ATRAS), antes={}); k = pulso(t, .05, .2, 1.8, 2.0); v = tiembla(t, .0, 1.9, .5, 15) if t < 1.9 else V(0, 0, 0)
    n = int(t/.30); return con(mas(p, cad=tuple(np.asarray(v)*k)), fx=todo(*[(lambda e, i=i: polvo(t, .30*i + .02, (0, .02, 0), 4*(i % 2), 4, .60, 1.0*(1 if i < 6 else .6), .58, .14, semi=i)) for i in (n - 1, n) if 0 <= i <= 6]))

# ------------------------------------------------------------------------------ la lista
def clips():
    """Se arma recién acá para que K.PARA_JUEGO ya esté puesto."""
    una_ = [('Guardia_una_loop', T_GU, p_guardia), ('Lateral_una_loop', T_LAT, _lateral(GM, T_LAT, A_LAT)), ('Retrocede_una_loop', T_RET, _retro(GM, T_RET, A_RET)), ('Palmazo', T_PAL, p_palmazo), ('Gancho_una', T_GAN, p_gancho_una), ('Uppercut_una', T_UPU, p_upper_una),
            ('Pulgada', T_PUL, p_pulgada), ('Esquiva_una', T_ESQ, p_esquiva), ('Contra_una', T_CON, p_contra), ('Para', T_PAR, p_para), ('Arpon_una', K.T_ARPON, _entre(GM, p_arpon_una, K.T_ARPON)), ('Perla_una', K.T_PERLA, p_perla_una)]
    dos = [('Se_pone_serio', T_SER, p_serio), ('Guardia_loop', T_G2, p_guardia2), ('Lateral_loop', T_LAT, _lateral(GS, T_LAT, A_LAT)), ('Retrocede_loop', T_RET, _retro(GS, T_RET, A_RET)), ('Correr_serio_loop', T_COR2, p_corre2)]
    dos += [(n, T, _entre(GS, f, T)) for n, T, f in (('Uno_dos', K.T_UNO, K.p_unodos), ('Gancho', K.T_GANCHO, K.p_gancho), ('Uppercut', K.T_UPPER, K.p_uppercut), ('Combo', K.T_COMBO, K.p_combo), ('Pendulo', K.T_ROLIDO, K.p_rolido), ('Cubre', K.T_CUBRE, K.p_cubre), ('Contragolpe', K.T_CONTRA, K.p_contra), ('Gancho_arpon', K.T_ARPON, K.p_arpon), ('Perla_de_marea', K.T_PERLA, K.p_perla), ('Uppercut_de_fuego', K.T_FUEGO, K.p_fuego))]
    return [('Idle_loop', T_IDLE, p_idle), ('Caminar_loop', T_CAM, p_camina), ('Correr_loop', T_COR, p_corre), ('Acaricia', T_ACA, p_acaricia), ('Lustra', T_LUS, p_lustra), ('Dormita', T_DOR, p_dormita), ('Ensena', T_ENS, p_ensena), ('Mira', T_MIRA, p_mira), ('Te_vio', T_VIO, p_te_vio)] + una_ + dos + [
            ('Golpe', T_GOL, p_golpe), ('Golpe_fuerte', T_FUE, p_golpe_fuerte), ('Aturdido_loop', K.T_ATUR, K.p_aturdido), ('Victoria', T_VICT, p_victoria), ('Burla', T_BUR, p_burla), ('Muerte', T_MUERTE, p_muerte), ('Sale', T_SALE, p_sale)]
def animar(m, solo=None, lista=None):
    prep(m); a = ActorM(m); r = CuelgaM(a)
    for n, T, f in lista or clips():
        if solo is None or n in solo: hornear(m, r, n, T, lambda t, f=f: con(None, **f(t)))

# ------------------------------------------------------------------------------ posturas quietas para las láminas
TODAS_M = dict(calma=MANOS_ATRAS, maestro=MAESTRO, piensa=PIENSA, guardia=GM, llama=LLAMA, serio=GS, rie=RIE, dormido=DORMIDO, palmazo=P1, gancho=GP1, upper=UP2, pulgada=PU2, esquiva=EV, perla=PE, saludo=SALUDO, inclina=INCLINA, rodilla=RODILLA)
def poner(m, cuales=None):
    a = ActorM(m); r = CuelgaM(a)
    for n, p in TODAS_M.items():
        if cuales and n not in cuales: continue
        r.reinicia(); o = None
        for _ in range(120): o = r.paso(con(None, **p), 0.0, 1/60)
        m.clip(n, .1, lambda t, o=o: o, 10)
