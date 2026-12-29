extends Node
## Una escena de la película, con el juego entero y sin servidor. ESCENA=archivo.json. Con --write-movie graba; con MUESTRAS="0.5,1.2" saca fotos en FOTOS.
## El reloj de la máquina se cambia por el de la película (/tmp/peli/reloj.so, RELOJ=archivo): así un aturdimiento dura lo que tiene que durar.
const Vivo := preload("res://juego3d/jugador/personaje_vivo.gd")
const Remoto := preload("res://juego3d/red/jugador_remoto.gd")
const Estados := preload("res://juego3d/habilidades/estados.gd")
const Dedo := preload("res://herramientas/maine_coon_pelicula/dedo.gd")
const VerPaladin := preload("res://juego3d/habilidades/recetas_paladin.gd")
const Clases := preload("res://juego3d/progresion/clases.gd")
var g := {}
var j: Node3D
var w: Node
var cam: Camera3D
var libre: Camera3D
var ms: Node
var t := -1.0
var total := 0.0
var cosas := []
var muestras := []
var n := 0
var carpeta := ""
var reloj: FileAccess
var origen := Vector3.ZERO
var rumbo := Vector2.ZERO            # hacia dónde camina, en el mundo
var meta = null                      # a qué punto va
var caza := false
var solo_pega := false
var a := []                          # cámara: giro alto dist y fov
var b := []
var t0 := 0.0
var dur := 0.0
var foco_v := Vector3.ZERO
var foco_en: Node3D = null
var peso_foco := 0.0
var juego_cam := false
var amigos := {}
var van := {}
var gd := {}
var bichos := {}
var cuadros := 0
var _dijo := ""
var dedo: Dedo
var fija := []                       # cámara clavada: ojo y punto que mira, en medidas del puesto de la peluquería, y fov
var _otro: Resource = null
var paz := -1.0                      # hasta cuándo no ataca ningún bicho
var clavados := -1.0                 # hasta cuándo no se mueven de donde los puso "trae"
var pre := "maine_coon__"            # el comienzo del nombre de sus habilidades: sale de la raza del guion

class Ultimo extends Node:
	var de: Node
	func _process(d: float) -> void: de.al_final(d)

func _enter_tree() -> void:
	if OS.get_environment("RELOJ") != "":
		reloj = FileAccess.open(OS.get_environment("RELOJ"), FileAccess.READ_WRITE)
	g = JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("ESCENA")))
	seed(int(g.get("semilla", 5)))
	if g.has("modelo"):                                    # filmar con otro modelo (el de antes) sin tocar el juego: se hace pasar por el de verdad
		_otro = load(str(g["modelo"]))
		_otro.take_over_path("res://arte3d/vivos/gato_maine_coon/modelo.glb")

func _process(d: float) -> void:
	cuadros += 1
	total += d
	if reloj:
		reloj.seek(0)
		reloj.store_64(int(total * 1e6) + 1)
		reloj.flush()

