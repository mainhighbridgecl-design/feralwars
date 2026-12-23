extends Node3D
## Astarco, el ciervo arquero, y Saeta, la garza que vive en sus astas, listos para usar: el modelo, el arco, los copihues que se abren, los sonidos y los disparos.
##
##     var a := preload("res://juego3d/mascotas/astarco/astarco.gd").new()
##     add_child(a)
##     a.mira_a = jugador                    # él no le quita los ojos a su dueño...
##     a.enemigo = el_monstruo               # ...y ella, al enemigo
##     a.basico()                            # el ataque básico: una flecha. Sin espera; se puede llamar todo el rato mientras se recargan los demás
##     a.anima(&"abanico")                   # cualquiera de sus 31 animaciones; los ataques apuntan y disparan solos
##     a.pega.connect(func(ataque, donde, a_quien, parte): ...)    # en ese instante llegó una flecha: el juego hace el daño
##
## Las astas son el arco, y las flechas, las plumas de ella. Cada ataque que acierta abre un copihue en las astas (flores, de 0 a 8). Con los ocho puede soltar
## «primavera», que los gasta. No decide nada del combate: ni daño, ni vida, ni a quién le pega. El frente es +Z y el ancla está en el suelo.
signal evento(clip: StringName, que: StringName)
signal termino(clip: StringName)
## Llegó una flecha: de qué ataque, dónde, a quién (el Node3D o Vector3 de «enemigo») y cuál es (flecha 0; abanico 0 1 2; lluvia 0 a 9, a todos los que estén cerca
## de ese punto; brinco 0; marca 0, el picotazo; primavera 0 a los que atraviesa y 99 el estallido final, a todos los que estén cerca). Acá el juego hace el daño.
signal pega(ataque: StringName, donde: Vector3, a_quien: Variant, parte: int)
## Se abrió el octavo copihue.
signal flores_llenas()

const MODELO := preload("Astarco.glb")
const PIEL := preload("piel_astarco.gdshader")
const Eventos := preload("eventos.gd")
const Efectos := preload("efectos/astarco_vfx.gd")
const T_PELO := preload("../zarpamiel/pelo.png")
const SE_QUEDA: Array[StringName] = [&"ko"]                # termina y se queda así hasta que le pidan otra cosa
const RATOS: Array[StringName] = [&"vigilancia", &"olfatear", &"curiosidad", &"estornudo"]
const BASICO := &"flecha"                                 # así se llama su ataque básico cuando avisa con «pega»
const ALCANCE_BASICO := 9.0                                # a cuántos bloques conviene que esté el enemigo para usarlo
const ATAQUES: Array[StringName] = [&"flecha", &"abanico", &"lluvia", &"brinco", &"marca", &"primavera"]
const TRANQUILO := {&"idle": 1.0, &"caminar": 0.7, &"alegria": 0.4, &"afecto": 0.5, &"tristeza": 0.2, &"vigilancia": 0.3}
const APUNTA := {&"flecha": [0.04, 0.26, 0.46, 0.80], &"abanico": [0.06, 0.45, 0.80, 1.25], &"brinco": [0.20, 0.42, 0.60, 0.90], &"primavera": [0.30, 1.20, 2.10, 2.80]}      # cuándo corrige el cuello para que la flecha salga justo hacia el enemigo
const SIGUE := {&"flecha": 0.42, &"abanico": 0.74, &"lluvia": 0.96, &"brinco": 0.56, &"marca": 0.90, &"primavera": 2.02}      # hasta qué segundo lo sigue con la vista
const ENCADENA := {&"flecha": 0.64, &"abanico": 1.20, &"lluvia": 2.10, &"brinco": 1.15, &"marca": 1.70, &"primavera": 3.00}    # desde qué segundo puede empezar otro ataque
const NO_PUEDE: Array[StringName] = [&"ko", &"levantarse", &"aturdido", &"dormir", &"despertar"]
const COPIHUES: Array[String] = ["Flor_R_1", "Flor_L_1", "Flor_R_2", "Flor_L_2", "Flor_R_3", "Flor_L_3", "Flor_R_4", "Flor_L_4"]      # en este orden se abren
const LARGO_FLOR := 0.075

