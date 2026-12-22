"""Estela del elemento que deja la cola en el Coletazo_giratorio de los dragones (primero en el Dragón del Trueno).

El usuario: "que deje un rayo, como es de rayo; si fuera de fuego, una estela de fuego. Un efecto bien detallado, con
harto diseño, con harto amor, con harta partícula".

Todo va DENTRO del GLB, como el resto de los efectos de los dragones (piezas que brillan y que la animación enciende,
mueve y apaga con su escala), así funciona en Godot sin código extra. Las piezas cuelgan de la raíz del modelo (no de
la cola), por eso la estela se queda en el aire donde pasó la punta mientras el dragón sigue girando.

Trueno (rayo):
  - Estela: detrás de la punta de la cola, un rayo quebrado por cada tramo del recorrido, con horquillas que se
    ramifican, un núcleo blanco, ramas celestes y un halo azul transparente. Cada tramo tiene 3 formas distintas que se
    turnan muy rápido (parpadeo eléctrico) y, al apagarse, aparece cada vez menos y se encoge.
  - Rayos al suelo: cada tanto un arco baja de la estela al piso y deja un chisporroteo donde toca.
  - Chispas: decenas de chispas alargadas que saltan de la punta, vuelan, caen con gravedad, rebotan en el suelo y se
    apagan; siempre apuntan hacia donde van.
  - Golpe: cuando la cola pasa por delante, un destello en estrella, un anillo de choque que se abre en el suelo y una
    lluvia de chispas.

Uso: python3 herramientas/dragon_estela.py                 (Dragón del Trueno)
     python3 herramientas/dragon_estela.py <archivo.glb> <elemento>
Se puede correr de nuevo: borra la estela anterior (piezas EstelaFX_) y la hace otra vez.
"""
import math, os, random, sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dragon_movimiento as dm
from dragon_movimiento import matriz

CLIP = 'Coletazo_giratorio'
PREFIJO = 'EstelaFX_'
FPS_FX = 60
COLA = dm.COLA

# colores del rayo (los mismos del aliento del Trueno) y el halo
ESTILOS = {
    'trueno': {
        'tipo': 'rayo', 'nucleo': 'Llama_centro', 'rama': 'Llama_media', 'borde': 'Llama_borde',
        'halo': ([0.10, 0.75, 1.0], 0.20),
        'chispa': ([0.75, 1.0, 1.0], 6.0),
    },
    # fuego: lenguas de fuego que suben de donde pasó la cola, brasas que suben y se apagan, estallido de llamas
    'fuego': {
        'tipo': 'llama', 'nucleo': 'Llama_centro', 'rama': 'Llama_media', 'borde': 'Llama_borde',
        'halo': ([1.0, 0.42, 0.05], 0.22),
        'chispa': ([1.0, 0.55, 0.12], 6.0),
    },
    # oscuridad: la misma llamarada en morado, con humo oscuro que sube y se abre
    'oscuridad': {
        'tipo': 'llama', 'humo': ([0.16, 0.04, 0.30], 0.42), 'nucleo': 'Llama_centro', 'rama': 'Llama_media',
        'borde': 'Llama_borde', 'halo': ([0.45, 0.12, 1.0], 0.22),
        'chispa': ([0.62, 0.35, 1.0], 6.0),
    },
    # hielo: cristales de escarcha que brotan, bruma fría, copos que caen despacio y estallido de púas
    'hielo': {
        'tipo': 'hielo', 'nucleo': 'Llama_centro', 'rama': 'Llama_media', 'borde': 'Llama_borde',
        'halo': ([0.62, 0.86, 1.0], 0.20),
        'chispa': ([0.85, 0.95, 1.0], 4.0),
    },
    # tierra: llama verde con trozos de roca, polvo que se levanta y piedras que saltan y rebotan
    'tierra': {
        'tipo': 'llama', 'roca': 'Roca', 'polvo': ([0.42, 0.33, 0.20], 0.38), 'nucleo': 'Llama_centro',
        'rama': 'Llama_media', 'borde': 'Llama_borde', 'halo': ([0.35, 1.0, 0.20], 0.20),
        'chispa': ([0.72, 1.0, 0.35], 6.0),
    },
    # luz: rayos rectos dorados, destellos de cuatro puntas que flotan y un estallido de sol
    'luz': {
        'tipo': 'luz', 'nucleo': 'Llama_centro', 'rama': 'Llama_media', 'borde': 'Llama_borde',
        'halo': ([1.0, 0.85, 0.45], 0.20),
        'chispa': ([1.0, 0.92, 0.6], 6.0),
    },
}


# ----------------------------------------------------------------------------------------------- geometría
class Malla:
    def __init__(s):
        s.partes = {}   # material -> [pos, nor, col]

    def prisma(s, a, b, r, mat, col=(1, 1, 1)):
        a, b = np.asarray(a, float), np.asarray(b, float)
        d = b - a
        L = np.linalg.norm(d)
        if L < 1e-6:
            return
        d /= L
        ref = np.array([0, 1, 0]) if abs(d[1]) < 0.9 else np.array([1, 0, 0])
        u = np.cross(d, ref)
        u /= np.linalg.norm(u)
        v = np.cross(d, u)
        esq = []
        for e in (a, b):
            for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                esq.append(e + r * (su * u + sv * v))
        esq = np.array(esq)
        caras = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0), (4, 5, 6, 7)]
        P = s.partes.setdefault(mat, [[], [], []])
        for c in caras:
            q = esq[list(c)]
            n = np.cross(q[1] - q[0], q[2] - q[0])
            n /= (np.linalg.norm(n) or 1)
            for k in (0, 1, 2, 0, 2, 3):
                P[0].append(q[k])
                P[1].append(n)
                P[2].append(col)

    def polilinea(s, pts, r, mat, col=(1, 1, 1), afinar=True):
        n = len(pts) - 1
        for i in range(n):
            rr = r * (1.0 - 0.55 * i / max(1, n)) if afinar else r
            s.prisma(pts[i], pts[i + 1], rr, mat, col)


