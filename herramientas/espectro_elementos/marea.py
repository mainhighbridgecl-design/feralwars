"""Espectro de la Marea v6: kit propio del agua (pedidos del usuario, 21 dic 2026).

Es un personaje de magia y de rango; el garrazo es solo para cuando se le acercan.
- Garrazo (ataque básico, cuerpo a cuerpo): zarpazo con una mano y después con la otra (clips Garrazo_derecho y
  Garrazo_izquierdo; el juego los alterna), con estelas de agua en las garras.
- Burbuja abisal: carga una burbuja con las dos manos adelante, crece y crece, la lanza a gran velocidad y al llegar
  envuelve al objetivo y lo deja encerrado y aturdido en el aire 2,5 s; después revienta, cae y queda «Mojado».
- Cañón de marea: rayo de agua gordo y largo («kamehameha») que no atraviesa al oponente: lo empuja hacia atrás.
- Reflujo: cuando está en peligro se deshace en agua (queda un charco) y se vuelve a formar desde otro charco, lejos.
- Cúpula de marea: cuando lo rodean varios enemigos, una cúpula de agua lo protege del daño unos segundos; al final
  revienta y empuja hacia atrás a los que lo rodean.
Las Lanzas de marea (y el toque de antes) se quitaron: al usuario no le gustaron.

Parte de los GLB v4 del agua (mismas piezas); los otros 12 clips quedan idénticos.
Uso: python3 marea.py <carpeta v4> <salida>
"""
import sys, os, math, json, struct, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import glb
from vista import Escena

FPS = 60
# tiempos del toque
T_TOQUE = 3.7          # el clip original dura 2.6; se alarga con la espera (Idle) mientras dura la burbuja
T_BURBUJA = 1.27       # aparece la burbuja (el toque llega a los 1.274 s)
T_REVIENTA = 3.32      # 2 s después de quedar arriba
R_PRISION = 0.56       # radio de la burbuja que encierra al objetivo (el gato mide 0.92 con las orejas)
ALZA = 0.45            # cuánto levanta al objetivo
# burbuja abisal (el clip del orbe con otros tiempos)
NUDOS_ORBE = [(0.0, 0.0), (0.3, 0.3), (1.25, 2.2), (1.45, 2.42), (2.15, 2.62), (3.0, 3.5)]
T_SUELTA, T_LLEGA = 2.42, 2.62
R_ORBE = 0.42
# la burbuja abisal ahora encierra: al llegar envuelve al objetivo y lo deja aturdido en el aire 2,5 s
DUR_ENCIERRO = 2.5
T_ENCIERRA = T_LLEGA
T_REVIENTA_O = T_ENCIERRA + DUR_ENCIERRO
T_ORBE_FIN = 5.75
T_CAE = 0.29           # lo que tarda en caer al suelo después de reventar
# cañón de marea (el clip del drenaje con un rayo gordo)
T_DISPARA, T_CORTA = 0.95, 4.8
LARGO = 3.2            # largo de referencia del chorro (el real llega justo al objetivo: no lo atraviesa)
GROSOR = 0.22
Z_OBJETIVO = 2.26
ALTO_PECHO = 0.5
FRENTE = 0.24          # del centro del objetivo a su frente
T_VUELA = 0.55         # al cortarse el chorro, el último golpe lo tira hacia atrás

def empuje(t):
    """Cuánto retrocede el objetivo con el chorro: (atrás, arriba, inclinación hacia atrás en grados)."""
    if t < T_DISPARA: return 0.0, 0.0, 0.0
    u = t - T_DISPARA
    dz = 0.38*sale(u/0.3) + 0.24*max(0.0, min(u, T_CORTA - T_DISPARA) - 0.3)
    incl = 18*sale(u/0.2) + 5*math.sin(2*math.pi*3.1*u)*(1 - suave((t - T_CORTA)/0.1))
    dy = 0.0
    if t >= T_CORTA:
        v = (t - T_CORTA)/T_VUELA
        dz += 0.55*sale(min(1.0, v))
        if v < 1:
            dy = 0.28*math.sin(math.pi*v)
            incl = 18 + 22*math.sin(math.pi*v)
        else:
            incl = 18*(1 - suave((v - 1)/0.5))
    return dz, dy, incl

def alto_encierro(t, t_in, t_out, sube=ALZA):
    """Altura del objetivo encerrado: sube, flota meciéndose, cae al reventar y rebota un poco."""
    if t < t_in + 0.05: return 0.0
    if t < t_out:
        y = sube*sale((t - t_in - 0.05)/0.45)
        return y + 0.03*math.sin(2*math.pi*1.6*(t - t_in - 0.5))*suave((t - t_in - 0.33)/0.3)
    y0 = alto_encierro(t_out - 1e-6, t_in, t_out, sube)
    u = t - t_out; y = y0 - 0.5*9.8*u*u
    if y > 0: return y
    tc = math.sqrt(2*y0/9.8); v = 9.8*tc*0.25; u2 = u - tc
    return max(0.0, v*u2 - 0.5*9.8*u2*u2)

def radio_encierro(t, t_in, t_out, r0=0.002):
    """Radio de la burbuja que encierra: crece (desde r0), se asienta, se hincha y revienta."""
    if t < t_in: return 0.002
    if t < t_in + 0.15: return max(0.002, r0 + (R_PRISION*1.12 - r0)*sale((t - t_in)/0.15))
    if t < t_in + 0.35: return R_PRISION*(1.12 - 0.12*suave((t - t_in - 0.15)/0.2))
    if t < t_out - 0.08: return R_PRISION
    if t < t_out: return R_PRISION*(1 + 0.14*suave((t - (t_out - 0.08))/0.08))
    return 0.002

def gato_encerrado(bl, t, t_in, t_out, t_fin_clip):
    """Pose del objetivo de prueba (Blanco) encerrado: sube, forcejea, cae y se aplasta al tocar el suelo."""
    tc = min(t, t_fin_clip)
    p = muestrear(bl['translation'], tc); p[1] += alto_encierro(t, t_in, t_out)
    q = muestrear(bl['rotation'], tc)
    if t_in + 0.13 < t < t_out:
        f = suave((t - t_in - 0.13)/0.3)*(1 - suave((t - (t_out - 0.1))/0.1))
        q = q_mul(q, q_eje([0, 0, 1], math.radians(9)*f*math.sin(2*math.pi*1.3*t)))
        q = q_mul(q, q_eje([1, 0, 0], math.radians(6)*f*math.sin(2*math.pi*0.9*t + 1)))
        q = q_mul(q, q_eje([0, 1, 0], math.radians(25)*f*math.sin(2*math.pi*0.35*(t - t_in - 0.13))))
    s = muestrear(bl['scale'], tc)
    u = t - (t_out + T_CAE)
    if 0 <= u < 0.18:
        k = math.sin(math.pi*u/0.18)*0.12
        s = s*np.array([1 + k*0.6, 1 - k, 1 + k*0.6])
    return p, q, s

NOMBRE_ORBE = 'Burbuja_abisal'
NOMBRE_RAYO = 'Canon_de_marea'
# ---------------------------------------------------------------- kit nuevo (21 dic 2026, tarde)
# Garrazo: ataque básico cuerpo a cuerpo, un zarpazo con cada mano (el juego alterna derecho e izquierdo).
NOMBRE_GARRA = {'D': 'Garrazo_derecho', 'I': 'Garrazo_izquierdo'}
T_GARRA = 1.0
T_GOLPE_GARRA = 0.47       # las garras pasan por delante: ahí pega
ALCANCE_GARRA = 1.35       # distancia entre centros a la que pega
# palma de la mano que golpea (zarpazo derecho; el izquierdo es el espejo en x), en el espacio del espectro
PALMA_GOLPE = [(0.0, None), (0.10, (-0.58, 0.7, 0.26)), (0.30, (-0.78, 1.42, 0.12)), (0.36, (-0.80, 1.48, 0.14)),
               (0.42, (-0.6, 1.1, 0.6)), (0.47, (-0.08, 0.64, 0.95)), (0.56, (0.18, 0.44, 0.74)), (0.68, (0.12, 0.46, 0.62)),
               (1.0, None)]