func _ready() -> void:
	process_priority = -4000
	carpeta = OS.get_environment("FOTOS")
	if OS.get_environment("MUESTRAS") != "":
		for x in OS.get_environment("MUESTRAS").split(","): muestras.append(float(x))
	Red.sin_conexion = true
	Vivo.activo = g.get("vivo", true)
	Vivo.apagadas = []                                     # en la película sale el que pida el guion, aunque en el juego siga apagado
	var raza := str(g.get("raza", "gato_maine_coon"))
	var bando := "perros" if raza.begins_with("perro") else "gatos"
	var su_clase := str(g.get("clase", ""))               # su clase (clases.json), si no es la de siempre de su raza; se ve aunque en el juego esté apagada
	Vivo.clases_apagadas = []
	if not g.get("previa", false): Clases.prender_arbol("mastin_chaman")      # las habilidades propias del Chamán del Mastín, aunque en el juego sigan apagadas
	if g.has("porte"): Vivo.portes["gato_maine_coon"] = float(g.porte)
	Vivo.hembras = g.get("hembras", g.get("sexo", "macho") == "hembra")   # la Maine Coon hembra, solo si el guion la pide
	Red.nombre = "Rober"
	var pr := Progresion.nueva(raza, {"clase": su_clase} if su_clase != "" else {})
	pre = str(pr.arbol()["id"]) + "__"
	pr.nivel = int(g.get("nivel", 40))
	pr.puntos_habilidad = 60
	var k := 0
	for h in g.get("barra", []):
		pr.rangos[pre + h] = 1
		if k < pr.activas.size(): pr.activas[k] = pre + h
		k += 1
	var lu: Array = g.get("lugar", [543, 275])
	Red.personaje = {"bando": bando, "raza": g.get("raza", "gato_maine_coon"), "sexo": g.get("sexo", "macho"), "ojos": int(g.get("ojos", 0)), "boca": int(g.get("boca", 0)), "tonos": g.get("tonos", []), "nivel": pr.nivel, "x": lu[0] + 0.5, "z": lu[1] + 0.5, "progreso": pr.a_diccionario(), "oro": int(g.get("oro", 0))}
	w = load("res://juego3d/escenas/principal3d.tscn").instantiate()
	get_tree().root.add_child.call_deferred(w)
	await get_tree().process_frame
	await get_tree().process_frame
	get_tree().current_scene = w
	j = w.get_node("Jugador3D")
	cam = j.camara
	AudioServer.set_bus_mute(AudioServer.get_bus_index("Musica"), true)
	var bots = w.get_node_or_null("Bots")
	if bots: bots.queue_free()
	var ci = w.get_node_or_null("CicloDiaNoche")
	if ci: ci._fase_fija = float(g.get("hora", 0.33))
	for q in w.find_children("Clima", "", true, false):    # el tiempo cambia cada 4 minutos de reloj: que sea el mismo en toda la película
		q.set_process(false)
		q.lluvia.emitting = false
		q.nieve.emitting = false
		q.ciclo.nubosidad = float(g.get("nubes", 0.42))
		q.ciclo.neblina = 0.12
	j.poner_equipo(ropa(str(g.get("ropa", "S"))))
	for h in g.get("pasivas", []):                         # sin contar los puntos que pide el árbol: ya está cargado
		Red.progreso.rangos[pre + h] = 1
		Red.progreso.pasivas.append(pre + h)
	for c in w.get_children():
		if c.has_method("_aplicar") and c.get("nivel_inicial") != null:
			c._aplicar(int(g.get("calidad", 0)))
			c.set_process(false)
	ms = w.get_node_or_null("Monstruos")
	if ms:                                                 # solo los que ponga el guion
		ms._puntos.clear()
		ms._sectores.clear()
		for m in ms._vivos.values():
			if is_instance_valid(m): m.queue_free()
		ms._vivos.clear()
	for c in w.find_children("*", "CanvasLayer", true, false):
		if not g.get("hud", false) and not str(c.name) in g.get("muestra", []): c.visible = false      # muestra: ["Aventura"] deja a la vista el botón de hablar
	if "Aventura" in g.get("muestra", []):                 # solo el botón: ni la guía ni el evento
		w.aventura.guia.modulate.a = 0.0
		w.aventura.reto.modulate.a = 0.0
	if g.has("dist"): cam.dist_detras = float(g.dist)
	if g.get("hud", false):
		if g.has("barra"):
			for q in 4: Red.progreso.activas[q] = pre + str(g.barra[q])
			for q in g.barra: Red.progreso.rangos[pre + str(q)] = 1
			Red.progreso.cambio.emit()
		if g.get("lista", false):
			for q in w.find_children("*", "Control", true, false):
				if (q as Control).is_visible_in_tree() and (q as Control).size.x > 60 and str(q.get_path()).count("/") < 9: print(q.get_path(), " ", (q as Control).get_global_rect())
	get_viewport().msaa_3d = int(g.get("msaa", 1)) as Viewport.MSAA
	libre = Camera3D.new()
	libre.far = 260.0
	w.add_child(libre)
	var u := Ultimo.new()
	u.de = self
	u.process_priority = 4000
	w.add_child(u)
	origen = j.global_position
	j._angulo = deg_to_rad(float(g.get("mira", 0.0)))
	j.modelo.rotation.y = j._angulo
	cam.mirar_giro = j._angulo + PI + deg_to_rad(float(g.get("cam", 0.0)))
	cam.mirar_incl = float(g.get("incl", -9.0))
	j.vida = float(j.vida_max())
	for x in g.get("esconde", []):
		for q in get_tree().root.find_children(x, "", true, false):
			if q is CanvasItem: (q as CanvasItem).modulate.a = 0.0
			else:
				for h in q.get_children():
					if h is CanvasItem: (h as CanvasItem).modulate.a = 0.0
	for c in g.get("antes", []): _haz(c)
	get_viewport().disable_3d = true                       # mientras se acomoda no se dibuja: es lo que más tarda
	await _seg(float(g.get("espera", 1.2)) - 0.1)
	get_viewport().disable_3d = false
	await _seg(0.1)
	origen = j.global_position
	foco_v = j.global_position
	if g.has("lugares"):                                   # buscar dónde filmar
		var i := 0
		for l in g.lugares:
			j.colocar(w.mundo.centro_celda(Vector2i(int(l[0]), int(l[1]))))
			j.reset_physics_interpolation()
			await _seg(1.3)
			foco_v = j.global_position
			for gi in l[2]:
				b = [gi, 12, float(g.get("lejos", 4.6)), 1.0, 45]
				a = b
				t = 0.0
				_camara(0.0)
				t = -1.0
				await RenderingServer.frame_post_draw
				get_viewport().get_texture().get_image().save_jpg("%s/%02d_%d_%d_%d.jpg" % [carpeta, i, int(l[0]), int(l[1]), int(gi)], 0.9)
				i += 1
		get_tree().quit()
		return
	cosas = g.get("cosas", []).duplicate(true)
	cosas.sort_custom(func(p, q): return float(p[0]) < float(q[0]))
	var toques := cosas.filter(func(c): return str(c[1]) == "toca")
	if not toques.is_empty():
		cosas = cosas.filter(func(c): return str(c[1]) != "toca")
		var arriba := CanvasLayer.new()
		arriba.layer = 100
		add_child(arriba)
		dedo = Dedo.new()
		for c in toques:
			dedo.cola.append([c[0], _donde.bind(c)])
		arriba.add_child(dedo)
	j.vida = float(j.vida_max())
	if OS.get_environment("CLAQUETA") != "":               # un cuadro magenta: ahí empieza la escena
		var cl := CanvasLayer.new()
		cl.layer = 128
		var r := ColorRect.new()
		r.color = Color(1, 0, 1)
		r.set_anchors_preset(Control.PRESET_FULL_RECT)
		cl.add_child(r)
		add_child(cl)
		await get_tree().process_frame
		cl.queue_free()
	t = 0.0
	print("EMPIEZA %d" % Engine.get_frames_drawn())

