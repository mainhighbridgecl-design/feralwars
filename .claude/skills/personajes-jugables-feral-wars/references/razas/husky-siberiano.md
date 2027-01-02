# Husky siberiano macho, corazón de aurora

El ninja más callado del norte, hasta que abre la boca. Estado al 31-dic-2026: **completo con el cuerpo nuevo y prendido en `main`**, con el sí de wAr («Ponlo en main»). La hembra sigue de vóxeles: nadie la ha pedido.

- **La primera versión** (commit `4afb309b`, 2,05 bloques) quedó completa y probada. Al verla, wAr dijo que lo encontraba «muy chico, como muy flaco», que «Husky es un perro bien grande», y lo pidió «más grande, más fuerte», «entre fuerte y esbelto». Del cuerpo nuevo dijo «Hace ese husky».
- **Sus 167 animaciones siguen escritas para el cuerpo de la primera versión** y pasan solas al de ahora: ver «Dos esqueletos», más abajo. Una animación nueva se escribe igual que las que hay.

## Quién es

**Su secreto: no sabe guardar secretos.** De día se los aguanta como puede (se le inflan los cachetes, se le dobla la oreja izquierda, se tapa el hocico con las dos patas). De noche, cuando cree que nadie lo oye, se los aúlla al cielo, y el cielo se enciende: la aurora son sus secretos. La máscara no es para esconderse, es para acordarse de no hablar: abajo en calma, arriba para pelear.

Antes tiraba un trineo. **Todo lo que lleva salió de ese trineo**, y la cuerda roja está en las tres clases.

## Cómo se reconoce de lejos

- 2,5 bloques hasta la punta de las orejas (la primera versión, 2,05; Golden 2,1; Maine Coon 2,3). En el boceto mide 2,714; `ESCALA` (`_vivo.py`) lo deja en 1,714 y `portes` (`personaje_vivo.gd`), en 2,5. Así todo lo que el juego multiplica por el porte creció solo.
- Espalda ancha, pecho hondo, cintura fina y patas largas, con la cabeza del mismo porte que antes: lo que creció es el cuerpo. La espalda, los brazos por fuera y el antifaz son casi negros; el pecho, el hocico y las patas, blancos.
- Cara blanca en forma de corazón, con el pico gris en la frente. Un ojo miel (su derecha) y uno celeste (su izquierda); los seis ojos de la lista respetan los dos colores.
- Nariz grande y negra con la raya rosada, la «nariz de nieve». Orejas paradas. Un colmillo que se le asoma.
- La cola sale baja, barre hacia su izquierda y remata en alto: con ella borra sus huellas y no le tapa la espalda.

## Sus tres clases

| Ranura | Ninja (la suya) | Brujo | Berserker |
|---|---|---|---|
| Casco | cinta roja con placa de acero y un copo grabado; la máscara va aparte | capucha de punta caída con una estrella colgando | casco de hierro abollado; el copete se le congeló y es una cresta de hielo |
| Armadura | chaqueta acolchada sin mangas, con el pelo del pecho saliéndose por el escote y su copo en la espalda; bufanda tejida, una sola hombrera de láminas, vendas en las muñecas; la vaina cruzada y **Don Tronco**, su doble, al cinto | manto de piel gris sobre los hombros, abrigo sin mangas y abierto adelante, con la aurora en el ruedo y la constelación del trineo atrás; brazales de aurora | arnés de tiro en cruz, manto cosido con el pelo que botó, hombrera con carámbanos |
| Pantalones | faja con nudo, faldones, frasco-sapo con el veneno, cascabeles amordazados, copos de repuesto, cuerda y kunai | cinto con frasquitos (uno de pulgas), cuaderno con candado, hueso fantasma | cinturón con argolla y la cuerda cortada, tiras de cuero, parches |
| Zapatos | botitas de perro de trineo con el dedo aparte | botas de fieltro con una estrella | grampones, con los dedos afuera |
| Arma | ninjatō de hoja helada; shuriken = copo de nieve de acero con veneno en las puntas | un patín del trineo; del gancho cuelga el frasco donde guarda los secretos | dos hachas: los dos frenos del trineo, con filo de hielo |

