# Mastín tibetano, corazón de montaña

El primer perro de este estilo, y la segunda raza que pasa por todo el camino. Estado al 28-dic-2026: **diseño aprobado** («Apruebo este diseño, pero cambia la cola…»), modelo, 60 animaciones, 15 habilidades, sonidos y retrato terminados y **puestos en el juego, apagados**. Falta el sí para prenderlo. Es el macho, con su clase de siempre (Tanque).

**Para prenderlo:** sacar `"perro_mastin_tibetano"` de `static var apagadas` en `juego3d/jugador/personaje_vivo.gd`.

## Quién es

Se cree una montaña, y las montañas no se mueven. Una avalancha se llevó el refugio que cuidaba y solo quedó en pie la puerta: desde entonces es su escudo, y donde la planta, hay casa. En público tiene cara de piedra y la cola lo delata; de noche duerme abrazado al farol de su casa.

| Ranura | Qué lleva |
|---|---|
| Casco | La cumbre nevada. Los cachorros lo escalaban para jugar, y el primero que llegó arriba le clavó una banderita |
| Armadura | Peto con la pata y una montaña de almohadilla; una cordillera nevada en el hombro izquierdo y una copa lisa en el derecho; collar de lana roja; la frazada del refugio de capa, con la montaña, el sol y la casita bordados |
| Pantalones | Faldones hechos con tejas del techo cosidas con lana, la llave de la casa y una bolsa con un hueso |
| Zapatos | Grebas forradas en lana cruda. Los dedos quedan afuera |
| Arma | La puerta: por delante acero, mirilla y una aldaba con su cara; por detrás, las tablas, las marcas de cuánto crecían los cachorros y el farol colgado. La maza era el mazo de la campana |

Mide 2,30 bloques hasta el pelo (con casco, más), igual que el Maine Coon y bastante más ancho. La maza va en su derecha y la puerta en su izquierda.

## Lo que pidió el usuario, con sus palabras

- **28-dic, 01:13:** «Tienes que hacerlo con el mismo nivel de detalle que tiene el Maine Coon… y también hacerlo sin armadura para afinar mejor los diseños». Tenía razón: vestido se disimulaba. **Desnudo primero, y siempre al lado del Maine Coon del juego a la misma escala.**
- **28-dic, 02:17:** «cambia la cola, que sea más similar a la cola real de un mastín tibetano porque pareciera la cola de un gato… la cola atraviesa la capa».
- **28-dic, 04:16:** «Para el mastín tibetano ocupa los ojos de botón», los mismos que se están haciendo para el Golden Retriever. De esos dijo: «son los ojos más bonitos que hay». Trae los cinco, para elegir al personalizar, y nace con los grandes.

## La cola y la capa

- La de la raza nace alta, da **una sola vuelta floja** sobre el lomo y cae hacia un lado, con un penacho larguísimo: oscuro por fuera y dorado por dentro. Un tubo peludo que ondula se lee como cola de gato.
- La capa lleva un **tajo** por donde sale la cola, y debajo un botón que la sujeta. Así no se cruzan nunca, y de paso se ve el dibujo a los dos lados.
- Corriendo, la capa se levanta con la cola: por eso el tajo parte arriba, a la altura de la cadera.

## Los ojos de botón

`mastin_tibetano_ojos.py`. Una cúpula negra con canto, un brillo grande, dos chicos y un reflejo café abajo. Son los cinco del Golden, en `BOTON`, y el jugador elige (cómo se arma eso, en [personalizar](../personalizar.md)). `ESTILO`, en `mastin_tibetano.py`, dice cuál lleva el boceto; con `'miel'` vuelven los del primero.

- **Sobre un pelaje oscuro, el negro se pierde.** Se despega con un borde canela en el párpado y una bolsita color fuego por debajo. De lejos lleva un aro canela alrededor.
- **Sin pupila, hablan otras cosas:** el párpado corta derecho y se inclina con el ceño, el brillo grande se agranda cuando se enternece y se achica a un puntito del susto (sigue siendo la pieza `PupilaG`: el juego no se enteró del cambio), y el botón crece un poco cuando abre mucho los ojos.
- **El párpado tiene que ser redondo hasta los 67°** desde su borde. Si se angosta antes, al cerrarse lo negro asoma por arriba.
- **Cerrados** hay dos piezas aparte, `Feliz` (^ ^) y `Sueno` (u u), con la línea bien gorda: es lo único que queda del ojo. Van en `.002` de tamaño y alguien tiene que mostrarlas: durante todo el primer horneado `feliz` cerraba los párpados pero nadie prendía la pieza, y se reía sin ojos.
- Mirarlos siempre con siete caras: tranquilo, risa, enojo, susto, pena, cariño y dormido.

