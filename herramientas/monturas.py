"""Monturas (las mismas para todas las razas): modelos de vóxeles, .glb para Godot, íconos y una hoja para verlas.

Uso:  python3 herramientas/monturas.py

- arte3d/monturas/<id>/{quieto,camina1,camina2}.glb   (montura.gd los carga y alterna camina1/camina2 al trotar)
  y, en las que vuelan, vuela1.glb / vuela2.glb (alas abiertas arriba / abajo: aletea en el aire)
- arte/hud/monturas/<id>.png                         (ícono de la pestaña Monturas)
- referencias/monturas/monturas.png                  (cada montura sola y con un gato y un perro encima)

Mismo formato que los personajes (exportar_3d.py): 1 vóxel = 1/24 de bloque, frente a +Z, pies en y = 0.
Todas tienen el lomo de x = -2 a 17 (centro 7,5, como el torso del personaje) y la silla centrada en z = 5,5:
así el jinete (piernas en x 1..13, z 3..8, cadera en y = 11) queda sentado con las piernas dentro del lomo.
La silla de cada una (forja.py MONTURAS "silla") = (alto del asiento - 11) / 24 bloques: lo que se sube al jinete.
"""
import importlib.util, os, random, sys

from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.argv = sys.argv[:1]
_spec = importlib.util.spec_from_file_location("exportar_3d", os.path.join(AQUI, "exportar_3d.py"))
e3 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(e3)
pv2 = e3.pv2
vx = pv2.vx

CENTRO = (7.5, 5.5)            # centro de la silla (x, z): el mismo que el del torso del personaje
CADERA = 11                    # alto de la cadera del personaje (sus piernas van de y 0 a 11)
CUADROS = [("quieto", 0), ("camina1", 1), ("camina2", -1)]
CUADROS_VUELO = [("vuela1", "arriba"), ("vuela2", "abajo")]   # solo las que vuelan (forja.py MONTURAS_QUE_VUELAN)

CUERO, CUERO_D, ORO, BLANCO, NEGRO, ROSA = (120, 72, 40), (86, 50, 28), (236, 190, 70), (248, 246, 238), (28, 22, 24), (220, 130, 140)


def osc(c, f=0.75):
    return tuple(int(v * f) for v in c)


def cla(c, f=1.2):
    return tuple(min(255, int(v * f)) for v in c)


# ------------------------------------------------------------------ piezas comunes

def patas(m, alto, delante, detras, pelo, pie, paso, ancho=5):
    """Cuatro patas (izquierda x -1..3, derecha x 12..16). Al trotar, delantera izquierda y trasera derecha van
    hacia un lado y las otras dos al revés; la que va adelante se levanta un vóxel."""
    for i, (lx, z0) in enumerate([(-1, delante), (16 - ancho + 1, delante), (-1, detras), (16 - ancho + 1, detras)]):
        sentido = 1 if i in (0, 3) else -1
        dz = 2 * paso * sentido
        dy = 1 if dz > 0 else 0
        m.box(lx, dy, z0 + dz, ancho, alto + 1 - dy, 4, pelo)
        m.box(lx, dy, z0 + dz, ancho, 2, 5, pie)


def silla(m, y, color, borde):
    """Manta que cae por los lados y asiento de cuero encima. Devuelve el alto del asiento (donde va la cadera)."""
    m.box(-3, y, 0, 21, 1, 12, color)                  # manta sobre el lomo
    for x in (-3, 17):
        m.box(x, y - 6, 0, 1, 6, 12, color)           # cae por los lados
        m.box(x, y - 7, 0, 1, 1, 12, borde)
    m.box(-3, y, 0, 21, 1, 1, borde); m.box(-3, y, 11, 21, 1, 1, borde)
    m.box(0, y + 1, 1, 15, 1, 10, CUERO)               # asiento
    m.box(0, y + 1, 1, 15, 3, 1, CUERO_D)              # respaldo
    m.box(5, y + 1, 10, 5, 3, 1, CUERO_D)              # pomo
    m.box(6, y + 3, 10, 3, 1, 1, ORO)
    for x in (-4, 18):                                 # estribos
        m.box(x, y - 9, 6, 1, 3, 1, ORO)
    return y + 2


