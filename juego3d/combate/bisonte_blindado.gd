extends "res://juego3d/combate/criatura_tecnica.gd"
## Bisonte Blindado: el tanque del pelotón del Lince. Pega cerca, avisa mucho y manda en el terreno. Sus 18 ataques salen de
## juego/datos/ataques_bisonte_blindado.json (herramientas/bisonte_tecnicas.py) y corren como los de los otros monstruos de técnicas; acá está lo que
## solo hace él:
##   Embestida, Trineo   corre de verdad por el terreno y pega con el cuerpo, donde te encuentre. Si da con un muro, el mareado es él
##   Topadora            cuatro empujones con el escudo mientras avanza: si te sales por un costado, sigue de largo
##   Planchazo           salta justo hasta el círculo
##   Estampida           tres carreras; entre una y otra se da vuelta y vuelve a apuntar. Al final queda sin aire
##   Rompesuelo          la grieta queda en el piso y frena al que la pisa
##   Lazo de lana        la cuerda mide lo que haya hasta el jugador y se acorta cuando lo trae
##   Bola Bolita         va y vuelve por la misma línea
##   Bramido             por tres segundos no se le puede pegar a otro monstruo
##   Muro                los monstruos que están detrás suyo reciben menos daño
##   Devuelve el golpe   solo si le pegan por delante
## El escudo cubre por delante; por la espalda no hay nada: rodearlo es la manera de ganarle.

const SUYA := "res://juego/datos/ataques_bisonte_blindado.json"
const Punk := preload("res://juego3d/combate/hiena_punk.gd")      # de ahí salen las mallas de los avisos del piso
const CELESTE := Color(0.50, 0.82, 1.0, 0.95)
const FRENTE := 0.15                 # coseno desde el que cuenta como «por delante»
const MURO := 1.2                    # bloques de alto que ya no sube corriendo: ahí se estrella
const PECHO := 0.55                  # bloques por delante de su centro: con eso atropella
const AL_BRAMIDO := 18.0             # bloques a la redonda de donde salen los otros monstruos mientras dura el Bramido
const PALABRAS := {"escudazo": "¡TONK!", "cabezazo": "¡POC!", "embestida": "¡BUM!", "cornada": "¡PUM!", "topadora": "¡TONK!", "barrido": "¡ZAS!", "trineo": "¡PUM!",
		"devuelve": "¡PUM!", "estampida": "¡CRAC!", "bola": "¡POC!"}

static var _provocador: WeakRef = null      # a cuál de los bisontes mira ahora el jugador de este juego

var _tr := 0                         # en qué tramo de la carrera va
var _k := 1.0                        # cuánto se alarga o acorta ese tramo
var _toco: Array[bool] = []          # a quién ya se llevó por delante cada golpe
var _quieto := false                 # dio con algo que no lo deja seguir
var _voz_gesto: Node = null
var _apartados: Array = []           # los monstruos que el Bramido dejó fuera de alcance
var _provoca := 0.0
var _provocado: Node3D = null
var _tapa := 0.0
var _choco := false                  # la carrera terminó contra un muro
var _letras: Array[int] = []         # las palabras que trae el modelo (¡MUUU!, ¡CLAC!...)
var _por_atras := false              # el último golpe le entró por la espalda


func preparar(monstruo: Node3D, kit: String) -> void:
	if _todas.is_empty():
		_todas = JSON.parse_string(FileAccess.get_file_as_string(TABLA))
	if not _todas.has(kit):
		_todas.merge(JSON.parse_string(FileAccess.get_file_as_string(SUYA)))
	super(monstruo, kit)
	var c: Dictionary = tabla["choque"]
	acciones["choque"] = [str(c["clip"]), float(c["ritmo"]), float(c["corta"]), "bisonte_blindado_choque"]
	voz = {"herido": ["bisonte_blindado_herida1", "bisonte_blindado_herida2"], "alerta": ["bisonte_blindado_alerta"], "muere": ["bisonte_blindado_muere"]}
	for g in gestos:
		gestos[g][1] = "bisonte_blindado_gesto_" + str(g).to_lower()
	acciones["sorpresa"][3] = "bisonte_blindado_te_vio"
	acciones["gana"][3] = "bisonte_blindado_victoria"
	r_muerte = 1.25                                        # la suya es larga: primero deja a Bolita a salvo
	cuanto_cae = 4.9                                       # y no se va antes de caer