## Como en el juego: 0 completa, 3 la de los celulares viejos.
var calidad := 0: set = poner_calidad
var anim: AnimationPlayer
var esqueleto: Skeleton3D
var fx: Node3D
## A quién cuida (null = a nadie).
var mira_a: Node3D
## A quién le dispara: un Node3D o un Vector3 del mundo. null = hacia adelante.
var enemigo: Variant = null
## Cuántos copihues tiene abiertos, de 0 a 8. El juego los puede poner a mano (por ejemplo, al cargar la partida).
var flores := 0: set = poner_flores
## Que se abran solos con cada ataque que acierta. Si es false, los abre el juego con florece().
var se_florece := true
## Se da vuelta hacia el enemigo cuando ataca, y «brinco» lo lleva hacia atrás. Si es false, lo mueve el juego.
var se_mueve := true
## Cuántos bloques retrocede en «brinco».
var retrocede := 3.0
## Los demás enemigos a mano (Node3D o Vector3): «abanico» reparte las otras dos plumas entre ellos.
var otros: Array = []
## Cuántos segundos queda marcado el que Saeta marcó: las flechas doblan en el aire para darle.
var dura_marca := 6.0
## Hasta dónde llegan sus flechas si no hay enemigo.
var alcance := 9.0
## Que haga cosas solo mientras espera: vigila, olfatea, estornuda (es alérgico a sus flores).
var se_entretiene := true
## Al terminar una animación que no es de bucle, vuelve sola a la espera.
var vuelve := true
var con_sonido := true
var con_efectos := true
## Altura del suelo en (x, z), para que siga el terreno cuando se mueve solo. Opcional.
var ground_height := Callable(): set = _poner_suelo

var _mat := ShaderMaterial.new()
var _pieles := {}
var _modelo: Node3D
var _h := {}
var _puse := {}
var _base := {}
var _clip: StringName = &""
var _t := 0.0
var _sonidos := {}
var _bucle: AudioStreamPlayer3D
var _rato := 6.0
var _v := {"savia": 0.0, "savia_f": 0.0, "cuerda_luz": 0.25, "flor_luz": 0.0, "pupila": 0.70, "ojo_luz": 0.0, "erizo": 0.0, "golpe_f": 0.0, "flash_blanco": 0.0}
var _flor: Array[float] = []                                # cuánto está abierto cada uno
var _flor_v: Array[float] = []
var _punta: Array[Vector3] = []                             # la punta de cada flor, que cuelga y se mece
var _punta_v: Array[Vector3] = []
var _sale := Vector3.ZERO
var _cerca := Vector3.ZERO
var _apunte := Vector2.ZERO
var _mirada := Vector2.ZERO
var _ojos := Vector2.ZERO
var _ojos_meta := Vector2.ZERO
var _tiron := 0.0
var _ella := Vector2.ZERO
var _ella_meta := Vector2.ZERO
var _ella_t := 0.0
var _marcado: Variant = null
var _marca_queda := 0.0
var _caen := 0.0


func _init() -> void:
	process_priority = 10                                  # después de la animación
	for k in COPIHUES.size():
		_flor.append(0.0)
		_flor_v.append(0.0)
		_punta.append(Vector3.INF)
		_punta_v.append(Vector3.ZERO)


func _ready() -> void:
	_modelo = MODELO.instantiate()
	add_child(_modelo)
	anim = _modelo.find_children("*", "AnimationPlayer", true, false)[0]
	esqueleto = _modelo.find_children("*", "Skeleton3D", true, false)[0]
	_mat.shader = PIEL
	_mat.set_shader_parameter("pelo", T_PELO)
	for q in _modelo.find_children("*", "MeshInstance3D", true, false):
		q.material_override = _mat
		q.custom_aabb = AABB(Vector3(-1.6, -0.3, -1.7), Vector3(3.2, 3.6, 3.6))
		_pieles[str(q.name)] = q
	for c in Eventos.CLIPS:
		if anim.has_animation(c):
			anim.get_animation(c).loop_mode = Animation.LOOP_LINEAR if Eventos.CLIPS[c].bucle else Animation.LOOP_NONE
	for i in esqueleto.get_bone_count():
		_h[esqueleto.get_bone_name(i)] = i
	fx = Efectos.new()
	fx.name = "AstarcoVFX"
	add_child(fx)
	fx.mago = self
	fx.ground_height = ground_height
	poner_calidad(calidad)
	anima(&"idle", 0.0)


