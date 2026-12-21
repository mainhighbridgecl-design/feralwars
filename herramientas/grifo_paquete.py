"""Proyectos de Godot listos (y sus .zip) de los grifos de elemento, iguales al del Grifo eléctrico V2.

Cada carpeta lleva lo mismo que el original: project.godot, Visor.tscn y visor.gd (el visor con el menú de
acciones), Actor.tscn (el grifo con su sonido), sonido.gd (con _colores(), que prende los colores por vértice del
cuerpo: algunas versiones de Godot los muestran blancos), el .glb, los 40 sonidos (audio/) y LEEME.txt.

Uso: python3 herramientas/grifo_paquete.py <carpeta Grifo original> <carpeta con los glb> <carpeta de salida> [elementos]
"""
import os, shutil, sys, tempfile, zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import grifo_elementos as ge

FUNC_COLORES = '''
# Prende los colores por vértice del cuerpo (material "Obsidiana"): algunas versiones de Godot lo muestran blanco.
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

ATAQUES = {   # cómo se ve cada ataque de magia en cada grifo
    "normal": ("ráfagas de viento", "remolinos de viento que bajan del cielo", "una bola de viento con plumas",
               "plumas de verdad", "una barrera de viento con plumas", "un aro de polvo",
               "una nube de polvo con piedras"),
    "luz": ("rayos de luz", "pilares de luz que caen del cielo", "un sol pequeño con un halo",
            "plumas de oro con una estela de luz", "halos de oro y un domo de luz", "un aro de luz",
            "un pilar de luz con rayos y destellos"),
    "fuego": ("chorros de fuego", "columnas de fuego que caen del cielo", "una bola de fuego",
              "plumas encendidas con una estela de llamas", "aros de fuego", "un aro de fuego",
              "una explosión de llamas y brasas"),
    "oscuridad": ("chorros de llama morada", "columnas de llama morada que caen del cielo", "una bola de llama morada",
                  "plumas negras con una estela morada", "aros de llama morada", "un aro de llama morada",
                  "una explosión de llamas moradas"),
    "hielo": ("aliento helado con copos de nieve", "columnas de nieve que caen del cielo", "una bola de nieve",
              "plumas blancas con una estela de copos", "un domo helado con copos de nieve", "un aro de escarcha",
              "un estallido de nieve"),
    "tierra": ("chorros de llama verde con piedras", "columnas de llama verde que caen del cielo",
               "una roca envuelta en llama verde", "plumas verdes con una estela de llamas", "aros de llama verde",
               "un aro de llama verde", "una explosión de llamas verdes"),
}


def armar(original, carpeta_glb, el, salida):
    cfg = ge.GRIFOS[el]
    carpeta = "Grifo_" + el.capitalize()
    glb = "Grifo_%s_Animado.glb" % el.capitalize()
    tmp = tempfile.mkdtemp()
    dest = os.path.join(tmp, carpeta)
    os.makedirs(dest)
    shutil.copy(os.path.join(carpeta_glb, glb), os.path.join(dest, glb))
    shutil.copytree(os.path.join(original, "audio"), os.path.join(dest, "audio"))
    for f in ("Visor.tscn", "visor.gd"):
        shutil.copy(os.path.join(original, f), os.path.join(dest, f))
    proyecto = open(os.path.join(original, "project.godot"), encoding="utf-8").read()
    proyecto = proyecto.replace('config/name="Grifo eléctrico"', 'config/name="%s"' % cfg["nombre"])
    open(os.path.join(dest, "project.godot"), "w", encoding="utf-8").write(proyecto)
    actor = open(os.path.join(original, "Actor.tscn"), encoding="utf-8").read().replace("res://Grifo_Animado.glb",
                                                                                       "res://" + glb)
    open(os.path.join(dest, "Actor.tscn"), "w", encoding="utf-8").write(actor)
    gd = open(os.path.join(original, "sonido.gd"), encoding="utf-8").read()
    if "_colores()" not in gd:
        gd = gd.replace("func _ready() -> void:\n", "func _ready() -> void:\n _colores()\n", 1)
        gd = gd.replace("\nfunc reproducir(", FUNC_COLORES + "\nfunc reproducir(", 1)
    open(os.path.join(dest, "sonido.gd"), "w", encoding="utf-8").write(gd)
    leeme = open(os.path.join(original, "LEEME.txt"), encoding="utf-8").read()
    acciones = leeme[leeme.index("Acciones"):]
    mirada, tempestad, orbe, plumas, barrera, onda, impacto = ATAQUES[el]
    texto = (cfg["nombre"].upper() + " V2   /   Feral Wars\n\n"
             "Es el mismo modelo del Grifo eléctrico V2 (las mismas 91 piezas y las mismas 40 animaciones, con los "
             "mismos nombres para que el juego los use igual), convertido en " + cfg["texto"] + ".\n\n"
             "Ataques de magia: Mirada_del_trueno lanza " + mirada + " por los ojos; Tempestad, " + tempestad + "; "
             "Orbe y Triple_descarga, " + orbe + "; Pluma_fulgurante y Abanico disparan " + plumas + "; Barrera "
             "levanta " + barrera + "; Pulso, Sobrecarga, Aletazo y Barrido abren " + onda + " en el suelo; y donde "
             "pegan queda " + impacto + ".\n\n"
             "Descomprime la carpeta, importa project.godot en Godot 4.8 y pulsa F5.\n"
             "Elige una animación en el menú. Arrastra con el botón izquierdo para girar, usa la rueda para acercarte "
             "y pulsa Espacio para repetir desde el mismo ángulo.\n"
             "Despegue pasa a Vuelo, Reposar a Dormir y Muerte a Derrotado. Para volver al suelo elige Aterrizaje. "
             "Para levantar al grifo elige Revivir.\n\n"
             "Actor.tscn incluye el modelo articulado y audio espacial. sonido.gd enlaza cada animación a su WAV al "
             "cargar la escena y prende los colores por vértice del cuerpo. Los sonidos son los mismos 40 del grifo "
             "eléctrico.\n"
             "Los colores de lo que brilla están pensados para verse igual en el visor (renderer Mobile) y en el juego "
             "(renderer Compatibility).\n\n" + acciones)
    open(os.path.join(dest, "LEEME.txt"), "w", encoding="utf-8").write(texto)
    os.makedirs(salida, exist_ok=True)
    ruta = os.path.join(salida, "%s_Completo.zip" % carpeta)
    with zipfile.ZipFile(ruta, "w", zipfile.ZIP_DEFLATED) as z:
        for base, _, archivos in os.walk(dest):
            for a in sorted(archivos):
                completo = os.path.join(base, a)
                z.write(completo, os.path.relpath(completo, tmp))
    shutil.rmtree(tmp)
    return ruta


if __name__ == "__main__":
    original, carpeta_glb, salida = sys.argv[1], sys.argv[2], sys.argv[3]
    for el in (sys.argv[4:] or list(ge.GRIFOS)):
        r = armar(original, carpeta_glb, el, salida)
        print("ok", r, os.path.getsize(r) // 1024, "KB")