# ------------------------------------------------------------------ elegir

func _listo(id: String) -> bool:
	if not super(id):
		return false
	var a: Dictionary = ataques[id]
	match str(a.get("cuando", "")):
		"rodeado":
			return _rodeado()
		"aliados":
			return not _companeros(7.0).is_empty()
	return not a.has("ruta") or _hay_paso()


## ¿Tiene a dos o más encima? A quien pelea solo se lo hace si le pega por la espalda.
func _rodeado() -> bool:
	if _atras > 0.0:
		return true
	var vistos := {}
	for o in [m.jugador] + get_tree().get_nodes_in_group("aliado_combate") + get_tree().get_nodes_in_group("objetivo_combate"):
		if o is Node3D and is_instance_valid(o) and not o.is_in_group("monstruos") and o.get("vida") != null and o.get("ko") != true \
				and _plano((o as Node3D).global_position - m.global_position).length() < 3.0:
			vistos[o] = true
	return vistos.size() >= 2


## Los otros monstruos en pie, hasta `r` bloques.
func _companeros(r: float) -> Array:
	var o := []
	for q in get_tree().get_nodes_in_group("monstruos"):
		if q != m and q is Node3D and q.get("_estado") != null and str(q.get("_estado")) != "ko" and _plano((q as Node3D).global_position - m.global_position).length() < r:
			o.append(q)
	return o


## Que no haya un muro entre él y el jugador: si no, se estrellaría siempre contra el mismo.
func _hay_paso() -> bool:
	var j := _jugador()
	if j == null:
		return false
	return _libre(_hacia(j.global_position), minf(6.0, _plano(j.global_position - m.global_position).length())) > 0.0


## Hasta dónde puede correr hacia allá, si quiere hacer `largo` bloques. Negativo: ese es el largo, pero al final hay un muro.
func _libre(d: Vector3, largo: float) -> float:
	var p: Vector3 = m.global_position
	var s := 0.0
	while s < largo:
		var paso := minf(0.5, largo - s)
		var q := p + d * paso
		if not _celda_ok(q + d * 0.4, p):
			return -maxf(s, 0.1) if _es_muro(q + d * 0.4, p) else maxf(s, 0.1)
		p = q
		p.y = _suelo(q)
		s += paso
	return largo


func _es_muro(p: Vector3, desde: Vector3) -> bool:
	return _suelo(p) - _suelo(desde) > MURO


# ------------------------------------------------------------------ la voz: si lo interrumpen, lo que venía sonando se calla

func _una_vez(clip: String, que: int, mezcla: float, ritmo: float, planta := 0.0, sonido := "", db := 0.0, tono := 1.0) -> void:
	_callar_gesto()
	super(clip, que, mezcla, ritmo, planta, "", db, tono)
	if sonido == "" or not anim.has_animation(clip):
		return
	var cam := get_viewport().get_camera_3d()
	if cam != null and cam.global_position.distance_to(m.global_position) < 18.0:
		_voz_gesto = Son.ef(sonido, m.global_position, db, tono, 0.0)


func _callar_gesto() -> void:
	if is_instance_valid(_voz_gesto):
		_voz_gesto.volume_db = -60.0
	_voz_gesto = null


# ------------------------------------------------------------------ cuadro por cuadro

func _hacer(nombre: String, mezcla := 0.08) -> bool:
	_tr = 0
	_k = 1.0
	_quieto = false
	_choco = false
	_tapa = 0.0
	_toco.clear()
	if not super(nombre, mezcla):
		return false
	for i in (_a["golpes"].size() if _a.has("golpes") else 0):
		_toco.append(false)
	if nombre == "choque":
		_porrazo()
	elif nombre == "muro":
		_dir = _hacia(_jugador().global_position) if _jugador() != null else _frente()
	return true


