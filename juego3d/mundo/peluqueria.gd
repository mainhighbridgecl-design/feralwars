extends Node3D
## La peluquería de Miraluna: el puesto con forma de gato gigante haciéndose la permanente (herramientas/peluqueria.py) y Rulo, el peluquero. Ahí los personajes que
## ya tienen su modelo con esqueleto se cambian el look, con la misma pantalla de cuando los crean (juego3d/escenas/personalizar.gd), pagando oro
## (juego/datos/mercado.json, "peluqueria"). En línea lo cobra el servidor (Red.cambiar_look); sin conexión, Red.
##
## Está en la calle que va de la plaza a la puerta del este, apoyada en la espalda del salón grande. Mira al norte, que es de donde le da el sol casi todo el día.
## El puesto cuelga de la ciudad: se arma y se va con ella. El botón para hablarle lo pone aventura.gd, que pregunta a los del grupo "atiende".

const Razas := preload("res://juego3d/jugador/razas.gd")
const Personalizar := preload("res://juego3d/escenas/personalizar.gd")
const Ciudad := preload("res://juego3d/mundo/ciudad_grande.gd")
const Contacto := preload("res://juego3d/mundo/contacto.gd")
const Globo := preload("res://juego3d/combate/globo_texto.gd")
const Kit := preload("res://juego3d/habilidades/kit.gd")
const HUD := preload("res://juego/hud/hud.gd")
const Son := preload("res://juego3d/audio/son.gd")

const BANDO := "gatos"
const DIR := "res://arte3d/objetos/peluqueria/"
const PIDE := [DIR + "peluqueria.glb", DIR + "tijera.glb", DIR + "peineta.glb", "res://arte3d/vivos/gato_maine_coon/modelo.glb", "res://arte3d/vivos/gato_maine_coon/ojos.glb"]      # se cargan en otro hilo: así el juego no se traba al llegar a la ciudad
const LUGAR := Vector3(30.0, 0.0, 5.2)           # contado desde el centro de la ciudad
const GIRO := PI
const RULO := Vector3(0.95, 0.035, 0.72)         # dónde se para, dentro del puesto
const LOOK := {"raza": "gato_maine_coon", "sexo": "macho", "tonos": [11, 7, 6, 8, 0, 5, 3, 3, 0]}      # se probó de todo: rosado, con mechas, un ojo de cada color y tres trenzas
const ALCANCE := 4.2                             # a cuántos bloques de Rulo sale el botón
const LEJOS := 30.0                              # desde aquí se ve la malla liviana (en los celulares modestos, desde la mitad)
const SOLIDOS := [                               # lo que no se atraviesa: [centro, tamaño]
	[Vector3(0, 1.5, -1.8), Vector3(5.6, 3.0, 0.3)], [Vector3(0, 0.5, -1.45), Vector3(2.0, 1.0, 0.5)], [Vector3(-0.98, 0.75, -0.15), Vector3(1.1, 1.5, 1.1)],
	[Vector3(2.62, 1.5, 1.5), Vector3(0.6, 3.0, 0.6)], [Vector3(-2.62, 1.5, 1.5), Vector3(0.6, 3.0, 0.6)], [Vector3(-3.42, 1.1, 1.52), Vector3(0.5, 2.2, 0.5)],
	[Vector3(3.36, 0.65, 1.55), Vector3(0.9, 1.3, 0.5)], [Vector3(0.95, 0.9, 0.72), Vector3(0.7, 1.8, 0.7)],
]
const HOLA := ["¡Hola, guapo! ¿Un cambio de look?", "¡Esa melena pide trenzas!", "Pasa, tesoro, yo me encargo", "¿Trencitas? ¿Mechas? ¡Las dos!"]
const LISTO := ["¡Quedaste divino!", "¡Me quedó precioso!", "¡Un bombón!", "¡Que te vean todos!"]
const NO_SABE := ["A tu raza todavía no la sé peinar", "¡Pronto, tesoro! Estoy practicando"]

