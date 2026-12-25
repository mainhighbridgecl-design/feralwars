extends "res://juego3d/mascotas/cromante/efectos/cromante_vfx.gd"
## El ataque básico de Lumisán: lo que se ve. Usa las mismas piezas que Cromante, pero su globo es de agua, con burbujas que se quedan flotando.
## Lo de los cantos está aparte, en cantos/. Sin daño y sin reglas de combate: cuando el agua llega le avisa a ella (avisa) y el juego decide.
const AGUA: Array[Color] = [Color(0.02, 0.24, 0.74), Color(0.10, 0.60, 1.0), Color(0.78, 0.98, 1.0)]


func _boca() -> Vector3: return mago.boca.global_position
func _cabeza(mas := Vector3(0, 0.30, 0.10)) -> Vector3: return mago.cabeza.global_position + mas


func _chorrito() -> void:
	var de := _boca()
	var a := _blanco(0.58)
	var d := clampf(de.distance_to(a) / 11.0, 0.10, 0.62)
	var es := _e()
	var b := _globo(&"chorrito", AGUA, 1.0, 11.0, 0.165, &"salpica", 0.58)
	var ca: Array[Vector3] = [de, de.lerp(a, 0.5) + Vector3.UP * 0.05 * de.distance_to(a), a]
	_part(b, BURBUJA, 8, 0.85, 0.02, {"lista": ca, "orden": 1.0, "retardo": d, "riega": 0.10 * es, "vel": Vector2(0.05, 0.25), "sube": Vector2(0.15, 0.55), "tam": Vector2(0.06, 0.13) * es, "crece": Vector2(0.6, 1.1), "color": Color(0.86, 0.98, 1.0), "ladeo": 0.10, "arrastre": 1.2, "aparece": Vector2(0.08, 0.80), "tapa": 0.35})
	_fin(b)


func _salpica(b: Dictionary, p: Vector3, hacia: Vector3, tonos: Array[Color], agua: float, gr: float) -> void:
	super(b, p, hacia, tonos, agua, gr)
	_part(b, BURBUJA, 7, 1.05, 0.03, {"en": p + hacia * 0.10, "aro": 0.18, "vel": Vector2(0.2, 0.8), "sube": Vector2(0.4, 1.3), "tam": Vector2(0.07, 0.16) * gr, "crece": Vector2(0.5, 1.1), "color": Color(0.86, 0.98, 1.0), "ladeo": 0.14, "arrastre": 1.8, "aparece": Vector2(0.08, 0.82), "tapa": 0.35})
	_luz(b, 0.20, 0.0, p + hacia * 0.2, AGUA[1], 1.3, 2.4)
