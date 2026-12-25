# Emociones, habilidades y sonidos

## Emociones que salen solas

Todo está en `personaje_vivo.gd`. Nadie las pide: salen por lo que pasa.

| Qué pasa | Qué hace |
|---|---|
| Le pegan estando tranquilo (quieto más de 3 s) | Sorpresa: salta con los pelos parados |
| Le quitan 3 % de la vida o más, ya en pelea | Impacto |
| Le quitan 16 % o más de un golpe | Impacto_fuerte |
| La pelea le costó más del 35 % de la vida | Enojo, cuando se calma |
| Cae uno común con el que peleaba | una de cada tres veces: Risa si está entero, Orgullo si quedó con menos del 80 % |
| Cae un jefe o minijefe | Orgullo y después Baile |
| Sube de nivel | Victoria |
| Lo reviven | Tristeza |
| Llega otro jugador a menos de 3,6 bloques | Saludo, una vez |
| Alguien se queda a su lado 12 s, o lo cura | Carino: amasa el aire y ronronea |
| Queda con menos de 25 % de la vida | Herido: apoyado en la espada, sin gracias |
| Nadie lo apura | cada 9 a 15 s una gracia; a los 34 s se sienta; a los 90 s se duerme |
| Le pegan dormido | despierta de un salto |

- Una pelea dura hasta 5 segundos después del último golpe, o menos de uno si cayó el último que lo perseguía.
- Las de después de pelear **esperan en una lista con vencimiento** (`_pendientes`): salen cuando se queda quieto medio segundo, y si pasa mucho tiempo se olvidan. Llegar tarde a celebrar se ve raro.
- **Cualquier orden del jugador las corta.** Nunca le quitan el control.
- No repite la misma gracia dos veces seguidas. El ovillo sale solo si lleva pantalones, porque va en el cinto.
- De noche las pupilas se le ponen redondas. En pelea mira al que tiene al frente.

**La trampa que casi se va al juego:** el rango del monstruo está en `m.datos["rango"]`, no en `m.rango`. La celebración por un jefe no habría salido nunca, y la prueba la daba por buena porque llamaba directo a la función. **Cada emoción se prueba con lo que de verdad la dispara:** un monstruo que muere.

Lo que se decide al azar y tienen que ver todos (la risa después de ganar) usa un número que todas las pantallas calculan igual: el índice y la generación del monstruo. Así nadie ve otra cosa.

### Cómo se actúa una emoción

- Mueve casi todo a la vez: ojos, cejas, boca, orejas, bigotes, melena, cola, espalda y manos. Solo con la cara no se entiende de lejos.
- Un signo sobre la cabeza (corazones, vena, gotas, nubecita, «!») para que se entienda de espaldas.
- Tiene comienzo, algo que pasa y un cierre propio. Sorpresa: salta, y después «se acuerda de que es un rey» y se compone. Ovillo: juega, se da cuenta de que lo miran, lo esconde y silba. Ese cierre es lo que la hace suya.
- Las manos sacadas del cuerpo, contra el fondo: un color sobre el mismo color no se lee.
- Mirarla siempre de frente **y** de espaldas.

## Las quince habilidades

`recetas_leon.gd` conserva las medidas, los tiempos y el daño de `recetas.gd`; cambia el dibujo. Todo sale de él: el acero, la melena, la tierra que pisa y el león de su hombrera.

| Habilidad | Cómo se ve |
|---|---|
| Tajo giratorio | un aro de acero a la altura de la hoja y polvo |
| Embestida | hombro del león por delante; al chocar, el león muerde |
| Estocada del león | lanza de luz por la punta, con aros que se abren a su paso |
| Golpe partidor | cuñas de tierra que se levantan hacia adelante |
| Corte del rey | medialuna dorada que avanza cuatro bloques y una corona sobre la cabeza |
| Grito de guerra | ondas rojas que salen de la boca y un «!» en cada enemigo |
| Muro de acero | clava el mandoble y se paran tres escudos de luz |
| Golpe de pomo | fogonazo seco y estrellas que giran |
| Segundo aliento | hojas en espiral y el pecho que se enciende |
| Fortaleza | cúpula de placas de luz que se arma desde el suelo |
| Rugido | el león de la hombrera ruge con él, enorme, sobre su cabeza |
| Salto aplastante | el suelo se abre en rueda donde cae |
| Tajo doble | dos medialunas cruzadas |
| Torbellino de acero | cinco vueltas y una columna de polvo |
| Furia del bosque | melena, cola y filo en llamas, con hojas girando, diez segundos |

Cómo se hacen para que se vean bien:

- **Luz y piezas de caras planas**, no cubitos ni texturas de explosión.
- La medialuna de un golpe (`arco`) va un poco levantada hacia afuera: plana, de atrás se ve de canto y desaparece. Se pinta de una punta a la otra, con el filo blanco, y se borra por la cola.
- El león de luz (`espiritu.gdshader`) tapa primero lo que tiene detrás; si no, se le ven las tripas.
- Lo que sale del cuerpo va a la medida de su porte (`_porte`), pero hasta dónde llega el golpe no cambia.
- El rugido sale mirando hacia el jugador, que lo ve de atrás, y barre hacia adelante.
- En calidad baja se apagan los relámpagos de luz, no la figura principal: el jugador tiene que entender qué lanzó.
- `efectos.glb` trae las piezas (cráneo, quijada y melena del león, corona, escudo, piedras, cuñas, hoja, estrella, «!»): las escribe `maine_coon_efectos.py`.

Regla para otra raza: leer «efecto» y «mecanica» en `habilidades.json`. El primero dice qué imagen; la segunda, medidas y tiempos que **no se tocan**.

## Sonidos

`python3 herramientas/maine_coon_sonidos.py [nombre ...]` escribe `juego/audio/efectos/mc_*.ogg` y su volumen en `indice.json`. Son 25, sintetizados.

- **Los oye quien juega, todo el rato: bajitos.** Los esfuerzos suenan en uno de cada cuatro golpes, y las gracias apenas.

| Clase | Sonoridad (LUFS) |
|---|---|
| Rugido, grito, furia | −23,5 |
| Voz (risa, miau, enojo) | −28 |
| Golpes en el pecho, pisotones | −29 |
| Esfuerzos | −31,5 |
| Hábitos (lamer, peinar, ronronear, tararear) | −34 |

- Cada archivo empieza en el segundo exacto del gesto; `SUENA` dice en qué segundo de la animación va y cada cuánto.
- La voz es de gato grande, tibia y grave, que se le escapa en maullido cuando se emociona (`miau`, `prr`, `ronroneo`, `dice`, `ja`). Un sello propio en casi todos: el cascabel.
- El rugido, el grito y la furia suenan igual para todos; lo demás, 4 dB más bajo cuando es de otro jugador.
- Antes de ponerle nombre a un sonido, buscar que no lo use otro. Prefijo por raza: `mc_` es del Maine Coon.
- Que el golpe grave tenga cuerpo sobre 250 Hz, o en el parlante de un teléfono no se oye.
