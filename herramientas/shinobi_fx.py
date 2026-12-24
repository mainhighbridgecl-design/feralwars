"""Efectos del Sapo ninja: cada función mira el segundo t y devuelve {pieza Fx: lugar, giro y tamaño}. Se juntan con une(...)."""
import math
import numpy as np
from prismas import *
from shinobi_poses import *

def une(*D):
    o = {}
    for d in D: o.update(d or {})
    return o
def _az(i, k=0): return ((i*.61803 + k*.37) % 1.0)
def bocanada(t, t0, c, r=.38, n=(0, 16), dur=.95, s=1.5, alza=.22, plano=.75, que='FxHumo', nace=.0, dirige=None):
    """Nube que se abre de golpe y se deshace. «dirige» la sopla hacia un lado."""
    u = (t - t0)/dur; o = {}
    if not 0 <= u < 1: return o
    N = n[1] - n[0]
    for j, i in enumerate(range(*n)):
        w = .72 + .5*_az(j); v = (u - nace*_az(j, 1))/(1 - nace) if nace else u
        if v <= 0: continue
        a = j*2.39996; e = 1 - 2*(j + .5)/N; h = math.sqrt(1 - e*e); d = V(h*math.cos(a), e*plano, h*math.sin(a)); q = 1 - (1 - v)**3; p = np.asarray(c, float) + d*r*q*w + Y*alza*v*v
        if dirige is not None: p = p + np.asarray(dirige, float)*q*w
        k = s*w*min(1, v/.10)**.6*(1 - v)**.65*(1 + .55*v); p[1] = max(p[1], .075*k); o[f'{que}{i}'] = dict(p=p, g=(a*57 + v*90, a*31, v*70*(1 if j % 2 else -1)), s=k)
    return o
def polvo(*_, **__):
    """El polvo del piso no va en el modelo: son partículas (POLVO en shinobi_video.py). Con piezas parecían bolitas blancas tiradas en el suelo."""
    return {}
def chispa(i, t, t0, p, s=1.4, dur=.18, g=0.0, que='FxEstrella', en=None):
    u = (t - t0)/dur
    if not 0 <= u < 1: return {}
    d = dict(p=p, g=(0, 0, g + 70*u), s=s*(min(1, (u + .25)/.4)*(1 - u**2.2)));
    if en: d['en'] = en
    return {f'{que}{i}': d}
def aro(i, t, t0, p, r=(.1, .8), dur=.4, g=(0, 0, 0), que='FxAnillo', y=None):
    u = (t - t0)/dur
    if not 0 <= u < 1: return {}
    q = 1 - (1 - u)**2.4; k = r[0] + (r[1] - r[0])*q; f = max(.02, (1 - u)**.6); return {f'{que}{i}': dict(p=p, g=g, s=(k, k, k*f) if que == 'FxAnillo' else (k, k*f, k))}
def tajo(i, t, t0, p, g, r=.62, dur=.15, barre=70, s=1):
    """Medialuna de luz que barre: vive un instante, justo con el filo."""
    u = (t - t0)/dur
    if not 0 <= u < 1: return {}
    q = 1 - (1 - u)**2; k = r*(.82 + .22*q); return {f'FxTajo{i}': dict(p=p, g=mat(g) @ ry(math.radians(s*barre*(q - .5))), s=(k*(1 - .25*u*u), .8, k*(1 - .35*u**3)))}
def dice(n, t, t0, t1, p, s=1.0, en=None, g=0.0, tiembla=0.0, sube_=.0, gy=0.0):
    """Una palabra que salta: crece de más, se asienta y se va."""
    if not t0 <= t < t1: return {}
    k = min(k1(t, (t0, 0), (t0 + .09, 1.28, 'd'), (t0 + .17, .94), (t0 + .24, 1)), k1(t, (t1 - .10, 1), (t1, 0, 'a'))); q = np.asarray(p, float) + V(tiembla*math.sin(t*71), tiembla*math.cos(t*83) + sube_*(t - t0), 0); d = dict(p=q, g=(0, gy, g), s=max(.002, k*s))
    if en: d.update(en=en, gira=False)
    return {n: d}
def junta(t, t0, t1, c, r=.45, n=(0, 4), que='FxEstrella', s=.35):
    """Chispas que entran hacia un punto (carga de energía)."""
    o = {}
    for j, i in enumerate(range(*n)):
        if t0 < t < t1: v = ((t - t0)*2.6 + _az(j)) % 1.0; a = j*2.4 + math.floor((t - t0)*2.6 + _az(j))*1.7; d = V(math.cos(a), .5*math.sin(a*2.3), math.sin(a)); o[f'{que}{i}'] = dict(p=np.asarray(c, float) + d*r*(1 - v)**1.4, g=(0, 0, t*300), s=s*math.sin(math.pi*min(1, v*1.05))**.7)
    return o
