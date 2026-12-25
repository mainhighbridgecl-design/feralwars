# Personajes guardados

Modelos terminados de aspecto, todavía sin animar, que el usuario pidió guardar para usarlos en el juego más adelante (23 dic 2026).
Esta carpeta lleva `.gdignore`: Godot no los importa y no pesan en el juego mientras no se usen.

| Archivo | Quién es | Alto |
|---|---|---|
| `ciervo_centauro.glb` | Ciervo centauro arquero: capa de plumas, coraza de hojas, y un picaflor que lo sigue | 2,65 bloques con astas |
| `garza_arquera.glb` | Garza arquera en una pata, con su polluelo en el carcaj | 2,15 bloques con el arco |

- **Cómo se ven:** lámina `referencias/monstruos/arquero_tres_disenos.jpg` (el 1 y el 3).
- **De dónde salen:** `python3 herramientas/arquero.py centauro|garza salida.glb` los rehace enteros, y `herramientas/aligera_piel.py` los deja livianos.
- **Con qué se pintan:** `juego3d/mascotas/arquero/piel_arquero.gdshader`, con la textura `juego3d/mascotas/zarpamiel/pelo.png`.
- **Para verlos en el mundo del juego:** `pruebas/arqueros.tscn` (las instrucciones están al principio de `pruebas/arqueros.gd`).
- **Para usarlos:** les falta esqueleto y animaciones. Los huesos se agregan en el mismo `arquero.py`, como se hizo con el gran ciervo y su garza.
