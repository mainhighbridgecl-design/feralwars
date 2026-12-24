# Qué hace en la pelea cada ataque

Propuesta (24 dic 2026): los números los decide el dueño del juego. Sale de `herramientas/ataques_monstruos.py`; no editar a mano.

Daño = veces el ataque del monstruo si pega todo. Aviso = segundos entre que empieza y que pega. Espera = segundos hasta que lo puede repetir.

**Elevado:** te levanta del suelo. Subes, flotas y caes en el mismo lugar. Mientras dura no puedes moverte ni atacar, y te baja de la montura. La caída no quita vida: el daño es el del golpe. Vitalidad lo acorta, y no le entra al que es inmune o no se puede derribar.

**La regla para no quedar sin jugar:** entre todos los monstruos, no te pueden dejar sin moverte más de 2 segundos seguidos. Cuando te recuperas quedas «firme» 3 segundos: los golpes te quitan vida, pero ninguno te aturde, eleva, derriba ni agarra. Además, el monstruo no empieza otro ataque mientras no te puedes mover. Entre jugadores no se aplica.

## Sapo Ninja (nivel 15, normal; vida 1170, ataque 100)

16 ataques con efecto, 1 queda como gesto.

| Ataque | Daño | Alcance | Aviso | Espera | Qué te hace | Cómo se esquiva |
|---|---|---|---|---|---|---|
| Triple corte | 1,3 | 2,6 | 0,85 s | 3,5 s | solo daño | Da un paso atrás: cada corte avanza un poco. |
| Doble patada giratoria | 1 | 2,4 | 0,82 s | 3,5 s | te empuja 2 bloques | Aléjate cuando se agacha. |
| Corte fantasma | 1,3 | 3,8 | 1 s | 10 s | te marca 20% por 3 s | Sal hacia el lado de la línea marcada. El daño llega después: si te cruzó, ya es tarde. |
| Caída del cielo | 1,5 | 7,5 | 1,65 s | 12 s | te derriba 0,7 s | Sal del círculo rojo antes de que caiga. |
| Estrella bumerán | 1,2 | 5 | 1,05 s | 8 s | solo daño | Córrete de la línea y no vuelvas a entrar: pega de ida y de vuelta. |
| Rueda de cuchillas | 1,2 | 4,2 | 1,05 s | 12 s | después queda mareado | Quítate de la línea y pégale: queda mareado 1,5 s y recibe 25% más de daño. |
| Torbellino | 1,3 | 2,2 | 1 s | 13 s | te empuja 2,5 bloques | Sal del círculo. Lo usa cuando le pegas por la espalda. |
| Lluvia de shurikens | 1 | 5,2 | 1 s | 9 s | te envenena 3 s (0,5 de daño más) | Muévete apenas salta. Si te toca, el veneno sigue 3 s. |
| Kunai explosivo | 1,2 | 5 | 1,75 s | 13 s | te eleva 0,9 s a 1,8 bloques de alto | Aléjate del kunai clavado: explota un segundo después y te manda por el aire. |
| Bomba de humo | 1 | 3,6 | 1,35 s | 12 s | te ciega 35% por 3 s | Cuando desaparece, camina: sale por tu espalda en el lugar donde estabas. |
| Clones de sombra (con menos de 60% de vida) | 1,75 | 3,6 | 1,55 s | 12 s | solo daño | No te quedes donde estabas: los tres clones saltan a ese lugar. |
| Lengüetazo | 1 | 5 | 0,9 s | 11 s | te trae, te aturde 0,7 s | Muévete de costado: la lengua va en línea recta. Si te agarra, te trae y te da un cabezazo. |
| Niebla venenosa | 0,3 | 3,2 | 1,35 s | 16 s | te envenena 2 s (0,4 de daño más), deja una nube 4 s | No te quedes adentro: la nube dura 4 s, envenena y te frena 30%. |
| Croac sónico | 0,7 | 3 | 1,15 s | 14 s | te empuja 3,2 bloques, te frena 35% por 2 s | Ponte a su espalda: el grito sale solo hacia adelante. |
| Sustitución | 0,8 | 5,5 | 1,35 s | 15 s | recibe solo un cuarto de tu golpe fuerte y contesta | Tu golpe fuerte le pega a un tronco. No lo repitas y muévete: vuelve a caer donde estás. |
| Invocación del Gran Ancestro (con menos de 45% de vida) | 1,8 | 5 | 2,3 s | 26 s | te eleva 1,1 s a 2,2 bloques de alto | Corre fuera del círculo grande apenas aparece: es su golpe más fuerte. |

