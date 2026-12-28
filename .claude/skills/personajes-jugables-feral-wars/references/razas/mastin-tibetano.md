# Mastín tibetano, corazón de montaña

El primer perro de este estilo. Estado al 28-dic-2026: **boceto (paso 1), esperando el sí**. No hay modelo por piezas, animaciones ni nada en el juego; sigue de vóxeles.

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

## Medidas

En el boceto mide 2,2 de alto hasta la punta del pelo, sin contar casco ni banderita. Propuesto, por confirmar: 2,3 bloques, igual que el Maine Coon, y bastante más ancho. La maza va en su derecha y la puerta en su izquierda, como el arma del Maine Coon; en los vóxeles está al revés.

## Ideas para cuando se anime (sin probar)

- **Provocar:** golpea su propia aldaba, toc toc.
- **Golpe de escudo:** un portazo.
- **Bastión:** planta la puerta y espía por la mirilla.
- **Pelaje de nieve:** la melena se le pone blanca de escarcha.
- **De noche** descuelga el farol y lo lleva en la mano; al dormir lo abraza.

## Lo que costó

- **Bigotes largos lo volvían león.** Un perro los lleva cortos: puntos y pelitos de 5 cm.
- **El casco tapaba las cejas.** El borde de adelante sube en arco para que se vean las manchas.
- **La hombrera se perdía bajo la melena.** Sobre la cordillera el pelo va más corto y peinado hacia atrás. Cualquier adorno de hombro en una raza con melena necesita lo mismo.
- **La mirada decide si es tierno o firme.** Párpado en .16 y ceño en 0, tranquilo; .32 y 9, guardián. Las comisuras caídas ya le ponen la pena: no sumarle más.
- **El ojo lleva blanco,** a diferencia del gato: el iris se mueve junto con la pupila (`mirada`), y por eso mira de reojo.
- **La capa con viento de costado se enrolla como bufanda.** Para que se abra, el viento tiene que venir también de adelante.

## Archivos

En `herramientas/`: `mastin_tibetano.py` (modelo del boceto y posturas: `quieto`, `heroe`, `portazo`, `noche`, `mirilla`, `solo` y las cuatro caras) y `mastin_tibetano_boceto/`: `arma.py` arma las posturas, `cumbre.py` es la cornisa nevada, de día y de noche con aurora (sirve para otros personajes), `tomas.py` saca las fotos, `poster.py` y `lamina.py` las láminas, y `vuelta.py` el video girando. No usa Godot.

```bash
cd herramientas/mastin_tibetano_boceto
python3 arma.py 90 quieto heroe portazo noche mirilla solo contento gruñe ladra asustado dentro gato hoy
python3 poster.py && python3 tomas.py 1 && python3 lamina.py /tmp
```
