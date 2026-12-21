# Espectro por elemento

> **Versión 2 (la buena): `espectro2.py`.** La primera versión (`elementos.py`) solo recoloreaba y el usuario la rechazó:
> "todo parece rayo", "los pintaste nomás". En la v2 cada espectro está HECHO de su elemento:
> lava en las grietas y llamas (Fuego), cuerpo mojado que gotea y charco (Agua), cristales, carámbanos y escarcha (Hielo),
> corteza, musgo, ramas, hojas, flores y enredaderas (Naturaleza), halo, rayos de sol y oro (Luz),
> cuernos, grietas rojas, sangre, cadenas y sello (Oscuridad), jirones fantasmales y ectoplasma (Sin elemento).
> Los efectos (orbe, golpe, drenaje, foco, prisión, esquirlas) ya no siguen los trazos del rayo.
>
> ```
> python3 espectro2.py <carpeta con Espectro.glb y Demo.glb> <salida> [Elemento ...]
> VARIANTES=<salida> python3 cerca.py Fuego cerca_fuego.png        # 6 vistas de un elemento
> VARIANTES=<salida> ORIGINAL=<carpeta original> python3 laminas2.py  # frente, de cerca y ataques
> VARIANTES=<salida> SALIDA=<carpeta> python3 video2.py Fuego Agua    # video corto de habilidades
> ```
> Nodos nuevos que agrega: `Suelo` (adorno bajo el espectro), `Goteo_<pieza>` (puntas de donde caen gotas/hojas/nieve)
> y `Gota0..N` (lo que cae; lo mueve el script en Godot). Los nodos y clips originales quedan iguales (validar.py).

Genera las versiones por elemento del **Espectro de Tormenta** (modelo GLB por piezas con 15 clips, hecho fuera de este repo) sin tocar la geometría del cuerpo ni las animaciones.

| Elemento | Nombre | Orbe | Estado del toque |
|---|---|---|---|
| Eléctrico (original) | Espectro de Tormenta | Orbe de tormenta | Congelado |
| Fuego | Espectro de Brasas | Orbe de brasas | Calcinado |
| Agua | Espectro de la Marea | Orbe de la marea | Ahogado |
| Hielo | Espectro de Escarcha | Orbe de escarcha | Congelado |
| Naturaleza | Espectro del Bosque | Orbe de esporas | Enraizado |
| Luz | Espectro del Alba | Orbe solar | Cegado |
| Oscuridad | Espectro Carmesí | Orbe de sangre | Encadenado |
| Sin elemento | Espectro Pálido | Orbe de almas | Paralizado |

## Uso

```
python3 elementos.py <carpeta con Espectro.glb y Demo.glb> <salida> [Elemento ...]   # modelos
python3 sonidos.py <carpeta audio original> <salida> [Elemento ...]                  # 15 sonidos por elemento
python3 validar.py <carpeta con los GLB originales> <salida>/*.glb                   # nodos y animaciones intactos
python3 laminas.py <carpeta GLB originales> <carpeta variantes>                       # láminas de vista previa
python3 video.py <carpeta variantes> <salida> Elemento ...                            # escenas del video (sin sonido)
```

## Cómo funciona

- **Cuerpo**: el original usa solo 8 tonos de morado en los colores de vértice; se cambian por la paleta de 8 tonos del elemento (`ELEMENTOS[...]['cuerpo']`), de oscuro a claro.
- **Materiales**: `Relampago`, `Azul`, `Ojo` y `Vital` toman los colores del elemento; `Umbria` cambia metal y aspereza.
- **Efectos**: los rayos del original son cadenas de cajas de 24 vértices. `separar()` recupera cada segmento y `componentes()` agrupa las ramas; `estilizar()` rehace cada rama con el estilo del elemento (llamas, chorro con gotas, agujas, tallo con hojas, haz con destellos, rayo rojo con espinas, niebla). Se aplica a Rayo, Choque, Foco, Canal, Orbe y a las venas del Núcleo, así los efectos salen en el mismo lugar y momento.
- **Prisión del toque**: Hielo deja la escarcha original; los demás recolorean las púas con un degradado y un material nuevo `Prision`, o las cambian por hebras en espiral (`helices()`).
- **Gato de prueba** (`Blanco` en Demo.glb): no se recolorea y recibe una copia del material original (`Gato`).
- **Sonidos**: la banda grave del original (el cuerpo fantasmal) se conserva; la aguda (chisporroteo) se cambia por la capa del elemento modulada con la misma envolvente, para que cada golpe siga sincronizado con la animación.
- `vista.py` + `rast.c` dibujan el GLB en cualquier pose sin Godot (rasterizador en C compilado al vuelo).

