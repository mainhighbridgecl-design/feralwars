extends Node3D
## Ataques a distancia de los monstruos de hielo del Glaciar (fichas aprobadas, dic 2026). Va de hijo del monstruo
## (monstruo3d.gd lo crea si sus datos traen "distancia") y le pregunta como al especial: intentar() / ocupado().
##   caramb   Carámbalo        3 carámbanos seguidos en línea recta (se pueden esquivar de lado)
##   llama    Espectro Helado  llama de almas lenta que persigue un poco; congela un instante
##   fila     Errante Glacial  golpea el suelo y una fila de puntas avanza hacia el jugador (salirse de la fila)
##   tela     Cristarácnido    escupe telaraña de escarcha: deja enredado 1 s
##   penasco  Gólem de Glaciar tira un peñasco en arco; un círculo en el suelo marca dónde cae
##   rayo     Vigía Sin Rostro rayo de luz fría por la rendija; antes se marca la línea en el suelo
## Los que son de distancia "pura" (Carámbalo, Espectro) además se mantienen lejos (retirada()).
## Todo el daño va al jugador local, como el golpe cuerpo a cuerpo (las réplicas no atacan).
## El cuerpo (cuerpo_hielo.gd) lee `progreso` (0..1 del lanzamiento, < 0 apagado) y `disparo` para posar.

const Estados := preload("res://juego3d/habilidades/estados.gd")
const Son := preload("res://juego3d/audio/son.gd")

## tipo: [carga s, total s, color]
const TIEMPOS := {
	"caramb": [0.6, 1.25, Color(0.55, 0.92, 1.0)],
	"llama": [0.8, 1.2, Color(0.45, 1.0, 0.95)],
	"fila": [0.7, 1.3, Color(0.5, 0.85, 1.0)],
	"tela": [0.6, 1.0, Color(0.85, 0.95, 1.0)],
	"penasco": [1.0, 1.6, Color(0.7, 0.85, 1.0)],
	"rayo": [1.1, 1.6, Color(0.6, 0.95, 1.0)],
}

var m: Node3D = null
var tipo := ""
var alcance := 7.0
var minimo := 2.0
var lejos := 0.0                  # > 0: distancia "pura", se queda a esta distancia
var cada := 4.0
var mult := 1.0
var progreso := -1.0
var disparo := false              # true en el cuadro en que sale el tiro
var _t := -1.0
var _enfriar := 1.5
var _carga := 0.6
var _total := 1.2
var _color := Color(0.6, 0.9, 1.0)
var _salidos := 0
var _blanco := Vector3.ZERO       # dónde apunta (fijado al cargar)
var _dir := Vector3.FORWARD
var _aviso: MeshInstance3D = null
var _calidad := 1


func preparar(monstruo: Node3D, d: Dictionary, calidad: int) -> void:
	m = monstruo
	tipo = str(d.get("tipo", ""))
	alcance = float(d.get("alcance", 7.0))
	minimo = float(d.get("minimo", 2.0))
	lejos = float(d.get("lejos", 0.0))
	cada = float(d.get("cada", 4.0))
	mult = float(d.get("mult", 1.0))
	_calidad = calidad
	var t: Array = TIEMPOS.get(tipo, [0.6, 1.2, Color(0.6, 0.9, 1.0)])
	_carga = float(t[0])
	_total = float(t[1])
	_color = t[2]
	_enfriar = randf_range(0.8, cada * 0.6)
	name = "TiroHielo"


func poner_calidad(n: int) -> void:
	_calidad = n


func ocupado() -> bool:
	return _t >= 0.0


## Lo llama monstruo3d en la caza (como el especial). true = empezó a lanzar.
func intentar(dist: float) -> bool:
	if _t >= 0.0 or _enfriar > 0.0 or dist < minimo or dist > alcance:
		return false
	var j := _jugador()
	if j == null:
		return false
	if m.get("puede_atacar_estados") == false:
		return false
	_t = 0.0
	_salidos = 0
	_blanco = j.global_position
	_dir = _plano(_blanco - m.global_position)
	if _dir.length_squared() < 0.001:
		_dir = Vector3.FORWARD
	_dir = _dir.normalized()
	m.call("_mirar", _dir)
	_poner_aviso()
	Son.ef("hab_cargar" if tipo in ["penasco", "rayo", "fila"] else "hab_hielo", m.global_position, -6.0, 1.1)
	return true