## Un arma grande: la puerta

- **Quieto la deja plantada** a su izquierda y apoya el brazo encima. En la mano lo tapaba entero. Lo mismo la maza: la cabeza en el suelo y la mano en el mango.
- Los gestos en que la puerta está plantada y no en la mano van en `clavado` (en `PROPIO`, `personaje_vivo.gd`), y `apoya` (en `datos.json`) dice cuánto descansa cada mano. **Sin arma, esas manos quedarían en el aire:** `_soltar_brazos()` cuelga el brazo.
- **Al pasar de quieto a pelea la maza cruzaba el pecho** (14 centésimas de bloque). Ahora da la vuelta por afuera: `rodea` en `PROPIO` y `_por_afuera()`. Cualquier arma que cambie de lado entre dos posturas necesita lo mismo.
- `mastin_tibetano_despeja.py` saca la maza y la puerta de adentro del cuerpo cuadro por cuadro. La puerta gira sobre su correa, además de moverse. Entero demora 10 minutos; `Clip,Clip` corre solo esos.
- **En las fotos, la puerta lo tapa.** Las habilidades de las ramas Maza y Montaña se filman desde el lado de la maza; las de Escudo, desde el de la puerta.

## Sus habilidades

`juego3d/habilidades/recetas_montana.gd`. Mismas medidas y tiempos que las de vóxeles; las piezas las hace `mastin_tibetano_efectos.py`.

| Escudo | Maza | Montaña |
|---|---|---|
| **Golpe de escudo:** la puerta hecha luz, un paso más adelante | **Mazazo:** cuñas de roca nevada | **Pelaje de nieve:** se le junta nieve en todo lo que mira para arriba (`nevado` en `personaje.gdshader`). Esa nieve *es* el escudo: cada golpe le bota un poco y al gastarse se le cae toda |
| **Provocar:** tres portazos y una flecha roja sobre cada enemigo | **Temblor:** tres vueltas de cuñas, como una piedra en el agua | **Aullido helado:** aros de frío y copos |
| **Empujón:** barre una ola de nieve, como una pala | **Golpe sísmico:** la grieta corre y las rocas salen detrás | **Bola de nieve:** la batea con la maza |
| **Coraza de montaña:** cinco lajas le dan vueltas | **Terremoto:** pisotón, pisotón y maza | **Alud:** la sombra primero, y después cae todo |
| **Bastión:** una cordillera a la altura del pecho, con las banderas de los cachorros de punta a punta | **Avalancha:** corre detrás de la puerta empujando la ola | **Guardián del Himalaya:** la montaña que se cree, con su misma cara, aúlla con él y se le mete adentro |

- **Lo que un jugador tiene que leer se mira desde atrás de él,** que es donde está la cámara. La flecha acostada, desde ahí, era un punto rojo: va inclinada 53° hacia abajo.
- **Nieve blanca sobre suelo nevado no se ve.** Probar los efectos sobre pasto.
- Lo que queda delante varios segundos (la cordillera) no pasa del pecho y se pone transparente al segundo.
- La burbuja de los escudos (`Estados.escudo`) se apaga con el color en alfa 0, para el que ya dibuja la suya.

## Lo que siente y lo que hace solo

Los gestos están en `mastin_tibetano_gestos.py`. **Se asusta** y trata de esconderse detrás de la puerta; **se enoja** a mazazos y ladra; **se ríe** como trueno; **triste**, le nieva solo a él; **baila** y se le olvida que es una montaña; **abraza** al amigo.
**Si nadie lo apura:** se sacude, roe un hueso y si lo miran silba, espía por la mirilla convencido de que no se le ve nada, se rasca, bosteza, se sienta, y se duerme abrazado al farol.

## En el juego

- 244 huesos, 60 animaciones, 25,4 MB. Triángulos vestido 36.300 / 14.800 / 5.000; sin nada 35.600 / 14.700 / 4.200 (los ojos, 1.700 y 760: solo se dibuja el par que lleva). Armarlo demora unos 3 ms y cada cuadro, entre 55 y 70 µs.
- `portes` 1,313 (modelado mide 1,75). Todo lo suyo va en `PROPIO` de `personaje_vivo.gd`: con eso se puede sumar otra raza sin tocar al Maine Coon.
- **De lejos los brazos, las botas y la maza se deshacían.** `bulto()` los envuelve en una sola forma de veinte caras. Sirve para cualquier pieza hecha de cien mechones o placas.
- El café del pelaje se veía morado con la luz del juego. `color_final` lo entibia apenas; con más, salía naranjo.
- Solo está hecha su clase de tanque. Berserker y Chamán no tienen gestos todavía. Al personalizarlo se eligen los ojos; el color del pelo, no.

