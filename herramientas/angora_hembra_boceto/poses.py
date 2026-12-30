"""Las posturas del boceto de la Angora. Cada una: dict(clase, p, y lo que lleve alrededor). Las medidas son las de sus animaciones (angora_clips.py)."""
import math, random
import numpy as np
import comun as CM
from prismas import *
G, F = CM.G, CM.F
import angora_clips as C
_E = {}
def esqueleto():
    if 'e' not in _E: m = CM.gata(); e = _E['e'] = C.esqueleto(m, G); C.E_.update(e=e, R=G, m=m); e.clase = 'todos'; C.clips(e, G); _E['K'] = {c: C.lee(c)[0] for c in G.CLASES}
    return _E['e']
def K(c): esqueleto(); return _E['K'][c or 'clerigo']
def resuelve(clase, p, tic=1.0):
    """La postura, resuelta: {hueso: giro y corrimiento}, y dónde quedó cada uno."""
    e = esqueleto(); e.clase = clase or 'clerigo'; e.tic, e.largo = tic, 6.0; e._mem = {} if hasattr(e, '_mem') else None; return e.resolver(p)
pie, mano = C.pie, C.mano

# ------------------------------------------------------------------------------ los pies de una bailarina
SUBE = .098                                                    # cuánto suben las caderas en punta
def punta(x=0.0, z=0.0, giro=0.0, t=74, y=.082): return pie(x, y, z, t, giro, 0, .92*t)                                # parada en la punta dura
def media(x=0.0, z=0.0, giro=0.0, t=46): return pie(x, .010, z, t, giro)                                              # en media punta, con los dedos en el suelo
def aire(x, y, z, giro=0.0, inc=0.0, dedos=-18): return pie(x, y, z, 0, giro, inc, dedos, 1)                           # en el aire, contado desde la cadera
ARABESCO = lambda s=1: aire(-.010*s, .560, -.560, 8*s, 158)
ACTITUD = lambda s=1: aire(.060*s, .470, -.400, 34*s, 150)
PASSE = lambda s=1: aire(-.120*s, .330, .080, 62*s, 74)
CARA = dict(parpadoD=.04, parpadoI=.04, cenoD=-18, cenoI=-18, cejaD=.05, cejaI=.05, sonrie=(.55, .55), orejaD=(0, 2, 4), orejaI=(2, 10, -4))

def alto(sg=1, x=.640, y=1.700, z=.150, d=(.30, .93, .18), a=(-.55, .25, .80), ci=.12):
    """El brazo levantado al costado, con la mano que cae apenas: la quinta posición, abierta."""
    q = mano((x, y, z), a, d, ci, 'T', polo=(1.0, -.25, -.45), pulgar=.05); return q if sg > 0 else C.espejo_(q)
def solo():
    """Sin nada puesto: un pie en punta adelante, una mano en la cintura y la otra ofrecida, como quien te saca a bailar."""
    Q = K(None); return dict(clase=None, p=Q.con(cadera=(-.030, .012, 0), giro=(0, 6, -2.5), torso=(-3, -5, 3), cabeza=(-3, 3, 7), pieI=pie(.020, 0, -.030, 0, -30), pieD=pie(.070, .012, .185, 50, 26), manoD=mano((.545, 1.045, .255), (.45, .62, .25), (.84, .02, .55), .10, 'T', polo=(1.0, -.35, -.5), pulgar=.05), manoI=mano((-.310, .925, .050), (.10, .70, .66), (.86, -.46, .20), .62, 'T', polo=(1.0, .05, -.8)), **CARA, cola=(6, 0, 0)))
def solo_e():
    Q = K(None); return dict(clase=None, p=Q.con(cadera=(.0, .040, 0), giro=(0, 0, 0), torso=(-2, 0, 0), cabeza=(-4, 26, 4), pieD=media(-.010, .030, 24, 40), pieI=media(.010, .030, -24, 40), manoD=mano((.560, 1.100, .080), (.10, .50, .85), (.93, .20, .10), .10, 'T', polo=(1.0, -.10, -.6), pulgar=.05), manoI=mano((-.560, 1.100, .080), (-.10, .50, .85), (-.93, .20, .10), .10, 'T', polo=(1.0, -.10, -.6), pulgar=.05), **CARA, cola=(-14, 20, 0)))
