# Mastín tibetano, corazón de montaña

El primer perro de este estilo. Estado al 28-dic-2026: **segundo boceto (paso 1), esperando el sí**. No hay modelo por piezas, animaciones ni nada en el juego; sigue de vóxeles.

Del primer boceto pidieron: «Tienes que hacerlo con el mismo nivel de detalle que tiene el Maine Coon… y también hacerlo sin armadura para afinar mejor los diseños». Tenían razón: vestido se disimulaba, y al ponerlo sin nada al lado del Maine Coon se veía el pelo chico, revuelto y de un solo café. **Desnudo primero, y siempre al lado del Maine Coon del juego a la misma escala** (`arma.py 90 gato_solo`).

## Quién es

Se cree una montaña, y las montañas no se mueven. Una avalancha se llevó el refugio que cuidaba y solo quedó en pie la puerta: desde entonces es su escudo, y donde la planta, hay casa. Esa noche la pasó a oscuras bajo la nieve. En público no le teme a nada; de noche duerme con el farol prendido.

Es el de hoy: pelaje chocolate con marcas color fuego, melena enorme, ojos miel, cola enroscada, armadura gris con oro, capa roja, maza de cabeza cuadrada y escudo grande. Lo nuevo sale todo del refugio:

| Ranura | Qué lleva |
|---|---|
| Casco | La cumbre nevada. Los cachorros lo escalaban para jugar, y el primero que llegó arriba le clavó una banderita |
| Armadura | Peto con la pata y una montaña de almohadilla; una cordillera nevada en el hombro izquierdo y una copa lisa en el derecho; collar de lana roja; la frazada del refugio de capa, con la montaña, el sol y la casita bordados |
| Pantalones | Faldones hechos con tejas del techo cosidas con lana, la llave de la casa y una bolsa con un hueso |
| Zapatos | Grebas forradas en lana cruda. Los dedos quedan afuera |
| Arma | La puerta: por delante acero, mirilla y una aldaba con su cara; por detrás, las tablas, las marcas de cuánto crecían los cachorros y el farol colgado. La maza era el mazo de la campana |

Las manchas de fuego de la frente son las cejas (`CejaD`, `CejaI`): suben, bajan y se fruncen.

## El pelo, sin nada puesto

Mismo oficio que [el pelaje del Maine Coon](../pelaje.md), con el dibujo de los mastines negro y fuego (`mastin_tibetano_pelaje.py`):

- **Lomo, brazos y muslos:** vueltas trabadas, una clara (chocolate con punta canela) y una oscura (chocolate amargo).
- **Pechera dorada** de la garganta a la panza, que se va oscureciendo hacia abajo. Sin ese degradado parecía una barba.
- **Guantes y calcetines de fuego** y «pantalones» largos y dorados por atrás. Entre el chocolate y el fuego va una vuelta de paso.
- **Melena partida al medio,** con un remolino que nunca se deja peinar, y sigue por la espalda como un manto.
- **Cola** oscura por fuera y dorada por dentro.

Lo que lo hace él: mechón blanco sobre la oreja izquierda (le quedó de la noche de la avalancha), una muesca en la oreja derecha (dice que fue un oso; se la apretó con su propia puerta), barbita, un lunar con dos pelos en cada mejilla, una raya negra en cada dedo y el espolón por dentro de la pata, que estos perros tienen de verdad.

## Medidas

En el boceto mide 2,2 de alto hasta la punta del pelo, sin contar casco ni banderita. Propuesto, por confirmar: 2,3 bloques, igual que el Maine Coon, y bastante más ancho. La maza va en su derecha y la puerta en su izquierda, como el arma del Maine Coon; en los vóxeles está al revés.

## Ideas para cuando se anime (sin probar)

- **Provocar:** golpea su propia aldaba, toc toc.
- **Golpe de escudo:** un portazo.
- **Bastión:** planta la puerta y espía por la mirilla.
- **Pelaje de nieve:** la melena se le pone blanca de escarcha.
- **De noche** descuelga el farol y lo lleva en la mano; al dormir lo abraza.

## Lo que costó

- **Bigotes largos lo volvían león.** Un perro los lleva cortos y negros: cuatro por lado, de 0,10 a 0,13.
- **El casco tapaba las cejas.** El borde de adelante sube en arco para que se vean las manchas.
- **La hombrera se perdía bajo la melena.** Sobre la cordillera el pelo va más corto y peinado hacia atrás. Cualquier adorno de hombro en una raza con melena necesita lo mismo.
- **La mirada decide si es tierno o firme.** Párpado en .16 y ceño en 0, tranquilo; .32 y 9, guardián. Las comisuras caídas ya le ponen la pena: con `labio` en .22 se le va, y en .42 queda orgulloso.
- **El ojo lleva blanco,** a diferencia del gato: el iris se mueve junto con la pupila (`mirada`), y por eso mira de reojo.
- **Mechones en la cara, frente a la cámara, parecen tablitas pegadas.** Entre los ojos, el hocico y la oreja va la piel limpia; los mechones empiezan a 66°, detrás del ojo, cortos y pegados. Se probaron cuatro maneras de llenar la mejilla y todas ensuciaban: la expresión se lee mejor sin nada.
- **La oreja con flecos se perdía en la melena.** Triángulo liso y oscuro, canto claro, y el pelo largo solo en la punta.
- **Un mechón con la raíz a la vista se ve cortado con tijera.** Para esos, el perfil `RAIZ`, que nace angosto.
- **Al doblar la rodilla y el codo se abría un hueco negro.** Una vuelta de pelo que nace antes de la articulación (t = -.10) y otra que cierra el hueso de arriba (t = .99). En la muñeca, una vuelta en la mano.
- **La cola enroscada entera se apretaba al centro.** Se corta al 85 % de la rosca, y hacia adentro ningún mechón es más largo que lo que cabe.
- **El brillo del ojo asoma por delante del párpado cerrado.** Al cerrar hay que apagarlo (en el modelo por piezas, achicar el brillo con el párpado).
- **La capa con viento de costado se enrolla como bufanda.** Para que se abra, el viento tiene que venir también de adelante.

## Archivos

En `herramientas/`: `mastin_tibetano.py` (modelo y posturas; vestido: `quieto`, `heroe`, `portazo`, `noche`, `mirilla` y las cuatro caras; sin nada: `solo`, `firme`, `sentado`, `ladrido`), `mastin_tibetano_pelaje.py` (el pelo) y `mastin_tibetano_boceto/`: `arma.py` arma las posturas, `cumbre.py` es la cornisa nevada, de día y de noche con aurora (sirve para otros personajes), `tomas.py` saca las fotos, `poster.py` y `lamina.py` las láminas. `vuelta.py` hace el video: sin esqueleto todavía, pero respira, mira, pestañea, mueve la cola, saluda y ladra moviendo los puntos del modelo quieto; sirve para mostrar con vida cualquier boceto. No usa Godot.

```bash
cd herramientas/mastin_tibetano_boceto
python3 arma.py 90 quieto heroe portazo noche mirilla solo firme sentado ladrido contento gruñe ladra asustado dentro gato gato_solo hoy
python3 poster.py && python3 tomas.py 1 && python3 lamina.py /tmp
python3 arma.py 90 firme+m firme+c sentado+c quieto+m quieto+c && python3 vuelta.py /tmp/vuelta.mp4 escena      # unos 10 minutos
```
