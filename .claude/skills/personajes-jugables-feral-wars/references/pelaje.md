# El pelaje: el personaje sin nada puesto

`herramientas/maine_coon_pelaje.py`. Es la base de todo jugador: lo que se ve en cada parte que no tiene equipada.

Cómo se llegó: Rober pidió «el diseño sin armadura». El primer intento llenaba lo vacío con cosas hechas en casa (corona de papel, taparrabo, pulsera, cinto de cordel) y pidió sacarlas todas. El segundo dibujó un corazón de pelo en el pecho y tampoco. **Lo que quedó: solo cuerpo, y quién es lo dicen la cara, la melena y la forma.**

## Reglas

- Ningún objeto y ningún dibujo en el pecho o la panza.
- **El largo, el color y hacia dónde cae el pelo salen de un patrón, nunca del azar.** Al azar parecía camuflaje, con piernas de tubo. El azar solo despeina: un 10 % de largo y un poco de lado.
- **Los mismos colores de la cola en todo el cuerpo.** Con menos contraste, a la sombra la espalda era una sola mancha café.
- Cada parte va en la ranura de la pieza que la tapa: `sin_casco`, `sin_armadura`, `sin_pantalones`, `sin_zapatos`.
- El cuerpo es siempre más chico que la armadura (`TRONCO_L` contra `TRONCO`).

## Cómo se arma, de adentro hacia afuera

1. **Volumen liso** debajo, del color de la zona (`O3` en el lomo, crema en la pechera): así los huecos entre mechones no se notan.
2. **Vueltas de guedejas grandes**, una clara y una oscura, desde la melena hasta los pies (`anillo`). Cada mechón sale hacia afuera y cae a lo largo del hueso. Medidas del modelo: de 0,10 a 0,19 de largo y de 0,05 a 0,06 de ancho, de 9 a 13 por vuelta. Pocos y grandes se leen mejor que muchos y finos.
3. **Trabados como ladrillos:** cada fila corrida medio mechón respecto de la anterior.
4. **Más altas en el espinazo:** de espaldas se leen como rayas en punta.

Por zonas:

- **Melena que sigue por el lomo:** cuelga de los gajos de la gola, así se mece y se eriza con ella. Se ve solo sin armadura.
- **Hombros:** donde la armadura pone la hombrera va un mechón grande que los ensancha. Sin eso queda chico de hombros, y la espada no tiene dónde descansar.
- **Pechera:** una capa trabada y, encima, mechones largos que se juntan en punta hacia la panza, de largos y tonos disparejos. En filas parejas parecía un pescado con escamas.
- **Caderas y entrepierna:** adelante y abajo, pelo corto y del color de los muslos. Mirarlo sentado, dormido y tendido: que no cuelgue nada entre las piernas.
- **Piernas:** más largo por atrás y por fuera, y se abre sobre la rodilla.
- **Guantes y calcetines blancos:** separan manos y pies del cuerpo, y así un golpe o un paso se lee de lejos.
- **Patas:** pelo entre los dedos, flecos en el talón y almohadillas rosadas abajo. Se ven en cada paso y al sentarse.
- **Jopo:** ocho filas que nacen en la frente y se van para atrás. Es lo que se ve donde iría el casco.

Dos cosas que salieron con el [Mastín tibetano](razas/mastin-tibetano.md) y sirven para cualquiera:

- **Raíz a la vista:** en la línea del pelo de la frente, o donde no hay otra fila delante, el mechón común muestra su base cuadrada. Ahí va uno que nace angosto (`RAIZ` en `mastin_tibetano.py`).
- **Articulaciones:** la primera vuelta de cada hueso nace antes del codo o de la rodilla (t = -.10) y la última del hueso de arriba lo cierra (t = .99). Si no, al doblarse se ve un hueco negro.

## Marcas en el pelo

Una cicatriz necesita un claro con su misma forma, y que los mechones de arriba se corten antes de taparla (`_hasta_tajo`). Las marcas van al costado o en la cara, no al centro del pecho.

Las rayas de la cara (la M de la frente, las dos que salen de cada ojo) van con `trazo`, en relieve bajo. La pelusa de la cara nace en la nariz y corre hacia atrás.

## Debajo de la capa

El pelo que nace debajo va corto y pegado a la espalda. Largo, le salen puntas por el medio de la tela.

## Revisar antes de mostrar

- [ ] De espaldas y a la sombra, ¿se distinguen las vueltas?
- [ ] Sentado, dormido, tendido y saltando.
- [ ] Solo casco, solo armadura, solo pantalones, y rarezas mezcladas.
- [ ] La espada al hombro sin hombrera: ¿descansa en el pelo?
- [ ] La malla de lejos: que las patas no queden sueltas y que se sigan viendo los ojos.

`vista_rapida.py` con `--ropa=` (vacío) muestra el cuerpo solo. Ojo: deja la espada a la vista; en los clips sin arma (`Libre`, `Zarpazo1`…) se ve cruzada, pero en el juego ahí no sale.

## Razas de pelo corto o sin pelo

Sin pelo, la primera fue el Esfinge: pliegues esculpidos, músculo que se lee y rayas de tinta, con el cuerpo en una sola malla. Está en [razas/esfinge.md](razas/esfinge.md), «Razas sin pelo: la receta». El Mau egipcio es de pelo corto y aun así lleva el mechón del Maine Coon, más corto: con pelo corto de verdad parecía tener escamas y Rober lo hizo rehacer. Las medidas están en [razas/mau-egipcio.md](razas/mau-egipcio.md). Para las otras (Siamés, Beagle, Rottweiler…) no hay receta probada todavía: quien haga la primera, que la escriba aquí con medidas y fotos.
