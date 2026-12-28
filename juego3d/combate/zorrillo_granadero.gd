extends "res://juego3d/combate/criatura_tecnica.gd"
## Zorrillo Granadero: pelea de lejos y el color de cada granada dice qué estado pone. Sus 18 ataques salen de
## juego/datos/ataques_zorrillo_granadero.json (herramientas/zorrillo_tecnicas.py) y corren como los de los otros monstruos de técnicas; acá está lo
## que solo hace él:
##   Bomba de tufo      deja una nube que envenena; mientras dure, el Chispazo la puede prender: revienta entera, y a él también si está adentro
##   Mina saltarina     se queda en el piso hasta que la pisan (mina_zorrillo.gd)
##   Huevo podrido      deja un charco que frena
##   Granada de ají     levanta una pared de fuego de cuatro bloques, de lado a lado
##   Ráfaga, Cinturón   cada granada cae en su lugar; el cinturón deja un hueco al medio
##   Trinchera          se cubre solo por delante
##   Cola en alto       pega en un cono: a su espalda no llega, y tres golpes por la espalda lo botan
##   Salto cohete       se aleja cinco bloques
## Entre un ataque y otro no se acerca: espera a buena distancia y, si se le arriman, retrocede sin dejar de apuntar.

const SUYA := "res://juego/datos/ataques_zorrillo_granadero.json"
const Mallas := preload("res://juego3d/combate/hiena_punk.gd")     # sus avisos del piso: abanicos y tiras con el borde exacto
const Mina := preload("res://juego3d/combate/mina_zorrillo.gd")
const CHARCO := "res://arte3d/monstruos/zorrillo_granadero/charco.glb"
const TINTA := {"ambar": Color(1.0, 0.52, 0.12), "verde": Color(0.45, 0.86, 0.20), "lila": Color(0.68, 0.42, 0.96), "yema": Color(1.0, 0.80, 0.16),
		"rojo": Color(1.0, 0.24, 0.10), "agua": Color(0.30, 0.86, 0.98)}
const DE_QUE := {"tufo": "verde", "cebolla": "lila", "huevo": "yema", "aji": "rojo", "chispazo": "rojo", "mina": "agua", "calcetin": "agua", "cola_en_alto": "verde",
		"salto_cohete": "lila"}                             # los demás, ámbar: solo daño
const PUESTO := 6.5                  # hasta acá se acerca
const ENCIMA := 3.4                  # más cerca que esto, retrocede
const RETROCEDE := 1.3               # bloques por segundo
const PASO_ATRAS := 0.99             # bloques por segundo a los que el pie de «Retirada» no patina
const SE_QUEMA := 0.10               # parte de su vida que pierde si le revienta su propia nube

const PALABRAS := ["FxPum", "FxBum", "FxPaf", "FxToc", "FxFlop", "FxPuaj", "FxClic", "FxAlerta", "FxAlerta2"]

static var _pintura: ShaderMaterial = null

var v_paseo := 0.95
var _nubes: Array[Dictionary] = []   # las de tufo que siguen en el piso: {pos, hasta, r, cosas}
var _prende := {}                    # la que está apuntando
var _en_puesto := false
var _retro := 0.0                    # le queda de estar retrocediendo
var _espalda := 0                    # golpes por la espalda con la cola en alto
var _cubierto := 0.0
var _vuela := Vector3.INF            # dónde cae el salto cohete
var _estela := 0.0
var _voz_gesto: Node = null
var _letras: Array[int] = []         # los huesos de las palabras (¡PUM!): miran a la cámara


func preparar(monstruo: Node3D, kit: String) -> void:
	if _todas.is_empty():
		_todas = JSON.parse_string(FileAccess.get_file_as_string(TABLA))
	if not _todas.has(kit):
		_todas.merge(JSON.parse_string(FileAccess.get_file_as_string(SUYA)))
	super(monstruo, kit)
	acciones["mareado"] = ["Aturdido", 1.0, float(ataques["cola_en_alto"]["tumba"]["s"]), ""]
	voz = {"herido": [kit + "_herida1", kit + "_herida2"], "alerta": [kit + "_alerta"], "muere": [kit + "_muere"]}
	for g in gestos:
		gestos[g][1] = "%s_gesto_%s" % [kit, str(g).to_lower()]
	acciones["sorpresa"][3] = kit + "_te_vio"
	acciones["gana"][3] = kit + "_victoria"
	r_muerte = 1.32                                        # primero se arrodilla: que no demore tanto en caer
	cuanto_cae = 4.0


