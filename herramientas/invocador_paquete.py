"""Proyectos de Godot listos (y sus .zip) de los invocadores de elemento, iguales al del Invocador del Trueno.

Cada carpeta lleva lo mismo que el original: project.godot, Visor.tscn y visor.gd (el visor con el menú de acciones,
Pausa y la prueba de la celebración), Actor.tscn (el invocador con su voz y «You fool!»), sonido.gd (con _colores(),
que prende los colores por vértice del cuerpo: algunas versiones de Godot los muestran blancos), el .glb, los 42 sonidos
(audio/) y LEEME.txt.

Uso: python3 herramientas/invocador_paquete.py <carpeta Invocador original> <carpeta con los glb> <carpeta de salida>
     [elementos]
"""
import os, shutil, sys, tempfile, zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import invocador_elementos as ie
from grifo_paquete import FUNC_COLORES

ATAQUES = {   # cómo se ve la magia de cada invocador
    "fuego": {"baston": "un sol de fuego", "nube": "una nube de humo con brasas que deja caer un chorro de fuego",
              "piedras": "hilos de fuego", "rayo": "un chorro de fuego", "tempestad": "columnas de fuego",
              "orbe": "bolas de fuego", "agujas": "agujas encendidas con una estela de llamas",
              "barrera": "aros de fuego", "onda": "un aro de fuego", "impacto": "una explosión de llamas y brasas"},
    "luz": {"baston": "un sol blanco con rayos de oro", "nube": "una nube blanca que deja caer un rayo de luz",
            "piedras": "hilos de luz dorada", "rayo": "rayos de luz", "tempestad": "pilares de luz",
            "orbe": "soles pequeños con un halo", "agujas": "agujas de oro con una estela de luz",
            "barrera": "halos de oro y un domo de luz", "onda": "un aro de luz",
            "impacto": "un pilar de luz con rayos y destellos"},
    "oscuridad": {"baston": "una bola de llama morada", "nube": "una nube negra que deja caer un chorro de llama morada",
                  "piedras": "hilos rojos", "rayo": "un chorro de llama morada", "tempestad": "columnas de llama morada",
                  "orbe": "bolas de llama morada", "agujas": "agujas negras con una estela morada",
                  "barrera": "aros de llama morada", "onda": "un aro de llama morada",
                  "impacto": "una explosión de llamas moradas"},
    "hielo": {"baston": "una bola de nieve con copos", "nube": "una nube de nieve que deja caer aliento helado",
              "piedras": "hilos de escarcha", "rayo": "aliento helado con copos de nieve",
              "tempestad": "columnas de nieve", "orbe": "bolas de nieve", "agujas": "agujas de hielo con una estela de copos",
              "barrera": "un domo helado con copos de nieve", "onda": "un aro de escarcha", "impacto": "un estallido de nieve"},
    "tierra": {"baston": "una bola de llama verde", "nube": "una nube de polvo que deja caer un chorro de llama verde",
               "piedras": "hilos de jade", "rayo": "un chorro de llama verde con piedras",
               "tempestad": "columnas de llama verde", "orbe": "rocas envueltas en llama verde",
               "agujas": "agujas verdes con una estela de llamas", "barrera": "aros de llama verde",
               "onda": "un aro de llama verde", "impacto": "una explosión de llamas verdes con piedras"},
}