func poner_calidad(n: int) -> void:
	calidad = n
	_mat.set_shader_parameter("calidad", n)
	if _pieles.has("PielBaja"):
		_pieles["Piel"].visible = n < 2
		_pieles["PielBaja"].visible = n >= 2
	if fx != null:
		fx.calidad = n


func _poner_suelo(f: Callable) -> void:
	ground_height = f
	if fx != null:
		fx.ground_height = f


# ------------------------------------------------------------------ los copihues
func poner_flores(n: int) -> void:
	var antes := flores
	flores = clampi(n, 0, COPIHUES.size())
	if is_inside_tree() and flores > antes:
		for k in range(antes, flores):
			_flor_v[k] = 9.0
			if con_efectos: fx.abre(k)
		suena(&"florece", 0.55, null, 0.86 + 0.055 * flores)
		if flores == COPIHUES.size() and antes < flores:
			flores_llenas.emit()
			evento.emit(_clip, &"flores_llenas")
			if con_efectos: fx.efecto(&"se_llena")
			suena(&"se_llena", 0.7)


func florece(n := 1) -> void: poner_flores(flores + n)
func primavera_lista() -> bool: return flores >= COPIHUES.size()


# ------------------------------------------------------------------ animar
## El ataque básico: una flecha, sin espera. Si todavía está ocupado, no hace nada y devuelve false.
func basico() -> bool:
	if not puede_atacar(): return false
	anima(&"flecha", 0.08)
	return true


## Si puede empezar un ataque ahora mismo (no está en medio de otro, ni en el suelo).
func puede_atacar() -> bool:
	return not NO_PUEDE.has(_clip) and not (ATAQUES.has(_clip) and _t < float(ENCADENA[_clip]))


func anima(nombre: StringName, mezcla := 0.14) -> void:
	if not anim.has_animation(nombre) or (anim.current_animation == nombre and Eventos.CLIPS[nombre].bucle):
		return
	if ATAQUES.has(_clip) and _t < float(SIGUE[_clip]):      # le cortaron el ataque antes de soltar: esa flecha no sale
		fx.corta()
		for q in get_children():
			if q.has_meta("corta"): q.queue_free()
	_clip = nombre
	_t = 0.0
	_sale = global_position
	_cerca = _pies_del_enemigo()
	anim.play(nombre, mezcla)
	anim.seek(0.0)
	_rato = randf_range(6.0, 12.0)
	_callar()
	_sucede(-0.0001, 0.0)


func clip() -> StringName: return _clip


## Le pegaron ahí (en el mundo): se le enciende el pelo de ese lugar. La animación la pide el juego aparte (recibir_golpe) si corresponde.
func golpe_en(donde: Vector3) -> void:
	_mat.set_shader_parameter("golpe", donde)
	_v.golpe_f = 1.4
	_v.flash_blanco = 0.55


func _sucede(de: float, a: float) -> void:
	var d: Dictionary = Eventos.CLIPS.get(_clip, {})
	for e in d.get("sonidos", []):
		if float(e[0]) > de and float(e[0]) <= a and con_sonido:
			if str(e[1]).ends_with("_loop"):
				_en_bucle(e[1], float(e[2]))
			else:
				suena(e[1], float(e[2]), null, randf_range(0.95, 1.06) if e[1] in [&"suelta", &"tensa_corta", &"casco_1", &"casco_2"] else 1.0)
	for e in d.get("efectos", []):
		if float(e[0]) > de and float(e[0]) <= a and con_efectos:
			fx.efecto(e[1])
	for e in d.get("eventos", []):
		if float(e[0]) > de and float(e[0]) <= a:
			match e[1]:
				&"golpe_recibido":
					if _v.golpe_f < 0.5: golpe_en(global_transform * Vector3(0, 0.62, 0.50))
				&"gasta_flores": poner_flores(0)
				&"caida":
					if _clip == &"ko": poner_flores(0)
			evento.emit(_clip, e[1])


