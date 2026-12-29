# Mau egipcio (gato arquero), él y ella: cómo se hizo

El primero que pelea con arco. Estado al 28-dic-2026: modelo, 62 animaciones, 15 habilidades, 64 sonidos, retratos y colores para elegir, en `main` y **prendidos los dos**, con el sí de Rober («Si el Mau y todo lo hecho a main», 27-dic).

**Para apagarlo**, si algo sale mal: poner `"gato_mau_egipcio"` en `static var apagadas`, en `juego3d/jugador/personaje_vivo.gd`. Vuelve a sus cuadros de vóxeles, y sus flechas y habilidades, a las de antes.

Solo de Arquero: de Ladrón y de Guerrero sigue de vóxeles, porque esas dos clases no tienen ropa ni gestos en este modelo.

## Qué es

- Personaje jugable, sin adjetivo ni personalidad inventada: gato Mau egipcio con temática de arquero. Él plateado con manchas, plumas de halcón, bufanda roja y media capa verde. Ella bronce con manchas, collar ancho, escarabajo y capa turquesa.
- Sin equipo no lleva nada. Gorro o diadema, ropa, capa, arco y carcaj aparecen con su ranura.
- Porte: él 1,95 bloques y ella 1,85 (Maine Coon 2,3 y 2,2; Esfinge 2,0 y 1,9). Fue una propuesta que Rober no objetó.
- El arco va en su mano izquierda, la derecha tira. El carcaj, al hombro derecho; por eso la capa cae solo por la izquierda y la cola sale hacia el otro lado.

## Archivos (herramientas/)

| Archivo | Qué hace |
|---|---|
| `mau_cuerpo.py` | cuerpo de una pieza con manchas pintadas; cabeza; cola; formas para elegir |
| `mau_pelo.py` | los mechones de todo el cuerpo y cómo ceden a la ropa |
| `mau_ropa.py` | la ropa de los dos, arco, carcaj y flechas |
| `mau_vivo.py` | ranuras, rarezas, efectos de emoción, `RASGOS` (marca y mechón) |
| `mau_huesos.py` | esqueleto, telas y `Cuerda`: el arco que se dobla sin que la cuerda cambie de largo |
| `mau_clips.py`, `mau_pelea.py`, `mau_gestos.py` | las 62 animaciones; `SALE` dice cuándo y de dónde sale cada flecha |
| `mau_disparos.py` | los efectos de las 15 habilidades con las medidas y los tiempos del juego |
| `mau_sonidos.py` | 32 sonidos por personaje y `SUENA`, cuándo entra cada uno |
| `mau_choques.py` | busca cruces del arco, la cuerda, la flecha, las manos y el carcaj |
| `mau_tonos.py` | pelo, manchas, dibujo, ojos y nariz que elige el jugador |
| `mau_juego.py` | escribe modelo.glb (3 niveles, 4 rarezas, formas), efectos.glb y datos.json |
| `mau_pelicula/` | patio, escenas, música, montaje y láminas, con el render propio del Esfinge |

Usa como base los `esfinge*.py`: hacen falta en la misma carpeta.

## El pelo: todos los jugables llevan el mechón del Maine Coon

- **Lo que pasó:** la primera versión llevaba pelo corto de verdad, miles de mechoncitos pegados. Rober la vio al lado del Maine Coon y dijo que no se parecía: tenía razón, parecían escamas. La raza manda en el dibujo y en el largo, no en la forma del mechón. Antes de animar, hacer la lámina de los dos juntos sin armadura, de frente y de espaldas (`laminas.py ... pelo`).
- **La forma (`mau_pelo.matas`):** la guedeja del Maine Coon, que nace levantada y cae en punta. Medidas del Mau: tronco 0,17 de largo y 0,05 de medio ancho, brazos 0,15 y 0,12, muslos 0,16, nuca hasta 0,24, cola 0,15. Con el largo cerca de 3,4 veces el medio ancho ya no parece piña ni escama.
- **Dónde:** vueltas trabadas en tronco, brazos, piernas y cola; gola corta; pechera con mechones largos que se juntan en punta; mejillas; flecos en talón y empeine. En la frente nacen chicos y crecen hacia la nuca: si parten grandes, parece una gorra.
- **El dibujo:** cada mechón es de un solo tipo (pelo, mancha o claro), mirado a media altura, que es lo que se ve. En antebrazo y canilla, una vuelta sí y otra no es barra.
- **El peso:** cada mechón se mueve entero con la piel de su raíz (`pega`). Pesado punto por punto se estira al doblar el codo.
- **Con ropa (`despeja`):** el mechón que toca una prenda pasa a `sin_<prenda>` y en su lugar queda pelo corto en `con_<prenda>`, una ranura nueva que se muestra solo con esa prenda puesta. El juego tiene que prenderla y apagarla al revés que `sin_<prenda>`.
- **La cola gruesa obliga a rehacer las telas:** la capa choca ahora con una cola de 0,16 de radio (`choques_capa`), y el piso de la cola subió.
- **De lejos (`baratos` en `mau_juego.py`):** los mechones no se aligeran, se dibujan de nuevo con 17, 6 o 2 caras. Así no se rompe la silueta en ningún nivel.
- **Colores para elegir:** la clase (pelo o mancha) sale del tipo del mechón, guardado en la malla (`MK`), y no de su claridad: la punta de un mechón oscuro es clara y se pintaba de otro color.

