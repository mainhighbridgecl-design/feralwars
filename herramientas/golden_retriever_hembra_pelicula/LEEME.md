# Filmar a la Golden Retriever hembra dentro del juego

Usa el director del Maine Coon (`../maine_coon_pelicula/peli.gd`), su montaje, y las ayudas de cámara del Golden macho (`../golden_retriever_pelicula/escenas.py`). Leer primero los `LEEME.md` de esas carpetas.

- `escenas.py` escribe los guiones en `/tmp/peli/e` (todos empiezan con `gh_`). La cámara se cuenta desde hacia dónde mira ella: menos de 0 es el lado del bastón.
- `monta.py ataques salida.mp4` y `monta.py vida salida.mp4` unen los dos videos.
- `lamina.py chaman|guardiana|rastreadora|gestos salida.jpg tira.jpg` arma las láminas con cuadros de lo filmado.
- **La estación del año sale de la hora de verdad** (cada 4,7 horas cambia): en otoño e invierno el cielo del prado queda gris y todo se ve apagado. `DESFASE=24000` corre esa hora, en segundos, para quien filma con `reloj.so`: elegir el que caiga en primavera (`floor((ahora + DESFASE)/16800) % 4 == 0`).
- Lo que dura (la bandera, el fortín) va al final de su escena o en una aparte: si no, tapa todo lo que viene después.
- `filma.sh` y `muestra.sh` traen fija la carpeta del juego en su `cd`: cambiarla. Para filmar o probar desde una copia (`git worktree`), copiarle también los `.import` y la carpeta `.godot`, y poner un `.gdignore` vacío en `arte3d/pruebas`: si no, Godot vuelve a importar todo y tarda una hora.
