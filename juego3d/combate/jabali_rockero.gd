extends "res://juego3d/combate/criatura_tecnica.gd"
## Jabalí Rockero: pelea a ritmo. Mientras dura la pelea lleva un compás (0,4 s por tiempo) y todos sus ataques parten en un tiempo: Fusa, su pulga
## baterista, cuenta con las baquetas y el golpe cae en el tiempo que sigue. Sus 18 ataques salen de juego/datos/ataques_jabali_rockero.json
## (herramientas/rockero_tecnicas.py) y corren como los de los otros monstruos de técnicas; acá está lo que solo hace él:
##   Acople, Grito gutural    pegan en abanico: a su costado no llegan
##   Púas de regalo           cinco líneas angostas que se abren, y cada púa pega cuando pasa
##   Mosh, Salto              si no le pegan a nadie, queda mareado o tirado de guata
##   Derrape de rodillas      deja un camino de fuego por donde pasó
##   Bombo                    tres ondas, cada una más ancha: se saltan
##   Cuerda suelta            trae al jugador y enseguida viene el hachazo
##   Parlante plantado        empuja solo mientras él pelea (parlante_plantado.gd)
##   Balada triste            si la termina se cura; tres golpes se la cortan
##   Molinete                 solo si lo rodean, o si le pegan por la espalda

const SUYA := "res://juego/datos/ataques_jabali_rockero.json"
const Hiena := preload("res://juego3d/combate/hiena_punk.gd")          # de ella salen las formas de los avisos y el tic de la raya de fuego
const Parlante := preload("res://juego3d/combate/parlante_plantado.gd")
const COLOR := {"empujado": Color(0.95, 0.90, 0.80), "frenado": Color(0.98, 0.76, 0.16), "debilitado": Color(0.44, 0.66, 0.90), "aterrorizado": Color(1.0, 0.44, 0.66),
		"aturdido": Color(1.0, 0.88, 0.35), "derribado": Color(1.0, 0.61, 0.24), "cura": Color(0.55, 1.0, 0.50)}
const PAREJO := 0.6                  # bloques de desnivel que aguanta un ataque que lo lleva lejos
const PALABRAS := ["FxNum1", "FxNum2", "FxNum3", "FxNum4", "FxPum", "FxCrac", "FxTin", "FxTon", "FxTss", "FxZas", "FxChan", "FxGroa", "FxSkri", "FxPlaf", "FxFlop", "FxClic", "FxSolo", "FxBom0", "FxBom1", "FxBom2",
		"FxAlerta", "FxAlerta2", "FxZzz0", "FxZzz1", "FxZzz2"]
const COMPAS := 4                    # tiempos de un compás: cada cuánto se repite el fondo de batería

var _tiempo := 0.4                   # segundos entre un tiempo y otro
var _pulso := 0.0
var _cae := false                    # recién cayó un tiempo: ahora puede partir un ataque
var _n_pulso := 0
var _desde := Vector3.ZERO           # desde dónde sale lo que va en línea recta
var _corrida := 0.0                  # hasta dónde llega el que corre
var _sigue := ""
var _sigue_s := 0.0
var _golpes_canto := 0
var _tic_canto := 0.0
var _tirado := false
var _aguanta := 0.0                  # en línea la vida la lleva el servidor: lo que se cura la balada lo descuenta de los golpes que vienen
var _ampli: Node3D = null            # el que dejó plantado
var _sin_ampli := 0.0                # segundos que le faltan para tener otro, si se lo rompieron
var _huesos_ampli := []
var _huesos_cuerda := []
var _huesos_letra := []
var _voz_gesto: Node = null
var _debia_volver := false


func preparar(monstruo: Node3D, kit: String) -> void:
	if _todas.is_empty():
		_todas = JSON.parse_string(FileAccess.get_file_as_string(TABLA))
	if not _todas.has(kit):
		_todas.merge(JSON.parse_string(FileAccess.get_file_as_string(SUYA)))
	super(monstruo, kit)
	_tiempo = float(ataques["parlante"]["planta"]["cada"]) * 0.5
	acciones["mareado"] = ["Aturdido", 1.0, float(ataques["mosh"]["si_falla"]["s"]), ""]
	voz = {"herido": ["jabali_rockero_herido1", "jabali_rockero_herido2"], "alerta": ["jabali_rockero_alerta"], "muere": ["jabali_rockero_muere"]}
	for g in gestos:
		gestos[g][1] = "jabali_rockero_gesto_" + str(g).to_lower()
	acciones["sorpresa"][3] = "jabali_rockero_te_vio"
	acciones["gana"][3] = "jabali_rockero_victoria"