def quebrado(a, b, rnd, pasos, amp):
    """Camino en zigzag de a a b (como un rayo)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b - a
    L = np.linalg.norm(d)
    dn = d / (L or 1)
    ref = np.array([0, 1, 0]) if abs(dn[1]) < 0.9 else np.array([1, 0, 0])
    u = np.cross(dn, ref)
    u /= np.linalg.norm(u)
    v = np.cross(dn, u)
    pts = [a]
    for i in range(1, pasos):
        f = i / pasos
        env = math.sin(math.pi * f)
        off = (rnd.uniform(-1, 1) * u + rnd.uniform(-1, 1) * v) * amp * (0.5 + 0.5 * env)
        pts.append(a + d * f + off)
    pts.append(b)
    return pts


def rayo(m, a, b, rnd, est, grosor=0.0055, amp=0.035, ramas=2, halo=True):
    pts = quebrado(a, b, rnd, rnd.randint(4, 6), amp)
    m.polilinea(pts, grosor, est['nucleo'], afinar=False)
    if halo:
        m.polilinea(pts, grosor * 3.2, 'halo', afinar=False)
    for _ in range(ramas):
        i = rnd.randint(1, len(pts) - 2)
        base = pts[i]
        dirr = (pts[i + 1] - pts[i - 1])
        dirr /= (np.linalg.norm(dirr) or 1)
        out = np.array([rnd.uniform(-1, 1), rnd.uniform(-1.0, 0.6), rnd.uniform(-1, 1)])
        out /= np.linalg.norm(out)
        fin = base + (0.55 * dirr + out) * rnd.uniform(0.05, 0.11)
        sub = quebrado(base, fin, rnd, 3, amp * 0.45)
        m.polilinea(sub, grosor * 0.7, est['rama'])
        if rnd.random() < 0.5:     # horquilla de la horquilla
            j = 1
            fin2 = sub[j] + np.array([rnd.uniform(-1, 1), rnd.uniform(-1, 0.3), rnd.uniform(-1, 1)]) * 0.04
            m.polilinea(quebrado(sub[j], fin2, rnd, 2, amp * 0.3), grosor * 0.45, est['borde'])


def estrella(m, c, est, rnd, puntas=10, largo=0.22):
    c = np.asarray(c, float)
    for k in range(puntas):
        a = 2 * math.pi * k / puntas + rnd.uniform(-0.15, 0.15)
        el = rnd.uniform(-0.6, 0.9)
        d = np.array([math.cos(a) * math.cos(el), math.sin(el), math.sin(a) * math.cos(el)])
        L = largo * rnd.uniform(0.55, 1.0)
        m.polilinea(quebrado(c, c + d * L, rnd, 3, 0.02), 0.007, est['nucleo'])
        m.polilinea([c, c + d * L * 0.6], 0.02, 'halo', afinar=False)
    m.prisma(c - [0, 0.025, 0], c + [0, 0.025, 0], 0.03, est['nucleo'])


def anillo(m, c, est, rnd, r=0.25, n=28):
    c = np.asarray(c, float)
    pts = []
    for k in range(n + 1):
        a = 2 * math.pi * k / n
        rr = r * (1 + rnd.uniform(-0.06, 0.06))
        pts.append(c + np.array([math.cos(a) * rr, rnd.uniform(0, 0.012), math.sin(a) * rr]))
    m.polilinea(pts, 0.006, est['rama'], afinar=False)
    m.polilinea(pts, 0.018, 'halo', afinar=False)
    for k in range(0, n, 3):        # chisporroteo hacia afuera
        a = 2 * math.pi * k / n
        p0 = c + np.array([math.cos(a), 0, math.sin(a)]) * r
        p1 = p0 + np.array([math.cos(a), 0.4, math.sin(a)]) * rnd.uniform(0.04, 0.09)
        m.polilinea(quebrado(p0, p1, rnd, 2, 0.015), 0.004, est['borde'])


def _base(d):
    d = np.asarray(d, float)
    d = d / (np.linalg.norm(d) or 1)
    ref = np.array([0, 1, 0]) if abs(d[1]) < 0.9 else np.array([1, 0, 0])
    u = np.cross(d, ref)
    u /= np.linalg.norm(u)
    return d, u, np.cross(d, u)


def lengua(m, p, rnd, est, alto, ancho, atras=None):
    """Una lengua de fuego: sube ondulando y se afina; borde ancho, medio y núcleo más corto adentro."""
    p = np.asarray(p, float)
    atras = np.zeros(3) if atras is None else np.asarray(atras, float)
    fase = rnd.uniform(0, 6.3)
    for mat, f_alto, f_ancho in ((est['borde'], 1.0, 1.0), (est['rama'], 0.78, 0.62), (est['nucleo'], 0.5, 0.34)):
        pts = []
        n = 5
        for i in range(n + 1):
            u = i / n
            off = np.array([math.sin(fase + u * 4.0) * 0.18, 0, math.cos(fase + u * 3.0) * 0.18]) * alto * u
            pts.append(p + np.array([0, alto * f_alto * u, 0]) + atras * u * u + off)
        for i in range(n):
            r = ancho * f_ancho * (1 - 0.82 * i / n)
            m.prisma(pts[i], pts[i + 1], r, mat)


def llamas(m, a, b, rnd, est, v, mid=None):
    """Tramo de fuego: lenguas que suben a lo largo del tramo, inclinadas hacia atrás del movimiento."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    atras = (a - b) * 0.5
    n = 3 + (v % 2)
    for k in range(n):
        f = (k + rnd.uniform(0.1, 0.9)) / n
        p = a + (b - a) * f + np.array([rnd.uniform(-0.015, 0.015), rnd.uniform(-0.02, 0.0), rnd.uniform(-0.015, 0.015)])
        lengua(m, p, rnd, est, rnd.uniform(0.07, 0.15), rnd.uniform(0.012, 0.02), atras)
    m.polilinea([a, b], 0.026, 'halo', afinar=False)
    if est.get('roca') and v == 0:
        for _ in range(rnd.randint(1, 2)):
            c = a + (b - a) * rnd.random() + np.array([rnd.uniform(-0.02, 0.02), rnd.uniform(-0.03, 0.01), rnd.uniform(-0.02, 0.02)])
            d = np.array([rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)])
            m.prisma(c - d * 0.012, c + d * 0.012, rnd.uniform(0.010, 0.017), 'roca')
    if est.get('humo') and v == 1:
        for _ in range(2):
            c = a + (b - a) * rnd.random() + np.array([0, rnd.uniform(0.04, 0.12), 0])
            m.prisma(c - [0, 0.02, 0], c + [0, 0.02, 0], rnd.uniform(0.03, 0.05), 'humo')


