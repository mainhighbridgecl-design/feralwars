# Bastionte V4 · diseño, vida y efectos

El mismo Bastionte, rehecho sobre el V3. Conserva sus 30 animaciones con sus nombres, su duración y el segundo exacto de cada golpe, y sus 36 sonidos. Las reglas de combate siguen afuera, como antes.

## Verlo

1. Descomprimir y abrir `project.godot` con Godot 4.8. La primera vez tarda unos segundos en importar.
2. F5. Pasa solo por sus habilidades y emociones, con cinco ratones de práctica.

Teclas: 1 barrido, 2 estocada, 3 embestida, 4 pisotón, 5 provocación, 6 escudo (G le pega), 7 interceptar, 8 recibe un golpe, 9 cae y se levanta · X las 30 animaciones · B con o sin vigía · Z calidad (0 completa, 3 celular viejo) · flechas lo mueven y Mayús corre · R de nuevo. Arrastrar gira la cámara y la rueda acerca.

## Qué cambió

**Diseño**
- Cuerpo de músculo con pliegues y una cara que se mueve: párpados, cejas de piedra, ollares, boca y lengua.
- Losas de piedra talladas, con las grietas pegadas con oro. Cada veta es un golpe que recibió por su dueño: también el cuerno y una oreja cosida.
- En el lomo lleva una torre con bandera y un pajarito vigía. Al cuello, la llave del bastión. Entre las losas le creció musgo y una flor.

**Vida**
- Respira, parpadea, huele, mira a quien se le diga y mueve cada oreja por su cuenta. Las losas se sacuden cuando corre o cae.
- El vigía tiene su propia vida: mira a tirones, se agacha con el escudo, vuela en la alegría, se esconde con el miedo y, si Bastionte cae, baja a cuidarlo.
- El cuerpo y la cabeza hacen el mismo recorrido que en el V3. Las patas ahora pisan sin resbalar, y al dormir se echa en el suelo (antes quedaba en el aire).

**Habilidades**
- Provocación: una muralla dorada que se abre desde el rugido, con flechas que apuntan a él.
- Escudo: las losas de su lomo, en grande. Donde le pegan, se enciende.
- Interceptar: brota un pedazo de muralla donde cae.
- Embestida: onda de proa en el cuerno y el suelo partido al chocar.
- Barrido y estocada: cada uno con la forma de su golpe.
- Pisotón: el suelo se rompe en placas y las junturas se rellenan de oro.
- Al caer se le apaga el oro; al levantarse le vuelve.

## Usarlo en otro proyecto

Copiar la carpeta `bastionte/` completa.

```gdscript
var b = preload("res://bastionte/bastionte.gd").new()
add_child(b)
b.anima(&"escudo")            # cualquiera de las 30; el sonido y los efectos salen solos
b.mira_a = jugador            # lo sigue con la cabeza cuando está tranquilo
b.evento.connect(func(clip, que):
	if que == &"impacto_pisoton":
		pass                  # acá el juego hace el daño
)
b.escudo_golpe(donde)         # un golpe que paró el escudo
b.golpe_en(donde)             # le pegaron ahí: el oro se enciende
```

Opcional: `calidad`, `con_vigia`, `con_sonido`, `con_efectos`, `se_entretiene` (hace cosas solo mientras espera), `vuelve` (vuelve a la espera al terminar) y `ground_height`.

El frente es +Z y el ancla está en el suelo. El modelo mide lo mismo que antes y se mueve en el lugar: la embestida y el salto los desplaza el juego, como en el V3.

**Si ya se usaba el V3**
- El código que cargaba `efectos/bastionte_vfx.gd` sigue andando: tiene las mismas funciones (`efectos/LEEME_VFX.md`).
- Los 22 huesos de antes tienen los mismos nombres y ejes. Ahora van en un `Skeleton3D`; `Rig_Cabeza` sigue siendo un nodo donde enganchar cosas (`b.cabeza`).
- El modelo necesita su piel (`piel_bastionte.gdshader`), que `bastionte.gd` le pone solo. Sin ella se ve con los colores equivocados.

## Carpetas

- `bastionte/`: el modelo (`Bastionte_V4.glb`), su piel, su script, sus efectos y sus sonidos.
- `efectos/`, `sonidos/` y `manifest.json`: los nombres y archivos del V3, para el código que ya los usaba.
- `demo/`: el gato, el ratón y el pasto de la demostración.
- `pruebas/`: comprobaciones (se corren sin abrir ventana; cada archivo dice cómo).
- `fuentes/`: los programas en Python que dibujan el modelo, las animaciones y los efectos. El `.blend` del V3 sigue en su paquete.
