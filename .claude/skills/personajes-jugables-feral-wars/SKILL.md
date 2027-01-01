---
name: personajes-jugables-feral-wars
description: "Cómo se hizo el Maine Coon, el gato con el que se empieza a jugar en Feral Wars (Gatos vs Perros), y cómo hacer las demás razas jugables con la misma calidad: boceto, modelo 3D por piezas, pelaje, ropa que se pone y se saca, animaciones, emociones, habilidades, sonidos, que nada se atraviese, paso al juego en Godot, pruebas, láminas y video. Usar siempre que se pida crear, rehacer, vestir, animar, agrandar, corregir, probar o filmar un personaje que maneja el jugador (cualquier raza de gato o de perro), cuando se pregunte cómo está hecho el Maine Coon, y para sumar a esta guía lo nuevo que se aprenda."
---

# Personajes jugables de Feral Wars

Todo lo aprendido haciendo al Maine Coon, corazón de león (24 y 25 de diciembre de 2026): el primer personaje del juego con esqueleto, cara que actúa, ropa que se pone y se saca, y emociones que le salen solas. Sirve para tocarlo a él y para hacer las otras trece razas con la misma calidad.

Esta guía vive en el repositorio y es de todos: cualquiera la lee y cualquiera la mejora (ver «Cómo se actualiza»). Responder siempre en español.

Los monstruos tienen sus propias habilidades (`monstruos-vivos-feral-wars` y las `mobs-con-adjetivo`). Usan las mismas herramientas; si las tienes, cárgalas también. Esta se entiende sola. Lo que ellas digan del Maine Coon puede haber quedado viejo: vale lo de aquí, y lo nuevo sobre personajes jugables se anota aquí.

## La vara: así tiene que quedar

Abrir estas tres láminas antes de empezar. Si lo nuevo se ve más pobre al lado, todavía falta.

- [assets/vestido.jpg](assets/vestido.jpg): vestido, de frente, de espaldas y en acción.
- [assets/sin-nada.jpg](assets/sin-nada.jpg): el gato solo, y con partes sueltas de la ropa.
- [assets/emociones.jpg](assets/emociones.jpg): seis de las cosas que siente.

## Dónde está cada cosa

- **Código, modelos, sonidos y pruebas: en `main`.** Una raza nueva se empieza desde el último `main`, en la rama de cada cuenta.
- **Los dos Maine Coon están prendidos** en `juego3d/jugador/personaje_vivo.gd`: él con `static var activo := true` (lo aprobó Rober) y ella con `static var hembras := true` (la aprobó wAr), los dos el 25-dic-2026. En `false` vuelven a sus cuadros de vóxeles. **El Mastín tibetano y el Golden Retriever machos están prendidos** desde el 28-dic-2026, con su sí; para apagar una raza suelta se la pone en `static var apagadas`. **La Golden Retriever hembra está prendida** desde el 29-dic-2026, con el sí de wAr; una hembra suelta se apaga ahí con su nombre completo (`"perro_golden_retriever_hembra"`). **El Husky siberiano macho está prendido** desde el 31-dic-2026, con el sí de wAr. Prender uno nuevo es decisión de ellos.
- **Solo cambian los Maine Coon, los Esfinge (de Mago), los Mau egipcios (de Arquero), los gatos negros (de Ladrón y de Monje), los Bobtail japoneses (de Samurái), los Siameses (de Monje) y los Angora (de Clérigo), macho y hembra, el Mastín tibetano macho, de Paladín, los Golden Retriever, macho y hembra, con sus tres clases, los Labradores (de Brujo) y los Beagle (de Rastreador), macho y hembra, y el Husky siberiano macho, con sus tres clases** (jugadores, retratos, visita del gremio y personajes de la historia). Las otras razas, los vecinos y los guardias siguen de vóxeles. Para hacer la hembra (o el macho) de una raza que ya tiene uno, partir de [references/razas/maine-coon-hembra.md](references/razas/maine-coon-hembra.md).

Para trabajar sin bajar el repositorio entero (pesa cientos de MB):