def cleriga():
    """Clériga: en punta sobre una pierna, la otra en actitud, un brazo en alto. El cayado hace de compañero de baile."""
    Q = K('clerigo'); return dict(clase='clerigo', p=Q.con(cadera=(-.030, SUBE - .004, .020), giro=(4, 6, 3), torso=(-7, -6, -4), cabeza=(-4, 3, 8), pieI=punta(.030, .030, -22), pieD=ACTITUD(), manoD=alto(), **Q.plantado(.05, -.02), **CARA, colaF=(0, .45, 0, 0)))
def cleriga_e():
    Q = K('clerigo'); return dict(clase='clerigo', p=Q.con(cadera=(.0, SUBE - .004, 0), giro=(0, 0, 0), torso=(-4, 0, 0), cabeza=(-4, 24, 4), pieD=punta(-.040, .020, 20), pieI=punta(.040, .020, -20), manoD=alto(x=.600, y=1.640), **Q.plantado(.05, -.02), **CARA, cola=(-16, 20, 0)))
def maga():
    """Maga: un gran arabesco con las dos alas abiertas."""
    Q = K('mago'); ar = Q.arma((-.690, 1.480, .200), (-.36, 1, .06), (.9, 0, .4), d=(-.55, .10, .83), polo=(.35, -1.0, -.45)); return dict(clase='mago', p=Q.con(cadera=(-.020, SUBE - .004, .050), giro=(13, 0, 0), torso=(-14, 0, 0), cabeza=(-6, -4, -6), pieI=punta(.050, .040, -18), pieD=ARABESCO(), manoD=mano((.700, 1.470, .180), (.10, .96, .25), (.95, .10, .28), .06, 'T', polo=(.35, -1.0, -.45), pulgar=.05), **ar, **CARA, colaF=(0, .45, 0, 0)))
def maga_e():
    Q = K('mago'); ar = Q.arma((-.690, 1.480, .160), (-.36, 1, .06), (.9, 0, .4), d=(-.55, .10, .83), polo=(.35, -1.0, -.45)); return dict(clase='mago', p=Q.con(cadera=(.0, SUBE - .004, 0), giro=(0, 0, 0), torso=(-4, 0, 0), cabeza=(-4, -24, -4), pieD=punta(-.040, .020, 20), pieI=punta(.040, .020, -20), manoD=mano((.700, 1.470, .140), (.10, .96, .25), (.95, .10, .28), .06, 'T', polo=(.35, -1.0, -.45), pulgar=.05), **ar, **CARA, cola=(-16, 20, 0)))
def maga_p():
    """La del póster: el bastón derecho y cerca del cuerpo."""
    Q = K('mago'); ar = Q.arma((-.500, 1.300, .400), (-.05, 1, .02), (.9, 0, .4), d=(-.35, .10, .93), polo=(1.0, -.70, -.40)); return dict(clase='mago', p=Q.con(cadera=(-.020, SUBE - .004, .050), giro=(6, -4, 0), torso=(-9, -4, 0), cabeza=(-6, 2, 6), pieI=punta(.050, .040, -18), pieD=ARABESCO(), manoD=mano((.700, 1.500, .200), (.10, .96, .25), (.90, .35, .28), .06, 'T', polo=(.35, -1.0, -.45), pulgar=.05), **ar, **CARA, colaF=(0, .45, 0, 0)))
def arquera():
    """Arquera: el arco a medio tensar, en punta, con la otra pierna atrás."""
    Q = K('arquero'); t = Q.tiro((-.600, 1.420, .420), fr=(-.80, .16, .58), alto=(-.16, 1, .06), t=.42, toma=True, polo=(.95, .05, -.35), poloD=(1.0, .35, -.6)); return dict(clase='arquero', p=Q.con(cadera=(-.010, SUBE - .004, .040), giro=(9, 20, 0), torso=(-8, 14, 0), cabeza=(-3, -36, 3), pieI=punta(.050, .060, -34), pieD=ARABESCO(), **t, **{**CARA, 'cenoD': -10, 'cenoI': -10}, cola=(4, 0, 0)))