var juego: Node                                  # principal3d (jugador, hud, mundo)
var _puesto: Node3D
var _rulo: Node3D
var _vivo: Node3D
var _anima: AnimationPlayer
var _mallas := {}                                # nombre -> MeshInstance3D
var _mat: ShaderMaterial
var _calidad := 0
var _revisar := 0.0
var _pedidos := false
var _cargadas := []                              # lo de PIDE, una vez que llegó (mientras esté aquí, volver a armarlo es al tiro)
var _saludo := -999.0                            # cuándo saludó por última vez
var _tijera := 6.0                               # cuánto falta para el próximo tijeretazo al aire
var _t := 0.0
var _pantalla: Control
var _capa: CanvasLayer
var _mouse := Input.MOUSE_MODE_VISIBLE
var _espera := 0.0                               # mientras contesta el servidor
var _van := 0


## Lo que cuesta cambiarse el look, no importa cuántas cosas se cambien.
static func costo() -> int:
	var d = JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/mercado.json"))
	return maxi(0, int(d.get("peluqueria", 50))) if d is Dictionary else 50


func _ready() -> void:
	add_to_group("atiende")
	add_to_group("astra_calidad")
	Red.look_cambiado.connect(_al_cambiar)


func poner_calidad(n: int) -> void:
	_calidad = clampi(n, 0, 3)
	if _mat != null:
		_mat.set_shader_parameter("calidad", _calidad)
	var corte := LEJOS if _calidad < 2 else LEJOS * 0.5
	if _mallas.has("Piel") and is_instance_valid(_mallas["Piel"]):
		_mallas["Piel"].visibility_range_end = corte
		_mallas["PielBaja"].visibility_range_begin = corte
	if _vivo != null and is_instance_valid(_vivo):
		_vivo.poner_calidad(_calidad)


func _process(delta: float) -> void:
	_t += delta
	if _espera > 0.0:
		_espera -= delta
		if _espera <= 0.0 and is_instance_valid(_pantalla):
			_pantalla.no_se_pudo("El servidor no contestó. Prueba de nuevo en un rato.")
	if is_instance_valid(_pantalla) and (juego.jugador.ko or Red.en_batalla):
		_pantalla.cerrar(false)
	if is_instance_valid(_rulo):
		_atento(delta)
	_revisar -= delta
	if _revisar > 0.0:
		return
	_revisar = 0.5
	if is_instance_valid(_puesto):
		return
	var ciudad = juego.mundo.get("capital")
	if is_instance_valid(ciudad) and str(ciudad.get("bando_actual")) == BANDO and _listas():
		_armar(ciudad)


## ¿Ya llegaron las piezas? La primera vez las pide.
func _listas() -> bool:
	if not _pedidos:
		_pedidos = true
		for r in PIDE:
			ResourceLoader.load_threaded_request(r)
	if _cargadas.is_empty():
		if PIDE.any(func(r: String) -> bool: return ResourceLoader.load_threaded_get_status(r) == ResourceLoader.THREAD_LOAD_IN_PROGRESS):
			return false
		for r in PIDE:
			_cargadas.append(ResourceLoader.load_threaded_get(r))
	return true


# ------------------------------------------------------------------ el puesto

func _armar(ciudad: Node3D) -> void:
	_puesto = Node3D.new()
	_puesto.name = "Peluqueria"
	_puesto.position = LUGAR
	_puesto.rotation.y = GIRO
	ciudad.add_child(_puesto)
	_mat = ShaderMaterial.new()
	_mat.shader = load("res://juego3d/materiales/facetado.gdshader")
	_mat.set_shader_parameter("cerca", 2.6)               # el que entra al puesto queda con la cámara metida en la cabezota: lo que estorba se deshace
	_anima = _pieza(_puesto, "peluqueria.glb", _mat)
	for m in ["Piel", "PielBaja"]:
		_mallas[m] = _puesto.find_children(m, "MeshInstance3D", true, false)[0]
	_mallas["PielBaja"].cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var cuerpo := StaticBody3D.new()
	var apoyos := []
	for s in SOLIDOS:
		var c := CollisionShape3D.new()
		var caja := BoxShape3D.new()
		caja.size = s[1]
		c.shape = caja
		c.position = s[0]
		cuerpo.add_child(c)
	for s in [[Vector3(2.62, 0.05, 1.5), Vector2(1.5, 1.5)], [Vector3(-2.62, 0.05, 1.5), Vector2(1.5, 1.5)], [Vector3(-3.42, 0.016, 1.52), Vector2(1.4, 1.4)], [Vector3(-0.98, 0.05, -0.1), Vector2(2.0, 2.0)]]:
		apoyos.append([s[0], s[1], 0.5, 0.3, 0.0])
	_puesto.add_child(cuerpo)
	Contacto.new().fijas(_puesto, apoyos)
	_poner_a_rulo()
	poner_calidad(_calidad)