## Para los de distancia pura: adónde retroceder si el jugador está muy cerca (Vector3.ZERO = no retrocede).
func retirada(dist: float) -> Vector3:
	if lejos <= 0.0 or dist >= lejos:
		return Vector3.ZERO
	var j := _jugador()
	if j == null:
		return Vector3.ZERO
	var fuera := _plano(m.global_position - j.global_position)
	if fuera.length_squared() < 0.001:
		fuera = Vector3.BACK
	return m.global_position + fuera.normalized() * 2.0


## true si está a buena distancia para disparar y debe quedarse quieto esperando.
func en_puesto(dist: float) -> bool:
	return lejos > 0.0 and dist >= lejos and dist <= alcance


func _process(delta: float) -> void:
	disparo = false
	if m == null or not is_instance_valid(m):
		return
	_enfriar = maxf(0.0, _enfriar - delta)
	if _t < 0.0:
		progreso = -1.0
		return
	if str(m.get("_estado")) == "ko":
		_terminar()
		return
	_t += delta
	progreso = clampf(_t / _total, 0.0, 1.0)
	var j := _jugador()
	# mientras carga sigue al jugador con la mirada (el rayo y la fila se fijan a los 2/3 de la carga)
	if j != null and _t < _carga * (0.66 if tipo in ["rayo", "fila"] else 1.0) and tipo != "penasco":
		_blanco = j.global_position
		var d := _plano(_blanco - m.global_position)
		if d.length_squared() > 0.001:
			_dir = d.normalized()
	m.call("_mirar", _dir)
	_actualizar_aviso()
	match tipo:
		"caramb":
			for k in 3:
				if _salidos == k and _t >= _carga + float(k) * 0.2:
					_salidos += 1
					disparo = true
					if j != null:
						_dir = _plano(j.global_position - m.global_position).normalized()
					_lanzar_recto(0.55, 11.0, 0.55, "", 0.0)
		"tela":
			if _salidos == 0 and _t >= _carga:
				_salidos = 1
				disparo = true
				_lanzar_recto(0.6, 9.0, 0.7, "enredado", 1.0)
		"llama":
			if _salidos == 0 and _t >= _carga:
				_salidos = 1
				disparo = true
				_lanzar_llama()
		"fila":
			if _salidos == 0 and _t >= _carga:
				_salidos = 1
				disparo = true
				_lanzar_fila()
		"penasco":
			if _salidos == 0 and _t >= _carga:
				_salidos = 1
				disparo = true
				_lanzar_penasco()
		"rayo":
			if _salidos == 0 and _t >= _carga:
				_salidos = 1
				disparo = true
				_lanzar_rayo()
	if _t >= _total:
		_terminar()


func _terminar() -> void:
	_t = -1.0
	progreso = -1.0
	_enfriar = cada
	_quitar_aviso()


func _exit_tree() -> void:
	_quitar_aviso()


# ------------------------------------------------------------------ ayudas

func _jugador() -> Node3D:
	var j: Node3D = m.get("jugador")
	if j == null or not is_instance_valid(j) or j.get("ko") == true or j.get("invisible") == true:
		return null
	return j


func _plano(v: Vector3) -> Vector3:
	return Vector3(v.x, 0.0, v.z)


func _danio(factor: float) -> int:
	var base := float(m.get("datos").get("ataque", 10))
	return int(round(randf_range(base * 0.85, base * 1.15) * factor * mult * float(m.get("mult_danio_estados"))))


## Daña al jugador local (si no esquivó) y aplica el estado.
func _pegar(factor: float, estado: String, s: float, valor: float, desde: Vector3) -> void:
	var j := _jugador()
	if j == null or m.get("replica") == true:
		return
	var fallo := float(m.get("fallo_estados"))
	if fallo > 0.0 and randf() < fallo:
		return
	var danio := _danio(factor)
	if j.has_method("recibir_danio"):
		j.call("recibir_danio", danio, m)
		var gen: int = int(m.get("generacion"))
		if gen >= 0:
			var red := m.get_node_or_null("/root/Red")
			if red != null and red.has_method("danio_fauna"):
				red.call("danio_fauna", int(m.get("indice_red")), gen, danio)
	if estado != "":
		var e := Estados.de(j)
		if e != null:
			e.aplicar(estado, s, valor, desde, m)