PALMA_OTRA = [(0.0, None), (0.30, (0.56, 0.74, 0.5)), (0.36, (0.56, 0.76, 0.5)), (0.47, (0.66, 0.52, -0.02)), (0.62, (0.66, 0.5, 0.0)),
              (1.0, None)]
VUELO_GARRA = [(0.0, (0, 0, 0)), (0.10, (0, 0.02, -0.02)), (0.33, (0.04, 0.05, -0.08)), (0.38, (0.04, 0.05, -0.08)),
               (0.47, (-0.03, -0.04, 0.17)), (0.56, (-0.04, -0.05, 0.2)), (0.68, (-0.03, -0.04, 0.16)), (1.0, (0, 0, 0))]
GIRO_GARRA = [(0.0, 0.0), (0.10, -8.0), (0.33, -28.0), (0.38, -30.0), (0.47, 16.0), (0.56, 30.0), (0.68, 24.0), (1.0, 0.0)]
INCL_GARRA = [(0.0, 0.0), (0.10, -3.0), (0.33, -8.0), (0.38, -8.0), (0.47, 14.0), (0.56, 17.0), (0.68, 12.0), (1.0, 0.0)]
GOLPE_GARRA = (-0.06, 0.6, 1.05)   # dónde pega (zarpazo derecho; el izquierdo, espejo)

# Reflujo: cuando está en peligro se deshace en agua y se vuelve a formar desde otro charco, lejos.
NOMBRE_REFLUJO = 'Reflujo'
T_REFLUJO = 1.8
T_FUNDE = (0.12, 0.50)     # se derrite en un charco
T_DESAPARECE = 0.52
T_SALTO = 0.62             # aquí el juego lo lleva al otro charco (no se ve: ningún charco está a la vista)
T_FORMA = (0.90, 1.22)     # sube del charco nuevo
DISTANCIA_REFLUJO = 4.5    # cuánto se aleja del enemigo más cercano

# Cúpula de marea: cuando lo rodean varios enemigos, una cúpula de agua lo protege; al final revienta y los empuja.
NOMBRE_CUPULA = 'Cupula_de_marea'
T_CUPULA = 6.0
R_CUPULA = 1.08            # radio (lo trae la malla; la escala del nodo va de 0 a 1)
H_CUPULA = 0.98            # altura del centro: la cúpula apenas toca el suelo
T_CRECE_C = (0.25, 0.62)
T_HINCHA_C = 4.55          # se hincha antes de reventar
T_REVIENTA_C = 4.85
T_SE_VA_C = 4.93           # termina de reventar
EMPUJE_CUPULA = 1.9        # cuánto retroceden los que la rodean
ALCANCE_CUPULA = 3.0
T_VUELO_C = 0.5            # lo que tardan en caer los empujados
# demostración: tres gatos alrededor (ángulo desde el frente del espectro) que le pegan a la cúpula
ASEDIO = [45.0, 165.0, 285.0]
GOLPES_CUPULA = [(0, 1.05), (1, 1.55), (2, 2.0), (0, 2.6), (2, 3.15), (1, 3.55), (0, 4.0)]
ALTO_GOLPE_C = 0.5
DIST_ASEDIO = 1.48         # del centro del gato al centro del espectro, esperando
DIST_CONTACTO = 1.21       # al pegarle a la cúpula
# brazos de la cúpula (palma derecha; la izquierda es el espejo): se juntan, se abren, sostienen, se juntan y empujan
PALMA_CUPULA = [(0.0, None), (0.28, (-0.22, 0.92, 0.42)), (0.62, (-0.82, 1.08, 0.14)), (T_HINCHA_C, (-0.8, 1.06, 0.16)),
                (T_REVIENTA_C - 0.04, (-0.24, 0.95, 0.4)), (T_REVIENTA_C + 0.08, (-0.9, 1.0, 0.42)), (5.25, (-0.8, 0.95, 0.4)),
                (T_CUPULA - 0.15, None), (T_CUPULA, None)]
VUELO_CUPULA = [(0.0, (0, 0, 0)), (0.28, (0, -0.04, 0)), (0.62, (0, 0.08, 0)), (T_HINCHA_C, (0, 0.08, 0)),
                (T_REVIENTA_C - 0.04, (0, -0.03, -0.04)), (T_REVIENTA_C + 0.08, (0, 0.12, 0.03)), (5.3, (0, 0.05, 0)), (T_CUPULA, (0, 0, 0))]
INCL_CUPULA = [(0.0, 0.0), (0.28, 8.0), (0.62, -8.0), (T_HINCHA_C, -6.0), (T_REVIENTA_C - 0.04, 12.0), (T_REVIENTA_C + 0.08, -12.0),
               (5.3, -4.0), (T_CUPULA, 0.0)]

# Cuándo usa cada cosa (lo hará la IA del monstruo en el juego; valores propuestos)
IA = {
    'Garrazo': dict(alcance=ALCANCE_GARRA, cada=1.2, alterna=[NOMBRE_GARRA['D'], NOMBRE_GARRA['I']], golpe=T_GOLPE_GARRA),
    'Reflujo': dict(enemigo_cerca=1.8, segundos_cerca=1.0, vida=[0.5, 0.25], golpe_fuerte=0.15, distancia=DISTANCIA_REFLUJO,
                    espera=9.0, invulnerable=(0.35, 1.05), salto=T_SALTO),
    'Cupula_de_marea': dict(enemigos=3, radio=3.5, protege=(0.55, T_REVIENTA_C), revienta=T_REVIENTA_C, empuje=EMPUJE_CUPULA,
                            alcance=ALCANCE_CUPULA, espera=18.0),
}

# Movimiento mientras ataca (lo aplica el código del juego): factor de la velocidad normal del espectro.
# Pedido del usuario: mientras carga la burbuja abisal se mueve más lento; con el cañón de marea se mueve a su
# velocidad normal mientras carga y dispara. Puede ir hacia atrás, adelante o a los lados (por ejemplo, retroceder si
# el oponente se le acerca), siempre mirando al oponente: la burbuja se lanza hacia donde está y el chorro lo sigue.
MOVIMIENTO = {
    NOMBRE_ORBE: [(0.0, 0.3, 1.0), (0.3, 2.42, 0.5), (2.42, T_ORBE_FIN, 1.0)],      # (desde, hasta, factor)
    NOMBRE_RAYO: [(0.0, 5.6, 1.0)],
    NOMBRE_GARRA['D']: [(0.0, T_GARRA, 0.0)], NOMBRE_GARRA['I']: [(0.0, T_GARRA, 0.0)],      # se queda en el lugar
    NOMBRE_REFLUJO: [(0.0, T_REFLUJO, 0.0)],
    NOMBRE_CUPULA: [(0.0, T_CUPULA, 0.0)],
}


