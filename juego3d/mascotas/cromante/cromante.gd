extends Node3D
## Cromante, el camaleón mago, listo para usar: el modelo, su piel que cambia de color, sus sonidos y sus hechizos, todo a tiempo con cada animación.
##
##     var c := preload("res://cromante/cromante.gd").new()
##     add_child(c)
##     c.mira_a = jugador                    # un ojo cuida a su dueño...
##     c.enemigo = el_monstruo               # ...y el otro no le quita la vista al enemigo
##     c.basico()                            # el ataque básico: ¡ptui!, un globo de pintura. Sin espera; se puede llamar todo el rato mientras se recargan los demás
##     c.anima(&"brasa")                     # cualquiera de sus 34 animaciones; cambian de color, suenan y largan sus hechizos solas
##     c.pega.connect(func(hechizo, donde, a_quien, parte): ...)   # en ese instante el juego hace el daño
##
## Nace sin color: cada color se lo presta un elemento, y mirándolo se sabe qué va a tirar. Cada elemento que usa le prende una gema del sombrero; con las tres
## prendidas (gemas_listas()) puede tirar «prisma», que las gasta.
## No decide nada del combate: ni daño, ni vida, ni a quién le pega. El frente es +Z y el ancla está en el suelo.
signal evento(clip: StringName, que: StringName)
signal termino(clip: StringName)
## Algo suyo llegó: qué hechizo, dónde, a quién (el Node3D o Vector3 de «enemigo» o «encadena») y qué parte es (el copo pega al ir y al volver;
## la centella, 0 1 2 al saltar; el prisma, 0 a 4 mientras quema y 9 el estallido; el escupo, 0). Acá el juego hace el daño.
signal pega(hechizo: StringName, donde: Vector3, a_quien: Variant, parte: int)

const MODELO := preload("Cromante.glb")
const PIEL := preload("piel_cromante.gdshader")
const Colores := preload("colores.gd")
const Eventos := preload("eventos.gd")
const Efectos := preload("efectos/cromante_vfx.gd")
const T_DIBUJOS := preload("dibujos.png")
const T_CELDAS := preload("celdas.png")
const SE_QUEDA: Array[StringName] = [&"ko"]                # termina y se queda así hasta que le pidan otra cosa
const RATOS: Array[StringName] = [&"vigilancia", &"olfatear", &"curiosidad", &"antojo", &"estornudo"]
const TRANQUILO := {&"idle": 1.0, &"caminar": 0.7, &"alegria": 0.4, &"afecto": 0.5, &"tristeza": 0.2, &"olfatear": 0.4}
const BASICO := &"escupo"                                 # así se llama su ataque básico cuando avisa con «pega»
const ALCANCE_BASICO := 7.0                                # a cuántos bloques conviene que esté el enemigo para usarlo
const PINTURAS: Array[Color] = [Color(1.0, 0.30, 0.80), Color(0.46, 0.86, 0.18), Color(0.54, 0.34, 1.0), Color(1.0, 0.58, 0.10), Color(0.08, 0.80, 0.76)]      # de qué color escupe, en este orden: ninguno es de un elemento
const ENCADENA := {&"escupo_1": 0.48, &"escupo_2": 0.48, &"lenguetazo": 0.84, &"brasa": 1.25, &"copo": 2.20, &"centella": 1.25, &"prisma": 3.05}      # desde qué segundo puede empezar otro ataque
const NO_PUEDE: Array[StringName] = [&"ko", &"levantarse", &"aturdido", &"dormir", &"despertar"]
const APUNTA := {&"escupo_1": [0.0, 0.10, 0.34, 0.62], &"escupo_2": [0.0, 0.10, 0.34, 0.62], &"lenguetazo": [0.05, 0.20, 0.50, 0.80], &"brasa": [0.55, 0.75, 1.05, 1.3], &"copo": [0.5, 0.72, 1.35, 1.6], &"centella": [0.45, 0.68, 1.0, 1.2], &"prisma": [0.3, 0.7, 2.7, 3.1]}
const ELEMENTO := {&"brasa": &"fuego", &"copo": &"hielo", &"centella": &"rayo", &"prisma": &"prisma"}
const GEMA := {&"fuego": 0, &"hielo": 1, &"rayo": 2}
const LENGUA: Array[String] = ["Lengua_1", "Lengua_2", "Lengua_3", "Lengua_Punta"]
const OJO := Vector3(0.70, 0.10, 0.71)                     # hacia dónde mira el ojo derecho en reposo (cromante.py)
const TOPE_OJO := 0.95