func _montar() -> void:
	super()
	_huesos_ampli.clear()
	_huesos_cuerda.clear()
	_huesos_letra.clear()
	if esq == null:
		return
	for i in esq.get_bone_count():
		var n := esq.get_bone_name(i)
		if n == "Ampli" or n.begins_with("Cable"):
			_huesos_ampli.append(i)
		elif n.begins_with("FxCuerda"):
			_huesos_cuerda.append(i)
		elif n in PALABRAS:
			_huesos_letra.append(i)


# ------------------------------------------------------------------ elegir

func _elegir_especial(dist: float) -> bool:
	if _sigue != "":                                       # lo trajo con la cuerda: ahora, el hacha
		var id := _sigue
		var e := Estados.si_hay(_jugador()) if _jugador() != null else null
		if dist <= float(ataques[id]["hasta"]) and (e == null or e.racha() <= 0.0) and m._alcanza_altura():
			_sigue = ""
			return _hacer(id, 0.12)
		return false
	if not _cae:
		return false                                       # espera el tiempo que sigue
	return super(dist)


func _listo(id: String) -> bool:
	if not super(id):
		return false
	var a: Dictionary = ataques[id]
	if a.get("cuando", "") == "rodeado" and not _rodeado():
		return false
	if id in ["parlante", "acople", "balada"] and (_ampli != null or _sin_ampli > 0.0):
		return false                                       # sin amplificador no hay ruido
	return not a.has("camino") or _camino_parejo(float(a["camino"]))


## ¿Tiene a dos o más encima? A quien pelea solo se lo hace si le pega por la espalda.
func _rodeado() -> bool:
	if _atras > 0.0:
		return true
	var n := 0
	var vistos := {}
	for o in [m.jugador] + get_tree().get_nodes_in_group("aliado_combate") + get_tree().get_nodes_in_group("objetivo_combate"):
		if o is Node3D and is_instance_valid(o) and not vistos.has(o) and not o.is_in_group("monstruos") and o != _ampli and o.get("vida") != null and o.get("ko") != true:
			vistos[o] = true
			if _plano((o as Node3D).global_position - m.global_position).length() < 3.0:
				n += 1
	return n >= 2


## ¿Hay piso parejo hasta el jugador y `mas` bloques detrás? Pasa de largo resbalando.
func _camino_parejo(mas: float) -> bool:
	var j := _jugador()
	if j == null:
		return false
	var d := _hacia(j.global_position)
	var largo := _plano(j.global_position - m.global_position).length() + mas
	var y := _suelo(m.global_position)
	for i in range(1, int(ceilf(largo)) + 1):
		var p: Vector3 = m.global_position + d * minf(float(i), largo)
		if not _celda_ok(p, m.global_position) or absf(_suelo(p) - y) > PAREJO:
			return false
	return true


# ------------------------------------------------------------------ cuadro por cuadro

## Si lo interrumpen en medio de un gesto, lo que venía sonando se calla.
func _una_vez(clip: String, que: int, mezcla: float, ritmo: float, planta := 0.0, sonido := "", db := 0.0, tono := 1.0) -> void:
	_callar_gesto()
	super(clip, que, mezcla, ritmo, planta, "", db, tono)
	if sonido == "" or not anim.has_animation(clip):
		return
	var cam := get_viewport().get_camera_3d()
	if cam != null and cam.global_position.distance_to(m.global_position) < 16.0:
		_voz_gesto = Son.ef(sonido, m.global_position, db, tono, 0.0)


func _callar_gesto() -> void:
	if is_instance_valid(_voz_gesto):
		_voz_gesto.volume_db = -60.0
	_voz_gesto = null


func _soltar() -> void:
	if _que == GESTO and _t < _fin - 0.3:
		_callar_gesto()
	_tirado = false
	var dejo := _nombre == "parlante" and _ampli != null
	super()
	if _sigue != "":
		_huye = 0.0
		_respira = 0.0
	elif dejo and not m.replica and m._estado == "caza" and m.puede_mover_estados:
		_retroceder()