def arquera_e():
    Q = K('arquero'); return dict(clase='arquero', p=Q.con(cadera=(.0, SUBE - .004, 0), giro=(0, 0, 0), torso=(-4, 0, 0), cabeza=(-4, 24, 4), pieD=punta(-.040, .020, 20), pieI=punta(.040, .020, -20), manoD=alto(x=.600, y=1.640), **Q.plantado(-.02, .02), **CARA, cola=(-16, 20, 0)))
# ------------------------------------------------------------------------------ cuando pelea
def gestos_():
    esqueleto(); import angora_gestos as GE; return GE
def renace():
    """Renacer: los dos brazos en alto y los ojos cerrados. La llave de la espalda se le enciende y se abre como dos alas de mariposa."""
    Q = K('clerigo'); return dict(clase='clerigo', p=Q.con(cadera=(0, SUBE - .004, .010), giro=(2, 0, 0), torso=(-8, 0, 0), cabeza=(-9, 0, 5), pieI=punta(.030, .030, -18), pieD=PASSE(), manoD=alto(x=.560, y=1.800, d=(-.10, .98, .15)), manoI=alto(-1, x=.560, y=1.800, d=(-.10, .98, .15)), espL=(1, -1.02, 1.02, .22, .04, 1, 0, 0, 0, 1), **{**CARA, 'sereno': 1.0, 'sonrie': (.6, .6), 'rubor': .6}, colaF=(0, .45, 0, 0)))
def cisnes():
    """Fuego, hielo y rayo: de un ala le nace un pájaro de fuego y de la otra un cisne de hielo, y bailan los dos con ella."""
    Q = K('mago'); ar = Q.arma((-.660, 1.560, .260), (-.20, 1, .10), (.9, 0, .4), d=(-.55, .10, .83), polo=(.35, -1.0, -.45)); return dict(clase='mago', p=Q.con(cadera=(0, SUBE - .004, .020), giro=(4, 0, 0), torso=(-10, 0, 0), cabeza=(-7, 0, -4), pieI=punta(.040, .030, -20), pieD=PASSE(), manoD=mano((.660, 1.560, .220), (.10, .96, .25), (.86, .50, .20), .06, 'T', polo=(.35, -1.0, -.45), pulgar=.05), **ar, **{**CARA, 'cenoD': -4, 'cenoI': -4, 'sonrie': (.9, .4), 'parpadoD': .10, 'parpadoI': .10}, colaF=(0, .45, 0, 0)))
def zampona():
    """Flecha múltiple: el carcaj toca un acorde y sale una flecha por cada caña."""
    Q = K('arquero'); t = Q.tiro((-.620, 1.450, .400), fr=(-.90, .10, .42), alto=(-.10, 1, .06), t=.50, toma=True, polo=(.95, .05, -.35), poloD=(1.0, .35, -.6)); return dict(clase='arquero', p=Q.con(cadera=(-.010, SUBE - .004, .040), giro=(8, 26, 0), torso=(-7, 18, 0), cabeza=(-3, -46, 2), pieI=punta(.050, .060, -40), pieD=ACTITUD(), **t, **{**CARA, 'cenoD': 2, 'cenoI': 2, 'parpadoI': .10}, cola=(4, 0, 0)))
def secreto():
    """Sentada, tarareándole a la muñequita para que baile en la palma de su mano."""
    GE = gestos_(); return dict(clase=None, p=GE.SEN(cabeza=(8, -17, 8), torso=(4, -9, 0), manoI=mano((-.430, 1.030, .420), (-.60, .10, .80), (.35, .05, .90), .16, 'T', polo=(1.0, -.5, -.3), pulgar=.05), manoD=mano((.130, .950, .430), (-.50, .30, .80), (-.75, .45, .45), .30, 'T', polo=(1.0, -.6, -.3), pulgar=.1), **{**CARA, 'sonrie': (.75, .75), 'rubor': .8, 'parpadoD': .20, 'parpadoI': .20, 'mirada': (-10, -12), 'colaF': (0, 0, 0, 0)}, cola=(0, 0, 0)))
