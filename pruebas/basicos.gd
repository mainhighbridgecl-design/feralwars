extends "res://pruebas/astarco.gd"
## El ataque básico de las cinco mascotas: el que se puede repetir sin espera mientras las habilidades se recargan. En todas se pide igual: mascota.basico()
## Todavía NO están en el juego: esta escena es para verlas y probarlas.
## Abrir pruebas/basicos.tscn y darle F6.
##   mantener apretado 1 Bastionte · 2 Lumisán · 3 Zarpamiel · 4 Cromante · 5 Astarco · espacio: las cinco a la vez · V cámara del jugador · C calidad · WASD mueve al gato
##
## Sin mirar: graba_godot.py corre pruebas/basicos.tscn PRUEBA=1
## Fotos: graba_godot.py fotos pruebas/basicos.tscn 960x600 MUNDO=1 FOTOS=/carpeta "TOMAS=cromante:0.36+0.52:150:8:4.2,..."      (quién : segundos desde que pide el ataque : giro : altura : distancia)
## Video: graba_godot.py video pruebas/basicos.tscn salida.avi 1280x720 PELICULA=1 MUNDO=1

const ORDEN: Array[String] = ["bastionte", "lumisan", "zarpamiel", "cromante", "astarco"]
const SE_LLAMA := {"bastionte": "Bastionte", "lumisan": "Lumisán", "zarpamiel": "Zarpamiel", "cromante": "Cromante", "astarco": "Astarco"}
const TALLA_DE := {"bastionte": 0.95, "lumisan": 0.92, "zarpamiel": 0.90, "cromante": 0.82, "astarco": 0.92}
const SE_PARA := {"bastionte": 1.45, "lumisan": 3.4, "zarpamiel": 1.20, "cromante": 3.4, "astarco": 4.2}      # a qué distancia del ratón se para cada una

var todas := {}
var tintes: Array[Tween] = []                               # los colores que se le están yendo a alguien


func _id() -> String:
	return "basicos"


## Las otras cuatro, además de Astarco.
func _las_cinco() -> void:
	if not todas.is_empty(): return
	todas = _companeros([["bastionte", -1.4, -3.0, 90, 0.95], ["lumisan", -1.8, 3.2, 90, 0.92], ["zarpamiel", 0.2, 1.4, 90, 0.90], ["cromante", -1.6, -1.2, 90, 0.82]])
	todas["astarco"] = ast
	for n in ORDEN:
		var m: Node3D = todas[n]
		if n != "astarco": m.pega.connect(_pega_basico.bind(n))
		if OS.get_environment("MUNDO") != "": m.ground_height = func(x: float, z: float) -> float: return arena.superficie(Vector2i(floori(x), floori(z)))


## Lo que haría el juego cuando llega el golpe: acá el ratón se encoge, y si es de pintura queda manchado un rato.
func _pega_basico(ataque: StringName, donde: Vector3, quien: Variant, _parte: int, cual: String) -> void:
	var r := _de(quien)
	if r == null: return
	var f: Vector3 = ((donde - (todas[cual] as Node3D).global_position) * Vector3(1, 0, 1)).normalized()
	_encogido(r, f, {&"cornada": 1.5, &"aranazo": 0.7}.get(ataque, 0.6))
	if ataque == &"escupo":
		var c: Color = todas.cromante.pintura()
		_pinta(r, "luz_calida", Vector3(c.r, c.g, c.b) * 1.7 + Vector3.ONE * 0.12, Vector3.ONE, 1.7, 0.25)
	if ataque == &"cornada": cam.sacudir(0.04, 0.16)


## Igual que en la de Astarco, pero se puede cortar: si no, la mancha de una toma sigue en la otra.
func _pinta(r: Rival, que: String, de: Variant, a: Variant, dura: float, espera := 0.0) -> void:
	var ms := []
	for q in r._m.find_children("*", "MeshInstance3D", true, false): ms.append(q.material_override)
	for m in ms: (m as ShaderMaterial).set_shader_parameter(que, de)
	var tw := create_tween()
	if espera > 0.0: tw.tween_interval(espera)
	tw.tween_method(func(u: float) -> void:
		for m in ms: (m as ShaderMaterial).set_shader_parameter(que, lerp(de, a, u)), 0.0, 1.0, maxf(dura, 0.01))
	tintes.append(tw)


func _llevar(dt: float) -> void:
	if todas.is_empty(): super(dt)


