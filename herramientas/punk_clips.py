"""Clips de la Hiena Punk: esperas, paseos y emociones. Los ataques están en punk_ataques.py y punk_ataques2.py.

Quién es: una rebelde con buenos modales. Se roba las señales de la ciudad y promete devolverlas el lunes; firma los muros con su risa y abajo, chiquito,
pide perdón; frena para que crucen los escarabajos y recicla sus latas. Se ríe cuando está nerviosa y también cuando está triste. Pelusa, el buitre bebé
que vive en su hombro, es calvo y quiere tener cresta: por eso anda con un tenedor.
"""
import math
import numpy as np
from marcial import *
import punk_cuerpo as L, punk as Pu
from punk_cuerpo import tabla, SUELTA_D, LATA_I, LATA0, HOMBRO, ESPALDA, ALTO_T, NADA, NADAP
from punk_fx import *
from punk_ataques import hi, une_k, VUELVE, agita_, apunta, ALETEA, SE_TAPA, SE_RIE, NADA_P, risa_, manda, gira_candado, TI, BOCARRIBA, AIRE, monta, pelu, B, COMPAS, huella
from punk_ataques2 import PE_VUELA, BOCA

CLIPS, MARCAS = {}, {}
def clip(nombre, T, marcas=(), base=None):
    """T y marcas en tiempos de la música (un tercio de segundo)."""
    def dec(f): CLIPS[nombre] = (round(T*B, 4), f, base); MARCAS[nombre] = tuple(round(q*B, 4) for q in marcas); return f
    return dec
ld = ref
CADERA_I = mano((-.235, .765, .060), 'raiz', (.6, -.4, .5), (.7, 0, -.2), 'agarra', codo=(-1, .1, -.5))
LADO_D = mano((.330, .680, .060), 'raiz', (.10, -1, .22), (-1, 0, .1), 'puno', codo=(.9, -.2, -.6))
PARADA = dict(cad=(0, -.020, 0), cadg=(6, 0, 0), cin=(6, 0, 0), pec=(8, 0, 0), tw=0, cab=(0, 0, 0), pD=pie(.155, .020, 14), pI=pie(-.155, -.010, -14), mD=LADO_D, mI=CADERA_I)
def libre_(l, x=.330, y=.620, z=.060, pose='suave'): return ld(l, mano((x, y, z), 'raiz', (.10, -1, .22), (-1, 0, .1), pose if l == 'D' else 'agarra', codo=(.9, -.2, -.6)))
def alto_(l, x=.360, y=1.480, z=.060, pose='puno'): return ld(l, mano((x, y, z), 'raiz', (.1, 1, 0), (0, 0, 1), pose if l == 'D' else 'agarra', codo=(1, .1, -.2), arco=(.16, 0, .14) if l == 'D' else (-.16, 0, .14)))
def cerca(l, x=.120, y=1.180, z=.400, d=(-.6, .8, .1), n=(-.2, 0, -1), pose='suave', codo=(1, -.6, .1)): return ld(l, mano((x, y, z), 'raiz', d, n, pose if l == 'D' else 'agarra', codo=codo))
def sentada(x=0, z=0, y=-.470, **e): return dict(dict(raiz=(x, y, z), gir=(0, 0, 0), cad=(0, 0, 0), cadg=(-4, 0, 0), cin=(8, 0, 0), pec=(12, 0, 0), tw=0, cab=(2, 0, 0), pD=pata((x + .200, .078, z + .470), (.25, .9, .42), (.0, -.42, .9), en='piso', rod=(.3, 1, .3)), pI=pata((x - .200, .078, z + .470), (-.25, .9, .42), (.0, -.42, .9), en='piso', rod=(-.3, 1, .3))), **e)
APOYA = lambda l, x=.300, z=-.200, px=0, pz=0: ld(l, mano((x, .035, z), 'piso', (.3, -.1, -1), (0, -1, 0), 'plana' if l == 'D' else 'agarra', codo=(1, .1, -.4)))
def ojos(t, *K):
    v = K[0][1]
    for a, b in zip(K, K[1:]):
        if t >= b[0]: u = lim((t - b[0])/.07); v = tuple(np.array(a[1], float)*(1 - u) + np.array(b[1], float)*u)
    return v
def piso_(x, z, yaw=0, y=0, g=None, s=1.0, arco=0.0): return lugar('piso', (x, y, z), g or (0, yaw, 0), s, arco=arco)
def huele(t0, t1): return [(t0, dict(nariz=1), 's', .08), (t1, dict(nariz=1)), (t1 + .1, dict(nariz=0), 's', .1)]
SE_SUBE = lambda t, d=.10: [(t, dict(pu=(.03, 0, 0, 0), ala=(.6, .6)), 'd', d), (t + d*1.6, dict(pu=(0, 0, 0, 0), ala=(0, 0)), 'a', d)]

# ============================================================================== estar y moverse
@clip('Idle_loop', 16, base=PARADA)
def _(M):
    T = 16*B
    def ex(t, q):
        a = TAU*t/T; r = TAU*t/(T/2); ba = TAU*t/(4*B); m = ojos(t, (0, (0, 0)), (.9, (-14, 2)), (2.0, (13, 0)), (3.0, (4, -13)), (4.3, (0, 0))); o1 = pulso(t, .8, .88, 1.0, 1.1); o2 = pulso(t, 3.6, 3.68, 3.8, 3.9); hu = pulso(t, 2.95, 3.05, 3.6, 3.75); an = TAU*t/(2*B)
        return {'mira': m, 'nariz': hu, 'ore': ((26*o1 + 4*math.sin(a), 8*o1), (26*o2 + 4*math.sin(a + 1), 8*o2)), 'cola': (.10*math.sin(2*a), .7*math.sin(4*a + .6)), '+aire': .8*math.sin(r), '+cad': (.018*math.sin(a), -.006 + .008*math.cos(ba), 0), '+cadg': (0, 0, 2.4*math.sin(a)), '+pec': (-1.2*math.sin(r) + 1.4*math.cos(ba), 0, -2.0*math.sin(a)), '+cab': (2.4*math.cos(ba - .4) + 8*hu, -13*pulso(t, .95, 1.35, 1.8, 2.1) + 12*pulso(t, 2.0, 2.4, 2.8, 3.1), 5*math.sin(a)), 'pI': [(1.0, pie(-.155, -.010, -14, -9*max(0, math.sin(an))))], 'comis': (.4 + .4*pulso(t, 4.2, 4.4, 5.0, 5.2),)*2, 'cresta': .10*math.cos(ba),
                'mD': [(1.0, mano((.330 + .012*math.sin(ba), .690 + .020*math.cos(ba), .080 + .03*math.sin(ba)), 'raiz', (.10, -1, .22), (-1, 0, .1), 'puno', codo=(.9, -.2, -.6)))], 'pcab': (6*math.cos(ba), 34*math.sin(2*a), 10*math.sin(a*3)), 'pu': (.004*abs(math.sin(ba)), 0, 0, 0), 'ala': (.10 + .5*pulso(t, 4.4, 4.5, 4.7, 4.9),)*2, 'pico': pulso(t, 1.5, 1.55, 1.6, 1.7)}
    return dict(K=[(0, dict(c='normal', largo=.46))], extra=ex, vive=0, pest=(.7, 1.95, 4.27))
@clip('Guardia_loop', 4)
def _(M):
    T = 4*B
    def ex(t, q): a = TAU*t/(2*B); b = TAU*t/T; return {'+cad': (.014*math.sin(b), -.010 + .014*math.cos(a), 0), '+tw': 4*math.sin(b), '+aire': .7*math.sin(b), '+cab': (3.0*math.cos(a - .4), 0, 0), 'mira': (4*math.sin(b), 0), 'cola': (.25 + .1*math.sin(b), .5*math.sin(a)), 'cresta': .25 + .08*math.cos(a), 'candado': [(1.0, lambda c, t=t: (c.espacio('raiz')[1]((.42 + .10*math.sin(TAU*t/T*2), .62 + .34*math.cos(TAU*t/T*2 + math.pi), .16 + .34*math.sin(TAU*t/T*2))), I3, 1.0))], 'pcab': (6*math.cos(a), 0, 0), 'pu': (.006*abs(math.sin(a)), 0, 0, 0), 'mD': [(1.0, mano((.36, .92 + .03*math.cos(b*2), .16), 'raiz', (.15, -.3, 1), (-1, 0, 0), 'puno', codo=(.9, -.4, -.5)))]}
    return dict(K=[(0, dict(c='enojo', libre=0, largo=.46, pceja=1))], extra=ex, vive=0)
def _paso(t, T, f, L_, h, x, yaw, st=.6, tal=24, y0=0.0):
    """Un pie que apoya, empuja con la punta y vuela hacia adelante."""
    u = (t/T + f) % 1.0
    if u < st: v = u/st; return pie(x, L_*(.5 - v), yaw, -10*max(0, 1 - v/.16) + tal*max(0, (v - .62)/.38)**1.4, y0)
    v = (u - st)/(1 - st); return pie(x, -L_*.5 + L_*(v*v*(3 - 2*v)), yaw, tal*(1 - v)**1.3*1.1 - 10*max(0, (v - .7)/.3), y0 + h*math.sin(math.pi*v)**.8)
@clip('Camina_loop', 2.4, base=PARADA)
def _(M):
    T = 2.4*B; L_ = .46
    def ex(t, q): a = TAU*t/T; return {'pD': [(1.0, _paso(t, T, 0, L_, .10, .125, 8, .60, 26))], 'pI': [(1.0, _paso(t, T, .5, L_, .10, -.125, -8, .60, 26))], '+tw': -13*math.cos(a - .25), '+cad': (.030*math.sin(a + .3), -.020*math.cos(2*a + .5), 0), '+cadg': (2, 0, 6*math.sin(a + .3)), '+pec': (0, 0, -4*math.sin(a + .3)), '+cab': (4*math.cos(2*a), 0, 3*math.sin(a)), 'cola': (.15 + .1*math.cos(2*a), 1.0*math.sin(a - .5)), 'cresta': .1*math.cos(2*a), 'pcab': (6*math.cos(2*a), 0, 0), 'pu': (.010*abs(math.sin(a + .4)), 0, 0, 5*math.sin(a)),
        'mI': [(1.0, mano((-.33, .72 + .03*math.sin(a), .10 + .16*math.cos(a)), 'raiz', (-.05, -.6, .8), (1, 0, 0), 'agarra', codo=(-1, -.2, -.6)))], 'mD': [(1.0, mano((.30, .84, -.10 - .03*math.cos(a)), 'raiz', (.1, -.5, -.9), (-1, 0, 0), 'puno', codo=(1, 0, -.6)))], 'candado': [(1.0, lambda c, t=t: (V(.36 + .03*math.sin(TAU*t/T), .050 + .010*abs(math.sin(TAU*t/T*2)), -1.02), I3, 1.0))]}
    return dict(K=[(0, dict(c='astuto', comis=(.8, .4), cad=(0, -.030, 0), libre=0, largo=1.16))], extra=ex, vive=0)