def gatita():
    """De chiquita: la primera vez que la vio bailar."""
    GE = gestos_(); d = dict(clase=None, p=GE.SEN(cabeza=(-4, -6, 6), torso=(4, 0, 0), pupila=.95, **{**CARA, 'bocao': .0, 'sonrie': (.75, .75), 'rubor': .7, 'parpadoD': -.10, 'parpadoI': -.10, 'cejaD': .5, 'cejaI': .5, 'orejaD': (4, -4, 0), 'orejaI': (4, 6, 0)}, colaF=(0, .45, 0, 0)))
    def chica(o, W, pos): o['Cabeza'] = {**o['Cabeza'], 's': 1.24}; o['Mono'] = {**o.get('Mono', {}), 's': .66}; o['Cola0'] = {**o['Cola0'], 's': .74}
    d['despues'] = chica; return d
# ------------------------------------------------------------------------------ la cara
def _cara(**k): Q = K(None); return dict(clase=None, p=Q.con(cadera=(0, 0, 0), giro=(0, 0, 0), torso=(-2, 0, 0), **{**CARA, 'cabeza': (-3, 0, 5), **k}, manoD=mano((.360, .860, .140), (.05, .3, .95), (.12, -.95, .2), .3, 'T', polo=(1.0, -.4, -.6)), manoI=mano((-.360, .860, .140), (-.05, .3, .95), (-.12, -.95, .2), .3, 'T', polo=(1.0, -.4, -.6)), cola=(4, 0, 0)))
def c_serena(): return _cara(sereno=1.0, sonrie=(.6, .6), rubor=.6, cabeza=(-6, 0, 9))
def c_contenta(): return _cara(boca=24, sonrie=(1, 1), feliz=1.0, rubor=.8, cabeza=(-9, 0, -7), orejaD=(0, -4, 6), orejaI=(0, 4, 6))
def c_escucha(): return _cara(cabeza=(-2, -14, 19), mirada=(16, 9), pupila=.75, cejaD=.7, cejaI=.35, bocao=.0, sonrie=(.35, .15), orejaD=(6, -12, 14), orejaI=(2, 26, -20))
def c_suena(): return _cara(cabeza=(-7, 0, 2), pupila=1.0, sonrie=(1, 1), cejaD=1.0, cejaI=1.0, parpadoD=-.16, parpadoI=-.16, rubor=.7, orejaD=(8, -8, 12), orejaI=(8, -2, 10))
def c_enojo(): return _cara(cabeza=(5, 0, -4), cenoD=22, cenoI=22, parpadoD=.30, parpadoI=.30, sonrie=(-.5, -.8), cejaD=-.4, cejaI=-.4, orejaD=(-10, 34, -14), orejaI=(-10, 34, -14))
POSES = {n: f for n, f in list(globals().items()) if callable(f) and n in 'solo solo_e cleriga cleriga_e maga maga_p maga_e arquera arquera_e renace cisnes zampona secreto gatita c_serena c_contenta c_escucha c_suena c_enojo'.split()}
_AC, _PS = {}, {}
def modelo(n):
    """Los triángulos de esa postura, listos para la foto."""
    if n in _PS: return _PS[n]
    d = POSES[n](); o, W, pos = resuelve(d['clase'], d['p'])
    if 'despues' in d: d['despues'](o, W, pos)
    k = (d['clase'], d.get('ropa', 'superior'), tuple(d.get('sin', ()))); _AC.setdefault(k, None); _AC[k] = _AC[k] or CM.Actor(*k); _PS[n] = _AC[k].pose(o, d.get('esconde', ())); _PS[n + '.pos'] = (W, pos); return _PS[n]
def extra(n):
    """Lo que esa postura trae alrededor: notas, chispas, luces."""
    modelo(n); return EXTRA[n](*_PS[n + '.pos']) if n in EXTRA else []

