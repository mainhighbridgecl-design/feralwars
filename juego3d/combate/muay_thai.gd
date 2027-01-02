extends "res://juego3d/combate/criatura_tecnica.gd"
## La Pantera Muay Thai (Nin, el invicto: electricidad) y el Tigre Muay Thai (Ocho, el que se levantó: fuego). Sus 17 ataques salen de juego/datos/ataques_pantera_muay_thai.json y
## ataques_tigre_muay_thai.json (herramientas/muay_thai_tecnicas.py) y corren como los de los otros monstruos de técnicas; acá está lo que solo hacen ellos:
##   marcas       cada golpe tiene la suya, medida desde donde queda parado: círculo, abanico, franja, ocho rayos o el lugar donde estaba el jugador. El borde de lo
##                rojo es el borde del golpe, y sigue los escalones del mapa (marca_piso.gd)
##   fuego y rayo lo que se ve de cada golpe: muay_thai_fx.gd sigue el guion que trae cada ataque
##   ondas        los rayos y las llamaradas viajan: pegan cuando llegan, no cuando salen
##   la ulti      un dragón que barre todo el camino, sube y cae donde estabas (dragon_ulti.gd)
##   rezo         Wai khru y Juramento: tres golpes se los cortan; si terminan, pelean más rápido un rato
##   molino       el Tigre gira mientras camina hacia ti; después queda mareado y recibe 30 % más
##   piso vivo    por donde pasó el rayo bajo de la Pantera queda corriente: el que lo pisa anda más lento
##   rabieta      con poca vida, una vez cada tanto; después quedan sin aire y reciben más
##   el desafío   si se ven y nadie los molesta, caminan uno hacia el otro, se desafían y pelean sin hacerse daño. Al que se meta lo atacan los dos

const Marca := preload("res://juego3d/combate/marca_piso.gd")
const Fx := preload("res://juego3d/combate/muay_thai_fx.gd")
const TABLAS := {"pantera_muay_thai": "res://juego/datos/ataques_pantera_muay_thai.json", "tigre_muay_thai": "res://juego/datos/ataques_tigre_muay_thai.json"}
const RAYO := [Color(0.62, 0.88, 1.0), Color(0.16, 0.42, 1.0)]      # la Pantera pega con electricidad
const FUEGO := [Color(1.0, 0.62, 0.20), Color(1.0, 0.30, 0.06)]      # el Tigre, con fuego
const GRUPO := "muay_thai"

# --- el desafío
const SE_VEN := 14.0                 # bloques: a esta distancia se reconocen
const ENTRE := 2.6                   # a cuánto quedan uno del otro (medidas del modelo): así se tocan las frentes y las canillas
const METERSE := 4.2                 # bloques: el que se acerca más que esto a cualquiera de los dos se metió
const CADA_DESAFIO := 300.0          # segundos entre un desafío entero y otro; mientras tanto, siguen peleando
const PASO_CITA := 2.0               # bloques por segundo al ir a encontrarse
enum { SOLO, VAN, PELEAN }

static var _desafio_en := -9999.0        # cuándo fue el último desafío entero

var fx: Fx = null                    # el fuego o la corriente
var _tonos: Array = FUEGO
var _pintadas := {}                  # qué marcas ya puso en este ataque
var _marcas: Array = []
var _buscado := {}                   # golpe -> dónde estaba el jugador
var _vuelan: Array = []              # ondas en camino
var _furor := 0.0                    # segundos que le quedan encendido
var _brio := 1.0
var _chispa := 0.0
var _cortes := 0

var _cita := SOLO
var _otro: Node3D = null             # el kit del rival
var _puesto := Vector3.ZERO
var _espera_cita := 2.0
var _tarda := 0.0