## Recién plantado, se va para atrás: así el amplificador queda entre él y el jugador, que lo tiene a mano para romperlo.
func _retroceder() -> void:
	for a in [0.0, 0.5, -0.5, 1.0, -1.0]:
		var d := (-_dir).rotated(Vector3.UP, a)
		var p: Vector3 = m.global_position + d * 2.2
		if _celda_ok(p, m.global_position) and _celda_ok(m.global_position + d * 1.1, m.global_position):
			_huida = p
			_huye = 1.1
			return


func _hacer(nombre: String, mezcla := 0.08) -> bool:
	_golpes_canto = 0
	_tic_canto = 0.0
	_tirado = false
	if nombre != "hachazo":
		_sigue = ""
	return super(nombre, mezcla)


func _paso(accion: String, delta: float) -> void:
	super(accion, delta)
	if _nombre != accion or _a.is_empty():
		return
	match accion:
		"puas":
			_volar_puas(_a["vuela"], _a["golpes"][0])
		"mosh":
			if not m.replica and not _dio[0] and _pasa(float(_a["si_falla"]["t"])):
				_soltar()
				_hacer("mareado", 0.16)
		"salto":                                           # cayó de guata y no había nadie: se queda ahí tirado
			var f: Dictionary = _a["si_falla"]
			_tirado = not _dio[0] and _t >= float(f["t"]) and _t < float(f["t"]) + float(f["tirado"])
			if _tirado:
				_ritmo = float(f["tirado"]) / float(f["s"])
				anim.speed_scale = _ritmo
		"balada":
			_cantar(_a["canta"], delta)


func _golpe(i: int, g: Dictionary) -> void:
	if _nombre == "puas":
		return                                             # cada púa pega cuando pasa
	super(i, g)
	match _nombre:
		"cuerda":
			if _dio[i] and not m.replica:
				_sigue = str(_a["sigue"])
				_sigue_s = 2.5
		"parlante":
			_plantar(_a["planta"], g)


## Van las cinco a la vez, a la misma velocidad que en el clip: al que esté en una línea le llega cuando pasa la púa.
func _volar_puas(v: Dictionary, g: Dictionary) -> void:
	var j := _jugador()
	if j == null or _dio[0] or _t < float(v["t"]) or not m._alcanza_altura():
		return
	var rapidez := float(v["largo"]) / float(v["dura"])
	var va := rapidez * (_t - float(v["t"]))
	var iba := rapidez * (_t0 - float(v["t"]))
	var p := _plano(j.global_position - m.global_position)
	if p.length() > minf(va + 0.3, float(v["largo"])) or p.length() < iba - 0.3:
		return
	for a in v["angulos"]:
		var d := _dir.rotated(Vector3.UP, deg_to_rad(float(a)))
		if p.dot(d) > 0.0 and absf(p.dot(d.cross(Vector3.UP))) <= float(g["ancho"]):
			_dio[0] = true
			_se_nota(0, g, j, true)
			if not m.replica:
				_daniar(j, float(g["mult"]))
			return


# ------------------------------------------------------------------ dónde pega

func _alcanza(g: Dictionary, j: Node3D) -> bool:
	if _a.has("recorre"):                                  # el que corre: su camino, medido desde donde partió
		var c := _plano(j.global_position - _desde)
		var l := c.dot(_dir)
		return l > -0.3 and l <= _corrida and absf(c.dot(_dir.cross(Vector3.UP))) <= float(g["ancho"])
	if not super(g, j):
		return false
	var p := _plano(j.global_position - m.global_position)
	return not _a.has("cono") or p.length() <= 0.3 or rad_to_deg(p.angle_to(_dir)) <= float(_a["cono"]) * 0.5


## Sus avisos dicen el borde exacto: lo de adentro pega, lo de afuera no. Una mancha crece desde el centro y llega al borde justo cuando pega.
func _marcar(f: Dictionary, g: Dictionary) -> void:
	_desde = m.global_position
	if _a.has("recorre"):
		_corrida = _plano(_llega - _desde).length() + float(_a["recorre"]) + 0.6
	if not _se_ve or _a.get("grupo", "") == "basico":
		return
	var piso: Vector3 = m.global_position + Vector3.UP * 0.06
	var dura := float(f["s"]) + 0.04
	var giro := atan2(_dir.x, _dir.z)
	match _nombre:
		"puas":
			for a in _a["vuela"]["angulos"]:
				_aviso(piso, Hiena._malla_tira(float(g["largo"]), float(g["ancho"])), 1.0, giro + deg_to_rad(float(a)), dura, ROJO)
			return
		"bombo":                                           # un círculo por onda, cada uno hasta que llega la suya
			for o in _a["golpes"]:
				_aviso(piso, Hiena._malla_abanico(360.0), float(o["r"]), giro, dura + float(o["t"]) - float(g["t"]), ROJO, o == g)
			return
	match str(g["forma"]):
		"franja":
			_aviso(piso, Hiena._malla_tira(_corrida if _a.has("recorre") else float(g["largo"]), float(g["ancho"])), 1.0, giro, dura, ROJO)
		"zona":
			_aviso(_lugar + Vector3.UP * 0.06, Hiena._malla_abanico(360.0), float(g["r"]), giro, dura, ROJO)
		"propio":
			_aviso(piso, Hiena._malla_abanico(float(_a.get("cono", 360.0))), float(g["r"]), giro, dura, ROJO)


