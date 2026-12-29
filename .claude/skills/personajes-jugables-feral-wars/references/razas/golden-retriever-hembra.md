# Golden Retriever hembra, corazón de primavera

La sanadora de los perros. Estado al 29-dic-2026: **completa y apagada**, en la rama `golden-retriever-hembra` (sale de `main` 8b0e628). wAr aprobó el diseño sin cambios («Hazla completa»). Tiene sus tres clases, 126 animaciones, las 45 habilidades, sus golpes de lejos y 78 sonidos propios. Probada en Godot 4.7.2; falta celular, dos personas, en línea y que alguien oiga los sonidos. Prenderla y ponerla en `main` espera el sí de wAr.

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

**Las tres armas del Rastreador** son de jardín: la escopeta termina en regadera; el rifle es un rociador antiguo de bronce con un caleidoscopio de mira y la boca de copihue; las dos pistolas llevan de tambor una cápsula de amapola con semillas y en la mira vive una chinita. Dispara semillas con agua: salta el sobre vacío, y donde yerra sale una flor. **Adornos que solo trae la rareza** (`_adornos.py`): flores de amatista en la épica y alas de pétalos en la legendaria.

## Sus habilidades

Las reglas y las medidas son las de siempre (`habilidades.json`); cambia lo que se ve. La idea madre: **entierra algo, se le olvida, y sale una flor**.

- **Chamán:** el tótem es un copihue de campana; la curación al amigo, pétalos soplados; el río lo sube un salmón; la lluvia sale de una regadera que cargan dos abejorros; las espinas son quiscos con la flor de sombrero; lo que muerde son «perritos» (la flor); la furia es el hueso más grande que enterró.
- **Guardián:** todo es huerta. El escudo es el girasol, las esposas una cadena de margaritas, la bandera un palo de mayo, y al que se porta mal lo planta en un macetero («¡Sentado!»).
- **Rastreador:** se equivoca de sobre (eran ajíes), pesca con la red, sopla un diente de león en la cara y manda al abejorro a ver.

## Lo que costó

- Pelo muy claro: parecía shih tzu. La raíz va en D4 aclarada un 28 % hacia la punta; más oscura, a distancia de juego se ve como alcachofa.
- La luz del suelo tiñe el pelo claro: con pasto verde rebotando se veía enferma. El rebote va cálido (`suelo` en `jardin.luces`).
- Cuello y trompa: los belfos necesitan una sección final de 1 cm, o quedan dos discos planos bajo la nariz.
- Triste y enojada se confunden con el párpado caído: para la pena, la punta de adentro de la ceja sube (`gesto=dict(pena=1)`).
- Tinta sobre un paño: en un material aparte (`Tinta`) que no entra al horneado; si no, cada cruz deja un cuadro oscuro.

## Archivos, en el orden en que se corren

`golden_retriever_hembra_vivo.py` (cuerpo) + `_ropa.py` + `_adornos.py` → `_huesos.py` → `_clips.py`, `_pelea.py`, `_gestos.py`, `_guardian.py`, `_rastreador.py` → `_despeja.py` (busca choques y guarda cuánto correr cada cosa en su .json) → `_juego.py --horno=/tmp/gh.pkl` (modelo.glb, guardian.glb, rastreador.glb, datos.json y ojos.glb) → `_efectos.py` (efectos.glb) → `godot --headless --import` → `_retrato.py`. Aparte, `_sonidos.py` (gh_*.ogg). `_copias.py` trae los ayudantes de él sin tocarle nada.

El horno guarda las animaciones ya calculadas: borrarlo cuando cambia un movimiento. Con el horno al día, exportar toma dos minutos; sin él, unos doce.

En el juego: su fila en `PROPIO`, `CON_HEMBRA` y `portes` de `personaje_vivo.gd`, `recetas_golden_hembra.gd` (Chamán) y `recetas_golden_hembra_clases.gd` (Guardián, Rastreador, su golpe de lejos, los estados que pone y su carga). Prueba: `pruebas/golden_retriever_hembra.tscn` con `CLASE=` y `MODO=`. Videos y láminas: `herramientas/golden_retriever_hembra_pelicula/` (ver su LEEME).

**Para prenderla:** sacar `"perro_golden_retriever_hembra"` de `static var apagadas`, en `juego3d/jugador/personaje_vivo.gd`. **Para apagarla**, ponerlo de nuevo.

## Lo aprendido al meterla al juego

- **Lo que brilla no se pinta.** Un material que emite (alfa bajo .55) toma el color de su luz: los pétalos del copihue salían casi negros y el girasol, azul. En el juego van opacos (`color_final` en `_juego.py`, `sin_luz` en `_efectos.py`).
- **Un tono que mezcla dos familias no cambia con la rareza.** Las sombras del vestido (rosado con copihue) quedaban rojas adentro de una falda morada. `roles()` las cuenta como rosado. Para encontrarlos: listar los colores que no caen en ninguna familia y cuánta superficie cubren.
- **Pies descalzos:** al bajar triángulos, `zapatos` sin zapatos es la pata entera con sus uñas. Con la cuenta de una bota queda hecha tiras: 4200, 1500 y 300.
- **Una pieza sin peso en la malla de lejos** (las uñas) deja la ranura vacía y el armado se cae: darle algo.
- **El tinte del traje** (`traje` en `personaje_vivo.gd`) era para la hembra que se viste con la ropa de otra; la que trae sus clases no lo lleva.
- **Un hueso de pie, quieto y gigante se lee como otra cosa.** Cae dando vueltas y queda acostado sobre la flor. Mirar la silueta de cada efecto como si uno no supiera qué es.
- **Una flor chica agrandada son cinco cartones.** Para una grande, partir de la grande y achicarla.
- **Una hoja de pocos triángulos se ve de cartón.** La nalca de Piel de roble salía cortada recta arriba. Con sus lóbulos, sus dientes y sus nervios rosados (la misma receta de su capa, 1350 triángulos) se reconoce de una mirada.
- **Dos bichos lado a lado parecen uno solo de costado.** Los abejorros de la regadera van uno adelante y otro atrás.
- **«!» y otros signos sobre la cabeza:** la altura depende del casco. Con el sombrero de lluvia iba adentro del ala.
- **La mano que suelta el bastón** lleva `dosm=0`; si no, el corrector de choques la vuelve a pegar.

El boceto se dibuja sin Godot, desde `herramientas/golden_retriever_hembra_boceto/` (ver su LEEME). Usa los ayudantes de él a través de `copia()`: nada de esto cambia sus archivos.