**Rarezas:** normal apagada; superior, la de siempre (Ninja azul noche y rojo, Brujo petróleo, Berserker azul acero); épica, morado y oro; legendaria, la noche con estrellas, bordes de aurora y una cinta de luz que lo sigue por detrás.

## Sus habilidades

Las reglas y las medidas son las de siempre (`habilidades.json`); cambia lo que se ve. La idea madre: **la aurora son sus secretos, y todo lo demás salió del trineo**.

- **Ninja, dos golpes de siempre:** si el rival está lejos tira copos de acero (`Lanza1`, `Lanza2`; el veneno se cuenta en sapitos sobre el rival); de cerca, el ninjatō. El Kawarimi deja a Don Tronco, que explota. Los clones son él mismo (su malla de lejos, posada con sus propias animaciones), hechos de noche; el último se queda presumiendo.
- **Brujo:** no lanza maldiciones, se le escapan secretos, que son gotas con cara. El Vacío es el hoyo en el hielo donde los entierra; el Aullido y la Manada son los que tiraban el trineo con él.
- **Berserker:** nunca aprendió a frenar. Hielo que revienta, una mordida de hielo (Ejecutar), las planchas del freno de escudo (Aguante de hierro) y el trineo que lo persigue (Imparable).
- **Sin cubitos:** `recetas_husky_clases.gd` dibuja también lo que salta del golpe (`impacto`) y los diez estados que pone (`pone_estado`); `lanzador.gd` y `estados.gd` le preguntan antes de dibujar los de siempre.

## Lo que resuelve en el cuerpo

- **Don Tronco** va al cinto y se guarda con capa o mochila, junto con su cuerda (`CuerdaT`): se metía en ellas. La vaina se corre 10 cm para atrás con capa, y con mochila también se guarda (`espalda` en su fila de `PROPIO`).
- **El arma de la mano izquierda** (la daga de los accesorios): `izquierda` en su fila de `PROPIO` dice en qué mano va. De Ninja reemplaza al copo que tiene en la mano; de Brujo va en la mano libre; de Berserker no se dibuja, porque ya lleva dos hachas. En los demás personajes con esqueleto sale en la mano del arma principal: es de antes y sigue sin arreglar.
- **Envainar:** la mano acompaña a la espada hasta la vaina (`_huesos.envaina` y `acompana`); suelta de golpe parecía que volaba sola.
- La cinta de aurora de la legendaria va por detrás y se abre como un arco, para no tapar la cámara del juego.

## Dos esqueletos

Al cambiar el cuerpo no se reescribieron las 167 animaciones: `husky_siberiano_traduce.py` las pasa.

- **El viejo** (`husky_siberiano_antes.json`: dónde nacía cada pieza en la primera versión) hace la postura tal como se escribió. De ahí se mira qué toca cada mano: la cara, el pecho, un muslo, el suelo, Don Tronco, la otra mano o nada.
- **El nuevo** toca lo mismo en su propio cuerpo. Los pasos crecen con `KZ`, las armas con `KB` y los efectos con `KE`; los puntos de cada efecto pasan por `e.pasa`.
- **`acuesta`** lo apoya cuando cae o duerme de lado: con hombros más anchos se hundía en el piso. Sube la cadera, ladea el pecho y baja la cabeza.
- **Ningún arma se entierra** más que lo que dice `HONDO` (las que clava a propósito): el báculo resbala por la mano y la espada o las hachas suben con ella.
- Los agarres (`E_` en `_clips.py`) se escriben con las medidas del viejo; `E_['nuevo']` es el de ahora.

## Que en los videos y en los dibujos se note el porte

- Las cámaras van más cerca, más abajo y mirando más arriba que con los otros. Alejarlas para que cupiera entero lo achicaba, y wAr ya lo había encontrado chico.
- Para compararlo con otros personajes, la cámara va lejos y con lente larga (`hs_vecinos`: 9,2 bloques y 24 grados). De cerca y de costado, el que queda adelante se ve más grande aunque mida menos.
- El retrato del Berserker es más ancho (356) que los otros dos (300): con las hachas abiertas, el ancho lo achicaba.

## Archivos, en el orden en que se corren

