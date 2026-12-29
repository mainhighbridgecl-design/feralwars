extends Node3D
## Otro jugador visto por la red: su raza, posición y dirección suavizadas, animación de caminar,
## KO con estrellitas y su nombre encima (en pantalla, como el HUD).
## Si es del bando contrario, está en el grupo "objetivo_combate": el ataque y las habilidades del jugador le pegan
## igual que a un monstruo, pero el daño (ya calculado) va al servidor, que se lo pasa a ese jugador para que aplique
## sus defensas (jugador3d.recibir_golpe_pvp).

const Razas := preload("res://juego3d/jugador/razas.gd")
const Clases := preload("res://juego3d/progresion/clases.gd")
## Con preload (y no el class_name): así funciona aunque la caché de clases de .godot no esté al día.
const Ataque := preload("res://juego3d/combate/ataque_basico.gd")
const GolpeArma := preload("res://juego3d/habilidades/golpe_arma.gd")
const Son := preload("res://juego3d/audio/son.gd")
const Estrellas := preload("res://juego3d/combate/estrellas.gd")
const Montura := preload("res://juego3d/jugador/montura.gd")
const MonturasMaine := preload("res://prototipos/monturas_maine.gd")
const Vivo := preload("res://juego3d/jugador/personaje_vivo.gd")
const SUAVIZADO := 12.0
const SALTO_DIRECTO := 6.0        # si quedó muy lejos (reaparición, teletransporte) se pone de una
const TIEMPO_PASO := 0.16
const ALTO_NOMBRE := 2.3          # bloques sobre los pies

var id := ""
var nombre := ""
var bando := ""
var raza := ""                     # su cuerpo
var clase_id := ""                 # la clase que eligió ("" = la de siempre de su raza)
var oficio: String:                # "gato_" + la casa de su clase (clases.gd): con ese nombre se busca todo lo de su arma
	get:
		return raza if clase_id == "" else Clases.oficio(raza, clase_id)
var sexo := "macho"                # "macho" o "hembra" (del estado del servidor; sin él, macho)
var cara := {"ojos": 0, "boca": 0}  # ojos y boca (del estado del servidor; sin ellos, la cara de siempre)
var vida := 2000
var vm := 2000                     # su vida máxima (OP_ESTADO "vm"): la leen Ejecutar, Honor, Pacto de sombra...
var ko := false
var _enemigo := false
## Invisible (OP_ESTADO "iv"): si es del otro bando no se ve ni se le apunta, pero los golpes en área lo tocan.
var invisible := false:
	set(v):
		if v == invisible:
			return
		invisible = v
		if _enemigo:
			_modelo.visible = not oculto()
## Lo ve igual un Beagle cerca (Nariz de oro: el lanzador del Beagle lo pone): se ve y se le puede apuntar.
var visto := false:
	set(v):
		if v == visto:
			return
		visto = v
		if _enemigo:
			_modelo.visible = not oculto()
## Aura serena equipada (OP_ESTADO "as"): +8% de defensa a los aliados cerca (lanzador.gd, auras).
var aura_serena = 0.0                         # Aura serena equipada: mejora de su rango (0 si no la tiene)
var _golpes := -1                 # contador de ataques del otro: si sube, anima el golpe
var _t_ataque := 0.0
# pose ociosa (pose_ociosa.gd): quieto unos segundos, se sienta como un animal y se lame o se rasca
const PoseOciosa := preload("res://juego3d/jugador/pose_ociosa.gd")
const OCIO_DISTANCIA := 30.0            # más lejos no vale la pena armarla
var _ocio: PoseOciosa = null
var cuadro_activo := 0             # el cuadro que se ve (el efecto de las habilidades de arma sigue al arma)
var _hab := [-100.0, 0.2, 1, 0.3]  # animación de una habilidad de arma (golpe_arma.gd)
var _lanza := false                # ninja: el ataque en curso es un shuriken (cuadros lanza1 / lanza2)
var _disparo_pendiente = null
var _sonar_golpe := false          # el sonido de su arma suena al bajarla      # Vector3 adonde va su proyectil (sale al soltar, como el suyo)
var _dur_ataque := 0.8
var _equipo_txt := ""              # el equipo puesto que se ve (para rearmar el modelo solo si cambia)
var _cara_vino := []               # la cara y los colores tal como los mandó el servidor la última vez

