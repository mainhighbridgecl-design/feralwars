# Labrador nuevo (macho), corazón de luna

Estado al 2-ene-2027: **en main, encendido, en lugar del macho anterior** («Ponelo en main»). wAr pidió rehacer el del juego («quiero que rehaga el diseño del labrador, no me gustó para nada»), vio el diseño en imágenes y dijo «Hazlo completo». La hembra sigue siendo la de antes: [labrador.md](labrador.md), con sus propias recetas y su propia prueba.

## Qué se corrigió

| El del juego | El nuevo |
|---|---|
| La cara salió de un gato: hocico corto y ojos en almendra con la pupila parada | Hocico cuadrado y parejo, frente ancha, ojos de botón con un brillo de miel |
| La capa, las costillas y los cuernos lo tapan entero | Pecho, hombros y brazos a la vista en las tres clases |
| Cuerpo fino, de 2,0 bloques | 2,3 bloques hasta la coronilla (Golden 2,1; Husky 2,5), el más macizo |
| Pelo en mechones largos | Pelo corto y pegado; solo el pecho y el cuello se alargan |

## Quién es

**Siempre tiene hambre.** Una noche confundió la luna con un queso y la mordió: de ahí le viene la magia. Se relame (la lengua por la comisura es su gesto) y **todo lo que lleva está mordido**, porque lo prueba antes de usarlo. Su secreto: no se comió el pedazo entero. Guardó la mitad, y de noche la comparte con los cachorros fantasma.

## Cómo se reconoce de lejos

- Orejas en triángulo que nacen atrás, se doblan y caen hasta la mandíbula; cola de nutria, gruesa en la raíz y sin flecos.
- Cuello ancho, pecho hondo, brazos de perro de trabajo.
- La luna mordida: en la capa (Brujo), en el tambor (Chamán) y en la hebilla de las tres clases.
- Chocolate de fábrica, para no confundirse con el Golden. También están hechos el amarillo y el negro.

## Sus tres clases

| Ranura | Brujo (la suya) | Chamán | Rastreador |
|---|---|---|---|
| Casco | sombrero de punta quebrada, con un mordisco en el ala | máscara de luna dormida, subida a la frente, con plumas | gorra de detective escocesa, con la visera probada |
| Armadura | toga abierta sin mangas, esclavina y capa corta con su luna | pecho al aire, collar de cosas desenterradas, tambor a la espalda | camisa escocesa arremangada, chaleco con hombros naranjos, pañuelo; el hueso de la suerte a la espalda |
| Pantalones | pantalón a rayas, cinto con el libro mordido y una ollita | dos paños tejidos sobre un pantalón corto, calabaza y saquito | pantalón verde, cinto con galletas, farol con una miga de luna |
| Zapatos | botas; la izquierda, mordida, con los dedos afuera | patas descalzas con vendas | botas de caña corta |
| Arma | rama que agarra el pedazo de luna; bola de sombra en la otra mano | raíz con piedra verde y hongos que brillan; sonajero | trabuco lanza-galletas de dos cañones, con la culata mordida; lupa |

## Lo que se aprendió al dibujarlo

- **Pelo corto:** los mechones gruesos lo volvían oso o piña. Quedó piel facetada con pelitos sueltos y pegados (`pelito`), y mechones solo donde un Labrador los tiene (cuello, pecho, codos).
- **Manchas:** la sombra horneada entre pelito y pelito ensuciaba la piel, sobre todo en el amarillo. `PISO` le pone un mínimo.
- **Las orejas** miradas de canto parecían cortinas: tienen que nacer atrás, bajar y girar un poco hacia adelante para mostrar la cara ancha.
- **Con sombrero,** el doblez de la oreja atravesaba el ala: `agacha_orejas` la deja doblada debajo. Mirarlo siempre desde arriba y atrás, que es la cámara del juego.
- **La cola** va baja con la ropa puesta, para no tapar la luna de la capa; sin ropa va en alto (`COLA_ALTA`).
- `tela()` entrega el color como (fila, columna): en `labrador_luna_ropa.py`, `pano` ya lo da vuelta a (ancho, largo).

