"""Proyectos de Godot listos (y sus .zip) de las mantis de elemento y la normal, iguales al de la Mantis Eléctrica V4.

Cada carpeta lleva lo mismo que el original: project.godot, Visor.tscn y visor.gd (el visor con el menú de acciones,
Pausa y el piso que corre en las marchas), Actor.tscn, sonido.gd, el .glb, los 30 sonidos (audio/) y LEEME.txt.
El sonido.gd original pone por código una luz azul y partículas azules en la punta de cada hoz: acá se cambian al color
del elemento, y en la mantis normal no se ponen (nada brilla). También se le agrega _colores(), que prende los colores
por vértice del cuerpo (algunas versiones de Godot los muestran blancos).

Uso: python3 herramientas/mantis_paquete.py <carpeta Mantis original> <carpeta con los glb> <carpeta de salida>
     [elementos]
"""
import os, shutil, sys, tempfile, zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mantis_elementos as me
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


def sonido(original, el):
    gd = open(os.path.join(original, "sonido.gd"), encoding="utf-8").read()
    if "_colores()" not in gd:
        assert "func _ready() -> void:\n" in gd and "\nfunc reproducir(" in gd
        gd = gd.replace("func _ready() -> void:\n", "func _ready() -> void:\n _colores()\n", 1)
        gd = gd.replace("\nfunc reproducir(", FUNC_COLORES + "\nfunc reproducir(", 1)
    if el == "normal":
        quitar = ' for lado in ["D", "I"]:\n  iluminar(lado)\n'
        assert quitar in gd
        gd = gd.replace(quitar, " # la mantis normal no brilla: sin luz ni partículas en las hoces\n", 1)
    else:
        luz, polvo, brillo = COLORES[el]
        for viejo, nuevo in (('Color("448cff")', 'Color("%s")' % luz), ('Color("b7faff")', 'Color("%s")' % polvo),
                             ('Color("68caff")', 'Color("%s")' % brillo)):
            assert gd.count(viejo) == 1
            gd = gd.replace(viejo, nuevo)
    return gd


def leeme(original, el):
    cfg = me.MANTIS[el]
    texto = open(os.path.join(original, "LEEME.txt"), encoding="utf-8").read()
    resto = texto[texto.index("Descomprime el paquete"):]
    if el == "normal":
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
    return (cfg["nombre"].upper() + "   /   Feral Wars\n\n"
            "Es el mismo modelo de la Mantis Eléctrica V4 (las mismas 74 piezas y las mismas 30 acciones, con los "
            "mismos nombres y las mismas curvas: respira, mira con las pupilas, mueve antenas, mandíbulas y alas), "
            "convertida en " + cfg["texto"] + ".\n\n" + MAGIA[el] + "\n"
            "Los sonidos son los mismos 30 de la Mantis Eléctrica. Los colores de lo que brilla están pensados para "
            "verse igual en el visor (renderer Mobile) y en el juego (renderer Compatibility).\n\n" + resto)


def carpeta(el):
    return "Mantis_" + el.capitalize()


def armar(original, carpeta_glb, el, salida):
    cfg = me.MANTIS[el]
    glb = me.archivo(el)
    tmp = tempfile.mkdtemp()
    dest = os.path.join(tmp, carpeta(el))
    os.makedirs(dest)
    shutil.copy(os.path.join(carpeta_glb, glb), os.path.join(dest, glb))
    shutil.copytree(os.path.join(original, "audio"), os.path.join(dest, "audio"))
    for f in ("Visor.tscn", "visor.gd"):
        shutil.copy(os.path.join(original, f), os.path.join(dest, f))
    proyecto = open(os.path.join(original, "project.godot"), encoding="utf-8").read()
    assert 'config/name="Mantis Eléctrica"' in proyecto
    open(os.path.join(dest, "project.godot"), "w", encoding="utf-8").write(
        proyecto.replace('config/name="Mantis Eléctrica"', 'config/name="%s"' % cfg["nombre"]))
    actor = open(os.path.join(original, "Actor.tscn"), encoding="utf-8").read()
    assert "res://Mantis_Animado.glb" in actor
    open(os.path.join(dest, "Actor.tscn"), "w", encoding="utf-8").write(actor.replace("res://Mantis_Animado.glb",
                                                                                      "res://" + glb))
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