- **Bloqueo estrella:** Gesto. Ya tiene la Sustitución para defenderse: dos defensas alargan la pelea sin sumar nada.

## Lince Comando (nivel 12, minijefe; vida 3840, ataque 107)

14 ataques con efecto, 4 quedan como gesto.

| Ataque | Daño | Alcance | Aviso | Espera | Qué te hace | Cómo se esquiva |
|---|---|---|---|---|---|---|
| Combo de combate | 1,35 | 2,7 | 0,85 s | 4 s | te eleva 0,8 s a 1,4 bloques de alto | Retrocede con el primer golpe: el gancho del final es el que te levanta. |
| Patada baja y alta | 1,1 | 2,7 | 0,85 s | 4 s | te frena 40% por 2,5 s | Aléjate de la primera: es la que te deja lento. |
| Patada frontal | 0,9 | 2,7 | 0,9 s | 7 s | te empuja 3,2 bloques | Hazte a un lado. Si te aleja, espera el Salto de lince. |
| Codo giratorio | 1 | 2,6 | 1 s | 11 s | te aturde 0,9 s | Te da la espalda para tomar impulso: ese es el momento de salir. |
| Defensa 360 | 1 | 2,8 | al pegarle | 12 s | te debilita 25% por 3 s, frena 70% de tu golpe y contesta | Deja de pegarle mientras tiene los brazos en alto. |
| Rodillazos | 1,2 | 2,5 | 0,95 s | 14 s | te agarra 1,64 s | Sal antes de que te tome de la nuca. Si te agarra, no te suelta hasta el tercero. |
| Lanzamiento de cadera | 1,3 | 2,5 | 0,95 s | 14 s | te agarra 0,97 s, te derriba 0,7 s | Sal de su alcance cuando abre los brazos. |
| Guadaña | 1,2 | 2,5 | 1 s | 14 s | te derriba 1,1 s | Da un paso atrás: si te bota, te remata en el suelo. |
| Llave de brazo | 0,8 | 2,4 | 0,95 s | 14 s | te agarra 1,71 s, te debilita 35% por 5 s | Sal de su alcance cuando estira el brazo: pega poco, pero después tú pegas menos. |
| Barrida y hachazo | 1,3 | 2,6 | 1 s | 10 s | te eleva 0,72 s a 1 bloque de alto, te derriba 0,5 s | Salta: la barrida va por el suelo. Si te levanta, el talón te baja. |
| Rodeado | 1,5 | 2,4 | 1 s | 16 s | te empuja 3 bloques | Sal del círculo. Lo usa cuando le pegas por la espalda. |
| Tacle | 1,4 | 6,5 | 1,05 s | 13 s | te agarra 1,72 s | Quítate de la línea cuando se agacha: corre derecho y no puede doblar. |
| Salto de lince | 1,5 | 8 | 1,75 s | 10 s | te derriba 0,8 s | Sal del círculo antes de que caiga. |
| Furia de lince (con menos de 40% de vida) | 2,42 | 2,8 | 1,25 s | 26 s | te marca 20% por 4 s | Sal de su alcance: no te sujeta. El zarpazo final te deja marcado, con 20% más de daño por 4 s. |

- **Escape abrazo:** Gesto. Necesita que lo abracen por la espalda, y un jugador no puede hacerlo.
- **Escape ahorcamiento:** Gesto. Necesita que lo ahorquen, y un jugador no puede hacerlo.
- **Desarme:** Gesto. Necesita que tengas un palo en la mano; el efecto de dejarte débil lo hace la Llave de brazo.
- **Emboscada:** Entrada. Sale del arbusto cuando todavía no empieza la pelea.

