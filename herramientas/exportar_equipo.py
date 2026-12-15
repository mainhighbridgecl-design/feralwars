"""Modelos 3D del equipo y datos de los objetos.

python3 herramientas/exportar_equipo.py

Por raza y por cuadro (quieto, camina1, camina2, ataque1, ataque2; el ninja también lanza1, lanza2):
  arte3d/personajes/<lado>_<raza>/cuerpo_<cuadro>.glb          el cuerpo sin arma
  arte3d/equipo/<lado>_<raza>/<slot>_<rareza>_<cuadro>.glb       cada pieza (casco, armadura, pantalones, zapatos, arma)
Las piezas van encima del cuerpo con el mismo centro, así que en el juego se cuelgan del mismo nodo.
Y juego/datos/equipo.json con todos los objetos (nombre, slot, rareza, para qué clases, nivel y bonos de stats).
"""
import importlib.util, json, os, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.argv = sys.argv[:1]


def _cargar(nombre, archivo):
    spec = importlib.util.spec_from_file_location(nombre, os.path.join(AQUI, archivo))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


ex = _cargar("exportar_3d", "exportar_3d.py")
eq = _cargar("equipo", "equipo.py")
pv2 = eq.pv2

NIVEL = {"normal": 1, "superior": 10, "epico": 25, "legendario": 40}
MULT = {"normal": 1, "superior": 2, "epico": 3, "legendario": 5}
# bonos base (en puntos de stat, se suman a los que reparte el jugador)
BONO_SLOT = {
    "casco": {"vitalidad": 2},
    "armadura": {"vitalidad": 4},
    "pantalones": {"vitalidad": 1, "inteligencia": 1},
    "zapatos": {"agilidad": 2},
}
BONO_ARMA = {   # según el arma de la clase (las de distancia dan Destreza en vez de Fuerza)
    "mandoble": {"fuerza": 2, "suerte": 1}, "maza_escudo": {"fuerza": 2, "vitalidad": 1}, "hachas": {"fuerza": 2, "suerte": 1},
    "lanza_escudo": {"fuerza": 2, "vitalidad": 1}, "garrote": {"fuerza": 2, "agilidad": 1}, "punos": {"fuerza": 1, "agilidad": 2},
    "dagas": {"fuerza": 1, "suerte": 1, "agilidad": 1}, "arco": {"destreza": 1, "suerte": 1, "agilidad": 1}, "ballesta": {"destreza": 2, "suerte": 1},
    "baculo": {"inteligencia": 2, "suerte": 1}, "ninja": {"fuerza": 2, "agilidad": 1}, "katana": {"fuerza": 2, "agilidad": 1},
    "baston": {"inteligencia": 3}, "totem": {"inteligencia": 2, "vitalidad": 1},
}
NOMBRE_ARMA = {"mandoble": "Mandoble", "baston": "Bastón", "arco": "Arco", "dagas": "Dagas", "punos": "Puño",
               "garrote": "Garrote", "maza_escudo": "Maza y escudo", "totem": "Tótem", "baculo": "Báculo de calavera",
               "ballesta": "Arsenal", "hachas": "Hachas", "lanza_escudo": "Lanza y escudo", "ninja": "Shuriken y ninjatō",
               "katana": "Katana"}
# El arma del Husky era el piolet: sus objetos guardados (inventarios y equipo en el servidor, forja, tienda de batalla)
# siguen con el id arma_piolet_*; si cambiara, el servidor borraría el progreso de esos personajes.
# Igual el Gato rubio: su garrote pasó a ser la katana del Samurái (14 dic 2026) y sigue con el id arma_garrote_*.
ID_ARMA = {"ninja": "piolet", "katana": "garrote"}
NOMBRE_PIEZA = {
    "pesado": {"casco": "Yelmo", "armadura": "Coraza", "pantalones": "Grebas", "zapatos": "Botas de placas"},
    "mago": {"casco": "Capucha", "armadura": "Túnica", "pantalones": "Falda arcana", "zapatos": "Sandalias"},
    "ligero": {"casco": "Gorro de cuero", "armadura": "Chaleco", "pantalones": "Calzas", "zapatos": "Botas ligeras"},
    "monje": {"casco": "Cinta", "armadura": "Gi", "pantalones": "Pantalón de gi", "zapatos": "Zapatillas"},
}
APELLIDO = {"normal": "de hierro", "superior": "de acero azul", "epico": "real", "legendario": "del sol"}
APELLIDO_MAGO = {"normal": "de lino", "superior": "del aprendiz", "epico": "del archimago", "legendario": "celestial"}


import numpy as np

