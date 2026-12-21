"""Espectro por elemento, versión 2: el elemento va EN el cuerpo (lava, agua que gotea, hielo, musgo...)
y los efectos tienen la forma del elemento, no la del rayo.

Se conserva el modelo original: los mismos nodos (con sus giros, posiciones y escalas) y los mismos
15 clips byte a byte. Lo nuevo se agrega como primitivas extra dentro de las mallas de cada pieza
(se mueven con ella) y como nodos nuevos al final (gotas que caen y sus puntas de origen).
"""
import json, struct, math, sys, os, zlib
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glb import leer, acc
from elementos import Escritor, primitiva, hex2lin, TONOS_ORIG, cajas_de, separar
import geo
from geo import Malla, caja, cubo, prisma, bipiramide, gota, hoja, esfera, anillo, juntar, mover, rot_azar, base_de
from vista import Escena

ARRIBA = np.array([0, 1.0, 0])

# ------------------------------------------------------------------ contexto del modelo original
class Ctx:
    def __init__(self, ruta):
        self.esc = Escena(ruta)
        self.j, self.b = self.esc.j, self.esc.b
        self.nombres = [n['name'] for n in self.j['nodes']]
        self.M = self.esc.pose(None)                      # matrices de mundo en reposo
        self.tri = {}                                     # por pieza: centros, normales, tono, área
        self.cache_tono = {}
        for i, n in enumerate(self.j['nodes']):
            if 'mesh' not in n: continue
            M = self.M[i]
            Ls = []
            for P, idx, C, mat in self.esc.prims[n['mesh']]:
                if C is None: continue
                W = P @ M[:3, :3].T + M[:3, 3]
                T = W[idx]
                c = T.mean(1)
                nn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
                area = np.linalg.norm(nn, axis=1)/2
                nn = nn/np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-12)
                centro = W.mean(0)
                fuera = np.sum(nn*(c - centro), 1) < 0
                nn[fuera] *= -1
                tono = self.tono_de(C[idx[:, 0]])
                Ls.append((c, nn, tono, area))
            if Ls:
                self.tri[n['name']] = tuple(np.concatenate([x[k] for x in Ls]) for k in range(4))

    def tono_de(self, C):
        T = np.array(TONOS_ORIG)
        d = np.abs(C[:, None, :] - T[None, :, :]).sum(2)
        return np.argmin(d, 1)

    def idx(self, nombre): return self.nombres.index(nombre)
    def mundo(self, nombre): return self.M[self.idx(nombre)]

    def punta(self, nombre):
        """Vértice más lejano al pivote, en mundo (reposo)."""
        i = self.idx(nombre); M = self.M[i]
        P = np.concatenate([p[0] for p in self.esc.prims[self.j['nodes'][i]['mesh']]])
        k = np.argmax(np.linalg.norm(P, axis=1))
        return P[k] @ M[:3, :3].T + M[:3, 3]

    def caras(self, nombres, ny_min=None, ny_max=None, y_min=None, y_max=None, absx_min=None, tonos=None):
        C, N = [], []
        for nm in nombres:
            if nm not in self.tri: continue
            c, n, t, a = self.tri[nm]
            ok = a > 1e-6
            if ny_min is not None: ok &= n[:, 1] >= ny_min
            if ny_max is not None: ok &= n[:, 1] <= ny_max
            if y_min is not None: ok &= c[:, 1] >= y_min
            if y_max is not None: ok &= c[:, 1] <= y_max
            if absx_min is not None: ok &= np.abs(c[:, 0]) >= absx_min
            if tonos is not None: ok &= np.isin(t, tonos)
            C.append(c[ok]); N.append(n[ok])
        if not C: return np.zeros((0, 3)), np.zeros((0, 3))
        return np.concatenate(C), np.concatenate(N)

def elegir(P, k, rnd, min_d=0.0):
    """Muestreo de puntos alejados entre sí (farthest point) con arranque al azar."""
    if len(P) == 0: return []
    sel = [int(rnd.integers(len(P)))]
    d = np.linalg.norm(P - P[sel[0]], axis=1)
    while len(sel) < min(k, len(P)):
        j = int(np.argmax(d))
        if d[j] < min_d: break
        sel.append(j); d = np.minimum(d, np.linalg.norm(P - P[j], axis=1))
    return sel

MANTOS = [f'Manto{a}_{b}' for a in (0, 2) for b in range(7)]
VELOS_PUNTA = [f'Velo{a}_2' for a in range(9)]
GARRAS = [f'{s}Garra{k}' for s in 'DI' for k in range(4)] + ['DPulgar', 'IPulgar']
BRAZOS = ['D0', 'D1', 'I0', 'I1']
CUERPO = ['Pecho', 'Capucha'] + MANTOS + [f'Velo{a}_{b}' for a in range(9) for b in range(3)] + BRAZOS + ['DPalma', 'IPalma'] + GARRAS

# ------------------------------------------------------------------ piezas de cada elemento
def llama(m, base, alto, ancho, rnd, mats=('LlamaAmarilla', 'LlamaNaranja', 'LlamaRoja'), arriba=ARRIBA, chispas=1):
    """Llama de cubos: abajo amarilla, al medio naranja, la punta roja; se mece hacia los lados."""
    arriba = geo._n(arriba)
    _, u, v = base_de(arriba)
    n = max(3, int(alto/(ancho*0.5)) + 1)
    fase = rnd.uniform(0, 6.3); lado = rnd.uniform(0.25, 0.45)
    for i in range(n):
        f = i/(n - 1)
        s = ancho*(1 - 0.72*f)*rnd.uniform(0.85, 1.1)
        off = (u*math.sin(fase + f*3.2) + v*math.cos(fase*0.7 + f*2.6))*ancho*lado*f
        c = np.asarray(base) + arriba*alto*f + off
        mat = mats[0] if f < 0.3 else mats[1] if f < 0.68 else mats[2]
        m.add(mat, cubo(c, s, rot_azar(rnd) if f > 0.2 else None))
        if 0.15 < f < 0.7 and rnd.random() < 0.45:   # lengüeta lateral
            sale = geo._n(u*rnd.uniform(-1, 1) + v*rnd.uniform(-1, 1))
            m.add(mats[1], cubo(c + sale*s*0.6 + arriba*s*0.3, s*0.5, rot_azar(rnd)))
    for _ in range(chispas):
        if rnd.random() < 0.7:
            c = np.asarray(base) + arriba*alto*rnd.uniform(1.1, 1.5) + (u*rnd.uniform(-1, 1) + v*rnd.uniform(-1, 1))*ancho*0.5
            m.add(mats[0], cubo(c, ancho*0.22, rot_azar(rnd)))

def lagrima(m, punta, mat, r, largo, abajo=(0, -1, 0)):
    """Gota colgando de una punta."""
    c = np.asarray(punta) + geo._n(abajo)*(largo*0.55)
    m.add(mat, gota(c, r, largo, abajo))

def carambano(m, base, mat, largo, radio, abajo=(0, -1, 0)):
    m.add(mat, prisma(base, abajo, largo*0.25, radio, lados=6, punta=largo*0.75, radio_arriba=radio*0.8))

def cristal(m, base, eje, largo, radio, mat, rnd):
    m.add(mat, prisma(base, eje, largo*0.7, radio, lados=6, punta=largo*0.3, punta_abajo=radio*0.6, giro=rnd.uniform(0, 1)))

def copo(m, c, normal, r, mat, g=None):
    d, u, v = base_de(normal)
    g = g or r*0.16
    for k in range(3):
        a = math.pi*k/3
        eje = math.cos(a)*u + math.sin(a)*v
        m.add(mat, caja(c, eje, r*2, g, g, ref=d))
        for s in (1, -1):
            p = np.asarray(c) + eje*r*0.6*s
            for t in (1, -1):
                b = math.cos(a + t*math.pi/3)*u + math.sin(a + t*math.pi/3)*v
                m.add(mat, caja(p + b*r*0.15*s, b*s, r*0.35, g*0.8, g*0.8, ref=d))

def estrella(m, c, normal, r, mat, puntas=4, g=None):
    d, u, v = base_de(normal)
    g = g or r*0.14
    for k in range(puntas):
        a = math.pi*k/puntas
        eje = math.cos(a)*u + math.sin(a)*v
        largo = r*2*(1.0 if k % 2 == 0 else 0.55)
        m.add(mat, caja(c, eje, largo, g, g, ref=d))

def hojita(m, c, dir, tam, normal, mat, color=None):
    m.add(mat, hoja(c, dir, tam, tam*0.5, normal), color)

def cadena(m, p0, p1, tam, mat):
    p0 = np.asarray(p0, float); p1 = np.asarray(p1, float)
    d = p1 - p0; L = np.linalg.norm(d)
    if L < 1e-6: return
    d = d/L
    n = max(2, int(L/(tam*1.6)))
    _, u, v = base_de(d)
    for k in range(n):
        c = p0 + d*(L*(k + 0.5)/n)
        lado = u if k % 2 == 0 else v
        # eslabón: 4 barritas formando un rectángulo
        for s in (1, -1):
            m.add(mat, caja(c + lado*tam*0.32*s, d, tam*1.1, tam*0.18, tam*0.18, ref=lado))
            m.add(mat, caja(c + d*tam*0.5*s, lado, tam*0.82, tam*0.18, tam*0.18, ref=d))

# ------------------------------------------------------------------ elemento: FUEGO
def cuerpo_fuego(ctx, rnd, mallas):
    # llamas sobre la capucha
    P, N = ctx.caras(['Capucha'], ny_min=0.45, y_min=1.36)
    for k in elegir(P, 13, rnd, 0.045):
        alto = 0.09 + 0.15*max(0.0, 1 - abs(P[k][0])/0.32)*rnd.uniform(0.7, 1.15)
        llama(mallas['Capucha'], P[k] - ARRIBA*0.012, alto, 0.07, rnd)
    # hombros
    P, N = ctx.caras(['Pecho'] + MANTOS[:2] + MANTOS[7:9], ny_min=0.55, y_min=1.12, absx_min=0.16)
    for k in elegir(P, 12, rnd, 0.06):
        llama(mallas['Pecho'], P[k] - ARRIBA*0.01, rnd.uniform(0.06, 0.13), 0.055, rnd)
    # puntas del manto
    for nm in MANTOS:
        t = ctx.punta(nm)
        llama(mallas[nm], t, rnd.uniform(0.05, 0.09), 0.03, rnd)
    # lava que cuelga de garras y colas
    for nm in GARRAS + VELOS_PUNTA:
        lagrima(mallas[nm], ctx.punta(nm), 'Lava', rnd.uniform(0.011, 0.016), rnd.uniform(0.03, 0.05))

def rayo_fuego(m, rnd):
    for _ in range(3):
        d = geo._n(rnd.normal(size=3))
        llama(m, d*0.012, rnd.uniform(0.05, 0.09), 0.026, rnd, arriba=d, chispas=1)

def choque_fuego(m, rnd):
    for k in range(14):
        a = 2*math.pi*k/14 + rnd.uniform(-0.15, 0.15)
        d = np.array([math.cos(a), math.sin(a), rnd.uniform(-0.25, 0.25)])
        llama(m, d*0.04, rnd.uniform(0.16, 0.33), 0.07, rnd, arriba=d, chispas=2)
    for _ in range(10):
        d = geo._n(rnd.normal(size=3)); m.add('Humo', cubo(d*rnd.uniform(0.2, 0.34), rnd.uniform(0.04, 0.07), rot_azar(rnd)))
    m.add('LlamaAmarilla', esfera((0, 0, 0), 0.09, 1))

