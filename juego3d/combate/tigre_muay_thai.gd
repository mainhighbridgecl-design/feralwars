extends "res://juego3d/combate/criatura_tecnica.gd"
## Ocho, el Tigre Muay Thai: nació sin rayas y cada una que tiene es alguien que venció. Sus nueve ataques salen de
## juego/datos/ataques_tigre_muay_thai.json (herramientas/tigre_muay_thai/ocho_tecnicas.py) y corren como los de los otros monstruos de técnicas; acá está
## lo que solo hace él:
##   Zarpazo, Tres canillas   pegan en abanico: a su espalda no alcanzan (el aviso de las canillas dura hasta la tercera)
##   Se acuerda               si alcanza a rugir queda encendido un rato, más rápido y con menos respiro; tres golpes se lo cortan y queda mareado
##   ¡Las ocho!               la guarda para cuando va perdiendo; después queda reventado y recibe más

const SUYA := "res://juego/datos/ataques_tigre_muay_thai.json"
const Piso := preload("res://juego3d/combate/hiena_punk.gd")          # de ahí salen las formas del aviso: abanico y tira
const ORO := Color(1.0, 0.70, 0.14)

var _furor := 0.0                    # segundos que le quedan encendido
var _brio := 1.0
var _chispa := 0.0
var _cortes := 0                     # golpes que lleva recibidos mientras se acuerda


func preparar(monstruo: Node3D, kit: String) -> void:
	if _todas.is_empty():
		_todas = JSON.parse_string(FileAccess.get_file_as_string(TABLA))
	if not _todas.has(kit):
		_todas.merge(JSON.parse_string(FileAccess.get_file_as_string(SUYA)))
	super(monstruo, kit)
	acciones["cortado"] = ["Aturdido", 1.0, 1.6, ""]
	voz = {"herido": ["tigre_muay_thai_herido1", "tigre_muay_thai_herido2"], "alerta": ["tigre_muay_thai_alerta"], "muere": ["tigre_muay_thai_muere"]}
	for g in gestos:
		gestos[g][1] = "tigre_muay_thai_gesto_" + str(g).to_lower()
	acciones["sorpresa"][3] = "tigre_muay_thai_te_vio"
	acciones["gana"][3] = "tigre_muay_thai_victoria"


# ------------------------------------------------------------------ dónde pega

func _alcanza(g: Dictionary, j: Node3D) -> bool:
	if not super(g, j):
		return false
	var p := _plano(j.global_position - m.global_position)
	return not (_a.has("cono") and p.length() > 0.3 and rad_to_deg(p.angle_to(_dir)) > float(_a["cono"]) * 0.5)


## El borde del aviso es el borde del golpe. Una mancha crece desde el centro y llega al borde justo cuando pega.
func _marcar(f: Dictionary, g: Dictionary) -> void:
	if not _se_ve or _a.get("grupo", "") == "basico":
		return
	var piso: Vector3 = m.global_position + Vector3.UP * 0.06
	var giro := atan2(_dir.x, _dir.z)
	var dura := float(f["s"]) + 0.04
	match str(g["forma"]):
		"franja":
			_aviso(piso, Piso._malla_tira(float(g["largo"]), float(g["ancho"])), 1.0, giro, dura)
		"zona":
			_aviso(_lugar + Vector3.UP * 0.06, Piso._malla_abanico(360.0), float(g["r"]), giro, dura)
		"propio":
			var sigue := float(_a["golpes"][-1]["t"]) - float(g["t"]) if _a.has("seguidos") else 0.0
			_aviso(piso, Piso._malla_abanico(float(_a.get("cono", 360.0))), float(g["r"]), giro, dura + sigue, dura)


