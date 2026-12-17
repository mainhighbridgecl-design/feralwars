"""León del Alba en el estilo de BLOQUES (el del Dragón del Trueno): prueba para comparar.

Armadura blanca de placas, cuerpo azul real, oro en la melena, las garras y los ribetes, y la luz del sol que brilla
sola (ojos, gema de la frente, núcleo del pecho, rayos del sol de la espalda, llama de la cola y el rugido de luz).
Piezas rígidas con sus animaciones grabadas dentro del .glb, como el dragón.

Uso: python3 herramientas/leon_bloques.py  ->  arte3d/pruebas/leon_bloques/Leon_del_Alba.glb
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bloques_3d import Modelo

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Paleta con varios tonos por color (como el dragón): así cada placa se separa de la de al lado.
B0 = (242, 245, 255)             # placa blanca de adelante
B1 = (212, 220, 244)             # placa blanca de segundo plano
B2 = (166, 178, 220)             # placa azulada (tercer plano)
B3 = (120, 132, 186)
N0 = (8, 12, 36)                 # sombra/borde casi negro
N1 = (40, 58, 150)                # azul real oscuro (núcleo)
N2 = (64, 94, 200)               # azul real
G0 = (255, 228, 92)              # oro claro
G1 = (250, 188, 38)              # oro
G2 = (230, 128, 22)              # oro anaranjado (puntas y caras de abajo)
G3 = (150, 70, 14)               # oro en sombra
LUZ_ORO = (255, 214, 110)
LUZ_BLANCA = (255, 250, 232)


def leon():
    m = Modelo("Leon_del_Alba", escala=1 / 24)
    m.luz("Sol", LUZ_ORO, 5.0)
    m.luz("Alba", LUZ_BLANCA, 7.0)

    def estrella(c, r, normal, cols=(G2, G1, G0), luz=True):
        """Emblema del sol: dos cuadrados girados 45° (estrella de 8 puntas) + centro de luz. normal = 'z' o 'x+'/'x-'."""
        if normal == "z":
            rot0, rot1, d = (0, 0, 0), (0, 0, 45), (0, 0, 0.5)
            t = lambda a: (a, a, 1.2)
        else:
            sg = 1 if normal == "x+" else -1
            rot0, rot1, d = (0, 0, 0), (45, 0, 0), (sg * 0.5, 0, 0)
            t = lambda a: (1.2, a, a)
        m.bloque(c, t(r * 1.5), cols[0], rot=rot0)
        m.bloque(c, t(r * 1.5), cols[0], rot=rot1)
        c2 = tuple(c[i] + d[i] for i in range(3))
        m.bloque(c2, t(r * 0.95), cols[1], rot=rot1)
        c3 = tuple(c2[i] + d[i] for i in range(3))
        if luz:
            m.bloque(c3, t(r * 0.55), LUZ_BLANCA, rot=rot0, mat="Alba")

    # ================================================================== tórax
    m.pieza("Torax", (0, 50, 8))
    m.bloque((0, 48, 20), (22, 24, 18), N1, ahusa=(0.9, 0.92))                           # pecho
    m.bloque((0, 49.5, 3), (20, 21, 18), N1, ahusa=(0.9, 0.94))                          # costillas
    m.bloque((0, 50, -13), (16, 17, 16), N1, ahusa=(0.92, 1))                            # cintura
    m.bloque((0, 50.5, -29), (20, 20, 17), N1, ahusa=(0.9, 0.9))                         # cadera
    m.bloque((0, 38.6, -5), (13, 3, 34), N0)                                             # panza
    # escudos del pecho, uno sobre otro, con vetas de luz entre ellos (como el cuello del dragón)
    for i in range(5):
        y = 56 - i * 4.6
        w = 17 - i * 1.4
        m.placa((0, y, 30.2 - i * 0.5), (w, 4.4, 3.0), B0 if i % 2 == 0 else B1, rot=(-14, 0, 0))
        if i < 4:
            m.bloque((0, y - 2.5, 31.6 - i * 0.5), (w - 3, 0.6, 0.8), LUZ_ORO, rot=(-14, 0, 0), mat="Sol")
    estrella((0, 44, 33.6), 5.2, "z")                                                     # sol del pecho
    # placas de los costados (tres, superpuestas e inclinadas)
    for sx in (-1, 1):
        for k, (z, alto, col) in enumerate(((14, 17, B0), (1, 15, B1), (-12, 13, B0))):
            m.placa((sx * 11.2, 50 - k * 0.6, z), (2.4, alto, 13), col, rot=(0, sx * 7, sx * 5), eje=0)
            m.bloque((sx * 11.9, 50 - k * 0.6 - alto / 2 + 1, z), (1.2, 1.4, 12), G1, rot=(0, sx * 7, sx * 5))
        # placas de la cadera con el sol
        m.placa((sx * 11.6, 52, -29.5), (3, 19, 18), B0, rot=(0, 0, sx * -9), eje=0, ahusa=(1, 0.86))
        m.placa((sx * 12.4, 44.5, -22), (2.4, 9, 9), B2, rot=(0, sx * -12, sx * -9), eje=0)
        estrella((sx * 13.6, 53, -30), 3.4, "x+" if sx > 0 else "x-")
    # grupa y pecho de abajo
    m.placa((0, 51, -38.2), (17, 17, 2.6), B1, rot=(8, 0, 0), ahusa=(0.86, 1))
    m.bloque((0, 51.5, -39.6), (7, 7, 1.2), G1, rot=(8, 0, 45))
    m.placa((0, 37.6, 18), (15, 2.4, 14), B2, eje=1)
    # lomo: placas blancas con borde oscuro y púas de oro entre ellas
    for i, z in enumerate((21, 9, -3, -15, -27)):
        w = 21 - abs(i - 1) * 1.4
        m.placa((0, 60.4 - abs(i - 2) * 0.3, z), (w, 3.4, 11), B0 if i % 2 == 0 else B1, rot=(-9, 0, 0), eje=1, ahusa=(0.86, 0.9))
        m.viga((0, 61.5, z - 4.5), (0, 67 - i * 0.5, z - 9), 3.6, 2.2, G2 if i % 2 else G1, punta=0.12)

    # ================================================================== cuello
    m.pieza("Cuello", (0, 58, 26), padre="Torax")
    m.viga((0, 53, 23), (0, 70, 36), 14, 14, N1, punta=0.86)
    for i in range(3):
        m.placa((0, 63 - i * 4.4, 38 - i * 2.6), (11, 4.2, 2.6), B1 if i % 2 else B0, rot=(-38, 0, 0))

    # ================================================================== cabeza: grande, de bloques
    m.pieza("Cabeza", (0, 72, 38), padre="Cuello")
    m.bloque((0, 76, 40), (18, 14, 16), B2)                                              # núcleo
    m.placa((0, 83.6, 41), (19, 3, 17), B0, rot=(-6, 0, 0), eje=1, ahusa=(0.84, 0.9), borde=B3)   # tapa
    m.placa((0, 78.6, 49.2), (17, 8.5, 3), B0, rot=(-26, 0, 0), borde=B3)   # frente
    m.bloque((0, 70.2, 53.5), (15, 9.5, 14), B0, ahusa=(0.9, 0.9))                       # hocico
    m.placa((0, 75.4, 54.5), (11, 2, 12), B1, eje=1, borde=None)   # puente
    m.bloque((0, 75.2, 61.2), (6.4, 3.4, 2.2), N0, ahusa=(0.7, 1))                       # nariz
    m.bloque((0, 76.9, 61.0), (4.4, 0.6, 1.8), B3)
    for sx in (-1, 1):
        # ceño en cuña (baja hacia el centro), cuenca negra y ojo de luz rasgado
        m.placa((sx * 5.2, 81, 51.6), (9.4, 3.2, 4.4), B1, rot=(-20, sx * 10, sx * 18), borde=B3)
        m.bloque((sx * 5.0, 77.6, 51.4), (6.8, 2.8, 1.4), N0, rot=(-20, sx * 10, sx * 12))
        m.bloque((sx * 5.0, 77.7, 52.0), (4.8, 1.3, 0.8), LUZ_BLANCA, rot=(-20, sx * 10, sx * 12), mat="Alba")
        m.bloque((sx * 5.6, 77.9, 52.3), (1.6, 1.3, 0.8), LUZ_ORO, rot=(-20, sx * 10, sx * 12), mat="Sol")
        # almohadillas del hocico y placas de las mejillas
        m.bloque((sx * 3.6, 67.6, 59.6), (6.4, 4.4, 4.6), B1)
        m.placa((sx * 8.4, 71.5, 50), (3, 9, 11), B1, rot=(0, sx * 12, sx * 6), eje=0, borde=B3)
        m.placa((sx * 9.6, 76, 45), (2.6, 6, 8), B2, rot=(0, sx * 18, sx * 10), eje=0, borde=B3)
        # dientes de arriba
        m.bloque((sx * 4.4, 64.6, 59.8), (1.8, 3.2, 1.8), B0, ahusa=(0.5, 0.5), rot=(180, 0, 0))
        m.bloque((sx * 1.6, 65.2, 60.6), (1.4, 2.0, 1.4), B0)
        # orejas
        m.placa((sx * 8.4, 86.6, 38), (5.4, 6.4, 2.6), B0, rot=(-10, 0, sx * -16), ahusa=(0.5, 1), borde=B3)
        m.bloque((sx * 8.4, 86.4, 39.0), (3.2, 4.2, 1.0), N1, rot=(-10, 0, sx * -16), ahusa=(0.5, 1))
    for sx in (-1, 1):
        m.placa((sx * 9.4, 77, 40), (2.4, 11, 14), B1, eje=0, rot=(0, 0, sx * -4), borde=B3)
    m.placa((0, 77, 31.6), (16, 12, 2.4), B2, borde=B3)
    # diadema del sol con cinco rayos y la gema del alba
    m.placa((0, 86.2, 46.4), (17, 2.2, 3.2), G1, rot=(-16, 0, 0), borde=G3)
    for k in range(5):
        a = math.radians(-48 + k * 24)
        b = (math.sin(a) * 7.4, 87.2, 45.6 - abs(math.sin(a)) * 2.4)
        largo = 8.5 if k == 2 else 6.5
        m.viga(b, (math.sin(a) * (7.4 + largo * 0.5), 87.2 + largo * math.cos(a), 43 - abs(math.sin(a)) * 3), 3.2, 2.0,
               G0 if k == 2 else G1, punta=0.15)
    m.bloque((0, 88.6, 47.4), (5.6, 5.6, 1.6), G2, rot=(-16, 0, 45))
    m.bloque((0, 88.6, 48.3), (3.4, 3.4, 1.4), LUZ_BLANCA, rot=(-16, 0, 45), mat="Alba")

    m.pieza("Mandibula", (0, 67, 46), padre="Cabeza")
    m.bloque((0, 63.8, 53.2), (12.6, 3.4, 12.6), B1)
    m.bloque((0, 65.8, 53.6), (10, 1.0, 10.4), N0)
    for sx in (-1, 1):
        m.bloque((sx * 3.6, 66.8, 58.4), (1.6, 2.6, 1.6), B0, ahusa=(0.5, 0.5))
    m.bloque((0, 62.0, 56.0), (8, 2.4, 4), B0)                                           # mentón

    m.pieza("Fulgor", (0, 66.8, 54), padre="Cabeza")
    m.bloque((0, 66.8, 54), (8, 1.6, 8), LUZ_ORO, mat="Sol")

    m.pieza("Rayo_solar", (0, 66.8, 60), padre="Cabeza")
    m.viga((0, 66.8, 60), (0, 66.8, 132), 9, 9, LUZ_ORO, punta=2.4, mat="Sol")
    m.viga((0, 66.8, 60), (0, 66.8, 132), 4, 4, LUZ_BLANCA, punta=2.0, mat="Alba")
    for k in range(6):
        z, r = 68 + k * 11, 6 + k * 1.6
        for j in range(8):
            a = math.tau * j / 8
            m.bloque((math.cos(a) * r, 66.8 + math.sin(a) * r, z), (r * 0.8, 1.2, 1.2), LUZ_ORO,
                     rot=(0, 0, math.degrees(a) + 90), mat="Sol")

    # ================================================================== melena: placas de oro en capas
    MC = (0, 73, 33)
    m.pieza("Melena", MC, padre="Cuello")
    capas = ((12, 12, 11, 9.5, G0, 2, -0.30), (14, 16, 14, 10.0, G1, -2, -0.42),
             (16, 20, 16, 9.0, G2, -6, -0.55))
    for c, (n, r0, largo, ancho, col, z0, incl) in enumerate(capas):
        for i in range(n):
            a = math.tau * (i + 0.5 * (c % 2)) / n + math.pi / 2
            ca, sa = math.cos(a), math.sin(a)
            k = 0.78 if sa < -0.4 else 1.0                       # abajo (barba sobre el pecho) más corta
            a0 = (MC[0] + ca * r0 * 0.7, MC[1] + sa * r0 * 0.7, MC[2] + z0)
            d = (ca, sa, incl)
            ln = math.sqrt(1 + incl * incl)
            a1 = (a0[0] + ca / ln * largo * k, a0[1] + sa / ln * largo * k - (2.5 if sa < -0.4 else 0), a0[2] + incl / ln * largo * k)
            # respaldo oscuro (borde) y la placa
            m.viga((a0[0], a0[1], a0[2] - 0.9), (a1[0], a1[1], a1[2] - 0.9), ancho + 1.0, 2.2, G2, punta=0.5, arriba=(0, 0, 1))
            m.viga(a0, a1, ancho, 2.4, col, punta=0.45, arriba=(0, 0, 1))
            if c == 2 and sa > -0.3:                             # punta encendida
                p = (a1[0] + ca * 3.4, a1[1] + sa * 3.4, a1[2] + incl * 3)
                m.viga(a1, p, ancho * 0.35, 1.6, LUZ_ORO, punta=0.1, arriba=(0, 0, 1), mat="Sol")
    m.placa((0, 73, 24.5), (24, 24, 2.4), G2, rot=(0, 0, 45), borde=G3)                # tapa de atrás
    # melena que sigue por la nuca y sobre los hombros
    for fila in range(3):
        for sx in (-1, 0, 1):
            z = 24 - fila * 7
            a0 = (sx * 7, 72 - fila * 3 - abs(sx) * 2, z)
            a1 = (sx * 13, 64 - fila * 3 - abs(sx) * 4, z - 10)
            m.viga((a0[0], a0[1] - 0.8, a0[2]), (a1[0], a1[1] - 0.8, a1[2]), 10, 2.4, G2, punta=0.5)
            m.viga(a0, a1, 9, 2.6, (G1, G2, G2)[fila], punta=0.45)

    # ================================================================== el sol de la espalda
    SC = (0, 73, 22)
    m.pieza("Sol", SC, padre="Cuello")
    n = 28
    for i in range(n):
        a = math.tau * i / n
        r = 31
        m.bloque((math.cos(a) * r, SC[1] + math.sin(a) * r, SC[2]), (r * math.tau / n + 0.3, 3.4, 2.6),
                 G1 if i % 2 else G2, rot=(0, 0, math.degrees(a) + 90))
        m.bloque((math.cos(a) * (r - 2.4), SC[1] + math.sin(a) * (r - 2.4), SC[2] + 0.4), ((r - 2.4) * math.tau / n, 1.0, 1.4),
                 LUZ_ORO, rot=(0, 0, math.degrees(a) + 90), mat="Sol")
    for i in range(16):
        a = math.tau * i / 16 + math.pi / 2
        if math.sin(a) < -0.4:
            continue
        largo = 14 if i % 2 == 0 else 8
        b = (math.cos(a) * 33, SC[1] + math.sin(a) * 33, SC[2])
        p = (math.cos(a) * (33 + largo), SC[1] + math.sin(a) * (33 + largo), SC[2])
        m.viga(b, p, 6.0 if i % 2 == 0 else 4.2, 2.4, G1, punta=0.1, arriba=(0, 0, 1))
        m.viga((b[0], b[1], b[2] + 1.0), (p[0], p[1], p[2] + 1.0), 2.4, 1.0, LUZ_ORO, punta=0.1, arriba=(0, 0, 1), mat="Sol")

    # ================================================================== destellos que flotan (como las chispas del dragón)
    m.pieza("Destellos", (0, 60, 0), padre="Torax")
    for k in range(10):
        a = math.tau * k / 10
        r = 24 + (k % 3) * 4
        c = (math.cos(a) * r, 60 + (k % 4) * 7 - 6, math.sin(a) * r * 1.3)
        m.bloque(c, (1.6, 1.6, 1.6), LUZ_BLANCA if k % 2 else LUZ_ORO, rot=(45, 0, 45), mat="Alba" if k % 2 else "Sol")

    # ================================================================== patas largas con zarpas grandes
    def zarpa(x, y, z):
        m.placa((x, y + 3.2, z), (12, 6, 13), N1, ahusa=(0.88, 0.84), eje=1, borde=N0)
        m.placa((x, y + 6.7, z - 0.5), (10, 1.4, 10), B1, eje=1)
        for dx in (-4.3, -1.45, 1.45, 4.3):
            m.bloque((x + dx, y + 2.4, z + 7.6), (2.7, 4.6, 5.2), G0, ahusa=(0.9, 0.9))
            m.bloque((x + dx, y + 1.2, z + 10.8), (2.5, 2.4, 1.8), G2)
        m.bloque((x, y + 3, z - 7.2), (4.4, 3.6, 2.4), G1)

    for sx in (-1, 1):
        L = "D" if sx > 0 else "I"
        # ------- delanteras
        m.pieza("Brazo_Delantera_" + L, (sx * 12, 52, 22), padre="Torax")
        m.viga((sx * 12, 52, 21), (sx * 12, 32, 18.5), 10, 11, B1, punta=0.82)
        m.placa((sx * 14.6, 54, 22), (4, 16, 17), B0, rot=(0, sx * 5, sx * 14), eje=0, ahusa=(1, 0.86))     # hombrera
        m.placa((sx * 16.4, 50, 24.5), (3, 10, 11), B2, rot=(0, sx * 8, sx * 22), eje=0)
        estrella((sx * 17.0, 55, 22), 2.8, "x+" if sx > 0 else "x-")
        m.pieza("Codo_Delantera_" + L, (sx * 12, 32, 18.5), padre="Brazo_Delantera_" + L)
        m.bloque((sx * 12, 32, 18.5), (9, 6, 9), N0)
        m.viga((sx * 12, 32, 18.5), (sx * 12, 12, 22), 8.4, 8.4, N2, punta=0.88)
        m.placa((sx * 12, 22.5, 23.9), (7.6, 15, 2.4), B1, ahusa=(0.84, 1))
        m.placa((sx * 12, 15, 22.3), (9.8, 2.8, 9.8), G1, eje=1, borde=G3)
        m.bloque((sx * 12, 15, 27.4), (2.2, 2.2, 0.8), LUZ_ORO, rot=(0, 0, 45), mat="Sol")
        m.pieza("Muneca_Delantera_" + L, (sx * 12, 12, 22), padre="Codo_Delantera_" + L)
        m.bloque((sx * 12, 9.2, 23), (7.4, 6.4, 7.4), N0)
        m.pieza("Garra_Delantera_" + L, (sx * 12, 6, 24), padre="Muneca_Delantera_" + L)
        zarpa(sx * 12, 0.0, 25.5)
        # ------- traseras
        m.pieza("Brazo_Trasera_" + L, (sx * 12, 50, -30), padre="Torax")
        m.placa((sx * 12.4, 43, -28.5), (10, 21, 18), B0, rot=(12, 0, 0), ahusa=(0.86, 0.76), eje=0)            # muslo
        m.placa((sx * 17.2, 45, -28), (2.4, 14, 13), B1, rot=(12, 0, sx * -6), eje=0)
        m.pieza("Codo_Trasera_" + L, (sx * 12, 31, -23), padre="Brazo_Trasera_" + L)
        m.bloque((sx * 12, 31, -23.5), (8, 6, 8), N0)
        m.viga((sx * 12, 31, -23.5), (sx * 12, 15, -37), 7.6, 7.6, N2, punta=0.86)
        m.placa((sx * 12, 22, -31.8), (6.6, 12, 2.4), B1, rot=(-42, 0, 0))
        m.pieza("Muneca_Trasera_" + L, (sx * 12, 15, -37), padre="Codo_Trasera_" + L)
        m.viga((sx * 12, 15.5, -37), (sx * 12, 6, -32), 6.8, 6.8, N1, punta=0.95)
        m.placa((sx * 12, 10.5, -34.6), (8.2, 2.4, 8.2), G1, rot=(-25, 0, 0), eje=1, borde=G3)
        m.pieza("Garra_Trasera_" + L, (sx * 12, 6, -32), padre="Muneca_Trasera_" + L)
        zarpa(sx * 12, 0.0, -30.5)

    # ================================================================== cola con la llama del sol
    pts = [(0, 52, -37), (0, 47, -46), (0, 41, -54), (0, 37, -63), (0, 36, -72), (0, 38, -81), (0, 43, -89),
           (0, 50, -95), (0, 57, -98)]
    padre = "Torax"
    for i in range(8):
        nm = "Cola_%02d" % i
        m.pieza(nm, pts[i], padre=padre)
        g = 7.6 - i * 0.55
        m.viga(pts[i], pts[i + 1], g, g, N1, punta=0.9)
        mid = tuple((pts[i][j] + pts[i + 1][j]) / 2 for j in range(3))
        dz = pts[i + 1][2] - pts[i][2]
        dy = pts[i + 1][1] - pts[i][1]
        ang = math.degrees(math.atan2(dy, -dz))
        m.placa((0, mid[1] + g * 0.5, mid[2]), (g * 0.9, 1.6, 7), B1 if i % 2 else B0, rot=(-ang, 0, 0), eje=1)
        m.viga((0, mid[1] + g * 0.5 + 0.8, mid[2] + 2), (0, mid[1] + g * 0.5 + 4.6 - i * 0.3, mid[2] - 2.2), 2.6, 1.6,
               G2 if i % 2 else G1, punta=0.12)
        padre = nm
    m.pieza("Llama", pts[8], padre="Cola_07")
    t = pts[8]
    m.placa((t[0], t[1] + 1.4, t[2]), (6.6, 4.4, 6.6), G1, eje=1, borde=G3)
    for capa, (n, alto, col, r) in enumerate(((7, 11, G2, 4.6), (6, 15, G1, 3.0), (5, 18, G0, 1.6))):
        for k in range(n):
            a = math.tau * (k + capa * 0.4) / n
            b = (t[0] + math.cos(a) * r * 0.5, t[1] + 3, t[2] + math.sin(a) * r * 0.5)
            p = (t[0] + math.cos(a) * r, t[1] + alto, t[2] + math.sin(a) * r - 2)
            m.viga(b, p, 3.6 - capa * 0.6, 2.2, col, punta=0.1)
    m.viga((t[0], t[1] + 3, t[2]), (t[0], t[1] + 20, t[2] - 2), 2.6, 2.6, LUZ_BLANCA, punta=0.1, mat="Alba")
    m.viga((t[0], t[1] + 3, t[2]), (t[0], t[1] + 15, t[2] - 1), 4.4, 4.4, LUZ_ORO, punta=0.2, mat="Sol")
    return m


# ====================================================================== animaciones
def _s(x):
    return math.sin(x)


def _env(t, a, b):
    """0 antes de a, sube a 1 en el medio y baja a 0 en b (suave)."""
    if t <= a or t >= b:
        return 0.0
    u = (t - a) / (b - a)
    return math.sin(math.pi * u)


def _rampa(t, a, b):
    if t <= a:
        return 0.0
    if t >= b:
        return 1.0
    u = (t - a) / (b - a)
    return u * u * (3 - 2 * u)


def base(t, pulso=1.0, T=1.0):
    """Lo que siempre está vivo: rayo apagado, fulgor y llama que laten, sol que respira, cola que ondula, destellos
    que giran. Todo con períodos enteros dentro de T para que los _loop cierren sin salto."""
    w = math.tau * t / T
    n = max(1, round(T / 0.4))
    return {"Rayo_solar": ((0, 0, 0), (0, 0, 0), (0.001, 0.001, 0.001)),
            "Fulgor": ((0, 0, 0), (0, 0, 0), 1 + 0.12 * _s(w * n)),
            "Llama": ((0, 6 * _s(w * max(1, n // 2)), 4 * _s(w * n)), (0, 0, 0),
                      (1 + 0.08 * _s(w * n * 2), 1 + 0.14 * _s(w * n + 1), 1 + 0.08 * _s(w * n * 2))),
            "Sol": ((0, 0, 1.5 * _s(w)), (0, 0, 0), 1 + 0.03 * _s(w) * pulso),
            "Destellos": ((0, 25 * _s(w), 0), (0, 1.5 * _s(w), 0), 1 + 0.18 * _s(w * n))}


def idle(T):
    def f(t):
        w = math.tau * t / T
        d = base(t, T=T)
        d["Torax"] = ((0, 0, 0), (0, 0.5 * _s(w), 0), (1, 1 + 0.018 * _s(w), 1 + 0.01 * _s(w)))
        d["Cuello"] = ((2 * _s(w + 0.6), 0, 0),)
        d["Cabeza"] = ((-2 * _s(w + 1.2), 9 * _s(w * 0.5 + 0.4) if False else 7 * _s(w), 1.5 * _s(w * 2)),)
        d["Mandibula"] = ((3 + 2 * _s(w * 2), 0, 0),)
        d["Melena"] = ((0, 0, 2 * _s(w)), (0, 0, 0), 1 + 0.025 * _s(w + 0.5))
        for i in range(8):
            d["Cola_%02d" % i] = ((4 * _s(w * 2 - i * 0.7), 9 * _s(w - i * 0.6), 0),)
        return d
    return f


def andar(T, amp=22.0, salto=0.8):
    def f(t):
        w = math.tau * t / T
        d = base(t, T=T)
        d["Torax"] = ((0, 0, 1.2 * _s(w)), (0, salto * math.cos(2 * w), 0))
        d["Cuello"] = ((-3 * math.cos(2 * w), 0, 0),)
        d["Cabeza"] = ((2.5 * math.cos(2 * w), 3 * _s(w), 0),)
        d["Melena"] = ((0, 0, -3 * _s(w)), (0, 0, 0), 1 + 0.03 * math.cos(2 * w))
        d["Mandibula"] = ((4, 0, 0),)
        for L, fd, ft in (("D", 0.0, math.pi), ("I", math.pi, 0.0)):
            fa = w + fd
            d["Brazo_Delantera_" + L] = ((-amp * _s(fa), 0, 0),)
            d["Codo_Delantera_" + L] = ((34 * max(0.0, math.cos(fa)) ** 1.5, 0, 0),)
            d["Muneca_Delantera_" + L] = ((-12 * max(0.0, math.cos(fa)), 0, 0),)
            d["Garra_Delantera_" + L] = ((30 * max(0.0, math.cos(fa)) - 8 * max(0.0, -math.cos(fa)) * max(0.0, _s(fa)), 0, 0),)
            fb = w + ft
            d["Brazo_Trasera_" + L] = ((-amp * 0.9 * _s(fb), 0, 0),)
            d["Codo_Trasera_" + L] = ((-26 * max(0.0, math.cos(fb)) ** 1.5, 0, 0),)
            d["Muneca_Trasera_" + L] = ((30 * max(0.0, math.cos(fb)), 0, 0),)
            d["Garra_Trasera_" + L] = ((14 * max(0.0, math.cos(fb)), 0, 0),)
        for i in range(8):
            d["Cola_%02d" % i] = ((6 + 3 * _s(w * 2 - i * 0.6), 10 * _s(w - i * 0.5), 0),)
        return d
    return f


def zarpazo(T):
    def f(t):
        u = t / T
        alza = _rampa(u, 0.05, 0.42) * (1 - _rampa(u, 0.5, 0.62))           # sube y se queda arriba
        golpe = _rampa(u, 0.5, 0.62) * (1 - _rampa(u, 0.7, 1.0))             # baja con fuerza
        d = base(t, T=T)
        d["Torax"] = ((-8 * alza + 6 * golpe, 0, -4 * alza), (0, 2.5 * alza - 1.5 * golpe, -2 * alza + 3 * golpe))
        d["Cuello"] = ((-6 * alza + 8 * golpe, 0, 0),)
        d["Cabeza"] = ((-6 * alza + 4 * golpe, -6 * alza, 0),)
        d["Mandibula"] = ((5 + 18 * golpe, 0, 0),)
        d["Melena"] = ((0, 0, 0), (0, 0, 0), 1 + 0.08 * golpe)
        d["Brazo_Delantera_D"] = ((-95 * alza - 10 * golpe, 0, 8 * alza),)
        d["Codo_Delantera_D"] = ((50 * alza - 20 * golpe, 0, 0),)
        d["Muneca_Delantera_D"] = ((-30 * alza + 10 * golpe, 0, 0),)
        d["Garra_Delantera_D"] = ((-35 * alza - 20 * golpe, 0, 0),)
        d["Brazo_Delantera_I"] = ((8 * alza, 0, 0),)
        d["Brazo_Trasera_D"] = ((10 * alza, 0, 0),)
        d["Brazo_Trasera_I"] = ((10 * alza, 0, 0),)
        d["Codo_Trasera_D"] = ((-10 * alza, 0, 0),)
        d["Codo_Trasera_I"] = ((-10 * alza, 0, 0),)
        for i in range(8):
            d["Cola_%02d" % i] = ((-8 * alza, 14 * golpe * _s(u * 9 - i * 0.6), 0),)
        return d
    return f


def rugido(T):
    def f(t):
        u = t / T
        carga = _rampa(u, 0.0, 0.32) * (1 - _rampa(u, 0.34, 0.42))
        sale = _rampa(u, 0.34, 0.42) * (1 - _rampa(u, 0.78, 0.95))
        d = base(t, pulso=0, T=T)
        temblor = 0.7 * _s(t * 90) * sale
        d["Torax"] = ((-10 * carga + 4 * sale, 0, 0), (0, 1.5 * carga, -4 * carga + 3 * sale + temblor))
        d["Cuello"] = ((-16 * carga + 12 * sale, 0, 0),)
        d["Cabeza"] = ((-14 * carga + 6 * sale, 0, 0),)
        d["Mandibula"] = ((8 * carga + 34 * sale, 0, 0),)
        d["Melena"] = ((0, 0, 0), (0, 0, 0), 1 + 0.1 * carga + 0.18 * sale)
        d["Sol"] = ((0, 0, 0), (0, 0, 0), 1 + 0.12 * carga + 0.22 * sale)
        d["Fulgor"] = ((0, 0, 0), (0, 0, 0), 1 + 1.4 * carga + 0.8 * sale)
        largo = max(0.001, sale)
        d["Rayo_solar"] = ((0, 0, 0), (0, 0, 0), (max(0.001, sale * (1 + 0.1 * _s(t * 70))),
                                                   max(0.001, sale * (1 + 0.1 * _s(t * 70))), largo))
        for L in ("D", "I"):
            d["Brazo_Delantera_" + L] = ((-10 * carga + 6 * sale, 0, 0),)
            d["Codo_Delantera_" + L] = ((8 * carga, 0, 0),)
            d["Brazo_Trasera_" + L] = ((8 * carga - 4 * sale, 0, 0),)
            d["Codo_Trasera_" + L] = ((-12 * carga, 0, 0),)
        for i in range(8):
            d["Cola_%02d" % i] = ((-10 * carga - 6 * sale, 5 * _s(t * 20 - i), 0),)
        return d
    return f


def muerte(T):
    def f(t):
        u = t / T
        cae = _rampa(u, 0.12, 0.62)
        lado = _rampa(u, 0.4, 0.8)
        apaga = _rampa(u, 0.5, 1.0)
        d = base(t, T=T)
        d["Torax"] = ((6 * _env(u, 0, 0.2), 0, 62 * lado), (2 * lado, -24 * cae - 4 * lado, 0))
        d["Cuello"] = ((-10 * _env(u, 0, 0.25) + 20 * cae, 0, 0),)
        d["Cabeza"] = ((-20 * _env(u, 0, 0.25) + 14 * cae, 0, -10 * lado),)
        d["Mandibula"] = ((30 * _env(u, 0, 0.3) + 12 * cae, 0, 0),)
        d["Melena"] = ((0, 0, 0), (0, 0, 0), 1 - 0.1 * apaga)
        d["Sol"] = ((0, 0, 40 * apaga), (0, 0, 0), max(0.001, 1 - apaga))
        d["Fulgor"] = ((0, 0, 0), (0, 0, 0), max(0.001, 1 - apaga))
        d["Llama"] = ((0, 0, 0), (0, 0, 0), max(0.001, 1 - apaga))
        for L, s in (("D", 1), ("I", -1)):
            d["Brazo_Delantera_" + L] = ((-50 * cae, 0, s * 20 * lado),)
            d["Codo_Delantera_" + L] = ((90 * cae, 0, 0),)
            d["Garra_Delantera_" + L] = ((-40 * cae, 0, 0),)
            d["Brazo_Trasera_" + L] = ((-40 * cae, 0, s * 20 * lado),)
            d["Codo_Trasera_" + L] = ((-50 * cae, 0, 0),)
            d["Muneca_Trasera_" + L] = ((70 * cae, 0, 0),)
        for i in range(8):
            d["Cola_%02d" % i] = ((10 * cae, 10 * lado, 0),)
        return d
    return f


ANIMS = [("Idle_loop", 3.2, idle), ("Caminar_loop", 1.12, lambda T: andar(T, 22, 0.8)),
         ("Correr_loop", 0.66, lambda T: andar(T, 38, 2.2)), ("Zarpazo_D", 0.78, zarpazo),
         ("Rugido", 1.83, rugido), ("Muerte", 2.5, muerte)]


def main():
    m = leon()
    for nombre, dur, fab in ANIMS:
        m.animacion(nombre, dur, fab(dur))
    carpeta = os.path.join(RAIZ, "arte3d", "pruebas", "leon_bloques")
    os.makedirs(carpeta, exist_ok=True)
    ruta = os.path.join(carpeta, "Leon_del_Alba.glb")
    caras = m.escribir(ruta)
    print("ok", ruta, "triángulos:", caras, "piezas:", len(m.orden), "animaciones:", len(m.anims))


if __name__ == "__main__":
    main()
