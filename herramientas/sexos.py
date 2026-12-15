"""Versión hembra de cada raza (dic 2026): el jugador elige macho o hembra al crear el personaje.

    python3 herramientas/sexos.py

Las razas de herramientas/personajes_v2.py son los machos (no se tocan). La hembra es la misma raza con
personajes_v2.hembra(raza, p): mismas medidas y patrón, sin las cejas gruesas, con pestañas y rubor
(personajes_v2.rasgos_hembra), y con su propia paleta (personajes_v2.PALETA_HEMBRA: pelaje más suave y
ropa en tonos más femeninos). Escribe, por raza:

  arte3d/personajes/<lado>_<raza>_hembra/<cuadro>.glb          vestida (quieto, camina1, camina2, ataque1, ataque2)
  arte3d/personajes/<lado>_<raza>_hembra/cuerpo_<cuadro>.glb   sin ropa ni arma (+ zarpazo1, zarpazo2)
  arte3d/equipo/<lado>_<raza>_hembra/casco_<rareza>.glb        el casco
  arte3d/equipo/<lado>_<raza>_hembra/arma_<rareza>_<cuadro>.glb el arma (la mano que la toma lleva el pelaje de la hembra)
  arte/personajes/<lado>_<raza>_hembra/<...>_frente_izq_quieto.png   el retrato (menús y HUD)
  referencias/sexos.png                                         macho y hembra lado a lado

Armadura, pantalones y zapatos son los mismos del macho (van con los colores de la rareza y el cuerpo
tiene las mismas medidas), y este script lo comprueba (si no, se detiene). El juego los lee de
arte3d/equipo/<lado>_<raza>/ (juego3d/jugador/razas.gd).

Las mallas van juntas (exportar_equipo.malla_junta), como los cuerpos del macho: pesan mucho menos.
Si cambian personajes_v2.py o equipo.py (y se vuelven a exportar los machos), hay que volver a correr este script.
"""
import importlib.util, os, sys

from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.argv = sys.argv[:1]

spec = importlib.util.spec_from_file_location("exportar_equipo", os.path.join(AQUI, "exportar_equipo.py"))
eqx = importlib.util.module_from_spec(spec)
spec.loader.exec_module(eqx)
ex, eq, pv2 = eqx.ex, eqx.eq, eqx.pv2
vx = pv2.vx

SUFIJO = "_hembra"


def glb(ruta, nombre, voxeles, centro):
    P, N, T, C, I = eqx.malla_junta(voxeles, centro)
    ex.escribir_glb(ruta, nombre, P, N, T, C, I)


