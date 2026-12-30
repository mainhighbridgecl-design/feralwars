# Bobtail japonés (samurái con katana), él y ella: cómo se hizo

Estado al 30-dic-2026: modelo, 62 animaciones, 15 habilidades con efectos, 43 sonidos cada uno y colores para elegir. En `main` y prendidos desde el 30-dic-2026, con el sí de Rober. Solo de Samurái: de Guerrero y de Arquero sigue de vóxeles.

## Qué es

- Personaje jugable, sin adjetivo ni personalidad inventada. Id `gato_rubio` (modelos `gato_gato_rubio` y `gato_gato_rubio_hembra`).
- Él: dorado y blanco, laca roja con cordón dorado, kabuto con cuernos de oro. Ella: tricolor, laca morada, flores de cerezo. Los dos llevan rabo de pompón, cuello de cordón trenzado con cascabel, katana y vaina.
- Su emblema es una flor de cerezo con una huella adentro. Sin equipo no lleva nada. Porte: él 1,95 bloques y ella 1,85.

## Archivos (herramientas/)

| Archivo | Qué hace |
|---|---|
| `bobtail_cuerpo.py`, `bobtail_ropa.py` | medidas, manchas, rabo, armadura, katana y vaina |
| `bobtail_vivo.py`, `bobtail_huesos.py` | ranuras, rarezas, formas para elegir, esqueleto, falda que esquiva la vaina |
| `bobtail_clips.py`, `bobtail_pelea.py`, `bobtail_gestos.py` | las 62 animaciones |
| `bobtail_trucos.py`, `bobtail_siluetas.py` | los efectos de las 15 habilidades y la silueta del Paso fugaz |
| `bobtail_sonidos.py` | sonidos `gb_` (él) y `gba_` (ella), y `SUENA`: cuándo entra cada uno |
| `bobtail_choques.py` | busca katana, vaina y suelo cruzados |
| `bobtail_tonos.py`, `bobtail_juego.py` | colores para elegir; modelo.glb, efectos.glb y datos.json |
| `bobtail_pelicula/` | jardín de cerezos, escenas, música, montaje, láminas y retrato |

Van encima de `negro_*.py`, `mau_*.py` y `esfinge*.py`: hacen falta en la misma carpeta.

## Lo que hay que saber

- La hoja sale de la vaina y vuelve a entrar en cada corte de iai: por eso la vaina es un hueso aparte (`Vaina`, en la cadera) y gira hacia afuera al montar o sentarse, o entra en la pierna.
- La falda se cuelga alrededor de la vaina (`con_vaina`). Al sacarla 1,4 cm del cuerpo dejó de rozar.
- Las habilidades pegan a los 0,20 s. Corte en cruz, a los 0,20 y 0,45. Onda de filo, a los 0,45. Tormenta de cerezos, cada 0,375 s, y envaina con «¡clac!» a los 3,30.
- El rosado es de la katana, el dorado del ki, el rojo del grito y el blanco de la luna. Los pétalos siguen siempre al filo.
- El pelo muy blanco se quema con la luz del jardín: «Blanco nieve» va un punto más gris de lo que uno pondría.
- El estandarte del Duelo se planta detrás del rival. Delante, lo tapaba.

## En el juego

- `PROPIO` en `personaje_vivo.gd`: la katana es el hueso `Mandoble`, como en todos, y `tajos` hace que cada básico dibuje los suyos.
- `juego3d/habilidades/recetas_bobtail.gd` es `bobtail_trucos.py` pasado al juego. **Solo para él:** el Maine Coon samurái usa las mismas habilidades (`gato_rubio__*`) y conserva sus efectos de siempre. Lo decide `es_el()`.
- `samurai.gd` le pide a ese archivo el corte limpio (el cuarto golpe) y avisa al aro de la guardia cuando algo le pega.
- «samurai» también está en `Vivo.CLASES`: `montar` trata la clase de siempre, dicha por su nombre, como ninguna.
- `_del_arma` acepta varias gracias separadas por un espacio.
- Prueba: `pruebas/bobtail.tscn` y `bobtail_hembra.tscn`.

## Falta

- Verlo en un celular y con el servidor de verdad. Los sonidos se midieron, pero nadie los escuchó.
- Guerrero y Arquero, si Rober los pide.

## Dos cosas que se veían mal y cómo se arreglaron

- **Colmillos:** en este hocico blanco y angosto, los del gato negro colgaban sobre la barbilla al abrir la boca. `bobtail_cuerpo.colmillos()` los lleva hacia el medio, los acorta y los mete 1,2 cm. Mirar siempre la risa, el enojo y la sorpresa de cerca.
- **Casco:** la cabeza que tapa se saca del modelo, y por la rendija de la visera se veía el cielo. `bobtail_juego.py` le pone un forro por dentro.
- **Pétalos en el juego:** van sin sombra y con sus propios colores; con la luz de la escena parecían hojas secas. Los haces de luz, casi transparentes (0,05), o se ven como una caja.