def orbe_fuego(m, rnd):
    for _ in range(34):
        d = geo._n(rnd.normal(size=3))
        m.add('LlamaNaranja' if rnd.random() < 0.6 else 'LlamaRoja', cubo(d*rnd.uniform(0.07, 0.12), rnd.uniform(0.04, 0.065), rot_azar(rnd)))
    for i in range(16):
        f = i/15
        c = np.array([rnd.uniform(-1, 1)*0.04*f, rnd.uniform(-1, 1)*0.04*f, -0.1 - 0.36*f])
        m.add('LlamaNaranja' if f < 0.5 else 'LlamaRoja', cubo(c, 0.07*(1 - 0.75*f), rot_azar(rnd)))
    for _ in range(6):
        m.add('LlamaAmarilla', cubo(np.array([rnd.uniform(-0.1, 0.1), rnd.uniform(-0.1, 0.1), rnd.uniform(-0.45, -0.1)]), 0.015, rot_azar(rnd)))

def canal_fuego(m, rnd, k):
    fase = k*2.1
    for i in range(26):
        f = i/25; y = 0.64*f
        c = np.array([math.sin(fase + f*9)*0.025, y, math.cos(fase + f*9)*0.025])
        mat = ('LlamaAmarilla', 'LlamaNaranja', 'LlamaRoja')[int(rnd.integers(3))]
        m.add(mat, cubo(c, rnd.uniform(0.024, 0.04), rot_azar(rnd)))

def foco_fuego(m, rnd):
    for _ in range(12):
        d = geo._n(rnd.normal(size=3)); d[2] *= 0.4
        m.add('LlamaAmarilla' if rnd.random() < 0.5 else 'LlamaNaranja', cubo(d*0.04, 0.04, rot_azar(rnd)))
    for k in range(6):
        a = 2*math.pi*k/6
        llama(m, np.array([math.cos(a), math.sin(a), 0])*0.05, 0.07, 0.03, rnd, arriba=np.array([math.cos(a), math.sin(a), 0.2]))

def prision_fuego(m, rnd):
    # charco de lava y rocas alrededor
    for k in range(18):
        a = 2*math.pi*k/18 + rnd.uniform(-0.1, 0.1); r = rnd.uniform(0.24, 0.36)
        c = np.array([math.cos(a)*r, rnd.uniform(0.02, 0.06), math.sin(a)*r])
        m.add('Roca', cubo(c, rnd.uniform(0.07, 0.11), rot_azar(rnd)), hex2lin(['#1a120e', '#241a14', '#120c0a'][k % 3]))
    for k in range(10):
        a = 2*math.pi*k/10; r = rnd.uniform(0.05, 0.25)
        m.add('Lava', caja(np.array([math.cos(a)*r, 0.012, math.sin(a)*r]), (1, 0, 0), rnd.uniform(0.1, 0.18), rnd.uniform(0.1, 0.18), 0.02))
    # columnas de fuego
    for k in range(8):
        a = 2*math.pi*k/8 + rnd.uniform(-0.2, 0.2); r = rnd.uniform(0.22, 0.3)
        llama(m, np.array([math.cos(a)*r, 0.03, math.sin(a)*r]), rnd.uniform(0.4, 0.78), 0.09, rnd, chispas=2)

def nucleo_fuego(m, rnd):
    for k in range(8):
        a = 2*math.pi*k/8 + rnd.uniform(-0.2, 0.2)
        d = np.array([math.cos(a), math.sin(a), rnd.uniform(-0.1, 0.3)])
        llama(m, d*0.05, rnd.uniform(0.05, 0.1), 0.03, rnd, arriba=d, chispas=0)

# ------------------------------------------------------------------ ayudas comunes
def disco(m, c, r, mat, rnd, lados=22, alto=0.006, color=None, irregular=0.18):
    c = np.asarray(c, float)
    rs = [r*(1 + rnd.uniform(-irregular, irregular)) for _ in range(lados)]
    pts = [c + np.array([math.cos(2*math.pi*k/lados)*rs[k], 0, math.sin(2*math.pi*k/lados)*rs[k]]) for k in range(lados)]
    arriba = np.array([0, alto, 0])
    tris = []
    for k in range(lados):
        a = pts[k]; b = pts[(k + 1) % lados]
        tris += [(c + arriba, b + arriba, a + arriba), (c, a, b), (a, b, b + arriba), (a, b + arriba, a + arriba)]
    m.add(mat, geo._caras(tris), color)

def nube(m, c, r, mat, rnd, aplastar=1.0):
    P, N, I = esfera(c, r, 1)
    if aplastar != 1.0:
        P = np.asarray(c) + (P - np.asarray(c))*np.array([1, aplastar, 1])
    m.add(mat, (P, N, I))

def colgantes(ctx, nombres, k, rnd, min_d=0.05, ny_max=-0.55, y_min=None, y_max=None):
    """Puntos en caras que miran hacia abajo (para gotas, carámbanos, chorros). Devuelve (pieza, punto)."""
    out = []
    for nm in nombres:
        P, N = ctx.caras([nm], ny_max=ny_max, y_min=y_min, y_max=y_max)
        for i in elegir(P, k, rnd, min_d):
            out.append((nm, P[i]))
    return out

def de_arriba(ctx, nombres, k, rnd, min_d=0.05, ny_min=0.55, y_min=None, absx_min=None, por_pieza=False):
    out = []
    if por_pieza:
        for nm in nombres:
            P, N = ctx.caras([nm], ny_min=ny_min, y_min=y_min, absx_min=absx_min)
            for i in elegir(P, k, rnd, min_d): out.append((nm, P[i], N[i]))
        return out
    for nm in nombres:
        P, N = ctx.caras([nm], ny_min=ny_min, y_min=y_min, absx_min=absx_min)
        for i in elegir(P, k, rnd, min_d): out.append((nm, P[i], N[i]))
    return out

def chorro(m, p, largo, ancho, rnd, mat='Agua', mat_gota='Agua'):
    """Hilo de agua que cae de un borde: tramos que se afinan y una gota al final."""
    n = max(2, int(largo/0.03))
    fase = rnd.uniform(0, 6.3)
    for i in range(n):
        f0 = i/n; f1 = (i + 1)/n
        a = np.asarray(p) + np.array([math.sin(fase + f0*4)*ancho*0.3, -largo*f0, 0])
        b = np.asarray(p) + np.array([math.sin(fase + f1*4)*ancho*0.3, -largo*f1, 0])
        g = ancho*(1 - 0.55*f0)
        m.add(mat, caja((a + b)/2, b - a, np.linalg.norm(b - a)*1.05, g, g))
    lagrima(m, np.asarray(p) + np.array([0, -largo, 0]), mat_gota, ancho*0.75, ancho*2.2)

def bocanada(m, c, tam, mat, rnd):
    if mat == 'Niebla':
        m.add(mat, esfera(c, tam*0.6, 1))
    else:
        m.add(mat, cubo(c, tam, rot_azar(rnd)))

def raices(m, p0, p1, grosor, rnd, mat='Corteza', color=None, curva=0.25, pasos=8):
    p0 = np.asarray(p0, float); p1 = np.asarray(p1, float)
    d = p1 - p0; L = np.linalg.norm(d)
    _, u, v = base_de(d)
    fase = rnd.uniform(0, 6.3)
    prev = p0
    for i in range(1, pasos + 1):
        f = i/pasos
        q = p0 + d*f + (u*math.sin(fase + f*3) + v*math.cos(fase + f*2.4))*L*curva*math.sin(math.pi*f)
        g = grosor*(1 - 0.6*f)
        m.add(mat, caja((prev + q)/2, q - prev, np.linalg.norm(q - prev)*1.1, g, g), color)
        prev = q
    return prev

def flor(m, c, normal, r, color_petalo, rnd, mat='Hoja'):
    d, u, v = base_de(normal)
    for k in range(5):
        a = 2*math.pi*k/5 + rnd.uniform(-0.1, 0.1)
        e = math.cos(a)*u + math.sin(a)*v
        m.add(mat, hoja(np.asarray(c) + e*r*0.55 + d*r*0.1, e + d*0.35, r*1.1, r*0.7, d), color_petalo)
    m.add(mat, cubo(np.asarray(c) + d*r*0.2, r*0.45), hex2lin('#ffd23a'))

def hongo(m, c, alto, r, rnd):
    m.add('Hoja', prisma(c, (0, 1, 0), alto, r*0.35, lados=6), hex2lin('#e8dcc0'))
    top = np.asarray(c) + np.array([0, alto, 0])
    m.add('Hoja', prisma(top - np.array([0, r*0.15, 0]), (0, 1, 0), r*0.3, r, lados=8, punta=r*0.55), hex2lin('#c0261c'))
    for k in range(4):
        a = 2*math.pi*k/4 + rnd.uniform(0, 1)
        m.add('Hoja', cubo(top + np.array([math.cos(a)*r*0.55, r*0.32, math.sin(a)*r*0.55]), r*0.22), hex2lin('#f4efe6'))

def rama(m, p0, dir, largo, grosor, rnd, hojas=True, profundidad=2):
    d = geo._n(dir)
    p1 = raices(m, p0, np.asarray(p0) + d*largo, grosor, rnd, mat='Corteza', color=hex2lin('#3b2a17'), curva=0.12, pasos=4)
    if hojas:
        for _ in range(3):
            n = geo._n(rnd.normal(size=3))
            hojita(m, p1 + n*largo*0.12, d + n*0.6, largo*0.45, n, 'Hoja', hex2lin(['#4f8f22', '#6aa82a', '#3f7a1c'][int(rnd.integers(3))]))
    if profundidad > 0:
        for s in (1, -1):
            n = geo._n(np.cross(d, rnd.normal(size=3)))
            rama(m, np.asarray(p0) + d*largo*rnd.uniform(0.45, 0.7), d + n*0.9*s, largo*0.55, grosor*0.65, rnd, hojas, profundidad - 1)

def cuerno(m, base, afuera, largo, grosor, rnd, mat='Cuerno', mat_punta='Grieta'):
    p = np.asarray(base, float); d = geo._n(np.asarray(afuera) + np.array([0, 1.2, 0]))
    pasos = 7
    for i in range(pasos):
        f = i/pasos
        d2 = geo._n(d + np.array([0, -0.55, -0.55])*f*0.9 + np.asarray(afuera)*0.25*f)
        q = p + d2*largo/pasos
        g = grosor*(1 - 0.8*f)
        m.add(mat_punta if i == pasos - 1 else mat, caja((p + q)/2, q - p, np.linalg.norm(q - p)*1.15, g, g))
        p = q; d = d2

def burbuja(m, c, r, mat='Agua', brillo='AguaBrillo'):
    m.add(mat, esfera(c, r, 1))
    m.add(brillo, cubo(np.asarray(c) + np.array([-r*0.35, r*0.45, r*0.55]), r*0.28))

