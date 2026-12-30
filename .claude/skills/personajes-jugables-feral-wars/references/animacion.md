# Animación

Archivos en `herramientas/`: `maine_coon_huesos.py` (lo propio de su esqueleto), `_clips.py` (quieto, marcha, salto, montar), `_pelea.py` (golpes y habilidades), `_gestos.py` (emociones y gracias). Encima de `bipedo.py`, que sirve para cualquiera de dos patas, y `pano.py` (tela).

```bash
python3 herramientas/vista_rapida.py maine_coon_vivo /tmp/v.jpg Ataque1:.1:-40,Ataque1:.245:-40,Ataque1:.325:-40,Ataque1:.48:-40   # medio minuto, sin Godot
python3 herramientas/al_juego.py hornear maine_coon_vivo /tmp/gato.pkl                                                               # las 61: unos dos minutos y medio
```

Ese archivo guarda lo ya calculado: `vista_rapida.py` y `maine_coon_juego.py` lo toman con `--horno=/tmp/gato.pkl`, y `choques.py` como primer dato. Si se cambió algo del modelo o de una animación, hornear de nuevo.

## Escribir una postura

Una postura es una lista de números con nombre. No se giran huesos: se pide dónde está cada cosa y el esqueleto lo resuelve.

- `con(**cambios)`: la postura base con esos cambios. `mas(p, **sumas)`: le suma. `claves([(segundo, postura), ...])`: las une con curvas suaves.
- Cuerpo: `raiz`, `cadera`, `giro`, `torso`, `cabeza` (la cabeza mira **en absoluto**, no respecto del cuello), `respira`.
- Pies: `pieD=pie(x, y, z, talon, giro, inclina, dedos, suelto)`. Quedan clavados al suelo; un pie que cambia de lugar se levanta solo.
- Manos: `manoD=mano(muñeca, hacia el pulgar, hacia los dedos, cierra, w, polo)`. `w` dice qué siguen: `T` el torso, `C` la cabeza, `R` el suelo. En golpes, `R`: con `T`, al inclinarse el cuerpo la mano termina en el piso.
- Cara: `parpadoD/I`, `cenoD/I`, `cejaD/I`, `mirada`, `boca`, `sonrie`, `grune` (muestra el colmillo), `lengua`, `parpB`, `pupila`, `rubor`, `feliz`, `orejaD/I`, `bigoteD/I`, `nariz`.
- Pelo y cola: `gola` (0 a 1, se eriza), `eriza` (cola de escobillón), `colaF` (cuánto de cada forma: alta, baja, envuelta, recta), `cola` (sube, barre, sacude la punta).
- Arma: `desliza`, `rueda`, `espL` (la espada suelta o clavada en el suelo), `dosm` (la mano izquierda sigue al mango).
- Otros: `tela` (aire, ángulo máximo), `viento`, `homb`, `asoma` (la cabeza se adelanta al rugir), `ala`.

**Cada parte llega a su tiempo.** `AT` atrasa o adelanta cada una respecto de la clave: cadera −0,030 s, giro −0,024, torso 0, manos +0,022, cabeza +0,034, melena y cola +0,05. Es la diferencia entre un cuerpo y un bloque.

**Las manos van en arco** alrededor del cuerpo (`posturas(..., arco=('manoD', 'manoI'))`). En línea recta cruzan por el medio del pecho.

## El arma manda

- `espada(Q, eje, filo, ...)`: el punto del mango en `Q`, la punta hacia `eje`, el filo hacia `filo`. Las manos la buscan. `dos(...)` la agarra con las dos.
- `palma(l, c, d, n)`: mano abierta, con el centro de la palma en `c`. `puño(l, c, a, d)`: puño cerrado.
- `gesto(K, T, ...)`: para lo que pide las dos manos, clava el mandoble a su derecha, hace lo suyo y lo recoge.
- En reposo la hoja va **acostada encima de la hombrera** y el mango adelante, con la mano a la vista.
- Con dos manos, la espada no puede apuntar derecho al frente: los puños no caben delante del pecho. Una sola mano en ese instante, o más adelante y menos inclinado.
- **`dosm` manda sobre `manoD`.** Mientras valga 1, la mano izquierda se queda pegada al mango y lo que diga `manoD` no se ve: el brazo se dobla para atrás y desaparece. Toda postura que saque esa mano de un arma a dos manos (soplar, saludar, abrir los brazos) lleva `dosm=0`. En la Golden hembra lo hace solo `suelta_()`, que mira si la postura nombra `manoD`.
- **De clavada a la guardia, por delante.** Un bastón largo que vuelve derecho de estar plantado a la guardia pasa por la cara. Una clave a mitad de camino con la punta hacia adelante (`eje` cerca de `(-.1, .4, .9)`) lo baja por delante y no toca nada.

