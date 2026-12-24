extends "res://juego3d/combate/criatura_tecnica.gd"
## Hiena Punk: pinta el piso y el piso pelea por ella. Sus 18 ataques salen de juego/datos/ataques_hiena_punk.json (herramientas/punk_tecnicas.py) y
## corren como los de los otros monstruos de técnicas; acá está lo que solo hace ella:
##   Vaivén             la cadena pega de lejos: pegarse a ella es seguro (el círculo claro)
##   Pintura, Carcajada pegan en abanico: al frente, o en todos lados menos a su espalda
##   Firma, Raya        lo que pinta queda: un charco que frena, una raya que arde
##   Paseo              engancha y se lo lleva seis bloques (es un agarre); solo donde el piso es parejo
##   Hoyo pintado       adentro no se le puede pegar; si sale y no muerde a nadie, queda mareada
##   Remolino           solo si la rodean, o si le pegan por la espalda
##   Globo de chicle    persigue despacio y se revienta de un golpe (globo_chicle.gd)
##   Pogo               si termina el baile anda más rápido un rato; tres golpes se lo cortan
##   Obra maestra       arde todo el dibujo menos los dos ojos (los círculos claros)

const SUYA := "res://juego/datos/ataques_hiena_punk.json"
const GloboChicle := preload("res://juego3d/combate/globo_chicle.gd")
const SEGURO := Color(0.62, 1.0, 0.42, 0.95)                     # donde no pega
const TINTA := {"limon": Color(0.80, 0.95, 0.14), "amarillo": Color(0.98, 0.76, 0.16), "rojo": Color(1.0, 0.24, 0.13), "morado": Color(0.66, 0.36, 0.95),
		"negro": Color(0.13, 0.10, 0.15), "azul": Color(0.36, 0.62, 0.95), "rosa": Color(1.0, 0.42, 0.64)}
const PRISA := 1.25                  # cuánto más rápido anda después del Pogo
const PAREJO := 0.6                  # bloques de desnivel que aguanta un ataque que la lleva lejos

static var _mallas := {}

var _prisa := 0.0
var _estela := 0.0
var _baile := 0                      # golpes que lleva recibidos mientras baila
var _lata := -1
var _voz_gesto: Node = null


func preparar(monstruo: Node3D, kit: String) -> void:
	if _todas.is_empty():
		_todas = JSON.parse_string(FileAccess.get_file_as_string(TABLA))
	if not _todas.has(kit):
		_todas.merge(JSON.parse_string(FileAccess.get_file_as_string(SUYA)))
	super(monstruo, kit)
	acciones["mareada"] = ["Aturdido", 1.0, float(ataques["hoyo"]["si_falla"]["s"]), ""]
	voz = {"herido": ["hiena_punk_herida1", "hiena_punk_herida2"], "alerta": ["hiena_punk_alerta"], "muere": ["hiena_punk_muere"]}
	for g in gestos:
		gestos[g][1] = "hiena_punk_gesto_" + str(g).to_lower()
	acciones["sorpresa"][3] = "hiena_punk_te_vio"
	acciones["gana"][3] = "hiena_punk_victoria"


func _montar() -> void:
	super()
	if esq != null:
		_lata = esq.find_bone("Lata")


# ------------------------------------------------------------------ elegir

func _listo(id: String) -> bool:
	if not super(id):
		return false
	var a: Dictionary = ataques[id]
	if a.get("cuando", "") == "rodeada" and not _rodeada():
		return false
	return not a.has("camino") or _camino_parejo(float(a["camino"]))


## ¿Tiene a dos o más encima? A quien pelea solo se lo hace si le pega por la espalda.
func _rodeada() -> bool:
	if _atras > 0.0:
		return true
	var n := 0
	var vistos := {}
	for o in [m.jugador] + get_tree().get_nodes_in_group("aliado_combate") + get_tree().get_nodes_in_group("objetivo_combate"):
		if o is Node3D and is_instance_valid(o) and not vistos.has(o) and not o.is_in_group("monstruos") and o.get("vida") != null and o.get("ko") != true:
			vistos[o] = true
			if _plano((o as Node3D).global_position - m.global_position).length() < 3.0:
				n += 1
	return n >= 2