def ojos(m, xs, y, z, iris):
    for x in xs:
        m.box(x, y, z, 2, 2, 1, iris)
        m.put(x + (1 if x < 7 else 0), y, z, NEGRO)
        m.put(x + (0 if x < 7 else 1), y + 1, z, BLANCO)


# ------------------------------------------------------------------ las cuatro monturas

def lince(paso=0):
    m = vx.Model(); b = m.box
    PEL, PEL2, CLA = (206, 160, 104), (170, 122, 72), (246, 232, 206)
    patas(m, 9, 13, -5, PEL, CLA, paso)
    b(-2, 9, -7, 19, 12, 25, PEL)                      # lomo y 0..20
    b(-1, 8, -6, 17, 1, 23, CLA)                       # panza
    rnd = random.Random(7)
    for _ in range(46):                                # manchas
        x, y, z = rnd.choice([(-2, rnd.randint(10, 19), rnd.randint(-6, 16)), (16, rnd.randint(10, 19), rnd.randint(-6, 16)),
                              (rnd.randint(-1, 15), 20, rnd.randint(-6, 16))])
        m.put(x, y, z, PEL2)
    b(0, 13, 15, 15, 9, 6, PEL)                        # cuello
    b(0, 16, 19, 15, 11, 8, PEL)                       # cabeza
    b(-2, 15, 20, 2, 7, 5, CLA); b(15, 15, 20, 2, 7, 5, CLA)   # barbas de las mejillas
    b(3, 16, 27, 9, 5, 3, CLA)                         # hocico
    b(6, 20, 29, 3, 1, 1, ROSA)                        # nariz
    b(5, 16, 29, 5, 1, 1, NEGRO)                       # boca
    ojos(m, (2, 11), 22, 27, (150, 200, 70))
    for x in (1, 11):                                  # orejas con mechón negro
        b(x, 27, 21, 3, 4, 3, PEL); b(x + 1, 27, 22, 1, 3, 1, ROSA); b(x + 1, 31, 22, 1, 3, 1, NEGRO)
    b(5, 17, -10, 5, 4, 3, PEL); b(5, 17, -11, 5, 4, 1, NEGRO)   # cola corta con punta negra
    return m, silla(m, 21, (176, 46, 46), ORO)


def lobo(paso=0):
    m = vx.Model(); b = m.box
    PEL, PEL2, CLA = (140, 142, 154), (96, 98, 112), (222, 222, 228)
    patas(m, 10, 13, -5, PEL, PEL2, paso)
    b(-2, 10, -7, 19, 12, 25, PEL)                     # lomo y 10..21
    b(-1, 9, -6, 17, 1, 23, CLA)
    b(-2, 18, 10, 19, 6, 8, PEL2)                      # melena del cuello
    b(0, 14, 15, 15, 10, 6, PEL)
    b(0, 18, 19, 15, 10, 7, PEL)                       # cabeza
    b(3, 18, 26, 9, 5, 6, PEL)                         # hocico largo
    b(3, 18, 26, 9, 2, 6, CLA)
    b(6, 22, 31, 3, 2, 1, NEGRO)                       # nariz
    ojos(m, (2, 11), 24, 26, (240, 196, 60))
    for x in (1, 11):                                  # orejas puntiagudas
        b(x, 28, 21, 3, 3, 3, PEL); b(x + 1, 31, 22, 1, 2, 1, PEL); b(x + 1, 28, 23, 1, 2, 1, ROSA)
    for i in range(7):                                 # cola espesa, cae hacia atrás
        b(5, 18 - i, -8 - i * 2, 5, 4, 2, PEL if i < 5 else CLA)
    return m, silla(m, 22, (52, 86, 170), (230, 230, 240))


