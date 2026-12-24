extends Node3D
## Las mascotas en el mundo: la mía (la que elegí entre las que tiene mi cuenta) y las de los otros jugadores que están cerca.
## Cuáles tengo y cuál llevo lo dice el servidor (Red.mascotas; servidor/modulos/mascotas.lua). En PC la X suelta su ataque fuerte y la H la guarda o la llama;
## en el celular, su botón: un toque el ataque, dejarlo apretado la guarda o la llama.
## En los modos de batalla que las dejan afuera («mascotas» en battleground.json) no aparece ninguna.

const Catalogo := preload("catalogo.gd")
const Companera := preload("companera.gd")
const Boton := preload("res://juego/hud/boton_mascota.gd")
const REVISA_CADA := 0.25

var juego: Node = null                                      # principal3d.gd
var monstruos: Node = null
var jugador: Node3D = null
var mundo: Node = null
var hud: Node = null
var mia: Companera = null
## La mandó a guardar su dueño.
var oculta := false
var boton: Control = null

var _ajenas := {}                                           # id del dueño -> Companera
var _vistas := {}                                           # id del dueño -> [mascota, contra quién]
var _calidad := 2
var _t := 0.0


func _ready() -> void:
	add_to_group("astra_calidad")                           # calidad_auto.gd les avisa
	if juego != null:
		jugador = juego.jugador
		mundo = juego.mundo
		hud = juego.hud
	Red.mascotas_cambio.connect(_al_cambiar)
	Red.mascota_vista.connect(_ataca_la_de_otro)
	Red.canto_recibido.connect(_canto_recibido)
	Red.estado.connect(_estado)
	Red.desconectado.connect(func() -> void: _borra_ajenas())
	jugador.golpe_dado.connect(func(o: Node, _n: int) -> void: if is_instance_valid(mia): mia.ayuda_con(o as Node3D))
	if Red.progreso != null: Red.progreso.nivel_subido.connect(func(_n: int) -> void: if is_instance_valid(mia) and not mia.atacando() and not mia.guardada: mia.m.anima(&"victoria", 0.2))
	if not Red.en_mundo and OS.is_debug_build():            # probando sin servidor, desde el editor: están todas
		Red.mascotas = {"tiene": Catalogo.todas().map(func(x: Dictionary) -> String: return str(x.id)), "elegida": str(Red.mascotas.get("elegida", ""))}
	if hud != null:
		boton = Boton.new()
		boton.name = "Mascota"
		boton.celular = hud.tactil()
		hud.get_node("Raiz").add_child(boton)
		boton.fuerte.connect(pide_fuerte)
		boton.guardar.connect(guarda_o_llama)
	_al_cambiar()


## La elegida, o "" si no llevo ninguna (o si donde estoy no se permiten).
func toca() -> String:
	var id := str(Red.mascotas.get("elegida", ""))
	if not Catalogo.existe(id) or not id in Red.mascotas.get("tiene", []) or not permitidas(): return ""
	return id


## En el mundo abierto y las mazmorras, siempre. En la batalla, lo que diga cada modo.
func permitidas() -> bool:
	if not Red.en_batalla: return true
	var bg := juego.get_node_or_null("Battleground") if juego != null else null
	return bg != null and bool(Progresion.batalla().get("modos", {}).get(str(bg.modo), {}).get("mascotas", false))


func _al_cambiar() -> void:
	var id := toca()
	if id != "": Catalogo.pide(id)
	if is_instance_valid(mia) and mia.id != id: _despide()
	oculta = false                                          # recién elegida: que aparezca
	_t = 0.0


func _despide() -> void:
	if is_instance_valid(mia):
		if not mia.guardada: mia._nube()
		mia.queue_free()
	mia = null
	jugador.mascota = null


func guarda_o_llama() -> void:
	if toca() == "": return
	oculta = not oculta
	if oculta: _despide()
	_t = 0.0


func pide_fuerte() -> void:
	if oculta and toca() != "":
		guarda_o_llama()
		return
	if not is_instance_valid(mia): return
	var no := mia.pide_fuerte()
	if no != "": Kit.texto(get_tree().current_scene, jugador.global_position + Vector3(0, 2.5, 0), no, Color(1, 0.85, 0.6), 38)


func poner_calidad(n: int) -> void:
	_calidad = n
	if is_instance_valid(mia): mia.poner_calidad(n)
	for a in _ajenas.values():
		if is_instance_valid(a): a.poner_calidad(maxi(2, n))      # las de otros, siempre con la malla liviana


func _unhandled_input(ev: InputEvent) -> void:
	if not (ev is InputEventKey) or not ev.pressed or ev.echo: return
	if ev.physical_keycode == KEY_X: pide_fuerte()
	elif ev.physical_keycode == KEY_H: guarda_o_llama()
	else: return
	get_viewport().set_input_as_handled()