## ¿Hay `largo` bloques sin escalones ni agua hacia el jugador? La animación la lleva sola por ahí.
func _camino_parejo(largo: float) -> bool:
	var j := _jugador()
	if j == null:
		return false
	var d := _hacia(j.global_position)
	var y := _suelo(m.global_position)
	for i in range(1, int(ceilf(largo)) + 1):
		var p: Vector3 = m.global_position + d * minf(float(i), largo)
		if not _celda_ok(p, m.global_position) or absf(_suelo(p) - y) > PAREJO:
			return false
	return true


# ------------------------------------------------------------------ cuadro por cuadro

## Si la interrumpen en medio de un gesto, lo que venía sonando se calla.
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
	super()


func _hacer(nombre: String, mezcla := 0.08) -> bool:
	_baile = 0
	return super(nombre, mezcla)


func _paso(accion: String, delta: float) -> void:
	super(accion, delta)
	if _nombre != accion or _a.is_empty():
		return
	if _a.has("lata") and (_pasa(0.12) or _pasa(0.34)):
		_agita(TINTA[str(_a["lata"])])
	match accion:
		"paseo":
			if _presa != null:                             # la cadena se recoge: de lo lejos que estaba a donde va en el paseo
				_largo = move_toward(_largo, 1.0, delta * 5.0)
		"globo":
			if _pasa(float(_a["persigue"]["t"])):
				_soltar_globo(_a["persigue"], _a["golpes"][0])
		"pogo":
			if _pasa(float(_a["canta"]["hasta"])):
				_darse_prisa(float(_a["canta"]["da"]["s"]))
		"hoyo":
			if not m.replica and not _dio[0] and _pasa(float(_a["si_falla"]["t"])):
				_soltar()
				_hacer("mareada", 0.18)


func _golpe(i: int, g: Dictionary) -> void:
	if _nombre == "globo":
		return                                             # ese pega cuando el globo llega
	super(i, g)


## El color de lo que viene: gotitas de esa pintura saltan de la lata cuando suena la bolita.
func _agita(c: Color) -> void:
	if not _se_ve or _calidad >= 3 or _lata < 0:
		return
	var p := esq.global_transform * esq.get_bone_global_pose(_lata).origin
	Luz.soltar(_mundo(), p + Vector3.UP * 0.12, {"tex": "suave", "tapa": 1.0, "n": 12, "vida": 0.45, "r": 0.05, "abre": 60.0, "vel": [1.0, 2.2], "grav": Vector3(0, -4.0, 0),
			"tam": [0.07, 0.16], "color": _tono(c, 1.0)})
	Luz.destello(_mundo(), p + Vector3.UP * 0.1, 0.55, 0.16, Color(c, 0.8))


static func _tono(c: Color, a: float) -> Array:
	return [[0.0, Color(c, 0.0)], [0.08, Color(c, a)], [0.65, Color(c, a * 0.9)], [1.0, Color(c, 0.0)]]


# ------------------------------------------------------------------ dónde pega

func _alcanza(g: Dictionary, j: Node3D) -> bool:
	if not super(g, j):
		return false
	var p := _plano(j.global_position - m.global_position)
	if g.has("hueco") and p.length() < float(g["hueco"]):
		return false
	if _a.has("cono") and p.length() > 0.3 and rad_to_deg(p.angle_to(_dir)) > float(_a["cono"]) * 0.5:
		return false
	for s in g.get("seguros", []):
		if _plano(j.global_position - _del_piso(s)).length() < float(s[2]):
			return false
	return true


## Un punto del dibujo (medido desde ella, mirando hacia donde mira) en el mundo.
func _del_piso(s: Array) -> Vector3:
	return m.global_position + Basis(Vector3.UP, atan2(_dir.x, _dir.z)) * Vector3(float(s[0]), 0.0, float(s[1]))