def sello(m, c, r, mat, rnd, puntas=5):
    c = np.asarray(c, float)
    m.add(mat, anillo(c, (0, 1, 0), r, r*0.035, n=40, alto=r*0.012))
    m.add(mat, anillo(c, (0, 1, 0), r*0.84, r*0.025, n=36, alto=r*0.012))
    pts = [c + np.array([math.cos(math.pi/2 + 2*math.pi*k/puntas)*r*0.84, 0, math.sin(math.pi/2 + 2*math.pi*k/puntas)*r*0.84]) for k in range(puntas)]
    for k in range(puntas):
        a = pts[k]; b = pts[(k + 2) % puntas]
        m.add(mat, caja((a + b)/2, b - a, np.linalg.norm(b - a), r*0.03, r*0.012, ref=(0, 1, 0)))
    for k in range(puntas*3):   # runas entre los anillos
        a = 2*math.pi*k/(puntas*3)
        q = c + np.array([math.cos(a)*r*0.92, 0, math.sin(a)*r*0.92])
        m.add(mat, caja(q, (math.cos(a + 1.2), 0, math.sin(a + 1.2)), r*0.07, r*0.022, r*0.012, ref=(0, 1, 0)))

# ------------------------------------------------------------------ AGUA
def cuerpo_agua(ctx, rnd, mallas):
    # hilos de agua que caen de la capucha, el pecho, el manto y los brazos
    for nm, p in colgantes(ctx, ['Capucha'], 5, rnd, 0.08, y_max=1.15):
        chorro(mallas[nm], p, rnd.uniform(0.06, 0.14), 0.018, rnd)
    for nm, p in colgantes(ctx, MANTOS, 2, rnd, 0.07):
        if rnd.random() < 0.8: chorro(mallas[nm], p, rnd.uniform(0.06, 0.2), 0.022, rnd)
    for nm, p in colgantes(ctx, BRAZOS + ['Pecho'], 3, rnd, 0.07):
        chorro(mallas[nm], p, rnd.uniform(0.06, 0.16), 0.022, rnd)
    # agua que corre sobre el cuerpo: láminas finas sobre lo que mira hacia arriba
    for nm, p, n in de_arriba(ctx, MANTOS + ['Capucha', 'Pecho'] + BRAZOS, 34, rnd, 0.05, ny_min=0.35):
        nube(mallas[nm], p + n*0.006, rnd.uniform(0.018, 0.03), 'Agua', rnd, aplastar=0.45)
    # gotas colgando de todas las puntas
    for nm in GARRAS + VELOS_PUNTA + MANTOS:
        lagrima(mallas[nm], ctx.punta(nm), 'Agua', rnd.uniform(0.012, 0.018), rnd.uniform(0.03, 0.05))
    # piel mojada: perlas de agua sobre la capucha y los hombros
    for nm, p, n in de_arriba(ctx, ['Capucha', 'Pecho'] + MANTOS[:3] + MANTOS[7:10], 26, rnd, 0.06, ny_min=0.3):
        burbuja(mallas[nm], p + n*0.008, rnd.uniform(0.008, 0.014))

def esquirla_agua(m, rnd, tam):
    burbuja(m, (0, 0, 0), tam*1.1)

def rayo_agua(m, rnd):
    for k in range(5):
        a = 2*math.pi*k/5 + rnd.uniform(-0.3, 0.3)
        c = np.array([math.cos(a)*0.07, rnd.uniform(-0.03, 0.03), math.sin(a)*0.07])
        m.add('Agua', gota(c, 0.011, 0.028, abajo=-geo._n(np.array([-math.sin(a), 0.2, math.cos(a)]))))

def choque_agua(m, rnd):
    for k in range(16):
        a = 2*math.pi*k/16 + rnd.uniform(-0.1, 0.1)
        d = np.array([math.cos(a), math.sin(a), rnd.uniform(-0.2, 0.2)])
        for i in range(4):
            f = (i + 1)/4
            m.add('Agua', gota(d*(0.08 + 0.28*f), 0.03*(1.1 - 0.6*f), 0.07*(1.1 - 0.5*f), abajo=-d))
    m.add('Agua', esfera((0, 0, 0), 0.12, 1))
    m.add('Espuma', anillo((0, 0, 0), (0, 0, 1), 0.2, 0.03, n=20))

def orbe_agua(m, rnd):
    m.add('Agua', esfera((0, 0, 0), 0.13, 1))
    m.add('AguaBrillo', anillo((0, 0, 0), (0.3, 1, 0.2), 0.16, 0.018, n=18))
    for i in range(10):
        f = i/9
        c = np.array([rnd.uniform(-1, 1)*0.05*f, rnd.uniform(-1, 1)*0.05*f, -0.12 - 0.34*f])
        m.add('Agua', gota(c, 0.035*(1 - 0.6*f), 0.08*(1 - 0.5*f), abajo=(0, 0, 1)))

def canal_agua(m, rnd, k):
    fase = k*2.1
    prev = None
    for i in range(22):
        f = i/21
        c = np.array([math.sin(fase + f*7)*0.02, 0.64*f, math.cos(fase + f*7)*0.02])
        if prev is not None:
            m.add('Agua', caja((prev + c)/2, c - prev, np.linalg.norm(c - prev)*1.15, 0.03, 0.03))
        prev = c
    for _ in range(6):
        m.add('Agua', gota(np.array([rnd.uniform(-0.05, 0.05), rnd.uniform(0.05, 0.6), rnd.uniform(-0.05, 0.05)]), 0.012, 0.03))

def foco_agua(m, rnd):
    for r_, n_ in ((0.06, 10), (0.1, 14)):
        for k in range(n_):
            a = 2*math.pi*k/n_
            c = np.array([math.cos(a)*r_, math.sin(a)*r_, 0])
            m.add('Agua', gota(c, 0.013, 0.03, abajo=(-math.sin(a), math.cos(a), 0)))
    burbuja(m, (0, 0, 0), 0.04)

def prision_agua(m, rnd):
    for h in range(4):
        fase = h*math.pi/2
        prev = None
        for i in range(30):
            f = i/29
            a = fase + f*2*math.pi*1.3
            r = 0.34 - 0.1*f
            c = np.array([math.cos(a)*r, 0.02 + 0.78*f, math.sin(a)*r])
            if prev is not None:
                m.add('Agua', caja((prev + c)/2, c - prev, np.linalg.norm(c - prev)*1.1, 0.07*(1 - 0.4*f), 0.025))
            prev = c
    m.add('Espuma', anillo((0, 0.03, 0), (0, 1, 0), 0.34, 0.05, n=22, alto=0.05))
    for _ in range(14):
        a = rnd.uniform(0, 6.3); r = rnd.uniform(0.15, 0.4)
        m.add('Agua', gota(np.array([math.cos(a)*r, rnd.uniform(0.1, 0.9), math.sin(a)*r]), 0.016, 0.04))

def nucleo_agua(m, rnd):
    for _ in range(10):
        d = geo._n(rnd.normal(size=3)); d[2] = abs(d[2])
        burbuja(m, d*rnd.uniform(0.06, 0.12), rnd.uniform(0.012, 0.022))

def suelo_agua(m, rnd):
    disco(m, (0, 0.003, 0), 0.55, 'Agua', rnd, irregular=0.22)
    for (x, z, r) in ((0.05, 0.02, 0.16), (-0.18, 0.12, 0.1), (0.2, -0.15, 0.12), (0.0, 0.0, 0.32)):
        m.add('AguaBrillo', anillo((x, 0.01, z), (0, 1, 0), r, 0.008, n=max(10, int(r*120)), alto=0.003))

# ------------------------------------------------------------------ HIELO
def cuerpo_hielo(ctx, rnd, mallas):
    # racimos de cristales sobre la capucha y los hombros
    for nm, p, n in de_arriba(ctx, ['Capucha'], 4, rnd, 0.1, ny_min=0.5, y_min=1.38) + de_arriba(ctx, ['Pecho'] + MANTOS[:2] + MANTOS[7:9], 6, rnd, 0.12, ny_min=0.5, y_min=1.12, absx_min=0.15):
        for _ in range(4):
            e = geo._n(n + ARRIBA*0.8 + rnd.normal(size=3)*0.35)
            cristal(mallas[nm], p - e*0.01, e, rnd.uniform(0.07, 0.2), rnd.uniform(0.016, 0.03), 'Hielo', rnd)
    # carámbanos colgando del manto, los brazos, la capucha y el pecho
    for nm, p in colgantes(ctx, MANTOS, 2, rnd, 0.06) + colgantes(ctx, BRAZOS + ['Pecho'], 3, rnd, 0.06) + colgantes(ctx, ['Capucha'], 6, rnd, 0.06, y_max=1.15):
        carambano(mallas[nm], p + ARRIBA*0.005, 'Hielo', rnd.uniform(0.05, 0.15), rnd.uniform(0.01, 0.018))
    for nm in VELOS_PUNTA + GARRAS:
        carambano(mallas[nm], ctx.punta(nm) + ARRIBA*0.01, 'Hielo', rnd.uniform(0.04, 0.08), 0.01)
    # escarcha (nieve) sobre lo que mira hacia arriba
    for nm, p, n in de_arriba(ctx, MANTOS + ['Pecho', 'Capucha'] + BRAZOS, 26, rnd, 0.06, ny_min=0.6):
        d = np.cross(n, rnd.normal(size=3)); d = geo._n(d)
        mallas[nm].add('Nieve', caja(p + n*0.006, d, rnd.uniform(0.04, 0.07), rnd.uniform(0.03, 0.05), 0.012, ref=n))

def esquirla_hielo(m, rnd, tam):
    m.add('Hielo', bipiramide((0, 0, 0), geo._n(rnd.normal(size=3)), tam*1.9, tam*1.2, tam*0.7))

def rayo_hielo(m, rnd):
    copo(m, geo._n(rnd.normal(size=3))*0.05, geo._n(rnd.normal(size=3)), 0.035, 'Escarcha')
    for _ in range(3):
        m.add('Escarcha', cubo(geo._n(rnd.normal(size=3))*rnd.uniform(0.05, 0.1), 0.01, rot_azar(rnd)))

def choque_hielo(m, rnd):
    for k in range(14):
        a = 2*math.pi*k/14 + rnd.uniform(-0.15, 0.15)
        d = np.array([math.cos(a), math.sin(a), rnd.uniform(-0.3, 0.3)])
        cristal(m, d*0.05, d, rnd.uniform(0.14, 0.32), rnd.uniform(0.025, 0.045), 'Hielo', rnd)
    for _ in range(6):
        copo(m, np.array([rnd.uniform(-0.35, 0.35), rnd.uniform(-0.35, 0.35), rnd.uniform(-0.1, 0.1)]), (0, 0, 1), 0.04, 'Escarcha')

def orbe_hielo(m, rnd):
    for _ in range(12):
        d = geo._n(rnd.normal(size=3))
        cristal(m, d*0.03, d, rnd.uniform(0.1, 0.18), rnd.uniform(0.022, 0.035), 'Hielo', rnd)
    for i in range(6):
        f = i/5
        copo(m, np.array([rnd.uniform(-0.05, 0.05), rnd.uniform(-0.05, 0.05), -0.14 - 0.3*f]), (0, 0, 1), 0.03*(1 - 0.4*f), 'Escarcha')

