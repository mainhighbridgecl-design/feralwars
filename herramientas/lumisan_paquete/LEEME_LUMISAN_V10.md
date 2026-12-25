# Lumisán V10 · diseño, cantos y alcance

Mismo Lumisán, rehecho sobre el V9. Las reglas no cambian: radio de 4 bloques, 6 segundos, hasta 3 que lo reciben, y las mismas curas, maná, velocidad, esperas y ataques.

## Verlo

1. Descomprimir y abrir `project.godot` con Godot 4.8. La primera vez tarda unos segundos en importar.
2. F5. Pasa sola por los tres cantos.

Teclas: 1 Vida, 2 Maná, 3 Viento · Q coletazo, W burbuja · F reposo, V vuelo, C caminata · X siguiente animación · flechas mover a Lumisán · Z calidad (0 completa, 3 celular viejo) · R de nuevo. Arrastrar gira la cámara y la rueda acerca.

## Qué cambió

**Diseño**
- Piel blanda con luz propia para el juego (no se quema en blanco al sol), ojos violeta con brillo, párpados arriba y abajo, garganta y lengua.
- Seis branquias con flecos que ondean. Cada par sabe un canto: el de arriba Viento, el del medio Maná, el de abajo Vida. El par que canta se abre y se enciende.
- La gota de la frente, las luces del costado y la cola se prenden con cada nota. En la aleta de la cola va escrita la primera frase del Canto de Vida.
- Un diapasón con una gota de jade en el cuello.

**Cantos**
- Vida: brota un prado, con flores que se abren con cada pulso y pétalos en el aire.
- Maná: una laguna de luz con oleaje en el borde, lotos, gotas y burbujas.
- Viento: una corriente que gira, con remolinos, plumas y cintas de aire.
- De la boca salen las notas de la melodía de verdad. En cada pulso una nota vuela a cada aliado y florece encima de él; mientras está adentro se le marcan los pies.

**Alcance**
- La orilla de afuera de la línea gruesa es el límite exacto.
- El borde es un pentagrama con la melodía. La aguja da una vuelta en lo que dura el canto: cuando la cierra, se acabó.
- Una cortina baja marca el borde también con la cámara a ras de suelo.
- Hay seis flores, lotos o remolinos: se despierta uno con cada pulso.

## Usarlo en otro proyecto

Copiar la carpeta `lumisan/` completa.

```gdscript
var l = preload("res://lumisan/lumisan.gd").new()
add_child(l)
l.scale = Vector3.ONE * 0.62
l.anima(&"flotar")                       # cualquiera de las 39
l.cantar(&"canto_verde")                 # canta encima de lo que esté haciendo

var fx = preload("res://lumisan/cantos/cantos.gd").new()
add_child(fx)
fx.singer = l.boca
fx.start_song(&"canto_verde", l, 4.0, 6.0)
fx.set_recipients([dueno, aliado])       # cada cuadro: quiénes están adentro
fx.pulse_at(aliado.global_position, aliado)   # en cada pulso, uno por aliado
```

El código que ya usaba `efectos/lumisan_song_vfx.gd` sigue andando: tiene las mismas funciones. El detalle está en `efectos/LEEME_VFX.md`.

El esqueleto conserva los huesos del V9: un clip suyo queda en la misma pose (solo cambia la ruta: `Lumisan_Rig/Skeleton3D` ahora es `Skeleton3D`) y lo que se enganchaba a un hueso sigue en su lugar. Se suman huesos para ojos, párpados, garganta, lengua, puntas de branquias y colgante.

## Carpetas

- `lumisan/`: el modelo (`Lumisan_V10.glb`), su piel, su script y los cantos.
- `habilidades/`, `sonidos/` y `efectos/ataques_vfx.gd`: los del V9, iguales.
- `demo/`: el gato, el perro y el pasto de la demostración.
- `pruebas/`: comprobaciones (se corren sin abrir ventana; cada archivo dice cómo).
- `fuentes/`: los programas en Python que dibujan el modelo, los clips y los efectos. Los `.blend` del V9 siguen en su paquete.