## v3: efectos con partículas (21 dic 2026)

El usuario dijo que los efectos se veían "planos, muy 3D" al lado del original: eran cajas y esferas sólidas. Ahora todo lo que es energía (fuego, humo, chispas, salpicaduras, niebla, nieve, hojas, polen, destellos, almas) son **partículas**: sprites con textura suave, aditivas (brillan) o con transparencia (humo, agua, hojas), con brillo (bloom) y luces de punto que iluminan el cuerpo. Las mallas quedan solo para lo sólido (lava, cristales, raíces, cadenas, aureola, prisión de hielo).

- `texturas.py`: las 10 texturas de partícula (suave, llama, humo, chispa, gota, copo, hoja, estrella, anillo, burbuja), 128 px. `python3 texturas.py <carpeta>` las guarda como PNG (las mismas irán al juego).
- `vfx.py`: `efectos_de(elemento, anclas)` da los emisores, luces y halos de cada elemento. Cada emisor imita un CPUParticles3D de Godot (nodo al que sigue, punto local, si está siempre o solo mientras el nodo es visible, textura, aditivo, cantidad, vida, una_vez/explosión, forma esfera/caja/anillo/punto, dirección y apertura, velocidad, gravedad, amortiguación, tamaño con curva, rampa de color, giro, turbulencia). `canal=True` hace que las partículas corran del extremo del haz del drenaje hacia la mano. `Simulador` los simula igual para el video (azar repetible por partícula). `exportar()` da el JSON que leerá el script del juego.
- Nodos nuevos: `Goteo_<pieza>` (puntas de donde caen gotas de lava, agua, sangre, ectoplasma, nieve, hojas o motas de luz: ya no hay nodos `Gota`, son partículas) y `Suelo`. Los `Flujo*` del drenaje son una esferita del material Vital + halo y estela.
- `vista.render(..., particulas=, planos=, luces=)`: composición lineal (HDR), opacos → translúcidos → planos (ondas en el agua, sello del suelo) → partículas con alfa (de lejos a cerca) → partículas aditivas → bloom en 3 escalas → tono. `rast.c` tiene `sprites()` y `quads()`.
- `prueba_vfx.py <Elemento>`: lámina de 6 momentos para revisar. `video3.py Elemento ...` escenas del video (1280×720, 30 fps; ~3 min por elemento con 2 procesos), `video3.py audio` el sonido recortado igual. Variable `ESPECTRO` = carpeta base (src/Godot original, v3/ modelos, salida/audio_*).

## v4: toque de la muerte, orbe y drenaje nuevos para los seis que no son fuego (21 dic 2026)

El usuario aprobó el fuego ("el espectro de magma lo dejaste muy bien") y dijo que en los demás el toque de la muerte era "muy básico". El fuego quedó igual (`_efectos_v3`). Para Agua, Hielo, Naturaleza, Luz, Oscuridad y Sin elemento, `efectos_de` quita los efectos de ataque de la v3 y pone `_comun()` + `ataques_<elemento>()` con fases:

