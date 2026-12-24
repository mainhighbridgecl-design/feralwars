# Boceto del Maine Coon (24-dic-2026)

Una versión del gato jugable con el estilo del ratón ladrón: «corazón de león». Es solo un boceto: estatuas en pose, sin animaciones y sin nada puesto en el juego.

- `../maine_coon.py salida.glb --pose=heroe|quieto|rugido|tierno --luz=90`: el modelo ya en esa pose (15 segundos).
- `cerro.py salida.glb`: el escenario, un cerro del Bosque de los Bigotes con Miraluna y la luna llena.
- `tomas.py varias 840x840 plus L_ cara leon ...`: las fotos. `lamina.py`: arma el póster y la lámina. `finales.sh` hace todo.
- `mira.py`: tomas rápidas. `quien.py`: dice qué pieza se ve en un píxel.

Trabaja en `/tmp/mc` (con `M/` para los .glb) y usa Godot 4.7.2.
