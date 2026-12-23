# Lobo feroz (minijefe Nv 19, montaña y p_picos) — notas para seguir si se corta la conversación
- Pedido (23-dic-2026): "El lince ya lo estoy haciendo, quiero que hagas el lobo alfa." Eligió «Lobo feroz (Recomendado)» y «Dos gatos» (3,66 m). El lince NO se toca.
- Mismo listón que el gallo ("quiero que el diseño sea épico… tu diseño mejor hecho"). Primero póster y lámina, después animaciones, ataques, sonidos y video. Al juego y a main, solo con su sí.
- El lobo de todos los cuentos, ya viejo: caperuza y moño de la nieta, gorro y lentes de la abuela, casa de paja (hombrera izquierda), puerta N.º 2 de la casa de palos (antebrazo izquierdo),
  casa de ladrillos al hombro derecho con Merienda adentro (la oveja que «guarda para después»), pata izquierda enharinada, piel de oveja de faldar, panza cosida con piedras, hacha del leñador.

## Archivos
- herramientas/lobo_feroz.py (modelo), _ropa, _trofeos, _oveja, _efectos, _huesos, _clips (gracias y marchas), _pelea (ataques, reacciones, aparecer y morir), _sonidos, _bosque y _casas (escenario), _rival (leñador de paja), _paquete.
- bipedo.py ganó `codos=` (memoria de codos y rodillas); prismas.py, lo de siempre. Película y láminas: esta carpeta (se corre desde /tmp/lobo).
- Modelo definitivo: `python3 herramientas/lobo_feroz.py` arma el diseño; para las 32 animaciones, taller.py + `haz.sh todos` → M/todo.glb (226 mil triángulos con efectos, 51 MB). No va al repositorio por el peso.

## Golpes (segundo dentro de cada acción)
- Hachazo 0,64 · Barrido 0,62 · Zarpazos 0,38 / 0,68 / 1,02 · Comerte 1,86 · Árbol: cortes 0,56 y 0,82, cae 2,14 (1,28 a su izquierda y 1,42 adelante, en medidas del modelo) · Piedras 1,05 1,30 1,50 1,68 1,84 + 0,56 de vuelo
- Oveja 2,52 · Aullido 0,96; los lobos cruzan desde 1,26 · Furia 0,74 · Soplaré 1,15 / 2,85 / 5,15, revienta 5,95, «fff» 6,80 · Muerte: se abre 1,02, cae 3,06 · Aparecer 2,34

## Si dice que sí (pasarlo al juego)
- El id es `lobo_alfa` (vida 5800, ataque 161, vel 3,0, alcance 2,63, enfriamiento 2,0, especial «aullido», alto 2,267 → 3,66). Vida, daño y exp quedan igual.
- La montura del lobo usa el diseño viejo (herramientas/minijefes_monturas.py): dejarle el de antes con «malla» (lobo_alfa_antiguo) y mudar arte3d/monstruos y monstruos_bajo.
- También lo nombran: juego3d/astra/aviso.gd, juego/datos/forja.json (carta_lobo_alfa), campamentos.json, pruebas/minijefes*.gd, pruebas/ataques_a_la_vista.gd, servidor/web/img/monstruos/lobo_alfa.webp.
- Hacer: lobo_feroz_juego.py (malla entera, media, liviana y efectos aparte), kit juego3d/combate/lobo_feroz.gd (extiende criatura_comun.gd), sonidos --juego, prueba propia, sumarlo a ataques_a_la_vista (que los especiales los vean todos), datos, carta, retrato.
- La noche y la nevada son del video: en el juego va con la luz de la montaña. El aliento, la luna y los velos llevan material transparente aditivo: necesitan su caso en el shader facetado.

## 23-dic 20:20 — video, lámina de animaciones, foto junto a los demás y paquete ENVIADOS. Falta su sí para el juego y main.
- En /mnt/user-data/outputs: Lobo_Feroz_1_Poster.jpg, _2_Lamina.jpg, _3_Video.mp4 (97 s, -14,9 LUFS), _4_Animaciones.jpg, _5_Junto_a_los_demas.jpg, Lobo_Feroz_Completo.zip y Lobo_Feroz_Adelanto.jpg.
- La música sola queda en musica/Lobo_Feroz_Tema_v1.mp3. Si se rehace, la nueva se llama v2 y esta no se borra.
- Commits en local, sin subir: desde 293921a (gallo) hasta los del lobo.
