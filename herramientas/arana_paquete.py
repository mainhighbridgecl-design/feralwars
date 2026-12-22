"""Proyectos de Godot listos (y sus .zip) de las arañas de elemento y la normal, iguales al de la Voltiaraña V2.

Cada carpeta lleva lo mismo que el original: project.godot, Visor.tscn y visor.gd (el visor con el menú de acciones y
Pausa; acá con un piso de marcas que corre en las marchas), Actor.tscn, sonido.gd, el .glb, los 25 sonidos (audio/) y
LEEME.txt. El sonido.gd original pone por código dos
luces (en los ojos y sobre el lomo, la del lomo sigue a las descargas Corona00-08): acá se cambian al color del
elemento, y en la araña normal no se ponen (nada brilla). También se le agrega _colores(), que prende los colores por
vértice del cuerpo (algunas versiones de Godot los muestran blancos).

Uso: python3 herramientas/arana_paquete.py <carpeta Voltiarana original> <carpeta con los glb> <carpeta de salida>
     [elementos]
"""
import os, shutil, sys, tempfile, zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arana_elementos as ae
import arana_movimiento as mv
import dragon_luz as dl
from arana_esqueleto import Medidas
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
    "fuego": "No tiene electricidad: el lomo arde entero, hay fogatas en las rodillas, bajo las patas y entre los "
             "colmillos, lenguas de fuego en las patas y brasas que suben. Al morder y al saltar suelta un estallido y una "
             "llamarada. Las llamas se mecen, no parpadean.",
    "luz": "No tiene electricidad: del lomo sale una corona de rayos de luz con un halo de oro que gira encima, estrellas que "
           "titilan alrededor y un sol bajo cada pata. Al morder y al saltar suelta un estallido y un haz de luz.",
    "oscuridad": "No tiene electricidad: el lomo, las rodillas y las pisadas arden en llama morada, tiene ojos rojos en las patas "
                 "y suben brasas moradas y rojas. Al morder y al saltar suelta un estallido y una llamarada morada.",
    "hielo": "No tiene electricidad: le crecen cristales de hielo en el lomo, las patas y las pisadas, y caen copos de nieve "
             "alrededor. Al morder y al saltar suelta un estallido y un soplo de copos.",
    "tierra": "No tiene electricidad: lleva rocas, cristales verdes y hojas en el lomo, enredaderas en las patas, y hojas y piedras "
              "que giran a su alrededor. Al morder y al saltar suelta rocas, hojas, cristales y llama verde.",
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


def con_colores(original):
    """El sonido.gd del original con _colores() agregado."""
    gd = open(os.path.join(original, "sonido.gd"), encoding="utf-8").read()
    if "_colores()" not in gd:
        assert "func _ready() -> void:\n" in gd and "\nfunc reproducir(" in gd
        gd = gd.replace("func _ready() -> void:\n", "func _ready() -> void:\n _colores()\n", 1)
        gd = gd.replace("\nfunc reproducir(", FUNC_COLORES.replace('"Obsidiana"', '"Amatista"') + "\nfunc reproducir(", 1)
    return gd


def sonido(original, el):
    gd = con_colores(original)
    assert gd.count(LUCES_ORIGINAL) == 1
    if el == "normal":
        gd = gd.replace(LUCES_ORIGINAL, " # la araña normal no brilla: sin luces en los ojos ni en el lomo\n", 1)
    else:
        ojos, lomo = LUCES[el]
        gd = gd.replace('Color("4bcfff") if punto=="Ojos" else Color("7dccff")',
                        'Color("%s") if punto=="Ojos" else Color("%s")' % (ojos, lomo), 1)
    return gd


def actualizar(texto, m):
    """Pone en el LEEME los avances por ciclo y las duraciones de la animación nueva."""
    cm = lambda k, e: ("%.2f" % (m[k][0] * m[k][1][e])).replace(".", ",")
    viejo = "Caminar 0,23   Correr 0,34   Acechar 0,13   Retroceder -0,19   Pasos laterales ±0,17"
    assert viejo in texto
    texto = texto.replace(viejo, "Caminar %s   Correr %s (dos zancadas)   Acechar %s   Retroceder %s   Pasos laterales ±%s" % (
        cm("Caminar", 2), cm("Correr", 2), cm("Acechar", 2), cm("Retroceder", 2), cm("Paso_D", 0)))
    lineas = texto.split("\n")
    for i, l in enumerate(lineas):
        p = l.split()
        if len(p) >= 4 and p[1] in m and p[3] == "s":
            lineas[i] = l.replace(p[2], "%.2f" % m[p[1]][0])
    return "\n".join(lineas)