func _montar() -> void:
	super()
	_letras.clear()
	if esq != null:
		for n in PALABRAS:
			if esq.find_bone(n) >= 0:
				_letras.append(esq.find_bone(n))


# ------------------------------------------------------------------ elegir

func _listo(id: String) -> bool:
	if not super(id):
		return false
	var a: Dictionary = ataques[id]
	if a.has("pide"):
		return not _nube_a_tiro(float(a["aviso"]) + 0.2, a).is_empty()
	return a.get("cuando", "") != "rodeado" or _rodeado()


## La nube que conviene prender: que alcance a llegar, que esté a tiro y que el jugador ande cerca de ella.
func _nube_a_tiro(queda: float, a: Dictionary) -> Dictionary:
	var j := _jugador()
	for n in _nubes:
		var d := _plano(n["pos"] - m.global_position).length()
		if float(n["hasta"]) - _reloj >= queda and d >= float(a["de"]) and d <= float(a["hasta"]) and j != null and _plano(j.global_position - n["pos"]).length() < float(n["r"]) + 1.4:
			return n
	return {}


## ¿Tiene a dos o más encima? A quien pelea solo se lo hace si le pega por la espalda.
func _rodeado() -> bool:
	return _atras > 0.0 or _cuantos(3.0, false) >= 2


## Cuántos lo están peleando a menos de `r` bloques (por_atras: solo los que tiene a la espalda).
func _cuantos(r: float, por_atras: bool) -> int:
	var n := 0
	var vistos := {}
	for o in [m.jugador] + get_tree().get_nodes_in_group("aliado_combate") + get_tree().get_nodes_in_group("objetivo_combate"):
		if o is Node3D and is_instance_valid(o) and not vistos.has(o) and not o.is_in_group("monstruos") and o.get("vida") != null and o.get("ko") != true:
			vistos[o] = true
			var p := _plano((o as Node3D).global_position - m.global_position)
			if p.length() < r and (not por_atras or p.normalized().dot(_frente()) < -0.15):
				n += 1
	return n


## Ya está a buena distancia: no se acerca más.
func intentar(dist: float) -> bool:
	if super(dist):
		return true
	_en_puesto = anim != null and not m.replica and _que < GOLPE and _estado != "paseo" and dist < PUESTO and _jugador() != null and m._alcanza_altura()
	return _en_puesto


func _vivir(delta: float) -> void:
	super(delta)
	while not _nubes.is_empty() and float(_nubes[0]["hasta"]) <= _reloj:
		_nubes.pop_front()
	_cubierto -= delta
	_retro -= delta
	if not _en_puesto:
		return
	_en_puesto = false
	var j := _jugador()
	if j == null or _que >= GOLPE or _huye > 0.0 or not m.puede_mover_estados:
		return
	var d := _hacia(j.global_position)
	m._mirar(d)
	if _que != NADA or _plano(j.global_position - m.global_position).length() > ENCIMA:
		return
	for giro in [0.0, 0.7, -0.7]:                          # derecho para atrás o, si topa, en diagonal
		var va := -d.rotated(Vector3.UP, giro)
		if _celda_ok(m.global_position + va * 0.7, m.global_position):
			var p: Vector3 = m.global_position + va * RETROCEDE * float(m.mult_estados) * delta
			m.global_position = Vector3(p.x, lerpf(m.global_position.y, _suelo(p), clampf(12.0 * delta, 0.0, 1.0)), p.z)
			_retro = 0.15
			return


func _andar(delta: float) -> void:
	if _retro > 0.0:
		_tocar("Retirada", 0.12, RETROCEDE / PASO_ATRAS * float(m.mult_estados))
		return
	super(delta)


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


func _sonar(nombre: String, db := 0.0, tono := 1.0, hasta := 26.0) -> void:
	if not nombre.contains("_gesto_"):
		super(nombre, db, tono, hasta)
		return
	var cam := get_viewport().get_camera_3d()
	if cam != null and cam.global_position.distance_to(m.global_position) < hasta:
		_voz_gesto = Son.ef(nombre, m.global_position, db, tono, 0.0)


func _callar_gesto() -> void:
	if is_instance_valid(_voz_gesto):
		_voz_gesto.volume_db = -60.0
	_voz_gesto = null


func _soltar() -> void:
	if _que == GESTO and _t < _fin - 0.3:
		_callar_gesto()
	_vuela = Vector3.INF
	super()


