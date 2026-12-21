"""Alientos de cada elemento para los dragones hechos desde el Dragón del Trueno.

El Trueno dispara su aliento con estas piezas de la cabeza (todas en metros, hacia +Z desde la boca):
  Relampago0-2  tres chorros que titilan a turnos y giran sobre su eje -> el chorro principal
  Vortice0-2    tres piezas que giran alrededor del chorro           -> brasas / chispazos / destellos / copos
  Estallido0-1  estallido en la punta                                 -> explosión del elemento
  Nucleo        la bola que crece en la boca mientras carga           -> bola del elemento
  Pulso0-1      aros que viajan por el chorro;  Onda  aro en la punta  (estos no cambian de forma)

Las animaciones (Aliento, Aliento_aereo, Descarga) se tocan poco:
  - la escala en X e Y del chorro pasa a su raíz, para que titile menos y se vea continuo;
  - en tierra, el estallido, la onda y los aros llegan hasta la punta del chorro (LARGO);
  - en vuelo (Aliento_aereo) el chorro baja INCLINA grados más y se alarga hasta TOCAR EL SUELO; el estallido y la
    onda quedan donde pega, acostados en el suelo (el estallido sale hacia arriba y la onda se abre en el suelo).

  trueno    rayo puro: rayos quebrados que se ramifican (tronco blanco, ramas celestes, ramitas azules) y chispazos
  luz       rayos de luz: un haz fino y rayos rectos de oro que se abren, con destellos; estallido de sol
  fuego     llamarada de lenguas (centro amarillo, medio naranja, borde rojo)
  oscuridad la MISMA llamarada del fuego (mismas lenguas), en morado
  tierra    llama verde con trozos de roca
  hielo     aliento helado: viento frío que se enrosca, hilos de escarcha, copos de nieve y destellos (sin bloques)

Uso suelto (el Trueno, que no cambia de colores): python3 herramientas/alientos.py trueno <entrada.glb> <salida.glb>
Los demás se hacen desde dragon_elementos.py (fuego, oscuridad, hielo, tierra) y dragon_luz.py (luz).
"""
import math, os, random, sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bloques_3d import Modelo, _lin

# tipo de aliento y colores: centro / medio / borde (sRGB, fuerza del brillo). OJO: el juego usa el renderer
# Compatibility, donde lo que se ve es el color sRGB MULTIPLICADO por la fuerza y recortado a 1 en cada canal. Para un
# color que se vea (y no blanco): el canal que manda pasa de 1 y los demás quedan bajo 1, o sea color = deseado / fuerza.
# Ej.: morado con fuerza 6 -> (40, 10, 255) (medido en la foto: el rojo se ve como 0,7-0,85 de lo calculado). Los que pasan de 1 además dan el halo (resplandor).
COLORES = {
    "trueno": {"tipo": "rayo", "centro": ((196, 255, 255), 3.2), "media": ((13, 236, 255), 3.0),
               "borde": ((23, 54, 255), 2.6)},
    "luz": {"tipo": "luz", "centro": ((255, 94, 79), 2.6), "media": ((230, 88, 40), 2.4),
            "borde": ((200, 72, 23), 2.2), "bruma": ((255, 214, 130), 0.035)},
    "fuego": {"tipo": "llama", "centro": ((255, 232, 140), 6.0), "media": ((255, 116, 20), 5.5),
              "borde": ((228, 36, 8), 4.8)},
    "oscuridad": {"tipo": "llama", "forma": "fuego", "centro": ((60, 48, 255), 4.5), "media": ((40, 10, 255), 6.0),
                  "borde": ((34, 2, 255), 5.5)},
    "tierra": {"tipo": "llama", "centro": ((214, 255, 150), 6.0), "media": ((112, 240, 40), 5.0),
               "borde": ((40, 170, 20), 4.0), "roca": True},
    "hielo": {"tipo": "nieve", "centro": ((240, 250, 255), 2.4), "media": ((108, 121, 255), 2.0),
              "borde": ((78, 113, 255), 1.8), "bruma": ((214, 240, 255), 0.07)},
}
BLANCO = (255, 255, 255)   # color por vértice de la bruma: el color lo pone el material
SEMILLAS = {"trueno": 5, "luz": 7, "fuego": 11, "oscuridad": 23, "tierra": 37, "hielo": 53}
PIEZAS = ("Relampago0", "Relampago1", "Relampago2", "Vortice0", "Vortice1", "Vortice2", "Estallido0", "Estallido1",
          "Nucleo")

LARGO = 1.45            # metros, el chorro en tierra
RADIO = 0.42            # radio del chorro en la punta
BOCA = np.array([0.0, -0.02695, 0.2835])   # donde nace el aliento, en el espacio de la cabeza
# en vuelo (Aliento_aereo), medido en Godot sobre el Trueno: la boca a 0,77 m del suelo y el chorro 24,2° hacia abajo
ALTO_BOCA = 0.77
ANGULO_AEREO = 24.2
INCLINA = 16.0          # grados de más hacia abajo
HUNDE = 1.12            # el chorro entra un poco en el suelo (no queda corto aunque la cabeza suba al final)


# ---------------------------------------------------------------------------- ayudas
def _u(v):
    v = np.asarray(v, float)
    n = np.linalg.norm(v)
    return v / n if n > 1e-9 else v