def canal_hielo(m, rnd, k):
    for i in range(9):
        f = i/8
        e = geo._n(np.array([rnd.uniform(-0.4, 0.4), 1, rnd.uniform(-0.4, 0.4)]))
        cristal(m, np.array([0, 0.64*f, 0]), e, 0.08, 0.016, 'Hielo', rnd)
    for _ in range(3):
        copo(m, np.array([rnd.uniform(-0.05, 0.05), rnd.uniform(0.05, 0.6), rnd.uniform(-0.05, 0.05)]), geo._n(rnd.normal(size=3)), 0.025, 'Escarcha')

def foco_hielo(m, rnd):
    copo(m, (0, 0, 0.01), (0, 0, 1), 0.1, 'Escarcha', g=0.014)
    for k in range(6):
        a = 2*math.pi*k/6
        cristal(m, (0, 0, 0), np.array([math.cos(a), math.sin(a), 0.3]), 0.07, 0.014, 'Hielo', rnd)

def nucleo_hielo(m, rnd):
    for k in range(10):
        d = geo._n(rnd.normal(size=3)); d[2] = abs(d[2])
        cristal(m, d*0.04, d, rnd.uniform(0.05, 0.1), 0.012, 'Hielo', rnd)

def suelo_hielo(m, rnd):
    disco(m, (0, 0.002, 0), 0.58, 'Nieve', rnd, irregular=0.25)
    disco(m, (0, 0.004, 0), 0.4, 'Hielo', rnd, irregular=0.2)
    for _ in range(9):
        a = rnd.uniform(0, 6.3); r = rnd.uniform(0.25, 0.55)
        cristal(m, np.array([math.cos(a)*r, 0.0, math.sin(a)*r]), geo._n(np.array([math.cos(a)*0.4, 1, math.sin(a)*0.4])), rnd.uniform(0.06, 0.16), 0.02, 'Hielo', rnd)

# ------------------------------------------------------------------ NATURALEZA
VERDES = ['#3f7a1c', '#4f8f22', '#6aa82a', '#2f6a18', '#86b83a']
def cuerpo_naturaleza(ctx, rnd, mallas):
    # hojas sobre la capucha, los hombros y en las puntas del manto
    for nm, p, n in de_arriba(ctx, ['Capucha'], 10, rnd, 0.05, ny_min=0.35, y_min=1.3) + de_arriba(ctx, ['Pecho'] + MANTOS, 26, rnd, 0.06, ny_min=0.4):
        for _ in range(2):
            e = geo._n(n + rnd.normal(size=3)*0.6)
            hojita(mallas[nm], p + e*0.02, e, rnd.uniform(0.05, 0.08), geo._n(np.cross(e, rnd.normal(size=3))), 'Hoja', hex2lin(VERDES[int(rnd.integers(len(VERDES)))]))
    for nm in MANTOS:
        t = ctx.punta(nm)
        for _ in range(3):
            e = geo._n(rnd.normal(size=3) + ARRIBA*0.3)
            hojita(mallas[nm], t + e*0.025, e, rnd.uniform(0.05, 0.08), geo._n(np.cross(e, rnd.normal(size=3))), 'Hoja', hex2lin(VERDES[int(rnd.integers(len(VERDES)))]))
    # ramas como cuernos en la capucha
    for s in (1, -1):
        base = np.array([0.13*s, 1.5, -0.02])
        rama(mallas['Capucha'], base, np.array([0.5*s, 1, -0.25]), 0.2, 0.03, rnd)
    # enredaderas alrededor de los brazos
    for nm in BRAZOS:
        M = ctx.mundo(nm); a = M[:3, 3]; t = ctx.punta(nm)
        eje = t - a; L = np.linalg.norm(eje); d = eje/L
        _, u, v = base_de(d)
        prev = None
        for i in range(17):
            f = i/16; ang = f*2*math.pi*2.2
            c = a + d*L*f + (u*math.cos(ang) + v*math.sin(ang))*0.075
            if prev is not None:
                mallas[nm].add('Hoja', caja((prev + c)/2, c - prev, np.linalg.norm(c - prev)*1.15, 0.016, 0.016), hex2lin('#2f5a16'))
                if i % 4 == 0:
                    n = geo._n(c - (a + d*L*f))
                    hojita(mallas[nm], c + n*0.02, n + d*0.3, 0.045, np.cross(n, d), 'Hoja', hex2lin(VERDES[i % len(VERDES)]))
            prev = c
    # flores y hongos en los hombros
    colores = ['#f06aa0', '#ffffff', '#ffd23a', '#c46af0', '#ff8a5a']
    for k, (nm, p, n) in enumerate(de_arriba(ctx, ['Pecho', 'Capucha'] + MANTOS[:2] + MANTOS[7:9], 7, rnd, 0.1, ny_min=0.6, y_min=1.1)):
        flor(mallas[nm], p + n*0.01, n, 0.03, hex2lin(colores[k % len(colores)]), rnd)
    for nm, p, n in de_arriba(ctx, MANTOS[7:9], 2, rnd, 0.08, ny_min=0.6):
        hongo(mallas[nm], p, rnd.uniform(0.03, 0.05), rnd.uniform(0.025, 0.035), rnd)
    # raíces y musgo colgando de las colas y del manto
    for nm in VELOS_PUNTA + MANTOS[::2]:
        t = ctx.punta(nm)
        raices(mallas[nm], t, t + np.array([rnd.uniform(-0.04, 0.04), -rnd.uniform(0.08, 0.16), rnd.uniform(-0.04, 0.04)]), 0.014, rnd, mat='Hoja', color=hex2lin('#3b5a1a'), pasos=5)

def esquirla_naturaleza(m, rnd, tam):
    e = geo._n(rnd.normal(size=3))
    hojita(m, (0, 0, 0), e, tam*3.2, geo._n(np.cross(e, rnd.normal(size=3))), 'Hoja', hex2lin(VERDES[int(rnd.integers(len(VERDES)))]))

def rayo_naturaleza(m, rnd):
    for _ in range(4):
        m.add('Polen', cubo(geo._n(rnd.normal(size=3))*rnd.uniform(0.03, 0.1), rnd.uniform(0.008, 0.014), rot_azar(rnd)))
    e = geo._n(rnd.normal(size=3))
    hojita(m, e*0.06, e, 0.04, geo._n(np.cross(e, rnd.normal(size=3))), 'Hoja', hex2lin('#86b83a'))

def choque_naturaleza(m, rnd):
    colores = ['#f06aa0', '#ffffff', '#ffd23a']
    for k in range(22):
        a = 2*math.pi*k/22 + rnd.uniform(-0.1, 0.1); r = rnd.uniform(0.1, 0.36)
        d = np.array([math.cos(a), math.sin(a), rnd.uniform(-0.3, 0.3)])
        col = VERDES[k % len(VERDES)] if k % 3 else colores[k % 3]
        hojita(m, d*r, d, rnd.uniform(0.06, 0.1), geo._n(np.cross(d, rnd.normal(size=3))), 'Hoja', hex2lin(col))
    for _ in range(10):
        m.add('Polen', cubo(geo._n(rnd.normal(size=3))*rnd.uniform(0.05, 0.3), 0.014, rot_azar(rnd)))

def orbe_naturaleza(m, rnd):
    m.add('Hoja', esfera((0, 0, 0), 0.1, 1), hex2lin('#3f7a1c'))
    for _ in range(14):
        d = geo._n(rnd.normal(size=3))
        m.add('Corteza', prisma(d*0.085, d, 0.03, 0.014, lados=5, punta=0.06), hex2lin('#5a3d1e'))
    for i in range(8):
        f = i/7
        e = geo._n(rnd.normal(size=3))
        hojita(m, np.array([rnd.uniform(-0.06, 0.06), rnd.uniform(-0.06, 0.06), -0.13 - 0.32*f]), e, 0.06*(1 - 0.4*f), geo._n(np.cross(e, rnd.normal(size=3))), 'Hoja', hex2lin(VERDES[i % len(VERDES)]))

def canal_naturaleza(m, rnd, k):
    fase = k*2.1; prev = None
    for i in range(22):
        f = i/21
        c = np.array([math.sin(fase + f*8)*0.03, 0.64*f, math.cos(fase + f*8)*0.03])
        if prev is not None:
            m.add('Hoja', caja((prev + c)/2, c - prev, np.linalg.norm(c - prev)*1.15, 0.02, 0.02), hex2lin('#2f5a16'))
            if i % 3 == 0:
                n = geo._n(np.array([math.sin(fase + f*8), 0, math.cos(fase + f*8)]))
                hojita(m, c + n*0.025, n + np.array([0, 0.3, 0]), 0.05, np.cross(n, (0, 1, 0)), 'Hoja', hex2lin(VERDES[i % len(VERDES)]))
        prev = c

def foco_naturaleza(m, rnd):
    for k in range(8):
        a = 2*math.pi*k/8
        e = np.array([math.cos(a), math.sin(a), 0.25])
        m.add('Hoja', hoja(e*0.045, e, 0.08, 0.045, (0, 0, 1)), hex2lin('#f06aa0' if k % 2 else '#ff9ac4'))
    m.add('Polen', cubo((0, 0, 0.015), 0.035))

def prision_naturaleza(m, rnd):
    for k in range(7):
        a = 2*math.pi*k/7 + rnd.uniform(-0.2, 0.2)
        base = np.array([math.cos(a)*0.34, 0.0, math.sin(a)*0.34])
        punta = np.array([math.cos(a + 0.9)*0.12, rnd.uniform(0.6, 0.85), math.sin(a + 0.9)*0.12])
        fin = raices(m, base, punta, 0.06, rnd, mat='Corteza', color=hex2lin('#4a3218'), curva=0.18, pasos=9)
        for _ in range(5):
            f = rnd.uniform(0.15, 0.9)
            p = base + (punta - base)*f
            e = geo._n(rnd.normal(size=3))
            m.add('Corteza', prisma(p, e, 0.01, 0.012, lados=4, punta=0.05), hex2lin('#d8c8a0'))
        hojita(m, fin, geo._n(punta - base), 0.07, geo._n(np.cross(punta - base, (0, 1, 0))), 'Hoja', hex2lin('#6aa82a'))
    for k in range(5):
        a = 2*math.pi*k/5 + 0.3
        flor(m, np.array([math.cos(a)*0.4, 0.02, math.sin(a)*0.4]), (0, 1, 0), 0.04, hex2lin(['#f06aa0', '#ffffff', '#ffd23a'][k % 3]), rnd)

def nucleo_naturaleza(m, rnd):
    for k in range(7):
        d = geo._n(rnd.normal(size=3)); d[2] = abs(d[2])
        raices(m, d*0.04, d*0.13, 0.012, rnd, mat='Hoja', color=hex2lin('#3f7a1c'), pasos=4)

def suelo_naturaleza(m, rnd):
    for _ in range(70):
        a = rnd.uniform(0, 6.3); r = rnd.uniform(0.0, 0.6)
        c = np.array([math.cos(a)*r, 0.0, math.sin(a)*r])
        alto = rnd.uniform(0.04, 0.12)
        e = geo._n(np.array([rnd.uniform(-0.3, 0.3), 1, rnd.uniform(-0.3, 0.3)]))
        m.add('Hoja', prisma(c, e, alto*0.3, 0.008, lados=4, punta=alto*0.7), hex2lin(VERDES[int(rnd.integers(len(VERDES)))]))
    for k in range(6):
        a = rnd.uniform(0, 6.3); r = rnd.uniform(0.2, 0.55)
        flor(m, np.array([math.cos(a)*r, 0.05, math.sin(a)*r]), (0, 1, 0), 0.03, hex2lin(['#f06aa0', '#ffffff', '#ffd23a'][k % 3]), rnd)

