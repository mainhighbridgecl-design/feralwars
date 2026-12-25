# El modelo: piezas y ropa

`herramientas/maine_coon_vivo.py` arma el gato que se mueve. Reutiliza las medidas, la paleta y las piezas del boceto (`maine_coon.py`) y las parte en 222 piezas con su pivote. Vestido tiene 107 mil triángulos antes de aligerarlo para el juego.

```bash
python3 herramientas/maine_coon_vivo.py salida.glb --quieto                       # solo el modelo, sin animar
python3 herramientas/maine_coon_vivo.py salida.glb --solo=Idle,Ataque1 --luz=40   # con unas pocas animaciones
#   --rareza=normal|superior|epico|legendario   --sin=casco,arma
```

## Las piezas que espera el esqueleto

`bipedo.py` busca estos nombres; las que falten se saltan. Con `D` (su izquierda, +X) e `I` (su derecha, −X) al final:

- Cuerpo: `Cadera` → `Torso` → `Pecho`, `Cuello` → `Cabeza` → `Mandibula`, `Nariz`.
- Cara, por lado: `Ojo`, `Pupila`, `Parpado`, `Ceja`, `Oreja`, `Bigotes`, `Feliz` (ojos cerrados de contento).
- Brazo: `Hombro` → `Brazo` → `Antebrazo` → `Mano` → `Dedos` → `Puntas`, y `Pulgar`.
- Pierna: `Muslo` → `Canilla` → `Pie` → `Garra`.

Lo propio del Maine Coon, que mueve `extras()` en `maine_coon_huesos.py`:

- Cara: `Hocico`, `Comisura`, `Colmillo`, `Mejilla`, `ParpadoB` (el de abajo), `PupilaG` (la redonda, encima de la raya), `Rubor`, `Arrugas`, `Dientes`, `Lengua0` y `Lengua1`.
- Pelo: `Gola0-7` y `Gorja0-7` (la melena en gajos: unos siguen al pecho y otros al cuello), `NucaA0-4`, `NucaB0-4`, `Patilla`, `Copete`, `Trenza0-2`.
- Cola: `Cola0-8`, y `ColaE1-8`, el mismo tramo con los pelos parados, escondido hasta que se asusta.
- Capa: una sola pieza blanda, `Manta`, doblada por 28 huesos (`Manta3_0`…`Manta12_12`).
- Ropa con movimiento propio: `Hombrera`, `Rodillera`, `Faldon0-5`, `Tabardo`, `Ovillo`, `Bolsa`, `Sardina`, `Mandoble` → `Cinta` → `Cascabel`, `Ala`, `AlaP`, `Halo`.

Mantener estos nombres en las otras razas: así `bipedo.py`, `choques.py` y `personaje_vivo.gd` sirven casi sin cambios.

Una pieza escondida nace con escala 0,002 y cada animación la prende donde le sirve. Todo lo que aparece y desaparece (corazones, gotas, polvo) se hace así.

## La caja de herramientas

| Para | Usar | Está en |
|---|---|---|
| Volumen de carne o hueso: secciones redondeadas a lo largo de una línea | `m.loft`, `m.hueso`, `ovalo` | `prismas.py` |
| Mechón corto, uña, hoja, pluma | `m.mechon` (con quilla, para que agarre luz) | `prismas.py` |
| Mechón largo que hace una S (melena, cola, pechera) | `guedeja` | `maine_coon.py` |
| Filas de pelo que se tapan sobre una superficie | `pelo`, `anillo`, `raya` | `maine_coon_pelaje.py` |
| Chapa de armadura recortada, con canto y ribete | `placa`, `bisel`, `ribete`, `linea` | `placas.py` |
| Dibujo sobre algo ya hecho: cicatriz, rayas, boca | `m.pegar` (tira rayos) + `m.trazo` | `prismas.py` |
| Bola, argolla, cuerda trenzada, costura, paño | `bola`, `aro`, `cuerda`, `costura`, `tela` | `raton_ladron.py` |