func _seg(s: float) -> void:
	var h := total + s
	while total < h: await get_tree().process_frame

## El último en cada cuadro: órdenes, cámara y fotos.
func al_final(d: float) -> void:
	if t < 0.0: return
	t += d
	while not cosas.is_empty() and float(cosas[0][0]) <= t: _haz(cosas.pop_front())
	if g.get("log", false) and j.vivo != null and j.vivo._clip != _dijo:
		_dijo = j.vivo._clip
		print("%.2f %s  pelea %.1f  pendientes %s" % [t, _dijo, j.vivo._pelea_hasta - j.vivo._reloj, str(j.vivo._pendientes)])
	_calmar()
	_mandar()
	_amigos(d)
	_camara(d)
	if dedo != null: dedo.paso(t, d)
	if not muestras.is_empty() and float(muestras[0]) <= t:
		var m: float = muestras.pop_front()
		_foto.call_deferred(m)
	if t >= float(g.get("dura", 5.0)):
		print("TERMINA %d" % Engine.get_frames_drawn())
		t = -9999.0
		get_tree().quit()

func _foto(m: float) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_jpg("%s/%s_%05.2f.jpg" % [carpeta, g.get("nombre", "x"), m], 0.93)

func _cerca() -> Node3D:
	var m: Node3D = null
	var dd := 99.0
	for o in get_tree().get_nodes_in_group("objetivo_combate"):
		if o is Node3D and o.get("ko") != true and (o.get("vida") == null or float(o.vida) > 0.0) and o.is_visible_in_tree():
			var x: float = o.global_position.distance_to(j.global_position)
			if x < dd:
				dd = x
				m = o
	return m

## Los bichos esperan su turno: sin golpes (paz) o sin moverse (clavados).
func _calmar() -> void:
	for k in bichos:
		var m = bichos[k]
		if not is_instance_valid(m): continue
		if t < paz:
			m._enfriamiento = maxf(m._enfriamiento, paz - t)
			if m._t_telegr >= 0.0: m._terminar_telegr()
		if not m.has_meta("v"):
			m.datos = m.datos.duplicate()                  # los datos son de todos los de su clase
			m.set_meta("v", float(m.datos["velocidad"]))
		m.datos["velocidad"] = 0.0 if t < clavados else float(m.get_meta("v"))