# ------------------------------------------------------------------ LUZ
def cuerpo_luz(ctx, rnd, mallas):
    # halo dorado sobre la capucha
    mallas['Capucha'].add('Oro', anillo(np.array([0.0, 1.72, -0.06]), np.array([0, 1, 0.25]), 0.17, 0.028, n=28, alto=0.018))
    mallas['Capucha'].add('OroBlanco', anillo(np.array([0.0, 1.72, -0.06]), np.array([0, 1, 0.25]), 0.17, 0.012, n=28, alto=0.03))
    # rayos de sol detrás de la cabeza
    c = np.array([0.0, 1.3, -0.3])
    for k in range(14):
        a = math.pi*(0.05 + 0.9*k/13)
        d = np.array([math.cos(a), math.sin(a)*0.9 + 0.1, -0.15])
        L = rnd.uniform(0.38, 0.7) if k % 2 == 0 else rnd.uniform(0.22, 0.38)
        mallas['Pecho'].add('RayoSol', caja(c + d*(0.25 + L/2), d, L, 0.035, 0.01, ref=(0, 0, 1)))
    # gemas en el pecho y los hombros
    for nm, p, n in de_arriba(ctx, ['Pecho'], 5, rnd, 0.1, ny_min=0.2) + de_arriba(ctx, MANTOS[:2] + MANTOS[7:9], 2, rnd, 0.1, ny_min=0.5):
        mallas[nm].add('Gema', bipiramide(p + n*0.012, n, 0.035, 0.02, 0.018, lados=4))
    # plumas de luz en las puntas del manto
    for nm in MANTOS:
        t = ctx.punta(nm)
        e = geo._n(t - ctx.mundo(nm)[:3, 3])
        mallas[nm].add('Oro', hoja(t + e*0.03, e, 0.09, 0.035, np.array([0, 0, 1])))

def esquirla_luz(m, rnd, tam):
    m.add('Oro', bipiramide((0, 0, 0), geo._n(rnd.normal(size=3)), tam*1.4, tam*1.4, tam*0.8, lados=4))

def rayo_luz(m, rnd):
    estrella(m, geo._n(rnd.normal(size=3))*0.05, geo._n(rnd.normal(size=3)), 0.05, 'Destello', puntas=4, g=0.006)

def choque_luz(m, rnd):
    for k in range(16):
        a = 2*math.pi*k/16
        d = np.array([math.cos(a), math.sin(a), 0])
        L = 0.36 if k % 2 == 0 else 0.22
        m.add('Destello', caja(d*(0.06 + L/2), d, L, 0.022, 0.022, ref=(0, 0, 1)))
    m.add('Oro', anillo((0, 0, 0), (0, 0, 1), 0.2, 0.03, n=24))
    m.add('OroBlanco', esfera((0, 0, 0), 0.08, 1))

def orbe_luz(m, rnd):
    m.add('OroBlanco', esfera((0, 0, 0), 0.1, 1))
    for k in range(12):
        d = geo._n(rnd.normal(size=3))
        m.add('Destello', caja(d*0.17, d, 0.14, 0.014, 0.014))
    m.add('Oro', anillo((0, 0, 0), (0, 0, 1), 0.15, 0.016, n=20))
    for i in range(6):
        estrella(m, np.array([rnd.uniform(-0.05, 0.05), rnd.uniform(-0.05, 0.05), -0.15 - 0.3*i/5]), (0, 0, 1), 0.03, 'Destello')

def canal_luz(m, rnd, k):
    m.add('Destello', caja((0, 0.32, 0), (0, 1, 0), 0.64, 0.022, 0.022))
    m.add('RayoSol', caja((0, 0.32, 0), (0, 1, 0), 0.64, 0.07, 0.07))
    for i in range(4):
        m.add('Oro', anillo((0, 0.1 + 0.15*i, 0), (0, 1, 0), 0.045, 0.01, n=10))

def foco_luz(m, rnd):
    estrella(m, (0, 0, 0.01), (0, 0, 1), 0.1, 'Destello', puntas=8, g=0.012)
    m.add('Oro', anillo((0, 0, 0), (0, 0, 1), 0.06, 0.012, n=16))

def prision_luz(m, rnd):
    for k in range(14):
        a = 2*math.pi*k/14
        m.add('RayoSol', caja((math.cos(a)*0.3, 0.45, math.sin(a)*0.3), (0, 1, 0), 0.9, 0.05, 0.02, ref=(math.cos(a), 0, math.sin(a))))
    for y in (0.05, 0.4, 0.75):
        m.add('Oro', anillo((0, y, 0), (0, 1, 0), 0.32, 0.02, n=28))
    for _ in range(10):
        a = rnd.uniform(0, 6.3)
        cristal(m, np.array([math.cos(a)*0.3, 0, math.sin(a)*0.3]), geo._n(np.array([math.cos(a)*0.3, 1, math.sin(a)*0.3])), rnd.uniform(0.1, 0.25), 0.025, 'Gema', rnd)

def nucleo_luz(m, rnd):
    for k in range(10):
        d = geo._n(rnd.normal(size=3)); d[2] = abs(d[2])
        m.add('Destello', caja(d*0.09, d, 0.08, 0.01, 0.01))

def suelo_luz(m, rnd):
    m.add('Oro', anillo((0, 0.004, 0), (0, 1, 0), 0.6, 0.022, n=44, alto=0.008))
    m.add('Oro', anillo((0, 0.004, 0), (0, 1, 0), 0.42, 0.016, n=34, alto=0.008))
    for k in range(24):
        a = 2*math.pi*k/24
        L = 0.16 if k % 2 == 0 else 0.09
        d = np.array([math.cos(a), 0, math.sin(a)])
        m.add('Oro', caja(d*(0.43 + L/2), d, L, 0.018 if k % 2 == 0 else 0.012, 0.008, ref=(0, 1, 0)))
    m.add('RayoSol', anillo((0, 0.004, 0), (0, 1, 0), 0.25, 0.2, n=24, alto=0.004))

# ------------------------------------------------------------------ OSCURIDAD
def cuerpo_oscuridad(ctx, rnd, mallas):
    # sangre que cuelga de garras, mentón, manto y colas
    for nm in GARRAS + MANTOS[::2] + VELOS_PUNTA[::2]:
        t = ctx.punta(nm)
        chorro(mallas[nm], t, rnd.uniform(0.02, 0.06), 0.012, rnd, mat='Sangre', mat_gota='Sangre')
    for nm, p in colgantes(ctx, ['Capucha'], 4, rnd, 0.06, y_max=1.12):
        chorro(mallas[nm], p, rnd.uniform(0.04, 0.1), 0.014, rnd, mat='Sangre', mat_gota='Sangre')
    # cuernos de cabra en la capucha
    for s in (1, -1):
        cuerno(mallas['Capucha'], np.array([0.15*s, 1.47, -0.04]), np.array([s, 0, 0]), 0.46, 0.085, rnd)
    # cadenas que cuelgan de las muñecas
    for nm in ('D1', 'I1'):
        t = ctx.punta(nm)
        for k in range(2):
            fin = t + np.array([rnd.uniform(-0.08, 0.08), -rnd.uniform(0.3, 0.45), rnd.uniform(-0.05, 0.1)])
            cadena(mallas[nm], t + np.array([0.02*k, 0, 0]), fin, 0.035, 'Hierro')
        mallas[nm].add('Hierro', anillo(t + np.array([0, 0.03, 0]), np.array([0, 1, 0.3]), 0.07, 0.02, n=14, alto=0.03))

def esquirla_oscuridad(m, rnd, tam):
    e = geo._n(rnd.normal(size=3))
    m.add('Obsidiana', bipiramide((0, 0, 0), e, tam*2.0, tam*1.0, tam*0.75, lados=4))
    m.add('Grieta', bipiramide((0, 0, 0), e, tam*0.9, tam*0.5, tam*0.3, lados=4, giro=0.6))

def rayo_oscuridad(m, rnd):
    for _ in range(3):
        c = geo._n(rnd.normal(size=3))*rnd.uniform(0.04, 0.08)
        m.add('Sangre', gota(c, 0.012, 0.03))
    for _ in range(3):
        m.add('Grieta', cubo(geo._n(rnd.normal(size=3))*rnd.uniform(0.04, 0.1), 0.012, rot_azar(rnd)))

def choque_oscuridad(m, rnd):
    for k in range(18):
        a = 2*math.pi*k/18 + rnd.uniform(-0.12, 0.12)
        d = np.array([math.cos(a), math.sin(a), rnd.uniform(-0.25, 0.25)])
        for i in range(3):
            f = (i + 1)/3
            m.add('Sangre', gota(d*(0.07 + 0.27*f), 0.03*(1.1 - 0.6*f), 0.07*(1.1 - 0.5*f), abajo=-d))
        if k % 2 == 0:
            m.add('Obsidiana', bipiramide(d*0.2, d, 0.08, 0.03, 0.025, lados=4))
    m.add('Grieta', esfera((0, 0, 0), 0.07, 1))

def orbe_oscuridad(m, rnd):
    m.add('Obsidiana', esfera((0, 0, 0), 0.12, 1))
    for _ in range(16):
        d = geo._n(rnd.normal(size=3))
        e = geo._n(np.cross(d, rnd.normal(size=3)))
        m.add('Grieta', caja(d*0.12, e, 0.09, 0.016, 0.016))
    for i in range(8):
        f = i/7
        m.add('Sangre', gota(np.array([rnd.uniform(-0.05, 0.05), rnd.uniform(-0.05, 0.05), -0.14 - 0.32*f]), 0.025*(1 - 0.5*f), 0.06*(1 - 0.4*f), abajo=(0, 0, 1)))

def canal_oscuridad(m, rnd, k):
    fase = k*2.1
    for i in range(14):
        f = i/13
        c = np.array([math.sin(fase + f*6)*0.025, 0.64*f, math.cos(fase + f*6)*0.025])
        m.add('Sangre', esfera(c, rnd.uniform(0.018, 0.028), 0))
    for _ in range(4):
        m.add('Grieta', cubo(np.array([rnd.uniform(-0.04, 0.04), rnd.uniform(0.05, 0.6), rnd.uniform(-0.04, 0.04)]), 0.012, rot_azar(rnd)))

def foco_oscuridad(m, rnd):
    m.add('Grieta', anillo((0, 0, 0), (0, 0, 1), 0.09, 0.012, n=20))
    pts = [np.array([math.cos(math.pi/2 + 2*math.pi*k/5)*0.09, math.sin(math.pi/2 + 2*math.pi*k/5)*0.09, 0]) for k in range(5)]
    for k in range(5):
        a = pts[k]; b = pts[(k + 2) % 5]
        m.add('Grieta', caja((a + b)/2, b - a, np.linalg.norm(b - a), 0.01, 0.01, ref=(0, 0, 1)))

