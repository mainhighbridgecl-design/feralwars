# Pasarlo al juego

## El archivo del juego

```bash
python3 herramientas/maine_coon_juego.py --horno=/tmp/gato.pkl      # escribe arte3d/vivos/gato_maine_coon/{modelo.glb, datos.json}: menos de dos minutos
python3 herramientas/maine_coon_efectos.py                          # efectos.glb: las piezas de las habilidades
```

Con el mismo código sale el mismo archivo, byte por byte: si `git` marca `modelo.glb` cambiado sin haber tocado nada, algo está distinto en la máquina.

**Un solo esqueleto** (230 huesos, 61 animaciones) y **una malla por cada cosa que se pone**, cada una en tres niveles: `cuerpo_0`, `cuerpo_1`, `cuerpo_2`, `armadura_0`… El juego muestra solo las que tocan.

| Triángulos | De cerca | Media | De lejos |
|---|---|---|---|
| Vestido completo | 35.200 | 14.500 | 4.000 |
| Sin nada | 33.600 | 14.300 | 3.900 |

El `.glb` pesa 25 MB desde que trae las trenzas y las marcas (antes, 21,8 MB, y 7,4 MB ya importado). Cuántos triángulos le tocan a cada parte está en `CUENTA`; qué se cuida más, en `pesos_cara()`, `medio()` y `lejos()`.

- La cara manda: ojos, pupilas y comisuras pesan el doble.
- La malla media es también la de quien juega en un celular viejo y se mira la espalda todo el rato: que la cola y la melena sigan siendo de pelo.
- **De lejos** se sacan párpados, bigotes, dientes y colgantes, y se agranda lo que hace la silueta. Los ojos se perdían: van dibujados aparte con diez triángulos cada uno.
- Al juntar caras, el color es el más votado por superficie; si no, la armadura azul salía dorada.
- Mirar siempre la malla de lejos **agrandada**, al lado de la de cerca: ahí aparecen los pies sueltos y la cara sin ojos.

`datos.json` le dice al juego lo que no puede adivinar: escala, por dónde va la hoja, los ejes de ojos y comisuras, y cuánto dura cada animación.

## Cómo entra sin tocar el resto

`juego3d/jugador/personaje_vivo.gd` decide todo. `razas.gd` devuelve cinco nodos vacíos, los «cuadros» de siempre, y el vivo va al lado; el resto del juego ni se entera.

- `jugador3d.gd` y `jugador_remoto.gd` tienen `contar_a(vivo)`: en cada cuadro le dicen cómo está (se mueve, a qué velocidad, vida, si pegó, si está montado, caído, aturdido). Él decide qué animación va.
- En retratos y visores nadie le cuenta: mira cuál de los cinco cuadros quedó a la vista.
- **Estados por peso:** nada, gesto, dolor, golpe, control, caído. Lo de menos peso no corta a lo de más, y cualquier orden del jugador corta un gesto.
- **Pegar mientras corre:** un segundo `AnimationPlayer` mueve solo las piernas (`PIERNAS`).
- **Estela del arma:** `estela_arma.gd` la saca del recorrido real de la hoja, entre los segundos de `ESTELAS`.
- La cara que el jugador eligió (ojos y boca) se suma encima, y casi se apaga mientras muestra una emoción.

Otros archivos con un gancho suyo, para no romperlos al unir ramas: `razas.gd`, `jugador3d.gd`, `camara3d.gd`, `jugador_remoto.gd`, `sincronia.gd`, `lanzador.gd`, `golpe_arma.gd`, `recetas.gd`, `estados.gd`, `monstruo3d.gd`, `principal3d.gd`, `historia_mundo.gd`, `visita_gremio.gd`, `astra/visor.gd`. Para verlos: `grep -rnE "\bVivo\b|\.vivo\b|contar_a|personajes_vivos|sobra\(\)" juego3d --include=*.gd`.

## Tamaño (el porte)

El tamaño se cambia en `Vivo.portes`: cuántas veces lo modelado. El Maine Coon va en 1,22, que son 2,3 bloques. No hay que hornear de nuevo.

Al cambiarlo tienen que ir con él, y ya lo hacen: el ritmo del paso (si no, patina), el nombre y los avisos (`sobra()`), la cámara (sube 0,40 y se aleja 0,35 por cada bloque de más; si se aleja más, en pantalla no se nota que creció), lo que sale de su cuerpo en las habilidades (`_porte` en `recetas_leon.gd`), las partículas del equipo y la silla de la montura (`SOBRE_SILLA`).