func _mandar() -> void:
	var v := rumbo
	if meta != null:
		var f: Vector3 = meta - j.global_position
		v = Vector2(f.x, f.z)
		if v.length() < 0.15:
			meta = null
			v = Vector2.ZERO
		else: v = v.normalized()
	if caza or solo_pega:
		var o := _cerca()
		if o != null:
			var f := o.global_position - j.global_position
			var l := Vector2(f.x, f.z).length()
			if caza:
				v = Vector2.ZERO if l < 1.45 + float(o.get("radio") if o.get("radio") != null else 0.3) * 0.6 else Vector2(f.x, f.z).normalized()
			if l < maxf(2.4, j.alcance_ataque()): j.atacar()        # el que pega de lejos no espera a tenerlo al lado
	# del mundo a lo que entiende el joystick (relativo a la cámara del juego)
	var der := cam.global_basis.x
	var aba := cam.global_basis.z
	var x := Vector2(der.x, der.z).normalized()
	var y := Vector2(aba.x, aba.z).normalized()
	j.entrada = Vector2(v.dot(x), v.dot(y)) if not j.ko else Vector2.ZERO

func _amigos(d: float) -> void:
	for k in amigos:
		var r = amigos[k]
		if not is_instance_valid(r): continue
		var v: Vector2 = van.get(k, Vector2.ZERO)
		var p: Vector3 = r.get_meta("p") + Vector3(v.x, 0, v.y) * d
		p.y = w.mundo.centro_celda(Vector2i(floori(p.x), floori(p.z))).y
		r.set_meta("p", p)
		var an: float = r.get_meta("a")
		if v.length() > 0.1: an = atan2(v.x, v.y)
		r.set_meta("a", an)
		var e := {"x": p.x, "y": p.y, "z": p.z, "a": an, "ko": bool(r.get_meta("ko", false)), "m": v.length() > 0.1, "vida": float(r.get_meta("vida", 100.0)), "vm": 100, "g": int(gd.get(k, 0)), "gd": 0.8, "eq": r.get_meta("eq"), "clase": r.get_meta("clase", "")}
		e.merge(r.cara)
		r.actualizar(e)

## Dónde está lo que hay que tocar: ["toca", "hablar"] el botón de aventura.gd · ["toca", "pestana", i] · ["toca", "op", k] · ["toca", "pagar"] en la peluquería.
func _donde(c: Array) -> Vector2:
	var p = w.get_node("Peluqueria")._pantalla
	var q: Control = null
	match str(c[2]):
		"hablar": q = w.aventura.interactuar
		"pestana": q = p._botones[int(c[3])]
		"op": q = p._grilla.get_child(int(c[3]))
		"pagar": q = p._boton_si
	return q.get_global_rect().get_center() + Vector2(q.size.x * 0.12, q.size.y * 0.16)

func _camara(d: float) -> void:
	if not fija.is_empty():
		var p: Node3D = w.get_node("Peluqueria")._puesto
		var kf := 1.0 if dur <= 0.0 else clampf((t - t0) / dur, 0.0, 1.0)
		kf = kf * kf * (3.0 - 2.0 * kf)
		var v := []
		for i in 7: v.append(lerpf(float(fija[0][i]), float(fija[1][i]), kf))
		libre.fov = v[6]
		libre.global_position = p.to_global(Vector3(v[0], v[1], v[2]))
		libre.look_at(p.to_global(Vector3(v[3], v[4], v[5])))
		if not libre.current: libre.make_current()
		cam.global_position = libre.global_position        # el juego lo hace mirar a su cámara: que sea esta
		return
	var f: Vector3 = j.global_position
	if foco_en != null and is_instance_valid(foco_en): f = f.lerp(foco_en.global_position, peso_foco)
	foco_v = foco_v.lerp(f, 1.0 - exp(-float(g.get("sigue", 9.0)) * d))
	if juego_cam:
		if not cam.current: cam.make_current()
		return
	if b.is_empty(): return
	var k := 1.0 if dur <= 0.0 else clampf((t - t0) / dur, 0.0, 1.0)
	k = k * k * (3.0 - 2.0 * k)
	var o := []
	for i in 5: o.append(lerpf(float(a[i]), float(b[i]), k))
	var gi := deg_to_rad(o[0])
	var al := deg_to_rad(o[1])
	var c := foco_v + Vector3(0, o[3], 0)
	libre.fov = o[4]
	libre.position = c + Vector3(sin(gi) * cos(al), sin(al), cos(gi) * cos(al)) * o[2]
	libre.look_at(c)
	if b.size() > 5: libre.translate_object_local(Vector3(lerpf(float(a[5]) if a.size() > 5 else 0.0, float(b[5]), k), 0, 0))
	if not libre.current: libre.make_current()

