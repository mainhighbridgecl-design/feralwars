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
| `mirada` | modelo de los ojos: los de siempre, Gatito, Gota, Luna, Eclipse, Canica | mallas aparte (`ojos.glb`) |

El macho elige todo. La hembra, por ahora, `mirada` y `ojo`.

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

### Los ojos

Cada raza trae sus modelos de ojos: los del Maine Coon no le salen a nadie más. Pedidos por wAr el 28-dic-2026.

- `herramientas/ojos_al_juego.py` los pasa al juego. **Correrlo después de `maine_coon_juego.py`, de `maine_coon_tonos.py` y de los de la hembra**, porque saca del cuerpo los ojos de siempre: sin eso saldrían los dos a la vez. Se puede correr mil veces.
- Escribe `ojos.glb` (una malla por modelo y por distancia, sobre el mismo esqueleto), le quita los ojos a `modelo.glb` sin borrarlos y suma `mirada` a `datos.json`.
- Cuelgan de los huesos de siempre (`Pupila`, `PupilaG`, `Parpado`, `ParpadoB`, `Feliz`), así que todas las animaciones y emociones sirven sin tocarlas. Lo que cambia con cada uno va en su opción: `cierra`, `mira`, `abulta`, `baja`, `tope` (ver `_acomodar_ojo` en `personaje_vivo.gd`).
- `en` dice qué malla se cambia por cuál: la cicatriz cruza el párpado, y cada modelo trae la suya pegada al que le toca.
- **La vara es la talla de los de siempre:** facetas, párpado con volumen, línea gruesa y la cuenca en sombra (`ojos_tallados.py`). Los lisos y con brillo de vidrio los rechazó: «me aparece en dibujo». Los grandes y salidos también: «parecen ojos de sapo». Mirar siempre el perfil y los tres cuartos.
- Mostrarlos de a uno, al lado de los de siempre y con la misma luz (`ojos_boceto/lamina_uno.py`), y revisarlos tristes, enojados, dormidos y pestañeando: la pupila abombada se asoma por el párpado si no se levanta.
- Para otra raza de gato: su fila en `RAZAS`.
- **Perros** (28-dic-2026): seis, que eligió wAr. El orden está en `ORDEN`, en `ojos_perro.py`, y es el número que se guarda: Cachorro, Luna, Eclipse, Brillo de sol, Botón clásico y Globo. Gota y Canica de perro las sacó: «no me gustaron».
  - Los dos de botón y Globo (`grande`, el que lleva el Golden) se dibujaron en `golden_retriever_ojos.py` (rama `golden-retriever`) y `ojos_perro.py` los trae pasados a grados del globo de cada raza. Son siempre negros: el color solo cambia los tallados. Chiquito y ovalado siguen guardados allá, fuera de la lista.
  - El que no ha elegido lleva el primero de la lista. El Golden trae los Globo: antes de que entre el primer perro, decidir si parten con esos o con el primero.
  - **El Mastín tibetano ya los trae** (28-dic-2026). Su lista parte con Globo, que son los que aprobó el usuario al verlo: Globo, Cachorro, Luna, Eclipse, Brillo de sol y Botón clásico. El número que se guarda es el de la lista de cada raza. Los suyos no van cosidos al cuerpo sino en mallas aparte (`ojos_siempre_0` a `_2`): eso es `aparte=True` en su fila de `RAZAS`, y sirve para el próximo perro que los traiga así. `mastin_tibetano_juego.py` corre solo `ojos_al_juego.py` al terminar.
  - En un perro, la cámara y las fotos de la pestaña salen de dónde tiene los ojos (`Vivo.los_ojos()` y `_encuadrar_ojos()`): no llevan medidas a mano.
  - Lo que los hace de perro: la punta de afuera cae, la pupila es redonda y de fábrica son color miel, que va primero en su lista de colores.
  - Traen su propio párpado. Tiene que seguir por encima de la pupila casi hasta la frente: si se hunde antes, al dormir el ojo asoma por arriba.
  - `ojos_boceto/en_golden.py` se los pone al Golden y `ojos_boceto/lamina_perros.py` hace la lámina. Necesitan la rama `golden-retriever`.
  - `ojos_al_juego.py` ya sabe pasar los seis (`perro=True`) y dejar en su lugar el de la lista que traiga el cuerpo (`trae='grande'`). Se probaron en Godot sobre el esqueleto del Maine Coon: miran, cierran y cambian con la emoción. Para el Golden falta su fila en `RAZAS`, cuando tenga su `modelo.glb`.
  - Cuánto gira el párpado de los de botón depende del globo de la raza (`cierra()`): las animaciones dan 60 grados para cerrar.
  - Falta avisar en la pantalla que a los de botón no les cambia el color.

## La pantalla

`juego3d/escenas/personalizar.gd` es una sola para crear el personaje y para la peluquería (`precio` mayor que 0). Es igual en celular y en PC.

- El gato vivo en 3D al medio, ocho pestañas en dos filas (en «Ojos» van dos rasgos, con un botón para cada uno) y las opciones como fotos del propio gato con lo que ya lleva elegido.
- La cámara se acerca a lo que se está cambiando. En nariz saluda, para mostrar la palma.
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
3. Darles a los mismos números el mismo sentido (0 el de siempre) y conservar el orden de `RASGOS`. Si un rasgo no le corresponde, no ponerlo: su pestaña no sale. El mastín y la hembra del Maine Coon traen solo los de los ojos (`mirada` y `ojo`), y la pantalla funciona igual.
4. Si la raza no tiene pelo, sumarla a `SIN_PELO` en `personalizar.gd`: las pestañas pasan a llamarse Piel, Tinta y Dibujos, y las muestras son su cara en vez de la cola.
5. Si a un rasgo le dice de otra manera (el Mau tiene manchas y no rayas), ponerlo en `nombres`, dentro de `tonos` en su `datos.json`: rasgo -> [pestaña, qué es].
6. Correr `pruebas/personalizar.tscn` y `pruebas/peluqueria.tscn`.

## Falta

- Verlo en un celular y con el servidor de verdad.
- Los demás rasgos de la hembra, las otras razas y una peluquería en la ciudad de los perros.
