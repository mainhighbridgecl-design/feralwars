# Rasgos para elegir y peluquería

Cada jugador cambia su gato sin cambiar de raza. Se elige al crearlo y se cambia después, pagando oro, en la peluquería de Miraluna. Solo cambia cómo se ve. Hecho el 25-dic-2026 en el Maine Coon macho, aprobado por Rober y en `main`.

## Qué se elige

`cara["tonos"]` es una lista de números, uno por rasgo, en el orden de `Vivo.RASGOS` (`personaje_vivo.gd`). El 0 es siempre el de fábrica.

| Rasgo | Qué cambia | Cómo |
|---|---|---|
| `pelaje`, `raya`, `ojo` | color del pelo, de las rayas y de los ojos (también uno de cada color) | sombreador |
| `ojo`, en los perros | la forma: cinco pares de botón, sin color | mallas aparte |
| `dibujo` | modelo de las rayas | sombreador |
| `claro` | pecho, guantes y calcetines | sombreador |
| `nariz` | nariz y almohadillas | sombreador |
| `marca` | cicatriz y oreja mordida | mallas aparte |
| `melena` | suelta, dos trenzas, trenza atrás, tres trenzas | mallas aparte |

**La melena del Maine Coon nunca es corta.** Rober: «no corta, porque el Maine Coon nunca tiene la melena corta». Antes de ofrecer un rasgo, preguntarse si la raza lo tiene de verdad.

## Reglas que no se rompen

- **Lo nuevo va al final:** los rasgos, al final de `RASGOS`; las opciones, al final de su lista. El servidor guarda números: si se cambia el orden, a todos les cambia el gato.
- El servidor acepta hasta 16 rasgos, con números de 0 a 63. A un personaje viejo le faltan los últimos: valen 0.
- El gato con todo en 0 tiene que salir igual que antes. Compararlo en fotos contra el modelo anterior (`tonos.gd` con `"modelo"`).
- Los demás jugadores ven lo mismo: viaja con el estado de cada uno y `jugador_remoto.gd` lo rearma si cambia.
- Ningún modelo de rayas dibuja algo en el pecho.

## Los colores: un solo modelo

`maine_coon_tonos.py` arma el gato otra vez con una paleta de mentira, donde cada color es una casilla. Así sabe, de cada cara del pelo, qué tan honda está en su degradado, cuánta sombra le toca y si es pelaje, raya o claro en cada modelo de rayas. Eso viaja en `UV2`, y `personaje.gdshader` la pinta con una paleta de 37 colores. No hacen falta más mallas ni texturas.

- **Un mechón entero es de una sola cosa.** Lo dice su punta; decidido cara por cara, sale sucio.
- Cada pelaje trae seis tonos de la punta a la raíz, cuatro de lo claro y tres de la nariz. Con un solo color multiplicado se ve plano.
- Las rayas se deciden por el lugar del mechón en el cuerpo (espinazo, por fuera de la pierna, tramo de la cola).
- En `UV2` caben nueve modelos de rayas, y los nueve ya están usados. Para sumar otro hay que hacer lugar.
- Al elegir combinaciones para mostrar: patas negras con almohadillas negras no se distinguen.

## Lo que cambia la forma: mallas aparte

- Cada variante va en su ranura (`var_trenzas`, `var_mordida`, `var_sana`, `sin_armadura_cic`…) y `datos.json` dice en `v` cuáles lleva cada opción.
- En el juego se arma solo con las elegidas. En la pantalla, `cara.probando = true` las deja todas a mano y `pintar()` las cambia al vuelo.
- Una marca necesita también la versión **sin** marca: la oreja entera, el costado con el pelo sin cortar.

### Trenzas

- La primera parecía un collar de cuentas. Se arregló con nudos más juntos, que se tapan entre sí (un paso de 0,62 del grosor), y uno de cada tres cabos del color de las rayas: sin ese contraste no se lee de lejos.
- Cuelgan de huesos con resorte y chocan con el cuerpo y la ropa. Nacen corridas hacia afuera, para no hundirse en la coraza.
- Mirarlas con todas las rarezas de armadura, en las tres mallas, corriendo, sentado y tendido.
- Lucen contra un pecho claro o con rayas blancas sobre pelo oscuro.