func _soltar() -> void:
	if (_que == GESTO or _nombre == "choque") and _t < _fin - 0.3:
		_callar_gesto()
	super()


func _paso(accion: String, delta: float) -> void:
	super(accion, delta)
	if _choco:
		_choco = false
		_soltar()
		_hacer("choque", 0.03)
	if _nombre != accion or _a.is_empty():
		return
	_arrollar()
	if _nombre != accion or _a.is_empty():
		return
	match accion:
		"lazo":
			_llevar_cuerda()
		"muro":
			_cubrir(delta)


## En las carreras el clip corre en su lugar: por el terreno lo lleva esto, y así sube y baja con él.
func _apuntar(delta: float) -> void:
	if _nombre == "muro":
		m._mirar(_dir)                                     # clavado: rodearlo sirve
		return
	if not _a.has("ruta"):
		super(delta)
		return
	var ruta: Array = _a["ruta"]
	if _tr >= ruta.size():
		m._mirar(_dir)
		return
	var q: Dictionary = ruta[_tr]
	if not _fijo:
		var j := _jugador()
		if not q.has("fija"):                              # lo que hace después de pegar (pararse, volver un paso)
			_k = 1.0
			_fijo = true
			_quieto = false
		else:
			if j != null:
				_dir = _hacia(j.global_position)
			if _t >= float(q["fija"]):
				_fijar(q, j)
	m._mirar(_dir)
	if not _fijo or _t < float(q["desde"]):
		return
	var va := (_en_ruta(q, _t) - _en_ruta(q, _t0)) * escala * _k
	if absf(va) > 0.0001 and not _quieto:
		_avanzar(va, q.has("choca"), delta)
	if _t >= float(q["hasta"]):
		_tr += 1
		_fijo = false


static func _en_ruta(q: Dictionary, t: float) -> float:
	var z: Array = q["z"]
	for i in range(1, z.size()):
		if t < float(z[i][0]):
			return lerpf(float(z[i - 1][1]), float(z[i][1]), clampf((t - float(z[i - 1][0])) / maxf(0.001, float(z[i][0]) - float(z[i - 1][0])), 0.0, 1.0))
	return float(z[-1][1])


## Deja de apuntar: decide hasta dónde llega y lo marca.
func _fijar(q: Dictionary, j: Node3D) -> void:
	_fijo = true
	_quieto = false
	var d := _plano(j.global_position - m.global_position).length() if j != null else 4.0
	var largo := maxf(0.1, float(q["largo"]))
	_k = clampf(((d - float(q["llega"])) if q.has("llega") else (d + float(q.get("mas", 0.0)))) / largo, float(q["k"][0]), float(q["k"][1]))
	if not _se_ve:
		return
	var dura := _falta(float(q["hasta"]))
	var piso: Vector3 = m.global_position + Vector3.UP * 0.06
	if q.has("llega"):                                     # el Planchazo cae en un lugar
		_lugar = m.global_position + _dir * (largo * _k + float(q["llega"]))
		_lugar.y = _suelo(_lugar)
		_aviso(_lugar + Vector3.UP * 0.06, Punk._malla_abanico(360.0), float(_a["golpes"][0]["r"]), dura)
		return
	var hay := absf(_libre(_dir, largo * _k)) + PECHO + 0.95
	_aviso(piso, Punk._malla_tira(snappedf(hay, 0.25), 0.95), 1.0, dura)


## Segundos de verdad que faltan para el segundo `s` del clip.
func _falta(s: float) -> float:
	var r: Array = _a["ritmos"]
	var suma := 0.0
	for i in r.size():
		var a := maxf(_t, float(r[i][0]))
		var b := minf(s, float(r[i + 1][0]) if i + 1 < r.size() else INF)
		if b > a:
			suma += (b - a) / maxf(0.05, float(r[i][1]))
	return suma


