# Labrador nuevo (macho), corazón de luna

Estado al 1-ene-2027: **solo el diseño, en imágenes** (rama `labrador-rediseno`). wAr pidió rehacer el que está en el juego: «quiero que rehaga el diseño del labrador, no me gustó para nada». Falta que vea este. Sin animaciones, sin Godot y fuera de `main`; la hembra espera a que le guste la dirección. El del juego sigue en [labrador.md](labrador.md).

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
