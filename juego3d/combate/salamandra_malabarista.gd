extends "res://juego3d/combate/criatura_tecnica.gd"
## Salamandra Malabarista: artista de semáforo. Malabarea bolas de fuego arriba de una pelota, y Foquito, su luciérnaga, hace de semáforo. Sus 18
## ataques salen de juego/datos/ataques_salamandra_malabarista.json (herramientas/malabarista_tecnicas.py, trucos_juego.py) y corren como los de los
## otros monstruos de técnicas; acá está lo que solo hace ella:
##   Cinco al hilo     cada bola se apunta por su cuenta, a donde está el jugador en ese momento
##   Lluvia, Rebote    varios círculos de un mismo ataque: se ven todos desde el principio. Los de la lluvia quedan ardiendo
##   ¡Luz roja!        mientras Foquito está en rojo se quema el que camina, salta o pega
##   Foquitazo         ciega solo al que lo está mirando
##   Aplausos          si termina de saludar se cura; tres golpes se la cortan
##   Ula ula           solo si la rodean, o si le pegan por la espalda
##   Gran final        arde todo menos el paso de cebra (el círculo verde)
##   Rabieta           cuando le esquivan tres ataques seguidos

const SUYA := "res://juego/datos/ataques_salamandra_malabarista.json"
const Hiena := preload("res://juego3d/combate/hiena_punk.gd")          # de ella salen las formas de los avisos
const SON := "salamandra_malabarista_"
const SEGURO := Color(0.62, 1.0, 0.42, 0.95)
const CURA := Color(0.55, 1.0, 0.50)
const REACCION := 0.45               # segundos para quedarse quieto desde que se pone en rojo
const BOCANADAS := {"Hipo_de_fuego": [[0.89, 0.5], [1.56, 0.6], [2.22, 0.75], [2.78, 1.2]], "Victoria": [[2.67, 1.3]]}      # en sus gestos: segundo y fuerza del fuego que echa
const LETRAS := ["FxZas", "FxPaf", "FxPum", "FxFuaa", "FxAlto", "FxHop", "FxTachan", "FxClonc", "FxBoing", "FxFlash", "FxClac", "FxPlaf", "FxOle", "FxFiu", "FxBravo", "FxUy", "FxUno", "FxDos", "FxTres", "FxPlop", "FxFuncion",
		"FxPrrt", "FxFin", "FxAlerta", "FxPica", "FxZum", "FxPuf", "FxAchis", "FxHic", "FxBu", "FxPlic", "FxPsss", "FxClin", "FxTic", "FxShh", "FxClap", "FxNota", "FxZzz", "FxCorazon"]

var _puntos := []                    # Cinco al hilo: a dónde va cada bola
var _cortes := 0                     # golpes que le dieron mientras saluda
var _parado := Vector3.INF           # dónde estaba el jugador cuando se puso en rojo
var _castigo := false
var _le_pego := false                # el jugador le dio un golpe desde la última vez que se miró
var _fallos := 0                     # ataques seguidos que le esquivaron
var _aguanta := 0.0                  # en línea la vida la lleva el servidor: lo que se cura lo descuenta de los golpes que vienen
var _bolas := []                     # [hueso, cinta de fuego, por dónde iba]
var _letras := []
var _foquito := -1
var _voz_gesto: Node = null


func preparar(monstruo: Node3D, kit: String) -> void:
	if _todas.is_empty():
		_todas = JSON.parse_string(FileAccess.get_file_as_string(TABLA))
	if not _todas.has(kit):
		_todas.merge(JSON.parse_string(FileAccess.get_file_as_string(SUYA)))
	super(monstruo, kit)
	acciones["mareada"] = ["Aturdido", 1.0, 1.6, ""]
	acciones["rabieta"] = ["Rabieta", 1.0, 4.5, SON + "gesto_rabieta"]
	voz = {"herido": [SON + "herida1", SON + "herida2"], "alerta": [SON + "alerta"], "muere": [SON + "muere"]}
	for g in gestos:
		gestos[g][1] = SON + "gesto_" + str(g).to_lower() if g != "Saludo" else ""
	acciones["sorpresa"][3] = SON + "te_vio"
	acciones["gana"][3] = SON + "victoria"


