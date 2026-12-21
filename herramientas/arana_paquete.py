"""Proyectos de Godot listos (y sus .zip) de las arañas de elemento y la normal, iguales al de la Voltiaraña V2.

Cada carpeta lleva lo mismo que el original: project.godot, Visor.tscn y visor.gd (el visor con el menú de acciones y
Pausa), Actor.tscn, sonido.gd, el .glb, los 25 sonidos (audio/) y LEEME.txt. El sonido.gd original pone por código dos
luces (en los ojos y sobre el lomo, la del lomo sigue a las descargas Corona00-08): acá se cambian al color del
elemento, y en la araña normal no se ponen (nada brilla). También se le agrega _colores(), que prende los colores por
vértice del cuerpo (algunas versiones de Godot los muestran blancos).

Uso: python3 herramientas/arana_paquete.py <carpeta Voltiarana original> <carpeta con los glb> <carpeta de salida>
     [elementos]
"""
import os, shutil, sys, tempfile, zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arana_elementos as ae
from grifo_paquete import FUNC_COLORES

LUCES = {   # luz de los ojos y luz del lomo (Color html de Godot)
    "fuego": ("ff7a28", "ff6a20"),
    "luz": ("ffd070", "ffc860"),
    "oscuridad": ("ff3030", "8a3cff"),
    "hielo": ("8ad8ff", "9adfff"),
    "tierra": ("6cff4a", "5cff3a"),
}
MAGIA = {
    "normal": "No brilla nada: no tiene los rayos de los colmillos, de las patas ni del lomo, ni las chispas, y el "
              "sonido.gd no le pone luces.",
    "fuego": "Entre los colmillos y en las patas de adelante arden llamitas; en los ataques salen llamaradas y brasas en "
             "vez de rayos y chispas, y sobre el lomo, entre las púas, saltan lenguas de fuego. La llama del abdomen y "
             "las líneas de las patas brillan, y las luces de los ojos y del lomo son anaranjadas.",
    "luz": "Entre los colmillos y en las patas de adelante hay rayos de luz; en los ataques salen rayos y destellos en "
           "vez de rayos eléctricos y chispas, y sobre el lomo, entre las púas, saltan destellos. El sol del abdomen y "
           "las líneas de las patas brillan, y las luces de los ojos y del lomo son doradas.",
    "oscuridad": "Entre los colmillos y en las patas de adelante arden llamas moradas; en los ataques salen llamaradas "
                 "moradas y brasas en vez de rayos y chispas, y sobre el lomo, entre las púas, saltan lenguas moradas. "
                 "El ojo del abismo del abdomen brilla rojo, las líneas de las patas moradas, la luz de los ojos es "
                 "roja y la del lomo morada.",
    "hielo": "Entre los colmillos y en las patas de adelante hay ráfagas de copos de nieve; en los ataques sale aliento "
             "helado con copos en vez de rayos y chispas, y sobre el lomo, entre las púas, saltan copos. El copo del "
             "abdomen y las líneas de las patas brillan, y las luces de los ojos y del lomo son celestes.",
    "tierra": "Entre los colmillos y en las patas de adelante arden llamas verdes; en los ataques salen llamaradas verdes "
              "y brasas en vez de rayos y chispas, y sobre el lomo, entre las púas, saltan lenguas verdes. La gema del "
              "abdomen brilla verde, las líneas de las patas de ámbar, y las luces de los ojos y del lomo son verdes.",
}
LUCES_ORIGINAL = ''' for punto in ["Ojos","Carga"]:
  var luz := OmniLight3D.new()
  luz.light_color = Color("4bcfff") if punto=="Ojos" else Color("7dccff")
  luz.light_energy = 0.46
  luz.omni_range = 0.28
  luz.position = Vector3(0,-0.05,0.085) if punto=="Ojos" else Vector3(0,0.21,0.14)
  $Modelo.find_child(punto,true,false).add_child(luz)
  if punto=="Carga":
   dorsal=luz
   dorsal.omni_range=0.42
   for j in 9:
    rutas.append($Modelo.find_child("Corona%02d"%j,true,false))
'''