@clip('Patina_loop', 4, base=PARADA)
def _(M):
    T = 4*B
    def ex(t, q):
        a = TAU*t/T; u = t/T; em = pulso(t, .10*T, .20*T, .52*T, .62*T); v = lim((u - .20)/.30)          # el pie de atrás empuja dos veces por vuelta y vuelve
        w = (t/(T/2)) % 1.0; z = .16 - .52*lim((w - .10)/.40) if w < .5 else -.36 + .30*suave((w - .5)/.5); y = 0.0 if .10 < w < .5 else ALTO_T*.5 + .10*math.sin(math.pi*lim((w - .5)/.6 if w >= .5 else (w + .5)/.6))
        return {'pI': [(1.0, pie(-.185, z, -4, 24*max(0, (w - .34)/.16) if .34 < w < .5 else 0, y))], '+cad': (.02, -.020*math.cos(2*a), 0), '+cadg': (0, 0, -3 + 3*math.cos(2*a)), '+tw': 10*math.cos(2*a), '+cab': (2*math.cos(2*a), 0, 3*math.sin(a)), 'cola': (.6, .5*math.sin(2*a)), 'ore': ((34 + 6*math.sin(a*4), 0), (34 + 6*math.sin(a*4 + 1), 0)), 'mI': [(1.0, mano((-.40, .92 + .06*math.sin(2*a), .10 + .12*math.cos(2*a)), 'raiz', (-.6, .1, .6), (0, -1, 0), 'agarra', codo=(-1, 0, -.5)))], 'pcab': (4*math.cos(2*a), 0, 6*math.sin(a)), 'ala': (.9 + .3*math.sin(a*6), .9 + .3*math.sin(a*6 + 1)), 'candado': [(1.0, lambda c, t=t: (V(.42 + .05*math.sin(TAU*t/T*2), .80 + .06*math.cos(TAU*t/T*2), -.62), I3, 1.0))]}
    return dict(K=[(0, dict(c='ilusion', comis=(1, 1), boca=16, lengua=.6, raiz=(0, .0, 0), cad=(.03, .010, 0), cadg=(18, 0, 0), pec=(10, 0, 0), cab=(-4, 0, 0), tabla=lugar('raiz', (.03, ALTO_T, 0)), pD=pie(.03, .08, 6, 0, ALTO_T + .004, en='raiz'), viento=1.4, libre=0, largo=.72, mD=mano((.40, .98, -.06), 'raiz', (.6, .1, -.4), (0, -1, 0), 'puno', codo=(1, 0, -.4))))], extra=ex, vive=0)

# ============================================================================== personalidad
@clip('Te_vio', 12, (3, 4, 8), base=PARADA)
def _(M):
    a, g, r = M
    P = gira_candado(g + .02, r - .34, .50, 3, (.40, 1.18, .10), f0=.5) + [(r - .20, (.30, 1.95, .10), 's'), (r, (.20, .235, .62), 'a')]
    K = une_k([(0, dict(c='aburrido', cab=(4, 0, 6), comis=(.3, .3)))], [q for i in range(3) for q in ((.14 + .26*i, dict(boca=11, cach=(1.1, .95))), (.27 + .26*i, dict(boca=2, cach=(.95, 1.1))))], [(a - .10, dict(ore=((-6, 20), (-6, 20)), nariz=1)), (a, dict(c='sorpresa', cab=(-8, 0, 0), raiz=(0, .06, 0), cresta=1, nariz=0, comis=(0, 0)), 'r', .10), (a + .14, dict(raiz=(0, 0, 0)), 'a', .1), (a + .30, dict(c='astuto', comis=(1, .4), ore=((0, 0), (0, 0))))],
              [(g - .02, dict(mD=mano((.340, 1.060, .200), 'raiz', (.1, .5, 1), (-1, 0, 0), 'puno', codo=(.9, -.4, -.4))), 's', .2), (g + .5, dict(c='loca', comis=(1, 1)))], manda(P, g + .02, r + .05, [(g, .56, 's', .1), (r - .2, .9, 's', .15), (r + .3, .9), (r + .8, .5, 's', .3)]), [(r - .20, dict(mD=alto_('D', .30, 1.50, .06), cad=(0, 0, -.03), cab=(-6, 0, 0)), 's', .2), (r, dict(hi(0, 0), mD=mano((.200, .700, .420), 'raiz', (-.1, -.6, 1), (-1, 0, 0), 'puno', codo=(.9, -.2, -.5)), cad=(0, -.13, .02), cadg=(24, 0, 0), pec=(16, 0, 0), cab=(4, 0, 0), c='furia', boca=28, grun=1), 'a', .20), (r + .45, dict(boca=0, grun=0, c='enojo'))], VUELVE(3.9, .34, c='serio', cresta=0, comis=(.4, .4)), SE_SUBE(a), pelu((g, dict(pceja=1)), (r + .2, dict(ala=(.9, .9)), 's', .1), (r + .9, dict(ala=(0, 0), pceja=0))))
    return dict(K=K, fx=lambda t, C: une(palabra_('FxAlerta', t, a, (-.05, 2.05, .05), 1.2, .5, gy=0), estalla(0, t, r, (.20, .12, .66), .9, gy=0), chispas(t, [(r, r + .08)], C, (.20, .06, .66), 8, 1.1), palabra_('FxClanc', t, r + .01, (0, 2.0, .3), 1.0, .7, gy=0)))

MZ = -.82          # dónde está el muro
@clip('Firma_el_muro', 24, (4, 6, 8, 15, 19), base=PARADA)
def _(M):
    ma, mb, mc, pe, ca = M; MX = -.10
    def pone(x, y): return mano((x, y, MZ + .30), 'mundo', (.1, .6, -.8), (.8, 0, .3), 'agarra', codo=(-1, -.4, .2))
    SW = lambda t, x, y0, y1, d=.30: [(t - .10, dict(mI=pone(x - .06, y0)), 's', .2), (t + d*.5, dict(mI=pone(x + .05, (y0 + y1)/2)), 's', d*.45), (t + d, dict(mI=pone(x - .04, y1)), 's', d*.45)]
    FR = dict(raiz=(.62, 0, -.20), gir=(0, 208, 0), pD=pie(.48, -.22, 222), pI=pie(.77, -.14, 194))
    K = une_k([(0, dict(FR, c='alerta', cab=(0, 40, 0), largo=.34)), (.35, dict(cab=(0, -40, 0)), 's', .22), (.7, dict(cab=(0, 0, 0), c='astuto', comis=(1, .5)), 's', .2)], SW(ma, MX - .44 + .02, 1.55, 1.02), SW(mb, MX + .02, 1.55, 1.02), SW(mc, MX + .38, 1.55, 1.02), [(1.1, dict(tinta=0)), (ma, dict(c='concentra', lengua=.6, boca=5)), *[(t + .02, dict(cad=(0, -.02 - .05*(i % 2), 0), tw=(10, -8, 12)[i])) for i, t in enumerate((ma, mb, mc))]],
              # se da vuelta a mostrarla
              [(3.35, dict(raiz=(.72, 0, .02), gir=(0, 372, 0), pD=pie(.86, .06, 384, arco=.05), pI=pie(.56, .00, 356, arco=.05), mI=mano((-.480, 1.200, .040), 'raiz', (-1, .3, 0), (0, .2, 1), 'agarra', codo=(-1, 0, -.4)), c='orgullo', comis=(1, 1), lengua=0, boca=0, cab=(-6, -10, 6), tw=0, cad=(0, -.01, 0)), 's', .48), (3.9, dict(c='feliz', boca=14)), (4.3, dict(boca=0, c='alerta', cab=(0, 24, 0), comis=(.2, .2)), 's', .2), (4.55, dict(c='verguenza', cab=(8, -18, 4), comis=(.4, .4)), 's', .2)],
              # y abajo, chiquito, el perdón
              [(4.86, dict(raiz=(.34, -.10, -.28), gir=(0, 560, 0), pD=pie(.22, -.40, 574, 0, arco=.05), pI=pie(.48, -.18, 546, 30, arco=.05), cad=(0, -.20, 0), cadg=(26, 0, 0), pec=(18, 0, 0), cab=(12, 0, 0), mI=pone(-.36, .50), c='concentra', lengua=.7, boca=4), 's', .36), (pe + .02, dict(mI=pone(-.33, .52)), 's', .1), (pe + .62, dict(mI=pone(.14, .52)), 's', .55)],
              # el cartel, para que nadie se manche
              [(5.95, dict(raiz=(.66, 0, .10), gir=(0, 720 - 14, 0), pD=pie(.80, .12, 722, arco=.05), pI=pie(.52, .06, 692, arco=.05), cad=(0, -.03, 0), cadg=(8, 0, 0), pec=(8, 0, 0), cab=(6, -20, 0), mI=mano((-.300, .840, .300), 'raiz', (-.3, -.3, 1), (.8, 0, 0), 'agarra', codo=(-1, -.1, -.4)), lengua=0, boca=0, c='tierno', comis=(.7, .7)), 's', .40), (5.98, dict(cartel=NADAP)), (6.02, dict(cartel=piso_(.10, .22, 0, .42, s=.9)), 'r', .14), (ca, dict(cartel=piso_(.04, .20, -6, 0, s=1.0)), 'a', .16), (ca + .35, dict(c='feliz', comis=(1, 1), cab=(0, 0, 8)))], [(7.0, dict(mI=mano((-.140, 1.420, .330), 'raiz', (.2, 1, 0), (.5, 0, -1), 'agarra', codo=(-1, -.3, 0)), parp=(0, 1), cab=(0, 0, 12), c='astuto', comis=(1, .6)), 's', .26), (7.5, dict(parp=0))],
              pelu((.3, dict(pcab=(0, 60, 0))), (.7, dict(pcab=(0, -50, 0))), (1.2, dict(pcab=(0, 0, 0))), (3.5, dict(pfel=1, ala=(.8, .8))), (4.2, dict(pfel=0, ala=(0, 0), pcab=(20, 30, 0), pceja=1)), (4.8, dict(pcab=(0, 0, 0), pceja=0)), (6.6, dict(pfel=1))))
    def fx(t, C):
        o = dict(FxPared=dict(p=(MX, 0, MZ))); Q = ((ma, 'FxMuro0', -.44, 0), (mb, 'FxMuro1', .02, .02), (mc, 'FxMuro2', .42, 0))
        for t0, n, x, y in Q:
            u = lim((t - t0)/.30)
            if u > 0: o[n] = dict(p=(MX, 1.28, MZ + .012), s=(.92, .92*(.25 + .75*u), .92))
        if t > pe: u = lim((t - pe)/.62); o['FxMuroP'] = dict(p=(MX - .02, .46, MZ + .012), s=(max(.02, 1.0*u), 1, 1))
        o = une(o, *[chorro(t, t0, t0 + .30, C, (MX + x, 1.55 - .5*lim((t - t0)/.30), MZ + .02), 'limon', .5) if t0 <= t < t0 + .5 else {} for t0, _, x, _ in Q], chorro(t, pe, pe + .62, C, (MX - .32 + .60*lim((t - pe)/.62), .46, MZ + .02), 'limon', .25) if t >= pe - .1 else {}, palabra_('FxPsss', t, ma, (.75, 2.05, -.2), .0, .5, gy=0), sudor(t, 4.35, 5.0, 'I'), onda('empujado', t, ca, .04, .20, .5))
        return o
    return dict(K=K, fx=fx)

