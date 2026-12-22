# Cadáveres registrables y mascotas de recolección

- Los objetos de la fauna compartida se sortean exactamente una vez al morir.
  EXP, oro, barra de cartas, probabilidades, bendiciones y reparto conservan sus
  reglas anteriores. Solo los objetos que salieron quedan en el cadáver.
- Si hay objetos, el cuerpo tumbado puede permanecer hasta 30 segundos, sin
  impedir que una nueva generación del monstruo reaparezca. Un dueño puede
  registrar a 5 bloques de distancia con el botón, la tecla E o un clic cercano.
  Se muestran los objetos y existe el botón Recoger todo.
- Otros jugadores cercanos pueden ver el cuerpo, pero no conocen el inventario
  privado ni pueden recogerlo. Los jefes con varias asignaciones pueden tener
  varios dueños independientes. Si se llena la bolsa, queda lo que no cupo.
  Al expirar el cadáver desaparecen los objetos pendientes.
- Cada personaje tiene acceso gratuito a la mascota recolectora (ardilla,
  reutiliza un modelo del juego). Es opcional y se guarda la preferencia. Sigue
  al personaje y va al cadáver asignado más cercano hasta 10 bloques. Recoge
  como máximo uno cada 2 segundos y nunca recoge botín ajeno ni estando KO.
  No pelea ni aumenta ninguna recompensa. Las futuras apariencias premium
  deberán conservar exactamente esta misma capacidad y velocidad.
- La autoridad en línea es el servidor Nakama; usa id de índice/generación y
  cuenta/personaje, distancia validada, expiración y entrega única. Clientes
  anteriores al protocolo conservan la entrega directa. En modo local, no
  conectado al servidor, también se puede registrar y activar la mascota.
- Las recompensas de instancias y rutas anteriores que no generan fauna
  compartida conservan su entrega directa por compatibilidad.

Pruebas desde la raíz:
```
lua pruebas/cadaveres.lua
lua pruebas/bendiciones.lua
lua pruebas/fauna_astra.lua
godot --headless --path . res://pruebas/cadaveres_ui.tscn
```
Antes de producción: verificar visualmente con el paquete completo de modelos
y en un Nakama de prueba con dos cuentas, party, jefes y bolsa llena.