func preparar(monstruo: Node3D, kit: String) -> void:
	if _todas.is_empty():
		_todas = JSON.parse_string(FileAccess.get_file_as_string(TABLA))
	if not _todas.has(kit):
		_todas.merge(JSON.parse_string(FileAccess.get_file_as_string(TABLAS[kit])))
	super(monstruo, kit)
	_tonos = RAYO if kit == "pantera_muay_thai" else FUEGO
	fx = Fx.new()
	fx.preparar(self, kit == "tigre_muay_thai", escala)
	add_child(fx)
	acciones["cortado"] = ["Aturdido", 1.0, 1.6, ""]
	acciones["desafio"] = ["Desafio", 1.0, 7.97, _hay(kit + "_desafio")]
	acciones["duelo"] = ["Duelo", 1.0, 5.97, _hay(kit + "_duelo")]
	acciones["los_dos"] = ["Los_dos", 1.25, 2.4, _hay(kit + "_los_dos")]
	voz = {"herido": [kit + "_herido_1", kit + "_herido_2"], "alerta": [kit + "_alerta"], "muere": [kit + "_muere"]}
	for g in gestos:
		gestos[g][1] = _hay("%s_gesto_%s" % [kit, str(g).to_lower()])
	acciones["sorpresa"][3] = kit + "_te_vio"
	acciones["gana"][3] = kit + "_victoria"
	r_muerte = 1.7
	cuanto_cae = 6.2


## No todos los gestos suenan, y los golpes del desafío suenan una sola vez: van en el Tigre.
static func _hay(son: String) -> String:
	return son if ResourceLoader.exists("res://juego/audio/efectos/%s.ogg" % son) else ""


func _ready() -> void:
	super()
	add_to_group(GRUPO)


func _exit_tree() -> void:
	super()
	_borrar_marcas()


# ------------------------------------------------------------------ dónde pega cada golpe

## Los golpes se miden desde donde queda parado cuando ya decidió hacia dónde pega.
func _base() -> Vector3:
	return _llega if _fijo else m.global_position


func _punto(en: Array) -> Vector3:
	return _base() + _dir * float(en[1]) + Vector3.UP.cross(_dir) * float(en[0])


func _hacia_donde(d: Array) -> Vector3:
	return (_dir * float(d[1]) + Vector3.UP.cross(_dir) * float(d[0])).normalized()


func _alcanza(g: Dictionary, j: Node3D) -> bool:
	var p := j.global_position
	match str(g["forma"]):
		"circulo":
			return _plano(p - _punto(g["en"])).length() <= float(g["r"])
		"abanico":
			var d := _plano(p - _punto(g["en"]))
			return d.length() <= float(g["r"]) and (d.length() < 0.35 or rad_to_deg(d.angle_to(_hacia_donde(g["dir"]))) <= float(g["abre"]))
		"franja":
			return _en_franja(_plano(p - _punto(g["en"])), _hacia_donde(g["dir"]), float(g["largo"]), float(g["ancho"]))
		"rayos":
			for k in 8:
				var d := _dir.rotated(Vector3.UP, deg_to_rad(float(g["giro"]) + 45.0 * k))
				if _en_franja(_plano(p - _punto(g["en"])), d, float(g["largo"]), float(g["ancho"])):
					return true
			return false
		"busca":
			return _plano(p - Vector3(_buscado.get(g["t"], Vector3.INF))).length() <= float(g["r"])
	return super(g, j)


static func _en_franja(p: Vector3, d: Vector3, largo: float, ancho: float) -> bool:
	var l := p.dot(d)
	return l > -0.3 and l <= largo and absf(p.dot(d.cross(Vector3.UP))) <= ancho


func _saltando(j: Node3D) -> bool:
	return j.global_position.y - _suelo(j.global_position) > SALTO


# ------------------------------------------------------------------ las marcas del piso

func _marcar(_f: Dictionary, _g: Dictionary) -> void:
	_pintar()