## Como en el juego: 0 completa, 3 la de los celulares viejos.
var calidad := 0: set = poner_calidad
var anim: AnimationPlayer
var esqueleto: Skeleton3D
var fx: Node3D
## A quién cuida (null = a nadie). Lo sigue con el ojo que tenga más cerca, y con la cabeza cuando está tranquilo.
var mira_a: Node3D
## A quién le pelea: un Node3D o un Vector3 del mundo. Los hechizos salen hacia ahí. null = hacia adelante.
var enemigo: Variant = null
## A quiénes más salta la centella, en orden (Node3D o Vector3). Lo decide el juego.
var encadena: Array = []
## Que haga cosas solo mientras espera: huele con la lengua, vigila, estornuda y cambia de color, casi se come a Chispa.
var se_entretiene := true
## Al terminar una animación que no es de bucle, vuelve sola a la espera.
var vuelve := true
var con_sonido := true
var con_efectos := true
## La luciérnaga. Sin ella el prisma se queda sin luz.
var con_chispa := true
## Que cada elemento que usa le prenda su gema. Si es false, las prende el juego con prende().
var gemas_solas := true
## El color que le chupa al enemigo con la lengua: un Color cualquiera (el del monstruo) o un nombre de colores.gd.
var color_robado: Variant = &"hoja"
## De qué color queda cuando estornuda (&"" = al azar).
var color_estornudo: StringName = &""
## Cuántos segundos le dura puesto el color del último hechizo.
var dura_color := 2.4
## Altura del suelo en (x, z), para que lo que queda en el piso siga el terreno. Opcional.
var ground_height := Callable(): set = _poner_suelo

var _mat := ShaderMaterial.new()
var _pieles := {}
var _h := {}
var _puse := {}
var _base := {}
var _clip: StringName = &""
var _t := 0.0
var _sonidos := {}
var _bucle: AudioStreamPlayer3D
var _rato := 5.0
var _color_antes: StringName = &"perla"
var _color: StringName = &"perla"
var _cambia := 1.0
var _cambia_dura := 0.5
var _vuelta := -1.0
var _gema := [0.0, 0.0, 0.0]
var _gema_pop := [0.0, 0.0, 0.0]
var _v := {"brasa": 0.0, "bolsa": 0.0, "prisma_luz": 0.25, "luci": 1.0, "camufla": 0.0, "golpe_f": 0.0, "flash_blanco": 0.0}
var _prisma_col := Color(1, 1, 1, 0)
var _oculto := false
var _mirada := Vector2.ZERO
var _ojo_d := {"R": Quaternion.IDENTITY, "L": Quaternion.IDENTITY}
var _ojo_meta := {"R": Quaternion.IDENTITY, "L": Quaternion.IDENTITY}
var _ojo_w := {"R": 0.0, "L": 0.0}
var _tiron := {"R": 0.0, "L": 0.0}
var _luz: OmniLight3D
var _largo_lengua := 0.0
var _pintura := -1
var _lado := 0


func _init() -> void:
	process_priority = 10                                  # después de la animación