@clip('Truco', 24, (5, 14, 18), base=PARADA)
def _(M):
    ca, br, si = M          # se cae, le sale, el puntaje
    RAMPA = lambda t, y, k: []
    LADO_ = dict(gir=(0, 62, 0)); EN = lambda yb=0: dict(pD=pie(.150, .02, 14, 0, ALTO_T + .004, en='raiz'), pI=pie(-.155, -.03, -12, 0, ALTO_T + .004, en='raiz'))
    AG = dict(cad=(0, -.17, 0), cadg=(22, 0, 0), pec=(12, 0, 0), cab=(-8, -30, 0)); VU = lambda y: dict(raiz=(0, y, 0), cad=(0, 0, 0), cadg=(10, 0, 0), pec=(4, 0, 0), pD=pata((.17, .36, .08), (.2, -.3, 1), (0, -1, 0)), pI=pata((-.17, .38, .04), (-.2, -.3, 1), (0, -1, 0)), mD=mano((.480, 1.200, .06), 'raiz', (.9, .4, 0), (0, -.2, 1), 'puno', codo=(1, 0, -.3)), mI=mano((-.480, 1.200, .06), 'raiz', (-.9, .4, 0), (0, -.2, 1), 'agarra', codo=(-1, 0, -.3)))
    TAB = lugar('mundo', (0, ALTO_T, 0), (0, 62, 0))
    def vuela_(t0, t1, h, gx=0, gz=0, gy=0): return lambda c: (lambda u: (V(0, ALTO_T + h*4*u*(1 - u), 0), ry(math.radians(gy*suave(u))) @ rz(math.radians(gz*suave(lim(u*1.16 - .08)))) @ rx(math.radians(gx*u)), 1.0))(lim((c.q_t - t0)/(t1 - t0)))
    s0, s1 = 1.18, br - .52
    K = une_k([(0, dict(c='orgullo', comis=(1, .6), largo=.30)), (.05, dict(tabla=None)), (.32, dict(tabla=lugar('mundo', (0, ALTO_T, 0), (0, 0, 0))), 's', .25), (.62, dict(LADO_, **EN(), c='concentra', cad=(0, -.05, 0), cadg=(10, 0, 0), cab=(0, -40, 0), mD=libre_('D', .42, .92, .12, 'puno'), mI=libre_('I', .42, .92, .12)), 's', .26), (1.02, dict(AG), 's', .3)],
              # primer intento: la tabla se va y ella se queda en el aire un segundo de más
              [(s0 - .02, dict(raiz=(0, 0, 0), cae=0, tabla=lugar('mundo', (0, ALTO_T, 0), (0, 0, 0))), 'l'), (s0 + .24, dict(VU(.62), c='ilusion', boca=18), 'd', .22), (s0, dict(tabla=lugar('mundo', (0, ALTO_T, 0), (0, 0, 0)))), (s0 + .34, dict(tabla=lugar('mundo', (.62, ALTO_T + .50, -.22), (70, 200, 160))), 'd', .32), (ca + .16, dict(tabla=lugar('mundo', (1.02, ALTO_T, -.30), (0, 380, 360))), 'a', .30), (s0 + .36, dict(c='susto', boca=0, cab=(26, -30, 0)), 's', .10), (ca - .03, dict(cae=0), 'l'), (ca, dict(raiz=(0, -.47, 0), gir=(0, 40, 0), cae=1, bota=0, cadg=(-10, 0, 0), pec=(18, 0, 0), cab=(16, -20, 0), pD=pata((.22, .60, .46), (.2, .8, .6), (0, -.5, 1)), pI=pata((-.22, .62, .46), (-.2, .8, .6), (0, -.5, 1)), c='dolor'), 'a', .17), (ca + .10, dict(bota=.08), 'd', .1), (ca + .22, dict(bota=0), 'a', .12)],
              [(ca + .45, dict(c='mareo', cab=(4, 0, 12), mD=mano((.36, .50, -.10), 'raiz', (.2, -.4, -1), (0, -1, 0), 'puno', codo=(1, 0, -.4)), mI=mano((-.36, .50, -.10), 'raiz', (-.2, -.4, -1), (0, -1, 0), 'agarra', codo=(-1, 0, -.4))), 's', .24), (2.45, dict(c='enojo', cab=(0, -40, 0))), (2.60, dict(cae=1))],
              # segundo intento
              [(2.95, dict(cae=0, raiz=(0, 0, 0), gir=(0, 62, 0), **EN(), cad=(0, -.05, 0), cadg=(12, 0, 0), pec=(8, 0, 0), cab=(0, -40, 0), c='concentra', mD=libre_('D', .42, .92, .12, 'puno'), mI=libre_('I', .42, .92, .12)), 's', .30), (2.62, dict(tabla=lugar('mundo', (1.02, ALTO_T, -.30), (0, 380, 360)))), (2.90, dict(tabla=lugar('mundo', (0, ALTO_T, 0), (0, 360, 360), arco=.0)), 's', .26), (2.905, dict(tabla=lugar('mundo', (0, ALTO_T, 0), (0, 0, 0))), 'p', .004), (3.35, dict(c='furia')), (s1 - .04, dict(AG, cad=(0, -.21, 0), lengua=.7, boca=6), 's', .40), (s1, dict(raiz=(0, 0, 0)), 'l'), (s1, dict(tabla=lugar('mundo', (0, ALTO_T, 0), (0, 0, 0)))), (s1 + .001, dict(tabla=vuela_(s1, br - .02, .62, 0, 720, 360)), 'p', .001), (br - .02, dict(tabla=vuela_(s1, br - .02, .62, 0, 720, 360))), (br - .015, dict(tabla=lugar('mundo', (0, ALTO_T, 0), (0, 360, 0))), 'p', .004), (s1 + .26, dict(VU(.92), c='ilusion', boca=24, lengua=0, cab=(20, -30, 0)), 'd', .24), (br, dict(raiz=(0, 0, 0), **EN(), cad=(0, -.21, 0), cadg=(20, 0, 0), pec=(12, 0, 0), cab=(-4, -40, 0)), 'a', .24)],
              [(br + .28, dict(cad=(0, -.02, 0), cadg=(0, 0, 0), pec=(-4, 0, 0), cab=(-8, -30, 0), mD=alto_('D'), mI=alto_('I'), c='loca', comis=(1, 1), boca=30, cresta=1), 'r', .26), (si, dict(boca=10, c='ilusion', cab=(8, -66, 0), mI=mano((-.420, .840, .06), 'raiz', (-.7, -.5, .3), (0, -1, 0), 'agarra', codo=(-1, 0, -.4))), 's', .2), (si + .35, dict(c='sorpresa', boca=20, comis=(0, 0))), (si + .60, dict(c='furia', mD=mano((.320, 1.000, .400), 'raiz', (.6, .5, .6), (0, 1, 0), 'abierta', codo=(1, -.4, -.2)), mI=mano((-.360, .860, .360), 'raiz', (-.7, .2, .6), (0, 1, 0), 'agarra', codo=(-1, -.4, -.2)), boca=16), 's', .2), *[(si + .75 + .13*i, dict(boca=18 if i % 2 else 4)) for i in range(5)], (7.6, dict(boca=0, c='aburrido', comis=(.4, .4), cresta=0))],
              pelu((.4, dict(pcab=(20, 0, 0))), (s0 + .1, dict(vuelo=1, pu=(.06, 0, 0, 0)), 's', .1), (ca, dict(vuelo=0, pu=(0, 0, 0, 0)))), SE_RIE(ca + .25, .9), pelu((s1 + .1, dict(vuelo=1)), (br, dict(vuelo=0)), (br + .3, dict(pcab=(0, -30, 0), pceja=1)), (si - .05, dict(siete=NADA)), (si + .08, dict(siete=lugar('Pelusa', (0, .520, .03), (0, 0, 0), 2.4)), 'r', .14), (7.9, dict(pcab=(0, -40, 0)))))
    return dict(K=K, fx=lambda t, C: une(onda('derribado', t, ca, 0, .1, 1.0), estalla(2, t, ca, (0, .10, .10), .9, gy=0, piso=False), palabra_('FxPaf', t, ca + .01, (0, 1.55, .3), 1.0, .6, gy=0), mareado(t, ca + .3, 2.5, 'Cabeza', (0, 1.80, 0), .22), onda('acelerada', t, br, 0, 0, 1.4), estalla(1, t, br, (0, .08, 0), 1.1, 'acelerada', gy=0, piso=False)))

