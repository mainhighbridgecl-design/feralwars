# Golden Retriever, corazón de sol

El sanador de los perros. Estado al 28-dic-2026: **el macho está completo, en `main` y prendido**, con sus tres clases y con el sí de wAr («Pon al Golden en main»). Probado en Godot 4.7.2; falta celular, dos personas y en línea. La hembra no está hecha: sigue de vóxeles.

## Quién es

Todo lo que se pierde, él lo trae de vuelta: un botón, una flecha o un amigo caído. Empezó con un palo: lo trajo corriendo y nadie se lo recibió. Lo cuidó tanto que le salieron hojas, y hoy es su bastón (tiene marcadas las mordidas). **Su secreto:** todavía espera que alguien se lo tire de nuevo.

Lo que lo hace él: una peca en la lengua, el remolino que no se deja peinar, membrana entre los dedos (los de verdad la tienen), ojos de botón, y una bolsa con cosas ajenas a las que les busca el dueño. No sabe enojarse: le sale mal y pide perdón.

## Sus tres clases

| Ranura | Chamán (la suya) | Guardián: el salvavidas | Rastreador: el perro de caza |
|---|---|---|---|
| Casco | corona de ramitas del mismo palo, con hojas, bellota, flor y piedra verde | casco abierto con una ola de cimera; las orejas quedan afuera | sombrero de ala con dos plumas |
| Armadura | túnica verde con ribete naranja, esclavina de hojas, capa corta con el sol y las olas | coraza azul con el sol y la huella, hombreras de concha, brazales; de capa, su toalla a rayas | camisa verde musgo, chaleco de cuero, bandolera, pañuelo rojo con huellitas, mochila con la cama |
| Pantalones | pantalón corto bajo la falda, cinto de cuerda con la bolsa y la calabaza | escamas de pez y un paño con olas; el muslo va peludo | pantalón con parches, cinto, cartuchera y el pato de madera |
| Zapatos | vendas verdes y sandalias | grebas y botas abiertas | polainas |
| Arma | bastón con la cara de un perro tallada | lanza con dos flotadores y un escudo que es tabla de rescate | escopeta, rifle con catalejo o dos pistolas, según la habilidad |

**Rarezas:** normal apagada; superior con los colores de la lámina; épica morada con oro; legendaria carmesí con marfil y oro (toda marfil se perdía contra el pelo). En el juego no hay una malla por rareza: cada color lleva su familia y su tono en el UV (`rampas()` en `golden_retriever_juego.py`) y el shader lo cambia. Los adornos que solo trae la rareza (cristales, alas, halo) son mallas aparte.

## La raza, para que se reconozca

- Cráneo ancho, hocico recto y casi tan largo como el cráneo, trufa oscura, belfos crema.
- Orejas **cortas** y pegadas a la mejilla, un tono más oscuras. Largas parecía un cocker.
- Plumas largas y claras en cuello, pecho, detrás del brazo, detrás del muslo y bajo la cola. Collar de pelo, no melena: con más parecía león.
- Cola gruesa en la raíz, a la altura del lomo, nunca enroscada, con una bandera que cuelga.
- Cejas chicas, casi del color del pelo. Claras y grandes se leían como una vincha.
- El parche crema de la entrepierna parecía pañal: la cadera va dorada.

## Los ojos

Lleva los de botón Grande, que en la pantalla de personalizar se llaman Globo, y puede cambiarlos por los otros cinco de los perros (ver personalizar.md). Los trae en el cuerpo (`trae='grande'`, `aparte=True` en `ojos_al_juego.py`), así que `Los de siempre` son esos.

- Un ojo todo negro no tiene iris que muestre la emoción: la llevan el párpado, la ceja y la cabeza. Enojado: párpado .44, ceño 26, ceja -.15 y la cabeza 8° abajo.
- De lejos (malla 2) los ojos van dibujados con pocos lados y un aro café que los despega del pelo.

## Medidas

2,1 bloques con las orejas (`portes` 1,265; el Maine Coon mide 2,3 y su hembra 2,2). El arma va en su mano derecha (hueso `ManoI`).

## Archivos, en el orden en que se corren

`golden_retriever_vivo.py` (cuerpo y piezas) → `_ropa.py` → `_huesos.py` → `_clips.py`, `_pelea.py`, `_gestos.py` (Chamán y lo común), `_guardian.py`, `_rastreador.py` → `_despeja.py` (busca choques cuadro por cuadro y guarda cuánto correr cada cosa en un .json) → `_juego.py --horno=/tmp/golden.pkl` (modelo.glb, guardian.glb, rastreador.glb y datos.json; 11 minutos) → `ojos_al_juego.py`. Aparte: `_efectos.py` (efectos.glb), `_sonidos.py` (gr_*.ogg) y `_retrato.py`.