def prision_oscuridad(m, rnd):
    for k in range(9):
        a = 2*math.pi*k/9 + rnd.uniform(-0.15, 0.15); r = rnd.uniform(0.24, 0.34)
        base = np.array([math.cos(a)*r, 0, math.sin(a)*r])
        e = geo._n(np.array([-math.cos(a)*0.25, 1, -math.sin(a)*0.25]))
        alto = rnd.uniform(0.4, 0.8)
        m.add('Obsidiana', prisma(base, e, alto*0.3, 0.05, lados=4, punta=alto*0.7))
        m.add('Grieta', prisma(base + e*alto*0.2, e, alto*0.1, 0.02, lados=4, punta=alto*0.25, giro=0.8))
    prev = None
    for i in range(60):
        f = i/59; a = f*2*math.pi*2.5
        c = np.array([math.cos(a)*0.22, 0.1 + 0.6*f, math.sin(a)*0.22])
        if prev is not None and i % 2 == 0:
            cadena(m, prev, c, 0.04, 'Hierro')
        if i % 2 == 0: prev = c

def nucleo_oscuridad(m, rnd):
    for k in range(8):
        d = geo._n(rnd.normal(size=3)); d[2] = abs(d[2])
        raices(m, d*0.04, d*0.14, 0.01, rnd, mat='Grieta', curva=0.3, pasos=5)

def suelo_oscuridad(m, rnd):
    sello(m, (0, 0.004, 0), 0.68, 'Grieta', rnd, puntas=5)

# ------------------------------------------------------------------ SIN ELEMENTO
def cuerpo_neutro(ctx, rnd, mallas):
    # ectoplasma que gotea
    for nm in GARRAS[::2] + VELOS_PUNTA[::2]:
        chorro(mallas[nm], ctx.punta(nm), rnd.uniform(0.02, 0.06), 0.013, rnd, mat='Ectoplasma', mat_gota='Ectoplasma')
    # jirones de tela fantasmal que se deshacen en niebla
    for nm in VELOS_PUNTA + MANTOS:
        jiron(mallas[nm], ctx.punta(nm), geo._n(ctx.punta(nm) - ctx.mundo(nm)[:3, 3] + np.array([0, -0.4, -0.3])), rnd.uniform(0.12, 0.22), 0.05, rnd)
    # llamitas de alma en la capucha
    for nm, p, n in de_arriba(ctx, ['Capucha'], 3, rnd, 0.12, ny_min=0.6, y_min=1.42):
        llama(mallas[nm], p, rnd.uniform(0.1, 0.18), 0.04, rnd, mats=('AlmaClara', 'Alma', 'Niebla'))

def jiron(m, p, d, largo, ancho, rnd, mat='Niebla'):
    """Tira plana y ondulada que se afina: tela de fantasma que se deshace."""
    p = np.asarray(p, float); d = geo._n(d)
    _, u, v = base_de(d)
    fase = rnd.uniform(0, 6.3); n = 6
    prev = p
    for i in range(1, n + 1):
        f = i/n
        q = p + d*largo*f + u*math.sin(fase + f*4)*largo*0.15
        w = ancho*(1 - 0.75*f)
        m.add(mat, caja((prev + q)/2, q - prev, np.linalg.norm(q - prev)*1.1, w, 0.006, ref=v))
        prev = q

def mano(m, base, arriba, tam, rnd, mat='Alma'):
    """Mano de alma saliendo del suelo: palma y cuatro dedos con garra."""
    arriba = geo._n(arriba); _, u, v = base_de(arriba)
    base = np.asarray(base, float)
    m.add('Niebla', caja(base + arriba*tam*0.6, arriba, tam*1.2, tam*0.35, tam*0.3, ref=v))     # antebrazo
    palma = base + arriba*tam*1.35
    m.add(mat, caja(palma, arriba, tam*0.45, tam*0.5, tam*0.16, ref=v))
    for k in range(4):
        off = u*(k - 1.5)*tam*0.13
        d = geo._n(arriba + v*0.35*(1 if k % 2 else 0.6))
        m.add(mat, caja(palma + off + d*tam*0.36, d, tam*0.42, tam*0.08, tam*0.08, ref=v))
    m.add(mat, caja(palma + u*tam*0.3 + arriba*0.02, geo._n(arriba + u), tam*0.28, tam*0.08, tam*0.08, ref=v))

def esquirla_neutro(m, rnd, tam):
    m.add('Alma', esfera((0, 0, 0), tam*0.9, 1))

def rayo_neutro(m, rnd):
    d = geo._n(rnd.normal(size=3))
    for i in range(4):
        bocanada(m, d*(0.03 + 0.025*i), 0.015 + 0.01*i, 'Niebla', rnd)

def choque_neutro(m, rnd):
    for k in range(16):
        a = 2*math.pi*k/16
        d = np.array([math.cos(a), math.sin(a), rnd.uniform(-0.2, 0.2)])
        for i in range(3):
            bocanada(m, d*(0.1 + 0.1*i), 0.05 + 0.02*i, 'Niebla', rnd)
    m.add('AlmaClara', esfera((0, 0, 0), 0.07, 1))

def orbe_neutro(m, rnd):
    m.add('Niebla', esfera((0, 0, 0), 0.13, 1))
    for i in range(10):
        f = i/9
        bocanada(m, np.array([rnd.uniform(-0.04, 0.04)*f, rnd.uniform(-0.04, 0.04)*f, -0.12 - 0.34*f]), 0.07*(1 - 0.5*f), 'Niebla', rnd)

def canal_neutro(m, rnd, k):
    fase = k*2.1
    for i in range(16):
        f = i/15
        c = np.array([math.sin(fase + f*7)*0.03, 0.64*f, math.cos(fase + f*7)*0.03])
        bocanada(m, c, rnd.uniform(0.03, 0.05), 'Niebla', rnd)
    m.add('Alma', caja((0, 0.32, 0), (0, 1, 0), 0.64, 0.012, 0.012))

def foco_neutro(m, rnd):
    for i in range(12):
        a = i*0.7; r = 0.02 + 0.007*i
        bocanada(m, np.array([math.cos(a)*r, math.sin(a)*r, 0]), 0.02 + 0.002*i, 'Niebla', rnd)
    m.add('AlmaClara', esfera((0, 0, 0), 0.025, 1))

def prision_neutro(m, rnd):
    for k in range(7):
        a = 2*math.pi*k/7 + rnd.uniform(-0.15, 0.15); r = rnd.uniform(0.26, 0.34)
        base = np.array([math.cos(a)*r, 0.0, math.sin(a)*r])
        mano(m, base, np.array([-math.cos(a)*0.45, 1, -math.sin(a)*0.45]), rnd.uniform(0.2, 0.3), rnd)
    for _ in range(8):
        a = rnd.uniform(0, 6.3); r = rnd.uniform(0.1, 0.4)
        nube(m, np.array([math.cos(a)*r, 0.04, math.sin(a)*r]), rnd.uniform(0.08, 0.14), 'Niebla', rnd, aplastar=0.35)

def nucleo_neutro(m, rnd):
    for _ in range(8):
        d = geo._n(rnd.normal(size=3)); d[2] = abs(d[2])
        bocanada(m, d*0.1, 0.03, 'Niebla', rnd)

def suelo_neutro(m, rnd):
    disco(m, (0, 0.003, 0), 0.55, 'Niebla', rnd, irregular=0.3)
    for k in range(10):
        a = 2*math.pi*k/10 + rnd.uniform(-0.2, 0.2)
        jiron(m, np.array([math.cos(a)*0.3, 0.02, math.sin(a)*0.3]), np.array([math.cos(a + 1.2), 0.25, math.sin(a + 1.2)]), 0.22, 0.07, rnd)

def suelo_fuego(m, rnd):
    disco(m, (0, 0.002, 0), 0.6, 'Roca', rnd, color=hex2lin('#0e0907'))
    for k in range(9):
        a = 2*math.pi*k/9 + rnd.uniform(-0.2, 0.2)
        p = np.array([0, 0.011, 0]); L = 0
        for _ in range(4):
            a += rnd.uniform(-0.5, 0.5); paso = rnd.uniform(0.08, 0.14)
            q = p + np.array([math.cos(a)*paso, 0, math.sin(a)*paso])
            m.add('LavaTenue', caja((p + q)/2, q - p, paso*1.1, 0.02, 0.008, ref=(0, 1, 0)))
            p = q
    for _ in range(8):
        a = rnd.uniform(0, 6.3); r = rnd.uniform(0.1, 0.5)
        m.add('LlamaAmarilla', cubo((math.cos(a)*r, 0.02, math.sin(a)*r), 0.015, rot_azar(rnd)))

# ------------------------------------------------------------------ configuración por elemento
FUEGO = dict(
    nombre='Espectro de Magma', orbe='Orbe de magma', estado='Calcinado', luz='ff7a1a',
    cuerpo=['#000000', '#3a0c00', '#0b0806', '#130e0b', '#1c1510', '#271d17', '#ff6a12', '#ffc070'],
    brilla={1: 'LavaTenue', 6: 'Lava', 7: 'LavaBlanca'},
    pbr=(0.05, 0.9),
    mats={1: ((1.0, 0.36, 0.02), 4), 2: ((1.0, 0.10, 0.0), 3), 3: ((1.0, 0.80, 0.35), 7), 4: ((1.0, 0.70, 0.10), 4)},
    nuevos={
        'LavaTenue': dict(base=(0.5, 0.08, 0.0, 1), emis=(1.0, 0.16, 0.0), fuerza=1.8),
        'Lava': dict(base=(1.0, 0.35, 0.05, 1), emis=(1.0, 0.33, 0.02), fuerza=2.8),
        'LavaBlanca': dict(base=(1.0, 0.7, 0.3, 1), emis=(1.0, 0.62, 0.2), fuerza=3.6),
        'LlamaRoja': dict(base=(1.0, 0.1, 0.0, 1), emis=(1.0, 0.10, 0.0), fuerza=3.0),
        'LlamaNaranja': dict(base=(1.0, 0.4, 0.0, 1), emis=(1.0, 0.36, 0.02), fuerza=3.2),
        'LlamaAmarilla': dict(base=(1.0, 0.8, 0.3, 1), emis=(1.0, 0.72, 0.2), fuerza=3.6),
        'Roca': dict(base=(1, 1, 1, 1), rug=0.95, vc=True),
        'Humo': dict(base=(0.06, 0.05, 0.05, 1), rug=1.0),
    },
    cuerpo_fn=cuerpo_fuego, rayo=rayo_fuego, choque=choque_fuego, orbe_fn=orbe_fuego, canal=canal_fuego,
    foco=foco_fuego, prision=prision_fuego, nucleo=nucleo_fuego,
    goteo=dict(forma='gota', mat='Lava', n=8, puntas=GARRAS[:8] + VELOS_PUNTA[:4], r=0.014, largo=0.04, caida='gota'),
)

FUEGO['suelo'] = suelo_fuego

