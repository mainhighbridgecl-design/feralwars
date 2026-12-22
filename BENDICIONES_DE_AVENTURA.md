# Bendiciones de aventura (Feral Wars)

**No hay fatiga.** Los rates de servidor básicos son ×1, incluso después de
agotar el tiempo de bonificación. Se puede seguir combatiendo, subiendo de nivel y
obteniendo botín, oro y cartas sin límite de tiempo.

| Modo | EXP de monstruos normales | Cantidad de botín común | Probabilidad aleatoria de carta |
|---|---:|---:|---:|
| Normal / pausado | 1 | 1 | 1 |
| Experiencia | 2 | 1 | 1 |
| Farmeo | 1 | 2 | 1 |
| Equilibrado | 1.5 | 1.5 | 1 |
| Cazador de cartas | 1 | 1 | 1.25 |

- Cada personaje recibe 90 minutos al día, con acumulación máxima de 180 minutos.
  Renovación a las 05:00 UTC (02:00 en Chile continental durante horario de verano).
- Solo se gasta en combate PvE normal con daño, aguante o curación admitidos por
  la validación de fauna y una ventana de actividad de 3 s desde la última
  contribución. El modo se selecciona y pausa fuera de esa ventana. No se
  consume tiempo al estar desconectado, en PvP, en instancias ni en reposo.
- La bonificación es personal: nunca se suma a la de otros jugadores. EXP y botín
  conservan las reglas de reparto del grupo. Los tanques y sanadores que aportan
  a la pelea elegible pueden beneficiarse según su propio modo.
- Farmeo multiplica cantidades de materiales comunes, pociones y pergaminos de
  regreso ya sorteados; no duplica oro, equipos raros ni cartas. El ×1.5 usa
  redondeo aleatorio proporcional. Cazador de cartas mejora solo la tirada
  aleatoria; no altera la barra garantizada de cartas.
- Metas opcionales: 30 derrotas diarias (esencia de +15 min) y 200 semanales
  (esencia de +30 min). Las esencias son personales y no desperdician tiempo
  al exceder la capacidad; se pueden guardar. El botón Reclamar recupera los
  premios del período vigente que no se entregaron por falta de espacio.
- La autoridad y persistencia corresponden al servidor Nakama por personaje.
  El HUD muestra el saldo y los controles; no concede premios localmente.
  El modo sin conexión conserva su progresión previa con rates normales.

## Configuración
Los valores de servidor están en `juego/datos/bendiciones.json`. Los eventos
opcionales están desactivados inicialmente. Se pueden activar añadiendo entradas
a `eventos` con un identificador único, inicio y fin en segundos Unix UTC, y
objeto `bendicion_15` o `bendicion_30`. Cada personaje puede recibir una sola
esencia por evento durante su vigencia. No hay compra, suscripción ni penalización.

## Pruebas
Desde la raíz del repositorio:
```sh
lua pruebas/bendiciones.lua
lua pruebas/fauna_astra.lua
godot --headless --path . res://pruebas/bendiciones_ui.tscn
```
En un servidor de prueba antes de producción, repetir el ciclo con dos cuentas:
seleccionar modo, derrotar fauna, verificar reparto, agotar tiempo, desconectar y
volver a conectar/cambiar de personaje, y comprobar que el saldo y la bolsa
persisten de forma independiente.
