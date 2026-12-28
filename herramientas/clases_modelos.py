"""Modelos de las razas con una clase que no es la suya de nacimiento (dic 2026: cada raza elige entre 3).

    python3 herramientas/clases_modelos.py

El cuerpo (pelaje, patrón, orejas, cola, ojos, medidas) es de la raza y la ropa y el arma son de la clase. Lo que sale igual a un modelo que ya existe
(el cuerpo de la raza, la ropa de la raza que nació con esa clase, el macho para la hembra...) no se guarda de nuevo: queda anotado en el índice.

  arte3d/clases/<lado>_<raza>__<clase>[_hembra]/<archivo>.glb    lo que es nuevo, con los nombres de siempre (cuerpo_<cuadro>, casco_<rareza>, arma_...)
  arte3d/clases/<...>/quieto.glb                                 vestida con los colores de su clase, para elegirla y para la lista de personajes
  arte3d/clases/indice.json                                      por carpeta: "archivos" = {archivo: dónde está} ("" = en su carpeta, false = no lleva).
                                                                 Lo que no aparece está donde siempre: el cuerpo y la cara en la raza; lo demás, en
                                                                 la casa de la clase
  arte/personajes/<carpeta>/<carpeta>_frente_izq_quieto.png      el retrato

La cara (ojos y boca) es la de la raza: arte3d/caras. Solo cambian las piezas de la cara vestida donde la ropa la tapa (la máscara del Ninja).
Correr después de exportar_3d.py, exportar_equipo.py, sexos.py, caras.py y exportar_ocio.py. El Maine Coon queda fuera: su cuerpo es el modelo con
esqueleto (personaje_vivo.gd), no estos cuadros; lo suyo lo hace maine_coon_clases.py.
"""
import hashlib, importlib.util, json, os, shutil, sys
from multiprocessing import Pool

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.argv = sys.argv[:1]


def _cargar(nombre, archivo):
    spec = importlib.util.spec_from_file_location(nombre, os.path.join(AQUI, archivo))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


oc = _cargar("exportar_ocio", "exportar_ocio.py")
cm, eqx, eq, pv2 = oc.cm, oc.eqx, oc.eq, oc.pv2
vx = pv2.vx
CLASES = json.load(open(os.path.join(RAIZ, "juego", "datos", "clases.json"), encoding="utf-8"))
POR_RAZA = {rid: (lado, p) for lado, rid, p in pv2.RAZAS}
SIN_CUADROS = ("maine_coon",)
SALIDA = os.path.join(RAIZ, "arte3d", "clases")

# Lo que pone la raza: su cuerpo. Todo lo demás (ropa, arma, capa, bufanda, trajes, paleta) es de la clase.
DEL_CUERPO = ("cola", "cuerpo", "pelo", "pelo2", "claro", "ojo", "ojo2", "patron", "orejas", "melena", "antes", "pecho_blanco", "melena_grande", "puntos_cejas",
              "flecos", "hocico_oscuro", "ancho", "arrugas", "mascara_husky")

def mezcla(rid, clase, hembra):
    """Los parámetros de personajes_v2 para esa raza con esa clase."""
    casa = CLASES["clases"][clase]["casa"]
    r, c = POR_RAZA[rid][1], POR_RAZA[casa][1]
    if hembra:
        r, c = pv2.hembra(rid, r), pv2.hembra(casa, c)
    p = {k: v for k, v in c.items() if k not in DEL_CUERPO}
    p.update({k: v for k, v in r.items() if k in DEL_CUERPO})
    return p


