# Maine Coon hembra, corazón de leona

La misma raza y la misma clase que [el macho](maine-coon.md), con otra persona adentro. Es el ejemplo para hacer **la otra mitad de una raza que ya existe**. Estado al 25-dic-2026: en `main` y **prendida** (`Vivo.hembras`), con el sí de wAr.

## Quién es

Él ruge; ella caza. No gasta un gesto de más. Lleva el mandoble callado, tomado al revés y detrás de la pierna, y lo da vuelta en la mano recién cuando lo va a usar: ese giro es su firma. Pelea agazapada, con la zarpa libre adelante, y una oreja siempre escucha hacia atrás. Solo pierde la compostura por una caja: por eso lleva un cartón doblado que dice FRÁGIL en el cinto, al revés.

Pelaje durazno con rayas canela, guantes y calcetines crema, una peca en la nariz, ojos amarillos con pestañas, orejas altas con pincel, trenza gruesa y cola larga de punta blanca. Acero malva con forma de hojas y bordes de oro. Capa: una cortina rosada con tres rasguños cosidos con oro (su primera presa), con pompones y argollas. Broche de leona dormida, que abre los ojos en Rugido, Fortaleza, Orgullo y Furia. En el pomo, un juguete de plumas con cascabel.

## Medidas

- 2,2 bloques con las orejas (`portes` 1,134 sobre 1,94). Él, 2,3. Para cambiarla, solo ese número en `personaje_vivo.gd`.
- 224 piezas y 218 huesos en el juego; 62 animaciones; 33 sonidos (`mh_*`).
- De cerca, vestida, 35.200 triángulos, como él.
- Los mismos nombres de clips, segundos, daño y alcances que el macho: el juego los pide así.
- Una partida entera (`choques.py --juego`): 145 cuadros de 4.758 con la espada adentro de algo (más de 2 cm); el macho, 142.

## Lo que pidió wAr, y cómo quedó

| Pidió | Se hizo |
|---|---|
| «Con esa habilidad hicimos la Maine coon macho pero cómo sería la hembra? Quiero que la crees» | Póster y lámina, sin tocar el juego |
| «Hazla completa y más chica que el Maine coon macho pero no tan chica tampoco como ahora, te quedó hermosa si» | De 2,1 a 2,2 bloques; modelo, ropa, animaciones, emociones, habilidades y sonidos |

## Cómo se hace la otra mitad de una raza

- **Copias privadas, no cambios.** `maine_coon_hembra_copias.copia(archivo, **en_lugar_de)` carga un módulo del macho por segunda vez, con otras piezas adentro. Así ella usa sus herramientas y sus archivos quedan iguales. Los del macho no se tocaron.
- **En Godot, por tabla.** `PROPIO` (personaje_vivo.gd) dice por personaje su alto, sus gracias, sus sonidos y sus piezas. `cual(raza, sexo)` elige la carpeta. Lo que antes era constante del macho pasó a variable de cada uno, con sus mismos valores.
- **Una sola prueba para los dos.** `pruebas/maine_coon.gd` se hizo con `sexo`, y `pruebas/maine_coon_hembra.gd` la hereda. Correr siempre las dos.
- **Que no sea él pintado:** otra silueta (trenza, orejas altas, caderas, capa de un solo lado), otra postura de espera, otra manera de tomar el arma, otras gracias y otro secreto. Lo que dice «misma raza» son el tamaño, el mandoble, el oro, la pata del cinturón y las habilidades.

## Lo que costó

- **El mango en el pecho.** En guardia, tomada junto a la cruz, el pomo quedaba 5 cm adentro del pecho y ensuciaba el principio y el final de todos los golpes. Tomarla cerca del pomo (`ug=uq=-.10`) lo sacó de raíz. Antes de correr el buscador de choques, dejar limpias las poses de reposo.
- **Golpes de arriba abajo:** la cadera llega antes que las manos, y la cabeza se comía el mango. Con `atraso_=JUNTO` las manos pasan primero.
- **Tumbada:** la espada suelta (`espL`) gira con la raíz. Con `mundo=1` queda acostada en el suelo.
- **Bailar alrededor del mandoble clavado:** también `mundo=1`, y la cola arriba durante la vuelta.
- **Agarre al revés:** el giro en la mano es `arma` (172 grados, no 180: así la hoja siempre da la vuelta por delante de los dedos).
- `construir(escala=False)` multiplica los pivotes por cero: para medir en tamaño del modelo se usa `escala=1.0`.

- **El color en el juego no es el del boceto.** El durazno salía gris: la luz del juego lo apaga. `color_final` en `maine_coon_hembra_juego.py` le sube la saturación un tercio y el brillo un quinto, solo al pelaje. Comparar siempre la primera foto del motor con el boceto aprobado.
- **Lo fino desaparece al aligerar.** Las venas de las hojas, las letras del cartón y las costuras se perdían. Se arregla con el peso de cada pieza en `pesos()`, sacándole a lo que sobra (la punta de la cola, los calcetines), y haciendo las venas más gruesas y más claras.
- **Antes de la tabla de ajustes, la postura.** `maine_coon_hembra_afina.py` busca la mejor toma de la espada en una postura: mueve mango, punta y codo al azar, mide con `choques.medir` y dice los tres números nuevos (medio minuto por nueve posturas). Bajó los cruces a menos de la mitad antes de correr `maine_coon_hembra_despeja.py`.

## Falta

- Los rasgos para elegir (`personalizar.gd`) y la peluquería: hoy solo los tiene él. Ella no trae `tonos` en su `datos.json`, así que la pantalla no se los ofrece y Rulo le dice que todavía no la sabe peinar. Lo que venga guardado en `tonos` no le cambia nada.
- Probarla en un celular y con el servidor de verdad.

## Archivos

En `herramientas/`: `maine_coon_hembra.py` (boceto, paleta, piezas), `maine_coon_hembra_copias`, `_vivo`, `_huesos`, `_clips`, `_pelea`, `_gestos`, `_afina`, `_despeja` (+ `.json`), `_juego`, `_efectos`, `_sonidos`, la carpeta `maine_coon_hembra_boceto/`, y en `maine_coon_pelicula/`, `escenas_hembra.py` y `monta_hembra.py`.

En el juego: `arte3d/vivos/gato_maine_coon_hembra/`, `juego/audio/efectos/mh_*.ogg`, `pruebas/maine_coon_hembra.tscn` y lo suyo dentro de `personaje_vivo.gd`, `razas.gd` y `recetas_leon.gd`.