# ------------------------------------------------------------------------------ lo que sale de ella: luz, notas, plumas de fuego y de hielo
import caja as KJ
from capilla import pol_pluma
from shapely.geometry import Polygon
from shapely import affinity
def ele(x, y, a, b, g=0, n=44): return affinity.rotate(Polygon([(x + a*math.cos(t), y + b*math.sin(t)) for t in np.linspace(0, 2*math.pi, n + 1)[:-1]]), g, origin=(x, y))
def fx_llave(z=-.62, x0=0.0, y0=1.42, k=1.0):
    """La llave de cuerda hecha de luz, enorme, detrás de ella: las dos orejas son dos alas."""
    p = KJ.Papel(); q = lambda *c: [rgb(h) for h in c]; O1, O2, O3, O4 = q('#fff6cc', '#ffd968', '#ffab36', '#ff7fae'); cx = lambda x, y: (x0 + x*k, y0 + y*k); d_ = lambda x, y: math.hypot((x - x0)/k, (y - y0)/k)
    for sg in (1, -1):
        c = cx(sg*.98, .52); G_ = sg*26; A_ = ele(*c, 1.04*k, .68*k, G_); B_ = ele(*c, .80*k, .46*k, G_); p.forma(A_.difference(B_), z, lambda x, y: mz(O1, O3, min(1, d_(x, y)/2.1)), 1.02); p.forma(ele(*c, 1.09*k, .73*k, G_).difference(A_), z - .02, O4, .72); p.forma(B_.difference(ele(*c, .755*k, .418*k, G_)), z + .02, O4, .85)
        c2 = cx(sg*.74, -.44); G2_ = -sg*34; A_ = ele(*c2, .70*k, .44*k, G2_); B_ = ele(*c2, .52*k, .28*k, G2_); p.forma(A_.difference(B_), z - .05, lambda x, y: mz(O1, O3, min(1, d_(x, y)/1.6)), .92); p.forma(ele(*c2, .745*k, .485*k, G2_).difference(A_), z - .07, O4, .62)
        for i in range(17): t = 2*math.pi*i/17; g = math.radians(G_); u, v = 1.04*k*math.cos(t), .68*k*math.sin(t); p.forma(ele(c[0] + u*math.cos(g) - v*math.sin(g), c[1] + u*math.sin(g) + v*math.cos(g), .055*k, .055*k, n=9), z + .05, V(1, 1, 1), 1.5)          # perlas de luz por todo el borde
        for i in range(9):                                                                                             # por dentro de cada ala, plumas finas de luz que salen del nudo
            a = sg*(24 + 11.5*i); L = (1.52 - .055*abs(i - 3)**1.35)*k; p.forma(pol_pluma(*cx(sg*.10, .08), a, L, .060*k), z - .03 + .001*i, lambda x, y: mz(rgb('#ffe9f2'), rgb('#ff9cc4'), min(1, d_(x, y)/1.7)), .60)
    p.forma(ele(x0, y0, .24*k, .24*k), z + .08, O1, 1.1); return p.triangulos()