**No cambian** el choque, el alcance ni el daño: son los mismos para todas las razas.

- En retratos y fichas va a porte 1: el marco es de la medida de un gato común.
- Techo del mundo: los toldos de la feria empiezan a 2,39 y la puerta de la ciudad a 4,1. Pasar de 2,3 obliga a mirar los toldos.

## Rendimiento

Medido en el Maine Coon: 3,5 milésimas de segundo al armar uno, y entre 50 y 80 millonésimas por cuadro.

- Cada nivel de malla se elige por cuánto ocupa en la pantalla y por la calidad (`PIEL_ENTERA`, `PIEL_MEDIA`).
- Los que se ven chicos se animan cada 2 o 4 cuadros; los que no se ven, nada.
- `lod_bias = 128`: los niveles los elige este archivo y no Godot, que en los monstruos borraba piezas chicas.
- Pocos huesos de más: las piezas que nunca se mueven respecto de su madre se funden con ella (`al_juego.fundir`).

## Sumar otra raza

1. Escribir `arte3d/vivos/<bando>_<raza>/` con `modelo.glb`, `datos.json`, `efectos.glb` y `retrato.png`.
2. En `personaje_vivo.gd`, sumarla a `RAZAS`, a `portes` y a `apagadas` (en esa lista se queda hasta que la aprueben: mientras tanto sale de vóxeles). Ese número es un multiplicador: el alto que se quiere dividido por el alto con que se modeló. Para el alto, ver [razas/otras-razas.md](razas/otras-razas.md).
3. Lo que es solo suyo, en su entrada de `PROPIO`: alto, gracias, habilidades, estelas, qué gestos llevan el arma clavada (`clavado`), piernas, sonidos (`suena`) y por dónde da la vuelta el arma (`rodea`). Lo que no se escriba ahí queda como en el Maine Coon.
4. Sus habilidades, en un archivo propio copiado de `recetas_montana.gd` (o de `recetas_leon.gd`), y sumarlo en `recetas.gd`, en `con_esqueleto()`.
5. Su prueba: una escena como `pruebas/mastin_tibetano.tscn`, que usa el código de `pruebas/maine_coon.gd` con otra raza.
6. Cada raza puede elegir entre tres clases. Mientras las otras dos no tengan su ropa, su arma y sus gestos en el modelo nuevo (`Vivo.CLASES`, como el Maine Coon samurái y monje), con ellas sale de vóxeles: lo decide `Razas.es_vivo`. Hay dos caminos para hacérselas:
   - **Con la misma arma de base** (Maine Coon samurái y monje): mallas nuevas dentro de su `modelo.glb`, y se saca la mezcla de `arte3d/clases/indice.json`.
   - **Con otra arma y otra manera de moverse** (Mastín berserker y chamán): archivo aparte, `clase_<clase>.glb` y `.json`, con lo que cambia y nada más. Se prende y se apaga en `static var clases_apagadas`. Copiar lo de [razas/mastin-tibetano-clases.md](razas/mastin-tibetano-clases.md).
7. Si lleva algo ancho al lado (una puerta, un escudo), decir en `PROPIO` cuánto ocupa (`ancho`): en el celular, las cartas de elegir clase son angostas y lo cortaban.

Así entró el Mastín tibetano (28-dic-2026) sin cambiarle un número al Maine Coon. El hueso del arma se llama `Mandoble` en todas y va en la mano `I`: las herramientas y el juego lo buscan con ese nombre, aunque sea una maza.

En Python, lo que comparten las razas se copia aparte y se le cambian las constantes (`copia()` en `mastin_tibetano_copias.py`), en vez de tocar los archivos del Maine Coon: `PARES` de `choques.py` y las listas `DURO`, `FALDA` y `PELO` de `maine_coon_despeja.py`.

## Prenderlo

Cuando lo aprueben: sacar la raza de `static var apagadas` (o `static var hembras := true`, para la hembra de una raza de `CON_HEMBRA`) en `personaje_vivo.gd`, correr las pruebas de [pruebas-y-trampas.md](pruebas-y-trampas.md) y subir. Los dos Maine Coon, el Mastín tibetano macho y el Golden Retriever macho ya están prendidos; en las notas no consta que se hayan probado en un celular ni con el servidor de verdad.