func _montar() -> void:
	super()
	_apagar_bolas()
	_letras.clear()
	if esq == null:
		return
	_foquito = esq.find_bone("FoCuerpo")
	for i in esq.get_bone_count():
		var n := esq.get_bone_name(i)
		if n.begins_with("Bola") and n.substr(4).is_valid_int():
			_bolas.append([i, null, Vector3.INF])
		for l in LETRAS:
			if n.begins_with(l):
				_letras.append(i)
				break


func _exit_tree() -> void:
	super()
	_apagar_bolas()


# ------------------------------------------------------------------ elegir

func _listo(id: String) -> bool:
	return super(id) and (ataques[id].get("cuando", "") != "rodeada" or _rodeada())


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


# ------------------------------------------------------------------ empezar y terminar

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


func _hacer(nombre: String, mezcla := 0.08) -> bool:
	_cortes = 0
	_puntos.clear()
	_parado = Vector3.INF
	return super(nombre, mezcla)


func _soltar() -> void:
	if _que == GESTO and _t < _fin - 0.3:
		_callar_gesto()
	if not _dio.is_empty() and not _a.is_empty() and _t >= float(_a["golpes"][-1]["t"]):
		_fallos = 0 if _dio.has(true) else _fallos + 1
	super()
	if _fallos >= 3 and not m.replica and m._estado == "caza" and m.puede_atacar_estados:
		_fallos = 0
		_hacer("rabieta", 0.15)


## Cuántos segundos de verdad pasan entre dos segundos del clip, a la velocidad de este ataque.
func _real(desde: float, hasta: float) -> float:
	var s := 0.0
	var r: Array = _a["ritmos"]
	for i in r.size():
		var a := maxf(desde, float(r[i][0]) if i > 0 else 0.0)
		var b := minf(hasta, float(r[i + 1][0]) if i + 1 < r.size() else INF)
		s += maxf(0.0, b - a) / float(r[i][1])
	return s


# ------------------------------------------------------------------ cuadro por cuadro

func _paso(accion: String, delta: float) -> void:
	if _a.has("persigue"):
		_perseguir()
	super(accion, delta)
	if _nombre != accion or _a.is_empty():
		return
	if (_a["golpes"] as Array).is_empty() and _t < float(_a["aviso"]):
		_mirar_jugador()
	if _a.has("quieto"):
		_vigilar(_a["quieto"])
	elif _a.has("destello") and _pasa(float(_a["destello"]["t"])):
		_encandilar(_a["destello"])
	elif _a.has("canta") and _pasa(float(_a["canta"]["hasta"])):
		_curarse(float(_a["canta"]["da"]["valor"]) * 0.01 * float(m.vida_max))


## Cada bola se apunta un rato antes de caer, aunque la anterior siga en el aire. La primera la apunta el ataque, como siempre.
func _perseguir() -> void:
	var golpes: Array = _a["golpes"]
	if _puntos.is_empty():
		_puntos.resize(golpes.size())
	var j := _jugador()
	for i in range(1, golpes.size()):
		if _puntos[i] == null and _t >= float(golpes[i]["t"]) - float(_a["persigue"]) and _fijo:
			var p: Vector3 = j.global_position if j != null else _lugar
			var d := _plano(p - m.global_position).limit_length(float(_a["hasta"]) + 1.0)
			p = m.global_position + d
			p.y = _suelo(p)
			_puntos[i] = p
			_aviso(p + Vector3.UP * 0.06, Hiena._malla_abanico(360.0), float(golpes[i]["r"]), 0.0, _real(_t, float(golpes[i]["t"])) + 0.04, ROJO)
		if _puntos[i] != null and _t >= float(golpes[i - 1]["t"]) and _t < float(golpes[i]["t"]) + 0.05:      # se va dando vuelta hacia la que sigue
			var d := _plano((_puntos[i] as Vector3) - m.global_position)
			if d.length() > 0.3:
				var k := clampf((_t - float(golpes[i - 1]["t"])) / 0.12, 0.0, 1.0)
				_dir = _dir.slerp(d.normalized(), k).normalized() if _dir.dot(d.normalized()) > -0.95 else d.normalized()
				_largo = lerpf(_largo, clampf(d.length() / (float(_a["z"]) * escala), 0.55, float(_a["estira"])), k)
			_lugar = _puntos[i]


