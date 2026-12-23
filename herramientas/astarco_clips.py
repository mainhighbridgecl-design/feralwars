"""Lo que hacen Astarco y Saeta: 31 animaciones. Las 23 de vida se llaman igual que las de las otras mascotas, para que el juego las maneje a todas igual; las otras 8 son
suyas: flecha (el ataque básico), abanico, lluvia, brinco, marca, primavera, estornudo y reverencia.

Cómo actúan: él es elegante y lo sabe: pisa alto, saluda, se desmaya con estilo. Ella manda: no se despeina, mueve la cabeza a tirones como todos los pájaros y la deja quieta en
el aire mientras él camina. Para disparar, Saeta muerde la cuerda y la pluma, se echa para atrás con todo el cuerpo y suelta; él agacha la frente para que la flecha salga derecha.

Uso: python3 herramientas/astarco_clips.py [salida.glb [clip,clip [detalle]]]     (por defecto juego3d/mascotas/astarco/Astarco.glb)
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
from gestos import *
import astarco as C
from astarco import TAU, X, Y, Z

FPS = 30; REP = {h: C.final(h, p) for h, (p, _) in C.H.items()}; s_ = math.sin; cos = math.cos
DURA = dict(idle=4.0, vigilancia=3.2, caminar=1.0, correr=.54, sprint=.46, salto=1.1, recibir_golpe=.7, ko=2.0, levantarse=1.8, aturdido=1.6, recuperar_aturdimiento=1.0, olfatear=1.6, recoger=1.1, victoria=2.4, alegria=2.2,
            enojo=2.0, miedo=2.2, tristeza=2.4, curiosidad=2.2, sorpresa=1.3, dormir=3.2, despertar=1.8, afecto=2.2, flecha=.9, abanico=1.5, lluvia=2.6, brinco=1.5, marca=1.9, primavera=3.6, estornudo=2.4, reverencia=2.4)
BUCLES = {'idle', 'caminar', 'correr', 'sprint', 'aturdido', 'dormir'}
BR, BL, MR, ML = 'Brazo_R', 'Brazo_L', 'Muslo_R', 'Muslo_L'; CUATRO = (BR, BL, MR, ML)

# ------------------------------------------------------------------ el arco: todo medido en la cabeza, ya acomodada
POSA = C.final('Garza', C.PO); CU0 = REP['Cuerda']; ALZA = math.radians(27); D0 = V(0, s_(ALZA), cos(ALZA)); TIRO = .235          # hacia dónde sale la flecha con la cabeza derecha, y cuánto se estira la cuerda
PICO = C.final('G_Cabeza', C.g(0, .2585, .204))          # la punta del pico de Saeta
def _g2(n): return (REP[n] if isinstance(n, str) else n) - POSA
_b0, _c1, _c2, _hc, _pi = (_g2(n) for n in ('Garza', 'G_Cuello_1', 'G_Cuello_2', 'G_Cabeza', PICO))
def _punta_pico(a, sube=0.0):
    """Dónde queda el pico (en la cabeza de él, desde donde ella pisa) con el cuerpo, los dos tramos del cuello y la cabeza inclinados a[0..3] (radianes)."""
    R = lambda q, v: V(0, v[1]*cos(q) - v[2]*s_(q), v[1]*s_(q) + v[2]*cos(q)); q0, q1, q2, q3 = a[0], a[0] + a[1], a[0] + a[1] + a[2], a[0] + a[1] + a[2] + a[3]
    p = R(q0, _b0 + V(0, sube, 0)); p = p + R(q0, _c1 - _b0); p = p + R(q1, _c2 - _c1); p = p + R(q2, _hc - _c2); return p + R(q3, _pi - _hc), q3
def muerde(T, dir_, pref, sube=0.0):
    """Los cuatro giros con los que el pico llega a T apuntando hacia dir_ (radianes hacia abajo), lo más parecido posible a pref."""
    a = np.array(pref, float); W = np.array((40., 40., 2.2)); L = np.array((1.10, .30, .30, .40))
    def f(a): p, q = _punta_pico(a, sube); return np.concatenate([((p - T)[1:])*W[:2], [(q - dir_)*W[2]], (a - pref)*L])
    for _ in range(9):
        r = f(a); J = np.stack([(f(a + h) - r)/1e-4 for h in np.eye(4)*1e-4], 1); a = a - np.linalg.lstsq(J, r, rcond=None)[0].clip(-.6, .6)
    return a

def nada(): return dict(tor=[0, 0, 0], gir=[0, 0, 0], cad=[0, 0, 0], pec=[0, 0, 0], cue=[0, 0, 0], cab=[0, 0, 0], ojo=[0, 0], bizco=7.0, par=[.82, .96], parL=None, ladeo=0.0, ceja=[0.0, 0.0], cejaL=None, boca=0.0, len=0.0, lam=0.0, nar=0.0, ore=[0.0, 0.0], org=[0.0, 0.0], inf=0.0, cola=0.0, col=0.0,
                        pies={}, aire={}, raiz=None, cuelgan=0.0, arc=0.0, apunta=None, quieta=0.0,
                        ggir=[0, 0, 0], gtor=[0, 0, 0], gcue=[0, 0, 0], gcab=[0, 0, 0], gbal=.70, gfijo=.75, gpar=.30, gpic=0.0, gala=0.0, galz=0.0, galf=0.0, galy=0.0, gcop=0.0, gcola=0.0, gpata=0.0, gw=None, gvue=0.0, muer=0.0, tira=0.0, fle=0.0, vib=0.0, tapa=0.0)
"""Él. tor: corre el cuerpo · gir/cad/pec/cue/cab: grados (cabecea, gira, ladea) · ojo: (a su derecha, arriba) · par: párpados (arriba, abajo), 1 abierto · ladeo: enojo · ceja: (sube, enojo) · boca: grados · len, lam: lengua · nar: olfatea ·
ore: orejas adelante (+) o caídas (-) · org: orejas que se dan vuelta a escuchar · inf: respira · cola: sube, col: al lado · pies: corrimiento de cada pata (x, y, z, punta abajo, caña doblada) · aire: pata en el aire (cuánto, lugar desde el hombro, giro de la caña, punta) ·
raiz: (giro, lugar) de todo · cuelgan: patas sueltas · arc: las astas se doblan · apunta: (cuánto, hacia arriba en grados) la flecha sale derecha · quieta: cuánto se queda quieta la cabeza aunque el cuerpo se mueva.
Saeta. ggir: el cuerpo, inclinado desde los pies · gtor: lo corre · gcue, gcab: cuello y cabeza · gbal: cuánto se mantiene derecha aunque él ladee la cabeza · gfijo: lo mismo para su cabeza · gpar: ojos (1 abiertos, 0 severos, -1 cerrados) · gpic: pico, grados ·
gala: alas abiertas, galz: hacia arriba, galf: quebradas, galy: hacia atrás · gcop: copete · gpata: una pata guardada · gw: (cuánto, lugar en el mundo, giro) fuera de su lugar · gvue: vuela, las patas atrás ·
muer: cuánto tiene la cuerda en el pico, tira: cuánto la estira · fle: la flecha puesta · vib: la cuerda tiembla · tapa: se tapa los ojos con el ala"""
_PZ = dict(h=.0598, d=.080, a=.012)
def pisa(q):          # la pezuña gira sobre la punta (q > 0) o sobre el talón: cuánto se corre el menudillo
    h, d, a = _PZ['h'], _PZ['d'], _PZ['a']; return (h*(cos(q) - 1) + d*s_(q), h*s_(q) + d*(1 - cos(q))) if q > 0 else (h*(cos(q) - 1) - a*s_(q), h*s_(q) + a*(cos(q) - 1))
def trote(v, t, T, apoya, zan, alto, fases, dobla=62):
    for h, f in fases.items():
        z, y, p, ap = paso(t/T + f, apoya, zan, alto); dy, dz = pisa(math.radians(p)); u = ((t/T + f) % 1.0 - apoya)/(1 - apoya); do = dobla*max(0, s_(math.pi*min(1, max(0, u)*1.12)))*(1 - ap)*(1 if h[0] == 'B' else .62); v['pies'][h] = (0, y + dy, z + dz, p + .45*do, do)
def erguido(v, a, g=52, extra=0.0):          # en dos patas: a de 0 a 1, girando sobre las ancas
    r = math.radians(g*a); pv = V(0, .47, -.27); c = V(0, REP['Cuerpo'][1], REP['Cuerpo'][2]); q = rx(-r) @ (c - pv) + pv - c; v['tor'] = [v['tor'][0], v['tor'][1] + q[1] + extra*a, v['tor'][2] + q[2]]; v['gir'] = [v['gir'][0] - g*a, v['gir'][1], v['gir'][2]]; v['cue'] = [v['cue'][0] + .52*g*a, v['cue'][1], v['cue'][2]]; v['cab'] = [v['cab'][0] + .42*g*a, v['cab'][1], v['cab'][2]]
def camino(t, *K): return tuple(curva([(q[0], np.array(q[1], float)) for q in K], t))
def aletea(v, t, a, f=30, amp=34, base=16):          # las alas abiertas y batiendo
    if a <= 0: return
    v['gala'] = max(v['gala'], min(1, a*1.6)); v['galz'] = base*a + amp*a*s_(t*f); v['galf'] = -18*a*cos(t*f)
def tiron_arco(v, t, t0, t1, t2, t3=None, alto=0.0, cuanto=1.0, rebote=1.0):
    """t0: muerde la cuerda · t1: la tiene estirada del todo · t2: suelta. Pone el pico, la cuerda, las astas y el envión de los dos."""
    ti = suave((t - t0)/(t1 - t0))**1.15 if t < t2 else 0.0; te = .015*s_(t*70)*suave((t - t1)/.05) if t1 < t < t2 else 0.0; v['muer'] = P(t, t0 - .10, t0, t2, t2 + .02); v['tira'] = cuanto*max(0, ti + te); v['arc'] = cuanto*ti if t < t2 else -.55*rebote*golpe(t, t2, 46, 9) ; v['vib'] = rebote*(1.0 if t < t2 else 0)*0 + (rebote*golpe(t, t2, 62, 8) if t >= t2 else 0)
    ap = P(t, t0 - .06, t1, t2 + .05, t3 if t3 else t2 + .36); v['apunta'] = (ap, alto); so = P(t, t2 - .04, t2 + .01, t2 + .08, t2 + .34); v['gala'] = max(v['gala'], .75*P(t, t0, t0 + .10, t2 + .20, t2 + .34)); v['galz'] = 20*ti + 48*so; v['galy'] = 26*ti - 10*so; v['galf'] = 10*ti - 20*so
    v['gfijo'] = .75*(1 - ap); v['gbal'] = .70*(1 - P(t, t0 - .16, t0 - .02, t2 + .06, t2 + .34)); v['gcop'] = .5*ti + .9*so; v['gpar'] = .30 - .10*ti + .45*so; v['ggir'] = [-58*so + 16*P(t, t2 + .22, t2 + .30, t2 + .34, t2 + .48), 0, 0]; v['gcue'] = [18*so, 0, 0]; v['gcab'] = [24*so, 0, 0]; v['ojo'] = [0, 20*ap*(1 if alto < 30 else 0)]; return ti, so

P = pul
def vida(c, t, T):
    v = nada(); w = TAU/T; g = guino; s = s_; mi = lambda *K: list(tiron(t, *K))
    if c == 'idle':          # respira, mira con calma, mueve las orejas de a una; Saeta guarda una pata y vigila a tirones
        r = .5 - .5*cos(2*w*t); v.update(inf=r, tor=[.006*s(w*t), .004*(r - .5), 0], pec=[-.8*r, 0, 1.0*s(w*t)], cad=[0, 1.2*s(w*t + .6), 0], cue=[-1.5*r, k(t, (0, 0), (.8, 5), (1.7, 5), (2.5, -6), (3.4, -5), (4, 0)), 0], cab=[1.0*s(2*w*t + .5), k(t, (0, 0), (.7, 7), (1.6, 6), (2.4, -9), (3.3, -7), (4, 0)), k(t, (0, 0), (.9, 3), (1.7, 3), (2.6, -4), (3.4, -3), (4, 0))])
        v['ojo'] = mi((0, (0, 0)), (.50, (12, 0)), (1.60, (4, 2)), (2.20, (-13, 0)), (3.55, (0, 0))); v['par'] = [.82 - .86*g(t, 1.52) - .86*g(t, 3.62), .96]; v['nar'] = .6*P(t, 2.7, 2.75, 2.95, 3.0)*s(t*30); v['ore'] = [6*s(w*t) + 14*g(t, .95, .05, .02, .12), 6*s(w*t + 1) + 14*g(t, 2.75, .05, .02, .12)]; v['org'] = [20*P(t, 1.0, 1.15, 1.7, 1.9), 24*P(t, 2.6, 2.75, 3.3, 3.5)]; v['cola'] = 10*g(t, 3.05, .06, .02, .10) + 10*g(t, 3.25, .06, .02, .10); v['col'] = 5*s(w*t) + 14*g(t, 1.25, .06, .02, .10)
        gx = mi((0, (0, 0)), (.35, (-30, 4)), (1.15, (18, -3)), (1.95, (34, 2)), (2.75, (-12, 6)), (3.55, (0, 0))); v['gcab'] = [gx[1], gx[0], 0]; v['gcue'] = [-2*s(w*t), .45*gx[0], 0]; v['gpar'] = .30 - 1.3*g(t, .92, .04, .02, .07) - 1.3*g(t, 2.32, .04, .02, .07); v['gpata'] = P(t, .30, .60, 3.30, 3.65); v['ggir'] = [0, 0, 1.0*s(w*t)]; v['gcola'] = 14*P(t, 3.02, 3.06, 3.12, 3.18)*s(t*50); v['gcop'] = .15 + .35*P(t, 1.95, 2.02, 2.3, 2.6)
    elif c == 'vigilancia':          # se planta alto, una mano en el aire; ella estira el cuello como periscopio
        a = P(t, .12, .42, 2.60, 3.05); lo = k(t, (0, 0), (.55, -24), (1.15, -20), (1.55, 27), (2.25, 24), (2.65, 0), (3.2, 0)); v.update(tor=[0, .012*a, -.012*a], gir=[-3*a, 0, 0], cue=[-13*a, .45*lo, 0], cab=[6*a, .75*lo, 0], par=[.82 + .16*a - .9*g(t, 1.40), .98], ceja=[.30*a, .15*a], ore=[14*a, 14*a], org=[-16*a*s(t*3), 16*a*s(t*3 + 1)], inf=.5*a, cola=16*a, nar=.8*P(t, .8, .9, 1.1, 1.2)*s(t*34)); v['ojo'] = mi((0, (0, 0)), (.40, (-14, 2)), (1.35, (16, 0)), (2.42, (0, 0)))
        q = P(t, .30, .52, 2.30, 2.62); v['pies'][BL] = (0, .115*q, .035*q, 34*q, 58*q); gl = mi((0, (0, 0)), (.30, (30, 0)), (.92, (46, 0)), (1.50, (-28, 0)), (2.05, (-44, 0)), (2.65, (0, 0))); v['gtor'] = [0, .030*a, 0]; v['gcue'] = [-7*a, .4*gl[0], 0]; v['gcab'] = [5*a, .8*gl[0], 0]; v['gpar'] = .30 + .35*a; v['gcop'] = .8*a
    elif c == 'caminar':          # pisa alto y suave; la cabeza de ella se queda en el aire y de golpe alcanza al cuerpo
        trote(v, t, T, .62, .40, .082, {ML: 0, BL: .22, MR: .5, BR: .72}, 66); v.update(tor=[.012*s(w*t), .008*s(2*w*t + .6), 0], gir=[1.0*s(2*w*t), 0, 2.0*s(w*t)], pec=[0, 4*s(w*t + .5), -1.5*s(w*t)], cad=[0, -5*s(w*t + .5), 2*s(w*t)], cue=[1 + 3.0*s(2*w*t + 1.0), -2*s(w*t + .5), 0], cab=[-1 - 3.0*s(2*w*t + 1.2), -2*s(w*t), 0], inf=.4 + .3*s(2*w*t), ore=[4*s(2*w*t), 4*s(2*w*t + .6)], cola=5 + 4*s(2*w*t), col=9*s(w*t), par=[.76, .94], quieta=.45)
        f = (2*t/T) % 1; em = k(f, (0, .030), (.70, -.036), (.86, .040), (1, .030)); v['gtor'] = [0, 0, 0]; v['gcue'] = [-em*190, 0, 0]; v['gcab'] = [em*190, 0, 0]; v['gfijo'] = .95; v['ggir'] = [0, 0, -1.2*s(w*t)]; v['gcop'] = .10
    elif c == 'correr':
        trote(v, t, T, .40, .52, .135, {BR: 0, ML: .04, BL: .5, MR: .54}, 84); v.update(tor=[0, .016 + .034*s(2*w*t + .5), 0], gir=[2 + 1.6*s(2*w*t + 1.5), 0, 1.5*s(w*t)], pec=[0, 5*s(w*t), 0], cad=[0, -6*s(w*t), 0], cue=[7 + 2.5*s(2*w*t + 2.4), 0, 0], cab=[-7 - 2*s(2*w*t + 2.4), 0, 0], boca=3, ore=[-10 + 5*s(2*w*t), -10 + 5*s(2*w*t + .7)], cola=26 + 8*s(2*w*t + 1), col=6*s(w*t + .9), inf=.5 + .5*s(2*w*t), par=[.86, .94], quieta=.55)
        v['gtor'] = [0, -.012 + .006*s(2*w*t + 2.2), .006]; v['ggir'] = [16, 0, 0]; v['gcue'] = [12 + 5*s(2*w*t + 2.6), 0, 0]; v['gcab'] = [-26 - 4*s(2*w*t + 2.6), 0, 0]; v['gcop'] = -.6; v['gala'] = .0; v['gpar'] = .05
    elif c == 'sprint':          # galope: se junta y se estira; ella, agachada, con las alas a medio abrir
        trote(v, t, T, .28, .66, .17, {BR: .08, BL: 0, MR: .56, ML: .50}, 96); f = s(w*t + .9); v.update(tor=[0, .030 + .052*s(w*t + 2.5), 0], gir=[1 + 6.5*s(w*t + 1.2), 0, 0], pec=[-7*f, 0, 0], cad=[11*f, 0, 0], cue=[20 + 7*f, 0, 0], cab=[-18 - 5*f, 0, 0], boca=5 + 2*f, ore=[-22 + 5*f, -22 + 5*f], cola=40 + 8*f, inf=.5 + .5*f, par=[.80, .92], ceja=[-.1, .25], quieta=.40)
        v['gtor'] = [0, -.034 + .010*s(w*t + 1), .010]; v['ggir'] = [30, 0, 0]; v['gcue'] = [26 + 6*s(w*t + 2), 0, 0]; v['gcab'] = [-52 - 6*s(w*t + 2), 0, 0]; v['gcop'] = -1.0; v['gala'] = .62; v['galz'] = 10 + 12*s(w*t + 1); v['galy'] = 46; v['galf'] = -30; v['gpar'] = -.15; v['gbal'] = .5
    elif c == 'salto':          # un salto de concurso: las manos recogidas, y ella hace de paracaídas
        ag = P(t, .02, .20, .24, .32); ai = P(t, .27, .38, .60, .76); at = P(t, .72, .80, .84, 1.05); y = max(0, 1 - ((t - .52)/.245)**2)*.62 if .275 < t < .765 else 0; v.update(tor=[0, y - .085*ag - .080*at, -.03*ag + .02*at], gir=[k(t, (0, 0), (.20, 6), (.36, -26), (.54, -4), (.74, 17), (.84, 5), (1.1, 0)), 0, 0], cue=[10*ag - 12*ai + 8*at, 0, 0], cab=[-6*ag + 8*ai + 4*at, 0, 0], ore=[14*ai - 18*at, 14*ai - 18*at], cola=44*ai, inf=.7*ag, par=[.82 + .12*ai - .5*at, .96], ceja=[.4*ai, .1*ag], quieta=.35)
        if y > 0: a = max(0, min(1, y/.28)); [v['pies'].__setitem__(h, (0, y*(1.0 if h in (BR, BL) else .92) + (.20 if h in (BR, BL) else .03)*a, (.15 if h in (BR, BL) else k(t, (.28, -.10), (.42, -.24), (.56, -.10), (.70, .08), (.77, .05)))*a, (40 if h in (BR, BL) else 20)*a, (112 if h in (BR, BL) else 40)*a)) for h in CUATRO]
        aletea(v, t, P(t, .28, .36, .74, .92), 30, 30, 26); v['gtor'] = [0, .05*ai - .03*at, 0]; v['gcue'] = [-8*ai + 14*at, 0, 0]; v['gpar'] = .3 + .5*ai; v['gcop'] = .9*ai; v['ggir'] = [10*ag - 8*ai, 0, 0]
    elif c == 'recibir_golpe':
        a = P(t, .02, .08, .16, .48); v.update(tor=[0, -.014*a, -.060*a], gir=[-7*a, 5*golpe(t, .05, 24, 9), 4*golpe(t, .05, 26, 9)], cue=[-12*a, 0, 0], cab=[-6*a, 12*golpe(t, .07, 24, 8), 10*golpe(t, .07, 24, 8)], boca=9*a, par=[.82 - .85*P(t, .03, .07, .14, .30), .96 - .5*a], ceja=[.5*a, -.7*a], ore=[-26*a, -26*a], cola=-10*a, quieta=.2)
        v['pies'][BR] = (0, .06*P(t, .05, .12, .20, .30), -.05*a, 0, 40*P(t, .05, .12, .20, .30)); aletea(v, t, P(t, .03, .09, .34, .60), 40, 40, 18); v['ggir'] = [-26*a + 14*P(t, .20, .28, .34, .5), 0, 16*golpe(t, .06, 20, 6)]; v['gpar'] = .3 + .7*a; v['gpic'] = 24*a; v['gcop'] = 1.0*a; v['gtor'] = [0, .02*a, -.02*a]
    elif c in ('ko', 'levantarse'):          # se desmaya con estilo: la mano a la frente, y se deja caer de costado. Ella lo abanica
        if c == 'ko': u = suave((t - .62)/.42)**1.25; no = P(t, .02, .10, .26, .46); de = P(t, .10, .36, .62, .84); gol = golpe(t, 1.04, 20, 7); sg = 0.0
        else: u = 1 - suave((t - .40)/.60); no = 0; de = 0; gol = 0; sg = P(t, 1.10, 1.22, 1.34, 1.62)
        v.update(tor=[0, .020*de, 0], gir=[-5*no - 7*de, 0, 0], cue=[-16*no - 14*de + 18*u, 0, 6*u], cab=[-10*no - 14*de + 6*u + 5*gol, 12*de + 14*sg*s(t*32), -8*de + 16*u + 8*sg*s(t*32 + 1)], boca=8*no + 6*de + 9*u, len=.8*u, ore=[-20*u - 14*de, -26*u - 14*de], cola=-14*u, inf=.5*u*(.5 + .5*s(t*3.0)) + .4*de)
        ce = max(.75*de, suave((t - .62)/.25)) if c == 'ko' else 1 - suave((t - .16)/.12); v['par'] = [.82 - .90*min(1, ce), .96 - 1.0*min(1, ce)]; v['ceja'] = [.8*de + .2*u, -.9*de - .4*u]
        Rr = rz(math.radians(-86*u)); y0 = .36; v['raiz'] = (Rr, V(0, y0, 0) - Rr @ V(0, y0, 0) + V(.16*u, (-.172 + .012*abs(gol))*u + .05*s(math.pi*u), 0)); v['cuelgan'] = min(1, u*1.5)
        if de > 0: v['aire'][BR] = (de, (.03, .17, .30), 118, 30)          # la mano a la frente
        for h, x, y, z, ca, pu in ((BR, .02, -.36, .16, 24, 20), (BL, .04, -.40, .06, 16, 14), (MR, .02, -.36, -.20, 10, 16), (ML, .04, -.38, -.08, 6, 12)):
            if u > 0 and not (h == BR and de > .05): v['aire'][h] = (min(1, u*1.5), (x, y + .012*s(t*3 + x*40), z), ca, pu)
        # ella salta, aletea y se le para en las costillas
        if c == 'ko': gu = P(t, .66, .98, 9, 10); vu = P(t, .64, .72, 1.10, 1.24); lug = camino(t, (.62, (0, 1.30, .50)), (.84, (.10, 1.25, .30)), (1.04, (.18, .92, .16)), (1.22, (.20, .505, .10)), (2.0, (.20, .505, .10)))
        else: gu = 1 - suave((t - .72)/.42); vu = P(t, .34, .44, 1.04, 1.18); lug = camino(t, (0, (.20, .505, .10)), (.36, (.20, .505, .10)), (.70, (.10, 1.10, .20)), (1.14, (0, 1.22, .46)), (1.8, (0, 1.22, .46)))
        v['gw'] = (gu, lug, 70*gu); aletea(v, t, vu, 34, 46, 14); v['gvue'] = vu; v['gpar'] = .3 + .6*max(vu, de)
        if c == 'ko': ab = P(t, 1.28, 1.42, 9, 10); v['gcue'] = [24*ab, -14*ab, 0]; v['gcab'] = [26*ab, 0, 10*ab]; v['gala'] = max(v['gala'], .8*ab); v['galz'] = v['galz'] if ab == 0 else 6 + 26*s(t*17); v['galy'] = -52*ab; v['gcop'] = .3*de
        else: v['gcop'] = .4*vu
    elif c == 'aturdido':
        v.update(tor=[.026*s(w*t), -.012, .014*cos(w*t)], gir=[2*cos(w*t), 0, 3.5*s(w*t)], cue=[10 + 3*cos(w*t), 6*s(w*t), 7*s(w*t + .4)], cab=[4 + 3*s(w*t + 1), 8*s(w*t + .5), 13*s(w*t + .8)], boca=7 + 2*s(2*w*t), len=.9, par=[.52, .80], parL=[.74, .95], ceja=[.3 + .1*s(w*t), -.7], ore=[-22 + 9*s(w*t), -22 - 9*s(w*t)], col=12*s(w*t + 1), inf=.5 + .5*s(2*w*t), bizco=14.0); v['ojo'] = [15*cos(2*w*t), 11*s(2*w*t)]
        for h, x, z in ((BR, .05, .04), (BL, -.05, .04), (MR, .04, -.04), (ML, -.04, -.04)): v['pies'][h] = (x, 0, z, 0, 0)
        v['ggir'] = [0, 0, 13*s(w*t + 2)]; v['gcue'] = [6*s(2*w*t), 22*s(w*t + 2), 18*cos(w*t + 2)]; v['gcab'] = [6, 20*s(w*t + 3), 14*s(w*t + 2)]; v['gfijo'] = .1; v['gbal'] = .3; v['gpar'] = -.35; v['gpic'] = 9; v['gcop'] = -.3; v['gala'] = .45; v['galz'] = -8 + 10*s(w*t); v['galy'] = 30
    elif c == 'recuperar_aturdimiento':          # ella lo despierta a picotazos
        a = 1 - suave((t - .10)/.40); p1, p2 = P(t, .14, .22, .24, .34), P(t, .34, .42, .44, .54); e = P(t, .56, .64, .76, .92); v.update(tor=[.02*a*s(8*t), -.012*a, 0], cue=[10*a, 0, 0], cab=[4*a + 5*golpe(t, .22, 34, 10) + 5*golpe(t, .42, 34, 10), 11*e*s(t*40), 10*a + 6*e*s(t*40 + 1)], boca=7*a, len=.9*(1 - suave(t/.22)), par=[.82 - .30*a - .9*P(t, .20, .24, .27, .33) - .9*P(t, .40, .44, .47, .54), .96 - .2*a], ceja=[.3*a + .5*P(t, .42, .5, .7, .9), -.6*a], ore=[-20*a + 16*e*s(t*40), -20*a - 16*e*s(t*40)], bizco=7 + 7*a); v['ojo'] = [12*a*cos(9*t), 9*a*s(9*t)]
        q = p1 + p2; v['ggir'] = [20*q, 0, 6*a*s(4*t)]; v['gcue'] = [46*q, 0, 0]; v['gcab'] = [52*q, 0, 0]; v['gfijo'] = .75*(1 - q); v['gbal'] = .7*(1 - q); v['gpar'] = .1 - .2*a; v['gcop'] = .8*q; v['gtor'] = [0, .015*q, -.02*q]
    elif c == 'olfatear':
        a = P(t, .08, .34, 1.14, 1.50); sn = P(t, .34, .40, 1.04, 1.12); v.update(tor=[0, -.055*a, .030*a], gir=[8*a, 0, 0], cue=[74*a, 0, 0], cab=[6*a + 2.0*sn*s(t*26), k(t, (0, 0), (.4, -10), (.8, 12), (1.1, 4), (1.6, 0)), 0], nar=sn*s(t*38), ore=[10*a, 10*a], par=[.82 - .18*a, .96], ceja=[.25*a, 0], inf=.6*a + .3*sn*s(t*26), col=8*s(t*7)*a, cola=8*a); v['ojo'] = [6*s(t*5)*a, -12*a]; v['pies'][BL] = (0, 0, .07*a, 0, 0); v['pies'][BR] = (0, 0, -.05*a, 0, 0)
        v['gbal'] = .92; v['gfijo'] = .9; v['ggir'] = [-6*a, 0, 0]; v['gcue'] = [6*a, 18*a*s(t*4), 0]; v['gcab'] = [16*a, 0, 0]; v['gala'] = .5*P(t, .10, .20, .34, .50) + .5*P(t, 1.14, 1.24, 1.36, 1.52); v['galz'] = 24*s(t*26)*v['gala']; v['gpar'] = .3 + .2*a
    elif c == 'recoger':          # él baja la cabeza; la que recoge es ella
        a = P(t, .06, .30, .46, .84); q = P(t, .26, .38, .44, .58); v.update(tor=[0, -.060*a, .02*a], gir=[7*a, 0, 0], cue=[66*a, 0, 0], cab=[14*a, 0, 0], par=[.82 - .8*g(t, .70), .96], ojo=[0, -14*a], ore=[8*a, 8*a], cola=8*a); v['pies'][BL] = (0, 0, .08*a, 0, 0); v['gbal'] = .75; v['ggir'] = [34*q, 0, 0]; v['gcue'] = [38*q, 0, 0]; v['gcab'] = [40*q - 20*P(t, .60, .72, .84, 1.0), 0, 0]; v['gfijo'] = .75*(1 - q); v['gpic'] = 22*P(t, .28, .34, .37, .42); v['gcop'] = .5*q; v['gala'] = .55*P(t, .22, .32, .50, .66); v['galz'] = 20 + 20*s(t*30); v['gpar'] = .5
    elif c == 'victoria':          # en dos patas, como en los escudos; ella abre las alas y levanta la flecha
        a = P(t, .10, .46, 1.90, 2.28); m = P(t, .46, .62, 1.76, 1.98); v['tor'] = [0, .006*s(t*9)*a, 0]; erguido(v, a, 50); v['cab'][0] += -9*m; v['cab'][2] += 4*m*s(t*4); v.update(boca=5*m, par=[.82 - .62*m, .96 - .9*m], ceja=[.4*m, 0], ore=[10*a, 10*a], inf=1.0*m, cola=30*a, col=10*s(t*10)*m)
        f = s(t*8.4); v['aire'][BR] = (a, (.03, -.13 + .05*f*m, .26), 96 - 20*f*m, 34); v['aire'][BL] = (a, (.03, -.24 - .05*f*m, .20), 84 + 20*f*m, 34)
        for h in (MR, ML): v['pies'][h] = (.05 if h == MR else -.05, 0, .07*a, 0, 0)
        v['gbal'] = .95; v['gtor'] = [0, .03*m, 0]; v['gala'] = P(t, .34, .46, 1.90, 2.10); v['galz'] = 34*m + 7*s(t*8.4)*m; v['galf'] = 10*m; v['gcue'] = [-14*m, 0, 0]; v['gcab'] = [-20*m, 0, 0]; v['gpic'] = 16*P(t, .60, .68, .96, 1.1); v['gcop'] = 1.0*m; v['gpar'] = .3 - .5*m
    elif c == 'alegria':          # cabriolas: cruza las patas y salta de lado a lado
        a = P(t, .08, .26, 1.80, 2.08); q = TAU/.52; f = s(t*q); hop = abs(s(t*q)); v.update(tor=[.075*a*s(t*q + .4), .085*a*hop, 0], gir=[-3*a*hop, 10*a*f, 6*a*s(t*q + .4)], pec=[0, 6*a*f, 0], cad=[0, -10*a*f, 0], cue=[-6*a + 5*a*hop, 5*a*f, 0], cab=[-2*a, 0, -10*a*f], boca=8*a, par=[.82 - .72*a, .96 - 1.2*a], ceja=[.6*a, -.2*a], ore=[a*(6 + 12*s(2*t*q + 1)), a*(6 - 12*s(2*t*q + 1))], cola=26*a, col=26*a*s(t*q*2), inf=.5*a)
        for h, fa in ((BR, 0), (ML, .3), (BL, math.pi), (MR, math.pi + .3)): u = max(0, s(t*q + fa)); v['pies'][h] = (.060*a*s(t*q + .4), .070*a*hop + .090*a*u, .03*a*u, 30*a*u, 84*a*u*(1 if h[0] == 'B' else .5))
        v['ggir'] = [0, 0, -9*a*f]; v['gcue'] = [12*a*s(2*t*q), 10*a*f, 0]; v['gcab'] = [-12*a*s(2*t*q + .5), 0, -10*a*f]; v['gfijo'] = .45; v['gcop'] = .7*a; v['gala'] = .8*a; v['galz'] = a*(12 + 24*s(2*t*q + 1)); v['galf'] = -14*a*cos(2*t*q); v['gpar'] = .3 - .7*a; v['gpic'] = 10*a*max(0, s(t*q*2))
    elif c == 'enojo':          # baja las astas, rasca el suelo y bufa; ella abre las alas y le grita al que sea
        a = P(t, .06, .32, 1.60, 1.92); b = P(t, .92, 1.00, 1.30, 1.44); m1, m2 = P(t, .28, .38, .42, .54), P(t, .56, .66, .70, .82); v.update(tor=[0, -.045*a, -.030*a + .03*b], gir=[7*a, 0, 0], cue=[26*a, 0, 3*s(t*10)*a*(1 - b)], cab=[16*a - 5*b, 0, 0], boca=3*b, par=[.82 - .26*a, .80], ladeo=.34*a, ceja=[-.3*a, 1.0*a], ore=[-30*a, -30*a], inf=1.0*P(t, .70, .90, .94, 1.1), nar=1.0*b*s(t*60), cola=30*a, col=9*a*s(t*20)); v['ojo'] = [0, 10*a]
        for m, z in ((m1, 1), (m2, 1)): x = m; v['pies'][BR] = (0, max(v['pies'].get(BR, (0, 0))[1], .11*x), k(t, (.24, 0), (.36, .10), (.48, -.09), (.56, -.02), (.64, .10), (.78, -.09), (.92, 0)) if .24 < t < .92 else 0, 34*max(m1, m2), 70*max(m1, m2))
        v['gbal'] = .85; v['gala'] = P(t, .16, .30, 1.60, 1.80); v['galz'] = 26*a + 5*s(t*34)*b; v['galy'] = 8*a; v['gcue'] = [14*a + 10*b, 0, 0]; v['gcab'] = [-6*a - 10*b, 0, 0]; v['gpic'] = 28*b + 3*b*s(t*50); v['gpar'] = -.25*a + .2*b; v['gcop'] = 1.0*a; v['ggir'] = [10*a + 8*b, 0, 0]
    elif c == 'miedo':          # el ciervo frente a los faroles: tieso, los ojos como platos; ella se tapa la cara con un ala
        a = P(t, .03, .10, 1.78, 2.10); tem = s(t*64)*a; v.update(tor=[.0025*tem, .030*a, -.030*a], gir=[-3*a, 0, .5*tem], cue=[-15*a, 0, 0], cab=[10*a, 1.0*tem, 0], par=[.82 + .30*a, .96 + .10*a], ceja=[.9*a, -.9*a], ore=[16*a, 16*a], cola=48*a, inf=.8*a, boca=2*a + 1.0*abs(tem)); v['ojo'] = [k(t, (0, 0), (.7, 0), (.78, -12), (1.1, -12), (1.18, 12), (1.5, 12), (1.6, 0), (2.2, 0))*a, 0]
        for h, x, z in ((BR, .055, .06), (BL, -.055, .06), (MR, .050, -.08), (ML, -.050, -.08)): v['pies'][h] = (x*a, 0, z*a, 0, 0)
        v['gtor'] = [0, -.028*a, -.01*a]; v['gcue'] = [32*a, 0, 0]; v['gcab'] = [10*a + 1.5*tem, 0, 0]; v['tapa'] = a; v['gcop'] = -.8*a; v['gpar'] = .3 - .3*a + .9*P(t, 1.05, 1.15, 1.45, 1.6); v['ggir'] = [4*a, 0, 1.4*tem]
    elif c == 'tristeza':          # la cabeza gacha; ella le da palmaditas
        a = P(t, .15, .60, 1.90, 2.34); so = P(t, .80, 1.10, 1.25, 1.70); v.update(tor=[0, -.024*a + .010*so, 0], gir=[3*a, 0, 0], cue=[42*a - 6*so, 0, 0], cab=[8*a - 4*so, 0, 5*a], par=[.82 - .34*a - .4*g(t, 1.34, .18, .10, .26), .96], ladeo=-.42*a, ceja=[.4*a, -1.0*a], boca=1.5*so, inf=.9*so, ore=[-36*a, -36*a], cola=-16*a, nar=.6*P(t, 1.62, 1.66, 1.80, 1.86)*s(t*40)); v['ojo'] = [2*a, -14*a]
        pa = P(t, .72, .90, 1.70, 1.92); v['gbal'] = .85; v['gcue'] = [30*a, 0, 0]; v['gcab'] = [26*a, 0, 12*a]; v['gfijo'] = .6; v['gpar'] = .3 - .35*a; v['gcop'] = -.5*a; v['gala'] = .8*pa; v['galz'] = pa*(-34 + 20*s(t*13)); v['galy'] = -60*pa
    elif c == 'curiosidad':
        a = P(t, .10, .38, 1.78, 2.10); m = suave((t - 1.0)/.20); v.update(tor=[0, .004*a, .030*a], cue=[4*a, (8 - 16*m)*a, 0], cab=[0, (8 - 16*m)*a, (19 - 38*m)*a], ore=[a*(16*(1 - m) - 14*m), a*(16*m - 14*(1 - m))], org=[14*a, 14*a], ceja=[.55*a, 0], par=[.82 + .14*a - .9*g(t, 1.08), .98], nar=.7*P(t, .45, .5, .7, .78)*s(t*36), cola=12*a, col=10*s(t*6)*a); v['ojo'] = [a*(8 - 16*m), 3*a]; q = P(t, .30, .48, 1.55, 1.80); v['pies'][BR] = (0, .10*q, .03*q, 34*q, 56*q)
        v['gcue'] = [8*a, (-20 + 40*m)*a, 0]; v['gcab'] = [6*a, 0, (-26 + 52*m)*a]; v['gfijo'] = .85; v['gpar'] = .3 + .4*a; v['gcop'] = .7*a; v['ggir'] = [6*a, 0, 0]
    elif c == 'sorpresa':
        a = P(t, .08, .17, .66, 1.10); hop = P(t, .08, .17, .28, .44); v.update(tor=[0, .075*hop, -.05*a], gir=[-9*a, 0, 0], cue=[-14*a, 0, 0], cab=[4*a, 0, 0], boca=12*P(t, .10, .20, .56, .90), par=[.82 + .30*a - .85*g(t, .07, .04, .02, .05), .96 + .10*a], ceja=[1.0*a, -.3*a], ore=[20*a, 20*a], cola=40*a, inf=.8*a); [v['pies'].__setitem__(h, (0, .075*hop + .03*hop*(h in (BR, BL)), .03*hop, 14*hop, 30*hop)) for h in CUATRO]
        aletea(v, t, P(t, .08, .16, .50, .80), 36, 34, 34); v['gtor'] = [0, .05*hop, 0]; v['gcue'] = [-16*a, 0, 0]; v['gcab'] = [8*a, 0, 0]; v['gpar'] = .3 + .7*a; v['gpic'] = 26*a; v['gcop'] = 1.1*a
    elif c in ('dormir', 'despertar'):          # echado, las patas dobladas y el mentón en el suelo; ella en una pata, con la cabeza bajo el ala
        e = 1.0 if c == 'dormir' else 1 - suave((t - .50)/.66); r = .5 - .5*cos(w*t) if c == 'dormir' else 0; bo = P(t, .26, .50, .74, .98) if c == 'despertar' else 0; es = P(t, 1.16, 1.34, 1.48, 1.74) if c == 'despertar' else 0
        v.update(tor=[0, -.332*e + .006*r - .020*es, 0], gir=[-4*e, 0, 4*e], cue=[76*e - 50*bo, 9*e, 0], cab=[-55*e + 26*bo, 6*e, 4*e], par=[.82*(1 - e) - .05*e + .1*bo, .96*(1 - e)], ceja=[.4*bo, -.35*bo], boca=2*r + 20*bo, len=.5*bo, inf=1.0*r + .8*bo, ore=[-18*e + 16*es + 12*g(t, 2.1, .05, .02, .12)*(c == 'dormir'), -22*e + 16*es], cola=-20*e, nar=.25*r*s(t*24))
        for h, x, y, z, pu, ca in ((BR, -.010, .000, .060, 62, 96), (BL, .010, .000, .040, 62, 96), (MR, .050, -.012, .330, 4, -74), (ML, -.050, -.012, .330, 4, -74)): v['pies'][h] = (x*e, y*e + .04*s(math.pi*e)*(c == 'despertar'), z*e, pu*e, ca*e)
        b = 1.0 if c == 'dormir' else 1 - suave((t - .74)/.36); v['gpata'] = b; v['gcue'] = [(28 + 1.5*r)*b, 64*b, 0]; v['gcab'] = [46*b, 74*b, 0]; v['gfijo'] = .75*(1 - b); v['gpar'] = .3 - 1.3*b; v['gtor'] = [0, -.012*b + .003*r, 0]; v['gcop'] = -.6*b; v['gala'] = .85*es; v['galz'] = 30*es + 14*s(t*24)*es; v['gbal'] = .9
    elif c == 'afecto':          # apoya la frente y cierra los ojos; ella, que nunca, le apoya la cabeza a él
        a = P(t, .20, .52, 1.65, 2.02); v.update(tor=[.012*a*s(t*6), .004*a, .050*a], gir=[0, 0, 2.5*a*s(t*6)], cue=[20*a, 6*a*s(t*6 + .4), 0], cab=[4*a, 7*a*s(t*6 + .8), 13*a*s(t*6 + .8)], par=[.82 - .84*a, .96 - 1.0*a], ceja=[.45*a, -.4*a], ore=[a*(-10 + 8*s(t*6 + 1)), a*(-10 - 8*s(t*6 + 1))], cola=20*a, col=22*a*s(t*13), inf=.6*P(t, .5, .9, 1.1, 1.5))
        v['ggir'] = [10*a, 0, 0]; v['gbal'] = .6; v['gcue'] = [54*a, 14*a, 0]; v['gcab'] = [30*a, 0, 16*a]; v['gfijo'] = .2; v['gpar'] = .3 - 1.2*a; v['gcop'] = -.4*a; v['gtor'] = [0, -.014*a, 0]
    # ------------------------------------------------------------- lo suyo
    elif c == 'flecha':          # el básico: muerde, tira y suelta. Corto, para repetirlo
        ti, so = tiron_arco(v, t, .10, .34, .42, .78); a = P(t, .02, .22, .46, .82); v['tor'] = [0, -.020*a + .010*so, -.018*a - .030*so]; v['gir'] = [2*a - 3*so, 0, 0]; v['cue'] = [10*a - 5*so, 0, 0]; v.update(par=[.82 - .20*a + .1*so, .86], parL=[.82 - .20*a, .86], ladeo=.18*a, ceja=[-.1*a, .55*a], ore=[-14*a - 8*so, -14*a - 8*so], cola=14*a, inf=.5*a); v['fle'] = P(t, .02, .10, .419, .42); v['pies'][BL] = (0, .03*P(t, .02, .08, .10, .18), .06*a, 0, 0); v['pies'][MR] = (0, 0, -.04*a, 0, 0)
    elif c == 'abanico':          # tres plumas de una vez: más despacio, ladea la cabeza y barre
        ti, so = tiron_arco(v, t, .16, .60, .74, 1.30, 0.0, 1.10, 1.3); a = P(t, .04, .40, .80, 1.36); v['tor'] = [0, -.050*a + .020*so, -.040*a - .050*so]; v['gir'] = [4*a - 5*so, 0, 0]; v['cue'] = [12*a - 8*so, 0, 7*ti - 9*so]; v['cab'] = [0, 0, 10*ti - 12*so]; v.update(par=[.82 - .26*a + .2*so, .84], ladeo=.28*a, ceja=[-.2*a, .8*a], ore=[-20*a, -20*a], cola=20*a, inf=.9*ti); v['fle'] = P(t, .04, .16, .739, .74)
        for h, x, z in ((BR, .05, .05), (BL, -.05, .08), (MR, .05, -.06), (ML, -.05, -.03)): v['pies'][h] = (x*a, 0, z*a, 0, 0)
    elif c == 'lluvia':          # se levanta en dos patas, apunta al cielo y suelta; después mira caer
        a = P(t, .10, .50, 1.10, 1.50); ti, so = tiron_arco(v, t, .34, .82, .96, 1.40, 62.0, 1.15, 1.3); erguido(v, a, 40); v['tor'][1] -= .03*P(t, .02, .12, .16, .30); mi_ = P(t, 1.50, 1.70, 2.20, 2.50); v['cue'][0] += -14*mi_; v['cab'][0] += -10*mi_ - 5*so; v.update(par=[.82 - .16*a + .16*mi_, .92], ceja=[.4*mi_, .5*a], ore=[-16*a + 14*mi_, -16*a + 14*mi_], cola=30*a, inf=.8*ti); v['fle'] = P(t, .16, .30, .959, .96)
        f = s(t*9); v['aire'][BR] = (a, (.03, -.15 + .02*f, .24), 92, 34); v['aire'][BL] = (a, (.03, -.24 - .02*f, .20), 84, 34); [v['pies'].__setitem__(h, (.05 if h == MR else -.05, 0, .06*a, 0, 0)) for h in (MR, ML)]
        v['gcue'] = [-18*mi_, 0, 0]; v['gcab'] = [-14*mi_, 0, 0]; v['gpar'] += .3*mi_
    elif c == 'brinco':          # se le acercaron: salta hacia atrás y dispara en el aire (el juego lo corre hacia atrás)
        ag = P(t, .02, .14, .17, .24); at = P(t, .86, .94, .98, 1.26); y = max(0, 1 - ((t - .55)/.355)**2)*.86 if .195 < t < .905 else 0; ti, so = tiron_arco(v, t, .24, .46, .56, .92, -14.0, 1.0, 1.2); ai = P(t, .20, .32, .78, .90); v['tor'] = [0, y - .100*ag - .095*at, .02*ag - .02*at]; v['gir'] = [k(t, (0, 0), (.14, 5), (.34, -20), (.62, -6), (.86, -10), (.98, 4), (1.5, 0)), 0, 0]; v['cue'] = [6*ag - 4*ai + 8*at, 0, 0]; v['cab'] = [0, 0, 0]; v.update(par=[.82 - .14*ai - .4*at, .90], ladeo=.20*ai, ceja=[0, .6*ai], ore=[-20*ai, -20*ai], cola=40*ai, inf=.7*ag); v['fle'] = P(t, .16, .26, .559, .56)
        if y > 0: a = max(0, min(1, y/.30)); [v['pies'].__setitem__(h, (0, y*.90 + (.10 if h in (BR, BL) else .03)*a, (.12 if h in (BR, BL) else .10)*a, (30 if h in (BR, BL) else 14)*a, (90 if h in (BR, BL) else 30)*a)) for h in CUATRO]
        v['gala'] = max(v['gala'], P(t, .20, .28, .90, 1.10)); v['galz'] += 18*s(t*30)*P(t, .60, .68, .86, .96)
    elif c == 'marca':          # «ese». Ella vuela hasta el enemigo, lo marca de un picotazo y vuelve. El juego la lleva de verdad; acá, el gesto
        a = P(t, .04, .22, 1.50, 1.84); no = P(t, .06, .18, .24, .36); vu = P(t, .24, .34, 1.52, 1.68); v.update(tor=[0, .004*a, .020*no], cue=[-6*a + 12*no, 0, 0], cab=[2*a + 12*no, 0, 0], par=[.82 + .06*a, .96], ceja=[.35*a, .2*no], ore=[14*a, 14*a], cola=14*a); v['ojo'] = [0, 3*a]
        lug = camino(t, (0, (0, 1.225, .47)), (.28, (0, 1.24, .50)), (.52, (.12, 1.62, 1.10)), (.80, (0, 1.05, 2.10)), (.90, (0, 1.00, 2.20)), (1.04, (-.10, 1.40, 1.90)), (1.36, (-.12, 1.62, .90)), (1.62, (0, 1.24, .48)), (1.9, (0, 1.225, .47))); pic = P(t, .74, .84, .88, .98); vuelta = k(t, (0, 0), (.92, 0), (1.10, 178), (1.34, 182), (1.56, 360), (1.9, 360)); v['gw'] = (P(t, .24, .30, 1.60, 1.70), lug, vuelta); v['gvue'] = vu; aletea(v, t, vu, 26, 46, 12); v['ggir'] = [-10*no + 34*vu + 20*pic, 0, 0]; v['gcue'] = [22*vu + 18*pic, 0, 0]; v['gcab'] = [-40*vu + 14*pic, 0, 0]; v['gfijo'] = .3; v['gpar'] = -.05; v['gcop'] = -.5*vu + .9*pic; v['gbal'] = .9; v['gpata'] = 0
    elif c == 'primavera':          # los ocho copihues se deshojan y toda esa primavera se va en una flecha
        a = P(t, .06, .46, 2.90, 3.40); ti, so = tiron_arco(v, t, .50, 1.55, 2.02, 2.70, 0.0, 1.22, 1.9); tem = s(t*66)*P(t, 1.0, 1.6, 2.0, 2.03); fin = P(t, 2.30, 2.60, 3.00, 3.40); v['tor'] = [.003*tem, -.075*a + .050*so, -.060*a - .110*so + .05*fin]; v['gir'] = [5*a - 9*so + .5*tem, 0, 0]; v['cue'] = [12*a - 12*so, 0, 0]; v['cab'] = [0, 0, 0]; v.update(boca=3*ti + 7*so, par=[.82 - .30*a - .5*P(t, .30, .5, .8, 1.0) + .5*so + .2*fin, .84], ladeo=.34*a - .3*fin, ceja=[-.3*a + .7*fin, 1.0*a - 1.0*fin], ore=[-26*a, -26*a], cola=34*a, inf=1.2*P(t, .5, 1.4, 2.0, 2.1) + .5*fin*(1 + s(t*16)), nar=.8*fin*s(t*30)); v['fle'] = P(t, .30, .50, 2.019, 2.02)
        for h, x, z in ((BR, .07, .09), (BL, -.07, .12), (MR, .07, -.10), (ML, -.07, -.07)): v['pies'][h] = (x*a, 0, (z + .0)*a - .075*so*0, 0, 0)
        v['gtor'] = [0, 0, 0]; v['gpar'] = -.1 + .8*so; v['ggir'] = [-6*so, 0, 0]
    elif c == 'estornudo':          # es alérgico a sus propias flores
        h1, h2, h3 = P(t, .22, .40, .46, .62), P(t, .62, .84, .90, 1.02), P(t, 1.02, 1.26, 1.32, 1.36); ch = P(t, 1.33, 1.40, 1.46, 1.78); q = max(h1*.45, h2*.75, h3*1.0); pena = P(t, 1.70, 1.90, 2.10, 2.36); cr = P(t, .02, .10, .16, .30); v.update(tor=[0, .020*q - .060*ch, -.040*q + .075*ch], gir=[-6*q + 9*ch, 0, 0], cue=[-16*q + 40*ch, 0, 0], cab=[-16*q + 14*ch, 14*cr, 8*cr], boca=6*h1 + 11*h2 + 16*h3 + 22*P(t, 1.33, 1.38, 1.42, 1.56), par=[.82 - .30*h1 - .52*h2 - .84*h3 - .9*ch + .1*pena, .96 - .5*q - 1.0*ch], ceja=[.6*q + .5*pena, -.8*q - .6*pena], ore=[8*q - 40*ch - 10*pena, 8*q - 40*ch - 10*pena], inf=.4*h1 + .7*h2 + 1.1*h3, nar=(.5 + q)*P(t, .10, .2, 1.3, 1.34)*s(t*44), cola=46*ch, bizco=7 + 16*max(h2, h3)*(ch < .1))
        for h in (BR, BL): v['pies'][h] = (0, .05*P(t, 1.33, 1.38, 1.41, 1.50), .02*ch, 0, 20*P(t, 1.33, 1.38, 1.41, 1.50))
        su = P(t, .48, .62, 1.30, 1.40); aletea(v, t, P(t, 1.34, 1.40, 1.62, 1.90), 40, 44, 20); v['ggir'] = [6*su - 30*ch + 12*P(t, 1.56, 1.64, 1.72, 1.84), 0, 10*golpe(t, 1.38, 22, 6)]; v['gcue'] = [10*su, 0, 0]; v['gcab'] = [22*su - 14*ch, 0, 0]; v['gpar'] = .3 + .5*su + .3*ch - .6*pena; v['gcop'] = .5*su + 1.1*ch; v['gbal'] = .70 - .2*ch; v['gpic'] = 18*ch; v['vib'] = .8*golpe(t, 1.38, 62, 8); v['gcab'][0] += 40*pena; v['gcue'][0] += 20*pena
        v['fle'] = P(t, .70, .84, 1.379, 1.38); mo = P(t, .84, .96, 1.36, 1.38); v['muer'] = mo; v['tira'] = .55*suave((t - .96)/.30)*(t < 1.38); v['gfijo'] = .75*(1 - mo); v['gbal'] *= (1 - mo)
    elif c == 'reverencia':          # estira una mano, dobla la otra y baja la cabeza hasta el suelo. Ella saluda a su manera
        a = P(t, .14, .62, 1.62, 2.16); v.update(tor=[0, -.135*a, -.090*a], gir=[17*a, 0, 0], cue=[34*a, 0, 0], cab=[16*a, 0, 0], par=[.82 - .78*a, .96 - .9*a], ceja=[.4*a, 0], ore=[-10*a, -10*a], cola=30*a, inf=.6*a); v['pies'][BR] = (0, 0, .21*a, -12*a, -26*a); v['pies'][BL] = (0, .000, -.02*a, 56*a, 74*a); v['pies'][MR] = (0, 0, -.03*a, 0, 0); v['pies'][ML] = (0, 0, -.03*a, 0, 0)
        v['gbal'] = .85; v['gala'] = P(t, .34, .52, 1.62, 1.86); v['galz'] = 12*a; v['galy'] = 30*a; v['ggir'] = [26*a, 0, 0]; v['gcue'] = [36*a, 0, 0]; v['gcab'] = [20*a, 0, 0]; v['gfijo'] = .75*(1 - a); v['gpar'] = .3 - .9*a; v['gcop'] = .6*a
    return v


# ------------------------------------------------------------------ juntar todo
def armar(clip):
    T = DURA[clip]; n = max(2, int(round(T*FPS)) + 1); ts = np.linspace(0, T, n); dt = ts[1]; bucle = clip in BUCLES; H = C.H; VI = [vida(clip, float(t), T) for t in ts]; ORD = C.orden_h(); LOC, OFF, ESC = [], [], []; I3 = np.eye(3); rad = math.radians
    def mundo(loc, off, raiz=None):
        W = {'Raiz': raiz if raiz is not None else (I3, np.zeros(3))}
        for h in ORD[1:]: R, Q = W[H[h][1]]; W[h] = (R @ loc.get(h, I3), Q + R @ (REP[h] - REP[H[h][1]] + off.get(h, 0)))
        return W
    for j, t in enumerate(ts):
        v = VI[j]; loc, off, esc = {}, {}, {}; t = float(t); RA = (v['raiz'][0], np.asarray(v['raiz'][1], float)) if v['raiz'] is not None else (I3, np.zeros(3))
        off['Cuerpo'] = np.array(v['tor'], float); loc['Cuerpo'] = giro(*v['gir']); loc['Cadera'] = giro(*v['cad']); loc['Pecho'] = giro(*v['pec']); cu = np.array(v['cue'], float); loc['Cuello_1'] = giro(*(cu*.52)); loc['Cuello_2'] = giro(*(cu*.48)); loc['Cabeza'] = giro(*v['cab']); loc['Mandibula'] = rx(rad(v['boca']))
        if v['quieta'] > 0: R0 = loc['Cuerpo'] @ loc['Pecho']; loc['Cuello_1'] = entre(loc['Cuello_1'], R0.T @ loc['Cuello_1'], v['quieta'])          # la cabeza no copia el cabeceo del cuerpo
        r = v['inf']; esc['Panza'] = (1 + .070*r, 1 + .080*r, 1 + .030*r); l, ab = v['len'], rad(v['boca']); la = v['lam']; loc['Lengua'] = rx(-.30*ab - .10*l) @ ry(rad(18*la)); off['Lengua'] = np.array((0, .008*min(1, l*2), .040*l)); loc['Lengua_Punta'] = rx(.75*l*(1 - .6*min(1, ab/.4))); off['Lengua_Punta'] = np.array((0, 0, .024*l)); off['Nariz'] = np.array((0, .0040*v['nar'], .002*v['nar'])); loc['Nariz'] = rx(-.10*v['nar'])
        for l_, q in (('R', 1), ('L', -1)):
            loc['Ojo_' + l_] = C.mirada(v['ojo'][0] - q*v['bizco'], v['ojo'][1]); a, b = v['parL'] if (l_ == 'L' and v['parL']) else v['par']; loc.update({h: d['r'] for h, d in C.parpados(l_, max(-.05, a) + .010*v['ojo'][1]*(a > .1), b, v['ladeo']).items()})
            al, enj = v['cejaL'] if (l_ == 'L' and v['cejaL']) else v['ceja']; al -= .18*max(0, 1 - max(0, a)); n_ = C.OJO_N*(q, 1, 1); loc['Ceja_' + l_] = eje_giro(n_, q*.36*enj) @ eje_giro(np.cross(n_, marco(n_, Y)[1]), .14*al); off['Ceja_' + l_] = np.array((-q*.006*max(0, enj), .016*al*(1.0 if al > 0 else .7) - .008*max(0, enj), .004*enj))
            o, og = v['ore'][0 if q > 0 else 1], v['org'][0 if q > 0 else 1]; caida = max(0, -o); loc['Oreja_' + l_] = rz(q*rad(-1.15*caida + .55*max(0, o))) @ ry(q*rad(-og*.9 + .45*caida - .5*max(0, o))) @ rx(rad(.35*caida)); loc['OrejaPunta_' + l_] = rz(q*rad(-.35*caida))
            fa = v['arc']; loc[f'Asta_{l_}_1'] = rx(-.060*fa) @ rz(q*.040*fa); loc[f'Asta_{l_}_2'] = rx(-.210*fa) @ rz(q*.170*fa)
        loc['Cola_1'] = ry(rad(-v['col']*.7)) @ rx(-rad(v['cola']*.8)); loc['Cola_2'] = ry(rad(-v['col']*.6)) @ rx(-rad(v['cola']*.35))
        W = mundo(loc, off)
        if v['apunta']:          # que la flecha salga a la altura pedida: se corrige con la cabeza (2/3) y el cuello
            u, el = v['apunta']
            for _ in range(3): d = W['Cabeza'][0] @ D0; fi = math.degrees(math.asin(max(-1, min(1, d[1])))); e = (fi - el)*u; loc['Cabeza'] = loc['Cabeza'] @ rx(rad(.46*e)); loc['Cuello_2'] = loc['Cuello_2'] @ rx(rad(.34*e)); loc['Cuello_1'] = loc['Cuello_1'] @ rx(rad(.20*e)); W = mundo(loc, off)
        # las patas: hombro, codo y rodilla por cinemática; la caña y la pezuña se dan
        yaw = ry(rad(v['gir'][1] + .85*v['pec'][1])); yaw_c = ry(rad(v['gir'][1] + .6*v['cad'][1]))
        for h in CUATRO:
            k_, l_ = h.split('_'); q = 1 if l_ == 'R' else -1; n1, n2, n3, n4 = (f'{x}_{l_}' for x in C.TRAMO[k_]); ho = f'{C.HOM[k_]}_{l_}'; pa = H[ho][1]; Rp, Pp = W[pa]; hp = Pp + Rp @ (REP[n1] - REP[pa]); dx, dy, dz, pi, ca = v['pies'].get(h, (0, 0, 0, 0, 0)); Ya = yaw if k_ == 'Brazo' else yaw_c; F = REP[n4] + (dx, dy, dz); v1, v2, v3 = REP[n2] - REP[n1], REP[n3] - REP[n2], REP[n4] - REP[n3]; largo = np.linalg.norm(v1) + np.linalg.norm(v2)
            incl = math.atan2((F - hp)[2], -(F - hp)[1]) - math.atan2((REP[n4] - REP[n1])[2], -(REP[n4] - REP[n1])[1]); Rk = rx(-.75*incl*(1 - min(1, abs(ca)/50)) + rad(ca)); Rm = rx(rad(pi)); u = 0.0
            if h in v['aire']: u, (ax, ay, az), ca2, pi2 = v['aire'][h]; F2 = hp + Ya @ np.array((q*ax, ay, az)); F = F*(1 - u) + F2*u; Rk = entre(Rk, Ya @ rx(rad(ca2)), u); Rm = entre(Rm, Ya @ rx(rad(ca2 + pi2)), u)
            Cq = F - Rk @ v3; rod = hp + Rp @ (v1*1.1 + V(q*.03, 0, -.05 if k_ == 'Brazo' else .06)); K_, C_ = tramos(hp, Cq, rod, np.linalg.norm(v1), np.linalg.norm(v2)); R1 = entre(arco(v1, K_ - hp), Rp @ arco(v1, Rp.T @ (K_ - hp)), .5 + .4*u); R2 = arco(R1 @ v2, C_ - K_) @ R1; R3 = arco(R2 @ v3, F - C_) @ R2; Rr = Rp.T @ R1; loc[ho] = entre(I3, Rr, .42); loc[n1] = loc[ho].T @ Rr; loc[n2] = R1.T @ R2; loc[n3] = R2.T @ R3; loc[n4] = R3.T @ Rm
        # Saeta
        Rc, Pc = W['Cabeza']; Rcw = RA[0] @ Rc; der = RA[0].T @ ry(math.atan2(Rcw[0, 2], Rcw[2, 2])); Rp = entre(Rc, der, v['gbal']); Pp = Pc + Rc @ (POSA - REP['Cabeza']); suelta = 0.0
        if v['gw']: u, lug, gy = v['gw']; Pw = RA[0].T @ (np.array(lug, float) - RA[1]); Pp = Pp*(1 - u) + Pw*u; Rp = entre(Rp, RA[0].T @ ry(rad(gy)), u); suelta = u
        gg = np.array(v['ggir'], float); gc = np.array(v['gcue'], float); gh = np.array(v['gcab'], float); mu = v['muer']; cuer = CU0.copy()
        if mu > 0:          # el pico va a la cuerda; el resto del cuerpo lo sigue
            Tq = CU0 - D0*TIRO*C.ESC_CAB*v['tira']*mu; pref = np.radians((-52*v['tira'] + 4, 10 + 4*v['tira'], -26 + 10*v['tira'], -34 + 26*v['tira'])); an = np.degrees(muerde(Tq - POSA, -math.radians(12 + 36*v['tira']), pref, .018*(1 - v['tira']))); gg = gg*(1 - mu) + np.array((an[0], 0, 0))*mu; gc1 = np.array((an[1], 0, 0)); gc2 = np.array((an[2], 0, 0)); gh = gh*(1 - mu) + np.array((an[3], 0, 0))*mu; sub = .018*(1 - v['tira'])*mu
        else: gc1 = gc2 = np.zeros(3); sub = 0.0
        Rb = Rp @ giro(*gg); Pb = Pp + Rb @ (REP['Garza'] - POSA + V(0, sub, 0)) + Rp @ np.array(v['gtor'], float); loc['Garza'] = Rc.T @ Rb; off['Garza'] = Rc.T @ (Pb - Pc) - (REP['Garza'] - REP['Cabeza']); loc['G_Cuello_1'] = entre(giro(*(gc*.45)), giro(*gc1), mu); loc['G_Cuello_2'] = entre(giro(*(gc*.55)), giro(*gc2), mu); Rn = Rb @ loc['G_Cuello_1'] @ loc['G_Cuello_2']; pega = Rn @ giro(*gh); quieta = Rp @ giro(gh[0] + .5*gc[0], gh[1] + .8*gc[1], gh[2]); loc['G_Cabeza'] = Rn.T @ entre(pega, entre(quieta, RA[0].T @ giro(gh[0] + .5*gc[0], gh[1] + .8*gc[1] + math.degrees(math.atan2(Rcw[0, 2], Rcw[2, 2])), gh[2]), .8 if suelta < .5 else 0), v['gfijo']*(1 - mu)); loc['G_Pico'] = rx(rad(v['gpic']*(1 - mu) + 3*mu)); off['G_Pico'] = np.zeros(3)
        if mu > .5: W2 = mundo(loc, off); punta = W2['G_Cabeza'][1] + W2['G_Cabeza'][0] @ (PICO - REP['G_Cabeza']); cuer = REP['Cabeza'] + Rc.T @ (punta - Pc); cuer = CU0 + (cuer - CU0)*min(1, (mu - .5)*2)
        vi = v['vib']; off['Cuerda'] = cuer - CU0 + D0*.040*vi; off['Flecha'] = off['Cuerda'] - D0*.004; loc['Flecha'] = rx(-ALZA); esc['Flecha'] = np.ones(3)*max(.01, v['fle'])
        for l_, q in (('R', 1), ('L', -1)):
            nb = uni((q*.90, .10, .42)); e_ = np.cross(nb, marco(nb, Y)[1]); gp = v['gpar']; loc['G_Parpado_' + l_] = eje_giro(e_, (.75 if gp > 0 else .95)*max(-1, min(1, gp))); ga = v['gala']; ta = v['tapa'] if q > 0 else 0.0; ga = max(ga, min(1, ta*1.5)); esc['G_AlaP_' + l_] = np.ones(3)*(1 - .98*suave(ga*3)); esc[f'G_Ala_{l_}_1'] = np.ones(3)*max(.02, suave(ga*1.4)*min(1, .55 + .5*ga)); cie = 1 - min(1, ga)
            R1a = rz(q*rad(v['galz'] - 40*cie)) @ ry(q*rad(v['galy'] + 50*cie)); R2a = rz(q*rad(v['galf'])) @ ry(q*rad(.5*v['galy'] + 30*cie))
            if ta > 0: R1a = entre(R1a, ry(-q*rad(98)) @ rz(q*rad(34)), ta); R2a = entre(R2a, ry(-q*rad(58)), ta)          # el ala por delante de la cara
            loc[f'G_Ala_{l_}_1'] = R1a; loc[f'G_Ala_{l_}_2'] = R2a
            # las patas de ella
            n1, n2, n3 = f'G_Pata_{l_}_1', f'G_Pata_{l_}_2', f'G_Dedos_{l_}'; hp = Pb + Rb @ (REP[n1] - REP['Garza']); v1, v2 = REP[n2] - REP[n1], REP[n3] - REP[n2]; bajo = Rc if suelta < .5 else Rp; F = Pp + (Rc if suelta < .5 else Rp) @ (REP[n3] - POSA); al = v['gpata'] if q > 0 else 0.0; vu = v['gvue']; Rm = bajo
            F = F*(1 - al) + (Pb + Rb @ V(q*.012, -.070, .050))*al; Rm = entre(Rm, Rb @ rx(rad(62)), al); F = F*(1 - vu) + (Pb + Rb @ V(q*.022, -.070, -.150))*vu; Rm = entre(Rm, Rb @ rx(rad(80)), vu); K_, F_ = tramos(hp, F, hp + Rb @ V(0, -.05, -.14 + .10*al), np.linalg.norm(v1), np.linalg.norm(v2)); R1 = arco(Rb @ v1, K_ - hp) @ Rb; R2 = arco(R1 @ v2, F_ - K_) @ R1; loc[n1] = Rb.T @ R1; loc[n2] = R1.T @ R2; loc[n3] = R2.T @ Rm
        cp = v['gcop']; loc['G_Copete'] = rx(-rad(46*cp)); loc['G_Cola'] = rx(-rad(14*v['gcop']*0 + (24*v['gala']))) @ ry(rad(v['gcola'])); esc['G_Cola'] = (1 + .5*v['gala'], 1, 1)
        LOC.append(loc); OFF.append(off); ESC.append(esc)
    RA = [(v['raiz'][0], np.asarray(v['raiz'][1], float)) if v['raiz'] is not None else (I3, np.zeros(3)) for v in VI]; WW = [mundo(LOC[j], OFF[j], RA[j]) for j in range(n)]
    def cuelga(h, d, lg, kk, cc, tope=.7, cuanto=1.0):          # lo que cuelga llega tarde
        ob = np.array([W[h][1] + uni(W[h][0] @ d)*lg for W in WW]); re = resorte(ob, dt, bucle, kk, cc)
        for j, W in enumerate(WW): R0 = W[h][0]; a = arco(R0 @ d, re[j] - W[h][1]); an = angulo(a)*cuanto; a = entre(I3, a, min(tope, an)/max(1e-6, angulo(a))) if an > 1e-6 else I3; LOC[j][h] = W[H[h][1]][0].T @ a @ R0
        for j in range(n): WW[j] = mundo(LOC[j], OFF[j], RA[j])
    cuelga('Pechera', uni(V(0, -1, -.2)), .24, 240, 13, .34)
    for l_, q in (('R', 1), ('L', -1)): cuelga('OrejaPunta_' + l_, uni(C.OREJA_UP*(q, 1, 1)), .16, 420, 17, .45)
    cuelga('Cola_1', uni(V(0, .05, -1)), .16, 460, 20, .50); cuelga('Cola_2', uni(V(0, -.1, -1)), .12, 360, 16, .55); cuelga('G_Copete', uni(V(0, .3, -1)), .11, 520, 18, .55)
    out = []
    for j in range(n):
        p = {h: {} for h in ORD}
        for h, R in LOC[j].items(): p[h]['r'] = R
        for h, o in OFF[j].items(): p[h]['t'] = o
        for h, e in ESC[j].items(): p[h]['s'] = e
        if VI[j]['raiz'] is not None: p['Raiz'] = dict(r=RA[j][0], t=RA[j][1])
        out.append({h: d for h, d in p.items() if d})
    if bucle: out[-1] = out[0]
    return T, out

_guardado = {}
def poses(c):
    if c not in _guardado: _guardado[c] = armar(c)
    return _guardado[c]
def animar(m, solo=None):
    for c in DURA:
        if solo and c not in solo: continue
        T, Q = poses(c); m.clip(c, T, lambda t, Q=Q, T=T: Q[min(len(Q) - 1, int(round(t/T*(len(Q) - 1))))], FPS)
    return m


if __name__ == '__main__':
    import time
    t = time.time(); sal = sys.argv[1] if len(sys.argv) > 1 else os.path.join(C.RAIZ, 'juego3d/mascotas/astarco/Astarco.glb'); solo = set(sys.argv[2].split(',')) if len(sys.argv) > 2 else None; de = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0; m = C.construir(de, de >= 1.0); animar(m, solo); otras = [('PielBaja', C.construir(.45))] if not solo else []
    print(m.escribir_suave(sal, fps=FPS, otras=otras), sal, round(time.time() - t, 1), 's')