@clip('Globo', 20, (12, 14), base=PARADA)
def _(M):
    pi, su = M; R0 = .46; y_ = lambda t: .62*suave(lim((t - 2.1)/1.7)) + .035*math.sin(t*3.4)*sube(t, 2.2, 2.8)
    def r_(t): return k1(t, (.80, .01), (1.05, .12), (1.18, .11), (1.55, .22), (1.68, .21), (2.15, .34), (2.28, .33), (2.9, R0))
    glo = lambda c: (c.espacio('Cabeza')[1](BOCA), c.W['Cabeza'] @ rx(math.radians(-58*sube(c.q_t, 1.5, 2.6))), r_(c.q_t)*(1 + .02*math.sin(c.q_t*9)))
    CU = lambda t: dict(pD=pata((.12, .10, -.02 + .10*math.sin(t*5)), (0, -.8, .6), (0, -.6, -1)), pI=pata((-.12, .13, .04 + .10*math.sin(t*5 + 2.6)), (0, -.8, .6), (0, -.6, -1)))
    K = une_k([(0, dict(c='aburrido', largo=.30)), (.06, dict(boca=11, cach=(1.1, .95))), (.2, dict(boca=2, cach=(.95, 1.1))), (.36, dict(boca=11, cach=(1.1, .95))), (.5, dict(boca=2, cach=(.95, 1.1))), (.75, dict(c='sereno', boca=4, cach=(1.25, 1.25))), (.80, dict(chicle=NADA)), (.81, dict(chicle=glo), 'p', .01), (1.2, dict(cach=(1.35, 1.35), c='concentra')), (1.7, dict(cab=(-10, 0, 0), c='alerta')), (2.1, dict(raiz=(0, 0, 0)))],
              # los pies dejan el piso
              [(2.3, dict(c='sorpresa', cab=(-14, 0, 0)))], [(2.3, dict(pD=pie(.12, 0, 10, 34), pI=pie(-.12, 0, -10, 34)), 's', .3)], *[[(2.6 + .22*i, dict(CU(2.6 + .22*i)), 's', .21)] for i in range(7)], [(2.5, dict(mD=mano((.420, .860, .10), 'raiz', (.8, -.2, .3), (0, -1, 0), 'puno', codo=(1, 0, -.4)), mI=mano((-.420, .860, .10), 'raiz', (-.8, -.2, .3), (0, -1, 0), 'agarra', codo=(-1, 0, -.4))), 's', .3), (3.0, dict(c='ilusion')), (pi - .01, dict(chicle=glo)), (pi, dict(chicle=NADA), 'p', .004)],
              # Pelusa trae el tenedor
              [(pi, dict(c='susto', cach=(.95, .95), boca=16, cab=(10, 0, 0)), 'p', .03), (pi + .30, dict(cae=0), 'l'), (su - .16, dict(pD=pata((.200, .078, .52), (.25, .9, .42), (.0, -.42, .9), en='piso', rod=(.3, 1, .3)), pI=pata((-.200, .078, .52), (-.25, .9, .42), (.0, -.42, .9), en='piso', rod=(-.3, 1, .3))), 's', .20), (su, dict(sentada(0, .05), c='dolor', boca=0, cab=(16, 0, 0), mD=APOYA('D'), mI=APOYA('I')), 'a', .24), (su + .04, dict(chcara=NADA)), (pi + .01, dict(chcara=lugar('Cabeza', (0, 1.350, .425), (0, 0, 0), 1.6)), 'p', .01), (5.1, dict(c='mareo', cab=(4, 0, 10))), (5.6, dict(c='verguenza', comis=(.7, .7), cab=(0, 0, 0))), (6.1, dict(c='feliz', comis=(1, 1), cab=(0, -16, -8)))], [(5.8, dict(chcara=lugar('Cabeza', (0, 1.350, .425), (0, 0, 0), 1.6)))],
              pelu((1.5, dict(pcab=(0, 50, 0))), (2.2, dict(pceja=1)), (2.9, dict(pcab=(10, 40, 0), vuelo=0)), (3.0, dict(pelusa=None)), (3.4, dict(pelusa=PE_VUELA(lambda t: ks(t, (3.0, V(-.21, 1.5, 0)), (3.4, V(-.75, 2.05, .35), 'd'), (3.75, V(-.72, 2.30, .55)), (pi, V(-.30, 2.36, .42), 'a'), (4.4, V(-.55, 2.0, .5), 'd'), (4.9, V(-.22, .80, .06)), (6.67, V(-.22, .78, .05))))), 's', .3), (3.1, dict(vuelo=1), 's', .1), (4.8, dict(vuelo=1)), (4.95, dict(vuelo=0, pfel=1))))
    def ex(t, q): return dict(raiz=(0, y_(t), 0)) if 2.1 < t < pi else ({} if t < pi or t > su else dict(raiz=(0, y_(pi)*(1 - lim((t - pi)/(su - pi))**2) - .470*lim((t - pi)/(su - pi))**2, .05*lim((t - pi)/(su - pi)))))
    return dict(K=K, extra=ex, fx=lambda t, C: une(revienta_chicle(t, pi, V(0, 2.25, .55), 1.5, 0), estalla(5, t, pi, (0, 2.25, .55), 1.4, 'debilitado', gy=0, piso=False), palabra_('FxPlop', t, pi + .01, (0, 2.45, .3), 1.2, .6, gy=0), onda('danio', t, su, 0, .05, 1.0), palabra_('FxAuu', t, su + .25, (.55, 1.35, .2), 1.0, .8, gy=0), mareado(t, su + .15, 5.6, 'Cabeza', (0, 1.80, 0), .22)))

@clip('Cruce', 20, (4,), base=PARADA)
def _(M):
    a = M[0]; X0, X1 = -1.5, 1.6; va = lambda i: (lambda c: (lambda t: (V(k1(t, (0, X0 - .34*i), (6.67, X1 - .34*i + (.0 if i < 3 else -.62)), 'l') if i < 3 else k1(t, (0, X0 - 1.15), (3.3, -.50, 'l'), (4.3, -.42), (4.55, -.20, 'a'), (6.67, 1.05, 'l')), .012*abs(math.sin(t*16 + i)) + (.10*math.sin(math.pi*lim((t - 4.30)/.25)) if i == 3 else 0), .62), ry(math.radians(90 + 6*math.sin(t*9 + i))), 1.45))(c.q_t))
    cam = lambda t: _paso
    K = une_k([(0, dict(raiz=(0, 0, -.75), c='astuto', comis=(.8, .4), largo=.5, pD=pie(.14, -.62, 10), pI=pie(-.14, -.90, -10)))], [(.30, dict(pI=pie(-.14, -.42, -10, arco=.10), raiz=(0, 0, -.52), tw=14), 's', .28), (.62, dict(pD=pie(.14, -.16, 10, arco=.10), raiz=(0, 0, -.28), tw=-14), 's', .28), (.95, dict(pI=pata((-.14, .20, .20), (0, -.1, 1), (0, -1, 0)), raiz=(0, 0, -.14), tw=10), 's', .28)],
              # ¡alto! hay familia cruzando
              [(a, dict(c='sorpresa', cab=(26, 0, 0), mira=(0, -12), comis=(0, 0), cad=(0, -.02, -.10), cadg=(-6, 0, 0), mD=mano((.440, 1.140, .16), 'raiz', (.8, .5, .2), (0, 0, 1), 'puno', codo=(1, 0, -.3)), mI=mano((-.440, 1.140, .16), 'raiz', (-.8, .5, .2), (0, 0, 1), 'agarra', codo=(-1, 0, -.3))), 'd', .12), (a + .20, dict(cad=(0, -.03, -.06), cadg=(-2, 0, 3)), 's', .2), (a + .55, dict(raiz=(0, 0, -.30), pI=pie(-.150, -.32, -14, arco=.06), pD=pie(.155, -.26, 14, arco=.03), cad=(0, -.02, 0), cadg=(6, 0, 0), c='tierno', comis=(.8, .8)), 's', .3)],
              # corta el tránsito como corresponde
              [(2.25, dict(mD=mano((.330, 1.180, .420), 'raiz', (.05, 1, .15), (0, 0, 1), 'puno', codo=(1, -.5, -.2)), c='serio', cab=(0, 24, 0), mira=(8, 0), mI=mano((-.120, .860, .420), 'raiz', (.9, 0, .3), (0, -1, 0), 'agarra', codo=(-1, -.2, 0))), 's', .30), (2.75, dict(mI=mano((.040, .860, .440), 'raiz', (.9, 0, .3), (0, -1, 0), 'agarra', codo=(-1, -.2, 0)), cab=(18, 10, 0), mira=(0, -8)), 's', .26), (3.05, dict(mI=mano((-.160, .860, .420), 'raiz', (.9, 0, .3), (0, -1, 0), 'agarra', codo=(-1, -.2, 0))), 's', .22), (3.35, dict(mI=mano((.040, .860, .440), 'raiz', (.9, 0, .3), (0, -1, 0), 'agarra', codo=(-1, -.2, 0))), 's', .22)],
              # el último se quedó mirándola
              [(3.75, dict(cad=(0, -.24, 0), cadg=(30, 0, 0), pec=(18, 0, 0), cab=(24, -16, 0), mira=(-8, -10), pI=pie(-.150, -.32, -14, 34), mD=SUELTA_D, mI=mano((-.300, .250, .16), 'mundo', (.2, -.4, 1), (.6, -.6, 0), 'agarra', codo=(-1, 0, -.2)), c='emocion', comis=(1, 1)), 's', .4), (4.30, dict(mI=mano((-.200, .200, .22), 'mundo', (.5, -.4, 1), (.6, -.6, 0), 'agarra', codo=(-1, 0, -.2))), 's', .16), (4.7, dict(c='ilusion', boca=10)), (5.2, dict(dict(PARADA), raiz=(0, 0, -.30), pI=pie(-.150, -.32, -14), pD=pie(.155, -.26, 14), mI=mano((-.330, 1.320, .220), 'raiz', (-.1, 1, .1), (0, 0, 1), 'agarra', codo=(-1, -.3, -.2)), cab=(10, 24, 6), c='tierno', boca=0, mira=(8, -6)), 's', .4)], *[[(5.4 + .2*i, dict(mI=mano((-.330 - .06*(-1)**i, 1.320, .220), 'raiz', (-.3*(-1)**i, 1, .1), (0, 0, 1), 'agarra', codo=(-1, -.3, -.2))), 's', .19)] for i in range(5)],
              [(0, dict([(f'bicho{i}', va(i)) for i in range(4)]))], SE_SUBE(a), pelu((a + .3, dict(pcab=(36, 0, 0))), (3.0, dict(pcab=(36, 30, 0))), (5.0, dict(pcab=(20, 40, 0), pfel=1)), (6.5, dict(pfel=1))))
    return dict(K=K, fx=lambda t, C: une(palabra_('FxAlerta', t, a, (0, 1.98, 0), 1.1, .5, gy=0), corazones_(t, 4.6, (-.10, 1.45, .3), 1.4, 4, .34)))

