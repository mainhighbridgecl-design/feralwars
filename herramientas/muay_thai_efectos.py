"""Qué se ve en cada ataque del Tigre (fuego) y de la Pantera (electricidad). Un guion por ataque, en datos: lo leen la lámina, el video y el juego (muay_thai.gd).

GUION[clip] = [(qué, dict(...)), ...], en el lugar del mob (mira a +z) y en segundos del clip. n: pieza; p, a, b: lugares; d: hacia dónde; k: fuerza; r: bloques; t, t1: desde, hasta.
  arde: una parte del cuerpo encendida · estela: lo que deja al pasar · golpe: pega · piso: pisotón · columna: sube del piso (con espiras, si esp) · aura: todo él encendido
  onda: media luna que cruza de a hasta b · bala: una llama o una descarga que viaja · rayo: relámpago entre dos puntos (cielo: cae de arriba) · zona: el piso queda ardiendo o con corriente
  surco: una raja que revienta · tajos: las garras en el aire · junta: la energía viene hacia una pieza · chispazo: una descarga corta · dragon: la ulti (muay_thai_ulti.py)
Lo de cada parte del cuerpo que se enciende sale solo de la animación (luz=...): así lo que ves arder es justo lo que va a pegar.

    O = Obra('fuego'); O.hace(GUION['Volado']); s = muay_thai_fx.Sim(escena, clip, O.defs(), W)
"""
import math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import muay_thai_fx as F
from muay_thai_fx import *
A_ = lambda r, a: [[u, [*c[:3], c[3]*a]] for u, c in r]
FUE, RAY = [1, .47, .16], [.34, .60, 1.0]
SECO = [[0, [.10, .05, .04, 0]], [.2, [.10, .05, .04, .45]], [1, [.16, .12, .12, 0]]]
def mira(p, d=(0, 0, 1)):
    """Matriz de un lugar que mira hacia d."""
    z = uni(d); x = np.cross((0, 1, 0), z); x = uni(x) if np.linalg.norm(x) > 1e-3 else V(1, 0, 0); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, np.cross(z, x), z, p; return M