def leeme(original, el):
    cfg = ie.INVOCADORES[el]
    a = ATAQUES[el]
    texto = open(os.path.join(original, "LEEME.txt"), encoding="utf-8").read()
    acciones = texto[texto.index("Acciones"):]
    corte = acciones.find("El video Invocador_41.mp4")       # ese video viene solo con el del trueno
    if corte >= 0:
        acciones = acciones[:corte].rstrip() + "\n"
    return (cfg["nombre"].upper() + "   /   Feral Wars\n\n"
            "Es el mismo modelo del Invocador del Trueno (las mismas 90 piezas y las mismas 41 animaciones, con los "
            "mismos nombres para que el juego los use igual), convertido en " + cfg["texto"] + ".\n\n"
            "Magia: la punta del bastón lleva " + a["baston"] + "; a su lado flota " + a["nube"] + "; las siete "
            "piedras de runas están unidas por " + a["piedras"] + ". Rayo_del_cetro lanza " + a["rayo"] + "; "
            "Tempestad hace caer " + a["tempestad"] + " del cielo; Orbe y Triple_descarga lanzan " + a["orbe"] + "; "
            "Lanza_de_luz y Abanico disparan " + a["agujas"] + "; Barrera levanta " + a["barrera"] + "; Remolino, "
            "Sobrecarga, Pulso y el baile abren " + a["onda"] + " en el suelo; y donde pega queda " + a["impacto"] + ".\n"
            "La acción 41 conserva su nombre, Baile_del_trueno, para que el mismo código sirva para todos los "
            "invocadores.\n\n"
            "Descomprime la carpeta, importa project.godot en Godot 4.8 y pulsa F5.\n"
            "Elige una animación. Gira con el ratón o arrastrando. Acerca la cámara con la rueda. Usa Espacio para "
            "repetir sin perder el encuadre. Pulsa Pausa para examinar una pose.\n"
            "Ascender pasa a Levitar, Reposar a Meditar y Muerte a Derrotado. Para volver al suelo selecciona "
            "Descender. Para recuperar al invocador selecciona Revivir.\n\n"
            "Actor.tscn incluye el modelo articulado y audio espacial. sonido.gd enlaza los WAV al cargar la escena y "
            "prende los colores por vértice del cuerpo. Los sonidos son los mismos 42 del Invocador del Trueno "
            "(con la música del baile y «You fool!»).\n"
            "Los colores de lo que brilla están pensados para verse igual en el visor (renderer Mobile) y en el juego "
            "(renderer Compatibility).\n\n" + acciones)


def armar(original, carpeta_glb, el, salida):
    cfg = ie.INVOCADORES[el]
    carpeta = "Invocador_" + el.capitalize()
    glb = "Invocador_%s_Animado.glb" % el.capitalize()
    tmp = tempfile.mkdtemp()
    dest = os.path.join(tmp, carpeta)
    os.makedirs(dest)
    shutil.copy(os.path.join(carpeta_glb, glb), os.path.join(dest, glb))
    shutil.copytree(os.path.join(original, "audio"), os.path.join(dest, "audio"))
    for f in ("Visor.tscn", "visor.gd"):
        shutil.copy(os.path.join(original, f), os.path.join(dest, f))
    proyecto = open(os.path.join(original, "project.godot"), encoding="utf-8").read()
    assert 'config/name="Invocador del Trueno"' in proyecto
    proyecto = proyecto.replace('config/name="Invocador del Trueno"', 'config/name="%s"' % cfg["nombre"])
    open(os.path.join(dest, "project.godot"), "w", encoding="utf-8").write(proyecto)
    actor = open(os.path.join(original, "Actor.tscn"), encoding="utf-8").read()
    assert "res://Invocador_Animado.glb" in actor
    open(os.path.join(dest, "Actor.tscn"), "w", encoding="utf-8").write(actor.replace("res://Invocador_Animado.glb",
                                                                                      "res://" + glb))
    gd = open(os.path.join(original, "sonido.gd"), encoding="utf-8").read()
    if "_colores()" not in gd:
        assert "func _ready() -> void:\n" in gd and "\nfunc reproducir(" in gd
        gd = gd.replace("func _ready() -> void:\n", "func _ready() -> void:\n _colores()\n", 1)
        gd = gd.replace("\nfunc reproducir(", FUNC_COLORES + "\nfunc reproducir(", 1)
    open(os.path.join(dest, "sonido.gd"), "w", encoding="utf-8").write(gd)
    open(os.path.join(dest, "LEEME.txt"), "w", encoding="utf-8").write(leeme(original, el))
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
    for el in (sys.argv[4:] or list(ie.INVOCADORES)):
        r = armar(original, carpeta_glb, el, salida)
        print("ok", r, os.path.getsize(r) // 1024, "KB")
