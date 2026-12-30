# Gato negro (ladrón con dagas), él y ella: cómo se hizo

El primero que pelea con dos armas, una en cada mano. Estado al 29-dic-2026: modelo, 61 animaciones, 15 habilidades, 36 sonidos cada uno, retratos y colores para elegir. En `main` y prendidos desde el 29-dic-2026, con el sí de Rober. De Monje, desde el 30-dic-2026 (ver «De Monje»). De Mago sigue de vóxeles.

## Qué es

- Personaje jugable, sin adjetivo ni personalidad inventada. Id `gato_negro` (modelos `gato_gato_negro` y `gato_gato_negro_hembra`). En `habilidades.py` se llama Bombay; Rober le dice gato negro.
- Él: capucha azul noche con punta, bufanda roja, media capa con una luna, plumas de cuervo y dos dagas curvas. Ella: capucha y pétalos ciruela, capa con luna y dos dagas rectas.
- En el cinto lleva a la vista lo que usa en sus trucos: pimienta, bombas de humo, cascabel y cuchillos. Nada aparece de la nada.
- Sin equipo no lleva nada. Porte: él 1,90 bloques y ella 1,80.

## Archivos (herramientas/)

| Archivo | Qué hace |
|---|---|
| `negro_cuerpo.py` | medidas, negro que se lee, rayas fantasma, cresta del lomo |
| `negro_ropa.py` | la ropa de los dos, las dagas y sus vainas |
| `negro_vivo.py` | ranuras, rarezas, efectos de emoción, formas para elegir |
| `negro_huesos.py` | esqueleto, dos dagas que cambian de agarre, giran, se sueltan y se guardan |
| `negro_clips.py`, `negro_pelea.py`, `negro_gestos.py` | las 61 animaciones; `SALE` dice cuándo pega cada una |
| `negro_trucos.py`, `negro_siluetas.py` | los efectos de las 15 habilidades y las tres sombras |
| `negro_sonidos.py` | 36 sonidos por personaje y `SUENA`, cuándo entra cada uno |
| `negro_choques.py` | busca dagas, manos, vainas y suelo cruzados |
| `negro_tonos.py`, `negro_juego.py` | colores para elegir; modelo.glb, efectos.glb y datos.json |
| `negro_pelicula/` | tejados de noche, escenas, música, montaje, láminas y retrato |

Van encima de los `mau_*.py` y los `esfinge*.py`: hacen falta en la misma carpeta.

## Un gato negro que se vea

- Negro parejo es una mancha sin forma. La base es azul noche (él) o ciruela (ella), con la raíz del mechón casi negra y la punta clara. Hocico, manos y pies van un punto más claros: así se leen los golpes de lejos.
- Las rayas son negro sobre casi negro, en espalda y costados. En pecho y panza, nada.
- El mechón es el del Maine Coon, un 15 % más grande que el del Mau.
- Al elegir otro pelo, el tono «claro» es el que manda: con la mitad de las caras en sombra, el tono medio queda muy oscuro. Los tonos se eligen mirando, no por el nombre.
- La piel se separa en pelo y raya por la claridad (`CORTE = .045`), y los mechones por su tipo (`MK`).

## Dos dagas: lo que hay que saber

- El golpe básico de dos armas pega **dos veces**: a los .18 y .62 de su duración. Con .80 s son 0,145 s (derecha) y 0,496 s (izquierda). Las habilidades pegan a los 0,20 s.
- La derecha va con el filo hacia adelante y la izquierda al revés (`inv=(0, 1)`). Con las dos iguales parecía que llevaba palos.
- Para las emociones guarda las dagas en las vainas y después las saca con una vuelta (`gesto`, `media`). La daga guardada va pegada a la vaina, no a la mano.
- Las vainas atraviesan el suelo al sentarse o acostarse: se inclinan solas cerca del piso (`RV`).
- Tirar una daga de una mano a la otra: la daga queda en una posición del mundo (`sueD`, `sueI`), no de la mano.

## Efectos

- **Humo:** muchas bolas chicas con sombra fuerte parecían uvas o piedras. Sirve una bola grande con seis chicas encima, redondas, con luz propia y poco contraste, y unas cuantas que suben y se deshacen.
- **Sombras:** la silueta sale del modelo mismo en tres posturas, pasada por vóxeles y suavizada. `simplify_sloppy` dejaba terrones. Los ojos van aparte, grandes y adelantados, o no se ven.
- **Hacerse invisible:** el cuerpo se deshace desde los pies y quedan los ojos. En la película lo hace `velado()`.
- Una figura dorada con luz propia se quema y pierde la forma: el trébol va con color y sombra, y el brillo solo en el tajo.
- Un haz de luz ancho se ve como una caja. Mejor sin él.

## Errores que costaron tiempo

- Los tonos del cuero no cambiaban porque `mau_ropa.materiales` los vuelve a poner: hay que fijarlos después.
- `estudio` se llama igual en cada película: la carpeta propia tiene que ir primera en `sys.path`.
- Los Maine Coon llevan los ojos en `ojos.glb`: sin cargarlo salen con las cuencas vacías (`con_ojos`).