En el juego: sus listas en `PROPIO` de `personaje_vivo.gd` (con `"clases"` y, en el Rastreador, `"modos"`), `recetas_golden.gd` (Chamán) y `recetas_golden_clases.gd` (Guardián, Rastreador, su golpe de lejos, los estados que pone y su carga). Prueba: `pruebas/golden_retriever.tscn` con `CLASE=` y `MODO=`.

## Lo aprendido

- **Tres clases, un solo esqueleto.** Las clases comparten el cuerpo y los huesos; cada una trae su .glb con su ropa, su arma y sus animaciones, y se suma al armarlo. Los reposos de cada clase se llaman igual con un sufijo (`Guardia_g`, `Idle_r`, `Guardia_p`) y `_cambiar_clips` los pone en el lugar del de siempre.
- **El arma que cambia de forma:** el Rastreador lleva las tres armas y muestra una. Lo que está enfundado se dibuja con sus fundas (`enfundado`), y el tiro sale de la boca del cañón (`bocas` en datos.json).
- **Las habilidades de las otras clases también necesitan efectos propios.** Con las de siempre, un modelo así de detallado sacaba cubitos. Todo salió de cinco piezas (tabla, lanza, flotador, quitasol y bandera) más las del Chamán.
- **Los estados y la carga** (enredado, quemado, frenado, marcado, aturdido) también eran cubitos: `estados.gd` y `lanzador.gd` le preguntan primero a `recetas_golden_clases.gd`. Solo cambia lo que pone él.
- **Tiempos:** una habilidad con daño hace el gesto en 0 y pega a los 0,20 s; una sin daño (tótem, toque, semilla) parte en 0. El efecto del .glb y el de la receta tienen que contar desde lo mismo.
- **Balas y vainas:** a escala real no se ven; a 0,3 bloques parecen misiles. Quedaron en 0,18 + 0,42 × su fuerza, con la raya de luz angosta.
- **Un escudo largo** choca con la cabeza en cada caída y en cada salto: revisar primero esos clips.
- **Pelo:** mechones pegados y muy seguidos parecen mosaico. Menos, más grandes y más abiertos.
- **La toalla:** blanca con dos rayas azules y un dibujo al medio parecía una bandera de verdad. Revisar siempre a qué se parece un símbolo antes de mostrarlo.
- **El pez de agua** se lee como pez si el cuerpo es corto y gordo, y la cinta que lo sigue es delgada.
- **Una pieza que nace se ve un cuadro entera y quieta** antes de su primer paso (la pata de roble aparecía en el suelo y después caía). `anima()` de `recetas_golden.gd` la esconde hasta que le toca.
- **El golpe de agua o de naturaleza** soltaba cubitos (`astra/impacto.gd`): él suelta gotas y hojas (`impacto()` en `recetas_golden_clases.gd`).
- **Filmar curaciones:** los amigos van a los lados (±80°) y no delante de la cámara. Los amigos pueden ser él mismo con sus otras clases (el último dato de `amigo` en el guion).

## Al apagarlo o al tocarlo

**Para apagarlo**, si algo sale mal: poner `"perro_golden_retriever"` en `static var apagadas`, en `juego3d/jugador/personaje_vivo.gd`. Vuelve a sus cuadros de vóxeles, con sus tres clases, y todo lo demás sigue igual.

- **La hembra sigue de vóxeles** y se viste con la ropa del macho de vóxeles: por eso sus mezclas (`__guardian`, `__rastreador`) no se sacan de `arte3d/clases/indice.json`. `Razas.es_vivo` pregunta primero si el modelo trae esa clase (`PROPIO`, `clases`). `pruebas/clases_raza.gd` prueba también a los apagados como si estuvieran prendidos. Con él prendido, sacar esas mezclas dejaría a la hembra sin su ropa de Guardián y de Rastreador.
- **Dos formas de cargar un hechizo:** `cantar` (bucle hasta que lo suelta: Toque sanador, Tiro a la cabeza) y `cargar` (la animación del hechizo espera en el segundo justo: el Esfinge). No mezclarlas.
- El cambio de Tanque a Paladín no toca a su Guardián, que usa las habilidades de la casa del Pastor alemán (`pastor_aleman__`), y esas no cambiaron.