func _aviso(pos: Vector3, malla: ArrayMesh, r: float, giro: float, dura: float, color: Color, crece := true) -> void:
	var a := Kit.animado(_mundo(), pos, dura)
	var mats := []
	for k in (2 if crece else 1):
		var mat := StandardMaterial3D.new()
		mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		mat.vertex_color_use_as_albedo = true
		mat.cull_mode = BaseMaterial3D.CULL_DISABLED
		mat.disable_fog = true
		mat.render_priority = k
		mat.albedo_color = Color(color, 0.0)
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
	var tiempo := _tiempo
	a.paso = func(_n: Node3D, f: float, dt: float) -> void:
		t[0] += dt
		var sale := clampf(float(t[0]) / 0.2, 0.0, 1.0)
		var tapa := sale * minf(1.0, (1.0 - f) * 12.0)
		var k := r * (0.75 + 0.25 * sale)
		mats[0][0].scale = Vector3(k, 1.0, k)
		mats[0][1].albedo_color = Color(color, tapa * (0.72 + 0.28 * exp(-7.0 * fmod(float(t[0]), tiempo) / tiempo)))      # late con la batería
		if mats.size() > 1:
			var c := r * maxf(0.02, f)
			mats[1][0].scale = Vector3(c, 1.0, c)
			mats[1][1].albedo_color = Color(color, tapa * 0.55)


# ------------------------------------------------------------------ lo que hace al pegar

func _poner(j: Node3D, tipo: String, s: float, valor: float) -> void:
	if tipo == "empujado" and _nombre == "parlante":       # empuja el parlante, no él
		Estados.de(j).aplicar(tipo, s, valor, _lugar, m)
		return
	super(j, tipo, s, valor * (float(m.datos["ataque"]) if tipo == "quemado" else 1.0))


## Lo que deja no es una nube: es su camino, que queda ardiendo aunque él ya no esté.
func _dejar_nube(_donde: Vector3, d: Dictionary) -> void:
	var largo := minf(_corrida - 0.6, float(d["largo"]))
	if largo < 1.0:
		return
	var s := float(d["s"])
	var desde: Vector3 = _desde + _dir * 0.4
	var q := d.duplicate()
	q["largo"] = largo
	largo -= 0.4
	var fuego := Luz.soltar(_mundo(), desde + _dir * largo * 0.5 + Vector3.UP * 0.12, {"tex": "llama", "tapa": 0.6, "n": 60 if _calidad < 3 else 20, "vida": 0.6, "dura": s, "forma": "caja",
			"caja": Vector3(float(d["ancho"]) * 0.45, 0.03, largo * 0.5), "vel": [0.6, 1.4], "abre": 12.0, "tam": [0.35, 0.8], "curva": "llama", "rueda": false, "color": Luz.FUEGO})
	fuego.rotation.y = atan2(_dir.x, _dir.z)
	Luz.franja(_mundo(), desde + Vector3.UP * 0.05, desde + _dir * largo + Vector3.UP * 0.05, float(d["ancho"]), s, Color(1.0, 0.42, 0.10, 0.8))
	if not m.replica:
		var a := Kit.animado(_mundo(), desde, s)
		a.paso = Hiena._tic_raya.bind(weakref(m), desde, _dir, q, [0.0])


# ------------------------------------------------------------------ el parlante

func _plantar(d: Dictionary, g: Dictionary) -> void:
	_ampli = Parlante.new()
	_ampli.preparar(self, d, g)
	_mundo().add_child(_ampli)
	var q: Array = d["queda"]
	var giro := Basis(Vector3.UP, atan2(_dir.x, _dir.z))
	_ampli.colocar(_lugar, Transform3D((giro * Basis(Quaternion(q[3], q[4], q[5], q[6]).normalized())).scaled(Vector3.ONE * escala), m.global_position + giro * Vector3(q[0], q[1], q[2]) * escala))