## Sus avisos dicen el borde exacto: lo de adentro pega, lo de afuera no, y lo claro es donde está a salvo. Una mancha crece desde el centro y llega al borde
## justo cuando pega. (Los de Luz.marca se dibujan algo más chicos que el golpe.)
func _marcar(f: Dictionary, g: Dictionary) -> void:
	if not _se_ve or _nombre == "globo" or _a.get("grupo", "") == "basico":
		return
	var piso: Vector3 = m.global_position + Vector3.UP * 0.06
	var dura := float(f["s"]) + 0.04
	var giro := atan2(_dir.x, _dir.z)
	match str(g["forma"]):
		"franja":
			_aviso(piso, _malla_tira(float(g["largo"]), float(g["ancho"])), 1.0, giro, dura, ROJO)
		"zona":
			_aviso(_lugar + Vector3.UP * 0.06, _malla_abanico(360.0), float(g["r"]), giro, dura, ROJO)
		"propio":
			if g.has("hueco"):                             # pega dos veces en el mismo anillo: el aviso dura hasta la segunda
				dura += float(_a["golpes"][-1]["t"]) - float(g["t"])
				_aviso(piso + Vector3.UP * 0.01, _malla_abanico(360.0), float(g["hueco"]), giro, dura, SEGURO, false)
			_aviso(piso, _malla_abanico(float(_a.get("cono", 360.0))), float(g["r"]), giro, dura, ROJO)
			for s in g.get("seguros", []):
				_aviso(_del_piso(s) + Vector3.UP * 0.07, _malla_abanico(360.0), float(s[2]), giro, dura + 1.2, SEGURO, false)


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
	a.paso = func(_n: Node3D, f: float, dt: float) -> void:
		t[0] += dt
		var sale := clampf(float(t[0]) / 0.2, 0.0, 1.0)
		var tapa := sale * minf(1.0, (1.0 - f) * 12.0)
		var k := r * (0.75 + 0.25 * sale)
		mats[0][0].scale = Vector3(k, 1.0, k)
		mats[0][1].albedo_color = Color(color, tapa * (0.85 + 0.15 * sin(float(t[0]) * 16.0)))
		if mats.size() > 1:
			var c := r * maxf(0.02, f)
			mats[1][0].scale = Vector3(c, 1.0, c)
			mats[1][1].albedo_color = Color(color, tapa * 0.55)


## Un disco o un pedazo de disco de radio 1, con el borde grueso por adentro.
static func _malla_abanico(grados: float) -> ArrayMesh:
	if _mallas.has(grados):
		return _mallas[grados]
	var ancho := deg_to_rad(grados)
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n := maxi(10, int(ancho * 9.0))
	var aros := [[0.0, 0.16], [0.86, 0.34], [0.93, 0.95], [1.0, 0.95]]      # [radio, cuánto tapa]
	for i in n:
		var a0 := -ancho * 0.5 + ancho * i / n
		var a1 := -ancho * 0.5 + ancho * (i + 1) / n
		for k in aros.size() - 1:
			var q := []
			for e in [[a0, k], [a1, k], [a1, k + 1], [a0, k + 1]]:
				q.append([Vector3(sin(float(e[0])), 0, cos(float(e[0]))) * float(aros[int(e[1])][0]), float(aros[int(e[1])][1])])
			_cara(st, q)
	if grados < 359.0:
		for l in [-1.0, 1.0]:                              # los dos lados rectos
			var d := Vector3(sin(ancho * 0.5 * l), 0, cos(ancho * 0.5 * l))
			var c: Vector3 = d.cross(Vector3.UP) * 0.05 * l + Vector3.UP * 0.004
			_cara(st, [[Vector3.ZERO, 0.9], [d, 0.9], [d + c, 0.9], [c, 0.9]])
	_mallas[grados] = st.commit()
	return _mallas[grados]