Para otra arma, lo primero es escribir su propia `espada()`: qué punto se pide, hacia dónde mira y dónde van las manos.

## Reposos

Cada animación sale de un reposo y vuelve a uno. Si no, hay un salto al cambiar.

| Letra | Reposo | Cuándo |
|---|---|---|
| I | `Idle`: espada al hombro, mano en la cintura | tranquilo |
| G | `Guardia`: a dos manos, piernas abiertas | peleando |
| L | `Libre`: manos sueltas | sin arma |
| K | `Guardia_libre`: puños arriba | peleando sin arma |
| M | `Monta` | en una montura |

Los que terminan en otra pose llevan su bucle detrás: `Cae` → `Caido`, `Se_sienta` → `Sentado`, `Se_duerme` → `Dormido`.

`Idle` dura 6 segundos y no es una respiración que se repite: mira a los lados, le tiembla una oreja, pestañea y se da dos golpecitos en la hombrera con la hoja.

## Los tiempos los pone el juego

- Golpe normal: el daño entra a los **0,32 s** de 0,80. Habilidad de arma: a los **0,20 s**. Las que son para él mismo, en el acto. Los giros completos los hace girar el juego: la animación solo pone la postura.
- Un golpe del Maine Coon tiene ocho claves: reposo 0 · carga 0,15 · arranca 0,245 · **pega 0,325** · sigue 0,385 · se pasa 0,48 · vuelve 0,635 · reposo 0,80. La carga es lenta, el golpe pasa en menos de una décima de segundo y la vuelta es tranquila.
- Todo el cuerpo pega: en 0,17 s la cadera avanza y gira casi 60 grados, y la pierna de atrás levanta el talón.
- La vuelta pasa **por delante** del cuerpo, no por el medio.
- La seguidilla son tres golpes distintos: baja, sube del revés y remata con saltito contra el suelo.

## Caminar y correr sin patinar

Velocidad en bloques = 2 · A · ESCALA / (apoyo · T), donde `A` es medio paso (medidas del modelo), `T` lo que dura el ciclo y `apoyo` la fracción en que el pie pisa.

- Caminar: `T .88, A .335, apoyo .60` = 1 bloque por segundo.
- Correr: `T .56, A .372, apoyo .34` = 3 bloques por segundo, que es lo que corre el jugador.

El juego ajusta la velocidad de la animación a la del personaje y al porte. `pruebas/maine_coon.gd` mide que la pata que pisa no resbale.

Al correr: cuerpo inclinado, hombros contra caderas, y la cola recta hacia atrás **y hacia un lado**, para no taparle la espalda.

## Lo que se mueve solo

En `inercia()`: cada pieza con su frecuencia, su freno y su tope.

- Melena entre 4 y 7 Hz, orejas 8,6, faldones cerca de 4, cola de 4,7 en la base a 2,9 en la punta. Cada una un poco distinta de su vecina, o se mueven en coro.
- Si algo se sacude solo al correr, su frecuencia está cerca de la del paso (3,6 pisadas por segundo): cambiarla o frenarla más.
- Cascabel, cinta y ovillo son péndulos.
- La cola choca con piernas y caderas con su propio grosor sumado, y cada tramo tiene su altura mínima del piso. Si no, media cola queda enterrada.
- La capa es tela de verdad que choca con espalda, brazos, manos, piernas y cola. `tela=(aire, ángulo)` limita cuánto se levanta: 56 grados al correr, 46 en una embestida. El molde se arma **sin** la cola: con ella, la tela quedaba colgada encima y salía doblada.
- En los últimos 0,34 s de un clip lo que cuelga va a donde lo espera el reposo.

## Efectos dentro de la animación

Corazones, notas, gotas, estrellas, nubecita, polvo: piezas del modelo que un clip prende con `fx(t, W, pos)`. Están para que la emoción se entienda **también de espaldas**. Empiezan a apagarse 0,20 s antes del final (`corta`); si no, quedan flotando cuando el clip ya terminó.

