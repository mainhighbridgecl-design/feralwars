"""El guion de efectos de cada ataque de los dos: lo que sale solo de la animación (muay_thai_efectos.solo) más lo propio de cada uno.

    python3 herramientas/muay_thai_guion.py            muestra cuántas cosas pasan en cada ataque
"""
import math, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import numpy as np
import muay_thai_efectos as X
from muay_thai_fx import V, TAU
_pol = lambda a, r, y=0.0, c=(0, 0, 0): (c[0] + math.sin(math.radians(a))*r, c[1] + y, c[2] + math.cos(math.radians(a))*r)
P0 = dict(pantera=(0, 1.12, 1.30), tigre=(0, 1.22, 1.50))          # de dónde sale el dragón
def pantera(clip, G, A):
    h = G[0]; o = []; y = o.append; sin = ()
    if clip == 'Canillazo': y(('chispazo', dict(t=h + .02, dura=.16, k=.5)))
    elif clip == 'Teep': y(('rayo', dict(t=h, dura=.16, a=(0, 1.12, 1.4), b=(0, 1.0, 3.6), k=.9)))
    elif clip == 'Rodillazo_volador': y(('estela', dict(n='RodillaI', t=.80, t1=h + .05, k=1.3, dura=.32))); y(('rayo', dict(t=.86, dura=.30, a=(0, .06, .42), nb='RodillaI', k=1.0))); y(('zona', dict(a=(0, 0, .4), b=(0, 0, 3.2), t=.80, t1=1.65, w=.35, k=.7, sale=.36)))
    elif clip == 'Codo_giratorio': y(('estela', dict(n='CodoI', t=.70, t1=h + .1, k=1.1, dura=.30))); y(('aura', dict(t=.60, t1=1.15, k=.4)))
    elif clip == 'Clinch': [y(('prende', dict(t=t, t1=t + .26, k=.8 + .2*i))) for i, t in enumerate(G[1:4])]; [y(('chispazo', dict(t=t, dura=.14, k=.4))) for t in G[1:4]]
    elif clip == 'Barrida': y(('estela', dict(n='PieD', t=.86, t1=1.36, k=1.25, dura=.34))); y(('piso', dict(p=(0, 0, 0), t=h, r=1.7, k=.7)))
    elif clip == 'Contragolpe': y(('aura', dict(t=.45, t1=A.T_TRAMPA, k=.45))); y(('chispazo', dict(t=A.T_TRAMPA, dura=.20, k=.9))); y(('prende', dict(t=h, t1=h + .5, k=1.0)))
    elif clip == 'Rayo_alto': y(('junta', dict(n='ManoD', t=.34, t1=h, k=.75))); y(('golpe', dict(p=(0, 1.22, 1.15), t=h, d=(0, 0, 1), k=.9))); y(('bala', dict(a=(0, 1.22, 1.15), b=(0, 1.20, 9.0), t=h, t1=h + 7.85/A.V_RA, k=1.5, n='ManoD'))); y(('prende', dict(t=G[1], t1=G[1] + .7, k=1.0)))
    elif clip == 'Rayo_bajo': y(('junta', dict(n='ManoD', t=.40, t1=h, k=.75))); y(('golpe', dict(p=(0, .55, 1.25), t=h, d=(0, -.2, 1), k=.9))); y(('onda', dict(a=(0, .28, 1.25), b=(0, .28, 8.6), t=h, t1=h + 7.35/A.V_RB, w=.62, k=1.2, baja=True))); y(('zona', dict(a=(0, 0, 1.2), b=(0, 0, 8.6), t=h, t1=h + 3.0, w=.50, k=1.5, sale=7.35/A.V_RB)))
    elif clip == 'Gancho_de_trueno': y(('junta', dict(n='ManoD', t=.24, t1=.72, k=.7))); y(('estela', dict(n='ManoD', t=.74, t1=1.12, k=1.7, dura=.30))); y(('rayo', dict(t=h + .02, dura=.34, a=(.3, 13, .2), nb='ManoD', k=2.4, ramas=9, hebras=3))); y(('columna', dict(p=(0, 0, 1.25), t=h, dura=.36, r=.55, alto=1.0, k=.8, esp=True))); y(('prende', dict(t=h, t1=h + .85, k=1.1)))
    elif clip == 'Ocho_armas':
        for j, t in enumerate(G):
            for i in range(8): a = 45*i + 22.5*j; y(('zona', dict(a=_pol(a, .45), b=_pol(a, 3.6), t=t, t1=t + .55, w=.12, k=.55, sale=.09))); y(('rayo', dict(t=t, dura=.50, a=_pol(a, .35, .035), b=_pol(a, 3.6, .035), k=.9, ramas=3, hebras=2, ch=.05, piso=True))); y(('rayo', dict(t=t + .06 + .008*i, dura=.22, a=_pol(a, 3.5, 2.2), b=_pol(a, 3.5, .02), k=.8, ramas=4, hebras=1))) if i % 2 == j else None
        y(('columna', dict(p=(0, 0, .1), t=G[1], dura=.30, r=.6, alto=.9, k=.8, esp=False)))
    elif clip == 'Cien_patadas':
        y(('estela', dict(n='PieD', t=G[0] - .08, t1=G[7] + .10, k=.75, dura=.10))); y(('estela', dict(n='PieD', t=G[8] - .18, t1=G[8] + .12, k=1.7, dura=.26)))
        for i, t in enumerate(G[:8]): x, yy = A._CP[i]; y(('rayo', dict(t=t - .02, dura=.20, a=(.08, .98, .20), b=(x, yy, 1.50), k=.8, ramas=2, hebras=2)))
        y(('prende', dict(t=G[1], t1=G[7] + .1, k=.7))); y(('chispazo', dict(t=G[8], dura=.2, k=.9))); y(('rayo', dict(t=G[8], dura=.22, a=(.05, 1.24, 1.4), b=(-1.6, 1.9, 4.4), k=1.4)))
    elif clip == 'Paso_del_rayo':
        Q = [np.array(q, float) for q, _ in A._PR]; Q[4] = Q[4] + V(0, 2.6, 0); c = V(0, 1.1, 0); y(('aura', dict(t=.40, t1=1.06, k=.9))); y(('golpe', dict(p=(0, 1.0, 0), t=1.06, d=(0, .3, 1), k=.9)))
        an = V(0, 0, 0)
        for i, t in enumerate(G): t0 = 1.06 if i == 0 else G[i - 1] + .14; y(('rayo', dict(t=t0, dura=.24, a=tuple(an + c), b=tuple(Q[i] + c), k=1.7, ramas=6, hebras=3))); y(('chispazo', dict(t=t - (.10 if i < 4 else .24), dura=.14, k=.5))); an = Q[i]
        y(('rayo', dict(t=G[4] - .02, dura=.30, a=(.5, 13, 1.6), b=(0, .4, 2.6), k=2.4, ramas=9, hebras=3))); y(('columna', dict(p=(0, 0, 2.6), t=G[4] + .02, dura=.32, r=.7, alto=.9, k=.9, esp=False))); y(('prende', dict(t=G[0], t1=G[4] + .6, k=.8))); e = G[4] + .53; y(('rayo', dict(t=e, dura=.22, a=(0, 1.0, 2.12), b=(0, 1.0, 0), k=1.5, hebras=3))); y(('golpe', dict(p=(0, 1.0, 0), t=e + .07, d=(0, .2, -1), k=.6))); sin = ('todo', )
    elif clip == 'Wai_khru': y(('aura', dict(t=.45, t1=1.5, k=.45))); y(('aura', dict(t=1.5, t1=2.7, k=.85))); y(('junta', dict(n='Pecho', t=.9, t1=2.7, k=1.0))); y(('columna', dict(p=(0, 0, 0), t=G[1], dura=.40, r=.75, alto=1.0, k=1.2, esp=True)))
    elif clip == 'Dragon_de_rayo': y(('dragon', dict(t=G[8], p0=P0['pantera'], zc=A.Z_DR, armas=[(('PunoD', 'ManoD'), ('PunoI', 'ManoI'), ('CanillaD', 'PieD'), ('CanillaI', 'PieI'))[('PunoD', 'PunoI', 'CanillaD', 'CanillaI').index(n)][1] if n in ('PunoD', 'PunoI', 'CanillaD', 'CanillaI') else n for n in (q[0] for q in A.ORDEN8)] and [(X.ARMA[q[0]][0], c) for q, c in zip(A.ORDEN8, G)], junta='ManoD'))); y(('aura', dict(t=G[7], t1=G[8] + 1.2, k=1.0))); y(('chispazo', dict(t=G[8] + 1.36, dura=.3, k=.6))); sin = ('arde', 'aura', 'nota')
    elif clip == 'Por_fin': y(('chispazo', dict(t=1.16, dura=.4, k=1.4))); y(('rayo', dict(t=1.16, dura=.34, a=(.4, 13, -.6), b=(0, 1.9, .1), k=2.2, ramas=9, hebras=3))); y(('rayo', dict(t=G[8], dura=.34, a=(-.5, 13, 1.4), b=(0, .1, 2.6), k=2.6, ramas=10, hebras=3))); y(('prende', dict(t=G[2], t1=G[8] + .5, k=.8)))
    return o, sin