def sonido(original, el):
    gd = open(os.path.join(original, "sonido.gd"), encoding="utf-8").read()
    if "_colores()" not in gd:
        assert "func _ready() -> void:\n" in gd and "\nfunc reproducir(" in gd
        gd = gd.replace("func _ready() -> void:\n", "func _ready() -> void:\n _colores()\n", 1)
        gd = gd.replace("\nfunc reproducir(", FUNC_COLORES.replace('"Obsidiana"', '"Amatista"') + "\nfunc reproducir(", 1)
    assert gd.count(LUCES_ORIGINAL) == 1
    if el == "normal":
        gd = gd.replace(LUCES_ORIGINAL, " # la araña normal no brilla: sin luces en los ojos ni en el lomo\n", 1)
    else:
        ojos, lomo = LUCES[el]
        gd = gd.replace('Color("4bcfff") if punto=="Ojos" else Color("7dccff")',
                        'Color("%s") if punto=="Ojos" else Color("%s")' % (ojos, lomo), 1)
    return gd


def leeme(original, el):
    cfg = ae.ARANAS[el]
    texto = open(os.path.join(original, "LEEME.txt"), encoding="utf-8").read()
    resto = texto[texto.index("Descomprime el paquete"):]
    resto = resto[:resto.index("Lomo.mp4")].rstrip() + "\n"          # los videos vienen solo con la Voltiaraña
    resto = resto.replace("Voltiarana/project.godot", "%s/project.godot" % carpeta(el))
    if el == "normal":
        resto = resto.replace("El GLB contiene mallas, movimientos por segmentos, rayos y chispas. Actor.tscn añade "
                              "audio espacial e iluminación.",
                              "El GLB contiene mallas y movimientos por segmentos. Actor.tscn añade audio espacial.")
        resto = resto.replace("La electricidad es visual. ", "")
    else:
        resto = resto.replace("El GLB contiene mallas, movimientos por segmentos, rayos y chispas.",
                              "El GLB contiene mallas, movimientos por segmentos y los efectos del elemento.")
        resto = resto.replace("La electricidad es visual.", "Los efectos son visuales.")
    return (cfg["nombre"].upper() + "   /   Feral Wars\n\n"
            "Es el mismo modelo de la Voltiaraña V2 (las mismas 71 piezas y las mismas 25 acciones, con los mismos "
            "nombres y las mismas curvas), convertida en " + cfg["texto"] + ".\n\n" + MAGIA[el] + "\n"
            "Los sonidos son los mismos 25 de la Voltiaraña." +
            ("" if el == "normal" else " Los colores de lo que brilla están pensados para verse igual en el visor "
             "(renderer Mobile) y en el juego (renderer Compatibility).") + "\n\n" + resto)


def carpeta(el):
    return "Arana_" + el.capitalize()


def armar(original, carpeta_glb, el, salida):
    cfg = ae.ARANAS[el]
    glb = ae.archivo(el)
    tmp = tempfile.mkdtemp()
    dest = os.path.join(tmp, carpeta(el))
    os.makedirs(dest)
    shutil.copy(os.path.join(carpeta_glb, glb), os.path.join(dest, glb))
    shutil.copytree(os.path.join(original, "audio"), os.path.join(dest, "audio"))
    for f in ("Visor.tscn", "visor.gd"):
        shutil.copy(os.path.join(original, f), os.path.join(dest, f))
    proyecto = open(os.path.join(original, "project.godot"), encoding="utf-8").read()
    assert 'config/name="Voltiaraña"' in proyecto
    open(os.path.join(dest, "project.godot"), "w", encoding="utf-8").write(
        proyecto.replace('config/name="Voltiaraña"', 'config/name="%s"' % cfg["nombre"]))
    actor = open(os.path.join(original, "Actor.tscn"), encoding="utf-8").read()
    assert "res://Voltiarana.glb" in actor
    open(os.path.join(dest, "Actor.tscn"), "w", encoding="utf-8").write(actor.replace("res://Voltiarana.glb",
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
    for el in (sys.argv[4:] or list(ae.ARANAS)):
        r = armar(original, carpeta_glb, el, salida)
        print("ok", r, os.path.getsize(r) // 1024, "KB")
