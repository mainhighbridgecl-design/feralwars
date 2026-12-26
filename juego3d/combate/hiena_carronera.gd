extends "res://juego3d/combate/criatura_tecnica.gd"
## Hiena Carroñera, la jefa de la horda de chatarra. Sus 18 ataques salen de juego/datos/ataques_hiena_carronera.json (herramientas/carronera_tecnicas.py)
## y corren como los de los otros monstruos de técnicas; acá está lo que solo hace ella:
##   Tambor, Mil voces, Herrumbre, Ariete    el golpe avanza: pega cuando pasa por donde está el jugador (`pasa`). La onda del tambor se salta
##   Aliento, Cuerno    pegan mientras duran, y solo adelante (`sigue`, `cono`)
##   Mil voces          entre una sombra y otra queda un hueco (`carriles`)
##   La horda entera    a sus soldados nunca les pega: al lado de cada uno no pasa nada (los círculos claros, `seguros`)
##   Estandarte         lo planta y, mientras siga en pie, pega más fuerte; se rompe de tres golpes (estandarte_carronera.gd)
##   Ariete             si no pilla a nadie clava el tronco en la tierra y queda mareada
##   Estofado           ese pedazo de piso envenena un rato
##   Soldado volador    el balde le queda puesto en la cabeza al que le pegó
## Balde, Colador y Escoba andan con ella aunque no salgan en el ataque: tropa_carronera.gd.

const SUYA := "res://juego/datos/ataques_hiena_carronera.json"
const COSAS := "res://arte3d/monstruos/hiena_carronera/cosas/"
const Punk := preload("res://juego3d/combate/hiena_punk.gd")     # de ella son las mallas de los avisos
const Estandarte := preload("res://juego3d/combate/estandarte_carronera.gd")
const Tropa := preload("res://juego3d/combate/tropa_carronera.gd")
const SEGURO := Color(0.62, 1.0, 0.42, 0.95)                     # donde no pega
const CALDO := Color(0.49, 0.74, 0.20)
const OXIDO := Color(0.86, 0.42, 0.16)
const SANGRE := Color(1.0, 0.23, 0.15)
const PAREJO := 0.6                  # bloques de desnivel que aguanta un ataque que la lleva lejos

var _abiertos := []                  # golpes que siguen pasando: [cuál, el golpe, hasta qué segundo, ya pegó]
var _estandarte: Node3D = null
var _h_estandarte := -1
var _tropa: Node3D = null
var _reserva := 0.0                  # vida que le cubre lo que se comió
var _brasa := 0.0
var _voz_gesto: Node = null


func preparar(monstruo: Node3D, kit: String) -> void:
	if _todas.is_empty():
		_todas = JSON.parse_string(FileAccess.get_file_as_string(TABLA))
	if not _todas.has(kit):
		_todas.merge(JSON.parse_string(FileAccess.get_file_as_string(SUYA)))
	super(monstruo, kit)
	acciones["mareada"] = ["Aturdido", 1.0, float(ataques["ariete"]["si_falla"]["s"]), ""]
	voz = {"herido": ["hiena_carronera_herida1", "hiena_carronera_herida2"], "alerta": ["hiena_carronera_alerta"], "muere": ["hiena_carronera_muere"]}
	r_muerte = 1.3
	cuanto_cae = 6.6                   # se resiste a caer, y sus soldados se quedan con ella
	for g in gestos:
		gestos[g][1] = "hiena_carronera_gesto_" + str(g).to_lower()
	acciones["sorpresa"][3] = "hiena_carronera_te_vio"
	acciones["gana"][3] = "hiena_carronera_victoria"


func _ready() -> void:
	super()
	if esq != null:
		_tropa = Tropa.new()
		_tropa.preparar(self)
		_mundo().add_child.call_deferred(_tropa)


func _montar() -> void:
	super()
	if esq != null:
		_h_estandarte = esq.find_bone("Estandarte")


func _exit_tree() -> void:
	super()
	for n in [_tropa, _estandarte]:
		if n != null and is_instance_valid(n):
			n.queue_free()


## Mientras una animación usa a los tres, los que andan sueltos por el campamento no se ven.
func usa_tropa() -> bool:
	return _que != NADA and _clip in tabla.get("con_tropa", [])


# ------------------------------------------------------------------ elegir