## El pelo, sin nada puesto

Mismo oficio que [el pelaje del Maine Coon](../pelaje.md), con el dibujo de los mastines negro y fuego (`mastin_tibetano_pelaje.py`):

- **Lomo, brazos y muslos:** vueltas trabadas, una clara (chocolate con punta canela) y una oscura (chocolate amargo).
- **Pechera dorada** de la garganta a la panza, que se va oscureciendo hacia abajo. Sin ese degradado parecía una barba.
- **Guantes y calcetines de fuego** y «pantalones» largos y dorados por atrás. Entre el chocolate y el fuego va una vuelta de paso.
- **Melena partida al medio,** con un remolino que nunca se deja peinar, y sigue por la espalda como un manto.

Lo que lo hace él: mechón blanco sobre la oreja izquierda (le quedó de la noche de la avalancha), una muesca en la oreja derecha (dice que fue un oso; se la apretó con su propia puerta), barbita, un lunar con dos pelos en cada mejilla y una raya negra en cada dedo. Las manchas de fuego de la frente son las cejas.

## Lo que costó

- **Bigotes largos lo volvían león.** Un perro los lleva cortos y negros: cuatro por lado, de 0,10 a 0,13.
- **El casco tapaba las cejas.** El borde de adelante sube en arco para que se vean las manchas.
- **La hombrera se perdía bajo la melena.** Sobre la cordillera el pelo va más corto y peinado hacia atrás. Cualquier adorno de hombro en una raza con melena necesita lo mismo.
- **La mirada decide si es tierno o firme.** Párpado en .16 y ceño en 0, tranquilo; .32 y 9, guardián. Las comisuras caídas ya le ponen la pena.
- **Mechones en la cara, frente a la cámara, parecen tablitas pegadas.** Entre los ojos, el hocico y la oreja va la piel limpia; los mechones empiezan a 66°, detrás del ojo, cortos y pegados.
- **La oreja con flecos se perdía en la melena.** Triángulo liso y oscuro, canto claro, y el pelo largo solo en la punta.
- **Un mechón con la raíz a la vista se ve cortado con tijera.** Para esos, el perfil `RAIZ`, que nace angosto.
- **Al doblar la rodilla y el codo se abría un hueco negro.** Una vuelta de pelo que nace antes de la articulación (t = -.10) y otra que cierra el hueso de arriba (t = .99). En la muñeca, una vuelta en la mano.
- **La capa con viento de costado se enrolla como bufanda.** Para que se abra, el viento tiene que venir también de adelante.

## Archivos y comandos

En `herramientas/`: `mastin_tibetano.py` (el boceto), `_pelaje`, `_ojos`, `_vivo` (por piezas y ranuras), `_adornos` (épico y legendario), `_huesos`, `_clips`, `_pelea`, `_gestos`, `_despeja`, `_copias` (copias privadas de lo que comparte con el Maine Coon), `_efectos`, `_sonidos`, `_juego` y `_retrato`.

```bash
python3 herramientas/al_juego.py hornear mastin_tibetano_vivo /tmp/mastin.pkl          # las 60 animaciones; en dos procesos, 3 minutos
python3 herramientas/mastin_tibetano_juego.py --horno=/tmp/mastin.pkl                  # modelo.glb y datos.json
python3 herramientas/mastin_tibetano_efectos.py && python3 herramientas/mastin_tibetano_sonidos.py
```

- **Prueba:** `pruebas/mastin_tibetano.tscn` con `PRUEBA=1`; con `PANTALLA=/foto.png` saca la de personalizar. Es la del Maine Coon con otros datos: `pruebas/maine_coon.gd` recibe raza, habilidades y bando.
- **Láminas:** `mastin_tibetano_boceto/` (`arma.py`, `poster.py`, `tomas.py`, `lamina.py`). `vivo.py horno.pkl 1` saca fotos del modelo de verdad en la misma cornisa, con el par de ojos que se le pida (`ojos=`); `cumbre.py` es la cornisa y sirve para otros.
- **Película:** `mastin_tibetano_pelicula/` (ver su `LEEME.md`).