## Cuelga un modelo de los que escribe herramientas/peluqueria.py y lo deja andando.
func _pieza(padre: Node, archivo: String, mat: Material) -> AnimationPlayer:
	var m := (load(DIR + archivo) as PackedScene).instantiate()
	padre.add_child(m)
	for mi: MeshInstance3D in m.find_children("*", "MeshInstance3D", true, false):
		mi.material_override = mat
		mi.lod_bias = 128.0                                # los niveles van por distancia (Piel y PielBaja), no los de Godot
	for ap: AnimationPlayer in m.find_children("*", "AnimationPlayer", true, false):
		ap.play(ap.get_animation_list()[0])
		return ap
	return null


func _poner_a_rulo() -> void:
	_rulo = Node3D.new()
	_rulo.name = "Rulo"
	_rulo.position = RULO
	_puesto.add_child(_rulo)
	var cuadros := Razas.cargar_modelos_equipo(LOOK["raza"], _rulo, {}, null, LOOK["sexo"], LOOK)
	for i in cuadros.size():
		cuadros[i].visible = i == 0
	_vivo = Razas.Vivo.de(cuadros)
	var alto := 2.05
	if _vivo != null:
		alto += _vivo.sobra()
		var mat := ShaderMaterial.new()
		mat.shader = _mat.shader
		for q in [["ManoD", "tijera.glb"], ["Cabeza", "peineta.glb"]]:
			var a := BoneAttachment3D.new()
			_vivo._esq.add_child(a)
			a.bone_name = q[0]
			_pieza(a, q[1], mat)
	var l := Label3D.new()
	l.text = "Rulo · Peluquería"
	l.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	l.modulate = Color("ffdf91")
	l.font_size = 42
	l.outline_size = 10
	l.pixel_size = 0.007
	l.no_depth_test = true                                # la cabezota no lo tapa
	l.position.y = alto
	l.visibility_range_end = 9.0
	_rulo.add_child(l)


## Mira al que se acerca, lo saluda y, cada tanto, da un tijeretazo al aire.
func _atento(delta: float) -> void:
	var j: Node3D = juego.jugador
	var d := _rulo.global_position.distance_to(j.global_position)
	if _anima != null and _anima.is_playing() != (d < 70.0):
		if d < 70.0:
			_anima.play()
		else:
			_anima.pause()
	if d > 11.0:
		return
	var hacia := _puesto.to_local(j.global_position) - _rulo.position
	var giro := atan2(hacia.x, hacia.z) if Vector2(hacia.x, hacia.z).length() > 0.4 else 0.0
	_rulo.rotation.y = lerp_angle(_rulo.rotation.y, clampf(giro, -1.9, 1.9), 1.0 - exp(-4.0 * delta))
	if d < 6.5 and _t - _saludo > 75.0 and not j.ko and not is_instance_valid(_pantalla):
		_saludo = _t
		_dice(HOLA, "pelu_hola", "Saludo")
	_tijera -= delta
	if _tijera < 0.0:
		_tijera = randf_range(6.0, 13.0)
		Son.ef("pelu_tris", _rulo.global_position + Vector3.UP)


func _dice(frases: Array, sonido := "", gesto := "") -> void:
	_van += 1
	Globo.decir(juego, _rulo, 2.4 + (_vivo.sobra() if _vivo != null else 0.0), frases[_van % frases.size()], false, 2.4)
	if sonido != "":
		Son.ef(sonido, _rulo.global_position + Vector3.UP * 1.5)
	if gesto != "" and _vivo != null:
		_vivo.emocion(gesto)


# ------------------------------------------------------------------ atender

## A quién se le puede hablar desde aquí (lo pregunta aventura.gd, que pone el botón).
func cercano(pj: Vector2) -> Dictionary:
	if not is_instance_valid(_rulo) or is_instance_valid(_pantalla):
		return {}
	var d := pj.distance_to(Vector2(_rulo.global_position.x, _rulo.global_position.z))
	return {"atiende": self, "distancia": d, "nombre": "Rulo", "servicio": "Peluquería"} if d < ALCANCE else {}