func _listo(id: String) -> bool:
	if not super(id):
		return false
	var a: Dictionary = ataques[id]
	if a.get("cuando", "") == "sin_estandarte" and _plantado():
		return false
	return not a.has("camino") or _camino_parejo(float(a["camino"]))


func _plantado() -> bool:
	return _estandarte != null and is_instance_valid(_estandarte) and not _estandarte.ko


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
	_abiertos.clear()
	super()


func _hacer(nombre: String, mezcla := 0.08) -> bool:
	_abiertos.clear()
	return super(nombre, mezcla)


func _paso(accion: String, delta: float) -> void:
	super(accion, delta)
	if _nombre != accion or _a.is_empty():
		return
	for o in _abiertos:
		_sigue_pegando(o)
	if _a.has("si_pega") and _dio[0] and _pasa(float(_a["si_pega"])):
		_soltar()                                          # le dio: no se le queda trabada
		return
	if _a.has("otra_vez") and _pasa(float(_a["otra_vez"]["t"])):
		var q: Dictionary = _a["otra_vez"]
		var g: Dictionary = _a["golpes"][int(q["golpe"])]
		_tira(g, float(g["t"]) - _t, float(q["hasta"]) - float(g["t"]))
	if _a.has("planta"):
		if _t < 1.0:
			_mirar_jugador()
		if _pasa(float(_a["planta"]["t"])):
			_plantar(_a["planta"])
	if accion == "estofado" and _pasa(float(_a["golpes"][0]["t"]) - 0.24):
		_volcar_olla()
	if _a.has("si_falla") and not m.replica and not _dio[0] and _pasa(float(_a["si_falla"]["t"])):
		_soltar()
		_hacer("mareada", 0.18)


## Los golpes que duran quedan anotados y se miran cuadro a cuadro; el resto pega en su segundo, como siempre.
func _golpe(i: int, g: Dictionary) -> void:
	if not (g.has("pasa") or g.has("sigue")):
		super(i, g)
		return
	_dio[i] = false
	_abiertos.append([i, g, float(g["pasa"][-1][0]) if g.has("pasa") else float(g["t"]) + float(g["sigue"]), false])
	_parte(i, g)


func _sigue_pegando(o: Array) -> void:
	var g: Dictionary = o[1]
	var j := _jugador()
	if bool(o[3]) or j == null or _t0 > float(o[2]) or not m._alcanza_altura() or not _alcanza(g, j):
		return
	if g.has("pasa") and not _pasa_por(g, j):
		return
	if g.has("salta") and j.global_position.y - _suelo(j.global_position) > SALTO:
		return
	o[3] = true
	_dio[int(o[0])] = true
	_impacto(g, j)
	if m.replica:
		return
	if float(g["mult"]) > 0.0 and not _daniar(j, float(g["mult"])):
		_dio[int(o[0])] = false                            # lo esquivó o lo tapó: tampoco le pone nada
		return
	for e in g["estados"]:
		_poner(j, str(e["tipo"]), float(e["s"]), float(e["valor"]))


## ¿Va pasando justo por donde está?
func _pasa_por(g: Dictionary, j: Node3D) -> bool:
	var d := _plano(j.global_position - _centro(g)).length() if str(g["forma"]) == "propio" else _plano(j.global_position - m.global_position).dot(_dir)
	return d > _frente_de(g["pasa"], _t0) - 0.35 and d < _frente_de(g["pasa"], _t) + 0.20


static func _frente_de(k: Array, t: float) -> float:
	for i in range(1, k.size()):
		if t < float(k[i][0]):
			return lerpf(float(k[i - 1][1]), float(k[i][1]), clampf((t - float(k[i - 1][0])) / (float(k[i][0]) - float(k[i - 1][0])), 0.0, 1.0))
	return float(k[-1][1])


# ------------------------------------------------------------------ dónde pega

func _centro(g: Dictionary) -> Vector3:
	return m.global_position + _dir * float(g.get("centro", 0.0))


