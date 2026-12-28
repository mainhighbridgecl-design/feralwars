extends "res://juego3d/combate/criatura_tecnica.gd"
## Cuervo Agorero: anuncia la desgracia del pueblo con sus cartas... y es el más supersticioso de todos. Sus 6 ataques salen de
## juego/datos/ataques_cuervo_agorero.json (herramientas/agorero_juego.py) y corren como los de los otros monstruos de técnicas. Lo que solo hace él:
##   Tres cartas        van en abanico y cada una pega cuando pasa: entre dos se cabe. Si no te da ninguna, a veces la carta mala le sale a él:
##                      entra en pánico un rato y recibe un cuarto más
##   Aletazo, Graznido  pegan en abanico: a su costado no llegan
## Para perseguir vuela bajito.

const SUYA := "res://juego/datos/ataques_cuervo_agorero.json"
const Hiena := preload("res://juego3d/combate/hiena_punk.gd")          # las formas de los avisos
const Salamandra := preload("res://juego3d/combate/salamandra_malabarista.gd")      # y cómo se dibujan
const SON := "cuervo_agorero_"
const PANICO := [2.0, 4.6]           # el pedazo de «Carta_mala» que usa: desde que la lee hasta que se destapa
const MANO := Vector3(0.34, 0.52, 0.0)

var _cartas := []                    # los huesos de las tres cartas que lanza
var _voz_gesto: Node = null


func preparar(monstruo: Node3D, kit: String) -> void:
	if _todas.is_empty():
		_todas = JSON.parse_string(FileAccess.get_file_as_string(TABLA))
	if not _todas.has(kit):
		_todas.merge(JSON.parse_string(FileAccess.get_file_as_string(SUYA)))
	super(monstruo, kit)
	acciones["panico"] = ["Carta_mala", 1.0, PANICO[1], ""]
	voz = {"herido": [SON + "herido1", SON + "herido2"], "alerta": [SON + "alerta"], "muere": [SON + "muere"]}
	for g in gestos:
		gestos[g][1] = SON + "gesto_" + str(g).to_lower()
	acciones["sorpresa"][3] = SON + "te_vio"
	acciones["gana"][3] = SON + "victoria"


func _montar() -> void:
	super()
	_cartas = [esq.find_bone("FxCarta2"), esq.find_bone("FxCarta3"), esq.find_bone("FxCarta4")] if esq != null else []


## Si lo interrumpen en medio de un gesto, lo que venía sonando se calla.
func _una_vez(clip: String, que: int, mezcla: float, ritmo: float, planta := 0.0, sonido := "", db := 0.0, tono := 1.0) -> void:
	_callar_gesto()
	super(clip, que, mezcla, ritmo, planta, "", db, tono)
	if sonido == "" or not anim.has_animation(clip):
		return
	var cam := get_viewport().get_camera_3d()
	if cam != null and cam.global_position.distance_to(m.global_position) < 14.0:
		_voz_gesto = Son.ef(sonido, m.global_position, db, tono, 0.0)


func _callar_gesto() -> void:
	if is_instance_valid(_voz_gesto):
		_voz_gesto.volume_db = -60.0
	_voz_gesto = null


func _hacer(nombre: String, mezcla := 0.08) -> bool:
	if not super(nombre, mezcla):
		return false
	if nombre == "panico":                                 # ya leyó la carta: parte del susto
		anim.seek(float(PANICO[0]), true)
		_t = float(PANICO[0])
		_t0 = _t
		_sonar(SON + "herido1", 0.0, 1.3)
	return true


func _soltar() -> void:
	if _que == GESTO and _t < _fin - 0.3:
		_callar_gesto()
	var mala: bool = _a.has("le_sale") and not _dio.has(true) and _t >= float(_a["corta"]) - 0.1 and randf() < float(_a["le_sale"])
	super()
	if mala and not m.replica and m._estado == "caza" and m.puede_atacar_estados:
		_huye = 0.0
		_hacer("panico", 0.12)


func _paso(accion: String, delta: float) -> void:
	super(accion, delta)
	if accion == "cartas" and _nombre == accion and not _a.is_empty():
		_volar_cartas(_a["golpes"][0])


func _golpe(i: int, g: Dictionary) -> void:
	if _nombre != "cartas":
		super(i, g)                                        # cada carta pega cuando pasa


## A cuántos bloques van las cartas en ese segundo del clip.
func _van(t: float) -> float:
	var g: Dictionary = _a["golpes"][0]
	return float(g["largo"]) * clampf((t - float(g["t"])) / float(_a["vuelan"]), 0.0, 1.0)