func _ready() -> void:
	var m: Node3D = MODELO.instantiate()
	add_child(m)
	anim = m.find_children("*", "AnimationPlayer", true, false)[0]
	esqueleto = m.find_children("*", "Skeleton3D", true, false)[0]
	_mat.shader = PIEL
	_mat.set_shader_parameter("dibujos", T_DIBUJOS)
	_mat.set_shader_parameter("celdas", T_CELDAS)
	_mat.set_shader_parameter("celdas_suaves", T_CELDAS)
	for q in m.find_children("*", "MeshInstance3D", true, false):
		q.material_override = _mat
		q.custom_aabb = AABB(Vector3(-1.4, -0.3, -1.6), Vector3(2.8, 2.8, 5.4))
		_pieles[str(q.name)] = q
	for c in Eventos.CLIPS:
		if anim.has_animation(c):
			anim.get_animation(c).loop_mode = Animation.LOOP_LINEAR if Eventos.CLIPS[c].bucle else Animation.LOOP_NONE
	for i in esqueleto.get_bone_count():
		_h[esqueleto.get_bone_name(i)] = i
	fx = Efectos.new()
	fx.name = "CromanteVFX"
	add_child(fx)
	fx.mago = self
	fx.ground_height = ground_height
	_luz = OmniLight3D.new()                                # la lucecita de Chispa: de noche alumbra de verdad
	_luz.light_color = Color(1.0, 0.94, 0.55)
	_luz.omni_range = 2.4
	_luz.light_energy = 0.0
	_luz.shadow_enabled = false
	add_child(_luz)
	_filas()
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


# ------------------------------------------------------------------ animar
## El ataque básico: un globo de pintura, cada vez de otro color, y él se pone del color que escupe. Si todavía está ocupado, no hace nada y devuelve false.
func basico() -> bool:
	if not puede_atacar(): return false
	_pintura = (_pintura + 1) % PINTURAS.size()
	_lado = 1 - _lado
	anima([&"escupo_1", &"escupo_2"][_lado], 0.08)
	tinie(Colores.robado(pintura()), 0.22, -1.0)
	return true


## De qué color es el último globo que escupió.
func pintura() -> Color: return PINTURAS[maxi(_pintura, 0)]


## Si puede empezar un ataque ahora mismo (no está en medio de otro, ni en el suelo).
func puede_atacar() -> bool:
	return not NO_PUEDE.has(_clip) and not (ENCADENA.has(_clip) and _t < float(ENCADENA[_clip]))


func anima(nombre: StringName, mezcla := 0.16) -> void:
	if not anim.has_animation(nombre) or (anim.current_animation == nombre and Eventos.CLIPS[nombre].bucle):
		return
	if _clip == &"prisma" and nombre != &"prisma" and _t < 2.66:      # le cortaron el hechizo: el rayo se apaga ahí mismo y no gasta las gemas
		fx.corta()
		for q in get_children():
			if q.has_meta("rayo"): q.queue_free()
	_clip = nombre
	_t = 0.0
	anim.play(nombre, mezcla)
	if anim.current_animation_position > 0.0:
		anim.seek(0.0)
	_rato = randf_range(4.0, 9.0)
	_callar()
	if not Eventos.CLIPS[nombre].get("oculto", false) and _oculto:
		_oculto = false
	if Eventos.CLIPS[nombre].get("colores", []).is_empty() and _color != &"perla" and _vuelta < 0.0:
		_vuelta = dura_color if GEMA.has(_color) or str(_color).begins_with("robado_") else 0.35
	_sucede(-0.0001, 0.0)


func clip() -> StringName: return _clip


## Le pegaron ahí (en el mundo): las escamas de ese lugar se encienden. La animación la pide el juego aparte (recibir_golpe) si corresponde.
func golpe_en(donde: Vector3) -> void:
	_mat.set_shader_parameter("golpe", donde)
	_v.golpe_f = 1.4
	_v.flash_blanco = 0.55