def cristales(m, a, b, rnd, est, v, mid=None):
    """Tramo de hielo: hilo de escarcha, púas de cristal que brotan hacia afuera y bruma fría."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    m.polilinea(quebrado(a, b, rnd, 3, 0.012), 0.004, est['nucleo'], afinar=False)
    for k in range(3 + (v % 2)):
        p = a + (b - a) * rnd.random()
        d = np.array([rnd.uniform(-1, 1), rnd.uniform(-0.2, 1.0), rnd.uniform(-1, 1)])
        d /= np.linalg.norm(d)
        L = rnd.uniform(0.04, 0.10)
        m.polilinea([p, p + d * L * 0.6, p + d * L], rnd.uniform(0.006, 0.010), est['rama'])
        m.polilinea([p, p + d * L * 0.45], 0.004, est['nucleo'], afinar=False)
        if rnd.random() < 0.5:      # púa chica que sale de la grande
            q = p + d * L * 0.5
            e = d + np.array([rnd.uniform(-1, 1), rnd.uniform(-0.5, 0.5), rnd.uniform(-1, 1)])
            e /= np.linalg.norm(e)
            m.polilinea([q, q + e * L * 0.4], 0.004, est['borde'])
    m.polilinea([a, b], 0.03, 'halo', afinar=False)


def rayos_luz(m, a, b, rnd, est, v, mid=None):
    """Tramo de luz: haz recto dorado, rayitos rectos que salen y un destello de cuatro puntas."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    m.polilinea([a, b], 0.005, est['nucleo'], afinar=False)
    m.polilinea([a, b], 0.02, 'halo', afinar=False)
    d, u, w = _base(b - a)
    for k in range(2 + (v % 2)):
        p = a + (b - a) * rnd.random()
        dirr = u * rnd.uniform(-1, 1) + w * rnd.uniform(-1, 1) + np.array([0, rnd.uniform(0, 0.8), 0])
        dirr /= np.linalg.norm(dirr)
        m.polilinea([p, p + dirr * rnd.uniform(0.05, 0.11)], 0.004, est['rama'])
    c = (a + b) / 2 + np.array([0, rnd.uniform(0.0, 0.04), 0])
    destello4(m, c, rnd.uniform(0.03, 0.05), est)


def destello4(m, c, r, est):
    c = np.asarray(c, float)
    for d in (np.array([1.0, 0, 0]), np.array([0, 1.0, 0]), np.array([0, 0, 1.0])):
        m.prisma(c - d * r, c + d * r, r * 0.12, est['nucleo'])
    m.prisma(c - [0, r * 0.2, 0], c + [0, r * 0.2, 0], r * 0.35, 'halo')


TRAMO = {'rayo': None, 'llama': llamas, 'hielo': cristales, 'luz': rayos_luz}