EJES = {  # dirección -> (eje normal, ejes u, v)
    (1, 0, 0): (0, 2, 1), (-1, 0, 0): (0, 1, 2), (0, 1, 0): (1, 0, 2), (0, -1, 0): (1, 2, 0), (0, 0, 1): (2, 1, 0), (0, 0, -1): (2, 0, 1),
}


def malla_junta(voxeles, centro, escala=None):
    """Como exportar_3d.malla pero junta en un solo rectángulo las caras vecinas del mismo color (pesa mucho menos).
    La UV va de 0 a ancho/alto en vóxeles: el shader repite el borde de cada vóxel con fract(UV).
    Los colores de equipo.BRILLOS van con alfa 0,5: el shader los hace pulsar."""
    escala = escala or ex.VOXEL
    cx, cz = centro
    P, N, T, C, I = [], [], [], [], []
    for d, (a, u, w) in EJES.items():
        caras = {}
        for k, col in voxeles.items():
            vec = (k[0] + d[0], k[1] + d[1], k[2] + d[2])
            if vec in voxeles:
                continue
            capa = k[a] + (1 if d[a] > 0 else 0)
            caras.setdefault(capa, {})[(k[u], k[w])] = col
        for capa, grid in caras.items():
            hecho = set()
            for (pu, pw) in sorted(grid):
                if (pu, pw) in hecho:
                    continue
                col = grid[(pu, pw)]
                ancho = 1
                while (pu + ancho, pw) in grid and (pu + ancho, pw) not in hecho and grid[(pu + ancho, pw)] == col:
                    ancho += 1
                alto = 1
                while all((pu + i, pw + alto) in grid and (pu + i, pw + alto) not in hecho and grid[(pu + i, pw + alto)] == col for i in range(ancho)):
                    alto += 1
                for i in range(ancho):
                    for j in range(alto):
                        hecho.add((pu + i, pw + j))
                esquinas = [(0, 0), (ancho, 0), (ancho, alto), (0, alto)]
                base = len(P)
                cuatro = []
                for (eu, ew) in esquinas:
                    q = [0, 0, 0]
                    q[a] = capa
                    q[u] = pu + eu
                    q[w] = pw + ew
                    cuatro.append(((q[0] - cx) * escala, q[1] * escala, (q[2] - cz) * escala))
                # orden antihorario visto desde fuera: se revisa con la normal
                e1 = np.subtract(cuatro[1], cuatro[0]); e2 = np.subtract(cuatro[2], cuatro[0])
                if np.dot(np.cross(e1, e2), d) < 0:
                    cuatro = [cuatro[0], cuatro[3], cuatro[2], cuatro[1]]
                    uvs = [(0, 0), (0, alto), (ancho, alto), (ancho, 0)]
                else:
                    uvs = [(0, 0), (ancho, 0), (ancho, alto), (0, alto)]
                alfa = 0.5 if tuple(col) in eq.BRILLOS else 1.0
                rgb = [c / 255.0 for c in col]
                for q, uv in zip(cuatro, uvs):
                    P.append(q); N.append(d); T.append(uv); C.append(rgb + [alfa])
                I += [base, base + 1, base + 2, base, base + 2, base + 3]
    return (np.array(P, np.float32), np.array(N, np.float32), np.array(T, np.float32),
            np.array(C, np.float32), np.array(I, np.uint32))


def _bonos(base, rareza):
    return {k: v * MULT[rareza] for k, v in base.items()}


def datos_objetos():
    objetos = []
    estilos = {}
    armas = {}
    for lado, rid, p in pv2.RAZAS:
        estilos.setdefault(eq.ESTILO[p["equipo"]], []).append(rid)
        armas.setdefault(p["arma"], []).append(rid)
    for estilo, razas in estilos.items():
        for slot in ("casco", "armadura", "pantalones", "zapatos"):
            for r in eq.RAREZAS:
                ap = (APELLIDO_MAGO if estilo == "mago" else APELLIDO)[r]
                objetos.append({"id": f"{slot}_{estilo}_{r}", "nombre": f"{NOMBRE_PIEZA[estilo][slot]} {ap}", "slot": slot,
                                "rareza": r, "estilo": estilo, "razas": sorted(razas), "nivel": NIVEL[r],
                                "bonos": _bonos(BONO_SLOT[slot], r)})
    for arma, razas in armas.items():
        for r in eq.RAREZAS:
            objetos.append({"id": f"arma_{ID_ARMA.get(arma, arma)}_{r}", "nombre": f"{NOMBRE_ARMA[arma]} {APELLIDO[r]}", "slot": "arma",
                            "rareza": r, "arma": arma, "razas": sorted(razas), "nivel": NIVEL[r],
                            "bonos": _bonos(BONO_ARMA[arma], r)})
    return objetos