# ------------------------------------------------------------------ dónde pega

func _golpe(i: int, g: Dictionary) -> void:
	var antes := _lugar
	if g.has("corrido") or g.has("adelante"):
		_lugar = _lugar_de(g)
	elif i < _puntos.size() and _puntos[i] != null:
		_lugar = _puntos[i]
	super(i, g)
	if i > 0 and _a.has("deja"):                           # (el primero ya lo dejó criatura_tecnica.gd)
		_dejar_nube(_lugar, _a["deja"])
	_lugar = antes


## Los golpes de un mismo ataque pueden caer en lugares distintos.
func _lugar_de(g: Dictionary) -> Vector3:
	var p := _lugar
	if g.has("corrido"):
		p += _del_piso([g["corrido"][0], g["corrido"][1]]) - m.global_position
	elif g.has("adelante"):
		p = _parada_en(float(g["t"])) + _dir * float(g["adelante"]) * escala
	p.y = _suelo(p)
	return p


## Dónde va a estar ella (sin contar lo que la mueve el clip) en ese segundo.
func _parada_en(seg: float) -> Vector3:
	var va: Array = _a["fijas"][_i]["va"]
	var sale: Vector3 = _salio if _salio != Vector3.INF else m.global_position
	return sale.lerp(_llega, smoothstep(0.0, 1.0, clampf((seg - float(va[0])) / maxf(0.02, float(va[1]) - float(va[0])), 0.0, 1.0)))


func _alcanza(g: Dictionary, j: Node3D) -> bool:
	if not super(g, j):
		return false
	for s in g.get("seguros", []):
		if _plano(j.global_position - _del_piso(s)).length() < float(s[2]):
			return false
	return true


## Un punto medido desde ella (x, z), mirando hacia donde mira, en el mundo.
func _del_piso(s: Array) -> Vector3:
	return m.global_position + Basis(Vector3.UP, atan2(_dir.x, _dir.z)) * Vector3(float(s[0]), 0.0, float(s[1])) * escala


## Los avisos dicen el borde exacto: lo rojo pega y lo verde es donde se está a salvo. La mancha crece y llega al borde justo cuando pega.
func _marcar(f: Dictionary, g: Dictionary) -> void:
	if not _se_ve or _a.get("grupo", "") == "basico":
		return
	var alza := Vector3.UP * 0.06
	var piso: Vector3 = m.global_position + alza
	var giro := atan2(_dir.x, _dir.z)
	var dura := float(f["s"]) + 0.04
	if g.has("corrido") or g.has("adelante"):
		for o in _a["golpes"]:
			_aviso(_lugar_de(o) + alza, Hiena._malla_abanico(360.0), float(o["r"]), giro, dura + _real(float(g["t"]), float(o["t"])), ROJO)
		return
	match str(g["forma"]):
		"franja":
			_aviso(piso, Hiena._malla_tira(float(g["largo"]), float(g["ancho"])), 1.0, giro, dura, ROJO)
		"zona":
			_aviso(_lugar + alza, Hiena._malla_abanico(360.0), float(_a["agarre"]["r"]) if _a.has("agarre") else float(g["r"]), giro, dura, ROJO)
		"propio":
			_aviso(piso, Hiena._malla_abanico(360.0), float(g["r"]), giro, dura, ROJO)
	for q in g.get("seguros", []):
		_aviso(_del_piso(q) + Vector3.UP * 0.07, Hiena._malla_abanico(360.0), float(q[2]), giro, dura + 0.8, SEGURO, false)


func _aviso(pos: Vector3, malla: ArrayMesh, r: float, giro: float, dura: float, color: Color, crece := true) -> void:
	if _se_ve:
		dibujar_aviso(_mundo(), pos, malla, r, giro, dura, color, crece)


## (también lo usa el Cuervo Agorero)
static func dibujar_aviso(mundo: Node, pos: Vector3, malla: ArrayMesh, r: float, giro: float, dura: float, color: Color, crece := true) -> void:
	var a := Kit.animado(mundo, pos, dura)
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


