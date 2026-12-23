"""Las animaciones de los cinco pollitos hoplitas. Todos hacen lo mismo, cada uno a su tamaño; la gracia la pone la tropa, que los hace llegar
tarde, tropezarse o quedarse dormidos por turno.

Una postura son números sueltos (bipedo.posturas) y resolver() los pasa a huesos. El arma y el escudo se piden en direcciones del pollito, no del
ala: así es fácil bajar la lanza o ponerse el escudo de techo. La cimera, la capa, la cola y el casco flojo se mueven solos, con resortes.
"""
import math, random
import numpy as np
from prismas import *
import bipedo
from bipedo import posturas, Inercia, hornear, punta, mezcla_giro, lleva, M_, seno, campana, ps, tramo, TAU, I3, Y1
Z_ = V(0, 0, 1)

BASE = dict(raiz_p=(0, 0, 0), raiz_r=(0, 0, 0), cuerpo=(0, 0, 0), sube=0.0, aplasta=1.0, cara=(0, 0, 0), cuello=0.0, alaD=(8, 0, 0), alaI=(10, 0, 0), arma_d=(0, 1, 0), arma_g=0.0, arma_p=(0, 0, 0), arma_e=1.0, escudo_d=(.62, .02, .60), escudo_p=(0, 0, 0), pataD=(0, 0), pataI=(0, 0), casq=(0, 0, 0), cierra=0.0, risa=0.0, susto=0.0, pico=0.0, corre=0.0, cola=0.0, fuego=0.0, lagrima=0.0)
AT = dict(cuerpo=0.0, cara=.02, alaD=.02, alaI=.02, arma_d=0.0)
con, mas, claves = posturas(BASE, AT, alzan=())

class Rig:
    """Lo que Inercia y hornear esperan de un esqueleto, en chiquito."""
    def __init__(s, m, ejes, tipo):
        s.m, s.raiz, s.tipo = m, 'Pollito', tipo; s.P = {n: m.piezas[n]['pivote'].copy() for n in m.orden}; s.padre = {n: m.piezas[n]['padre'] for n in m.orden}; s.fijas = {n for n in m.orden if m.piezas[n]['escala'] > .5 or n.startswith(('Cierra', 'Feliz', 'Susto'))}; s.ej = ejes; s.tic = 0.0
        C = s.P['Escudo']; s.ne = uni(uni(ejes['D'][1])*.8 + V(.35, 0, .45))
    def resolver(s, p):
        P, pad, o, W, pos = s.P, s.padre, {}, {None: I3}, {None: np.zeros(3)}; f = lambda k, i=0: float(p[k][i])
        def poner(n, R=I3, dt=None, e=None):
            if n not in P: return
            pa = pad[n]; d = P[n] - (P[pa] if pa else 0); q = {'r': R}
            if dt is not None: q['t'] = np.asarray(dt, float); d = d + q['t']
            if e is not None: q['s'] = e
            o[n] = q; W[n] = W[pa] @ R; pos[n] = pos[pa] + W[pa] @ d
        poner('Pollito', giro(*p['raiz_r']), p['raiz_p']); a = f('aplasta'); poner('Cuerpo', giro(*p['cuerpo']), (0, f('sube'), 0), np.array([a**-.5, a, a**-.5])); poner('Cabeza', giro(*p['cara']), (0, f('cuello'), 0), np.array([a**.35, a**-.7, a**.35])); dy, rx_, rz_ = p['casq']; poner('Casco', giro(rx_, 0, rz_), (0, dy, 0)); poner('PicoB', giro(x=f('pico'))); poner('LagrimaP', I3, (0, -.05*f('lagrima', 0), 0), max(.002, f('lagrima')))
        ci, ri, su = (min(1, max(0, f(k))) for k in ('cierra', 'risa', 'susto')); ab = 1 - max(ci, ri, su)
        for l, sg in (('D', 1), ('I', -1)):
            poner('Ojo' + l, e=np.array([1, max(.04, ab), max(.04, ab)]) if ab > .02 else .002); poner('Cierra' + l, e=max(.002, ci if ci > .5 else 0)); poner('Feliz' + l, e=max(.002, ri if ri > .5 else 0)); poner('Susto' + l, e=max(.002, su))
            le, ad, gi = p['ala' + l]; d0 = s.ej[l][0]; poner('Ala' + l, ry(math.radians(-sg*ad)) @ rz(math.radians(sg*le)) @ eje_giro(d0, math.radians(sg*gi))); h, pi = p['pata' + l]; poner('Pata' + l, rx(-math.radians(h))); poner('Pie' + l, rx(math.radians(h - pi)))
        R0 = W['Pollito']; A = W['AlaI']; d = R0 @ uni(p['arma_d']); poner('Arma', A.T @ lleva(R0 @ Y1, d) @ R0 @ ry(math.radians(f('arma_g'))), p['arma_p'], max(.002, f('arma_e'))); A = W['AlaD']; poner('Escudo', A.T @ lleva(R0 @ s.ne, R0 @ uni(p['escudo_d'])) @ R0, A.T @ R0 @ p['escudo_p'])
        poner('Colita', giro(x=-f('cola'))); poner('Capa0', rx(math.radians(-f('corre')*26))); poner('Capa1', rx(math.radians(-f('corre')*14))); fu = f('fuego'); poner('Fuego', W['Arma'].T @ R0 @ ry(.5*math.sin(s.tic*9)) if 'Arma' in W else I3, e=np.array([1, 1 + .16*math.sin(s.tic*14), 1])*max(.002, fu)) if 'Fuego' in P else None
        for n in s.m.orden:
            if n not in W and s.m.piezas[n]['escala'] > .5 and pad[n] in W: poner(n)
        return o, W, pos