def bajada(m, c, suelo, rnd, est):
    """Cada tanto, algo baja de la estela al suelo (o brota del suelo) según el elemento."""
    t = est['tipo']
    if t == 'rayo':
        rayo(m, np.zeros(3), suelo - c, rnd, est, grosor=0.0045, amp=0.05, ramas=3)
        for q in range(6):
            ang = rnd.uniform(0, 2 * math.pi)
            p0 = suelo - c
            p1 = p0 + np.array([math.cos(ang), rnd.uniform(0.1, 0.6), math.sin(ang)]) * rnd.uniform(0.03, 0.07)
            m.polilinea(quebrado(p0, p1, rnd, 2, 0.01), 0.003, est['borde'])
        return
    p0 = suelo - c
    if t == 'llama':        # fuego que queda ardiendo en el suelo
        for _ in range(4):
            lengua(m, p0 + np.array([rnd.uniform(-0.06, 0.06), 0, rnd.uniform(-0.06, 0.06)]), rnd, est,
                   rnd.uniform(0.08, 0.17), rnd.uniform(0.014, 0.022))
        if est.get('roca'):
            for _ in range(3):
                q = p0 + np.array([rnd.uniform(-0.07, 0.07), 0.01, rnd.uniform(-0.07, 0.07)])
                m.polilinea([q, q + np.array([rnd.uniform(-0.02, 0.02), rnd.uniform(0.05, 0.10), rnd.uniform(-0.02, 0.02)])],
                            rnd.uniform(0.014, 0.022), 'roca')
    elif t == 'hielo':      # púas de hielo que brotan del suelo
        for _ in range(6):
            q = p0 + np.array([rnd.uniform(-0.06, 0.06), 0, rnd.uniform(-0.06, 0.06)])
            d = np.array([rnd.uniform(-0.4, 0.4), 1.0, rnd.uniform(-0.4, 0.4)])
            d /= np.linalg.norm(d)
            L = rnd.uniform(0.06, 0.14)
            m.polilinea([q, q + d * L * 0.6, q + d * L], rnd.uniform(0.008, 0.013), est['rama'])
            m.polilinea([q, q + d * L * 0.5], 0.004, est['nucleo'], afinar=False)
        m.prisma(p0, p0 + [0, 0.01, 0], 0.08, 'halo')
    else:                   # luz: columna de luz que baja
        m.polilinea([np.zeros(3), p0], 0.006, est['nucleo'], afinar=False)
        m.polilinea([np.zeros(3), p0], 0.03, 'halo', afinar=False)
        destello4(m, p0 + [0, 0.02, 0], 0.07, est)


def estallido(m, c, est, rnd):
    """El golpe: estrella del elemento."""
    t = est['tipo']
    if t == 'rayo':
        estrella(m, c, est, rnd)
        return
    c = np.asarray(c, float)
    if t == 'llama':
        for k in range(12):
            a = 2 * math.pi * k / 12 + rnd.uniform(-0.2, 0.2)
            el = rnd.uniform(-0.3, 0.9)
            d = np.array([math.cos(a) * math.cos(el), math.sin(el), math.sin(a) * math.cos(el)])
            L = 0.2 * rnd.uniform(0.6, 1.0)
            pts = [c, c + d * L * 0.5 + [0, 0.03, 0], c + d * L + [0, 0.06, 0]]
            for mat, r in ((est['borde'], 0.026), (est['rama'], 0.017), (est['nucleo'], 0.009)):
                m.polilinea(pts, r, mat)
        if est.get('roca'):
            for _ in range(8):
                d = np.array([rnd.uniform(-1, 1), rnd.uniform(-0.2, 1), rnd.uniform(-1, 1)])
                d /= np.linalg.norm(d)
                q = c + d * rnd.uniform(0.06, 0.16)
                m.prisma(q - d * 0.015, q + d * 0.015, rnd.uniform(0.012, 0.02), 'roca')
    elif t == 'hielo':
        for k in range(14):
            a = 2 * math.pi * k / 14 + rnd.uniform(-0.2, 0.2)
            el = rnd.uniform(-0.5, 0.9)
            d = np.array([math.cos(a) * math.cos(el), math.sin(el), math.sin(a) * math.cos(el)])
            L = 0.2 * rnd.uniform(0.55, 1.0)
            m.polilinea([c, c + d * L * 0.65, c + d * L], 0.011, est['rama'])
            m.polilinea([c, c + d * L * 0.5], 0.005, est['nucleo'], afinar=False)
    else:
        for k in range(12):
            a = 2 * math.pi * k / 12
            el = rnd.uniform(-0.6, 0.9)
            d = np.array([math.cos(a) * math.cos(el), math.sin(el), math.sin(a) * math.cos(el)])
            m.polilinea([c, c + d * 0.22 * rnd.uniform(0.6, 1.0)], 0.007, est['nucleo'])
        destello4(m, c, 0.12, est)
    m.prisma(c - [0, 0.03, 0], c + [0, 0.03, 0], 0.04, 'halo')
    m.prisma(c - [0, 0.02, 0], c + [0, 0.02, 0], 0.025, est['nucleo'])


def aro(m, c, est, rnd, r=0.25, n=28):
    """El anillo de choque en el suelo, con lo que sale del elemento."""
    t = est['tipo']
    if t == 'rayo':
        anillo(m, c, est, rnd, r, n)
        return
    c = np.asarray(c, float)
    pts = [c + np.array([math.cos(2 * math.pi * k / n) * r, 0.005, math.sin(2 * math.pi * k / n) * r]) for k in range(n + 1)]
    m.polilinea(pts, 0.006, est['rama'], afinar=False)
    m.polilinea(pts, 0.018, 'halo', afinar=False)
    for k in range(0, n, 2):
        a = 2 * math.pi * k / n
        p0 = c + np.array([math.cos(a), 0, math.sin(a)]) * r
        if t == 'llama':
            lengua(m, p0, rnd, est, rnd.uniform(0.04, 0.08), 0.010)
            if est.get('roca') and k % 4 == 0:
                m.polilinea([p0, p0 + [0, rnd.uniform(0.03, 0.06), 0]], 0.012, 'roca')
        elif t == 'hielo':
            d = np.array([math.cos(a) * 0.4, 1.0, math.sin(a) * 0.4])
            d /= np.linalg.norm(d)
            m.polilinea([p0, p0 + d * rnd.uniform(0.04, 0.08)], 0.008, est['rama'])
        else:
            m.polilinea([p0, p0 + [0, rnd.uniform(0.04, 0.09), 0]], 0.004, est['nucleo'])


