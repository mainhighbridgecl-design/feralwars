# Beagle (rastreador con un arma que cambia de forma), él y ella: cómo se hizo

El segundo perro hecho con el estilo de los gatos nuevos. Estado al 1-ene-2027: modelo, 82 animaciones, 15 habilidades, 93 sonidos entre los dos, retratos y colores para elegir. En `main` y prendido desde el 1-ene-2027. De Ninja y de Brujo sigue de vóxeles.

## Qué es

- Personaje jugable, sin adjetivo. Id `beagle` (modelos `perro_beagle` y `perro_beagle_hembra`). Porte: él 1,85 bloques y ella 1,75; el Labrador mide 2,0 y 1,9.
- Rober vio la lámina y dijo «Hazlo así» el 31-dic-2026: tal cual, sin cambios.
- La idea de los dos es esconderse a la vista de todos, y el emblema, una brújula con una huella por aguja. Él es un roble: capucha de hojas con dos ramas que dan bellotas encendidas, manto de hojas de otoño y un cuerno de caza cruzado en la espalda. Ella es un rosal: el sombrero es una rosa abierta con una veleta de sabueso, capa de pétalos y la estrella de los vientos en la espalda. Por la capa de los dos suben huellas que brillan.
- **El arma es una sola y se rearma:** dos cañones con boca de cuerno. Juntos, la escopeta; separados, las dos pistolas; uno detrás del otro, con la brújula de mira, el rifle.
- **Los ojos son los de los gatos** (la forma del Bobtail), color miel: 1,16 él y 1,23 ella.
- De beagle tiene los tres colores (fuego, manto oscuro y blanco), las orejas largas, el hocico cuadrado, los guantes blancos y la punta de la cola blanca. Lo blanco no se puede cambiar de color: es lo que lo hace beagle.
- Lo que hace si lo dejan solo: se rasca detrás de la oreja, se sacude, sigue un rastro y se estira; a él le rebota una galleta en la nariz, y a ella se le posa un pétalo.
- Sin equipo no lleva nada.

## Archivos (herramientas/)

| Archivo | Qué hace |
|---|---|
| `beagle_cuerpo.py`, `beagle_formas.py` | medidas, colores de cada parte del cuerpo, pelo; hojas de roble, rosas, bellotas y brújulas |
| `beagle_ropa.py` | la ropa de los dos y las tres formas del arma |
| `beagle_vivo.py`, `beagle_huesos.py` | ranuras y pesos firmes; lupa, veleta, y lo de la espalda que resbala para no tocar la cabeza |
| `beagle_clips.py`, `beagle_pelea.py`, `beagle_gestos.py` | los 82 movimientos; los que terminan en `_p` son con las dos pistolas |
| `beagle_disparos.py` | las piezas de las 15 habilidades y del ataque básico |
| `beagle_magia.py`, `beagle_tiros.py` | cómo se mueven esas piezas, escrito una sola vez |
| `beagle_a_godot.py` | pasa `beagle_tiros.py` a `tiros_beagle.gd` |
| `beagle_sonidos.py` | 93 sonidos (`bea_` él y los disparos, `beaa_` ella) y `SUENA` |
| `beagle_tonos.py`, `beagle_juego.py` | colores para elegir; modelo.glb, efectos.glb y datos.json |
| `beagle_pelicula/` | el bosque de otoño, escenas, música, montaje, láminas y retrato |

## Lo que costó

- **Un arma que cambia de forma.** Las tres van en el mismo modelo, en ranuras distintas (`arma`, `arma_pistolas`, `arma_rifle`), y se ve una. El rifle usa los movimientos de la escopeta; las pistolas tienen los suyos.
- **De qué cañón sale cada tiro.** En los tiros, `s._boca(i, t0, izq)` es la boca del cañón cuando salió el tiro `i`; en el juego se mira una sola vez, al salir, y por eso la ráfaga no se corre si él se mueve.
- **Gestos con las dos manos ocupadas.** Con una pistola en cada mano no se puede rascar: para los gestos de la lista `junta` el arma se ve como escopeta, y al terminar vuelve a la forma en que estaba.
- **El cuerno y la estrella** son enormes y le entraban en la cara al agacharse: bajan por la espalda según cuánto echa la cabeza para atrás, y el cuerno además gira en su correa.
- **Pesos robados.** Las hojas de la capa, las botas y la correa tomaban peso del hueso vecino y se estiraban en barras: `pesos_firmes` los ata a los suyos.
- **El sabueso de fuego parecía dragón** hasta que tuvo orejas de beagle, hocico cuadrado y la punta de la cola blanca.
- **Tres colores de pelo.** `beagle_tonos.clases` decide cada mechón entero por su color del medio: oscuro es manto, desteñido es blanco (no se toca) y el resto es fuego.

## En el juego

- `juego3d/habilidades/recetas_beagle_rastreador.gd` es lo que se escribe a mano (de dónde sale todo, las luces, el ataque básico) y `tiros_beagle.gd` es lo traducido. Cada uno tiene su `efectos.glb`: él en fuego y verde, ella en coral y turquesa.
- Las formas del arma se declaran en `PROPIO["perro_beagle"]["modos"]` de `personaje_vivo.gd`: qué clips trae cada una, cuáles de los de siempre hace distinto (`otras`) y en cuáles se junta (`junta`). Antes eso solo lo podía usar la otra clase de una raza (el Golden rastreador); ahora también la clase de siempre.
- `jugador3d.modo_arma`, `jugador_remoto` y `lanzador.gd` no cambiaron: el Beagle de vóxeles ya avisaba la forma del arma a los demás jugadores.
- `datos.json` trae `bocas`: `""` escopeta, `I` y `D` las pistolas, `rifle` y `mira` (de ahí sale el láser).
- En primera persona el arma sigue siendo la de vóxeles, como en las demás razas.
- Prueba: `pruebas/perro_beagle.tscn` y `perro_beagle_hembra.tscn`. `DISPAROS=/carpeta CUALES="jauria"` saca fotos.
