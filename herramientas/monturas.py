"""Monturas (las mismas para todas las razas): modelos de vóxeles, .glb para Godot, íconos y una hoja para verlas.

Uso:  python3 herramientas/monturas.py

- arte3d/monturas/<id>/{quieto,camina1,camina2}.glb   (montura.gd los carga y alterna camina1/camina2 al trotar)
  y, en las que vuelan, vuela.glb (alas abiertas). Cada .glb trae la montura en partes con su punto de giro
  (cabeza, orejas, párpados, cola, alas: herramientas/monturas_vivas.py) para que montura.gd la haga respirar,
  parpadear, mover las orejas y aletear o planear.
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

# Lince, lobo y jabalí: el mismo diseño que sus minijefes salvajes (herramientas/minijefes_monturas.py: manchas,
# cicatrices, ojos que brillan, melena, colmillos), con la silla encima. Se exportan en alta resolución, como ellos.
SALVAJES = {"lince", "lobo", "jabali"}
_mj = None


def _minijefes():
    global _mj
    if _mj is None:
        spec = importlib.util.spec_from_file_location("minijefes_monturas", os.path.join(AQUI, "minijefes_monturas.py"))
        _mj = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(_mj)
    return _mj


def _salvaje(base, paso):
    m = vx.Model()
    m.v = dict(_minijefes().ANIMALES[base]({0: "quieto", 1: "camina1", -1: "camina2"}[paso]))
    return m


def _vivas():
    global _rv
    if _rv is None:
        spec = importlib.util.spec_from_file_location("monturas_vivas", os.path.join(AQUI, "monturas_vivas.py"))
        _rv = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(_rv)
    return _rv


_rv = None


def _piezas():
    """Lo de este archivo que usa monturas_vivas.py (silla, patas, vóxeles, diseños de los minijefes)."""
    import types
    return types.SimpleNamespace(vx=vx, silla=silla, patas=patas, _minijefes=_minijefes)


def lince(cuadro="quieto"):
    return _vivas().salvaje(_piezas(), "lince", cuadro, (21, (176, 46, 46), ORO))


def lobo(cuadro="quieto"):
    return _vivas().salvaje(_piezas(), "lobo", cuadro, (22, (52, 86, 170), (230, 230, 240)))


def _sin_cresta(v):
    """La cresta de cerdas del jabalí se corta donde va la silla y el jinete."""
    return [k for k in v if k[0] in (7, 8) and k[1] >= 20 and -2 <= k[2] <= 12]


def jabali(cuadro="quieto"):
    return _vivas().salvaje(_piezas(), "jabali", cuadro, (20, (70, 130, 60), ORO), _sin_cresta)


def dragon_esmeralda(cuadro="quieto"):
    return _vivas().dragon(_piezas(), cuadro)


MONTURAS = [("lince", lince), ("lobo", lobo), ("jabali", jabali), ("dragon_esmeralda", dragon_esmeralda)]
VUELAN = {"dragon_esmeralda"}


# ------------------------------------------------------------------ salida

def _modelo(r):
    m = vx.Model()
    m.v = _vivas().plano(r)
    return m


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
    rv = _vivas()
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
        for viejo in ("vuela1.glb", "vuela2.glb"):     # antes: dos cuadros de alas; ahora las alas se mueven solas
            for arch in (viejo, viejo + ".import"):
                if os.path.exists(os.path.join(carpeta, arch)):
                    os.remove(os.path.join(carpeta, arch))
        cuadros = [t for t, _ in CUADROS] + (["vuela"] if mid in VUELAN else [])
        tri = 0
        for tag in cuadros:
            r, asiento = fn(tag)
            partes = rv.mallas(r)
            rv.escribir_glb(os.path.join(carpeta, f"{tag}.glb"), r, partes)
            tri += sum(len(p[4]) // 3 for p in partes.values())
        r, asiento = fn("quieto")
        m = _modelo(r)
        sillas[mid] = round((asiento - CADERA) / 24.0, 3)
        icono = vx.render(m, 3)
        icono.thumbnail((256, 256), Image.LANCZOS)
        lienzo = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
        lienzo.paste(icono, ((256 - icono.width) // 2, (256 - icono.height) // 2))
        lienzo.save(os.path.join(hud, f"{mid}.png"))
        filas.append([vx.render(_modelo(fn("camina1")[0]), 3), vx.render(m, 3),
                      vx.render(con_jinete(m, asiento, gato[0], gato[2]), 3),
                      vx.render(con_jinete(m, asiento, perro[0], perro[2]), 3)])
        if mid in VUELAN:                              # volando, con el gato encima
            filas[-1].append(vx.render(con_jinete(_modelo(fn("vuela")[0]), asiento, gato[0], gato[2]), 3))
        print("ok", mid, "triángulos:", tri, "silla:", sillas[mid])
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
