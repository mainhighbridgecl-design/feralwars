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
    m.bisel = 0.32
    m.luz("Sol", LUZ_ORO, 5.0)
    m.luz("Alba", LUZ_BLANCA, 7.0)

    def punta(a, b, ancho, grosor, col, arriba=(0, 1, 0), mat="Armadura"):
        """Púa con punta de verdad (pirámide)."""
        m.viga(a, b, ancho, grosor, col, punta=0.0, arriba=arriba, mat=mat)

    def sol_emblema(c, r, normal, cols=(G2, G1, G0)):
        """Sol de ocho rayos con punta, sobre un disco, y el centro de luz. normal = 'z', 'x+' o 'x-'."""
        if normal == "z":
            eu, ev, en = (1, 0, 0), (0, 1, 0), (0, 0, 1)
        else:
            sg = 1 if normal == "x+" else -1
            eu, ev, en = (0, 0, -sg), (0, 1, 0), (sg, 0, 0)
        P = lambda u, v, w=0.0: tuple(c[i] + eu[i] * u + ev[i] * v + en[i] * w for i in range(3))
        rot = (0, 0, 0) if normal == "z" else (0, 90 if normal == "x+" else -90, 0)
        m.bloque(P(0, 0), (r * 1.25, r * 1.25, 1.4), cols[0], rot=rot)
        m.bloque(P(0, 0), (r * 1.25, r * 1.25, 1.4), cols[0], rot=(rot[0], rot[1], 45))
        for k in range(8):
            a = math.tau * k / 8 + math.pi / 8
            largo = r * (1.45 if k % 2 == 0 else 1.15)
            punta(P(math.cos(a) * r * 0.45, math.sin(a) * r * 0.45, 0.2), P(math.cos(a) * largo, math.sin(a) * largo, 0.2),
                  r * 0.42, 1.2, cols[1], arriba=en)
        m.bloque(P(0, 0, 0.7), (r * 0.8, r * 0.8, 1.2), cols[2], rot=(rot[0], rot[1], 45))
        m.bloque(P(0, 0, 1.3), (r * 0.48, r * 0.48, 1.0), LUZ_BLANCA, rot=(rot[0], rot[1], 45), mat="Alba")

    # ================================================================== tórax
    m.pieza("Torax", (0, 50, 8))
    m.viga((0, 48.5, 29), (0, 49.5, 12), 22, 23, N1, punta=0.95)                           # pecho
    m.viga((0, 49.5, 12), (0, 50, -6), 20.5, 21, N1, punta=0.9)                            # costillas
    m.viga((0, 50, -6), (0, 50.5, -21), 18, 18.5, N1, punta=1.08)                          # cintura
    m.viga((0, 50.5, -21), (0, 51, -38), 19.5, 20, N1, punta=0.82)                         # cadera
    m.bloque((0, 38.6, -4), (12, 3, 32), N0)                                               # panza
    # escudos del pecho, uno sobre otro, con vetas de luz entre ellos
    for i in range(5):
        y = 56.5 - i * 4.7
        w = 17.5 - i * 1.5
        m.placa((0, y, 30.6 - i * 0.6), (w, 4.6, 3.0), B0 if i % 2 == 0 else B1, rot=(-14, 0, 0), ahusa=(0.88, 1))
        if i < 4:
            m.bloque((0, y - 2.6, 32.0 - i * 0.6), (w - 3.4, 0.6, 0.8), LUZ_ORO, rot=(-14, 0, 0), mat="Sol")
    sol_emblema((0, 44.5, 34.2), 4.4, "z")
    # placas de los costados, superpuestas e inclinadas, con ribete de oro
    for sx in (-1, 1):
        for k, (z, alto, col) in enumerate(((15, 17, B0), (2, 15.5, B1), (-11, 14, B0))):
            m.placa((sx * 11.2, 50.4 - k * 0.6, z), (2.4, alto, 13.4), col, rot=(0, sx * 7, sx * 5), eje=0,
                    ahusa=(1, 0.9))
            m.bloque((sx * 11.95, 50.4 - k * 0.6 - alto / 2 + 1.2, z), (1.0, 1.3, 12), G1, rot=(0, sx * 7, sx * 5))
            m.bloque((sx * 12.1, 50.4 - k * 0.6 + alto / 2 - 2.2, z + 4.6), (1.0, 1.6, 1.6), G0, rot=(0, sx * 7, sx * 5))
        # cadera: placa grande con el sol
        m.placa((sx * 11.8, 52, -29.5), (3, 19, 18), B0, rot=(0, 0, sx * -9), eje=0, ahusa=(1, 0.84))
        m.placa((sx * 12.6, 44, -21.5), (2.4, 9, 9), B2, rot=(0, sx * -12, sx * -9), eje=0)
        sol_emblema((sx * 13.9, 53, -30), 3.0, "x+" if sx > 0 else "x-")
    # grupa, pecho de abajo
    m.placa((0, 51.5, -38.8), (16, 16, 2.6), B1, rot=(8, 0, 0), ahusa=(0.84, 1))
    m.bloque((0, 52, -40.3), (6, 6, 1.2), G1, rot=(8, 0, 45))
    m.placa((0, 37.4, 19), (15, 2.4, 15), B2, eje=1, ahusa=(0.8, 0.9))
    # lomo: placas con borde y púas de oro con punta entre ellas
    for i, z in enumerate((21, 9, -3, -15, -27)):
        w = 21 - abs(i - 1) * 1.4
        m.placa((0, 60.6 - abs(i - 2) * 0.3, z), (w, 3.4, 11.4), B0 if i % 2 == 0 else B1, rot=(-9, 0, 0), eje=1,
                ahusa=(0.84, 0.9))
        punta((0, 61.8, z - 3.6), (0, 69 - i * 0.7, z - 9.5), 4.2, 3.0, G1 if i % 2 == 0 else G2)
        for sx in (-1, 1):
            m.bloque((sx * (w / 2 - 1.2), 62.1, z + 2.5), (1.4, 0.8, 1.4), G0)              # remaches

    # ================================================================== cuello
    m.pieza("Cuello", (0, 58, 26), padre="Torax")
    m.viga((0, 52, 22), (0, 70, 36), 14.5, 14.5, N1, punta=0.84)
    for i in range(3):
        m.placa((0, 63.5 - i * 4.4, 38.2 - i * 2.6), (11.5 - i, 4.4, 2.6), B1 if i % 2 else B0, rot=(-38, 0, 0),
                ahusa=(0.88, 1))

    # ================================================================== cabeza: planos firmes y puntas
    HY, HZ = 76, 40
    m.pieza("Cabeza", (0, 72, 38), padre="Cuello")
    m.bloque((0, HY, HZ), (17, 13, 15), B2, ahusa=(0.84, 0.9))                              # núcleo
    m.placa((0, 83.2, 41), (18, 3, 16), B0, eje=1, ahusa=(0.78, 0.84), borde=B3)             # tapa
    m.placa((0, 79.2, 48.4), (15, 8.4, 3), B0, rot=(-28, 0, 0), ahusa=(0.72, 1), borde=B3)   # frente
    for sx in (-1, 1):
        m.placa((sx * 9.0, 77, 40.5), (2.4, 10, 13), B1, eje=0, rot=(0, sx * 6, sx * -4), ahusa=(1, 0.86), borde=B3)
    m.placa((0, 77, 32.6), (15, 11, 2.4), B2, borde=B3)
    # hocico ahusado hacia adelante, puente y nariz en cuña
    m.viga((0, 70.6, 45.5), (0, 70.2, 60.5), 14.5, 9.4, B0, punta=0.74)
    m.viga((0, 75.6, 46.5), (0, 75.0, 60.0), 9.4, 2.2, B1, punta=0.58)
    m.bloque((0, 74.7, 60.9), (6.2, 3.0, 2.4), N0, ahusa=(0.5, 1.0))
    m.bloque((0, 76.5, 60.1), (3.6, 0.8, 2.6), B3)
    for sx in (-1, 1):
        m.bloque((sx * 3.5, 67.8, 59.0), (6.0, 4.4, 4.6), B1, ahusa=(0.86, 0.82))           # almohadillas
        punta((sx * 4.3, 66.2, 59.9), (sx * 4.2, 61.6, 60.3), 2.0, 2.0, B0)                    # colmillos
        m.bloque((sx * 1.5, 65.5, 60.6), (1.4, 1.8, 1.2), B0)
        for k in range(2):                                                                    # bigotes de luz
            m.viga((sx * 6.4, 69.6 - k * 1.6, 57.4), (sx * 16.5, 70.6 - k * 3.6, 54.5), 0.6, 0.6, LUZ_BLANCA,
                   punta=0.3, mat="Alba", bisel=0)
        # ceño que barre hacia atrás y termina en púa
        m.viga((sx * 1.4, 81.0, 52.2), (sx * 10.2, 82.8, 45.0), 3.8, 3.0, B1, punta=0.55)
        punta((sx * 10.2, 82.8, 45.0), (sx * 14.4, 85.0, 38.5), 2.2, 1.8, B1)
        # cuenca negra y ojo de luz rasgado
        m.bloque((sx * 5.0, 77.8, 51.6), (6.8, 2.8, 1.4), N0, rot=(-20, sx * 10, sx * 12))
        m.bloque((sx * 5.0, 77.9, 52.2), (4.8, 1.3, 0.8), LUZ_BLANCA, rot=(-20, sx * 10, sx * 12), mat="Alba", bisel=0.1)
        m.bloque((sx * 5.7, 78.1, 52.5), (1.6, 1.3, 0.8), LUZ_ORO, rot=(-20, sx * 10, sx * 12), mat="Sol", bisel=0.1)
        # mejillas: placa y dos púas que se abren hacia atrás (como las del dragón)
        m.placa((sx * 8.3, 71.4, 50.5), (3, 9, 11), B1, rot=(0, sx * 12, sx * 6), eje=0, ahusa=(1, 0.8), borde=B3)
        punta((sx * 8.6, 69.6, 46.5), (sx * 17.5, 67.0, 37.5), 5.4, 2.6, B0, arriba=(0, 1, 0))
        punta((sx * 9.0, 74.2, 44.0), (sx * 16.5, 76.4, 35.5), 4.2, 2.2, B1, arriba=(0, 1, 0))
        # orejas en punta
        punta((sx * 7.6, 82.4, 38.6), (sx * 10.4, 91.5, 36.4), 6.0, 2.4, B0, arriba=(0, 0, 1))
        punta((sx * 7.7, 83.2, 39.6), (sx * 10.0, 89.4, 38.0), 3.4, 1.0, N1, arriba=(0, 0, 1))
    # diadema del sol: banda, cinco rayos curvos con punta y la gema del alba
    m.placa((0, 85.8, 46.0), (16.5, 2.2, 3.2), G1, rot=(-16, 0, 0), borde=None)
    for k in range(5):
        a = math.radians(-50 + k * 25)
        x0 = math.sin(a) * 7.2
        alto = 9.5 if k == 2 else (7.5 if k in (1, 3) else 5.5)
        pts = [(x0, 86.6, 45.6 - abs(x0) * 0.25), (x0 * 1.12, 86.6 + alto * 0.55, 44.2 - abs(x0) * 0.3),
               (x0 * 1.28, 86.6 + alto, 41.0 - abs(x0) * 0.35)]
        m.cuerno(pts, 3.4 if k == 2 else 2.8, 2.0, [G1, G0])
    m.bloque((0, 88.8, 47.1), (5.4, 5.4, 1.6), G2, rot=(-16, 0, 45))
    m.bloque((0, 88.8, 48.0), (3.2, 3.2, 1.4), LUZ_BLANCA, rot=(-16, 0, 45), mat="Alba")

    m.pieza("Mandibula", (0, 67, 46), padre="Cabeza")
    m.viga((0, 64.4, 46.5), (0, 64.0, 58.8), 12.6, 3.4, B1, punta=0.74)
    m.bloque((0, 66.0, 53.4), (9.6, 1.0, 10.0), N0, ahusa=(0.8, 1))
    for sx in (-1, 1):
        punta((sx * 3.4, 65.8, 57.6), (sx * 3.4, 69.2, 57.8), 1.7, 1.7, B0)
    m.bloque((0, 62.4, 55.4), (7, 2.2, 4.6), B0, ahusa=(0.8, 0.8))

    m.pieza("Fulgor", (0, 66.8, 54), padre="Cabeza")
    m.bloque((0, 66.8, 54), (8, 1.6, 8), LUZ_ORO, mat="Sol", bisel=0)

    m.pieza("Rayo_solar", (0, 66.8, 60), padre="Cabeza")
    m.viga((0, 66.8, 60), (0, 66.8, 132), 9, 9, LUZ_ORO, punta=2.4, mat="Sol", bisel=0)
    m.viga((0, 66.8, 60), (0, 66.8, 132), 4, 4, LUZ_BLANCA, punta=2.0, mat="Alba", bisel=0)
    for k in range(6):
        z, r = 68 + k * 11, 6 + k * 1.6
        for j in range(8):
            a = math.tau * j / 8
            m.bloque((math.cos(a) * r, 66.8 + math.sin(a) * r, z), (r * 0.8, 1.2, 1.2), LUZ_ORO,
                     rot=(0, 0, math.degrees(a) + 90), mat="Sol", bisel=0)

    # ================================================================== melena: mechones curvos que terminan en punta
    MC = (0, 73, 33)
    m.pieza("Melena", MC, padre="Cuello")
    capas = ((12, 9.5, 13, 7.6, 2.8, [G1, G0, G0], 2, 0.30), (14, 12, 18, 8.4, 2.6, [G2, G1, G0], -2, 0.45),
             (16, 14, 22, 7.8, 2.4, [G2, G2, G1], -6, 0.62))
    for c, (n, r0, largo, ancho, grosor, cols, z0, atras) in enumerate(capas):
        for i in range(n):
            a = math.tau * (i + 0.5 * (c % 2)) / n + math.pi / 2
            ca, sa = math.cos(a), math.sin(a)
            abajo = sa < -0.4
            L = largo * (0.78 if abajo else 1.0)
            a0 = (MC[0] + ca * r0 * 0.66, MC[1] + sa * r0 * 0.66, MC[2] + z0)
            cae = -2.6 if abajo else -0.8 * max(0.0, ca * ca)      # los de los lados caen un poco
            pts = [a0,
                   (a0[0] + ca * L * 0.42, a0[1] + sa * L * 0.42 + cae * 0.3, a0[2] - atras * L * 0.25),
                   (a0[0] + ca * L * 0.78, a0[1] + sa * L * 0.78 + cae * 0.7, a0[2] - atras * L * 0.55),
                   (a0[0] + ca * L * 1.0, a0[1] + sa * L * 1.0 + cae, a0[2] - atras * L * 0.95)]
            m.cuerno(pts, ancho, grosor, cols, arriba=(0, 0, 1))
    # tapa de atrás (estrella) para que no se vea el hueco
    m.placa((0, 73, 23.5), (22, 22, 2.4), G2, borde=G3)
    m.placa((0, 73, 23.5), (22, 22, 2.4), G2, rot=(0, 0, 45), borde=G3)
    # mechones que siguen por la nuca y caen sobre los hombros
    for fila in range(3):
        for sx in (-1, 0, 1):
            z = 25 - fila * 7
            a0 = (sx * 6.5, 72 - fila * 3 - abs(sx) * 2, z)
            pts = [a0, (sx * 9.5, a0[1] - 3, z - 5), (sx * 12.5, a0[1] - 7, z - 9.5), (sx * 14.5, a0[1] - 12, z - 12)]
            m.cuerno(pts, 9.4, 2.6, [(G1, G2, G2)[fila], G1, G0])

    # ================================================================== el sol de la espalda
    SC = (0, 73, 21.5)
    m.pieza("Sol", SC, padre="Cuello")
    n = 32
    for i in range(n):
        a = math.tau * i / n
        r = 31
        m.bloque((math.cos(a) * r, SC[1] + math.sin(a) * r, SC[2]), (r * math.tau / n + 0.25, 3.4, 2.6),
                 G1 if i % 2 else G2, rot=(0, 0, math.degrees(a) + 90))
        m.bloque((math.cos(a) * (r - 2.5), SC[1] + math.sin(a) * (r - 2.5), SC[2] + 0.5), ((r - 2.5) * math.tau / n, 1.0, 1.4),
                 LUZ_ORO, rot=(0, 0, math.degrees(a) + 90), mat="Sol", bisel=0)
    for i in range(16):
        a = math.tau * i / 16 + math.pi / 2
        if math.sin(a) < -0.4:
            continue
        largo = 15 if i % 2 == 0 else 9
        d = (math.cos(a), math.sin(a), 0.0)
        b = (d[0] * 32.5, SC[1] + d[1] * 32.5, SC[2])
        p = (d[0] * (32.5 + largo), SC[1] + d[1] * (32.5 + largo), SC[2])
        punta(b, p, 6.4 if i % 2 == 0 else 4.4, 2.6, G1, arriba=(0, 0, 1))
        punta((b[0], b[1], b[2] + 1.0), (p[0] - d[0] * 2, p[1] - d[1] * 2, p[2] + 1.0), 2.6, 1.0, LUZ_ORO,
              arriba=(0, 0, 1), mat="Sol")

    # ================================================================== destellos que flotan
    m.pieza("Destellos", (0, 60, 0), padre="Torax")
    for k in range(12):
        a = math.tau * k / 12
        r = 24 + (k % 3) * 4
        c = (math.cos(a) * r, 60 + (k % 4) * 7 - 6, math.sin(a) * r * 1.3)
        mat, col = ("Alba", LUZ_BLANCA) if k % 2 else ("Sol", LUZ_ORO)
        m.bloque((c[0], c[1] + 0.9, c[2]), (1.8, 1.8, 1.8), col, ahusa=(0, 0), mat=mat, bisel=0)
        m.bloque((c[0], c[1] - 0.9, c[2]), (1.8, 1.8, 1.8), col, base=(0, 0), mat=mat, bisel=0)

    # ================================================================== patas largas con zarpas grandes
    def zarpa(x, y, z):
        m.viga((x, y + 3.4, z - 6.5), (x, y + 3.0, z + 5.0), 12, 6.2, N1, punta=0.86)          # palma
        m.placa((x, y + 6.8, z - 0.8), (10, 1.4, 9.5), B1, eje=1, ahusa=(0.86, 0.9))
        for dx in (-4.2, -1.4, 1.4, 4.2):
            m.viga((x + dx, y + 2.6, z + 3.4), (x + dx * 1.06, y + 2.2, z + 9.4), 2.9, 4.2, G0, punta=0.72)   # dedo
            m.cuerno([(x + dx * 1.06, y + 2.6, z + 9.0), (x + dx * 1.08, y + 1.8, z + 11.4),
                      (x + dx * 1.1, y + 0.3, z + 12.6)], 2.3, 2.2, [G2, G2])                              # garra
        m.cuerno([(x, y + 3.0, z - 6.8), (x, y + 1.8, z - 9.2), (x, y + 0.4, z - 10.2)], 3.0, 2.6, [G1, G2])  # espolón

    for sx in (-1, 1):
        L = "D" if sx > 0 else "I"
        # ------- delanteras
        m.pieza("Brazo_Delantera_" + L, (sx * 12, 52, 22), padre="Torax")
        m.viga((sx * 12, 52, 21), (sx * 12, 32, 18.5), 10.5, 11.5, B1, punta=0.78)
        m.placa((sx * 14.6, 54, 22), (4, 16, 17), B0, rot=(0, sx * 5, sx * 14), eje=0, ahusa=(1, 0.84))      # hombrera
        m.placa((sx * 16.4, 50, 24.5), (3, 10, 11), B2, rot=(0, sx * 8, sx * 22), eje=0)
        punta((sx * 15.6, 60.5, 23.5), (sx * 18.8, 67.5, 17.5), 4.0, 3.0, G1)                                # púas
        punta((sx * 16.2, 58.5, 17.5), (sx * 19.2, 63.0, 11.0), 3.0, 2.4, G2)
        sol_emblema((sx * 17.0, 54.5, 22.5), 2.6, "x+" if sx > 0 else "x-")
        m.pieza("Codo_Delantera_" + L, (sx * 12, 32, 18.5), padre="Brazo_Delantera_" + L)
        m.bloque((sx * 12, 32, 18.5), (9, 6, 9), N0)
        punta((sx * 12, 33, 14.5), (sx * 12, 30.5, 7.5), 4.4, 3.4, B1)                                      # púa del codo
        m.viga((sx * 12, 32, 18.5), (sx * 12, 12, 22), 8.6, 8.6, N2, punta=0.84)
        m.placa((sx * 12, 22.5, 24.0), (7.6, 15, 2.4), B1, ahusa=(0.8, 1))
        m.placa((sx * 12, 15, 22.3), (9.8, 2.8, 9.8), G0, eje=1, borde=None)
        m.bloque((sx * 12, 15, 27.4), (2.2, 2.2, 0.8), LUZ_ORO, rot=(0, 0, 45), mat="Sol", bisel=0.1)
        m.pieza("Muneca_Delantera_" + L, (sx * 12, 12, 22), padre="Codo_Delantera_" + L)
        m.viga((sx * 12, 12.5, 22.2), (sx * 12, 6.5, 23.6), 7.6, 7.6, N0, punta=0.95)
        m.pieza("Garra_Delantera_" + L, (sx * 12, 6, 24), padre="Muneca_Delantera_" + L)
        zarpa(sx * 12, 0.0, 26.0)
        # ------- traseras
        m.pieza("Brazo_Trasera_" + L, (sx * 12, 50, -30), padre="Torax")
        m.viga((sx * 12.2, 52, -31), (sx * 12, 31, -23.5), 10.5, 15, B0, punta=0.62)                        # muslo
        m.placa((sx * 17.0, 45, -28.5), (2.4, 14, 13), B1, rot=(12, 0, sx * -6), eje=0, ahusa=(1, 0.8))
        m.pieza("Codo_Trasera_" + L, (sx * 12, 31, -23.5), padre="Brazo_Trasera_" + L)
        m.bloque((sx * 12, 31, -23.5), (8, 6, 8), N0)
        m.viga((sx * 12, 31, -23.5), (sx * 12, 15, -37), 7.8, 7.8, N2, punta=0.84)
        m.placa((sx * 12, 22, -32.0), (6.4, 12, 2.4), B1, rot=(-42, 0, 0), ahusa=(0.8, 1))
        m.pieza("Muneca_Trasera_" + L, (sx * 12, 15, -37), padre="Codo_Trasera_" + L)
        punta((sx * 12, 16, -39.5), (sx * 12, 14.5, -45.5), 4.0, 3.2, B1)                                  # púa del corvejón
        m.viga((sx * 12, 15.5, -37), (sx * 12, 6, -32), 7.0, 7.0, N1, punta=0.95)
        m.placa((sx * 12, 10.5, -34.6), (8.4, 2.4, 8.4), G0, rot=(-25, 0, 0), eje=1, borde=None)
        m.pieza("Garra_Trasera_" + L, (sx * 12, 6, -32), padre="Muneca_Trasera_" + L)
        zarpa(sx * 12, 0.0, -30.5)

    # ================================================================== cola con púas y la llama del sol
    pts = [(0, 52, -38), (0, 47, -47), (0, 41, -55), (0, 37, -64), (0, 36, -73), (0, 38, -82), (0, 43, -90),
           (0, 50, -96), (0, 57, -99)]
    padre = "Torax"
    for i in range(8):
        nm = "Cola_%02d" % i
        m.pieza(nm, pts[i], padre=padre)
        g0 = 8.0 - i * 0.62
        g1 = 8.0 - (i + 1) * 0.62
        m.viga(pts[i], pts[i + 1], g0, g0, N1, punta=g1 / g0)
        mid = tuple((pts[i][j] + pts[i + 1][j]) / 2 for j in range(3))
        ang = math.degrees(math.atan2(pts[i + 1][1] - pts[i][1], -(pts[i + 1][2] - pts[i][2])))
        m.placa((0, mid[1] + g0 * 0.5, mid[2]), (g0 * 0.9, 1.6, 7.2), B1 if i % 2 else B0, rot=(-ang, 0, 0), eje=1,
                ahusa=(0.8, 0.86))
        nrm = (0, math.cos(math.radians(ang)), math.sin(math.radians(ang)))
        b = (0, mid[1] + g0 * 0.5 + 0.6, mid[2] + 1.5)
        punta(b, (0, b[1] + nrm[1] * (5.2 - i * 0.35), b[2] + nrm[2] * (5.2 - i * 0.35) - 3.0), 3.0, 2.0,
              G2 if i % 2 else G1)
        padre = nm
    m.pieza("Llama", pts[8], padre="Cola_07")
    t = pts[8]
    m.placa((t[0], t[1] + 1.4, t[2]), (7, 4.4, 7), G1, eje=1, borde=None)
    for capa, (n, alto, col, r, an) in enumerate(((8, 12, G2, 5.0, 3.8), (7, 16, G1, 3.4, 3.2), (5, 20, G0, 1.8, 2.6))):
        for k in range(n):
            a = math.tau * (k + capa * 0.37) / n
            b0 = (t[0] + math.cos(a) * r * 0.45, t[1] + 3.0, t[2] + math.sin(a) * r * 0.45)
            pts_l = [b0, (t[0] + math.cos(a) * r * 0.95, t[1] + alto * 0.5, t[2] + math.sin(a) * r * 0.95 - 1.2),
                     (t[0] + math.cos(a) * r * 0.7, t[1] + alto, t[2] + math.sin(a) * r * 0.7 - 3.2)]
            m.cuerno(pts_l, an, 2.2, [col, col])
    punta((t[0], t[1] + 3, t[2]), (t[0], t[1] + 22, t[2] - 2.5), 3.0, 3.0, LUZ_BLANCA, mat="Alba")
    punta((t[0], t[1] + 3, t[2]), (t[0], t[1] + 16, t[2] - 1.5), 5.0, 5.0, LUZ_ORO, mat="Sol")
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