func _alcanza(g: Dictionary, j: Node3D) -> bool:
	var p := _plano(j.global_position - m.global_position)
	match str(g["forma"]):
		"propio":
			if _plano(j.global_position - _centro(g)).length() > float(g["r"]):
				return false
			if _a.has("cono") and p.length() > 0.3 and rad_to_deg(p.angle_to(_dir)) > float(_a["cono"]) * 0.5:
				return false
		"franja":
			var l := p.dot(_dir)
			var x := p.dot(Vector3.UP.cross(_dir))
			var pilla := false
			for c in g.get("carriles", [0.0]):
				pilla = pilla or absf(x - float(c)) <= float(g["ancho"])
			if not pilla or l < -0.3 or l > float(g["largo"]):
				return false
		_:
			if _plano(j.global_position - _lugar - _dir * float(g.get("mas", 0.0))).length() > float(g["r"]):
				return false
	for s in g.get("seguros", []):
		if _plano(j.global_position - _del_piso(s)).length() < float(s[2]):
			return false
	return true


## Un punto del dibujo (medido desde donde queda parada, mirando hacia donde mira) en el mundo.
func _del_piso(s: Array) -> Vector3:
	return _llega + Basis(Vector3.UP, atan2(_dir.x, _dir.z)) * Vector3(float(s[0]), 0.0, float(s[1]))


## Sus avisos dicen el borde exacto: lo de adentro pega, lo de afuera no, y lo claro es donde está a salvo. Una mancha crece desde el centro y llega al borde
## justo cuando pega. Los golpes que duran dejan el aviso puesto hasta que terminan.
func _marcar(f: Dictionary, g: Dictionary) -> void:
	if _a.get("grupo", "") == "basico":                    # (aunque la cámara no la esté mirando: el que está parado encima lo tiene que ver)
		return
	var dura := float(f["s"]) + 0.04
	var giro := atan2(_dir.x, _dir.z)
	match str(g["forma"]):
		"franja":
			_tira(g, dura, float(g["pasa"][-1][0]) - float(g["t"]) if g.has("pasa") else 0.0)
		"zona":
			for q in _a["golpes"]:                         # la marcha se marca entera: un círculo por tajo
				_aviso(_mundo(), _lugar + _dir * float(q.get("mas", 0.0)) + Vector3.UP * 0.06, Punk._malla_abanico(360.0), float(q["r"]), giro, dura + float(q["t"]) - float(g["t"]), ROJO)
			for s in g.get("seguros", []):
				var p := _del_piso(s)
				p.y = _suelo(p)
				_aviso(_mundo(), p + Vector3.UP * 0.075, Punk._malla_abanico(360.0), float(s[2]), giro, dura + 0.5, SEGURO, false)
		"propio":
			_aviso(_mundo(), _centro(g) + Vector3.UP * 0.06, Punk._malla_abanico(float(_a.get("cono", 360.0))), float(g["r"]), giro, dura, ROJO, true, float(g.get("sigue", 0.0)))


func _tira(g: Dictionary, dura: float, queda: float) -> void:
	var lado := Vector3.UP.cross(_dir)
	for c in g.get("carriles", [0.0]):
		_aviso(_mundo(), m.global_position + lado * float(c) + Vector3.UP * 0.06, Punk._malla_tira(float(g["largo"]), float(g["ancho"])), 1.0, atan2(_dir.x, _dir.z), dura, ROJO, true, queda)


static func _aviso(padre: Node, pos: Vector3, malla: ArrayMesh, r: float, giro: float, dura: float, color: Color, crece := true, queda := 0.0) -> void:
	var a := Kit.animado(padre, pos, dura + queda)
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
			var c := r * clampf(float(t[0]) / dura, 0.02, 1.0)
			mats[1][0].scale = Vector3(c, 1.0, c)
			mats[1][1].albedo_color = Color(color, tapa * 0.55)


# ------------------------------------------------------------------ lo que hace al pegar

## Con el estandarte en pie pega más fuerte, sin pasarse nunca del doble de su ataque.
func _daniar(j: Node3D, mult: float) -> bool:
	if _plantado():
		mult = minf(2.0, mult * (1.0 + float(ataques["estandarte"]["planta"]["mas"]) * 0.01))
	if not super(j, mult):
		return false
	if _a.has("cura"):                                     # (la vida la lleva el servidor: lo que se come no la cura, le cubre los golpes que vienen)
		_reserva = minf(_reserva + float(m.vida_max) * float(_a["cura"]) * 0.01, float(m.vida_max) * 0.12)
	return true


func _poner(j: Node3D, tipo: String, s: float, valor: float) -> void:
	super(j, tipo, s, valor * (float(m.datos["ataque"]) if tipo == "quemado" else 1.0))