Las armaduras se hacen con una función `f(u, v)` que da la superficie, y la chapa se recorta en ese plano. Coraza de **varias láminas que se montan**, no de una pieza: es lo que la hace creíble.

## Ranuras: lo que se pone y se saca

El juego tiene cinco: `casco`, `armadura`, `pantalones`, `zapatos`, `arma`. En el modelo, cada cara lleva su ranura en el nombre del material (`Metal|armadura`).

- `viste(m, ranura, función, ...)` corre la función y anota todo lo que dibujó en esa ranura. La ranura puede ser también una función de la cara: así una oreja queda en el cuerpo y su argolla de metal en el casco.
- **Sin ranura = se ve siempre.** Ahí va solo cuerpo: cara, melena, cola, manos.
- `sin_<ranura>` es lo que se ve cuando NO la lleva: el pelo que la ropa tapa.
- `<ranura>_epico` y `<ranura>_legendario` son adornos que se suman (cristales de amatista; alas de luz, sol detrás de la cabeza y alitas en los tobillos).

Reparto del Maine Coon, en `armar()`:

| Ranura | Qué trae |
|---|---|
| armadura | coraza, dos hombreras, brazal de acero a un lado y vendas con lana al otro, y la mantita |
| pantalones | cinto, faldones, tabardo, grebas y rodilleras, bolsa con sardina, ovillo |
| zapatos | botas abiertas, con las uñas afuera |
| casco | punta de acero sobre el ceño y cresta de hojas de oro, argollas de la oreja y cuentas de la trenza |
| arma | mandoble con su cascabel |

El casco deja libres orejas, cara y melena. Si las tapa, deja de ser él.

### Sumar o mover un objeto

1. Dibujarlo en una función y llamarla con `viste` en su ranura, dentro de `armar()`. Si se mueve solo, darle pieza propia y sumarlo a los resortes (`inercia()` en `maine_coon_huesos.py`).
2. Darle su parte de triángulos en `CUENTA` (`maine_coon_juego.py`) y decidir si cambia de color con la rareza. La capa, las argollas y las cuentas no cambian.
3. Si va cerca de los brazos o del arma, pasar `choques.py`.
4. Comparar fotos del vestido de antes y el de ahora: lo que no se quiso cambiar tiene que salir igual.
5. Probar rarezas mezcladas y partes sueltas (solo casco, solo armadura, solo pantalones), de frente y de espaldas.

El cuerpo va **siempre más chico que la armadura**: así las mismas animaciones y los mismos ajustes de la espada sirven con ropa y sin ropa.

## Colores de rareza

No son otro modelo. `UV.x` dice de qué está hecha cada cara (1 acero, 2 oro, 3 tela, 4 cuero, 5 hoja, 6 filo, en octavos) y `UV.y` qué tan clara es respecto de las de su clase. `juego3d/materiales/personaje.gdshader` la vuelve a pintar: 0 normal, 1 superior (los colores del modelo), 2 épico, 3 legendario. El alfa del color dice de qué es: 1 pelo, 0,8 metal, menos de 0,55 brilla.

El rol se deduce del material y del tono (`rol()` en `maine_coon_juego.py`). Si una raza usa otros colores base, revisar esos rangos: un acero verde no se reconocería.

## La sombra se hornea dos veces

`luz()` oscurece los rincones según lo que lleve puesto: el cuerpo se sombrea sin la ropa, y la ropa con el cuerpo debajo. Con una sola pasada, al sacarle el peto quedaba con el pecho negro.

## Furia: fuego pegado al cuerpo

`furia_viva()` planta lenguas de fuego en la melena, el jopo, la punta de la cola y el filo, en tres capas (naranja, dorada y amarilla clara). Cada punto guarda en `UV` a qué altura de la llama está y cuánto se aparta del medio, y en `UV2` su capa y su momento. `llamas_vivas.gdshader` las alarga y las acorta sin mover huesos. En la gola se saltan las del mentón, que tapaban la boca.