1. **Carga** (solo en el clip del toque, 0,5–1,22 s): la energía se junta en la mano que toca (`DPalma`): estelas que vuelan hacia la palma (`vel_radial` negativo), brillo y luz que crecen (`curva_t`), y algo propio (bola de agua que gira, escarcha, hojas, estrellas, humo negro, niebla).
2. **Impacto** (`Choque`, `una_vez`): destello con rayos, núcleo, onda en el aire, chispas alargadas y onda en el suelo (`sin_escala` para bajar al piso sin que la escala del nodo la achique), más el estallido del elemento (salpicón y espuma, esquirlas de hielo, hojas y pétalos, rayos de luz, humo negro con sangre, almas).
3. **Prisión** (`Escarcha`, mientras se ve): columna que gira (`local` + `gira`: el emisor rota y las partículas giran con él, como un CPUParticles3D con coordenadas locales que rota): torbellino de agua azul con capa que brilla, ventisca blanca con cristales, enredaderas de luz verde con hojas, pilar de luz que cae del cielo, llamas negras y carmesí con humo, fuego fatuo azul con almas. Sello en el suelo que gira (`runas`, `remolino`, `escarcha`) y luz.
4. **Liberación** (`al_apagar`, umbral 0,9: cuando la prisión empieza a encogerse): estalla en gotas, esquirlas, hojas, motas de luz, humo o almas.
5. **Orbe**: esfera que gira (agua, cristales, hojas, rayos, brasas con llamas oscuras, fuego fatuo) + estela. **Drenaje**: núcleo brillante que corre por el haz, partículas del elemento y algo que sale del objetivo.

Campos nuevos del emisor: `clip`, `ventana`, `al_apagar`, `sin_escala`, `vel_radial`, `vel_tangente`, `acel_radial`, `local`, `gira`, `alinear` + `estira`/`est_max` (estelas alargadas en la dirección del movimiento; en Godot: `particle_flag_align_y` con billboard Y fijo), forma `disco`. Halos y luces: `clip`, `ventana`, `curva_t`, `con_nodo` (crecen con la escala del nodo). Texturas nuevas: trazo, onda, remolino, runas, escarcha, cristal, destello, chorro (18 en total, 128 px).

`prueba_toque.py <Elemento>`: lámina de 9 momentos (carga, golpe, prisión, liberación, orbe, impacto del orbe, drenaje). `video4.py` igual que video3 pero con los modelos v4 y el toque hasta 2,95 s para que se vea la liberación.

## v5: Espectro de la Marea con habilidades propias (21 dic 2026)

Pedido del usuario: "no todos van a tener la misma habilidad". Solo cambia el agua; los otros seis quedan como en la v4.