# ------------------------------------------------------------------ lo que hace al pegar

func _poner(j: Node3D, tipo: String, s: float, valor: float) -> void:
	super(j, tipo, s, valor * (float(m.datos["ataque"]) if tipo == "quemado" else 1.0))


func _poner_todos(j: Node3D, estados: Array) -> void:
	for e in estados:
		_poner(j, str(e["tipo"]), float(e["s"]), float(e["valor"]))


## Lo que deja no es una nube: es un pedazo de piso que arde.
func _dejar_nube(donde: Vector3, d: Dictionary) -> void:
	var s := float(d["s"])
	var r := float(d["r"])
	if _se_ve:
		Luz.marca(_mundo(), donde + Vector3.UP * 0.05, r, s, Color(1.0, 0.42, 0.10, 0.85))
		Luz.soltar(_mundo(), donde + Vector3.UP * 0.12, {"tex": "llama", "tapa": 0.6, "n": 22 if _calidad < 3 else 9, "vida": 0.6, "dura": s, "forma": "caja", "caja": Vector3(r * 0.55, 0.03, r * 0.55),
				"vel": [0.6, 1.5], "abre": 12.0, "tam": [0.32, 0.75], "curva": "llama", "rueda": false, "color": Luz.FUEGO})
	if not m.replica:
		var a := Kit.animado(_mundo(), donde, s)
		a.paso = _tic_fuego.bind(weakref(m), donde, d, [0.0])


static func _tic_fuego(_n: Node3D, _f: float, dt: float, quien: WeakRef, donde: Vector3, d: Dictionary, lleva: Array) -> void:
	lleva[0] += dt
	if lleva[0] < float(d["cada"]):
		return
	lleva[0] = 0.0
	var j := Hiena._pisa(quien, donde)
	if j == null or Vector2(j.global_position.x - donde.x, j.global_position.z - donde.z).length() > float(d["r"]):
		return
	var e := Estados.de(j)
	if not e.tiene("quemado"):                             # mientras siga adentro, sigue ardiendo; no se suma sin fin
		e.aplicar("quemado", 1.5, float(d["quema"]) * 3.0 * float(quien.get_ref().datos["ataque"]), donde, quien.get_ref())


# ------------------------------------------------------------------ ¡Luz roja! · Foquitazo · Aplausos

## Desde que se pone en rojo hasta que termina, el que se mueve, salta o pega la paga (una vez).
func _vigilar(q: Dictionary) -> void:
	var desde := float(q["desde"])
	if _pasa(desde):
		_castigo = false
		_aviso(m.global_position + Vector3.UP * 0.05, Hiena._malla_abanico(360.0), float(q["r"]), 0.0, _real(desde, float(q["hasta"])), Color(1.0, 0.16, 0.12, 0.7), false)
		if _se_ve:
			Luz.relampago(_mundo(), _donde_brilla(), Color(1.0, 0.15, 0.10), 3.0, float(q["r"]) * 1.4, _real(desde, float(q["hasta"])))
	var j := _jugador()
	if m.replica or _castigo or j == null or _t < desde or _t >= float(q["hasta"]):
		return
	if _parado == Vector3.INF or _real(desde, _t) < REACCION:      # todavía está a tiempo de quedarse quieto
		_parado = j.global_position
		_le_pego = false
		return
	if _plano(j.global_position - m.global_position).length() > float(q["r"]):
		return
	var pega: bool = _le_pego or (j.get("_t_ataque") != null and float(j.get("_t_ataque")) > 0.0)
	if not pega and _plano(j.global_position - _parado).length() < 0.30 and j.global_position.y - _parado.y < 0.35:
		return
	_castigo = true
	m.avisar_acto("+quema")
	_castigar(j)
	if _daniar(j, float(q["mult"])):
		_poner_todos(j, q["estados"])


func _castigar(j: Node3D) -> void:
	_sonar(SON + "golpazo")
	_llamarada(j.global_position + Vector3.UP * 0.15, 40, 1.6)
	if _se_ve:
		Luz.relampago(_mundo(), j.global_position + Vector3.UP, Color(1.0, 0.45, 0.12), 3.0, 6.0, 0.5)


