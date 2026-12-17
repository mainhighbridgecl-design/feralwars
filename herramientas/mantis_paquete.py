"""Proyectos de Godot listos (y sus .zip) de las mantis de elemento y la normal, iguales al de la Mantis Eléctrica V4.

Cada carpeta lleva lo mismo que el original: project.godot, Visor.tscn y visor.gd (el visor con el menú de acciones,
Pausa y el piso que corre en las marchas), Actor.tscn, sonido.gd, el .glb, los 30 sonidos (audio/) y LEEME.txt.
El sonido.gd original pone por código una luz azul y partículas azules en la punta de cada hoz: acá se cambian al color
del elemento, y en la mantis normal y la hembra no se ponen (nada brilla). La hembra es x1,4: su visor.gd y su
Actor.tscn se ajustan a ese tamaño (cámara, saltos, piso de las marchas y altura de la voz). También se le agrega _colores(), que prende los colores
por vértice del cuerpo (algunas versiones de Godot los muestran blancos).

Uso: python3 herramientas/mantis_paquete.py <carpeta Mantis original> <carpeta con los glb> <carpeta de salida>
     [elementos]
"""
import os, shutil, sys, tempfile, zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mantis_elementos as me
import mantis_hembras as mh                                    # registra las hembras de elemento en me.MANTIS
from grifo_paquete import FUNC_COLORES

# luz de la hoz, color de las partículas y su brillo (Color html de Godot)
COLORES = {
    "fuego": ("ff6a20", "ffd27a", "ff4606"),
    "luz": ("ffc860", "fff4d0", "ff9628"),
    "oscuridad": ("8a3cff", "d0b0ff", "6e28ff"),
    "hielo": ("8ad8ff", "f0fbff", "50c8ff"),
    "tierra": ("5cff3a", "dcffb0", "3cff14"),
}
MAGIA = {
    "normal": "No brilla nada: las hoces no tienen rayos ni chispas, y donde pega la hoz se levanta polvo con piedritas.",
    "hembra": "Como la normal, no brilla nada: las hoces no tienen rayos ni chispas, y donde pega la hoz se levanta polvo "
              "con piedritas. Es 1,4 veces más grande que la normal (todo el modelo, también sus saltos y sus pasos), y "
              "el visor de este paquete ya está ajustado a ese tamaño (cámara, saltos y piso de las marchas).",
    "fuego": "Las hoces arden: llamas a lo largo del filo, brasas que saltan de la punta, luz y chispas anaranjadas, y "
             "donde pega queda una explosión de llamas y brasas. Las alas tienen venas de fuego.",
    "luz": "Las hoces brillan con hilos y destellos de luz dorada, de la punta saltan destellos de seis puntas, y donde "
           "pega queda un pilar de luz con rayos. Las alas tienen rayos de luz de oro.",
    "oscuridad": "Las hoces tienen hilos rojos y llamas moradas, de la punta saltan brasas moradas, y donde pega queda una "
                 "explosión de llamas moradas. Las alas tienen venas rojas y moradas.",
    "hielo": "Las hoces tienen hilos de escarcha y copos de nieve, de la punta saltan copos, y donde pega queda un "
             "estallido de nieve. Las alas tienen venas de escarcha.",
    "tierra": "Las hoces tienen hilos de jade y llamas verdes, de la punta saltan brasas verdes, y donde pega queda una "
              "explosión de llamas verdes. Las alas tienen venas verdes y de ámbar.",
}
HEMBRA = ("Como la hembra de la mantis orquídea real, lleva un pétalo en el muslo de cada pata y una corona de cinco "
          "pétalos con una gema que brilla. Sus efectos son más fuertes que los del macho: %s alrededor de las hoces, "
          "%s sobre los rayos de las alas, de la punta de las hoces saltan pétalos de %s y donde pega se abre en el "
          "suelo una flor de %s junto a %s. La luz y las partículas de las hoces también son más grandes y más "
          "fuertes. El visor de este paquete ya está ajustado a su tamaño (cámara, saltos y piso de las marchas).")
MAGIA.update({
    "hembra_fuego": HEMBRA % ("más llamas", "llamitas", "fuego", "fuego", "la explosión de llamas y brasas"),
    "hembra_luz": HEMBRA % ("más hilos, rayos y destellos de luz", "destellos", "luz", "luz", "el pilar de luz"),
    "hembra_oscuridad": HEMBRA % ("más llamas moradas", "llamitas moradas", "llama morada", "llama morada",
                                  "la explosión de llamas moradas"),
    "hembra_hielo": HEMBRA % ("más copos de nieve", "copos", "escarcha", "hielo", "el estallido de nieve"),
    "hembra_tierra": HEMBRA % ("más llamas verdes", "llamitas verdes", "llama verde", "llama verde",
                               "la explosión de llamas verdes"),
})