func _avanzar(cuanto: float, choca: bool, delta: float) -> void:
	var p: Vector3 = m.global_position + _dir * cuanto
	if not _celda_ok(p + _dir * 0.4 * signf(cuanto), m.global_position):
		_quieto = true
		if choca and cuanto > 0.0 and _es_muro(p + _dir * 0.4, m.global_position):
			_choco = not m.replica                         # en las copias lo avisa el que lo maneja
		return
	m.global_position = Vector3(p.x, lerpf(m.global_position.y, _suelo(p), clampf(delta * 14.0, 0.0, 1.0)), p.z)
	if _calidad < 3 and _se_ve and absf(cuanto) > delta * 3.0 and randf() < delta * 26.0:
		Luz.soltar(_mundo(), m.global_position + Vector3.UP * 0.12 - _dir * 0.4, {"tex": "humo", "tapa": 1.0, "n": 3, "vida": 0.7, "r": 0.3, "dir": -_dir + Vector3.UP * 0.6, "abre": 40.0,
				"vel": [0.8, 2.0], "freno": 3.0, "tam": [0.35, 0.8], "curva": "crece", "color": Luz.POLVO})


func _porrazo() -> void:
	_sonar("bisonte_blindado_golpazo", 0.0, 0.85)
	_sacudir(0.12, 0.3)
	if not _se_ve:
		return
	var p := m.global_position + _frente() * 0.9
	_decir(p + Vector3.UP * alto * 1.1, "¡BUM!", 1.2)
	Luz.destello(_mundo(), p + Vector3.UP * 1.2, 1.6, 0.16, Color(1.0, 0.9, 0.65, 0.9))
	Luz.soltar(_mundo(), p + Vector3.UP * 0.9, {"tex": "humo", "tapa": 1.0, "n": 18 if _calidad < 3 else 6, "vida": 0.9, "r": 0.4, "abre": 90.0, "vel": [0.8, 2.6], "freno": 3.0, "tam": [0.4, 1.0], "curva": "crece",
			"color": Luz.POLVO})


# ------------------------------------------------------------------ dónde y cuándo pega

## Los golpes que son su propio cuerpo no esperan un segundo exacto: llegan cuando te encuentra.
func _arrollar() -> void:
	var golpes: Array = _a["golpes"]
	for i in golpes.size():
		var g: Dictionary = golpes[i]
		if not g.has("arrolla") or _toco[i] or _quieto or _t < float(g["arrolla"][0]) or _t > float(g["arrolla"][1]):
			continue
		var j := _jugador()
		if j != null and _alcanza(g, j) and m._alcanza_altura():
			_toco[i] = true
			super._golpe(i, g)
			return


func _golpe(i: int, g: Dictionary) -> void:
	if g.has("arrolla"):
		return
	if _nombre == "lazo" and g.has("si"):                  # el tirón llega hasta donde llega la cuerda
		var j := _jugador()
		_dio[i] = j != null and _dio[int(g["si"])]
		if _dio[i] and not m.replica:
			for e in g["estados"]:
				_poner(j, str(e["tipo"]), float(e["s"]), float(e["valor"]))
		return
	if _nombre == "planchazo":
		_lugar = m.global_position + _dir * float(_a["ruta"][0]["llega"])      # donde cayó de verdad
	super(i, g)
	if _nombre == "bramido":
		_olas(float(g["r"]))


func _alcanza(g: Dictionary, j: Node3D) -> bool:
	if g.has("arrolla"):
		return _plano(j.global_position - m.global_position - _dir * PECHO).length() <= float(g["ancho"])
	if g.has("cuerpo"):
		return _plano(j.global_position - m.global_position - _dir * float(g["cuerpo"])).length() <= float(g["r"])
	if not super(g, j):
		return false
	return not g.has("tope") or _plano(j.global_position - m.global_position).dot(_dir) <= float(_a["z"]) * escala * _largo + float(g["tope"])