def modelos(lado, q):
    """{archivo sin extensión: vóxeles} de todo lo que el juego carga para esos parámetros. La cara va aparte (arte3d/caras): es de la raza."""
    out = {}
    _, zona, _ = cm.zonas(lado, q, True)
    Z = zona["ojos"] | zona["boca"]
    ref = pv2.personaje(lado, q, 0, desnudo=True).v

    def sin_cara(v):
        return {k: c for k, c in v.items() if not (k in Z and c == ref.get(k))}

    dos = q["arma"] in pv2.ARMAS_DOS_MANOS
    for tag, paso in pv2.cuadros_3d(q) + pv2.CUADROS_ZARPAZO:
        zarpazo = (tag, paso) in pv2.CUADROS_ZARPAZO
        juegos = [("", False)] + (eqx.variantes_dos(q) if dos and not zarpazo else [])
        for suf, empuna in juegos:
            cuerpo, pzs = eq.piezas(lado, q, paso, empuna=empuna)
            out[f"cuerpo_{tag}{suf}"] = sin_cara(cuerpo)
            for slot, por_r in pzs.items():
                if slot == "casco" and (tag != "quieto" or suf):
                    continue
                if slot == "arma" and (zarpazo or (dos and not suf)):
                    continue
                for r, v in por_r.items():
                    if v:
                        out[f"casco_{r}" if slot == "casco" else (f"arma_{r}_{tag}{suf[4:]}" if slot == "arma" else f"{slot}_{r}_{tag}{suf}")] = v
    # la pose de descanso (exportar_ocio.py): lo mismo del cuadro quieto, partido en piezas
    for a in list(out):
        if a.startswith("casco_"):
            out[a + "_ocio"] = out[a]
        elif a.endswith("_quieto") and not a.startswith("arma_"):
            out[a[:-7] + "_ocio"] = out[a]
    # vestida, sin la cara que se elige, y la cara que va encima (caras.py)
    ref, zona, caras = cm.zonas(lado, q, False)
    Z = zona["ojos"] | zona["boca"]
    out["quieto"] = {k: c for k, c in ref.items() if k not in Z}
    for parte, piezas in caras.items():
        for i, v in enumerate(piezas):
            out[f"vestida_{parte}_{i}"] = v
    return out


def huella(archivo, v, q):
    """Dos archivos son el mismo modelo si tienen la misma huella (los de descanso van en otro formato)."""
    return hashlib.md5(repr((archivo.endswith("_ocio"), 15 + q.get("ancho", 0), sorted(v.items()))).encode()).hexdigest()


def glb(ruta, nombre, v, q):
    W = 15 + q.get("ancho", 0)
    if nombre.endswith("_ocio"):
        oc.glb_partes(ruta, nombre, v, W)
    else:
        P, N, T, C, I = eqx.malla_junta(v, (W / 2.0, 5.5))
        eqx.ex.escribir_glb(ruta, nombre, P, N, T, C, I)


def carpeta_de(archivo, nombre, hembra):
    """Dónde está guardado `archivo` de esa raza ("gato_angora"), sin "arte3d/" ni la extensión: la ropa de la hembra es la del macho (sexos.py)."""
    if archivo.startswith("cuerpo_"):
        return f"personajes/{nombre}{'_hembra' if hembra else ''}/{archivo}"
    if archivo.startswith("vestida_"):
        return f"caras/{nombre}{'_hembra' if hembra else ''}/{archivo}"
    propio = archivo.startswith(("casco_", "arma_"))
    return f"equipo/{nombre}{'_hembra' if hembra and propio else ''}/{archivo}"


def _de_siempre(a):
    rid, hembra = a
    lado, p = POR_RAZA[rid]
    q = pv2.hembra(rid, p) if hembra else p
    return [(huella(n, v, q), n, carpeta_de(n, f"{lado}_{rid}", hembra)) for n, v in modelos(lado, q).items() if n != "quieto"]


def _combinacion(a):
    """[(archivo, huella)] de la combinación y con qué opciones de la cara choca el casco."""
    rid, clase, hembra = a
    lado = POR_RAZA[rid][0]
    q = mezcla(rid, clase, hembra)
    todo = modelos(lado, q)
    _, _, caras = cm.zonas(lado, q, True)
    con_casco = {}
    for n, v in todo.items():
        if n.startswith(("cuerpo_", "vestida_")) or n.endswith("_ocio") or n == "quieto":
            continue
        for parte, piezas in caras.items():
            chocan = [i for i, pz in enumerate(piezas) if any(k in v for k in pz)]
            if chocan and n.startswith("casco_"):
                con_casco[parte] = 0                         # con el casco puesto va la opción 0, como en caras.py
            elif chocan and not n.startswith("arma_"):       # la cuerda del arco pasa por delante de la boca: igual que en el Mau
                raise RuntimeError(f"{rid} {clase}: {parte} {chocan} choca con {n}")
    return a, [(n, huella(n, v, q) if v else "") for n, v in todo.items()], con_casco