## Pone las marcas que ya tocan. Los golpes de todos los días no la llevan: esos se leen en el cuerpo.
func _pintar() -> void:
	if _a.is_empty():
		return
	var golpes: Array = _a["golpes"]
	for i in golpes.size():
		var g: Dictionary = golpes[i]
		if _pintadas.has(i) or _t < float(g.get("avisa", 0.0)) or _t >= float(g["t"]):
			continue
		if str(g["forma"]) == "busca":
			var j := _jugador()
			if j == null:
				continue
			_buscado[g["t"]] = Vector3(j.global_position.x, _suelo(j.global_position), j.global_position.z)
		elif not _fijo:
			continue
		_pintadas[i] = true
		if _se_ve and not g.has("misma") and not g.has("si") and _a.get("grupo", "") != "basico" and not _a.has("contra"):
			_dibujar(g, maxf(0.1, (float(g["t"]) - _t) / maxf(0.05, _ritmo)))


func _dibujar(g: Dictionary, s: float) -> void:
	match str(g["forma"]):
		"circulo":
			_marca().circulo(m.mundo, _mundo(), _al_piso(_punto(g["en"])), float(g["r"]), s, ROJO)
		"busca":
			_marca().circulo(m.mundo, _mundo(), _buscado[g["t"]], float(g["r"]), s, ROJO)
		"abanico":
			_marca().abanico(m.mundo, _mundo(), _al_piso(_punto(g["en"])), _hacia_donde(g["dir"]), float(g["r"]), deg_to_rad(float(g["abre"])), s, ROJO)
		"franja":
			var a := _al_piso(_punto(g["en"]))
			_marca().franja(m.mundo, _mundo(), a, a + _hacia_donde(g["dir"]) * float(g["largo"]), float(g["ancho"]), s, ROJO)
		"rayos":
			var c := _al_piso(_punto(g["en"]))
			for k in 8:
				var d := _dir.rotated(Vector3.UP, deg_to_rad(float(g["giro"]) + 45.0 * k))
				_marca().franja(m.mundo, _mundo(), c + d * float(g["desde"]), c + d * float(g["largo"]), float(g["ancho"]), s, ROJO)


func _marca() -> Marca:
	var q := Marca.new()
	_marcas.append(q)
	return q


func _al_piso(p: Vector3) -> Vector3:
	return Vector3(p.x, _suelo(p), p.z)


func _borrar_marcas() -> void:
	for q in _marcas:
		if is_instance_valid(q):
			q.apagar()
	_marcas.clear()


# ------------------------------------------------------------------ el ataque

## Todo clip de una sola vez trae lo suyo: los ataques en su tabla; los gestos, la muerte y el desafío, en «efectos».
func _una_vez(clip: String, que: int, mezcla: float, ritmo: float, planta := 0.0, sonido := "", db := 0.0, tono := 1.0) -> void:
	super(clip, que, mezcla, ritmo, planta, sonido, db, tono)
	if fx != null and _clip == clip:
		fx.empieza(_a.get("efectos", []) if que == ACCION and not _a.is_empty() else tabla.get("efectos", {}).get(clip, []))


## El fuego sale de donde quedó el puño: va después de mover los huesos.
func _animar(delta: float) -> void:
	super(delta)
	if fx != null and _que != NADA:
		fx.paso(_muerto * r_muerte if _que == MUERTE else _t)


func _hacer(nombre: String, mezcla := 0.08) -> bool:
	_borrar_marcas()
	_pintadas.clear()
	_buscado.clear()
	_cortes = 0
	return super(nombre, mezcla)


func _soltar() -> void:
	super()
	_borrar_marcas()
	if fx != null:
		fx.cortar()


func _listo(id: String) -> bool:
	return super(id) and not (ataques[id].has("canta") and _furor > 0.0)


func _elegir_especial(dist: float) -> bool:
	return _cita == SOLO and super(dist)


func _paso(accion: String, delta: float) -> void:
	super(accion, delta)
	if _nombre != accion or _a.is_empty():
		return
	_pintar()
	if _a.has("sigue"):
		_acercarse(delta)
	if _a.has("canta") and _pasa(float(_a["canta"]["hasta"])):
		_encender(_a["canta"]["da"])