func _sucede(de: float, a: float) -> void:
	var d: Dictionary = Eventos.CLIPS.get(_clip, {})
	for e in d.get("colores", []):
		if float(e[0]) > de and float(e[0]) <= a:
			var c: StringName = e[1]
			if c == &"robado": c = nombre_robado()
			elif c == &"azar" and color_estornudo != &"": c = color_estornudo
			elif c == &"azar": c = [&"alegria", &"hoja", &"carino", &"rayo", &"hielo", &"fuego", &"enojo"].filter(func(q: StringName) -> bool: return q != _color)[randi() % 6]
			tinie(c, float(e[2]), float(e[3]))
	for e in d.get("sonidos", []):
		if float(e[0]) > de and float(e[0]) <= a and con_sonido:
			if str(e[1]).ends_with("_loop"):
				_en_bucle(e[1], float(e[2]))
			else:
				suena(e[1], float(e[2]), null, randf_range(0.93, 1.08) if e[1] == &"escupo" else 1.0)
	for e in d.get("efectos", []):
		if float(e[0]) > de and float(e[0]) <= a and con_efectos:
			fx.efecto(e[1])
	for e in d.get("eventos", []):
		if float(e[0]) > de and float(e[0]) <= a:
			match e[1]:
				&"golpe_recibido":
					if _v.golpe_f < 0.5:
						golpe_en(global_transform * Vector3(0, 0.62, 0.72))
				&"gema_fuego", &"gema_hielo", &"gema_rayo":
					if gemas_solas: prende(StringName(str(e[1]).trim_prefix("gema_")))
				&"gasta_gemas": apaga_gemas()
				&"oculto": _oculto = true
				&"visible": _oculto = false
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
			anima(&"idle", 0.22)
	if _clip == &"idle" and se_entretiene and not _oculto:
		_rato -= dt
		if _rato <= 0.0:
			anima(RATOS[randi() % RATOS.size()], 0.25)
	_pintar(dt)
	_mirar_a_los_dos(dt)
	_apuntar_la_lengua()
	if not con_chispa:
		esqueleto.set_bone_pose_scale(_h["Chispa"], Vector3.ONE * 0.001)
	_luz.visible = con_chispa and calidad < 2
	if _luz.visible:
		_luz.global_position = hueso("Chispa_Luz")
		_luz.light_energy = 0.20 * _v.luci * (1.0 - _v.camufla)


func avisa(hechizo: StringName, donde: Vector3, a_quien: Variant, parte := 0) -> void:
	pega.emit(hechizo, donde, a_quien if _vale(a_quien) else null, parte)


## Dónde está un hueso, en el mundo.
func hueso(n: String, mas := Vector3.ZERO) -> Vector3:
	return esqueleto.global_transform * (esqueleto.get_bone_global_pose(_h[n]) * mas)


## Un Node3D, un Vector3 o nada, como lugar del mundo. alto: a qué altura apuntarle si es un nodo.
func punto(q: Variant, alto := 0.55) -> Vector3:
	if q is Vector3: return q
	if is_instance_valid(q) and q is Node3D: return (q as Node3D).global_position + Vector3.UP * alto
	return global_transform * Vector3(0, alto, 4.0)


# ------------------------------------------------------------------ el color

## Cambia de color. sentido: 1 nace en la punta de la cola y corre hacia la cabeza, -1 entra por la boca, 2 escurre de arriba abajo, 0 por todos lados.
func tinie(c: StringName, dura := 0.5, sentido := 1.0) -> void:
	if not (Colores.TABLA.has(c) or str(c).begins_with("robado_")) or (c == _color and _cambia > 0.5):
		_vuelta = -1.0
		return
	if _cambia > 0.5: _color_antes = _color
	_color = c
	_cambia = 0.0
	_cambia_dura = maxf(dura, 0.02)
	_vuelta = -1.0
	_mat.set_shader_parameter("sentido", sentido)
	_filas()


func color() -> StringName: return _color
func nombre_robado() -> StringName: return Colores.robado(color_robado) if color_robado is Color else StringName(str(color_robado))


func _filas() -> void:
	var f := Colores.filas(_color_antes, _color)
	for q in f: _mat.set_shader_parameter(q, f[q])


## Las gemas del sombrero. Las prenden sus hechizos solos; el juego puede ponerlas a mano (por ejemplo al cargar la partida).
func prende(elemento: StringName) -> void:
	var i: int = GEMA[elemento]
	_gema[i] = 1.0
	_gema_pop[i] = 1.0
	if gemas_listas(): evento.emit(_clip, &"gemas_listas")


func apaga_gemas() -> void:
	_gema = [0.0, 0.0, 0.0]


func gemas_listas() -> bool: return _gema[0] + _gema[1] + _gema[2] > 2.5