def tigre(clip, G, A):
    h = G[0]; o = []; y = o.append; sin = ()
    if clip == 'Volado': y(('estela', dict(n='ManoD', t=G[2] - .20, t1=G[2] + .08, k=1.5, dura=.26))); y(('prende', dict(t=G[2], t1=G[2] + .6, k=.7)))
    elif clip == 'Tres_canillas': [y(('estela', dict(n='PieI' if i == 1 else 'PieD', t=t - .22, t1=t + .12, k=1.4 + .15*i, dura=.32))) for i, t in enumerate(G)]
    elif clip == 'Paso_del_tigre': y(('zona', dict(a=(0, 0, -.1), b=(0, 0, 3.3), t=.70, t1=2.2, w=.34, k=1.0, sale=.66))); y(('estela', dict(n='RodillaI', t=1.10, t1=h + .06, k=1.4, dura=.30))); y(('estalla', dict(p=(0, 1.38, 3.5), t=h, k=.45)))
    elif clip == 'Codo_en_picada': y(('estela', dict(n='CodoI', t=G[1] - .32, t1=G[1] + .06, k=1.6, dura=.32)))
    elif clip == 'La_novena': y(('arde', dict(n='Cola12', t=.44, t1=2.3, k=1.1))); y(('arde', dict(n='Cola9', t=.44, t1=2.3, k=.8, luz=.4))); y(('estela', dict(n='Cola12', t=G[0] - .34, t1=G[1] + .24, k=1.7, dura=.40))); y(('piso', dict(p=(0, 0, 0), t=G[0], r=1.6, k=.55, grietas=False)))
    elif clip == 'Clinch': [y(('prende', dict(t=t, t1=t + .3, k=.7))) for t in G[1:3]]; y(('columna', dict(p=(1.05, 0, 1.45), t=G[3] + .20, dura=.30, r=.6, alto=.7, k=.8, esp=False)))
    elif clip == 'Codos_que_suben': y(('columna', dict(p=(0, 0, .1), t=G[1] - .06, dura=.52, r=.70, alto=1.05, k=1.2, esp=True))); y(('estela', dict(n='CodoD', t=G[1] - .20, t1=G[1] + .3, k=1.3, dura=.3))); y(('prende', dict(t=G[1], t1=G[1] + .8, k=.9)))
    elif clip == 'Puno_meteoro': tr = A.T_RAYO_CR; y(('arde', dict(n='ManoD', t=tr, t1=h + .9, k=1.7, luz=2.2))); y(('junta', dict(n='ManoD', t=tr - .30, t1=tr + .12, k=1.0))); y(('estela', dict(n='ManoD', t=h - .34, t1=h + .03, k=2.6, dura=.34))); y(('columna', dict(p=(0, 0, A.ZCR), t=h, dura=.50, r=1.0, alto=1.25, k=1.7, esp=False))); y(('prende', dict(t=h, t1=h + 1.0, k=1.0)))
    elif clip == 'Dos_llamaradas': v = A.V_OLA; y(('estela', dict(n='PieD', t=G[0] - .18, t1=G[0] + .12, k=1.7, dura=.3))); y(('estela', dict(n='PieD', t=G[1] - .18, t1=G[1] + .12, k=1.7, dura=.3))); y(('onda', dict(a=(0, 1.40, 1.15), b=(0, 1.35, 8.4), t=G[0], t1=G[0] + 7.25/v, w=1.05, k=1.5, alza=.45))); y(('onda', dict(a=(0, .26, 1.15), b=(0, .26, 8.4), t=G[1], t1=G[1] + 7.25/v, w=1.05, k=1.4, baja=True)))
    elif clip == 'Zarpazo_de_fuego': y(('junta', dict(n='ManoD', t=.40, t1=h - .16, k=1.5))); y(('arde', dict(n='ManoD', t=.40, t1=h + .4, k=1.8, luz=2.0))); y(('tajos', dict(C=(0, 0, .1), t=h - .085, r=2.7, y=1.15, g0=78, g1=-72, dura=.17, k=1.5))); y(('onda', dict(a=(0, .5, 1.3), b=(0, .5, 4.0), t=h - .02, t1=h + .24, w=2.5, k=1.3, alza=.1))); y(('prende', dict(t=h, t1=h + .9, k=1.0)))
    elif clip == 'Siete_punos':
        for i, (t, q) in enumerate(zip(G, A.P_SP)): f = _pol(math.degrees(math.atan2(q[0], q[2])), 1.30, 1.32); r = t - A.VUELA_P; y(('golpe', dict(p=f, t=r, d=tuple(q - np.array(f) + V(0, .3, 0)), k=.42 if i < 6 else .9))); y(('estela', dict(n='ManoD' if i % 2 == 0 and i < 6 else 'ManoI', t=r - .10, t1=r + .05, k=1.1))); y(('bala', dict(a=f, b=(q[0], .16, q[2]), t=r, t1=t, k=1.0 if i < 6 else 1.9, arco=.10))); y(('piso', dict(p=tuple(q), t=t, r=1.0 if i < 6 else 1.5, k=.95 if i < 6 else 1.8)))
        sin = ('estalla', )
        y(('estalla', dict(p=(0, .35, 3.3), t=G[6], k=1.0)))
    elif clip == 'Molino_de_fuego': y(('estela', dict(n='PieD', t=G[0] - .20, t1=G[6] + .12, k=1.5, dura=.40))); y(('estela', dict(n='PieI', t=G[0] - .20, t1=G[6] + .12, k=1.5, dura=.40))); y(('aura', dict(t=.9, t1=G[6] + .2, k=.8))); y(('prende', dict(t=G[2], t1=G[6] + .5, k=.7)))
    elif clip == 'Juramento': y(('arde', dict(n='AntebrazoD', t=.96, t1=4.6, k=.7))); y(('arde', dict(n='AntebrazoI', t=1.96, t1=4.6, k=.7))); y(('aura', dict(t=G[2], t1=4.8, k=1.0))); y(('columna', dict(p=(0, 0, 0), t=G[2], dura=.45, r=.8, alto=1.0, k=1.1, esp=True)))
    elif clip == 'Dragon_de_fuego': y(('dragon', dict(t=G[8], p0=P0['tigre'], zc=A.Z_DF, armas=[(X.ARMA[q[0]][0], c) for q, c in zip(A.ORDEN8, G)], junta='ManoI'))); y(('aura', dict(t=G[7] + .2, t1=G[8] + 1.2, k=1.1))); y(('arde', dict(n='ManoI', t=G[8] + 1.3, t1=G[9] + .5, k=1.2))); y(('golpe', dict(p=(.0, .12, .75), t=G[9], d=(0, 1, .2), k=.9))); sin = ('arde', 'aura', 'nota')
    elif clip == 'Cola_que_corta': a, b = A.L_CC; y(('arde', dict(n='Cola12', t=.2, t1=h + .4, k=1.2))); y(('arde', dict(n='Cola9', t=.2, t1=h + .4, k=.9, luz=.4))); y(('estela', dict(n='Cola12', t=h - .38, t1=h + .03, k=2.2, dura=.38))); y(('surco', dict(a=(0, 0, a), b=(0, 0, b), t=h, t1=G[1], w=.42, k=1.3))); y(('prende', dict(t=G[1], t1=G[1] + .8, k=1.0)))
    elif clip == 'Dos_palmas':
        y(('arde', dict(n='ManoD', t=.40, t1=h + .5, k=1.1))); y(('arde', dict(n='ManoI', t=.40, t1=h + .5, k=1.1))); y(('junta', dict(n='ManoD', t=.45, t1=h - .06, k=.9)))
        for s in (1, -1): q = [np.array(v, float) for v in ((s*.55, 0, .7), (s*2.9, 0, 1.3), (s*2.9, 0, 3.9), (s*.20, 0, A.Z_TG))]; y(('corriente', dict(pts=[tuple(q[0]*(1 - v)**3 + 3*q[1]*v*(1 - v)**2 + 3*q[2]*v*v*(1 - v) + q[3]*v**3) for v in np.linspace(0, 1, 15)], t=h, t1=G[1], k=1.1, queda=.5)))
        y(('columna', dict(p=(0, 0, A.Z_TG), t=G[1], dura=.50, r=.9, alto=1.2, k=1.6, esp=True))); y(('prende', dict(t=G[1], t1=G[1] + .9, k=1.0)))
    elif clip == 'La_octava':
        for i, t in enumerate(A.T_SIETE): q = _pol(45*i + 22.5, .95); y(('llamarada', dict(p=q, t=t, k=.35))); y(('zona', dict(a=tuple(V(*q)*.8), b=tuple(V(*q)*1.35), t=t, t1=A.T_OCTAVO + .3, w=.12, k=.8, sale=.05)))
        y(('columna', dict(p=(0, 0, 0), t=A.T_OCTAVO, dura=.55, r=.85, alto=1.35, k=1.8, esp=True)))
        for k in range(5): a, b = A._PF[k], A._PF[k + 1]; y(('zona', dict(a=tuple(a), b=tuple(b), t=G[k] - .16, t1=6.35, w=.18, k=.9, sale=.32))); y(('estela', dict(n='Pecho', t=G[k] - .16, t1=G[k] + .18, k=2.2, dura=.26)))
        y(('junta', dict(n='ManoD', t=6.60, t1=G[5] - .05, k=1.5))); [y(('arde', dict(n=n, t=6.55, t1=G[5] + .5, k=1.7, luz=1.6))) for n in ('ManoD', 'ManoI')]; y(('columna', dict(p=(0, 0, 2.75), t=G[5], dura=.60, r=1.25, alto=1.6, k=1.5, esp=True))); y(('piso', dict(p=(0, 0, 2.75), t=G[5], r=2.1, k=1.3))); y(('prende', dict(t=G[5], t1=G[5] + 1.2, k=1.1)))
    return o, sin
