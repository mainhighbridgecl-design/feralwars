# Golden Retriever, corazón de sol

El sanador de los perros. Estado al 28-dic-2026: **primer boceto (paso 1), esperando el sí**. No hay modelo por piezas, animaciones ni nada en el juego; sigue de vóxeles. Se hizo el macho. Nada se probó en Godot, en celular ni buscando choques entre piezas.

## Quién es

Todo lo que se pierde, él lo trae de vuelta: un botón, una flecha o un amigo caído. Empezó con un palo: lo trajo corriendo y nadie se lo recibió. Lo cuidó tanto que le salieron hojas, y hoy es su bastón (tiene marcadas las mordidas). **Su secreto:** todavía espera que alguien se lo tire de nuevo.

Lo que lo hace él: una peca en la lengua, el remolino que no se deja peinar, membrana entre los dedos (los de verdad la tienen), ojos avellana casi sin blanco, y una bolsa con cosas ajenas a las que les busca el dueño.

## Sus tres clases

| Ranura | Chamán (la suya) | Guardián | Rastreador |
|---|---|---|---|
| Casco | corona de ramitas del mismo palo, con hojas, bellota, flor y piedra verde | casco abierto con una ola de cimera; las orejas quedan afuera | sombrero de ala con dos plumas |
| Armadura | túnica verde con ribete naranja, esclavina de hojas, capa corta con el sol y las olas | coraza azul con el sol y la huella, hombreras de concha, brazales; de capa, su toalla a rayas | camisa verde musgo, chaleco de cuero, bandolera, pañuelo rojo con huellitas, mochila con la cama |
| Pantalones | pantalón corto bajo la falda, cinto de cuerda con la bolsa y la calabaza | escamas de pez y un paño con olas; el muslo va peludo | pantalón con parches, cinto, cartuchera y el pato de madera |
| Zapatos | vendas verdes y sandalias | grebas y botas abiertas | polainas |
| Arma | bastón con la cara de un perro tallada | lanza con dos flotadores y un escudo que es tabla de rescate | escopeta de dos cañones |

**Rarezas** (`pal` en `golden_retriever_ropa.py`): normal apagada; superior con los colores de la lámina; épica morada con oro; legendaria carmesí con hojas y placas de marfil y oro. La legendaria toda marfil se perdía contra el pelo dorado: por eso la tela va carmesí.

## La raza, para que se reconozca

- Cráneo ancho, hocico recto y casi tan largo como el cráneo, trufa oscura, belfos crema.
- Orejas **cortas** y pegadas a la mejilla, un tono más oscuras. Largas parecía un cocker.
- Plumas largas y claras en cuello, pecho, detrás del brazo, detrás del muslo y bajo la cola. Collar de pelo, no melena: con más parecía león.
- Cola gruesa en la raíz, a la altura del lomo, nunca enroscada, con una bandera que cuelga.
- Cejas chicas, casi del color del pelo. Claras y grandes se leían como una vincha.
- El parche crema de la entrepierna parecía pañal: la cadera va dorada.

## Los ojos: en revisión

Del primer boceto dijo: «Los ojos no me gustan». Eran enormes, redondos, con borde negro grueso y anillos concéntricos: cara de susto. Se le mostraron cinco opciones en una lámina (`golden_retriever_ojos.py`): almendra, cachorro, miel, botón y risueño. Eligió la familia de botón: «Los ojos de botón son los ojos más bonitos que hay». Van cinco variantes (`BOTON`): grande (la recomendada), chiquito, ovalado, brillo de sol y tranquilo. Falta que elija una.

Aprendido: el párpado tiene que bajar según cuánto abre el ojo (`baja`), o en un ojo chico «decidido» lo cierra entero. Risueño distingue poco las emociones. Revisar los ojos siempre con las cinco caras y de lejos. Un ojo todo negro no tiene iris que muestre el enojo: lo llevan el párpado (.44), la ceja más baja (-.17) e inclinada (30°) y la cabeza agachada (`marca` en las posturas). En un ojo alto, el párpado va sin angostarse hacia arriba, o lo negro asoma por encima al bajar.

## Medidas

En el boceto mide 2,16 hasta el copete, sin contar las ramas. Propuesto, por confirmar: 2,1 bloques (el Maine Coon mide 2,3 y su hembra 2,2). El arma va en su mano derecha.

## Lo aprendido

- **Pelo:** mechones pegados y muy seguidos parecen mosaico. Menos, más grandes y más abiertos.
- **Telas y capa** se hacen con la postura ya puesta (`telas`), y lo rígido sigue a su hueso (`vestir`). Para el juego hay que pasar las telas a hueso o a paño.
- **La toalla:** blanca con dos rayas azules y un dibujo al medio parecía una bandera de verdad. Revisar siempre a qué se parece un símbolo antes de mostrarlo.
- **Relieve sobre una chapa:** la sombra se hornea por cara. Con caras grandes, cada ola dejaba un cuadrado oscuro; en el escudo se resolvió con caras de la mitad.
- **El pez de agua** se lee como pez si el cuerpo es corto y gordo, y la cinta que lo sigue es delgada. Todo del mismo grosor parecía anguila.
- **El verde brillante** no se ve contra agua clara: la patita va delante de los cerros.
- La oreja dada vuelta parecía un hongo. Queda pendiente si se anima.

## Ideas para cuando se anime (sin probar)

- **Espera:** ofrece el bastón, nadie lo toma y lo abraza. Se sacude el agua. Le habla al pato.
- **Tótem de vida:** planta el bastón y brotan hojas. **Espíritu del río:** el pez de agua pasa por los aliados. **Círculo ancestral:** patitas verdes en el pasto.
- **Rastreador:** después de disparar, corre a buscar la bala.
- **Guardián:** se sube al escudo y se desliza con el herido encima.