static func _pul(t: float, a: float, b: float, c: float, d: float) -> float:
	return smoothstep(a, b, t) * (1.0 - smoothstep(c, d, t))


## Las luces de cada momento: la garganta, el prisma, Chispa, el cuerpo entero.
func _pintar(dt: float) -> void:
	var t := _t
	if _cambia < 1.0:
		_cambia = minf(1.0, _cambia + dt / _cambia_dura)
	elif _vuelta > 0.0:
		_vuelta -= dt
		if _vuelta <= 0.0: tinie(&"perla", 0.9, 1.0)
	_mat.set_shader_parameter("cambia", _cambia * _cambia * (3.0 - 2.0 * _cambia))
	var br := 0.0
	var bo := 0.0
	var pr := 0.22 + 0.06 * sin(Time.get_ticks_msec() * 0.0021)
	var lu := 1.0 + 0.10 * sin(Time.get_ticks_msec() * 0.0047)
	var pc := Color(1, 1, 1, 0)
	match _clip:
		&"brasa":
			br = 0.75 * _pul(t, 0.40, 0.80, 0.92, 1.30)
			bo = 1.35 * _pul(t, 0.28, 0.76, 0.88, 0.95) * (0.88 + 0.12 * sin(t * 50.0))
			pr = 1.3 * _pul(t, 0.03, 0.20, 0.42, 0.80)
			pc = Color(1.0, 0.36, 0.10, 0.85 * _pul(t, 0.03, 0.20, 0.42, 0.80))
			lu = 1.0 + 0.9 * _pul(t, 0.02, 0.14, 0.34, 0.60)
		&"copo":
			br = 0.45 * _pul(t, 0.30, 0.70, 0.90, 1.30)
			pr = 1.4 * _pul(t, 0.03, 0.20, 0.86, 1.20)
			pc = Color(0.45, 0.82, 1.0, 0.85 * _pul(t, 0.03, 0.20, 0.86, 1.20))
			lu = 1.0 + 0.9 * _pul(t, 0.02, 0.14, 0.60, 0.85)
		&"centella":
			var ch := 1.0 if sin(t * 71.0) + sin(t * 43.0) > -0.3 else 0.45
			br = 0.95 * _pul(t, 0.22, 0.72, 0.84, 1.15) * ch
			pr = 1.7 * _pul(t, 0.03, 0.20, 0.82, 1.10) * ch
			pc = Color(1.0, 0.90, 0.32, 0.85 * _pul(t, 0.03, 0.20, 0.82, 1.10))
			lu = 1.0 + 1.0 * _pul(t, 0.02, 0.14, 0.80, 1.05)
		&"prisma":
			br = 0.40 * _pul(t, 0.50, 1.05, 1.20, 1.30) + 0.85 * _pul(t, 1.26, 1.34, 2.60, 2.95) * (0.92 + 0.08 * sin(t * 61.0))
			pr = 0.3 + 1.7 * _pul(t, 0.45, 1.15, 2.64, 2.95)
			pc = Color(1, 1, 1, 0.75 * _pul(t, 0.60, 1.15, 2.64, 2.95))
			lu = 1.0 + 1.0 * _pul(t, 0.40, 0.90, 2.60, 2.95)
		&"dormir": lu = 0.55 + 0.25 * sin(t / 3.2 * TAU); pr = 0.05
		&"despertar": lu = 0.55 + 0.5 * smoothstep(0.9, 1.2, t)
		&"ko": lu = 1.0 + 0.8 * _pul(t, 1.35, 1.6, 5.0, 6.0) + 0.0; pr = 0.22 * (1.0 - smoothstep(0.9, 1.2, t))
		&"levantarse": lu = 1.8 - 0.8 * smoothstep(0.9, 1.4, t)
		&"afecto": lu = 1.0 + 0.6 * _pul(t, 0.4, 0.7, 1.5, 2.0)
		&"alegria", &"victoria": lu = 1.0 + 0.5 * _pul(t, 0.2, 0.4, 1.4, 1.9) * (0.6 + 0.4 * sin(t * 22.0))
		&"miedo": lu = 0.75 + 0.3 * sin(t * 43.0)
	_v.camufla = move_toward(_v.camufla, 0.97 if _oculto else 0.0, dt / (0.55 if _oculto else 0.22))
	for q in [["brasa", br], ["bolsa", bo], ["prisma_luz", pr], ["luci", lu]]:
		var k: float = 34.0 if float(q[1]) > float(_v[q[0]]) else 13.0
		_v[q[0]] = lerpf(_v[q[0]], q[1], 1.0 - exp(-dt * k))
	_v.golpe_f = maxf(0.0, _v.golpe_f - dt * 3.0)
	_v.flash_blanco = maxf(0.0, _v.flash_blanco - dt * 4.0)
	_prisma_col = _prisma_col.lerp(pc, 1.0 - exp(-dt * 18.0))
	for q in _v: _mat.set_shader_parameter(q, _v[q])
	if not con_chispa: _mat.set_shader_parameter("luci", 0.0)
	_mat.set_shader_parameter("prisma_color", _prisma_col)
	var g := Vector3.ZERO
	for i in 3:
		_gema_pop[i] = maxf(0.0, _gema_pop[i] - dt * 2.2)
		var meta: float = _gema[i] * (1.0 + 0.10 * sin(Time.get_ticks_msec() * 0.004 + i * 2.0)) + 1.3 * _gema_pop[i] * _gema_pop[i]
		g[i] = meta if meta > _gema_era[i] else lerpf(_gema_era[i], meta, 1.0 - exp(-dt * 8.0))
		_gema_era[i] = g[i]
	_mat.set_shader_parameter("gemas", g)