# ----------------------------------------------------------------------------------------------- partículas
# cómo vuela cada partícula: gravedad, roce, rebote, cuánto se estira con la velocidad y velocidad de salida
PARTICULAS = {
    'rayo': {'g': -7.5, 'roce': 0.995, 'rebote': 0.38, 'estira': 1.8, 'vel': (0.6, 1.8), 'vida': (0.35, 0.75)},
    'llama': {'g': 1.6, 'roce': 0.985, 'rebote': 0.0, 'estira': 0.8, 'vel': (0.3, 0.9), 'vida': (0.45, 0.95)},
    'hielo': {'g': -1.2, 'roce': 0.975, 'rebote': 0.0, 'estira': 0.0, 'vel': (0.3, 0.9), 'vida': (0.6, 1.1)},
    'luz': {'g': 0.5, 'roce': 0.975, 'rebote': 0.0, 'estira': 0.0, 'vel': (0.3, 0.9), 'vida': (0.5, 1.0)},
    'roca': {'g': -9.0, 'roce': 0.995, 'rebote': 0.32, 'estira': 0.0, 'vel': (0.8, 2.0), 'vida': (0.5, 0.9)},
    'nube': {'g': 0.35, 'roce': 0.96, 'rebote': 0.0, 'estira': 0.0, 'vel': (0.1, 0.35), 'vida': (0.6, 1.0)},
}


def malla_particula(clase, est):
    m = Malla()
    if clase in ('rayo', 'llama'):
        m.prisma([0, 0, -0.022 if clase == 'rayo' else -0.010], [0, 0, 0.022 if clase == 'rayo' else 0.010],
                 0.0045 if clase == 'rayo' else 0.006, 'chispa')
        m.prisma([0, 0, -0.012], [0, 0, 0.012], 0.010, 'halo')
    elif clase == 'hielo':     # copo de seis puntas
        for k in range(3):
            a = math.pi * k / 3
            d = np.array([math.cos(a), math.sin(a), 0]) * 0.016
            m.prisma(-d, d, 0.0025, 'chispa')
        m.prisma([0, 0, -0.002], [0, 0, 0.002], 0.008, 'halo')
    elif clase == 'luz':       # destellito de cuatro puntas
        for d in ([0.02, 0, 0], [0, 0.02, 0]):
            m.prisma(-np.array(d), np.array(d), 0.003, 'chispa')
        m.prisma([0, 0, -0.003], [0, 0, 0.003], 0.009, 'halo')
    elif clase == 'roca':
        m.prisma([0, 0, -0.011], [0, 0, 0.011], 0.011, 'roca')
    else:                      # nube de humo o polvo
        m.prisma([0, -0.03, 0], [0, 0.03, 0], 0.045, 'nube')
    return m


# ----------------------------------------------------------------------------------------------- glb
def borrar_nodos(j, prefijo):
    quitar = {i for i, n in enumerate(j['nodes']) if n.get('name', '').startswith(prefijo)}
    if not quitar:
        return
    mapa, nuevos = {}, []
    for i, n in enumerate(j['nodes']):
        if i in quitar:
            continue
        mapa[i] = len(nuevos)
        nuevos.append(n)
    for n in nuevos:
        if 'children' in n:
            n['children'] = [mapa[c] for c in n['children'] if c in mapa]
            if not n['children']:
                del n['children']
    for sc in j['scenes']:
        sc['nodes'] = [mapa[c] for c in sc['nodes'] if c in mapa]
    j['nodes'] = nuevos
    for a in j['animations']:
        canales = []
        for ch in a['channels']:
            nd = ch['target'].get('node')
            if nd in quitar:
                continue
            ch['target']['node'] = mapa[nd]
            canales.append(ch)
        a['channels'] = canales
        usados = sorted({ch['sampler'] for ch in a['channels']})
        nm = {o: i for i, o in enumerate(usados)}
        a['samplers'] = [a['samplers'][i] for i in usados]
        for ch in a['channels']:
            ch['sampler'] = nm[ch['sampler']]
    # mallas que nadie usa
    usadas = sorted({n['mesh'] for n in j['nodes'] if 'mesh' in n})
    mm = {o: i for i, o in enumerate(usadas)}
    j['meshes'] = [j['meshes'][i] for i in usadas]
    for n in j['nodes']:
        if 'mesh' in n:
            n['mesh'] = mm[n['mesh']]


def material(j, nombre):
    for i, m in enumerate(j['materials']):
        if m.get('name') == nombre:
            return i
    return None


def agregar_malla(j, b, malla, mats, nombre):
    prims = []
    for mat, (P, N, C) in malla.partes.items():
        P = np.array(P, np.float32)
        N = np.array(N, np.float32)
        C = np.array(C, np.float32)
        ap = dm.agregar_accessor(j, b, P, 'VEC3')
        j['accessors'][ap]['min'] = P.min(0).tolist()
        j['accessors'][ap]['max'] = P.max(0).tolist()
        an = dm.agregar_accessor(j, b, N, 'VEC3')
        ac = dm.agregar_accessor(j, b, C, 'VEC3')
        prims.append({'attributes': {'POSITION': ap, 'NORMAL': an, 'COLOR_0': ac}, 'material': mats[mat]})
    j['meshes'].append({'name': nombre, 'primitives': prims})
    return len(j['meshes']) - 1


