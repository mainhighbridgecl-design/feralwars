"""Genera juego/datos/ciudades.json (python3 herramientas/ciudades.py): el plano de Miraluna (gatos) y Bastión del Alba (perros).

Coordenadas locales respecto al centro de cada ciudad, +x este, +z sur. Una celda del suelo mide 3.
El juego (juego3d/mundo/ciudad_grande.gd) lee este archivo: la grilla de suelo la escribe en los datos
de la zona al cargarla, y las piezas las arma con las mismas cajas que la capital de antes.
"""
import json, math, os, sys, random

SALIDA = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'juego', 'datos', 'ciudades.json')

# tipos de suelo (una letra por celda)
FUERA, ANILLO, LOSA, CALLE, PASTO, AGUA, TIERRA, PLAZA, TERRAZA, ESC1, ESC2, PUENTE, CAMINO, TABLERO, JARDIN, MUELLE, RAMPA = \
    '.', 'a', 'l', 'c', 'p', 'w', 't', 'z', 'T', '1', '2', 'b', 'm', 'x', 'j', 'u', 'r'
ALZA = {TERRAZA: 3, JARDIN: 3, ESC1: 1, ESC2: 2, RAMPA: -1}

CIUDADES = {
    'gatos': dict(centro=(219, 499), desfase=(17, 3), muneco=(6, 6), forma='cuadrada', muro=75.0, borde=96.0),
    'perros': dict(centro=(2234, 430), desfase=(-12, -12), muneco=(6, 0), forma='redonda', muro=88.0, borde=109.0),
}


def suelo_gatos(x, z):
    m = max(abs(x), abs(z))
    if m > 96:
        return FUERA
    rio = 28 <= z < 37
    if m > 75:
        if rio and x < 0:
            return AGUA
        if 76.5 <= m < 84:
            # foso alrededor de la muralla, con un puente en cada puerta
            if abs(x) < 4.5 or abs(z - 0.5) < 4.5:
                return PUENTE
            return AGUA
        if abs(x) < 4 or abs(z) < 4:
            return CAMINO
        return ANILLO
    if rio:
        if abs(x + 46) < 4 or abs(x) < 9 or abs(x - 46) < 4:
            return PUENTE
        return AGUA
    if math.hypot(x - 64, z - 56) < 6:
        return AGUA
    if x >= 52 and z >= 40:
        return PASTO
    if abs(x) < 6:
        if -75 <= z < -72:
            return CALLE
        if -72 <= z < -69:
            return ESC1
        if -69 <= z < -66:
            return ESC2
        if -38 <= z < -35:
            return ESC2
        if -35 <= z < -32:
            return ESC1
    if abs(x) <= 42 and -72 <= z < -38:
        if -45 <= z < -39 and 10 <= abs(x) <= 38:
            return JARDIN
        return TERRAZA
    if math.hypot(x, z) < 22:
        return PLAZA
    if abs(x) < 5 or abs(z) < 5 or (abs(x) < 9 and z > 0):
        return CALLE
    if math.hypot(x, z) < 27 and not (x < -7 and z < -5) and not (x < -18 and z > 5) and not (x > 23 and z > 5):
        return PASTO          # anillo de pasto y cerezos alrededor de la plaza
    if -72 <= x <= -32 and 41 <= z <= 72:
        return TIERRA
    if 50 <= x <= 72 and 14 <= z <= 26:
        return TABLERO
    if abs(x) <= 20 and 50 <= z <= 72:
        return PLAZA
    return LOSA


def suelo_perros(x, z):
    r = math.hypot(x, z)
    if r > 109:
        return FUERA
    norte = abs(x) < 4.5 and z < 0
    este = abs(z) < 4.5 and x > 0
    sur = abs(x) < 4.5 and z > 0
    oeste = abs(z) < 4.5 and x < 0
    if r >= 88:
        if abs(x) < 3.5 or (abs(z) < 3.5 and x > 0):
            return CAMINO
        return ANILLO
    if r > 75:
        if norte and r >= 84:
            return RAMPA
        if norte or este or sur:
            return PUENTE
        if oeste and r < 84:
            return MUELLE
        return AGUA
    if r <= 20:
        return PLAZA
    if norte or este or sur or oeste:
        return CALLE
    if abs(x - z) < 3.5 or abs(x + z) < 3.5:
        return CALLE
    if 20 < r < 24 or 40 < r < 43 or 56 < r < 59:
        return CALLE
    a = math.atan2(z, x) % (2 * math.pi)
    if 45 < r < 57 and math.pi * 0.78 < a < math.pi * 0.96:
        return TIERRA
    if 43 < r < 70 and abs(x) < 22 and z > 0:
        return TABLERO
    return LOSA


SUELO = {'gatos': suelo_gatos, 'perros': suelo_perros}