## Una franja que parte de ella: `ancho` para cada lado.
static func _malla_tira(largo: float, ancho: float) -> ArrayMesh:
	var clave := "%.2f x %.2f" % [largo, ancho]
	if _mallas.has(clave):
		return _mallas[clave]
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var b := 0.09
	for q in [[-ancho, ancho, 0.0, largo, 0.18], [-ancho, -ancho + b, 0.0, largo, 0.95], [ancho - b, ancho, 0.0, largo, 0.95], [-ancho, ancho, largo - b, largo, 0.95]]:
		_cara(st, [[Vector3(q[0], 0, q[2]), q[4]], [Vector3(q[1], 0, q[2]), q[4]], [Vector3(q[1], 0, q[3]), q[4]], [Vector3(q[0], 0, q[3]), q[4]]])
	_mallas[clave] = st.commit()
	return _mallas[clave]


static func _cara(st: SurfaceTool, q: Array) -> void:
	for e in [0, 1, 2, 0, 2, 3]:
		st.set_color(Color(1, 1, 1, float(q[e][1])))
		st.add_vertex(q[e][0])


# ------------------------------------------------------------------ lo que hace al pegar

func _poner(j: Node3D, tipo: String, s: float, valor: float) -> void:
	super(j, tipo, s, valor * (float(m.datos["ataque"]) if tipo == "quemado" else 1.0))


## Lo que pinta se queda ahí aunque ella se vaya.
func _dejar_nube(donde: Vector3, d: Dictionary) -> void:
	var s := float(d["s"])
	var quien: WeakRef = weakref(m)
	if str(d["color"]) == "pintura":
		var r := float(d["r"])
		var c: Color = TINTA["amarillo"]
		Luz.mancha(_mundo(), donde + Vector3.UP * 0.045, r * 1.12, s * 1.25, Color(c, 0.92))
		Luz.marca(_mundo(), donde + Vector3.UP * 0.06, r, s, Color(c.lightened(0.25), 0.9))
		Luz.soltar(_mundo(), donde + Vector3.UP * 0.08, {"tex": "burbuja", "tapa": 1.0, "n": 14 if _calidad < 3 else 5, "vida": 0.8, "dura": s, "forma": "caja", "caja": Vector3(r * 0.6, 0.02, r * 0.6),
				"vel": [0.05, 0.25], "tam": [0.10, 0.24], "curva": "crece", "color": _tono(c, 0.9)})
		if not m.replica:
			var a := Kit.animado(_mundo(), donde, s)
			a.paso = _tic_charco.bind(quien, donde, d, [0.0])
		return
	var desde: Vector3 = m.global_position + _dir * 0.4
	var largo := float(d["largo"]) - 0.4
	var fuego := Luz.soltar(_mundo(), desde + _dir * largo * 0.5 + Vector3.UP * 0.12, {"tex": "llama", "tapa": 0.6, "n": 60 if _calidad < 3 else 20, "vida": 0.6, "dura": s, "forma": "caja",
			"caja": Vector3(float(d["ancho"]) * 0.45, 0.03, largo * 0.5), "vel": [0.6, 1.4], "abre": 12.0, "tam": [0.35, 0.8], "curva": "llama", "rueda": false, "color": Luz.FUEGO})
	fuego.rotation.y = atan2(_dir.x, _dir.z)
	Luz.franja(_mundo(), desde + Vector3.UP * 0.05, desde + _dir * largo + Vector3.UP * 0.05, float(d["ancho"]), s, Color(1.0, 0.42, 0.10, 0.8))
	if not m.replica:
		var a := Kit.animado(_mundo(), desde, s)
		a.paso = _tic_raya.bind(quien, desde, _dir, d, [0.0])


static func _pisa(quien: WeakRef, donde: Vector3) -> Node3D:
	var mo = quien.get_ref()
	if mo == null:
		return null
	var j = mo.jugador
	if j == null or not is_instance_valid(j) or j.get("ko") == true or absf(j.global_position.y - donde.y) > 0.6:
		return null                                        # saltando no lo pisa
	return j