func _padre() -> Node:
	return m.get_parent()


func _altura() -> float:
	return float(m.get("datos").get("alto", 1.0))


static var _mats := {}

func _mat(c: Color, brillo: float, alfa := 1.0) -> StandardMaterial3D:
	var clave := "%s_%.2f_%.2f" % [c.to_html(), brillo, alfa]
	if _mats.has(clave):
		return _mats[clave]
	var mt := StandardMaterial3D.new()
	mt.albedo_color = Color(c, alfa)
	if alfa < 1.0:
		mt.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mt.emission_enabled = true
	mt.emission = c
	mt.emission_energy_multiplier = brillo
	mt.roughness = 0.1
	mt.cull_mode = BaseMaterial3D.CULL_DISABLED
	_mats[clave] = mt
	return mt


func _estallido(donde: Vector3, tam: float, cantidad: int) -> void:
	var p := CPUParticles3D.new()
	var b := BoxMesh.new()
	var s := clampf(tam * 0.1, 0.05, 0.2)
	b.size = Vector3(s, s, s)
	b.material = _mat(_color, 1.2)
	p.mesh = b
	p.amount = maxi(4, cantidad)
	p.lifetime = 0.8
	p.one_shot = true
	p.explosiveness = 0.95
	p.local_coords = false
	p.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
	p.emission_sphere_radius = tam * 0.3
	p.direction = Vector3.UP
	p.spread = 80.0
	p.initial_velocity_min = 1.5 + tam
	p.initial_velocity_max = 3.0 + tam * 1.5
	p.gravity = Vector3(0, -9.0, 0)
	p.angular_velocity_min = -400.0
	p.angular_velocity_max = 400.0
	_padre().add_child(p)
	p.global_position = donde
	p.emitting = true
	p.get_tree().create_timer(1.1).timeout.connect(p.queue_free)


# ------------------------------------------------------------------ aviso en el suelo

func _poner_aviso() -> void:
	_quitar_aviso()
	if tipo in ["caramb", "tela", "llama"]:
		return                                            # proyectiles que se ven venir: sin marca
	_aviso = MeshInstance3D.new()
	_aviso.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var col := Color(1.0, 0.35, 0.3) if tipo != "rayo" else Color(0.55, 0.95, 1.0)
	if tipo == "penasco":
		var c := CylinderMesh.new()
		c.top_radius = 1.6
		c.bottom_radius = 1.6
		c.height = 0.04
		c.radial_segments = 32
		c.material = _mat(col, 1.5, 0.4)
		_aviso.mesh = c
	else:
		var b := BoxMesh.new()
		var largo := 6.5 if tipo == "fila" else 10.0
		b.size = Vector3(1.2 if tipo == "rayo" else 1.0, 0.04, largo)
		b.material = _mat(col, 1.5, 0.35)
		_aviso.mesh = b
	_padre().add_child(_aviso)
	_actualizar_aviso()


func _actualizar_aviso() -> void:
	if _aviso == null or not is_instance_valid(_aviso):
		return
	var y := m.global_position.y + 0.06
	if tipo == "penasco":
		_aviso.global_position = Vector3(_blanco.x, y, _blanco.z)
		var k := clampf(_t / _carga, 0.0, 1.0)
		_aviso.scale = Vector3(0.3 + 0.7 * k, 1.0, 0.3 + 0.7 * k)
		_aviso.visible = _t < _carga + 0.9
	else:
		var largo := 6.5 if tipo == "fila" else 10.0
		_aviso.global_position = Vector3(m.global_position.x, y, m.global_position.z) + _dir * (largo * 0.5 + 0.6)
		_aviso.rotation = Vector3(0.0, atan2(_dir.x, _dir.z), 0.0)
		var k := clampf(_t / _carga, 0.0, 1.0)
		_aviso.scale = Vector3(1.0, 1.0, 0.25 + 0.75 * k)
		_aviso.visible = _t < _carga + 0.05
		if tipo == "rayo" and _t > _carga * 0.66:              # ya fijado: parpadea
			_aviso.visible = _aviso.visible and fmod(_t * 10.0, 1.0) < 0.6