func _process(dt: float) -> void:
	var dura: float = Eventos.CLIPS[_clip].dura
	var antes := _t
	if anim.is_playing() and anim.current_animation == _clip:
		var p := anim.current_animation_position
		if p < antes - 0.001 and Eventos.CLIPS[_clip].bucle:
			_sucede(antes, dura)
			_sucede(-0.0001, p)
		elif p > antes:
			_sucede(antes, p)
		_t = p
	elif antes < dura:                                     # terminó
		_sucede(antes, dura + 1.0)
		_t = dura
		termino.emit(_clip)
		if vuelve and _t >= dura and not Eventos.CLIPS[_clip].bucle and not SE_QUEDA.has(_clip):
			anima(&"idle", 0.20)
	if se_mueve and ATAQUES.has(_clip): _viaja(dt)
	if _clip == &"idle" and se_entretiene:
		_rato -= dt
		if _rato <= 0.0:
			var q: StringName = RATOS[randi() % RATOS.size()]
			if q == &"estornudo" and flores < 3: q = &"vigilancia"      # sin flores no hay alergia
			anima(q, 0.25)
	_marca_queda -= dt
	_pintar(dt)
	_mirar(dt)
	_apuntar(dt)
	if _clip == &"marca": _vuela_saeta()
	_flores(dt)


# ------------------------------------------------------------------ hacia el enemigo
func _pies_del_enemigo() -> Vector3:
	if enemigo is Vector3: return enemigo
	if is_instance_valid(enemigo) and enemigo is Node3D: return (enemigo as Node3D).global_position
	return global_position + global_basis.z.normalized() * alcance


func _viaja(dt: float) -> void:
	if _vale(enemigo) and _t <= float(SIGUE[_clip]): _cerca = _pies_del_enemigo()
	var d := (_cerca - global_position) * Vector3(1, 0, 1)
	if d.length() > 0.1 and _t < float(SIGUE[_clip]) + 0.2:
		rotation.y = lerp_angle(rotation.y, atan2(d.x, d.z), 1.0 - exp(-13.0 * dt))
	if _clip == &"brinco":
		var f := (_cerca - _sale) * Vector3(1, 0, 1)
		f = f.normalized() if f.length() > 0.05 else global_basis.z.normalized()
		var u := clampf((_t - 0.195) / 0.71, 0.0, 1.0)
		var p := _sale - f * retrocede * (u * 0.55 + 0.45 * smoothstep(0.0, 1.0, u))
		if ground_height.is_valid(): p.y = ground_height.call(p.x, p.z)
		else: p.y = _sale.y
		global_position = p


## Si ese enemigo es el que Saeta marcó y la marca todavía le dura.
func esta_marcado(q: Variant) -> bool:
	return _marca_queda > 0.0 and _vale(q) and _vale(_marcado) and typeof(q) == typeof(_marcado) and q == _marcado


func avisa(ataque: StringName, donde: Vector3, a_quien: Variant, parte := 0) -> void:
	if ataque == &"marca":
		_marcado = a_quien if _vale(a_quien) else null
		_marca_queda = dura_marca
	pega.emit(ataque, donde, a_quien if _vale(a_quien) else null, parte)
	if se_florece and ataque != &"primavera" and parte == 0: florece()


## Dónde está un hueso, en el mundo.
func hueso(n: String, mas := Vector3.ZERO) -> Vector3:
	return esqueleto.global_transform * (esqueleto.get_bone_global_pose(_h[n]) * mas)


## Hacia dónde apunta la flecha que está en la cuerda, en el mundo.
func punteria() -> Vector3:
	return ((esqueleto.global_basis * esqueleto.get_bone_global_pose(_h["Flecha"]).basis) * Vector3.BACK).normalized()


## Un Node3D, un Vector3 o nada, como lugar del mundo. alto: a qué altura apuntarle si es un nodo.
func punto(q: Variant, alto := 0.55) -> Vector3:
	if q is Vector3: return q
	if is_instance_valid(q) and q is Node3D: return (q as Node3D).global_position + Vector3.UP * alto
	return global_transform * Vector3(0, alto, 0) + global_basis.z.normalized() * alcance


