# Mastín tibetano, corazón de montaña

El primer perro de este estilo, y la segunda raza que pasa por todo el camino. Estado al 28-dic-2026: **diseño aprobado** («Apruebo este diseño, pero cambia la cola…»), modelo, 60 animaciones, 15 habilidades, sonidos y retrato terminados, en `main` y **prendido** desde ese día, con el sí para él y para el Paladín. Es el macho (la hembra sigue de vóxeles) y solo de Paladín: **de berserker o de chamán también sigue de vóxeles**, porque en el modelo nuevo le faltan las dos hachas, el tótem, su ropa y los gestos de esas 30 habilidades (`Razas.es_vivo`). Su clase se llama **Paladín** desde ese día (antes Tanque) y tiene habilidades nuevas.

**Para apagarlo**, si algo sale mal: poner `"perro_mastin_tibetano"` en `static var apagadas`, en `juego3d/jugador/personaje_vivo.gd`. Vuelve a sus cuadros de vóxeles y todo lo demás sigue igual. No consta que se haya probado en un celular ni con el servidor en línea.

**El Paladín no tiene interruptor.** Cambió la clase para todos los que la usan (Mastín, Rottweiler y Pastor alemán), esté o no prendido el modelo nuevo, y el servidor en línea se actualiza a la vez que el juego. Los puntos puestos en las diez que salen vuelven solos.

## Quién es

Se cree una montaña, y las montañas no se mueven. Una avalancha se llevó el refugio que cuidaba y solo quedó en pie la puerta: desde entonces es su escudo, y donde la planta, hay casa. En público tiene cara de piedra y la cola lo delata; de noche duerme abrazado al farol de su casa.

| Ranura | Qué lleva |
|---|---|
| Casco | La cumbre nevada. Los cachorros lo escalaban para jugar, y el primero que llegó arriba le clavó una banderita |
| Armadura | Peto con la pata y una montaña de almohadilla; una cordillera nevada en el hombro izquierdo y una copa lisa en el derecho; collar de lana roja; la frazada del refugio de capa, con la montaña, el sol y la casita bordados |
| Pantalones | Faldones hechos con tejas del techo cosidas con lana, la llave de la casa y una bolsa con un hueso |
| Zapatos | Grebas forradas en lana cruda. Los dedos quedan afuera |
| Arma | La puerta: por delante acero, mirilla y una aldaba con su cara; por detrás, las tablas, las marcas de cuánto crecían los cachorros y el farol colgado. La maza era el mazo de la campana |

Mide 2,30 bloques hasta el pelo (con casco, más), igual que el Maine Coon y bastante más ancho. La maza va en su derecha y la puerta en su izquierda.

## Lo que pidió el usuario, con sus palabras

- **28-dic, 01:13:** «Tienes que hacerlo con el mismo nivel de detalle que tiene el Maine Coon… y también hacerlo sin armadura para afinar mejor los diseños». Tenía razón: vestido se disimulaba. **Desnudo primero, y siempre al lado del Maine Coon del juego a la misma escala.**
- **28-dic, 02:17:** «cambia la cola, que sea más similar a la cola real de un mastín tibetano porque pareciera la cola de un gato… la cola atraviesa la capa».
- **28-dic, 04:16:** «Para el mastín tibetano ocupa los ojos de botón», los mismos que se están haciendo para el Golden Retriever. De esos dijo: «son los ojos más bonitos que hay». Nace con los grandes (Globo) y al personalizarlo se elige entre los seis de los perros.
- **28-dic, 08:52:** «Quiero que las habilidades del mastín tibetano sean las habilidades del paladín del Ragnarok… quiero que las tres ramas sean las ramas del paladín… y obviamente ataque nuevo. ¿Qué me propones?». Le propuse las tres ramas de abajo y contestó «Si dale».

## La cola y la capa

- La de la raza nace alta, da **una sola vuelta floja** sobre el lomo y cae hacia un lado, con un penacho larguísimo: oscuro por fuera y dorado por dentro. Un tubo peludo que ondula se lee como cola de gato.
- La capa lleva un **tajo** por donde sale la cola, y debajo un botón que la sujeta. Así no se cruzan nunca, y de paso se ve el dibujo a los dos lados.
- Corriendo, la capa se levanta con la cola: por eso el tajo parte arriba, a la altura de la cadera.

## Los ojos de botón