func _hacer(nombre: String, mezcla := 0.08) -> bool:
	_espalda = 0
	_vuela = Vector3.INF
	_prende = _nube_a_tiro(0.0, ataques[nombre]) if ataques.has(nombre) and ataques[nombre].has("pide") else {}
	return super(nombre, mezcla)


func _paso(accion: String, delta: float) -> void:
	super(accion, delta)
	if _nombre != accion or _a.is_empty():
		return
	match accion:
		"salto_cohete":
			_volar(delta)
		"cola_en_alto":
			if _se_ve and _calidad < 3 and _t > 1.9 and _t < 2.8:
				_estela -= delta
				if _estela <= 0.0:                         # el olor se junta antes de salir
					_estela = 0.10
					Luz.soltar(_mundo(), m.global_position + Vector3.UP * 1.5 * escala, {"tex": "humo", "tapa": 1.0, "n": 5, "vida": 0.6, "r": 0.4, "vel": [0.1, 0.4], "abre": 180.0,
							"tam": [0.25, 0.55], "curva": "crece", "color": _tono(TINTA["verde"], 0.55)})
		"trinchera":
			if _pasa(1.12) and _se_ve:
				Luz.soltar(_mundo(), m.global_position + _frente() * 0.62 * escala + Vector3.UP * 0.1, {"tex": "humo", "tapa": 1.0, "n": 16, "vida": 0.7, "r": 0.35, "forma": "anillo", "afuera": true,
						"alza": 0.5, "vel": [0.8, 1.8], "freno": 3.0, "tam": [0.35, 0.8], "curva": "crece", "color": Luz.POLVO})


func _apuntar(delta: float) -> void:
	if _a.has("cubre"):                                    # se atrinchera mirando a un lado y ahí se queda: hay que rodearlo
		if _t < float(_a["cubre"]["desde"]):
			var j := _jugador()
			if j != null:
				_dir = _hacia(j.global_position)
		m._mirar(_dir)
		return
	super(delta)


func _calcular(donde: Vector3) -> void:
	if not _fijo:
		if not _prende.is_empty():
			donde = _prende["pos"]
		elif _a.has("mas_alla"):
			donde += _hacia(donde) * float(_a["mas_alla"])
	super(donde)


## El salto: retrocede volando, con la mira puesta en el jugador.
func _volar(delta: float) -> void:
	var v: Array = _a["vuela"]
	if _t < float(v[0]) or _t0 >= float(v[1]):
		return
	if _vuela == Vector3.INF:
		_salio = m.global_position
		_vuela = _salio
		for q in [[5.0, 0.0], [4.0, 0.0], [5.0, 0.6], [5.0, -0.6], [3.0, 0.0], [4.0, 1.1], [4.0, -1.1], [2.0, 0.0]]:
			var p: Vector3 = _salio - _dir.rotated(Vector3.UP, float(q[1])) * float(_a["huye"]) * float(q[0]) / 5.0
			if _celda_ok(p, _salio):
				_vuela = p
				break
		_vuela.y = _suelo(_vuela)
	var k := clampf((_t - float(v[0])) / (float(v[1]) - float(v[0])), 0.0, 1.0)
	m.global_position = _salio.lerp(_vuela, 1.0 - pow(1.0 - k, 1.5))
	_antes = m.global_position
	_estela -= delta
	if _estela <= 0.0 and _se_ve and _calidad < 3:
		_estela = 0.05
		Luz.soltar(_mundo(), m.global_position + Vector3.UP * (0.3 + sube), {"tex": "humo", "tapa": 1.0, "n": 5, "vida": 0.7, "r": 0.12, "vel": [0.2, 0.7], "dir": Vector3.DOWN, "tam": [0.3, 0.7],
				"curva": "crece", "color": Luz.HUMO})


# ------------------------------------------------------------------ dónde pega

func _golpe(i: int, g: Dictionary) -> void:
	if _nombre == "mina":                                  # no pega al caer: se queda esperando
		var x := Mina.new()
		x.preparar(self, _a["mina"], g, _lugar)
		_mundo().add_child(x)
		x.colocar()
		return
	if g.has("cerca"):
		var j := _jugador()
		if j == null or _plano(j.global_position - m.global_position).length() > float(g["cerca"]):
			_dio[i] = false
			return
	super(i, g)
	if not _prende.is_empty():
		_reventar(_prende, float(g["r"]))