class Anexo:
    """Agrega datos al final del binario del GLB y escribe el archivo."""
    def __init__(self, j, b):
        self.j = j; self.b = bytearray(b)

    def acc(self, arr, tipo, comp=5126, target=None, minmax=False):
        dt = {5126: np.float32, 5123: np.uint16, 5125: np.uint32}[comp]
        arr = np.ascontiguousarray(np.asarray(arr).astype(dt))
        while len(self.b) % 4: self.b.append(0)
        off = len(self.b); self.b += arr.tobytes()
        v = {'buffer': 0, 'byteOffset': off, 'byteLength': arr.nbytes}
        if target: v['target'] = target
        self.j['bufferViews'].append(v)
        a = {'bufferView': len(self.j['bufferViews']) - 1, 'componentType': comp, 'count': int(arr.shape[0]), 'type': tipo}
        if minmax:
            r = arr.reshape(arr.shape[0], -1)
            a['min'] = [float(x) for x in r.min(0)]; a['max'] = [float(x) for x in r.max(0)]
        self.j['accessors'].append(a); return len(self.j['accessors']) - 1

    def primitiva(self, P, N, I, mat):
        comp = 5123 if len(P) < 65536 else 5125
        return {'attributes': {'POSITION': self.acc(P, 'VEC3', 5126, 34962, True), 'NORMAL': self.acc(N, 'VEC3', 5126, 34962)},
                'indices': self.acc(np.asarray(I).reshape(-1), 'SCALAR', comp, 34963), 'material': mat, 'mode': 4}

    def guardar(self, ruta):
        while len(self.b) % 4: self.b.append(0)
        self.j['buffers'] = [{'byteLength': len(self.b)}]
        js = json.dumps(self.j, separators=(',', ':')).encode()
        while len(js) % 4: js += b' '
        with open(ruta, 'wb') as f:
            f.write(struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(self.b)))
            f.write(struct.pack('<II', len(js), 0x4E4F534A)); f.write(js)
            f.write(struct.pack('<II', len(self.b), 0x004E4942)); f.write(bytes(self.b))


# ------------------------------------------------------------------ mallas lisas
def esfera_lisa(r=1.0, nu=36, nv=18):
    P, N, I = [], [], []
    for i in range(nv + 1):
        th = math.pi*i/nv
        for k in range(nu + 1):
            ph = 2*math.pi*k/nu
            n = [math.sin(th)*math.cos(ph), math.cos(th), math.sin(th)*math.sin(ph)]
            P.append([r*x for x in n]); N.append(n)
    for i in range(nv):
        for k in range(nu):
            a = i*(nu + 1) + k; c = a + nu + 1
            I += [a, a + 1, c, a + 1, c + 1, c]
    return np.array(P), np.array(N), np.array(I)

def cilindro(r=1.0, nu=28, nv=16):
    """Tubo abierto a lo largo de +Y, de 0 a 1."""
    P, N, I = [], [], []
    for i in range(nv + 1):
        y = i/nv
        for k in range(nu + 1):
            ph = 2*math.pi*k/nu
            P.append([r*math.cos(ph), y, r*math.sin(ph)]); N.append([math.cos(ph), 0, math.sin(ph)])
    for i in range(nv):
        for k in range(nu):
            a = i*(nu + 1) + k; c = a + nu + 1
            I += [a, c, a + 1, a + 1, c, c + 1]
    return np.array(P), np.array(N), np.array(I)


def cono(nu=18, nv=10, onda=0.0, semilla=0):
    """Púa de agua: cono a lo largo de +Y (base r=1 en y=0, punta en y=1), con el borde un poco ondulado."""
    rg = np.random.default_rng(semilla); fase = rg.uniform(0, 6.28, 3)
    P, N, I = [], [], []
    for i in range(nv + 1):
        y = i/nv; r = (1 - y)**0.9
        for k in range(nu + 1):
            ph = 2*math.pi*k/nu
            rr = r*(1 + onda*math.sin(3*ph + fase[0] + 6*y)*(1 - y))
            P.append([rr*math.cos(ph + 0.6*y), y, rr*math.sin(ph + 0.6*y)])
            n = np.array([math.cos(ph + 0.6*y), 0.9, math.sin(ph + 0.6*y)]); N.append(n/np.linalg.norm(n))
    for i in range(nv):
        for k in range(nu):
            a = i*(nu + 1) + k; c = a + nu + 1
            I += [a, c, a + 1, a + 1, c, c + 1]
    return np.array(P), np.array(N), np.array(I)

def trs(t, q, s):
    M = np.eye(4); x, y, z, w = q
    R = np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])
    M[:3, :3] = R*np.asarray(s, float); M[:3, 3] = t; return M

def q_de_m(R):
    """Cuaternión (x, y, z, w) de una matriz de giro."""
    tr = R[0, 0] + R[1, 1] + R[2, 2]
    if tr > 0:
        s = math.sqrt(tr + 1.0)*2; return np.array([(R[2, 1] - R[1, 2])/s, (R[0, 2] - R[2, 0])/s, (R[1, 0] - R[0, 1])/s, 0.25*s])
    i = int(np.argmax([R[0, 0], R[1, 1], R[2, 2]]))
    if i == 0:
        s = math.sqrt(1 + R[0, 0] - R[1, 1] - R[2, 2])*2; return np.array([0.25*s, (R[0, 1] + R[1, 0])/s, (R[0, 2] + R[2, 0])/s, (R[2, 1] - R[1, 2])/s])
    if i == 1:
        s = math.sqrt(1 + R[1, 1] - R[0, 0] - R[2, 2])*2; return np.array([(R[0, 1] + R[1, 0])/s, 0.25*s, (R[1, 2] + R[2, 1])/s, (R[0, 2] - R[2, 0])/s])
    s = math.sqrt(1 + R[2, 2] - R[0, 0] - R[1, 1])*2; return np.array([(R[0, 2] + R[2, 0])/s, (R[1, 2] + R[2, 1])/s, 0.25*s, (R[1, 0] - R[0, 1])/s])

def arco(a, b):
    """Giro más corto que lleva la dirección a a la dirección b (cuaternión)."""
    a = a/np.linalg.norm(a); b = b/np.linalg.norm(b); c = float(np.dot(a, b))
    if c > 0.99999: return np.array([0, 0, 0, 1.0])
    eje = np.cross(a, b); n = np.linalg.norm(eje)
    if n < 1e-8: return np.array([1.0, 0, 0, 0])
    return q_eje(eje, math.atan2(n, c))

def q_a_m(q):
    return trs(np.zeros(3), q, (1, 1, 1))[:3, :3]

# ------------------------------------------------------------------ cuaterniones y curvas
def q_mul(a, b):
    x1, y1, z1, w1 = a; x2, y2, z2, w2 = b
    return np.array([w1*x2 + x1*w2 + y1*z2 - z1*y2, w1*y2 - x1*z2 + y1*w2 + z1*x2, w1*z2 + x1*y2 - y1*x2 + z1*w2, w1*w2 - x1*x2 - y1*y2 - z1*z2])

def q_eje(eje, ang):
    eje = np.asarray(eje, float); eje = eje/np.linalg.norm(eje); s = math.sin(ang/2)
    return np.array([eje[0]*s, eje[1]*s, eje[2]*s, math.cos(ang/2)])

def q_de_y_a(d):
    """Giro que lleva +Y a la dirección d."""
    y = np.array([0.0, 1.0, 0.0]); d = d/np.linalg.norm(d)
    c = float(np.dot(y, d))
    if c > 0.9999: return np.array([0, 0, 0, 1.0])
    eje = np.cross(y, d); return q_eje(eje, math.acos(max(-1.0, min(1.0, c))))

def suave(u):
    u = min(1.0, max(0.0, u)); return u*u*(3 - 2*u)

def sale(u):
    u = min(1.0, max(0.0, u)); return 1 - (1 - u)**3

def tramo(t, puntos):
    ts = [p[0] for p in puntos]; vs = [p[1] for p in puntos]
    return float(np.interp(t, ts, vs))