static func _tic_charco(_n: Node3D, _f: float, dt: float, quien: WeakRef, donde: Vector3, d: Dictionary, lleva: Array) -> void:
	lleva[0] += dt
	if lleva[0] < float(d["cada"]):
		return
	lleva[0] = 0.0
	var j := _pisa(quien, donde)
	if j != null and Vector2(j.global_position.x - donde.x, j.global_position.z - donde.z).length() <= float(d["r"]):
		Estados.de(j).aplicar("frenado", 0.8, float(d["freno"]), donde, quien.get_ref())


static func _tic_raya(_n: Node3D, _f: float, dt: float, quien: WeakRef, desde: Vector3, dir: Vector3, d: Dictionary, lleva: Array) -> void:
	lleva[0] += dt
	if lleva[0] < float(d["cada"]):
		return
	lleva[0] = 0.0
	var j := _pisa(quien, desde)
	if j == null:
		return
	var p := j.global_position - desde
	p.y = 0.0
	if p.dot(dir) < 0.0 or p.dot(dir) > float(d["largo"]) - 0.4 or absf(p.dot(dir.cross(Vector3.UP))) > float(d["ancho"]):
		return
	var e := Estados.de(j)
	if not e.tiene("quemado"):                             # mientras siga adentro, sigue ardiendo; no se suma sin fin
		e.aplicar("quemado", 1.5, float(d["quema"]) * 0.5 * float(quien.get_ref().datos["ataque"]), desde, quien.get_ref())


## El chicle se le suelta de la boca y sale a buscar al jugador.
func _soltar_globo(d: Dictionary, g: Dictionary) -> void:
	var g_ := GloboChicle.new()
	g_.preparar(self, d, g, esq.global_transform * esq.get_bone_global_pose(_cabeza).origin + _dir * 0.45 * escala + Vector3.UP * 0.12 * escala)
	_mundo().add_child(g_)
	g_.colocar()


## Lo llama el globo cuando toca al jugador.
func pego_globo(j: Node3D, g: Dictionary) -> void:
	if m.replica or not _daniar(j, float(g["mult"])):
		return
	for e in g["estados"]:
		_poner(j, str(e["tipo"]), float(e["s"]), float(e["valor"]))


# ------------------------------------------------------------------ pogo

func _darse_prisa(s: float) -> void:
	_prisa = s
	m.mult_furia = PRISA
	Luz.onda(_mundo(), m.global_position + Vector3.UP * 0.08, 0.3, 2.4, 0.5, Color(TINTA["limon"], 0.9))
	Luz.soltar(_mundo(), m.global_position + Vector3.UP * 0.2, {"tex": "trazo", "larga": 2.2, "tapa": 0.7, "n": 26, "vida": 0.55, "forma": "anillo", "r": 0.5, "afuera": true, "alza": 1.6, "vel": [2.4, 4.6],
			"freno": 2.0, "tam": [0.16, 0.30], "color": _tono(TINTA["limon"], 1.0)})


func _vivir(delta: float) -> void:
	super(delta)
	if _prisa <= 0.0:
		return
	_prisa -= delta
	if m._estado != "caza" or _prisa <= 0.0:
		_prisa = 0.0
		m.mult_furia = 1.0
		return
	if _que != ACCION:
		_respira -= delta * (PRISA - 1.0)
	for k in _espera:
		_espera[k] = float(_espera[k]) - delta * (PRISA - 1.0)
	_estela -= delta
	if _estela <= 0.0 and _se_ve and _calidad < 3:
		_estela = 0.14
		Luz.soltar(_mundo(), m.global_position + Vector3.UP * randf_range(0.3, 1.6) * escala, {"tex": "trazo", "larga": 2.6, "tapa": 0.7, "n": 4, "vida": 0.4, "r": 0.4, "dir": -_frente(), "abre": 14.0,
				"vel": [1.6, 3.0], "tam": [0.12, 0.22], "color": _tono(TINTA["limon"], 0.95)})


# ------------------------------------------------------------------ cuando le pegan