func _alcanza(g: Dictionary, j: Node3D) -> bool:
	if str(g["forma"]) == "muro":
		var q := _plano(j.global_position - _lugar)
		return absf(q.dot(_dir)) <= float(g["ancho"]) and absf(q.dot(_dir.cross(Vector3.UP))) <= float(g["largo"])
	if g.has("donde"):
		return _plano(j.global_position - _sitio(g)).length() <= float(g["r"])
	if not super(g, j):
		return false
	var p := _plano(j.global_position - m.global_position)
	return not _a.has("cono") or p.length() < 0.3 or rad_to_deg(p.angle_to(_dir)) <= float(_a["cono"]) * 0.5


## Dónde cae: en el lugar apuntado o, si el golpe trae el suyo, ahí (se corre igual que la granada que se ve volar).
func _sitio(g: Dictionary) -> Vector3:
	if not g.has("donde"):
		return m.global_position if str(g["forma"]) == "propio" else _lugar
	var d: Array = g["donde"]
	var p := _llega + Basis(Vector3.UP, atan2(_dir.x, _dir.z)) * Vector3(float(d[0]), 0.0, _mas_lejos(float(d[1]))) * escala
	p.y = _suelo(p)
	return p


## La rueda del cinturón se corre entera desde `ronda`: si se estirara como las demás, el hueco del medio quedaría largo y no le daría a nadie.
func _mas_lejos(z: float) -> float:
	if not _a.has("ronda"):
		return super(z)
	var junto := float(_a["ronda"])
	var corre := float(_a["z"]) * (_largo - 1.0)
	if z >= junto:
		return z + corre
	return BRAZO + (z - BRAZO) * (junto + corre - BRAZO) / (junto - BRAZO)


func _tinta(g: Dictionary) -> Color:
	return TINTA[str(g.get("color", DE_QUE.get(_nombre, "ambar")))]


## Sus avisos dicen el borde exacto y de qué color viene. La mancha crece desde el centro y llega al borde justo cuando pega.
func _marcar(f: Dictionary, g: Dictionary) -> void:
	if not _se_ve:
		return
	var alto_ := Vector3.UP * 0.06
	var dura := float(f["s"]) + 0.04
	var giro := atan2(_dir.x, _dir.z)
	match str(g["forma"]):
		"muro":
			var lado := _dir.cross(Vector3.UP)
			_aviso(_lugar - lado * float(g["largo"]) + alto_, Mallas._malla_tira(float(g["largo"]) * 2.0, float(g["ancho"])), 1.0, atan2(lado.x, lado.z), dura, _tinta(g))
		"propio":
			_aviso(m.global_position + alto_, Mallas._malla_abanico(float(_a.get("cono", 360.0))), float(g["r"]), giro, dura, _tinta(g))
		_:
			var golpes_: Array = _a["golpes"]
			for i in range(int(f["golpe"]), golpes_.size()):       # todas las de esta tanda
				var q: Dictionary = golpes_[i]
				if q.has("si") or (i > int(f["golpe"]) and q.has("reapunta")):
					break
				_aviso(_sitio(q) + alto_ * (1.0 + 0.1 * i), Mallas._malla_abanico(360.0), float(q["r"]), giro, dura + float(q["t"]) - float(g["t"]), _tinta(q))


func _aviso(pos: Vector3, malla: ArrayMesh, r: float, giro: float, dura: float, color: Color) -> void:
	var a := Kit.animado(_mundo(), pos, dura)
	var partes := []
	for k in 2:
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
		partes.append([mi, mat])
	var t := [0.0]
	a.paso = func(_n: Node3D, f: float, dt: float) -> void:
		t[0] += dt
		var sale := clampf(float(t[0]) / 0.2, 0.0, 1.0)
		var tapa := sale * minf(1.0, (1.0 - f) * 12.0)
		var c := r * maxf(0.02, f)
		partes[0][1].albedo_color = Color(color, tapa * (0.85 + 0.15 * sin(float(t[0]) * 16.0)))
		partes[1][0].scale = Vector3(c, 1.0, c)
		partes[1][1].albedo_color = Color(color, tapa * 0.5)


# ------------------------------------------------------------------ lo que hace al pegar

func _poner(j: Node3D, tipo: String, s: float, valor: float) -> void:
	super(j, tipo, s, valor * (float(m.datos["ataque"]) if tipo == "quemado" else 1.0))