def lagrimas(t, t0, t1, fuerza=1.0, caer=.42):
    """Lagrimones que se juntan, resbalan y caen, primero uno y después el otro."""
    o = {}
    for l, g, f in (('D', 1, 0.0), ('I', -1, .5)):
        if not t0 <= t <= t1: continue
        v = ((t - t0)*1.15 + f) % 1.0; o['FxLagrima' + l] = dict(d=(g*.020*v, -.02 - .24*max(0, v - .35)**1.6*1.5, .012*math.sin(v*3)), s=fuerza*(1.25*min(1, v/.3)*(1 if v < .92 else max(0, (1 - v)/.08))))
    return o
def sudor(t, t0, t1, l='D', s=1.1): return {} if not t0 < t < t1 else {'FxSudor' + l: dict(d=(0, -.09*sube(t, t0 + .25, t1), 0), s=s*pulso(t, t0, t0 + .14, t1 - .12, t1))}
def rubor(t, t0, t1, s=1.15): k = s*pulso(t, t0, t0 + .25, t1 - .25, t1); return {} if k < .02 else {'FxRuborD': dict(s=k), 'FxRuborI': dict(s=k)}
def corazones(t, t0, dur=1.3, c=(0, 1.05, .12), n=4, r=.24):
    o = {}
    for i in range(n):
        u = (t - t0 - i*.16)/dur
        if 0 < u < 1: o[f'FxCorazon{i}'] = dict(p=np.asarray(c, float) + V((i - (n - 1)/2)*r*.62 + .05*math.sin(u*7 + i), .30*u + .05*(i % 2), 0), g=(0, 18*math.sin(u*8 + i), 14*math.sin(u*6 + i*2)), s=1.25*min(1, u/.18)*(1 - u**4))
    return o
def notas(t, t0, t1, p=(.24, .78, .34)):
    o = {}
    for i in range(3):
        u = ((t - t0)*.9 + i/3)
        if t0 < t < t1 and u > .34*i: v = u % 1.0; o[f'FxNota{i}'] = dict(p=np.asarray(p, float) + V(.10*v + .04*math.sin(v*8), .30*v, .05*v), g=(0, 0, 14*math.sin(v*9)), s=1.1*min(1, v/.2)*(1 - v**3)*min(1, (t1 - t)/.12))
    return o
def zetas(t, T, p=(.20, 1.0, .06)):
    o = {}
    for i in range(3): v = (t/T*1.0 + i/3) % 1.0; o[f'FxZzz{i}'] = dict(p=np.asarray(p, float) + V(.20*v + .03*math.sin(v*9), .34*v, 0), g=(0, 0, 12*math.sin(v*7)), s=1.35*min(1, v/.2)*(1 - v**4))
    return o
def vapor(t, t0, t1):
    o = {}
    for l, g in LADO:
        for i in range(2):
            v = ((t - t0)*1.8 + i*.5 + (.25 if g < 0 else 0)) % 1.0
            if t0 < t < t1: o[f'FxVapor{l}{i}'] = dict(p=(g*(.33 + .20*v), .80 + .13*v, .02), en='cabeza', g=(v*90, 40*i, 0), s=1.1*math.sin(math.pi*v)**.7)
    return o
def lengua_(c, punta, comba=(0, .10, 0), gordo=.055, giro_p=None, n=12, base_=(0, .668, .17), pre=.10):
    """La lengua de verdad: una curva desde la boca hasta «punta» (en el mundo)."""
    R, f = c.espacio('Mandibula'); a = f(base_); z = R @ Z; b = np.asarray(punta, float); L = float(np.linalg.norm(b - a)); c1 = a + z*max(pre, L*.36) + np.asarray(comba, float)*.6; c2 = b - (b - a)*.25 + np.asarray(comba, float); B = lambda u: a*(1 - u)**3 + 3*c1*u*(1 - u)**2 + 3*c2*u*u*(1 - u) + b*u**3; o = {}; P = [B(i/n) for i in range(n + 1)]; up = R @ Y
    for i in range(n):
        d = P[i + 1] - P[i]; q = float(np.linalg.norm(d))
        if q < 1e-5: continue
        d = d/q; x = np.cross(up, d); x = uni(x) if np.linalg.norm(x) > .05 else R @ X; up = np.cross(d, x); w = gordo*(1.25 - .45*i/n)*(1 if L > .25 else 1); o[f'FxLengua{i}'] = dict(p=P[i], g=np.column_stack([x, up, d]), s=(w, w, q*1.04))
    o['FxLenguaP'] = dict(p=b, g=np.column_stack([x, up, d]) if giro_p is None else giro_p, s=1.0*min(1, L/.12)); return o
def mosca(t, p, g=(0, 0, 0), s=1.5): a = 34*math.sin(t*95); return {'FxMosca': dict(p=p, g=g, s=s), 'FxAlaD': dict(s=1, g=(0, 0, a)), 'FxAlaI': dict(s=1, g=(0, 0, -a))}
