# Maine Coon, corazón de león

Guerrero de los gatos, con mandoble. Es el personaje con el que se empieza a jugar. Estado al 25-dic-2026: en `main` y **prendido**, con el sí de Rober. Su compañera: [maine-coon-hembra.md](maine-coon-hembra.md).

## Quién es

Le contaron que los Maine Coon vienen de los leones y se lo creyó. En público es un rey: pecho afuera, el mandoble al hombro y media sonrisa. Cuando cree que nadie lo mira es un gatito enorme que juega con un ovillo. Pelea como rey, camina como rey y posa después de ganar; se asusta como gato, y enseguida se acuerda de que es un rey.

Naranjo atigrado, gola crema, pinceles negros en las orejas, ojos amarillos, armadura azul con oro y mandoble celeste: lo mismo que tenía en vóxeles.

Lo que lleva y por qué está en [../diseno-y-boceto.md](../diseno-y-boceto.md); qué pieza trae cada cosa, en [../modelo-y-ropa.md](../modelo-y-ropa.md).

## Medidas

- 2,3 bloques con las orejas (`portes` 1,22 sobre 1,88). Los otros gatos de hoy miden de 1,7 a 1,8.
- 230 huesos en el juego, con las trenzas; 61 animaciones; 25 sonidos.
- De cerca, vestido, 35.200 triángulos. En el juego pesa 7,4 MB.

## Lo que fue pidiendo Rober, y cómo quedó

| Pidió | Se hizo | Commit |
|---|---|---|
| «Un boceto de cómo sería para ti el gato Maine Coon, el cual uno ocupa» | Póster y lámina con cuatro estatuas, sin tocar el juego | 725a277 |
| «Créalo con un modelo 3D in-game para ver cómo queda. Con su ataque y sus características de emociones» | Modelo por piezas, animaciones, juego, película | abbeb06, 07170fa, 3258e3e |
| «La espada como que atraviesa el cuerpo del personaje y cosas así» | `choques.py`, posturas nuevas, tabla de ajustes, capa rehecha | e6c5a4e, 39e1c93, a11f5ff, bdc3701 |
| «El diseño sin armadura» | Primer intento: corona de papel, taparrabo, pulsera, cinto de cordel | 60df2da |
| «La versión sin nada puesto, incluso sin la corona» | Solo cuerpo; cada objeto pasó a la ranura de su pieza | 137468d |
| Sacar el corazón de pelo del pecho: fue lo único que no le gustó | Pechera lisa de pelo largo | b672358 |
| Que sea el gato más grande de todos | Porte 1,22, y todo lo que depende del tamaño | 62524be, e3c8f17 |
| «Cambiar los colores de las rayas y del color del pelaje, quizás también el modelo de las rayas, los ojos» | Pantalla para personalizarlo: [../personalizar.md](../personalizar.md) | 463e50d7 |
| Guantes, calcetines y pecho, nariz, marcas, y melena suelta o con trenza, «pero no corta» | Cuatro rasgos más y la peluquería, pagando oro | dce56025, e4634c9c |

Lo que se aprende de esa lista:

- Las dos veces que pidió sacar algo fue por cosas que se habían **agregado** sin que las pidiera. Ante la duda, menos.
- Quiere el estilo, el cariño y la personalidad del ratón ladrón en todos los personajes. Eso no se recorta al simplificar.
- Corrige mirando: mandarle la foto o el video corto del cambio apenas esté.

## Decisiones que conviene no deshacer

- El cuerpo es más chico que la armadura en todas partes.
- La hoja va acostada encima de la hombrera derecha, que por eso es la simple: una cresta y remaches. La del león es la izquierda.
- `Guardia` lleva la espada inclinada hacia afuera, para no taparle la cara.
- La cola corre hacia atrás y a un lado, para no taparle la espalda ni la capa.
- La capa muestra una luna grande con la pata de león: es lo que el jugador mira todo el rato.
- Las medidas, el daño y los tiempos de sus habilidades son los del juego de antes.

## Archivos

En `herramientas/`: `maine_coon.py` (boceto, paleta, piezas), `maine_coon_vivo.py`, `_pelaje`, `_huesos`, `_clips`, `_pelea`, `_gestos`, `_despeja` (+ `.json`), `_juego`, `_efectos`, `_sonidos`, `_retrato`, `_estatua`, y las carpetas `maine_coon_boceto/` y `maine_coon_pelicula/`. `maine_coon_hecho_en_casa.py` es lo que pidió sacar, sin uso, por si algo vuelve como ítem. `maine_coon_premium.py` es de la versión de vóxeles.

En el juego: `juego3d/jugador/personaje_vivo.gd` y `estela_arma.gd`, `juego3d/habilidades/recetas_leon.gd`, los materiales `personaje`, `llamas_vivas`, `espiritu`, `filo_de_luz` y `cupula`, `arte3d/vivos/gato_maine_coon/`, `juego/audio/efectos/mc_*.ogg` y `pruebas/maine_coon.gd`.

## Falta

- Probarlo en un celular y con el servidor de verdad: en las notas no consta que se haya hecho.