## El molino: mientras gira, camina hacia el jugador.
func _acercarse(delta: float) -> void:
	var s: Dictionary = _a["sigue"]
	var j := _jugador()
	if j == null or _t < float(s["desde"]) or _t >= float(s["hasta"]) or not m.puede_mover_estados:
		return
	var d := _plano(j.global_position - m.global_position)
	if d.length() < 1.2:
		return
	var p: Vector3 = m.global_position + d.normalized() * minf(float(s["v"]) * float(m.mult_estados) * delta, d.length() - 1.2)
	if not _celda_ok(p, m.global_position):
		return
	m.global_position = Vector3(p.x, _suelo(p), p.z)
	_antes = m.global_position
	_llega = m.global_position                             # sus golpes se miden desde donde está ahora


## Dónde cae el dragón: donde estaba el jugador cuando salió la marca. INF = todavía no se sabe.
func donde_cae() -> Vector3:
	if _a.is_empty():
		return Vector3.INF
	for g in _a["golpes"]:
		if str(g["forma"]) == "busca" and _buscado.has(g["t"]):
			return _buscado[g["t"]]
	return Vector3.INF


func _golpe(i: int, g: Dictionary) -> void:
	var j := _jugador()
	if g.has("corre"):                                     # sale volando: pega cuando llega (_ondas)
		_vuelan.append({"g": g, "de": _punto(g["en"]), "d": _hacia_donde(g["dir"]), "va": 0.0})
		if _a.has("piso_vivo"):
			_dejar_piso(g, _a["piso_vivo"])
		_sacudir(0.07, 0.2)
		return
	var ok := false
	if j != null:
		if g.has("si"):
			ok = _dio[int(g["si"])] and _plano(j.global_position - m.global_position).length() < 6.0
		elif _a.has("agarre"):
			ok = _presa == j
		else:
			ok = _alcanza(g, j) and m._alcanza_altura() and not (g.has("salta") and _saltando(j))
	_dio[i] = ok
	_se_nota(i, g, j, ok)
	if ok:
		_dio[i] = _pegar(g, j)


## En los juegos de los demás, el aviso de que lo agarró llega un poco después del golpe: recién ahí se nota, y los rodillazos que siguen también.
func acto_red(nombre: String, puntos: Array) -> void:
	super(nombre, puntos)
	if nombre == "+agarra" and _presa != null and not _a.is_empty() and not _dio.is_empty() and not _dio[0]:
		_dio[0] = true
		_se_nota(0, _a["golpes"][0], _presa, true)


## Daño y estados. false = lo esquivó o lo tapó: tampoco le pone nada.
func _pegar(g: Dictionary, j: Node3D) -> bool:
	if m.replica:
		return true
	if float(g["mult"]) > 0.0 and not _daniar(j, float(g["mult"])):
		return false
	for e in g["estados"]:
		_poner(j, str(e["tipo"]), float(e["s"]), float(e["valor"]))
	return true


func _poner(j: Node3D, tipo: String, s: float, valor: float) -> void:
	if j.get("ko") == true:
		return
	var e := Estados.de(j)
	if e != null:
		e.aplicar(tipo, s, valor * float(m.datos["ataque"]) if tipo == "quemado" else valor, m.global_position, m)


## Por donde pasó queda corriente un rato: frena al que la pisa. Sigue aunque a él lo corten.
func _dejar_piso(g: Dictionary, d: Dictionary) -> void:
	if m.replica:
		return
	var de := _punto(g["en"])
	Kit.animado(_mundo(), de, float(d["s"])).paso = _tic_piso.bind(weakref(m), de, _hacia_donde(g["dir"]), float(g["largo"]), float(g["ancho"]), d, [0.0])