func _process(dt: float) -> void:
	_t -= dt
	if _t <= 0.0:
		_t = REVISA_CADA
		_revisa_la_mia()
		_revisa_las_ajenas()
	var va := is_instance_valid(mia) and not mia.guardada
	Red.mascota_estado = {"pt": mia.id, "pe": _a_texto(mia.presa)} if va else {}
	if boton != null:
		boton.guardada = oculta
		if is_instance_valid(mia): boton.carga = mia.carga


func _revisa_la_mia() -> void:
	var id := toca()
	if boton != null and boton.cual != id: boton.poner(id)      # también se va si donde entró no se permiten
	if is_instance_valid(mia):
		if id != mia.id: _despide()
		return
	if id == "" or oculta or jugador == null or not jugador.is_inside_tree() or not Catalogo.lista(id): return
	mia = Companera.new()
	mia.poner_calidad(_calidad)
	mia.prepara(id, jugador, mundo)
	mia.empezo.connect(func(ataque: String, contra: Node3D) -> void: Red.mascota_ataca(ataque, _a_texto(contra)))
	add_child(mia)
	jugador.mascota = mia


# ------------------------------------------------------------------ las de los otros jugadores
func _remotos() -> Dictionary:
	var s := juego.get_node_or_null("Sincronia") if juego != null else null
	return s._remotos if s != null else {}


func _estado(lista: Array) -> void:
	_vistas.clear()
	for d in lista:
		if d is Dictionary and str(d.get("pt", "")) != "" and str(d.get("id", "")) != Red.usuario_id: _vistas[str(d.id)] = [str(d.pt), str(d.get("pe", ""))]
	for id in _ajenas:
		var a = _ajenas[id]
		if is_instance_valid(a) and _vistas.has(id): a.contra(_de_texto(_vistas[id][1]))


## Las más cercanas, hasta donde aguante el equipo.
func _revisa_las_ajenas() -> void:
	var rem := _remotos()
	var r := Catalogo.reglas()
	var lejos := float(r.get("lejos", 26))
	var cuantas := int((r.get("ajenas", [6, 5, 3, 1]) as Array)[clampi(_calidad, 0, 3)])
	var van := []
	for id in _vistas:
		var q = rem.get(id)
		if not is_instance_valid(q) or not Catalogo.existe(_vistas[id][0]): continue
		var d: float = q.global_position.distance_to(jugador.global_position)
		if d < lejos * (1.15 if _ajenas.has(id) else 1.0): van.append([d, id])
	van.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	van = van.slice(0, cuantas)
	var quedan := van.map(func(x: Array) -> String: return x[1])
	for id in _ajenas.keys():
		var a = _ajenas[id]
		if not quedan.has(id) or not is_instance_valid(a) or a.id != _vistas[id][0] or a.dueno != rem.get(id):
			if is_instance_valid(a): a.queue_free()
			_ajenas.erase(id)
	for x in van:
		var id: String = x[1]
		if _ajenas.has(id):
			_ajenas[id].con_sonido = x[0] < 14.0
			continue
		if not Catalogo.lista(_vistas[id][0]): continue
		var a := Companera.new()
		a.poner_calidad(maxi(2, _calidad))
		a.prepara(_vistas[id][0], rem[id], mundo, true)
		add_child(a)
		a.con_sonido = x[0] < 14.0
		a.contra(_de_texto(_vistas[id][1]))
		_ajenas[id] = a
		break                                               # de a una: que no se junten los tirones


func _borra_ajenas() -> void:
	for a in _ajenas.values():
		if is_instance_valid(a): a.queue_free()
	_ajenas.clear()
	_vistas.clear()


func _ataca_la_de_otro(d: Dictionary) -> void:
	var a = _ajenas.get(str(d.get("id", "")))
	if is_instance_valid(a): a.repite(str(d.get("a", "")), _de_texto(str(d.get("o", ""))))


## Me llegó el canto de la mascota de uno de mi grupo (el servidor ya revisó que esté cerca y cuánto me toca).
func _canto_recibido(d: Dictionary) -> void:
	Companera.recibe_canto(jugador, float(d.get("cura", 0)), float(d.get("mana", 0)), float(d.get("vel", 0)), bool(d.get("limpia", false)))


# ------------------------------------------------------------------ decir por la red contra quién
func _a_texto(o: Variant) -> String:
	if not is_instance_valid(o): return ""
	if o.has_method("es_jugador_red") and o.es_jugador_red(): return "j" + str(o.id)
	var i: Variant = o.get("indice_red")
	return "m%d" % int(i) if i != null and int(i) >= 0 else ""


func _de_texto(t: String) -> Node3D:
	if t.begins_with("j"):
		var id := t.substr(1)
		if id == Red.usuario_id: return jugador
		var q = _remotos().get(id)
		return q if is_instance_valid(q) else null
	if t.begins_with("m") and monstruos != null:
		var q = monstruos._vivos.get(int(t.substr(1)))
		return q if is_instance_valid(q) else null
	return null


func _exit_tree() -> void:
	Red.mascota_estado = {}
