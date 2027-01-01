# Filmar al Labrador dentro del juego

Usa el director del Maine Coon (`../maine_coon_pelicula/peli.gd`), su montaje, y las ayudas de cámara del Golden macho (`../golden_retriever_pelicula/escenas.py`). Leer primero los `LEEME.md` de esas carpetas.

- `escenas.py` escribe los guiones en `/tmp/peli/e` (todos empiezan con `lb_`). La cámara se cuenta desde hacia dónde mira él: menos de 0 es el lado del báculo.
- De Brujo se filma recién caída la noche (`HORA_B`): su luna y sus sombras se ven más que a pleno sol. El Chamán y el Rastreador, de día.
- `monta.py brujo|chaman|rastreador|vida salida.mp4` une cada video.
- `lamina.py brujo|chaman|rastreador|gestos salida.jpg tira.jpg` arma las láminas con cuadros de lo filmado.
- `filma.sh` necesita la ruta completa del guion: con una relativa filma una escena vacía y no avisa.