```bash
git clone --filter=blob:none --no-checkout https://github.com/mainhighbridgecl-design/feralwars fw && cd fw
git sparse-checkout set .claude herramientas arte3d/vivos juego3d pruebas juego/datos juego/fuentes juego/audio/efectos docs
git checkout main
pip install --break-system-packages numpy scipy shapely mapbox_earcut meshoptimizer fast_simplification cloudpickle opencv-python-headless pillow
python3 herramientas/vista_rapida.py maine_coon_vivo /tmp/hola.jpg Idle:1.0:180,Ataque1:.3:-40      # si sale la foto, está todo
```

Hace falta `gcc`. Para verlo dentro del juego, Godot 4.7.2 y el proyecto completo: ver [references/pruebas-y-trampas.md](references/pruebas-y-trampas.md).

## Reglas de Rober para los personajes

1. **Se muestra primero.** Boceto, y con su sí, el modelo; con su sí, el juego. Nada entra a `main` ni se prende sin que él lo diga: su grupo publica al mismo tiempo.
2. **Sin equipo no lleva NADA.** «La versión sin nada puesto, incluso sin la corona, porque los personajes se van a ir actualizando sus ítems, depende de lo que tengan equipado». Quién es lo dicen la cara, el pelo y la forma; todo objeto, también la capa y las joyas, aparece solo con la pieza equipada.
3. **Ningún dibujo ni emblema de pelo en el pecho o la panza.** Un corazón ahí fue lo único que no le gustó del Maine Coon. La armadura sí lleva su emblema.
4. **El Maine Coon es el gato más grande de todos:** 2,3 bloques con las orejas. Los demás van por debajo. Rango propuesto, por confirmar con él al hacer la próxima raza: entre 1,85 y 2,0, así ninguno queda más chico que hoy.
5. **Nada se atraviesa.** «La espada como que atraviesa el cuerpo del personaje y cosas así»: es lo primero que se nota jugando.
6. **Los ataques son del juego:** le hacen algo al rival y salen del personaje (su cuerpo, su arma, lo que lleva puesto, su elemento). Nada que aparezca de la nada, como una casa.
7. **Sigue siendo el de siempre.** El jugador tiene que reconocer a su raza: mismos colores, misma arma, mismo emblema en la ropa. Y es un diseño propio, nunca copia de otro juego o película.
8. **Solo Godot 4.7.2.** `graba_godot.py`, `foto_godot.py` y `revisa_gd.py` bajan la 4.8 por su cuenta y esa no está autorizada: no correrlas.

## Lo que hizo la diferencia

- **Primero quién es, en una línea.** «Le contaron que venía de los leones y se lo creyó»: en público es un rey, y cuando nadie lo ve, juega con un ovillo. De ahí salió la pose, la ropa, la risa y hasta cómo camina.
- **Se lo mira casi siempre de espaldas.** Primero la espalda: melena, capa con un dibujo grande, cola enorme.
- **Nada es simétrico y cada cosa cuenta algo.** León de oro en un hombro, vendas y lana roja en el otro brazo, una oreja mordida y la otra con argollas.
- **La cara actúa.** Dos párpados por ojo, pupila que se agranda, cejas, hocico que muestra el colmillo, comisuras, lengua, orejas y bigotes: cada emoción mueve casi todo a la vez.
- **Lo blando se mueve solo.** Melena, cola, capa y cascabel van con resortes, encima de lo animado a mano.
- **Cada parte llega a su tiempo.** La cadera antes, la cabeza y las manos después. Todo junto parece un bloque.
- **El arma manda y las manos la buscan.** Se pide dónde tiene que quedar la espada, no dónde va la mano.
- **Los tiempos los pone el juego.** Golpe normal a los 0,32 s, habilidad de arma a los 0,20 s. La animación se hace para llegar ahí.
- **Siente por lo que pasa de verdad.** Se asusta, se enoja, celebra, saluda. Cada emoción se prueba con lo que la dispara, no llamando a la función.
- **Se mide, no se adivina.** Un programa cuenta en qué cuadro se atraviesa qué, otro si el pie patina, otro qué tan fuerte suena.
- **El cuerpo solo ya tiene que ser lindo.** La ropa se suma; no tapa un cuerpo a medio hacer.

## Pasos para una raza nueva

En cada paso, copiar el archivo del Maine Coon y cambiarle lo suyo. `<raza>` es el id sin bando, como `maine_coon`. Las razas con su clase y su arma están en [references/razas/otras-razas.md](references/razas/otras-razas.md).