@clip('Cresta_de_Pelusa', 28, (9, 16), base=PARADA)
def _(M):
    pi, es = M
    PM = lambda x, y, z, yaw=0: lugar('raiz', (x, y, z), (0, yaw, 0)); PO = PM(-.02, .605, .470, 0)
    MB = mano((.010, .590, .480), 'raiz', (-.9, .1, .4), (0, 1, 0), 'abierta', codo=(1, -.3, -.3))
    K = une_k([(0, dict(sentada(0, 0), c='tierno', comis=(.6, .6), largo=.20, cab=(20, -6, 0), mira=(0, -10), mD=MB, mI=mano((-.280, .760, .260), 'raiz', (-.2, .8, .5), (.9, 0, .2), 'agarra', codo=(-1, -.2, -.3)))), (.01, dict(pelusa=PO)), (0, dict(pelusa=PO))],
              # él se mira la pelada, ella lo piensa
              [(.9, dict(cab=(20, 6, 14))), (1.5, dict(c='ilusion', cab=(14, 0, 0)))], agita_((1.62, 1.95, 2.28), 'limon', donde=(-.330, .930, .300)), [(2.70, dict(c='concentra', lengua=.8, boca=5, cab=(24, 0, 6)), 's', .2), (2.78, dict(mI=mano((-.200, .985, .520), 'raiz', (.5, -.2, .6), (.6, .6, 0), 'agarra', codo=(-1, .1, -.1))), 's', .24)], *[[(pi + .12 + .16*i, dict(mI=mano((-.200 + .02*(-1)**i, .985 + .012*(-1)**i, .500 + .03*(i % 2)), 'raiz', (.5, -.2, .6), (.6, .6, 0), 'agarra', codo=(-1, .1, -.1))), 's', .15)] for i in range(5)],
              [(3.95, dict(mI=mano((-.330, .820, .240), 'raiz', (-.2, .8, .5), (.9, 0, .2), 'agarra', codo=(-1, -.2, -.3)), lengua=0, boca=0, c='orgullo', comis=(1, 1), cab=(16, 0, -8)), 's', .3)],
              # el espejo
              [(4.55, dict(tapa=NADA)), (4.60, dict(tapa=lugar('ManoI', (.0, .03, .06), (0, 40, 0), .5, eng='raiz')), 'p', .03), (es - .1, dict(mI=mano((-.330, .800, .560), 'raiz', (.2, .4, 1), (.9, 0, .1), 'agarra', codo=(-1, -.1, -.1)), tapa=lugar('ManoI', (.075, .045, .045), (-6, 48, 0), .82, eng='raiz')), 's', .42), (es + .5, dict(c='emocion', comis=(.9, .9)))],
              # él no lo puede creer; se le tira al cuello
              [(7.0, dict(pelusa=PO)), (7.35, dict(pelusa=lugar('Cabeza', (-.205, 1.215, .150), (0, 40, 14))), 'd', .30), (6.9, dict(mI=mano((-.330, .800, .560), 'raiz', (.2, .4, 1), (.9, 0, .1), 'agarra', codo=(-1, -.1, -.1)))), (7.45, dict(tapa=NADA), 's', .2), (7.5, dict(mI=mano((-.230, 1.120, .300), 'raiz', (.2, .9, -.2), (.5, 0, -.8), 'agarra', codo=(-1, -.3, 0)), mD=mano((.180, .840, .300), 'raiz', (-.9, .3, .1), (0, 0, -1), 'puno', codo=(1, -.2, -.3)), c='amor', cab=(2, 10, -12), comis=(1, 1), mira=(0, 0)), 's', .32), (8.4, dict(c='feliz'))],
              pelu((0, dict(pparp=.55, pcab=(24, 0, 0), pceja=-1)), (.7, dict(pcab=(-10, 30, 0))), (1.3, dict(pcab=(-20, 0, 0), pparp=0)), (2.3, dict(pcab=(0, 0, 0), tene=1)), (2.55, dict(tene=0, pparp=1), 's', .1), (pi, dict(pcres=0)), (pi + .8, dict(pcres=1), 'r', .7), (4.1, dict(pparp=0, pcab=(-16, -30, 0), pceja=0)), (es, dict(pcab=(0, -46, 0), pico=1, pceja=-1), 's', .2), (es + .35, dict(pcab=(0, -46, 14), pico=.4)), (es + .6, dict(pfel=1, pceja=0, pico=1, ala=(1.2, 1.2)), 's', .1)), *[[(5.95 + .16*i, dict(pu=(.045 if i % 2 == 0 else 0, 0, 0, 0)), 's', .08)] for i in range(6)], pelu((7.1, dict(vuelo=1)), (7.4, dict(vuelo=0, ala=(.9, .9), pcab=(0, 0, 0)))))
    return dict(K=K, fx=lambda t, C: une(agita(t, (1.62, 1.95, 2.28), C, 'limon'), chorro(t, pi - .05, pi + .85, C, lambda t: C[0].espacio('PeCabeza')[1](C[0].P['PeCabeza'] + V(0, .10, 0)), 'limon', .16, vel=5, s=.7), corazones_(t, 7.45, (-.05, 1.35, .2), 1.6, 5, .36), corazones_(t, es + .7, (0, 1.15, .45), .8, 2, .2) if t < 7.2 else {}))

@clip('Risa_triste', 28, (5, 9, 18), base=PARADA)
def _(M):
    cr, ri, ab = M; HU = lambda l, x, y, z, r=0: ld(l, mano((x, y, z), 'raiz', (-.9, .1, .3), (0, -.2, -1), 'agarra', codo=(1, -.4, -.2)))
    ENT = lugar('raiz', (0, .960, .430), (0, 0, 0), 1.5)
    K = une_k([(0, dict(c='ilusion', comis=(1, 1), largo=.20, hueso=ENT, mD=HU('D', .115, .945, .430), mI=HU('I', .115, .945, .430), cab=(12, 0, 0), mira=(0, -10)))], huele(.25, .8), [(.95, dict(c='amor', cab=(8, 0, 10))), (1.30, dict(c='feliz', boca=30, hueso=lugar('raiz', (0, 1.190, .440), (0, 0, 0), 1.5), mD=HU('D', .115, 1.175, .440), mI=HU('I', .115, 1.175, .440), cab=(4, 0, 0)), 's', .3), (cr - .02, dict(boca=24, hueso=lugar('raiz', (0, 1.215, .420), (0, 0, 0), 1.5))), (cr, dict(boca=6, c='esfuerzo'), 'a', .06), (cr + .001, dict(hueso=NADA), 'p', .001)],
              [(cr - .003, dict(hueso0=NADA, hueso1=NADA), 'p', .001), (cr, dict(hueso0=lugar('raiz', (0, 1.215, .420), (0, 0, 0), 1.5), hueso1=lugar('raiz', (0, 1.215, .420), (0, 0, 0), 1.5)), 'p', .002), (cr + .35, dict(hueso0=lugar('raiz', (-.140, .960, .440), (0, 0, -24), 1.5), hueso1=lugar('raiz', (.140, .960, .440), (0, 0, 24), 1.5), mI=HU('I', .270, .945, .430), mD=HU('D', .270, .945, .430)), 'd', .32), (cr + .08, dict(c='sorpresa', cab=(16, 0, 0), comis=(0, 0), boca=0)), (cr + .6, dict(cab=(20, -16, 0), mira=(-8, -10))), (cr + .95, dict(cab=(20, 16, 0), mira=(8, -10), c='triste')), (ri - .15, dict(cab=(10, 0, 0), mira=(0, 0), c='nervio'))],
              # «je»... y ya no para
              [(ri, dict(boca=14, comis=(.8, .8)), 'd', .06), (ri + .16, dict(boca=2)), (ri + .42, dict(boca=18, comis=(1, 1)), 'd', .06), (ri + .58, dict(boca=2)), (ri + .8, dict(boca=30, c='riepena', comis=(1, 1), risa=1, cab=(-6, 0, 6)), 'd', .1)], *[[(ri + 1.0 + .17*i, dict(cadg=(6 + 5*(i % 2), 0, 3*(-1)**i), pec=(10 + 6*(i % 2), 0, 0), cab=(-4 + 12*(i % 2), 0, 8*(-1)**i)), 's', .16)] for i in range(9)],
              [(5.4, dict(c='llora', risa=.4, comis=(-.4, -.4), boca=18)), (5.7, dict(risa=0, boca=8, comis=(-1, -1), cab=(26, 0, 0), pec=(18, 0, 0), cresta=-1, cadg=(10, 0, 0)), 's', .4), (5.9, dict(ore=((20, 30), (20, 30))))],
              # Pelusa le hace cariño con el ala
              [(ab + .3, dict(c='triste', boca=0)), (6.9, dict(c='emocion', cab=(6, -24, -10), comis=(.4, .4), ore=((0, 0), (0, 0)))), (7.5, dict(hueso0=lugar('raiz', (-.140, .960, .440), (0, 0, -24), 1.5), hueso1=lugar('raiz', (.140, .960, .440), (0, 0, 24), 1.5), mI=HU('I', .270, .945, .430), mD=HU('D', .270, .945, .430))), (7.95, dict(hueso0=lugar('raiz', (-.026, .980, .330), (0, 0, -60), 1.5), hueso1=lugar('raiz', (.040, .980, .345), (0, 0, 62), 1.5), mI=mano((-.060, .950, .370), 'raiz', (.8, .5, 0), (0, 0, -1), 'agarra', codo=(-1, -.4, -.1)), mD=mano((.070, .950, .370), 'raiz', (-.8, .5, 0), (0, 0, -1), 'agarra', codo=(1, -.4, -.1)), c='sereno', comis=(.9, .9), cab=(10, -10, -12), cresta=-.2, pec=(14, 0, 0)), 's', .42)],
              pelu((.4, dict(pcab=(20, 40, 0))), (cr, dict(pcab=(0, 30, 0), pceja=-1), 'd', .06), (ri + .8, dict(pcab=(0, 40, 14))), (5.6, dict(pcab=(16, 50, 0), pparp=.4)), (ab, dict(ala=(0, 1.2), pcab=(10, 56, 0)), 's', .2), *[(ab + .22*(i + 1), dict(ala=(0, .75 if i % 2 == 0 else 1.2))) for i in range(6)], (7.7, dict(ala=(0, 1.1), pparp=0, pfel=1))))
    return dict(K=K, fx=lambda t, C: une(golpe(3, t, cr, (0, 1.22, .52), 1.0, gy=0), palabra_('FxCrac', t, cr + .01, (0, 2.0, .3), .9, .6, gy=0), lagrimas(t, ri + .7, 7.4, 1.2, 1.5), corazones_(t, 7.9, (-.08, 1.9, .1), 1.2, 3, .3)))

