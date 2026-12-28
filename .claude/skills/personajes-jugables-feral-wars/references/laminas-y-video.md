# Láminas y video

Rober decide mirando. Todo lo que se hace termina en algo que se pueda ver en el teléfono.

| Para mostrar | Con qué | Cuánto tarda |
|---|---|---|
| Una idea o un cambio de forma o color, rápido | `vista_rapida.py` (sin Godot) | medio minuto |
| Un boceto: póster y lámina | `maine_coon_boceto/finales.sh` | la foto grande, minuto y medio |
| El modelo final en pose, con todo su detalle | `maine_coon_estatua.py` + `maine_coon_boceto/tomas_sin.py` y `lamina_sin.py` | 20 s el modelo, más las fotos |
| Cómo se ve jugando | `maine_coon_pelicula/`: el juego de verdad, filmado | de 2 a 4 minutos por escena |
| Un arreglo | antes y ahora, lado a lado: `compara.py`, `ab.py`, `monta_ab.py` | 13 minutos por versión |

Cada carpeta tiene su `LEEME.md` con los comandos exactos: `herramientas/maine_coon_boceto/LEEME.md` y `herramientas/maine_coon_pelicula/LEEME.md`. Aquí va lo que conviene saber antes.

## Qué convence

- **Antes y ahora corriendo y pegando juntos en el mismo plano.** Es lo que más se entiende.
- Una escena con la cámara y los botones del juego: así lo va a ver el jugador.
- Lo primero que aparece, que sea lo que pidió. Lo demás después.
- Para un arreglo: a la mitad de la velocidad, con una pausa y un círculo en el momento justo, rojo donde se atravesaba y verde donde quedó. Sin las luces de la habilidad, que tapan lo que se quiere mostrar.
- Para un cambio de tamaño: la fila con los demás y la cámara del juego partida en dos.
- Rótulos cortos, y que no tapen la cara ni los pies.

## Filmar dentro del juego

- `peli.gd` maneja el juego entero, sin servidor, con un guion por escena en JSON: corre, pega, lanza habilidades, trae monstruos y amigos, mueve la cámara. `--write-movie` graba también el sonido.
- `reloj.c` cambia el reloj de la máquina por el de la película. Filmando a dos cuadros por segundo, sin eso un aturdimiento de un segundo dura dos cuadros.
- Un cuadro magenta marca dónde empieza cada escena, para cortarla justo.
- Fotos sueltas antes de filmar (`muestra.sh`): si algo tapa la cara, se ve ahí y no después de media hora.
- Al rival que tiene que aguantar, subirle `vida` y `vida_max`: con una sola, el marco dice 219 de 190.
- Lugares que sirven (x, z): 218, 531 la plaza, a la hora 0,15; 543, 275 el prado, a la hora 0,33; 2146, 156 el pasto de los perros al pie de los Picos del Aullido, a la hora 0,33 con la cámara a 112°; 1250, -616 la meseta nevada del Espinazo del Titán, a la hora 0,17 con la cámara a 268° (al otro lado solo se ven los cerros). En el Pantano Pulga la bruma verde tapa al jugador.
- Para mostrar una habilidad: `paz` (nadie ataca), `clavados` (los bichos no se mueven de donde los puso `trae`) y `limpia` (se acaba lo que quedaba dando vueltas de la anterior). Y la cámara corrida hacia el blanco, no centrada en él. El Oso forzudo y la Cabra montañista tiran cosas aunque haya paz: lejos.
- El clima cambia cada cuatro minutos y quemaba las tomas: `peli.gd` lo deja fijo.
- De espaldas y al sol: que corra hacia donde caen las sombras. A contraluz los colores del pelo se apagan.
- Rasgos y peluquería: `escenas_rasgos.py`, `monta_rasgos.py` y `lamina_rasgos.py`. `dedo.gd` muestra el dedo que toca los botones de verdad.
- En una lámina, encuadrar lo que cambia: las almohadillas se ven sentado y de frente; los tajos del costado, estirándose.
- La malla de lejos aparece un instante si la cámara salta: empezar la escena con la cámara ya puesta.

## La máquina

- Dos Godot a la vez, cada uno con su `XDG_DATA_HOME`, o se arruina el caché de sombreadores. Con dos carpetas `casa_*` alcanza (`CASA=0` y `CASA=1`); una por escena llenó el disco.
- `--write-movie` no hace caso de `--resolution`: el tamaño va en un `override.cfg` en la raíz del proyecto. Borrarlo al terminar.
- Las escenas más largas primero.

## Entregar

- Película del Maine Coon: 14 escenas, 112 segundos a 1280x720, crf 26, 34 MB. El antes y ahora: 40 segundos, 21 MB.
- Sonido a −14 LUFS, con la música que se agacha cuando suena algo.
- Mirar un cuadro de cada escena a tamaño completo antes de mandar.
- Si cambia el diseño, rehacer también la lámina donde se veía lo viejo.