| # | Qué | Archivo que se copia | Listo cuando |
|---|---|---|---|
| 0 | Leer sus 15 habilidades en `juego/datos/habilidades.json` y mirar el modelo de hoy. Escribir quién es en una línea. Si Rober no dijo cómo lo quiere, ofrecerle tres ideas de una línea y esperar | — | hay una idea elegida |
| 1 | **Boceto**: estatuas en pose, póster y lámina | `maine_coon.py`, `maine_coon_boceto/` | Rober dice que sí |
| 2 | **Modelo por piezas**, con la ropa en ranuras | `maine_coon_vivo.py` | `--quieto` escribe el .glb y se ve igual al boceto |
| 3 | **Pelaje**: el cuerpo sin nada puesto | `maine_coon_pelaje.py` | se ve bien de espaldas, sentado y con partes sueltas de ropa |
| 4 | **Esqueleto y animaciones**: 61 en el Maine Coon | `_huesos`, `_clips`, `_pelea`, `_gestos` | cada clip sale de un reposo y vuelve a uno |
| 5 | **Que nada se atraviese** | `_despeja.py` + `choques.py` | la cuenta baja y las fotos de espaldas están limpias |
| 6 | **Archivo del juego**, efectos, sonidos y retrato | `_juego`, `_efectos`, `_sonidos`, `_retrato` | salen `modelo.glb`, `datos.json`, `efectos.glb`, `retrato.png` |
| 7 | **Engancharlo**, apagado | `personaje_vivo.gd`, `recetas_leon.gd` | el Maine Coon sigue pasando su prueba y el nuevo pasa la suya |
| 8 | **Mostrarlo**: película dentro del juego y láminas | `maine_coon_pelicula/` | Rober dice que sí, y recién ahí se prende |
| 9 | **Dejar lo aprendido aquí** | `references/razas/<raza>.md` | los demás ya lo pueden leer |

Mandarle algo a Rober apenas haya algo que mirar (el póster, una lámina, un video corto): corrige a tiempo y ahorra rehacer.

## Qué leer según lo que te pidan

| Si te piden… | Leer |
|---|---|
| Un boceto, un diseño, un póster, cambiar la cara o los colores | [diseno-y-boceto.md](references/diseno-y-boceto.md) |
| Colores, rayas, trenzas y marcas que elige el jugador; la peluquería | [personalizar.md](references/personalizar.md) |
| Agregarle o sacarle ropa, un ítem nuevo, rarezas, piezas del modelo | [modelo-y-ropa.md](references/modelo-y-ropa.md) |
| Cambiar el pelo, el cuerpo sin armadura, manchas o marcas | [pelaje.md](references/pelaje.md) |
| Una animación nueva, cambiar un golpe, un gesto o el paso | [animacion.md](references/animacion.md) |
| «La espada atraviesa…», «la capa se mete en…» | [que-nada-se-atraviese.md](references/que-nada-se-atraviese.md) |
| Pasarlo al juego, tamaño, rendimiento, sumar otra raza | [al-juego.md](references/al-juego.md) |
| Emociones, habilidades, efectos o sonidos | [emociones-habilidades-sonidos.md](references/emociones-habilidades-sonidos.md) |
| Láminas, videos, antes y ahora | [laminas-y-video.md](references/laminas-y-video.md) |
| Probarlo, revisarlo antes de subir, un error raro | [pruebas-y-trampas.md](references/pruebas-y-trampas.md) |
| Quién es el Maine Coon, qué lleva, qué corrigió Rober | [razas/maine-coon.md](references/razas/maine-coon.md) |
| La hembra: quién es, cómo se hizo sin tocar al macho | [razas/maine-coon-hembra.md](references/razas/maine-coon-hembra.md) |
| El Mastín tibetano: un perro, un arma que lo tapa, ojos de botón, sumar una raza con `PROPIO` | [razas/mastin-tibetano.md](references/razas/mastin-tibetano.md) |
| El Esfinge, él y ella: sin pelo, hechizos que se cargan, colores por clase de cara | [razas/esfinge.md](references/razas/esfinge.md) |
| El Mau egipcio, él y ella: el arco, las flechas, mechones más cortos, lo que se aplasta bajo la ropa | [razas/mau-egipcio.md](references/razas/mau-egipcio.md) |
| El gato negro, él y ella: una daga en cada mano, sombras, humo, hacerse invisible | [razas/gato-negro.md](references/razas/gato-negro.md) |
| El Bobtail japonés, él y ella: katana y vaina que se mueven, pétalos, colmillos adentro de la boca | [razas/bobtail.md](references/razas/bobtail.md) |
| El Siamés, él y ella: pelear con las manos, codos y rodillas, puntos de color, cola quebrada, ropa bordada | [razas/siames.md](references/razas/siames.md) |
| El Angora, él y ella: bastón con lámpara o tulipán, alas de plumas, falda larga, cola de pluma, milagros de luz | [razas/angora.md](references/razas/angora.md) |
| El Labrador nuevo (macho, corazón de luna): un perro ancho y de pelo corto, todo mordido, lunas que brillan, fantasmas, galletas | [razas/labrador-luna.md](references/razas/labrador-luna.md) |
| La Labradora, y el macho de antes: un perro con el estilo de los gatos, báculo con calavera, capa y alas de polilla, maleficios escritos una vez para la película y el juego | [razas/labrador.md](references/razas/labrador.md) |
| El Beagle, él y ella: un arma que se rearma en escopeta, pistolas y rifle, tiros que salen de cada cañón, hojas y pétalos, cuerno y estrella en la espalda | [razas/beagle.md](references/razas/beagle.md) |
| Las otras razas | [razas/otras-razas.md](references/razas/otras-razas.md) |