## Lo llama la mina cuando la pisan.
func piso_mina(j: Node3D, g: Dictionary) -> void:
	if m.replica or not _daniar(j, float(g["mult"])):
		return
	for e in g["estados"]:
		_poner(j, str(e["tipo"]), float(e["s"]), float(e["valor"]))


## Prende la nube: se va entera y, si él estaba adentro, también le toca.
func _reventar(n: Dictionary, r: float) -> void:
	_prende = {}
	_nubes.erase(n)
	for c in n["cosas"]:
		if is_instance_valid(c):
			if c.has_method("apagar"):
				c.apagar()
			else:
				c.queue_free()
	if m.replica or _plano(m.global_position - n["pos"]).length() > r:
		return
	m.recibir_golpe(maxi(1, int(round(float(m.vida_max) * SE_QUEMA))))
	if m._estado != "ko":
		_soltar()
		_hacer("mareado", 0.08)


## Lo que queda en el piso sigue ahí aunque él se vaya.
func _dejar_nube(donde: Vector3, d: Dictionary) -> void:
	var s := float(d["s"])
	var lleno := _calidad < 3
	var piso := donde + Vector3.UP * 0.05
	var cosas := []
	var lado := _dir.cross(Vector3.UP)
	match str(d["que"]):
		"tufo":
			var r := float(d["r"])
			cosas.append(Luz.soltar(_mundo(), donde + Vector3.UP * 0.35, {"tex": "humo", "tapa": 1.0, "n": 40 if lleno else 14, "vida": 1.5, "dura": s, "forma": "caja", "caja": Vector3(r * 0.62, 0.25, r * 0.62),
					"abre": 180.0, "vel": [0.1, 0.4], "freno": 0.4, "grav": Vector3(0, 0.25, 0), "tam": [0.8, 1.7], "curva": "crece", "color": _tono(TINTA["verde"], 0.5)}))
			cosas.append(Luz.soltar(_mundo(), donde + Vector3.UP * 0.2, {"tex": "burbuja", "tapa": 1.0, "n": 14 if lleno else 5, "vida": 1.3, "dura": s, "forma": "caja", "caja": Vector3(r * 0.6, 0.1, r * 0.6),
					"abre": 20.0, "vel": [0.4, 0.9], "tam": [0.08, 0.2], "color": _tono(TINTA["verde"].lightened(0.35), 0.9)}))
			cosas.append(Luz.marca(_mundo(), piso, r, s, Color(TINTA["verde"], 0.85)))
			_nubes.append({"pos": donde, "hasta": _reloj + s, "r": r, "cosas": cosas})
		"huevo":
			var r := float(d["r"])
			_poner_charco(donde, r, s)
			Luz.marca(_mundo(), piso + Vector3.UP * 0.02, r, s, Color(TINTA["yema"], 0.8))
			Luz.soltar(_mundo(), donde + Vector3.UP * 0.1, {"tex": "burbuja", "tapa": 1.0, "n": 12 if lleno else 4, "vida": 0.9, "dura": s, "forma": "caja", "caja": Vector3(r * 0.55, 0.02, r * 0.55),
					"vel": [0.05, 0.25], "tam": [0.10, 0.22], "curva": "crece", "color": _tono(TINTA["yema"].lightened(0.3), 0.9)})
		"aji":
			var largo := float(d["largo"])
			var ancho := float(d["ancho"])
			Son.ef(_quien + "_arde", donde)
			for k in 2:                                    # lenguas de fuego, y arriba las chispas
				var fuego := Luz.soltar(_mundo(), donde + Vector3.UP * (0.15 + 0.5 * k), {"tex": ["llama", "chispa"][k], "tapa": [0.6, 0.3][k], "n": [70, 26][k] if lleno else [24, 8][k], "vida": [0.7, 0.9][k],
						"dura": s, "forma": "caja", "caja": Vector3(ancho * 0.55, 0.05, largo * 0.95), "vel": [[1.2, 2.6], [1.4, 3.2]][k], "abre": 12.0, "tam": [[0.5, 1.15], [0.05, 0.12]][k], "curva": ["llama", "baja"][k],
						"rueda": false, "color": [Luz.FUEGO, Luz.CHISPA][k]})
				fuego.rotation.y = atan2(lado.x, lado.z)
			for k in [-1.2, 0.0, 1.2]:
				Luz.mancha(_mundo(), piso + lado * k, 0.8, s * 1.7, Color(0.14, 0.09, 0.07, 0.75))
			Luz.franja(_mundo(), piso - lado * largo, piso + lado * largo, ancho, s, Color(TINTA["rojo"], 0.7))
	if m.replica:
		return
	var a := Kit.animado(_mundo(), donde, s)
	a.paso = _tic.bind(weakref(m), donde, _dir, d, [0.0], cosas)


