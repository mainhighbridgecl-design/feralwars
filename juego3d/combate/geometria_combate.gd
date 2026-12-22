extends RefCounted
## Geometría de ataques básicos y avisos sincronizados. No modifica el daño ni las cadencias.

# El arma de mano llega a la altura de la cabeza en una casilla vecina.
# Se mide contra todo el cuerpo del objetivo (importante para monstruos grandes).
const ALCANCE_MANO_ARRIBA := 1.8
const ALCANCE_MANO_ABAJO := 0.9
const ALTO_PREDETERMINADO := 1.8
const ALTURA_DISPARO := 0.9
const SEPARACION_CIRCULOS := 2.6


static func distancia_efectiva(origen: Vector3, destino: Vector3, radio: float, alto: float, cuerpo: bool) -> float:
	var v := destino - origen
	var horizontal := maxf(0.0, Vector2(v.x, v.z).length() - maxf(0.0, radio))
	alto = maxf(0.1, alto)
	if cuerpo:
		if v.y > ALCANCE_MANO_ARRIBA or v.y + alto < -ALCANCE_MANO_ABAJO:
			return INF
		return horizontal
	# Con armas a distancia, el alcance se mide en 3D al volumen del objetivo.
	var vertical := maxf(0.0, maxf(v.y - ALTURA_DISPARO, ALTURA_DISPARO - v.y - alto))
	return Vector2(horizontal, vertical).length()


static func distancia_objetivo(origen: Vector3, objetivo: Node3D, cuerpo: bool) -> float:
	var datos = objetivo.get("datos")
	var alto := float(datos.get("alto", ALTO_PREDETERMINADO)) if datos is Dictionary else ALTO_PREDETERMINADO
	var radio = objetivo.get("radio")
	return distancia_efectiva(origen, objetivo.global_position, float(radio) if radio != null else 0.0, alto, cuerpo)


## k=2: el centro y el patrón son idénticos en todos los clientes, sin RNG local.
## La onda (k=1) también usa el origen que envió el dueño, no la posición interpolada del modelo.
static func centros_santuario(k: int, donde: Vector3) -> Array[Vector3]:
	var centros: Array[Vector3] = []
	if k == 2:
		for i in 3:
			var a := float(i) * TAU / 3.0
			centros.append(donde + Vector3(cos(a), 0.0, sin(a)) * SEPARACION_CIRCULOS)
	else:
		centros.append(donde)
	return centros
