"""Personajes estilo "guerrero" (v2): 14 razas, 4 direcciones x 3 cuadros.

Uso: python3 herramientas/personajes_v2.py   (usa herramientas/voxel_base.py)
Escribe arte/personajes/<lado>_<raza>/... (mismos nombres que antes) y
arte/hojas/3_gatos_todas_las_razas.png, 4_perros_todas_las_razas.png,
más referencias/razas_v2.png.
"""
import importlib.util, os, sys
from PIL import Image, ImageDraw, ImageFont

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("vx", sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "voxel_base.py"))
vx = importlib.util.module_from_spec(spec); spec.loader.exec_module(vx)
vx.SS = 2; vx.S = 7 * vx.SS; vx.A = vx.S * 0.866; vx.B = vx.S * 0.5

PINK, BLACK, WHITE = (238, 146, 156), (22, 18, 22), (250, 250, 250)
GOLD = (236, 190, 72)
OJO_BRUJO = (110, 255, 140)       # verde que brilla (está en herramientas/equipo.py BRILLOS)
HUESO_B, HUESO_O = (238, 232, 212), (196, 188, 166)
MADERA_OSC = (66, 44, 52)
LEATHER, LEATHER_D = (110, 72, 44), (80, 52, 32)
# ninja (Husky): traje negro, pañuelo rojo, vendas grises; acero oscuro del shuriken (herramientas/equipo.py lo pinta por rareza)
NINJA_NEGRO, NINJA_NEGRO2, NINJA_VENDA = (38, 38, 46), (26, 26, 32), (92, 92, 104)
NINJA_ROJO, NINJA_ROJO2 = (196, 36, 44), (150, 24, 32)
SAYA, TSUKA = (58, 50, 62), (150, 100, 60)
# samurái (Gato rubio, 14 dic 2026, aprobado por el dueño): armadura de láminas lacadas en rojo con cordones dorados,
# hakama oscuro, casco kabuto con cuernos dorados en V, katana en la mano y vaina negra en la cadera izquierda
SAMURAI_ROJO, SAMURAI_ROJO2 = (182, 36, 44), (128, 22, 30)
HAKAMA, HAKAMA2 = (54, 50, 74), (38, 34, 54)
KABUTO, KABUTO2 = (44, 40, 50), (30, 28, 36)
SAYA_SAMURAI = (34, 30, 38)
ITO, SAMEGAWA = (40, 36, 52), (236, 230, 214)
WOOD = (130, 86, 48)
ACERO_OSC = (62, 64, 72)                     # escopeta del Beagle: cajón y depósito
FOGONAZO, FOGONAZO_L = (255, 150, 50), (255, 230, 140)
BLADE, BLADE_E = (214, 226, 240), (150, 210, 255)


def osc(c, f=0.72):
    return tuple(max(0, min(255, int(v * f))) for v in c)


def cla(c, f=1.25):
    return tuple(max(0, min(255, int(v * f))) for v in c)


# ----------------------------------------------------------------------------- razas
# pelo: base, secundario (rayas/manchas), claro (hocico/pecho); patron: rayas|manchas|puntos|liso|silla|tricolor|mascara
# cola: normal|esponjosa|fina|fina_larga|anillada (gato), rizada|plumosa|nutria|bandera|corta (perro), pompon (Bobtail japonés, id gato_rubio desde el 27 dic 2026)
# orejas: mechon|grandes|normal|caidas|largas|erguidas|chicas
# equipo: armadura|tunica|ligera|gi ; arma: mandoble|baston|baculo|arco|dagas|punos|garrote|maza_escudo|totem|ballesta (escopeta)|hachas|lanza_escudo|ninja|katana
# brujo: túnica morada y negra, capucha, ojos verdes que brillan (equipo.BRILLOS) y colgante de luna (colgante=True)
# ninja (Husky, 13 dic 2026, pedido por el dueño): traje negro (traje_ninja), pañuelo rojo al cuello (bufanda), máscara en el
#   hocico (mascara_ninja), ninjatō en la mano y su vaina a la espalda, shuriken en la otra mano y en el cinturón
# samurái (Gato rubio, 14 dic 2026, pedido por el dueño; antes Callejero con garrote): traje_samurai = do de láminas
#   lacadas con cordones, hombreras sode, faldar kusazuri, hakama y kabuto con cuernos en V; katana y vaina negra
RAZAS = [
    ("gato", "maine_coon", dict(cola="esponjosa", cuerpo="rayas", pelo=(204, 120, 52), pelo2=(150, 78, 34), claro=(244, 222, 186), ojo=(255, 206, 60), patron="rayas", orejas="mechon",
                                equipo="armadura", ropa=(70, 76, 96), ribete=GOLD, capa=(178, 38, 46), arma="mandoble", melena=True)),
    ("gato", "esfinge", dict(antes=True, pelo=(226, 178, 166), pelo2=(198, 146, 140), claro=(240, 200, 190), ojo=(110, 210, 220), patron="liso", orejas="grandes",
                             equipo="tunica", ropa=(104, 58, 160), ribete=GOLD, capa=None, arma="baston", orbe=(255, 120, 40), capucha=False)),
    ("gato", "mau_egipcio", dict(cola="anillada", cuerpo="manchas", pelo=(200, 198, 186), pelo2=(84, 80, 76), claro=(232, 228, 214), ojo=(140, 210, 80), patron="manchas", orejas="normal",
                                 equipo="ligera", ropa=(70, 118, 62), ribete=(180, 150, 90), capa=(52, 92, 48), arma="arco")),
    ("gato", "angora", dict(cola="esponjosa", ojo2=(240, 180, 60), pelo=(246, 246, 240), pelo2=(222, 222, 216), claro=(255, 255, 252), ojo=(90, 160, 240), patron="liso", orejas="normal",
                            equipo="tunica", ropa=(240, 236, 224), ribete=GOLD, capa=(80, 130, 220), arma="baston", orbe=(255, 236, 120), melena=True)),
    ("gato", "gato_negro", dict(antes=True, pelo=(44, 40, 50), pelo2=(30, 28, 34), claro=(70, 64, 78), ojo=(250, 214, 60), patron="liso", orejas="normal",
                                equipo="ligera", ropa=(62, 54, 80), ribete=(150, 150, 170), capa=(170, 34, 44), arma="dagas", bufanda=(170, 34, 44))),
    ("gato", "siames", dict(antes=True, pelo=(238, 224, 198), pelo2=(92, 62, 48), claro=(246, 236, 216), ojo=(90, 150, 240), patron="puntos", orejas="grandes",
                            equipo="gi", ropa=(230, 132, 40), ribete=(110, 66, 36), capa=None, arma="punos")),
    ("gato", "gato_rubio", dict(cola="pompon", cuerpo="rayas", pecho_blanco=True, pelo=(238, 176, 80), pelo2=(204, 130, 52), claro=(250, 226, 180), ojo=(130, 200, 90), patron="rayas", orejas="normal",
                                equipo="ligera", ropa=SAMURAI_ROJO, ribete=GOLD, capa=None, arma="katana",
                                traje_samurai=True, paleta_equipo="samurai")),
    ("perro", "mastin_tibetano", dict(cola="rizada", melena_grande=True, puntos_cejas=(186, 116, 56), pelo=(62, 42, 34), pelo2=(186, 116, 56), claro=(196, 130, 70), ojo=(200, 140, 60), patron="mascara", orejas="chicas",
                                      equipo="armadura", ropa=(110, 116, 128), ribete=(200, 160, 80), capa=(120, 40, 40), arma="maza_escudo", melena=True, ancho=2)),
    ("perro", "golden_retriever", dict(cola="plumosa", flecos=True, pelo=(222, 168, 88), pelo2=(196, 140, 66), claro=(240, 206, 148), ojo=(120, 80, 40), patron="liso", orejas="caidas",
                                       equipo="tunica", ropa=(92, 128, 70), ribete=(170, 120, 70), capa=None, arma="totem", orbe=(120, 240, 140))),
    ("perro", "labrador", dict(cola="nutria", pelo=(122, 76, 46), pelo2=(98, 60, 36), claro=(150, 100, 64), ojo=OJO_BRUJO, patron="liso", orejas="caidas",
                               equipo="tunica", ropa=(78, 40, 112), ribete=(30, 24, 38), capa=(26, 22, 34), arma="baculo", capucha=True,
                               colgante=True, paleta_equipo="brujo")),
    ("perro", "beagle", dict(antes=True, pelo=(178, 104, 50), pelo2=(44, 36, 34), claro=(248, 244, 236), ojo=(120, 70, 36), patron="tricolor", orejas="largas",
                             equipo="ligera", ropa=(74, 110, 60), ribete=(170, 130, 80), capa=(60, 90, 48), arma="ballesta")),
    ("perro", "rottweiler", dict(cola="corta", puntos_cejas=(168, 96, 44), pelo=(36, 32, 34), pelo2=(168, 96, 44), claro=(168, 96, 44), ojo=(150, 90, 40), patron="mascara", orejas="chicas",
                                 equipo="armadura", ropa=(120, 36, 36), ribete=(60, 56, 60), capa=None, arma="hachas", ancho=1, pinchos=True)),
    ("perro", "pastor_aleman", dict(cola="plumosa", hocico_oscuro=True, pelo=(188, 128, 66), pelo2=(46, 38, 34), claro=(214, 166, 104), ojo=(140, 90, 40), patron="silla", orejas="erguidas",
                                    equipo="armadura", ropa=(70, 100, 160), ribete=(220, 220, 230), capa=(44, 66, 120), arma="lanza_escudo")),
    ("perro", "husky_siberiano", dict(antes=True, pelo=(122, 128, 140), pelo2=(70, 74, 84), claro=(244, 246, 250), ojo=(110, 190, 250), patron="mascara", orejas="erguidas",
                                      equipo="ligera", ropa=NINJA_NEGRO, ribete=NINJA_ROJO, capa=None, arma="ninja", bufanda=NINJA_ROJO,
                                      traje_ninja=True, mascara_ninja=True, paleta_equipo="ninja")),
]


# ----------------------------------------------------------------------------- cuerpo
def personaje(lado, p, paso=0, con_arma=True, desnudo=False, empuna=None):
    """paso: 0 quieto, +1 / -1 cuadros de caminata (pierna izq. adelante / atrás),
    "ataque1" / "ataque2": preparación y golpe del ataque básico (POSES_ATAQUE).
    con_arma=False: sin el arma (el equipo la pone aparte, herramientas/equipo.py).
    desnudo=True: el animal tal cual, sin ropa ni arma (así parte el jugador; el equipo se pone encima).
    empuna: las armas de dos manos (ARMAS_DOS_MANOS) se toman con las dos manos al medio (POSES_DOS_MANOS). Por omisión
    solo con el arma puesta; el cuerpo y la ropa que van con esa arma se piden con empuna=True (los "_dos" del juego).
    empuna="pistolas" / "rifle": el arma que cambia de forma del Beagle (MODOS_ARMA) en esa forma."""
    if desnudo:
        con_arma = False
    ataque = paso if isinstance(paso, str) else None
    if empuna is None:
        empuna = con_arma
    # empuna con el nombre de una forma del arma (MODOS_ARMA, el arma del Beagle): esa forma en vez de la de siempre
    forma = empuna if isinstance(empuna, str) else p["arma"]
    if empuna and forma in ARMAS_DOS_MANOS and not (ataque and (ataque.startswith("zarpazo") or ataque.startswith("lanza"))):
        cuadro = ataque or ("quieto" if paso == 0 else "camina")
        m = _personaje(lado, p, (1 if ataque == "ataque2" else 0) if ataque else paso, False, brazos=0, desnudo=desnudo)
        _dos_manos(m, lado, p, 15 + p.get("ancho", 0), cuadro, con_arma, forma)
        return m
    if ataque and ataque.startswith("zarpazo"):
        # zarpazo (sin arma): garras afuera y la pata rasguña de arriba abajo; con dos armas, una mano y luego la otra
        doble = p["arma"] in DOS_MANOS
        cuadro = "ataque1" if ataque == "zarpazo1" else "ataque2"
        m = _personaje(lado, p, 1 if cuadro == "ataque2" else 0, False, brazos=0, desnudo=desnudo)
        W = 15 + p.get("ancho", 0)
        _garras(m, W, ("d", "i") if doble else ("d",), SUBE_MANO[lado])
        _pose_ataque(m, p, cuadro, W, POSES_ZARPAZO["doble" if doble else "simple"][cuadro])
        return m
    if ataque and ataque.startswith("lanza"):
        # lanzamiento (ninja de lejos): igual que el golpe, pero solo se mueve el brazo del shuriken
        m = _personaje(lado, p, 1 if ataque == "lanza2" else 0, con_arma, brazos=0, desnudo=desnudo)
        _pose_ataque(m, p, ataque, 15 + p.get("ancho", 0), POSES_LANZA[p["arma"]][ataque])
        return m
    if ataque:
        # golpe: la pierna izquierda da un paso adelante; los brazos los mueve _pose_ataque
        m = _personaje(lado, p, 1 if ataque == "ataque2" else 0, con_arma, brazos=0, desnudo=desnudo)
        _pose_ataque(m, p, ataque, 15 + p.get("ancho", 0))
        return m
    return _personaje(lado, p, paso, con_arma, brazos=paso, desnudo=desnudo)