static func _pul(t: float, a: float, b: float, c: float, d: float) -> float:
	return smoothstep(a, b, t) * (1.0 - smoothstep(c, d, t))


# ------------------------------------------------------------------ lo que se enciende
func _pintar(dt: float) -> void:
	var t := _t
	var reloj := Time.get_ticks_msec() * 0.001
	var llena := flores >= COPIHUES.size()
	var lat := 0.5 + 0.5 * sin(reloj * 2.6)
	var sa := 1.1 if llena else 0.0
	var sf := (0.50 + 0.22 * lat) if llena else 0.0
	var cu := 0.55 + 0.25 * lat if llena else 0.22 + 0.06 * lat
	var fl := (0.55 + 0.30 * lat) if llena else 0.0
	var pu := 0.70 + 0.03 * sin(reloj * 0.9)
	var oj := 0.0
	var rapido := 14.0
	match _clip:
		&"flecha":
			sa = maxf(sa, 1.1 * smoothstep(0.05, 0.36, t)); sf = maxf(sf, 0.85 * _pul(t, 0.04, 0.16, 0.44, 0.70)); cu = 1.3 * _pul(t, 0.06, 0.30, 0.44, 0.75) + 0.25; pu = 0.48; rapido = 26.0
		&"abanico":
			sa = maxf(sa, 1.1 * smoothstep(0.10, 0.60, t)); sf = maxf(sf, 1.05 * _pul(t, 0.08, 0.40, 0.76, 1.10)); cu = 1.6 * _pul(t, 0.12, 0.55, 0.76, 1.10) + 0.25; pu = 0.44; oj = 0.4 * _pul(t, 0.2, 0.5, 0.8, 1.1); rapido = 24.0
		&"lluvia":
			sa = maxf(sa, 1.1 * smoothstep(0.25, 0.84, t)); sf = maxf(sf, 1.05 * _pul(t, 0.25, 0.60, 0.98, 1.40)); cu = 1.6 * _pul(t, 0.30, 0.80, 0.98, 1.40) + 0.25; pu = 0.50; rapido = 24.0
		&"brinco":
			sa = maxf(sa, 1.1 * smoothstep(0.18, 0.48, t)); sf = maxf(sf, 0.95 * _pul(t, 0.16, 0.34, 0.58, 0.85)); cu = 1.4 * _pul(t, 0.20, 0.44, 0.58, 0.85) + 0.25; pu = 0.46; rapido = 26.0
		&"primavera":
			var k := _pul(t, 0.35, 1.45, 2.04, 2.5)
			sa = 1.15 if llena else 1.15 * smoothstep(0.3, 1.2, t); sf = 0.4 + 1.25 * k; cu = 0.5 + 1.8 * k; fl = maxf(0.55, 1.3 * k) if t < 2.02 else 0.0; pu = lerpf(0.60, 0.34, k); oj = 1.0 * k; rapido = 16.0
			if t > 2.06: sf = 0.9 * (1.0 - smoothstep(2.06, 2.9, t))
		&"marca": pu = 0.60
		&"enojo": pu = 0.36; oj = 0.25 * _pul(t, 0.6, 0.9, 1.3, 1.7)
		&"sorpresa": pu = 0.42
		&"recibir_golpe": pu = 0.45
		&"miedo": pu = 0.40 + 0.03 * sin(t * 50.0)
		&"afecto", &"curiosidad", &"tristeza": pu = 0.96
		&"alegria", &"victoria", &"reverencia": pu = 0.85
		&"aturdido": pu = 0.50 + 0.2 * sin(t * 7.0)
	for q in [["savia", sa], ["savia_f", sf], ["cuerda_luz", cu], ["flor_luz", fl], ["pupila", pu], ["ojo_luz", oj]]:
		_v[q[0]] = lerpf(_v[q[0]], q[1], 1.0 - exp(-dt * rapido))
	_v.erizo = lerpf(_v.erizo, 0.9 * _pul(t, 0.05, 0.12, 0.8, 1.2) if _clip in [&"sorpresa", &"miedo", &"enojo"] else 0.0, 1.0 - exp(-dt * 14.0))
	_v.golpe_f = maxf(0.0, _v.golpe_f - dt * 3.0)
	_v.flash_blanco = maxf(0.0, _v.flash_blanco - dt * 4.0)
	for q in _v: _mat.set_shader_parameter(q, _v[q])
	if llena and con_efectos and calidad < 3 and _clip != &"primavera":
		_caen -= dt
		if _caen <= 0.0:
			_caen = randf_range(0.35, 0.7)
			fx.efecto(&"petalito")