## El charco de clara y yema, modelado: aparece de golpe y al final se seca.
func _poner_charco(donde: Vector3, r: float, s: float) -> void:
	if not ResourceLoader.exists(CHARCO):
		return
	var a := Kit.animado(_mundo(), donde + Vector3.UP * 0.02, s)
	var c := (load(CHARCO) as PackedScene).instantiate() as Node3D
	pintar(c)
	c.rotation.y = randf() * TAU
	c.scale = Vector3(0.05, 1.0, 0.05)
	a.add_child(c)
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		var k := r * 0.86 * minf(1.0, f * s / 0.16) * (1.0 - smoothstep(1.0 - 0.45 / s, 1.0, f)) + 0.01
		c.scale = Vector3(k, r, k)


## Lo que no es parte de su cuerpo (el charco, la mina) lleva su misma pintura, sin los destellos de cuando le pegan.
static func pintar(n: Node3D) -> void:
	if _pintura == null:
		_pintura = ShaderMaterial.new()
		_pintura.shader = load("res://juego3d/materiales/facetado.gdshader")
		_pintura.set_shader_parameter("fuerza_rebote", 0.8)
	for q in n.find_children("*", "MeshInstance3D", true, false):
		(q as MeshInstance3D).material_override = _pintura


static func _tic(_n: Node3D, _f: float, dt: float, quien: WeakRef, donde: Vector3, dir: Vector3, d: Dictionary, lleva: Array, cosas: Array) -> void:
	lleva[0] += dt
	if lleva[0] < float(d["cada"]):
		return
	lleva[0] = 0.0
	var mo = quien.get_ref()
	if mo == null or (d["que"] == "tufo" and not is_instance_valid(cosas[2])):      # ya la prendieron
		return
	var j = mo.jugador
	if j == null or not is_instance_valid(j) or j.get("ko") == true or absf(j.global_position.y - donde.y) > (2.0 if d["que"] == "tufo" else 0.6):
		return                                             # saltando no pisa el charco ni la llama
	var p: Vector3 = j.global_position - donde
	p.y = 0.0
	if d.has("r") and p.length() > float(d["r"]):
		return
	if d.has("largo") and (absf(p.dot(dir)) > float(d["ancho"]) or absf(p.dot(dir.cross(Vector3.UP))) > float(d["largo"])):
		return
	var e := Estados.de(j)
	if e == null:
		return
	match str(d["que"]):                                   # mientras siga adentro, sigue; pero no se suma sin fin
		"huevo":
			e.aplicar("frenado", 0.8, float(d["freno"]), donde, mo)
		"tufo":
			if not e.tiene("veneno"):
				e.aplicar("veneno", 1.5, float(d["veneno"]) * 3.0 * float(mo.datos["ataque"]), donde, mo)
		"aji":
			if not e.tiene("quemado"):
				e.aplicar("quemado", 1.5, float(d["quema"]) * float(mo.datos["ataque"]), donde, mo)


# ------------------------------------------------------------------ cuando le pegan

func al_recibir(danio: int, de_bot := false) -> int:
	if _que == ACCION and _nombre == "mareado":
		return int(round(danio * 1.25))
	if _que == ACCION and _a.has("cubre") and not de_bot and _t >= float(_a["cubre"]["desde"]) and _t < float(_a["cubre"]["hasta"]):
		var j: Node3D = m.jugador
		if j != null and is_instance_valid(j) and rad_to_deg(_hacia(j.global_position).angle_to(_frente())) <= float(_a["cubre"]["media"]):
			_le_dio_a_los_sacos()
			return maxi(1, int(round(danio * (1.0 - float(_a["cubre"]["reduce"])))))
	return super(danio, de_bot)


func _le_dio_a_los_sacos() -> void:
	if _cubierto > 0.0:
		return
	_cubierto = 0.18
	var p: Vector3 = m.global_position + _frente() * 0.72 * escala + Vector3.UP * 0.42 * escala
	Son.ef("bloqueo", p, 0.0, 0.8)
	if not _se_ve:
		return
	Luz.destello(_mundo(), p, 0.8, 0.14, Color(1.0, 0.95, 0.8, 0.9))
	Luz.soltar(_mundo(), p, {"tex": "suave", "tapa": 1.0, "n": 14, "vida": 0.5, "r": 0.12, "dir": _frente() + Vector3.UP, "abre": 50.0, "vel": [1.0, 2.6], "grav": Vector3(0, -7.0, 0), "tam": [0.05, 0.13],
			"color": _tono(Color(0.86, 0.74, 0.50), 1.0)})


