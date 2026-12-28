# Diseño y boceto

Archivos: `herramientas/maine_coon.py` (el boceto) y `herramientas/maine_coon_boceto/` (escenario, fotos, póster y lámina; tiene su `LEEME.md`).

## Antes de modelar

1. **Leer sus habilidades** en `juego/datos/habilidades.json`. El campo «efecto» describe cada una y suele traer la mejor imagen del personaje. En el Maine Coon fue «melena en llamas naranjas, hojas verdes girando alrededor y el arma con borde de fuego»: se dibujó tal cual en el boceto.
2. **Mirar el modelo de hoy** (`arte3d/personajes/<raza>/` más `arte3d/caras/<raza>/`): colores, arma, emblema de la ropa, forma de la cabeza. Eso se conserva.
3. **Quién es, en una línea**, con una cara pública y un secreto. El secreto es lo que da ternura.
4. **De dónde sale cada cosa que lleva.** Si no se puede decir por qué la lleva, sobra.

Así quedó en el Maine Coon:

| Lo que lleva | Qué cuenta | Con qué pieza aparece |
|---|---|---|
| Mantita anudada de capa, con una luna bordada y un parche | Es la de cuando era gatito: antes lo tapaba entero | armadura |
| Cara de león de oro en el hombro izquierdo | Se cree descendiente de leones. Cobra vida cuando ruge | armadura |
| Vendas de cuero y pulsera de lana roja en el brazo derecho | El rojo es el mismo de su ovillo | armadura |
| Cascabel colgado del mandoble | El de su primer collar | arma |
| Ovillo y una sardina en el cinto | Juega con él cuando cree que nadie lo ve; la sardina es para el camino | pantalones |
| Dos argollas en la oreja izquierda, cuentas en la trenza | Se peina y se arregla para parecer león | casco |
| Mordisco en la oreja derecha, tajo en el párpado derecho, tres garras viejas en el costado | Ha peleado de verdad | siempre: es cuerpo |

## Proporciones

Medidas en bloques, sin contar el porte (ver «Tamaño» en [al-juego.md](al-juego.md)). El modelo se dibuja más grande y se achica al escribirlo: `ESCALA = .78`.

- Parado mide 1,88 con las orejas y 1,70 hasta la coronilla. La cabeza mide 0,55 de alto y 0,57 de ancho: **un tercio del cuerpo**. Es lo que deja leer la cara desde la cámara del juego.
- Hombro a 1,04; codo 0,85; muñeca 0,65; cadera 0,61; rodilla 0,37; tobillo 0,13. Piernas cortas, manos y patas grandes.
- El cuerpo de este estilo es más angosto que el de vóxeles: con la misma altura se ve más chico. Comparar parados en fila, con la cámara del juego, no por el número.
- Miran hacia +Z. **`D` es SU izquierda (+X) e `I` su derecha (−X).** El mandoble va en la mano `I`. Confundirlos es el error más fácil de cometer.

## Color

- Cada material tiene una escala de tonos con nombre: pelaje `O0`…`O6` (de miel a tizón), crema `C0`…`C3`, acero `A0`…`A4`, oro `G0`…`G3`, hoja, cuero, tela y un rojo que se usa poquísimo (cinta y lana). Están al comienzo de `maine_coon.py`.
- **La luz se pinta en el color.** Cada cara elige entre dos tonos vecinos según hacia dónde mira: las de arriba, claras; las de abajo, oscuras. Además `jit` le da a cada una una variación de 3 a 5 %, y `hornear_luz` oscurece los rincones. Así el volumen se lee sin depender de las sombras del juego.
- El acero se lee por el **canto claro** (`A0` en el borde) y el oro del ribete, no por el brillo. Brillo (espec) entre 0,05 y 0,15: con más, las placas salen con cuadrados blancos.
- Negro nunca puro: `#120c0d`. En el contorno del ojo y los pinceles de las orejas.

## La cara

