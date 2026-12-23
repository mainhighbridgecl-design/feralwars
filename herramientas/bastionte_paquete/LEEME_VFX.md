# Efectos de Bastionte (V4)

`bastionte_vfx.gd` tiene las mismas funciones que en el V3, con los mismos 21 nombres y los mismos momentos (`eventos_vfx.json` no cambió). Solo dibuja: no hace daño, no empuja y no decide cuánto dura nada.

| Función | Qué hace |
|---|---|
| `play_effect(nombre, origen, direccion)` | Un efecto. El origen es el suelo bajo la mascota. |
| `start_stun_over_head(cabeza, direccion, altura)` | Las tres estrellas del mareo. Giran hasta `stop_stun()`. |
| `start_stun(origen, direccion, a_quien_sigue)` | Lo mismo, sin el nodo de la cabeza. |
| `stop_stun()`, `stun_active()` | Las apaga; dice si están. |
| `clear_effects(deja_estrellas)` | Borra todo. |
| `active_effect_count()` | Cuántos hay. Nunca más de 18. |

Nuevo y opcional:

- `shield_hit(donde)`: la muralla del escudo se enciende donde le pegaron. Devuelve `false` si no hay escudo levantado.
- `horn_style`: `&"barrido"`, `&"estocada"` o `&"embestida"`, justo antes de `horn_impact`, para que tenga la forma de ese golpe.
- `anchor`: la mascota. Al interceptar, la muralla brota donde cayó y no donde despegó.
- `ground_height`: `func(x, z) -> float` con la altura del suelo. Con eso el suelo roto se acuesta sobre el relieve.
- `calidad`: 0 completa, 3 celulares viejos.

Si se usa `bastionte/bastionte.gd`, todo esto ya lo hace solo.
