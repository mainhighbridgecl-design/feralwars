# Gallo espartano (minijefe Nv 15, pueblo y p_villa) — notas para seguir si se corta la conversación
- Pedido (23-dic-2026): rehacer el gallo_bravo; eligió "Gallo espartano", "Dos gatos" (3,66 m) y main aprobado (ya pasado: 98ab4a2).
- YA ESTÁ EN EL JUEGO (mismo pedido del 23-dic-2026 a las 22:15). Id: gallo_bravo. Modelo y pollitos: herramientas/gallo_espartano_juego.py; pelea: juego3d/combate/gallo_espartano.gd (base criatura_elite.gd) y tropa_pollitos.gd; prueba: pruebas/gallo_espartano.tscn.
- "Quiero que el diseño del gallo sea épico... tu diseño mejor hecho, el que más detalles, más completo todo y mejor visualización".
- Ya le conté el plan: casco corintio que sube (se ve la cara) y baja de golpe (ojos encendidos), cresta como penacho; cinco pollitos con casco de
  cáscara de huevo; ataque grande: la cresta se enciende punta por punta, canta, amanece y refleja el sol con el escudo como un rayo; muerte sobre el
  escudo, los pollitos se lo llevan. Primero la LÁMINA del diseño, después animaciones, efectos, sonido y video. Al juego solo con su OK.
- Archivos: herramientas/gallo_espartano*.py, herramientas/pollito_hoplita*.py. Proyecto de fotos: /tmp/gallo (foto.gd, video.gd).

## Avance 23-dic (mediodía)
- Hecho: herramientas/placas.py (chapas y bisel), gallo_espartano.py (modelo completo, 162 mil triángulos, 354 piezas), gallo_espartano_huesos.py (esqueleto, capa con tajo, faldar, escudo que gira, lanza, espada),
  gallo_espartano_clips.py (solo B0 = Idle y GU = Guardia por ahora). bipedo.py: lado='I' (mano del arma) y corva=True (patas de ave). pano.py: corte=(columna, fila).
- El casco es ático: capacete fijo con la cresta por la ranura; Nasal y CarrilleraD/I giran en las rosetas (parámetro casco=(nariz, carrilleras): 0 abierto, 1 cerrado).
- Ver: `POSES=Idle,Guardia python3 /tmp/gallo/previa.py` y después `COLS=3 TAM=760 python3 /tmp/gallo/poses.py a.jpg Idle:0:giro:alto:dist:x:y:z ...` (el glb se lee directo, sin importar).
- Sigue: pollito_hoplita.py (5 variantes), lámina, y recién después clips, efectos, sonidos, video.

## 23-dic 10:20 — lámina y póster ENVIADOS (Gallo_Espartano_1_Poster.jpg y _2_Lamina.jpg en /mnt/user-data/outputs). Esperando correcciones; sigo con animaciones.
- Fotos lindas: /tmp/gallo/escena.sh json WxH plus (Forward+ en lavapipe, ~40 s). heroe.py <salida> WxH variante (poster, quieto, frente, canto, estocada); detalles.py; lamina.py. Fuentes en /tmp/gallo/fuentes (Cinzel, npm @fontsource).
- Escenario: herramientas/gallo_espartano_granja.py -> /tmp/gallo/M/Granja.glb. Pollitos: herramientas/pollito_hoplita.py + _clips.py (19 clips) -> /tmp/gallo/M/Pollito_*.glb
- Plan de clips del gallo (35): Idle, Guardia, Caminar, Correr, Avanzar (loops); Revista, Lustrar, Dibujo, Maiz, Escarbar, Recluta, Siesta, Ejercicio (Idle->Idle); Alerta (Idle->Guardia), Descansar (Guardia->Idle);
  Estocada, Barrido, Escudazo, Doble; Patada, Espolonazo, Falange, Lluvia, Jabalina, Escudo_volador, Testudo, Canto, Furia; Impacto, Impacto_fuerte, Aturdido_loop; Victoria, Muerte, Derrotado_loop, Aparecer.

## 23-dic (tarde) — animaciones
- gallo_espartano_pelea.py (nuevo): golpes, especiales, reacciones. gallo_espartano_clips.py: gracias, marchas, tabla clips(), estelas(), animar().
- TALLER: `python3 /tmp/gallo/taller.py &` deja el modelo en memoria; `/tmp/gallo/haz.sh Clip,Clip` hornea esos clips en /tmp/gallo/M/gallo.glb; `python3 /tmp/gallo/tira.py a.jpg Clip 0:1.75:12 giro:alt:dist:x:y:z` saca la tira.