`husky_siberiano.py` + `_ropa.py` + `_vivo.py` + `_adornos.py` (cuerpo) → `_huesos.py` + `_traduce.py` → `_clips.py`, `_pelea.py`, `_gestos.py`, `_brujo.py`, `_berserker.py` → `_despeja.py` (busca choques; su .json) → `al_juego.py hornear husky_siberiano_vivo /tmp/husky.pkl` → `_juego.py --horno=/tmp/husky.pkl` (modelo.glb, brujo.glb, berserker.glb, datos.json y ojos.glb) → `_efectos.py` (efectos.glb; va después, porque los clones salen de la malla de lejos de modelo.glb) → `godot --headless --import` → `_retrato.py`. Aparte, `_sonidos.py` (hs_*.ogg). `_copias.py` trae los ayudantes de los Golden sin tocarles nada.

Si cambian las piezas del cuerpo, borrar también `/tmp/husky.pkl.ve.npy` (las caras a la vista).

En el juego: su fila en `PROPIO`, `RAZAS` y `portes` de `personaje_vivo.gd`, `recetas_husky.gd` (Ninja y las piezas) y `recetas_husky_clases.gd` (Brujo, Berserker, impactos y estados). Prueba: `pruebas/husky_siberiano.tscn` con `CLASE=brujo` o `berserker`. Videos y láminas: `herramientas/husky_siberiano_pelicula/` (ver su LEEME).

**Para apagarlo**, si algo sale mal: poner `"perro_husky_siberiano"` en `static var apagadas`, en `juego3d/jugador/personaje_vivo.gd`. Vuelve a sus cuadros de vóxeles, con sus tres clases.

## Aprendido al meterlo al juego

- El humo facetado y opaco parece piedra, y el veneno, brócoli. `bocanada.gdshader` deshace los bordes y guarda un poco de luz adentro, para que de noche no se ponga negro.
- Un ser de luz de un solo color se ve plano como una calcomanía: se le da un degradé a lo largo y su sombra por cara (`tine`, en `_efectos.py`).
- Las sombras simplificadas desde el horno salían rotas; sacarlas de la malla de lejos ya vestida las dejó iguales a él.
- Al clasificar los colores por rareza, el pelo blanco y la aurora parecían ribetes de oro: `roles()` descarta lo que en las otras rarezas casi no cambia.
- El juego no anima al que la cámara no ve: en una prueba, lo que se mide tiene que estar en cuadro.

## Aprendido en el boceto

- Las patillas y todo pelo pegado se miden sobre la cabeza limpia, antes de poner la pelusa; si no, crecen como tentáculos.
- La boca cerrada se lee mejor si la línea sale de abajo de la nariz y sube por fuera del labio.
- Un personaje blanco necesita el fondo más oscuro que él: nieve al 43 % y cielo de noche.
- Los ojos del Maine Coon viven en `ojos.glb`: `vecino.py` se los pone con la misma postura para las fotos de comparación.

## Aprendido al rediseñarlo

- **Que se vea grande no es subir la escala.** Se nota en las proporciones: la cabeza del mismo porte con el cuerpo más ancho y más largo, la espalda en triángulo, los antebrazos gruesos y las patas largas. Agrandado parejo, se veía un cachorro grande.
- La ropa que tapa los hombros lo achica: sin mangas, con los brazos de su propio pelo, se ve fuerte antes de leer la talla.
- Mirarlo siempre con la cámara del juego (a 3 bloques y por la espalda; tomas `j_antes` y `j_ahora` de `tomas.py`). Lo que cuelga de la espalda y la cola en alto se comen los hombros: Don Tronco bajó al cinto y la cola sale baja.
- Al engordar el cuerpo, lo chico que cuelga queda hundido en la ropa (los frasquitos del Brujo, la nieve de las botas): revisar cada adorno de cerca, y no solo el muñeco entero.

## Aprendido al animar el cuerpo nuevo

- Engordar un cuerpo ya animado no pide animarlo de nuevo: basta saber qué tocaba cada mano y hacer que toque lo mismo.
- Con el brazo más grueso, el codo doblado dejaba ver la piel lisa de adentro: lleva una tapa de mechones que de brazo estirado queda escondida.
- Medir lo más bajo de cada pieza en cada cuadro encuentra en un minuto lo que se hunde en el piso; a ojo, desde la cámara del juego, no se ve.