AGUA = dict(
    nombre='Espectro de la Marea', orbe='Orbe de la marea', estado='Ahogado', luz='2fe0d0',
    cuerpo=['#000000', '#020a14', '#041426', '#072240', '#0b3359', '#114a7a', '#2f8fc4', '#9fe6ff'],
    brilla={},
    pbr=(0.35, 0.1),
    mats={1: ((0.02, 0.78, 0.85), 4), 2: ((0.0, 0.25, 0.8), 3), 3: ((0.75, 1.0, 1.0), 7), 4: ((0.15, 1.0, 0.55), 4)},
    nuevos={
        'Agua': dict(base=(0.35, 0.8, 1.0, 0.55), alfa=True, rug=0.05, met=0.1, emis=(0.0, 0.35, 0.5), fuerza=0.6),
        'AguaBrillo': dict(base=(0.3, 0.9, 1.0, 1), emis=(0.05, 0.75, 0.95), fuerza=1.6),
        'Espuma': dict(base=(0.9, 0.97, 1.0, 1), rug=0.4, emis=(0.5, 0.8, 0.9), fuerza=0.4),
    },
    cuerpo_fn=cuerpo_agua, esquirla=esquirla_agua, rayo=rayo_agua, choque=choque_agua, orbe_fn=orbe_agua, canal=canal_agua,
    foco=foco_agua, prision=prision_agua, nucleo=nucleo_agua, suelo=suelo_agua,
    goteo=dict(forma='gota', mat='Agua', n=14, puntas=GARRAS[:8] + VELOS_PUNTA + MANTOS[::3], r=0.013, largo=0.035, caida='gota'),
)

HIELO = dict(
    nombre='Espectro de Escarcha', orbe='Orbe de escarcha', estado='Congelado', luz='a8e8ff',
    cuerpo=['#000000', '#0e1d2e', '#162a40', '#22405e', '#33597f', '#5a86ad', '#e4f7ff', '#bfeaff'],
    brilla={6: 'Escarcha', 7: 'Hielo'},
    pbr=(0.15, 0.3),
    mats={1: ((0.55, 0.86, 1.0), 5), 2: ((0.18, 0.45, 1.0), 4), 3: ((0.92, 0.98, 1.0), 7), 4: ((0.45, 1.0, 0.92), 4)},
    nuevos={
        'Hielo': dict(base=(0.75, 0.93, 1.0, 0.78), alfa=True, rug=0.08, met=0.1, emis=(0.35, 0.7, 1.0), fuerza=0.5),
        'Escarcha': dict(base=(0.92, 0.98, 1.0, 1), emis=(0.6, 0.85, 1.0), fuerza=0.9),
        'Nieve': dict(base=(0.95, 0.97, 1.0, 1), rug=0.9),
    },
    cuerpo_fn=cuerpo_hielo, esquirla=esquirla_hielo, rayo=rayo_hielo, choque=choque_hielo, orbe_fn=orbe_hielo, canal=canal_hielo,
    foco=foco_hielo, nucleo=nucleo_hielo, suelo=suelo_hielo,
    goteo=dict(forma='copo', mat='Escarcha', n=12, puntas=VELOS_PUNTA + MANTOS[::2], r=0.02, caida='nieve'),
)

NATURALEZA = dict(
    nombre='Espectro del Bosque', orbe='Orbe de espinas', estado='Enraizado', luz='8aff3a',
    cuerpo=['#000000', '#0d0904', '#1a1208', '#2b1e0e', '#3d2b14', '#2f5216', '#5f9a2a', '#c8b27a'],
    brilla={1: 'Savia'},
    pbr=(0.0, 0.9),
    mats={1: ((0.3, 1.0, 0.06), 5), 2: ((0.02, 0.42, 0.03), 4), 3: ((0.85, 1.0, 0.25), 7), 4: ((1.0, 0.78, 0.12), 4)},
    nuevos={
        'Savia': dict(base=(0.3, 0.8, 0.1, 1), emis=(0.25, 0.9, 0.1), fuerza=0.9),
        'Hoja': dict(base=(1, 1, 1, 1), vc=True, rug=0.7),
        'Corteza': dict(base=(1, 1, 1, 1), vc=True, rug=0.95),
        'Polen': dict(base=(1.0, 0.9, 0.4, 1), emis=(1.0, 0.85, 0.3), fuerza=3.0),
    },
    cuerpo_fn=cuerpo_naturaleza, esquirla=esquirla_naturaleza, rayo=rayo_naturaleza, choque=choque_naturaleza, orbe_fn=orbe_naturaleza,
    canal=canal_naturaleza, foco=foco_naturaleza, prision=prision_naturaleza, nucleo=nucleo_naturaleza, suelo=suelo_naturaleza,
    goteo=dict(forma='hoja', mat='Hoja', n=10, puntas=MANTOS + VELOS_PUNTA, r=0.03, caida='hoja'),
)

LUZ = dict(
    nombre='Espectro del Alba', orbe='Orbe solar', estado='Cegado', luz='ffd877',
    cuerpo=['#000000', '#5a4a2a', '#7d6c4a', '#b8ad94', '#d6cdb6', '#efe9dc', '#ffd36a', '#fff3c8'],
    brilla={6: 'Oro', 7: 'OroBlanco'},
    pbr=(0.3, 0.35),
    mats={1: ((1.0, 0.74, 0.22), 5), 2: ((1.0, 0.45, 0.06), 4), 3: ((1.0, 0.97, 0.86), 7), 4: ((1.0, 0.92, 0.55), 4)},
    nuevos={
        'Oro': dict(base=(1.0, 0.78, 0.3, 1), met=0.6, rug=0.3, emis=(1.0, 0.62, 0.12), fuerza=1.4),
        'OroBlanco': dict(base=(1, 0.95, 0.8, 1), emis=(1.0, 0.9, 0.6), fuerza=3.0),
        'RayoSol': dict(base=(1.0, 0.82, 0.35, 0.45), alfa=True, emis=(1.0, 0.72, 0.25), fuerza=2.0),
        'Gema': dict(base=(1, 0.97, 0.9, 0.85), alfa=True, emis=(1, 0.85, 0.5), fuerza=1.5),
        'Destello': dict(base=(1, 1, 0.9, 1), emis=(1, 0.95, 0.7), fuerza=4.0),
    },
    cuerpo_fn=cuerpo_luz, esquirla=esquirla_luz, rayo=rayo_luz, choque=choque_luz, orbe_fn=orbe_luz, canal=canal_luz,
    foco=foco_luz, prision=prision_luz, nucleo=nucleo_luz, suelo=suelo_luz,
    goteo=dict(forma='mota', mat='Destello', n=12, puntas=MANTOS + VELOS_PUNTA, r=0.012, caida='sube'),
)

OSCURIDAD = dict(
    nombre='Espectro Carmesí', orbe='Orbe de sangre', estado='Encadenado', luz='ff2828',
    cuerpo=['#000000', '#ff2828', '#060203', '#0c0708', '#141012', '#1e1719', '#5a0a10', '#cfc6b5'],
    brilla={1: 'Grieta', 6: 'BrasaRoja'},
    pbr=(0.3, 0.45),
    mats={1: ((1.0, 0.021, 0.021), 5), 2: ((0.3, 0.0, 0.004), 4), 3: ((1.0, 0.05, 0.04), 7), 4: ((1.0, 0.42, 0.38), 4)},
    nuevos={
        'Grieta': dict(base=(1.0, 0.1, 0.1, 1), emis=(1.0, 0.021, 0.021), fuerza=2.2),
        'BrasaRoja': dict(base=(0.5, 0.02, 0.03, 1), emis=(0.6, 0.0, 0.01), fuerza=1.2),
        'Sangre': dict(base=(0.45, 0.0, 0.02, 1), rug=0.1, met=0.2, emis=(0.5, 0.0, 0.0), fuerza=0.6),
        'Hierro': dict(base=(0.12, 0.11, 0.11, 1), met=0.8, rug=0.4),
        'Cuerno': dict(base=(0.02, 0.015, 0.015, 1), met=0.3, rug=0.25),
        'Obsidiana': dict(base=(0.03, 0.02, 0.03, 1), met=0.4, rug=0.15),
    },
    cuerpo_fn=cuerpo_oscuridad, esquirla=esquirla_oscuridad, rayo=rayo_oscuridad, choque=choque_oscuridad, orbe_fn=orbe_oscuridad,
    canal=canal_oscuridad, foco=foco_oscuridad, prision=prision_oscuridad, nucleo=nucleo_oscuridad, suelo=suelo_oscuridad,
    goteo=dict(forma='gota', mat='Sangre', n=10, puntas=GARRAS[:8] + VELOS_PUNTA[:4], r=0.012, largo=0.035, caida='gota'),
)

NEUTRO = dict(
    nombre='Espectro Pálido', orbe='Orbe de almas', estado='Paralizado', luz='dfe6ef',
    cuerpo=['#000000', '#22262c', '#2e333a', '#454b54', '#646b75', '#8f97a1', '#e6edf5', '#e8edf2'],
    brilla={6: 'AlmaSuave'},
    pbr=(0.1, 0.6),
    mats={1: ((0.8, 0.85, 0.9), 5), 2: ((0.28, 0.32, 0.4), 4), 3: ((1, 1, 1), 7), 4: ((0.55, 1.0, 0.65), 4)},
    nuevos={
        'AlmaSuave': dict(base=(0.9, 0.95, 1, 1), emis=(0.75, 0.85, 1.0), fuerza=0.8),
        'Alma': dict(base=(0.85, 0.95, 1.0, 1), emis=(0.7, 0.9, 1.0), fuerza=2.2),
        'AlmaClara': dict(base=(1, 1, 1, 1), emis=(0.9, 0.97, 1.0), fuerza=3.5),
        'Niebla': dict(base=(0.85, 0.9, 0.95, 0.28), alfa=True, emis=(0.5, 0.6, 0.7), fuerza=0.5),
        'Ectoplasma': dict(base=(0.6, 1.0, 0.75, 0.6), alfa=True, emis=(0.4, 1.0, 0.6), fuerza=0.9),
    },
    cuerpo_fn=cuerpo_neutro, esquirla=esquirla_neutro, rayo=rayo_neutro, choque=choque_neutro, orbe_fn=orbe_neutro,
    canal=canal_neutro, foco=foco_neutro, prision=prision_neutro, nucleo=nucleo_neutro, suelo=suelo_neutro,
    goteo=dict(forma='gota', mat='Ectoplasma', n=8, puntas=GARRAS[::2] + VELOS_PUNTA[::2], r=0.012, largo=0.035, caida='gota'),
)

ELEMENTOS2 = {'Fuego': FUEGO, 'Agua': AGUA, 'Hielo': HIELO, 'Naturaleza': NATURALEZA, 'Luz': LUZ,
              'Oscuridad': OSCURIDAD, 'Sin_elemento': NEUTRO}