def agregar_pista(j, b, anim, nodo, path, tiempos, valores, interp='LINEAR'):
    at = dm.agregar_accessor(j, b, np.asarray(tiempos).reshape(-1, 1), 'SCALAR')
    av = dm.agregar_accessor(j, b, np.asarray(valores), {3: 'VEC3', 4: 'VEC4'}[np.asarray(valores).shape[1]])
    anim['samplers'].append({'input': at, 'output': av, 'interpolation': interp})
    anim['channels'].append({'sampler': len(anim['samplers']) - 1, 'target': {'node': nodo, 'path': path}})


# ----------------------------------------------------------------------------------------------- recorrido de la cola
def recorrido(esq, j, b):
    """Posición (raíz del modelo) de la punta y del medio de la cola en cada instante del clip."""
    T = esq.largo(CLIP)
    dt = 1.0 / 240
    ts = np.arange(0, T + 1e-9, dt)
    # centro de la punta: los vértices del rayo de la cola
    nod = j['nodes'][esq.idx['P_Rayo_caudal']]
    P = dm.acc(j, b, j['meshes'][nod['mesh']]['primitives'][0]['attributes']['POSITION'])
    P = P * np.array(nod.get('scale', [1, 1, 1]), float) + np.array(nod.get('translation', [0, 0, 0]), float)
    punta_local = np.r_[P.mean(0) + np.array([0, (P[:, 1].max() - P[:, 1].mean()) * 0.6, 0]), 1]
    tips, mids = [], []
    for t in ts:
        M = matriz(esq.valor(CLIP, 'Torax', 'translation', t), esq.valor(CLIP, 'Torax', 'rotation', t))
        for i, c in enumerate(COLA):
            M = M @ matriz(esq.T[c], esq.valor(CLIP, c, 'rotation', t))
            if i == 5:
                mids.append(M[:3, 3].copy())
        M = M @ matriz(esq.T['Rayo_caudal'], esq.valor(CLIP, 'Rayo_caudal', 'rotation', t))
        tips.append((M @ punta_local)[:3])
    return ts, np.array(tips), np.array(mids)


def alinear_z(d):
    d = d / (np.linalg.norm(d) or 1)
    z = np.array([0, 0, 1.0])
    c = np.cross(z, d)
    w = 1 + float(np.dot(z, d))
    if w < 1e-6:
        return np.array([1.0, 0, 0, 0])
    q = np.array([c[0], c[1], c[2], w])
    return q / np.linalg.norm(q)


