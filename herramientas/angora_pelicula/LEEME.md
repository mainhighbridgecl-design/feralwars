# Filmar al Angora dentro del juego

Usa el director del Maine Coon (`../maine_coon_pelicula/peli.gd`) y su montaje. Leer primero el `LEEME.md` de esa carpeta.

- `escenas.py` escribe los guiones en `/tmp/peli/e`: tres de presentación, nueve con las quince habilidades de cada clase, una pelea con la cámara del juego y trece de lo que siente, lo que hace solo y lo que lleva puesto.
- `monta.py habilidades salida.mp4 [crf]` y `monta.py vida salida.mp4 [crf]` unen los dos videos. `ROTULOS=1` solo dice qué va a escribir y cuándo.
- `lamina.py` arma las láminas con cuadros de lo filmado.
- Los gestos que son de una sola clase llevan su letra: `Pez_m` (Mago), `Halcon_a` (Arquero). Sin la letra no hacen nada y no avisan.
- Lo que no sale en la toma espera detrás de la cámara (`tras`): a un costado se colaba en el fondo.
- Un guion largo tarda media hora por proceso. `filma.sh` corta a los 3.600 segundos: si se corta, el .avi sirve igual hasta donde llegó, y `monta.py` acorta la escena.