func _plantar(d: Dictionary) -> void:
	if _plantado():
		return
	var e := Estandarte.new()
	e.preparar(self, d)
	var p: Vector3 = m.global_position + Basis(Vector3.UP, modelo.rotation.y) * Vector3(-0.62, 0.0, 0.92) * escala
	_mundo().add_child(e)
	e.colocar(Vector3(p.x, _suelo(p), p.z), modelo.rotation.y)
	_estandarte = e


## Lo llama el estandarte: se lo rompieron. Los demás ven caer el suyo.
func se_lo_rompieron() -> void:
	if not m.replica:
		m.avisar_acto("+rompe")


func acto_red(nombre: String, puntos: Array) -> void:
	if nombre == "+rompe":
		if _plantado():
			_estandarte.romper()
		return
	super(nombre, puntos)


## El caldo sale volando de la olla hasta el círculo.
func _volcar_olla() -> void:
	var h := esq.find_bone("OllaG")
	if h < 0 or not _se_ve:
		return
	var p := esq.global_transform * esq.get_bone_global_pose(h).origin + _dir * 0.25 + Vector3.UP * 0.1
	var g := Vector3(0, -14.0, 0)
	var s := 0.34
	var v := (_lugar - p - g * s * s * 0.5) / s
	Luz.soltar(_mundo(), p, {"tex": "suave", "tapa": 1.0, "n": 46 if _calidad < 3 else 16, "vida": s * 1.1, "dura": 0.22, "r": 0.12, "dir": v.normalized(), "abre": 6.0, "vel": [v.length() * 0.93, v.length() * 1.05], "grav": g,
			"tam": [0.18, 0.42], "curva": "brilla", "color": _tono(CALDO, 1.0)})


## Ese pedazo de piso queda malo aunque ella se vaya.
func _dejar_nube(donde: Vector3, d: Dictionary) -> void:
	var s := float(d["s"])
	var r := float(d["r"])
	Luz.mancha(_mundo(), donde + Vector3.UP * 0.045, r * 1.12, s * 1.2, Color(CALDO.darkened(0.12), 0.95))
	Luz.marca(_mundo(), donde + Vector3.UP * 0.06, r, s, Color(CALDO.lightened(0.35), 0.9))
	Luz.soltar(_mundo(), donde + Vector3.UP * 0.08, {"tex": "burbuja", "tapa": 1.0, "n": 18 if _calidad < 3 else 6, "vida": 0.9, "dura": s, "forma": "caja", "caja": Vector3(r * 0.62, 0.02, r * 0.62),
			"vel": [0.05, 0.30], "tam": [0.12, 0.30], "curva": "crece", "color": _tono(CALDO.lightened(0.25), 0.95)})
	Luz.soltar(_mundo(), donde + Vector3.UP * 0.2, {"tex": "humo", "tapa": 1.0, "n": 10 if _calidad < 3 else 4, "vida": 1.6, "dura": s, "forma": "caja", "caja": Vector3(r * 0.5, 0.05, r * 0.5),
			"vel": [0.25, 0.6], "abre": 14.0, "tam": [0.4, 0.9], "curva": "crece", "color": [[0.0, Color(0.62, 0.80, 0.36, 0.0)], [0.25, Color(0.62, 0.80, 0.36, 0.30)], [1.0, Color(0.55, 0.66, 0.42, 0.0)]]})
	if not m.replica:
		var a := Kit.animado(_mundo(), donde, s)
		a.paso = _tic_caldo.bind(weakref(m), donde, d, [0.0])


static func _tic_caldo(_n: Node3D, _f: float, dt: float, quien: WeakRef, donde: Vector3, d: Dictionary, lleva: Array) -> void:
	lleva[0] += dt
	if lleva[0] < float(d["cada"]):
		return
	lleva[0] = 0.0
	var j := Punk._pisa(quien, donde)
	if j == null or Vector2(j.global_position.x - donde.x, j.global_position.z - donde.z).length() > float(d["r"]):
		return
	var e := Estados.de(j)
	if e != null and not e.tiene("veneno"):                # mientras siga adentro, sigue envenenado; no se suma sin fin
		e.aplicar("veneno", 1.5, float(d["veneno"]) * 0.35 * float(quien.get_ref().datos["ataque"]), donde, quien.get_ref())


