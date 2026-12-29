# Filmar a la Golden Retriever hembra dentro del juego

Usa el director del Maine Coon (`../maine_coon_pelicula/peli.gd`), su montaje, y las ayudas de cámara del Golden macho (`../golden_retriever_pelicula/escenas.py`). Leer primero los `LEEME.md` de esas carpetas.

- `escenas.py` escribe los guiones en `/tmp/peli/e` (todos empiezan con `gh_`). La cámara se cuenta desde hacia dónde mira ella: menos de 0 es el lado del bastón.
- `monta.py ataques salida.mp4` y `monta.py vida salida.mp4` unen los dos videos.
- `lamina.py chaman|guardiana|rastreadora|gestos salida.jpg tira.jpg` arma las láminas con cuadros de lo filmado.