def _desnudo(m, lado, p, paso, brazos, W):
    """Cuerpo del animal sin ropa: mismas medidas que el vestido (así calzan las poses y el equipo)."""
    b = m.box
    PEL, PEL2, CLA = p["pelo"], p["pelo2"], p["claro"]
    pata = PEL2 if p["patron"] in ("puntos",) else (CLA if lado == "gato" else PEL)
    panza = (250, 248, 240) if (p.get("pecho_blanco") or p["patron"] == "tricolor") else CLA
    # ---- piernas
    for i, lx in enumerate((1, W - 6)):
        dz = paso if i == 0 else -paso
        dy = 1 if dz > 0 else 0
        b(lx, dy, 3 + dz, 5, 2, 6, pata); b(lx, 2 + dy, 3 + dz, 5, 10, 5, PEL)
    # ---- cadera y torso, con la panza clara
    b(0, 11, 2, W, 3, 7, PEL)
    b(0, 14, 2, W, 9, 7, PEL)
    b(W // 2 - 3, 12, 9, 7, 10, 1, panza)
    # ---- melena / cuello
    if p.get("melena"):
        b(-1, 22, 1, W + 2, 3, 10, CLA)
        for x in range(-1, W + 1, 2): m.put(x, 21, 10, osc(CLA, 0.88)); m.put(x, 21, 2, osc(CLA, 0.88))
    else:
        b(1, 22, 2, W - 2, 2, 8, PEL)
    # ---- hombros y brazos
    for i, ax in enumerate((-5, W)):
        dz = -brazos if i == 0 else brazos
        b(ax, 19, 3, 5, 4, 5, PEL)
        b(ax, 10, 3 + dz, 5, 9, 5, PEL)
        b(ax, 8, 3 + dz, 5, 2, 5, pata)
    _subir_manos(m, W, SUBE_MANO[lado])
    m.sube = SUBE_MANO[lado]
    cabeza(m, lado, dict(p, capucha=False, mascara_ninja=False, traje_samurai=False), W)
    cola(m, lado, p, W)
    m.arma_k = set()
    pelaje_cuerpo(m, p)
    return m


def _personaje(lado, p, paso, con_arma, brazos, desnudo=False):
    m = vx.Model(); b = m.box; put = m.put
    PEL, PEL2, CLA = p["pelo"], p["pelo2"], p["claro"]
    ROPA, RIB = p["ropa"], p["ribete"]
    W = 15 + p.get("ancho", 0)
    if desnudo:
        return _desnudo(m, lado, p, paso, brazos, W)
    eq = p["equipo"]
    # ---- piernas (se mueven al caminar)
    for i, lx in enumerate((1, W - 6)):
        dz = paso if i == 0 else -paso
        dy = 1 if dz > 0 else 0
        if eq == "armadura":
            b(lx, dy, 3 + dz, 5, 5, 6, osc(ROPA)); b(lx, 4 + dy, 3 + dz, 5, 1, 6, RIB); b(lx, 5 + dy, 3 + dz, 5, 7, 5, PEL)
            b(lx, 7 + dy, 8 + dz, 5, 3, 1, ROPA)
        elif eq == "gi":
            b(lx, dy, 3 + dz, 5, 2, 6, CLA if p["patron"] != "puntos" else PEL2); b(lx, 2 + dy, 3 + dz, 5, 10, 5, cla(ROPA, 1.05))
            b(lx, 2 + dy, 3 + dz, 5, 1, 5, (230, 220, 200))
        elif p.get("traje_ninja"):                              # pantalón negro con vendas en la canilla
            b(lx, dy, 3 + dz, 5, 2, 6, NINJA_NEGRO2); b(lx, 2 + dy, 3 + dz, 5, 10, 5, ROPA)
            for y in (3, 5): b(lx, y + dy, 3 + dz, 5, 1, 5, NINJA_VENDA)
        elif p.get("traje_samurai"):                            # hakama oscuro, sandalias y canillera lacada (suneate)
            b(lx, dy, 3 + dz, 5, 2, 6, LEATHER_D); b(lx, 2 + dy, 3 + dz, 5, 10, 5, HAKAMA)
            b(lx, 2 + dy, 8 + dz, 5, 5, 1, ROPA); b(lx, 4 + dy, 8 + dz, 5, 1, 1, RIB)
            b(lx, 7 + dy, 3 + dz, 5, 1, 5, HAKAMA2)
        else:
            b(lx, dy, 3 + dz, 5, 4, 6, LEATHER_D); b(lx, 3 + dy, 3 + dz, 5, 1, 6, RIB); b(lx, 4 + dy, 3 + dz, 5, 8, 5, PEL)
    # ---- cadera
    if p.get("traje_ninja"):                                # faja roja con nudo adelante
        b(0, 11, 2, W, 3, 7, ROPA); b(0, 12, 2, W, 2, 7, RIB); b(W // 2 - 1, 11, 9, 3, 3, 1, osc(RIB, 0.8))
    elif p.get("traje_samurai"):                            # faja (obi) y faldar de placas lacadas (kusazuri)
        b(0, 11, 2, W, 3, 7, HAKAMA2); b(0, 13, 1, W, 1, 9, cla(HAKAMA, 1.2))
        samurai_faldar(m, W, ROPA, RIB)
    else:
        b(0, 11, 2, W, 3, 7, LEATHER if eq != "gi" else osc(RIB))
        b(W // 2 - 1, 11, 9, 3, 3, 1, GOLD if eq != "gi" else osc(RIB, 0.8))
    # ---- torso
    if eq == "armadura":
        b(0, 14, 2, W, 9, 7, ROPA); b(0, 14, 9, W, 9, 1, cla(ROPA))
        b(0, 14, 9, W, 1, 1, RIB); b(0, 22, 9, W, 1, 1, RIB)
        for (x, y) in [(W // 2 - 1, 17), (W // 2, 17), (W // 2 + 1, 17), (W // 2 - 2, 19), (W // 2, 20), (W // 2 + 2, 19)]:
            put(x, y, 10, RIB)
        if p.get("pinchos"):
            for x in range(1, W, 3): put(x, 23, 9, (200, 200, 210))
    elif eq == "tunica":
        b(-1, 3, 2, W + 2, 11, 8, ROPA)                       # falda larga
        b(-1, 3, 10, W + 2, 1, 1, RIB)
        b(0, 14, 2, W, 9, 7, ROPA); b(W // 2 - 1, 14, 9, 3, 9, 1, RIB)
        b(0, 14, 9, W, 1, 1, osc(ROPA, 0.85))
    elif eq == "gi":
        b(0, 14, 2, W, 9, 7, ROPA)
        b(W // 2 - 1, 15, 9, 3, 8, 1, CLA)                    # pecho abierto
        b(0, 13, 2, W, 1, 7, osc(RIB))                        # faja
    elif p.get("traje_ninja"):                              # traje negro cerrado, cuello cruzado
        b(0, 14, 2, W, 9, 7, ROPA)
        for i in range(6):
            put(W // 2 - 3 + i, 22 - i, 9, NINJA_NEGRO2); put(W // 2 + 3 - i // 2, 22 - i, 9, NINJA_NEGRO2)
    elif p.get("traje_samurai"):                            # do: láminas lacadas atadas con cordones
        b(0, 14, 2, W, 9, 7, ROPA); b(0, 14, 9, W, 9, 1, ROPA)
        for y in (15, 18):
            b(0, y, 9, W, 1, 1, osc(ROPA, 0.72))            # junta entre láminas
            for x in range(1, W, 3):
                put(x, y, 10, RIB)                            # nudos del cordón
        b(0, 21, 9, W, 2, 1, osc(ROPA, 0.7)); b(1, 22, 10, W - 2, 1, 1, RIB)   # placa del pecho
        b(W // 2 - 1, 21, 10, 3, 1, 1, GOLD)                                    # mon dorado
    else:  # ligera
        b(0, 14, 2, W, 9, 7, PEL); b(0, 14, 9, W, 9, 1, CLA)
        b(1, 14, 2, W - 2, 9, 7, ROPA); b(1, 14, 9, W - 2, 9, 1, ROPA)
        b(W // 2 - 2, 15, 10, 5, 7, 1, CLA)                   # pecho que asoma por el chaleco abierto
        if p.get("pecho_blanco") or (p["patron"] == "tricolor" and not p.get("antes")):
            b(W // 2 - 2, 15, 10, 5, 7, 1, (250, 248, 240))
        for y in (16, 19): b(W // 2 - 3, y, 10, 1, 1, 1, RIB); b(W // 2 + 3, y, 10, 1, 1, 1, RIB)
        b(0, 20, 9, 2, 1, 2, RIB); b(W - 2, 20, 9, 2, 1, 2, RIB)   # correa en diagonal
    # ---- capa
    if p.get("capa"):
        C = p["capa"]
        b(0, 7, 1, W, 17, 1, C)
        for x in range(0, W, 2): put(x, 7, 1, osc(C)); put(x, 6, 1, C)
    if p.get("mochila"):
        b(2, 12, -2, W - 4, 10, 4, LEATHER); b(2, 21, -2, W - 4, 2, 4, (244, 246, 250)); b(4, 15, -3, W - 8, 3, 1, RIB)
    # ---- melena / cuello
    if p.get("melena"):
        b(-1, 22, 1, W + 2, 3, 10, CLA)
        for x in range(-1, W + 1, 2): put(x, 21, 10, osc(CLA, 0.88)); put(x, 21, 2, osc(CLA, 0.88))
    elif p.get("bufanda") and p.get("traje_ninja"):        # pañuelo rojo: nudo atrás y dos puntas que caen
        b(0, 22, 2, W, 2, 8, p["bufanda"]); b(0, 22, 9, W, 1, 1, NINJA_ROJO2)
        b(W // 2 - 2, 21, 1, 4, 2, 1, NINJA_ROJO2)
        b(W // 2 - 3, 15, 0, 2, 6, 1, p["bufanda"]); b(W // 2 + 1, 16, 0, 2, 5, 1, p["bufanda"])
    elif p.get("bufanda"):
        b(0, 22, 2, W, 2, 8, p["bufanda"]); b(W - 3, 18, 10, 2, 4, 1, p["bufanda"])
    elif p.get("traje_samurai"):                           # cuello del kimono blanco cruzado bajo la armadura
        b(1, 22, 2, W - 2, 2, 8, HAKAMA2); b(W // 2 - 2, 23, 10, 5, 1, 1, SAMEGAWA)
    else:
        b(1, 22, 2, W - 2, 2, 8, osc(ROPA, 0.85) if eq != "ligera" else ROPA)
    if p.get("colgante"):                                  # brujo: collar plateado con colgante de luna
        b(1, 22, 10, W - 2, 1, 1, (150, 150, 165))
        cx = W // 2
        for (x, y) in [(cx, 21), (cx - 1, 20), (cx - 1, 19), (cx - 1, 18), (cx, 17), (cx + 1, 21), (cx + 1, 17)]:
            put(x, y, 11, (246, 238, 170))
        put(cx, 21, 10, (150, 150, 165))
    # ---- hombros y brazos (se balancean al caminar)
    for i, ax in enumerate((-5, W)):
        dz = -brazos if i == 0 else brazos
        if eq == "armadura":
            b(ax - (1 if i == 0 else 0), 21, 2, 6, 3, 8, ROPA); b(ax - (1 if i == 0 else 0), 24, 3, 6, 1, 6, cla(ROPA)); b(ax - (1 if i == 0 else 0), 20, 2, 6, 1, 8, RIB)
            if p.get("pinchos"):
                b(ax + (0 if i == 0 else 4), 25, 5, 1, 2, 1, (200, 200, 210))
            b(ax, 15, 3 + dz, 5, 5, 5, PEL); b(ax, 10, 3 + dz, 5, 5, 5, ROPA); b(ax, 14, 3 + dz, 5, 1, 5, RIB)
        elif eq == "tunica":
            b(ax, 13, 2 + dz, 5, 9, 7, ROPA); b(ax, 13, 2 + dz, 5, 1, 7, RIB)   # manga ancha
            b(ax, 20, 2, 5, 3, 7, osc(ROPA, 0.9))
        elif eq == "gi":
            b(ax, 17, 3 + dz, 5, 5, 5, ROPA); b(ax, 10, 3 + dz, 5, 7, 5, PEL2 if p["patron"] == "puntos" else PEL)
            b(ax, 11, 3 + dz, 5, 3, 5, (236, 230, 214))       # vendas
        elif p.get("traje_samurai"):                        # manga oscura y antebrazo blindado (kote); la sode va aparte
            b(ax, 15, 3 + dz, 5, 5, 5, HAKAMA); b(ax, 10, 3 + dz, 5, 5, 5, KABUTO)
            b(ax, 12, 3 + dz, 5, 1, 5, RIB); b(ax, 14, 3 + dz, 5, 1, 5, KABUTO2)
        elif p.get("traje_ninja"):                          # manga negra y vendas grises en el antebrazo
            b(ax, 15, 3 + dz, 5, 8, 5, ROPA); b(ax, 10, 3 + dz, 5, 5, 5, NINJA_VENDA)
            b(ax, 12, 3 + dz, 5, 1, 5, osc(NINJA_VENDA, 0.8)); b(ax, 14, 3 + dz, 5, 1, 5, NINJA_NEGRO2)
        else:
            b(ax, 19, 2, 5, 4, 7, ROPA)                       # hombrera de cuero
            b(ax, 15, 3 + dz, 5, 4, 5, PEL); b(ax, 10, 3 + dz, 5, 5, 5, LEATHER); b(ax, 14, 3 + dz, 5, 1, 5, RIB)
        pata = PEL2 if p["patron"] in ("puntos",) else (CLA if lado == "gato" else PEL)
        b(ax, 8, 3 + dz, 5, 2, 5, pata)
    if p.get("traje_ninja"):
        ninja_espalda(m, W)
    if p.get("traje_samurai"):
        samurai_hombreras(m, W, ROPA, RIB)
    # ---- cabeza
    cabeza(m, lado, p, W)
    # ---- cola
    cola(m, lado, p, W)
    _subir_manos(m, W, SUBE_MANO[lado])
    m.sube = SUBE_MANO[lado]
    # ---- arma (la mano que la empuña se adelanta para tomarla sin cruzar brazo ni hombro)
    antes = dict(m.v)
    if con_arma:
        arma(m, p, W, brazos, pata, SUBE_MANO[lado])
    # lo que puso el arma (para moverlo aparte en el ataque)
    m.arma_k = {k for k, c in m.v.items() if antes.get(k) != c}
    pelaje_cuerpo(m, p)
    return m


# ----------------------------------------------------------------------------- ataque básico
# Por arma: {lado: (giro del brazo, giro del arma)} en grados, para "ataque1" (preparación) y "ataque2" (golpe).
# Giro del brazo: 0 colgando, +90 estirado al frente, -90 atrás, -150 arriba por sobre la cabeza.
# Giro del arma: hacia dónde apunta lo que en reposo apunta hacia arriba: 0 arriba, -90 al frente,
# +90 atrás. Si es igual al del brazo, el arma va fija en la mano. "d" = mano derecha, "i" = izquierda.
POSES_ATAQUE = {
    "mandoble":     {"ataque1": {"d": (-150, 45)}, "ataque2": {"d": (65, -115)}},           # tajo de arriba abajo
    "garrote":      {"ataque1": {"d": (-145, 40)}, "ataque2": {"d": (60, -110)}},           # garrotazo
    "katana":       {"ataque1": {"d": (-150, 45)}, "ataque2": {"d": (65, -115)}},           # tajo de katana
    "ninja":        {"ataque1": {"d": (-150, 45)}, "ataque2": {"d": (65, -115)}},           # de cerca: tajo del ninjatō (el shuriken quieto)
    "maza_escudo":  {"ataque1": {"d": (-140, 40), "i": (35, 35)}, "ataque2": {"d": (55, -105), "i": (25, 25)}},
    # dos armas: ataque1 = golpe derecho (la izquierda se prepara), ataque2 = golpe izquierdo (la derecha vuelve)
    "hachas":       {"ataque1": {"d": (60, -110), "i": (-150, 45)}, "ataque2": {"d": (-150, 45), "i": (60, -110)}},
    "baston":       {"ataque1": {"d": (-120, 20)}, "ataque2": {"d": (75, -95)}},             # golpe de bastón
    "totem":        {"ataque1": {"d": (-120, 20)}, "ataque2": {"d": (75, -95)}},
    "baculo":       {"ataque1": {"d": (-120, 20)}, "ataque2": {"d": (75, -95)}},             # golpe de báculo (brujo)
    "dagas":        {"ataque1": {"d": (90, -90), "i": (-35, -35)}, "ataque2": {"d": (-35, -35), "i": (90, -90)}},   # estocada derecha, izquierda
    "punos":        {"ataque1": {"d": (92, 92), "i": (-25, -25)}, "ataque2": {"d": (-25, -25), "i": (92, 92)}},   # puñetazo derecho, izquierdo
    "lanza_escudo": {"ataque1": {"d": (5, -90), "i": (40, 40)}, "ataque2": {"d": (85, -90), "i": (25, 25)}},       # estocada
    "arco":         {"ataque1": {"i": (80, 0), "d": (60, 60)}, "ataque2": {"i": (80, 0), "d": (-45, -45)}},       # tensar y soltar
    "ballesta":     {"ataque1": {"d": (80, 0)}, "ataque2": {"d": (72, 14)}},                 # apuntar y disparar
}
# Ninja (Husky): de lejos lanza el shuriken con la izquierda y el brazo del ninjatō no se mueve (15 dic 2026, pedido
# por Rober). Cuadros "lanza1" (preparación) y "lanza2" (lanzamiento), aparte de ataque1 / ataque2 (el tajo).
POSES_LANZA = {
    "ninja": {"lanza1": {"i": (-60, -60)}, "lanza2": {"i": (95, 95)}},
}
HOMBRO = (21.5, 5.5)       # (y, z) del eje del hombro
# Los gatos llevan la mano más arriba (dic 2026): la pata queda justo bajo el final de la manga, no a la altura de
# las rodillas; así la espada y las demás armas no van casi en el suelo. Se acorta el antebrazo SUBE_MANO filas.
SUBE_MANO = {"gato": 3, "perro": 0}


def _subir_manos(m, W, s):
    """Acorta los dos brazos s filas: saca las filas 10..10+s-1 del antebrazo y sube la pata (filas 8 y 9)."""
    if s <= 0:
        return
    brazo = lambda x, y: (x < 0 or x >= W) and 8 <= y < 10 + s
    mover = {k: c for k, c in m.v.items() if brazo(k[0], k[1])}
    for k in mover:
        del m.v[k]
    for (x, y, z), c in mover.items():
        if y < 10:
            m.v[(x, y + s, z)] = c
MANO = (9.0, 11.0)         # (y, z) donde se toma el arma


def _rot(y, z, g):
    """Gira (y, z) g grados: con g = 90, lo que apunta abajo pasa a apuntar al frente (+z)."""
    import math
    r = math.radians(g); c, s_ = math.cos(r), math.sin(r)
    return y * c + z * s_, -y * s_ + z * c


# Zarpazo (ataque sin arma). Simple: la derecha sube atrás y baja rasguñando al frente.
# Doble (los de dos armas: Gato negro, Siamés, Rottweiler): rasguña la derecha y luego la izquierda.
DOS_MANOS = ("dagas", "punos", "hachas")
POSES_ZARPAZO = {
    "simple": {"ataque1": {"d": (-150, -150), "i": (20, 20)}, "ataque2": {"d": (75, 75), "i": (-20, -20)}},
    "doble": {"ataque1": {"d": (75, 75), "i": (-150, -150)}, "ataque2": {"d": (-150, -150), "i": (75, 75)}},
}
GARRA = (246, 244, 236)


def _garras(m, W, manos, s=0):
    """Tres garras blancas que salen de la punta de la pata (antes de girar el brazo, así giran con él).
    La punta se curva hacia atrás de la pata: con el brazo estirado adelante en el golpe (zarpazo2) queda hacia
    abajo, como pinchan los gatos (antes quedaba hacia arriba)."""
    for mano in manos:
        ax = W if mano == "d" else -5
        for dx in (0, 2, 4):
            for (gy, gz) in ((7, 7), (6, 7), (5, 7), (5, 6)):
                m.put(ax + dx, gy + s, gz, GARRA)


def _pose_ataque(m, p, cuadro, W, pose=None):
    if pose is None:
        pose = POSES_ATAQUE.get(p["arma"], {}).get(cuadro, {})
    for lado_mano, (g_brazo, g_arma) in pose.items():
        derecha = lado_mano == "d"
        en_lado = (lambda x: x >= W) if derecha else (lambda x: x < 0)
        mitad = (lambda x: x >= W / 2) if derecha else (lambda x: x < W / 2)
        # brazo: bajo la hombrera, del lado de afuera, sin la capa / carcaj de la espalda
        brazo = {k: c for k, c in m.v.items() if k not in m.arma_k and en_lado(k[0]) and k[1] <= 19 and k[2] >= 2}
        arma_v = {k: c for k, c in m.v.items() if k in m.arma_k and mitad(k[0])}
        for k in list(brazo) + list(arma_v):
            del m.v[k]
        g_rel = g_arma - g_brazo
        hy, hz = HOMBRO; my, mz = MANO
        my += getattr(m, "sube", 0)

        def ida_brazo(y, z):
            ry, rz = _rot(y - hy, z - hz, g_brazo)
            return ry + hy, rz + hz

        def vuelta_brazo(y, z):
            ry, rz = _rot(y - hy, z - hz, -g_brazo)
            return ry + hy, rz + hz

        def ida_arma(y, z):
            ry, rz = _rot(y - my, z - mz, g_rel)
            return ida_brazo(ry + my, rz + mz)

        def vuelta_arma(y, z):
            y, z = vuelta_brazo(y, z)
            ry, rz = _rot(y - my, z - mz, -g_rel)
            return ry + my, rz + mz

        for fuente, ida, vuelta in ((brazo, ida_brazo, vuelta_brazo), (arma_v, ida_arma, vuelta_arma)):
            _girar(m, fuente, ida, vuelta)


def _girar(m, fuente, ida, vuelta):
    """Pone `fuente` girada (en el plano y-z) sin huecos: recorre las celdas de destino y busca su origen."""
    if not fuente:
        return
    pts = [ida(y + 0.5, z + 0.5) for (_x, y, z) in fuente]
    y0 = int(min(q[0] for q in pts)) - 2; y1 = int(max(q[0] for q in pts)) + 2
    z0 = int(min(q[1] for q in pts)) - 2; z1 = int(max(q[1] for q in pts)) + 2
    xs = {k[0] for k in fuente}
    for y in range(y0, y1 + 1):
        for z in range(z0, z1 + 1):
            oy, oz = vuelta(y + 0.5, z + 0.5)
            oy, oz = int(oy // 1), int(oz // 1)
            for x in xs:
                c = fuente.get((x, oy, oz))
                if c is not None and y >= 0:
                    m.v[(x, y, z)] = c


def pelaje_cuerpo(m, p):
    """Rayas o manchas en el pelo visible del cuerpo (brazos, muslos, cola)."""
    PEL, PEL2 = p["pelo"], p["pelo2"]
    tipo = p.get("cuerpo")
    if not tipo:
        return
    for k, c in list(m.v.items()):
        x, y, z = k
        if c != PEL or y >= 25:
            continue
        if tipo == "rayas" and y % 3 == 0:
            m.v[k] = PEL2
        elif tipo == "manchas" and (x * 7 + y * 13 + z * 5) % 9 == 0:
            m.v[k] = PEL2


def cabeza(m, lado, p, W):
    b, put = m.box, m.put
    PEL, PEL2, CLA, OJO = p["pelo"], p["pelo2"], p["claro"], p["ojo"]
    x0 = (W - 15) // 2
    b(x0 + 2, 24, 2, 11, 1, 8, PEL)                          # cuello: une la cabeza con el cuerpo (antes quedaba 1 vóxel de aire)
    b(x0, 25, 1, 15, 11, 10, PEL)
    pat = p["patron"]
    if pat == "rayas":
        for y in (29, 32, 35): m.paint(x0, y, 1, 15, 1, 10, PEL2)
        m.paint(x0 + 6, 33, 1, 3, 3, 10, PEL2)
    elif pat == "manchas":
        for (x, y, z) in [(1, 33, 10), (4, 34, 10), (12, 33, 10), (9, 35, 10), (0, 30, 6), (14, 31, 4), (2, 35, 3), (11, 29, 2)]:
            m.paint(x0 + x, y, z, 2, 1, 1, PEL2)
        for y in (34, 35): m.paint(x0 + 6, y, 1, 3, 1, 10, PEL2)
    elif pat == "puntos":
        b(x0 + 3, 25, 10, 9, 7, 1, PEL2)                     # máscara oscura
    elif pat == "mascara":
        b(x0, 25, 10, 15, 5, 1, CLA)                          # parte baja clara
        b(x0 + 2, 31, 11, 3, 1, 1, CLA); b(x0 + 10, 31, 11, 3, 1, 1, CLA)   # cejas claras
    elif pat == "silla":
        m.paint(x0, 31, 1, 15, 5, 10, PEL2); b(x0 + 3, 25, 10, 9, 5, 1, PEL2)
    elif pat == "tricolor":
        m.paint(x0, 25, 1, 15, 11, 10, PEL); b(x0 + 6, 25, 10, 3, 11, 1, CLA)  # franja blanca
    # mejillas
    b(x0 - 1, 25, 3, 1, 5, 7, CLA if pat not in ("puntos",) else PEL); b(x0 + 15, 25, 3, 1, 5, 7, CLA if pat != "puntos" else PEL)
    if lado == "gato":
        b(x0 + 4, 25, 11, 7, 4, 1, CLA if pat != "puntos" else PEL2); b(x0 + 5, 26, 12, 5, 2, 1, CLA if pat != "puntos" else PEL2)
        b(x0 + 7, 28, 12, 1, 1, 1, PINK if pat != "puntos" else (60, 40, 40))
        boca(m, lado, p, x0, None)
        ojos(m, lado, p, x0)
    else:
        hoc = CLA if pat in ("mascara", "tricolor", "liso") else PEL
        b(x0 + 4, 25, 11, 7, 5, 3, hoc)                       # hocico largo de perro
        b(x0 + 6, 29, 13, 3, 2, 1, BLACK)                     # nariz
        boca(m, lado, p, x0, hoc)
        ojos(m, lado, p, x0)
    cejas(m, lado, p, x0)
    if p.get("arrugas"):                                   # esfinge: arrugas en la frente y mejillas
        for y in (33, 34):
            m.paint(x0 + 3, y, 10, 9, 1, 1, osc(PEL, 0.8))
        m.paint(x0 + 5, 35, 10, 5, 1, 1, osc(PEL, 0.8))
        b(x0 + 2, 27, 11, 1, 2, 1, osc(PEL, 0.85)); b(x0 + 12, 27, 11, 1, 2, 1, osc(PEL, 0.85))
    if p.get("puntos_cejas"):                              # rottweiler / mastín: puntos fuego sobre los ojos
        b(x0 + 2, 33, 11, 2, 1, 1, p["puntos_cejas"]); b(x0 + 11, 33, 11, 2, 1, 1, p["puntos_cejas"])
        b(x0 + 3, 25, 11, 1, 3, 3, p["puntos_cejas"]); b(x0 + 11, 25, 11, 1, 3, 3, p["puntos_cejas"])
    if p.get("mascara_husky"):                             # cara blanca, gorro oscuro y raya central
        m.paint(x0, 25, 10, 15, 8, 1, CLA)
        m.paint(x0, 33, 1, 15, 3, 10, PEL2)
        b(x0 + 7, 32, 11, 1, 4, 1, PEL2)
        b(x0 + 1, 32, 11, 4, 1, 1, CLA); b(x0 + 10, 32, 11, 4, 1, 1, CLA)
    if p.get("mascara_ninja"):                             # ninja: tela negra que tapa el hocico y la parte baja de la cara
        TELA = NINJA_NEGRO
        m.paint(x0 + 4, 25, 11, 7, 5, 4, TELA)                # hocico y boca tapados (la nariz asoma)
        b(x0 + 6, 29, 13, 3, 1, 1, BLACK); put(x0 + 7, 29, 14, BLACK)
        m.paint(x0, 25, 10, 15, 4, 1, TELA)                   # parte baja de la cara (queda una franja blanca bajo los ojos)
        m.paint(x0 - 1, 25, 3, 1, 4, 7, TELA); m.paint(x0 + 15, 25, 3, 1, 4, 7, TELA)   # mejillas
        b(x0, 27, 0, 15, 2, 1, TELA)                          # la tela da la vuelta por la nuca
        b(x0 + 6, 26, -1, 3, 3, 1, NINJA_ROJO2)               # nudo rojo atrás
        b(x0 + 6, 23, -1, 2, 3, 1, NINJA_ROJO)                # punta del nudo
    if p.get("traje_samurai"):                             # kabuto (después de las orejas, que asoman por arriba)
        m.kabuto = True
    if p.get("hocico_oscuro"):                             # pastor alemán: hocico y máscara negra
        m.paint(x0 + 4, 25, 11, 7, 5, 3, PEL2)
        b(x0 + 6, 29, 13, 3, 2, 1, BLACK)
    if p.get("melena_grande"):                             # mastín: melena de león que enmarca la cara
        MN = cla(PEL, 1.45)
        b(x0 - 2, 23, 2, 2, 12, 8, MN); b(x0 + 15, 23, 2, 2, 12, 8, MN)
        b(x0 - 1, 35, 2, 17, 2, 8, MN)
        b(x0 - 1, 22, 2, 17, 2, 9, MN)
        for i, y in enumerate(range(23, 36, 2)):
            put(x0 - 3, y, 5 + i % 3, MN); put(x0 + 17, y, 5 + i % 3, MN)
        for x in range(x0, x0 + 15, 2):
            put(x, 37, 4 + (x % 3), MN)
    if p.get("flecos"):                                    # golden: flecos de pelo en orejas
        for ex in (-3, 17):
            b(x0 + ex, 24, 4, 1, 3, 4, p["claro"])
    o = p["orejas"]
    OI = PINK if lado == "gato" else osc(PEL, 0.8)
    EP = PEL2 if p["patron"] in ("puntos", "silla") else PEL
    if o == "grandes" and not p.get("antes"):
        for ex in (-1, 9):
            b(x0 + ex, 36, 2, 7, 2, 5, EP); b(x0 + ex + 1, 38, 3, 5, 3, 4, EP); b(x0 + ex + 2, 41, 3, 3, 2, 3, EP); b(x0 + ex + 3, 43, 4, 1, 2, 1, EP)
            b(x0 + ex + 2, 36, 7, 3, 5, 1, OI)
    elif o in ("mechon", "normal", "grandes"):
        alto = {"mechon": 6, "normal": 4, "grandes": 7}[o]
        for ex in (0, 10):
            b(x0 + ex, 36, 3, 5, 2, 4, EP); b(x0 + ex + 1, 38, 3, 3, max(1, alto - 4), 3, EP); b(x0 + ex + 2, 38 + max(1, alto - 4), 4, 1, 2, 1, EP)
            b(x0 + ex + 1, 36, 7, 3, 2, 1, OI)
            if o == "mechon":
                b(x0 + ex + 2, 38 + max(1, alto - 4) + 2, 4, 1, 2, 1, BLACK)
    elif o == "erguidas":
        for ex in (1, 10):
            b(x0 + ex, 36, 4, 4, 3, 3, EP); b(x0 + ex + 1, 39, 4, 2, 2, 2, EP); b(x0 + ex + 1, 36, 7, 2, 3, 1, OI)
    elif o == "chicas":
        for ex in (0, 12):
            b(x0 + ex, 33, 3, 3, 3, 4, osc(PEL, 0.9))
    elif o in ("caidas", "largas"):
        largo = 9 if o == "caidas" else 12
        for ex in (-2, 15):
            b(x0 + ex, 35 - largo, 3, 2, largo, 6, osc(PEL2 if (p.get("antes") and p["patron"] == "tricolor") else PEL, 0.85))
    if getattr(m, "kabuto", False):
        samurai_kabuto(m, x0, p["ropa"], p["ribete"])
    # capucha opcional (el brujo: con borde negro adelante y caída por la nuca; las orejas asoman a los lados)
    if p.get("capucha"):
        b(x0 - 1, 33, 0, 17, 4, 11, p["ropa"])
        if p.get("colgante"):
            b(x0 - 1, 33, 10, 17, 1, 1, p["ribete"])
            b(x0 + 1, 37, 2, 13, 1, 7, osc(p["ropa"], 0.85))
            b(x0, 24, 0, 15, 9, 1, osc(p["ropa"], 0.8))
    if p.get("hembra"):
        rasgos_hembra(m, lado, p, x0)



# ----------------------------------------------------------------------------- cara (dic 2026)
# Al crear el personaje se eligen los ojos y la boca (pedido por el dueño). La opción 0 es la cara de siempre.
# El juego no repinta el cuerpo: herramientas/caras.py saca la cara de los modelos y la exporta en piezas
# aparte (arte3d/caras/<carpeta>/ojos_<n>.glb, boca_<n>.glb) que se ponen encima (juego3d/jugador/razas.gd).
# Reglas para agregar opciones (caras.py las revisa y se detiene si no se cumplen):
#  - los ojos van en y 29..32 (en y >= 33, delante de la frente, va el casco) y la boca en y <= 27 (gato) / y <= 26 (perro);
#  - ojos y boca no se tocan; se puede agregar al final de la lista, nunca cambiar el orden (el servidor guarda el número).
OJOS = ["clasicos", "grandes", "afilados", "dormilones", "fieros", "felices"]
BOCAS = ["normal", "sonrisa", "colmillos", "lengua", "seria", "abierta"]
# nombres que se ven en el juego (juego3d/jugador/razas.gd OJOS / BOCAS, en el mismo orden)
OJOS_NOMBRE = ["Clásicos", "Grandes", "Afilados", "Dormilones", "Fieros", "Felices"]
BOCAS_NOMBRE = ["Normal", "Sonrisa", "Colmillos", "Lengua afuera", "Seria", "Abierta"]
LENGUA = (236, 104, 128)
BOCA_ROJA = (112, 30, 46)
DELINEADO = (22, 18, 22)


def _num(p, clave, lista):
    n = p.get(clave, 0)
    return n if isinstance(n, int) and 0 <= n < len(lista) else 0


def ojos(m, lado, p, x0):
    """Los dos ojos según p["ojos"] (OJOS). Con p["ojo2"] el ojo derecho va de otro color (heterocromía)."""
    b, put = m.box, m.put
    tipo = OJOS[_num(p, "ojos", OJOS)]
    gato = lado == "gato"
    PEL = p["pelo"]
    for i, ex in enumerate((2, 10)):
        iris = p.get("ojo2") if (i == 1 and p.get("ojo2")) else p["ojo"]
        X = x0 + ex
        afuera, adentro, paso = (X, X + 2, -1) if i == 0 else (X + 2, X, 1)
        if tipo == "clasicos" or tipo == "fieros":
            if gato or tipo == "fieros":            # los fieros del perro bajan un poco: arriba va la ceja inclinada
                if gato:
                    b(X, 30, 11, 3, 2, 1, iris); b(X + 1, 30, 11, 1, 2, 1, BLACK)
                else:
                    b(X, 30, 11, 3, 2, 1, WHITE); b(X + 1, 30, 11, 2, 2, 1, iris); put(X + 1, 30, 11, BLACK)
            else:
                b(X, 31, 11, 3, 2, 1, WHITE); b(X + 1, 31, 11, 2, 2, 1, iris); put(X + 1, 31, 11, BLACK)
        elif tipo == "grandes":                     # 3x3 con brillo blanco arriba a la izquierda
            y0 = 29 if gato else 30
            b(X, y0, 11, 3, 3, 1, iris)
            b(X + 1, y0, 11, 1, 2, 1, BLACK)
            put(X, y0 + 2 if gato else y0 + 1, 11, WHITE)
        elif tipo == "afilados":                    # una línea de ojo con delineado que sube hacia afuera
            ey = 30 if gato else 31
            b(X, ey, 11, 3, 1, 1, iris); put(X + 1, ey, 11, BLACK)
            put(afuera, ey + 1, 11, DELINEADO); put(X + 1, ey + 1, 11, DELINEADO); put(afuera + paso, ey + 1, 11, DELINEADO)
        elif tipo == "dormilones":                  # párpado caído: media pupila y el párpado del color del pelo
            ey = 30 if gato else 31
            b(X, ey, 11, 3, 1, 1, iris); put(X + 1, ey, 11, BLACK)
            b(X, ey + 1, 11, 3, 1, 1, osc(PEL, 0.7))
            put(afuera, ey - 1, 11, osc(PEL, 0.82))         # ojera
        elif tipo == "felices":                     # ojos cerrados de alegría: ^ ^
            put(afuera, 30, 11, DELINEADO); put(X + 1, 31, 11, DELINEADO); put(adentro, 30, 11, DELINEADO)


def cejas(m, lado, p, x0):
    """Cejas: el macho las lleva gruesas (las de siempre); con los ojos "fieros", macho y hembra las llevan inclinadas."""
    tipo = OJOS[_num(p, "ojos", OJOS)]
    c = osc(p["pelo"], 0.6)
    if tipo == "fieros":
        for (x, y) in ((1, 32), (2, 32), (3, 32), (4, 31), (13, 32), (12, 32), (11, 32), (10, 31)):
            m.put(x0 + x, y, 11, c if not p.get("hembra") else DELINEADO)
    elif not p.get("hembra"):
        m.box(x0 + 1, 32, 11, 4, 1, 1, c); m.box(x0 + 10, 32, 11, 4, 1, 1, c)


def boca(m, lado, p, x0, hoc):
    """La boca según p["bocas"] (BOCAS). Gato: sobre el hocico corto (z 12). Perro: delante del hocico largo (z 14).
    El ninja (máscara puesta) lleva la de siempre: la tela la tapa."""
    put = m.put
    tipo = BOCAS[_num(p, "boca", BOCAS)]
    if p.get("mascara_ninja"):
        tipo = "normal"
    if lado == "gato":
        z, y = 12, 26
        if tipo == "normal":
            put(x0 + 7, y, z, BLACK)
        elif tipo == "sonrisa":                     # ‿ con las puntas hacia arriba
            for (x, yy) in ((5, 27), (6, 26), (7, 26), (8, 26), (9, 27)):
                put(x0 + x, yy, z, BLACK)
        elif tipo == "colmillos":
            for x in (6, 7, 8): put(x0 + x, y, z, BLACK)
            put(x0 + 6, y - 1, z, WHITE); put(x0 + 8, y - 1, z, WHITE)
        elif tipo == "lengua":
            put(x0 + 6, y, z, BLACK); put(x0 + 7, y, z, BLACK); put(x0 + 8, y, z, LENGUA)
            put(x0 + 8, y - 1, z, LENGUA)
        elif tipo == "seria":
            for x in range(5, 10): put(x0 + x, y, z, BLACK)
        elif tipo == "abierta":
            for x in (6, 7, 8): put(x0 + x, y, z, BOCA_ROJA)
            put(x0 + 6, y - 1, z, BOCA_ROJA); put(x0 + 7, y - 1, z, LENGUA); put(x0 + 8, y - 1, z, BOCA_ROJA)
        return
    L = osc(hoc, 0.6)
    z, y = 14, 25
    if tipo == "normal":
        m.box(x0 + 5, y, z, 5, 1, 1, L)
    elif tipo == "sonrisa":
        for x in (6, 7, 8): put(x0 + x, y, z, L)
        put(x0 + 5, y + 1, z, L); put(x0 + 9, y + 1, z, L)
    elif tipo == "colmillos":
        m.box(x0 + 5, y, z, 5, 1, 1, L)
        put(x0 + 6, y - 1, z, WHITE); put(x0 + 8, y - 1, z, WHITE)
    elif tipo == "lengua":                          # la lengua afuera, como cuando jadea
        m.box(x0 + 5, y, z, 5, 1, 1, L)
        for yy in (24, 23, 22): put(x0 + 7, yy, z, LENGUA)
        put(x0 + 8, 24, z, LENGUA); put(x0 + 8, 23, z, LENGUA)
    elif tipo == "seria":                           # ⌒ con las puntas hacia abajo
        for x in (6, 7, 8): put(x0 + x, y + 1, z, L)
        put(x0 + 5, y, z, L); put(x0 + 9, y, z, L)
    elif tipo == "abierta":
        for x in range(5, 10): put(x0 + x, y, z, BOCA_ROJA)
        put(x0 + 5, y - 1, z, BOCA_ROJA); put(x0 + 9, y - 1, z, BOCA_ROJA)
        for x in (6, 7, 8): put(x0 + x, y - 1, z, LENGUA)


RUBOR = (246, 160, 168)
PESTANA = (22, 18, 22)

# Paleta de la hembra de cada raza: el mismo dibujo y patrón del macho, con el pelaje en una variante
# más clara o suave de un color que la raza sí tiene, y la ropa en tonos rosa, lila, coral o turquesa.
# Lo que no aparece aquí queda igual que en el macho.
PALETA_HEMBRA = {
    "maine_coon": dict(pelo=(232, 166, 112), pelo2=(194, 118, 82), claro=(252, 234, 214), ropa=(132, 92, 128), capa=(222, 98, 146)),
    "esfinge": dict(pelo=(238, 190, 194), pelo2=(214, 158, 170), claro=(250, 214, 216), ropa=(170, 88, 186), orbe=(255, 120, 200)),
    "mau_egipcio": dict(pelo=(214, 180, 134), pelo2=(116, 82, 56), claro=(242, 224, 194), ropa=(58, 138, 124), capa=(44, 106, 98), ribete=(222, 170, 120)),
    "angora": dict(pelo=(250, 238, 242), pelo2=(236, 214, 224), claro=(255, 248, 250), ropa=(246, 204, 224), capa=(186, 126, 222), orbe=(255, 186, 228)),
    "gato_negro": dict(pelo=(60, 44, 64), pelo2=(42, 30, 46), claro=(100, 76, 104), ropa=(98, 52, 98), capa=(212, 62, 126), bufanda=(212, 62, 126)),
    "siames": dict(pelo=(242, 232, 228), pelo2=(150, 122, 140), claro=(250, 242, 240), ropa=(236, 108, 150), ribete=(140, 58, 96)),
    "gato_rubio": dict(pelo=(244, 198, 128), pelo2=(220, 158, 98), claro=(252, 236, 206), ropa=(122, 90, 172), bufanda=(236, 96, 150)),
    "mastin_tibetano": dict(pelo=(84, 78, 96), pelo2=(196, 138, 94), claro=(206, 150, 106), puntos_cejas=(196, 138, 94), ropa=(140, 108, 140), capa=(172, 60, 112)),
    "golden_retriever": dict(pelo=(236, 200, 140), pelo2=(218, 174, 114), claro=(250, 230, 192), ropa=(196, 118, 150), ribete=(150, 90, 110)),
    "labrador": dict(pelo=(150, 100, 72), pelo2=(122, 80, 56), claro=(180, 128, 96), ropa=(122, 44, 122), capa=(54, 24, 58)),
    "beagle": dict(pelo=(204, 132, 80), pelo2=(82, 62, 60), ropa=(224, 112, 104), capa=(64, 138, 128)),
    "rottweiler": dict(pelo=(56, 46, 54), pelo2=(192, 120, 72), claro=(192, 120, 72), puntos_cejas=(192, 120, 72), ropa=(176, 56, 110)),
    "pastor_aleman": dict(pelo=(212, 162, 102), pelo2=(62, 50, 52), claro=(234, 198, 142), ropa=(150, 100, 182), capa=(110, 62, 142)),
    "husky_siberiano": dict(pelo=(168, 164, 184), pelo2=(118, 112, 134), ropa=(178, 96, 122)),
}


def hembra(rid, p):
    """La hembra de la raza rid: mismas medidas que el macho, con su paleta y los rasgos de la cara."""
    return dict(p, hembra=True, **PALETA_HEMBRA.get(rid, {}))


def rasgos_hembra(m, lado, p, x0):
    """Versión hembra de la raza: mismas medidas que el macho (así le calzan las poses y el equipo).
    Cambia solo la cara: sin las cejas gruesas, pestañas en la esquina de afuera de cada ojo y rubor en las mejillas."""
    put = m.put
    # ---- pestañas: el ojo de gato va en y 30-31, el de perro en y 31-32 (sin cejas se ve entero)
    yo = 32 if lado == "gato" else 33
    for (xa, xb) in ((x0 + 1, x0 + 2), (x0 + 13, x0 + 12)):
        put(xa, yo, 11, PESTANA); put(xb, yo, 11, PESTANA); put(xa, yo - 1, 11, PESTANA)
        put(xa - (1 if xa < x0 + 7 else -1), yo + 1, 11, PESTANA)
    # ---- rubor
    yr = 28 if lado == "gato" else 29
    for x in (x0 + 1, x0 + 2, x0 + 12, x0 + 13):
        put(x, yr, 11, RUBOR)


def ninja_espalda(m, W):
    """Ninja: vaina del ninjatō cruzada en la espalda (del hombro derecho a la cadera izquierda) y dos shuriken en la faja."""
    for i in range(14):                                     # vaina en diagonal
        x, y = W - 2 - i, 26 - i
        m.box(x, y, 0, 2, 2, 1, SAYA)
    for i in range(3):                                      # mango que asoma sobre el hombro, con vendas rojas
        m.box(W - 1 + i, 27 + i, 0, 2, 1, 1, NINJA_ROJO if i % 2 else TSUKA)
    m.box(W - 2, 27, 0, 2, 1, 1, GOLD)                      # guarda
    for (cx, cy) in ((1, 12), (W - 2, 12)):                 # shuriken a los costados de la faja
        for (dx, dy) in ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1)):
            m.put(cx + dx, cy + dy, 10, (170, 176, 190) if (dx, dy) != (0, 0) else (90, 90, 96))


def samurai_faldar(m, W, ROPA, RIB):
    """Samurái: faldar de placas (kusazuri) que cuelga de la faja, adelante, atrás y a los lados, con cordones."""
    b = m.box
    for y in range(7, 13):
        for x in range(-1, W + 1):
            col = RIB if (y in (8, 11) and x % 3 == 1) else (osc(ROPA, 0.8) if y in (9, 12) else ROPA)
            if (x - 1) % 4 == 0:
                col = osc(ROPA, 0.68)                       # separación entre placas
            m.put(x, y, 10, col); m.put(x, y, 0, col)
        for z in range(1, 10):
            col = RIB if (y in (8, 11) and z % 3 == 1) else (osc(ROPA, 0.8) if y in (9, 12) else ROPA)
            m.put(-1, y, z, col); m.put(W, y, z, col)
    b(-1, 7, 0, W + 2, 1, 11, osc(ROPA, 0.7))               # borde de abajo


def samurai_hombreras(m, W, ROPA, RIB):
    """Samurái: hombreras grandes y cuadradas (sode) de láminas, sobre los hombros (no giran con el brazo)."""
    for xx in (-7, W + 1):
        m.box(xx, 19, 2, 2, 6, 8, ROPA)
        for y in (20, 22):
            for z in range(2, 10, 2):
                m.put(xx if xx < 0 else xx + 1, y, z, RIB)
        m.box(xx, 24, 2, 2, 1, 8, osc(ROPA, 0.7))
        m.box(xx, 19, 9, 2, 6, 1, osc(ROPA, 0.85))


def samurai_kabuto(m, x0, ROPA, RIB):
    """Samurái: casco kabuto negro lacado, cubrenuca rojo (shikoro), alas dobladas (fukigaeshi) y cuernos dorados en V."""
    b, put = m.box, m.put
    b(x0 - 1, 33, 0, 17, 4, 11, KABUTO)                     # copa
    b(x0 - 1, 33, 10, 17, 1, 1, RIB)                        # borde dorado de la visera
    for x in range(x0, x0 + 15, 3):
        b(x, 36, 1, 1, 1, 9, KABUTO2)                       # nervios de la copa
    b(x0 - 2, 29, -1, 19, 4, 1, ROPA)                       # cubrenuca atrás
    b(x0 - 2, 29, 0, 1, 4, 8, ROPA); b(x0 + 16, 29, 0, 1, 4, 8, ROPA)
    b(x0 - 2, 30, -1, 19, 1, 1, RIB); b(x0 - 2, 30, 0, 1, 1, 8, RIB); b(x0 + 16, 30, 0, 1, 1, 8, RIB)
    b(x0 - 3, 31, 7, 1, 3, 4, ROPA); b(x0 + 17, 31, 7, 1, 3, 4, ROPA)   # fukigaeshi
    b(x0 - 3, 33, 7, 1, 1, 4, RIB); b(x0 + 17, 33, 7, 1, 1, 4, RIB)
    b(x0 + 6, 34, 11, 3, 2, 1, RIB); put(x0 + 7, 34, 12, SAMURAI_ROJO)   # base de los cuernos con un sol rojo
    for i, (dx, dy) in enumerate([(0, 0), (-1, 1), (-1, 2), (-2, 3), (-2, 4), (-3, 5), (-3, 6), (-4, 7)]):
        put(x0 + 6 + dx, 36 + dy, 11, RIB); put(x0 + 8 - dx, 36 + dy, 11, RIB)


def cola(m, lado, p, W):
    PEL, PEL2, CLA = p["pelo"], p["pelo2"], p["claro"]
    cx = W // 2 - 1
    t = p.get("cola", "normal")
    if lado == "perro" and t == "normal":                  # cola de perro original
        for i, (ty, tz) in enumerate([(12, -1), (13, -2), (15, -3), (17, -3), (19, -2)]):
            m.box(cx, ty, tz, 3, 2, 3, PEL if i < 4 else CLA)
        return
    raya = p["patron"] in ("rayas",) or p.get("cuerpo") == "rayas"
    if t in ("normal", "esponjosa", "fina", "fina_larga", "anillada"):
        seg = [(9, -1), (10, -2), (11, -3), (12, -4), (13, -5), (15, -6), (17, -6), (19, -6), (21, -5)]
        if t == "fina_larga":
            seg += [(23, -4), (24, -3)]
        ancho = {"esponjosa": 5, "fina": 1, "fina_larga": 2}.get(t, 3)
        for i, (ty, tz) in enumerate(seg):
            col = PEL
            if p["patron"] == "puntos":
                col = PEL2
            elif raya and i % 2 == 0:
                col = PEL2
            elif t == "anillada":
                col = PEL2 if i % 2 == 0 or i == len(seg) - 1 else PEL
            if t == "esponjosa" and p["patron"] == "liso" and i == len(seg) - 1:
                col = CLA
            g = ancho if t != "esponjosa" else (3 if i < 2 else 5)
            m.box(cx + 1 - g // 2, ty, tz - (1 if g >= 5 else 0), g, 2, 2 + (1 if g >= 5 else 0), col)
    elif t == "rizada":                                    # husky / mastín: cola enrollada sobre la espalda
        for (ty, tz) in [(12, -1), (13, -2), (15, -3), (17, -3), (19, -2), (20, 0), (20, 2), (19, 3)]:
            m.box(cx, ty, tz, 4, 2, 2, PEL)
        m.box(cx, 18, 3, 4, 2, 2, CLA)
    elif t == "plumosa":                                   # golden / pastor: cola tupida colgando
        for i, (ty, tz) in enumerate([(13, -1), (12, -2), (11, -3), (9, -4), (7, -4)]):
            m.box(cx - 1, ty, tz, 5, 2, 2, PEL if i < 2 else (CLA if p.get("flecos") else PEL2))
    elif t == "nutria":                                    # labrador: cola gruesa que se afina
        for i, (ty, tz, g) in enumerate([(12, -1, 4), (12, -2, 4), (13, -3, 3), (14, -4, 3), (15, -5, 2), (16, -6, 1)]):
            m.box(cx + 2 - (g + 1) // 2, ty, tz, g, 2, 2, PEL)
    elif t == "bandera":                                   # beagle: cola en alto con punta blanca
        for i, (ty, tz) in enumerate([(12, -1), (13, -2), (15, -2), (17, -2), (19, -2), (21, -2)]):
            m.box(cx, ty, tz, 3, 2, 2, CLA if i >= 4 else PEL)
    elif t == "corta":                                     # rottweiler: cola corta
        m.box(cx, 12, -1, 3, 2, 2, PEL)
    elif t == "pompon":                                    # bobtail japonés: rabito corto y redondo, como el de un conejo
        m.box(cx, 12, -1, 3, 2, 1, PEL2)
        m.box(cx - 1, 12, -3, 5, 3, 2, PEL); m.box(cx, 11, -3, 3, 5, 2, PEL)
        m.box(cx, 12, -4, 3, 3, 1, CLA)


def arma(m, p, W, paso, pata, sube=0):
    """Pone el arma; con sube > 0 (gatos, mano más arriba) todo va esas filas más arriba."""
    if sube:
        caja, poner = m.box, m.put
        m.box = lambda x, y, z, *r: caja(x, y + sube, z, *r)
        m.put = lambda x, y, z, c: poner(x, y + sube, z, c)
        try:
            _arma(m, p, W, paso, pata)
        finally:
            del m.box, m.put
        return
    _arma(m, p, W, paso, pata)


def _arma(m, p, W, paso, pata):
    """El arma va en el puño y se balancea con él (brazo der. dz=+paso, izq. dz=-paso).
    Las armas largas se toman por delante del brazo: el mango queda en z 11-12 (+dz), delante de
    hombreras y mangas (z <= 9 aun con el brazo atrás), y el puño se adelanta (z 8-13) para envolverlo."""
    a = p["arma"]
    xr = W + 2              # mano derecha
    xl = -4                 # mano izquierda
    dr, dl = paso, -paso    # balanceo de cada brazo

    def br(x, y, z, *r):    # caja en la mano derecha: z del mango original 8 -> 11 (+ balanceo)
        m.box(x, y, z + 3 + dr, *r)

    def bl(x, y, z, *r):
        m.box(x, y, z + 3 + dl, *r)

    def puno(x, d):         # puño adelantado que envuelve el mango
        m.box(x, 7, 8 + d, 5, 3, 6, pata)

    b = m.box
    if a == "mandoble":
        br(xr, 5, 8, 2, 2, 2, GOLD); br(xr, 7, 8, 2, 4, 2, LEATHER); br(xr - 1, 11, 7, 4, 1, 4, GOLD)
        br(xr, 12, 8, 2, 24, 1, BLADE); br(xr, 12, 9, 2, 24, 1, BLADE_E)
        puno(W, dr)
    elif a == "baston":
        br(xr, 2, 8, 2, 30, 2, WOOD); br(xr - 1, 31, 7, 4, 1, 4, GOLD); br(xr - 1, 32, 7, 4, 4, 4, p.get("orbe", (255, 200, 80)))
        puno(W, dr)
    elif a == "baculo":                                    # brujo: báculo oscuro con calavera de hueso
        br(xr, 2, 8, 2, 28, 2, MADERA_OSC); br(xr - 1, 28, 7, 4, 1, 4, (112, 58, 160))
        br(xr - 1, 29, 7, 4, 4, 4, HUESO_B); br(xr, 28, 8, 2, 1, 2, HUESO_O)           # cráneo y mandíbula
        br(xr - 1, 31, 10, 1, 1, 1, OJO_BRUJO); br(xr + 2, 31, 10, 1, 1, 1, OJO_BRUJO)  # cuencas que brillan
        br(xr, 30, 10, 2, 1, 1, HUESO_O); br(xr - 1, 33, 8, 4, 1, 2, HUESO_O)
        puno(W, dr)
    elif a == "totem":
        br(xr, 2, 8, 2, 28, 2, WOOD); br(xr - 1, 28, 7, 4, 5, 4, (150, 100, 60)); br(xr, 33, 8, 2, 2, 2, p.get("orbe", (120, 240, 140)))
        for (dx, dy) in [(-2, 30), (4, 31)]:
            br(xr + dx, dy, 8, 1, 3, 1, (220, 70, 60))      # plumas
        puno(W, dr)
    elif a == "arco":
        for i in range(-10, 11):
            dz = 3 - abs(i) // 3
            m.put(xl, 14 + i, 10 + dz, WOOD)
        b(xl, 4, 10, 1, 21, 1, (240, 240, 230))              # cuerda
        b(W - 1, 14, -1, 3, 10, 3, LEATHER); b(W - 1, 24, 0, 3, 2, 1, (220, 80, 60))   # carcaj
    elif a == "dagas":
        for x in (xl, xr):                                  # sin cambios: no cruzaban el cuerpo
            b(x, 9, 8, 2, 1, 2, GOLD); b(x, 6, 9, 2, 3, 1, LEATHER); b(x, 10, 9, 2, 6, 1, BLADE)
    elif a == "punos":
        # manoplas de combate (monje): guante de metal con muñequera de cuero, placa de nudillos con cuatro
        # tachas adelante y abajo (al dar el puñetazo es lo que pega), filo brillante en el borde y una gema al dorso.
        # Los colores salen de la rareza (equipo.py _arma: metal, filo, adorno, mango y gema).
        for x in (xl - 1, xr - 1):
            afuera = x - 1 if x < 0 else x + 6               # lado de afuera de la mano (el dorso)
            b(x, 11, 2, 6, 2, 7, LEATHER)                    # muñequera
            b(x, 13, 3, 6, 1, 5, GOLD)                       # aro de la muñequera
            b(x, 7, 2, 6, 4, 7, BLADE)                       # el guante
            b(x, 6, 3, 6, 1, 6, (190, 196, 210))             # placa de los nudillos (abajo)
            b(x, 7, 9, 6, 4, 1, (190, 196, 210))             # y adelante
            for tx in (x + 1, x + 4):
                for tz in (4, 7):
                    b(tx, 5, tz, 1, 1, 1, GOLD)              # tachas abajo
                b(tx, 8, 10, 1, 2, 1, GOLD)                  # tachas adelante
            b(x, 10, 9, 6, 1, 1, BLADE_E)                    # filo arriba de la placa
            b(afuera, 8, 4, 1, 2, 3, (255, 200, 80))         # gema al dorso
    elif a == "garrote":
        br(xr, 7, 8, 2, 6, 2, WOOD); br(xr - 1, 13, 7, 4, 10, 4, (150, 100, 56)); br(xr - 1, 20, 7, 4, 1, 4, (200, 200, 210))
        puno(W, dr)
    elif a == "maza_escudo":
        br(xr, 7, 8, 2, 10, 2, WOOD); br(xr - 1, 16, 7, 4, 4, 4, (170, 176, 190))
        puno(W, dr)
        # escudo en el brazo izquierdo, por fuera de la hombrera (x -6)
        b(xl - 3, 3, 2 + dl, 1, 22, 10, p["ropa"]); b(xl - 4, 8, 5 + dl, 1, 10, 4, p["ribete"]); b(xl - 5, 12, 6 + dl, 1, 2, 2, GOLD)
    elif a == "ballesta":                                                # escopeta en una mano (cuadros de zarpazo)
        b(xr, 11, 3, 2, 3, 5, WOOD); b(xr, 12, 8, 2, 2, 3, ACERO_OSC); b(xr, 13, 11, 2, 1, 10, (90, 90, 96))
        b(xr, 12, 11, 2, 1, 7, ACERO_OSC); b(xr, 11, 13, 2, 2, 4, WOOD)
    elif a == "hachas":
        br(xr, 7, 8, 2, 12, 2, WOOD); br(xr, 15, 10, 2, 5, 3, (190, 196, 210)); br(xr, 15, 13, 2, 5, 1, BLADE_E)
        bl(xl, 7, 8, 2, 12, 2, WOOD); bl(xl, 15, 10, 2, 5, 3, (190, 196, 210)); bl(xl, 15, 13, 2, 5, 1, BLADE_E)
        puno(W, dr); puno(-5, dl)
    elif a == "lanza_escudo":
        br(xr, 2, 8, 2, 32, 2, WOOD); br(xr - 1, 34, 7, 4, 1, 4, GOLD); br(xr, 35, 8, 2, 5, 2, BLADE)
        puno(W, dr)
        b(xl - 3, 7, 3 + dl, 1, 14, 9, p["ropa"]); b(xl - 4, 10, 5 + dl, 1, 8, 5, p["ribete"]); b(xl - 5, 13, 7 + dl, 1, 2, 1, GOLD)
    elif a == "katana":
        # katana en la derecha: mango con trenzado oscuro y rombos claros, tsuba dorada, hoja larga un poco curva
        for y in range(4, 11):
            br(xr, y, 8, 2, 1, 2, SAMEGAWA if y % 2 else ITO)
        br(xr, 3, 8, 2, 1, 2, GOLD)                                  # remate del mango
        br(xr - 1, 11, 7, 4, 1, 4, GOLD)                             # tsuba
        for j in range(22):                                           # hoja: la curva tira la punta hacia atrás
            dzc = -1 if j >= 15 else 0
            br(xr, 12 + j, 8 + dzc, 2, 1, 1, BLADE)
            if j < 21:
                br(xr, 12 + j, 9 + dzc, 2, 1, 1, BLADE_E)
        puno(W, dr)
        # vaina negra lacada en la cadera izquierda, inclinada hacia atrás (va con el arma: sin arma no hay vaina)
        for i in range(13):
            m.box(-1, 13 - i // 3, 1 - i, 2, 2, 1, SAYA_SAMURAI if 0 < i < 12 else GOLD)
    elif a == "ninja":
        # ninjatō en la derecha: mango con vendas, guarda cuadrada y hoja recta más corta que el mandoble
        br(xr, 4, 8, 2, 2, 2, GOLD); br(xr, 6, 8, 2, 5, 2, LEATHER); br(xr - 1, 11, 7, 4, 1, 4, GOLD)
        br(xr, 12, 8, 2, 17, 1, BLADE); br(xr, 12, 9, 2, 16, 1, BLADE_E); br(xr, 28, 9, 2, 1, 1, BLADE)
        puno(W, dr)
        # shuriken en la izquierda: estrella de cuatro puntas delante de la pata
        z = 14 + dl
        for (dx, dy, c) in [(0, 0, (90, 90, 96)), (-1, 0, BLADE), (1, 0, BLADE), (0, -1, BLADE), (0, 1, BLADE),
                            (-2, 1, BLADE_E), (2, -1, BLADE_E), (-1, -2, BLADE_E), (1, 2, BLADE_E)]:
            m.put(xl + 1 + dx, 8 + dy, z, c)
        puno(-5, dl)


# ----------------------------------------------------------------------------- armas a dos manos
# Mandoble, katana, arco y ballesta se toman con las dos manos al medio, delante del cuerpo (dic 2026). Los brazos
# giran desde el hombro hacia donde va cada mano y el arma se arma en su propio espacio (empuñadura en el origen,
# el filo hacia +y local, el frente hacia +z local) y se pone entre las manos. Por cuadro:
#   "dir": hacia dónde apunta el filo (espadas) o el frente del arma (arco, ballesta), en el mundo
#   "centro": dónde van las manos (x relativo al centro del cuerpo; y, z como el resto del modelo; a los gatos se les
#             suma SUBE_MANO a la y). Cada mano va a centro ± "manos" (en el espacio del arma).
ARMAS_DOS_MANOS = ("mandoble", "katana", "arco", "ballesta", "pistolas", "rifle")
# El arma del Beagle cambia de forma según la rama de la última habilidad que usó (dic 2026): escopeta (el id de
# siempre, "ballesta"), dos pistolas Desert Eagle y fusil de francotirador. Cada forma tiene su cuerpo, ropa y arma
# ("_dos_<forma>" en arte3d; la escopeta es el "_dos" de siempre).
MODOS_ARMA = {"ballesta": ("pistolas", "rifle")}
_ESPADA = {
    "quieto": {"dir": (0, 1, 0.3), "centro": (0, 12, 14)},             # en guardia: la hoja arriba y adelante
    "camina": {"dir": (0, 1, 0.38), "centro": (0, 12, 14)},
    "ataque1": {"dir": (0, 0.55, -0.85), "centro": (0, 29, 7)},          # en alto, la hoja atrás sobre la cabeza
    "ataque2": {"dir": (0, -0.3, 1), "centro": (0, 13, 16)},             # el tajo termina adelante y abajo
}
POSES_DOS_MANOS = {
    "mandoble": _ESPADA,
    "katana": _ESPADA,
    # arco: la izquierda en el arco, la derecha en la cuerda con la flecha; al tensar la izquierda se estira adelante
    "arco": {
        "quieto": {"dir": (0, 0, 1), "centro": (-1, 13, 13), "tensa": 2},
        "camina": {"dir": (0, 0, 1), "centro": (-1, 13, 13), "tensa": 2},
        "ataque1": {"dir": (0, 0, 1), "centro": (-1, 19, 13), "tensa": 7},
        "ataque2": {"dir": (0, 0, 1), "centro": (-1, 19, 14), "tensa": 0, "suelta": True},
    },
    # escopeta ("ballesta"): la derecha en la empuñadura, la izquierda en la corredera; al disparar se apoya en el hombro
    "ballesta": {
        "quieto": {"dir": (0, -0.25, 1), "centro": (0, 11, 14)},
        "camina": {"dir": (0, -0.25, 1), "centro": (0, 11, 14)},
        "ataque1": {"dir": (0, 0, 1), "centro": (1, 19, 13)},
        "ataque2": {"dir": (0, 0.2, 1), "centro": (1, 20, 12), "suelta": True},
    },
    # dos Desert Eagle, una en cada mano: listas abajo, apuntan a la altura del pecho y el golpe es el culatazo de vuelta
    "pistolas": {
        "quieto": {"dir": (0, -0.35, 1), "centro": (0, 11, 13)},
        "camina": {"dir": (0, -0.35, 1), "centro": (0, 11, 13)},
        "ataque1": {"dir": (0, 0, 1), "centro": (0, 17, 14)},
        "ataque2": {"dir": (0, 0.4, 1), "centro": (0, 18, 13), "suelta": True},
    },
    # fusil de francotirador: cruzado adelante; al apuntar, la culata al hombro y el ojo en la mira
    "rifle": {
        "quieto": {"dir": (0, -0.3, 1), "centro": (0, 11, 14)},
        "camina": {"dir": (0, -0.3, 1), "centro": (0, 11, 14)},
        "ataque1": {"dir": (0, 0, 1), "centro": (1, 19, 12)},
        "ataque2": {"dir": (0, 0.22, 1), "centro": (1, 20, 11), "suelta": True},
    },
}


def _rot_entre(a, b):
    """Matriz 3x3 que lleva el vector a al b (arco más corto)."""
    import numpy as np
    a = np.array(a, float); b = np.array(b, float)
    a /= np.linalg.norm(a); b /= np.linalg.norm(b)
    v = np.cross(a, b); c = float(a @ b)
    if np.linalg.norm(v) < 1e-9:
        return np.eye(3) if c > 0 else np.diag([1.0, -1.0, -1.0])
    k = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + k + k @ k * (1.0 / (1.0 + c))


def _girar3(m, fuente, R, piv_desde, piv_hasta):
    """Pone `fuente` girada con R alrededor de piv_desde y llevada a piv_hasta, sin huecos (muestreo inverso)."""
    import numpy as np
    if not fuente:
        return
    R = np.array(R, float); Ri = R.T
    a = np.array(piv_desde, float); b = np.array(piv_hasta, float)
    pts = np.array([[x + 0.5, y + 0.5, z + 0.5] for (x, y, z) in fuente]) - a
    q = pts @ R.T + b
    lo = np.floor(q.min(0)).astype(int) - 1; hi = np.ceil(q.max(0)).astype(int) + 1
    g = np.stack(np.meshgrid(*[np.arange(lo[i], hi[i] + 1) + 0.5 for i in range(3)], indexing="ij"), -1).reshape(-1, 3)
    o = np.floor((g - b) @ Ri.T + a).astype(int)
    for (gx, gy, gz), (ox, oy, oz) in zip(np.floor(g).astype(int), o):
        c = fuente.get((int(ox), int(oy), int(oz)))
        if c is not None and gy >= 0:
            m.v[(int(gx), int(gy), int(gz))] = c


def _arma_dos(a, pose):
    """El arma en su espacio: {(x, y, z): color} con la empuñadura (o el centro de las manos) en el origen,
    y las dos manos: (local_d, local_i)."""
    v = {}

    def caja(x, y, z, w, h, d, c):
        for i in range(w):
            for j in range(h):
                for k in range(d):
                    v[(x + i, y + j, z + k)] = c
    if a == "mandoble":
        caja(-1, -5, -1, 2, 2, 2, GOLD)                                  # pomo
        caja(-1, -3, -1, 2, 6, 2, LEATHER)                               # empuñadura larga, para dos manos
        caja(-2, 3, -2, 4, 1, 4, GOLD)                                   # guarda
        caja(-1, 4, -1, 2, 24, 1, BLADE); caja(-1, 4, 0, 2, 24, 1, BLADE_E)
        return v, (0, 1.5, 0), (0, -1.5, 0)
    if a == "katana":
        caja(-1, -5, -1, 2, 1, 2, GOLD)                                  # remate del mango
        for y in range(-4, 3):
            caja(-1, y, -1, 2, 1, 2, SAMEGAWA if y % 2 else ITO)         # trenzado
        caja(-2, 3, -2, 4, 1, 4, GOLD)                                   # tsuba
        for j in range(22):                                               # hoja un poco curva
            dz = -1 if j >= 15 else 0
            caja(-1, 4 + j, -1 + dz, 2, 1, 1, BLADE)
            if j < 21:
                caja(-1, 4 + j, dz, 2, 1, 1, BLADE_E)
        return v, (0, 1.5, 0), (0, -1.5, 0)
    if a == "arco":
        # el arco en el plano y-z: la empuñadura (mano izquierda) en el origen, el lomo hacia +z; la cuerda atrás
        tensa = pose.get("tensa", 2)
        for i in range(-10, 11):
            dz = 3 - abs(i) // 3
            v[(0, i, dz - 3)] = WOOD
        for i in range(-9, 10):                                          # cuerda: hacia atrás hasta la mano derecha
            t = 1 - abs(i) / 9.0
            v[(0, i, int(round(-3 - tensa * t)) - 1 + (1 if abs(i) == 9 else 0))] = (240, 240, 230)
        if not pose.get("suelta"):
            for z in range(-3 - tensa - 1, 4):                           # la flecha entre las dos manos
                v[(0, 0, z)] = WOOD if z < 2 else (190, 196, 210)
            v[(0, 1, -3 - tensa)] = (220, 80, 60); v[(0, -1, -3 - tensa)] = (220, 80, 60)   # plumas
        return v, (0, 0, -3 - tensa - 1), (0, 0, 0)
    if a == "ballesta":
        # escopeta de corredera (dic 2026: el Beagle cambió la ballesta por una escopeta; el id sigue siendo "ballesta")
        caja(-1, -3, -10, 2, 4, 3, WOOD)                                 # culata: ancha atrás
        caja(-1, -2, -7, 2, 3, 3, WOOD)                                  # y se angosta hacia el cajón
        caja(-1, -4, -10, 2, 1, 3, LEATHER)                              # cantonera
        caja(-1, -3, -4, 2, 2, 2, LEATHER)                               # empuñadura (mano derecha)
        caja(-1, -1, -4, 2, 3, 6, ACERO_OSC)                             # cajón de los mecanismos
        v[(0, -2, -2)] = ACERO_OSC; v[(0, -2, -1)] = GOLD                # guardamonte y gatillo
        caja(-1, 1, 2, 2, 1, 14, (90, 90, 96))                           # cañón
        caja(-1, 0, 2, 2, 1, 11, ACERO_OSC)                              # depósito de cartuchos, debajo
        caja(-1, -1, 5, 2, 2, 5, WOOD)                                   # corredera (mano izquierda)
        caja(-1, 1, 16, 2, 1, 1, (36, 36, 40))                           # boca del cañón
        v[(0, 2, 15)] = GOLD                                             # mira
        if pose.get("suelta"):                                           # fogonazo al disparar
            caja(-1, 1, 17, 2, 1, 2, FOGONAZO); v[(0, 2, 17)] = FOGONAZO_L; v[(-1, 0, 17)] = FOGONAZO_L
            v[(0, 1, 19)] = FOGONAZO_L
        return v, (0, -3, -3), (0, -1, 7)
    if a == "pistolas":
        # dos Desert Eagle: corredera de metal (cambia con la rareza), armazón oscuro, cachas de cuero
        for ox in (4, -4):
            caja(ox - 1, 0, -2, 2, 2, 9, (190, 196, 210))                # corredera
            caja(ox - 1, -1, 0, 2, 1, 6, ACERO_OSC)                      # armazón bajo el cañón
            caja(ox - 1, -5, -2, 2, 5, 2, LEATHER)                       # cacha
            v[(ox, -2, 1)] = ACERO_OSC; v[(ox - 1, -2, 1)] = ACERO_OSC  # guardamonte
            v[(ox, -1, -1)] = GOLD                                       # gatillo
            caja(ox - 1, 1, 7, 2, 1, 1, (36, 36, 40))                    # boca
            v[(ox, 2, 6)] = ACERO_OSC; v[(ox, 2, -2)] = ACERO_OSC        # miras
            if pose.get("suelta"):
                caja(ox - 1, 0, 8, 2, 2, 1, FOGONAZO); v[(ox, 1, 9)] = FOGONAZO_L
        return v, (4, -3, -1), (-4, -3, -1)
    if a == "rifle":
        # fusil de francotirador: culata de madera, cajón oscuro, mira telescópica con lente y cañón largo
        caja(-1, -3, -12, 2, 4, 3, WOOD)                                 # culata
        caja(-1, -2, -9, 2, 3, 4, WOOD)
        caja(-1, -4, -12, 2, 1, 3, LEATHER)                              # cantonera
        caja(-1, -3, -5, 2, 2, 2, LEATHER)                               # empuñadura (mano derecha)
        caja(-1, -1, -5, 2, 3, 8, ACERO_OSC)                             # cajón
        v[(0, -2, -3)] = ACERO_OSC; v[(0, -2, -2)] = GOLD                # guardamonte y gatillo
        v[(1, 1, -3)] = (190, 196, 210); v[(2, 1, -3)] = (190, 196, 210)   # palanca del cerrojo
        caja(-1, 2, -4, 2, 2, 8, ACERO_OSC)                              # mira telescópica
        caja(-1, 2, 4, 2, 2, 1, (150, 210, 255))                         # lente (brilla con la rareza)
        v[(0, 4, -2)] = ACERO_OSC; v[(0, 4, 1)] = ACERO_OSC              # perillas de la mira
        caja(-1, -1, 3, 2, 2, 6, WOOD)                                   # guardamanos (mano izquierda)
        caja(-1, 0, 9, 2, 1, 13, (90, 90, 96))                           # cañón largo
        caja(-1, 0, 22, 2, 1, 1, (36, 36, 40))                           # boca
        caja(-1, -1, 21, 2, 3, 1, ACERO_OSC)                             # freno de boca
        if pose.get("suelta"):
            caja(-1, -1, 23, 2, 3, 1, FOGONAZO); v[(0, 0, 24)] = FOGONAZO_L
            v[(-2, 0, 22)] = FOGONAZO_L; v[(1, 0, 22)] = FOGONAZO_L
        return v, (0, -3, -4), (0, -1, 6)
    return v, (0, 1, 0), (0, -1, 0)


def _dos_manos(m, lado, p, W, cuadro, con_arma, a=None):
    """Brazos al medio tomando el arma de dos manos (y el arma, si con_arma). a: la forma del arma (p["arma"])."""
    import numpy as np
    a = a or p["arma"]
    pose = POSES_DOS_MANOS[a][cuadro]
    s = SUBE_MANO[lado]
    hy, hz = HOMBRO
    largo = hy - (9 + s)                                               # del hombro al centro de la pata
    # el arma, para saber dónde va cada mano
    d = np.array(pose["dir"], float); d /= np.linalg.norm(d)
    if a in ("arco", "ballesta", "pistolas", "rifle"):
        Rw = _rot_entre((0, 0, 1), d)                                    # su frente hacia "dir"
    else:
        Rw = _rot_entre((0, 1, 0), d)                                    # el filo hacia "dir"
    cx, cy, cz = pose["centro"]
    centro = np.array([W / 2.0 + cx, cy + s, cz])
    arma_v, man_d, man_i = _arma_dos(a, pose)
    medio = (np.array(man_d, float) + np.array(man_i, float)) / 2.0
    meta = {"d": centro + Rw @ (np.array(man_d) - medio), "i": centro + Rw @ (np.array(man_i) - medio)}
    if a in ("mandoble", "katana", "ballesta", "rifle"):                 # los puños lado a lado, al medio
        meta["d"] = meta["d"] + np.array([2.5, 0, 0]); meta["i"] = meta["i"] - np.array([2.5, 0, 0])
    manos = {}
    for lado_m in ("d", "i"):
        derecha = lado_m == "d"
        en_lado = (lambda x: x >= W) if derecha else (lambda x: x < 0)
        brazo = {k: c for k, c in m.v.items() if en_lado(k[0]) and k[1] <= 19 and k[2] >= 2}
        for k in brazo:
            del m.v[k]
        hombro = np.array([W + 2.5 if derecha else -2.5, hy, hz])
        R = _rot_entre((0, -1, 0), meta[lado_m] - hombro)
        _girar3(m, brazo, R, hombro, hombro)
        manos[lado_m] = hombro + R @ np.array([0, -largo, 0])
    if not con_arma:
        m.arma_k = set()
        return
    antes = dict(m.v)
    # el arma va entre las manos como quedaron (si una no llegó, igual queda tomada por las dos)
    donde = (manos["d"] + manos["i"]) / 2.0
    tmp = vx.Model()
    tmp.v = {}
    fuente = {(x, y, z): c for (x, y, z), c in arma_v.items()}
    _girar3(tmp, fuente, Rw, tuple(medio + 0.5), tuple(donde))
    for k, c in tmp.v.items():
        if k not in m.v:                                               # el arma pasa entre las patas, no las tapa
            m.v[k] = c
    # carcaj del arquero y vaina de la katana: van con el arma, como antes
    if a == "arco":
        m.box(W - 1, 14, -1, 3, 10, 3, LEATHER); m.box(W - 1, 24, 0, 3, 2, 1, (220, 80, 60))
    if a == "katana":
        for i in range(13):
            m.box(-1, 13 - i // 3, 1 - i, 2, 2, 1, SAYA_SAMURAI if 0 < i < 12 else GOLD)
    m.arma_k = {k for k, c in m.v.items() if antes.get(k) != c}


# ----------------------------------------------------------------------------- render y hojas
DIRS = ["frente_izq", "frente_der", "espalda_der", "espalda_izq"]
# Razas aprobadas por el dueño en su versión anterior (commit bff6c82): no se vuelven a generar.
# El Husky salió de la lista el 13 dic 2026: el dueño pidió su aspecto de Ninja (traje negro, pañuelo rojo y máscara).
CONGELADAS = {"gato_esfinge", "gato_gato_negro", "gato_siames", "perro_beagle"}
CUADROS = [("quieto", 0), ("camina1", 1), ("camina2", -1)]
# Solo en 3D (exportar_3d.py, exportar_equipo.py): preparación y golpe del ataque básico.
CUADROS_ATAQUE = [("ataque1", "ataque1"), ("ataque2", "ataque2")]
CUADROS_ZARPAZO = [("zarpazo1", "zarpazo1"), ("zarpazo2", "zarpazo2")]   # ataque sin arma (exportar_equipo.py)
CUADROS_3D = CUADROS + CUADROS_ATAQUE
# Solo los que tienen ataque a distancia aparte (POSES_LANZA: el ninja): el lanzamiento del shuriken.
CUADROS_LANZA = [("lanza1", "lanza1"), ("lanza2", "lanza2")]


def cuadros_3d(p):
    """Los cuadros 3D de una raza: CUADROS_3D y, si lanza aparte (el ninja), también lanza1 / lanza2."""
    return CUADROS_3D + (CUADROS_LANZA if p["arma"] in POSES_LANZA else [])


def rot(v, n):
    for _ in range(n):
        v = {(z, y, -x): c for (x, y, z), c in v.items()}
    return v


def main():
    previews = {}
    for lado, raza, p in RAZAS:
        nombre = f"{lado}_{raza}"
        carpeta = os.path.join(RAIZ, "arte", "personajes", nombre)
        if nombre in CONGELADAS and os.environ.get("USAR_CONGELADAS"):
            previews[nombre] = Image.open(os.path.join(carpeta, f"{nombre}_frente_izq_quieto.png")).convert("RGBA")
            print("congelada", nombre)
            continue
        os.makedirs(carpeta, exist_ok=True)
        cuadros = {}
        for di, d in enumerate(DIRS):
            for tag, paso in CUADROS:
                mm = vx.Model(); mm.v = rot(personaje(lado, p, paso).v, di)
                im = vx.render(mm, seed=3)
                cuadros[(d, tag)] = im
                im.save(os.path.join(carpeta, f"{nombre}_{d}_{tag}.png"))
        cw = max(i.width for i in cuadros.values()); ch = max(i.height for i in cuadros.values())
        hoja = Image.new("RGBA", (cw * 3, ch * 4), (0, 0, 0, 0))
        for di, d in enumerate(DIRS):
            for fi, (tag, _) in enumerate(CUADROS):
                im = cuadros[(d, tag)]
                hoja.paste(im, (fi * cw + (cw - im.width) // 2, di * ch + (ch - im.height)), im)
        hoja.save(os.path.join(carpeta, f"{nombre}_hoja_sprites.png"))
        previews[nombre] = cuadros[("frente_izq", "quieto")]
        print("ok", nombre, cw, ch)
    # hojas combinadas: 7 filas (razas) x 12 columnas (4 direcciones x 3 cuadros)
    for lado, salida in (("gato", "3_gatos_todas_las_razas.png"), ("perro", "4_perros_todas_las_razas.png")):
        lst = [f"{l}_{r}" for l, r, _ in RAZAS if l == lado]
        ims = [Image.open(os.path.join(RAIZ, "arte", "personajes", n, f"{n}_{d}_{t}.png")) for n in lst for d in DIRS for t, _ in CUADROS]
        pad = 4
        cw = max(i.width for i in ims) + pad * 2; ch = max(i.height for i in ims) + pad * 2
        hoja = Image.new("RGBA", (cw * 12, ch * 7), (0, 0, 0, 0))
        for k, im in enumerate(ims):
            r, c = divmod(k, 12)
            hoja.paste(im, (c * cw + (cw - im.width) // 2, r * ch + ch - pad - im.height), im)
        hoja.save(os.path.join(RAIZ, "arte", "hojas", salida))
        print(salida, hoja.size, cw, ch)
    # vista previa del elenco
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
    nombres = [f"{l}_{r}" for l, r, _ in RAZAS]
    cw = max(previews[n].width for n in nombres) + 30; ch = max(previews[n].height for n in nombres) + 60
    lien = Image.new("RGBA", (cw * 7, ch * 2 + 20), (30, 36, 48, 255)); d = ImageDraw.Draw(lien)
    for k, n in enumerate(nombres):
        r, c = divmod(k, 7)
        im = previews[n]
        lien.alpha_composite(im, (c * cw + (cw - im.width) // 2, r * (ch + 20) + ch - im.height - 10))
        etiqueta = n.split("_", 1)[1].replace("_", " ").replace("gato ", "gato ").title()
        d.text((c * cw + cw // 2, r * (ch + 20) + 20), etiqueta, font=f, fill=(255, 214, 120) if r == 0 else (170, 210, 255), anchor="mm")
    lien.convert("RGB").save(os.path.join(RAIZ, "referencias", "razas_v2.png"))


if __name__ == "__main__":
    main()