## Arco: lo que hay que saber

- La cuerda no se estira: se busca el doblez de las palas que la deja del mismo largo (`Cuerda.dobla`).
- Las reglas del golpe básico piden que la flecha salga a los 0,32 s, y las habilidades sin carga, a los 0,20 s. El dibujo del arco tiene que empezar en el primer cuadro.
- Suelta, la cuerda cruzaba la cara cada vez que iba a buscar otra flecha. Ahora cede: `BULTOS` son esferas de cabeza, hocico, pecho y cadera, y la muesca se corre hasta quedar afuera, como una cuerda apoyada.
- Al disparar, la cuerda va por el costado del brazal y no por el antebrazo.
- El arco a la altura de la cara tapa los ojos: inclinarlo (`alto=(-.80, .60, .05)`).

## Errores que costaron tiempo

- **Medidas del modelo entero y del achicado.** La piel guardada va multiplicada por 0,78 y los huesos trabajan en la medida entera. Las primeras esferas de `BULTOS` salieron de la piel guardada, quedaron a la altura del cuello y no hacían nada. No salta ningún error.
- **La versión de lejos perdía brazos, una oreja y el arco.** Con un error parejo, los miles de mechones se comían la cuenta. Arreglo en `aligera()`: cada pieza tiene su cuota según su superficie y cuánto importa, y los mechones van aparte, en `baratos()`.
- Rendijas en el cuello y la cintura de media distancia y de lejos: la piel que se saca con la ropa ahora se mete 8 y 12 cm debajo de la vecina, no 4.
- El pico del gorro de halcón parecía un plátano: corto, con gancho y con ojo a cada lado.
- El collar de ella en pétalos de verdad pesaba 41.000 triángulos. `gota()` los hace con ocho.
- Pluma y escarabajo de los gestos no se veían a la distancia del juego: van más grandes que lo real.

- **La oreja mordida salía hueca.** `a_la_vista()` saca las caras que nunca se ven, y miraba la oreja entera y la mordida puestas a la vez: la entera tapaba a la otra. Las formas que se excluyen se miran de a una.
- **Los tonos muy claros se queman al sol del juego.** Los que se eligen no pasan de 0,70 el medio y 0,775 lo claro.

## En el juego

- `PROPIO` en `personaje_vivo.gd`: `tira` (su arma dispara: `punta_arma()` es la flecha puesta en la cuerda), `cadenas` con el hueso `Arco` en la mano D, sin estelas. `piernas` va vacío y se arma solo con lo que cuelga de la cadera.
- Los colores van por clase de cara, igual que el Esfinge (`por_clase` en `personaje.gdshader`). `base`, dentro de `tonos`, es su pelo de siempre: con él se tapan las manchas que no van.
- `con_<prenda>` es la ranura del pelo aplastado: se ve solo con esa prenda puesta.
- **Disparo cargado:** `Lanzador.tension()` dice cuántos segundos lleva tirando, `contar_a` se lo pasa (`tensando`) y `_tensar()` toca la animación, que se queda en `Cargado` hasta que suelte. Los demás jugadores lo ven soltar, pero no tensar: por la red no llega.
- El golpe de siempre sale del arco (`AtaqueBasico.disparar`, con `quien`) y tarda lo mismo que antes.

### `recetas_mau.gd`

- Cada habilidad es una función del segundo que pone las piezas de `efectos.glb`, con la misma cuenta que `mau_disparos.py`. `Obra` las junta en una malla repetida por pieza.
- Las estelas y los haces van mezclados y sin neblina (`disable_fog`). Sumados (`blend_add`), con la neblina del juego, se veían blancos.
- La Enredadera y la Trampa dibujan sus propias ramas y duran lo que dura el estado `enredado`. Mientras tanto, la marca `amarra_propia` en el objetivo hace que `estados.gd` no ponga sus cubitos.
- El área de Tormenta, Lluvia y Enjambre empieza a pegar cuando llegan las primeras flechas o los escarabajos (`ctx["t_impacto"]`): entre 0,4 y 0,6 s después de soltar.
- Con el Ojo del halcón sus flechas salen doradas mientras dura.

### Probarlo

- `pruebas/mau_egipcio.tscn` y `mau_egipcio_hembra.tscn`. Con `PRUEBA=1` se revisan solas.
- **Con `--headless --fixed-fps 60` la prueba entera tarda 20 segundos** y no falla por un computador lento. Sirve para todas las razas. Las que miden con el reloj de verdad (`basicos`, `arqueros`) fallan así, también sin estos cambios.
- `DISPAROS=/carpeta` saca una hilera de fotos de cada habilidad (`CUALES=` para unas pocas), y `PANTALLA=/carpeta`, una de cada pestaña de personalizar.

## Falta

- Verlo en un celular y con el servidor de verdad. Nadie lo ha oído dentro del juego.
- Que los demás jugadores lo vean tensar el Disparo cargado.
- Sus otras dos clases, Ladrón y Guerrero.
