# Golden Retriever hembra, corazón de primavera

La sanadora de los perros. Estado al 28-dic-2026: **solo el diseño**, en la rama `golden-retriever-hembra`, esperando que wAr lo apruebe («Diseña a la hembra»). No está en el juego: sigue de vóxeles. No hay modelo con huesos, animaciones, habilidades ni prueba en Godot.

## Quién es

El Golden trae de vuelta todo lo que se pierde. Ella es la que lo pierde: entierra sus huesos para después y siempre se le olvida dónde. **Su secreto:** de cada hueso sale una flor, y por eso el reino está lleno de flores. Paciente, porfiada y sin apuro. No es el macho con pestañas: todo lo suyo sale de un jardín.

Lo que la hace ella: tierra en la mejilla y en las cuatro patas (no es su color, no sale), la puntita de la lengua que se le olvida afuera con la boca cerrada, y un abejorro dorado que la sigue porque cree que es una flor. Está en las tres clases.

## En qué se distingue de él, de lejos y sin color

- 2,0 bloques contra 2,1. Cintura marcada, cadera ancha, hombros angostos.
- Más clara: del crema al dorado, con guantes café hasta la muñeca. Él es dorado parejo con patas blancas.
- Hocico más corto; orejas con la punta que se abre hacia afuera; chasquilla barrida a su izquierda; pestañas y rubor.
- La cola es un plumero en alto, corrida a su izquierda. Al centro tapaba la capa entera y nadie la veía jugando.
- Ojos: Brillo de sol. Los otros cinco de la lista (`SEIS`) ya le calzan; en Cachorro, Luna y Eclipse el globo va en R .120.

## Sus tres clases

| Ranura | Chamán (la suya) | Guardián: la jardinera de greda | Rastreador: la que sale con lluvia |
|---|---|---|---|
| Casco | corona de flores con una rosa, la gema verde y dos copihues que cuelgan | macetero dado vuelta; por el hoyo le salió una margarita | sombrero de lluvia, con el ala larga atrás |
| Armadura | corpiño rosado con mangas globo; de capa, una hoja de nalca con rocío en forma de huella | peto de greda con guardas pintadas; un hombro es un macetero con plantas; en la espalda, una reja con copihues | impermeable amarillo con forro celeste, pañuelo a lunares; de capa, el mapa de sus huesos; pala cruzada |
| Pantalones | falda de pétalos: un copihue dado vuelta; cinto con palita, semillas y un hueso | falda de tejas y un paño bordado | pantalón azul, cinto, cartuchera |
| Zapatos | descalza, con enredaderas en los tobillos | grebas de greda y una teja en el empeine | botas de agua |
| Arma | un cayado que brotó de un hueso (se ve abajo); arriba, un copihue campana con la gema adentro | escudo girasol, con la huella en las semillas, y una lanza que es tutor de enredadera | escopeta que termina en regadera |

Del diseño de vóxeles quedan el rosado, el pelo crema y el bastón con piedra verde y colgantes rojos. **Rarezas:** las mismas reglas que él. Cambian también los copihues (en la legendaria son blancos, el más raro) y los pétalos del girasol.

Sin dibujar: el rifle y las dos pistolas del Rastreador, y los adornos que solo trae la rareza.

## Lo que costó

- Pelo muy claro: parecía shih tzu. La raíz va en D4 aclarada un 28 % hacia la punta; más oscura, a distancia de juego se ve como alcachofa.
- La luz del suelo tiñe el pelo claro: con pasto verde rebotando se veía enferma. El rebote va cálido (`suelo` en `jardin.luces`).
- Cuello y trompa: los belfos necesitan una sección final de 1 cm, o quedan dos discos planos bajo la nariz.
- Triste y enojada se confunden con el párpado caído: para la pena, la punta de adentro de la ceja sube (`gesto=dict(pena=1)`).
- Tinta sobre un paño: en un material aparte (`Tinta`) que no entra al horneado; si no, cada cruz deja un cuadro oscuro.

## Cuando se haga completa

- La falda de pétalos, la hoja de nalca, el mapa y la cola necesitan huesos propios. La cola va siempre a su izquierda: revisar que no se meta en la nalca, en la reja ni en el mapa al correr.
- El abejorro es una pieza con vida propia: tiene que volar y volver, no ir pegado.
- El borde de los pétalos de afuera pasa cerca del cayado: mirar el golpe básico.

Todo se dibuja sin Godot, desde `herramientas/golden_retriever_hembra_boceto/` (ver su LEEME). Usa los ayudantes de él a través de `copia()`: nada de esto cambia sus archivos.