## El balde le queda puesto en la cabeza hasta que se le pasa la ceguera.
func _poner_balde(j: Node3D, s: float) -> void:
	var ruta := COSAS + "cubo.glb"
	if not ResourceLoader.exists(ruta) or not _se_ve:
		return
	var n := (load(ruta) as PackedScene).instantiate() as Node3D
	vestir(n, m._mat)
	var a := Kit.animado(_mundo(), j.global_position, s)
	a.process_priority = 101
	a.add_child(n)
	var e := Estados.si_hay(j)
	var alto_: float = e._alto if e != null else (j.cabeza().y - j.global_position.y if j.has_method("cabeza") else 1.3)
	var tam := escala * 1.62 * alto_ / 1.5
	n.scale = Vector3.ONE * tam
	a.paso = _balde_puesto.bind(weakref(j), n, alto_, tam, s)


## (aparte y sin nada de ella: puede irse antes de que se caiga el balde)
static func _balde_puesto(yo: Node3D, f: float, _dt: float, quien: WeakRef, n: Node3D, alto_: float, tam: float, s: float) -> void:
	var q = quien.get_ref()
	if q == null:
		yo.visible = false
		return
	yo.global_position = q.global_position + Vector3.UP * alto_ * 0.66
	var cuerpo = q.get("modelo" if q.get("modelo") != null else "_modelo")
	if cuerpo is Node3D:
		yo.global_rotation.y = (cuerpo as Node3D).global_rotation.y
	var cae := clampf(f * s / 0.14, 0.0, 1.0)
	n.position.y = 0.5 * (1.0 - cae * cae)
	n.rotation = Vector3(0.10 * sin(f * s * 9.0), 0.0, 0.14 * sin(f * s * 6.0 + 1.0)) * cae
	n.scale = Vector3.ONE * tam * clampf((1.0 - f) * s / 0.12, 0.01, 1.0)


## Le pone a un modelo suelto suyo el mismo material de su piel. `lejos`: con cuál de sus mallas.
static func vestir(n: Node3D, mat: Material) -> void:
	for q in n.find_children("*", "MeshInstance3D", true, false):
		(q as MeshInstance3D).material_override = mat
		(q as MeshInstance3D).visible = q.name == "Piel"


# ------------------------------------------------------------------ cuando le pegan

func al_recibir(danio: int, de_bot := false) -> int:
	if _que == ACCION and _nombre == "mareada":
		danio = int(round(danio * 1.25))
	else:
		danio = super(danio, de_bot)
	if _reserva <= 0.0:
		return danio
	var para := mini(danio >> 1, ceili(_reserva))
	_reserva -= para
	return danio - para


# ------------------------------------------------------------------ cómo se ve

func _vivir(delta: float) -> void:
	super(delta)
	if m._estado == "paseo" and float(m.vida) >= float(m.vida_max):
		_reserva = 0.0
	if not _plantado() or not _se_ve or _calidad >= 3:
		return
	_brasa -= delta
	if _brasa <= 0.0:                                      # con el estandarte en pie echa brasas: pega más fuerte
		_brasa = 0.16
		Luz.soltar(_mundo(), m.global_position + Vector3.UP * randf_range(0.2, 1.5) * escala, {"tex": "llama", "tapa": 0.6, "n": 3, "vida": 0.55, "r": 0.45 * escala, "vel": [0.6, 1.3], "abre": 20.0, "tam": [0.16, 0.34],
				"curva": "llama", "rueda": false, "color": Luz.FURIA})


func _animar(delta: float) -> void:
	super(delta)
	if _h_estandarte >= 0 and _plantado():
		esq.set_bone_pose_scale(_h_estandarte, Vector3.ONE * 0.002)      # lo tiene plantado, no en la espalda


## Igual que siempre, pero contando que en algunos ataques el cuerpo entero avanza y que lo que lanza sale de su mano (`pasado`).
func _mas_lejos(z: float) -> float:
	var yo := esq.get_bone_pose_position(_raiz).z
	var desde := float(_a.get("pasado", BRAZO))
	var blanco := float(_a["z"])
	var junto := maxf(desde + 0.1, blanco - 0.5)
	var corre := blanco * (_largo - 1.0)
	var p := z + yo
	if p <= desde:
		return z
	if p >= junto:
		return z + corre
	return desde + (p - desde) * (junto + corre - desde) / (junto - desde) - yo