def fx_ala(lado, z=-.55, x0=.30, y0=1.40, k=1.0, hielo=False, semilla=4):
    """Un ala enorme: de llamas o de escarcha. lado: 1 = a su izquierda (la derecha de quien mira)."""
    p = KJ.Papel(); az = random.Random(semilla); q = lambda *c: [rgb(h) for h in c]; P0, P1, P2, P3 = q('#ffffff', '#c4f0ff', '#5cb8f4', '#2a6ad0') if hielo else q('#fffbd0', '#ffd24a', '#ff7a24', '#d62a18'); o = np.array([lado*x0, y0])
    hu = lambda u: o + np.array([lado*(1.18*u), .86*math.sin(u*1.9)*.92])*k
    for capa, (n, a0, a1, L0, L1, w, dz, e) in enumerate(((13, 172, 26, 1.02, 1.92, .150, 0, .74), (12, 166, 24, .78, 1.42, .125, .05, .92), (10, 158, 20, .52, .92, .105, .10, 1.08))):
        for i in range(n):
            u = i/(n - 1); b = hu(u*.96); a = a0 + (a1 - a0)*u**.92 + az.uniform(-2, 2); L = (L0 + (L1 - L0)*math.sin(u*math.pi*.72))*k*az.uniform(.94, 1.06); A_, B_ = ((P2, P3), (P1, P2), (P0, P1))[capa]; r = math.radians(a); d = np.array([lado*math.sin(r), math.cos(r)]); s_ = np.array([d[1], -d[0]])*lado; f = lambda x, y, b=b, L=L, A_=A_, B_=B_: mz(A_, B_, min(1, math.hypot(x - b[0], y - b[1])/L))
            if hielo: Q_ = Polygon([tuple(b + d*L*v + s_*w*k*h) for v, h in ((0, -.35), (.30, -.72), (.72, -.80), (1.0, 0), (.80, .66), (.34, .62), (0, .35))])          # cristales largos, con filo
            else: on = lambda v: .17*math.sin(v*7.5 + i)*v; Q_ = Polygon([tuple(b + d*L*v + s_*w*k*(h + on(v)*2.2)) for v, h in ((0, -.35), (.18, -.78), (.42, -.92), (.66, -.62), (.84, -.30), (1.06, 0), (.80, .34), (.60, .74), (.36, .95), (.16, .70), (0, .35))])
            p.forma(Q_.buffer(0), z + dz + .002*i, f, e)
    for i in range(26):                                                                                                # lo que se desprende
        u = az.random(); b = hu(u) + np.array([lado*az.uniform(-.2, 1.1), az.uniform(-.5, 1.5)])*k; t = az.uniform(.05, .13)*k; p.forma(KJ.copo_(*b, t, az.uniform(0, 60)) if hielo and i % 2 else KJ.estrella_(*b, t*.8, 4, .42) if hielo else affinity.rotate(KJ.llama_(b[0], b[1], t*2.2, t*1.1, 1 if i % 2 else -1), az.uniform(-30, 30)), z + .16, mz(P0, P1, az.random()), 1.15)
    return p.triangulos()
def fx_rayo(P, w=.030, z=.0, semilla=3, col=('#ffffff', '#c8a8ff')):
    """Un rayo por esos puntos: quiebres de verdad, tronco blanco y borde violeta."""
    az = random.Random(semilla); p = KJ.Papel(); Q_ = [np.array(P[0], float)]
    for a, b in zip(P[:-1], P[1:]):
        a, b = np.array(a, float), np.array(b, float); n = 5; s_ = np.array([-(b - a)[1], (b - a)[0]])/max(1e-6, np.linalg.norm(b - a))
        for i in range(1, n + 1): Q_.append(a + (b - a)*i/n + (s_*az.uniform(-.085, .085) if i < n else 0))
    for a, b in zip(Q_[:-1], Q_[1:]):
        d = (b - a)/max(1e-6, np.linalg.norm(b - a)); s_ = np.array([-d[1], d[0]])
        for k_, c, e, dz in ((2.1, col[1], .85, 0), (1.0, col[0], 1.8, .01)): p.forma(Polygon([tuple(a - d*w*.4 + s_*w*k_), tuple(b + d*w*.4 + s_*w*k_), tuple(b + d*w*.4 - s_*w*k_), tuple(a - d*w*.4 - s_*w*k_)]).buffer(0), z + dz, rgb(c), e)
    return p.triangulos()
