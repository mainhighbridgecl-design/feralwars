# Filmar al Golden Retriever dentro del juego

Usa el director del Maine Coon (`../maine_coon_pelicula/peli.gd`) y su montaje (`../maine_coon_pelicula/monta.py`). Leer primero el `LEEME.md` de esa carpeta.

- `escenas.py` escribe los guiones en `/tmp/peli/e`. `sesion()` pone una habilidad detrás de otra y `escena()` hace lo mismo con lo que siente. La cámara se cuenta desde hacia dónde mira él: más de 0 es su izquierda, menos de 0 el lado del bastón.
- `"clase": "guardian"` o `"rastreador"` en un guion lo pone de esa clase: `hab` busca ahí sus habilidades.
- `carga` muestra la carga de una habilidad con casteo antes de soltarla (Toque sanador, Tiro a la cabeza).
- `monta.py ataques salida.mp4` y `monta.py vida salida.mp4` unen los dos videos.