## Los avisos dicen el borde exacto: lo de adentro pega, lo de afuera no. Una mancha crece desde el centro y llega al borde justo cuando pega.
func _marcar(f: Dictionary, g: Dictionary) -> void:
	if not _se_ve or _a.get("grupo", "") == "basico" or _a.has("contra"):
		return
	var piso: Vector3 = m.global_position + Vector3.UP * 0.06
	var dura := float(f["s"]) + 0.04
	match str(g["forma"]):
		"franja":
			var largo := float(g["largo"])
			if g.has("tope"):
				largo = minf(largo, float(_a["z"]) * escala * _largo + float(g["tope"]))
			if _nombre == "bola":                          # la línea sigue marcada hasta que Bolita vuelve
				dura += float(_a["golpes"][-1]["t"]) - float(g["t"])
			_aviso(piso, Punk._malla_tira(snappedf(largo, 0.25), float(g["ancho"])), 1.0, dura)
		"zona":
			_aviso(_lugar + Vector3.UP * 0.06, Punk._malla_abanico(360.0), float(_a["agarre"]["r"]) if _a.has("agarre") else float(g["r"]), dura)
		"propio":
			_aviso(piso, Punk._malla_abanico(360.0), float(g["r"]), dura)


func _aviso(pos: Vector3, malla: ArrayMesh, r: float, dura: float, color := ROJO) -> void:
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
		mat.albedo_color = Color(color, 0.0)
		var mi := MeshInstance3D.new()
		mi.mesh = malla
		mi.material_override = mat
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.rotation.y = atan2(_dir.x, _dir.z)
		mi.scale = Vector3(r, 1.0, r)
		mi.position.y = 0.005 * k
		a.add_child(mi)
		mats.append([mi, mat])
	var t := [0.0]
	a.paso = func(_n: Node3D, f: float, dt: float) -> void:
		t[0] += dt
		var sale := clampf(float(t[0]) / 0.2, 0.0, 1.0)
		var tapa := sale * minf(1.0, (1.0 - f) * 12.0)
		mats[0][1].albedo_color = Color(color, tapa * (0.85 + 0.15 * sin(float(t[0]) * 16.0)))
		var c := r * maxf(0.02, f)
		mats[1][0].scale = Vector3(c, 1.0, c)
		mats[1][1].albedo_color = Color(color, tapa * 0.55)


# ------------------------------------------------------------------ lo que hace al pegar

func _poner(j: Node3D, tipo: String, s: float, valor: float) -> void:
	if tipo == "empujado" and _a.has("ruta"):              # lo empuja hacia donde corre, no hacia afuera
		var e := Estados.de(j)
		if _nombre == "topadora":                          # cada empujón lo deja justo delante del escudo, para el que sigue
			valor = clampf(2.75 - _plano(j.global_position - m.global_position).dot(_dir), 0.6, 2.4)
		if e != null and j.get("ko") != true:
			e.aplicar(tipo, s, valor, j.global_position - _dir, m)
		return
	super(j, tipo, s, valor)
	if tipo == "enredado" and _nombre == "lazo":
		_sin_enredaderas(j)
	elif tipo == "provocado" and j == m.jugador:
		_provocar(j, s)


## El que lo sujeta es él, con su lana o con sus brazos: las enredaderas verdes de siempre sobran.
func _sin_enredaderas(j: Node3D) -> void:
	var e := Estados.si_hay(j)
	if e != null and e.tiene("enredado"):
		e._quitar_visual("enredado")


func _agarrar(j: Node3D) -> void:
	super(j)
	_sin_enredaderas(j)


## La cuerda termina siempre en el jugador: cuando lo trae, se acorta. Si no lo enlazó, no queda colgando en el aire.
func _llevar_cuerda() -> void:
	if _t < float(_a["tira"]):
		return
	var j := _jugador()
	if _dio[0] and j != null:
		_largo = clampf(_plano(j.global_position - m.global_position).length() / (float(_a["z"]) * escala), 0.2, float(_a["estira"]))
	elif _efectos != null:
		_efectos.visible = false