func _quitar_aviso() -> void:
	if _aviso != null and is_instance_valid(_aviso):
		_aviso.queue_free()
	_aviso = null


# ------------------------------------------------------------------ cada ataque

## Proyectil recto (carámbano o telaraña). Avanza solo, revisa si toca al jugador y se quiebra.
func _lanzar_recto(factor: float, vel: float, r_toque: float, estado: String, s: float) -> void:
	var nodo := Node3D.new()
	var malla := MeshInstance3D.new()
	if tipo == "tela":
		var e := SphereMesh.new()
		e.radius = 0.28
		e.height = 0.56
		e.radial_segments = 8
		e.rings = 4
		e.material = _mat(Color(0.9, 0.97, 1.0), 0.9)
		malla.mesh = e
	else:
		var c := CylinderMesh.new()
		c.top_radius = 0.0
		c.bottom_radius = 0.13
		c.height = 0.75
		c.radial_segments = 5
		c.material = _mat(Color(0.6, 0.93, 1.0), 1.4, 0.9)
		malla.mesh = c
		malla.rotation.x = PI * 0.5                           # la punta hacia adelante (+Z)
	malla.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	nodo.add_child(malla)
	_padre().add_child(nodo)
	var sale := m.global_position + Vector3.UP * _altura() * 0.55 + _dir * float(m.get("radio")) * 0.8
	nodo.global_position = sale
	nodo.look_at(sale + _dir, Vector3.UP, true)
	if _calidad < 2:
		var rastro := CPUParticles3D.new()
		var b := BoxMesh.new()
		b.size = Vector3(0.06, 0.06, 0.06)
		b.material = _mat(_color, 1.0)
		rastro.mesh = b
		rastro.amount = 14
		rastro.lifetime = 0.35
		rastro.local_coords = false
		rastro.gravity = Vector3(0, -2.0, 0)
		rastro.initial_velocity_max = 0.3
		nodo.add_child(rastro)
	Son.ef("disparo_arco" if tipo == "caramb" else "hab_veneno", sale, -5.0, 1.3 if tipo == "caramb" else 0.8)
	var datos_p := {"nodo": nodo, "dir": _dir, "vel": vel, "vida": 9.5 / vel, "r": r_toque, "factor": factor,
			"estado": estado, "s": s}
	_proyectiles.append(datos_p)


var _proyectiles: Array[Dictionary] = []


func _physics_process(delta: float) -> void:
	var i := 0
	while i < _proyectiles.size():
		var p: Dictionary = _proyectiles[i]
		var n: Node3D = p["nodo"]
		if not is_instance_valid(n):
			_proyectiles.remove_at(i)
			continue
		var fin := false
		var vida: float = float(p["vida"]) - delta
		p["vida"] = vida
		var dir: Vector3 = p["dir"]
		var j: Node3D = null
		if m != null and is_instance_valid(m):
			j = _jugador()
		if p.has("guia") and j != null:                    # la llama de almas gira hacia el jugador
			var quiere := (j.global_position + Vector3.UP * 0.5 - n.global_position).normalized()
			dir = dir.slerp(quiere, clampf(float(p["guia"]) * delta, 0.0, 1.0)).normalized()
			p["dir"] = dir
		n.global_position += dir * float(p["vel"]) * delta
		if j != null:
			var d := j.global_position + Vector3.UP * 0.5 - n.global_position
			if d.length() < float(p["r"]) + 0.35:
				_pegar(float(p["factor"]), str(p["estado"]), float(p["s"]), float(p.get("valor", 0.0)), n.global_position)
				Son.ef("impacto_flecha" if tipo == "caramb" else "impacto_magia", n.global_position, -3.0)
				fin = true
		if vida <= 0.0:
			fin = true
		if fin:
			if m != null and is_instance_valid(m) and _calidad < 3:
				_estallido(n.global_position, 0.6, 14)
			n.queue_free()
			_proyectiles.remove_at(i)
			continue
		i += 1