## Cada copihue se abre de un salto, cuelga siempre hacia abajo y se mece con lo que él haga.
func _flores(dt: float) -> void:
	var deshoja := _clip == &"primavera" and _t > 0.50 and _t < 2.02      # los va soltando de a uno: esa fuerza pasa a la flecha
	var paso := minf(dt, 0.04)
	for k in COPIHUES.size():
		var meta := 1.0 if k < flores else 0.0
		if deshoja and _t > 0.62 + 0.15 * k: meta = 0.0
		_flor_v[k] += ((meta - _flor[k]) * 210.0 - _flor_v[k] * 13.0) * paso
		_flor[k] = maxf(0.0, _flor[k] + _flor_v[k] * paso)
		var i: int = _h[COPIHUES[k]]
		esqueleto.set_bone_pose_scale(i, Vector3.ONE * maxf(0.001, _flor[k]))
		if _flor[k] < 0.02 or calidad >= 3:
			_punta[k] = Vector3.INF
			continue
		var madre := esqueleto.global_transform * esqueleto.get_bone_global_pose(esqueleto.get_bone_parent(i))
		var o := madre * esqueleto.get_bone_pose_position(i)
		var es := madre.basis.get_scale().x
		var abajo := o + Vector3.DOWN * LARGO_FLOR * es
		if _punta[k] == Vector3.INF or _punta[k].distance_to(abajo) > 0.6:
			_punta[k] = abajo
			_punta_v[k] = Vector3.ZERO
		_punta_v[k] += ((abajo - _punta[k]) * 150.0 - _punta_v[k] * 5.5) * paso
		_punta[k] += _punta_v[k] * paso
		var d := madre.basis.orthonormalized().inverse() * (_punta[k] - o)
		if d.length() > 0.001:
			esqueleto.set_bone_pose_rotation(i, Quaternion(Vector3.DOWN, d.normalized()) if d.normalized().dot(Vector3.DOWN) > -0.98 else Quaternion.IDENTITY)


# ------------------------------------------------------------------ él mira a su dueño; ella, al enemigo
## La rotación que dejó la animación en ese hueso. Si la animación ya terminó y nadie volvió a escribir la pose, la guardada: si no, se acumula.
func _de_la_animacion(n: String) -> Quaternion:
	var ahora := esqueleto.get_bone_pose_rotation(_h[n])
	if not (_puse.has(n) and ahora.is_equal_approx(_puse[n])):
		_base[n] = ahora
	return _base[n]


func _pone(n: String, q: Quaternion) -> void:
	esqueleto.set_bone_pose_rotation(_h[n], q)
	_puse[n] = q


func _vale(q: Variant) -> bool: return q is Vector3 or (is_instance_valid(q) and q is Node3D)      # en ese orden: preguntarle qué es a algo ya borrado da error


func _angulos(hasta: Vector3, desde := Vector3(0, 1.0, 0.35)) -> Vector2:
	var d := global_basis.inverse() * (hasta - global_transform * desde)
	return Vector2(atan2(d.x, d.z), atan2(d.y, Vector2(d.x, d.z).length()))