# ------------------------------------------------------------------ construcción del glb
def variante(origen, destino, elem, cfg=None, semilla=11):
    cfg = cfg or ELEMENTOS2[elem]
    ctx = Ctx(origen)
    j = json.loads(json.dumps(ctx.j)); b = ctx.b
    w = Escritor()
    rnd0 = np.random.default_rng(zlib.crc32(f'{elem}|{semilla}'.encode()))
    # materiales: los 5 originales con colores del elemento + los nuevos
    mats = j['materials']
    met, rug = cfg['pbr']
    mats[0]['pbrMetallicRoughness'] = {'metallicFactor': met, 'roughnessFactor': rug}
    for mi, (col, fuerza) in cfg['mats'].items():
        mats[mi]['emissiveFactor'] = [float(x) for x in col]
        mats[mi]['pbrMetallicRoughness']['baseColorFactor'] = [float(x) for x in col] + [1]
        mats[mi].setdefault('extensions', {})['KHR_materials_emissive_strength'] = {'emissiveStrength': fuerza}
    idx_mat = {m['name']: i for i, m in enumerate(mats)}
    for nombre, d in cfg['nuevos'].items():
        m = {'name': nombre, 'pbrMetallicRoughness': {'baseColorFactor': [float(x) for x in d.get('base', (1, 1, 1, 1))],
                                                      'metallicFactor': d.get('met', 0.0), 'roughnessFactor': d.get('rug', 0.6)},
             'doubleSided': True}
        if 'emis' in d:
            m['emissiveFactor'] = [float(x) for x in d['emis']]
            m['extensions'] = {'KHR_materials_emissive_strength': {'emissiveStrength': d.get('fuerza', 1.0)}}
        if d.get('alfa'):
            m['alphaMode'] = 'BLEND'
        mats.append(m); idx_mat[nombre] = len(mats) - 1
    gato = None
    # mallas nuevas de adornos (en mundo, luego a local) y de efectos (en local)
    adornos = {nm: Malla() for nm in ctx.nombres}
    cfg['cuerpo_fn'](ctx, np.random.default_rng(zlib.crc32(f'{elem}|cuerpo'.encode())), adornos)
    efectos = {}
    for nm in ctx.nombres:
        r = np.random.default_rng(zlib.crc32(f'{elem}|{nm}'.encode()))
        if nm.startswith('Rayo'): efectos[nm] = Malla(); cfg['rayo'](efectos[nm], r)
        elif nm == 'Choque': efectos[nm] = Malla(); cfg['choque'](efectos[nm], r)
        elif nm == 'Orbe': efectos[nm] = Malla(); cfg['orbe_fn'](efectos[nm], r)
        elif nm.startswith('Canal'): efectos[nm] = Malla(); cfg['canal'](efectos[nm], r, int(nm[-1]))
        elif nm.startswith('Foco'): efectos[nm] = Malla(); cfg['foco'](efectos[nm], r)
        elif nm == 'Escarcha' and cfg.get('prision'): efectos[nm] = Malla(); cfg['prision'](efectos[nm], r)
        elif nm == 'Nucleo': efectos[nm] = Malla(); cfg['nucleo'](efectos[nm], r)
        elif nm.startswith('Esquirla') and cfg.get('esquirla'):
            i = ctx.idx(nm)
            P = np.concatenate([p[0] for p in ctx.esc.prims[ctx.j['nodes'][i]['mesh']]])
            efectos[nm] = Malla(); cfg['esquirla'](efectos[nm], r, float(np.ptp(P, 0).max())/2)
    tabla = [hex2lin(h) for h in cfg['cuerpo']]
    mesh_nodo = {n['mesh']: n['name'] for n in j['nodes'] if 'mesh' in n}
    nuevas = []
    for mi, me in enumerate(j['meshes']):
        nombre = mesh_nodo.get(mi, '')
        prims = []
        for p in me['primitives']:
            att = p['attributes']; mat = p.get('material')
            P = acc(j, b, att['POSITION']).astype(np.float64)
            # 1) efectos: se quitan los rayos (cajas de material 1 y 2); lo demás se queda
            if nombre in efectos and mat in (1, 2) and not (nombre == 'Escarcha'):
                segs, resto = separar(P)
                if segs and nombre.startswith('Canal') and len(segs) == 1:
                    segs, resto = [], None
                if segs:
                    if resto.any():
                        I = acc(j, b, p['indices']).reshape(-1, 3)
                        tri = I[resto[I].all(1)]
                        if len(tri):
                            us = np.unique(tri); mapa = -np.ones(len(P), int); mapa[us] = np.arange(len(us))
                            prims.append(primitiva(w, P[us], acc(j, b, att['NORMAL'])[us], mapa[tri], mat))
                    continue
            if nombre == 'Escarcha' and cfg.get('prision'):
                continue     # la escarcha original se cambia entera por la prisión del elemento
            if nombre.startswith('Esquirla') and cfg.get('esquirla'):
                continue     # la esquirla morada se cambia por la del elemento
            # 2) cuerpo: recolorear y separar las caras que brillan
            if 'COLOR_0' in att and nombre not in ('Blanco', 'Escarcha'):
                C = acc(j, b, att['COLOR_0'])[:, :3].astype(np.float64)
                tono = ctx.tono_de(C)
                nuevo = np.array([tabla[t] for t in tono], np.float32)
                ip = w.nuevo(P.astype(np.float32), 'VEC3', 5126, 34962, True)
                inn = w.copiar(j, b, att['NORMAL'])
                ic = w.nuevo(nuevo, 'VEC3', 5126, 34962)
                I = acc(j, b, p['indices']).reshape(-1, 3)
                t_tri = tono[I[:, 0]]
                grupos = {}
                for t, matn in cfg['brilla'].items():
                    sel = t_tri == t
                    if sel.any(): grupos.setdefault(idx_mat[matn], []).append(I[sel])
                resto = ~np.isin(t_tri, list(cfg['brilla']))
                if resto.any(): grupos.setdefault(mat, []).append(I[resto])
                for mt, lst in grupos.items():
                    II = np.concatenate(lst).reshape(-1)
                    comp = 5123 if len(P) < 65536 else 5125
                    prims.append({'attributes': {'POSITION': ip, 'NORMAL': inn, 'COLOR_0': ic}, 'mode': 4, 'material': mt,
                                  'indices': w.nuevo(II, 'SCALAR', comp, 34963)})
                continue
            q = {'attributes': {k: w.copiar(j, b, v) for k, v in att.items()}, 'mode': p.get('mode', 4)}
            if mat is not None: q['material'] = mat
            if nombre == 'Blanco': q['material'] = 'GATO'
            if 'indices' in p: q['indices'] = w.copiar(j, b, p['indices'])
            prims.append(q)
        # adornos del cuerpo (mundo -> local de la pieza)
        if nombre in adornos and adornos[nombre].m:
            Minv = np.linalg.inv(ctx.mundo(nombre))
            for matn, (P_, N_, I_, C_) in adornos[nombre].materiales().items():
                P2, N2, _ = mover((P_, N_, I_), Minv)
                prims.append(primitiva(w, P2, N2, I_, idx_mat[matn], C_))
        if nombre in efectos:
            for matn, (P_, N_, I_, C_) in efectos[nombre].materiales().items():
                prims.append(primitiva(w, P_, N_, I_, idx_mat[matn], C_))
        if not prims:
            P_, N_, I_ = caja((0, 0, 0), (1, 0, 0), 1e-4, 1e-4, 1e-4)
            prims.append(primitiva(w, P_, N_, I_, 1))
        nuevas.append({'name': me.get('name', nombre), 'primitives': prims})
    j['meshes'] = nuevas
    # adorno del suelo (sigue a la raíz)
    if cfg.get('suelo'):
        raiz = j['scenes'][0]['nodes'][0]
        sm = Malla(); cfg['suelo'](sm, np.random.default_rng(zlib.crc32(f'{elem}|suelo'.encode())))
        prs = [primitiva(w, P_, N_, I_, idx_mat[mn], C_) for mn, (P_, N_, I_, C_) in sm.materiales().items()]
        j['meshes'].append({'name': 'Suelo', 'primitives': prs})
        j['nodes'].append({'name': 'Suelo', 'mesh': len(j['meshes']) - 1})
        j['nodes'][raiz].setdefault('children', []).append(len(j['nodes']) - 1)
    # gotas que caen: puntas (hijas de cada pieza) y gotas (hijas de la raíz)
    gt = cfg.get('goteo')
    if gt:
        raiz = j['scenes'][0]['nodes'][0]
        puntas = []
        for nm in gt['puntas']:
            i = ctx.idx(nm); Minv = np.linalg.inv(ctx.M[i])
            t = ctx.punta(nm); loc = Minv[:3, :3] @ t + Minv[:3, 3]
            j['nodes'].append({'name': f'Goteo_{nm}', 'translation': [float(x) for x in loc]})
            j['nodes'][i].setdefault('children', []).append(len(j['nodes']) - 1)
            puntas.append(t)
        gm = Malla()
        if gt['forma'] == 'gota':
            gm.add(gt['mat'], gota((0, 0, 0), gt['r'], gt['largo']))
        elif gt['forma'] == 'hoja':
            gm.add(gt['mat'], hoja((0, 0, 0), (1, 0, 0.3), gt['r']*2, gt['r'], (0, 1, 0)), hex2lin('#6aa82a'))
        elif gt['forma'] == 'copo':
            copo(gm, (0, 0, 0), (0, 0, 1), gt['r'], gt['mat'])
        elif gt['forma'] == 'mota':
            gm.add(gt['mat'], cubo((0, 0, 0), gt['r']))
        prs = [primitiva(w, P_, N_, I_, idx_mat[mn], C_) for mn, (P_, N_, I_, C_) in gm.materiales().items()]
        j['meshes'].append({'name': 'Gota', 'primitives': prs}); mg = len(j['meshes']) - 1
        for k in range(gt['n']):
            t = puntas[k % len(puntas)]
            caida = rnd0.uniform(0.05, 0.6) if gt['caida'] == 'gota' else rnd0.uniform(0.05, 0.5)
            lado = np.array([rnd0.uniform(-0.06, 0.06), 0, rnd0.uniform(-0.06, 0.06)]) if gt['caida'] in ('hoja', 'nieve', 'sube') else np.zeros(3)
            pos = t + lado + np.array([0, -caida if gt['caida'] != 'sube' else caida, 0])
            j['nodes'].append({'name': f'Gota{k}', 'mesh': mg, 'translation': [float(x) for x in pos]})
            j['nodes'][raiz].setdefault('children', []).append(len(j['nodes']) - 1)
    # gato de prueba con su material original
    for me in j['meshes']:
        for p in me['primitives']:
            if p.get('material') == 'GATO':
                if gato is None:
                    mats.append(dict(ctx.j['materials'][0], name='Gato')); gato = len(mats) - 1
                p['material'] = gato
    for a in j['animations']:
        for s in a['samplers']:
            s['input'] = w.copiar(j, b, s['input']); s['output'] = w.copiar(j, b, s['output'])
    j['accessors'] = w.accs; j['bufferViews'] = w.views
    while len(w.bin) % 4: w.bin.append(0)
    j['buffers'] = [{'byteLength': len(w.bin)}]
    j.setdefault('asset', {})['generator'] = 'Feral Wars · Espectro por elemento v2 (%s)' % elem
    js = json.dumps(j, separators=(',', ':')).encode()
    while len(js) % 4: js += b' '
    with open(destino, 'wb') as f:
        f.write(struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(w.bin)))
        f.write(struct.pack('<II', len(js), 0x4E4F534A)); f.write(js)
        f.write(struct.pack('<II', len(w.bin), 0x004E4942)); f.write(w.bin)
    return sum(j['accessors'][p['indices']]['count']//3 for me in j['meshes'] for p in me['primitives'])

if __name__ == '__main__':
    import time
    origen, salida = sys.argv[1], sys.argv[2]
    os.makedirs(salida, exist_ok=True)
    for e in sys.argv[3:] or list(ELEMENTOS2):
        for base in ('Espectro', 'Demo'):
            src = os.path.join(origen, base + '.glb')
            if not os.path.exists(src): continue
            t0 = time.time()
            n = variante(src, os.path.join(salida, f'{base}_{e}.glb'), e)
            print(e, base, n, 'triángulos', round(time.time() - t0, 1), 's')