Los suyos (Globo) los hace `mastin_tibetano_ojos.py`: una cúpula negra con canto, un brillo grande, dos chicos y un reflejo café abajo. Los otros cinco para elegir los suma `ojos_al_juego.py` (ver [personalizar](../personalizar.md)). `ESTILO`, en `mastin_tibetano.py`, dice cuál lleva el boceto; con `'miel'` vuelven los del primero.

- **Sobre un pelaje oscuro, el negro se pierde.** Se despega con un borde canela en el párpado y una bolsita color fuego por debajo. De lejos lleva un aro canela alrededor.
- **Sin pupila, hablan otras cosas:** el párpado corta derecho y se inclina con el ceño, el brillo grande se agranda cuando se enternece y se achica a un puntito del susto (sigue siendo la pieza `PupilaG`: el juego no se enteró del cambio), y el botón crece un poco cuando abre mucho los ojos.
- **El párpado tiene que ser redondo hasta los 67°** desde su borde. Si se angosta antes, al cerrarse lo negro asoma por arriba.
- **Cerrados** hay dos piezas aparte, `Feliz` (^ ^) y `Sueno` (u u), con la línea bien gorda: es lo único que queda del ojo. Van en `.002` de tamaño y alguien tiene que mostrarlas: durante todo el primer horneado `feliz` cerraba los párpados pero nadie prendía la pieza, y se reía sin ojos.
- Los brillos son diminutos: al aligerar la malla quedaban de tres puntas. Llevan su propio peso (`PESO_OJOS` en `mastin_tibetano_juego.py`).
- Mirarlos siempre con siete caras: tranquilo, risa, enojo, susto, pena, cariño y dormido.

## Un arma grande: la puerta

- **Quieto la deja plantada** a su izquierda y apoya el brazo encima. En la mano lo tapaba entero. Lo mismo la maza: la cabeza en el suelo y la mano en el mango.
- Los gestos en que la puerta está plantada y no en la mano van en `clavado` (en `PROPIO`, `personaje_vivo.gd`), y `apoya` (en `datos.json`) dice cuánto descansa cada mano. **Sin arma, esas manos quedarían en el aire:** `_soltar_brazos()` cuelga el brazo.
- **Al pasar de quieto a pelea la maza cruzaba el pecho** (14 centésimas de bloque). Ahora da la vuelta por afuera: `rodea` en `PROPIO` y `_por_afuera()`. Cualquier arma que cambie de lado entre dos posturas necesita lo mismo.
- `mastin_tibetano_despeja.py` saca la maza y la puerta de adentro del cuerpo cuadro por cuadro. La puerta gira sobre su correa, además de moverse. Entero demora 10 minutos; `Clip,Clip` corre solo esos.
- **Para dejar o tomar la puerta plantada, primero la mano y después la puerta.** Si las dos cosas pasan a la vez, la puerta cruza por delante de la cara: un cuadro con la mano ya en el asa y la puerta todavía en el suelo, y recién en el siguiente se levanta.
- **La maza vuelve a la guardia de costado,** con la cabeza hacia afuera y el antebrazo hacia adelante. Si el mango y el antebrazo van para el mismo lado, el mango entra en el brazo.
- **En las fotos, la puerta lo tapa.** Los golpes con la maza se filman desde el lado de la maza; los de la puerta, desde el de la puerta. Lo que hace para su grupo, de frente.

## Sus habilidades: el Paladín

Tres ramas, con la idea de las del paladín clásico y cosas suyas: la puerta, el farol, la cuerda y la voz. Nada se llama ni se ve como en otro juego. La rama de lanza quedó afuera porque es del Guardián (Pastor alemán).

| Escudo | Gran Cruz | Devoción |
|---|---|---|
| **Portazo:** la puerta hecha luz, un paso más adelante | **Mazazo en cruz:** de arriba abajo y de lado; queda la cruz en el aire | **Provocar:** tres portazos y una flecha roja sobre cada enemigo |
| **Puerta voladora:** la lanza acostada, pega de ida y de vuelta | **Luz del farol:** lo descuelga con la maza y cura al que esté peor | **Cordada:** ata a cuatro con la cuerda; la mitad de lo que les peguen lo recibe él |
| **Echar la tranca:** la cruza en la puerta; 3 de cada 10 golpes no entran | **Pisotón de luz:** golpea y empuja a todos alrededor | **Refugio:** de su puerta se abren otras de luz; lo que viene de lejos pega 40 % menos |
| **Aldabazo:** la cara de oro devuelve el golpe al que pega de cerca | **Gran cruz:** se arrodilla detrás de la puerta, la luz sale por la mirilla y dibuja una cruz que late cuatro veces. Cuesta vida | **Sacrificio:** cambia su vida por golpes más fuertes |
| **Cinco portazos** (definitiva) | **Cae la cumbre** (definitiva): la de su casco, hecha luz, persigue al que eligió | **Canto de la montaña** (definitiva): cada 1,5 s, una bendición a los suyos y una maldición a los demás |
| Pasiva, **Puerta maciza:** su defensa suma a los golpes con la puerta | Pasiva, **Fe:** más vida, y ventaja contra la Oscuridad | Pasiva, **Inamovible** |