def vida(quien, clip, V_):
    """Lo propio de los gestos, la victoria y la muerte."""
    o = []; y = o.append
    if quien == 'pantera':
        if clip == 'Prueba_la_chispa': y(('golpe', dict(p=(0, 1.18, .78), t=.75, k=.45))); y(('hilo', dict(na='ManoD', nb='ManoI', t=.92, t1=2.80, k=.8, hebras=3))); y(('golpe', dict(p=(0, 1.18, .78), t=2.84, k=.40)))
        elif clip == 'Medita': y(('aura', dict(t=.95, t1=5.0, k=.40))); y(('junta', dict(n='ManoD', p=(0, .16, .05), t=2.80, t1=4.12, k=.35))); y(('chispazo', dict(t=4.12, dura=.18, k=.35, n='ManoD')))
        elif clip == 'Te_vio': y(('chispazo', dict(t=2.50, dura=.60, k=1.0)))
        elif clip == 'Sombra': [y(('estela', dict(n=n, t=a, t1=b, k=.9))) for n, a, b in (('ManoD', .30, .44), ('ManoI', .60, .74), ('CodoD', .96, 1.12), ('RodillaI', 1.55, 1.72), ('PieD', 2.40, 2.66))]
        elif clip == 'Victoria': y(('golpe', dict(p=(.30, 2.35, .20), t=2.02, d=(0, 1, 0), k=1.0))); y(('piso', dict(p=(0, 0, 0), t=2.02, r=1.2, k=.7))); [y(('rayo', dict(t=2.02 + .13*i, dura=.20, na='ManoD', b=(.6*math.sin(2.4*i), 13, -.6 + .5*math.cos(1.7*i)), k=2.0 - .12*i, ramas=8, hebras=2))) for i in range(9)]
        elif clip == 'Muerte': y(('bolita', dict(na='ManoD', nb='ManoI', t=5.0, v=7.42, t1=10.2)))
    else:
        if clip == 'Te_vio': h = 52/30; y(('columna', dict(p=(0, 0, 0), t=h, dura=.42, r=.80, alto=.95, k=.95, esp=True))); y(('estalla', dict(p=(.35, 2.45, .15), t=h, k=.40)))
        elif clip == 'Victoria': h = 86/30; y(('columna', dict(p=(0, 0, 0), t=h, dura=.40, r=.80, alto=.95, k=.85, esp=True))); y(('estalla', dict(p=(.38, 2.45, .15), t=h, k=.40)))
        elif clip == 'Se_levanta': y(('piso', dict(p=(-.5, 0, .6), t=.74, r=.9, k=.6)))
        elif clip == 'Respira_brasas': y(('soplo', dict(n='Cabeza', p=(0, -.03, .44), t=2.62, t1=3.45, k=1.0)))
        elif clip == 'Sombra': [y(('estela', dict(n=n, t=a, t1=b, k=1.0))) for n, a, b in (('ManoD', .20, .34), ('ManoI', .52, .66), ('CodoI', .92, 1.08), ('RodillaI', 1.42, 1.60), ('PieD', 1.95, 2.25))]
        elif clip == 'Wai_khru': y(('soplo', dict(n='Cabeza', p=(0, -.03, .44), t=4.75, t1=5.2, k=.6)))
        elif clip == 'Aprieta_soga': y(('arde', dict(n='AntebrazoD', t=2.1, t1=2.7, k=.7)))
        elif clip == 'Muerte': y(('piso', dict(p=(-.4, 0, .5), t=.70, r=.8, k=.45))); y(('piso', dict(p=(-.4, 0, .5), t=2.80, r=.9, k=.5))); y(('columna', dict(p=(0, 0, 0), t=V_.T_LLENA, dura=.35, r=.70, alto=.85, k=.7, esp=True))); y(('soplo', dict(n='Pecho', p=(0, .1, .12), t=9.4, t1=11.0, k=.55, d=(0, 1, .1))))
    return o