## Halcón Piloto (nivel 11, normal; vida 890, ataque 76)

18 ataques con efecto.

| Ataque | Daño | Alcance | Aviso | Espera | Qué te hace | Cómo se esquiva |
|---|---|---|---|---|---|---|
| Garras | 1,1 | 2,4 | 0,85 s | 4 s | te empuja 1,6 bloques | Retrocede cuando aletea en su lugar. |
| Aletazos | 1,15 | 2,4 | 0,85 s | 4 s | te empuja 1,6 bloques | Da un paso atrás. |
| Picoteo | 0,91 | 2,4 | 1 s | 4 s | te ciega 35% por 3 s | Muévete: se para en el lugar donde estabas. Los picotazos te hacen fallar 35% de tus golpes. |
| Ráfaga de plumas | 1,4 | 6,5 | 1 s | 7 s | solo daño | No pares de caminar: dispara tres veces y cada vez vuelve a apuntar. |
| Pluma teledirigida | 0,9 | 7 | 2,4 s | 13 s | te aturde 0,7 s | Guarda tu carrera para cuando la mira se pone roja: antes de eso te sigue. |
| Picada supersónica | 1,5 | 8,5 | 2,2 s | 12 s | te derriba 0,8 s | Sal del círculo mientras cae. |
| Desde el sol | 1,1 | 8,5 | 2,1 s | 12 s | te ciega 40% por 3 s, te derriba 0,5 s | Mira el suelo y no al cielo: el círculo dice dónde cae. |
| Pasada rasante | 0,9 | 6 | 1,75 s | 10 s | te derriba 0,7 s | Sale por un costado y cruza rápido: camina hacia él o aléjate, no te quedes. |
| Tirabuzón | 1 | 5 | 1,3 s | 10 s | te empuja 3,2 bloques | Hazte a un lado de la línea. |
| Freno de aire | 0,6 | 4,8 | 1,5 s | 13 s | te frena 45% por 3 s | Aléjate del aro: si te toca quedas lento 3 s y te alcanza la Picada. |
| Rizo y patada | 0,8 | 2,3 | 1 s | 12 s | te eleva 1 s a 2 bloques de alto | Se echa hacia atrás para dar la vuelta: aléjate ahí. Si te da, te manda por el aire. |
| Agarra y suelta | 1,5 | 2,6 | 1,15 s | 18 s | te agarra 1,63 s | Muévete cuando sobrevuela tu cabeza: si te toma, te sube tres bloques y te suelta. |
| Vendaval | 0,9 | 3,6 | 1,2 s | 14 s | te empuja hasta 5,3 bloques | Camina de costado o ponte a su espalda: el viento solo va hacia adelante. |
| Cabezazo de casco | 0,9 | 3,4 | 1,15 s | 12 s | te aturde 0,9 s | Baja la cabeza antes de correr: hazte a un lado. |
| Tonel y aletazo | 0,7 | 4 | 1,45 s | 14 s | recibe solo un cuarto de tu golpe fuerte y contesta | Esquiva tu golpe fuerte girando y sale por tu espalda. Muévete después de pegarle. |
| Cortina de humo | 1 | 3,4 | 0,95 s | 17 s | te ciega 40% por 3 s | Sal del humo o fallarás 40% de tus golpes. Después camina: aparece por detrás. |
| Eyección (con menos de 50% de vida) | 1,7 | 2,6 | 1,05 s | 24 s | te empuja 2,5 bloques, te derriba 0,8 s | Aléjate cuando prende los cohetes, y sigue el círculo mientras baja en paracaídas. |
| Barrera del sonido (con menos de 40% de vida) | 2,8 | 6 | 1,8 s | 30 s | te eleva 1,2 s a 2,3 bloques de alto | Cambia de lugar en cada pasada y corre lejos cuando sube: la caída alcanza dos bloques y medio. |