def jabali(paso=0):
    m = vx.Model(); b = m.box
    PEL, PEL2, CLA = (112, 80, 58), (74, 52, 38), (150, 116, 90)
    patas(m, 7, 12, -5, PEL2, NEGRO, paso, ancho=5)
    b(-2, 7, -7, 19, 13, 24, PEL)                      # lomo y 7..19 (más bajo y ancho)
    b(-3, 9, -4, 21, 9, 18, PEL)
    b(-1, 6, -5, 17, 1, 21, PEL2)
    for z in range(-6, 17, 2):                         # cerdas del lomo
        m.put(7, 20, z, PEL2); m.put(8, 20, z + 1, PEL2)
    b(0, 9, 16, 15, 11, 8, PEL)                        # cabeza grande y baja
    b(3, 9, 24, 9, 6, 4, CLA)                          # jeta
    b(4, 11, 28, 7, 4, 1, (200, 140, 130))
    m.put(5, 12, 28, NEGRO); m.put(9, 12, 28, NEGRO)
    for x in (1, 13):                                  # colmillos
        b(x, 10, 25, 1, 2, 2, BLANCO); m.put(x, 12, 26, BLANCO); m.put(x, 13, 26, BLANCO)
    ojos(m, (2, 11), 16, 24, (40, 30, 20))
    for x in (0, 12):
        b(x, 20, 18, 3, 3, 2, PEL2)                    # orejas
    b(7, 14, -9, 1, 4, 2, PEL2); b(7, 13, -10, 2, 1, 1, NEGRO)   # colita
    return m, silla(m, 20, (70, 130, 60), ORO)


def ala_abierta(m, lado, alas, VD, MEMBRANA):
    """Ala extendida desde el costado (x -3 o 17) hacia afuera, 15 vóxeles; la punta sube o baja según `alas`."""
    pend = 0.55 if alas == "arriba" else -0.45
    for d in range(1, 16):
        x = -3 - d if lado < 0 else 17 + d
        y = 20 + int(round(pend * d))
        z0 = -4 + int(d * 0.6)                    # el borde de atrás se acerca a la punta
        for z in range(z0, 13):
            m.put(x, y, z, MEMBRANA)
        m.put(x, y + 1, 12, VD); m.put(x, y, 12, VD)    # hueso del borde de adelante
        if d % 4 == 0:
            for z in range(z0, 12):
                m.put(x, y, z, VD)                # varillas
    m.put(-19 if lado < 0 else 33, 20 + int(round(pend * 16)) + 1, 12, ORO)