static func ropa(tx: String) -> Dictionary:
	var L := {"N": "normal", "S": "superior", "E": "epico", "L": "legendario"}
	var r := {}
	for i in 5:
		var l := tx[0] if tx.length() == 1 else tx[i]
		if L.has(l): r[Vivo.RANURAS[i]] = L[l]
	return r

func _bicho(c: Array) -> void:
	var idx: int = ms._puntos.size()
	ms._puntos.append({"tipo": str(c[3]), "x": origen.x + float(c[4]), "z": origen.z + float(c[5])})
	ms._aparecer(idx)
	var m: Node3D = ms._vivos[idx]
	bichos[str(c[2])] = m
	if c.size() > 6:
		if c[6].has("vida"):
			m.vida = float(m.vida) * float(c[6].vida)
			m.vida_max = maxf(m.vida_max, m.vida)         # más de 1 = más aguantador: el marco del objetivo no puede decir 219 de 190
		if c[6].has("quieto"): m.set("velocidad", 0.0)

func _haz(c: Array) -> void:
	match str(c[1]):
		"ve":                                              # rumbo en grados (0 = +Z) o nada para frenar
			meta = null
			rumbo = Vector2.ZERO if c.size() < 3 else Vector2(sin(deg_to_rad(float(c[2]))), cos(deg_to_rad(float(c[2]))))
		"a": meta = origen + Vector3(float(c[2]), 0, float(c[3]))
		"mira":
			j._angulo = deg_to_rad(float(c[2]))
			j.modelo.rotation.y = j._angulo
		"cine":                                            # giro alto dist y fov dura [corre]
			var nueva := [c[2], c[3], c[4], c[5], c[6]]
			if c.size() > 8: nueva.append(c[8])
			fija = []
			dur = float(c[7]) if c.size() > 7 else 0.0
			a = b if not b.is_empty() and dur > 0.0 else nueva
			b = nueva
			t0 = t
			juego_cam = false
			if dur <= 0.0: foco_v = j.global_position
		"cineR":                                           # lo mismo, con el giro contado desde hacia dónde mira él
			var otra := c.duplicate()
			otra[1] = "cine"
			otra[2] = float(c[2]) + rad_to_deg(j._angulo)
			if not b.is_empty() and otra.size() > 7 and float(otra[7]) > 0.0:
				while float(otra[2]) - float(b[0]) > 180.0: otra[2] -= 360.0
				while float(otra[2]) - float(b[0]) < -180.0: otra[2] += 360.0
			_haz(otra)
		"encara":
			var o = bichos.get(str(c[2])) if c.size() > 2 else _cerca()
			if is_instance_valid(o):
				var f: Vector3 = o.global_position - j.global_position
				j._angulo = atan2(f.x, f.z)
				j.modelo.rotation.y = j._angulo
		"lleva":                                           # lo pone en un punto (respecto de donde empezó)
			j.colocar(w.mundo.centro_celda(Vector2i(floori(origen.x + float(c[2])), floori(origen.z + float(c[3])))))
			foco_v = j.global_position
		"trae":                                            # pone un bicho delante de él: [distancia, a cuántos grados]
			var m = bichos.get(str(c[2]))
			if is_instance_valid(m):
				var an: float = j._angulo + deg_to_rad(float(c[4]))
				var p: Vector3 = j.global_position + Vector3(sin(an), 0, cos(an)) * float(c[3])
				p.y = w.mundo.centro_celda(Vector2i(floori(p.x), floori(p.z))).y
				m.global_position = p
		"paz": paz = t + float(c[2])                       # nadie ataca en esos segundos
		"limpia":                                          # se acaba lo que siga dando vueltas alrededor de él (las lajas, la cordillera)
			for h in j.get_children():
				if h is Kit.Animado: h.queue_free()
			if j.has_meta("cordada") and is_instance_valid(j.get_meta("cordada")): j.get_meta("cordada").queue_free()
			for h in w.get_children():                       # y lo que quedó plantado en el suelo (el tótem, el bosque, la nube)
				if h is Kit.Animado: h.queue_free()
		"clavados": clavados = t + float(c[2])             # ni se mueve de donde está
		"saca":
			if is_instance_valid(bichos.get(str(c[2]))): bichos[str(c[2])].queue_free()
		"juego": juego_cam = true
		"giracam":
			var tw := create_tween().set_trans(Tween.TRANS_SINE)
			tw.tween_property(cam, "mirar_giro", cam.mirar_giro + deg_to_rad(float(c[2])), float(c[3]))
		"foco":
			foco_en = bichos.get(str(c[2]), amigos.get(str(c[2])))
			peso_foco = float(c[3]) if c.size() > 3 else 0.0
		"salta": j.saltar()
		"pega": j.atacar()
		"caza": caza = bool(c[2])
		"pegando": solo_pega = bool(c[2])
		"hab":
			var id := pre + str(c[2])
			j.lanzador.ejecutar(j, id, Red.progreso.habilidad(id)["mecanica"], false)
		"boton": j.lanzador.lanzar_slot(int(c[2]))       # como si tocara ese botón: con su maná, su espera y lo que diga si no se puede
		"gesto": j.vivo.habilidad(pre + str(c[2]))   # solo el movimiento, sin las luces de la habilidad
		"caras": j.lanzador.chaman = {"caras": int(c[2])}      # el Chamán del Mastín: con cuántas caras encendidas empieza
		"guarda_totem": load("res://juego3d/habilidades/chaman.gd").deja(j)
		"previa": load("res://herramientas/mastin_tibetano_pelicula/previa_chaman.gd").haz(self, c)      # algo que todavía no está en el juego: cómo sería
		"carga":                                            # empieza a cargar una habilidad de las que se cargan: [cuál, cuántos segundos]
			var ic := pre + str(c[2])
			j.lanzador.mostrar_carga(j, ic, Red.progreso.habilidad(ic)["mecanica"], float(c[3]))
		"amigo_ko": amigos[str(c[2])].set_meta("ko", bool(c[3]))
		"emo": j.vivo.emocion(str(c[2]))
		"siente": j.vivo.siente(str(c[2]), c.size() > 3 and c[3])
		"calma":
			j.vivo._pelea_hasta = -1.0
			j.vivo._pendientes.clear()
		"proxima": j.vivo._proxima = j.vivo._quieto + float(c[2])
		"quieto": j.vivo._quieto = float(c[2])
		"duele": j.recibir_danio(int(float(c[2]) * j.vida_max()))
		"vida":
			j.vida = float(c[2]) * j.vida_max()
			j.vivo._vida_antes = -1.0
		"ko": j.poner_ko(true)
		"levanta":
			j.poner_ko(false)
			j.vida = float(j.vida_max())
		"ropa": j.poner_equipo(ropa(str(c[2])))
		"cara":
			j.cara = {"ojos": int(c[2]), "boca": int(c[3]), "tonos": j.cara.get("tonos", [])}
			j.vivo.cara = j.cara
		"tonos":                                           # pelaje rayas modelo ojos [patas nariz marcas melena]: se los cambia en vivo, con su destello
			var son := Red.Razas.tonos_de(c.slice(2))
			var arma: bool = son.slice(6) != Red.Razas.tonos_de(j.cara.get("tonos")).slice(6)       # cicatriz, oreja y trenzas son otras mallas: hay que armarlo de nuevo
			j.cara["tonos"] = son
			if arma: j.poner_cara(j.cara)
			j.vivo.pintar(son, true)
		"fija":                                            # cámara clavada frente a la peluquería: [ojo xyz, mira xyz, fov] y, si se mueve, hasta dónde y cuánto demora
			fija = [c[2], c[3] if c.size() > 3 else c[2]]
			dur = float(c[4]) if c.size() > 4 else 0.0
			t0 = t
			juego_cam = false
		"rulo": w.get_node("Peluqueria")._vivo.emocion(str(c[2]))
		"saluda": w.get_node("Peluqueria")._saludo = -999.0 if c[2] else 1e6     # si saluda o no al que se acerca
		"sin_hud":
			w.aventura.capa.modulate.a = 0.0
			if dedo != null: dedo.visible = false
		"puesto": w.get_node("Peluqueria")._anima.seek(float(c[2]), true)      # en qué segundo de su vida va el gato gigante (a los 12 espía)
		"estado": Estados.de(j).aplicar(str(c[2]), float(c[3]), float(c[4]) if c.size() > 4 else 0.0)
		"monta": j.montar(str(c[2]))
		"baja": j.desmontar()
		"nivel": Red.progreso.sumar_exp(Red.progreso.exp_para_subir())
		"bicho": _bicho(c)
		"mata": if is_instance_valid(bichos.get(str(c[2]))): bichos[str(c[2])].recibir_golpe(999999)
		"amigo":                                           # nombre raza sexo ropa dx dz mira [viejo] [tonos] [clase]
			var antes := Vivo.activo
			if c.size() > 9 and c[9]: Vivo.activo = false
			var r := Remoto.new()
			w.add_child(r)
			var p := origen + Vector3(float(c[6]), 0, float(c[7]))
			p.y = w.mundo.centro_celda(Vector2i(floori(p.x), floori(p.z))).y
			r.iniciar({"id": str(c[2]), "nombre": str(c[2]), "raza": str(c[3]), "sexo": str(c[4]), "bando": "perros" if str(c[3]).begins_with("perro") else "gatos", "nivel": 30, "x": p.x, "y": p.y, "z": p.z, "a": deg_to_rad(float(c[8])), "vida": 100, "vm": 100, "eq": ropa(str(c[5])), "g": 0, "tonos": c[10] if c.size() > 10 else [], "clase": str(c[11]) if c.size() > 11 else ""}, "perros" if str(g.get("raza", "")).begins_with("perro") else "gatos", w.hud.get_node("Raiz"))
			r.set_meta("p", p)
			r.set_meta("a", deg_to_rad(float(c[8])))
			r.set_meta("eq", ropa(str(c[5])))
			amigos[str(c[2])] = r
			var e := {"x": p.x, "y": p.y, "z": p.z, "a": deg_to_rad(float(c[8])), "m": false, "vida": 100, "vm": 100, "g": 0, "gd": 0.8, "eq": ropa(str(c[5])), "clase": str(c[11]) if c.size() > 11 else ""}
			r.set_meta("clase", e["clase"])
			e.merge(r.cara)
			r.actualizar(e)
			Vivo.activo = antes
		"amigo_pon":                                       # nombre distancia grados [mira]: lo pone alrededor de él, contando desde hacia dónde mira; mira igual que él, más esos grados
			var am = amigos[str(c[2])]
			var ha: float = j._angulo + deg_to_rad(float(c[4]))
			am.set_meta("p", j.global_position + Vector3(sin(ha), 0, cos(ha)) * float(c[3]))
			am.set_meta("a", j._angulo + deg_to_rad(float(c[5]) if c.size() > 5 else 0.0))
		"amigo_vida": amigos[str(c[2])].set_meta("vida", float(c[3]) * 100.0)
		"tiron": VerPaladin.tiron(j, amigos[str(c[2])])       # como cuando le pegan a uno atado por la Cordada
		"bloquea": VerPaladin.bloquea(w, j, bichos[str(c[2])], c.size() > 3 and c[3])      # un golpe que paró la tranca (o, con true, el Refugio)
		"devuelve":                                        # el Aldabazo le devuelve el golpe a ese bicho
			VerPaladin.devuelve(w, j, bichos[str(c[2])])
			bichos[str(c[2])].recibir_golpe(int(c[3]))
		"amigo_ve": van[str(c[2])] = Vector2.ZERO if c.size() < 5 else Vector2(sin(deg_to_rad(float(c[3]))), cos(deg_to_rad(float(c[3])))) * float(c[4])
		"amigo_emo": amigos[str(c[2])].vivo.emocion(str(c[3]))
		"amigo_mira": amigos[str(c[2])].set_meta("a", deg_to_rad(float(c[3])))
		"amigo_pega": gd[str(c[2])] = int(gd.get(str(c[2]), 0)) + 1
		"amigo_hab": j.lanzador.ejecutar(amigos[str(c[2])], pre + str(c[3]), Red.progreso.habilidad(pre + str(c[3]))["mecanica"], true)
		"hora": w.get_node("CicloDiaNoche")._fase_fija = float(c[2])
