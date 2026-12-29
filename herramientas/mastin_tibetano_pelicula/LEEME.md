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

## Mostrar una mecánica que todavía no existe

Rober no entendía por escrito cómo se jugaría el Chamán nuevo («muéstrame en un video cómo sería esta mecánica porque así no la logro entender»). Se filma de mentira, dentro del juego y con el personaje de verdad, sin tocar las habilidades:

- `previa_chaman.gd` tiene los efectos y lo que les pasa a los bichos; `peli.gd` lo llama con la orden `previa`. No está enganchado a nada del juego.
- `../chaman_animales.py` hace los animales de luz: `arte3d/vivos/espiritus/{zorro,yak,ballena,aguila}.glb`.
- `escenas_previa.py` escribe los guiones (`p_*.json`), una idea por escena y siempre desde el mismo lado: él a la izquierda, los bichos a la derecha y pasto libre abajo para los botones. `"botones"` dice en qué segundo toca cuál.
- `iconos_previa.py` dibuja los botones y el tótem que se enciende. `monta_previa.py salida.mp4` une todo: el botón con la mano que lo toca, la suma (agua + rayo = Corriente), el contador de mezclas y una última pantalla con las seis. Con `--foto=p_uno:1.2,p_dos:4 salida.jpg` muestra cuadros sueltos con los textos, antes de unir.
- Un cartel a la vez: el título se va cuando aparece la suma, y el nombre del botón va arriba, que la mano viene de abajo.

**La segunda parte** («sí, muéstramelas todas», 28-dic-2026): las siete habilidades que faltaban y las tres pasivas.

- `../chaman_maldiciones.py` hace el cuervo, la lechuza, el ratoncito, el clavo y la sombra, en `arte3d/vivos/espiritus/`.
- `previa_chaman_b.gd` tiene sus efectos; `previa_chaman.gd` le pasa las órdenes que no conoce. `escenas_previa_b.py` escribe los guiones (`q_*.json`) y `monta_previa_b.py salida.mp4` los une, con el montaje de `monta_previa.py`. `iconos_previa.py` dibuja los botones de los dos videos.
- El Oso forzudo se asusta y suelta su montaña en el primer segundo y medio: cortarlo. Para que no ataque solo hay que pedírselo en cada cuadro (`espera`); para que pegue cuando toca, `ataca`.
- Un bicho que corre de mentira: moverlo, ponerle `_kit._v` y `_kit._antes`, y mirar hacia donde va después de que él se mueva.
- Las letras que saltan en el juego (`letrero()`) necesitan el grosor con `name_to_tag("wght")`; con la palabra sola, Montserrat sale finísima y se ve solo el borde.