- **Ojo:** casquetes sobre una esfera de radio 0,152 (medidas del modelo). Borde oscuro, iris de tres tonos con forma de almendra (la punta de afuera más alta), pupila de raya, un brillo grande y uno chico del lado contrario. El iris brilla con luz propia.
- **Ojos de botón,** los preferidos para los perros: negros, redondos, con brillos y sin iris. Cómo se hacen y con qué se expresan, en [razas/mastin-tibetano.md](razas/mastin-tibetano.md).
- **Párpado de arriba:** una visera maciza que gira. Con el párpado en 0,30, el ceño decide todo: 17 es enojo y −17 es tristeza. En reposo van casi abiertos y con el ceño apenas suelto (−7 y −3, distinto en cada ojo).
- **Cejas** de mechones, una con un corte por la cicatriz.
- **Media sonrisa:** una raya que sube más de un lado, y de ese lado el colmillo más largo. Un tubo debajo del labio no se ve.
- **Boca que ruge:** subir el paladar del cráneo, pintar de granate lo que mira hacia abajo, un embudo entre los labios y la quijada (`fauces()`), adelgazar el cuello y sacar los mechones que tapan el mentón.
- **Cicatriz:** una sola raya en diagonal que sigue en la mejilla. Con una rayita cruzada parecía una curita.
- **Bigotes** largos, que caen por su peso, y dos pelos sobre cada ceja.
- La nariz, el surco hasta la boca y las orejas rosadas por dentro son lo que evita que parezca un muñeco de plástico.

## El boceto en una mañana: estatuas

No hace falta animar para mostrar. `python3 herramientas/maine_coon.py salida.glb --pose=heroe|quieto|rugido|tierno` arma una estatua en 15 segundos, con 100 mil triángulos.

- Las piezas rígidas se ponen en su lugar con `bipedo.Bipedo` (clase `Pose`: `mundo(pieza, punto)` y `giro(pieza, dirección)`). Lo blando (melena, cola, capa, cinta) se construye ahí mismo, con la pose ya puesta.
- `GESTO` dice la boca y los ojos de cada pose: sonrisa, abierta o feliz.
- Cuatro poses alcanzan: la heroica para el póster, parado como en el juego para compararlo con el de hoy, la de su definitiva y la del secreto.
- Fuego en el filo: tres capas (naranja, amarilla, blanca) con largo, ángulo y espacio al azar. Parejas parecían un peine.
- Pomo de la espada: una bola con aro. Un rombo con gema roja parecía la cabeza de un pollito.

## Escenario, póster y lámina

- Una sola cámara y un solo decorado (`cerro.py`). Para mostrar la espalda se gira al personaje, no la cámara. La luna llena detrás de la cabeza hace de aureola.
- La luz principal ilumina todo; las de relleno, solo al personaje (`solo=2, capa=2`), o dejan rayas blancas en las hojas.
- El fondo, más oscuro y más apagado que él.
- En cada cuadro dejar libre el 25 % de abajo: ahí va el texto. La sonrisa y los pies quedaban tapados.
- Poner al lado el modelo de hoy: `quieto`, `vestida_ojos_0` y `vestida_boca_0`, con el color al 74 %; si no, se quema.
- La lámina termina con «Su secreto»: el gato sentado en el pasto jugando con el ovillo. Es la foto que cuenta quién es.
- `quien.py` tira un rayo por un píxel de la foto y dice qué pieza se ve ahí: ahorra adivinar qué está tapando.
- Con Forward+ por procesador (sin tarjeta de video), la foto de 840x840 tarda 25 segundos y la de 1600x2240, 90.

## Cuando Rober responde

- Si aprueba, seguir con [modelo-y-ropa.md](modelo-y-ropa.md). El boceto queda guardado: las medidas, la paleta y las piezas se reutilizan (`maine_coon_vivo.py` importa `maine_coon.py`).
- Si algo no le gusta, rehacer también la lámina donde se veía. Al sacar el corazón del pecho hubo que rehacer la foto y el texto de la lámina.
- Lo que pide sacar se guarda en un archivo aparte, sin uso, por si vuelve como ítem (`maine_coon_hecho_en_casa.py`).