## Lo llama el parlante con cada golpe de sonido que alcanza al jugador.
func pego_parlante(j: Node3D, g: Dictionary, donde: Vector3) -> void:
	if m.replica or not _daniar(j, float(g["mult"])):
		return
	for e in g["estados"]:
		Estados.de(j).aplicar(str(e["tipo"]), float(e["s"]), float(e["valor"]), donde, m)


## Volvió a su espalda, o se lo rompieron: en ese caso un rato no tiene.
func sin_parlante(roto: bool) -> void:
	_ampli = null
	_sin_ampli = 8.0 if roto else 0.0
	if not roto and m._estado != "ko" and _se_ve:
		_nube(m.global_position + (Vector3.UP * 0.8 - _frente() * 0.4) * escala, 8, 0.7)
	elif roto and not m.replica and _que < GOLPE and m._estado == "caza":
		_hacer("mareado", 0.12)                            # ¡su amplificador!


# ------------------------------------------------------------------ la balada

func _cantar(c: Dictionary, delta: float) -> void:
	var r := float(c["r"])
	if _pasa(float(c["desde"])):
		_aviso(m.global_position + Vector3.UP * 0.06, Hiena._malla_abanico(360.0), r, 0.0, float(c["hasta"]) - float(c["desde"]), Color(COLOR["frenado"], 0.8), false)
	if _t >= float(c["desde"]) and _t < float(c["hasta"]):
		_tic_canto -= delta
		if _tic_canto <= 0.0:
			_tic_canto = float(c["cada"])
			if _se_ve and _calidad < 3:
				Luz.onda(_mundo(), m.global_position + Vector3.UP * 0.08, 0.4, r, float(c["cada"]) * 1.1, Color(COLOR["frenado"], 0.65))
			var j := _jugador()
			if not m.replica and j != null and _plano(j.global_position - m.global_position).length() <= r and m._alcanza_altura():
				var e: Dictionary = _a["golpes"][0]["estados"][0]
				_poner(j, "frenado", float(c["cada"]) + 0.3, float(e["valor"]))
	if _pasa(float(c["hasta"])):
		_curarse(float(c["cura"]) * float(m.vida_max))


## La terminó: se siente mucho mejor.
func _curarse(cuanto: float) -> void:
	if int(m.generacion) >= 0:
		_aguanta = cuanto
	else:
		m.vida = minf(float(m.vida_max), float(m.vida) + cuanto)
		_vida = float(m.vida)
		if m._barra:
			m._barra.value = m.vida
	if not _se_ve:
		return
	Luz.onda(_mundo(), m.global_position + Vector3.UP * 0.08, 0.3, 2.4, 0.5, Color(COLOR["cura"], 0.9))
	Luz.soltar(_mundo(), m.global_position + Vector3.UP * 0.6 * escala, {"tex": "suave", "tapa": 0.6, "n": 24, "vida": 0.9, "forma": "anillo", "r": 0.6, "vel": [0.6, 1.4], "abre": 10.0, "tam": [0.12, 0.28],
			"color": [[0.0, Color(COLOR["cura"], 0.0)], [0.15, Color(COLOR["cura"], 1.0)], [1.0, Color(COLOR["cura"], 0.0)]]})


# ------------------------------------------------------------------ el compás

func _vivir(delta: float) -> void:
	super(delta)
	_sin_ampli = maxf(0.0, _sin_ampli - delta)
	_sigue_s -= delta
	if _sigue_s <= 0.0:
		_sigue = ""
	_pulso += delta
	_cae = _pulso >= _tiempo
	if not _cae:
		return
	_pulso = fmod(_pulso, _tiempo)
	_n_pulso = (_n_pulso + 1) % COMPAS
	if m._estado == "caza" or (m.replica and _en_pelea()):
		if _n_pulso == 0:
			_sonar("jabali_rockero_compas", 0.0, 1.0, 22.0)
	else:
		_n_pulso = COMPAS - 1                              # la próxima pelea parte con el primer tiempo


# ------------------------------------------------------------------ cuando le pegan