def _perp(d, rnd):
    v = np.array([rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)])
    v -= d * np.dot(v, d)
    n = np.linalg.norm(v)
    if n > 1e-6:
        return v / n
    return _u(np.cross(d, [0, 1.0, 0]) if abs(d[1]) < 0.9 else np.cross(d, [1.0, 0, 0]))


def _radio(z):
    return 0.035 + (RADIO - 0.035) * (max(0.0, z) / LARGO) ** 0.85


def _col(el, capa):
    return COLORES[el][{"Llama_centro": "centro", "Llama_media": "media", "Llama_borde": "borde"}[capa]][0]


def _en_cono(rnd, z, f):
    a = rnd.uniform(0, math.tau)
    r = _radio(z) * f
    return np.array([math.cos(a) * r, math.sin(a) * r, z]), a


def _tramo(m, a, b, w, col, mat, rnd, punta=1.0):
    """Trozo recto de rayo: una caja de a a b, alargada un poco en cada punta para que las uniones no dejen huecos."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = _u(b - a)
    m.viga(a - d * w * 0.45, b + d * w * 0.45, w, w, col, punta=punta, arriba=_perp(d, rnd), mat=mat)


def _chispa(m, rnd, c, s, col, mat):
    m.bloque(tuple(np.asarray(c, float)), (s, s, s), col, rot=(45, rnd.uniform(0, 90), 35), mat=mat, bisel=0)


def _destello(m, rnd, c, r, col, mat):
    """Destello de seis puntas finas (se ve como ✦ desde cualquier lado)."""
    c = np.asarray(c, float)
    for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
        d = np.array(d, float)
        largo = r if d[2] == 0 else r * 0.7
        m.viga(c, c + d * largo, r * 0.28, r * 0.28, col, punta=0.0, arriba=_perp(d, rnd), mat=mat)


def _caras_suaves(m, mat, col, filas, centro_normal):
    """Une anillos de puntos (filas) en triángulos con normales suaves (desde centro_normal(p) hacia el punto)."""
    dest = m.piezas[m.actual]["mats"].setdefault(mat, [[], [], []])
    for f0, f1 in zip(filas, filas[1:]):
        n = len(f0)
        for j in range(n):
            a, b, c, d = f0[j], f0[(j + 1) % n], f1[(j + 1) % n], f1[j]
            for tri in ((a, b, c), (a, c, d)):
                for p in tri:
                    dest[0].append(p)
                    dest[1].append(_u(p - centro_normal(p)))
                    dest[2].append(col)


def _bruma(m, rnd, mat, col, f, z_fin=None, capas=3):
    """Cono suave y transparente (bruma helada o haz de luz) en capas: cada capa más angosta, así se ve más densa al
    medio y casi nada en el borde."""
    for k in range(capas):
        _cono_bruma(m, rnd, mat, col, f * (1 - 0.28 * k), (LARGO * 0.98 if z_fin is None else z_fin) * (1 - 0.06 * k))


def _cono_bruma(m, rnd, mat, col, f, z_fin, lados=14, anillos=10):
    fase = [rnd.uniform(0, math.tau) for _ in range(2)]
    filas = []
    for k in range(anillos + 1):
        z = 0.02 + (z_fin - 0.02) * k / anillos
        fila = []
        for j in range(lados):
            a = math.tau * j / lados
            r = _radio(z) * f * (1 + 0.1 * math.sin(3 * a + fase[0] + z * 4) + 0.06 * math.sin(5 * a + fase[1] - z * 6))
            fila.append(np.array([math.cos(a) * r, math.sin(a) * r, z]))
        filas.append(fila)
    z_ult, r_ult = filas[-1][0][2], _radio(z_fin) * f
    lado = [p.copy() for p in filas[-1]]
    _caras_suaves(m, mat, col, filas, lambda p: np.array([0, 0, p[2]]))
    tapa = [lado]
    for t, k in ((0.45, 0.85), (0.8, 0.5), (1.0, 0.0)):
        tapa.append([np.array([p[0] * k, p[1] * k, z_ult + r_ult * t * 0.7]) for p in lado])
    _caras_suaves(m, mat, col, tapa, lambda p: np.array([0, 0, z_ult]))


def _bola(m, c, r, mat, col, capas=3):
    for k in range(capas):
        _bola1(m, c, r * (1 - 0.28 * k), mat, col)


def _bola1(m, c, r, mat, col, lados=10, pisos=6):
    """Bola suave (bruma o resplandor)."""
    c = np.asarray(c, float)
    filas = []
    for k in range(pisos + 1):
        th = math.pi * k / pisos
        filas.append([c + r * np.array([math.sin(th) * math.cos(math.tau * j / lados),
                                        math.sin(th) * math.sin(math.tau * j / lados), math.cos(th)])
                      for j in range(lados)])
    _caras_suaves(m, mat, col, filas, lambda p: c)


# ---------------------------------------------------------------------------- llamas (fuego, oscuridad, tierra)
def _lengua(m, rnd, p0, d, L, w, col, mat):
    """Lengua de fuego: dos tramos que se curvan un poco y terminan en punta."""
    d = _u(d)
    lado = _perp(d, rnd)
    p1 = p0 + d * L * 0.5 + lado * L * rnd.uniform(-0.12, 0.12)
    p2 = p0 + d * L + lado * L * rnd.uniform(-0.2, 0.2) + np.array([0, 1.0, 0]) * L * 0.08
    m.cuerno([p0, p1, p2], w, w * 0.75, col, arriba=_perp(d, rnd), mat=mat)


def llamarada(m, rnd, el, n=110):
    capas = (("Llama_centro", 0.0, 0.32), ("Llama_media", 0.3, 0.68), ("Llama_borde", 0.62, 1.0))
    for k in range(4):                                         # chorro continuo desde la boca
        a = math.tau * k / 4 + rnd.uniform(-0.3, 0.3)
        q = np.array([math.cos(a), math.sin(a), 0.0]) * 0.012
        m.cuerno([q, np.array([q[0] * 2, q[1] * 2, LARGO * 0.45]), np.array([q[0] * 3, q[1] * 3 + 0.03, LARGO * 0.8])],
                 0.075, 0.06, _col(el, "Llama_centro"), mat="Llama_centro")
    for i in range(n):
        nombre, f0, f1 = capas[0 if i < n * 0.3 else (1 if i < n * 0.68 else 2)]
        z = LARGO * rnd.uniform(0.02, 0.82) ** (1.3 if nombre == "Llama_centro" else 0.9)
        a = rnd.uniform(0, math.tau)
        f = rnd.uniform(f0, f1)
        r = _radio(z) * f
        p0 = np.array([math.cos(a) * r, math.sin(a) * r, z])
        abre = 0.25 + 0.6 * f                                  # las de afuera se abren más
        d = np.array([math.cos(a) * abre * 0.5, math.sin(a) * abre * 0.5 + 0.08, 1.0])
        L = rnd.uniform(0.16, 0.34) * (1.3 if nombre == "Llama_centro" else 1.0) * (0.7 + z / LARGO)
        w = rnd.uniform(0.05, 0.09) * (0.6 + 1.1 * z / LARGO)
        _lengua(m, rnd, p0, d, L, w, _col(el, nombre), nombre)
    if COLORES[el].get("roca"):                                # trozos de roca que vuelan en la llama
        for i in range(12):
            p, a = _en_cono(rnd, LARGO * rnd.uniform(0.2, 0.95), rnd.uniform(0.2, 0.9))
            s = rnd.uniform(0.025, 0.05)
            d = _perp(np.array([0, 0, 1.0]), rnd)
            col = ((96, 72, 44), (128, 112, 88), (150, 140, 118))[i % 3]
            m.viga(p - d * s, p + d * s, s * 1.5, s * 1.3, col, punta=0.75, arriba=_perp(d, rnd), mat="Roca")


def brasas(m, rnd, el):
    for i in range(46):
        p, a = _en_cono(rnd, LARGO * rnd.uniform(0.05, 1.0), rnd.uniform(0.6, 1.25))
        p[1] += 0.03
        s = rnd.uniform(0.01, 0.022)
        d = _u(np.array([math.cos(a) * 0.3, math.sin(a) * 0.3 + 0.25, 1.0]))
        capa = "Llama_media" if i % 3 else "Llama_borde"
        m.viga(p, p + d * s * rnd.uniform(2.5, 5.0), s, s, _col(el, capa), punta=0.0, arriba=_perp(d, rnd), mat=capa)


def estallido_llama(m, rnd, el, n=44):
    """Lenguas en todas direcciones, más hacia adelante (en vuelo, adelante es arriba: sale del suelo)."""
    for i in range(n):
        d = _u(np.array([rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1) + 0.7]))
        capa = ("Llama_centro", "Llama_media", "Llama_borde")[i % 3]
        L = rnd.uniform(0.1, 0.26) * (0.7 if capa == "Llama_centro" else 1.0)
        _lengua(m, rnd, d * rnd.uniform(0.0, 0.04), d, L, rnd.uniform(0.04, 0.07), _col(el, capa), capa)


def nucleo_llama(m, rnd, el):
    _chispa(m, rnd, (0, 0, 0), 0.05, _col(el, "Llama_centro"), "Llama_centro")
    for i in range(18):
        d = _u(np.array([rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1)]))
        capa = "Llama_media" if i % 2 else "Llama_borde"
        _lengua(m, rnd, d * 0.01, d, rnd.uniform(0.04, 0.07), 0.025, _col(el, capa), capa)


# ---------------------------------------------------------------------------- rayo (trueno)
ASPEREZA = (0.035, 0.1, 0.24, 0.32, 0.32)


def _quebrar(rnd, a, b, niveles):
    """Camino de un rayo de a a b: cada tramo se parte al medio y el medio se corre de lado (cada vez menos)."""
    pts = [np.asarray(a, float), np.asarray(b, float)]
    for k in range(niveles):
        nuevos = [pts[0]]
        for p, q in zip(pts, pts[1:]):
            L = np.linalg.norm(q - p)
            desvio = max(-2.0, min(2.0, rnd.gauss(0, 1))) * L * ASPEREZA[min(k, len(ASPEREZA) - 1)]
            nuevos += [(p + q) / 2 + _perp(_u(q - p), rnd) * desvio, q]
        pts = nuevos
    return pts


def _rayo(m, rnd, a, b, niveles, w0, w1, col, mat):
    pts = _quebrar(rnd, a, b, niveles)
    n = len(pts) - 1
    for i, (p, q) in enumerate(zip(pts, pts[1:])):
        _tramo(m, p, q, w0 + (w1 - w0) * (i + 0.5) / n, col, mat, rnd)
    return pts


def _ramas(m, rnd, el, tronco, cuantas, largo, w):
    """Ramas que salen del tronco hacia adelante, cada una con ramitas."""
    n = len(tronco) - 1
    for k in sorted(rnd.sample(range(2, n - 1), min(cuantas, n - 3))):
        p = tronco[k]
        dl = _u(tronco[k + 1] - tronco[k - 1])
        ang = math.radians(rnd.uniform(24, 50))
        d = _u(dl * math.cos(ang) + _perp(dl, rnd) * math.sin(ang))
        L = largo * rnd.uniform(0.45, 1.0) * (1.0 - 0.35 * k / n)
        rama = _rayo(m, rnd, p, p + d * L, 3, w, w * 0.55, _col(el, "Llama_media"), "Llama_media")
        for j in rnd.sample(range(1, len(rama) - 1), 2):
            q = rama[j]
            d2 = _u(rama[j + 1] - rama[j - 1])
            d2 = _u(d2 + _perp(d2, rnd) * rnd.uniform(0.6, 1.1))
            _rayo(m, rnd, q, q + d2 * L * rnd.uniform(0.25, 0.5), 2, w * 0.55, w * 0.35, _col(el, "Llama_borde"),
                  "Llama_borde")


def rayo_puro(m, rnd, el):
    """Un tronco grueso y quebrado de la boca a la punta, con horquillas y ramitas, y un segundo rayo más fino."""
    fin = np.array([rnd.uniform(-0.2, 0.2), rnd.uniform(-0.14, 0.18), LARGO * rnd.uniform(0.95, 1.02)])
    tronco = _rayo(m, rnd, np.zeros(3), fin, 4, 0.026, 0.016, _col(el, "Llama_centro"), "Llama_centro")
    _ramas(m, rnd, el, tronco, 6, 0.42, 0.016)
    fin2 = np.array([rnd.uniform(-0.32, 0.32), rnd.uniform(-0.24, 0.28), LARGO * rnd.uniform(0.7, 0.9)])
    segundo = _rayo(m, rnd, np.array([0, 0, 0.04]), fin2, 4, 0.016, 0.01, _col(el, "Llama_media"), "Llama_media")
    _ramas(m, rnd, el, segundo, 2, 0.25, 0.011)


def chispazos(m, rnd, el):
    """Arcos cortos que saltan del chorro hacia afuera, y chispas."""
    for i in range(9):
        p, a = _en_cono(rnd, LARGO * rnd.uniform(0.08, 0.95), rnd.uniform(0.25, 0.7))
        sale = _u(np.array([math.cos(a), math.sin(a), rnd.uniform(0.3, 0.9)]))
        capa = "Llama_media" if i % 2 else "Llama_borde"
        _rayo(m, rnd, p, p + sale * rnd.uniform(0.12, 0.28), 3, 0.013, 0.007, _col(el, capa), capa)
    for i in range(12):
        p, a = _en_cono(rnd, LARGO * rnd.uniform(0.05, 1.0), rnd.uniform(0.4, 1.2))
        _chispa(m, rnd, p, rnd.uniform(0.01, 0.018), _col(el, "Llama_centro"), "Llama_centro")


def estallido_rayo(m, rnd, el):
    _chispa(m, rnd, (0, 0, 0), 0.045, _col(el, "Llama_centro"), "Llama_centro")
    for i in range(12):
        # la mitad se abre de lado (en vuelo: corre por el suelo) y la otra mitad sale hacia adelante (arriba)
        z = rnd.uniform(0.02, 0.22) if i % 2 else abs(rnd.gauss(0, 1)) * 0.7 + 0.3
        d = _u(np.array([rnd.gauss(0, 1), rnd.gauss(0, 1), 0.0]))
        d = _u(d + np.array([0, 0, z]))
        capa = ("Llama_centro", "Llama_media", "Llama_media", "Llama_borde")[i % 4]
        w = 0.016 if capa == "Llama_centro" else 0.012
        _rayo(m, rnd, d * 0.03, d * rnd.uniform(0.22, 0.46), 3, w, w * 0.5, _col(el, capa), capa)
    for i in range(10):
        d = _u(np.array([rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1)]))
        _chispa(m, rnd, d * rnd.uniform(0.08, 0.3), rnd.uniform(0.012, 0.022), _col(el, "Llama_centro"), "Llama_centro")


def nucleo_rayo(m, rnd, el):
    _chispa(m, rnd, (0, 0, 0), 0.05, _col(el, "Llama_centro"), "Llama_centro")
    for i in range(9):
        d = _u(np.array([rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1)]))
        capa = "Llama_media" if i % 2 else "Llama_borde"
        _rayo(m, rnd, d * 0.02, d * rnd.uniform(0.06, 0.11), 2, 0.011, 0.006, _col(el, capa), capa)


# ---------------------------------------------------------------------------- rayos de luz
def _haz(m, rnd, p0, p1, w, col, mat):
    """Rayo de luz recto, fino y con las dos puntas afiladas (más ancho cerca del comienzo)."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    medio = p0 + (p1 - p0) * 0.3
    arriba = _perp(_u(p1 - p0), rnd)
    m.viga(medio, p0, w, w, col, punta=0.15, arriba=arriba, mat=mat)
    m.viga(medio, p1, w, w, col, punta=0.08, arriba=arriba, mat=mat)