var vivo: Vivo = null              # el modelo con esqueleto, si su raza ya lo tiene (null: cuadros de vóxeles)
var _ataques := 0                  # cuántos golpes suyos vimos: con eso su modelo sigue la seguidilla
var _rapidez := 0.0                # a cuántos bloques por segundo se mueve lo que se ve
var _kit: Node3D:                  # estados.gd: el que se marea y se cae solo no lleva estrellitas ni se tumba
	get:
		return vivo
var _modelo := Node3D.new()
var _modelos: Array[Node3D] = []
var _destino := Vector3.ZERO
var _angulo := 0.0
var _caminando := false
var _t_paso := 0.0
var _paso := 0
var _estrellas: Node3D = null
var _etiqueta: Label = null
var cargar_al_iniciar := true      # los bots cargan el modelo solo cuando están cerca (bot.gd)
var montura := ""                  # montura en la que va ("" = a pie), del estado del servidor
var _montura: Montura = null
var _volando := false                # va volando en su montura (OP_ESTADO "vu")
var _y_antes := 0.0                   # para saber si sube: aletea mientras sube y planea si no
var _subida := 0.0                    # velocidad vertical suavizada (bloques por segundo)


## Invisible y nadie lo descubrió (no se ve ni se le apunta; los golpes en área igual lo tocan).
func oculto() -> bool:
	return invisible and not visto


## d = una entrada del estado del servidor. capa = donde van los nombres (CanvasLayer).
func iniciar(d: Dictionary, mi_bando: String, capa: Control) -> void:
	id = str(d["id"])
	nombre = str(d.get("nombre", ""))
	bando = str(d.get("bando", ""))
	raza = str(d.get("raza", "gato_maine_coon"))
	clase_id = _clase_de(d)
	sexo = Razas.sexo_valido(d.get("sexo", "macho"))
	cara = Razas.cara_de(d)
	name = "Remoto_" + nombre
	add_child(_modelo)
	if cargar_al_iniciar:
		_modelos = Razas.cargar_modelos(raza, _modelo, sexo, cara, clase_id)
		_tomar_vivo()
	_enemigo = bando != mi_bando
	if _enemigo:
		add_to_group("objetivo_combate")
	else:
		add_to_group("aliado_combate")      # curas, escudos y revivir de las habilidades de apoyo
	_etiqueta = Label.new()
	_etiqueta.text = nombre
	var ls := LabelSettings.new()
	ls.font_size = 24
	ls.font_color = Color(0.98, 0.92, 0.78)
	ls.outline_size = 6
	ls.outline_color = Color(0.12, 0.08, 0.1)
	_etiqueta.label_settings = ls
	_etiqueta.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_etiqueta.size = Vector2(240, 34)
	_etiqueta.mouse_filter = Control.MOUSE_FILTER_IGNORE
	capa.add_child(_etiqueta)
	_destino = _pos(d)
	global_position = _destino
	_xz_antes = Vector2(_destino.x, _destino.z)
	actualizar(d)


func _tomar_vivo() -> void:
	vivo = Vivo.de(_modelos)
	if vivo != null:
		vivo.poner_quien(self)
		var cal = get_tree().current_scene.get("jugador") if is_inside_tree() and get_tree().current_scene != null else null
		vivo.poner_calidad(int(cal.get("_calidad_visual")) if cal != null and cal.get("_calidad_visual") != null else 1)


## Lo que su modelo con esqueleto necesita saber, en cada cuadro (personaje_vivo.gd).
func contar_a(v: Vivo) -> void:
	v.moviendo = _caminando and not ko
	v.rapidez = _rapidez if _rapidez > 0.4 else 3.0
	v.suelo = absf(_subida) < 1.6 or _montura != null
	v.vy = _subida
	v.ko = ko
	v.vida = float(vida)
	v.vida_max = float(vm)
	v.borrado = invisible
	v.golpes = _ataques
	v.dur_ataque = _dur_ataque
	v.montado = _montura != null
	v.monta_corre = _caminando
	v.transform = _montura.asiento * Transform3D(Basis.IDENTITY, Vector3(0, Vivo.SOBRE_SILLA, 0)) if _montura != null else Transform3D.IDENTITY
	v.estados = Vivo.Estados.si_hay(self)