`fijo(nombre, t, t0, x)` guarda dónde estaba algo en el instante del golpe: el polvo se queda ahí aunque él siga.

## Cuadros por segundo

Godot importa los esqueletos a 30 cuadros y los golpes rápidos pierden la punta. Lo rápido se hornea a 60 y `_juego.py` lo guarda al doble de largo con el nombre terminado en `_x2`; el juego lo toca al doble de velocidad.

## Las 61 animaciones y cuánto duran

Bucles: Idle y Libre 6,0 · Guardia y Guardia_libre 1,6 · Caminar y Caminar_libre 0,88 · Correr y Correr_libre 0,56 · Aire 0,8 · Monta 2,4 · Monta_corre 0,56 · Aturdido 1,6 · Caido 3,2 · Herido 2,2 · Baile 2,0 · Sentado 5,0 · Dormido 4,0.

Moverse: Salto 0,34 · Aterriza 0,40.

Pelea: Ataque1, 2 y 3, Zarpazo1 y 2 0,80 · Tajo_giratorio 0,72 · Torbellino 2,05 · Embestida 0,74 · Estocada 0,78 · Partidor 1,10 · Corte_del_rey 1,05 · Tajo_doble 0,82 · Pomo 0,72 · Aplastante 1,00 · Grito 1,20 · Rugido 1,25 · Muro 1,05 · Fortaleza 1,25 · Aliento 1,35 · Furia 1,70.

Lo que le pasa: Impacto 0,42 · Impacto_fuerte 0,72 · Cae 1,05 · Levanta 1,10 · Victoria 2,00.

Emociones: Saludo 1,9 · Risa 2,4 · Enojo 2,2 · Tristeza 3,6 · Sorpresa 1,6 · Carino 3,4 · Orgullo 2,9 · Planta 0,40 y Recoge 0,46 (clavar la espada para bailar y volver a tomarla).

Gracias a solas: Se_lame 3,6 · Ovillo 5,0 · Se_peina 3,2 · Se_estira 3,2 · Se_sienta 1,1 · Se_para 0,95 · Se_duerme 2,2 · Despierta 0,9.

Una raza nueva necesita las mismas de moverse, pelear y sentir. Las gracias son suyas: salen de quién es.

## Agregar una animación

1. Escribir la función en `_clips`, `_pelea` o `_gestos` y sumarla a la lista de `clips()`: nombre (con `_loop` si es bucle), duración, postura, efectos, cuadros por segundo, de qué reposo sale y a cuál vuelve.
2. Mirarla con `vista_rapida.py` de frente, de lado y **de espaldas**.
3. Hornear todo y pasarle `choques.py --solo=Nombre`. Si algo se atraviesa: arreglar la postura, y si no alcanza, `maine_coon_despeja.py Nombre`. Hornear otra vez.
4. Escribir el archivo del juego ([al-juego.md](al-juego.md)).
5. Sumarla en `personaje_vivo.gd`: en qué momento va, si deja estela (`ESTELAS`), si trae efectos (`CON_EFECTOS`), si muestra emoción (`CON_CARA`), si tiene la espada clavada (`CLAVADO`) y qué suena (`SUENA`).

Un ejemplo entero, probado: dice que sí con la cabeza y la mano en el pecho. Va en `maine_coon_gestos.py`.

```python
def _asiente():
    a = con(P0(), cabeza=(14, 0, 0), manoD=palma('D', (.060, 1.200, .360), (-.90, .25, .10), (0, 0, -1), .15, 'T'), sonrie=(.8, .5), parpadoD=.35, parpadoI=.35)
    b = con(a, cabeza=(-6, 0, 0), parpadoD=.05, parpadoI=.10)
    return claves([(0, P0()), (.30, b), (.50, a), (.70, b), (.90, a), (1.20, b), (1.70, P0())])

# y en la lista de clips():
('Asiente', 1.70, _asiente(), None, 30, ('I', 'I')),
```

```bash
python3 herramientas/vista_rapida.py maine_coon_vivo /tmp/asiente.jpg Asiente:.02:20,Asiente:.30:20,Asiente:.50:20,Asiente:1.40:20,Asiente:.50:180
```

Con seis líneas ya respira, la melena y la capa se mecen, y la mano llega dando la vuelta al cuerpo. Lo demás es afinar: atrasos, orejas, cola, y algo que lo haga suyo.