## Lo que se oye y se ve en el jugador cuando lo pilla un golpe de los que duran.
func _impacto(g: Dictionary, j: Node3D) -> void:
	var fuerte := float(g["mult"])
	_sonar(_quien + ("_golpazo" if fuerte >= 0.7 else "_pega"), 0.0, 1.0)
	_sacudir(0.05 + 0.06 * fuerte, 0.22)
	if _calidad < 3 and _se_ve:
		var p := j.global_position + Vector3.UP * 0.9
		Luz.destello(_mundo(), p - _dir * 0.3, 0.6 + 0.5 * minf(fuerte, 1.5), 0.13, Color(1.0, 0.93, 0.75, 0.9))
		match _nombre:
			"aliento":
				Luz.soltar(_mundo(), p, {"tex": "llama", "tapa": 0.6, "n": 22, "vida": 0.6, "r": 0.35, "vel": [0.8, 2.0], "abre": 30.0, "tam": [0.3, 0.7], "curva": "llama", "rueda": false, "color": Luz.FUEGO})
			"mil_voces":
				Luz.soltar(_mundo(), p, {"tex": "humo", "tapa": 1.0, "n": 16, "vida": 0.7, "r": 0.4, "vel": [0.6, 1.6], "abre": 60.0, "tam": [0.4, 0.9], "curva": "crece", "color": Luz.HUMO})
			"herrumbre", "ariete":
				_astillas(p, 14, 1.2)


## Lo que se ve cuando parte un golpe de los que duran (el clip ya trae la onda, el fuego y las sombras).
func _parte(i: int, g: Dictionary) -> void:
	if _nombre in ["ariete", "tambor"]:
		_sacudir(0.05, 0.2)
	if not _se_ve or _calidad >= 3:
		return
	var c := _centro(g)
	match _nombre:
		"tambor":
			if i + 1 < _a["golpes"].size():                # el próximo golpe: el círculo se vuelve a llenar a compás
				_aviso(_mundo(), c + Vector3.UP * 0.06, Punk._malla_abanico(360.0), float(g["r"]), 0.0, float(_a["golpes"][i + 1]["t"]) - _t, ROJO)
			Luz.soltar(_mundo(), c + Vector3.UP * 0.12, {"tex": "humo", "tapa": 1.0, "n": 18, "vida": 0.7, "forma": "anillo", "r": 0.7, "afuera": true, "alza": 0.12, "vel": [4.5, 7.5], "freno": 5.0, "tam": [0.35, 0.8], "curva": "crece", "color": Luz.POLVO})
		"cuerno":
			Luz.soltar(_mundo(), m.global_position + _dir * 1.1 + Vector3.UP * 1.3 * escala, {"tex": "trazo", "larga": 3.0, "tapa": 0.6, "n": 40, "vida": 0.5, "dura": float(g["sigue"]), "r": 0.25, "dir": _dir + Vector3.DOWN * 0.12, "abre": 24.0,
					"vel": [8.0, 12.0], "freno": 5.0, "tam": [0.10, 0.22], "color": [[0.0, Color(1, 0.98, 0.9, 0.0)], [0.15, Color(1, 0.98, 0.9, 0.8)], [1.0, Color(1, 0.98, 0.9, 0.0)]]})
		"aliento":
			var p: Vector3 = m.global_position + _dir * 1.35 * escala + Vector3.UP * 1.05 * escala
			Luz.soltar(_mundo(), p, {"tex": "llama", "tapa": 0.6, "n": 90, "vida": 0.6, "dura": float(g["sigue"]), "r": 0.14, "dir": _dir + Vector3.DOWN * 0.20, "abre": 19.0, "vel": [5.0, 8.5], "freno": 4.0, "tam": [0.45, 1.25], "curva": "crece",
					"rueda": false, "color": Luz.FUEGO})
			Luz.relampago(_mundo(), p + _dir * 1.2, Color(1.0, 0.5, 0.15), 2.2, 6.0, float(g["sigue"]))
		"ariete":
			Luz.soltar(_mundo(), m.global_position + Vector3.UP * 0.15, {"tex": "humo", "tapa": 1.0, "n": 20, "vida": 0.9, "r": 0.5, "dir": -_dir + Vector3.UP * 0.4, "abre": 30.0, "vel": [1.5, 3.5], "freno": 3.0, "tam": [0.5, 1.1], "curva": "crece", "color": Luz.POLVO})