func _aviso(pos: Vector3, malla: ArrayMesh, r: float, giro: float, dura: float, llega := 0.0) -> void:
	var a := Kit.animado(_mundo(), pos, dura)
	var mats := []
	for k in 2:
		var mat := StandardMaterial3D.new()
		mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		mat.vertex_color_use_as_albedo = true
		mat.cull_mode = BaseMaterial3D.CULL_DISABLED
		mat.disable_fog = true
		mat.render_priority = k
		mat.albedo_color = Color(ROJO, 0.0)
		var mi := MeshInstance3D.new()
		mi.mesh = malla
		mi.material_override = mat
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.rotation.y = giro
		mi.scale = Vector3(r, 1.0, r)
		mi.position.y = 0.005 * k
		a.add_child(mi)
		mats.append([mi, mat])
	var t := [0.0]
	var pega := llega if llega > 0.0 else dura
	a.paso = func(_n: Node3D, f: float, dt: float) -> void:
		t[0] += dt
		var sale := clampf(float(t[0]) / 0.2, 0.0, 1.0)
		var tapa := sale * minf(1.0, (1.0 - f) * 12.0)
		var k := r * (0.75 + 0.25 * sale)
		mats[0][0].scale = Vector3(k, 1.0, k)
		mats[0][1].albedo_color = Color(ROJO, tapa * (0.85 + 0.15 * sin(float(t[0]) * 16.0)))
		var c := r * clampf(float(t[0]) / pega, 0.02, 1.0)
		mats[1][0].scale = Vector3(c, 1.0, c)
		mats[1][1].albedo_color = Color(ROJO, tapa * 0.55)


# ------------------------------------------------------------------ Se acuerda

func _hacer(nombre: String, mezcla := 0.08) -> bool:
	_cortes = 0
	return super(nombre, mezcla)


func _listo(id: String) -> bool:
	return super(id) and not (id == "acuerda" and _furor > 0.0)


func _paso(accion: String, delta: float) -> void:
	super(accion, delta)
	if accion == "acuerda" and _nombre == accion and not _a.is_empty() and _pasa(float(_a["canta"]["hasta"])):
		_encender(_a["canta"]["da"])


func _encender(da: Dictionary) -> void:
	_furor = float(da["s"])
	_brio = 1.0 + float(da["valor"]) / 100.0
	m.mult_furia = _brio
	_sacudir(0.10, 0.3)
	Luz.onda(_mundo(), m.global_position + Vector3.UP * 0.08, 0.4, 3.4, 0.5, Color(ORO, 0.9))
	_chispas(26, 0.6, 2.6)


## Trazos de tinta dorada que le saltan del cuerpo.
func _chispas(n: int, r: float, fuerza: float) -> void:
	Luz.soltar(_mundo(), m.global_position + Vector3.UP * 0.5 * float(m.datos["alto"]), {"tex": "trazo", "larga": 2.4, "tapa": 0.8, "n": n, "vida": 0.5, "r": r, "abre": 180.0,
			"vel": [fuerza * 0.6, fuerza], "grav": Vector3(0, 1.2, 0), "freno": 1.6, "tam": [0.12, 0.26],
			"color": [[0.0, Color(ORO, 0.0)], [0.1, Color(ORO.lightened(0.3), 1.0)], [0.6, Color(ORO, 0.9)], [1.0, Color(1.0, 0.35, 0.03, 0.0)]]})


func _vivir(delta: float) -> void:
	super(delta)
	if _furor <= 0.0:
		return
	_furor -= delta
	if m._estado != "caza" or _furor <= 0.0:
		_furor = 0.0
		m.mult_furia = 1.0
		return
	if _que != ACCION:
		_respira -= delta * (_brio - 1.0)
	for k in _espera:
		_espera[k] = float(_espera[k]) - delta * (_brio - 1.0)
	_chispa -= delta
	if _chispa <= 0.0 and _se_ve and _calidad < 3:
		_chispa = 0.16
		_chispas(4, 0.7, 1.5)


func _doler(cuanto: float, primera: bool) -> void:
	super(cuanto, primera)
	if m.replica or _que != ACCION or _nombre != "acuerda" or _t >= float(_a["canta"]["hasta"]):
		return
	_cortes += 1
	if _cortes >= int(_a["canta"]["corta_con"]):
		_soltar()
		_hacer("cortado", 0.1)


func al_recibir(danio: int, de_bot := false) -> int:
	if _que == ACCION and _nombre == "cortado":
		return int(round(danio * 1.25))
	return super(danio, de_bot)
