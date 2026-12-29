# Mastín tibetano, de Berserker y de Chamán

Las otras dos clases del [Mastín tibetano](mastin-tibetano.md): el mismo perro, con otra ropa, otra arma y otra manera de moverse. Estado al 28-dic-2026: terminadas y **apagadas**. Se le mostró la lámina de la ropa y todavía no dice que sí. Mientras tanto, con esas clases sale de vóxeles, como siempre. La hembra, pendiente.

**Para prenderlas**, cuando las aprueben: sacar su nombre de `static var clases_apagadas`, en `juego3d/jugador/personaje_vivo.gd`. Para apagarlas, ponerlo de vuelta. Son solo aspecto: los números, los íconos y el servidor en línea no cambian.

## Quién es en cada una

| | Berserker | Chamán |
|---|---|---|
| **En una línea** | La avalancha le partió la puerta en dos, y con cada mitad se hizo un hacha. No es malo: está furioso y no sabe parar | El viejo chamán del refugio le enseñó a escuchar a la montaña. No tiene apuro, y le pide las cosas por favor |
| **Casco** | Vincha y dos cuernos de yak, uno remendado con hierro. En el cachete, la patita roja que le pintó un cachorro para la suerte | Corona de ramas con flores y bayas, y el nido que le hizo un pajarito |
| **Armadura** | Pelea a pelo: correas cruzadas con el león de la aldaba, los clavos en un hombro y la cadena de la puerta en el brazo | Poncho de hojas y lana, collar de cuentas, colmillos y una carita; capa con un árbol bordado |
| **Pantalones** | Pelo de yak, faldón rojo y la llave de la casa | Flecos tejidos, un paño con una espiral, la bolsa del hueso |
| **Zapatos** | Cintas rojas. Los dedos afuera | Hojas y pulseras tejidas. Los dedos afuera |
| **Arma** | Dos hachas hechas con las tablas, los fierros y la mirilla de su puerta | Tótem con las tres caras que lo cuidan (oso, lechuza y yak) y el farol colgado |
| **Su gracia** | Se pasa el filo de un hacha por la otra mirando a alguien | El pajarito: se asoma, vuela cuando hay magia, se marea con él y se le para en el pecho cuando cae |

Los tres comparten el león de la aldaba, la llave, el farol y el bigote: por eso se reconoce al mismo perro.

## Sus treinta habilidades

Los nombres, los números y los tiempos son los del Rottweiler (Berserker) y del Golden retriever (Chamán). Acá solo cambia cómo las hace y cómo se ven, y **solo en él**: los otros dos perros siguen con sus efectos.

- **Hachas:** cortes rojos que se afinan en las puntas; el hacha voladora es la suya de verdad, y mientras vuela no la tiene en la mano.
- **Furia:** los ojos se encienden, el filo deja una cinta de fuego, y él mismo hecho luz roja se agranda con cada grito (`eco`).
- **Aguante:** fauces de luz que se cierran sobre cada enemigo, viento que entra girando por el hocico, placas de hierro y trancas de madera que le dan vueltas.
- **Tótem:** clava el suyo, que echa raíces; una pata de luz; una semilla que brota; un círculo dibujado con el pie del tótem; y un mastín gigante de luz que aúlla con él.
- **Espíritus:** un pez con bigotes, una nube que llueve con arcoíris, una ola que se enrosca, un chorro y un remolino. Todo con la misma agua, `juego3d/materiales/agua_viva.gdshader`.
- **Naturaleza:** raíces que amarran, corteza, espinas, dos brazos de roble y un bosque de robles con cara que pelean.

## Lo que pidió el usuario del Chamán, con sus palabras

**28-dic, 22:00,** después de ver el video: «hay varias que no me gustan». Lo que no le gusta es **lo que hacen**, no cómo se ven:

- «La que se supone que es de espíritu, como que ocupa poco espíritu. Los espíritus pueden ser distintos elementos».
- «Es muy repetitivo el curar, como que todo es lo mismo».
- «No hay maldiciones, podría ser como el chamán del WoW, que también tiene una rama de maldiciones… espíritu de maldiciones».
- «Esa de que los árboles pelean por ti la encuentro malísima. Trata de quitar esa habilidad como de invocar cosas, porque no tenemos todavía los sprites».
- «Dame una nueva propuesta, pero que sea una mecánica mejor para el chamán». De las ideas que le ofrecí marcó espíritus de animales, tótems de los elementos, y rayos y tormenta.