### Los ojos de botón de los perros

Son cinco, los mismos para todos los perros y siempre en este orden, porque el servidor guarda el número: 0 grande (el que trae), 1 clásico, 2 chiquito, 3 ovalado, 4 brillo de sol. Los pidieron para el Golden Retriever y ya se eligen en el mastín (28-dic-2026). Para otro perro:

- **Un solo globo para los cinco.** Comparten esqueleto, así que el centro del ojo, sus ejes y el radio son los mismos; cada par cambia solo lo que va encima, en grados: medio ancho, cuánto abre arriba y abajo, y los brillos. `GLOBO` y `BOTON` de `mastin_tibetano_ojos.py`. Si en el boceto cada uno tenía su lugar y su radio, hay que pasarlos a grados del globo del grande.
- **Cada par en su ranura** (`var_ojos_0` a `var_ojos_4`), con todo lo que depende de su medida: botón, brillos, los dos párpados, los ojos cerrados de risa y de sueño, y la bolsita de abajo.
- **Lo animado está hecho para el grande.** En `datos.json` cada opción trae `p`, cuánto baja el párpado al lado del grande, y `m`, cuánto se corre el brillo al mirar. El juego los aplica encima de cualquier animación (`_acortar` en `personaje_vivo.gd`) y no hay que hornear nada de nuevo.
- `dib` dice cómo se dibuja en chiquito en la pestaña. Todo eso lo escribe `para_elegir()`.
- Los brillos son diminutos: al aligerar la malla quedaban de tres puntas. Llevan su propio peso (`PESO_OJOS` en `mastin_tibetano_juego.py`).
- Mirar los cinco con risa, enojo y dormido: ahí se nota si el párpado de uno chico no llega o se pasa.

## La pantalla

`juego3d/escenas/personalizar.gd` es una sola para crear el personaje y para la peluquería (`precio` mayor que 0). Es igual en celular y en PC.

- El gato vivo en 3D al medio, ocho pestañas en dos filas y las opciones como fotos del propio gato con lo que ya lleva elegido.
- La cámara se acerca a lo que se está cambiando. En nariz saluda, para mostrar la palma.
- Con ojos de botón las opciones son fotos de su propia cara, y ni la cámara ni las fotos llevan medidas a mano: salen de dónde tiene los ojos (`los_ojos()`), sirve para cualquier perro.
- La peluquería muestra «Cambiar · 50 de oro» y «Como estaba». Mientras el servidor contesta no se puede cambiar nada ni pagar de nuevo.

## La peluquería

- `juego3d/mundo/peluqueria.gd`, con el puesto y Rulo. El modelo sale de `herramientas/peluqueria.py` y los sonidos, de `peluqueria_sonidos.py`.
- Precio: `"peluqueria"` en `juego/datos/mercado.json`. Cobra el servidor (mensaje 53) y contesta cómo quedó; el juego nunca cambia el look antes de esa respuesta.
- Un puesto nuevo con su propio vendedor entra al grupo `"atiende"` y trae `cercano(pj)`, `atender()` y `marcas()`: con eso ya tiene botón y marca en el mapa.
- Se carga en otro hilo al acercarse, y de lejos usa la malla liviana.
- De frente al sol: a contraluz el gato gigante se veía negro.

## Sumarle rasgos a otra raza

1. Escribir su bloque `tonos` en su `datos.json`. Con eso la pantalla se los ofrece sola; sin eso, `Vivo.tonos()` da `{}` y Rulo dice que todavía no la sabe peinar.
2. Copiar `maine_coon_tonos.py`: las paletas sirven, pero los modelos de rayas dependen de las medidas del cuerpo.
3. Darles a los mismos números el mismo sentido (0 el de siempre) y conservar el orden de `RASGOS`. Si un rasgo no le corresponde, no ponerlo: su pestaña no sale. El mastín trae solo `ojo`, sin colores de pelo, y la pantalla funciona igual.
4. Correr `pruebas/personalizar.tscn` y `pruebas/peluqueria.tscn`.

## Falta

- Verlo en un celular y con el servidor de verdad.
- La hembra, las otras razas y una peluquería en la ciudad de los perros: por ahora un perro solo elige al crearlo.
