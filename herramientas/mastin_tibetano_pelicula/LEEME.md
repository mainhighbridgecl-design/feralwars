# Filmar al Mastín tibetano dentro del juego

Usa el director del Maine Coon (`../maine_coon_pelicula/peli.gd`) y su montaje (`../maine_coon_pelicula/monta.py`). Leer primero el `LEEME.md` de esa carpeta: ahí está cómo se graba, el reloj de la película y qué hace perder tiempo.

- `escenas.py` escribe los guiones en `/tmp/peli/e`. `sesion()` pone una habilidad detrás de otra: cuánto dura, desde dónde se mira, qué bichos y a qué distancia, cuántos segundos no atacan y cuántos no se mueven. `escena()` hace lo mismo con lo que siente. La cámara se cuenta desde hacia dónde mira él: más de 0 es el lado de la puerta, menos de 0 el de la maza.
- `monta.py ataques salida.mp4` y `monta.py vida salida.mp4` unen los dos videos. Los nombres y las ramas de las habilidades salen de `juego/datos/habilidades.json`.
- Un guion con `"raza"` filma a cualquiera de los que tienen esqueleto, aunque en el juego esté apagado.

Órdenes que se sumaron a `peli.gd` para él: `paz` (segundos sin que ataque ningún bicho), `clavados` (segundos sin que se muevan) y `limpia` (se acaba lo que siga dando vueltas alrededor de él). Para el Paladín: `amigo_pon` (un amigo alrededor de él, contando desde hacia dónde mira), `amigo_vida` (qué tan herido está), y `bloquea`, `devuelve` y `tiron`, que muestran lo que pasa cuando un golpe choca con la tranca, con la aldaba o con la cuerda, sin esperar a que toque.

En `sesion()` cada habilidad puede llevar además lo que pasa mientras y los amigos que la rodean. `limpia` también corta la Cordada, que dura diez segundos y si no sigue en la toma siguiente.

Dos lugares: `PRADO` para las habilidades (la nieve blanca no se ve sobre suelo nevado) y `NIEVE` para lo demás.

## El Berserker y el Chamán

`escenas_clases.py` escribe sus guiones (`c_*.json`), `monta.py clases salida.mp4` los une y `lamina.py salida.jpg --clase=berserker` (o `chaman`) hace la lámina de cada uno.

- La clase va en el guion, `"clase": "chaman"`: el director la prende solo para la película.
- Órdenes nuevas de `peli.gd`: `carga` (la habilidad que se junta antes de salir, y cuántos segundos) y `amigo_ko` (un amigo en el suelo, o de vuelta en pie).
- `TR`, en `monta.py`, dice qué tramos de cada escena se usan. Los primeros 0,27 s de una `sesion()` muestran la cámara del juego antes de saltar a la suya: se cortan siempre. Lo quieto del final de una habilidad se corta justo antes del cambio de cámara, y no se nota.
- Solo ratones: el erizo se hace bola y arruina la toma. Los bichos y los amigos que no actúan van a 16 pasos y detrás de la cámara (`LEJOS`, `SOLO`).
- Al Chamán se lo filma por su izquierda: por la derecha, el tótem le tapa la cara.