def sonido(original, el):
    gd = open(os.path.join(original, "sonido.gd"), encoding="utf-8").read()
    if "_colores()" not in gd:
        assert "func _ready() -> void:\n" in gd and "\nfunc reproducir(" in gd
        gd = gd.replace("func _ready() -> void:\n", "func _ready() -> void:\n _colores()\n", 1)
        gd = gd.replace("\nfunc reproducir(", FUNC_COLORES + "\nfunc reproducir(", 1)
    if el in me.SIN_ELEMENTO:
        quitar = ' for lado in ["D", "I"]:\n  iluminar(lado)\n'
        assert quitar in gd
        gd = gd.replace(quitar, " # esta mantis no brilla: sin luz ni partículas en las hoces\n", 1)
    else:
        luz, polvo, brillo = COLORES[me.MANTIS[el].get("elemento", el)]
        cambios = [('Color("448cff")', 'Color("%s")' % luz), ('Color("b7faff")', 'Color("%s")' % polvo),
                   ('Color("68caff")', 'Color("%s")' % brillo)]
        if el.startswith("hembra_"):                           # la hembra: más luz y más partículas, como pétalos
            cambios += [("luz.omni_range = 1.28", "luz.omni_range = 1.9"),
                        ("luces[j].light_energy = 1.14*fuerza*fuerza", "luces[j].light_energy = 1.6*fuerza*fuerza"),
                        ("polvo.amount = 24", "polvo.amount = 44"),
                        ("polvo.lifetime = 0.28", "polvo.lifetime = 0.42"),
                        ("polvo.initial_velocity_max = 2.25", "polvo.initial_velocity_max = 2.9"),
                        ("polvo.scale_amount_max = 1.3", "polvo.scale_amount_max = 1.7"),
                        ("forma.size = Vector3(0.026,0.052,0.026)", "forma.size = Vector3(0.062,0.012,0.044)")]
        for viejo, nuevo in cambios:
            assert gd.count(viejo) == 1, viejo
            gd = gd.replace(viejo, nuevo)
    return gd


def leeme(original, el):
    cfg = me.MANTIS[el]
    texto = open(os.path.join(original, "LEEME.txt"), encoding="utf-8").read()
    resto = texto[texto.index("Descomprime el paquete"):]
    if el in me.SIN_ELEMENTO:
        resto = resto.replace("Actor.tscn contiene el modelo, las luces locales, las partículas y el audio espacial.",
                              "Actor.tscn contiene el modelo y el audio espacial.")
        resto = resto.replace("El GLB incluye la geometría, los arcos eléctricos locales y los clips.",
                              "El GLB incluye la geometría, el polvo de los golpes y los clips.")
        resto = resto.replace("La electricidad es visual. ", "")
    else:
        resto = resto.replace("El GLB incluye la geometría, los arcos eléctricos locales y los clips.",
                              "El GLB incluye la geometría, los efectos del elemento y los clips.")
        resto = resto.replace("La electricidad es visual.", "Los efectos son visuales.")
    resto = resto.replace("Mantis/project.godot", "%s/project.godot" % carpeta(el))
    k = cfg.get("escala")
    if k:                                                      # los saltos y las marchas también crecen
        for viejo in ("recorre 9 m", "recorren 6,36 m", "avanza 6,6 m", "Avanzar 1,44", "Perseguir 2,40", "Acechar 0,96",
                      "Retroceder -1,08"):
            assert viejo in resto, viejo
            palabra, numero, *m = viejo.split(" ")
            nuevo = ("%.2f" % (float(numero.replace(",", ".")) * k)).rstrip("0").rstrip(".").replace(".", ",")
            resto = resto.replace(viejo, " ".join([palabra, nuevo] + m))
    return (cfg["nombre"].upper() + "   /   Feral Wars\n\n"
            "Es el mismo modelo de la Mantis Eléctrica V4 (las mismas 74 piezas y las mismas 30 acciones, con los "
            "mismos nombres y las mismas curvas: respira, mira con las pupilas, mueve antenas, mandíbulas y alas), "
            "convertida en " + cfg["texto"] + ".\n\n" + MAGIA[el] + "\n"
            "Los sonidos son los mismos 30 de la Mantis Eléctrica." +
            ("" if el in me.SIN_ELEMENTO else " Los colores de lo que brilla están pensados para verse igual en el visor "
             "(renderer Mobile) y en el juego (renderer Compatibility).") + "\n\n" + resto)


def _num(x):
    return ("%.3f" % x).rstrip("0").rstrip(".")