static func _tic_piso(_n: Node3D, _f: float, dt: float, quien: WeakRef, de: Vector3, d: Vector3, largo: float, ancho: float, q: Dictionary, lleva: Array) -> void:
	lleva[0] += dt
	var mo = quien.get_ref()
	if float(lleva[0]) < 0.35 or mo == null:
		return
	lleva[0] = 0.0
	var j = mo.jugador
	if j == null or not is_instance_valid(j) or j.get("ko") == true:
		return
	var p: Vector3 = j.global_position - de
	if absf(p.y) > 0.5 or not _en_franja(Vector3(p.x, 0, p.z), d, largo, ancho):
		return
	var e := Estados.de(j)
	if e != null:
		e.aplicar(str(q["tipo"]), 0.6, float(q["valor"]), de, mo)


## Los rayos y las llamaradas: el frente avanza y pega una sola vez.
func _ondas(delta: float) -> void:
	for k in range(_vuelan.size() - 1, -1, -1):
		var o: Dictionary = _vuelan[k]
		var g: Dictionary = o["g"]
		var antes := float(o["va"])
		o["va"] = antes + float(g["corre"]) * delta
		var j := _jugador()
		var pego := false
		if j != null and j.get("ko") != true:
			var p := _plano(j.global_position - Vector3(o["de"]))
			var l := p.dot(o["d"])
			if l >= antes - 0.5 and l < float(o["va"]) + 0.3 and _en_franja(p, o["d"], float(g["largo"]), float(g["ancho"])) \
					and absf(j.global_position.y - Vector3(o["de"]).y) < 2.6 and not (g.has("salta") and _saltando(j)):
				pego = true
				_se_nota(0, g, j, true)
				_pegar(g, j)
		if pego or float(o["va"]) > float(g["largo"]):
			_vuelan.remove_at(k)


## Lo que depende de si alcanzó: el golpe en sí ya lo dibuja el guion (muay_thai_fx.gd).
func _se_nota(_n: int, g: Dictionary, j: Node3D, ok: bool) -> void:
	var fuerte := float(g["mult"])
	var gran := str(g["forma"]) in ["circulo", "abanico", "busca"] and float(g["r"]) >= 2.2 and fuerte > 0.0
	if fuerte >= 1.0 or gran:
		_sacudir(0.05 + 0.05 * fuerte, 0.22)
	if not ok or j == null or fuerte <= 0.0:
		return
	_sonar(_quien + ("_golpazo" if fuerte >= 0.7 else "_pega"), 0.0, 0.94 if fuerte >= 1.2 else 1.0)
	if _calidad < 3:
		var p := j.global_position + Vector3.UP * 0.9 - _dir * 0.3
		Luz.destello(_mundo(), p, 0.55 + 0.6 * minf(fuerte, 1.5), 0.13, Color(1.0, 0.93, 0.75, 0.9) if _tonos == FUEGO else Color(0.85, 0.96, 1.0, 0.9))
		_saltan(p, int(8 + 10 * fuerte), 2.4 + fuerte)
		if fx != null and fuerte >= 0.4:
			fx.prende(j, 0.35 + 0.35 * fuerte, minf(1.2, 0.5 + 0.4 * fuerte))


## Brasas o chispas, según quién pegó.
func _saltan(p: Vector3, n: int, fuerza: float) -> void:
	Luz.soltar(_mundo(), p, {"tex": "trazo", "larga": 2.2, "tapa": 0.8, "n": n if _calidad < 2 else int(n * 0.5), "vida": 0.45, "r": 0.12, "abre": 180.0,
			"vel": [fuerza * 0.6, fuerza], "grav": Vector3(0, -5.0, 0), "freno": 1.4, "tam": [0.08, 0.18],
			"color": [[0.0, Color(_tonos[0], 0.0)], [0.1, Color(Color(_tonos[0]).lightened(0.3), 1.0)], [0.6, Color(_tonos[0], 0.9)], [1.0, Color(_tonos[1], 0.0)]]})


# ------------------------------------------------------------------ el rezo y lo que recibe