## Llama de almas: orbe lento que persigue un poco al jugador; congela un instante.
func _lanzar_llama() -> void:
	var nodo := Node3D.new()
	var malla := MeshInstance3D.new()
	var e := SphereMesh.new()
	e.radius = 0.32
	e.height = 0.64
	e.radial_segments = 10
	e.rings = 6
	e.material = _mat(Color(0.5, 1.0, 0.95), 2.4, 0.85)
	malla.mesh = e
	malla.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	nodo.add_child(malla)
	if _calidad < 2:
		var luz := OmniLight3D.new()
		luz.light_color = Color(0.4, 1.0, 0.95)
		luz.light_energy = 1.4
		luz.omni_range = 3.0
		nodo.add_child(luz)
		var humo := CPUParticles3D.new()
		var q := SphereMesh.new()
		q.radius = 0.1
		q.height = 0.2
		q.radial_segments = 6
		q.rings = 3
		q.material = _mat(Color(0.5, 1.0, 0.95), 1.5, 0.5)
		humo.mesh = q
		humo.amount = 20
		humo.lifetime = 0.6
		humo.local_coords = false
		humo.gravity = Vector3(0, 0.6, 0)
		humo.initial_velocity_max = 0.2
		nodo.add_child(humo)
	_padre().add_child(nodo)
	# sale del farol (en la mano derecha, a la altura de la cadera)
	var lado := _dir.cross(Vector3.UP).normalized()
	var sale := m.global_position + Vector3.UP * _altura() * 0.45 - lado * float(m.get("radio")) * 0.6 + _dir * 0.4
	nodo.global_position = sale
	Son.ef("lanzar_magia", sale, -4.0, 0.8)
	_proyectiles.append({"nodo": nodo, "dir": _dir, "vel": 4.5, "vida": 3.5, "r": 0.5, "factor": 1.0,
			"estado": "congelado", "s": 0.6, "guia": 1.6})


## Fila de puntas: brotan una tras otra hacia el jugador (cada una pega una vez si lo pilla encima).
func _lanzar_fila() -> void:
	Son.ef("hab_tierra", m.global_position, -2.0, 0.8)
	_estallido(m.global_position + _dir * float(m.get("radio")), 1.0, 22)
	var base := m.global_position
	var arbol := get_tree()
	var pegado := [false]
	for k in 8:
		var donde := base + _dir * (float(m.get("radio")) + 0.4 + float(k) * 0.8)
		var t := arbol.create_timer(0.07 * float(k) + 0.01)
		t.timeout.connect(_brotar_punta_fila.bind(donde, k, pegado))


func _brotar_punta_fila(donde: Vector3, k: int, pegado: Array) -> void:
	if m == null or not is_instance_valid(m) or _padre() == null:
		return
	var nodo := MeshInstance3D.new()
	var c := CylinderMesh.new()
	c.top_radius = 0.0
	c.bottom_radius = 0.32 + float(k % 2) * 0.08
	c.height = 1.3 + float(k % 3) * 0.25
	c.radial_segments = 5
	c.material = _mat(Color(0.6, 0.9, 1.0), 1.0, 0.85)
	nodo.mesh = c
	nodo.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_padre().add_child(nodo)
	nodo.global_position = donde + Vector3.UP * c.height * 0.5
	nodo.rotation = Vector3(randf_range(-0.2, 0.2), randf() * TAU, randf_range(-0.2, 0.2))
	nodo.scale = Vector3(1.0, 0.05, 1.0)
	var tw := nodo.create_tween()
	tw.tween_property(nodo, "scale", Vector3(1.0, 1.1, 1.0), 0.09)
	tw.tween_property(nodo, "scale", Vector3.ONE, 0.06)
	tw.tween_interval(0.9)
	tw.tween_property(nodo, "scale", Vector3(1.0, 0.05, 1.0), 0.25)
	tw.tween_callback(nodo.queue_free)
	if _calidad < 3:
		_estallido(donde + Vector3.UP * 0.1, 0.5, 6)
	var j := _jugador()
	if j != null and not bool(pegado[0]):
		var d := _plano(j.global_position - donde)
		if d.length() < 0.85 and absf(j.global_position.y - donde.y) < 1.6:
			pegado[0] = true
			_pegar(1.0, "frenado", 1.2, 35.0, donde)


