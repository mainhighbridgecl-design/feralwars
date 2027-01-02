# Filmar al Husky siberiano dentro del juego

Usa el director del Maine Coon (`../maine_coon_pelicula/peli.gd`), su montaje, y las ayudas de cámara del Golden macho (`../golden_retriever_pelicula/escenas.py`). Leer primero los `LEEME.md` de esas carpetas.

- `escenas.py` escribe los guiones en `/tmp/peli/e` (todos empiezan con `hs_`). La cámara se cuenta desde hacia dónde mira él: menos de 0 es el lado de la espada.
- `escenas.py lugares` escribe solo `hs_lugares.json`: fotos del mismo personaje en varios puntos, para elegir dónde filmar.
- `monta.py habilidades|vida salida.mp4` une los dos videos; `ninja`, `brujo` y `berserker` arman uno por clase.
- `lamina.py ninja|brujo|berserker|gestos salida.jpg tira.jpg` arma las láminas con cuadros de lo filmado.
- `muestra.sh` y `filma.sh` necesitan la ruta completa del guion: con una relativa filman una escena vacía y no avisan.
- **El Glaciar Bigote Blanco es una escalera de terrazas de 3 bloques.** Para encontrar dónde pararse se miden las alturas de `juego/datos/mundo/c_glaciar__*.json` (cada cubo es x, y, z, tamaño…) y se busca el cuadrado de 17 por 17 con menos desnivel.
- **De día la nieve sale quemada** y se come el hielo, la aurora y su cara blanca: filmar con el sol bajo (`hora`).
- Los rivales del glaciar son chicos: con la cámara de los Golden salían cortados abajo. `lado()` y `frente()` de `escenas.py` la ponen más de costado y con la mira más baja.
- Los primeros 0,30 s de cada escena de habilidades son la cámara acomodándose: `monta.py` los salta.
- Órdenes nuevas del director: `contra` y `sustituye` (alguien le pega cuando está esperando el golpe, para Iaidō y Kawarimi) y `casi` (deja al rival con poca vida, para Ejecutar).