- **22:29:** «Quiero que las mecánicas sean demasiado buenas, que sean demasiado entretenidos jugar con el chamán».

**Segunda propuesta, sin aprobar todavía** (reemplaza a la primera, de los espíritus que le daban vueltas): prepara trampas con los elementos y las hace reventar.

1. **El tótem va y vuelve.** Lo planta donde quiera (uno solo: es el que lleva en la mano). Si toca la misma habilidad otra vez, vuelve volando a su mano y les hace algo a los que cruza. Si toca otra de tótem, cambia de elemento ahí mismo.
2. **Los elementos reaccionan.** El tótem pone uno y el animal trae otro; los animales, además, dejan su rastro tres segundos. Agua y rayo, Corriente (corre por todos los mojados y los deja tiesos). Agua y tierra, Barro (pegados al suelo). Agua y fuego, Vapor (los enemigos fallan). Fuego y tierra, Lava (el suelo quema). Fuego y rayo, Estallido (salen volando). Tierra y rayo, Imán (los junta). Dos iguales: el animal sale gigante.
3. **La definitiva se gana jugando.** No tiene espera: cada reacción enciende una cara del tótem, y con las tres está lista.

| Espíritus | Maldiciones, en vez de Naturaleza | Tótem (quieto / al volver) |
|---|---|---|
| Zorro de fuego: salta entre tres | Cuervo en la cabeza: lo pica cada vez que ataca | Agua: cura al que esté peor / cura de golpe a los que cruza |
| Yak de tierra: embiste en línea | Vuélvete ratón: 3 s sin atacar; si lo agarra el yak, sale como pelota | Fuego: los golpes de su grupo queman / camino de fuego |
| Ballena de agua: cae encima, y a los suyos los cura | Sombra clavada: no puede salir de donde quedó su sombra | Tierra: escudo de piedra a los suyos / trae a los enemigos arrastrando |
| Águila del trueno: cae en picada | Hilo maldito: ata a cuatro; lo que le pasa a uno, les pasa a todos, también las reacciones | Tormenta: tira rayos / los aturde |
| Estampida (definitiva): pasan los cuatro y revientan todas las reacciones | Ojos de la lechuza (definitiva): revientan todas las maldiciones; cada una distinta suma | Gran espíritu (definitiva): levanta a los caídos, y mientras aúlla ninguno de los suyos puede caer |

Pasivas pensadas: Vuelta del otro lado (si cae, se levanta solo), Paso de espíritu (con poca vida se vuelve luz y corre) y Maldición sobre maldición (cada maldición distinta hace que las otras duelan más).

**A quién le toca:** el Golden retriever ya está en `main` con el Chamán de siempre (`recetas_golden.gd`), aprobado por wAr. La idea que se le propuso a Rober es que las habilidades nuevas sean solo del Mastín tibetano y que el Golden quede como está; falta su sí.

Por escrito no se entendió («muéstrame en un video cómo sería esta mecánica porque así no la logro entender», 28-dic-2026): se le hizo un video corto, filmado de mentira dentro del juego, con los botones que toca y la suma de los elementos en pantalla. Está en `herramientas/mastin_tibetano_pelicula/` (`previa_chaman.gd`, `escenas_previa.py`, `monta_previa.py`; cómo se hizo, en el `LEEME.md`). Los animales de luz, `arte3d/vivos/espiritus/`, sirven para la versión de verdad. **Una mecánica nueva se le muestra así antes de armarla:** una idea por escena, y no una tabla. Después preguntó si esas eran todas y pidió ver también las otras siete («sí, muéstramelas todas»): van en un segundo video, con las tres pasivas (`previa_chaman_b.gd`, `escenas_previa_b.py`, `monta_previa_b.py`).

Para no olvidar: la barra tiene cuatro habilidades y dos pasivas; los animales salen, pegan y se van, nada queda peleando solo; la clase la usan también el Golden retriever y el Labrador, y es la que cura en el bando de los perros; el Brujo ya tiene pulgas, petrificar, mal de ojo y plaga, y el Husky, sapos: no repetirlos.