- **Toque de la muerte → burbuja**: se acerca, toca y encierra al objetivo en una burbuja de agua que lo levanta (0,45 m) y lo deja aturdido 2 s en el aire (estrellitas girando sobre la cabeza). La burbuja revienta (salpicón, aro de agua), el objetivo cae y queda **«Mojado»** (gotea). El clip se alarga de 2,6 a 3,7 s con la espera (Idle) al final; nodo nuevo `Burbuja` (escala = radio 0,56).
- **Burbuja abisal** (antes Orbe de la marea; clip `Burbuja_abisal`): el clip del orbe con otros tiempos (`NUDOS_ORBE`): la carga dura 1,9 s con las dos manos adelante y el cuerpo temblando, la burbuja crece hasta radio 0,42 y tiembla como gelatina, y se lanza en 0,2 s con retroceso del cuerpo, onda en las manos y estela; revienta en un salpicón enorme. Deja «Mojado».
- **Cañón de marea** (antes Drenaje vital; clip `Canon_de_marea`): bola de agua que se carga entre las manos (`CargaAgua`) y chorro gordo (`Chorro` + `ChorroMalla` + `ChorroPunta`) que **no atraviesa al objetivo**: llega justo a su frente, lo empuja hacia atrás mientras dura (1,2 m, inclinado, con agua saltando de los pies) y al cortarse el último golpe lo tira 0,55 m más atrás. En el juego, el empuje lo aplica el código al jugador; el largo del chorro tiene que seguir la distancia al objetivo.
- **Regla del agua** (la pidió el usuario): todo ataque de burbuja de un monstruo de agua deja el estado **«Mojado»**: el que lo tiene recibe más daño eléctrico y un poco menos daño de fuego. Valores propuestos: +30 % eléctrico, −15 % fuego, 8 s (falta que el usuario los confirme).
- `marea.py <carpeta v4> <salida>`: escribe Espectro_Agua.glb y Demo_Agua.glb v5 y valida que los otros 12 clips y los nodos del original sigan idénticos. `vfx.efectos_de('Agua', A, version=5)` da los efectos (`efectos_marea`). Campo nuevo del emisor `largo` (las partículas nacen a lo largo del chorro real y no pasan de la punta). `sonidos_marea.py`: sonidos sintetizados de las tres habilidades. `prueba_marea.py toque|orbe|rayo` y `video_marea.py <n escena>`.
- **Moverse mientras ataca** (pedido del usuario): mientras carga la Burbuja abisal el espectro se mueve a la mitad de su velocidad normal (vuelve a la normal al lanzarla); con el Cañón de marea se mueve a su velocidad normal mientras carga y dispara. Está en `marea.MOVIMIENTO` (tramos del clip y factor de velocidad). En el juego, el código mueve al espectro (los clips no traen desplazamiento), lo gira hacia el objetivo, apunta el `Chorro` al objetivo y ajusta su largo (`ChorroMalla` y `ChorroPunta`) a la distancia; el proyectil de la burbuja se suelta en el mundo al lanzarse (no sigue al espectro). Mientras carga o dispara puede ir hacia atrás, adelante o a los lados (por ejemplo, retroceder si el oponente se acerca), siempre mirando al oponente. `video_mover2.py` lo muestra así (el oponente se acerca, el espectro retrocede cargando; con el chorro va a un lado, adelante y al otro), con piso de baldosas de 1 m (textura `cuadricula`); la clase `Juego` hace lo que hará el código: ubica y gira al espectro, suelta la burbuja hacia el oponente y apunta y alarga el chorro hasta él.

### Burbuja abisal que encierra (21 dic 2026, pedido del usuario: "unir el ataque 2 y el 1")
La burbuja que se carga y se lanza ahora, al llegar, envuelve al objetivo y lo deja encerrado y aturdido en el aire 2,5 s (`DUR_ENCIERRO`); después revienta, cae y queda «Mojado». El clip `Burbuja_abisal` dura 5,75 s (después de 3,5 s sigue la espera) y usa el nodo `Burbuja` del toque. Funciones comunes: `alto_encierro`, `radio_encierro`, `gato_encerrado`. El primer ataque (el toque) se va a cambiar por otro: falta que el usuario elija cuál.

### Lanzas de marea: reemplaza al toque (21 dic 2026, elegida por el usuario; quitada en la v6)
El primer ataque ya no es el toque: el espectro se inclina, clava la mano en el suelo (el brazo gira desde el hombro hasta `MANO_SUELO`, el cuerpo baja y se inclina), una ola corre bajo el suelo (nodo `Ola`) hasta el oponente, el suelo burbujea donde van a salir (aviso para poder esquivar) y brotan 9 púas de agua (`Lanzas` > `Lanza0..8`, malla `cono`) que lo lanzan 0,75 m hacia arriba; las púas se deshacen en agua y el oponente cae. Clip `Lanzas_de_marea` (3 s, sale del clip del toque). En el juego las púas tienen que salir donde está el oponente.

## v6: kit nuevo del Espectro de la Marea (21 dic 2026, tarde)

Pedido del usuario: quitar las Lanzas de marea (se veían mal); que sea un personaje de magia y de rango; un ataque básico de garrazo con cada mano; transportarse cuando se sienta en peligro, y un campo de fuerza cuando lo rodean varios. Eligió: garrazo solo cuerpo a cuerpo, el transporte se deshace en agua y la cúpula protege y al final empuja. La Burbuja abisal y el Cañón de marea quedan igual. `marea.py <carpeta v4> <salida>` (salida en /tmp/espectro/v6).

