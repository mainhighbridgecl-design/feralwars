# Pruebas y trampas

## Godot

Solo la **4.7.2**. `graba_godot.py`, `foto_godot.py` y `revisa_gd.py` bajan la 4.8 por su cuenta: no correrlas. Hace falta el proyecto completo (la prueba usa medio juego), y la primera importación tarda.

```bash
<godot> --headless --path . --import                                                          # repetir hasta que termine en 0
PRUEBA=1 <godot> --headless --path . --fixed-fps 60 res://pruebas/maine_coon.tscn            # se revisa sola: dice «LISTO: 0 fallas»
FOTOS=/tmp/fotos TOMAS="Ataque1:0.3:35:10:3:S,Idle:1:180:10:3:0" xvfb-run -a -s "-screen 0 1280x720x24" \
  <godot> --path . --rendering-method gl_compatibility --rendering-driver opengl3 --resolution 1280x720 --fixed-fps 30 res://pruebas/maine_coon.tscn
```

- La carpeta de `FOTOS` tiene que existir. `TOMAS` es animación : segundo : giro : altura : distancia : ropa : calidad : ojos : boca. La ropa va en letras: `0` nada, `N` normal, `S` superior, `E` épica, `L` legendaria; una para todo, o cinco (casco, armadura, pantalones, zapatos, arma).
- Un `.gdignore` local en `arte3d/pruebas` (sin subirlo) baja la importación de cerca de una hora a pocos minutos.

**Para jugar con él a mano:** abrir `pruebas/maine_coon.tscn` y apretar F6. WASD corre, Espacio salta, J pega, 1 a 0 y U I O P L las habilidades, F1 a F12 las emociones, T cambia la ropa, C la calidad, H le pegan, K se cae, G gana. Es la forma más fácil de que Rober lo pruebe sin prenderlo en el juego.

## Antes de subir un cambio

- [ ] `pruebas/maine_coon.tscn` con `PRUEBA=1`: cero fallas.
- [ ] `pruebas/maine_coon_hembra.tscn` con `PRUEBA=1`: cero fallas. Usa el mismo código que él.
- [ ] Con el personaje prendido **y** apagado: `tecnicas`, `casteo`, `geometria_combate`, `monturas_vivas`, `visita`, `interfaz`, `integracion_astra`, `personalizar`, `peluqueria`, `clases_raza`, y `quest_clase` con `RAZA=<bando>_<raza>` (`clases_raza` fue la que avisó que el Mastín, de berserker, salía con la maza y sin gestos).
- [ ] `choques.py` entero, y las mismas fotos de espaldas de antes.
- [ ] La malla de lejos, agrandada.
- [ ] Vestido, sin nada y con partes sueltas.
- [ ] `git fetch` y unir antes de empujar: otras cuentas suben a la misma hora.
- [ ] El personaje nuevo sigue apagado, salvo que Rober o wAr hayan dicho que se prende.

## Trampas que ya costaron tiempo

**Modelo**

- `D` es SU izquierda. Mirándolo de frente, queda a la derecha de la foto.
- Los colores van en bytes sRGB, como todos los modelos del juego. Escritos como pide el formato, se ven oscuros y saturados.
- Al simplificar, una cara con dos colores se queda con cualquiera: por eso el rol viaja en el alfa mientras se aligera.
- Tras cambiar un `.glb` hay que importar otra vez, o la foto sale del modelo viejo.

**Animación**

- Un golpe a 30 cuadros pierde la punta: 60 y `_x2`.
- Un efecto que no se apaga antes del final queda flotando en el siguiente clip.
- Si la animación empieza sin salir de su reposo, da un salto.
- Los codos se daban vuelta de un cuadro a otro: `codos=15` en `Bipedo` les pone un tope de giro y les da memoria.

**Juego**

- El rango del monstruo es `m.datos["rango"]`.
- Probar una emoción llamando a la función no prueba nada: provocarla.
- `Estados` mide con el reloj de la máquina. En una prueba acelerada hay que cambiárselo.
- Al cambiarle la ropa se arma de nuevo: guardar una referencia a `actor.vivo` deja de servir.
- Al achicar o agrandar, no poner escala en el personaje entero: el choque y el alcance no cambian. Va en `portes`.

**Trabajo en grupo**

- Otras cuentas suben mientras trabajas. Lo que se choca siempre son los archivos compartidos: quedarse con los dos lados.
- Lo que Rober todavía no aprobó no va a `main`, aunque el resto del commit sí.
- No subir lo que las herramientas escriben de paso: `maine_coon_juego.py` pisa `modelo.glb` y `maine_coon_despeja.py` su tabla. Mirar `git status` antes del commit.