def _escribir(a):
    (rid, clase, hembra), archivos = a
    lado = POR_RAZA[rid][0]
    q = mezcla(rid, clase, hembra)
    c = f"{lado}_{rid}__{clase}" + ("_hembra" if hembra else "")
    os.makedirs(os.path.join(SALIDA, c), exist_ok=True)
    todo = modelos(lado, q) if archivos else {}
    for n in archivos:
        glb(os.path.join(SALIDA, c, n + ".glb"), f"{c}_{n}", todo[n], q)
    c2 = os.path.join(RAIZ, "arte", "personajes", c)          # el retrato (mismo dibujo que personajes_v2.main)
    os.makedirs(c2, exist_ok=True)
    m = vx.Model()
    m.v = pv2.personaje(lado, q, 0).v
    vx.render(m, seed=3).save(os.path.join(c2, f"{c}_frente_izq_quieto.png"))
    return c, len(archivos)


def main():
    casa = {c: d["casa"] for c, d in CLASES["clases"].items()}
    donde = {}                                                # huella -> {archivo: [dónde está ese modelo]}
    indice = {}
    nuevos = []
    shutil.rmtree(SALIDA, ignore_errors=True)
    with Pool() as pool:
        for lista in pool.imap(_de_siempre, [(r, h) for r in POR_RAZA for h in (False, True)]):
            for h, n, ruta in lista:
                if os.path.exists(os.path.join(RAIZ, "arte3d", ruta + ".glb")):
                    donde.setdefault(h, {}).setdefault(n, []).append(ruta)
        pares = [(r, c, h) for r, cs in CLASES["razas"].items() if r not in SIN_CUADROS for c in cs[1:] for h in (False, True)]
        for (rid, clase, hembra), archivos, con_casco in pool.imap(_combinacion, pares):
            lado = POR_RAZA[rid][0]
            base = f"{lado}_{rid}__{clase}"
            c = base + ("_hembra" if hembra else "")
            de_otro, propios = {}, []
            for n, h in archivos:
                if not h:                                    # la ropa se la tapa: esa parte de la cara no va
                    de_otro[n] = False
                    continue
                ropa = not n.startswith(("cuerpo_", "casco_", "arma_", "vestida_")) and n != "quieto"
                if hembra and ropa:                          # la ropa de la hembra es la del macho, como en las demás
                    if indice[base]["_"][n] != h:
                        raise RuntimeError(f"{c}: {n} no calza igual que en el macho")
                    continue
                normal = carpeta_de(n, f"{lado}_{rid if n.startswith(('cuerpo_', 'vestida_')) else casa[clase]}", hembra)
                hay = donde.get(h, {})
                if any(normal in rutas for rutas in hay.values()):
                    continue
                if hay:
                    de_otro[n] = (hay.get(n) or next(iter(hay.values())))[0]
                    continue
                donde[h] = {n: [f"clases/{c}/{n}"]}
                de_otro[n] = ""
                propios.append(n)
            indice[c] = {"archivos": de_otro, "_": dict(archivos)}
            if con_casco:
                indice[c]["con_casco"] = con_casco
            nuevos.append(((rid, clase, hembra), propios))
        for c, n in pool.imap_unordered(_escribir, nuevos):
            print("ok", c, n, "modelos nuevos,", len(indice[c]["archivos"]) - n, "de otra carpeta", flush=True)
    for d in indice.values():
        del d["_"]
    with open(os.path.join(SALIDA, "indice.json"), "w", encoding="utf-8") as f:
        json.dump(indice, f, ensure_ascii=False, separators=(",", ":"), sort_keys=True)
    print(sum(len(p) for _, p in nuevos), "modelos nuevos")


if __name__ == "__main__":
    main()