def exportar_raza(lado, rid, p):
    macho = f"{lado}_{rid}"
    nombre = macho + SUFIJO
    ph = pv2.hembra(rid, p)
    W = 15 + p.get("ancho", 0)
    centro = (W / 2.0, 5.5)                      # el mismo que exportar_3d / exportar_equipo
    c_pers = os.path.join(RAIZ, "arte3d", "personajes", nombre)
    c_equi = os.path.join(RAIZ, "arte3d", "equipo", nombre)
    for c in (c_pers, c_equi):
        os.makedirs(c, exist_ok=True)
        for f_ in os.listdir(c):
            os.remove(os.path.join(c, f_))
    n = 0
    for tag, paso in pv2.cuadros_3d(p):
        glb(os.path.join(c_pers, f"{tag}.glb"), f"{nombre}_{tag}", pv2.personaje(lado, ph, paso).v, centro)
        n += 1
    for tag, paso in pv2.cuadros_3d(p) + pv2.CUADROS_ZARPAZO:
        cuerpo, pzs = eq.piezas(lado, ph, paso)
        _, pzs_m = eq.piezas(lado, p, paso)
        for slot in pzs:                         # la ropa del macho le calza tal cual (casco y arma van aparte)
            if slot not in ("casco", "arma") and pzs[slot] != pzs_m[slot]:
                raise SystemExit(f"{nombre} {tag}: {slot} no calza igual que en el macho")
        glb(os.path.join(c_pers, f"cuerpo_{tag}.glb"), f"{nombre}_cuerpo_{tag}", cuerpo, centro)
        n += 1
        armas = [("", pzs)]
        if p["arma"] in pv2.ARMAS_DOS_MANOS and (tag, paso) in pv2.cuadros_3d(p):
            # arma a dos manos: el cuerpo con los brazos al medio ("_dos", y "_dos_<forma>" si cambia de forma);
            # el arma también sale de ahí
            armas = []
            for suf2, empuna in eqx.variantes_dos(p):
                cuerpo2, pzs2 = eq.piezas(lado, ph, paso, empuna=empuna)
                _, pzs_m2 = eq.piezas(lado, p, paso, empuna=empuna)
                for slot in pzs2:
                    if slot not in ("casco", "arma") and pzs2[slot] != pzs_m2[slot]:
                        raise SystemExit(f"{nombre} {tag}: {slot} (dos manos{suf2}) no calza igual que en el macho")
                glb(os.path.join(c_pers, f"cuerpo_{tag}{suf2}.glb"), f"{nombre}_cuerpo_{tag}{suf2}", cuerpo2, centro)
                n += 1
                armas.append((suf2[4:], pzs2))
        if (tag, paso) in pv2.cuadros_3d(p):        # el arma (sin arma, el zarpazo no la lleva)
            for suf_a, pz in armas:
                for r, v in pz["arma"].items():
                    if v:
                        glb(os.path.join(c_equi, f"arma_{r}_{tag}{suf_a}.glb"), f"{nombre}_arma_{r}_{tag}{suf_a}", v, centro)
                        n += 1
        if tag == "quieto":                      # la cabeza no se mueve: un casco para todos los cuadros
            for r, v in pzs["casco"].items():
                if v:
                    glb(os.path.join(c_equi, f"casco_{r}.glb"), f"{nombre}_casco_{r}", v, centro)
                    n += 1
    # retrato 2D (mismo dibujo que personajes_v2.main)
    c_2d = os.path.join(RAIZ, "arte", "personajes", nombre)
    os.makedirs(c_2d, exist_ok=True)
    m = vx.Model(); m.v = pv2.personaje(lado, ph, 0).v
    im = vx.render(m, seed=3)
    im.save(os.path.join(c_2d, f"{nombre}_frente_izq_quieto.png"))
    return n, im


def lamina(retratos):
    """referencias/sexos.png: cada raza vestida y sin ropa, macho a la izquierda y hembra a la derecha."""
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
    celdas = []
    for lado, rid, p in pv2.RAZAS:
        fila = []
        for desnudo in (False, True):
            for q in (p, pv2.hembra(rid, p)):
                m = vx.Model(); m.v = pv2.personaje(lado, q, 0, desnudo=desnudo).v
                fila.append(vx.render(m, seed=3))
        celdas.append((f"{lado}_{rid}", fila))
    cw = max(i.width for _, fl in celdas for i in fl) + 8
    ch = max(i.height for _, fl in celdas for i in fl) + 40
    por_fila = 7
    filas = (len(celdas) + por_fila - 1) // por_fila
    hoja = Image.new("RGBA", (cw * 2 * por_fila, ch * 2 * filas), (30, 36, 48, 255))
    d = ImageDraw.Draw(hoja)
    for k, (n, fl) in enumerate(celdas):
        r, c = divmod(k, por_fila)
        x0, y0 = c * 2 * cw, r * 2 * ch
        etiqueta = n.split("_", 1)[1].replace("_", " ").title()
        d.text((x0 + cw, y0 + 16), etiqueta, font=f, fill=(255, 214, 120) if n.startswith("gato") else (170, 210, 255), anchor="mm")
        for j, im in enumerate(fl):
            cx = x0 + (j % 2) * cw + (cw - im.width) // 2
            cy = y0 + (j // 2) * ch + ch - im.height - 4
            hoja.alpha_composite(im, (cx, cy))
    hoja.convert("RGB").save(os.path.join(RAIZ, "referencias", "sexos.png"))
    return hoja.size


def main():
    total = 0
    retratos = {}
    for lado, rid, p in pv2.RAZAS:
        n, im = exportar_raza(lado, rid, p)
        retratos[f"{lado}_{rid}"] = im
        total += n
        print("ok", f"{lado}_{rid}{SUFIJO}", n, "modelos")
    print("lámina", lamina(retratos))
    print("total", total)


if __name__ == "__main__":
    main()