def inercia(m, e):
    pu = lambda n: punta(m, e.P, n); N = [('Cimera', pu('Cimera'), 6.4, .22, 22, .6, .05, .02), ('Colita', pu('Colita'), 6.0, .24, 30, .8, .05, .01), ('Capa0', V(0, -.16, -.06), 4.4, .26, 62, 2.0, .20, .02)]
    if 'Tela' in e.P: N.append(('Tela', V(0, -.26, .02), 3.4, .24, 55, 2.4, .25, .02))
    return Inercia(e, [N, [('Capa1', V(0, -.16, -.04), 4.0, .22, 50, 1.8, .16, .02)]])

# ------------------------------------------------------------------------------ gestos
def B(**k): return con(**k)
def G(**k):
    """En guardia: agachado detrás del escudo, la lanza baja."""
    return con(**{**dict(cuerpo=(10, 0, 0), sube=-.030, aplasta=.95, cara=(-6, 0, 0), alaD=(34, 46, 0), alaI=(36, 10, 0), arma_d=(.05, .10, 1), arma_p=(0, .02, .0), escudo_d=(.10, .06, 1), pataD=(10, 0), pataI=(-14, 0)), **k})
def parpa(t, *c): return max(campana(t, x, .09) for x in c)
def respiro(t, T): return math.sin(TAU*t/T)

def firme(t, T=2.4): b = respiro(t, T/2); return con(aplasta=1 + .018*b, cara=(-3 + 1.0*b, 5*math.sin(TAU*t/T), 0), cierra=1.0*(parpa(t, .9, 1.9) > .4), alaD=(8 + 1.5*b, 0, 0), alaI=(10 + 1.5*b, 0, 0))
def descanso(t, T=4.0):
    b = respiro(t, T/2); g = curva([(0, 0), (.5, 26), (1.3, 28), (1.7, -20), (2.6, -24), (3.0, 0), (4, 0)], t); r = tramo(t, 2.9, 3.7, .15, .15)
    return con(aplasta=1 + .022*b, cuerpo=(0, 0, 3*math.sin(TAU*t/T)), cara=(4 - 10*r, g, 10*math.sin(TAU*t/T)*.5 + 12*r), cierra=1.0*(parpa(t, .3, 1.5, 2.8) > .4), alaD=(8 + 60*r, 20*r, 0), alaI=(10, 0, 0), arma_d=(-.06*math.sin(TAU*t/T), 1, .05), risa=1.0*(.55 < r))
def marcha(t, T=.64):
    a = TAU*t/T; s = math.sin(a); h = abs(math.sin(a)); return con(sube=.040*h, cuerpo=(5, 5*s, 6*s), aplasta=.96 + .07*h, cara=(-6, -5*s, -4*s), alaD=(16 + 8*s, 12*s, 0), alaI=(16 - 4*s, 14, 0), arma_d=(.03*s, 1, .10), pataD=(34*s, 20*max(0, s)), pataI=(-34*s, 20*max(0, -s)), corre=.35, cola=8*s, escudo_d=(.62, .02, .60))