## Ciega al que lo está mirando (hacia donde apunta el personaje, no la cámara).
func _encandilar(d: Dictionary) -> void:
	if _se_ve:
		var p := _donde_brilla()
		Luz.destello(_mundo(), p, 3.4, 0.35, Color(1.0, 0.98, 0.86, 1.0))
		Luz.relampago(_mundo(), p, Color(1.0, 0.95, 0.75), 5.0, float(d["r"]) * 1.6, 0.5)
		Luz.onda(_mundo(), m.global_position + Vector3.UP * 0.08, 0.4, float(d["r"]), 0.4, Color(1.0, 0.95, 0.7, 0.8))
	var j := _jugador()
	if m.replica or j == null or not j.has_method("frente_modelo") or _plano(j.global_position - m.global_position).length() > float(d["r"]) or not m._alcanza_altura():
		return
	if rad_to_deg((j.frente_modelo() as Vector3).angle_to(-_hacia(j.global_position))) <= float(d["giro"]) and _daniar(j, float(d["mult"])):
		_poner_todos(j, d["estados"])


func _boca() -> Vector3:
	return (esq.global_transform * esq.get_bone_global_pose(_cabeza)).origin if _cabeza >= 0 else m.global_position + Vector3.UP * alto * 0.7


func _donde_brilla() -> Vector3:
	return esq.global_transform * esq.get_bone_global_pose(_foquito).origin if _foquito >= 0 else m.global_position + Vector3.UP * alto


## Terminó de saludar: el aplauso le hace bien.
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
	Luz.onda(_mundo(), m.global_position + Vector3.UP * 0.08, 0.3, 2.0, 0.5, Color(CURA, 0.9))
	Luz.soltar(_mundo(), m.global_position + Vector3.UP * 0.6 * escala, {"tex": "suave", "tapa": 0.6, "n": 24, "vida": 0.9, "forma": "anillo", "r": 0.6, "vel": [0.6, 1.4], "abre": 10.0, "tam": [0.12, 0.28],
			"color": [[0.0, Color(CURA, 0.0)], [0.15, Color(CURA, 1.0)], [1.0, Color(CURA, 0.0)]]})


func acto_red(nombre: String, puntos: Array) -> void:
	if nombre == "+quema":
		var j := _jugador()
		if j != null:
			_castigar(j)
		return
	super(nombre, puntos)


# ------------------------------------------------------------------ cuando le pegan

func al_recibir(danio: int, de_bot := false) -> int:
	_le_pego = _le_pego or not de_bot
	if _que == ACCION and _nombre == "mareada":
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
	if m.replica or _que != ACCION or not _a.has("canta") or _t >= float(_a["canta"]["hasta"]):
		return
	_cortes += 1
	if _cortes >= int(_a["canta"]["corta_con"]):
		_soltar()
		_hacer("mareada", 0.1)


# ------------------------------------------------------------------ cómo se ve

func _animar(delta: float) -> void:
	super(delta)
	_dibujar_bolas()
	for q in BOCANADAS.get(_clip, []):
		if _pasa(float(q[0])) and _nivel < 2:
			_llamarada(_boca() + _frente() * 0.2, 26, float(q[1]), (_frente() + Vector3.UP * 0.6).normalized(), 0.25)
	if not _se_ve or _nivel >= 2:
		return
	var cam := get_viewport().get_camera_3d()              # las palabras se leen desde donde esté la cámara
	if cam == null:
		return
	var d := cam.global_position - m.global_position
	var q := Quaternion(Vector3.UP, atan2(d.x, d.z) - modelo.global_rotation.y)
	for h in _letras:
		if esq.get_bone_pose_scale(h).x > 0.02:
			var madre := esq.get_bone_parent(h)
			var g := esq.get_bone_global_pose(madre).basis.get_rotation_quaternion() if madre >= 0 else Quaternion.IDENTITY
			esq.set_bone_pose_rotation(h, g.inverse() * q)