def rayos_luz(m, rnd, el):
    _haz(m, rnd, (0, 0, -0.02), (0, 0.01, LARGO * 1.0), 0.024, _col(el, "Llama_media"), "Llama_media")
    _bruma(m, rnd, "Bruma", BLANCO, rnd.uniform(0.75, 1.0))
    n = 18
    for i in range(n):
        a = math.tau * (i + rnd.uniform(-0.3, 0.3)) / n
        f = rnd.uniform(0.45, 1.0)
        z0 = LARGO * (0.08 + 0.32 * rnd.uniform(0.0, 1.0) ** 1.4)
        z1 = min(LARGO * 1.04, z0 + LARGO * rnd.uniform(0.35, 0.7))
        r0, r1 = _radio(z0) * f * 0.6, _radio(z1) * f
        p0 = np.array([math.cos(a) * r0, math.sin(a) * r0, z0])
        p1 = np.array([math.cos(a) * r1, math.sin(a) * r1, z1])
        capa = ("Llama_centro", "Llama_media", "Llama_borde", "Llama_media", "Llama_borde", "Llama_media")[i % 6]
        _haz(m, rnd, p0, p1, rnd.uniform(0.01, 0.018), _col(el, capa), capa)
    for i in range(8):
        p, a = _en_cono(rnd, LARGO * rnd.uniform(0.15, 1.0), rnd.uniform(0.2, 1.05))
        capa = "Llama_centro" if i % 2 else "Llama_media"
        _destello(m, rnd, p, rnd.uniform(0.035, 0.07) * (0.6 + 0.6 * p[2] / LARGO), _col(el, capa), capa)


