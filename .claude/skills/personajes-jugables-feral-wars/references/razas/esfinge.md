# Esfinge (gato mago), él y ella: cómo se hizo

La primera raza sin pelo y la primera que hace magia. Estado al 28-dic-2026: diseño elegido por Rober, modelo, 61 animaciones, 15 hechizos, sonidos, retratos y colores para elegir, en `main` y **prendidos los dos**, con su sí («Si el Mau y todo lo hecho a main», 27-dic).

**Para apagarlo**, si algo sale mal: poner `"gato_esfinge"` en `static var apagadas`, en `juego3d/jugador/personaje_vivo.gd`. Vuelve a sus cuadros de vóxeles, y sus hechizos y su tiro, a los de antes.

Solo de Mago: de Clérigo y de Ladrón sigue de vóxeles, porque esas dos clases no tienen ropa ni gestos en este modelo. El sabio de la historia de los gatos (Ankhar) es un Esfinge, así que también cambió.

## Qué es

- Personaje jugable, sin adjetivo ni personalidad inventada: gato Esfinge con temática de mago. Diseño 2 (elegido por Rober el 26-dic-2026).
- Sin equipo no lleva nada. Capucha, túnica, capa, joyas y bastón aparecen con su ranura.
- Porte: él 2,0 bloques y ella 1,9 (Maine Coon 2,3 y 2,2). Fue una propuesta que Rober no objetó.

## Archivos (herramientas/)

| Archivo | Qué hace |
|---|---|
| `esfinge2*.py`, `escultura_malla.py` | el diseño: cuerpo esculpido por distancias, ropa y magia |
| `esfinge_cuerpo.py` | la piel de una sola pieza con pesos por hueso, y la cabeza que actúa |
| `esfinge_vivo.py` | la ropa por ranuras, rarezas, efectos de emoción |
| `esfinge_huesos.py` | esqueleto, telas (capa, falda, mangas, velo) y el campo que saca manos y bastón de la cabeza |
| `esfinge_clips.py`, `_pelea.py`, `_gestos.py` | las 61 animaciones |
| `esfinge_hechizos.py` | los 15 hechizos con las medidas y los tiempos del juego |
| `esfinge_sonidos.py` | 29 sonidos por personaje y la tabla de cuándo suena cada uno |
| `esfinge_choques.py` | busca cruces del bastón y de las manos con el cuerpo y la ropa |
| `esfinge_juego.py` | escribe modelo.glb (3 niveles, 4 rarezas), efectos.glb y datos.json |
| `esfinge_tonos.py` | piel, tinta, dibujo, ojos y nariz que elige el jugador, y de qué es cada cara |
| `esfinge_pelicula/` | render propio sin Godot, escenas, música y montaje |

## Razas sin pelo: la receta

- Lo que en el Maine Coon hace el pelo, aquí lo hacen tres cosas: pliegues esculpidos (frente, cuello, codos, cintura, rodillas), músculo que se lee, y rayas de tinta.
- El cuerpo va en UNA malla con pesos. En piezas sueltas las uniones se ven, porque no hay pelo que las tape.
- Las rayas van en vueltas completas en brazos, piernas y cola, y en espina en la espalda. De espaldas es como más se ve al personaje.
- La tinta se enciende con la magia: naranja en fuego, celeste en hielo, amarilla en rayo. Esa es la gracia propia de estar sin ropa. Va en UV1.x = 1 y la fuerza la dicen tres huesos (BrilloF, BrilloH, BrilloR), así no hace falta otra malla.
- Venas en las orejas y párpados pintados: de cerca sostienen la cara.

## Errores que costaron tiempo

- **Animar antes de achicar.** `achica()` cambia los pivotes. Si se hornea después, las manos quedan corridas, la capa se despega del hombro y la magia sale por debajo de la palma. No salta ningún error: solo se ve raro. Ahora `animar()` se niega si el modelo ya está achicado.
- Se descubrió mirando la palma de cerca, no con números. Revisar siempre una mano abierta con un objeto encima.
- Ojos cerrados: el brillo de la pupila asomaba por el párpado. Con el párpado sobre 0,9 la pupila se hunde un 12 %.
- Efecto del mismo color que la ropa no se ve: el loto rosado sobre ella pasó a celeste.
- Clips que salen de otro bucle (Se_para, Se_duerme, Despierta, Levanta): `empalma()` hace que lo que cuelga salga de donde lo dejó el bucle anterior.
- Mirar SIEMPRE el modelo.glb terminado al lado del modelo entero, vestido y sin nada, en sus tres niveles. Ahí se vio lo que las cuentas no decían:
  - rendijas en el cuello y la cintura, porque cada parte de la piel se aligera sola. Ahora cada una sigue 4 cm por debajo de la vecina (`solapa()`);
  - la ropa salía dorada: los ribetes finos traen muchas caras chicas y ganaban la votación del color. El voto va por superficie y el ribete pesa 0,38;
  - bigotes cortados con la punta en el aire (peso 2,8) y el palo del bastón quebrado de lejos (`palo_lejos()` lo hace a mano).