func al_recibir(danio: int, de_bot := false) -> int:
	if _tirado or (_que == ACCION and _nombre == "mareado"):
		danio = int(round(danio * 1.25))
	else:
		danio = super(danio, de_bot)
	if _aguanta > 0.0 and danio > 1:
		var q := minf(_aguanta, float(danio) * 0.75)
		_aguanta -= q
		danio = maxi(1, int(round(danio - q)))
	return danio


func _doler(cuanto: float, primera: bool) -> void:
	super(cuanto, primera)
	if m.replica or _que != ACCION or _nombre != "balada" or _t >= float(_a["canta"]["hasta"]):
		return
	_golpes_canto += 1
	if _golpes_canto >= int(_a["canta"]["corta_con"]):
		_soltar()
		_hacer("mareado", 0.1)


# ------------------------------------------------------------------ cómo se ve

func _animar(delta: float) -> void:
	super(delta)
	if not _se_ve:
		return
	if _ampli != null or _sin_ampli > 0.0:                 # lo que está en el piso no está en su espalda
		if not (_nombre == "parlante" and _ampli == null):
			for h in _huesos_ampli:
				esq.set_bone_pose_scale(h, Vector3.ONE * 0.001)
		_debia_volver = true
	elif _debia_volver:
		_debia_volver = false
		for h in _huesos_ampli:
			esq.set_bone_pose_scale(h, Vector3.ONE)
	_letras_de_frente()
	if _nombre == "cuerda" and absf(_largo - 1.0) > 0.01:  # la cuerda se alarga entera: sin esto quedan huecos entre pedazo y pedazo
		for h in _huesos_cuerda:
			var e := esq.get_bone_pose_scale(h)
			if e.z > 0.01:
				esq.set_bone_pose_scale(h, Vector3(e.x, e.y, e.z * maxf(1.0, _largo * 1.05)))


## Las palabras y los números de la cuenta se leen desde donde esté la cámara.
func _letras_de_frente() -> void:
	var cam := get_viewport().get_camera_3d()
	if cam == null or _nivel >= 2:
		return
	var d := cam.global_position - m.global_position
	var q := Quaternion(Vector3.UP, atan2(d.x, d.z) - modelo.global_rotation.y)
	for h in _huesos_letra:
		if esq.get_bone_pose_scale(h).x > 0.02:
			var madre := esq.get_bone_parent(h)
			var g := esq.get_bone_global_pose(madre).basis.get_rotation_quaternion() if madre >= 0 else Quaternion.IDENTITY
			esq.set_bone_pose_rotation(h, g.inverse() * q)


func _se_nota(n: int, g: Dictionary, j: Node3D, ok: bool) -> void:
	super(n, g, j, ok)
	if not _se_ve or _calidad >= 3:
		return
	var c: Vector3 = _lugar if str(g["forma"]) == "zona" else m.global_position
	match _nombre:
		"acorde", "acople", "grito":
			_sacudir(0.10, 0.35)
		"salto":
			Luz.soltar(_mundo(), c + Vector3.UP * 0.1, {"tex": "humo", "tapa": 1.0, "n": 22, "vida": 0.9, "forma": "anillo", "r": 0.8, "afuera": true, "alza": 0.4, "vel": [2.0, 4.0], "freno": 4.0, "tam": [0.5, 1.1],
					"curva": "crece", "color": Luz.POLVO})
			_sacudir(0.16, 0.35)
		"solo":
			Luz.relampago(_mundo(), m.global_position + Vector3.UP * 1.4, Color(1.0, 0.85, 0.35), 3.0, float(g["r"]) * 2.0, 0.7)
			for k in 3:
				Luz.onda(_mundo(), m.global_position + Vector3.UP * (0.08 + 0.02 * k), 0.4, float(g["r"]) * (0.8 + 0.2 * k), 0.45 + 0.16 * k, Color(COLOR["aturdido"], 0.85))
			_sacudir(0.22, 0.6)
		"barro":
			if ok:
				Luz.soltar(_mundo(), j.global_position + Vector3.UP * 1.1, {"tex": "suave", "tapa": 1.0, "n": 24, "vida": 0.6, "r": 0.12, "forma": "bola", "afuera": true, "alza": 0.6, "vel": [1.8, 4.0], "grav": Vector3(0, -8.0, 0),
						"tam": [0.08, 0.24], "color": [[0.0, Color(0.36, 0.24, 0.15, 1.0)], [0.7, Color(0.36, 0.24, 0.15, 0.95)], [1.0, Color(0.36, 0.24, 0.15, 0.0)]]})