def destellos_luz(m, rnd, el):
    for i in range(10):
        p, a = _en_cono(rnd, LARGO * rnd.uniform(0.05, 1.0), rnd.uniform(0.5, 1.2))
        capa = "Llama_centro" if i % 2 else "Llama_media"
        _destello(m, rnd, p, rnd.uniform(0.02, 0.04), _col(el, capa), capa)
    for i in range(10):
        p, a = _en_cono(rnd, LARGO * rnd.uniform(0.05, 0.9), rnd.uniform(0.6, 1.2))
        d = _u(np.array([math.cos(a) * 0.25, math.sin(a) * 0.25, 1.0]))
        _haz(m, rnd, p, p + d * rnd.uniform(0.1, 0.25), 0.009, _col(el, "Llama_borde"), "Llama_borde")


def estallido_luz(m, rnd, el):
    """Estallido de sol: un destello grande, un resplandor y rayos rectos alrededor."""
    _bola(m, (0, 0, 0), 0.14, "Bruma", BLANCO)
    _destello(m, rnd, (0, 0, 0), 0.17, _col(el, "Llama_centro"), "Llama_centro")
    _chispa(m, rnd, (0, 0, 0), 0.06, _col(el, "Llama_centro"), "Llama_centro")
    for i in range(16):
        d = _u(np.array([rnd.gauss(0, 1), rnd.gauss(0, 1), abs(rnd.gauss(0, 1)) * 0.6 + 0.15]))
        capa = ("Llama_centro", "Llama_media", "Llama_borde")[i % 3]
        _haz(m, rnd, d * 0.03, d * rnd.uniform(0.16, 0.36), rnd.uniform(0.016, 0.026), _col(el, capa), capa)