- **Dónde está cada cosa:** los números y textos en `herramientas/paladin_datos.py`; lo que hace cada una en `juego3d/habilidades/paladin.gd`; cómo se ve, en `recetas_paladin.gd`; los gestos en `mastin_tibetano_paladin.py`; los íconos en `iconos_paladin.py`. En el servidor, los topes para jugadores están en `gatos_vs_perros.lua` (buscar «Paladín»).
- **Las diez de cuando era Tanque están guardadas:** `recetas_montana.gd` (cómo se veían) y `guardadas()` en `mastin_tibetano_pelea.py` (los gestos; se hornean con `MASTIN_GUARDADAS=1`).
- **Las recetas sirven para los tres perros de la clase.** Con esqueleto, cada cosa nace del hueso que toca; en los de vóxeles, del lugar donde estaría. Mirarlo siempre con el Rottweiler: `pruebas/paladin.tscn` con `QUIEN=perro_rottweiler` y `VER=/carpeta`.
- **Topes contra jugadores:** el Aldabazo devuelve como mucho una vez su poder por golpe; la Cordada, entre todos los atados, una vida entera suya por vez; Cae la cumbre hace el 60 %. Lo que ya es efecto de otro golpe no se bloquea ni se refleja: dos paladines se lo pasarían para siempre.
- **La puerta que vuela es la suya,** copiada de sus propias mallas en el momento (`suelta()` en `personaje_vivo.gd`), y la del brazo se esconde mientras tanto (`esconder()`).
- **Una pieza oscura hecha luz se ve café.** Las puertas de luz suben su claridad con `realce` en `espiritu.gdshader`; `pinta` dice cuánto manda el dorado, y `cuerpo`, qué tan maciza se ve.
- **Una columna de luz sobre alguien lo borra.** Para curar o bendecir, vueltas de luz que suben desde los pies (`_corona`), y se lo sigue viendo.
- **Lo que cae del cielo se mira desde abajo:** la cumbre del casco era hueca y se le veía el interior. Lleva su raíz de roca.
- **Una función que guarda un nodo que se borra solo llena la consola de errores** en Godot 4.7: guardarlo adentro de una lista.
- **Lo que un jugador tiene que leer se mira desde atrás de él,** que es donde está la cámara. La flecha acostada, desde ahí, era un punto rojo: va inclinada 53° hacia abajo.

## Lo que siente y lo que hace solo

Los gestos están en `mastin_tibetano_gestos.py`. **Se asusta** y trata de esconderse detrás de la puerta; **se enoja** a mazazos y ladra; **se ríe** como trueno; **triste**, le nieva solo a él; **baila** y se le olvida que es una montaña; **abraza** al amigo.
**Si nadie lo apura:** se sacude, roe un hueso y si lo miran silba, espía por la mirilla convencido de que no se le ve nada, se rasca, bosteza, se sienta, y se duerme abrazado al farol.

## En el juego

- 244 huesos, 60 animaciones, 24,9 MB, y 3,6 MB más con los seis ojos (`ojos.glb`). Triángulos vestido 36.300 / 14.800 / 5.000; sin nada 35.600 / 14.700 / 4.200 (los ojos, 1.700 y 760: solo se dibuja el par que lleva). Armarlo demora unos 3 ms y cada cuadro, entre 55 y 70 µs.
- `portes` 1,313 (modelado mide 1,75). Todo lo suyo va en `PROPIO` de `personaje_vivo.gd`: con eso se puede sumar otra raza sin tocar al Maine Coon.
- **De lejos los brazos, las botas y la maza se deshacían.** `bulto()` los envuelve en una sola forma de veinte caras. Sirve para cualquier pieza hecha de cien mechones o placas.
- El café del pelaje se veía morado con la luz del juego. `color_final` lo entibia apenas; con más, salía naranjo.
- Solo está hecha su clase, el Paladín. Berserker y Chamán no tienen gestos todavía. Al personalizarlo se eligen los ojos; el color del pelo, no.