## En el juego

- `PROPIO` en `personaje_vivo.gd`: `cadenas` con los huesos `DagaD` y `DagaI`, `tajos` (cada ataque básico dibuja los suyos, sin la estela de siempre) y `se_borra`. `del_cinto` acepta varias gracias separadas por un espacio.
- `datos.json`, «filos»: dónde está la punta de cada daga, en las medidas de su hueso. La saca `negro_juego.py` del modelo ya escrito. En el juego, `vivo.filo("D")`.
- `clavado` son todos los gestos donde las dagas no están en la mano (vainas, suelo, aire): así, si lo cortan, vuelven a la mano sin barrer el cuerpo.
- `juego3d/habilidades/recetas_negro.gd` es `negro_trucos.py` pasado al juego. Las que pegan a varios esperan el aviso `al_golpe` para dibujar cada impacto donde de verdad entró el daño: en Danza de cuchillas el juego elige a quién le toca, y la sombra aparece ahí.
- Paso sombrío y Emboscada: `ctx["t_mov"]` dice en qué segundo lo mueve el juego, y es el mismo en que sale de la sombra.
- **Invisible:** no se esconde el modelo. `borrado` (lo dice `contar_a`) lo pasa a otro sombreador, que es `personaje.gdshader` con unas líneas más al final (`VELO`). Se arma solo la primera vez, así que un cambio en `personaje.gdshader` le llega igual. Solo se usa mientras está invisible, porque la transparencia le cuesta al celular. El compañero ve lo mismo; el del otro bando, nada.
- **Humo:** con la luz del juego las bolas volvieron a parecer piedras. `humo_suave.gdshader` les da a todas casi la misma luz. Aclararles el borde las convertía en burbujas de jabón.
- Las sombras de Mil sombras las mueve `Lanzador._invocar`, que las junta: el dibujo las abre medio bloque alrededor del otro.
- Prueba: `pruebas/gato_negro.tscn` y `gato_negro_hembra.tscn`. `DISPAROS=/carpeta CUALES="invisible"` saca fotos. El juego cuenta las mejoras con el reloj de verdad y las pruebas corren más rápido: hay que apagar la invisibilidad a mano.
- **Dientes:** Rober los vio fuera de la boca. Los del Esfinge, en este hocico, quedaban delante del labio. `negro_dientes.py` los pone detrás, y los colmillos salen solo cuando abre la boca o gruñe, no más largos que lo que se abre. Vale para cualquier clase nueva: el cuerpo ya los trae, y a los gestos ya escritos (`monje.glb`) se les pasa esa herramienta. Mirar siempre la boca cerrada de cerca, de frente y de lado. La boca «Colmillos» del creador los sigue mostrando, porque es a elección.

## De Monje

La segunda clase del mismo cuerpo, con ropa, golpes y sonidos propios. En `main` desde el 30-dic-2026, con el sí de Rober.

- **Él:** túnica naranja, manto granate con las fases de la luna, collar de cuentas y guanteletes con cara de gato. **Ella:** túnica rosada y jade, hombros de pétalos, dos moños de seda y una medialuna en cada puño. Con equipo legendario llevan un aro de luz en la espalda. Sin equipo, nada.
- **Archivos del juego:** `monje.glb` (ropa y animaciones `_m`, con los mismos huesos y en el mismo orden que `modelo.glb`), `monje.json` (se suma sobre `datos.json`) y `efectos_monje.glb`, que comparten los dos. El cuerpo y la cabeza salen de `modelo.glb`.
- **Herramientas:** `monje_ropa.py`, `monje_vivo.py`, `monje_clips.py`, `monje_trucos.py`, `monje_sonidos.py`, `monje_juego.py` (escribe los archivos del juego), `monje_choques.py` y `monje_pelicula/`.
- **En el juego:** `NEGRO_MONJE` en `personaje_vivo.gd`, dentro de `clases`, y las habilidades en `recetas_negro_monje.gd`. `punos` dice que pelea con las manos: cuenta como armado y el golpe sale de la palma. `siempre` hace que use sus gestos aunque no tenga arma.
- **Tiempos:** las habilidades de golpe esperan 0,2 s antes del daño. La Explosión de chi revienta a los 0,60 s y la Patada voladora la levanta el juego 1,6 bloques: el gesto no tiene que subir también.
- **Colores de los efectos:** lo que es de bulto (dragón, puños, zarpas) va en `DE_BULTO`. Si no, con la luz del juego se ve de un color plano y oscuro.
- **Prueba:** `CLASE=monje` con `pruebas/gato_negro.tscn` y `gato_negro_hembra.tscn`.
- `arte3d/clases/indice.json` conserva su entrada de vóxeles, como el Golden Retriever: `Razas.es_vivo` mira primero si la raza trae esa clase.

## Falta

- Verlo en un celular y con el servidor de verdad. Los sonidos se midieron, pero nadie los escuchó.
- Mago: necesita su ropa, su arma, sus golpes y sus 15 habilidades sobre este mismo cuerpo. Mientras tanto, de esa clase sale de vóxeles.