func _volar_cartas(g: Dictionary) -> void:
	var j := _jugador()
	if j == null or _dio[0] or _t < float(g["t"]) or _van(_t0) >= float(g["largo"]) or not m._alcanza_altura():
		return
	var p := _plano(j.global_position - m.global_position)
	if p.length() > _van(_t) + 0.3 or p.length() < _van(_t0) - 0.3:
		return
	for a in _a["abanico"]:
		var d := _dir.rotated(Vector3.UP, deg_to_rad(float(a)))
		if p.dot(d) > 0.0 and absf(p.dot(d.cross(Vector3.UP))) <= float(g["ancho"]):
			_dio[0] = true
			_se_nota(0, g, j, true)
			if not m.replica and _daniar(j, float(g["mult"])):
				for e in g["estados"]:
					_poner(j, str(e["tipo"]), float(e["s"]), float(e["valor"]))
			return


func _alcanza(g: Dictionary, j: Node3D) -> bool:
	if not super(g, j):
		return false
	var p := _plano(j.global_position - m.global_position)
	return not _a.has("cono") or p.length() <= 0.3 or rad_to_deg(p.angle_to(_dir)) <= float(_a["cono"]) * 0.5


## Los avisos dicen el borde exacto: lo de adentro pega, lo de afuera no.
func _marcar(f: Dictionary, g: Dictionary) -> void:
	if not _se_ve or _a.get("grupo", "") == "basico":
		return
	var piso: Vector3 = m.global_position + Vector3.UP * 0.06
	var giro := atan2(_dir.x, _dir.z)
	var dura := float(f["s"]) + 0.04
	match str(g["forma"]):
		"franja":
			for a in _a["abanico"]:
				Salamandra.dibujar_aviso(_mundo(), piso, Hiena._malla_tira(float(g["largo"]), float(g["ancho"])), 1.0, giro + deg_to_rad(float(a)), dura, ROJO)
		"zona":
			Salamandra.dibujar_aviso(_mundo(), _lugar + Vector3.UP * 0.06, Hiena._malla_abanico(360.0), float(g["r"]), giro, dura, ROJO)
		"propio":
			Salamandra.dibujar_aviso(_mundo(), piso, Hiena._malla_abanico(float(_a["cono"])), float(g["r"]), giro, dura, ROJO)


func al_recibir(danio: int, de_bot := false) -> int:
	if _que == ACCION and _nombre == "panico":
		return int(round(danio * 1.25))
	return super(danio, de_bot)


# ------------------------------------------------------------------ cómo se ve

func _animar(delta: float) -> void:
	super(delta)
	if not _se_ve or _nombre != "cartas" or _a.is_empty() or _t < float(_a["golpes"][0]["t"]):
		return
	var va := _van(_t) / escala                            # del ala hasta donde pegan, por la misma línea que marcó
	for k in 3:
		var d := Vector3(sin(deg_to_rad(float(_a["abanico"][k]))), 0, cos(deg_to_rad(float(_a["abanico"][k]))))
		var p := d * va + Vector3(MANO.x * maxf(0.0, 1.0 - va / 1.5), MANO.y, 0)
		esq.set_bone_pose_position(_cartas[k], p)
		esq.set_bone_pose_scale(_cartas[k], Vector3.ONE * (3.0 if va < float(_a["golpes"][0]["largo"]) / escala - 0.05 and not (_dio[0] and va > 5.0) else 0.001))


func _se_nota(n: int, g: Dictionary, j: Node3D, ok: bool) -> void:
	super(n, g, j, ok)
	if not _se_ve or _calidad >= 3:
		return
	match _nombre:
		"maleficio":
			Luz.soltar(_mundo(), _lugar + Vector3.UP * 0.15, {"tex": "llama", "tapa": 0.7, "n": 30, "vida": 0.7, "forma": "anillo", "r": float(g["r"]) * 0.7, "vel": [1.0, 2.4], "abre": 10.0, "tam": [0.3, 0.8], "curva": "llama", "rueda": false,
					"color": [[0.0, Color(1.0, 0.25, 0.18, 0.0)], [0.12, Color(1.0, 0.16, 0.12, 0.9)], [0.7, Color(0.45, 0.05, 0.12, 0.7)], [1.0, Color(0.15, 0.02, 0.08, 0.0)]]})
			Luz.relampago(_mundo(), _lugar + Vector3.UP * 0.6, Color(1.0, 0.15, 0.12), 2.5, 5.0, 0.5)
		"aletazo":
			Luz.soltar(_mundo(), m.global_position + Vector3.UP * 0.5 + _dir * 0.5, {"tex": "humo", "tapa": 1.0, "n": 16, "vida": 0.5, "r": 0.4, "dir": _dir, "abre": 40.0, "vel": [2.6, 4.6], "freno": 3.0, "tam": [0.3, 0.8], "curva": "crece",
					"color": [[0.0, Color(0.62, 0.50, 0.85, 0.0)], [0.2, Color(0.62, 0.50, 0.85, 0.5)], [1.0, Color(0.5, 0.45, 0.7, 0.0)]]})
		"cartas":
			if ok:
				Luz.destello(_mundo(), j.global_position + Vector3.UP * 0.9, 0.9, 0.2, Color(1.0, 0.2, 0.16, 0.9))