def duo(quien, clip, e, D):
    """El desafío: cada uno pone su elemento en el mismo choque. Los lugares de desafio_clips.EVENTOS están medidos desde Ocho; para Nin se dan vuelta."""
    d, f = next((d, f) for n, d, f in (D.CLIPS_NIN if quien == 'pantera' else D.CLIPS_OCHO) if n == clip); n_ = quien == 'pantera'; EV = []
    for t, q, p, h, k in D.EVENTOS.get(clip, ()):
        if clip == 'Los_dos' and False: continue
        p, h = np.asarray(p, float), np.asarray(h, float)
        if n_ and clip != 'Los_dos': p, h = V(-p[0], p[1], D.DISTANCIA - p[2]), V(-h[0], h[1], -h[2])
        if q == 'nota' and clip == 'Desafio' and t > 4: continue
        EV.append((t, {'choca': 'golpe', 'trueno': 'estalla'}.get(q, q), tuple(p), tuple(h), k*(.72 if q in ('choca', 'trueno', 'piso') else 1)))
    g = X.solo(e, f, d, EV, clip)
    if clip == 'Desafio': g += [('junta', dict(n='ManoD', t=D.T_PUNO - .22, t1=D.T_PUNO + .02, k=.7)), ('golpe', dict(p=(.30, 1.62, .46), t=D.T_PUNO, d=(0, .4, 1), k=.35)), ('arde', dict(n='ManoD', t=D.T_PUNO, t1=5.10, k=1.15, luz=1.8))]
    if clip == 'Desafio' and n_: g += [('rayo', dict(t=D.T_CA, dura=.34, a=(.6, 13, D.MED - .4), b=(0, 1.2, D.MED), k=2.4, ramas=9, hebras=3))]
    if clip == 'Desafio' and not n_: g += [('columna', dict(p=(0, 0, D.MED), t=D.T_CA, dura=.42, r=.8, alto=1.0, k=.7, esp=False))]
    return g