## El pelo, sin nada puesto

Mismo oficio que [el pelaje del Maine Coon](../pelaje.md), con el dibujo de los mastines negro y fuego (`mastin_tibetano_pelaje.py`):

- **Lomo, brazos y muslos:** vueltas trabadas, una clara (chocolate con punta canela) y una oscura (chocolate amargo).
- **Pechera dorada** de la garganta a la panza, que se va oscureciendo hacia abajo. Sin ese degradado parecía una barba.
- **Guantes y calcetines de fuego** y «pantalones» largos y dorados por atrás. Entre el chocolate y el fuego va una vuelta de paso.
- **Melena partida al medio,** con un remolino que nunca se deja peinar, y sigue por la espalda como un manto.

Lo que lo hace él: mechón blanco sobre la oreja izquierda (le quedó de la noche de la avalancha), una muesca en la oreja derecha (dice que fue un oso; se la apretó con su propia puerta), barbita, un lunar con dos pelos en cada mejilla y una raya negra en cada dedo. Las manchas de fuego de la frente son las cejas.

## Lo que costó

- **Bigotes largos lo volvían león.** Un perro los lleva cortos y negros: cuatro por lado, de 0,10 a 0,13.
- **El casco tapaba las cejas.** El borde de adelante sube en arco para que se vean las manchas.
- **La hombrera se perdía bajo la melena.** Sobre la cordillera el pelo va más corto y peinado hacia atrás. Cualquier adorno de hombro en una raza con melena necesita lo mismo.
- **La mirada decide si es tierno o firme.** Párpado en .16 y ceño en 0, tranquilo; .32 y 9, guardián. Las comisuras caídas ya le ponen la pena.
- **Mechones en la cara, frente a la cámara, parecen tablitas pegadas.** Entre los ojos, el hocico y la oreja va la piel limpia; los mechones empiezan a 66°, detrás del ojo, cortos y pegados.
- **La oreja con flecos se perdía en la melena.** Triángulo liso y oscuro, canto claro, y el pelo largo solo en la punta.
- **Un mechón con la raíz a la vista se ve cortado con tijera.** Para esos, el perfil `RAIZ`, que nace angosto.
- **Al doblar la rodilla y el codo se abría un hueco negro.** Una vuelta de pelo que nace antes de la articulación (t = -.10) y otra que cierra el hueso de arriba (t = .99). En la muñeca, una vuelta en la mano.
- **La capa con viento de costado se enrolla como bufanda.** Para que se abra, el viento tiene que venir también de adelante.

## Archivos y comandos

En `herramientas/`: `mastin_tibetano.py` (el boceto), `_pelaje`, `_ojos`, `_vivo` (por piezas y ranuras), `_adornos` (épico y legendario), `_huesos`, `_clips`, `_pelea` (los golpes y las reacciones), `_paladin` (sus habilidades), `_gestos`, `_despeja`, `_copias` (copias privadas de lo que comparte con el Maine Coon), `_efectos`, `_sonidos`, `_juego` y `_retrato`.

```bash
python3 herramientas/al_juego.py hornear mastin_tibetano_vivo /tmp/mastin.pkl          # las 60 animaciones; en dos procesos, 3 minutos
python3 herramientas/mastin_tibetano_juego.py --horno=/tmp/mastin.pkl                  # modelo.glb y datos.json
python3 herramientas/mastin_tibetano_efectos.py && python3 herramientas/mastin_tibetano_sonidos.py
```

- **Pruebas:** `pruebas/paladin.tscn` con `PRUEBA=1` revisa que cada habilidad haga lo que dice, y `python3 pruebas/lua.py paladin`, lo que acepta el servidor. `pruebas/mastin_tibetano.tscn` con `PRUEBA=1`, al personaje; con `PANTALLA=/foto.png` saca la de personalizar. Es la del Maine Coon con otros datos: `pruebas/maine_coon.gd` recibe raza, habilidades y bando.
- **Láminas:** `mastin_tibetano_boceto/` (`arma.py`, `poster.py`, `tomas.py`, `lamina.py`). `vivo.py horno.pkl 1` saca fotos del modelo de verdad en la misma cornisa, con el par de ojos que se le pida (`ojos=`); `cumbre.py` es la cornisa y sirve para otros.
- **Película:** `mastin_tibetano_pelicula/` (ver su `LEEME.md`).