def curva(claves, t):
    """Interpola claves [(t, valor), ...] con tangentes suaves (Hermite); valor escalar o vector."""
    ts = [c[0] for c in claves]; vs = [np.asarray(c[1], float) for c in claves]
    if t <= ts[0]: return vs[0].copy()
    if t >= ts[-1]: return vs[-1].copy()
    i = int(np.searchsorted(ts, t, side='right')) - 1
    h = ts[i + 1] - ts[i]; u = (t - ts[i])/h
    def tang(k):
        if k == 0 or k == len(ts) - 1: return vs[k]*0
        return (vs[k + 1] - vs[k - 1])/(ts[k + 1] - ts[k - 1])
    m0, m1 = tang(i)*h, tang(i + 1)*h
    u2, u3 = u*u, u*u*u
    return (2*u3 - 3*u2 + 1)*vs[i] + (u3 - 2*u2 + u)*m0 + (-2*u3 + 3*u2)*vs[i + 1] + (u3 - u2)*m1

def ik_brazo(p, qD0, tD1, qD1, tDP, qDP, sDP, c_palma, T, estira_max=1.2, giro=0.0):
    """Brazo de dos tramos en local del pecho (hombro p = origen de D0, codo = origen de D1): dobla el codo y gira el
    hombro para que el centro de la palma llegue a T; si no alcanza, el brazo se estira un poco (es un espectro).
    Devuelve (giro D0, posición D1, giro D1, posición palma, giro palma)."""
    p = np.asarray(p, float); e = np.asarray(tD1, float); tDP = np.asarray(tDP, float)
    off_p = q_a_m(qDP) @ (np.asarray(sDP, float)*c_palma)
    a = p - e; bb = tDP + off_p - e
    L1 = float(np.linalg.norm(a)); L2 = float(np.linalg.norm(bb))
    dT = float(np.linalg.norm(T - p))
    k = 1.0
    if dT > (L1 + L2)*0.96: k = min(estira_max, dT/((L1 + L2)*0.96))
    L1k, L2k = L1*k, L2*k
    d = min(dT, (L1k + L2k)*0.96); d = max(d, abs(L1k - L2k) + 0.03)
    phi = math.acos(float(np.clip((L1k**2 + L2k**2 - d*d)/(2*L1k*L2k), -1, 1)))
    phi0 = math.acos(float(np.clip(np.dot(a, bb)/(L1*L2), -1, 1)))
    n = np.cross(a, bb)
    if np.linalg.norm(n) < 1e-6: n = np.cross(a, [0, 0, 1.0])
    qE = q_eje(n, phi - phi0); RE = q_a_m(qE)
    e2 = p + k*(e - p)
    tDP2 = e2 + RE @ (k*(tDP - e))
    qS = arco(tDP2 + RE @ off_p - p, T - p)
    if giro: qS = q_mul(q_eje(T - p, giro), qS)
    RS = q_a_m(qS)
    return (q_mul(qS, qD0), p + RS @ (e2 - p), q_mul(qS, q_mul(qE, qD1)), p + RS @ (tDP2 - p), q_mul(qS, q_mul(qE, qDP)))


# ------------------------------------------------------------------ animaciones
def canales(j, b, an):
    out = []
    for ch in an['channels']:
        s = an['samplers'][ch['sampler']]
        T = np.asarray(glb.acc(j, b, s['input']), float).reshape(-1)
        V = np.asarray(glb.acc(j, b, s['output']), float).reshape(len(T), -1)
        out.append(dict(nodo=ch['target']['node'], path=ch['target']['path'], T=T, V=V, interp=s.get('interpolation', 'LINEAR')))
    return out

def muestrear(c, t):
    T, V = c['T'], c['V']
    if c['interp'] == 'STEP':
        k = int(np.clip(np.searchsorted(T, t, side='right') - 1, 0, len(T) - 1)); return V[k].copy()
    k = int(np.searchsorted(T, t, side='right')) - 1
    if k < 0: return V[0].copy()
    if k >= len(T) - 1: return V[-1].copy()
    f = (t - T[k])/(T[k + 1] - T[k])
    if c['path'] == 'rotation':
        a, bq = V[k], V[k + 1].copy()
        if np.dot(a, bq) < 0: bq = -bq
        q = a*(1 - f) + bq*f; return q/np.linalg.norm(q)
    return V[k] + f*(V[k + 1] - V[k])

def escribir(ax, nombre, lista):
    an = {'name': nombre, 'channels': [], 'samplers': []}
    for c in lista:
        T = np.asarray(c['T'], np.float32); V = np.asarray(c['V'], np.float32)
        if c['path'] == 'rotation':      # mismo hemisferio, sin saltos
            V = V.copy()
            for k in range(1, len(V)):
                if np.dot(V[k], V[k - 1]) < 0: V[k] = -V[k]
        tipo = {'translation': 'VEC3', 'rotation': 'VEC4', 'scale': 'VEC3'}[c['path']]
        si = len(an['samplers'])
        an['samplers'].append({'input': ax.acc(T, 'SCALAR', minmax=True), 'output': ax.acc(V, tipo), 'interpolation': c['interp']})
        an['channels'].append({'sampler': si, 'target': {'node': c['nodo'], 'path': c['path']}})
    return an