## La grieta queda en el piso aunque él ya no esté.
func _dejar_nube(_donde: Vector3, d: Dictionary) -> void:
	var s := float(d["s"])
	var desde: Vector3 = m.global_position + _dir * 1.2
	var largo := float(d["largo"]) - 1.2
	var lado := _dir.cross(Vector3.UP)
	var a := Kit.animado(_mundo(), desde, s)
	var n := 9
	var trozos := []
	for i in n:
		var c: Vector3 = desde + _dir * largo * (float(i) + 0.5) / n
		var mi := MeshInstance3D.new()
		mi.mesh = _malla_grieta(i)
		var mat := StandardMaterial3D.new()
		mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		mat.vertex_color_use_as_albedo = true
		mat.cull_mode = BaseMaterial3D.CULL_DISABLED
		mi.material_override = mat
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		a.add_child(mi)
		mi.global_position = Vector3(c.x, _suelo(c) + 0.05, c.z)
		mi.rotation.y = atan2(_dir.x, _dir.z)
		mi.scale = Vector3(0.01, 1.0, largo / n)
		trozos.append([mi, mat])
		if _calidad < 3 and _se_ve and i % 2 == 0:
			Luz.soltar(_mundo(), c + Vector3.UP * 0.15 + lado * randf_range(-0.2, 0.2), {"tex": "humo", "tapa": 1.0, "n": 5, "vida": 0.8, "r": 0.25, "abre": 50.0, "vel": [0.8, 2.2], "freno": 3.0, "tam": [0.3, 0.7],
					"curva": "crece", "color": Luz.POLVO})
	var quien: WeakRef = weakref(m)
	var duele: bool = not m.replica
	var dir := _dir
	var lleva := [0.0, 0.0]
	a.paso = func(_n: Node3D, f: float, dt: float) -> void:
		lleva[0] += dt
		for i in trozos.size():
			trozos[i][0].scale.x = clampf((float(lleva[0]) - i * 0.03) / 0.10, 0.01, 1.0)      # corre desde el escudo hasta la punta
			trozos[i][1].albedo_color = Color(1, 1, 1, clampf((1.0 - f) * 6.0, 0.0, 1.0))
		if duele:
			_tic_grieta(dt, quien, desde, dir, largo, d, lleva)


static func _tic_grieta(dt: float, quien: WeakRef, desde: Vector3, dir: Vector3, largo: float, d: Dictionary, lleva: Array) -> void:
	lleva[1] += dt
	if float(lleva[1]) < float(d["cada"]):
		return
	lleva[1] = 0.0
	var j := Punk._pisa(quien, desde)
	if j == null:
		return
	var p := j.global_position - desde
	p.y = 0.0
	if p.dot(dir) < -0.2 or p.dot(dir) > largo or absf(p.dot(dir.cross(Vector3.UP))) > float(d["ancho"]):
		return
	Estados.de(j).aplicar("frenado", 0.8, float(d["freno"]), desde, quien.get_ref())


static var _grietas := {}

## Un tramo de grieta de un bloque: tierra levantada, brasa y el hueco negro al medio.
static func _malla_grieta(i: int) -> ArrayMesh:
	i = i % 4
	if _grietas.has(i):
		return _grietas[i]
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var medio := [0.0, 0.16 - 0.09 * i, -0.13 + 0.07 * i, 0.10 - 0.05 * i, 0.0]
	var ancho := [0.20, 0.30, 0.22, 0.32, 0.20]
	var capas := [[1.35, Color(0.36, 0.27, 0.19, 0.95), 0.0], [0.80, Color(1.0, 0.52, 0.14, 0.95), 0.006], [0.52, Color(0.10, 0.07, 0.07, 1.0), 0.012]]
	for c in capas:
		for k in 4:
			var q := []
			for e in [[k, -1.0], [k, 1.0], [k + 1, 1.0], [k + 1, -1.0]]:
				var n := int(e[0])
				q.append(Vector3(float(medio[n]) + float(e[1]) * float(ancho[n]) * float(c[0]), float(c[2]), -0.5 + n * 0.25))
			for e in [0, 1, 2, 0, 2, 3]:
				st.set_color(c[1])
				st.add_vertex(q[e])
	_grietas[i] = st.commit()
	return _grietas[i]


# ------------------------------------------------------------------ Bramido