## Con la cola en alto no puede darse vuelta: unos golpes por la espalda y se cae de cabeza.
func _doler(cuanto: float, primera: bool) -> void:
	super(cuanto, primera)
	if m.replica or _que != ACCION or not _a.has("tumba") or _t >= float(_a["golpes"][0]["t"]):
		return
	if _atras > 2.8 or _cuantos(3.5, true) > 0:
		_espalda += 1
		if _espalda >= int(_a["tumba"]["golpes"]):
			_soltar()
			_hacer("mareado", 0.12)


# ------------------------------------------------------------------ cómo se ve

static func _tono(c: Color, a: float) -> Array:
	return [[0.0, Color(c, 0.0)], [0.10, Color(c, a)], [0.65, Color(c, a * 0.85)], [1.0, Color(c, 0.0)]]


func _animar(delta: float) -> void:
	super(delta)
	if not _se_ve or _efectos == null or not _efectos.visible:
		return
	var cam := get_viewport().get_camera_3d()
	if cam == null:
		return
	for h in _letras:
		if esq.get_bone_pose_scale(h).x > 0.05:
			var g := esq.global_basis.get_rotation_quaternion() * esq.get_bone_global_pose(esq.get_bone_parent(h)).basis.get_rotation_quaternion()
			var d := _plano(cam.global_position - esq.global_transform * esq.get_bone_global_pose(h).origin)
			esq.set_bone_pose_rotation(h, g.inverse() * Quaternion(Vector3.UP, atan2(d.x, d.z)))


## Cada estallido es del color de su estado, y pasa aunque no le dé a nadie. El ruido y el destello del golpe, solo si alcanzó.
func _se_nota(_n: int, g: Dictionary, j: Node3D, ok: bool) -> void:
	var fuerte := float(g["mult"])
	var gran := float(g["r"]) >= 1.4
	if _se_ve and not g.has("cerca"):
		_estallido(_sitio(g), g)
	if fuerte >= 1.0 or gran:
		_sacudir(0.05 + 0.05 * fuerte, 0.22)
	if not ok or j == null:
		return
	if fuerte >= 0.7:
		_sonar(_quien + "_golpazo", 0.0, 0.92 if fuerte >= 1.2 else 1.0)
	elif fuerte > 0.0:
		_sonar(_quien + "_pega", 0.0 if fuerte >= 0.3 else -4.0, 1.0)
	if _calidad < 3 and fuerte > 0.0:
		Luz.destello(_mundo(), j.global_position + Vector3.UP * 0.9 - _dir * 0.3, 0.55 + 0.6 * minf(fuerte, 1.5), 0.13, Color(1.0, 0.93, 0.75, 0.9))