- Humo de bolas grandes y facetadas parece piedra: 15 bolitas chicas con la panza anaranjada y la cresta clara. Lo mismo el nubarrón.
- Un haz de luz con el canto duro parece un tubo de vidrio: se apaga hacia arriba y hacia el canto, según cuánto mira cada cara a la cámara.
- Malla de lejos: la ropa de muchas piezas colapsa. Soldar por pieza y por clase de color, sacar lo que no se ve en TODOS los niveles, y rehacer por volumen capucha y bastón de lejos.

## Que nada se atraviese

- `python3 herramientas/esfinge_choques.py el --fps=10 --ropa=superior`: dobla la malla entera en cada cuadro y prueba si el bastón o las manos están adentro (número de vueltas). 200 s por personaje.
- El campo de distancias de la cabeza corrige solo: empuja la mano o el bastón hacia el costado de ese brazo. Radio del bastón 6 cm, y 10 cm en el remate.

## Render sin Godot

- `esfinge_pelicula/cine.py`: dibujo por CPU con sombras, velos transparentes y brillo, en C. 2,4 s por cuadro de 1280x720 y proceso.
- También lee los .glb del juego (`Mob`), así los rivales y los Maine Coon son los de verdad.
- La luz no es la del juego: decirlo al mostrar el video.

## En el juego

- **Los colores van por clase, no por color.** Cada cara dice de qué es: UV.x por 8 (1 a 4 la ropa, 5 piel, 6 tinta, 7 rosado, 8 iris, 9 borla y cejas) y UV.y por 2,6, qué tan clara. UV2.x marca la tinta y UV2.y por 8, la zona del cuerpo. `datos.json` trae los pares de colores (`rarezas` y `tonos`) y `personaje.gdshader` los pone (`por_clase`). Una raza nueva hecha así no toca el shader: basta con que su `datos.json` traiga `rarezas`.
- **La tinta se enciende** según la escala de tres huesos (`tinta` en `datos.json`): lo lee `_encender_tinta()`.
- **Lo que suena y lo que lleva efectos** (`suena`, `con_efectos`) también sale de `datos.json`.

### Hechizos que se cargan

- `SALE_HECHIZO` dice en qué segundo de la animación sale cada uno. Al empezar la carga, `cargar(id, segundos)` toca la animación al ritmo justo para llegar ahí cuando la carga termina, dure lo que dure (la Destreza la acorta). Si llega antes, espera en la pose; si lo cortan, `cortar_carga()`.
- El juego espera 0,2 s entre que se lanza y sale (`GolpeArma`), menos en el muro y el teletransporte, que salen al tiro. Por eso el muro lleva 0,2 de más en la tabla.
- `lanzador.gd` (`mostrar_carga` y `quitar_carga`) lo hace igual para uno mismo y para los demás jugadores. Lo que junta en la mano o en el bastón sigue solo hasta que el hechizo sale.

### `recetas_esfinge.gd`

- Cada hechizo es una función que en cada cuadro dice dónde va cada pieza, con las mismas cuentas que `herramientas/esfinge_hechizos.py`. Así la película y el juego muestran lo mismo.
- Las piezas iguales van en una sola malla repetida (MultiMesh): de 4 a 15 dibujos por hechizo y, en la prueba, entre 0,03 y 0,4 milésimas de segundo por cuadro.
- **El azar se guarda.** Crear un `RandomNumberGenerator` por pieza y por cuadro costaba tres veces más: `Dado` recuerda los números que ya salieron.
- **Los golpes mandan:** los rayos y las astillas salen de `al_golpe` y `al_saltar`, no de una cuenta aparte. En la tormenta, cada rayo le cae al que de verdad le tocó.
- **Colores de luz en `gl_compatibility`:** lo que se suma (`blend_add`) se pasa a pantalla antes de sumarse, y un 0,15 se ve como 0,42. En `magia_haz.gdshader` se escribe cuánto aclara en pantalla y el shader deshace la cuenta. Con el color lineal, la ventisca tapaba todo de blanco.
- El tiro del bastón sale del cubo encendido, con la forma del elemento y la rareza en la estela. Llega en el mismo tiempo que antes.

### Probarlo

- `pruebas/esfinge.tscn` y `esfinge_hembra.tscn`: con `PRUEBA=1` se revisan solas (cargas, cortes, tiros y cuánto cuesta cada hechizo). Con `MAGIA=/carpeta` sacan fotos de los hechizos.
- `herramientas/esfinge_pelicula/juego.tscn`: el juego entero, sin servidor, con un guion como el de `maine_coon_pelicula/peli.gd`. Con `SOLO=1` dibuja nada más que las fotos pedidas y un guion entero tarda segundos. `["lanza", hechizo]` aprieta el botón de verdad, con su carga.
- `herramientas/esfinge_pelicula/look.tscn`: fotos de la pantalla de personalizar, pestaña por pestaña.

## Falta

- Verlo en un celular y con el servidor de verdad. Nadie lo ha oído dentro del juego.
- Formas para elegir (una oreja mordida, una cicatriz), como tiene el Maine Coon.
- Sus otras dos clases, Clérigo y Ladrón.