## Lo saca de quicio: por `s` segundos los otros monstruos quedan fuera del alcance de sus golpes. Vale solo para el jugador de este juego.
func _provocar(j: Node3D, s: float) -> void:
	var otro = _provocador.get_ref() if _provocador != null else null
	if otro != null and otro != self:
		otro._calmar()
	_calmar()
	_provocador = weakref(self)
	_provocado = j
	_provoca = s + 0.3                                     # termina con el estado; esto es por si nadie avisa
	for o in get_tree().get_nodes_in_group("objetivo_combate"):
		if o != m and o is Node3D and o.is_in_group("monstruos") and _plano((o as Node3D).global_position - m.global_position).length() < AL_BRAMIDO:
			o.remove_from_group("objetivo_combate")
			_apartados.append(o)
	_se_ve_provocado(j, s)


func _se_ve_provocado(j: Node3D, s: float) -> void:
	Kit.texto(_mundo(), j.global_position + Vector3.UP * 2.7, "¡Provocado!", Color(1.0, 0.36, 0.26), 48, 1.0)
	Kit.sobre_cabeza(j, Kit.glifo(["X.....X", "XX...XX", ".XXXXX.", "..XBX..", "..XXX..", "...X..."], {"X": Color(1.0, 0.24, 0.16), "B": Color(1.0, 0.86, 0.6)}, 0.09, 2), s, 2.55, 0.0, 0.12)


func _calmar() -> void:
	_provoca = 0.0
	_provocado = null
	for o in _apartados:
		if is_instance_valid(o) and str(o.get("_estado")) != "ko" and float(o.get("vida")) > 0.0:
			o.add_to_group("objetivo_combate")
	_apartados.clear()


func _vivir(delta: float) -> void:
	super(delta)
	if _provoca <= 0.0:
		return
	_provoca -= delta
	var e := Estados.si_hay(_provocado) if is_instance_valid(_provocado) else null
	if _provoca <= 0.0 or m._estado == "ko" or e == null or not e.tiene("provocado") or _provocado.get("ko") == true:
		_calmar()


func _exit_tree() -> void:
	_calmar()
	super()


## El bramido se ve llegar hasta el borde del círculo.
func _olas(r: float) -> void:
	if not _se_ve or _calidad >= 3:
		return
	for k in 3:
		Luz.onda(_mundo(), m.global_position + Vector3.UP * (0.08 + 0.03 * k), 0.4, r * (0.8 + 0.13 * k), 0.40 + 0.18 * k, Color(1.0, 0.34, 0.22, 0.85))


# ------------------------------------------------------------------ Muro

## Mientras el escudo está clavado, los que están detrás reciben menos. Se renueva seguido: si salen de ahí, se les pasa.
func _cubrir(delta: float) -> void:
	var c: Dictionary = _a["cubre"]
	if _t < float(c["desde"]) or _t >= float(c["hasta"]):
		return
	if _pasa(float(c["desde"]) + 0.01):
		_tapa = 0.0
		if _se_ve:
			_aviso(m.global_position + Vector3.UP * 0.05 - _dir * float(c["r"]) * 0.5, Punk._malla_abanico(360.0), float(c["r"]) * 0.62, _falta(float(c["hasta"])), Color(CELESTE, 0.55))
	_tapa -= delta
	if _tapa > 0.0:
		return
	_tapa = 0.3
	for o in _companeros(float(c["r"])):
		if _plano((o as Node3D).global_position - m.global_position).dot(_dir) < 0.2:
			if o.cubrir(float(c["reduce"]), 0.5) and _se_ve:
				Kit.aura(o, [CELESTE, Color(0.86, 0.96, 1.0)], 0.9, 0.7, 1.6)


# ------------------------------------------------------------------ cuando le pegan