func _process(delta: float) -> void:
	_las_cinco()
	super(delta)
	if _automatico(): return
	letrero.text = "El ataque básico de las cinco, sin espera (mantener apretado)\n1 Bastionte   2 Lumisán   3 Zarpamiel   4 Cromante   5 Astarco   espacio: todas\nV cámara del jugador   C calidad   WASD mueve al gato"
	for i in ORDEN.size():
		if Input.is_key_pressed(KEY_1 + i) or Input.is_key_pressed(KEY_SPACE):
			var m: Node3D = todas[ORDEN[i]]
			m.enemigo = _cercano_a(m)
			m.basico()


func _apretado() -> void: pass


func _cercano_a(m: Node3D) -> Node3D:
	var cerca := rivales.filter(func(r: Rival) -> bool: return r.n.visible)
	cerca.sort_custom(func(a: Rival, b: Rival) -> bool: return a.n.global_position.distance_to(m.global_position) < b.n.global_position.distance_to(m.global_position))
	return cerca[0].n if not cerca.is_empty() else null


## Una sola a la vista, mirando a +X, con un ratón adelante. Las demás esperan lejos.
func _sola(n: String, x: float, r: Array) -> Node3D:
	for tw in tintes: tw.kill()
	tintes.clear()
	for q in ORDEN:
		var m: Node3D = todas[q]
		if q != "astarco": _quieta(q)
		m.visible = q == n
		m.global_position = _piso(centro + Vector3(-40, 0, 0))
	_poner([-40, 0, 90], [-30, 0, 90], r)
	ast.visible = n == "astarco"
	var m: Node3D = todas[n]
	m.scale = Vector3.ONE * float(TALLA_DE[n])
	m.global_position = _piso(centro + Vector3(x, 0, 0))
	m.rotation.y = PI * 0.5
	m.enemigo = rivales[0].n if not r.is_empty() else null
	if n == "astarco": _con_flores(3)
	return m


func _quieta(n: String) -> void:
	var m: Node3D = todas[n]
	if n == "bastionte": m.fx.clear_effects()
	else: m.fx.limpia()
	if "mira_a" in m: m.mira_a = null
	m.enemigo = null
	m.anima(&"flotar" if n == "lumisan" else &"idle", 0.0)
	if n == "cromante":
		m.tinie(&"perla", 0.02, 0.0)
		m._vuelta = -1.0


# ------------------------------------------------------------------ fotos

func _fotos(carpeta: String, tomas: String) -> void:
	RenderingServer.render_loop_enabled = false
	letrero.hide()
	sigue = false
	_las_cinco()
	var n := 0
	for toma in tomas.split(",", false):
		var q := toma.split(":")
		var m := _sola(q[0], -float(SE_PARA[q[0]]) * 0.5, [[float(SE_PARA[q[0]]) * 0.5, 0, -90]])
		seed(7 + n)
		for k in 8: await get_tree().process_frame
		m.basico()
		var t := 0.0
		for s in q[1].split("+", false):
			while t < float(s):
				await get_tree().process_frame
				t += get_process_delta_time()
				if t > 0.4: m.basico()
			cam.fov = 44
			_mirar(centro + Vector3(float(q[5]) if q.size() > 5 else 0.0, float(q[6]) if q.size() > 6 else 0.62, 0), deg_to_rad(float(q[2])), deg_to_rad(float(q[3])), float(q[4]))
			await ultimo.listo
			await _sacar("%s/f_%03d.png" % [carpeta, n])
			n += 1


# ------------------------------------------------------------------ película

func _pelicula() -> void:
	guion = OS.get_environment("GUION")
	if guion != "": RenderingServer.render_loop_enabled = false
	letrero.hide()
	rotulo = _letra(54)
	rotulo.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT, Control.PRESET_MODE_MINSIZE, 56)
	rotulo.grow_vertical = Control.GROW_DIRECTION_BEGIN
	ast.se_entretiene = false
	_las_cinco()
	sigue = false
	for k in 4: await get_tree().process_frame
	var solo_ := OS.get_environment("SOLO")
	for q in ["bastionte", "lumisan", "zarpamiel", "cromante", "todas"]:          # el arquero se está rediseñando: por ahora no sale
		if solo_ == "" or solo_.split("+").has(q):
			if q == "todas": await _toma_todas()
			else: await _toma_una(q)