def nucleo_luz(m, rnd, el):
    _chispa(m, rnd, (0, 0, 0), 0.05, _col(el, "Llama_centro"), "Llama_centro")
    _destello(m, rnd, (0, 0, 0), 0.07, _col(el, "Llama_centro"), "Llama_centro")
    for i in range(8):
        d = _u(np.array([rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1)]))
        _haz(m, rnd, d * 0.02, d * rnd.uniform(0.06, 0.1), 0.012, _col(el, "Llama_media"), "Llama_media")


# ---------------------------------------------------------------------------- aliento helado (nieve)
def _copo(m, rnd, p, r, col, mat):
    """Copo de nieve de seis brazos, girado en cualquier dirección; los medianos y grandes con ramitas en V."""
    n = _u(np.array([rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1)]))
    u = _perp(n, rnd)
    v = np.cross(n, u)
    p = np.asarray(p, float)
    for k in range(3):                                         # tres barras = seis brazos
        a = k * math.pi / 3
        d = u * math.cos(a) + v * math.sin(a)
        m.viga(p - d * r, p + d * r, r * 0.17, r * 0.08, col, punta=1.0, arriba=n, mat=mat)
    if r < 0.034:
        return
    nudos = (0.55,) if r < 0.052 else (0.42, 0.7)
    for k in range(6):
        a = k * math.pi / 3
        d = u * math.cos(a) + v * math.sin(a)
        for t in nudos:
            q = p + d * r * t
            for s in (-1, 1):
                b = a + s * math.pi / 3
                bd = u * math.cos(b) + v * math.sin(b)
                m.viga(q, q + bd * r * (0.42 - 0.25 * t), r * 0.1, r * 0.07, col, punta=0.3, arriba=n, mat=mat)


def _copos(m, rnd, el, cuantos, z0, z1, f0, f1):
    for i in range(cuantos):
        z = LARGO * (z0 + (z1 - z0) * rnd.uniform(0, 1) ** 0.75)
        p, a = _en_cono(rnd, z, rnd.uniform(f0, f1))
        tirada = rnd.uniform(0, 1)
        if tirada < 0.45:
            r = rnd.uniform(0.018, 0.032)
        elif tirada < 0.8:
            r = rnd.uniform(0.036, 0.05)
        else:
            r = rnd.uniform(0.056, 0.085)
        r *= 0.75 + 0.5 * z / LARGO
        capa = "Llama_centro" if i % 3 else "Llama_media"
        _copo(m, rnd, p, r, _col(el, capa), capa)