func al_recibir(danio: int, de_bot := false) -> int:
	if _que == ACCION and oculto:
		return 0                                           # está adentro del hoyo
	if _que == ACCION and _nombre == "mareada":
		return int(round(danio * 1.25))
	return super(danio, de_bot)


func _doler(cuanto: float, primera: bool) -> void:
	super(cuanto, primera)
	if m.replica or _que != ACCION or _nombre != "pogo" or _t >= float(_a["canta"]["hasta"]):
		return
	_baile += 1
	if _baile >= int(_a["canta"]["corta_con"]):
		_soltar()
		_hacer("mareada", 0.1)


# ------------------------------------------------------------------ cómo se ve

func _se_nota(n: int, g: Dictionary, j: Node3D, ok: bool) -> void:
	super(n, g, j, ok)
	if not _se_ve or _calidad >= 3:
		return
	var c: Vector3 = _lugar if str(g["forma"]) == "zona" else m.global_position
	match _nombre:
		"candadazo", "tobillo", "palanca", "patineta":
			if ok:
				_salpica(j.global_position + Vector3.UP * 0.9, TINTA["limon"], 12, 1.0)
		"pintura":
			if ok:
				_salpica(j.global_position + Vector3.UP * 1.1, TINTA["morado"], 26, 1.2)
		"bombardeo":
			_salpica(c + Vector3.UP * 0.2, [TINTA["limon"], TINTA["azul"], TINTA["rosa"]][n % 3], 22, 1.3)
			Luz.mancha(_mundo(), c + Vector3.UP * 0.05, 0.8, 2.2, Color([TINTA["limon"], TINTA["azul"], TINTA["rosa"]][n % 3], 0.9))
		"hoyo":
			_salpica(c + Vector3.UP * 0.3, TINTA["negro"], 30, 1.6)
		"derrape":
			Luz.soltar(_mundo(), m.global_position + _dir * 3.6 + Vector3.UP * 0.1, {"tex": "chispa", "n": 24, "vida": 0.5, "r": 0.3, "dir": _dir + Vector3.UP * 0.5, "abre": 40.0, "vel": [2.5, 5.5],
					"grav": Vector3(0, -7.0, 0), "tam": [0.10, 0.22], "color": Luz.CHISPA})
		"carcajada":
			for k in 3:
				Luz.onda(_mundo(), m.global_position + Vector3.UP * (0.08 + 0.02 * k), 0.4, float(g["r"]) * (0.8 + 0.25 * k), 0.4 + 0.16 * k, Color(TINTA["rosa"], 0.8))
		"obra":
			_incendio(float(g["r"]), g["seguros"])


func _salpica(p: Vector3, c: Color, cuantas: int, fuerza: float) -> void:
	Luz.soltar(_mundo(), p, {"tex": "suave", "tapa": 1.0, "n": cuantas, "vida": 0.6, "r": 0.12, "forma": "bola", "afuera": true, "alza": 0.6, "vel": [1.6 * fuerza, 3.6 * fuerza], "grav": Vector3(0, -8.0, 0),
			"tam": [0.08, 0.24], "color": _tono(c, 1.0)})


## Arde el dibujo entero menos los ojos.
func _incendio(r: float, ojos: Array) -> void:
	Luz.relampago(_mundo(), m.global_position + Vector3.UP * 1.2, Color(1.0, 0.5, 0.15), 3.0, r * 2.0, 0.9)
	for i in 26:
		var a := i * 2.39996
		var q := r * sqrt((i + 0.5) / 26.0) * 0.95
		var p: Vector3 = m.global_position + Vector3(cos(a) * q, 0.1, sin(a) * q)
		var libre := q > 0.9
		for s in ojos:
			libre = libre and _plano(p - _del_piso(s)).length() > float(s[2]) + 0.2
		if libre:
			Luz.soltar(_mundo(), p, {"tex": "llama", "tapa": 0.6, "n": 10, "vida": 0.65, "dura": 1.3, "r": 0.35, "vel": [1.4, 3.0], "abre": 14.0, "tam": [0.5, 1.15], "curva": "llama", "rueda": false, "color": Luz.FUEGO})