@clip('Recicla', 20, (6, 13), base=PARADA)
def _(M):
    va, ti = M; cu = (.35, .75, 1.15); TX, TZ = .62, .30
    vuela_ = lambda c: (lambda u: (V(-.18 + (TX + .18)*u, 1.30*(1 - u) + .46*u + 1.05*4*u*(1 - u)*.8, .28*(1 - u) + TZ*u), giro(640*u, 0, 200*u), 1.0))(lim((c.q_t - (ti - .62))/.62))
    K = une_k([(0, dict(c='serio', tinta=5))], agita_(cu, 'azul', antes=.2), [(1.55, dict(mI=mano((-.120, 1.330, .330), 'raiz', (.3, .9, .1), (.4, 0, -1), 'agarra', codo=(-1, -.2, 0)), cab=(4, -16, -14), c='alerta', ore=((0, 0), (-10, 14))), 's', .28), (va, dict(c='triste', comis=(-.4, -.4)))], [(2.35, dict(mI=mano((-.470, 1.000, .10), 'raiz', (-.8, .2, .2), (.2, 0, 1), 'agarra', codo=(-1, 0, -.4)), c='aburrido', cab=(0, 0, 0), comis=(0, 0), ore=((0, 0), (0, 0))), 's', .26), (2.6, dict(cab=(4, -30, 0), mira=(-10, -6))), (2.95, dict(c='verguenza', cab=(4, 28, 0), mira=(10, -4), comis=(.4, .4)), 's', .24)],
              # al tacho, sin mirar
              [(2.7, dict(tacho=NADAP)), (2.95, dict(tacho=piso_(TX, TZ, -20)), 'r', .22), (3.35, dict(c='orgullo', comis=(1, .6), cab=(-4, -14, 0), mira=(0, 0), mI=mano((-.340, .900, .260), 'raiz', (-.3, .3, 1), (.8, 0, 0), 'agarra', codo=(-1, -.1, -.4)), cad=(0, -.06, 0)), 's', .28), (ti - .62, dict(mI=mano((-.180, 1.380, .260), 'raiz', (.3, 1, .1), (.6, 0, .3), 'abierta', codo=(-1, 0, 0)), cad=(0, .01, 0)), 'a', .20), (ti - .625, dict(lata=None)), (ti - .62, dict(lata=vuela_), 'p', .004), (ti, dict(lata=vuela_)), (ti + .02, dict(lata=NADA), 'p', .01), (ti + .05, dict(c='feliz', comis=(1, 1), cab=(0, 0, 6)))],
              [(4.85, dict(mI=mano((-.300, 1.080, .400), 'raiz', (-.1, .4, 1), (1, .1, 0), 'pulgar', codo=(-1, -.5, -.2)), c='astuto', parp=(0, 1), comis=(1, .6)), 's', .26), (5.3, dict(parp=0)), (5.55, dict(mI=mano((-.300, 1.080, .400), 'raiz', (-.1, .4, 1), (1, .1, 0), 'pulgar', codo=(-1, -.5, -.2)))), (5.85, dict(mI=mano((-.200, .720, -.040), 'raiz', (.3, -.7, -.6), (.6, 0, .3), 'agarra', codo=(-1, 0, -.5)), tw=-10), 's', .26), (5.86, dict(lata=NADA)), (5.88, dict(lata=LATA0, tinta=0), 'p', .01), (6.2, dict(CADERA=0) if False else dict(mI=CADERA_I, tw=0), 's', .3)],
              pelu((1.0, dict(pcab=(0, 40, 0))), (va, dict(pceja=-1, pcab=(10, 40, 0))), (2.4, dict(pceja=1, pcab=(0, 60, 0)), 's', .1), (3.0, dict(pcab=(0, -40, 0), pceja=0)), (ti + .05, dict(pfel=1, ala=(1.1, 1.1)), 's', .08), (ti + .8, dict(ala=(0, 0)))))
    return dict(K=K, fx=lambda t, C: une(agita(t, cu, C, 'azul'), palabra_('FxEpa', t, va, (-.45, 1.95, .1), 1.0, .5, gy=0), palabra_('FxOhoh', t, 2.42, (.0, 2.05, .1), .0), golpe(1, t, ti, (TX, .50, TZ + .05), .8, gy=0), palabra_('FxClic', t, ti + .01, (TX, .95, TZ), .0), onda('acelerada', t, ti, TX, TZ, .5)))

@clip('Baila_loop', 8, base=PARADA)
def _(M):
    T = 8*B
    def ex(t, q):          # rodilla arriba en cada contratiempo, codos que cruzan
        w = t/(2*B); k = int(w) % 2; u = w % 1.0; up = math.sin(math.pi*u)**1.3; s = 1 if k == 0 else -1; a = TAU*t/(4*B); b = TAU*t/(2*B); l, o = ('D', 'I') if s > 0 else ('I', 'D')
        P = {'p' + l: [(1.0, pata((s*(.13), .222 + .20*up, .02 + .20*up), (0, -.35*up, 1), (0, -1, -.2*up)) if up > .02 else pie(s*.13, 0, s*12))], 'p' + o: [(1.0, pie(-s*.13, -.02, -s*12, 26*up))]}
        return dict(P, **{'+cad': (.035*math.sin(a + .4), -.05 + .05*up, 0), '+cadg': (6 + 8*up, 0, -6*s*up), '+tw': 22*math.sin(a + .2), '+pec': (6 - 6*up, 0, 0), '+cab': (8*math.cos(b), 0, 7*math.sin(a)), 'mD': [(1.0, mano((.27 - .10*math.sin(a), .90 + .10*math.cos(a), .20 + .12*math.sin(a)), 'raiz', (-.3, .6, .6), (-1, 0, 0), 'puno', codo=(1, .1, -.5)))], 'mI': [(1.0, mano((-.27 - .10*math.sin(a), .90 - .10*math.cos(a), .20 - .12*math.sin(a)), 'raiz', (.3, .6, .6), (1, 0, 0), 'agarra', codo=(-1, .1, -.5)))], 'cola': (.3, .9*math.sin(b)), 'cresta': .3 + .15*math.cos(b), 'pu': (.03*up, 0, 20*math.sin(a), 0), 'ala': (.5 + .5*math.sin(a), .5 - .5*math.sin(a)), 'pcab': (0, 0, 14*math.sin(a))})
    return dict(K=[(0, dict(c='feliz', comis=(1, 1), boca=12, largo=.26, pfel=1))], extra=ex, vive=0)

@clip('Bloqueo', 8, (1,), base=None)
def _(M):
    b = M[0]; CR_ = np.column_stack([Y, Z, X]); CR = lugar('raiz', (0, .960, .610), CR_); MD, MI = mano((.250, .865, .560), 'raiz', (-.2, .9, .2), (0, .1, 1), 'agarra', codo=(1, -.4, -.2)), mano((-.250, .865, .560), 'raiz', (.2, .9, .2), (0, .1, 1), 'agarra', codo=(-1, -.4, -.2))
    return dict(K=une_k([(0, dict(c='alerta')), (.02, dict(tabla=None)), (.22, dict(tabla=CR, mD=MD, mI=MI, tw=0, cad=(0, -.10, -.02), cab=(14, 0, 0), c='esfuerzo', parp=1, ore=((40, 0), (40, 0))), 'd', .18), (b + .06, dict(raiz=(0, 0, -.10)), 'd', .07), (.65, dict(parp=0, c='sorpresa', cab=(-4, 0, 0), ore=((0, 0), (0, 0)))),
                 # lo primero: ver si se rayó el cartel
                 (1.05, dict(tabla=lugar('raiz', (.0, .930, .590), rx(math.radians(24)) @ ry(math.pi) @ CR_), cab=(22, 0, 0), mira=(0, -14), c='miedo', cad=(0, -.03, 0)), 's', .28), (1.55, dict(c='enojo', mira=(0, 0), cab=(0, 0, 0))), (1.6, dict(tabla=lugar('raiz', (.0, .930, .500), rx(math.radians(24)) @ ry(math.pi) @ CR_))), (1.95, dict(tabla=None), 's', .32)], VUELVE(2.4, .4, c='serio', comis=(.4, .4)), SE_TAPA(.18), NADA_P(.9)), fx=lambda t, C: une(golpe(0, t, b, (0, 1.0, .56), 1.2, gy=0), palabra_('FxToc', t, b + .01, (0, 1.95, .3), .9, .5, gy=0)))
@clip('Golpe', 2.4)
def _(M): return dict(K=[(0, dict(c='serio')), (.05, dict(c='dolor', cab=(-18, 18, 0), pec=(-2, 0, 0), raiz=(0, 0, -.05), tw=22, ore=((44, 0), (44, 0)), cresta=.4, pu=(.04, 0, 0, 0), ala=(1, 1)), 'd', .05), (.28, dict(c='enojo', pu=(0, 0, 0, 0), ala=(0, 0))), (.76, dict(c='serio', cab=(4, 0, 0), pec=(12, 0, 0), raiz=(0, 0, 0), tw=10, ore=((0, 0), (0, 0)), cresta=0), 's', .38)], fx=lambda t, C: golpe(0, t, .03, (-.12, 1.20, .40), .9, gy=0))
@clip('Golpe_fuerte', 12, (.15, 2))
def _(M):
    h, s0 = M
    K = une_k([(0, dict(c='serio')), (.06, dict(c='dolor', cab=(-32, 18, 0), pec=(-14, 0, 0), cin=(-4, 0, 0), boca=20, ore=((50, 0), (50, 0)), cresta=.6), 'd', .06), (.34, dict(raiz=(0, .22, -.30), gir=(-26, 0, 0), pD=pata((.18, .24, .26), (.1, .5, 1)), pI=pata((-.17, .18, .28), (-.1, .4, 1)), mD=mano((.46, 1.12, .26), 'raiz', (.3, .4, 1), (0, -1, 0), 'puno'), mI=mano((-.46, 1.08, .26), 'raiz', (-.3, .4, 1), (0, -1, 0), 'agarra'), tw=0), 'd', .28), (s0, dict(sentada(0, -.55), boca=0, c='dolor', parp=1, cab=(18, 0, 0), mD=mano((.340, .040, -.72), 'mundo', (.3, -.1, -1), (0, -1, 0), 'puno', codo=(1, .1, -.4)), mI=mano((-.340, .040, -.72), 'mundo', (-.3, -.1, -1), (0, -1, 0), 'agarra', codo=(-1, .1, -.4))), 'a', .28), (s0 + .32, dict(c='mareo', parp=0, cresta=-.5, cab=(6, 0, 12)), 's', .2), (1.4, dict(cab=(6, 0, -14)))],
              # se ríe: le dolió, pero le dio risa
              [(1.75, dict(c='riepena', comis=(1, 1), cab=(-4, 0, 4)))], risa_(1.85, .7, 22), [(2.75, dict(c='enojo', cresta=1))], VUELVE(3.25, .46, 0, -.30), [(3.92, dict(hi(0, 0), c='serio', cresta=0, comis=(.4, .4)), 's', .4)], [(.08, dict(pelusa=None)), (.2, dict(pelusa=PE_VUELA(lambda t: ks(t, (0, V(-.21, 1.21, 0)), (.5, V(-.55, 1.75, .1), 'd'), (1.6, V(-.60, 1.35, -.2)), (2.8, V(-.55, 1.5, -.1)), (3.3, V(-.21, 1.21, -.30)), (4.0, V(-.21, 1.21, 0))))), 's', .1), (3.6, dict(pelusa=None), 's', .3), (.1, dict(vuelo=0)), (.2, dict(vuelo=1, pceja=-1), 's', .08), (3.3, dict(vuelo=1)), (3.5, dict(vuelo=0, pceja=0))])
    return dict(K=K, fx=lambda t, C: une(golpe(0, t, h, (0, 1.20, .42), 1.6, gy=0), onda('danio', t, s0, 0, -.55, 1.0), mareado(t, s0 + .3, 1.7, 'Cabeza', (0, 1.80, 0), .24), plumas(t, .1, (-.3, 1.4, .1))))