def construir(entrada, salida):
    j, b = glb.leer(entrada)
    ax = Anexo(j, b)
    nombres = [n['name'] for n in j['nodes']]
    idx = {n: i for i, n in enumerate(nombres)}
    raiz = j['scenes'][0]['nodes'][0]
    demo = 'Blanco' in idx
    esc = Escena(entrada)           # poses del v4 (mismos clips del original) para medir manos

    # --- materiales nuevos
    def material(nombre, base, emis, fuerza, alfa=True, rug=0.08):
        m = {'name': nombre, 'pbrMetallicRoughness': {'baseColorFactor': list(base), 'metallicFactor': 0.0, 'roughnessFactor': rug},
             'emissiveFactor': list(emis), 'extensions': {'KHR_materials_emissive_strength': {'emissiveStrength': fuerza}}, 'doubleSided': True}
        if alfa: m['alphaMode'] = 'BLEND'
        j['materials'].append(m); return len(j['materials']) - 1
    m_burbuja = material('Burbuja', (0.55, 0.88, 1.0, 0.14), (0.1, 0.42, 0.62), 0.55)
    m_chorro = material('AguaChorro', (0.1, 0.48, 1.0, 0.42), (0.04, 0.4, 0.9), 1.2)
    m_nucleo = material('NucleoChorro', (0.75, 0.96, 1.0, 1.0), (0.55, 0.9, 1.0), 3.2, alfa=False)
    m_cupula = material('Cupula', (0.5, 0.86, 1.0, 0.16), (0.08, 0.38, 0.62), 0.6)

    # --- mallas nuevas
    def malla(nombre, prims):
        j['meshes'].append({'name': nombre, 'primitives': prims}); return len(j['meshes']) - 1
    me_burbuja = malla('Burbuja', [ax.primitiva(*esfera_lisa(1.0), m_burbuja)])
    P, N, I = cilindro(1.0); P2, N2, I2 = cilindro(0.42)
    me_chorro = malla('Chorro', [ax.primitiva(P, N, I, m_chorro), ax.primitiva(P2, N2, I2, m_nucleo)])
    P3, N3, I3 = esfera_lisa(0.45, 20, 10)
    me_carga = malla('CargaAgua', [ax.primitiva(*esfera_lisa(1.0), m_burbuja), ax.primitiva(P3, N3, I3, m_nucleo)])

    # --- nodos nuevos (escondidos en reposo, como los efectos del original)
    def nodo(nombre, padre, mesh=None, t=(0, 0, 0), s=(0.002, 0.002, 0.002)):
        n = {'name': nombre, 'translation': [float(x) for x in t], 'scale': [float(x) for x in s]}
        if mesh is not None: n['mesh'] = mesh
        j['nodes'].append(n); i = len(j['nodes']) - 1
        j['nodes'][padre].setdefault('children', []).append(i); return i
    n_burbuja = nodo('Burbuja', raiz, me_burbuja, (0, R_PRISION*0.8, 0.94))
    n_carga = nodo('CargaAgua', raiz, me_carga, (0, 0.9, 0.7))
    n_chorro = nodo('Chorro', raiz, None, (0, 0.9, 0.7))
    n_malla = nodo('ChorroMalla', n_chorro, me_chorro, (0, 0, 0), (GROSOR, LARGO, GROSOR))
    n_punta = nodo('ChorroPunta', n_chorro, None, (0, LARGO, 0), (1, 1, 1))
    me_cupula = malla('Cupula', [ax.primitiva(*esfera_lisa(R_CUPULA, 48, 24), m_cupula)])
    n_cupula = nodo('Cupula', raiz, me_cupula, (0, H_CUPULA, 0))
    n_onda = []
    dy_ = ALTO_GOLPE_C - H_CUPULA; rh_ = math.sqrt(R_CUPULA**2 - dy_*dy_)
    for k, ang in enumerate(ASEDIO):           # donde pega cada gato de la demostración (eje Y = hacia afuera)
        a_ = math.radians(ang); pc = np.array([rh_*math.sin(a_), dy_, rh_*math.cos(a_)])
        i_ = nodo(f'OndaCupula{k}', n_cupula, None, pc)
        j['nodes'][i_]['rotation'] = [float(x) for x in q_de_y_a(pc/np.linalg.norm(pc))]
        n_onda.append(i_)
    n_golpe = nodo('GolpeGarra', raiz, None, GOLPE_GARRA)
    if demo:        # más gatos para la demostración de la cúpula (el video los mueve)
        nb = j['nodes'][idx['Blanco']]; assert 'mesh' in nb and not nb.get('children')
        for k in (1, 2): nodo(f'Blanco{k}', raiz, nb['mesh'], nb.get('translation', (0, 0, 0)))
    # el orbe ahora es la burbuja (radio 1: la escala del nodo es el radio)
    j['nodes'][idx['Orbe']]['mesh'] = me_burbuja
    # el agua ya no drena: sin mallas en canales, focos y flujos
    for nm, i in idx.items():
        if nm.startswith(('Canal', 'Foco', 'Flujo')): j['nodes'][i].pop('mesh', None)

    anims = {a['name']: k for k, a in enumerate(j['animations'])}
    tiempos = lambda d: np.round(np.arange(0, d + 1e-9, 1.0/FPS), 6)

    idl = {(c['nodo'], c['path']): c for c in canales(j, b, j['animations'][anims['Idle_loop']])}
    quieto = lambda nm: nm in ('Orbe', 'Escarcha', 'Choque', 'Blanco') or nm.startswith(('Canal', 'Foco', 'Flujo'))
    DUR_IDLE = float(max(c['T'][-1] for c in idl.values()))
    def si(i, path, t):
        """Valor de la espera (Idle_loop en bucle) o el de reposo si la espera no mueve ese canal."""
        c = idl.get((i, path))
        if c is None:
            n_ = j['nodes'][i]
            return np.array(n_.get(path, [0, 0, 0] if path == 'translation' else ([0, 0, 0, 1] if path == 'rotation' else [1, 1, 1])), float)
        return muestrear(c, t % DUR_IDLE)
    def base_espera(T, propios):
        """Los canales de la espera durante T segundos (con sus mismas claves), menos los que el clip hace él."""
        out = []
        for (i, path), c in idl.items():
            if (i, path) in propios: continue
            ts = {0.0, round(T, 6)}; kk = 0
            while kk*DUR_IDLE <= T + 1e-9:
                for tau in c['T']:
                    x = float(tau) + kk*DUR_IDLE
                    if x <= T + 1e-9: ts.add(round(x, 6))
                kk += 1
            ts = np.array(sorted(ts))
            out.append(dict(nodo=i, path=path, T=ts, V=np.array([muestrear(c, x % DUR_IDLE) for x in ts]), interp=c['interp']))
        return out
    iV, iP = idx['Vuelo'], idx['Pecho']
    brazo = {l: (idx[f'{l}0'], idx[f'{l}1'], idx[f'{l}Palma']) for l in 'DI'}
    c_palma = {l: np.concatenate([q[0] for q in esc.prims[j['nodes'][idx[f'{l}Palma']]['mesh']]]).mean(0) for l in 'DI'}
    def pecho_espera(t):
        return trs(si(iV, 'translation', t), si(iV, 'rotation', t), si(iV, 'scale', t)) @ trs(si(iP, 'translation', t), si(iP, 'rotation', t), si(iP, 'scale', t))
    def palma_mundo(l, t):
        """Centro de la palma en el espacio del espectro, con la espera."""
        i2 = brazo[l][2]
        return (pecho_espera(t) @ trs(si(i2, 'translation', t), si(i2, 'rotation', t), si(i2, 'scale', t)) @ np.append(c_palma[l], 1))[:3]
    def mover_brazo(l, t, M_P, T_mundo, giro=0.0, estira_max=1.2):
        i0_, i1_, i2_ = brazo[l]
        Tl = (np.linalg.inv(M_P) @ np.append(T_mundo, 1))[:3]
        return ik_brazo(si(i0_, 'translation', t), si(i0_, 'rotation', t), si(i1_, 'translation', t), si(i1_, 'rotation', t),
                        si(i2_, 'translation', t), si(i2_, 'rotation', t), si(i2_, 'scale', t), c_palma[l], Tl, estira_max, giro)
    def propios_brazos(lados):
        out = set()
        for l in lados:
            i0_, i1_, i2_ = brazo[l]
            out |= {(i0_, 'rotation'), (i1_, 'translation'), (i1_, 'rotation'), (i2_, 'translation'), (i2_, 'rotation')}
        return out
    def canales_brazos(tt, res):
        out = []
        for l, filas in res.items():
            i0_, i1_, i2_ = brazo[l]
            for k, (nd, path) in enumerate(((i0_, 'rotation'), (i1_, 'translation'), (i1_, 'rotation'), (i2_, 'translation'), (i2_, 'rotation'))):
                out.append(dict(nodo=nd, path=path, T=tt, V=np.array([f[k] for f in filas]), interp='LINEAR'))
        return out
    def cuerpo(tt, vuelo_k, giro_k, incl_k, brazos_k):
        """Vuelo (desplazado), pecho (girado e inclinado) y brazos (a las palmas pedidas) sobre la espera."""
        trv, qps, res = [], [], {l: [] for l in brazos_k}
        for t in tt:
            tV = si(iV, 'translation', t) + curva(vuelo_k, t)
            yaw = math.radians(float(curva(giro_k, t))); inc = math.radians(float(curva(incl_k, t)))
            qP = q_mul(si(iP, 'rotation', t), q_mul(q_eje([0, 1, 0], yaw), q_eje([1, 0, 0], inc)))
            M_P = trs(tV, si(iV, 'rotation', t), si(iV, 'scale', t)) @ trs(si(iP, 'translation', t), qP, si(iP, 'scale', t))
            trv.append(tV); qps.append(qP)
            for l, fk in brazos_k.items(): res[l].append(mover_brazo(l, t, M_P, fk(t)))
        return ([dict(nodo=iV, path='translation', T=tt, V=np.array(trv), interp='LINEAR'),
                 dict(nodo=iP, path='rotation', T=tt, V=np.array(qps), interp='LINEAR')] + canales_brazos(tt, res))

    # ================================================================ GARRAZO (ataque básico): derecho e izquierdo
    def clip_garrazo(l):
        sg = 1.0 if l == 'D' else -1.0            # la mano izquierda es el espejo en x
        otro = 'I' if l == 'D' else 'D'
        X = np.array([sg, 1.0, 1.0])
        tt = tiempos(T_GARRA)
        kg = [(tk, palma_mundo(l, tk) if v is None else np.array(v)*X) for tk, v in PALMA_GOLPE]
        ko = [(tk, palma_mundo(otro, tk) if v is None else np.array(v)*X) for tk, v in PALMA_OTRA]
        nuevos = base_espera(T_GARRA, {(iV, 'translation'), (iP, 'rotation')} | propios_brazos('DI'))
        nuevos += cuerpo(tt, [(tk, np.array(v)*X) for tk, v in VUELO_GARRA], [(tk, sg*v) for tk, v in GIRO_GARRA], INCL_GARRA,
                         {l: lambda t: curva(kg, t), otro: lambda t: curva(ko, t)})
        g = np.array(GOLPE_GARRA)*X
        nuevos += [dict(nodo=n_golpe, path='translation', T=np.array([0.0, T_GARRA]), V=np.array([g, g]), interp='LINEAR'),
                   dict(nodo=n_golpe, path='scale', T=np.array([0.0, T_GOLPE_GARRA, T_GOLPE_GARRA + 0.08]),
                        V=np.array([[0.002]*3, [1.0]*3, [0.002]*3]), interp='STEP')]
        return escribir(ax, NOMBRE_GARRA[l], nuevos)
    j['animations'][anims['Toque_de_la_muerte']] = clip_garrazo('D')
    extra = [clip_garrazo('I')]

    # ================================================================ REFLUJO: se deshace en agua y sale de otro charco
    def clip_reflujo():
        tt = tiempos(T_REFLUJO); iS = idx['Suelo']
        def sy_(t):
            if t < T_FUNDE[0]: return 1.0 + 0.05*math.sin(math.pi*t/T_FUNDE[0])
            if t < T_FUNDE[1]: return 1.0 - 0.92*((t - T_FUNDE[0])/(T_FUNDE[1] - T_FUNDE[0]))**1.6
            if t < T_DESAPARECE: return 0.08
            if t < T_FORMA[0]: return None
            if t < T_FORMA[1]: return 0.08 + 1.04*sale((t - T_FORMA[0])/(T_FORMA[1] - T_FORMA[0]))
            if t < 1.42: return 1.12 - 0.17*suave((t - T_FORMA[1])/0.2)
            if t < 1.6: return 0.95 + 0.05*suave((t - 1.42)/0.18)
            return 1.0
        def sxz_(t):          # se encoge hacia el charco (no se aplana como un bicho) y vuelve a crecer al formarse
            if t < T_FUNDE[0]: return 1.0 - 0.02*math.sin(math.pi*t/T_FUNDE[0])
            if t < T_DESAPARECE: return 1.0 - 0.55*min(1.0, (t - T_FUNDE[0])/(T_FUNDE[1] - T_FUNDE[0]))**1.3
            if t < T_FORMA[1]: return 0.45 + 0.47*sale((t - T_FORMA[0])/(T_FORMA[1] - T_FORMA[0]))
            if t < 1.42: return 0.92 + 0.1*suave((t - T_FORMA[1])/0.2)
            if t < 1.6: return 1.02 - 0.02*suave((t - 1.42)/0.18)
            return 1.0
        def giro_(t):
            if t < T_FUNDE[0]: return 0.0
            if t < T_DESAPARECE: return math.radians(55)*suave((t - T_FUNDE[0])/(T_DESAPARECE - T_FUNDE[0]))
            if t < T_FORMA[0]: return math.radians(-55)
            return math.radians(-55)*(1 - suave((t - T_FORMA[0])/0.55))
        def charco_(t):
            if t < T_FUNDE[0]: return 1.0
            if t < T_FUNDE[1]: return 1.0 + 0.5*suave((t - T_FUNDE[0])/(T_FUNDE[1] - T_FUNDE[0]))
            if t < 0.57: return 1.5
            if t < T_SALTO + 0.02: return 0.002
            if t < 0.88: return max(0.002, 1.55*sale((t - T_SALTO - 0.02)/(0.88 - T_SALTO - 0.02)))
            if t < 1.2: return 1.55
            if t < 1.7: return 1.55 - 0.55*suave((t - 1.2)/0.5)
            return 1.0
        trv, rov, scv, scs = [], [], [], []
        for t in tt:
            p = si(iV, 'translation', t).copy(); s_ = si(iV, 'scale', t); sy = sy_(t)
            if sy is None:
                scv.append([0.002]*3); p[1] = 0.05
            else:
                sxz = sxz_(t)
                scv.append(list(s_*np.array([sxz, sy, sxz])))
                p[1] = p[1]*sy + 0.025*(1 - sy) if sy <= 1 else p[1] + 0.1*(sy - 1)
            trv.append(p); rov.append(q_mul(q_eje([0, 1, 0], giro_(t)), si(iV, 'rotation', t)))
            c = charco_(t); scs.append([c, 1.0, c])
        nuevos = base_espera(T_REFLUJO, {(iV, 'translation'), (iV, 'rotation'), (iV, 'scale')})
        nuevos += [dict(nodo=iV, path='translation', T=tt, V=np.array(trv), interp='LINEAR'),
                   dict(nodo=iV, path='rotation', T=tt, V=np.array(rov), interp='LINEAR'),
                   dict(nodo=iV, path='scale', T=tt, V=np.array(scv), interp='LINEAR'),
                   dict(nodo=iS, path='scale', T=tt, V=np.array(scs), interp='LINEAR')]
        return escribir(ax, NOMBRE_REFLUJO, nuevos)
    extra.append(clip_reflujo())

    # ================================================================ CÚPULA DE MAREA: lo protege y al final revienta
    def clip_cupula():
        tt = tiempos(T_CUPULA)
        def esc_c(t):
            if t < T_CRECE_C[0]: return 0.002
            if t < T_CRECE_C[1]: return max(0.002, 1.08*sale((t - T_CRECE_C[0])/(T_CRECE_C[1] - T_CRECE_C[0])))
            if t < 0.78: return 1.08 - 0.08*suave((t - T_CRECE_C[1])/0.16)
            if t < T_HINCHA_C: return 1.0 + 0.015*math.sin(2*math.pi*1.3*(t - 0.78))*(1 - suave((t - (T_HINCHA_C - 0.3))/0.3))
            if t < T_REVIENTA_C:
                u = (t - T_HINCHA_C)/(T_REVIENTA_C - T_HINCHA_C); return 1.0 + 0.12*u*u + 0.02*math.sin(2*math.pi*9*t)*u
            if t < T_SE_VA_C: return 1.12 + 0.38*sale((t - T_REVIENTA_C)/(T_SE_VA_C - T_REVIENTA_C))
            return 0.002
        def mece(t):          # los brazos sostienen la cúpula meciéndose un poco
            f = suave((t - 0.62)/0.3)*(1 - suave((t - (T_HINCHA_C - 0.2))/0.2))
            return np.array([0, 0.03*math.sin(2*math.pi*0.8*t), 0.03*math.cos(2*math.pi*0.8*t)])*f
        brazos_k = {}
        for l in 'DI':
            X = np.array([1.0 if l == 'D' else -1.0, 1.0, 1.0])
            kc = [(tk, palma_mundo(l, tk) if v is None else np.array(v)*X) for tk, v in PALMA_CUPULA]
            brazos_k[l] = (lambda kc_: (lambda t: curva(kc_, t) + mece(t)))(kc)
        nuevos = base_espera(T_CUPULA, {(iV, 'translation'), (iP, 'rotation')} | propios_brazos('DI'))
        nuevos += cuerpo(tt, VUELO_CUPULA, [(0.0, 0.0), (T_CUPULA, 0.0)], INCL_CUPULA, brazos_k)
        nuevos.append(dict(nodo=n_cupula, path='scale', T=tt, V=np.array([[esc_c(t)]*3 for t in tt]), interp='LINEAR'))
        for k, nd in enumerate(n_onda):
            T_ = [0.0]; V_ = [[0.002]*3]
            for kk, tg in GOLPES_CUPULA:
                if kk == k: T_ += [tg, tg + 0.08]; V_ += [[1.0]*3, [0.002]*3]
            nuevos.append(dict(nodo=nd, path='scale', T=np.array(T_), V=np.array(V_), interp='STEP'))
        return escribir(ax, NOMBRE_CUPULA, nuevos)
    extra.append(clip_cupula())


    # ================================================================ BURBUJA ABISAL (clip del orbe con otros tiempos)
    ob = canales(j, b, j['animations'][anims['Orbe_de_tormenta']])
    o_ = [p[0] for p in NUDOS_ORBE]; n_ = [p[1] for p in NUDOS_ORBE]
    rem = lambda T: np.interp(T, o_, n_)
    dur = NUDOS_ORBE[-1][1]
    to = tiempos(dur)
    def radio_orbe(t):
        if t < 0.35: return 0.002
        if t < 2.2:
            u = (t - 0.35)/1.85
            return max(0.002, R_ORBE*sale(u)*(1 + 0.05*u*math.sin(2*math.pi*3.2*t)))
        if t < 2.36: return R_ORBE*(1 - 0.1*suave((t - 2.2)/0.16))
        if t < T_SUELTA: return R_ORBE*(0.9 + 0.12*suave((t - 2.36)/0.06))
        if t < T_LLEGA: return R_ORBE*0.95
        return 0.002
    def centro_orbe(t):
        r = radio_orbe(t) if t < T_SUELTA else R_ORBE
        c0 = np.array([0.1, 0.88, 0.57 + r + 0.03])
        if t < T_SUELTA: return c0
        c1 = np.array([0.0, 0.62, 1.95])
        u = min(1.0, (t - T_SUELTA)/(T_LLEGA - T_SUELTA))
        return c0 + (c1 - c0)*u**1.4
    nuevos = []
    io = idx['Orbe']; iv = idx['Vuelo']
    to = tiempos(T_ORBE_FIN)
    fin_o = NUDOS_ORBE[-1][1]                  # aquí termina el clip del orbe; después sigue la espera (Idle)
    bl_o = {}
    for c in ob:
        nm = nombres[c['nodo']]
        if c['nodo'] == io and c['path'] in ('translation', 'scale'): continue
        if c['nodo'] == iv and c['path'] == 'translation': continue
        T = rem(c['T'])
        if demo and nm == 'Blanco':
            bl_o[c['path']] = dict(c, T=T); continue
        if quieto(nm):
            T2 = np.append(T, T_ORBE_FIN); V2 = np.vstack([c['V'], c['V'][-1:]])
        else:
            ci = idl[(c['nodo'], c['path'])]
            sel = (ci['T'] > 1e-6) & (ci['T'] <= T_ORBE_FIN - fin_o + 1e-6)
            T2 = np.concatenate([T, ci['T'][sel] + fin_o]); V2 = np.vstack([c['V'], ci['V'][sel]])
            if T2[-1] < T_ORBE_FIN - 1e-6:
                T2 = np.append(T2, T_ORBE_FIN); V2 = np.vstack([V2, muestrear(ci, T_ORBE_FIN - fin_o)[None]])
        nuevos.append(dict(c, T=T2, V=V2))
    trv, tro, sco = [], [], []
    cv = [c for c in ob if c['nodo'] == iv and c['path'] == 'translation'][0]
    cvi = idl[(iv, 'translation')]
    for t in to:
        p = muestrear(cv, float(np.interp(t, n_, o_))) if t <= fin_o else muestrear(cvi, t - fin_o)
        if 0.35 < t < T_SUELTA:          # tiembla de esfuerzo mientras carga, cada vez más
            a = 0.002 + 0.01*suave((t - 0.35)/1.85)
            p = p + np.array([a*math.sin(2*math.pi*17*t), a*0.7*math.sin(2*math.pi*23*t + 1), 0.03*suave((t - 0.35)/1.85)])
        if t >= T_SUELTA:                # retroceso al lanzar
            u = t - T_SUELTA
            p = p + np.array([0, 0.01*math.exp(-u*6), -0.11*math.exp(-u*5)*min(1.0, u/0.05) + 0.03*math.exp(-u*8)])
        trv.append(p)
        tro.append(centro_orbe(t))
        r = radio_orbe(t)
        if T_SUELTA <= t < T_LLEGA: sco.append([r*0.86, r*0.86, r*1.32])          # se estira en el vuelo
        elif r > 0.01:
            w = 0.045*math.sin(2*math.pi*2.4*t)*suave((t - 0.6)/0.8)
            sco.append([r*(1 + w), r*(1 - w), r*(1 + w)])
        else: sco.append([r, r, r])
    nuevos += [dict(nodo=iv, path='translation', T=to, V=np.array(trv), interp='LINEAR'),
               dict(nodo=io, path='translation', T=to, V=np.array(tro), interp='LINEAR'),
               dict(nodo=io, path='scale', T=to, V=np.array(sco), interp='LINEAR')]
    # al llegar, la burbuja envuelve al objetivo y lo deja encerrado y aturdido (nodo Burbuja, el mismo del toque)
    trb_, scb_ = [], []
    for t in to:
        trb_.append([0.0, 0.47 + alto_encierro(t, T_ENCIERRA, T_REVIENTA_O), Z_OBJETIVO])
        r = radio_encierro(t, T_ENCIERRA, T_REVIENTA_O, R_ORBE*0.86)
        w = 0.035*math.sin(2*math.pi*2.7*t)*(1.0 if T_ENCIERRA + 0.18 < t < T_REVIENTA_O else 0.0)
        scb_.append([r*(1 + w), r*(1 - w), r*(1 + w)] if r > 0.01 else [r, r, r])
    nuevos += [dict(nodo=n_burbuja, path='translation', T=to, V=np.array(trb_), interp='LINEAR'),
               dict(nodo=n_burbuja, path='scale', T=to, V=np.array(scb_), interp='LINEAR')]
    if demo:
        trb, rob, scb = [], [], []
        for t in to:
            p, q, s_ = gato_encerrado(bl_o, t, T_ENCIERRA, T_REVIENTA_O, fin_o)
            trb.append(p); rob.append(q); scb.append(s_)
        ib = idx['Blanco']
        nuevos += [dict(nodo=ib, path='translation', T=to, V=np.array(trb), interp='LINEAR'),
                   dict(nodo=ib, path='rotation', T=to, V=np.array(rob), interp='LINEAR'),
                   dict(nodo=ib, path='scale', T=to, V=np.array(scb), interp='LINEAR')]
    j['animations'][anims['Orbe_de_tormenta']] = escribir(ax, NOMBRE_ORBE, nuevos)

    # ================================================================ CAÑÓN DE MAREA (clip del drenaje con rayo gordo)
    dr = canales(j, b, j['animations'][anims['Drenaje_vital']])
    td = tiempos(5.6)
    pal = {}
    for nm in ('DPalma', 'IPalma'):
        i = idx[nm]; P = np.concatenate([q[0] for q in esc.prims[j['nodes'][i]['mesh']]]).mean(0)
        pal[nm] = (i, P)
    orig = []
    for t in td:
        M = esc.pose('Drenaje_vital', float(t))
        ps = [M[i][:3, :3] @ P + M[i][:3, 3] for i, P in pal.values()]
        orig.append((ps[0] + ps[1])/2)
    orig = np.array(orig)
    def recul(t):        # retroceso y temblor del cuerpo mientras dispara
        f = suave((t - T_DISPARA)/0.12)*(1 - suave((t - T_CORTA)/0.25))
        return np.array([0.006*math.sin(2*math.pi*21*t)*f, 0.005*math.sin(2*math.pi*29*t + 2)*f, -0.06*f])
    nuevos = []
    cvd = [c for c in dr if c['nodo'] == iv and c['path'] == 'translation'][0]
    cbl = {c['path']: c for c in dr if demo and nombres[c['nodo']] == 'Blanco'}
    for c in dr:
        if c['nodo'] == iv and c['path'] == 'translation': continue
        if demo and nombres[c['nodo']] == 'Blanco' and c['path'] == 'translation': continue
        nuevos.append(c)
    trv = [muestrear(cvd, t) + recul(t) for t in td]
    o_ch = []; q_ch = []; s_ch = []; s_ma = []; s_ca = []; t_pu = []
    for k, t in enumerate(td):
        o = orig[k] + recul(t)
        dz, dy, _ = empuje(min(t, T_CORTA))
        a = np.array([0.0, ALTO_PECHO + dy, Z_OBJETIVO + dz])      # apunta al pecho del objetivo, que va retrocediendo
        d = a - o; dist = np.linalg.norm(d); d = d/dist
        o = o + d*0.05
        o_ch.append(o); q_ch.append(q_de_y_a(d))
        on = T_DISPARA - 0.02 <= t <= T_CORTA + 0.2
        s_ch.append([1, 1, 1] if on else [0.002]*3)
        env = sale((t - T_DISPARA)/0.1)*(1 - suave((t - T_CORTA)/0.17))
        th = GROSOR*(0.35 + 0.65*env)*(1 + 0.09*math.sin(2*math.pi*7*t) + 0.04*math.sin(2*math.pi*13*t))
        L = (dist - 0.05 - FRENTE)*sale((t - T_DISPARA)/0.12)       # llega al objetivo y no lo atraviesa
        s_ma.append([max(th, 0.002), max(L, 0.002), max(th, 0.002)])
        t_pu.append([0.0, max(L, 0.002), 0.0])
        if t < 0.12: rc = 0.002
        elif t < T_DISPARA: rc = 0.22*sale((t - 0.12)/0.83)*(1 + 0.06*math.sin(2*math.pi*8*t))
        elif t < T_CORTA: rc = 0.17*(1 + 0.1*math.sin(2*math.pi*9*t))
        else: rc = max(0.002, 0.17*(1 - suave((t - T_CORTA)/0.2)))
        s_ca.append([rc]*3)
    nuevos += [dict(nodo=iv, path='translation', T=td, V=np.array(trv), interp='LINEAR'),
               dict(nodo=n_chorro, path='translation', T=td, V=np.array(o_ch), interp='LINEAR'),
               dict(nodo=n_chorro, path='rotation', T=td, V=np.array(q_ch), interp='LINEAR'),
               dict(nodo=n_chorro, path='scale', T=td, V=np.array(s_ch), interp='STEP'),
               dict(nodo=n_malla, path='scale', T=td, V=np.array(s_ma), interp='LINEAR'),
               dict(nodo=n_punta, path='translation', T=td, V=np.array(t_pu), interp='LINEAR'),
               dict(nodo=n_carga, path='translation', T=td, V=np.array(o_ch), interp='LINEAR'),
               dict(nodo=n_carga, path='scale', T=td, V=np.array(s_ca), interp='LINEAR')]
    if demo:          # el chorro empuja al objetivo hacia atrás y al final lo tira
        tb, rb, sb = [], [], []
        for t in td:
            dz, dy, incl = empuje(t)
            p = muestrear(cbl['translation'], t)
            f = suave((t - T_DISPARA)/0.15)*(1 - suave((t - T_CORTA)/0.1))
            p = p + np.array([0.012*math.sin(2*math.pi*19*t)*f, dy, dz + 0.008*math.sin(2*math.pi*23*t)*f])
            tb.append(p)
            rb.append(q_mul(muestrear(cbl['rotation'], t), q_eje([1, 0, 0], math.radians(incl))))
            s_ = muestrear(cbl['scale'], t)
            u = t - (T_CORTA + T_VUELA)
            if 0 <= u < 0.18:
                k_ = math.sin(math.pi*u/0.18)*0.14; s_ = s_*np.array([1 + k_*0.6, 1 - k_, 1 + k_*0.6])
            sb.append(s_)
        nuevos = [c for c in nuevos if not (j['nodes'][c['nodo']]['name'] == 'Blanco' and c['path'] in ('rotation', 'scale'))]
        nuevos += [dict(nodo=idx['Blanco'], path='translation', T=td, V=np.array(tb), interp='LINEAR'),
                   dict(nodo=idx['Blanco'], path='rotation', T=td, V=np.array(rb), interp='LINEAR'),
                   dict(nodo=idx['Blanco'], path='scale', T=td, V=np.array(sb), interp='LINEAR')]
    j['animations'][anims['Drenaje_vital']] = escribir(ax, NOMBRE_RAYO, nuevos)
    j['animations'] += extra

    ax.guardar(salida)
    return len(j['nodes'])


