"""Carpetas listas para Godot (y su .zip) de los dragones hechos desde el Dragón del Trueno.

Cada carpeta lleva el .glb, Dragon.tscn, sonido.gd, los 40 sonidos del Trueno (audio/) y LEEME.txt. sonido.gd es el
del Trueno, con las rutas de la carpeta y con _colores(), que prende los colores por vértice de la armadura (sin eso
Godot la muestra blanca).

Uso: python3 herramientas/dragon_paquete.py <carpeta del Trueno original> <carpeta con los glb> <carpeta de salida>
     -> <salida>/Dragon_<Carpeta>_Completo.zip para cada dragón (Trueno, Luz, Fuego, Oscuridad, Hielo, Tierra)
"""
import os, shutil, sys, tempfile, zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dragon_elementos as de

FUNC_COLORES = '''
# El importador de Godot no usa los colores por vértice del material "Armadura" (sin esto el dragón sale blanco).
func _colores() -> void:
 for nodo in find_children("*", "MeshInstance3D", true, false):
  var malla := nodo as MeshInstance3D
  if malla == null or malla.mesh == null:
   continue
  for s in malla.mesh.get_surface_count():
   var mat := malla.mesh.surface_get_material(s) as StandardMaterial3D
   if mat != null and not mat.emission_enabled:
    mat.vertex_color_use_as_albedo = true
'''

ALIENTO_SUELO = ("El aliento sale en las mismas acciones que el rayo del Trueno: Aliento, Aliento_aereo y Descarga. En "
                 "tierra llega a 1,45 m de la boca, con el estallido y la onda en la punta. En Aliento_aereo (atacando "
                 "en vuelo) el aliento baja y PEGA EN EL SUELO a unos 1,6 m delante del dragón: el estallido sale del "
                 "suelo y la onda se abre acostada en el suelo. Eso es a la altura de vuelo de la animación (el cuerpo "
                 "sube unos 20 cm); si el juego sube más al dragón, el aliento queda en el aire.")

PAQUETES = {   # carpeta: (archivo glb, título, texto)
    "Trueno": ("Dragon_Trueno_Vivo.glb", "DRAGÓN DEL TRUENO (aliento mejorado)",
               "Es el Dragón del Trueno original (las mismas 79 piezas, las mismas 40 animaciones, los mismos colores) "
               "con el aliento mejorado: ahora es rayo puro. Tres rayos quebrados que se ramifican en horquillas y "
               "ramitas (el tronco blanco, las ramas celestes y las ramitas azules), arcos que saltan del chorro, "
               "chispas, y un estallido de rayos en la punta. Los aros de energía son los del original."),
    "Luz": ("Dragon_Luz_Vivo.glb", "DRAGÓN DE LUZ",
            "Es el mismo modelo del Dragón del Trueno (las mismas 79 piezas y las mismas 40 animaciones), convertido en "
            "dragón de luz: armadura blanca cálida y marfil con oro champaña, alas de luz, cuernos y garras de oro; todo "
            "lo que brillaba ahora es luz dorada y blanca; las descargas son hilos de luz y los rayos del pecho y la "
            "cola son destellos de cuatro puntas. Su aliento son rayos de luz: rayos rectos de oro que se abren desde "
            "la boca, un velo de luz dorada, destellos, halos de luz que viajan por el chorro y un estallido de sol."),
    "Fuego": ("Dragon_Fuego_Vivo.glb", "DRAGÓN DE FUEGO", None),
    "Oscuridad": ("Dragon_Oscuridad_Vivo.glb", "DRAGÓN DE OSCURIDAD", None),
    "Hielo": ("Dragon_Hielo_Vivo.glb", "DRAGÓN DE HIELO", None),
    "Tierra": ("Dragon_Tierra_Vivo.glb", "DRAGÓN DE TIERRA", None),
}


def _texto(carpeta):
    glb, titulo, texto = PAQUETES[carpeta]
    if texto is None:
        el = next(k for k, v in de.ELEMENTOS.items() if v["carpeta"] == carpeta)
        texto = ("Es el mismo modelo del Dragón del Trueno (las mismas 79 piezas y las mismas 40 animaciones), "
                 "convertido en " + de.ELEMENTOS[el]["texto"] + ".")
    return glb, titulo, texto


def armar(trueno, carpeta_glb, carpeta, salida):
    glb, titulo, texto = _texto(carpeta)
    leeme_trueno = open(os.path.join(trueno, "LEEME.txt"), encoding="utf-8").read()
    duraciones = leeme_trueno[leeme_trueno.index("Duración en segundos"):]
    tmp = tempfile.mkdtemp()
    dest = os.path.join(tmp, carpeta)
    os.makedirs(dest)
    shutil.copy(os.path.join(carpeta_glb, glb), os.path.join(dest, glb))
    shutil.copytree(os.path.join(trueno, "audio"), os.path.join(dest, "audio"))
    escena = open(os.path.join(trueno, "Dragon.tscn"), encoding="utf-8").read()
    escena = escena.replace("res://Trueno/Dragon_Trueno_Vivo.glb", "res://%s/%s" % (carpeta, glb))
    escena = escena.replace("res://Trueno/", "res://%s/" % carpeta)
    open(os.path.join(dest, "Dragon.tscn"), "w", encoding="utf-8").write(escena)
    gd = open(os.path.join(trueno, "sonido.gd"), encoding="utf-8").read().replace("res://Trueno/", "res://%s/" % carpeta)
    if "_colores()" not in gd:
        gd = gd.replace("func _ready() -> void:\n", "func _ready() -> void:\n _colores()\n", 1)
        gd = gd.replace("\nfunc reproducir(", FUNC_COLORES + "\nfunc reproducir(", 1)
    open(os.path.join(dest, "sonido.gd"), "w", encoding="utf-8").write(gd)
    leeme = (titulo + "  ·  GODOT 4\n\n" + texto + "\n\n" + ALIENTO_SUELO + "\n\n"
             "Copia la carpeta " + carpeta + " completa a la raíz de un proyecto de prueba y deja que Godot importe los "
             "archivos. Instancia res://" + carpeta + "/Dragon.tscn en una escena con cámara y luz. Arranca en Idle. "
             "Para probar otras acciones, usa el método reproducir del nodo Dragon, por ejemplo "
             "$Dragon.reproducir(\"Aliento_aereo\"). La escena añade las pistas de sonido al iniciar y activa los "
             "colores por vértice de la armadura (sin eso Godot la muestra blanca). El nodo Voz permite ajustar el "
             "volumen 3D.\n\nLos sonidos son los mismos 40 del Dragón del Trueno.\n\n" + duraciones)
    open(os.path.join(dest, "LEEME.txt"), "w", encoding="utf-8").write(leeme)
    os.makedirs(salida, exist_ok=True)
    ruta = os.path.join(salida, "Dragon_%s_Completo.zip" % carpeta)
    with zipfile.ZipFile(ruta, "w", zipfile.ZIP_DEFLATED) as z:
        for base, _, archivos in os.walk(dest):
            for a in sorted(archivos):
                completo = os.path.join(base, a)
                z.write(completo, os.path.relpath(completo, tmp))
    shutil.rmtree(tmp)
    return ruta


if __name__ == "__main__":
    trueno, carpeta_glb, salida = sys.argv[1], sys.argv[2], sys.argv[3]
    for c in (sys.argv[4:] or list(PAQUETES)):
        r = armar(trueno, carpeta_glb, c, salida)
        print("ok", r, os.path.getsize(r) // 1024, "KB")