def guion(quien, clip, e, A, EV, V_=None):
    """Todo lo que se ve en ese ataque, en datos."""
    if V_ is not None and any(n == clip for n, _, _ in V_.CLIPS): d, f = next((d, f) for n, d, f in V_.CLIPS if n == clip); return X.solo(e, f, d, (), clip) + vida(quien, clip, V_)
    if clip in ('Desafio', 'Duelo_loop', 'Los_dos'): import desafio_clips as D; return duo(quien, clip, e, D)
    d, f = next(((d, f) for n, d, f in A.CLIPS if n == clip), (None, None)); so = X.solo(e, f, d, EV.get(clip, ()), clip) if f else [x for x in X.solo(e, None, 0, EV.get(clip, ()), clip)]; pr, sin = ((pantera if quien == 'pantera' else tigre)(clip, A.GOLPES[clip], A) if clip in A.GOLPES else ([], ())); return [q for q in so if q[0] not in sin] + pr
if __name__ == '__main__':
    import pantera_ataques as A, tigre_ataques as B
    for q, M in (('pantera', A), ('tigre', B)):
        for n, d, _ in M.CLIPS: o, sin = (pantera if q == 'pantera' else tigre)(n, M.GOLPES[n], M); print(q, n, len(o), sorted({x[0] for x in o}))