func _estallido(c: Vector3, g: Dictionary) -> void:
	var r := float(g["r"])
	var cual := str(g.get("color", DE_QUE.get(_nombre, "ambar")))
	var t: Color = TINTA[cual]
	var piso := c + Vector3.UP * 0.08
	var mucho := 1.0 if _calidad < 3 else 0.4
	match _nombre:
		"culatazo", "boleadoras" when not g.has("si"):
			return                                         # son golpes, no granadas
		"calcetin":
			Luz.soltar(_mundo(), c + Vector3.UP * 1.2, {"tex": "humo", "tapa": 1.0, "n": int(12 * mucho), "vida": 0.8, "r": 0.2, "vel": [0.3, 0.9], "abre": 180.0, "tam": [0.3, 0.7], "curva": "crece",
					"color": _tono(Color(0.62, 0.72, 0.42), 0.6)})
			return
		"coletazo":
			Luz.onda(_mundo(), piso, 0.4, r * 1.1, 0.42, Color(1.0, 0.86, 0.62, 0.75))
			Luz.soltar(_mundo(), piso, {"tex": "humo", "tapa": 1.0, "n": int(20 * mucho), "vida": 0.8, "forma": "anillo", "r": r * 0.5, "afuera": true, "alza": 0.3, "abre": 18.0, "vel": [1.4, 3.0], "freno": 4.0,
					"tam": [0.4, 0.95], "curva": "crece", "color": Luz.POLVO})
			return
		"cola_en_alto":
			var giro := deg_to_rad(float(_a["cono"]) * 0.5)
			for k in 5:                                    # el chorro llena el cono entero
				var d := _dir.rotated(Vector3.UP, giro * (k - 2) / 2.4)
				Luz.soltar(_mundo(), m.global_position + _dir * 0.5 + Vector3.UP * 1.0, {"tex": "humo", "tapa": 1.0, "n": int(22 * mucho), "vida": 1.1, "dura": 0.55, "r": 0.18, "dir": d + Vector3.DOWN * 0.10, "abre": 9.0,
						"vel": [r * 0.95, r * 1.45], "freno": r * 0.55, "tam": [0.5, 1.5], "curva": "crece", "color": _tono(t, 0.62)})
			Luz.onda(_mundo(), m.global_position + Vector3.UP * 0.08, 0.3, 2.4, 0.5, Color(t, 0.8))
			return
	Luz.onda(_mundo(), piso, 0.25, r * 1.12, 0.40, Color(t, 0.85))
	Luz.destello(_mundo(), c + Vector3.UP * 0.4, 0.7 + 0.5 * r, 0.14, Color(t.lightened(0.45), 0.9))
	match cual:
		"verde", "lila":
			Luz.soltar(_mundo(), c + Vector3.UP * 0.35, {"tex": "humo", "tapa": 1.0, "n": int(34 * mucho), "vida": 1.1, "r": 0.25, "forma": "bola", "afuera": true, "alza": 0.35, "vel": [1.0, 1.4 + r], "freno": 2.6,
					"tam": [0.5, 1.2], "curva": "crece", "color": _tono(t, 0.62)})
			if cual == "lila":                             # la cebolla salpica jugo: hace llorar
				Luz.soltar(_mundo(), c + Vector3.UP * 0.5, {"tex": "gotita", "tapa": 1.0, "n": int(20 * mucho), "vida": 0.7, "r": 0.15, "abre": 80.0, "vel": [1.8, 4.0], "grav": Vector3(0, -8.0, 0), "tam": [0.08, 0.18],
						"color": Luz.GOTA})
		"yema":
			for k in 2:                                    # clara y yema
				Luz.soltar(_mundo(), c + Vector3.UP * 0.15, {"tex": "suave", "tapa": 1.0, "n": int(20 * mucho), "vida": 0.6, "r": 0.15, "abre": 65.0, "vel": [1.6, 4.2], "grav": Vector3(0, -9.0, 0), "tam": [0.08, 0.24],
						"color": _tono([Color(1.0, 0.97, 0.88), t][k], 1.0)})
		_:
			_fuego(c, r * (1.15 if _nombre == "chispazo" else 1.0), mucho)


func _fuego(c: Vector3, r: float, mucho: float) -> void:
	Luz.relampago(_mundo(), c + Vector3.UP * 0.8, Color(1.0, 0.55, 0.18), 1.2 + 0.8 * r, 2.5 + r * 2.0, 0.35)
	Luz.soltar(_mundo(), c + Vector3.UP * 0.3, {"tex": "llama", "tapa": 0.6, "n": int((16 + 14 * r) * mucho), "vida": 0.5, "r": 0.3 * r, "forma": "bola", "afuera": true, "alza": 0.7, "vel": [1.0 * r, 2.4 * r], "freno": 3.0,
			"tam": [0.4 * r, 0.95 * r], "curva": "llama", "color": Luz.FUEGO})
	Luz.soltar(_mundo(), c + Vector3.UP * 0.4, {"tex": "humo", "tapa": 1.0, "n": int((8 + 6 * r) * mucho), "vida": 1.2, "r": 0.35 * r, "abre": 60.0, "vel": [0.5, 1.4], "freno": 1.5, "tam": [0.5, 0.7 + 0.5 * r], "curva": "crece",
			"color": Luz.HUMO})
	Luz.soltar(_mundo(), c + Vector3.UP * 0.3, {"tex": "chispa", "n": int((10 + 10 * r) * mucho), "vida": 0.55, "r": 0.1, "abre": 85.0, "vel": [2.0, 3.5 + 2.0 * r], "grav": Vector3(0, -8.0, 0), "tam": [0.08, 0.2], "color": Luz.CHISPA})
	Luz.mancha(_mundo(), c + Vector3.UP * 0.045, 0.45 + 0.4 * r, 2.6, Color(0.14, 0.10, 0.08, 0.8))
