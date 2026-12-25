# Boceto del Maine Coon (24-dic-2026)

Una versión del gato jugable con el estilo del ratón ladrón: «corazón de león». Es solo un boceto: estatuas en pose, sin animaciones y sin nada puesto en el juego.

- `../maine_coon.py salida.glb --pose=heroe|quieto|rugido|tierno --luz=90`: el modelo ya en esa pose (15 segundos).
- `cerro.py salida.glb`: el escenario, un cerro del Bosque de los Bigotes con Miraluna y la luna llena.
- `tomas.py varias 840x840 plus L_ cara leon ...`: las fotos. `lamina.py`: arma el póster y la lámina. `finales.sh` hace todo.
- `mira.py`: tomas rápidas. `quien.py`: dice qué pieza se ve en un píxel.

Trabaja en `/tmp/mc` (con `M/` para los .glb) y usa Godot 4.7.2.

## Sin armadura

Las mismas tomas en el mismo cerro, con el modelo del juego (`maine_coon_vivo.py` y `maine_coon_pelaje.py`) en vez de las estatuas del boceto.

- `../maine_coon_estatua.py /tmp/gato.pkl /tmp/mcs frente=Orgullo:1.2:arma v0=Idle:1:arma v1=Idle:1:arma,zapatos ...`: congela un segundo de una animación, con la ropa que uno quiera y sin aligerar.
- `tomas_sin.py 840x840 plus S_ corona corazon ...`: las fotos. `lamina_sin.py salida.jpg`: arma la lámina.
