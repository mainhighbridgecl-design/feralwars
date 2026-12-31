# Labrador (brujo con báculo), él y ella: cómo se hizo

El primer perro hecho con el estilo de los gatos nuevos. Estado al 31-dic-2026: modelo, 61 animaciones, 15 habilidades, 106 sonidos entre los dos, retratos y colores para elegir. En `main` y prendido desde el 31-dic-2026, con el sí de Rober. De Chamán y de Rastreador sigue de vóxeles.

## Qué es

- Personaje jugable, sin adjetivo. Id `labrador` (modelos `perro_labrador` y `perro_labrador_hembra`). Porte: él 2,0 bloques y ella 1,9; el Golden mide 2,1.
- Rober vio la lámina y dijo «Hazlo así» el 31-dic-2026: tal cual, sin cambios.
- La idea de los dos es la luna atrapada en huesos. Él: túnica morada y negra, capucha con calavera de lobo y cuernos en medialuna, costillas en el pecho, y en la espalda una capa rota con una luna enjaulada. Ella: magenta y verde menta, medialuna con antenas, falda de pétalos y alas de polilla luna. El báculo de él lleva una calavera de perro; el de ella, una medialuna con una calaverita que gira.
- **Los ojos son los de los gatos** (la forma del Bobtail), verdes y con brillo: 1,14 él y 1,21 ella. Rober lo eligió para él; el Golden y el Mastín llevan los de botón que eligió wAr.
- De perro tiene el hocico cuadrado con bigotes, las orejas caídas, la cola gruesa de nutria y la nariz oscura con cualquier pelaje.
- Lo que hace si lo dejan solo: se rasca una pulga, se sacude, se estira; él desentierra un hueso y lo guarda en la capa, ella juega con una polilla.
- Sin equipo no lleva nada.

## Archivos (herramientas/)

| Archivo | Qué hace |
|---|---|
| `labrador_cuerpo.py` | medidas, pelo, cara de perro, orejas y cola |
| `labrador_ropa.py` | la ropa de los dos, las capas, los báculos y las telas que se doblan |
| `labrador_vivo.py`, `labrador_huesos.py` | ranuras y rarezas; el movimiento propio: orejas, cola, falda que se apoya en el suelo, alas, sartas y luna que giran |
| `labrador_clips.py`, `labrador_pelea.py`, `labrador_gestos.py` | los 61 movimientos |
| `labrador_maleficios.py` | las piezas de las 15 habilidades y del golpe |
| `labrador_magia.py`, `labrador_conjuros.py` | cómo se mueven esas piezas, escrito una sola vez |
| `labrador_a_godot.py` | pasa `labrador_conjuros.py` a `conjuros_labrador.gd` |
| `labrador_sonidos.py` | 106 sonidos (`lab_` él y maleficios, `laba_` ella) y `SUENA` |
| `labrador_choques.py` | busca báculo, luna, manos y alas metidos en el cuerpo, y lo que se hunde en el suelo |
| `labrador_tonos.py`, `labrador_juego.py` | colores para elegir; modelo.glb, efectos.glb y datos.json |
| `labrador_pelicula/` | el claro de las piedras paradas, escenas, música, montaje, láminas y retrato |

## Lo que costó

- **Los maleficios se escriben una vez.** `labrador_conjuros.py` usa un Python corto que la película ejecuta tal cual y `labrador_a_godot.py` traduce al juego. Así la película y el juego nunca se separan. Si se toca un maleficio, se corre el traductor de nuevo.
- **La estola y los pétalos se hundían en el suelo** hasta 17 cm al agacharse. `Falda.escribe` mide los puntos de abajo de cada nudo y los apoya: la tela se dobla y se abre hacia afuera. Medir solo el nudo no basta, porque al inclinarse gira y la punta baja más.
- **Las orejas caídas y la capucha:** las orejas salen por aberturas de la capucha y la tela las esquiva; si no, desaparecían.
- **La cabeza del báculo** es grande (calavera con cuernos): `Cuerpo.empuje` la aparta entera de la cara.
- **Las alas de ella** tapaban la cara al agacharse: las de arriba acompañan a la cabeza y al caer se van hacia atrás.
- **Piedra que no parezca hielo:** gris oscuro, sin brillo y con la cáscara despareja; el rival queda gris y quieto lo que dura el estado.
- **Lo que mira a la cámara** (el ojo, los sellos en el aire, las calaveras) usa `s._cam(p)`.
- **La nariz rosada** en otros pelajes parecía de gato: va siempre oscura, y rosada solo si se elige.

## En el juego

- `juego3d/habilidades/recetas_labrador_brujo.gd` es lo que se escribe a mano (de dónde sale todo, las luces, el tiro y la manada) y `conjuros_labrador.gd` es lo traducido. Cada uno tiene su `efectos.glb`: él en morados y verdes, ella en rosados y verdes.
- `ataque_basico.gd` pide el tiro (`tiro`), `lanzador.gd` la carga (`cargar`) y `recetas.gd` las 15 habilidades. Todos preguntan `es_el`: solo de Brujo y con esqueleto.
- Su golpe básico es un orbe de sombra y, después de un maleficio de piedra (elemento naturaleza), una piedra que gira: el elemento que ya usaba el juego se sigue viendo.
- La manada la mueve `lanzador.gd`, que decide a quién muerde; la receta solo la dibuja corriendo hasta ahí.
- Prueba: `pruebas/perro_labrador.tscn` y `perro_labrador_hembra.tscn`. `DISPAROS=/carpeta CUALES="eclipse"` saca fotos.