const DICE := {
	"bastionte": "Bastionte: cornada\nUna para un lado y otra para el otro",
	"lumisan": "Lumisán: chorrito\nUn globo de agua",
	"zarpamiel": "Zarpamiel: arañazo\nUna mano y después la otra",
	"cromante": "Cromante: escupo de pintura\nCada vez de otro color, y él se pone de ese color",
	"astarco": "Astarco: flecha\nCada una que acierta le abre un copihue",
}
const CAMARA := {
	"bastionte": [[0.0, 146, 8, 3.7, 0.62, 44], [1.6, 152, 8, 3.7, 0.62, 44], [3.6, 172, 9, 3.6, 0.60, 44]],
	"lumisan": [[0.0, 144, 7, 4.3, 0.66, 44], [1.6, 154, 7, 4.4, 0.64, 44], [4.0, 176, 9, 4.5, 0.62, 44]],
	"zarpamiel": [[0.0, 146, 8, 2.9, 0.50, 44], [1.6, 154, 8, 3.0, 0.50, 44], [3.6, 174, 10, 3.1, 0.48, 44]],
	"cromante": [[0.0, 144, 7, 4.2, 0.62, 44], [1.6, 154, 7, 4.3, 0.60, 44], [4.4, 176, 9, 4.4, 0.58, 44]],
	"astarco": [[0.0, 146, 7, 4.9, 0.78, 44], [1.6, 156, 7, 5.0, 0.76, 44], [4.0, 174, 9, 5.1, 0.72, 44]],
}


func _toma_una(n: String) -> void:
	var L: float = SE_PARA[n]
	var m := _sola(n, -L * 0.5, [[L * 0.5, 0, -90]])
	_dice(DICE[n])
	var lugar := centro + Vector3(L * 0.5, 0, 0)
	var dura: float = CAMARA[n].back()[0]
	await _rodar(dura, func(t: float) -> void:
		if t > 0.30 and t < dura - 0.35: m.basico()
		var r := rivales[0]
		if r.meta == Vector3.INF and ((r.n.global_position - lugar) * Vector3(1, 0, 1)).length() > 0.22 and r.v.length() < 0.25: r.va(_piso(lugar), 1.4)
		_camara(centro + Vector3(-0.05, 0, 0), t, CAMARA[n]))


## Las cuatro a la vez contra un jefe, como en una pelea de verdad, y su dueño atrás.
func _toma_todas() -> void:
	_sola("bastionte", -2.9, [])
	var j := _jefe(centro + Vector3(3.3, 0, 0), deg_to_rad(-90))
	var ap: AnimationPlayer = j[1]
	ap.play("Guardia", 0.0)
	var pecho := Node3D.new()
	arena.add_child(pecho)
	pecho.global_position = _piso(centro + Vector3(1.75, 0, 0)) + Vector3.UP * 0.30
	actor.colocar(_piso(centro + Vector3(-3.7, 0, 0.6)))
	actor._angulo = deg_to_rad(90)
	actor.modelo.rotation.y = actor._angulo
	for q in [["bastionte", 0.05, 1.05, 104], ["zarpamiel", 0.50, -0.50, 82], ["cromante", -1.40, -1.75, 70], ["lumisan", -1.75, 1.75, 108]]:
		var m: Node3D = todas[q[0]]
		m.visible = true
		m.scale = Vector3.ONE * float(TALLA_DE[q[0]])
		m.global_position = _piso(centro + Vector3(q[1], 0, q[2]))
		m.rotation.y = deg_to_rad(q[3])
		m.enemigo = pecho
	if "se_mueve" in todas.zarpamiel: todas.zarpamiel.se_mueve = false
	_dice("Siguen peleando mientras\nlas habilidades se recargan")
	var sale := {"bastionte": 0.55, "zarpamiel": 0.35, "cromante": 0.75, "lumisan": 0.95}
	var cosas := _una_vez([[0.10, _suena_jefe.bind("jefe_rugido", -8.0, 0.95)], [2.4, func() -> void: ap.play("Sacudir_melena", 0.2)], [4.2, func() -> void: ap.play("Guardia", 0.3)]])
	await _rodar(6.0, func(t: float) -> void:
		cosas.call(t)
		for n in sale:
			if t > float(sale[n]) and t < 5.55: (todas[n] as Node3D).basico()
		_camara(centro + Vector3(-0.35, 0, 0), t, [[0.0, 214, 19, 6.3, 0.70, 48], [2.4, 194, 17, 6.3, 0.70, 48], [6.0, 162, 15, 6.3, 0.70, 48]]))
	todas.zarpamiel.se_mueve = true
	(j[0] as Node3D).queue_free()
	pecho.queue_free()


# ------------------------------------------------------------------ comprobación

func _hay_efectos(n: String) -> int:
	return todas[n].fx.active_effect_count() + todas[n].fx.get_child_count() if n == "bastionte" else todas[n].fx.cuantos() + todas[n].fx.get_child_count()