## Peñasco: aparece sobre el gólem y cae en arco en el círculo marcado; daña a todo el que esté dentro.
func _lanzar_penasco() -> void:
	var roca := MeshInstance3D.new()
	var b := SphereMesh.new()
	b.radius = 0.75
	b.height = 1.4
	b.radial_segments = 7
	b.rings = 4
	b.material = _mat(Color(0.62, 0.8, 0.95), 0.5)
	roca.mesh = b
	_padre().add_child(roca)
	var lado := _dir.cross(Vector3.UP).normalized()
	var desde := m.global_position + Vector3.UP * _altura() * 1.05 + lado * float(m.get("radio")) * 0.5
	roca.global_position = desde
	Son.ef("lanzar_totem", desde, -2.0, 0.6)
	var hasta := Vector3(_blanco.x, m.global_position.y, _blanco.z)
	var tw := roca.create_tween()
	tw.tween_method(_vuelo_penasco.bind(roca, desde, hasta), 0.0, 1.0, 0.9)
	tw.tween_callback(_cae_penasco.bind(roca, hasta))


func _vuelo_penasco(u: float, roca: MeshInstance3D, desde: Vector3, hasta: Vector3) -> void:
	if not is_instance_valid(roca):
		return
	var p := desde.lerp(hasta, u)
	p.y += sin(u * PI) * (2.5 + desde.distance_to(hasta) * 0.25)
	roca.global_position = p
	roca.rotation = Vector3(u * 7.0, u * 3.0, 0.0)


func _cae_penasco(roca: MeshInstance3D, hasta: Vector3) -> void:
	if is_instance_valid(roca):
		roca.queue_free()
	if m == null or not is_instance_valid(m):
		return
	Son.ef("impacto_contundente", hasta, 0.0, 0.7)
	_estallido(hasta + Vector3.UP * 0.2, 1.6, 40)
	var j := _jugador()
	if j != null and _plano(j.global_position - hasta).length() < 1.7 and absf(j.global_position.y - hasta.y) < 2.0:
		_pegar(1.4, "derribado", 0.5, 0.0, hasta)


## Rayo: un haz de luz fría desde la rendija de la cara, a lo largo de la línea marcada.
func _lanzar_rayo() -> void:
	var largo := 10.0
	var sale := m.global_position + Vector3.UP * _altura() * 0.82 + _dir * float(m.get("radio")) * 0.6
	var fin := Vector3(m.global_position.x, m.global_position.y + 0.6, m.global_position.z) + _dir * largo
	var haz := MeshInstance3D.new()
	var c := CylinderMesh.new()
	c.top_radius = 0.28
	c.bottom_radius = 0.28
	c.height = 1.0
	c.radial_segments = 8
	c.material = _mat(Color(0.7, 1.0, 1.0), 3.0, 0.8)
	haz.mesh = c
	haz.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_padre().add_child(haz)
	var medio := (sale + fin) * 0.5
	var eje := (fin - sale)
	haz.global_position = medio
	haz.look_at(fin, Vector3.UP if absf(eje.normalized().y) < 0.99 else Vector3.RIGHT)
	haz.rotate_object_local(Vector3.RIGHT, PI * 0.5)       # el cilindro va en Y: lo acuesta hacia el blanco
	haz.scale = Vector3(1.0, eje.length(), 1.0)
	var tw := haz.create_tween()
	tw.tween_property(haz, "scale", Vector3(0.2, eje.length(), 0.2), 0.35)
	tw.tween_callback(haz.queue_free)
	Son.ef("hab_luz", sale, -1.0, 0.7)
	if _calidad < 3:
		_estallido(fin, 0.8, 18)
	var j := _jugador()
	if j != null:
		var rel := _plano(j.global_position - m.global_position)
		var a_lo_largo := rel.dot(_dir)
		var al_lado := (rel - _dir * a_lo_largo).length()
		if a_lo_largo > 0.0 and a_lo_largo < largo + 0.5 and al_lado < 0.9:
			_pegar(1.3, "frenado", 1.5, 40.0, sale)