## Las bolas dejan su estela de fuego mientras se la ve de cerca.
func _dibujar_bolas() -> void:
	if not _se_ve or _nivel != 0 or _calidad >= 2 or _muerto >= 0.0:
		_apagar_cintas()
		return
	for b in _bolas:
		var x := esq.global_transform * esq.get_bone_global_pose(b[0])
		if x.basis.get_scale().x < 0.1:
			if b[1] != null:
				b[1].limpiar()
			continue
		if b[1] == null or not is_instance_valid(b[1]):
			b[1] = Luz.cinta(_mundo(), true, 0.20, 0.17 * escala, Color(1, 1, 1, 0.9))
		if (b[2] as Vector3).distance_to(x.origin) > 0.7:   # cambió de animación: la bola aparece en otro lado
			b[1].limpiar()
		b[2] = x.origin
		b[1].agregar(x.origin)


func _apagar_cintas() -> void:
	for b in _bolas:
		if b[1] != null and is_instance_valid(b[1]):
			b[1].sigue = false
		b[1] = null


func _apagar_bolas() -> void:
	_apagar_cintas()
	_bolas.clear()


## Llamas que saltan de un punto. dura: cuánto sigue saliendo.
func _llamarada(p: Vector3, n: int, fuerza := 1.0, dir := Vector3.UP, dura := 0.0) -> void:
	if not _se_ve:
		return
	Luz.soltar(_mundo(), p, {"tex": "llama", "tapa": 0.6, "n": n if _calidad < 3 else n / 3, "vida": 0.55, "dura": dura, "r": 0.25 * fuerza, "dir": dir, "abre": 20.0, "vel": [1.6 * fuerza, 3.4 * fuerza], "tam": [0.35, 0.95],
			"curva": "llama", "rueda": false, "color": Luz.FUEGO})


func _se_nota(n: int, g: Dictionary, j: Node3D, ok: bool) -> void:
	super(n, g, j, ok)
	if not _se_ve:
		return
	var c: Vector3 = _lugar if str(g["forma"]) == "zona" else m.global_position
	match _nombre:
		"bola", "cinco", "lluvia":
			_llamarada(c + Vector3.UP * 0.2, 14, 0.9)
		"ula":
			_sacudir(0.05, 0.2)
			Luz.soltar(_mundo(), c + Vector3.UP * 0.7, {"tex": "llama", "tapa": 0.6, "n": 34 if _calidad < 3 else 10, "vida": 0.5, "forma": "anillo", "r": float(g["r"]) * 0.75, "vel": [0.4, 1.2], "abre": 20.0, "tam": [0.3, 0.8],
					"curva": "llama", "rueda": false, "color": Luz.FUEGO})
		"trago":
			var boca := _boca()
			Luz.soltar(_mundo(), boca + _dir * 0.35, {"tex": "llama", "tapa": 0.6, "n": 90 if _calidad < 3 else 28, "vida": 0.55, "dura": 0.9, "r": 0.10, "dir": (_dir * 3.0 + Vector3.DOWN * 0.45).normalized(), "abre": 15.0,
					"vel": [5.0, 7.4], "freno": 1.2, "tam": [0.40, 1.15], "curva": "llama", "rueda": false, "color": Luz.FUEGO})
			Luz.relampago(_mundo(), boca + _dir * 1.4, Color(1.0, 0.5, 0.15), 3.0, 7.0, 0.9)
		"gran_final":
			var r := float(g["r"])
			for q in 40 if _calidad < 3 else 10:             # arde todo el círculo, menos el paso de cebra
				var a := q * 2.39996
				var p := c + Vector3(cos(a), 0, sin(a)) * r * sqrt((q + 0.5) / (40.0 if _calidad < 3 else 10.0)) * 0.95
				var fuera := true
				for s in g["seguros"]:
					fuera = fuera and _plano(p - _del_piso(s)).length() > float(s[2]) + 0.3
				if fuera:
					_llamarada(p + Vector3.UP * 0.1, 9, 1.3, Vector3.UP, 0.7)
			Luz.relampago(_mundo(), c + Vector3.UP * 1.5, Color(1.0, 0.5, 0.15), 5.0, r * 2.4, 0.9)
			_sacudir(0.22, 0.6)