def dragon_esmeralda(paso=0, alas=None):
    """alas=None: de pie, alas plegadas. "arriba" / "abajo": volando (alas abiertas, patas recogidas)."""
    m = vx.Model(); b = m.box
    V1, V2, VD, VL = (52, 160, 84), (40, 140, 72), (24, 92, 50), (120, 210, 120)
    ORO_D, MARFIL = (206, 146, 42), (246, 236, 204)
    patas(m, 9, 13, -6, V2, VD, 0 if alas else paso, ancho=5)
    if alas:
        m.v = {k: c for k, c in m.v.items() if k[1] >= 5}          # patas recogidas
        for (x, y, z), c in list(m.v.items()):
            if y in (5, 6):
                m.v[(x, y, z)] = VD
    b(-2, 9, -8, 19, 13, 27, V1)                       # lomo y 9..21
    b(0, 8, -6, 15, 1, 23, ORO)                        # panza dorada
    for z in range(-7, 18, 3):
        b(-2, 9, z, 19, 1, 1, VD)                      # escamas oscuras en franjas
    rnd = random.Random(11)
    for _ in range(40):
        m.put(rnd.choice([-2, 16]), rnd.randint(10, 20), rnd.randint(-7, 17), V2)
    for lado in (-1, 1):                               # alas: abiertas al volar, plegadas a los lados si no
        if alas:
            ala_abierta(m, lado, alas, VD, (60, 120, 90))
            continue
        x = -5 if lado < 0 else 18
        b(x, 14, -6, 2, 10, 16, VD)
        b(x, 15, -5, 2, 8, 14, (60, 120, 90))
        for z in range(-6, 10, 4):
            b(x, 24, z, 2, 1, 2, VD)
        b(x, 24, 10, 2, 4, 2, VD); b(x, 28, 11, 2, 1, 1, ORO)
    for i in range(5):                                 # cuello largo
        b(1, 15 + i * 2, 16 + i * 2, 13, 7, 4, V1)
        b(5, 15 + i * 2, 20 + i * 2, 5, 3, 1, ORO)
    b(0, 25, 24, 15, 9, 9, V1)                         # cabeza
    b(3, 24, 33, 9, 5, 4, V1)                          # hocico
    b(3, 24, 33, 9, 1, 4, ORO)
    m.put(4, 28, 36, NEGRO); m.put(10, 28, 36, NEGRO)  # narinas
    ojos(m, (1, 12), 29, 33, (255, 236, 80))
    for x in (1, 12):                                  # cuernos de marfil
        b(x, 34, 25, 2, 3, 2, MARFIL); b(x, 37, 24, 2, 2, 2, MARFIL); m.put(x, 39, 23, ORO_D)
    for z in range(-7, 0, 2):
        b(7, 22, z, 1, 2, 1, ORO)                      # crestas detrás de la silla
    for i in range(10):                                # cola larga con crestas
        y = max(9, 16 - i)
        b(4 + i // 4, y, -9 - i * 2, 7 - i // 2, 4, 2, V1)
        m.put(7, y + 4, -9 - i * 2, ORO)
    b(6, 9, -30, 3, 3, 2, ORO)
    return m, silla(m, 22, (150, 20, 34), ORO)


MONTURAS = [("lince", lince), ("lobo", lobo), ("jabali", jabali), ("dragon_esmeralda", dragon_esmeralda)]
VUELAN = {"dragon_esmeralda"}


# ------------------------------------------------------------------ salida

def con_jinete(montura, asiento, lado, p):
    """La montura con un personaje sentado (para la hoja de muestra): el personaje sube asiento - CADERA vóxeles."""
    m = vx.Model()
    m.v = dict(montura.v)
    W = 15 + p.get("ancho", 0)
    dx = int(round(CENTRO[0] - W / 2.0))
    jin = pv2.personaje(lado, p, 0)
    for (x, y, z), c in jin.v.items():
        m.v[(x + dx, y + asiento - CADERA, z)] = c
    return m


def main():
    sillas = {}
    hud = os.path.join(RAIZ, "arte", "hud", "monturas")
    ref = os.path.join(RAIZ, "referencias", "monturas")
    os.makedirs(hud, exist_ok=True)
    os.makedirs(ref, exist_ok=True)
    filas = []
    gato = next(r for r in pv2.RAZAS if r[1] == "maine_coon")
    perro = next(r for r in pv2.RAZAS if r[1] == "golden_retriever")
    for mid, fn in MONTURAS:
        carpeta = os.path.join(RAIZ, "arte3d", "monturas", mid)
        os.makedirs(carpeta, exist_ok=True)
        for tag, paso in CUADROS:
            m, asiento = fn(paso)
            P, N, T, C, I = e3.malla(m.v, CENTRO)
            e3.escribir_glb(os.path.join(carpeta, f"{tag}.glb"), f"montura_{mid}_{tag}", P, N, T, C, I)
        if mid in VUELAN:
            for tag, alas in CUADROS_VUELO:
                mv, _ = fn(0, alas)
                P, N, T, C, I = e3.malla(mv.v, CENTRO)
                e3.escribir_glb(os.path.join(carpeta, f"{tag}.glb"), f"montura_{mid}_{tag}", P, N, T, C, I)
        m, asiento = fn(0)
        sillas[mid] = round((asiento - CADERA) / 24.0, 3)
        icono = vx.render(m, 3)
        icono.thumbnail((256, 256), Image.LANCZOS)
        lienzo = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
        lienzo.paste(icono, ((256 - icono.width) // 2, (256 - icono.height) // 2))
        lienzo.save(os.path.join(hud, f"{mid}.png"))
        filas.append([vx.render(fn(1)[0], 3), vx.render(m, 3),
                      vx.render(con_jinete(m, asiento, gato[0], gato[2]), 3),
                      vx.render(con_jinete(m, asiento, perro[0], perro[2]), 3)])
        if mid in VUELAN:                              # volando, con el gato encima
            filas[-1].append(vx.render(con_jinete(fn(0, "arriba")[0], asiento, gato[0], gato[2]), 3))
        print("ok", mid, "caras:", len(I) // 6, "silla:", sillas[mid])
    # hoja: una fila por montura (trotando, quieta, con un gato, con un perro)
    ancho = max(sum(i.width for i in f) + 40 * (len(f) + 1) for f in filas)
    alto = sum(max(i.height for i in f) + 40 for f in filas) + 40
    hoja = Image.new("RGBA", (ancho, alto), (238, 230, 214, 255))
    y = 40
    for f in filas:
        x = 40
        h = max(i.height for i in f)
        for i in f:
            hoja.alpha_composite(i, (x, y + h - i.height))
            x += i.width + 40
        y += h + 40
    hoja.convert("RGB").save(os.path.join(ref, "monturas.png"))
    print("sillas (forja.py MONTURAS):", sillas)


if __name__ == "__main__":
    main()