def fx_flechas(o, fr, n=5, L=.62, abre=11.0, lejos=.35):
    """Las flechas de la zampoña, en abanico, cada una arrastrando su pedazo de pentagrama."""
    m = Modelo('Fx', 5); [m.material(n_, tuple(rgb(c)*.25), emis=tuple(rgb(c)), fuerza=f) for n_, c, f in (('Fl', '#fff2c8', 1.25), ('Pu', '#ffd24a', 1.7), ('Ro', '#ff9cc4', 1.15), ('Ve', '#b8ff8a', 1.05), ('Li', '#ffe6a0', .95))]; m.pieza('F', (0, 0, 0)); fr = uni(V(*fr)); la = uni(cruz(Y_, fr)); up = cruz(fr, la)
    for i in range(n):
        a = math.radians((i - (n - 1)/2)*abre); d = uni(fr*math.cos(a) + up*math.sin(a)); s_ = uni(cruz(d, la)); q = V(*o) + d*(lejos + .20*(1 - abs(i - (n - 1)/2)/n)) + la*.02*i; m.tubo([q, q + d*L], [.011, .010], V(1, 1, 1), 'Fl', n=6); m.gema(q + d*(L + .05), d, .036, .085, V(1, 1, 1), 'Pu', n=6)
        for k in range(3): t = 2*math.pi*k/3; e = s_*math.cos(t) + la*math.sin(t); m.mechon(q + d*.02, uni(-d + e*.55), .13, .030, .012, V(1, 1, 1), V(1, 1, 1), arriba=e, mat='Ro' if i % 2 else 'Ve', quilla=.4)
        for j in range(5):                                                                                             # las cinco líneas, que ondulan hacia atrás
            P = [q - d*u*.62 + s_*((j - 2)*.026*(1 + .4*u) + .050*math.sin(u*6 + i)*u) for u in np.linspace(0, 1, 12)]; m.tubo(P, list(np.linspace(.0052, .0012, 12)), V(1, 1, 1), 'Li', n=4)
    return F.de_modelo(m)
Y_ = V(0, 1, 0)
NOTA = ('#ffe28a', '#ff9cc4', '#a8d8ff', '#c8f59a')
def munequita(b, k=3.0, d=(.25, 0, 1), base=True):
    """La muñequita de la caja, parada en b, con su resorte."""
    m = Modelo('Muneca', 5); G.materiales_vivos(m); import angora_hembra_ropa as RO; m.pieza('M', (0, 0, 0)); f = uni(V(*d)); b = np.asarray(b, float)
    if base: m.loft([ovalo(b + Y_*y, X_, Z_, r, r, n=14, p=2) for y, r in ((0, .040*k/3), (.018*k/3, .046*k/3), (.030*k/3, .038*k/3))], lambda u, j, c, n: mz(RO.G2, RO.G0, .5 + .5*n[1]), 'Metal'); m.tubo([b + Y_*(.03 + .05*t)*k/3 + (f*math.cos(t*25) + cruz(Y_, f)*math.sin(t*25))*.016*k/3 for t in np.linspace(0, 1, 40)], [.0036*k/3]*40, RO.G0, 'Metal', n=4); b = b + Y_*.080*k/3
    RO.figurita(m, b, Y_, f, uni(cruz(Y_, f)), k); m.hornear_luz(dirs=30, dist=.3); return F.de_modelo(m)
X_, Z_ = V(1, 0, 0), V(0, 0, 1)
def e_secreto(W, pos): b = pos['ManoI'] + W['ManoI'] @ (esqueleto().agarre['I'] + esqueleto().ma['I']['n']*.035); return [munequita(b, 2.5, (.35, 0, 1)), KJ.notas([(b[0] - .10, b[1] + .80, b[2], .26, 10, NOTA[1]), (b[0] - .34, b[1] + 1.06, b[2] - .1, .30, -8, NOTA[0], 2), (b[0] - .12, b[1] + 1.42, b[2] - .15, .24, 14, NOTA[2])]), brillos(20, y=(.3, 2.4))]
def brillos(n, x=(-1.5, 1.5), y=(.3, 3.0), z=(-1.6, .9), **k): return KJ.chispas(n, (x, y, z), **k)
def e_cleriga(W, pos): return [KJ.notas([(.80, 2.32, .25, .40, 12, NOTA[0]), (1.10, 1.98, .15, .30, -14, NOTA[1], 2), (.52, 2.74, .05, .30, -8, NOTA[2])]), brillos(26)]
def e_maga(W, pos):
    f = lambda l, c, r, s_: KJ.chispas(16, ((min(0, l*1.3), max(0, l*1.3)), (1.0, 2.3), (.1, .7)), c, r, s_); return [f(1, ('#ffd24a', '#ff8a2c'), (.016, .034), 3), f(-1, ('#ffffff', '#a8e4ff'), (.016, .034), 5)]
