# Que nada se atraviese

Es lo primero que se nota jugando. La espada al hombro cruzaba la hombrera **todo el tiempo**, y Rober lo vio enseguida. Revisarlo antes de mostrar cualquier personaje con arma, capa o cola.

## Medir

`choques.py` llena cada pieza de cubitos de 7 mm y dice, cuadro por cuadro, qué se mete en qué, cuánto y en qué segundo. Las 61 animaciones, en un minuto.

```bash
python3 herramientas/al_juego.py hornear maine_coon_vivo /tmp/gato.pkl
python3 herramientas/choques.py /tmp/gato.pkl maine_coon_vivo                          # todo
python3 herramientas/choques.py /tmp/gato.pkl maine_coon_vivo --solo=Idle,Ataque1       # unas pocas
python3 herramientas/choques.py /tmp/gato.pkl maine_coon_vivo --tela=Manta              # por dónde asoma el cuerpo a través de la capa
python3 herramientas/choques.py /tmp/gato.pkl maine_coon_vivo --juego=/tmp/poses.bin    # lo que pasó de verdad en una partida
```

- `--juego` lee lo que graba `pruebas/maine_coon.tscn` con `POSES=/tmp/poses.bin`: un minuto y medio pegando quieto, corriendo y saltando, lanzando todo y cortando gestos. Ahí aparecen los cruces de **las mezclas entre animaciones**, que en cada clip por separado no existen.
- `PARES`, en `choques.py`, dice qué se compara con qué y cuánto se perdona. Con otra arma u otra ropa, cambiar ahí los nombres.
- En los clips sin arma (`Libre`, `…_libre`, `Zarpazo`) no hacer caso de las líneas de «espada»: ahí no se ve.
- Buscar primero **lo que dura**: un cruce en el reposo o al correr se ve siempre; uno en medio de un golpe dura un instante.

Resultado del Maine Coon en una partida: de 2.677 cuadros con la espada adentro de algo bajó a 142, de 4.758.

**Para comparar.** Así está el Maine Coon hoy (25-dic-2026, commit d017919), sumando las 61 animaciones, unos 3.200 cuadros, y sin contar la espada en los clips donde no la lleva. Si después de un cambio un número sube, algo empeoró:

| Qué | Cuadros | Lo peor |
|---|---|---|
| Hombrera en la cabeza | 1.253 | 5,8 cm, Tajo_giratorio a los 0,16 s |
| Espada en los brazos | 420 | 4,1 cm, Tajo_doble a los 0,20 |
| Cola en las piernas | 395 | 11,2 cm, Se_sienta a los 0,87 |
| Mano izquierda en el cuerpo | 277 | 5,1 cm, Aplastante a los 0,03 |
| Antebrazo izquierdo en el cuerpo | 188 | 4,1 cm, Ataque3 a los 0,30 |
| Espada en el tronco | 166 | 4,2 cm, Torbellino a los 1,98 |
| Espada en la cabeza | 107 | 4,1 cm, Partidor a los 0,17 |
| Mano derecha en el cuerpo | 105 | 4,4 cm, Se_duerme a los 1,90 |
| Antebrazo derecho en el cuerpo | 55 | 5,6 cm, Tajo_doble a los 0,39 |
| Espada en la hombrera | 32 | 5,1 cm, Furia a los 0,07 |
| Cuerpo a través de la capa (`--tela`) | 106 | Caido, Victoria y Aplastante; 31 clips salen limpios |

## Arreglar, en este orden

1. **La postura.** Si la pose está mal, ninguna corrección la salva.
   - Arma al hombro: la hoja acostada **encima** de la hombrera y el mango adelante, con la mano a la vista.
   - Dos manos apuntando derecho al frente no caben delante del pecho: con una sola, o más adelante y menos inclinado.
   - En los golpes de arriba abajo, las manos bajan por delante de la cara.
2. **El camino entre dos posturas.** Las manos en arco (`arco=`), no en línea recta. Si pasa de un lado al otro, una clave intermedia por delante del cuerpo.
3. **La tabla de ajustes.** `python3 herramientas/maine_coon_despeja.py [Clip,Clip]` busca en cada cuadro el movimiento más chico que saca lo hundido (medio minuto para un golpe): corre y gira la espada, corre las manos, abre los codos, corre las hombreras. Lo reparte entre los cuadros vecinos y lo guarda en `maine_coon_despeja.json`, que se suma a lo animado a mano. Al final dice cuáles no pudo: esos piden otra postura.
4. **La mano izquierda, al final.** Se pega al mango según dónde quedó la espada (`dosm`), así no se despega con los ajustes.

Después hay que hornear de nuevo y volver a medir.

Antes de hornear, dos revisiones que ahorran minutos: que ningún efecto nombre una pieza que no existe (correr cada `fx` por todo su clip y comparar los nombres con `e.padre`; si falta una, el horneado muere a los cuatro minutos), y que la tabla de ajustes traiga todos los clips con su nombre de ahora (si se cambia el nombre de uno, cambiarlo también en el `.json`).

## En el juego

- Si el jugador corta un gesto con la espada clavada, la espada **aparece al tiro** en el hombro (`_al_tiro`, `_arma_en_la_mano`). Mezclarla como al resto hacía que la hoja barriera la cabeza y el pecho.
- Para bailar, la clava (`Planta`), baila y la recoge (`Recoge`).

## Capa y cola

- El molde de la capa se arma **sin** los choques de la cola: con ellos quedaba colgada encima y salía doblada.
- 28 huesos (empezó con 15) y choque también para brazos y manos.
- Al empezar y al terminar un clip la tela viene mezclada con la del reposo, y los brazos la cruzaban. `Mantita.corrige` la deja otra vez por fuera.
- El pelo que nace debajo de la capa, corto y pegado a la espalda.
- La cola choca con piernas y caderas, con su propio grosor sumado.

## Mirar, además de medir

- **Un arreglo puede romper otra cosa.** Al agrandar los choques de la capa, la espalda quedó peor que antes, y la cuenta no lo decía: una chapa fina se cruza entera con 1 cm. Por eso `--tela` cuenta puntos y no hondura.
- Después de cada cambio, las mismas fotos de espaldas que antes del cambio.
- Para saber qué mechón cruza la capa, pintar cada pieza de un color:

```python
import sys, zlib, colorsys, numpy as np, cv2
sys.path.insert(0, 'herramientas')
import al_juego as A, choques as K, vista_rapida as V
m = A.cargar('/tmp/gato.pkl', 'maine_coon_vivo'); ch = K.Choques(m, 'superior'); D = V.triangulos(ch)      # ropa '' = sin nada
tono = lambda n: colorsys.hsv_to_rgb(zlib.crc32(n.encode()) % 997/997, .8, .9)
D = {n: (T, np.tile(tono(n), (len(T), 1))) for n, (T, _) in D.items()}
C = {c[0].replace('_loop', ''): c for c in m.clips}
cv2.imwrite('/tmp/ids.png', V.pinta(ch, D, *ch.mundo(C['Idle'][2](1.0)), 180))                            # clip, segundo y giro
```