def carga(t, T=.64):
    """Llevan a su general sobre el escudo: las dos alas arriba, el paso corto y la cara de no llorar."""
    a = TAU*t/T; s = math.sin(a); h = abs(math.sin(a)); return con(sube=.022*h - .012, cuerpo=(2, 0, 4*s), aplasta=.93 + .05*h, cara=(-4, 0, -3*s), alaD=(158, 16, 0), alaI=(158, 16, 0), arma_e=0.0, escudo_d=(.3, .2, -1), escudo_p=(-.13, -.17, -.17), pataD=(26*s, 16*max(0, s)), pataI=(-26*s, 16*max(0, -s)), lagrima=.55, cola=6*s)
def carrera(t, T=.36):
    a = TAU*t/T; s = math.sin(a); h = abs(math.cos(a)); return con(sube=.060*h, cuerpo=(20, 7*s, 8*s), aplasta=.93 + .13*h, cara=(-18, -6*s, 4*s), alaD=(46 + 26*math.sin(2*a), -18, 0), alaI=(40, 6, 0), arma_d=(-.05, .62, .78), pataD=(58*s, 30*max(0, s)), pataI=(-58*s, 30*max(0, -s)), corre=.75, pico=14, escudo_d=(.8, .1, .3))
def guardia(t, T=1.0): b = respiro(t, T); r = .6*math.sin(TAU*t*7/T); return G(sube=-.030 - .010*b, cara=(-6 + b, 1.2*r, 0), arma_d=(.05 + .008*r, .10 + .02*b, 1), cierra=1.0*(campana(t, .62, .06) > .4))
def _estocada(): a = G(); b = G(raiz_p=(0, 0, -.03), cuerpo=(-4, -14, 0), alaI=(30, -26, 0), arma_p=(0, .02, -.10), aplasta=1.04); d = G(raiz_p=(0, 0, .17), cuerpo=(20, 16, 0), alaI=(52, 40, 0), arma_p=(0, .02, .12), arma_d=(.04, .0, 1), aplasta=.93, pico=20, pataD=(30, 0), pataI=(-34, 0)); return claves([(0, a), (.16, b), (.25, d), (.36, d), (.60, a)])
def _lanzar():
    a = B(); b = B(cuerpo=(-14, -30, 0), alaI=(104, -30, 0), arma_d=(.02, .30, 1), cara=(-8, 26, 0), aplasta=1.06, pataD=(18, 0)); c = B(raiz_p=(0, .03, .06), cuerpo=(24, 24, 0), alaI=(84, 58, 0), arma_d=(.02, .06, 1), arma_p=(0, 0, .30), cara=(-16, -18, 0), aplasta=.92, pico=24); d = con(c, arma_e=0.0, arma_p=(0, 0, .9)); e_ = B(arma_e=0.0, cara=(-10, 0, 0), risa=1.0, aplasta=1.05, alaI=(130, 20, 0)); g = B(arma_e=0.0)
    return claves([(0, a), (.22, b), (.34, b), (.42, c), (.46, d), (.72, e_), (1.05, e_), (1.12, g), (1.13, g), (1.30, a)])
def _au():
    """«¡Au, au, au!»: tres saltitos con la lanza en alto."""
    a = B(); u = B(raiz_p=(0, .12, 0), aplasta=1.12, alaI=(118, 10, 0), alaD=(60, 30, 0), pico=30, cara=(-14, 0, 0), pataD=(-10, -24), pataI=(-10, -24)); d = B(aplasta=.86, sube=-.03, alaI=(66, 10, 0), alaD=(36, 24, 0), cara=(2, 0, 0)); K = [(0, a), (.10, d)]
    for i in range(3): K += [(.20 + .28*i, u), (.34 + .28*i, d)]
    return claves(K + [(1.10, a)])