func actualizar(d: Dictionary) -> void:
	_poner_clase(d)
	_poner_modo_arma(str(d.get("ma", "")))
	_poner_cara(d)
	_poner_equipo(d.get("eq", {}))
	_poner_montura(str(d.get("mo", "")))
	_volando = bool(d.get("vu", false)) and _montura != null
	_destino = _pos(d)
	_angulo = float(d.get("a", 0.0))
	_caminando = bool(d.get("m", false))
	var g := int(d.get("g", 0))
	if _golpes >= 0 and g > _golpes and not ko:
		_ataques = g
		_dur_ataque = clampf(float(d.get("gd", 0.8)), 0.2, 1.2)
		_t_ataque = _dur_ataque
		_sonar_golpe = true
		_lanza = false
		if d.has("gx"):
			var g_pos := Vector3(float(d["gx"]), _destino.y, float(d["gz"]))
			# Ninja: shuriken si el objetivo está fuera del alcance del ninjatō
			var ninja_lejos := Ataque.arma(_raza_ataque()) == "ninja" and Vector2(g_pos.x - _destino.x, g_pos.z - _destino.z).length() > 2.2
			_lanza = ninja_lejos
			if Ataque.a_distancia(_raza_ataque()) or ninja_lejos:
				_disparo_pendiente = g_pos
	_golpes = g
	var nueva := int(d.get("vida", vida))
	if nueva < vida and not ko:
		Son.ef(("perro_" if raza.begins_with("perro_") else "gato_") + "herido", global_position + Vector3(0, 1, 0))
	vida = nueva
	vm = maxi(1, int(d.get("vm", vm)))
	invisible = bool(d.get("iv", false))
	aura_serena = d.get("as", 0.0)
	poner_ko(bool(d.get("ko", false)) or Time.get_ticks_msec() < int(get_meta("cae_hasta", 0)))      # Vuelta del otro lado (chaman.gd): cae, y se levanta solo


## Rearma el modelo con el equipo puesto ({slot: rareza}) si cambió.
var _tiene_arma := true


## Para el ataque básico: la raza si lleva arma; sin arma, "zarpazo".
func _raza_ataque() -> String:
	return Ataque.raza_con_modo(oficio, modo_arma) if _tiene_arma else Ataque.raza_sin_arma(oficio)


## Forma del arma del Beagle ("" escopeta, "pistolas", "rifle"): cambia el modelo y el disparo que se ve.
var modo_arma := ""


## Clases de magia: el elemento de su golpe básico (llega en el mismo dato que la forma del arma del Beagle).
var elemento_golpe := ""


func _poner_modo_arma(m: String) -> void:
	if GolpeMagico.ASPECTO.has(m):
		elemento_golpe = m
		return
	if not Razas.MODOS_ARMA.has(oficio) or not (m == "" or m in Razas.MODOS_ARMA[oficio]) or m == modo_arma:
		return
	modo_arma = m
	if vivo != null and is_instance_valid(vivo):
		vivo.poner_modo(m)
	else:
		_equipo_txt = ""                          # que _poner_equipo lo arme de nuevo con la forma nueva
	if _tiene_arma:
		Son.ef("cambio_arma", global_position + Vector3(0, 1, 0), -4.0)


## Su clase, como la manda el servidor ("clase"); lo que no exista, la de siempre.
static func _clase_de(d: Dictionary) -> String:
	var c := str(d.get("clase", ""))
	return c if not Clases.de(c).is_empty() else ""


## Eligió su clase, o está probando otra con un arma prestada: cambian su ropa, su arma y cómo pega.
func _poner_clase(d: Dictionary) -> void:
	var c := _clase_de(d)
	if c != clase_id:
		clase_id = c
		modo_arma = ""
		elemento_golpe = ""
		_equipo_txt = "otra clase"


## Salió de la peluquería con otro look: se lo arma de nuevo, igual que cuando se cambia de equipo.
func _poner_cara(d: Dictionary) -> void:
	var viene := [d.get("ojos", 0), d.get("boca", 0), d.get("tonos")]      # así como llega, 10 veces por segundo: casi siempre es lo mismo de antes
	if viene == _cara_vino:
		return
	_cara_vino = viene
	var c := Razas.cara_de(d)
	if c != cara:
		cara = c
		_equipo_txt = "otra cara"


func _poner_equipo(eq) -> void:
	if not eq is Dictionary:
		eq = {}
	_tiene_arma = (eq as Dictionary).has("arma")
	var txt := JSON.stringify(eq, "", true)
	if txt == _equipo_txt:
		return
	_equipo_txt = txt
	for m in _modelos:
		m.queue_free()
	_modelos = Razas.cargar_modelos_equipo(raza, _modelo, eq, Razas.material_compartido(), sexo, cara, modo_arma, clase_id)
	_tomar_vivo()
	_ajustar_jinete()