# ----------------------------------------------------------------------------------------------- todo
def hacer(ruta, elemento='trueno', semilla=7):
    est = ESTILOS[elemento]
    j, b = dm.leer(ruta)
    borrar_nodos(j, PREFIJO)
    # el buffer se compacta al final, así que las mallas viejas se van solas
    esq = dm.Esqueleto(j, b)
    anim = next(a for a in j['animations'] if a['name'] == CLIP)
    extras = j.get('asset', {}).get('extras', {}).get('golpe_' + CLIP, {})
    golpe = float(extras.get('golpe') or 1.21)
    T = esq.largo(CLIP)
    ts, tips, mids = recorrido(esq, j, b)
    vel = np.linalg.norm(np.gradient(tips, ts, axis=0), axis=1)

    # materiales: los del aliento del Trueno + un halo transparente sin luz
    col, alfa = est['halo']
    j['materials'] = [m for m in j['materials'] if m.get('name') not in (PREFIJO + 'halo', PREFIJO + 'chispa', PREFIJO + 'nube')]
    mats = {k: material(j, v if k != 'halo' else v) for k, v in
            [(est['nucleo'], est['nucleo']), (est['rama'], est['rama']), (est['borde'], est['borde'])]}
    j['materials'].append({'name': PREFIJO + 'halo', 'doubleSided': True, 'alphaMode': 'BLEND',
                           'pbrMetallicRoughness': {'baseColorFactor': col + [alfa], 'metallicFactor': 0},
                           'emissiveFactor': col, 'extensions': {'KHR_materials_unlit': {}}})
    mats['halo'] = len(j['materials']) - 1
    cc, fz = est['chispa']
    j['materials'].append({'name': PREFIJO + 'chispa', 'doubleSided': True,
                           'pbrMetallicRoughness': {'baseColorFactor': cc + [1], 'metallicFactor': 0},
                           'emissiveFactor': cc, 'extensions': {'KHR_materials_emissive_strength': {'emissiveStrength': fz}}})
    mats['chispa'] = len(j['materials']) - 1
    nube = est.get('humo') or est.get('polvo')
    j['materials'] = [m for m in j['materials'] if m.get('name') != PREFIJO + 'nube']
    if nube:
        (nc, na) = nube
        j['materials'].append({'name': PREFIJO + 'nube', 'doubleSided': True, 'alphaMode': 'BLEND',
                               'pbrMetallicRoughness': {'baseColorFactor': nc + [na], 'metallicFactor': 0},
                               'extensions': {'KHR_materials_unlit': {}}})
        mats['nube'] = mats['humo'] = len(j['materials']) - 1
    if est.get('roca'):
        mats['roca'] = material(j, est['roca'])
    for e in ('KHR_materials_unlit', 'KHR_materials_emissive_strength'):
        if e not in j.setdefault('extensionsUsed', []):
            j['extensionsUsed'].append(e)

    raiz = j['scenes'][0]['nodes'][0]
    grupo = {'name': PREFIJO + 'raiz', 'children': []}
    j['nodes'].append(grupo)
    gi = len(j['nodes']) - 1
    j['nodes'][raiz].setdefault('children', []).append(gi)
    rnd = random.Random(semilla)
    tf = np.round(np.arange(0, T + 1e-9, 1.0 / FPS_FX), 5)
    if tf[-1] < T:
        tf = np.r_[tf, T]

    def nodo_nuevo(nombre, malla_i, pos):
        j['nodes'].append({'name': PREFIJO + nombre, 'mesh': malla_i, 'translation': list(map(float, pos)),
                           'scale': [0.0, 0.0, 0.0]})
        k = len(j['nodes']) - 1
        grupo['children'].append(k)
        return k

    # ------------------------------------------------------------------ 1) estela de rayos detrás de la punta
    t0 = max(0.72, float(ts[np.argmax(vel > 1.2)]) if (vel > 1.2).any() else 0.72)
    t1 = 1.70
    paso = 1.0 / 30
    n_tramos = 0
    k_tramo = 0
    for tt in np.arange(t0, t1, paso):
        i0 = int(np.searchsorted(ts, tt))
        i1 = min(len(ts) - 1, int(np.searchsorted(ts, tt + paso * 1.15)))
        a, bb = tips[i0], tips[i1]
        if np.linalg.norm(bb - a) < 0.02:
            continue
        c = (a + bb) / 2
        vida = 0.34 + 0.08 * rnd.random()
        variantes = []
        for v in range(3):
            m = Malla()
            if est['tipo'] == 'rayo':
                rayo(m, a - c, bb - c, rnd, est, grosor=0.0060, amp=0.038, ramas=2 + (v % 2))
                # el borde de la cola: un segundo hilo más fino entre el medio de la cola y la punta
                if v == 0 and k_tramo % 2 == 0:
                    mid = mids[i0] - c
                    m.polilinea(quebrado(mid, a - c, rnd, 4, 0.03), 0.0035, est['rama'], afinar=False)
            else:
                TRAMO[est['tipo']](m, a - c, bb - c, rnd, est, v)
            variantes.append(agregar_malla(j, b, m, mats, '%stramo_%02d_%d' % (PREFIJO, k_tramo, v)))
        nodos = [nodo_nuevo('tramo_%02d_%d' % (k_tramo, v), variantes[v], c) for v in range(3)]
        # parpadeo: cada 1/30 s se muestra una de las formas; al apagarse aparece menos y se encoge
        for v, nd in enumerate(nodos):
            vals = []
            for t in tf:
                e = t - tt
                if e < 0 or e > vida:
                    vals.append([0, 0, 0])
                    continue
                turno = int(e * 30 + v * 7 + k_tramo) % 3 == v
                u = e / vida
                if u > 0.35:
                    turno = turno and rnd.random() > (u - 0.35) * 1.3
                s = 1.0 if u < 0.35 else max(0.0, 1 - (u - 0.35) / 0.65) * 0.7 + 0.3
                vals.append([s, s, s] if turno else [0, 0, 0])
            agregar_pista(j, b, anim, nd, 'scale', tf, vals, 'STEP')
        # cada tanto un rayo que baja de la estela al suelo, con chisporroteo donde toca
        if k_tramo % 5 == 2:
            m = Malla()
            suelo = np.array([c[0] + rnd.uniform(-0.12, 0.12), 0.0, c[2] + rnd.uniform(-0.12, 0.12)])
            bajada(m, c, suelo, rnd, est)
            mi = agregar_malla(j, b, m, mats, PREFIJO + 'bajada_%02d' % k_tramo)
            nd = nodo_nuevo('bajada_%02d' % k_tramo, mi, c)
            vals = []
            dura = 0.16 if est['tipo'] == 'rayo' else 0.45
            for t in tf:
                e = t - tt - 0.03
                if est['tipo'] == 'rayo':
                    on = 0 <= e <= dura and int(e * 40) % 3 != 1
                    vals.append([1, 1, 1] if on else [0, 0, 0])
                else:       # brota, se queda un momento y se apaga encogiéndose
                    if e < 0 or e > dura:
                        vals.append([0, 0, 0])
                    else:
                        u = e / dura
                        sc = min(1.0, u / 0.15) * (1.0 if u < 0.6 else max(0.0, 1 - (u - 0.6) / 0.4))
                        vals.append([sc, sc, sc])
            agregar_pista(j, b, anim, nd, 'scale', tf, vals, 'STEP')
        k_tramo += 1
        n_tramos += 1

    # ------------------------------------------------------------------ 2) chispas que saltan, caen y rebotan
    clase0 = est['tipo']
    clases = [clase0] + (['roca'] if est.get('roca') else []) + (['nube'] if (est.get('humo') or est.get('polvo')) else [])
    mallas_p = {c: agregar_malla(j, b, malla_particula(c, est), mats, PREFIJO + 'particula_' + c) for c in clases}

    def chispa(nombre, t_ini, p0, v0, vida, tam, clase=None):
        clase = clase or clase0
        F = PARTICULAS[clase]
        nd = nodo_nuevo(nombre, mallas_p[clase], p0)
        tr, ro, sc = [], [], []
        g = F['g']
        giro0 = rnd.uniform(0, 6.3)
        for t in tf:
            e = t - t_ini
            if e < 0 or e > vida:
                tr.append(list(p0))
                ro.append([0, 0, 0, 1])
                sc.append([0, 0, 0])
                continue
            # vuelo balístico con rebotes en el suelo (simulado en pasos chicos)
            p = np.array(p0, float)
            v = np.array(v0, float)
            h = 1.0 / 240
            for kk in range(int(e / h)):
                v[1] += g * h
                if clase in ('hielo', 'luz'):       # los copos y destellos se mecen al caer o flotar
                    v[0] += math.sin(giro0 + kk * h * 7.0) * 1.2 * h
                v *= F['roce']
                p += v * h
                if p[1] < 0.004 and v[1] < 0:
                    p[1] = 0.004
                    v[1] = -v[1] * F['rebote']
                    v[0] *= 0.6
                    v[2] *= 0.6
            u = e / vida
            if clase == 'nube':
                s = tam * (0.5 + 1.6 * u) * (1 - u ** 2)
            elif clase == 'luz':
                s = tam * (1 - u ** 1.6) * (0.6 + 0.4 * abs(math.sin(e * 18 + giro0)))
            else:
                s = tam * (1 - u ** 1.6)
            estirar = 1.0 + F['estira'] * min(1.0, np.linalg.norm(v) / 3.0)
            tr.append(p.tolist())
            if F['estira'] > 0:
                ro.append(alinear_z(v if np.linalg.norm(v) > 1e-3 else np.array([0, 0, 1.0])).tolist())
            else:
                ro.append(dm.qmul(dm.qy(giro0 + e * 4.0), dm.qx(giro0 * 0.7 + e * 3.0)).tolist())
            sc.append([s, s, s * estirar])
        agregar_pista(j, b, anim, nd, 'translation', tf, tr)
        agregar_pista(j, b, anim, nd, 'rotation', tf, ro)
        agregar_pista(j, b, anim, nd, 'scale', tf, sc)

    n_ch = 0
    vtips = np.gradient(tips, ts, axis=0)
    for tt in np.arange(t0, t1, 1.0 / 45):
        i = int(np.searchsorted(ts, tt))
        p = tips[i]
        vt = vtips[i]
        for _ in range(2 if rnd.random() < 0.6 else 1):
            clase = clase0
            r_ = rnd.random()
            if 'roca' in clases and r_ < 0.3:
                clase = 'roca'
            elif 'nube' in clases and r_ > 0.72:
                clase = 'nube'
            F = PARTICULAS[clase]
            dirr = np.array([rnd.uniform(-1, 1), rnd.uniform(0.2, 1.3), rnd.uniform(-1, 1)])
            v0 = vt * (0.35 if clase in ('rayo', 'roca') else 0.15) + dirr / np.linalg.norm(dirr) * rnd.uniform(*F['vel'])
            chispa('chispa_%03d' % n_ch, tt, p + np.array([rnd.uniform(-0.02, 0.02) for _ in range(3)]), v0,
                   rnd.uniform(*F['vida']), rnd.uniform(0.7, 1.25), clase)
            n_ch += 1

    # ------------------------------------------------------------------ 3) el golpe: destello, anillo y lluvia
    ig = int(np.searchsorted(ts, golpe))
    pg = tips[ig]
    m = Malla()
    estallido(m, np.zeros(3), est, rnd)
    nd = nodo_nuevo('destello', agregar_malla(j, b, m, mats, PREFIJO + 'destello'), pg)
    vals, rot = [], []
    for t in tf:
        e = t - golpe
        if e < 0 or e > 0.22:
            vals.append([0, 0, 0])
        else:
            s = 1.35 * math.sin(math.pi * min(1, e / 0.05) * 0.5) * (1 - (e / 0.22) ** 2) + 0.05
            vals.append([s, s, s])
        rot.append(dm.qy(max(0.0, e) * 6.0).tolist())
    agregar_pista(j, b, anim, nd, 'scale', tf, vals)
    agregar_pista(j, b, anim, nd, 'rotation', tf, rot)
    m = Malla()
    aro(m, np.zeros(3), est, rnd)
    nd = nodo_nuevo('anillo', agregar_malla(j, b, m, mats, PREFIJO + 'anillo'), [pg[0], 0.01, pg[2]])
    vals = []
    for t in tf:
        e = t - golpe
        if e < 0 or e > 0.42:
            vals.append([0, 0, 0])
        else:
            u = e / 0.42
            r = 0.3 + 2.6 * (1 - (1 - u) ** 2.2)
            vals.append([r, max(0.2, 1 - u), r])
    agregar_pista(j, b, anim, nd, 'scale', tf, vals)
    for q in range(34):
        clase = clase0
        if 'roca' in clases and q % 3 == 0:
            clase = 'roca'
        elif 'nube' in clases and q % 4 == 1:
            clase = 'nube'
        dirr = np.array([rnd.uniform(-1, 1), rnd.uniform(0.3, 1.6), rnd.uniform(-1, 1)])
        fuerza = (1.4, 3.2) if clase in ('rayo', 'roca') else (0.6, 1.6)
        v0 = dirr / np.linalg.norm(dirr) * rnd.uniform(*fuerza)
        chispa('lluvia_%02d' % q, golpe + rnd.uniform(0, 0.04), pg, v0, rnd.uniform(0.45, 0.9) * (1.3 if clase != 'rayo' else 1),
               rnd.uniform(0.9, 1.5), clase)
        n_ch += 1

    j.setdefault('asset', {}).setdefault('extras', {})['estela_' + CLIP] = {
        'elemento': elemento, 'tramos': n_tramos, 'chispas': n_ch, 'golpe': golpe}
    nb = dm.compactar(j, b)
    dm.escribir(ruta, j, nb)
    return n_tramos, n_ch


if __name__ == '__main__':
    if len(sys.argv) >= 3:
        ruta, el = sys.argv[1], sys.argv[2]
    else:
        ruta, el = os.path.join(dm.RAIZ, dm.DRAGONES[0]), 'trueno'
    n, c = hacer(ruta, el)
    print('estela de %s: %d tramos, %d partículas, destello y anillo en el golpe -> %s' % (el, n, c, ruta))