def visor_escalado(gd, k):
    """El visor del original encuadra una mantis de ~3,9 m y repone los saltos con sus distancias: se ajusta a x k."""
    cambios = [("var distancia := 8.2", "var distancia := %s" % _num(8.2 * k)),
               ("distancia = 9.1", "distancia = %s" % _num(9.1 * k)),
               ("distancia = 14.0", "distancia = %s" % _num(14.0 * k)),
               ("var foco := Vector3(0,2.15,0.34)", "var foco := Vector3(0,%s,%s)" % (_num(2.15 * k), _num(0.34 * k))),
               ("Vector3.UP * 3.22", "Vector3.UP * %s" % _num(3.22 * k)),
               ('"Salto_largo": Vector3(0,0,9)', '"Salto_largo": Vector3(0,0,%s)' % _num(9 * k)),
               ('"Salto_D": Vector3(6.36,0,0)', '"Salto_D": Vector3(%s,0,0)' % _num(6.36 * k)),
               ('"Salto_I": Vector3(-6.36,0,0)', '"Salto_I": Vector3(-%s,0,0)' % _num(6.36 * k)),
               ('"Salto_de_caza": Vector3(0,0,6.6)', '"Salto_de_caza": Vector3(0,0,%s)' % _num(6.6 * k)),
               ("const AVANCE = [1.44, 2.4, 0.96, -1.08]", "const AVANCE = [%s]" % ", ".join(
                   _num(v * k) for v in (1.44, 2.4, 0.96, -1.08))),
               ("minf(21.0,distancia+0.49)", "minf(%s,distancia+0.49)" % _num(21.0 * k))]
    for viejo, nuevo in cambios:
        assert gd.count(viejo) == 1, viejo
        gd = gd.replace(viejo, nuevo)
    return gd


def carpeta(el):
    if el.startswith("hembra_"):
        return "Mantis_Hembra_" + el[7:].capitalize()
    return "Mantis_" + el.capitalize()


def archivo(el):
    if el.startswith("hembra_"):
        return mh.archivo(el[7:])
    return me.archivo(el)


def armar(original, carpeta_glb, el, salida):
    cfg = me.MANTIS[el]
    glb = archivo(el)
    tmp = tempfile.mkdtemp()
    dest = os.path.join(tmp, carpeta(el))
    os.makedirs(dest)
    shutil.copy(os.path.join(carpeta_glb, glb), os.path.join(dest, glb))
    shutil.copytree(os.path.join(original, "audio"), os.path.join(dest, "audio"))
    shutil.copy(os.path.join(original, "Visor.tscn"), os.path.join(dest, "Visor.tscn"))
    visor = open(os.path.join(original, "visor.gd"), encoding="utf-8").read()
    if cfg.get("escala"):
        visor = visor_escalado(visor, cfg["escala"])
    open(os.path.join(dest, "visor.gd"), "w", encoding="utf-8").write(visor)
    proyecto = open(os.path.join(original, "project.godot"), encoding="utf-8").read()
    assert 'config/name="Mantis Eléctrica"' in proyecto
    open(os.path.join(dest, "project.godot"), "w", encoding="utf-8").write(
        proyecto.replace('config/name="Mantis Eléctrica"', 'config/name="%s"' % cfg["nombre"]))
    actor = open(os.path.join(original, "Actor.tscn"), encoding="utf-8").read()
    assert "res://Mantis_Animado.glb" in actor
    actor = actor.replace("res://Mantis_Animado.glb", "res://" + glb)
    if cfg.get("escala"):                                      # la voz sale de la cabeza, que ahora está más arriba
        assert "position = Vector3(0, 2.6, 0.4)" in actor
        k = cfg["escala"]
        actor = actor.replace("position = Vector3(0, 2.6, 0.4)", "position = Vector3(0, %s, %s)" % (_num(2.6 * k),
                                                                                                    _num(0.4 * k)))
    open(os.path.join(dest, "Actor.tscn"), "w", encoding="utf-8").write(actor)
    open(os.path.join(dest, "sonido.gd"), "w", encoding="utf-8").write(sonido(original, el))
    open(os.path.join(dest, "LEEME.txt"), "w", encoding="utf-8").write(leeme(original, el))
    os.makedirs(salida, exist_ok=True)
    ruta = os.path.join(salida, "%s_Completo.zip" % carpeta(el))
    with zipfile.ZipFile(ruta, "w", zipfile.ZIP_DEFLATED) as z:
        for base, _, archivos in os.walk(dest):
            for a in sorted(archivos):
                completo = os.path.join(base, a)
                z.write(completo, os.path.relpath(completo, tmp))
    shutil.rmtree(tmp)
    return ruta


if __name__ == "__main__":
    original, carpeta_glb, salida = sys.argv[1], sys.argv[2], sys.argv[3]
    for el in (sys.argv[4:] or list(me.MANTIS)):
        r = armar(original, carpeta_glb, el, salida)
        print("ok", r, os.path.getsize(r) // 1024, "KB")