def variantes_dos(p):
    """(sufijo, empuna) de los modelos con el arma a dos manos: "_dos" y, si el arma cambia de forma, "_dos_<forma>".
    El arma de cada uno se llama arma_<rareza>_<cuadro>.glb y arma_<rareza>_<cuadro>_<forma>.glb."""
    return [("_dos", True)] + [(f"_dos_{m}", m) for m in pv2.MODOS_ARMA.get(p["arma"], ())]


def main():
    total = 0
    for lado, rid, p in pv2.RAZAS:
        nombre = f"{lado}_{rid}"
        W = 15 + p.get("ancho", 0)
        centro = (W / 2.0, 5.5)              # el mismo que exportar_3d.exportar_personajes
        c_cuerpo = os.path.join(RAIZ, "arte3d", "personajes", nombre)
        c_equipo = os.path.join(RAIZ, "arte3d", "equipo", nombre)
        os.makedirs(c_equipo, exist_ok=True)
        for f_ in os.listdir(c_equipo):
            os.remove(os.path.join(c_equipo, f_))
        dos = p["arma"] in pv2.ARMAS_DOS_MANOS
        for tag, paso in pv2.cuadros_3d(p):   # también ataque1 / ataque2 (y lanza1 / lanza2): el equipo sigue al golpe
            cuerpo, pzs = eq.piezas(lado, p, paso)
            P, N, T, C, I = malla_junta(cuerpo, centro)
            ex.escribir_glb(os.path.join(c_cuerpo, f"cuerpo_{tag}.glb"), f"{nombre}_cuerpo_{tag}", P, N, T, C, I)
            juegos = [("", pzs)]
            if dos:
                # arma a dos manos: con el arma puesta, el cuerpo y la ropa van con los brazos al medio ("_dos");
                # el arma que cambia de forma (Beagle) tiene además "_dos_<forma>" para cada forma
                for suf2, empuna in variantes_dos(p):
                    cuerpo2, pzs2 = eq.piezas(lado, p, paso, empuna=empuna)
                    P, N, T, C, I = malla_junta(cuerpo2, centro)
                    ex.escribir_glb(os.path.join(c_cuerpo, f"cuerpo_{tag}{suf2}.glb"), f"{nombre}_cuerpo_{tag}{suf2}", P, N, T, C, I)
                    juegos.append((suf2, pzs2))
            for suf, pz in juegos:
                for slot, por_r in pz.items():
                    if slot == "casco" and (tag != "quieto" or suf):
                        continue                 # la cabeza no se mueve al caminar: un solo casco para los 3 cuadros
                    if slot == "arma" and dos and not suf:
                        continue                 # el arma de dos manos sale de los "_dos" (con los brazos al medio)
                    for r, v in por_r.items():
                        if not v:
                            continue
                        P, N, T, C, I = malla_junta(v, centro)
                        archivo = f"{slot}_{r}.glb" if slot == "casco" else (f"arma_{r}_{tag}{suf[4:]}.glb" if slot == "arma" else f"{slot}_{r}_{tag}{suf}.glb")
                        ex.escribir_glb(os.path.join(c_equipo, archivo), f"{nombre}_{archivo[:-4]}", P, N, T, C, I)
                        total += 1
        for tag, paso in pv2.CUADROS_ZARPAZO:  # ataque sin arma: zarpazo con garras (el arma no va)
            cuerpo, pzs = eq.piezas(lado, p, paso)
            P, N, T, C, I = malla_junta(cuerpo, centro)
            ex.escribir_glb(os.path.join(c_cuerpo, f"cuerpo_{tag}.glb"), f"{nombre}_cuerpo_{tag}", P, N, T, C, I)
            for slot, por_r in pzs.items():
                if slot in ("casco", "arma"):
                    continue
                for r, v in por_r.items():
                    if not v:
                        continue
                    P, N, T, C, I = malla_junta(v, centro)
                    archivo = f"{slot}_{r}_{tag}.glb"
                    ex.escribir_glb(os.path.join(c_equipo, archivo), f"{nombre}_{archivo[:-4]}", P, N, T, C, I)
                    total += 1
        print("ok", nombre)
    objetos = datos_objetos()
    ruta = os.path.join(RAIZ, "juego", "datos", "equipo.json")
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump({"slots": eq.SLOTS, "rarezas": eq.RAREZAS, "objetos": objetos}, f, ensure_ascii=False, indent=1)
    print("piezas", total, "objetos", len(objetos), "->", ruta)


if __name__ == "__main__":
    main()