## Dónde está cada cosa

En `herramientas/`: `mastin_tibetano_clases.py` (la ropa y las armas), `_berserker.py` y `_chaman.py` (cómo se mueve cada uno), `_clases_despeja.py`, `_clases_efectos.py` (`efectos_clases.glb`) y `_clases_juego.py`. Los sonidos se sumaron a `mastin_tibetano_sonidos.py`. En el juego: `recetas_berserker.gd`, `recetas_chaman.gd` y lo que usan los dos, `ayudas_mastin.gd`, en `juego3d/habilidades/`.

```bash
python3 herramientas/mastin_tibetano_clases_despeja.py chaman Orgullo        # saca lo que se atraviesa en ese clip; sin clips, en todos
python3 herramientas/mastin_tibetano_clases_juego.py chaman Orgullo          # vuelve a hornear solo ese clip: dos minutos. --malla: solo la ropa
python3 herramientas/mastin_tibetano_clases_efectos.py [foto.jpg]            # las piezas de los efectos; con .jpg, las dibuja
```

- **Cada clase es un archivo aparte,** `clase_<clase>.glb` y `.json`, encima del esqueleto de siempre: 53 animaciones que tapan a las que se llaman igual, y sus mallas. El Chamán suma cinco huesos (`FarolT` y el pajarito). Pesan 17,9 y 16,6 MB.
- **Lo demás va en `CLASES`,** en `personaje_vivo.gd`: qué malla cambia en cada ranura, qué clip hace cada habilidad, cuándo deja estela cada arma, qué suena y qué gestos llevan el arma clavada.
- `Vivo.viste(raza, sexo, clase)` dice si esa mezcla sale con esto. `A.con_clase(quien, "chaman")`, si el que lanza la lleva puesta.
- **Prueba:** `pruebas/mastin_clases.tscn` con `PRUEBA=1` revisa las dos prendidas y apagadas: ropa por rareza y por pieza, huesos, las treinta habilidades, que no quede nada dando vueltas, estelas, gestos, caída y carga. Con `CLASE=chaman`, una sola; sin `PRUEBA`, se juega.
- **Película:** `mastin_tibetano_pelicula/escenas_clases.py` escribe los guiones, `monta.py clases salida.mp4` los une y `lamina.py salida.jpg --clase=berserker` hace la lámina.

## Lo que costó

- **Un gesto heredado puede quedar en el aire.** El orgullo del Paladín apoya la pata en la cabeza de la maza; con el tótem, la pata flotaba. Revisar los gestos en que una parte descansa sobre el arma o sobre la puerta (`SIN_LA_PUERTA` saca los que no sirven).
- **Dos armas son dos huesos y dos estelas.** La izquierda va en el hueso de la puerta. `_hojas()` devuelve una, dos o ninguna: **el que pelea con arco no trae hoja**, y pedírsela rompía al Mau egipcio.
- **Lo que gira en el aire se copia de su propia malla** (`suelta()`, `acostada()`) y vuelve a la mano: un hacha genérica se nota.
- **Una luz roja que se suma se ve amarilla sobre el pasto.** Las estelas de las clases tapan en vez de sumar (`pintada()` en `estela_arma.gd`).
- **Un corte parejo parece una barra.** Tiene que afinarse en las dos puntas y vivir poco (`A.corte`).
- **El agua hecha de cintas planas parece un rectángulo.** El chorro es un tubo con agua que corre (`A.Chorro`) y revienta donde pega (`A.salpica`).
- **El viento hecho con piezas alargadas parecían agujas en la cara.** Se hace con hilos de luz que dan vueltas (`A.hilo`). El fuego de un filo, igual: dos cintas, una gorda y roja, y una fina y amarilla adentro.
- **Nada tan alto que tape la cara.** Las placas de hierro y las trancas giran de la cintura para abajo.
- **Una función que guarda un nodo que se borra solo llena la consola de avisos** (880 en una sola prueba, por las cintas): guardar las cintas en una lista y mirar si siguen vivas.
- **Para filmarlos:** el erizo se hace bola y arruina la toma, así que solo ratones; los amigos que sobran, a 16 pasos y detrás de la cámara; al Chamán se lo mira por su izquierda, que por la derecha el tótem le tapa la cara.