func _comprobar() -> void:
	print("Los ataques básicos")
	sigue = false
	_las_cinco()
	for n in ORDEN:
		if "se_entretiene" in todas[n]: todas[n].se_entretiene = false
	for n in ORDEN:
		print(" ", SE_LLAMA[n])
		var L: float = SE_PARA[n]
		var m := _sola(n, 0.0, [[L, 0, -90]])
		rivales[0].ap.pause()
		_ok(m.has_method("basico") and m.has_method("puede_atacar") and m.has_signal("pega") and "BASICO" in m and "ALCANCE_BASICO" in m, "se pide igual que en las demás: basico(), puede_atacar(), pega, BASICO, ALCANCE_BASICO")
		var llegan := []
		var anota := func(a: StringName, p: Vector3, q: Variant, _x: int) -> void: llegan.append([a, p, q, (p - rivales[0].n.global_position) * Vector3(1, 0, 1)])
		m.pega.connect(anota)
		var si := 0
		var clips := {}
		for k in 150:
			if m.basico():
				si += 1
				clips[str(m.anim.current_animation)] = true
			await get_tree().process_frame
		await _pasa(1.0)
		_ok(si >= 7 and llegan.size() == si, "pidiéndolo todo el rato pega %d veces en 5 segundos, y llegan %d" % [si, llegan.size()])
		_ok(llegan.all(func(q: Array) -> bool: return q[0] == m.BASICO and q[2] == rivales[0].n and q[3].length() < 0.8), "todos avisan con su nombre (%s), a quién le dio y dónde" % m.BASICO)
		_ok(clips.size() == (1 if n == "astarco" else 2), "alterna: %s" % [clips.keys()])
		for c in clips: _ok(m.anim.get_animation(c).length < 0.95, "   %s dura %.2f s" % [c, m.anim.get_animation(c).length])
		# después de otra cosa: espera a que termine, y se junta con ella
		var otra: StringName = {"bastionte": &"pisoton", "lumisan": &"proyectil_agua", "zarpamiel": &"zarpazos", "cromante": &"brasa", "astarco": &"abanico"}[n]
		m.anima(otra, 0.05)
		await _pasa(0.3)
		_ok(not m.basico(), "en medio de «%s» no lo corta" % otra)
		var t := 0.3
		while not m.basico() and t < 4.0:
			await get_tree().process_frame
			t += get_process_delta_time()
		_ok(t <= m.anim.get_animation(otra).length + 0.1, "   y sigue apenas puede (a los %.2f de %.2f)" % [t, m.anim.get_animation(otra).length])
		await _pasa(1.6)
		m.anima(&"ko", 0.05)
		await _pasa(0.5)
		_ok(not m.basico(), "desmayado no ataca")
		await _pasa(2.2)
		_ok(not m.basico(), "   tampoco cuando ya terminó de caer")
		m.anima(&"levantarse", 0.05)
		await _pasa(2.2)
		_ok(m.basico(), "de pie, sí")
		await _pasa(1.0)
		# sin enemigo, y con el enemigo que desaparece en el aire
		m.enemigo = null
		_ok(m.basico(), "sin enemigo también sale, hacia adelante")
		await _pasa(1.0)
		var fantasma := Node3D.new()
		arena.add_child(fantasma)
		fantasma.global_position = _piso(m.global_position + Vector3(L, 0, 0))
		m.enemigo = fantasma
		m.basico()
		await _pasa(0.34)
		fantasma.free()
		await _pasa(1.2)
		m.enemigo = null
		m.pega.disconnect(anota)
		if n == "zarpamiel":
			_sola(n, 0.0, [[2.2, 0, -90]])
			m.basico()
			await _pasa(0.6)
			_ok(absf(m.global_position.x - rivales[0].n.global_position.x) < 1.25, "si el enemigo está un paso más allá, da el paso (queda a %.2f)" % absf(m.global_position.x - rivales[0].n.global_position.x))
		if n == "lumisan":
			m.cantar(&"canto_verde", 3.0)
			m.enemigo = rivales[0].n
			for k in 40:
				m.basico()
				await get_tree().process_frame
			_ok(m.cantando() == &"canto_verde", "tirar agua no le corta el canto")
			m.callar()
			await _pasa(1.0)
			_ok(StringName(m.anim.current_animation) == &"flotar", "y después sigue flotando")
		if n == "cromante":
			var de: Color = m.pintura()
			await _pasa(1.0)
			m.basico()
			_ok(m.pintura() != de, "cada escupo es de otro color")
		for c in 4:
			m.poner_calidad(c)
			m.enemigo = rivales[0].n
			await _pasa(0.9)
			m.basico()
			await _pasa(0.45)
		await _pasa(5.0)
		m.poner_calidad(0)
		_ok(_hay_efectos(n) == 0, "no deja nada en el mundo")
	var sueltos := Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT)
	_ok(sueltos < 3, "no quedan nodos perdidos (%d)" % sueltos)
	print("fallos: ", fallos)
	get_tree().quit(1 if fallos > 0 else 0)