- **Garrazo** (`Garrazo_derecho` y `Garrazo_izquierdo`, 1 s; el juego los alterna): sube la mano, que se carga de agua; zarpazo cruzado con el cuerpo girado y un paso adelante, y la otra mano se va atrás. Pega en `T_GOLPE_GARRA` = 0,47 s (nodo `GolpeGarra`: salpicón, espuma, onda, destello y tres tajos de agua, que son las marcas de las garras). Las cuatro garras dejan estelas de agua (anclas `garra_D0..3` y `garra_I0..3`). Los brazos se mueven con `ik_brazo`: brazo de dos tramos que dobla el codo y gira el hombro para que la palma llegue a donde se pide (`PALMA_GOLPE` y `PALMA_OTRA`, en el espacio del espectro; el izquierdo es el espejo).
- **Reflujo** (1,8 s): se encoge y se derrite en su charco (`Vuelo` se aplasta y se achica, el charco `Suelo` crece), salpica y se va (0,52 s). En `T_SALTO` = 0,62 s el juego lo lleva lejos (`DISTANCIA_REFLUJO`, alejándose del enemigo más cercano); en ese momento no hay nada a la vista (el charco nuevo aparece desde 0,64 s). El charco viejo queda en el mundo (partículas sueltas que nacen justo antes del salto, con la textura nueva `charco`) y se seca. En el lugar nuevo el agua corre hacia el charco, burbujea, sube una columna y el espectro se forma (1,22 s) con salpicón y destello. Invulnerable de 0,35 a 1,05 s.
- **Cúpula de marea** (6 s): junta las manos, las abre y el núcleo infla una cúpula de agua (nodo `Cupula`, malla de radio 1,08 con el centro a 0,98 m: apenas toca el suelo). Protege de 0,55 a 4,85 s: agua que corre por la superficie, brillos, burbujas y espuma donde toca el suelo. Cada golpe contra la cúpula hace una onda donde pega (nodos `OndaCupula0..2` para la demostración; en el juego el efecto se pone en el punto del golpe, con el sonido `Cupula_golpe`). Se hincha (4,55 s) y revienta (4,85 s): gotas, ola por el suelo, aro gigante, destello y niebla; empuja `EMPUJE_CUPULA` = 1,9 m a los que estén a menos de `ALCANCE_CUPULA` = 3 m.
- **Cuándo los usa** (IA del monstruo; valores propuestos en `marea.IA`, falta que el usuario los confirme): garrazo si alguien está a 1,35 m (cada 1,2 s); reflujo si un enemigo está a menos de 1,8 m más de 1 s, si recibe un golpe de más del 15 % de su vida o cuando su vida baja del 50 % y del 25 % (espera 9 s); cúpula si hay 3 o más enemigos a menos de 3,5 m (espera 18 s). No se mueve mientras hace estas tres (`MOVIMIENTO`).
- **Motor de efectos**: forma `superficie` (sobre una esfera); `plano_nodo` (el plano de la partícula sigue al nodo cuando nace: ondas sobre la cúpula); `con_nodo='libre'` (halos y luces crecen con el nodo aunque pase de 1); `Simulador.suelo` (en el video lo que cae bajo el piso no se ve, como en el juego). Lo del cuerpo (gotas, rocío, brillo del núcleo) se apaga cuando el cuerpo no está (umbral 0,3) y lo del charco va con `Suelo`. Los efectos del golpe de la burbuja (`Choque`) quedan solo para `Burbuja_abisal`.
- **Sonidos** (`sonidos_marea.py`): `Garrazo_derecho`, `Garrazo_izquierdo`, `Reflujo`, `Cupula_de_marea` y `Cupula_golpe`.
- `video_kit2.py [prueba <n> <tiempos> | audio | <escenas>]`: video del kit nuevo. Pone la espera antes y después del clip, hace el salto del reflujo y mueve a los gatos (`Blanco`, y `Blanco1` y `Blanco2`, que solo están en el Demo). `video_marea.py` se quitó: sus escenas ya no existen.