## Sube o baja de la montura según lo que manda el servidor (una que no existe se ignora: a pie).
func _poner_montura(m: String) -> void:
	if not Montura.existe(m):
		m = ""
	if m == montura:
		return
	if montura != "" or m != "":
		Kit.estallido(get_parent(), global_position + Vector3(0, 0.6, 0),
				[Color(1, 1, 0.9), Color(0.95, 0.85, 0.6), Color.WHITE], 10, 2.0, 0.3)
	montura = m
	if _montura != null:
		MonturasMaine.retirar(_montura)
		_montura = null
	if m != "":
		_montura = MonturasMaine.crear(m, self)
		_montura.name = "Montura"
		_modelo.add_child(_montura)
		_montura.cargar(m, Razas.material_compartido())
		if _montura is MonturasMaine.Lince:
			_montura.poner_calidad_visual(vivo._calidad)
	_ajustar_jinete()


## El jinete va sentado sobre la silla de la montura.
func _ajustar_jinete() -> void:
	var alto := Montura.silla(montura) if montura != "" else 0.0
	for m in _modelos:
		if is_instance_valid(m):
			m.transform = Transform3D(Basis.IDENTITY, Vector3(0, alto, 0))


## Habilidad de arma que lanzó (la vemos animar el golpe, golpe_arma.gd).
## lanza: la habilidad se lanza (shuriken, kunai, bomba): el ninja la anima con el brazo del shuriken.
func animar_golpe(en: float, veces := 1, cada := 0.3, lanza := false) -> void:
	_hab = [Time.get_ticks_msec() / 1000.0, en, veces, cada, lanza]


func angulo() -> float:
	return _angulo


func poner_ko(valor: bool) -> void:
	if valor == ko:
		return
	if valor:
		Son.ef(("perro_" if raza.begins_with("perro_") else "gato_") + "ko", global_position + Vector3(0, 1, 0))
	ko = valor
	_modelo.rotation.x = -PI / 2.0 if ko and vivo == null else 0.0      # el que tiene esqueleto se cae solo
	if ko and vivo == null:
		_estrellas = Estrellas.new()
		_modelo.add_child(_estrellas)
	elif _estrellas != null:
		_estrellas.queue_free()
		_estrellas = null


## Es un jugador de verdad, conectado (los bots, que heredan de aquí, dicen que no).
func es_jugador_red() -> bool:
	return true


## El ataque básico del jugador le pegó: manda el daño calculado (el servidor lo valida y se lo pasa).
func recibir_ataque(danio: int, extra := {}) -> void:
	if not ko and danio > 0:
		Red.atacar(id, danio, extra)


## Cualquier otro daño (quemado, veneno, maldición, marcas, espinas, 2.º objetivo...).
func recibir_golpe(danio: int) -> void:
	if not ko and danio > 0:
		Red.golpe_efecto(id, danio)


func cabeza() -> Vector3:
	return global_position + Vector3(0, ALTO_NOMBRE + (vivo.sobra() if vivo != null and is_instance_valid(vivo) else 0.0), 0)


func _pos(d: Dictionary) -> Vector3:
	return Vector3(float(d.get("x", 0)), float(d.get("y", 0)), float(d.get("z", 0)))