var _gema_era := [0.0, 0.0, 0.0]


# ------------------------------------------------------------------ un ojo para cada uno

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


func _mirar_a_los_dos(dt: float) -> void:
	var cuida := is_instance_valid(mira_a)
	var pelea := _vale(enemigo)
	var calma: float = TRANQUILO.get(_clip, 0.0)
	var fija := 0.0
	if APUNTA.has(_clip) and pelea:
		var a: Array = APUNTA[_clip]
		fija = _pul(_t, a[0], a[1], a[2], a[3])
	# la cabeza: hacia el enemigo si está peleando; si no, hacia su dueño
	var w := maxf(calma, fija)
	var meta := Vector2.ZERO
	if w > 0.0 and (pelea or cuida):
		var yo := global_transform * Vector3(0, 0.75, 0.5)
		var d := (punto(enemigo) if pelea else mira_a.global_position + Vector3.UP * 0.9) - yo
		if pelea and cuida and fija < 0.05:                   # si tiene a los dos, la cabeza queda en el medio y cada ojo se ocupa del suyo
			d = d.normalized() + (mira_a.global_position + Vector3.UP * 0.9 - yo).normalized() * 0.8 + global_basis.z.normalized() * 0.5
		d = global_basis.inverse() * d
		var lado := atan2(d.x, d.z)
		if absf(lado) < 2.2:
			meta = Vector2(clampf(lado, -0.95, 0.95), clampf(atan2(d.y, Vector2(d.x, d.z).length()), -0.45, 0.50)) * w
	_mirada = _mirada.lerp(meta, 1.0 - exp(-dt * (9.0 if fija > 0.0 else 4.0)))
	if _mirada.length() > 0.002:
		for q in [["Cuello", Vector2(0.38, 0.30)], ["Cabeza", Vector2(0.50, 0.55)]]:
			var a: Vector2 = _mirada * (q[1] as Vector2)
			_pone(q[0], (_de_la_animacion(q[0]) * Quaternion(Vector3.UP, a.x) * Quaternion(Vector3.RIGHT, -a.y)).normalized())
	# los ojos: el del lado de su dueño lo cuida a él, y el otro vigila al enemigo. Al pegar, los dos se ponen de acuerdo.
	var ca := esqueleto.global_transform * esqueleto.get_bone_global_pose(_h["Cabeza"])
	var cerca := "R"
	if cuida: cerca = "R" if (ca.affine_inverse() * mira_a.global_position).x > 0.0 else "L"
	for l in ["R", "L"]:
		var a_quien: Variant = null
		if fija > 0.05: a_quien = enemigo
		elif calma > 0.0:
			if cuida and l == cerca: a_quien = mira_a.global_position + Vector3.UP * 0.9
			elif pelea: a_quien = enemigo
		var peso := maxf(fija, calma) if a_quien != null else 0.0
		if a_quien != null:
			_tiron[l] -= dt
			if _tiron[l] <= 0.0 or fija > 0.05:              # mira a tirones, como un camaleón
				_tiron[l] = randf_range(0.15, 0.7)
				var n0 := (OJO * Vector3(1 if l == "R" else -1, 1, 1)).normalized()
				var ojo := esqueleto.global_transform * esqueleto.get_bone_global_pose(_h["Torreta_" + l]).origin
				var d := (ca.basis.inverse() * (punto(a_quien) - ojo)).normalized()
				var ej := n0.cross(d)
				var tope := TOPE_OJO if atan2(absf(d.x), d.z) < 0.78 else 0.18      # hacia afuera gira menos, para que la pupila no se le pierda de vista
				_ojo_meta[l] = Quaternion(ej.normalized(), minf(n0.angle_to(d), tope)) if ej.length() > 0.001 else Quaternion.IDENTITY
		_ojo_w[l] = lerpf(_ojo_w[l], peso, 1.0 - exp(-dt * 9.0))
		_ojo_d[l] = (_ojo_d[l] as Quaternion).slerp(_ojo_meta[l], 1.0 - exp(-dt * 28.0))
		if _ojo_w[l] > 0.004:
			_pone("Torreta_" + l, _de_la_animacion("Torreta_" + l).slerp(_ojo_d[l], _ojo_w[l]))