def grilla(bando):
    """Celdas locales: origen (múltiplo de 3 en el mundo) menos el centro."""
    c = CIUDADES[bando]
    cx, cz = c['centro']
    b = int(c['borde']) + 3
    x0 = ((cx - b) // 3) * 3 - cx
    z0 = ((cz - b) // 3) * 3 - cz
    n = (2 * b) // 3 + 2
    filas = []
    for j in range(n):
        fila = ''
        for i in range(n):
            fila += SUELO[bando](x0 + i * 3 + 1.5, z0 + j * 3 + 1.5)
        filas.append(fila)
    return x0, z0, filas


class Plano:
    def __init__(self, bando):
        self.bando = bando
        self.x0, self.z0, self.filas = grilla(bando)
        self.ocupado = set()  # celdas de 1 x 1
        self.piezas = []
        self.arboles = []
        self.luces = []
        self.oficios = [None] * 4
        self.guardias = []
        self.fallas = []

    def tipo(self, x, z):
        i = math.floor((x - self.x0) / 3)
        j = math.floor((z - self.z0) / 3)
        if 0 <= j < len(self.filas) and 0 <= i < len(self.filas[0]):
            return self.filas[j][i]
        return FUERA

    def piso(self, x, z):
        return ALZA.get(self.tipo(x, z), 0)

    @staticmethod
    def puntos(x, z, w, d, g, m=0.0, paso=0.5):
        """Puntos de muestra dentro del rectángulo girado (local u a lo ancho, v a lo hondo)."""
        c, s = math.cos(g), math.sin(g)
        nu = max(1, int(math.ceil((w + 2 * m) / paso)))
        nv = max(1, int(math.ceil((d + 2 * m) / paso)))
        for a in range(nu + 1):
            u = -w / 2 - m + (w + 2 * m) * a / nu
            for b in range(nv + 1):
                v = -d / 2 - m + (d + 2 * m) * b / nv
                yield x + u * c + v * s, z - u * s + v * c

    def libre(self, x, z, w, d, g, tipos):
        y = None
        for px, pz in self.puntos(x, z, w - 0.1, d - 0.1, g):
            if (math.floor(px), math.floor(pz)) in self.ocupado:
                return 'ocupado (%.1f, %.1f)' % (px, pz)
            t = self.tipo(px, pz)
            if t not in tipos:
                return 'suelo %s en (%.1f, %.1f)' % (t, px, pz)
            a = ALZA.get(t, 0)
            if y is None:
                y = a
            elif a != y:
                return 'desnivel en (%.1f, %.1f)' % (px, pz)
        return ''

    def ocupar_rot(self, x, z, w, d, g, margen=0.0):
        for px, pz in self.puntos(x, z, w, d, g, margen):
            self.ocupado.add((math.floor(px), math.floor(pz)))

    def ocupar(self, x0, z0, x1, z1, margen=0.0):
        for xi in range(math.floor(x0 - margen), math.ceil(x1 + margen)):
            for zi in range(math.floor(z0 - margen), math.ceil(z1 + margen)):
                self.ocupado.add((xi, zi))

    def poner(self, pieza, huella, tipos, margen=0.6, obligatoria=True):
        x, z, w, d, g = huella
        motivo = self.libre(x, z, w, d, g, tipos)
        if motivo:
            if obligatoria:
                self.fallas.append((pieza['t'], [round(v, 1) for v in huella], motivo))
            return False
        self.ocupar_rot(x, z, w, d, g, margen)
        self.piezas.append(pieza)
        return True

    def caja(self, p, s, c, g=0.0, b=False, k=False):
        d = {'t': 'caja', 'p': [round(v, 3) for v in p], 's': [round(v, 3) for v in s], 'c': c}
        if g:
            d['g'] = round(g, 4)
        if b:
            d['b'] = 1
        if k:
            d['k'] = 1
        self.piezas.append(d)

    def arbol(self, x, z, especie, alto):
        self.arboles.append([round(x, 2), round(z, 2), especie, alto])
        # el tronco queda en el centro de su celda de 3 (x, z = 1 mod 3 en el mundo)
        cx, cz = CIUDADES[self.bando]['centro']
        wx = math.floor((cx + x) / 3) * 3 + 1 - cx
        wz = math.floor((cz + z) / 3) * 3 + 1 - cz
        self.ocupar(wx - 1.0, wz - 1.0, wx + 2.0, wz + 2.0)

    def farol(self, x, z, y=None):
        if y is None:
            y = self.piso(x, z)
        self.piezas.append({'t': 'farol', 'p': [x, y, z]})
        self.ocupar(x - 0.5, z - 0.5, x + 0.5, z + 0.5, 0.3)
        self.luces.append([x, y + 3.4, z])

    def salida(self):
        c = CIUDADES[self.bando]
        return {
            'nombre': {'gatos': 'Miraluna', 'perros': 'Bastión del Alba'}[self.bando],
            'desfase': list(c['desfase']), 'muneco': list(c['muneco']), 'forma': c['forma'],
            'muro': c['muro'], 'borde': c['borde'],
            'x0': self.x0, 'z0': self.z0, 'filas': self.filas,
            'piezas': self.piezas, 'arboles': self.arboles,
            'luces': [[round(v, 2) for v in l] for l in self.luces],
            'oficios': self.oficios, 'guardias': self.guardias,
            'suelos': SUELOS[self.bando], 'reservar': self.reservas_pasto(),
        }

    def reservas_pasto(self):
        """Celdas de pasto junto a una pieza: ahí no crecen matas (las piezas las taparían)."""
        puntos = []
        for p in self.piezas:
            for k in ('p', 'a', 'b'):
                if isinstance(p.get(k), list):
                    v = p[k]
                    puntos.append((v[0], v[-1]))
        salida = []
        for j, fila in enumerate(self.filas):
            for i, t in enumerate(fila):
                if t not in (PASTO, ANILLO):
                    continue
                x = self.x0 + i * 3 + 1.5
                z = self.z0 + j * 3 + 1.5
                if any(abs(x - px) < 7 and abs(z - pz) < 7 for px, pz in puntos):
                    salida.append([i, j])
        return salida


# color de la cara de arriba y de los lados de cada tipo de suelo (el anillo 'a' conserva el suyo)
_G = {LOSA: ['c6bccb', '8f8798'], CALLE: ['e2d2a6', 'a38f6e'], PLAZA: ['e6d7b0', 'a38f6e'],
      TERRAZA: ['cfc3ad', '858b9b'], ESC1: ['c9bda4', '858b9b'], ESC2: ['c9bda4', '858b9b'],
      PUENTE: ['a88a68', '6d4f3a'], TIERRA: ['b7a26a', '8a7350'], TABLERO: ['e3c28c', 'a38f6e'],
      PASTO: ['4d9f45', '705745'], JARDIN: ['4ea146', '858b9b'], CAMINO: ['c4a575', '705745'],
      MUELLE: ['a88a68', '6d4f3a'], RAMPA: ['a88a68', '6d4f3a'], AGUA: ['b7a26a', '705745']}
_P = dict(_G)
_P.update({LOSA: ['b9b2a6', '767d8d'], CALLE: ['d6c6a2', '8a7d66'], PLAZA: ['d8cdb4', '8a7d66']})
SUELOS = {'gatos': _G, 'perros': _P}

TOLDOS = ['e65065', '5edfbb', '6a8aff', 'ffce4f', 'c77dff', 'ff8a3d', '3fd0ff']


def mirar_centro(x, z):
    """Giro para que el frente (+z local) mire al centro de la ciudad."""
    return math.atan2(-x, -z)


def salon(P, x, z, w, d, h, g, m, te, bo, v, tipos=None, y=None, obligatoria=True):
    tipos = tipos or [LOSA]
    if y is None:
        y = P.piso(x, z)
    pieza = {'t': 'salon', 'p': [round(x, 3), y, round(z, 3)], 'w': w, 'd': d, 'h': h, 'g': round(g, 4),
             'm': m, 'te': te, 'bo': bo, 'v': v}
    return P.poner(pieza, (x, z, w, d, g), tipos, obligatoria=obligatoria)


def casa(P, x, z, g, alta, tipos=None, obligatoria=False):
    """Casa de la capital de hoy: 5 x 6, puerta al frente (+z local)."""
    tipos = tipos or [LOSA]
    y = P.piso(x, z)
    fx, fz = math.sin(g), math.cos(g)
    # el frente necesita un paso libre
    if P.libre(x + fx * 3.9, z + fz * 3.9, 1.6, 1.2, g, tipos + [CALLE, PLAZA, PASTO, TABLERO, TERRAZA]):
        if obligatoria:
            P.fallas.append(('casa', [x, z], 'puerta tapada'))
        return False
    if not P.poner({'t': 'casa', 'p': [round(x, 3), y, round(z, 3)], 'g': round(g, 4), 'a': 1 if alta else 0},
                   (x, z, 5.4, 6.4, g), tipos, margen=0.7, obligatoria=obligatoria):
        return False
    P.ocupar_rot(x + fx * 3.9, z + fz * 3.9, 1.6, 1.2, g)  # que ningún farol tape la puerta
    return True


def torre(P, x, z, r, h, m, te, pu, y=None, tipos=None, obligatoria=True, ocupa=True):
    if y is None:
        y = P.piso(x, z)
    pieza = {'t': 'torre', 'p': [round(x, 3), y, round(z, 3)], 'r': r, 'h': h, 'm': m, 'te': te, 'pu': pu}
    if tipos is None:
        P.piezas.append(pieza)
        if ocupa:
            P.ocupar(x - r, z - r, x + r, z + r, 0.4)
        return True
    return P.poner(pieza, (x, z, 2 * r, 2 * r, 0.0), tipos, obligatoria=obligatoria)


def puesto_npc(P, i, x, z, g):
    """Mostrador del oficio i (0 forja, 1 mercado, 2 monturas, 3 habilidades). El mostrador queda en
    (x, z) y su frente mira hacia g; quien atiende está un paso detrás."""
    y = P.piso(x, z)
    fx, fz = math.sin(g), math.cos(g)
    ox, oz = x - fx * 3.4, z - fz * 3.4  # en _puesto el mostrador está 3.4 por delante del origen
    pieza = {'t': 'puesto', 'p': [round(ox, 3), y, round(oz, 3)], 'g': round(g, 4), 'i': i}
    P.poner(pieza, (x - fx * 1.7, z - fz * 1.7, 4.6, 4.4, g), [LOSA, CALLE, PLAZA, TABLERO, TIERRA, TERRAZA], margen=0.3)
    nx, nz = x - fx * 1.1, z - fz * 1.1
    P.oficios[i] = [round(nx, 2), y, round(nz, 2), round(g, 4)]


def tenderete(P, x, z, g, color, tipos=None, obligatoria=False):
    tipos = tipos or [CALLE, PLAZA, TABLERO, LOSA]
    y = P.piso(x, z)
    return P.poner({'t': 'tenderete', 'p': [round(x, 3), y, round(z, 3)], 'g': round(g, 4), 'c': color},
                   (x, z, 2.6, 2.2, g), tipos, margen=0.4, obligatoria=obligatoria)


def muro_recto(P, a, b, h, color, color2, y=0.0, e=3.2):
    P.piezas.append({'t': 'muro', 'a': [round(a[0], 3), round(a[1], 3)], 'b': [round(b[0], 3), round(b[1], 3)],
                     'y': y, 'h': h, 'e': e, 'c': color, 'c2': color2})
    dx, dz = b[0] - a[0], b[1] - a[1]
    P.ocupar_rot((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, math.hypot(dx, dz), e, math.atan2(-dz, dx), 0.3)


def valla(P, a, b, color='8a5a36', y=0):
    P.piezas.append({'t': 'valla', 'a': [round(a[0], 3), round(a[1], 3)], 'b': [round(b[0], 3), round(b[1], 3)], 'y': y, 'c': color})
    dx, dz = b[0] - a[0], b[1] - a[1]
    P.ocupar_rot((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, math.hypot(dx, dz), 0.4, math.atan2(-dz, dx), 0.2)


def barrio(P, x0, z0, x1, z1, rng, paso_x=7.6, paso_z=9.0, tipos=None):
    """Casas en filas; las filas pares miran al sur y las impares al norte (calle entre medio)."""
    n = 0
    fila = 0
    z = z0 + 3.3
    while z <= z1 - 3.3:
        x = x0 + 2.9 + (fila % 2) * 1.2
        g = 0.0 if fila % 2 == 0 else math.pi
        while x <= x1 - 2.9:
            if casa(P, round(x, 2), round(z, 2), g, rng.random() < 0.45, tipos=tipos):
                n += 1
                x += paso_x + rng.choice([0, 0.4, 0.8])
            else:
                x += 1.0
        z += paso_z if fila % 2 == 0 else paso_z - 1.0
        fila += 1
    return n


# ------------------------------------------------------------------ Miraluna
def miraluna():
    P = Plano('gatos')
    rng = random.Random(7)
    TECHO, BORDE, MURO, TELA = '253868', '27978e', 'ffddae', '833ea4'
    TECHO2 = '34508a'
    PIEDRA, PIEDRA2 = '9aa0ae', '858b9b'
    LUNA, VENT = 'fff2b8', 'ffd27a'
    RAZAS = ['7a3e8c', '2a6f86', '9a3a5a', '3a5a9a', '2f7f5f', 'a0602a', '4b3f8f']

    # --- árboles fijos primero, así las casas los esquivan
    for k in range(8):
        a = 3 * math.pi / 16 + k * math.pi / 4      # deja libre el punto de llegada (-17, -3)
        P.arbol(17.5 * math.cos(a), 17.5 * math.sin(a), 3, 7)
    for x in (-36, -28, -20, -12, 12, 20, 28, 36):
        P.arbol(x, -42.5, 3, 7)
    for (x, z) in [(55, 44), (57, 66), (68, 44), (70, 68), (60, 70), (54, 55), (72, 52), (66, 64)]:
        P.arbol(x, z, [3, 3, 2][len(P.arboles) % 3], 8)
    for x in (-38, -29, -20, -14, 14, 20, 29, 38, 52, 61, 70):
        for z in (25.5, 40.0):
            if P.tipo(x, z) == LOSA and not (z < 30 and x < -12):
                P.arbol(x, z, 3, 6)

    # --- murallas cuadradas con una puerta al medio de cada lado
    H_M = 7.0
    L = 73.4  # eje de la muralla
    for z in (-L, L):
        muro_recto(P, (-L, z), (-5.6, z), H_M, PIEDRA, PIEDRA2)
        muro_recto(P, (5.6, z), (L, z), H_M, PIEDRA, PIEDRA2)
    muro_recto(P, (L, -L), (L, -5.1), H_M, PIEDRA, PIEDRA2)
    muro_recto(P, (L, 6.1), (L, L), H_M, PIEDRA, PIEDRA2)
    muro_recto(P, (-L, -L), (-L, -5.1), H_M, PIEDRA, PIEDRA2)
    muro_recto(P, (-L, 6.1), (-L, 27.0), H_M, PIEDRA, PIEDRA2)
    muro_recto(P, (-L, 38.0), (-L, L), H_M, PIEDRA, PIEDRA2)
    # arco sobre el río, al oeste
    P.caja((-L, H_M - 1.2, 32.5), (3.4, 2.4, 11.4), PIEDRA2, k=True)
    P.caja((-L, H_M + 0.25, 32.5), (3.7, 0.5, 11.7), BORDE)
    # puertas: el frente de _puerta (+z local) mira hacia afuera
    for g, (x, z) in [(math.pi, (0, -L)), (0.0, (0, L)), (-math.pi / 2, (-L, 0.5)), (math.pi / 2, (L, 0.5))]:
        P.piezas.append({'t': 'puerta', 'p': [x, 0, z], 'g': round(g, 4)})
    for (x, z) in [(-L, -L), (L, -L), (-L, L), (L, L)]:
        torre(P, x, z, 5.0, 11.0, MURO, TECHO, TELA)
    for (x, z) in [(-8.6, -L), (8.6, -L), (-8.6, L), (8.6, L), (-L, -8.1), (-L, 9.1), (L, -8.1), (L, 9.1)]:
        torre(P, x, z, 3.4, 9.0, MURO, TECHO, TELA)
    # torres de vigía a lo largo de la muralla
    for (x, z) in [(-40, -L), (40, -L), (-40, L), (40, L), (L, -40), (L, 40), (-L, -40), (-L, 55)]:
        torre(P, x, z, 3.8, 10.5, MURO, TECHO2, TELA, ocupa=False)
    # barandas de los cuatro puentes sobre el foso
    for s in (-1, 1):
        valla(P, (s * 4.4, -76.0), (s * 4.4, -84.0), '6d4f3a')
        valla(P, (s * 4.4, 76.0), (s * 4.4, 84.0), '6d4f3a')
        valla(P, (-76.0, 0.5 + s * 4.4), (-84.0, 0.5 + s * 4.4), '6d4f3a')
        valla(P, (76.0, 0.5 + s * 4.4), (84.0, 0.5 + s * 4.4), '6d4f3a')
    # guardias: van y vienen por dentro de cada puerta
    P.guardias += [[-4.5, -64.5, 4.5, -64.5, 3], [-4.5, -77.0, 4.5, -77.0, 0],
                   [-5.5, 69.0, 5.5, 69.0, 0], [5.5, 66.5, -5.5, 66.5, 0],
                   [-69.0, -3.5, -69.0, 4.5, 0], [-66.5, 4.5, -66.5, -3.5, 0],
                   [69.0, -3.5, 69.0, 4.5, 0], [66.5, 4.5, 66.5, -3.5, 0]]

    # --- plaza y Fuente de la Luna
    P.piezas.append({'t': 'fuente', 'p': [0, 0, 0], 'r': 7.0, 'c': '48d6d8'})
    P.ocupar(-8, -8, 8, 8)
    # aguja de la luna en el centro de la fuente, con la luna flotando arriba
    torre(P, 0, 0, 1.5, 17.0, MURO, 'edac48', TELA, ocupa=False)
    P.piezas.append({'t': 'luna', 'p': [0, 27.0, 0], 'r': 5.6, 'g': 0.0})
    for k in range(16):
        x, z = 13.55 * math.cos(k * math.pi / 8), 13.55 * math.sin(k * math.pi / 8)
        P.caja((x, 0.06, z), (0.7, 0.12, 0.7), LUNA, b=True)
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        x, z = 11.5 * math.cos(a), 11.5 * math.sin(a)
        P.piezas.append({'t': 'jardin', 'p': [round(x, 2), 0, round(z, 2)], 'g': round(-a, 4)})
        P.ocupar(x - 1.6, z - 1.6, x + 1.6, z + 1.6)
    for k in range(16):
        a = k * math.pi / 8
        P.caja((20.4 * math.cos(a), 0.012, 20.4 * math.sin(a)), (2.6, 0.024, 0.5), 'edac48', g=math.pi / 2 - a)

    # --- Palacio de la Reina Gata, sobre la terraza
    salon(P, 0, -55, 44, 18, 13, 0.0, MURO, TECHO, BORDE, VENT, tipos=[TERRAZA])
    for (x, z) in [(-22, -64), (22, -64), (-22, -46), (22, -46)]:
        torre(P, x, z, 4.2, 20.0, MURO, TECHO2, TELA, y=3)
    torre(P, 0, -55, 6.0, 27.0, MURO, TECHO, TELA, y=3)
    P.piezas.append({'t': 'luna', 'p': [0, 3 + 27 + 6.0 * 1.7 + 4.0, -55], 'r': 2.6, 'g': 0.0})
    # pórtico
    P.caja((0, 3 + 4.0, -44.6), (6.4, 8.0, 2.6), BORDE, k=True)
    P.caja((0, 3 + 2.2, -43.25), (2.2, 4.4, 0.12), '1d2244')
    P.caja((0, 3 + 8.3, -44.6), (7.0, 0.6, 3.0), 'edac48')
    for s in (-1, 1):
        P.piezas.append({'t': 'estandarte', 'p': [s * 5.0, 3, -42.6], 'g': 0.0, 'c': TELA, 'h': 9.0})
    for s in (-1, 1):
        for z in (-69.5, -50.0):
            P.farol(s * 33.0, z, y=3)
        P.farol(s * 7.5, -40.0, y=3)
    for x in (-38, -30, 30, 38):
        casa(P, x, -62.5, 0.0, True, tipos=[TERRAZA], obligatoria=True)

    # --- Templo de la Luna (noreste)
    salon(P, 36, -24.5, 28, 15, 11, 0.0, MURO, TECHO2, BORDE, '9fe3ff')
    torre(P, 46, -25, 4.6, 19.0, MURO, TECHO, LUNA, ocupa=False)
    torre(P, 26, -25, 3.3, 14.0, MURO, TECHO, LUNA, ocupa=False)
    P.piezas.append({'t': 'luna', 'p': [46, 19 + 4.6 * 1.7 + 3.5, -25], 'r': 1.6, 'g': 0.0})

    # --- Salones de las 7 razas (noroeste), con su estandarte al frente
    for i, (x, z) in enumerate([(-62.5, -27), (-46.5, -27), (-30.5, -27), (-14.5, -27),
                                (-62.5, -12.5), (-46.5, -12.5), (-30.5, -12.5)]):
        if salon(P, x, z, 13, 9, 7, 0.0, MURO, RAZAS[i], BORDE, VENT):
            P.piezas.append({'t': 'esfera', 'p': [x, 7 + 9 * 0.42 + 1.4, z], 'r': 0.7, 'c': TOLDOS[i]})
        P.piezas.append({'t': 'estandarte', 'p': [x + 5.2, 0, z + 5.6], 'g': 0.0, 'c': TOLDOS[i], 'h': 7.5})
        P.ocupar(x + 4.7, z + 5.1, x + 5.7, z + 6.1)

    # --- Barrio de oficios (suroeste), mirando a la avenida del oeste
    for x in (-64.0, -47.0):
        salon(P, x, 10.5, 8.5, 7, 5, math.pi, 'c9a27c', '5c3a2e', '432438', 'ff8a3a')
        P.caja((x - 3.4, 6.9, 12.6), (1.3, 3.2, 1.3), '6d5a52', k=True)
        P.caja((x - 3.4, 8.65, 12.6), (0.8, 0.3, 0.8), 'ff7a2a', b=True)
    puesto_npc(P, 0, -55.5, 6.2, math.pi)          # Forja, entre las dos forjas
    for k, x in enumerate((-38.5, -33.0)):
        tenderete(P, x, 9.5, math.pi, TOLDOS[k], obligatoria=True)
    puesto_npc(P, 1, -26.0, 6.2, math.pi)          # Mercado
    salon(P, -57, 22.5, 14, 7, 8, math.pi, 'e9d6f5', TECHO2, TELA, 'c69bff')
    puesto_npc(P, 3, -42.0, 16.6, math.pi)         # Habilidades, en la callecita entre las filas

    # --- establos de monturas (suroeste, al otro lado del río)
    salon(P, -59, 47.5, 18, 8, 6, math.pi, 'c9a27c', '8a3d2e', '432438', VENT, tipos=[TIERRA])
    for (a, b) in [((-71, 42), (-33, 42)), ((-71, 71), (-33, 71)), ((-71, 42), (-71, 71)),
                   ((-33, 42), (-33, 52)), ((-33, 61), (-33, 71))]:
        valla(P, a, b)
    for i in range(6):
        x, z = -62 + (i % 3) * 8.0, 58 + (i // 3) * 7.0
        P.piezas.append({'t': 'montura', 'p': [x, 0, z], 'g': round(0.6 * i, 3), 'c': ['d9a35b', '8c6a4a', 'f2efe8'][i % 3]})
        P.ocupar(x - 1.5, z - 1.5, x + 1.5, z + 1.5)
    puesto_npc(P, 2, -34.4, 56.5, math.pi / 2)    # Monturas: en la entrada del corral, mira al este

    # --- este: posada, almacén y tablero de misiones
    salon(P, 33, 12.5, 16, 10, 9, 0.0, MURO, TECHO, BORDE, VENT)
    P.caja((38.5, 11.5, 10.0), (1.4, 3.0, 1.4), '6d5a52', k=True)
    salon(P, 51, 11.0, 12, 8, 7, math.pi, 'c9a27c', '5c3a2e', '432438', VENT, tipos=[LOSA, TABLERO])
    P.piezas.append({'t': 'tablero', 'p': [62, 0, 20.5], 'g': 0.0})
    P.ocupar(57.5, 19.5, 66.5, 21.5)

    # --- calle de los vendedores (avenida sur), puestos de jugadores
    k = 0
    for z in [23.5] + list(range(43, 69, 4)):
        for x, g in ((-7.6, math.pi / 2), (7.6, -math.pi / 2)):
            if tenderete(P, x, float(z), g, TOLDOS[k % 7], tipos=[CALLE, PLAZA]):
                k += 1

    # --- plaza de llegada y palomar de viajes
    casa(P, 13.0, 58.0, 0.0, True, tipos=[PLAZA], obligatoria=True)
    torre(P, 21.6, 58.0, 2.4, 14.0, MURO, TECHO2, TELA)
    for i in range(10):
        a = i * 0.63
        P.piezas.append({'t': 'paloma', 'p': [round(19 + 6.0 * math.cos(a), 2), round(14 + (i % 3) * 1.3, 2),
                                              round(58 + 6.0 * math.sin(a), 2)], 'g': round(a, 3)})

    # --- parque de los bigotes (sureste): estanque
    P.ocupar(57, 49, 71, 63)

    # --- faroles
    for z in (-28.5, 44.0, 56.0, 70.0):
        for s in (-1, 1):
            x = s * (10.2 if z > 0 else 6.8)
            if P.tipo(x, z) in (CALLE, LOSA, PLAZA) and (math.floor(x), math.floor(z)) not in P.ocupado:
                P.farol(x, z)
    for x in (-66, -54, -42, -30, 30, 42, 54, 66):
        for z in (-6.0, 6.5):
            if (x, math.floor(z)) not in P.ocupado:
                P.farol(float(x), z)
    for x in (-24, 24):
        for z in (-24, 24):
            P.farol(float(x), float(z))

    # --- barrios de casas
    barrio(P, 54, -34, 73, -6, rng)
    barrio(P, 8, -33, 22, -6, rng)
    barrio(P, 22, 18, 50, 28, rng)
    barrio(P, 8, 41, 50, 73, rng)
    barrio(P, -30, 41, -10, 73, rng)
    barrio(P, 43, -72, 72, -36, rng)
    barrio(P, -72, -72, -43, -36, rng)
    barrio(P, -36, 18, -10, 28, rng)
    barrio(P, 54, 5, 73, 13, rng)
    barrio(P, -20, 5, -10, 16, rng)

    # --- tejados y muros de colores, como un pueblo de cuento
    for p in P.piezas:
        if p['t'] == 'casa':
            p['te'] = rng.choice(['253868', '34508a', '2a6f86', '4b3f8f', '6a3f8a'])
            p['m'] = rng.choice(['ffddae', 'f6d3d9', 'ebdff7', 'fbe7c6'])

    # --- cerezos en las avenidas y alrededor de la plaza, donde quede espacio
    def cerezo(x, z, alto=7):
        if P.tipo(x, z) not in (LOSA, PLAZA, PASTO, CALLE):
            return
        for xi in range(math.floor(x) - 2, math.floor(x) + 3):
            for zi in range(math.floor(z) - 2, math.floor(z) + 3):
                if (xi, zi) in P.ocupado:
                    return
        P.arbol(x, z, 3, alto)
    for z in range(-62, 72, 6):
        for x in (-7.5, 7.5, -11.0, 11.0):
            cerezo(x, float(z), 6 + (z // 6) % 3)
    for x in range(-70, 72, 6):
        for z in (-7.5, 8.5):
            cerezo(float(x), z, 6 + (x // 6) % 3)
    for k in range(16):
        a = k * math.pi / 8 + math.pi / 16
        cerezo(round(24.5 * math.cos(a), 2), round(24.5 * math.sin(a), 2), 8)
    for x in range(54, 73, 5):
        for z in range(42, 73, 5):
            cerezo(float(x), float(z), 7 + (x + z) % 3)
    return P


# ------------------------------------------------------------------ Bastión del Alba
def bastion():
    P = Plano('perros')
    rng = random.Random(11)
    TECHO, BORDE, MURO, TELA = '92393a', 'b25530', '89929e', 'bb302d'
    MURO2 = 'a7adb8'
    PIEDRA, PIEDRA2 = '767d8d', '646a7a'
    ALBA2 = 'ffd27a'
    RUNA, VENT = 'ffcf6a', 'ffcc7a'
    MAGIA_T, MAGIA_B, MAGIA_V = '5a3a8a', 'b28cff', 'c69bff'

    def polar(r, a):
        return r * math.cos(a), r * math.sin(a)

    # --- árboles fijos
    for k in range(4):
        x, z = polar(18.0, math.pi / 8 + k * math.pi / 2)   # el punto de llegada es (12, 12)
        P.arbol(x, z, 2, 7)

    # --- muralla redonda con cuatro puertas
    n = 120
    R = 72.0
    for k in range(n):
        a0 = 2 * math.pi * k / n
        a1 = 2 * math.pi * (k + 1) / n
        medio = (a0 + a1) / 2
        if any(abs((medio - g * math.pi / 2 + math.pi) % (2 * math.pi) - math.pi) * R < 7.3 for g in range(4)):
            continue
        muro_recto(P, polar(R, a0), polar(R, a1), 7.0, PIEDRA, PIEDRA2, e=3.6)
    for g in range(4):
        ag = g * math.pi / 2
        x, z = polar(R, ag)
        # +z local de _puerta rotado por giro es (sin giro, cos giro): que apunte afuera (cos ag, sin ag)
        giro = math.atan2(math.cos(ag), math.sin(ag))
        P.piezas.append({'t': 'puerta', 'p': [round(x, 3), 0, round(z, 3)], 'g': round(giro, 4)})
        for s in (-1, 1):
            tx, tz = polar(R, ag + s * 7.7 / R)
            torre(P, tx, tz, 3.1, 10.0, MURO2, TECHO, TELA)
        tx, tz = -math.sin(ag), math.cos(ag)
        ix, iz = polar(66.5, ag)
        P.guardias.append([round(ix - tx * 4, 2), round(iz - tz * 4, 2), round(ix + tx * 4, 2), round(iz + tz * 4, 2), 0])
        ix, iz = polar(64.0, ag)
        P.guardias.append([round(ix + tx * 4, 2), round(iz + tz * 4, 2), round(ix - tx * 4, 2), round(iz - tz * 4, 2), 0])
    for k in range(8):
        x, z = polar(R, k * math.pi / 4 + math.pi / 8)
        torre(P, x, z, 4.4, 12.0, MURO2, TECHO, TELA)

    # --- puentes con baranda y el muelle del oeste
    for g in (0, 1, 3):
        ag = g * math.pi / 2
        for s in (-1, 1):
            px, pz = -math.sin(ag) * 4.4 * s, math.cos(ag) * 4.4 * s
            a = polar(75.0, ag)
            b = polar(87.5 if g != 3 else 84.5, ag)
            valla(P, (a[0] + px, a[1] + pz), (b[0] + px, b[1] + pz), '6d4f3a')
    for s in (-1, 1):
        valla(P, (-75.0, s * 4.4), (-83.5, s * 4.4), '6d4f3a')
    for k, z in enumerate((-9.0, 9.0)):
        P.caja((-80.0, -0.55, z), (6.0, 0.7, 2.2), '8a5a36')
        P.caja((-80.0, -0.05, z), (5.0, 0.3, 1.5), 'a3744a')
        P.caja((-80.0, 1.8, z), (0.18, 3.4, 0.18), '5a4f4a')
        P.caja((-79.3, 2.2, z), (1.3, 1.9, 0.06), ['f2efe8', 'ffd27a'][k])

    # --- plaza: runas y la Torre del Alba
    for k in range(16):
        x, z = polar(13.55, k * math.pi / 8)
        P.caja((x, 0.06, z), (0.7, 0.12, 0.7), RUNA, b=True)
    for k in range(0, 48, 2):
        x, z = polar(17.0, k * math.pi / 24)
        P.caja((x, 0.02, z), (2.1, 0.04, 0.55), RUNA, g=math.pi / 2 - k * math.pi / 24, b=True)
    P.piezas.append({'t': 'torre_alba', 'p': [0, 0, 0], 'r': 9.0, 'h': 48.0})
    P.ocupar(-10, -10, 10, 10)
    # puerta de la futura mazmorra, al sur de la torre
    P.caja((0, 3.0, 9.6), (6.0, 6.0, 3.0), PIEDRA2, k=True)
    P.caja((0, 2.2, 11.15), (4.0, 4.4, 0.12), '1a1424')
    P.caja((0, 4.6, 11.2), (4.4, 0.4, 0.2), ALBA2, b=True)
    P.ocupar(-3.5, 7.5, 3.5, 11.5)
    for k in range(4):
        x, z = polar(15.0, 3 * math.pi / 8 + k * math.pi / 2)
        P.farol(round(x, 2), round(z, 2))

    # --- anillo de adentro: Academia de Brujos, Salón de Habilidades y los 7 salones de magia
    salon(P, 0, -32, 22, 12, 11, 0.0, MURO2, MAGIA_T, MAGIA_B, MAGIA_V, tipos=[LOSA, CALLE])
    P.piezas.append({'t': 'cupula', 'p': [0, 11, -32], 'r': 5.6, 'c': '6a4aa0', 'c2': '7a5ab8', 'cr': RUNA})
    salon(P, 0, 33.6, 16, 9, 9, math.pi, MURO2, MAGIA_T, MAGIA_B, MAGIA_V, tipos=[LOSA, CALLE])
    puesto_npc(P, 3, 0.0, 23.2, math.pi)         # Habilidades: el mostrador mira a la plaza
    for i, a in enumerate([0.12, 0.88, 1.12, 1.88, 0.35, 0.65]):
        x, z = polar(33.0, a * math.pi)
        if salon(P, x, z, 8, 8, 8, mirar_centro(x, z), MURO2, MAGIA_T, MAGIA_B, MAGIA_V):
            P.piezas.append({'t': 'esfera', 'p': [round(x, 2), 8 + 4.0 * 0.62 + 1.4, round(z, 2)], 'r': 0.7, 'c': 'c69bff'})

    # --- anillo del medio
    x, z = polar(49.8, 0.37 * math.pi)        # séptimo salón de magia
    if salon(P, x, z, 8, 8, 8, mirar_centro(x, z), MURO2, MAGIA_T, MAGIA_B, MAGIA_V, tipos=[LOSA, TABLERO]):
        P.piezas.append({'t': 'esfera', 'p': [round(x, 2), 8 + 4.0 * 0.62 + 1.4, round(z, 2)], 'r': 0.7, 'c': 'c69bff'})
    x, z = polar(49.4, 1.36 * math.pi)        # Bastión de hierro, de los gremios
    salon(P, x, z, 11, 9, 11, mirar_centro(x, z), '6c7480', '3f4652', 'b25530', VENT)
    torre(P, x * 1.06, z * 1.06, 2.6, 17.0, '6c7480', '3f4652', 'ffb347', ocupa=False)
    x, z = polar(49.4, 1.84 * math.pi)        # Cuartel de la Manada
    salon(P, x, z, 11, 9, 10, mirar_centro(x, z), MURO, TECHO, BORDE, VENT)
    torre(P, x * 1.07, z * 1.07, 2.4, 15.0, MURO2, TECHO, TELA, ocupa=False)
    for a in (1.07, 1.19):                     # forjas
        x, z = polar(49.6, a * math.pi)
        salon(P, x, z, 9, 7, 5, mirar_centro(x, z), '9a8a7a', '4a3a34', '3a2a28', 'ff8a3a')
    x, z = polar(46.6, 1.13 * math.pi)
    puesto_npc(P, 0, x, z, mirar_centro(x, z))
    for k, a in enumerate((0.05, 1.95, 1.62, 1.70)):  # mercado
        x, z = polar(49.6, a * math.pi)
        tenderete(P, x, z, mirar_centro(x, z), TOLDOS[k], tipos=[LOSA], obligatoria=True)
    x, z = polar(46.8, 0.13 * math.pi)
    puesto_npc(P, 1, x, z, mirar_centro(x, z))
    for i in range(5):                          # monturas en su corral
        mx, mz = polar(49.0 + (i % 2) * 4.0, (0.80 + 0.035 * i) * math.pi)
        P.piezas.append({'t': 'montura', 'p': [round(mx, 2), 0, round(mz, 2)], 'g': round(0.7 * i, 3), 'c': ['d9a35b', '8c6a4a', 'f2efe8'][i % 3]})
        P.ocupar(mx - 1.4, mz - 1.4, mx + 1.4, mz + 1.4)
    for k in range(10):
        a0 = (0.785 + 0.0174 * k) * math.pi
        a1 = a0 + 0.0174 * math.pi
        for r in (45.5, 56.5):
            valla(P, polar(r, a0), polar(r, a1))
    x, z = polar(46.0, 0.995 * math.pi)
    puesto_npc(P, 2, x, z, mirar_centro(x, z))

    # --- Plaza de los puentes (sur): posada, almacén y puestos
    salon(P, -14.5, 60.5, 13, 8, 8, math.pi, MURO, TECHO, BORDE, VENT, tipos=[TABLERO, LOSA, CALLE])
    salon(P, 14.5, 60.5, 13, 8, 6, math.pi, '9a8a7a', '4a3a34', '3a2a28', VENT, tipos=[TABLERO, LOSA, CALLE])
    k = 0
    for z in (46.6, 50.8):
        for x in (-12.0, 12.0):
            tenderete(P, x, z, math.pi / 2 if x < 0 else -math.pi / 2, TOLDOS[k % 7], tipos=[TABLERO], obligatoria=True)
            k += 1
    P.piezas.append({'t': 'tablero', 'p': [0, 0, 51.0], 'g': math.pi})
    P.ocupar(-4.5, 50.0, 4.5, 52.0)
    for (x, z) in [(-19, 46.5), (19, 46.5)]:
        P.arbol(x, z, 3, 7)

    # --- casas mirando al centro, en los tres anillos
    for r, paso, afuera in ((65.0, 6.8, False), (49.6, 6.8, False), (30.8, 6.8, False)):
        n = int(2 * math.pi * r / paso)
        for k in range(n):
            x, z = polar(r, 2 * math.pi * (k + 0.5 * (r < 50)) / n)
            g = mirar_centro(x, z) + (math.pi if afuera else 0.0)
            casa(P, round(x, 2), round(z, 2), round(g, 4), rng.random() < 0.5)
    # --- faroles en las calles anulares
    for r, n in ((41.5, 16), (57.5, 24)):
        for k in range(n):
            x, z = polar(r, 2 * math.pi * (k + 0.5) / n)
            if (math.floor(x), math.floor(z)) not in P.ocupado and P.tipo(x, z) == CALLE:
                P.farol(round(x, 2), round(z, 2))

    return P


def anillo_de_bosque(P, tops):
    """Árboles del anillo de afuera. tops: celda del mundo -> (y, clase)."""
    c = CIUDADES[P.bando]
    cx, cz = c['centro']
    muro, borde = c['muro'], c['borde']
    rng = random.Random(23 if P.bando == 'gatos' else 29)
    puestos = set()
    for j, fila in enumerate(P.filas):
        for i, t in enumerate(fila):
            if t != ANILLO:
                continue
            x = P.x0 + i * 3 + 1.5
            z = P.z0 + j * 3 + 1.5
            d = max(abs(x), abs(z)) if c['forma'] == 'cuadrada' else math.hypot(x, z)
            m = (d - muro) / (borde - muro)
            if m < 0.14:
                continue
            celda = (cx + P.x0 + i * 3, cz + P.z0 + j * 3)
            if celda not in tops or tops[celda][1] != 0:
                continue
            if (i % 2, j % 2) != (0, 0) and rng.random() < 0.55:
                continue
            if any((i + di, j + dj) in puestos for di in (-1, 0, 1) for dj in (-1, 0, 1)):
                continue
            if rng.random() > 0.62:
                continue
            puestos.add((i, j))
            if P.bando == 'gatos':
                especie = 3 if rng.random() < 0.72 else (2 if rng.random() < 0.6 else 1)
            else:
                especie = [1, 2, 2, 3][rng.randrange(4)]
            P.arboles.append([x - 0.5, z - 0.5, especie, rng.randrange(6, 11)])


if __name__ == '__main__':
    from ciudades_terreno import leer, alturas
    datos = {}
    ZONAS = {'gatos': ['pueblo.json', 'bosque.json'],
             'perros': ['p_cienaga.json', 'p_puerto.json', 'p_villa__0_1.json', 'p_prado__0_0.json']}
    for bando, f in (('gatos', miraluna), ('perros', bastion)):
        P = f()
        tops = {}
        for archivo in ZONAS[bando]:
            d, _ = leer(archivo)
            tops.update(alturas(d))
        anillo_de_bosque(P, tops)
        P.tops = tops
        if P.fallas:
            print(bando, 'FALLAS', P.fallas)
        cuenta = {}
        for p in P.piezas:
            cuenta[p['t']] = cuenta.get(p['t'], 0) + 1
        print(bando, cuenta, 'arboles', len(P.arboles), 'luces', len(P.luces), 'oficios', P.oficios)
        datos[bando] = P.salida()
    json.dump(datos, open(SALIDA, 'w'), ensure_ascii=False, separators=(',', ':'))
    print('ok', SALIDA)