def festejo(t, T=.72): a = math.pi*t/T; h = abs(math.sin(2*a)); s = math.sin(2*a); return con(raiz_p=(0, .17*h**.8, 0), raiz_r=(0, 0, 7*s), aplasta=.86 + .26*h, alaD=(74 + 44*math.sin(8*a), 0, 0), alaI=(112 + 10*s, 0, 0), arma_d=(-.18*s, 1, 0), risa=1.0, pico=20, cara=(-10, 0, 8*s), pataD=(-12, -30*h), pataI=(12, -30*h), cola=14*s)
def _susto(): a = B(); b = B(raiz_p=(0, .20, -.10), aplasta=1.20, susto=1.0, alaD=(120, 0, 0), alaI=(112, 0, 0), pico=34, casq=(.10, -8, 6), cara=(-12, 0, 0), pataD=(-20, -30), pataI=(20, -30), arma_d=(.3, 1, -.2)); c = B(raiz_p=(0, 0, -.16), aplasta=.80, susto=1.0, alaD=(48, 40, 0), alaI=(40, 20, 0), sube=-.04, pico=16); return claves([(0, a), (.10, b), (.20, b), (.34, c), (.70, con(c, aplasta=.97)), (1.0, a)])
def _tropiezo():
    a = B(corre=.8, cuerpo=(14, 0, 0)); b = B(raiz_p=(0, .06, .10), raiz_r=(46, 0, 0), alaD=(110, 0, 0), alaI=(100, 0, 0), susto=1.0, pico=30, arma_d=(.4, .3, 1), pataD=(-40, 0), pataI=(30, 0)); c = B(raiz_p=(0, .13, .30), raiz_r=(90, 0, 0), aplasta=.86, alaD=(96, 0, 0), alaI=(100, 0, 0), cierra=1.0, arma_d=(1, .06, .1), casq=(.05, 24, 0), pataD=(-10, 0), pataI=(-6, 0)); d = con(c, pataD=(30, 0), pataI=(-34, 0)); e_ = B(raiz_p=(0, .02, .22), raiz_r=(34, 0, 0), aplasta=.94, cierra=1.0, sube=-.03, arma_d=(.5, 1, .1), casq=(.02, 20, 6)); g = B(raiz_p=(0, 0, .10), cara=(0, 0, 0), raiz_r=(0, 0, 0), casq=(.01, 16, -4)); s1 = con(g, cara=(4, 34, 0)); s2 = con(g, cara=(4, -34, 0), casq=(0, 3, 0))
    return claves([(0, a), (.14, b), (.30, c), (.42, con(c, aplasta=.95)), (.62, c), (.74, d), (.86, con(d, pataD=(-34, 0), pataI=(30, 0))), (.98, d), (1.16, e_), (1.36, g), (1.46, s1), (1.56, s2), (1.66, s1), (1.76, s2), (1.95, B())])
def dormido(t, T=2.8): b = .5 - .5*math.cos(TAU*t/T); return con(cuerpo=(10 + 3*b, 0, 6), aplasta=.95 + .06*b, sube=-.02, cara=(20 + 6*b, 0, 12), cierra=1.0, pico=10*b, alaD=(6, 0, 0), alaI=(26, 24, 0), arma_d=(.10, 1, -.06), casq=(0, 8, 4))
def _saludo(): a = B(); b = B(cara=(-8, 0, 0), aplasta=1.05, alaD=(136, 34, 40), escudo_d=(.9, .3, -.2)); c = con(b, alaD=(142, 40, 40), aplasta=.98); return claves([(0, a), (.10, B(aplasta=.90, sube=-.02)), (.24, b), (.30, c), (.90, c), (1.05, con(b, alaD=(120, 10, 30))), (1.25, a)])
def bola(t, T=.5): a = 360*t/T; q = V(0, .40, .02); return con(raiz_p=V(0, .335 + .02*math.sin(2*TAU*t/T), 0) - giro(a) @ q, raiz_r=(a, 0, 0), cara=(58, 0, 0), cuello=-.16, aplasta=.92, alaD=(-14, 40, 0), alaI=(-10, 40, 0), cierra=1.0, arma_e=0.0, pataD=(70, 40), pataI=(70, 40), casq=(-.03, 0, 0))
def mareado(t, T=1.2): a = TAU*t/T; return con(raiz_r=(6*math.cos(a), 0, 9*math.sin(a)), cuerpo=(4*math.sin(a), 0, 5*math.cos(a)), cara=(8*math.cos(a), 0, 14*math.sin(a + .6)), cierra=1.0, pico=14, alaD=(26, 0, 0), alaI=(20, 0, 0), arma_d=(.18*math.sin(a), 1, .12*math.cos(a)), casq=(0, 6*math.cos(a), 9*math.sin(a - .5)))
def techo(t, T=.9): r = math.sin(TAU*t*6/T); b = respiro(t, T); return G(sube=-.055, aplasta=.88 + .01*b, cuerpo=(6, 0, 0), cara=(4, 1.5*r, 0), alaD=(150, 8, 0), escudo_p=(-.24, .60, .0), escudo_d=(-.10, 1, .22), alaI=(30, 10, 0), arma_d=(-.2, .9, .4), cierra=1.0*(b > .3))
def _salto(): a = G(); b = G(aplasta=.74, sube=-.05, pataD=(0, 0), pataI=(0, 0)); c = B(raiz_p=(0, .55, 0), raiz_r=(-10, 0, 0), aplasta=1.18, alaD=(100, 0, 0), alaI=(96, 20, 0), pico=30, arma_d=(0, .5, 1), pataD=(-30, -30), pataI=(16, -30), susto=0.0); d = B(raiz_p=(0, .20, 0), raiz_r=(16, 0, 0), aplasta=1.10, alaD=(120, 0, 0), alaI=(110, 20, 0), arma_d=(0, -.3, 1), pataD=(26, 0), pataI=(20, 0)); return claves([(0, a), (.14, b), (.42, c), (.60, d), (.70, b), (.95, a)])
def lloro(t, T=.9): b = abs(math.sin(math.pi*2*t/T)); return con(aplasta=.90 + .05*b, cuerpo=(12, 0, 0), sube=-.03, cara=(14 - 8*b, 0, 5*math.sin(TAU*t/T)), cierra=1.0, pico=22*b + 8, alaD=(88 + 6*b, 62, 30), alaI=(6, 0, 0), escudo_d=(.9, .3, -.2), lagrima=.4 + .6*((2*t/T) % 1.0), casq=(0, 4*b, 0))
def empuja(t, T=.8): a = TAU*t/T; s = math.sin(a); return con(raiz_r=(14, 0, 0), cuerpo=(10, 0, 5*s), aplasta=.94 + .04*abs(s), cara=(-16, 0, -4*s), alaD=(94, 74, 0), alaI=(94, 74, 0), arma_e=0.0, pataD=(40*s, 16*max(0, s)), pataI=(-40*s, 16*max(0, -s)), cierra=1.0*(abs(s) > .6), pico=8, escudo_d=(.2, .3, -1))

