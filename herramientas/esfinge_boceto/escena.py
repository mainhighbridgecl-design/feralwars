"""Las luces, el cielo y la toma de las láminas del Esfinge."""
import sys, os, math; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np, foto as F
from prismas import rgb, V
def cielo(arriba='0b0f36', medio='1c3c86', bajo='3a9fb4', piso='1d3364'):
    A, M, B, P = (rgb(q) for q in (arriba, medio, bajo, piso)); T1, T2 = rgb('5fe0c0'), rgb('8a5ae8')
    def f(d):
        e = d[:, 1:2]; a = np.clip((e + .02)/.26, 0, 1); a = a*a*(3 - 2*a); b = np.clip((e - .16)/.50, 0, 1); b = b*b*(3 - 2*b); c = B*(1 - a) + M*a; c = c*(1 - b) + A*b; x = d[:, 0:1]; y = e - .34 - .10*np.sin(x*5.0) - .05*np.sin(x*11 + 1); k = np.exp(-(y/.085)**2)*(.55 + .45*np.sin(x*23 + e*6)); c = c + T1*k*.16; y2 = e - .47 - .12*np.sin(x*4.0 + 1.4); c = c + T2*np.exp(-(y2/.12)**2)*.13; return np.where(e < -.03, P, c).astype(np.float32)
    return f
def luces(clave=-34, el=42, k=1.0, contra=1.0, cie=.74, bajo=.36):
    L = F.luz; return dict(luces=[L(clave, el, 'fff0e0', 2.35*k, True, espec=.45, deja=.10), L(158, 30, 'c79bff', 1.7*contra, solo=True), L(206, 26, '5fe6e0', 1.25*contra, solo=True), L(clave + 100, 14, 'b6b0ff', .60*k, solo=True), L(0, -14, 'ffdce8', bajo, solo=True, espec=0)], cielo='b9b4f2', cielo_e=cie, suelo='8f7fae', suelo_e=.42, borde='e6ccff', borde_e=.32, refleja='f0e6ff', refleja_e=1.0)
NIEBLA = ('3f86ac', 7.0, 42.0, .70)
def toma(modelos, cam, W, H, nombre='templo', l=None, ss=2, abre=1.6, centro=(0, 1.0, 0), radio=3.0, puntos=(), **k):
    c = [(F.abre(F.TMP + f'/M/{nombre}.npz'), 0)] + [(F.pon(F.abre(q['m'] + '.npz' if q['m'].startswith('/') else F.TMP + f'/M/{q["m"]}.npz'), q.get('giro', 0), q.get('esc', 1), q.get('x', (0, 0, 0)), q.get('tono', 1.0)), 1) for q in modelos]
    return F.foto(c, cam, W, H, l or luces(), ss=ss, fondo=cielo(), abre=abre, centro=centro, radio=radio, niebla=NIEBLA, glow=k.pop('glow', .62), satura=1.08, contraste=1.05, puntos=puntos, **k)