## Cómo se actualiza

Rober pidió (25-dic-2026) que la guía quede en el repositorio «para que todos la puedan leer», «y si van actualizándola, que todos puedan actualizarla igual». La buena es **siempre la de `main`**: no hay otra copia que mandar ni que instalar.

**Leer la última** antes de usarla, sin importar en qué rama estés:

```bash
git fetch origin main
git log --oneline -15 origin/main -- .claude/skills/personajes-jugables-feral-wars        # qué cambió hace poco
git show origin/main:.claude/skills/personajes-jugables-feral-wars/SKILL.md                # y así cualquier archivo
```

**Cambiarla**, en una copia limpia de `main` que trae solo esta carpeta. Así no se sube nada del juego por accidente:

```bash
git fetch origin main
git worktree add --detach --no-checkout /tmp/guia origin/main && cd /tmp/guia
git sparse-checkout set --no-cone '/.claude/skills/personajes-jugables-feral-wars/' && git checkout -q
# … editar los archivos …
python3 .claude/skills/personajes-jugables-feral-wars/scripts/revisar.py
git add -A .claude/skills/personajes-jugables-feral-wars
git commit -m "Guía de personajes jugables: <qué se aprendió>"
git pull -q --rebase origin main && git push origin HEAD:main      # si otro subió mientras tanto, repetir esta línea
cd - && git worktree remove --force /tmp/guia
```

Reglas para que sirva a todos:

- **Qué se agrega:** lo que se probó y sirve para la próxima vez, con su porqué y su número. También lo que Rober corrige, con sus palabras y la fecha. Lo que todavía es idea se marca «sin probar».
- **Dónde:** en el archivo del tema, corrigiendo la línea que quedó vieja en vez de sumar otra que la contradiga. Lo que es de una sola raza, en `references/razas/<raza>.md`: así dos cuentas que hacen razas distintas no se topan.
- **No borrar lo de otro** sin haber comprobado que ya no es cierto; si se cambia, decir por qué en el commit.
- **Si git avisa un choque**, abrir el archivo, dejar los dos lados y sacar las marcas. Después: `git add -A .claude/skills/personajes-jugables-feral-wars && GIT_EDITOR=true git rebase --continue && git push origin HEAD:main`.
- **Si tu chat no puede subir a GitHub**, entregar los archivos cambiados para que los suba otra cuenta del grupo. No dejar la lección solo en el chat.
- **`SKILL.md` corto:** solo lo que hace falta siempre. El detalle va en `references/`, y cada archivo nuevo se anota en la tabla de arriba. `revisar.py` avisa si algo quedó mal.
- **Lo lee mucha gente:** nada de claves, correos ni datos de personas.
- Este permiso es para esta carpeta. El juego sigue con sus reglas de siempre.