func _mirar(dt: float) -> void:
	var cuida := is_instance_valid(mira_a)
	var pelea := _vale(enemigo)
	var calma: float = TRANQUILO.get(_clip, 0.0)
	var meta := Vector2.ZERO
	var ojos := Vector2.ZERO
	if calma > 0.0 and (pelea or cuida):
		var a := _angulos(mira_a.global_position + Vector3.UP * 0.9 if cuida else punto(enemigo))
		if absf(a.x) < 2.3:
			meta = Vector2(clampf(a.x, -1.05, 1.05), clampf(a.y, -0.45, 0.45)) * calma
			ojos = Vector2(clampf(a.x - meta.x * 0.90, -0.30, 0.30), clampf(a.y - meta.y * 0.85, -0.18, 0.18)) * calma
	_mirada = _mirada.lerp(meta, 1.0 - exp(-dt * 3.6))
	_tiron -= dt
	if _tiron <= 0.0:
		_tiron = randf_range(0.5, 1.6)
		_ojos_meta = ojos + Vector2(randf_range(-0.04, 0.04), randf_range(-0.02, 0.02)) * calma
	_ojos = _ojos.lerp(_ojos_meta if calma > 0.0 else Vector2.ZERO, 1.0 - exp(-dt * 24.0))
	if _mirada.length() > 0.002:
		for q in [["Cuello_1", Vector2(0.24, 0.10)], ["Cuello_2", Vector2(0.30, 0.25)], ["Cabeza", Vector2(0.40, 0.60)]]:
			var a: Vector2 = _mirada * (q[1] as Vector2)
			_pone(q[0], (_de_la_animacion(q[0]) * Quaternion(Vector3.UP, a.x) * Quaternion(Vector3.RIGHT, -a.y)).normalized())
	if _ojos.length() > 0.004:
		for l in ["R", "L"]:
			_pone("Ojo_" + l, (Quaternion(Vector3.UP, _ojos.x) * Quaternion(Vector3.RIGHT, -_ojos.y) * _de_la_animacion("Ojo_" + l)).normalized())
	# ella: al enemigo si lo hay, a tirones, como todos los pájaros
	_ella_t -= dt
	if calma > 0.3 and pelea:
		if _ella_t <= 0.0:
			_ella_t = randf_range(0.5, 1.5)
			var a := _angulos(punto(enemigo), Vector3(0, 1.3, 0.35))
			_ella_meta = Vector2(clampf(wrapf(a.x - _mirada.x, -PI, PI), -1.9, 1.9), clampf(a.y, -0.5, 0.4)) * calma
	else: _ella_meta = Vector2.ZERO
	_ella = _ella.lerp(_ella_meta, 1.0 - exp(-dt * 18.0))
	if _ella.length() > 0.004:
		_pone("G_Cuello_2", (_de_la_animacion("G_Cuello_2") * Quaternion(Vector3.UP, _ella.x * 0.35)).normalized())
		_pone("G_Cabeza", (_de_la_animacion("G_Cabeza") * Quaternion(Vector3.UP, _ella.x * 0.65) * Quaternion(Vector3.RIGHT, -_ella.y)).normalized())


## Lo último antes de soltar: el cuello corrige lo que falte para que la flecha salga justo hacia el blanco.
func _apuntar(dt: float) -> void:
	var meta := Vector2.ZERO
	if APUNTA.has(_clip) and _vale(enemigo):
		var q: Array = APUNTA[_clip]
		var w := _pul(_t, q[0], q[1], q[2], q[3])
		if w > 0.0:
			var i := global_basis.inverse()
			var va := i * punteria()
			var ir := i * (punto(enemigo) - hueso("Flecha"))
			var falta := Vector2(wrapf(atan2(ir.x, ir.z) - atan2(va.x, va.z), -PI, PI), atan2(ir.y, Vector2(ir.x, ir.z).length()) - atan2(va.y, Vector2(va.x, va.z).length()))
			meta = Vector2(clampf(falta.x, -0.6, 0.6), clampf(falta.y, -0.5, 0.4)) * w
	_apunte = _apunte.lerp(meta, 1.0 - exp(-dt * 30.0))
	if _apunte.length() > 0.002:
		for q in [["Cuello_1", 0.22], ["Cuello_2", 0.33], ["Cabeza", 0.45]]:
			_pone(q[0], (_de_la_animacion(q[0]) * Quaternion(Vector3.UP, _apunte.x * float(q[1])) * Quaternion(Vector3.RIGHT, -_apunte.y * float(q[1]))).normalized())