func _encender(da: Dictionary) -> void:
	_furor = float(da["s"])
	_brio = 1.0 + float(da["valor"]) / 100.0
	m.mult_furia = _brio
	_sacudir(0.10, 0.3)
	Luz.onda(_mundo(), m.global_position + Vector3.UP * 0.08, 0.4, 3.4, 0.5, Color(_tonos[0], 0.9))
	_saltan(m.global_position + Vector3.UP * 0.5 * alto, 24, 3.0)


func _arder(delta: float) -> void:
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
		_chispa = 0.18
		_saltan(m.global_position + Vector3.UP * 0.5 * alto, 4, 1.6)


func _doler(cuanto: float, primera: bool) -> void:
	super(cuanto, primera)
	if m.replica or _que != ACCION or _a.is_empty() or not _a.has("canta"):
		return
	var c: Dictionary = _a["canta"]
	if _t < float(c["desde"]) or _t >= float(c["hasta"]):
		return
	_cortes += 1
	if _cortes >= int(c["corta_con"]):
		_soltar()
		_hacer("cortado", 0.1)


func al_recibir(danio: int, de_bot := false) -> int:
	if _que == ACCION and _nombre == "cortado":
		return int(round(danio * 1.25))
	if _que == ACCION and not _a.is_empty():
		if _a.has("mareo") and _t >= float(_a["mareo"][0]) and _t < float(_a["mareo"][1]):
			return int(round(danio * 1.30))
		if _a.has("canta") and _a["canta"].has("cubre") and _t >= float(_a["canta"]["desde"]) and _t < float(_a["canta"]["hasta"]):
			return maxi(1, int(round(danio * (1.0 - float(_a["canta"]["cubre"])))))
	return super(danio, de_bot)


# ------------------------------------------------------------------ cada cuadro

func _vivir(delta: float) -> void:
	super(delta)
	_ondas(delta)
	_arder(delta)
	if not m.replica:
		_encuentro(delta)
	elif _cita != SOLO:
		_cita = SOLO


func _visto(accion: String, puntos: Array) -> void:
	super(accion, puntos)
	if accion in ["desafio", "duelo"] and not puntos.is_empty():      # en los juegos de los demás: mirándose, igual que en el que los maneja
		m._angulo = float(puntos[0])
		modelo.rotation.y = m._angulo


func _puntos_de(accion: String) -> Array:
	return [snappedf(float(m._angulo), 0.01)] if accion in ["desafio", "duelo"] else super(accion)


# ------------------------------------------------------------------ el desafío

func _libre() -> bool:
	return is_inside_tree() and is_instance_valid(m) and not m.replica and not m.esperando_red and m._estado == "paseo" and float(m.vida) > 0.0 \
			and anim != null and _que < DOLOR and m.puede_mover_estados and m.puede_atacar_estados


func _encuentro(delta: float) -> void:
	match _cita:
		SOLO:
			_espera_cita -= delta
			if _espera_cita <= 0.0:
				_espera_cita = 0.6
				_buscar_rival()
		VAN:
			_ir_a_la_cita(delta)
		PELEAN:
			_seguir_duelo()


func _buscar_rival() -> void:
	if not _libre():
		return
	for k in get_tree().get_nodes_in_group(GRUPO):
		if k == self or k._quien == _quien or not k._libre() or k._cita != SOLO:
			continue
		if _plano(k.m.global_position - m.global_position).length() <= SE_VEN and _citar(k):
			return


## Busca dónde quedar frente a frente: en el medio, en piso parejo y con lugar.
func _citar(k: Node3D) -> bool:
	var a: Vector3 = m.global_position
	var b: Vector3 = k.m.global_position
	var d := _plano(b - a)
	d = d.normalized() if d.length() > 0.2 else Vector3.BACK
	var mitad := ENTRE * escala * 0.5
	for vuelta in [0.0, 0.4, -0.4, 0.8, -0.8, 1.57]:
		var q := d.rotated(Vector3.UP, vuelta)
		var c := a.lerp(b, 0.5)
		var pa := _al_piso(c - q * mitad)
		var pb := _al_piso(c + q * mitad)
		if absf(pa.y - pb.y) > 0.1 or not _celda_ok(pa, a) or not k._celda_ok(pb, b):
			continue
		_quedar(k, pa)
		k._quedar(self, pb)
		return true
	_espera_cita = 6.0                                     # acá no hay lugar: prueba más tarde, desde otro lado
	return false