## La lengua se estira justo hasta el enemigo: la animación la lanza 2,6 bloques, acá se ajusta el largo y se apunta.
func _apuntar_la_lengua() -> void:
	_largo_lengua = 0.0
	var i: int = _h["Lengua_Punta"]
	var sale := esqueleto.get_bone_pose_position(i).z - esqueleto.get_bone_rest(i).origin.z
	if _clip != &"lenguetazo" or sale < 0.22: return
	_largo_lengua = sale
	if not _vale(enemigo): return
	var c := esqueleto.global_transform * esqueleto.get_bone_global_pose(_h["Lengua"])
	var d := c.affine_inverse() * punto(enemigo)
	var u := smoothstep(0.10, 0.60, sale / 2.7)
	var ej := Vector3(0, 0, 1).cross(d.normalized())
	if ej.length() > 0.001:
		esqueleto.set_bone_pose_rotation(_h["Lengua"], esqueleto.get_bone_pose_rotation(_h["Lengua"]) * Quaternion(ej.normalized(), minf(Vector3(0, 0, 1).angle_to(d), 0.7) * u))
	var f := lerpf(1.0, clampf((d.length() - 0.30) / 2.70, 0.10, 1.8), u)
	for b in LENGUA:
		var r := esqueleto.get_bone_rest(_h[b]).origin
		var p := esqueleto.get_bone_pose_position(_h[b])
		esqueleto.set_bone_pose_position(_h[b], Vector3(p.x, p.y, r.z + (p.z - r.z) * f))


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
	p.bus = &"Efectos"
	p.stream = s
	p.volume_db = linear_to_db(clampf(volumen, 0.001, 1.0))
	p.pitch_scale = tono
	p.unit_size = 2.0
	p.max_distance = 22.0
	p.finished.connect(p.queue_free)
	if nombre == &"prisma_junta" or nombre == &"prisma_rayo": p.set_meta("rayo", true)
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
	elif s is AudioStreamWAV:
		s.loop_mode = AudioStreamWAV.LOOP_FORWARD
		s.loop_begin = 0
		s.loop_end = int(s.get_length() * s.mix_rate)
	_bucle = AudioStreamPlayer3D.new()
	_bucle.bus = &"Efectos"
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