def e_arquera(W, pos): h = pos['Ruisenor'] if 'Ruisenor' in pos else pos['Cabeza'] + V(0, .7, 0); return [KJ.notas([(h[0] + .26, h[1] + .16, h[2] + .1, .22, -10, NOTA[3]), (h[0] + .46, h[1] + .34, h[2], .26, 10, NOTA[0], 2)]), brillos(22, col=('#e8ff9a', '#fff0b8'))]
def e_renace(W, pos): return [fx_llave(), KJ.notas([(math.sin(a)*1.62, 1.62 + math.cos(a)*1.30, -.35, .30, -math.degrees(a)*.25, NOTA[i % 4], *((2,) if i % 3 == 0 else ())) for i, a in enumerate(np.linspace(-2.2, 2.2, 9)) if abs(a) > .4]), brillos(60, y=(.2, 3.4), col=('#fff0b8', '#ffc0d8', '#ffffff'))]
def e_cisnes(W, pos): return [fx_ala(1), fx_ala(-1, hielo=True), fx_rayo([(-.62, 2.52), (-.18, 2.86), (.18, 2.80), (.62, 2.52)], z=.10), fx_rayo([(-.95, 2.05), (-.40, 2.66), (0, 2.90)], .018, .05, 8), fx_rayo([(.95, 2.05), (.42, 2.68), (.05, 2.92)], .018, .05, 9)]
def e_zampona(W, pos): return [fx_flechas(pos['Mandoble'] + V(-.10, .02, .05), (-.95, .12, .28), 5, .80, 15.0, .95), KJ.notas([(.62, 2.02, -.10, .30, -12, NOTA[1]), (.86, 2.36, -.15, .34, 8, NOTA[0], 2), (.44, 2.52, -.2, .26, 14, NOTA[3])]), brillos(30, col=('#e8ff9a', '#ffc0d8', '#fff0b8'))]
EXTRA = dict(cleriga=e_cleriga, maga=e_maga, arquera=e_arquera, renace=e_renace, cisnes=e_cisnes, maga_p=e_maga, zampona=e_zampona, secreto=e_secreto)
PUNTOS = dict(renace=[(V(0, 1.7, .9), 'ffd98a', 1.0, 2.2, True), (V(0, 1.6, -.4), 'ffb0d0', 1.0, 2.2, False)], cisnes=[(V(1.0, 1.7, .8), 'ff9a3a', 2.4, 2.2, True), (V(-1.0, 1.7, .8), '6ab8ff', 2.2, 2.2, True), (V(0, 2.8, .7), 'd8b8ff', 1.4, 1.4, True)], zampona=[(V(-1.0, 1.6, .9), 'ffe08a', 1.2, 1.5, True)])
if __name__ == '__main__':
    import sys, cv2, vista_rapida as VR, choques as KK
    op = {a[2:].split('=')[0]: a.split('=')[1] for a in sys.argv[1:] if a.startswith('--')}; N = [a for a in sys.argv[2:] if not a.startswith('--')]; I = []
    for n in N:
        n, *z = n.split(':'); d = POSES[n](); o, W, pos = resuelve(d['clase'], d['p']); m = CM.gata(); ch = KK.Choques(m, 'superior'); ch.vis = list(m.orden); va = CM.reposo_ropa(d['clase']); ch.caras = {k: [f for f in q['caras'] if G.ranura_de(f[3]) in va] for k, q in m.piezas.items()}; D = VR.triangulos(ch); print(n, 'pies', pos['PieI'].round(3), pos['PieD'].round(3), 'manos', pos['ManoI'].round(2), pos['ManoD'].round(2))
        for az in [float(q) for q in z] or [0.0]: I.append(VR.pinta(ch, D, *ch.mundo(o), tam=int(op.get('tam', 700)), az=az, el=float(op.get('el', 6)), centro=float(op.get('centro', 1.25)), alto=float(op.get('alto', 2.9)), fondo=(.42, .36, .40)))
    co = int(op.get('col', 4))
    while len(I) % co and len(I) > co: I.append(np.zeros_like(I[0]))
    cv2.imwrite(sys.argv[1], np.vstack([np.hstack(I[i:i + co]) for i in range(0, len(I), co)]), [1, 90])