CLIPS = dict(Firme_loop=(2.4, firme), Descanso_loop=(4.0, descanso), Marcha_loop=(.64, marcha), Carga_loop=(.64, carga), Carrera_loop=(.36, carrera), Guardia_loop=(1.0, guardia), Estocada=(.60, _estocada), Lanzar=(1.30, _lanzar), Au=(1.10, _au), Festejo_loop=(.72, festejo), Susto=(1.0, _susto), Tropiezo=(1.95, _tropiezo), Dormido_loop=(2.8, dormido), Saludo=(1.25, _saludo), Bola_loop=(.50, bola), Mareado_loop=(1.2, mareado), Techo_loop=(.90, techo), Salto=(.95, _salto), Lloro_loop=(.90, lloro), Empuja_loop=(.80, empuja))

def efectos(nombre, T, e):
    """Z del que duerme, polvo del que corre o cae, y la llama del fósforo cuando va en serio."""
    d0 = V(.10, 1.02, .10)
    def fx(t, W, pos):
        d = {}
        if nombre == 'Dormido_loop':
            for i in range(3): u = (t/T + i/3) % 1.0; d[f'Zeta{i}'] = (pos['Cabeza'] + V(.16 + .16*u + .03*math.sin(6*u), .40 + .46*u, .06), rz(.3*math.sin(5*u)), suave(min(1, u*4))*suave(min(1, (1 - u)*3))*(.8 + .7*u))
        golpes = dict(Tropiezo=((.28, V(0, .03, .42)),), Salto=((.68, V(0, .02, 0)),), Susto=((.30, V(0, .02, -.16)),), Au=tuple((.32 + .28*i, V(0, .02, 0)) for i in range(3))).get(nombre, ())
        for t0, c in golpes:
            u = (t - t0)/.42
            if 0 < u < 1:
                for i in range(4): a = TAU*(i + .5)/4; q = 1 - (1 - u)**2; d[f'Polvo{i}'] = (c + V(math.cos(a)*.24*q, .03 + .07*q, math.sin(a)*.24*q), ry(u*2 + i), (.4 + .8*q)*(1 - u)**.7)
        return d
    return fx
def animar(m, ejes, tipo, solo=None):
    e = Rig(m, ejes, tipo); ine = inercia(m, e); llega = {}; bipedo.G_ = 9.8/.62; res = {}
    for nom, (T, f) in CLIPS.items():
        if solo and nom.split('_')[0] not in solo: continue
        g = f if nom.endswith('_loop') else f(); fue = 1.0 if nom in ('Guardia_loop', 'Estocada', 'Salto', 'Techo_loop') and tipo == 'Chispa' else 0.0
        def h(t, g=g, fue=fue): e.tic = t; p = g(t); p['fuego'][0] = max(p['fuego'][0], fue); return p
        res[nom] = hornear(m, e, ine, nom, T, h, 30, efectos(nom, T, e), sigue=False, calienta=2.4, asienta=.8)
    return e, res