func _process(delta: float) -> void:
	# La misma convergencia a 30 y 60 FPS, sin saltar al destino tras un tirón.
	var peso := 1.0 - exp(-SUAVIZADO * delta)
	if global_position.distance_squared_to(_destino) > SALTO_DIRECTO * SALTO_DIRECTO:
		global_position = _destino
		# Una corrección de posición no es una zancada.
		_xz_antes = Vector2(_destino.x, _destino.z)
		_rapidez = 0.0
	else:
		global_position = global_position.lerp(_destino, peso)
	_modelo.rotation.y = lerp_angle(_modelo.rotation.y, _angulo, peso)
	var anda := _caminando and not ko
	if anda and _montura == null:
		_t_paso += delta
		if _t_paso >= TIEMPO_PASO:
			_t_paso = 0.0
			_paso = 1 - _paso
			if _paso == 0 and vivo == null:
				Son.ef("paso_pasto", global_position, -8.0)
	else:
		_paso = 0
	var activo := 0 if not anda else (1 if _paso == 0 else 2)
	_subida = lerpf(_subida, (global_position.y - _y_antes) / maxf(delta, 0.001), 1.0 - exp(-8.0 * delta))
	_y_antes = global_position.y
	_rapidez = lerpf(_rapidez, Vector2(global_position.x - _xz_antes.x, global_position.z - _xz_antes.y).length() / maxf(delta, 0.001), 1.0 - exp(-10.0 * delta))
	_xz_antes = Vector2(global_position.x, global_position.z)
	if _montura != null:
		activo = 0                                   # el jinete va quieto; la montura trota
		if _montura.animar(anda, delta, _volando, _subida > 0.6) and not _volando:
			Son.ef("paso_pasto", global_position, -8.0)
	if _t_ataque > 0.0:
		_t_ataque -= delta
		if _sonar_golpe and _dur_ataque - _t_ataque >= _dur_ataque * 0.4:
			_sonar_golpe = false
			Son.arma(Ataque.arma(_raza_ataque()), global_position + Vector3(0, 1, 0))
		if _disparo_pendiente != null and _dur_ataque - _t_ataque >= _dur_ataque * 0.4:
			var hasta: Vector3 = _disparo_pendiente
			_disparo_pendiente = null
			var frente := Vector3(sin(_angulo), 0, cos(_angulo))
			var eq: Dictionary = JSON.parse_string(_equipo_txt) if _equipo_txt.begins_with("{") else {}
			Ataque.disparar(get_parent(), _raza_ataque(), str(eq.get("arma", "normal")),
					global_position + Vector3(0, 1.0, 0) + frente * 0.45, hasta + Vector3(0, 0.9, 0), Callable(), elemento_golpe, self)
		if _modelos.size() > Razas.CUADRO_ATAQUE2:
			activo = Razas.CUADRO_ATAQUE1 if _dur_ataque - _t_ataque < _dur_ataque * 0.4 else Razas.CUADRO_ATAQUE2
			activo = Razas.cuadro_ataque(activo, _lanza, _modelos.size())   # ninja: de lejos, solo el shuriken
	var c_hab := GolpeArma.cuadro(Time.get_ticks_msec() / 1000.0 - float(_hab[0]), float(_hab[1]), int(_hab[2]),
			float(_hab[3]), Ataque.dos_armas(_raza_ataque()))
	if c_hab >= 0 and _modelos.size() > Razas.CUADRO_ATAQUE2:
		activo = Razas.cuadro_ataque(c_hab, _hab.size() > 4 and _hab[4] == true, _modelos.size())
	cuadro_activo = activo
	if vivo != null and is_instance_valid(vivo):
		_poner_etiqueta()
		return                                       # se anima solo con lo que le cuenta contar_a()
	for i in _modelos.size():
		_modelos[i].visible = i == activo
	var cam_o := get_viewport().get_camera_3d()
	var cerca := cam_o != null and cam_o.global_position.distance_to(global_position) < OCIO_DISTANCIA
	_pose_ociosa(delta, activo == 0 and not anda and not ko and _montura == null and _t_ataque <= 0.0 and c_hab < 0 and cerca)
	if _montura != null and activo < _modelos.size():
		_modelos[activo].transform = _montura.asiento   # sentado en la silla, con lo que se mueve la montura
	_poner_etiqueta()


var _xz_antes := Vector2.ZERO


## Una pisada de su modelo con esqueleto.
func pisar() -> void:
	if _montura == null:
		Son.ef("paso_pasto", global_position, -8.0)


func _poner_etiqueta() -> void:
	var cam := get_viewport().get_camera_3d()
	if _etiqueta != null and cam != null:
		var p := cam.unproject_position(cabeza())
		_etiqueta.position = p - Vector2(_etiqueta.size.x * 0.5, _etiqueta.size.y)
		_etiqueta.visible = not cam.is_position_behind(cabeza()) and not (oculto() and _enemigo)


func _exit_tree() -> void:
	if _etiqueta != null:
		_etiqueta.queue_free()


## Igual que en jugador3d.gd: la copia en piezas se arma la primera vez que se queda quieto cerca de la cámara.
func _pose_ociosa(delta: float, quieto: bool) -> void:
	if _ocio != null and (not is_instance_valid(_ocio) or _modelos.is_empty() or _ocio.fuente != _modelos[0]):
		if is_instance_valid(_ocio):
			_ocio.queue_free()
		_ocio = null
	if _ocio == null:
		if not quieto or _modelos.is_empty():
			return
		_ocio = PoseOciosa.new()
		_ocio.name = "PoseOciosa"
		_modelo.add_child(_ocio)
		_ocio.transform = _modelos[0].transform
		_ocio.preparar(_modelos[0], raza)
	if _ocio.animar(delta, quieto, self):
		for m in _modelos:
			m.visible = false
