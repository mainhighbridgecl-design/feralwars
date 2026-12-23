"""Ayudas de actuación para las mascotas: ritmos, giros, resortes y piernas. Las usan los *_clips.py."""
import math
import numpy as np
from prismas import suave, uni, eje_giro, curva, V

def pul(t, a, b, c, d): return float(suave((t - a)/max(1e-6, b - a))*(1 - suave((t - c)/max(1e-6, d - c))))          # sube de a a b, baja de c a d
def guino(t, t0, c=.07, q=.03, a=.13): return pul(t, t0 - c, t0, t0 + q, t0 + q + a)
def golpe(t, t0, f=26.0, am=8.0): return 0.0 if t < t0 else math.exp(-am*(t - t0))*math.sin(f*(t - t0))          # un sacudón que se apaga
def k(t, *c): return curva(list(c), t)          # claves (segundo, valor)
def tiron(t, *K):
    """Mirar a tirones: quieto, y de golpe a otro lado, como los ojos de un camaleón o un pájaro."""
    x = np.asarray(K[0][1], float)
    for a, b in K[1:]: x = x + (np.asarray(b, float) - x)*suave((t - a)/.075)
    return x
def arco(a, b):
    """El giro más corto que lleva a hacia b."""
    a, b = uni(a), uni(b); e = np.cross(a, b); s = np.linalg.norm(e); return np.eye(3) if s < 1e-7 else eje_giro(e/s, math.atan2(s, float(np.dot(a, b))))
def angulo(R): return math.acos(max(-1, min(1, (np.trace(R) - 1)/2)))
def entre(A, B, u):
    """De un giro a otro, u de 0 a 1."""
    R = np.asarray(A).T @ np.asarray(B); a = angulo(R)
    if a < 1e-6: return np.asarray(A)
    e = np.array((R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]))
    if np.linalg.norm(e) < 1e-6: w, v = np.linalg.eigh((R + R.T)/2); e = v[:, -1]
    return np.asarray(A) @ eje_giro(e, a*u)
def resorte(obj, dt, bucle, k, c, vueltas=5):
    """Lo que cuelga llega tarde: sigue a obj (un punto por cuadro) con un resorte. En los bucles da varias vueltas para que cierre exacto."""
    n = len(obj); m = n - 1; x, v = obj[0].copy(), np.zeros(3); S = 6; h = dt/S; out = np.zeros_like(obj)
    for _ in range(vueltas if bucle else 1):
        for i in range(m if bucle else n):
            out[i] = x
            for s in range(S): o = obj[i]*(1 - s/S) + obj[min(i + 1, n - 1)]*(s/S); v = v + ((o - x)*k - v*c)*h; x = x + v*h
    if bucle: out[m] = out[0]
    return out
def tramos(H, F, rod, l1, l2):
    """Dos huesos de largo l1 y l2 entre H y F, con la rodilla hacia rod. Devuelve la rodilla y hasta dónde llegó el pie."""
    d = F - H; L = np.linalg.norm(d); D = min(l1 + l2 - .002, max(abs(l1 - l2) + .01, L)); e = d/max(1e-6, L); a = (l1*l1 - l2*l2 + D*D)/(2*D); h = math.sqrt(max(0, l1*l1 - a*a)); q = rod - H; q = q - e*np.dot(q, e); return H + e*a + uni(q)*h, H + e*D
def paso(f, apoya, zan, alto):
    """Un pie dentro del ciclo (f de 0 a 1): apoyado va hacia atrás a velocidad pareja; en el aire vuelve por arriba. -> (adelante, arriba, punta abajo en grados, 1 si apoya)"""
    f = f % 1.0
    if f < apoya: u = f/apoya; return zan*(.5 - u), 0.0, 0.0 if u < .80 else 26*((u - .80)/.20)**2, 1.0
    u = (f - apoya)/(1 - apoya); e = u*u*(3 - 2*u); return zan*(-.5 + e), alto*math.sin(math.pi*u)**.85, 26*(1 - u)**2*(1 if u < .5 else .6) - 22*math.sin(math.pi*u)*(u > .35), 0.0