func _quedar(con: Node3D, donde: Vector3) -> void:
	_cita = VAN
	_otro = con
	_puesto = donde
	_tarda = 0.0
	if _que == GESTO:
		_soltar()


func _hay_rival() -> bool:
	return _otro != null and is_instance_valid(_otro) and _otro.is_inside_tree() and _otro._otro == self and _otro._cita == _cita \
			and not _otro.m.replica and _otro.m._estado == "paseo"


func _separar(s := 8.0) -> void:
	_cita = SOLO
	_otro = null
	_espera_cita = s


func _ir_a_la_cita(delta: float) -> void:
	_tarda += delta
	if m._estado != "paseo" or not _hay_rival() or _tarda > 14.0 or not m.puede_mover_estados:
		_separar()
		return
	m._espera = 0.6                                        # mientras, no sale a pasear por su cuenta
	m._destino = _puesto
	if _plano(_puesto - m.global_position).length() > 0.06:
		m._caminar(_puesto, PASO_CITA * float(m.mult_estados), delta)
	else:
		m._mirar(_plano(_otro.m.global_position - m.global_position))
	if get_instance_id() < _otro.get_instance_id() and _llego() and _otro._llego():
		var ahora := Time.get_ticks_msec() / 1000.0
		var cual := "duelo"
		if ahora - _desafio_en > CADA_DESAFIO:
			_desafio_en = ahora
			cual = "desafio"
		_frente_a_frente(cual)
		_otro._frente_a_frente(cual)


func _llego() -> bool:
	return _cita == VAN and _plano(_puesto - m.global_position).length() <= 0.08


## Los dos en el mismo cuadro: sus golpes van al mismo segundo.
func _frente_a_frente(cual: String) -> void:
	_cita = PELEAN
	m.global_position = Vector3(_puesto.x, _suelo(_puesto), _puesto.z)
	_antes = m.global_position
	var d := _plano(_otro._puesto - _puesto)
	m._angulo = atan2(d.x, d.z)
	modelo.rotation.y = m._angulo
	_hacer(cual, 0.12)


func _seguir_duelo() -> void:
	if m._estado != "paseo":                               # le pegaron
		_se_metio()
		return
	if not _hay_rival():
		_separar(3.0)
		if _que == ACCION:
			_soltar()
		return
	m._espera = 0.6
	if _alguien_cerca():
		_se_metio()
		return
	if _que != ACCION and get_instance_id() < _otro.get_instance_id() and _otro._que != ACCION:
		_frente_a_frente("duelo")
		_otro._frente_a_frente("duelo")


func _alguien_cerca() -> bool:
	var j: Node3D = m.jugador
	return j != null and is_instance_valid(j) and j.get("ko") != true and j.get("invisible") != true \
			and _plano(j.global_position - m.global_position).length() < METERSE


## Alguien se metió: dejan de pelear, lo miran y van los dos contra él.
func _se_metio() -> void:
	var k := _otro if _hay_rival() or (_otro != null and is_instance_valid(_otro) and _otro._otro == self) else null
	_contra_el()
	if k != null:
		k._contra_el()


func _contra_el() -> void:
	_separar(4.0)
	if m._estado == "ko" or m.replica:
		return
	if _que != NADA:
		_soltar()
	if m._estado == "paseo":
		m._empezar_caza()
	_estado = m._estado                                    # ya sabe que cambió: sin la sorpresa de siempre
	_hacer("los_dos", 0.15)


func _cambio(venia: String, ahora: String) -> void:
	if _cita == PELEAN and ahora == "caza":
		_se_metio()
		return
	super(venia, ahora)


func _pensar(delta: float) -> void:
	super(delta)
	if _que == ACCION and _nombre == "los_dos":
		_encarar()
