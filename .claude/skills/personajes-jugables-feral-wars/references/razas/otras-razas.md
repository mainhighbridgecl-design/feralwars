# Las otras razas

Menos el Maine Coon, el Esfinge, el Mau egipcio, el gato negro, el Bobtail japonés, el Siamés y el Angora (él y ella), el Mastín tibetano y el Husky siberiano machos, el Golden Retriever, el Labrador y el Beagle (él y ella), todas se ven de vóxeles en el juego al 1-ene-2027. Cuando se haga una, crear `references/razas/<raza>.md` con el mismo orden que [maine-coon.md](maine-coon.md) y marcarla aquí.

| Raza | Id en el juego | Clase | Arma | Estado |
|---|---|---|---|---|
| Maine Coon | `gato_maine_coon` | Guerrero | mandoble | hechos y prendidos: [él](maine-coon.md) y [ella](maine-coon-hembra.md) |
| Esfinge | `gato_esfinge` | Mago | bastón | [hechos y prendidos, él y ella](esfinge.md) |
| Mau egipcio | `gato_mau_egipcio` | Arquero | arco | [hechos y prendidos, él y ella](mau-egipcio.md) |
| Angora | `gato_angora` | Clérigo | bastón | [hechos y prendidos, él y ella](angora.md) |
| Gato negro | `gato_gato_negro` | Ladrón | dagas | [hechos y prendidos, él y ella, también de Monje](gato-negro.md) |
| Siamés | `gato_siames` | Monje | puños | [hechos y prendidos, él y ella](siames.md) |
| Bobtail japonés (gato rubio) | `gato_gato_rubio` | Samurái | katana | [hechos y prendidos, él y ella](bobtail.md) |
| Mastín tibetano | `perro_mastin_tibetano` | Paladín | maza y escudo | [él, hecho y prendido](mastin-tibetano.md); ella, pendiente |
| Golden retriever | `perro_golden_retriever` | Chamán sanador | tótem | [él, hecho y prendido, con sus tres clases](golden-retriever.md); [ella, hecha y prendida, con sus tres clases](golden-retriever-hembra.md) |
| Labrador | `perro_labrador` | Brujo | báculo | [hechos y prendidos, él y ella](labrador.md) |
| Beagle | `perro_beagle` | Rastreador | escopeta, y según la rama pistolas o rifle | [hechos y prendidos, él y ella](beagle.md) |
| Rottweiler | `perro_rottweiler` | Berserker | dos hachas | pendiente |
| Pastor alemán | `perro_pastor_aleman` | Guardián | lanza y escudo | pendiente |
| Husky siberiano | `perro_husky_siberiano` | Ninja | ninjatō y shuriken | [macho hecho y prendido, con sus tres clases](husky-siberiano.md); hembra pendiente |

Salen de `juego3d/jugador/razas.gd` (`DATOS`) y `juego3d/combate/ataque_basico.gd` (`ARMA`). Cada raza tiene macho y hembra: la clase, las habilidades y el equipo son los mismos; cambia el modelo.

## Tamaño

El Maine Coon mide 2,3 bloques y es el más grande **de los gatos**: ningún gato lo pasa. Los demás gatos, entre 1,85 y 2,0. El Bobtail quedó en 1,95 él y 1,85 ella; el Siamés y el Angora, en 1,90 y 1,80. Como el cuerpo de este estilo es más angosto, con la misma altura se ven más chicos: por eso conviene subirles un poco. De los perros, el Mastín tibetano quedó en 2,30 bloques, como el Maine Coon y bastante más ancho; se mostró así en las láminas y el diseño se aprobó. El Labrador quedó en 2,0 él y 1,9 ella, tal como lo aprobó Rober en la lámina, y el Beagle en 1,85 y 1,75, también con su sí. El Husky macho quedó en 2,5, el más alto de todos: con 2,05, wAr lo encontró «muy chico, como muy flaco». De los demás perros no se ha dicho nada: preguntarle.

## Qué cambia de verdad en cada una

- **El arma decide las animaciones.** El arco, la ballesta y el rifle apuntan; las dagas, los puños y las hachas son dos; el escudo tapa el pecho. Lo primero es escribir su `espada()`: ver «El arma manda» en [../animacion.md](../animacion.md). Los monstruos ya resolvieron varias, en `herramientas/`: lanza y escudo en `gallo_espartano_pelea.py`, hacha a dos manos en `lobo_feroz_pelea.py`, bastón y hechizos en `buho_hechicero_clips.py`, espada a una mano con escudo en `erizo_espadachin_clips.py`.
- **El pelo.** Esfinge, Siamés, Beagle y Rottweiler no tienen melena que los vista: la forma del cuerpo y las manchas tienen que alcanzar solas.
- **La cola y las orejas** de cada raza dicen más que cualquier adorno. Empezar por la silueta.
- **La gracia.** Quién es, su secreto y qué hace cuando nadie lo mira: es propio de cada una y no se copia del Maine Coon.
- **Los ojos de los perros son de botón:** los pidió para el Golden Retriever y después para el Mastín tibetano (28-dic-2026). Hoy son seis para elegir, tres tallados y tres de botón: ver [personalizar.md](../personalizar.md). El Labrador y el Beagle son la excepción: Rober los aprobó con ojos como los de los gatos, verdes uno y miel el otro (31-dic-2026).
- El arreglo de `personaje_vivo.gd` ya está pagado: ver «Sumar otra raza» en [../al-juego.md](../al-juego.md).