@clip('Aturdido_loop', 4, base=PARADA)
def _(M):
    T = 4*B
    def ex(t, q): a = TAU*t/T; return {'+cadg': (6*math.sin(a), 0, 7*math.cos(a)), '+pec': (4*math.sin(a + .6), 0, 5*math.cos(a + .6)), '+cab': (9*math.sin(a + 1.2), 0, 13*math.cos(a + 1.2)), '+cad': (.030*math.cos(a), 0, .020*math.sin(a)), 'pcab': (0, 0, 24*math.sin(a)), 'pu': (0, 0, 0, 14*math.cos(a)), 'mD': [(1.0, libre_('D', .36, .60 + .02*math.sin(a), .10 + .05*math.sin(a), 'puno'))], 'mI': [(1.0, libre_('I', .36, .60 + .02*math.cos(a), .16 + .05*math.cos(a)))], 'cola': (-.25, .8*math.sin(a)), 'cresta': -.55 + .2*math.sin(a)}
    def gira(t, C):
        o = {}
        for i in range(5): a = TAU*(t/T + i/5); o[f'FxGiro{i}'] = dict(p=V(math.sin(a)*.27, 1.84 + .022*math.sin(TAU*t/T*2 + i*2), math.cos(a)*.27), en='Cabeza', gira=False, g=(0, 0, t*TAU/T*57.3 + 40*i), s=1.2)
        return o
    return dict(K=[(0, dict(c='mareo', cad=(0, -.05, 0), cadg=(8, 0, 0), boca=12, lengua=1, ore=((30, 24), (30, 24)), pceja=-1))], extra=ex, fx=gira, vive=0)
@clip('Duerme_loop', 16, base=PARADA)
def _(M):
    T = 16*B; AC = dict(raiz=(0, -.42, 0), gir=(-90, 0, 0), cad=(0, 0, 0), cadg=(0, 0, 0), cin=(0, 0, 0), pec=(4, 0, 0), cae=1, bota=0, flojo=0, cab=(24, 24, 0), pD=pata((.20, .16, .05), (.45, .1, 1), (0, -1, 0), rod=(.4, .2, 1)), pI=pata((-.22, .34, .18), (-.2, -.5, 1), (0, -1, -.4), rod=(-.2, .8, 1)), mI=mano((-.44, .92, .00), 'raiz', (-.8, .5, 0), (0, 0, 1), 'agarra', codo=(-1, -.2, .1)), mD=mano((.120, .860, .300), 'raiz', (-.8, .1, 0), (0, 0, -1), 'puno', codo=(1, -.2, .1)))
    def ex(t, q): a = TAU*t/(T/2); r = math.sin(a); ri = pulso(t, 3.0, 3.1, 3.7, 3.85); pa = pulso(t, 1.0, 1.1, 1.8, 1.95); return {'+aire': 2.2*r, '+pec': (-2.6*r, 0, 0), '+cab': (2.0*math.sin(a - .4), 0, 0), 'cach': (.92 + .20*max(0, -math.cos(a)),)*2, 'boca': 5 + 8*max(0, r) + 8*ri, 'risa': .6*ri, 'comis': (.5 + .5*ri,)*2, 'lengua': .8, 'pcab': (18 + 6*r, 0, 0), 'pu': (.010*r, 0, 0, 0), 'pI': [(1.0, pata((-.22, .34 + .02*pa*math.sin(t*46), .18 + .05*pa*math.sin(t*46)), (-.2, -.5, 1), (0, -1, -.4), rod=(-.2, .8, 1)))], 'cola': (0, .3*math.sin(a))}
    return dict(K=[(0, dict(AC, c='sereno', tabla=lugar('piso', (.0, .16, -1.02), (0, 90, 0)), cresta=-.7, pelusa=lugar('Pecho', (-.02, .90, .150), (90, 0, 0), eng='Pecho'), pparp=1, pceja=-.4, largo=.60, libre=0, candado=lugar('piso', (.50, .050, -.36))))], extra=ex, vive=0, fx=lambda t, C: zetas_(t, T, (.10, .80, -.70)))
@clip('Victoria', 24, (2, 4, 6, 10, 16), base=PARADA)
def _(M):
    a, b, c_, pe, se = M; SALTO = lambda t, y, yaw=0: [(t - .40, dict(cad=(0, -.14, 0), cadg=(16, 0, 0), raiz=(0, 0, 0)), 's', .2), (t - .20, dict(raiz=(0, y, 0), gir=(0, yaw, 0), cad=(0, .02, 0), cadg=(0, 0, 0), pec=(-4, 0, 0), cab=(-14, 0, 0), pD=pata((.15, .32, -.08), (.1, -.7, .5), (0, -.5, -1)), pI=pata((-.15, .38, -.10), (-.1, -.7, .5), (0, -.5, -1)), mD=alto_('D'), mI=alto_('I'), boca=28), 'd', .18), (t, dict(raiz=(0, 0, 0), pD=pie(.155, .02, 14), pI=pie(-.155, -.01, -14), cad=(0, -.11, 0), cadg=(14, 0, 0), cab=(8, 0, 0), mD=mano((.36, 1.04, .14), 'raiz', (.1, 1, 0), (0, 0, 1), 'puno', codo=(1, .1, -.3)), mI=mano((-.36, 1.04, .14), 'raiz', (-.1, 1, 0), (0, 0, 1), 'agarra', codo=(-1, .1, -.3)), boca=10), 'a', .17)]
    K = une_k([(0, dict(c='ilusion', comis=(1, 1), largo=.24, cresta=1))], SALTO(a, .30, 18), SALTO(b, .42, -18), SALTO(c_, .55, 0), [(1.0, dict(c='loca'))],
              # levanta a Pelusa como una copa
              [(2.35, dict(PARADA, c='alerta', cab=(0, -30, 0), boca=0, gir=(0, 0, 0), mI=mano((-.330, 1.200, .100), 'raiz', (.3, .6, .2), (.4, .8, 0), 'agarra', codo=(-1, -.2, -.2))), 's', .3), (2.4, dict(pelusa=None)), (2.72, dict(pelusa=lugar('raiz', (0, 1.240, .400), (0, 0, 0)), mD=mano((.080, 1.180, .400), 'raiz', (-.3, .8, .2), (-.9, .2, 0), 'agarra', codo=(1, -.4, -.1)), mI=mano((-.080, 1.180, .400), 'raiz', (.3, .8, .2), (.9, .2, 0), 'agarra', codo=(-1, -.4, -.1)), cab=(4, 0, 0), c='tierno'), 's', .3), (pe, dict(pelusa=lugar('raiz', (0, 1.900, .120), (0, 0, 0)), mD=mano((.120, 1.800, .120), 'raiz', (-.3, .8, 0), (-.9, .2, 0), 'agarra', codo=(1, .3, 0)), mI=mano((-.120, 1.800, .120), 'raiz', (.3, .8, 0), (.9, .2, 0), 'agarra', codo=(-1, .3, 0)), cab=(-26, 0, 0), mira=(0, 8), c='emocion', comis=(1, 1), cad=(0, .01, 0), pD=pie(.155, .02, 14, 26), pI=pie(-.155, -.01, -14, 26)), 'd', .32)], *[[(3.7 + .25*i, dict(tw=14*(-1)**i, cadg=(4, 0, 4*(-1)**i)), 's', .24)] for i in range(4)],
              # lo devuelve y hace una reverencia con la falda
              [(4.6, dict(pelusa=lugar('raiz', (0, 1.900, .120), (0, 0, 0)))), (4.95, dict(pelusa=None, pD=pie(.155, .02, 14), pI=pie(-.155, -.01, -14), mD=dict(libre_('D', .33, .66, .10, 'puno'), arco=(.30, 0, .16)), mI=mano((-.30, 1.10, .14), 'raiz', (.2, .8, 0), (.6, .4, 0), 'agarra', codo=(-1, -.2, -.3), arco=(-.16, 0, .16)), cab=(0, -16, 0), mira=(0, 0), tw=0), 's', .34), (se, dict(pI=pie(.080, -.260, -30, 30, arco=.06), cad=(0, -.17, 0), cadg=(20, 0, 0), pec=(14, 0, 0), cab=(18, 0, 0), mD=mano((.270, .660, .080), 'raiz', (.5, -.6, .3), (-.8, 0, .2), 'pinza', codo=(1, .2, -.4)), mI=mano((-.270, .660, .080), 'raiz', (-.5, -.6, .3), (.8, 0, .2), 'agarra', codo=(-1, .2, -.4)), c='sereno', comis=(1, 1)), 's', .34)], [(6.0, dict(c='alerta', cab=(-10, 0, 8), parp=(0, 1))), (6.35, dict(parp=0))], [(6.75, dict(PARADA, c='feliz', comis=(1, 1), cab=(0, 0, 0)), 's', .32)], risa_(6.8, .9, 26), [(6.9, dict(mI=alto_('I', .36, 1.42, .10)), 's', .24)],
              pelu((a - .3, dict(vuelo=1, pfel=1)), (c_, dict(vuelo=0)), (2.8, dict(pfel=0, pceja=-1)), (pe, dict(pfel=1, pceja=0, ala=(1.5, 1.5), pico=1), 's', .1), (4.7, dict(ala=(0, 0), pico=0)), (se, dict(pcab=(30, 0, 0))), (6.2, dict(pcab=(0, 0, 0)))))
    return dict(K=K, fx=lambda t, C: une(*[onda(e, t, q, 0, 0, 1.2) if q <= t < q + .45 else {} for q, e in ((a, 'aterrorizado'), (b, 'acelerada'), (c_, 'aterrorizado'))], estalla(4, t, pe, (0, 1.95, .1), 1.8, gy=0, piso=False), corazones_(t, pe + .3, (0, 2.05, .2), 1.2, 4, .5)))