## Para el mapa: dónde queda.
func marcas() -> Array:
	var sedes = juego.mundo.get("_sedes")
	if str(Red.personaje.get("bando", BANDO)) != BANDO or not sedes is Dictionary or not sedes.has(BANDO) or not Ciudad.tiene(BANDO):
		return []
	var c := Ciudad.centro(BANDO, sedes[BANDO])
	return [{"tipo": "mercader", "nombre": "Peluquería", "x": c.x + LUGAR.x, "z": c.y + LUGAR.z}]


func atender() -> void:
	var j = juego.jugador
	if is_instance_valid(_pantalla) or j.ko or Red.en_batalla:
		return
	if Razas.Vivo.tonos(j.raza, j.sexo).is_empty() or not Razas.es_vivo(j.raza, j.sexo, j.clase_id):
		_dice(NO_SABE, "", "Tristeza")
		return
	_pantalla = Personalizar.new()
	_pantalla.precio = costo()
	_pantalla.oro = Red.oro
	_pantalla.paga.connect(_cobrar)
	_pantalla.cerrada.connect(_cerro)
	j.entrada = Vector2.ZERO
	j.velocity = Vector3.ZERO
	j.control_externo = true
	juego.hud._controles_activos(false)
	_mouse = Input.mouse_mode
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	_capa = CanvasLayer.new()
	_capa.layer = HUD.CAPA_PANEL
	add_child(_capa)
	_pantalla.abrir(_capa, j.raza, j.sexo, j.cara)


func _cobrar(tonos: Array) -> void:
	var c: Dictionary = Razas.cara_de(juego.jugador.cara)
	c["tonos"] = tonos
	_espera = 6.0
	if not Red.cambiar_look(c, _pantalla.precio):
		_espera = 0.0
		_pantalla.no_alcanza(Red.oro)


## Contestó el servidor (o se cobró aquí mismo, sin conexión). Al personaje lo vuelve a armar principal3d.gd.
func _al_cambiar(datos: Dictionary) -> void:
	_espera = 0.0
	if not is_instance_valid(_pantalla):
		return
	if datos.get("ok", false):
		_pantalla.cobrado()
		_celebrar(Razas.Vivo.tonos(juego.jugador.raza, juego.jugador.sexo), Razas.cara_de(datos)["tonos"])
	else:
		_pantalla.no_alcanza(Red.oro)


func _cerro() -> void:
	_pantalla = null
	_espera = 0.0
	juego.jugador.control_externo = false
	juego.hud._controles_activos(true)
	Input.mouse_mode = _mouse
	get_tree().create_timer(0.4).timeout.connect(_capa.queue_free)


## Tijeretazos, mechones de su color nuevo por el aire, y los dos quedan orgullosos.
func _celebrar(hay: Dictionary, tonos: Array) -> void:
	_saludo = _t
	var colores := []
	for q in [["pelaje", 0], ["raya", 1]]:
		var lista: Array = hay.get(q[0], [])
		var n := int(tonos[q[1]])
		var m: Array = lista[n]["muestra"] if n < lista.size() else [1, 1, 1]
		colores.append(Color(m[0], m[1], m[2]))
	var j = juego.jugador
	Son.ef("pelu_tijeras", j.global_position + Vector3.UP)
	var ve: Vector3 = juego.camara.global_position - j.global_position
	for i in 4:
		Kit.estallido(juego, j.global_position + Vector3(0, 0.7 + 0.42 * i, 0), colores, 14, 3.4, 0.9, 0.11, 6.0, 0.7)
		if i == 1:
			j._angulo = atan2(ve.x, ve.z)                  # se da vuelta para que lo vean
		await get_tree().create_timer(0.24).timeout
		if not is_instance_valid(j) or j.ko:
			return
	Kit.chispas_suben(juego, j.global_position, [Color(1, 0.86, 0.42), Color(1, 0.97, 0.80)] + colores, 22, 0.9, 2.6, 1.3, 0.07)
	if j.vivo != null:
		j.vivo.emocion("Orgullo")
	await get_tree().create_timer(0.7).timeout
	if is_instance_valid(_rulo):
		_dice(LISTO, "pelu_divino", "Risa")