def validar(original, nuevo):
    """Los 12 clips que no se tocan tienen que quedar idénticos; los nodos del original también."""
    jo, bo = glb.leer(original); jn, bn = glb.leer(nuevo)
    no = [n['name'] for n in jo['nodes']]; nn = [n['name'] for n in jn['nodes']]
    assert nn[:len(no)] == no, 'cambió el orden de los nodos'
    for k, n in enumerate(jo['nodes']):
        for c in ('translation', 'rotation', 'scale', 'children'):
            if c == 'children':
                assert set(n.get(c, [])) <= set(jn['nodes'][k].get(c, [])), (n['name'], c)
            else:
                assert n.get(c) == jn['nodes'][k].get(c), (n['name'], c)
    otros = {'Toque_de_la_muerte', 'Orbe_de_tormenta', 'Drenaje_vital'}
    ao = {a['name']: a for a in jo['animations']}; an = {a['name']: a for a in jn['animations']}
    for nombre, a in ao.items():
        if nombre in otros: continue
        b_ = an[nombre]
        assert len(a['channels']) == len(b_['channels']), nombre
        for c1, c2 in zip(a['channels'], b_['channels']):
            assert c1['target'] == c2['target'], nombre
            s1 = a['samplers'][c1['sampler']]; s2 = b_['samplers'][c2['sampler']]
            for q in ('input', 'output'):
                assert np.array_equal(np.asarray(glb.acc(jo, bo, s1[q])), np.asarray(glb.acc(jn, bn, s2[q]))), (nombre, q)
    assert set(an) == (set(ao) - otros) | {NOMBRE_GARRA['D'], NOMBRE_GARRA['I'], NOMBRE_ORBE, NOMBRE_RAYO, NOMBRE_REFLUJO, NOMBRE_CUPULA}
    return True


if __name__ == '__main__':
    ent, sal = sys.argv[1], sys.argv[2]
    os.makedirs(sal, exist_ok=True)
    for base in ('Espectro', 'Demo'):
        n = construir(os.path.join(ent, f'{base}_Agua.glb'), os.path.join(sal, f'{base}_Agua.glb'))
        print(base, 'nodos', n, 'validado', validar(os.path.join(ent, f'{base}_Agua.glb'), os.path.join(sal, f'{base}_Agua.glb')))