func al_recibir(danio: int, de_bot := false) -> int:
	if _que == ACCION and _nombre == "choque":
		return int(round(danio * 1.25))
	if _que == ACCION and not _a.is_empty() and (_a.has("contra") or _a.has("cubre")):
		if not _por_delante():
			_por_atras = true
			return danio                                   # por la espalda no hay escudo
		if _a.has("cubre") and _t >= float(_a["cubre"]["desde"]) and _t < float(_a["cubre"]["hasta"]):
			Son.ef("bloqueo", m.global_position, 0.0, 0.8)
			return maxi(1, int(round(danio * (1.0 - float(_a["cubre"]["reduce"])))))
	return super(danio, de_bot)


## Al que le pega por la espalda no le contesta.
func _doler(cuanto: float, primera: bool) -> void:
	var calla := _por_atras and not _contesta
	_por_atras = false
	if calla:
		_contesta = true
	super(cuanto, primera)
	if calla:
		_contesta = false


func _por_delante() -> bool:
	var j: Node3D = m.jugador
	return j != null and is_instance_valid(j) and _hacia(j.global_position).dot(_frente()) > FRENTE


# ------------------------------------------------------------------ cómo se ve

func _montar() -> void:
	super()
	_letras.clear()
	for n in ["FxTonk", "FxCrac", "FxBum", "FxMuu", "FxClac", "FxPerdon", "FxPoc", "FxAlerta", "FxEpa"]:
		var h := esq.find_bone(n) if esq != null else -1
		if h >= 0:
			_letras.append(h)


## Las palabras miran a la cámara: desde atrás suyo se leían al revés.
func _animar(delta: float) -> void:
	super(delta)
	var cam := get_viewport().get_camera_3d() if _se_ve else null
	if cam == null:
		return
	var ojo: Vector3 = esq.global_transform.affine_inverse() * cam.global_position
	for h in _letras:
		var g := esq.get_bone_global_pose(h)
		if g.basis.get_scale().x < 0.05:
			continue
		var a := ojo - g.origin
		_torcer(h, Vector3.UP, atan2(a.x, a.z) - atan2(g.basis.z.x, g.basis.z.z))


func _se_nota(n: int, g: Dictionary, j: Node3D, ok: bool) -> void:
	super(n, g, j, ok)
	if not _se_ve or _calidad >= 3:
		return
	if ok and j != null and PALABRAS.has(_nombre) and (n == 0 or _nombre in ["topadora", "estampida"]):
		_decir(j.global_position + Vector3.UP * 1.9, PALABRAS[_nombre], 0.75 if _nombre == "topadora" else 1.0)
	if ok and j != null and _nombre == "bramido" and m.replica:
		_se_ve_provocado(j, float(_a["provoca"]))
	match _nombre:
		"resoplido":
			var boca: Vector3 = esq.global_transform * esq.get_bone_global_pose(_cabeza).origin + _dir * 0.7
			Luz.soltar(_mundo(), boca, {"tex": "humo", "tapa": 0.8, "n": 40, "vida": 1.0, "r": 0.15, "dir": _lugar + Vector3.UP * 0.9 - boca, "abre": 20.0, "vel": [2.6, 5.6], "freno": 3.4, "tam": [0.5, 1.3], "curva": "crece",
					"color": [[0.0, Color(0.95, 0.97, 1.0, 0.0)], [0.12, Color(0.95, 0.97, 1.0, 0.75)], [1.0, Color(0.88, 0.92, 0.98, 0.0)]]})
		"pisoton", "planchazo", "rompesuelo":
			var c: Vector3 = _lugar if _nombre == "planchazo" else m.global_position + _dir * 0.8
			Luz.soltar(_mundo(), c + Vector3.UP * 0.1, {"tex": "humo", "tapa": 1.0, "n": 22, "vida": 0.9, "forma": "anillo", "r": 0.5, "afuera": true, "alza": 0.8, "vel": [1.6, 3.8], "freno": 3.6,
					"tam": [0.4, 1.0], "curva": "crece", "color": Luz.POLVO})
			_sacudir(0.13 if _nombre == "planchazo" else 0.09, 0.3)


## La palabra del golpe, como en sus historietas: salta y se va.
func _decir(p: Vector3, que: String, tam: float) -> void:
	Kit.texto(_mundo(), p, que, Color(1.0, 0.80, 0.28), int(78 * tam), 0.55)