## «Ese». En «marca» Saeta vuela de verdad hasta el enemigo y vuelve: la animación bate las alas y esto la lleva.
func _vuela_saeta() -> void:
	if _t < 0.24 or _t > 1.70: return
	var c := esqueleto.global_transform * esqueleto.get_bone_global_pose(_h["Cabeza"])
	var casa := c * (esqueleto.get_bone_rest(_h["Garza"]).origin)
	var es := global_basis.get_scale().x
	var f := ((_cerca - global_position) * Vector3(1, 0, 1)).normalized()
	var blanco := (punto(enemigo, 1.0) if _vale(enemigo) else _cerca + Vector3.UP) - f * 0.30 * es
	var ida := smoothstep(0.26, 0.86, _t)
	var vta := smoothstep(0.94, 1.62, _t)
	var lado := f.cross(Vector3.UP)
	var p: Vector3
	var va: Vector3
	if _t < 0.90:
		p = casa.lerp(blanco, ida) + Vector3.UP * 0.75 * es * sin(PI * minf(1.0, ida * 1.05)) + lado * 0.30 * es * sin(PI * ida)
		va = f
	else:
		p = blanco.lerp(casa, vta) + Vector3.UP * 0.85 * es * sin(PI * vta) - lado * 0.45 * es * sin(PI * vta)
		va = f.lerp(-f, smoothstep(0.92, 1.12, _t)).lerp(f, smoothstep(1.38, 1.60, _t))
		if va.length() < 0.2: va = lado
	var b := Basis.looking_at(-va.normalized(), Vector3.UP)
	var inclina := 0.55 * _pul(_t, 0.30, 0.45, 0.70, 0.84) + 0.75 * _pul(_t, 0.78, 0.86, 0.90, 1.0) + 0.45 * _pul(_t, 1.05, 1.2, 1.45, 1.6)
	b = b * Basis(Vector3.RIGHT, inclina)
	var u := _pul(_t, 0.24, 0.30, 1.60, 1.70)
	var loc := c.affine_inverse() * Transform3D(b.scaled(c.basis.get_scale()), p)
	var i: int = _h["Garza"]
	esqueleto.set_bone_pose_position(i, esqueleto.get_bone_pose_position(i).lerp(loc.origin, u))
	esqueleto.set_bone_pose_rotation(i, esqueleto.get_bone_pose_rotation(i).slerp(loc.basis.get_rotation_quaternion(), u))


# ------------------------------------------------------------------ los sonidos
func _sonido(nombre: StringName) -> AudioStream:
	if not _sonidos.has(nombre):
		var base: String = (get_script() as Script).resource_path.get_base_dir() + "/sonidos/" + String(nombre)
		_sonidos[nombre] = null
		for ext in [".ogg", ".wav"]:
			if ResourceLoader.exists(base + ext):
				_sonidos[nombre] = load(base + ext)
				break
	return _sonidos[nombre]


func suena(nombre: StringName, volumen := 0.7, donde: Variant = null, tono := 1.0) -> void:
	var s := _sonido(nombre)
	if s == null or not is_inside_tree() or not con_sonido:
		return
	var p := AudioStreamPlayer3D.new()
	p.stream = s
	p.volume_db = linear_to_db(clampf(volumen, 0.001, 1.0))
	p.pitch_scale = tono
	p.unit_size = 2.0
	p.max_distance = 24.0
	p.finished.connect(p.queue_free)
	if nombre in [&"tensa", &"tensa_corta", &"carga"]: p.set_meta("corta", true)
	if donde is Vector3:
		p.top_level = true
	add_child(p)
	if donde is Vector3:
		p.global_position = donde
	p.play()


func _en_bucle(nombre: StringName, volumen: float) -> void:
	if is_instance_valid(_bucle) and _bucle.get_meta("cual", &"") == nombre:
		return                                               # ya está sonando: una vuelta más de la misma animación
	_callar()
	var s := _sonido(nombre)
	if s == null:
		return
	s = s.duplicate()
	if s is AudioStreamOggVorbis:
		s.loop = true
	_bucle = AudioStreamPlayer3D.new()
	_bucle.stream = s
	_bucle.volume_db = linear_to_db(clampf(volumen, 0.001, 1.0))
	_bucle.unit_size = 2.0
	_bucle.max_distance = 12.0
	_bucle.set_meta("cual", nombre)
	add_child(_bucle)
	_bucle.play()


func _callar() -> void:
	if is_instance_valid(_bucle):
		_bucle.queue_free()
	_bucle = null
