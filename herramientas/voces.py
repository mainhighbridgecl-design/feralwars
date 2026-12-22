"""Voces de las criaturas que hablan (Erizo espadachín, Búho hechicero): vocales y murmullos hechos por armónicos, sin palabras de verdad."""
import math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.join(AQUI, 'audio')]
from sinte import SR, ruido, paso_banda
from raton_ladron_sonidos import N_

TAU = 2*math.pi
FORM = dict(a=(800, 1250, 2600), e=(500, 1900, 2600), i=(300, 2300, 3000), o=(480, 850, 2500), u=(330, 800, 2300), m=(260, 1000, 2200), n=(280, 1500, 2500), l=(360, 1300, 2700), r=(430, 1300, 1700))
def habla(seg, tono, vocal, amp=((0, 0), (.06, 1), (.75, .85), (1, 0)), aire=.05, sopla=0.0, vib=0.0, vib_hz=6.5, ronco=0.0, v=1.0, sem=1, talla=1.30):
    """Voz por armónicos: tono [(fracción, Hz)], vocal [(fracción, letra)] y volumen [(fracción, 0-1)]. sopla: aire al empezar (la jota)."""
    n = N_(seg); u = np.linspace(0, 1, n); t = np.arange(n)/SR; r = np.random.default_rng(sem); g = np.arange(0, seg + .02, .012); f0 = np.exp(np.interp(u, [q[0] for q in tono], [math.log(q[1]) for q in tono]))*(1 + vib*np.sin(TAU*vib_hz*t) + .012*np.interp(t, g, r.standard_normal(len(g)))); ph = TAU*np.cumsum(f0)/SR
    F = [np.interp(u, [q[0] for q in vocal], [FORM[q[1]][j]*talla for q in vocal]) for j in range(3)]; cu = np.linspace(0, n - 1, max(4, n//64)).astype(int); x = np.zeros(n); nas = np.interp(u, [q[0] for q in vocal], [1.0 if q[1] in 'mn' else 0.0 for q in vocal])
    for k in range(1, int(9500/f0.min()) + 1):
        fk = k*f0[cu]; A = sum(w/(1 + ((fk - F[j][cu])/(b*(1 + .5*nas[cu])))**2) for j, (w, b) in enumerate(((1.0, 130), (.55, 170), (.30, 260))))*k**-.55*(fk < 9500)*(1 - .55*nas[cu]*(fk > 700)); x += np.interp(np.arange(n), cu, A)*np.sin(k*ph + k*k*.7)
    if ronco: x *= 1 + ronco*np.sin(ph*.5 + .6*np.interp(t, g, r.standard_normal(len(g)))); x = np.tanh(x*(1 + ronco))
    fr = ruido(n, sem); a = sum(paso_banda(fr, max(200, F[j].mean()*.75), min(12000, F[j].mean()*1.35))*w for j, w in enumerate((.8, .8, .9))); x = x + a*(aire*2.4 + sopla*1.5*np.exp(-u*seg/.038)); return x*np.interp(u, [q[0] for q in amp], [q[1] for q in amp])*.40*v