def aliento_nieve(m, rnd, el):
    # bruma helada (transparente) y unos pocos hilos de viento que se enroscan
    _bruma(m, rnd, "Bruma", BLANCO, rnd.uniform(0.75, 1.0))
    for i in range(3):
        a = rnd.uniform(0, math.tau)
        f = rnd.uniform(0.5, 1.0)
        gira = rnd.choice((-1, 1)) * rnd.uniform(0.9, 1.6)
        pts = []
        z_ini = LARGO * rnd.uniform(0.0, 0.3)
        z_fin = min(LARGO * 1.02, z_ini + LARGO * rnd.uniform(0.45, 0.8))
        for t in (0.0, 0.2, 0.4, 0.6, 0.8, 1.0):
            z = z_ini + (z_fin - z_ini) * t
            r = _radio(z) * f
            pts.append(np.array([math.cos(a + gira * t) * r, math.sin(a + gira * t) * r, z]))
        m.cuerno(pts, rnd.uniform(0.008, 0.012), 0.006, _col(el, "Llama_borde"), arriba=np.array([0, 1.0, 0]),
                 mat="Llama_borde", final=0.4)
    # copos de nieve (más grandes hacia la punta) y destellos de escarcha
    _copos(m, rnd, el, 30, 0.06, 1.0, 0.0, 1.0)
    for i in range(18):
        p, a = _en_cono(rnd, LARGO * rnd.uniform(0.05, 1.0), rnd.uniform(0.0, 1.1))
        _chispa(m, rnd, p, rnd.uniform(0.008, 0.015), _col(el, "Llama_centro"), "Llama_centro")


def copitos(m, rnd, el):
    _copos(m, rnd, el, 16, 0.05, 1.0, 0.6, 1.25)
    for i in range(10):
        p, a = _en_cono(rnd, LARGO * rnd.uniform(0.05, 1.0), rnd.uniform(0.5, 1.3))
        _chispa(m, rnd, p, rnd.uniform(0.008, 0.014), _col(el, "Llama_centro"), "Llama_centro")


def estallido_nieve(m, rnd, el):
    """Remolino de nieve que se abre: bruma, copos, hilos de viento hacia afuera y destellos."""
    for k in range(3):
        d = _u(np.array([rnd.gauss(0, 1), rnd.gauss(0, 1), abs(rnd.gauss(0, 1)) + 0.3]))
        _bola(m, d * rnd.uniform(0.04, 0.1), rnd.uniform(0.1, 0.16), "Bruma", BLANCO)
    for i in range(14):
        d = _u(np.array([rnd.gauss(0, 1), rnd.gauss(0, 1), abs(rnd.gauss(0, 1)) * 0.6 + 0.15]))
        capa = "Llama_centro" if i % 3 else "Llama_media"
        _copo(m, rnd, d * rnd.uniform(0.06, 0.24), rnd.uniform(0.022, 0.05), _col(el, capa), capa)
    for i in range(8):
        d = _u(np.array([rnd.gauss(0, 1), rnd.gauss(0, 1), abs(rnd.gauss(0, 1)) * 0.5 + 0.1]))
        lado = _perp(d, rnd)
        L = rnd.uniform(0.16, 0.3)
        pts = [d * 0.03, d * L * 0.5 + lado * L * 0.12, d * L + lado * L * 0.3]
        m.cuerno(pts, 0.016, 0.01, _col(el, "Llama_media"), arriba=_perp(d, rnd), mat="Llama_media")
    for i in range(10):
        d = _u(np.array([rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1)]))
        _chispa(m, rnd, d * rnd.uniform(0.05, 0.28), rnd.uniform(0.01, 0.018), _col(el, "Llama_centro"), "Llama_centro")


def aro_nieve(m, rnd, el, radio):
    """Remolino suelto de copos que viaja por el chorro (en vez del aro de energía)."""
    for k in range(6):
        a = math.tau * (k + rnd.uniform(-0.3, 0.3)) / 6
        r = radio * rnd.uniform(0.6, 1.2)
        p = np.array([math.cos(a) * r, math.sin(a) * r, rnd.uniform(-0.08, 0.08)])
        capa = "Llama_centro" if k % 2 else "Llama_media"
        _copo(m, rnd, p, rnd.uniform(0.02, 0.03), _col(el, capa), capa)
    for k in range(8):
        a = rnd.uniform(0, math.tau)
        r = radio * rnd.uniform(0.5, 1.25)
        _chispa(m, rnd, (math.cos(a) * r, math.sin(a) * r, rnd.uniform(-0.08, 0.08)), rnd.uniform(0.008, 0.013),
                _col(el, "Llama_centro"), "Llama_centro")


def aro_llama(m, rnd, el, radio):
    """Aro de fuego que viaja por el chorro: lenguas que salen hacia afuera y adelante."""
    for k in range(12):
        a = math.tau * (k + rnd.uniform(-0.2, 0.2)) / 12
        p = np.array([math.cos(a) * radio * 0.8, math.sin(a) * radio * 0.8, 0.0])
        d = np.array([math.cos(a), math.sin(a), rnd.uniform(0.6, 1.2)])
        capa = "Llama_media" if k % 2 else "Llama_borde"
        _lengua(m, rnd, p, d, rnd.uniform(0.07, 0.12), 0.035, _col(el, capa), capa)


