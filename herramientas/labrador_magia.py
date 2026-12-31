"""Lo que comparten los maleficios del Labrador en la película: vectores con x, y, z; el azar que se repite; y Magia, la misma que en el juego está en recetas_esfinge.gd y recetas_labrador_brujo.gd.
Los maleficios (labrador_conjuros.py) están escritos con estas pocas palabras, y labrador_a_godot.py los pasa tal cual al juego: la película y el juego hacen exactamente lo mismo."""
import math, random
import numpy as np
from math import sin, cos, exp, sqrt, atan2, floor
TAU, PI = 2*math.pi, math.pi
class V3(np.ndarray):
    """Un punto o una dirección, con x, y, z."""
    x = property(lambda s: float(s[0]), lambda s, v: s.__setitem__(0, v)); y = property(lambda s: float(s[1]), lambda s, v: s.__setitem__(1, v)); z = property(lambda s: float(s[2]), lambda s, v: s.__setitem__(2, v))
def V(x, y, z): a = np.empty(3).view(V3); a[0] = x; a[1] = y; a[2] = z; return a
def v3(p): return V(p[0], p[1], p[2])
O, X, Y, Z = V(0, 0, 0), V(1, 0, 0), V(0, 1, 0), V(0, 0, 1); I = np.eye(3)
def rx(a): c, s = cos(a), sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def ry(a): c, s = cos(a), sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def rz(a): c, s = cos(a), sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def minf(a, b): return a if a < b else b
def maxf(a, b): return a if a > b else b
def clampf(u, a, b): return minf(b, maxf(a, u))
def frac(u): return u % 1.0
tam = len
def lerpf(a, b, u): return a + (b - a)*u
def lv(a, b, u): return a + (b - a)*u
def suave(u): u = clampf(u, 0.0, 1.0); return u*u*(3.0 - 2.0*u)
def nace(u, ab=0.15, ci=0.35): return 0.0 if u <= 0.0 or u >= 1.0 else suave(u/ab)*suave((1.0 - u)/ci)
def rapido(u): return 1.0 - (1.0 - clampf(u, 0.0, 1.0))**3
def dir_(g): return V(cos(g), 0, sin(g))
def plano(p): return V(p[0], 0, p[2])
def largo(p): return float(np.linalg.norm(p))
def uno(p): n = largo(p); return p/n if n > 1e-9 else Y
def lleva(de, a):
    a = uno(a); c = float(de @ a)
    if c < -.9999: return ry(PI) if abs(de[1]) < .9 else rx(PI)
    v = np.cross(de, a); K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K/(1 + c)
class Dado:
    def __init__(s, k): s.r = random.Random(k)
    def randf(s): return s.r.random()
    def randf_range(s, a, b): return a + (b - a)*s.r.random()
class Magia:
    """Un maleficio en marcha: el brujo en el origen, mirando a +Z."""
    calidad = 0
    elemento = ''
    def __init__(s, que, t, sale, C, mec, ella=False):
        s.que, s.t, s.sale, s.C, s.ella = que, t, sale, C, ella; s.L, s.luces, s.sones = [], [], []; s.k = {}
        s.R = float(mec.get('radio', 1.0)); s.D = float(mec.get('duracion', 6.0)); s.mec = mec; s.alto = C.hb[0]; s.c = v3(C.bl[0]); s.b = v3(C.bl[0]) + Y*s.alto*.55; s.a = s._mano(); s.vuela = .3; s.golpes, s.puntos, s.lobos = [], [], []; s.salida = 0.0
    def _p(s, n, x, g, e): s._q(n, x, g, V(e, e, e))
    def _q(s, n, x, g, e):
        if e[0] > .003 and e[1] > .003 and e[2] > .003: s.k[n] = s.k.get(n, -1) + 1; s.L.append((n, s.k[n], np.asarray(x, float), np.asarray(g, float), np.asarray(e, float)))
    def _alumbra(s, p, l, e): s.luces.append((np.asarray(p, float), l, e))
    def _n(s, n): return n
    def _az(s, i, j=0, k=0): return Dado(repr((s.que, i, j, k)))
    def _mano(s): return v3(s.C.mano(s.t))
    def _luna(s): return v3(s.C.luna(s.t))
    def _cara(s): return v3(s.C.cara(s.t))
    def _yo(s): return O + O
    def _el(s): return s.c + O
    def _piso(s, p): return 0.0
    def _cam(s, p): return s.C.camara          # hacia dónde está la cámara: lo que tiene cara se da vuelta para que se la vean
    def _son(s, clave, n, p, db=0.0, tono=1.0): s.sones.append((clave, n, db, tono))
class De:
    """De dónde sale y a quién le toca. mano, luna y cara: dónde están la palma libre, la luna del báculo y los ojos a los t segundos. blancos: [(x, z, alto)], el primero es el elegido."""
    def __init__(s, mano=None, luna=None, cara=None, blancos=((0, 4.0, 1.6),)):
        s.mano, s.luna, s.cara = mano or (lambda t: V(.20, 1.30, .80)), luna or (lambda t: V(-.45, 1.95, .55)), cara or (lambda t: V(0, 1.62, .34)); s.camara = 0.0; s.bl = [V(q[0], 0, q[1]) for q in blancos]; s.hb = [float(q[2]) if len(q) > 2 else 1.6 for q in blancos]