func _se_nota(n: int, g: Dictionary, j: Node3D, ok: bool) -> void:
	super(n, g, j, ok)
	if ok and _nombre == "soldado" and _a.has("balde"):
		_poner_balde(j, float(_a["balde"]))
	if not _se_ve or _calidad >= 3:
		return
	var c: Vector3 = _lugar + _dir * float(g.get("mas", 0.0)) if str(g["forma"]) == "zona" else m.global_position
	match _nombre:
		"tajo", "marcha", "desentierro":
			_astillas(c + Vector3.UP * 0.1, 10, 1.0)
			Luz.soltar(_mundo(), c + Vector3.UP * 0.1, {"tex": "humo", "tapa": 1.0, "n": 9, "vida": 0.6, "r": 0.3, "vel": [0.6, 1.6], "abre": 70.0, "freno": 3.0, "tam": [0.35, 0.8], "curva": "crece", "color": Luz.POLVO})
			if _nombre == "desentierro":
				_tierra(c, 26, 1.5)
		"reves", "cabezazo":
			if ok:
				_astillas(j.global_position + Vector3.UP * 1.0, 14, 1.1)
		"aplaston":
			_tierra(c, 30, 1.3)
			Luz.mancha(_mundo(), c + Vector3.UP * 0.045, float(g["r"]) * 0.8, 2.6, Color(0.24, 0.17, 0.12, 0.6))
		"bocado":
			if ok:
				Luz.onda(_mundo(), m.global_position + Vector3.UP * 0.08, 1.4, 0.3, 0.4, Color(0.35, 0.88, 0.54, 0.85))
		"estofado":
			Luz.soltar(_mundo(), c + Vector3.UP * 0.15, {"tex": "suave", "tapa": 1.0, "n": 34, "vida": 0.6, "r": 0.4, "forma": "anillo", "afuera": true, "alza": 1.1, "vel": [2.2, 4.6], "grav": Vector3(0, -9.0, 0), "tam": [0.12, 0.34], "color": _tono(CALDO, 1.0)})
		"soldado":
			_astillas(c + Vector3.UP * 0.9, 16, 1.2)
		"horda":
			_tierra(c, 40, 2.0)
			Luz.relampago(_mundo(), c + Vector3.UP * 1.2, Color(1.0, 0.45, 0.2), 2.6, float(g["r"]) * 1.8, 0.4)
			for k in 3:
				Luz.onda(_mundo(), c + Vector3.UP * (0.08 + 0.02 * k), 0.4, float(g["r"]) * (0.7 + 0.2 * k), 0.35 + 0.14 * k, Color(SANGRE, 0.8))


## Chispas y óxido que saltan de la cuchilla.
func _astillas(p: Vector3, cuantas: int, fuerza: float) -> void:
	Luz.soltar(_mundo(), p, {"tex": "chispa", "n": cuantas, "vida": 0.45, "r": 0.12, "dir": Vector3.UP - _dir * 0.4, "abre": 65.0, "vel": [1.8 * fuerza, 4.2 * fuerza], "grav": Vector3(0, -9.0, 0), "tam": [0.08, 0.20], "color": Luz.CHISPA})
	Luz.soltar(_mundo(), p, {"tex": "suave", "tapa": 1.0, "n": int(cuantas * 0.6), "vida": 0.5, "r": 0.12, "abre": 70.0, "vel": [1.2 * fuerza, 2.8 * fuerza], "grav": Vector3(0, -9.0, 0), "tam": [0.05, 0.12], "color": _tono(OXIDO, 1.0)})


func _tierra(p: Vector3, cuantas: int, fuerza: float) -> void:
	Luz.soltar(_mundo(), p + Vector3.UP * 0.1, {"tex": "suave", "tapa": 1.0, "n": cuantas, "vida": 0.75, "r": 0.4, "forma": "anillo", "afuera": true, "alza": 1.8, "vel": [2.0 * fuerza, 4.0 * fuerza], "grav": Vector3(0, -11.0, 0),
			"tam": [0.10, 0.30], "color": _tono(Color(0.36, 0.25, 0.17), 1.0)})


static func _tono(c: Color, a: float) -> Array:
	return [[0.0, Color(c, 0.0)], [0.08, Color(c, a)], [0.65, Color(c, a * 0.9)], [1.0, Color(c, 0.0)]]