def aro_luz(m, rnd, el, radio):
    """Halo de luz dorado que viaja por el chorro, con destellos."""
    n = 20
    pts = [np.array([math.cos(math.tau * k / n) * radio, math.sin(math.tau * k / n) * radio, 0.0]) for k in range(n)]
    for k in range(n):
        _tramo(m, pts[k], pts[(k + 1) % n], 0.014, _col(el, "Llama_media"), "Llama_media", rnd)
    for k in range(4):
        _destello(m, rnd, pts[k * 5], 0.03, _col(el, "Llama_centro"), "Llama_centro")


def nucleo_nieve(m, rnd, el):
    _copo(m, rnd, (0, 0, 0), 0.055, _col(el, "Llama_centro"), "Llama_centro")
    for i in range(8):
        d = _u(np.array([rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1)]))
        _chispa(m, rnd, d * rnd.uniform(0.04, 0.08), 0.012, _col(el, "Llama_media"), "Llama_media")


HACER = {   # tipo -> (chorro, lo que gira alrededor, estallido, núcleo)
    "llama": (llamarada, brasas, estallido_llama, nucleo_llama),
    "rayo": (rayo_puro, chispazos, estallido_rayo, nucleo_rayo),
    "luz": (rayos_luz, destellos_luz, estallido_luz, nucleo_luz),
    "nieve": (aliento_nieve, copitos, estallido_nieve, nucleo_nieve),
}
AROS = {"llama": aro_llama, "luz": aro_luz, "nieve": aro_nieve}   # aros (Pulso0-1); el trueno deja los suyos


# ---------------------------------------------------------------------------- materiales
def materiales(g, el):
    """Agrega los materiales del aliento y devuelve {nombre: índice}."""
    c = COLORES[el]
    idx = {}
    for nombre, clave in (("Llama_centro", "centro"), ("Llama_media", "media"), ("Llama_borde", "borde")):
        col, fuerza = c[clave]
        lin = list(_lin(col))
        g["materials"].append({"name": nombre, "doubleSided": True,
                               "pbrMetallicRoughness": {"baseColorFactor": lin + [1], "metallicFactor": 0, "roughnessFactor": 0.5},
                               "emissiveFactor": lin,
                               "extensions": {"KHR_materials_emissive_strength": {"emissiveStrength": fuerza}}})
        idx[nombre] = len(g["materials"]) - 1
    if c.get("roca"):
        g["materials"].append({"name": "Roca", "doubleSided": True,
                               "pbrMetallicRoughness": {"baseColorFactor": [1, 1, 1, 1], "metallicFactor": 0,
                                                        "roughnessFactor": 0.9}})   # el color va por vértice
        idx["Roca"] = len(g["materials"]) - 1
    if c.get("bruma"):                                        # sin luz ni sombra: un velo parejo del color
        col, alfa = c["bruma"]
        g["materials"].append({"name": "Bruma", "doubleSided": True, "alphaMode": "BLEND",
                               "pbrMetallicRoughness": {"baseColorFactor": list(_lin(col)) + [alfa], "metallicFactor": 0,
                                                        "roughnessFactor": 1},
                               "extensions": {"KHR_materials_unlit": {}}})
        idx["Bruma"] = len(g["materials"]) - 1
        if "KHR_materials_unlit" not in g.setdefault("extensionsUsed", []):
            g["extensionsUsed"].append("KHR_materials_unlit")
    if "KHR_materials_emissive_strength" not in g.setdefault("extensionsUsed", []):
        g["extensionsUsed"].append("KHR_materials_emissive_strength")
    return idx


# ---------------------------------------------------------------------------- animación: alcance y suelo
def _quat_x(grados):
    a = math.radians(grados) / 2
    return np.array([math.sin(a), 0.0, 0.0, math.cos(a)])      # x, y, z, w


def _qmul(a, b):
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return np.array([aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx,
                     aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz])


def _rot_x(v, grados):
    a = math.radians(grados)
    c, s = math.cos(a), math.sin(a)
    return np.array([v[0], c * v[1] - s * v[2], s * v[1] + c * v[2]])


def _propio(g, datos, sampler):
    """Que la salida de este sampler no la comparta nadie más (si no, se cambiaría dos veces)."""
    out = sampler["output"]
    usos = sum(1 for an in g["animations"] for s in an["samplers"] if s["output"] == out)
    if usos > 1:
        g["accessors"].append(dict(g["accessors"][out]))
        datos.append(datos[out].copy())
        sampler["output"] = len(g["accessors"]) - 1
    return sampler["output"]


