# Lobo feroz (minijefe Nv 19, montaña y p_picos) — notas para seguir si se corta la conversación
- Pedido (23-dic-2026): "El lince ya lo estoy haciendo, quiero que hagas el lobo alfa." Eligió «Lobo feroz (Recomendado)» y «Dos gatos» (3,66 m). El lince NO se toca.
- Mismo listón que el gallo ("quiero que el diseño sea épico… tu diseño mejor hecho"). Primero póster y lámina, después animaciones, ataques, sonidos y video. Al juego y a main, solo con su sí.
- YA ESTÁ EN EL JUEGO (lo pidió el 23-dic-2026 a las 22:15: "Ya, sube el lobo y todos los personajes que has hecho que no has subido a main"). Id: lobo_alfa. Modelo: herramientas/lobo_feroz_juego.py; pelea: juego3d/combate/lobo_feroz.gd (base criatura_elite.gd); prueba: pruebas/lobo_feroz.tscn.
- El lobo de todos los cuentos, ya viejo: caperuza y moño de la nieta, gorro y lentes de la abuela, casa de paja (hombrera izquierda), puerta N.º 2 de la casa de palos (antebrazo izquierdo),
  casa de ladrillos al hombro derecho con Merienda adentro (la oveja que «guarda para después»), pata izquierda enharinada, piel de oveja de faldar, panza cosida con piedras, hacha del leñador.

## Archivos
- herramientas/lobo_feroz.py (modelo), _ropa, _trofeos, _oveja, _efectos, _huesos, _clips (gracias y marchas), _pelea (ataques, reacciones, aparecer y morir), _sonidos, _bosque y _casas (escenario), _rival (leñador de paja), _paquete.
- bipedo.py ganó `codos=` (memoria de codos y rodillas); prismas.py, lo de siempre. Película y láminas: esta carpeta (se corre desde /tmp/lobo).
- Modelo definitivo: `python3 herramientas/lobo_feroz.py` arma el diseño; para las 32 animaciones, taller.py + `haz.sh todos` → M/todo.glb (241 mil triángulos con efectos, 513 piezas, 55 MB). No va al repositorio por el peso.

## REGLA de los ataques (23-dic-2026, después de ver el primer video)
- "Quiero que los ataques sean relevantes con el juego… hay un ataque donde sopla, no tengo ningún problema que ese ataque sople y golpee, pero aparece una casa, y eso no quiero que aparezca. Que diga que soplaré, llega el ataque, pero no casa y eso."
- Se aplicó a todos: lo que pega sale de él (hacha, zarpas, puerta del brazo, dientes, piedras de la panza, salto, manada, hielo y soplido), avisa en el suelo y le hace algo al jugador. Salieron las casas del soplido y el pino de «¡árbol vaaa!».
- La versión anterior (casas que vuelan, árbol, música v1) está en el commit b4cc44b, por si pide volver a algo.

## Qué le hace cada ataque al jugador (para el juego)
- Hachazo: el golpe fuerte de cerca. Barrido: pega a todos los que tenga adelante. Zarpazos: tres seguidos, el portazo empuja. Comerte: el más fuerte de uno solo, con aviso largo.
- Colmillos de hielo: línea de 6,3 m; congela al que alcanza y 0,8 s después, cuando saca el hacha, revienta (se puede salir si lo sueltan antes). Piedras: cinco tiros con círculo en el suelo. Oveja: salto con onda. Aullido: cinco lobos que cruzan. Furia: desde media vida.
- ¡Soplaré!: abanico de 34 grados en tres tramos (3,9 / 5,7 / 7,7 m). Los dos primeros empujan 0,85 y 1,25 m y frenan; el tercero derriba y manda 3 m para atrás. Después queda sin aire de los 6,5 a los 8 s: es el premio por aguantar. El soplidito de Merienda hace 1 de daño. En el juego, volver a Guardia a los 8,9 s; lo que sigue es para el video.
- Lo que grita sale en el globo del juego: juego3d/combate/globo_texto.gd, decir(mundo, lobo, 3.95, «¡Soplaré!», true).

## Golpes (segundo dentro de cada acción)
- Hachazo 0,64 · Barrido 0,62 · Zarpazos 0,38 / 0,68 / 1,02 · Comerte 1,86 · Colmillos: hacha 1,50, el hielo llega a los 1,87, revienta 2,72 · Piedras 1,05 1,30 1,50 1,68 1,84 + 0,56 de vuelo
- Oveja 2,52 · Aullido 0,96; los lobos cruzan desde 1,26 · Furia 0,74 · Soplaré 1,15 / 2,85 / 5,35, muerde 6,15, «fff» 8,06, el lobito llega 8,86 · Muerte: se abre 1,02, cae 3,06 · Aparecer 2,34

## Si dice que sí (pasarlo al juego)
- El id es `lobo_alfa` (vida 5800, ataque 161, vel 3,0, alcance 2,63, enfriamiento 2,0, especial «aullido», alto 2,267 → 3,66). Vida, daño y exp quedan igual.
- La montura del lobo usa el diseño viejo (herramientas/minijefes_monturas.py): dejarle el de antes con «malla» (lobo_alfa_antiguo) y mudar arte3d/monstruos y monstruos_bajo.
- También lo nombran: juego3d/astra/aviso.gd, juego/datos/forja.json (carta_lobo_alfa), campamentos.json, pruebas/minijefes*.gd, pruebas/ataques_a_la_vista.gd, servidor/web/img/monstruos/lobo_alfa.webp.
- Hacer: lobo_feroz_juego.py (malla entera, media, liviana y efectos aparte), kit juego3d/combate/lobo_feroz.gd (extiende criatura_comun.gd), sonidos --juego, prueba propia, sumarlo a ataques_a_la_vista (que los especiales los vean todos), datos, carta, retrato.
- La noche y la nevada son del video: en el juego va con la luz de la montaña. El aliento, la luna y los velos llevan material transparente aditivo: necesitan su caso en el shader facetado.

## Cómo va
- 23-dic 20:20: póster, lámina, video, lámina de animaciones, foto junto a los demás y paquete enviados. Le encantó, y pidió la regla de arriba.
- 23-dic 21:50: versión 2 enviada: Lobo_Feroz_6_Ataques_nuevos.mp4 (14 s, solo ¡Soplaré! y los colmillos de hielo), _3_Video.mp4 (96,9 s, -14,8 LUFS), _4_Animaciones.jpg y Lobo_Feroz_Completo.zip. El póster, la lámina del diseño y la foto junto a los demás no cambiaron.
- Falta su sí para ponerlo en el juego y pasarlo a main (y el del gallo espartano). Por eso los commits están solo en local, desde 293921a (gallo) hasta los del lobo.
- La casita del hombro es parte de su ropa (ahí vive Merienda): se dejó, y se le avisó.
- La música sola queda en musica/: Lobo_Feroz_Tema_v1.mp3 (la del primer video) y _v2.mp3 (con el soplido nuevo y el lobito de Merienda). Si se rehace, la nueva se llama v3 y estas no se borran.