def leeme(original, el):
    cfg = ae.ARANAS[el]
    texto = open(os.path.join(original, "LEEME.txt"), encoding="utf-8").read()
    resto = texto[texto.index("Descomprime el paquete"):]
    resto = resto[:resto.index("Lomo.mp4")].rstrip() + "\n"          # los videos vienen solo con la Voltiaraña
    resto = resto.replace("Voltiarana/project.godot", "%s/project.godot" % carpeta(el))
    resto = actualizar(resto, movimiento(original))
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
            "Es el mismo modelo de la Voltiaraña V2 (el mismo cuerpo y las mismas 25 acciones, con los mismos "
            "nombres), convertida en " + cfg["texto"] + ".\n\n" + MAGIA[el] + "\n\n"
            "La animación está rehecha con un esqueleto: los huesos de las patas tienen largo fijo y doblan en la rodilla y en el "
            "tobillo, el pie que pisa no resbala, las patas caminan en dos grupos y por turnos, el abdomen cuelga de la cintura y "
            "tiene peso, y el salto va por etapas (se agacha, despega de adelante hacia atrás, encoge las patas y cae). Al morir "
            "queda de espaldas con las patas encogidas. Los golpes caen en el mismo momento que en los sonidos.\n"
            "Los sonidos son los mismos 25 de la Voltiaraña." +
            ("" if el == "normal" else " Los colores de lo que brilla están pensados para verse igual en el visor "
             "(renderer Mobile) y en el juego (renderer Compatibility).") + "\n\n" + resto)


MARCAS = """
# Marcas del piso: corren al caminar para que se vea que avanza (las marchas son ciclos en el sitio). Metros por segundo.
const AVANCE = {%s}
var marcas := Node3D.new()

func _marcas():
 var mat := StandardMaterial3D.new()
 mat.albedo_color = Color("324460")
 mat.roughness = 0.6
 for i in range(-14, 15):
  for cruz in 2:
   var raya := MeshInstance3D.new()
   var caja := BoxMesh.new()
   caja.size = Vector3(0.008, 0.002, 8.4) if cruz == 0 else Vector3(8.4, 0.002, 0.008)
   caja.material = mat
   raya.mesh = caja
   raya.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
   raya.position = Vector3(i * 0.3, -0.006, 0) if cruz == 0 else Vector3(0, -0.006, i * 0.3)
   marcas.add_child(raya)
 add_child(marcas)

func _process(delta):
 var v: Vector2 = AVANCE.get(acciones[actual], Vector2.ZERO) * anim.speed_scale
 marcas.position.x = wrapf(marcas.position.x - v.x * delta, -0.15, 0.15)
 marcas.position.z = wrapf(marcas.position.z - v.y * delta, -0.15, 0.15)
"""


def visor(gd, el, avance):
    """El visor del original con la cámara para el salto alto (y para lo que llevan en el lomo) y el piso que corre."""
    lejos = "1.6" if el == "normal" else "1.9"
    for viejo, nuevo in (("var distancia := 1.44", "var distancia := " + lejos), (" distancia = 1.44", " distancia = " + lejos),
                         ("distancia = 1.85", "distancia = 2.45"),
                         ("0.4 if actual==17 else 0.25", "0.5 if actual==17 else %s" % ("0.28" if el == "normal" else "0.38")),
                         ("\n anim = $Voltiarana.animador\n", "\n _marcas()\n anim = $Voltiarana.animador\n"),
                         ("\nvar actual := 0\n", MARCAS % ", ".join('"%s": Vector2(%.3f, %.3f)' % (k, v[0], v[2]) for k, v in avance.items())
                          + "\nvar actual := 0\n")):
        assert gd.count(viejo) == 1, viejo
        gd = gd.replace(viejo, nuevo)
    return gd


_MOV = {}


def movimiento(original):
    """{acción: (duración, avance en m/s)} de la animación nueva."""
    if original not in _MOV:
        g, datos = dl.cargar(os.path.join(original, "Voltiarana.glb"))
        med = Medidas(g, datos)
        _MOV[original] = {k: (v[0], mv.actuar(med, k).avance if v[1] else None) for k, v in mv.ACCIONES.items()}
    return _MOV[original]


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
    shutil.copy(os.path.join(original, "Visor.tscn"), os.path.join(dest, "Visor.tscn"))
    gd = open(os.path.join(original, "visor.gd"), encoding="utf-8").read()
    avance = {k: a for k, (_, a) in movimiento(original).items() if a is not None and abs(a).max() > 0}
    open(os.path.join(dest, "visor.gd"), "w", encoding="utf-8").write(visor(gd, el, avance))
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