class Obra:
    def __init__(s, cual, sem=0): s.c, s.fu = cual, cual == 'fuego'; s.E, s.L, s.H, s.N, s.R, s.A, s.M, s.U, s.sem, s.i = [], [], [], {}, [], [], [], [], sem, 0
    def defs(s): return dict(emisores=s.E, luces=s.L, halos=s.H, nodos=s.N, rayos=s.R, aros=s.A, manchas=s.M)
    def hace(s, G):
        for q, d in G: getattr(s, q)(**d)
        return s
    # ------------------------------------------------ piezas sueltas
    def lugar(s, p, d=(0, 0, 1)): s.i += 1; n = f'P{s.i}'; M = mira(p, d); s.N[n] = lambda t: M; return n
    def va(s, f): s.i += 1; n = f'V{s.i}'; s.N[n] = f; return n
    def em(s, **k): s.E.append(emisor(**{**dict(suave=.10), **k}))
    def llama(s, **k): s.em(**{**dict(tex='fogata', curva=LLAMA, rampa=FUEGO, giro=[-3, 3]), **k})
    def lengua(s, **k): s.em(**{**dict(tex='lengua', curva=LLAMA, rampa=A_(FUEGO, 1.15), alinear=True, estira=.07, est_max=2.1), **k})
    def brasa(s, **k): s.em(**{**dict(tex='chispa', rampa=CENIZA, alinear=True, estira=.08, est_max=4, suave=.05), **k})
    def plasma(s, **k): s.em(**{**dict(tex='fogata', curva=LLAMA, rampa=PLASMA, giro=[-7, 7]), **k})
    def pelo(s, **k): s.em(**{**dict(tex='trazo', rampa=CHISPA_R, alinear=True, estira=.42, est_max=7, suave=.05), **k})
    def mota(s, **k): s.em(**{**dict(tex='chispa', rampa=MOTA_R, suave=.05), **k})
    def humo(s, **k): s.em(**{**dict(tex='humo', add=False, curva=CRECE, rampa=HUMO if s.fu else HUMO_R, giro=[-.7, .7], suave=.35), **k})
    def luz(s, energia, alcance, **k): s.L.append(luz(**{**dict(color=FUE if s.fu else RAY, energia=energia*(1 if s.fu else 1.2), alcance=alcance, parpadeo=.10 if s.fu else .34), **k}))
    def halo(s, tam, a=.4, tex='suave', **k): s.H.append(halo(**{**dict(tex=tex, tam=tam, color=([3.0, 1.0, .16] if tex == 'suave' else [3.4, 1.9, .75])*1 + [a] if s.fu else ([.30, 1.0, 3.1] if tex == 'suave' else [1.7, 2.6, 3.8]) + [a]), **k}))
    def aro(s, t, dura, r0, r1, n='Mundo', p=(0, .05, 0), a=1.0, mira='y', **k): s.A.append(aro(t, dura, r0, r1, [3.4, 1.35, .26] if s.fu else [.9, 2.2, 3.9], n, p, a, mira, **k))
    def quemado(s, t, dura, r, n='Mundo', p=(0, 0, 0), a=.75, **k): s.M.append(mancha(t, dura, r, [.012, .006, .004] if s.fu else [.006, .008, .014], n, p, a*(1 if s.fu else .8), **k))
    # ------------------------------------------------ el cuerpo
    def arde(s, n, t, t1, k=1.0, p=(0, 0, 0), luz=1.0):
        q = dict(nodo=n, pos=list(p), sin_escala=True, ventana=[t, t1])
        if s.fu: s.llama(cantidad=int(42*k**.5), vida=.36, radio=.10*k, vel=[.4, 1.4], abre=35, grav=[0, 1.6, 0], turb=.2, tam=[.19*k, .44*k], **q); s.brasa(cantidad=9, vida=.6, radio=.12*k, abre=120, vel=[.5, 2.2], grav=[0, -1.5, 0], tam=[.03, .07], **q)
        else:
            s.plasma(cantidad=int(13*k**.5), vida=.19, radio=.09*k, vel=[.2, .8], abre=180, tam=[.17*k, .36*k], **q); s.pelo(cantidad=16, vida=.30, radio=.08*k, abre=180, vel=[1.2, 4.6], grav=[0, -5, 0], amort=2, tam=[.024, .046], **q); s.mota(cantidad=6, vida=.55, radio=.2*k, abre=180, vel=[.2, 1.1], turb=.5, tam=[.03, .07], **q)
            def arcos(R, tt, S):
                if not t <= tt < t1: return
                az = np.random.default_rng(abs(int(tt*24))*7919 + len(n)*31 + ord(n[-1]) + int(p[1]*50)); P = S.punto(tt, n, p)
                for _ in range(2): d = uni(az.normal(0, 1, 3)); u = uni(np.cross(d, (.3, 1, .2))); a = az.uniform(0, TAU); R.arco(P, u, np.cross(d, u), az.uniform(.12, .22)*k, a, a + az.uniform(2, 5), az, .0065*k**.5, CIAN, .95, .25)
                if az.random() < .45: R.rayo(P, P + uni(az.normal(0, 1, 3))*az.uniform(.25, .6)*k, az, .007, AZUL if az.random() < .7 else VIOLETA, 1.0, ramas=2)
            s.R.append(arcos)
        s.halo(1.05*k, .24, **q); s.luz(3.0*k*luz, 2.4, **q)
    def estela(s, n, t, t1, k=1.0, p=(0, 0, 0), dura=.15):
        q = dict(nodo=n, pos=list(p), sin_escala=True, ventana=[t, t1])
        if s.fu: s.llama(cantidad=int(150*k), vida=.26, radio=.06, vel=[0, .6], abre=180, grav=[0, 1.2, 0], tam=[.24*k, .56*k], **q); s.brasa(cantidad=int(40*k), vida=.45, radio=.08, vel=[.3, 2.0], abre=180, tam=[.03, .07], **q)
        else: s.plasma(cantidad=int(46*k), vida=.17, radio=.05, vel=[0, .5], abre=180, tam=[.18*k, .40*k], **q); s.pelo(cantidad=int(60*k), vida=.24, radio=.06, vel=[1.0, 4.0], abre=180, amort=2, tam=[.022, .045], **q)
        def cinta(R, tt, S):
            a, b = max(t, tt - dura), min(tt, t1)
            if not t <= tt < t1 + dura or b - a < .012: return
            m = max(4, int((b - a)*90)); P = np.array([S.punto(x, n, p) for x in np.linspace(a, b, m)])
            if np.linalg.norm(P[-1] - P[0]) < .05: return
            f = 1 - lim((tt - t1)/dura); az = np.random.default_rng(int(tt*30)*13 + ord(n[0])); w = np.linspace(0, 1, m)**.8
            for j in range(m - 1):          # cinta que se afina hacia atrás
                g = w[j]*.5 + w[j + 1]*.5
                if s.fu: R.linea(P[j:j + 2], .030*k*g + .002, V(3.2, .80, .08), 1.0*g*f, -.42*g, 1.0, 8, 1.0)
            if not s.fu:
                for c_, ww, l_ in ((CIAN, .017, 1.2), (AZUL, .010, .9), (VIOLETA, .008, .8)): Q = F.quiebra(P + az.normal(0, .03*k, P.shape), az, .13, 2); R.linea(Q, ww*k, c_, l_*f, 1.0, 1.0, 12, .15)
        s.R.append(cinta)
    def junta(s, n, t, t1, k=1.0, p=(0, 0, 0)):
        q = dict(nodo=n, pos=list(p), sin_escala=True)
        if s.fu: s.llama(ventana=[t, t1 - .06], cantidad=int(46*k), vida=.42, radio=1.3*k, vel=[0, .1], vel_radial=[-3.4*k, -2.6*k], tam=[.16, .36], curva=[[0, .3], [.6, 1], [1, .2]], **q); s.brasa(ventana=[t, t1 - .08], cantidad=int(70*k), vida=.46, radio=1.7*k, vel=[0, .1], vel_radial=[-4.0*k, -3.0*k], tam=[.03, .07], **q)
        else:
            s.mota(ventana=[t, t1 - .06], cantidad=int(80*k), vida=.40, radio=1.8*k, vel=[0, .1], vel_radial=[-4.8*k, -3.6*k], tam=[.035, .09], **q)
            def vienen(R, tt, S):
                if not t <= tt < t1: return
                az = np.random.default_rng(int(tt*22)*41 + 3); P = S.punto(tt, n, p); u = lim((tt - t)/(t1 - t))
                for _ in range(int(1 + 3*u)): d = uni(az.normal(0, 1, 3)); R.rayo(P + d*az.uniform(.5, 1.3)*k, P, az, .009, AZUL if az.random() < .6 else VIOLETA, 1.0, .2, ramas=2)
                for _ in range(2): d = uni(az.normal(0, 1, 3)); u_ = uni(np.cross(d, (.3, 1, .2))); a = az.uniform(0, TAU); R.arco(P, u_, np.cross(d, u_), (.10 + .16*u)*k, a, a + az.uniform(3, 6), az, .009, CIAN, 1.1, .16)
            s.R.append(vienen); s.halo(.55*k, .9, ventana=[t, t1], curva_t=[[t, .1], [t1, 1.2]], **{**q, 'color': [2.6, 3.4, 4.2, .85]})
        s.halo(1.9*k, .40, ventana=[t, t1], curva_t=[[t, .2], [t1, 1.2]], **q); s.halo(2.2*k, .55, 'destello', ventana=[t, t1], curva_t=[[t, .1], [t1, 1.2]], **q); s.luz(9*k, 4, ventana=[t, t1], curva_t=[[t, .1], [t1, 1]], **q)
    def aura(s, t, t1, k=1.0, r=.75):
        q = dict(nodo='Mundo', ventana=[t, t1])
        if s.fu: s.lengua(pos=[0, .02, 0], cantidad=int(80*k), vida=.60, forma='anillo', anillo=[r, .10], vel=[1.2, 3.4], abre=8, vel_radial=[-.8, .2], vel_tangente=[.8, 2.0], tam=[.26*k, .66*k], **q); s.brasa(pos=[0, .3, 0], cantidad=int(26*k), vida=1.1, forma='disco', radio=r*1.2, vel=[.8, 2.6], abre=20, turb=.6, tam=[.03, .08], **q)
        else:
            s.mota(pos=[0, .1, 0], cantidad=int(46*k), vida=.95, forma='disco', radio=r*1.3, vel=[.8, 3.2], abre=14, turb=.7, tam=[.03, .09], **q)
            def corre(R, tt, S):
                if not t <= tt < t1: return
                az = np.random.default_rng(int(tt*22)*17 + 11); b = S.W[:3, 3]
                for _ in range(int(2 + 3*k)): a = az.uniform(0, TAU); r_ = r*az.uniform(.5, 1.3); p0 = b + V(math.sin(a)*r_, .02, math.cos(a)*r_); a2 = a + az.uniform(-.7, .7); R.rayo(p0, p0 + V(math.sin(a2), 0, math.cos(a2))*az.uniform(.5, 1.2)*k, az, .009, AZUL, .9, .2, ramas=2, piso=p0[1])
                C = [S.punto(tt, x) for x in ('Cadera', 'Pecho', 'Cabeza', 'BrazoD', 'BrazoI', 'CanillaD', 'CanillaI')]
                for _ in range(int(3 + 4*k)): c = C[int(az.integers(len(C)))]; a = az.uniform(0, TAU); u = V(math.cos(a), 0, math.sin(a)); v = uni(V(-math.sin(a)*.3, 1, math.cos(a)*.3)) if az.random() < .5 else np.cross(u, Y); R.arco(c, u, v, az.uniform(.22, .40), az.uniform(0, 3), az.uniform(3.4, 6.2), az, .0075, CIAN, .9, .2)
                if az.random() < .5*k: a = az.uniform(0, TAU); R.rayo(b + V(math.sin(a)*r*1.4, .02, math.cos(a)*r*1.4), C[int(az.integers(1, 5))], az, .012, CIAN, 1.1, .16, ramas=3)
            s.R.append(corre)
        s.halo(2.6*k, .16, nodo='Pecho', sin_escala=True, ventana=[t, t1]); s.luz(5.5*k, 4.5, pos=[0, .7, .4], **q)
    # ------------------------------------------------ donde pega
    def golpe(s, p, t, d=(0, 0, 1), k=1.0, n=None):
        n = n or s.lugar(p, d); q = dict(nodo=n, ventana=[t, t + .02], una_vez=True); c = k**.6
        if s.fu:
            s.llama(cantidad=int(44*k) + 6, vida=.40, radio=.06, dir=[0, .15, 1], dir_mundo=False, abre=120, vel=[1.4, 6.5], amort=5.5, tam=[.26*c, .82*c], **q); s.lengua(cantidad=int(18*k) + 4, vida=.32, radio=.05, dir=[0, .2, 1], dir_mundo=False, abre=80, vel=[4, 11], amort=5, tam=[.30*c, .66*c], **q); s.brasa(cantidad=int(62*k) + 8, vida=.70, radio=.05, dir=[0, .25, 1], dir_mundo=False, abre=78, vel=[2.5, 11], grav=[0, -8, 0], amort=1.4, tam=[.03, .085], **q); s.humo(cantidad=int(7*k) + 2, vida=.75, radio=.08, vel=[.3, 1.6], abre=180, tam=[.35*c, .85*c], rampa=SECO, **q)
        else:
            s.pelo(cantidad=int(80*k) + 10, vida=.46, radio=.04, dir=[0, .25, 1], dir_mundo=False, abre=100, vel=[3, 16], grav=[0, -8, 0], amort=2.4, tam=[.028, .062], **q); s.plasma(cantidad=int(16*k) + 4, vida=.24, radio=.05, vel=[.8, 4.5], abre=180, amort=5, tam=[.28*c, .74*c], **q); s.mota(cantidad=int(18*k) + 4, vida=.8, radio=.1, vel=[.6, 3.4], abre=180, amort=1.5, turb=.5, tam=[.03, .09], **q)
            def saltan(R, tt, S):
                if not t <= tt < t + .17: return
                az = np.random.default_rng(int(tt*26)*53 + int(t*1000)); M = S.nodo(tt, n); P = M[:3, 3]; f = 1 - (tt - t)/.17
                for i in range(int(5 + 6*k)): e = uni(M[:3, 2]*.55 + az.normal(0, .75, 3)); R.rayo(P, P + e*az.uniform(.45, 1.35)*c, az, (.016 if i < 2 else .009)*c*(.4 + .6*f), CLARO_R if i < 2 else AZUL if i % 3 else VIOLETA, 1.2*(.3 + .7*f), ramas=3)
            s.R.append(saltan)
        s.halo(2.1*c, .72, 'destello', nodo=n, ventana=[t - .001, t + .13], curva_t=[[t, 1.0], [t + .04, 1.1], [t + .13, .1]]); s.halo(1.5*c, .20, nodo=n, ventana=[t, t + .26], curva_t=[[t, 1.2], [t + .26, .2]]); s.aro(t, .28, .12, 1.0*c, n, (0, 0, .04), .95, 'z'); s.luz(15*k, 4.6, nodo=n, ventana=[t, t + .34], curva_t=[[t, 1.3], [t + .08, .8], [t + .34, 0]])
    def piso(s, p, t, r=1.2, k=1.0, grietas=True, n=None):
        p = (p[0], 0, p[2]); n = n or s.lugar(p); q = dict(nodo=n, ventana=[t, t + .02], una_vez=True); c = k**.5
        if s.fu:
            s.lengua(pos=[0, .03, 0], cantidad=int(70*k), vida=.58, forma='anillo', anillo=[.30*r, .06], vel=[1.2, 4.2], abre=12, vel_radial=[1.8*r, 3.8*r], amort=2.8, tam=[.34*c, .86*c], **q); s.llama(pos=[0, .05, 0], cantidad=int(60*k), vida=.60, forma='anillo', anillo=[.30*r, .06], vel=[.5, 2.2], abre=18, vel_radial=[2.0*r, 4.6*r], amort=3, tam=[.34*c, 1.0*c], rampa=BRAVO, **q); s.brasa(cantidad=int(80*k), vida=1.0, radio=.2, abre=62, vel=[2.5, 9], grav=[0, -9, 0], tam=[.035, .095], **q)
            s.llama(pos=[0, .03, 0], cantidad=int(34*k*r), vida=.55, forma='disco', radio=.75*r, vel=[.5, 1.6], abre=12, tam=[.18, .50], nodo=n, ventana=[t + .1, t + .75])
        else:
            s.pelo(cantidad=int(110*k), vida=.60, radio=.2, abre=70, vel=[3, 13], grav=[0, -11, 0], amort=1.2, tam=[.03, .07], **q); s.mota(cantidad=int(40*k), vida=.95, forma='disco', radio=.8*r, vel=[.8, 3.6], abre=14, turb=.7, tam=[.035, .10], **q); s.plasma(pos=[0, .08, 0], cantidad=int(34*k), vida=.30, forma='anillo', anillo=[.3*r, .06], vel=[.3, 1.4], abre=20, vel_radial=[2.4*r, 5.4*r], amort=4, tam=[.40*c, 1.0*c], **q)
        s.humo(pos=[0, .1, 0], cantidad=int(26*k), vida=1.1, forma='anillo', anillo=[.4*r, .08], vel=[.2, 1.0], abre=30, vel_radial=[1.2*r, 3.2*r], amort=2.4, tam=[.5*c, 1.3*c], **q); s.aro(t, .42, .25, 1.5*r, n, (0, .04, 0)); s.aro(t + .05, .55, .25, 2.1*r, n, (0, .06, 0), .7); s.quemado(t, 2.4, .95*r, n)
        s.halo(3.2*c*r**.5, .60, 'destello', nodo=n, pos=[0, .25, 0], ventana=[t - .001, t + .17], curva_t=[[t, 1.0], [t + .04, 1.1], [t + .17, .1]]); s.luz(20*k, 5.5 + r, nodo=n, pos=[0, .5, 0], ventana=[t, t + .75], curva_t=[[t, 1.3], [t + .12, .8], [t + .75, 0]])
        if not grietas: return
        def rajas(R, tt, S):
            dura = 1.5 if s.fu else .85
            if not t <= tt < t + dura: return
            C = S.nodo(tt, n)[:3, 3]; a_ = 1 - lim((tt - t - .3)/(dura - .3)); u = lim((tt - t)/.10); y = C[1] + .02
            az = np.random.default_rng(int(t*1000) if s.fu else int(tt*22)*37 + int(t*1000)); m = int((7 if s.fu else 5 + 6*a_)*c) + 2
            for i in range(m):
                g = TAU*(i + az.uniform(-.3, .3))/m; L_ = az.uniform(.6, 1.45)*r*u; e = V(math.sin(g), 0, math.cos(g)); P = F.quiebra([C + e*.12, C + e*(.12 + L_)], az, .14 if s.fu else .18, 4); P[:, 1] = y
                if s.fu: R.linea(P, .017*c*(.4 + .6*a_), V(3.6, .85, .07), 1.3*a_, 0.0, 1.6, 7, .15)
                else: R.linea(P, .014*c*(.4 + .6*a_), CIAN if i % 3 else VIOLETA, .25 + .9*a_, 1.0, 1.0, 13, .3); j = int(az.integers(2, len(P) - 2)); g2 = g + az.uniform(-1.2, 1.2); Q = F.quiebra([P[j], P[j] + V(math.sin(g2), 0, math.cos(g2))*L_*.5], az, .2, 3); Q[:, 1] = y; R.linea(Q, .009*c, AZUL, a_, .9, .9, 12, .2)
        s.R.append(rajas)
    def columna(s, p, t, dura=.45, r=.7, alto=1.0, k=1.0, esp=True):
        n = s.lugar((p[0], 0, p[2])); q = dict(nodo=n, ventana=[t, t + dura]); c = k**.5
        if s.fu:
            s.llama(pos=[0, .05, 0], cantidad=int(130*k), vida=.60, forma='anillo', anillo=[r, .05], vel=[2.4*alto, 6.4*alto], abre=8, vel_radial=[-.2, .5], vel_tangente=[1.5, 3], tam=[.55*c, 1.25*c], rampa=BRAVO, suave=.15, **q); s.lengua(pos=[0, .05, 0], cantidad=int(80*k), vida=.52, forma='anillo', anillo=[r*1.05, .10], vel=[3.0*alto, 7.5*alto], abre=8, vel_tangente=[1.5, 3.5], tam=[.45*c, 1.0*c], suave=.12, **q); s.humo(pos=[0, .4, 0], cantidad=int(24*k), vida=.95, forma='anillo', anillo=[r*.8, .2], vel=[2.2*alto, 5*alto], abre=14, tam=[.6*c, 1.4*c], rampa=SECO, nodo=n, ventana=[t + .06, t + dura])
        else:
            s.mota(cantidad=int(120*k), vida=.8, forma='disco', radio=r*1.2, vel=[2.0*alto, 7*alto], abre=8, turb=.6, tam=[.04, .11], **q); s.plasma(pos=[0, .1, 0], cantidad=int(50*k), vida=.24, forma='anillo', anillo=[r*.8, .08], vel=[2.5*alto, 7*alto], abre=8, tam=[.5*c, 1.1*c], **q)
            def baja(R, tt, S):
                if not t <= tt < t + dura: return
                az = np.random.default_rng(int(tt*24)*29 + int(t*1000)); C = S.nodo(tt, n)[:3, 3]; f = 1 - (tt - t)/dura
                for i in range(int(1 + 2*k)): R.rayo(C + V(az.normal(0, .9), 11, az.normal(0, .9)), C + V(az.normal(0, .12), .02, az.normal(0, .12)), az, (.034 if i == 0 else .015)*c*(.45 + .55*f), CLARO_R if i == 0 else CIAN, 1.4*(.4 + .6*f), .13, 8, ramas=8, larga=.24)
            s.R.append(baja)
        if esp:
            for j in (0, 1):
                def f(tt, j=j): u = lim((tt - t)/.52); a = TAU*(2.35*(1 - (1 - u)**1.7)) + math.pi*j; r_ = (r*1.35)*(1 - .32*u); M = np.eye(4); M[:3, 3] = (p[0] + math.sin(a)*r_, .15 + 2.0*alto*u, p[2] + math.cos(a)*r_); return M
                m = s.va(f)
                if s.fu: s.llama(nodo=m, ventana=[t, t + .54], cantidad=int(170*k), vida=.55, radio=.08, vel=[.1, .8], abre=40, grav=[0, .5, 0], tam=[.34*c, .80*c], giro=[-2.5, 2.5])
                else: s.plasma(nodo=m, ventana=[t, t + .54], cantidad=int(50*k), vida=.22, radio=.05, vel=[0, .5], abre=180, tam=[.24*c, .52*c]); s.pelo(nodo=m, ventana=[t, t + .54], cantidad=int(50*k), vida=.3, radio=.05, vel=[1, 4], abre=180, tam=[.025, .05])
                def tira(R, tt, S, m=m):
                    a, b = max(t, tt - .24), min(tt, t + .54)
                    if not t <= tt < t + .78 or b - a < .02: return
                    P = np.array([S.punto(x, m) for x in np.linspace(a, b, 16)]); f_ = 1 - lim((tt - t - .54)/.24)
                    if s.fu: [R.linea(P[i:i + 2], .034*c*(i/15) + .002, V(3.3, .85, .09), f_*i/15, -.45*i/15, 1.0, 8, 1.0) for i in range(15)]
                    else: az = np.random.default_rng(int(tt*24)*5 + 2); [R.linea(F.quiebra(P, az, .12, 2), w, c_, 1.1*f_, 1.0, 1.0, 12, .2) for c_, w in ((CIAN, .020*c), (AZUL, .011*c))]
                s.R.append(tira)
        s.aro(t, .5, .3, r*2.6, n, (0, .05, 0)); s.quemado(t, 2.2, r*1.5, n); s.luz(22*k, 6.5, nodo=n, pos=[0, 1.1*alto, 0], ventana=[t, t + dura + .4], curva_t=[[t, 1.3], [t + .1, 1], [t + dura, .7], [t + dura + .4, 0]]); s.halo(3.4*c*alto, .13, nodo=n, pos=[0, 1.0*alto, 0], ventana=[t, t + dura + .2], curva_t=[[t, 1.2], [t + dura + .2, .2]])
    # ------------------------------------------------ lo que viaja
    def bala(s, a, b, t, t1, k=1.0, arco=.0, n=None):
        """De a (o de la pieza n) hasta b. No revienta sola: eso es un golpe o un piso aparte."""
        a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; L_ = float(np.linalg.norm(d))
        def f(tt): u = lim((tt - t)/(t1 - t)); x = a + d*u + V(0, arco*4*u*(1 - u), 0); e = d + V(0, arco*4*(1 - 2*u), 0); return mira(x, e)
        m = s.va(f); q = dict(nodo=m, ventana=[t, t1]); c = k**.6
        if s.fu:
            s.llama(cantidad=int(100*k), vida=.24, radio=.10*c, vel=[.2, 1.4], abre=180, tam=[.34*c, .84*c], **q); s.lengua(cantidad=int(46*k), vida=.22, radio=.10*c, dir=[0, 0, -1], dir_mundo=False, abre=18, vel=[2, 6], tam=[.40*c, .90*c], **q); s.brasa(cantidad=int(44*k), vida=.55, radio=.1, dir=[0, .1, -1], dir_mundo=False, abre=50, vel=[1, 5], grav=[0, -3, 0], tam=[.03, .08], **q); s.halo(2.0*c, .5, **q)
        else:
            s.plasma(cantidad=int(26*k), vida=.13, radio=.08*c, vel=[.2, 1.2], abre=180, tam=[.36*c, .84*c], **q); s.pelo(cantidad=int(70*k), vida=.30, radio=.08*c, abre=180, vel=[2, 8], grav=[0, -5, 0], amort=2, tam=[.028, .055], **q); s.halo(1.9*c, .5, **q); s.halo(.62*c, .95, **{**q, 'color': [2.8, 3.5, 4.3, .95]})
            def hilo(R, tt, S):
                if not t <= tt < t1 + .12: return
                az = np.random.default_rng(int(tt*26)*61 + 5); H = S.punto(min(tt, t1 - .001), m); f_ = 1 - lim((tt - t1)/.12); O = S.punto(tt, n) if n else S.W[:3, :3] @ a + S.W[:3, 3]
                for i in range(3): R.rayo(O, H, az, (.030 if i == 0 else .013)*c*f_ + .002, CLARO_R if i == 0 else AZUL if i == 1 else VIOLETA, 1.3*f_, .10 + .05*i, ramas=6 if i == 0 else 3, larga=.22)
                if tt < t1:
                    for _ in range(3): e = uni(az.normal(0, 1, 3)); u = uni(np.cross(e, (.3, 1, .2))); g = az.uniform(0, TAU); R.arco(H, u, np.cross(e, u), az.uniform(.18, .34)*c, g, g + az.uniform(3, 6), az, .010*c, CIAN, 1.1, .16)
                    for _ in range(2): R.rayo(H, V(H[0] + az.normal(0, .5), S.W[1, 3] + .02, H[2] + az.normal(0, .5)), az, .011, CIAN, 1.0, .18, ramas=3)
            s.R.append(hilo)
        s.luz(12*k, 4.6, **q)
    def onda(s, a, b, t, t1, w=1.1, k=1.0, alza=.55, baja=False):
        """Una media luna que avanza de a hasta b. baja: a ras de piso, y lo deja encendido."""
        a, b = np.asarray(a, float), np.asarray(b, float); d = uni(b - a); x = uni(np.cross(Y, d)); m = 7; c = k**.6; N = []
        for i in range(m):
            g = -1 + 2*i/(m - 1); o = x*g*w - d*(g*g)*w*.62 + V(0, (1 - g*g)*alza*.0 + (abs(g)*alza if not baja else 0), 0)
            def f(tt, o=o): u = lim((tt - t)/(t1 - t)); return mira(a + (b - a)*u + o*(.45 + .55*lim((tt - t)/.12)), b - a)
            n = s.va(f); N.append(n); q = dict(nodo=n, ventana=[t, t1]); z = 1 - .45*abs(g)
            if s.fu: s.llama(cantidad=int(34*k*z), vida=.32, radio=.08, vel=[.3, 1.4], abre=60, grav=[0, 1.4, 0], tam=[.34*c*z, .86*c*z], **q); s.lengua(cantidad=int(16*k), vida=.30, radio=.08, dir=[0, .5 if baja else .15, -1], dir_mundo=False, abre=18, vel=[2.5, 6], tam=[.40*c*z, .86*c*z], **q)
            else: s.plasma(cantidad=int(10*k), vida=.15, radio=.06, vel=[.2, 1.0], abre=180, tam=[.30*c*z, .66*c*z], **q); s.pelo(cantidad=int(16*k), vida=.30, radio=.08, abre=180, vel=[1.5, 6], grav=[0, -5, 0], tam=[.026, .05], **q)
        if s.fu: s.brasa(nodo=N[m//2], ventana=[t, t1], cantidad=int(70*k), vida=.7, forma='caja', caja=[w*.8, .15, .15], vel=[.8, 4], abre=60, grav=[0, -3, 0], tam=[.03, .08])
        def filo(R, tt, S):
            if not t + .02 <= tt < t1: return
            P = np.array([S.punto(tt, n) for n in N]); az = np.random.default_rng(int(tt*26)*7 + 1); u = np.linspace(0, m - 1, 25); P = np.stack([np.interp(u, np.arange(m), P[:, i]) for i in range(3)], 1)
            if s.fu: R.linea(P, .046*c, V(3.5, 1.0, .12), 1.1, -.65, 1.2, 9, .1)
            else:
                for c_, ww, l_, ch in ((CLARO_R, .026, 1.3, .08), (CIAN, .014, 1.1, .16), (VIOLETA, .010, .9, .2)): R.linea(F.quiebra(P[::3], az, ch, 3), ww*c, c_, l_, 1.0, 1.0, 13, .2)
                for _ in range(3): j = int(az.integers(3, 22)); R.rayo(P[j], P[j] - (S.W[:3, :3] @ d)*az.uniform(.5, 1.4) + az.normal(0, .2, 3), az, .010, AZUL, 1.0, ramas=3)
        s.R.append(filo); s.luz(13*k, 5, nodo=N[m//2], ventana=[t, t1], pos=[0, .15, 0]); s.halo(2.3*c, .30, nodo=N[m//2], ventana=[t, t1])
        if baja: s.zona(a*V(1, 0, 1), b*V(1, 0, 1), t, t1 + .9, w*.8, k*.7, sale=t1 - t)
    def zona(s, a, b, t, t1, w=.6, k=1.0, sale=.4):
        """Una franja del piso que queda encendida de a hasta b. sale: cuánto tarda en llegar a la punta."""
        a, b = np.asarray(a, float), np.asarray(b, float); L_ = float(np.linalg.norm(b - a)); m = max(2, int(L_/.55)); d = uni(b - a); x = uni(np.cross(Y, d))
        for i in range(m):
            u = (i + .5)/m; p = a + (b - a)*u; t0 = t + sale*u
            if s.fu: n = s.lugar(p, d); s.llama(nodo=n, pos=[0, .03, 0], ventana=[t0, t1], cantidad=int(8*k) + 2, vida=.62, forma='caja', caja=[w*.8, .02, L_/m*.6], vel=[.5, 1.5], abre=10, tam=[.26, .66], rampa=BRAVO); s.lengua(nodo=n, pos=[0, .02, 0], ventana=[t0, t1], cantidad=int(26*k) + 3, vida=.50, forma='caja', caja=[w*.8, .02, L_/m*.6], vel=[1.0, 3.0], abre=9, tam=[.26, .70], estira=.09, est_max=2.4)
            if i % 2 == 0: n = s.lugar(p); s.quemado(t0, t1 - t0 + .8, w*1.25, n, a=.6); s.luz(2.2*k if s.fu else 2.6*k, 2.6, nodo=n, pos=[0, .3, 0], ventana=[t0, t1])
        if not s.fu:
            s.mota(nodo=s.lugar((a + b)/2, d), pos=[0, .05, 0], ventana=[t + sale*.5, t1], cantidad=int(9*k*L_), vida=.7, forma='caja', caja=[w, .03, L_*.5], vel=[.5, 2.2], abre=14, tam=[.03, .08])
            def corre(R, tt, S):
                if not t <= tt < t1: return
                az = np.random.default_rng(int(tt*20)*71 + 3); u1 = lim((tt - t)/max(.01, sale)); f = min(1, (t1 - tt)/.35); W = S.W
                for _ in range(int((2 + .9*L_)*k)): u = az.uniform(0, u1); p0 = a + (b - a)*u + x*az.uniform(-w, w)*.8; p1 = p0 + d*az.uniform(-.8, .8) + x*az.uniform(-.6, .6)*w; A, B = W[:3, :3] @ p0 + W[:3, 3] + V(0, .03, 0), W[:3, :3] @ p1 + W[:3, 3] + V(0, .03, 0); R.rayo(A, B, az, .010, CIAN if az.random() < .5 else AZUL, f, .2, ramas=3, piso=A[1])
                if az.random() < .5*k: u = az.uniform(0, u1); p0 = W[:3, :3] @ (a + (b - a)*u) + W[:3, 3]; R.rayo(p0 + V(0, .02, 0), p0 + V(az.normal(0, .3), az.uniform(.4, 1.0), az.normal(0, .3)), az, .010, CIAN, f, ramas=2)
            s.R.append(corre)
    # ------------------------------------------------ lo demás
    def rayo(s, t, dura=.18, a=None, b=None, na=None, nb=None, k=1.0, ramas=6, hebras=2, ch=.12, piso=False):
        """Relámpago entre dos lugares, o dos piezas. En el fuego no existe: ahí es una lengua derecha."""
        def f(R, tt, S):
            if not t <= tt < t + dura: return
            az = np.random.default_rng(int(tt*26)*43 + int(t*777)); W = S.W; A = S.punto(tt, na) if na else W[:3, :3] @ np.asarray(a, float) + W[:3, 3]; B = S.punto(tt, nb) if nb else W[:3, :3] @ np.asarray(b, float) + W[:3, 3]; e = 1 - (tt - t)/dura
            for i in range(hebras): R.rayo(A, B, az, (.024 if i == 0 else .011)*k**.55*(.35 + .65*e), CLARO_R if i == 0 else CIAN, 1.3*(.4 + .6*e), ch*(1 + .3*i), ramas=ramas, larga=.25, piso=A[1] if piso else None)
        s.R.append(f)
    def chispazo(s, t, dura=.25, k=1.0, n='Pecho'):
        """Se le va una descarga por todo el cuerpo."""
        s.aura(t, t + dura, .8*k); s.halo(3.0*k, .5, 'destello', nodo=n, sin_escala=True, ventana=[t, t + .16], curva_t=[[t, .8], [t + .04, 1.1], [t + .16, .1]])
    def polvo(s, p, t, k=.6):
        """Un pie que frena o alguien que cae: polvo del piso y unas chispas."""
        n = s.lugar((p[0], 0, p[2])); q = dict(nodo=n, ventana=[t, t + .02], una_vez=True); s.humo(pos=[0, .08, 0], cantidad=int(14*k) + 3, vida=.85, forma='anillo', anillo=[.12, .04], vel=[.1, .7], abre=30, vel_radial=[.8, 2.4*k + .6], amort=2.6, tam=[.24, .5 + .4*k], **q); (s.brasa if s.fu else s.pelo)(cantidad=int(16*k) + 3, vida=.5, radio=.1, abre=70, vel=[1, 4.5], grav=[0, -8, 0], tam=[.025, .055], **q)
    def nota(s, p, t, k=.5):
        """Se le enciende un arma: un destello en ese lugar."""
        n = s.lugar(p); s.luz(9*k, 3.2, nodo=n, ventana=[t, t + .4], curva_t=[[t, 1.2], [t + .4, 0]])
    def llamarada(s, p, t, k=1.0):
        """Un fogonazo que sale del piso."""
        n = s.lugar(p); q = dict(nodo=n, ventana=[t, t + .10]); c = k**.5
        if s.fu: s.lengua(cantidad=int(46*k), vida=.50, forma='disco', radio=.5*c, vel=[3, 9], abre=22, tam=[.34*c, .90*c], **q); s.llama(cantidad=int(30*k), vida=.55, forma='disco', radio=.5*c, vel=[1.5, 5], abre=26, tam=[.40*c, 1.0*c], rampa=BRAVO, **q)
        else: s.mota(cantidad=int(40*k), vida=.7, forma='disco', radio=.6*c, vel=[2, 7], abre=20, turb=.6, tam=[.04, .11], **q)
    def estalla(s, p, t, k=1.0):
        """Fuego: una bola que revienta. Electricidad: el cielo le contesta con un rayo."""
        n = s.lugar(p); q = dict(nodo=n, ventana=[t, t + .02], una_vez=True); c = k**.5
        if s.fu:
            s.llama(cantidad=int(90*k), vida=.62, radio=.25*c, vel=[1.5, 8.5], abre=180, amort=3.6, grav=[0, 1.5, 0], tam=[.5*c, 1.45*c], rampa=BRAVO, **q); s.lengua(cantidad=int(40*k), vida=.45, radio=.2*c, vel=[5, 13], abre=180, amort=4, tam=[.4*c, 1.0*c], **q); s.brasa(cantidad=int(90*k), vida=1.0, radio=.2, vel=[3, 13], abre=180, grav=[0, -8, 0], tam=[.03, .09], **q); s.humo(cantidad=int(22*k), vida=1.1, radio=.3*c, vel=[.8, 3.6], abre=180, amort=2, tam=[.7*c, 1.8*c], rampa=SECO, nodo=n, ventana=[t + .05, t + .07], una_vez=True)
        else: s.rayo(t, .30, a=(p[0] + .6, 12, p[2] - .5), b=tuple(p), k=1.5*k, ramas=9, hebras=3); s.pelo(cantidad=int(110*k), vida=.55, radio=.1, vel=[4, 17], abre=180, grav=[0, -9, 0], amort=2, tam=[.03, .07], **q)
        s.halo(3.8*c, .72, 'destello', nodo=n, ventana=[t - .001, t + .16], curva_t=[[t, 1.0], [t + .04, 1.1], [t + .16, .1]]); s.halo(3.2*c, .18, nodo=n, ventana=[t, t + .6], curva_t=[[t, 1.2], [t + .6, .15]]); s.luz(30*k, 7.5, nodo=n, ventana=[t, t + .8], curva_t=[[t, 1.4], [t + .1, .9], [t + .8, 0]])
    def prende(s, t, t1, k=1.0):
        """Al rival le queda el fuego o la corriente encima (pieza Rival: la pone muay_thai_pelea.py)."""
        q = dict(nodo='Rival', ventana=[t, t1])
        if s.fu: s.llama(pos=[0, .75, 0], cantidad=int(46*k), vida=.45, forma='caja', caja=[.22, .50, .20], vel=[.6, 1.8], abre=20, tam=[.20, .52], **q); s.brasa(pos=[0, .8, 0], cantidad=int(18*k), vida=.8, forma='caja', caja=[.25, .5, .2], vel=[.6, 2.2], abre=50, tam=[.03, .07], **q)
        else:
            s.pelo(pos=[0, .85, 0], cantidad=int(34*k), vida=.3, forma='caja', caja=[.24, .5, .2], vel=[1.2, 5], abre=180, grav=[0, -4, 0], tam=[.024, .05], **q)
            def envuelve(R, tt, S):
                if not t <= tt < t1: return
                az = np.random.default_rng(int(tt*24)*83 + 9); P = S.punto(tt, 'Rival'); f = min(1, (t1 - tt)/.2)
                for _ in range(int(3 + 4*k)): a = az.uniform(0, TAU); u = V(math.cos(a), az.normal(0, .3), math.sin(a)); v = uni(np.cross(u, Y) + az.normal(0, .35, 3)); R.arco(P + V(0, az.uniform(.25, 1.45), 0), uni(u), v, az.uniform(.26, .42), az.uniform(0, 3), az.uniform(3.4, 6.0), az, .009, CIAN if az.random() < .6 else AZUL, f, .18)
            s.R.append(envuelve)
        s.luz(4*k, 3, pos=[0, .9, .2], **q)
    def corriente(s, pts, t, t1, k=1.0, queda=.7):
        """Fuego (o corriente) que corre por el piso siguiendo un camino curvo y lo deja encendido."""
        P = np.asarray(pts, float); u = np.concatenate([[0], np.cumsum(np.linalg.norm(P[1:] - P[:-1], axis=1))]); en = lambda x: np.array([np.interp(x, u, P[:, i]) for i in range(3)])
        def f(tt): x = u[-1]*lim((tt - t)/(t1 - t))**.9; return mira(en(x) + V(0, .30, 0), en(min(u[-1], x + .1)) - en(max(0, x - .1)) + V(1e-4, 0, 0))
        m = s.va(f); q = dict(nodo=m, ventana=[t, t1]); c = k**.6
        if s.fu: s.llama(cantidad=int(150*k), vida=.34, radio=.20*c, vel=[.5, 2.6], abre=50, grav=[0, 2, 0], tam=[.42*c, 1.05*c], **q); s.lengua(cantidad=int(70*k), vida=.34, radio=.20*c, dir=[0, .7, -1], dir_mundo=False, abre=22, vel=[2, 7], tam=[.45*c, 1.0*c], **q); s.brasa(cantidad=int(60*k), vida=.8, radio=.2, vel=[1.5, 6], abre=50, grav=[0, -7, 0], tam=[.03, .085], **q)
        else: s.plasma(cantidad=int(40*k), vida=.16, radio=.18*c, vel=[.4, 2], abre=180, tam=[.4*c, .95*c], **q); s.pelo(cantidad=int(80*k), vida=.35, radio=.15, vel=[2, 8], abre=180, grav=[0, -6, 0], tam=[.03, .06], **q)
        s.halo(2.6*c, .36, **q); s.luz(16*k, 5.2, **q); n = max(3, int(u[-1]/.6))
        for i in range(n): a, b = en(u[-1]*i/n), en(u[-1]*(i + 1)/n); s.zona(a, b, t + (t1 - t)*(i/n)**1.1, t1 + queda, .22*c, .8*k, .04)
    def surco(s, a, b, t, t1, w=.35, k=1.0):
        """Una raja del piso: se abre en t y revienta entera en t1."""
        a, b = np.asarray(a, float), np.asarray(b, float); d = uni(b - a); L_ = float(np.linalg.norm(b - a)); x = uni(np.cross(Y, d)); s.zona(a, b, t, t1, w*.8, .8*k, .10); m = max(3, int(L_/.62)); c = k**.5
        def raja(R, tt, S):
            if not t <= tt < t1 + .9: return
            az = np.random.default_rng(5 if s.fu else int(tt*22)*9 + 5); W = S.W; u = lim((tt - t)/.08); f = 1 - lim((tt - t1 - .1)/.8); P = F.quiebra([a, a + (b - a)*u], az, .05, 5); P[:, 1] = .022; P = P @ W[:3, :3].T + W[:3, 3]
            R.linea(P, .030*c, V(3.8, 1.0, .09) if s.fu else CIAN, 1.4*f, 0.0 if s.fu else 1.0, 1.7 if s.fu else 1.0, 7 if s.fu else 13, .3)
        s.R.append(raja)
        for i in range(m):
            u = (i + .5)/m; p = a + d*L_*u; tt = t1 + .012*i; n = s.lugar(p, d); q = dict(nodo=n, ventana=[tt, tt + .22])
            if s.fu: s.llama(pos=[0, .05, 0], cantidad=int(24*k), vida=.60, forma='caja', caja=[w*.6, .03, .3], vel=[2.4, 7.5], abre=10, tam=[.40*c, 1.05*c], rampa=BRAVO, **q); s.lengua(pos=[0, .05, 0], cantidad=int(16*k), vida=.52, forma='caja', caja=[w*.6, .03, .3], vel=[3.5, 9], abre=10, tam=[.40*c, .95*c], **q)
            else: s.plasma(pos=[0, .05, 0], cantidad=int(10*k), vida=.22, forma='caja', caja=[w*.6, .03, .3], vel=[2.5, 8], abre=10, tam=[.40*c, .95*c], **q); s.rayo(tt, .3, a=(p[0], 0, p[2]), b=(p[0], 2.4, p[2]), k=.7*k, ramas=4, hebras=1)
            if i % 2 == 0: s.luz(11*k, 4, nodo=n, pos=[0, .7, 0], ventana=[tt, tt + .6], curva_t=[[tt, 1.2], [tt + .6, 0]]); s.em(tex='chispa', rampa=CENIZA if s.fu else CHISPA_R, alinear=True, estira=.10, est_max=4, nodo=n, ventana=[tt, tt + .02], una_vez=True, cantidad=int(34*k), vida=.9, forma='caja', caja=[w, .02, .4], vel=[3, 10], abre=28, grav=[0, -10, 0], tam=[.035, .09])
        s.quemado(t, t1 - t + 1.8, L_*.5, s.lugar((a + b)/2, d), a=.6, largo=1.0)
    def tajos(s, C, t, r=2.7, y=1.0, g0=70, g1=-70, dura=.17, k=1.0, n_=5):
        """Las garras: cada dedo deja un arco en el aire, a distinta altura."""
        for j in range(n_):
            yy = y + (j - (n_ - 1)/2)*.27; rr = r*(1 - .05*abs(j - 2)); sube_ = .55
            def f(tt, yy=yy, rr=rr, j=j): u = lim((tt - t - .008*j)/dura); a = math.radians(g0 + (g1 - g0)*u); return mira((C[0] + math.sin(a)*rr, yy + sube_*(.5 - u), C[2] + math.cos(a)*rr), (math.cos(a)*np.sign(g1 - g0), -.2, -math.sin(a)*np.sign(g1 - g0)))
            m = s.va(f); s.estela(m, t, t + dura + .01, .95*k, dura=.26); s.luz(4*k, 3.4, nodo=m, ventana=[t, t + dura + .1])
            if s.fu: s.lengua(nodo=m, ventana=[t, t + dura], cantidad=int(60*k), vida=.34, radio=.06, dir=[0, .1, -1], dir_mundo=False, abre=14, vel=[1.0, 5], tam=[.34, .78])
    def hilo(s, na, nb, t, t1, k=.35, hebras=2):
        """Un hilo de corriente entre dos piezas que no se corta (en el fuego, una hebra de llamas)."""
        def f(R, tt, S):
            if not t <= tt < t1: return
            az = np.random.default_rng(int(tt*24)*47 + 5); A, B = S.punto(tt, na), S.punto(tt, nb); e = min(1, (tt - t)/.08, (t1 - tt)/.12)
            if s.fu: R.linea(F.quiebra([A, B], az, .08, 4), .020*k**.5*e, V(3.3, .85, .09), e, -.5, 1.0, 9, .3); return
            for i in range(hebras): R.rayo(A, B, az, (.020 if i == 0 else .011)*k**.5, CLARO_R if i == 0 else AZUL, e, .14 + .05*i, ramas=3)
        s.R.append(f); s.luz(4*k, 2.6, nodo=na, sin_escala=True, ventana=[t, t1])
    def soplo(s, n, p, t, t1, k=1.0, d=(0, .25, 1)):
        """Lo que suelta por la boca: brasas y humo, o chispas."""
        q = dict(nodo=n, pos=list(p), sin_escala=True, ventana=[t, t1], dir=list(d), dir_mundo=False)
        if s.fu: s.brasa(cantidad=int(70*k), vida=1.1, radio=.05, abre=20, vel=[.8, 3.4], amort=1.4, grav=[0, .7, 0], turb=.6, tam=[.022, .065], **q); s.lengua(cantidad=int(26*k), vida=.36, radio=.04, abre=13, vel=[1.2, 3.2], tam=[.12, .34], **q); s.humo(cantidad=int(14*k), vida=1.2, radio=.05, abre=16, vel=[.6, 1.8], tam=[.16, .55], **q)
        else: s.pelo(cantidad=int(50*k), vida=.4, radio=.05, abre=30, vel=[1, 5], tam=[.02, .045], **q)
        s.luz(4*k, 2.4, nodo=n, pos=list(p), sin_escala=True, ventana=[t, t1])
    def bolita(s, na, nb, t, v, t1, k=1.0, alto=.10):
        """Una chispa sola entre dos manos; en v la suelta y se va para arriba, cada vez más chica."""
        def f(tt):
            S = s.S; g = lambda x: (S.punto(x, na) + S.punto(x, nb))/2 + V(0, alto, 0); u = max(0.0, tt - v); q = g(min(tt, v)) + V(.10*math.sin(2.2*u), .22*u + .24*u*u, .04*math.sin(1.7*u)); M = np.eye(4); M[:3, 3] = np.linalg.inv(S.W)[:3, :3] @ (q - S.W[:3, 3]); return M
        m = s.va(f); q = dict(nodo=m, ventana=[t, t1]); c = [[t, 0], [t + .3, 1], [v, 1], [t1, .15]]; s.halo(.30*k, .95, curva_t=c, **{**q, 'color': [2.7, 3.4, 4.2, .95] if not s.fu else [3.6, 2.6, 1.0, .95]}); s.halo(.55*k, .20, curva_t=c, **q); s.halo(.62*k, .42, 'destello', curva_t=c, **q); s.luz(5*k, 2.6, curva_t=c, **q); (s.brasa if s.fu else s.mota)(cantidad=int(10*k), vida=.8, radio=.05, vel=[.05, .4], abre=180, tam=[.02, .05], **q)
        def arcos(R, tt, S):
            if s.fu or not t + .1 <= tt < t1: return
            az = np.random.default_rng(int(tt*20)*19 + 7); P = S.punto(tt, m); e = 1 - .8*lim((tt - v)/(t1 - v))
            for _ in range(2): d = uni(az.normal(0, 1, 3)); u = uni(np.cross(d, (.3, 1, .2))); a = az.uniform(0, TAU); R.arco(P, u, np.cross(d, u), az.uniform(.05, .13)*k, a, a + az.uniform(2, 5), az, .0055, CIAN, e, .25)
        s.R.append(arcos)
    def dragon(s, t, p0, zc=6.7, armas=(), junta=None, g0=None, k=None, W=None):
        import muay_thai_ulti as U
        u = U.Ulti(s.c, t, W, p0, zc=zc) if k is None else U.Ulti(s.c, t, W, p0, k, zc); s.U.append(u); D = u.defs(armas, junta, g0); s.E += D['emisores']; s.L += D['luces']; s.H += D['halos']; s.R += D['rayos']; s.A += D['aros']; s.M += D['manchas']; s.i += 1
        for a, f in D['nodos'].items(): s.N[a] = f

# ============================================================================== lo que arde solo, según la animación
ARMA = dict(PunoD=('ManoD', (0, 0, 0)), PunoI=('ManoI', (0, 0, 0)), CodoD=('CodoD', (0, 0, 0)), CodoI=('CodoI', (0, 0, 0)), RodillaD=('RodillaD', (0, 0, 0)), RodillaI=('RodillaI', (0, 0, 0)), CanillaD=('PieD', (0, .10, 0)), CanillaI=('PieI', (0, .10, 0)), Cola=('Cola', (0, 0, 0)))
def encendido(f, dura, paso=1/30):
    """{arma: [(desde, hasta)]} y {'todo': ...}: qué parte del cuerpo tiene prendida la animación."""
    N = int(round(dura/paso)); o = {n: [] for n in [*ARMA, 'todo']}; on = {}
    for i in range(N + 2):
        t = i*paso; q = (f(min(t, dura))['luz'] or {}) if i <= N else {}; tod = q.get('todo', 0) > .5 and not any(v < .5 for k, v in q.items() if k != 'todo')
        for n in o:
            v = tod if n == 'todo' else (not tod) and q.get(n, q.get('todo', 0)) > .5
            if v and n not in on: on[n] = t
            if not v and n in on: t0 = on.pop(n); t - t0 > .05 and o[n].append((round(t0, 3), round(min(t, dura), 3)))
    return {k: v for k, v in o.items() if v}

TIPS = ('ManoD', 'ManoI', 'CodoD', 'CodoI', 'RodillaD', 'RodillaI', 'PieD', 'PieI', 'Cola12')
def solo(e, f, dura, eventos, clip):
    """Lo que sale solo: arde el arma que va a pegar, deja su estela y revienta donde pega. e: la escena (.glb) con el clip."""
    g = []; EN = encendido(f, dura) if f else {}; fuerza = dict(PunoD=.85, PunoI=.85, CodoD=.62, CodoI=.62, RodillaD=.60, RodillaI=.60, CanillaD=.90, CanillaI=.90)
    for n, L in EN.items():
        for a, b in L:
            if n == 'todo': g.append(('aura', dict(t=a, t1=b, k=.7)))
            elif n in fuerza: g.append(('arde', dict(n=ARMA[n][0], p=ARMA[n][1], t=a, t1=b, k=fuerza[n])))
    for t, q, p, d, k in eventos:
        p, d = tuple(float(x) for x in p), tuple(float(x) for x in d)
        if q in ('golpe', 'toc'):
            if q == 'golpe':
                M = e.pose(clip, t); ix = {x['name']: i for i, x in enumerate(e.nodos)}; n = min(TIPS, key=lambda n: float(np.linalg.norm(M[ix[n]][:3, 3] - np.asarray(p)))); g.append(('estela', dict(n=n, t=max(0, t - .16), t1=t + .07, k=.7 + .35*k)))
            g.append(('golpe', dict(p=p, t=t, d=d, k=k*(.95 if q == 'golpe' else .5))))
        elif q == 'piso': g.append(('piso', dict(p=p, t=t, r=.55 + .62*k, k=.35 + .55*k)))
        elif q in ('cae', 'pie'): g.append(('polvo', dict(p=p, t=t, k=.65*k)))
        elif q == 'ruge': g.append(('chispazo', dict(t=t, dura=.40, k=.8*k)))
        elif q in ('estalla', 'trueno'): g.append(('estalla', dict(p=p, t=t, k=.75*k)))
        elif q == 'fogonazo': g.append(('llamarada', dict(p=p, t=t, k=k)))
        elif q == 'nota': g.append(('nota', dict(p=p, t=t, k=k)))
    return g