## Dónde está cada cosa

| Qué | Archivo |
|---|---|
| Cuerpo, ropa, adornos de rareza | `herramientas/labrador_luna.py`, `_vivo`, `_ropa`, `_adornos` |
| Esqueleto y traducción desde las posturas del Golden | `_huesos`, `_traduce` (las posturas se escriben en medidas del Golden) |
| Animaciones | `_clips` (reposos y marcha), `_pelea`, `_brujo`, `_rastro`, `_gestos` |
| Que el arma no lo atraviese | `_despeja.py` → `_despeja.json` |
| Modelos del juego | `al_juego.py hornear labrador_luna_vivo` y `_juego.py --horno=` → `arte3d/vivos/perro_labrador/` |
| Piezas de las habilidades, sonidos, retratos | `_efectos`, `_sonidos` (`lb_*.ogg`), `_retrato` |
| Lo que dibujan sus 45 habilidades | `juego3d/habilidades/recetas_labrador_luna.gd` (Brujo) y `recetas_labrador_luna_clases.gd` |
| Prueba | `pruebas/perro_labrador.tscn` (`CLASE=chaman` o `rastreador`) |
| Videos | `herramientas/labrador_luna_pelicula/` |

## Sus habilidades en una idea

- **Brujo:** se comió la luna. El orbe es un eructo de noche, el vacío es su plato, la plaga es la olla de la abuela, el aullido es la panza, y a la manada la llama con la campana de la cena.
- **Chamán:** pega y cura con lo que tiene enterrado en el patio: hongos de luna, raíces, el hueso gigante y la raspa del pescado que se comió.
- **Rastreador:** dispara galletas duras, y el cachorro fantasma va a buscarlas.

## Lo que se aprendió al ponerlo en el juego

- **El `_despeja.json` se suma a las claves.** Si se cambia una postura, hay que borrar su entrada antes de mirarla o de volver a correrlo; con la corrección vieja encima sale torcida.
- **Ancho no es gratis:** con el pecho hondo, el palo que al Golden le pasaba por el costado a él le cruza la pierna o el brazo. En los golpes de una mano, o el palo pasa claramente por debajo del codo, o claramente por encima; a la altura del codo siempre choca. Entre el golpe y la guardia conviene una clave con el palo parado al costado (`AFUERA`).
- **La luna se veía gris:** lo que brilla toma el color del material y no el de la familia. `labrador_luna_juego.py` le pone el de su familia, y así brilla y cambia con la rareza.
- **Los fantasmas de día** se queman y quedan una mancha celeste: `realce` 0,52 en `fantasma()`.
- **Las invocaciones** van todas al mismo punto: cada cachorro lleva su `lado`.
- **Una cinta de luz dentro de una función** que sigue corriendo después de borrada llena el registro de errores: va en una lista.
- **Los disparos van hacia abajo.** Él mide 2,3 bloques y casi todos los que pelean con él miden uno: el rayo, los perdigones y la galleta que atraviesa salían a la altura de su boca y pasaban por encima. Terminan a medio bloque del suelo.
- **Lo que brilla de un solo tono, de cerca es un círculo pegado.** La huella con que cura tiene borde, almohadilla y brillo, y se para con los dedos para arriba. Las orejas del cachorro van mucho más oscuras que él: del mismo tono, parecía un delfín.
- **Al filmar:** sin erizos entre los rivales (se hacen bola y le pasan por entre las patas), sin amigos delante en los tótems, los hongos por detrás de él, y con aire arriba para el sombrero y el báculo. Lo de noche se aclara al montar.
- **Lleva sus propios efectos de Brujo, a propósito.** El 1-ene-2027 main unificó los del Brujo para todas las razas (`recetas_brujo.gd`); él queda afuera de esa unificación, tal como sale en sus videos. No pasarlo a los comunes sin preguntarle a wAr.
- **`efectos.glb` no es suyo:** son las piezas del Labrador anterior, y de ahí salen los efectos comunes de la Labradora, el Husky y el Beagle. Las de él están en `efectos_luna.glb`. Pisar el primero deja a los demás Brujos sin dibujos.