CAIDA = dict(raiz=(0, -.42, -.34), gir=(-90, 0, 0), cad=(0, 0, 0), cadg=(0, 0, 0), pec=(0, 0, 0), cin=(0, 0, 0), tw=0, cab=(6, 30, 0), flojo=0, cae=1, bota=0, mD=mano((.56, .96, -.10), 'raiz', (.8, .4, 0), (0, 0, 1), 'floja', codo=(1, -.2, -.3)), mI=mano((-.56, .86, -.10), 'raiz', (-.8, .2, 0), (0, 0, 1), 'agarra', codo=(-1, -.2, -.3)), pD=pata((.22, .16, -.10), (.55, .05, 1), (0, -1, 0), rod=(.5, .2, 1)), pI=pata((-.20, .19, -.08), (-.45, .05, 1), (0, -1, 0), rod=(-.4, .2, 1)))
@clip('Muerte', 24, (.15, 7, 10.5), base=None)
def _(M):
    h, av, ca = M; AV = piso_(.44, .30, -8)
    K = une_k([(0, dict(c='serio')), (.07, dict(c='dolor', cab=(-28, 16, 0), pec=(-8, 0, 0), boca=18, cresta=.6), 'd', .07), (.55, dict(hi(0, -.12), cad=(0, -.07, 0), cadg=(8, 0, 8), cab=(10, 0, -10), c='mareo', boca=4), 's', .3), (1.0, dict(cad=(0, -.05, 0), cadg=(6, 0, -7), cab=(6, 0, 10)), 's', .36)],
              # un momento: falta avisar
              [(1.40, dict(c='alerta', cadg=(8, 0, 0), cab=(0, 0, 0), boca=0, mI=mano((-.280, 1.300, .300), 'raiz', (0, 1, .1), (0, 0, 1), 'agarra', codo=(-1, -.4, -.2))), 's', .26), (1.75, dict(mD=mano((.260, .760, -.180), 'raiz', (.1, -.4, -1), (-1, 0, 0), 'puno', codo=(1, 0, -.6)), tw=-20), 's', .24), (1.78, dict(aviso=NADAP)), (2.02, dict(aviso=lugar('raiz', (.34, .62, .34), (0, 0, 14), .8), mD=mano((.340, .860, .320), 'raiz', (-.1, .3, 1), (-1, 0, 0), 'agarra', codo=(1, -.2, -.4)), tw=14), 's', .20), (av, dict(aviso=AV, mD=mano((.400, .640, .300), 'raiz', (-.1, -.3, 1), (-1, 0, 0), 'agarra', codo=(1, 0, -.4)), cad=(0, -.12, .03), cadg=(22, 0, 0)), 'a', .20), (2.75, dict(cad=(0, -.04, 0), cadg=(6, 0, 0), pec=(6, 0, 0), cab=(0, 12, 0), c='orgullo', comis=(1, 1), mD=SUELTA_D, mI=LATA_I, tw=0), 's', .3), (3.05, dict(c='sereno'))],
              # ahora sí
              [(ca - .36, dict(cae=0, gir=(0, 0, 0), raiz=(0, 0, -.12)), 'l'), (ca - .02, dict(gir=(-90, 0, 0), raiz=CAIDA['raiz'], pD=CAIDA['pD'], pI=CAIDA['pI']), 'a', .33), (ca, dict({k: v for k, v in CAIDA.items() if k not in ('raiz', 'gir', 'pD', 'pI', 'cae', 'bota')}), 'a', .34), (ca - .02, dict(cae=1), 's', .10), (ca + .02, dict(bota=0), 'l', .02), (ca + .11, dict(bota=.06), 'd', .08), (ca + .23, dict(bota=0), 'a', .1), (ca + .02, dict(c='equis', cresta=-1, boca=12, lengua=1, comis=(.6, .6)), 's', .1)],
              # Pelusa cuida el cartel
              [(ca - .40, dict(pelusa=None)), (ca - .1, dict(pelusa=PE_VUELA(lambda t: ks(t, (ca - .4, V(-.21, 1.2, -.12)), (ca + .3, V(-.35, 1.45, .10), 'd'), (4.6, V(-.10, 1.25, .40)), (5.2, V(.44, .556, .296)), (8, V(.44, .556, .296))))), 's', .2), (ca - .35, dict(vuelo=0)), (ca - .2, dict(vuelo=1, pceja=-1), 's', .1), (5.05, dict(vuelo=1)), (5.25, dict(vuelo=0, pcab=(0, 0, 0))), (5.7, dict(pcab=(20, -50, 0), pparp=.5)), (6.6, dict(pcab=(34, 0, 0), pparp=1)), (7.9, dict(pcab=(34, 0, 0)))])
    return dict(K=K, fx=lambda t, C: une(golpe(0, t, h, (0, 1.20, .42), 1.6, gy=0), mareado(t, .5, 1.35, 'Cabeza', (0, 1.80, 0), .22), palabra_('FxAlerta', t, 1.30, (0, 2.0, .1), .9, .4, gy=0), onda('acelerada', t, av, .44, .30, .5), onda('danio', t, ca, 0, -.75, 1.1), plumas(t, ca - .1, (-.3, 1.3, 0))))
@clip('Derrotado_loop', 8)
def _(M):
    T = 8*B
    def ex(t, q): a = TAU*t/T; return {'+aire': 1.2*math.sin(a), 'pcab': (30 + 4*math.sin(a), 0, 6*math.sin(a)), 'pu': (.004*math.sin(a), 0, 0, 0)}
    return dict(K=[(0, dict(CAIDA, c='equis', cresta=-1, boca=12, lengua=1, comis=(.6, .6), aviso=piso_(.44, .30, -8), pelusa=lugar('piso', (.44, .556, .296), (0, -20, 0)), pparp=1, pceja=-1, libre=0, largo=.60, candado=lugar('piso', (.86, .050, -.72))))], extra=ex, vive=0)
@clip('Saludo', 12, (4, 7), base=PARADA)
def _(M):
    a, b = M; cu = (.35, .68, 1.01); GO = lambda t, dy=0: mano((-.140, 1.200 + dy, .560), 'raiz', (.1, .5, 1), (.9, 0, .3), 'agarra', codo=(-1, -.4, -.2))
    K = une_k([(0, dict(c='astuto', comis=(1, .4)))], agita_(cu, 'limon', antes=.2), [(a - .02, dict(mI=GO(a), cad=(0, -.05, .02), cadg=(12, 0, 0), cab=(-2, 0, 6), c='concentra', lengua=.7, boca=5), 's', .2), (a + .3, dict(mI=GO(a, .05))), (a + .6, dict(mI=GO(a, -.05))), (a + .9, dict(mI=GO(a, .03)))], [(b, dict(PARADA, mI=mano((-.330, 1.340, .240), 'raiz', (-.1, 1, .1), (0, 0, 1), 'agarra', codo=(-1, -.3, -.2)), c='feliz', comis=(1, 1), lengua=0, cab=(0, 0, 8), cresta=1), 's', .3)], risa_(b + .05, .8, 26), *[[(b + .2 + .18*i, dict(mI=mano((-.330 - .05*(-1)**i, 1.340, .240), 'raiz', (-.3*(-1)**i, 1, .1), (0, 0, 1), 'agarra', codo=(-1, -.3, -.2))), 's', .17)] for i in range(6)], [(3.6, dict(c='astuto', parp=(0, 1), cab=(0, 0, 14), comis=(1, .7)), 's', .12), (3.95, dict(parp=0))], pelu((.8, dict(pcab=(0, 30, 0))), (b, dict(pfel=1, ala=(1.2, 1.2)), 's', .1)), *[[(b + .2 + .16*i, dict(ala=(1.2, .7 if i % 2 else 1.4)), 's', .15)] for i in range(7)])
    return dict(K=K, fx=lambda t, C: une(agita(t, cu, C, 'limon'), chorro(t, a, a + .95, C, (0, 1.24, 1.7), 'limon', 1.0), palabra_('FxJaja', t, b, (0, 2.12, .2), 1.3, 1.6, gy=0, tiembla=.012), corazones_(t, b + .2, (0, 1.95, .2), 1.3, 4, .5)))

# ------------------------------------------------------------------------------ armar
def recluta():
    """El rival de práctica, con antiparras de pintor: ya sabe quién firma hoy."""
    import recluta as Q; m = Q.construir(); H, N = rgb('#c8f02e'), rgb('#2a2433')
    for s, l in ((1, 'D'), (-1, 'I')): c = Q.cara_(s*22, 34, .014); n = uni(c - Q.HC); m.tubo([c + (uni(np.cross(Y, n))*math.cos(a) + uni(np.cross(n, uni(np.cross(Y, n))))*math.sin(a))*.040 for a in np.linspace(0, TAU, 13)], [.010]*13, H, 'Tela', n=5, tapas=(False, False)); m.gema(c + n*.002, n, .034, .008, rgb('#6fa3d8'), 'Tela', n=10)
    [m.tubo([Q.cara_(s*a, e, .012) for a, e in ((38, 34), (60, 32), (86, 30))], [.010]*3, N, 'Tela', n=5) for s in (1, -1)]
    return Q.montar(m)
def clips(solo=None):
    out = []
    for n, (T, f, b) in CLIPS.items():
        if solo and n not in solo: continue
        d = f(MARCAS[n]); ex = d.get('extra'); p = actuar(L, d['K'], ex, d.get('fx'), d.get('base', b), pestañea=d.get('pest', ()), vive=d.get('vive', 1.0)); out.append(Clip(n, T, p))
    return out
def todos(solo=None): import punk_ataques as A; return clips(solo) + A.clips(solo)
def animar(m, solo=None):
    mr = recluta(); hornear(m, mr, todos(solo)); return mr
def estados():
    """Los segundos en que pega cada cosa, para el video y el sonido."""
    from punk_ataques import IMP; import punk_ataques2; return dict(MARCAS, **IMP)