def alcance(g, datos):
    """En tierra: el estallido, la onda y los aros llegan a la punta del chorro. En vuelo: el chorro baja y se alarga
    hasta el suelo, el estallido y la onda quedan acostados donde pega. Devuelve la distancia de la boca al suelo."""
    nodos = {i: n.get("name", "") for i, n in enumerate(g["nodes"])}
    q_baja = _quat_x(INCLINA)
    q_suelo = _quat_x(-(90.0 + ANGULO_AEREO))                 # su +Z apunta hacia arriba (al cielo) durante el tiro
    d_suelo = ALTO_BOCA / math.sin(math.radians(ANGULO_AEREO + INCLINA))
    onda = next(i for i, nm in nodos.items() if nm == "Onda")
    for an in g["animations"]:
        if an["name"] not in ("Aliento", "Aliento_aereo", "Descarga"):
            continue
        aereo = an["name"] == "Aliento_aereo"
        canales = [(nodos[ch["target"]["node"]], ch["target"]["path"], an["samplers"][ch["sampler"]]) for ch in an["channels"]]

        def lejos(prefijo):
            return max(float(np.linalg.norm(datos[s["output"]][i] - BOCA)) for nm, camino, s in canales
                       if nm.startswith(prefijo) and camino == "translation" for i in range(len(datos[s["output"]])))
        d_est, d_onda = lejos("Estallido"), lejos("Onda")
        if aereo:
            k_est, k_onda, giro = (d_suelo - 0.02) / d_est, (d_suelo - 0.045) / d_onda, INCLINA
            z_max = max(float(datos[s["output"]][:, 2].max()) for nm, camino, s in canales
                        if nm.startswith("Relampago") and camino == "scale")
            k_largo = d_suelo * HUNDE / (LARGO * z_max)
        else:
            k_est, k_onda, giro = LARGO * 0.97 / d_est, LARGO * 0.94 / d_onda, 0.0
        for nm, camino, s in canales:
            if not any(nm.startswith(p) for p in ("Relampago", "Vortice", "Estallido", "Pulso", "Onda")):
                continue
            S = datos[_propio(g, datos, s)]
            if camino == "translation":
                k = k_onda if nm == "Onda" else k_est
                for i in range(len(S)):
                    S[i] = BOCA + _rot_x(S[i] - BOCA, giro) * k
            elif camino == "rotation" and aereo:
                q = q_suelo if nm.startswith("Estallido") else q_baja
                for i in range(len(S)):
                    S[i] = _qmul(q, S[i])
            elif camino == "scale" and aereo and (nm.startswith("Relampago") or nm.startswith("Vortice")):
                S[:, 2] *= k_largo
        # la onda no tenía pista de giro: se le agrega (acostada en el suelo en vuelo, derecha en tierra)
        if not any(nm == "Onda" and camino == "rotation" for nm, camino, s in canales):
            entrada = next(s["input"] for nm, camino, s in canales if nm == "Onda")
            n = len(datos[entrada])
            q = q_suelo if aereo else np.array([0.0, 0.0, 0.0, 1.0])
            g["accessors"].append({"componentType": 5126, "count": n, "type": "VEC4", "bufferView": 0})
            datos.append(np.tile(q.astype(np.float32), (n, 1)))
            an["samplers"].append({"input": entrada, "output": len(g["accessors"]) - 1, "interpolation": "LINEAR"})
            an["channels"].append({"sampler": len(an["samplers"]) - 1, "target": {"node": onda, "path": "rotation"}})
    return d_suelo


def _escala_xy(g, datos):
    """Que el chorro no se angoste tanto al titilar: raíz de la escala en X e Y (Z, el largo, igual)."""
    nodos = {i: n.get("name", "") for i, n in enumerate(g["nodes"])}
    for an in g["animations"]:
        if an["name"] not in ("Aliento", "Aliento_aereo", "Descarga"):
            continue
        for ch in an["channels"]:
            nm = nodos[ch["target"]["node"]]
            if ch["target"]["path"] != "scale" or not (nm.startswith("Relampago") or nm.startswith("Vortice")):
                continue
            S = datos[_propio(g, datos, an["samplers"][ch["sampler"]])]
            S[:, :2] = np.where(S[:, :2] > 1e-4, np.sqrt(np.maximum(S[:, :2], 0)), S[:, :2])


def aplicar(g, datos, el, agregar_geometria):
    """Cambia las piezas del aliento del glb por las del elemento y ajusta su alcance (en vuelo, hasta el suelo)."""
    idx = materiales(g, el)
    chorro, gira, estalla, nucleo = HACER[COLORES[el]["tipo"]]
    semilla = SEMILLAS[COLORES[el].get("forma", el)]
    for k, nm in enumerate(PIEZAS):
        malla = next(x for x in g["meshes"] if x["name"] == nm)
        rnd = random.Random(semilla * 100 + k)
        mo = Modelo("tmp")
        mo.bisel = 0.0
        mo.pieza(nm, (0, 0, 0))
        if nm.startswith("Relampago"):
            chorro(mo, rnd, el)
        elif nm.startswith("Vortice"):
            gira(mo, rnd, el)
        elif nm.startswith("Estallido"):
            estalla(mo, rnd, el)
        else:
            nucleo(mo, rnd, el)
        malla["primitives"] = []
        agregar_geometria(g, datos, malla, mo, idx)
    aro = AROS.get(COLORES[el]["tipo"])
    if aro:
        for k, nm in enumerate(("Pulso0", "Pulso1")):
            malla = next(x for x in g["meshes"] if x["name"] == nm)
            mo = Modelo("tmp")
            mo.bisel = 0.0
            mo.pieza(nm, (0, 0, 0))
            aro(mo, random.Random(semilla * 100 + 20 + k), el, (0.12, 0.142)[k])
            malla["primitives"] = []
            agregar_geometria(g, datos, malla, mo, idx)
    _escala_xy(g, datos)
    return alcance(g, datos)


if __name__ == "__main__":
    import dragon_luz as dl
    el, entrada, salida = sys.argv[1], sys.argv[2], sys.argv[3]
    g, datos = dl.cargar(entrada)
    d = aplicar(g, datos, el, dl.agregar_geometria)
    g["asset"]["generator"] = "gatos-vs-perros alientos.py (%s)" % el
    dl.guardar(salida, g, datos)
    print("ok", el, salida, os.path.getsize(salida) // 1024, "KB", "en vuelo pega a %.2f m de la boca" % d)
