extends Node3D
## Bastionte, el rinoceronte bastión, listo para usar: el modelo, su piel, sus sonidos y sus efectos, todo a tiempo con cada animación.
##
##     var b := preload("res://bastionte/bastionte.gd").new()
##     add_child(b)
##     b.basico()                            # el ataque básico: una cornada corta, un lado y después el otro. Sin espera; se puede llamar todo el rato
##     b.pega.connect(func(ataque, donde, a_quien, parte): ...)      # la cornada llegó: el juego hace el daño
##     b.anima(&"escudo")                    # cualquiera de sus 32 animaciones; suenan y largan sus efectos solas
##     b.evento.connect(func(clip, que): ...)   # «impacto_pisoton», «escudo_on»...: en ese instante el juego hace el daño o protege
##     b.mira_a = jugador                    # cuando está tranquilo lo sigue con la cabeza (y el vigía también)
##
## No decide nada del combate: ni daño, ni vida, ni a quién protege, ni cuánto dura un aturdimiento. El frente es +Z y el ancla está en el suelo, como en
## el V3. Los 22 huesos de antes se llaman igual, tienen los mismos ejes y Rig_Cabeza sigue siendo un nodo al que se le puede enganchar algo.
signal evento(clip: StringName, que: StringName)
signal termino(clip: StringName)
## Llegó la cornada del ataque básico: dónde y a quién (el Node3D o Vector3 de «enemigo»). Sus otros golpes avisan con «evento», como en el V3.
signal pega(ataque: StringName, donde: Vector3, a_quien: Variant, parte: int)

const MODELO := preload("Bastionte_V4.glb")
const PIEL := preload("piel_bastionte.gdshader")
const Efectos := preload("efectos/bastionte_vfx.gd")
const Eventos := preload("eventos.gd")
const S_PROA := preload("efectos/proa.gdshader")
const S_ESTELA := preload("efectos/estela.gdshader")
const T_RUIDO := preload("efectos/ruido.png")
const EN_BUCLE := [&"respiracion_loop", &"aturdido_loop", &"dormir_loop"]
const SE_QUEDA: Array[StringName] = [&"ko"]                # termina y se queda así hasta que le pidan otra cosa
const RATOS: Array[StringName] = [&"vigilancia", &"olfatear", &"curiosidad"]
const BASICO := &"cornada"                                # así se llama su ataque básico cuando avisa con «pega»
const ALCANCE_BASICO := 1.7                                # a cuántos bloques conviene que esté el enemigo para usarlo
const ENCADENA := {&"cornada_1": 0.54, &"cornada_2": 0.54, &"cuerno_barrido": 1.05, &"cuerno_estocada": 0.90, &"embestida": 2.05, &"pisoton": 1.20, &"provocacion": 1.65, &"escudo": 1.75, &"interceptar": 1.15}      # desde qué segundo puede empezar otro ataque
const NO_PUEDE: Array[StringName] = [&"ko", &"levantarse", &"aturdido", &"dormir", &"despertar"]
const TRANQUILO := {&"idle": 1.0, &"caminar": 0.65, &"alegria": 0.45, &"afecto": 0.55, &"tristeza": 0.25, &"miedo": 0.35}
const PUNTA := Vector3(0, 0.397, 0.162)                    # la punta del cuerno, desde su hueso (bastionte.py)
const PIE_CUERNO := Vector3(0, 0.21, 0.13)
const HOCICO := Vector3(0, 0.62, 1.02)

## Como en el juego: 0 completa, 3 la de los celulares viejos.
var calidad := 0: set = poner_calidad
var anim: AnimationPlayer
var esqueleto: Skeleton3D
## El pivote de la cabeza, con el nombre de siempre: Rig_Cabeza.
var cabeza: BoneAttachment3D
var fx: Node3D
## A quién sigue con la mirada cuando no está ocupado (null = a nadie).
var mira_a: Node3D
## A quién le pega con el ataque básico: un Node3D o un Vector3 del mundo. null = al que tenga adelante; lo decide el juego.
var enemigo: Variant = null
## Que haga cosas solo mientras espera: olfatea, vigila, ladea la cabeza.
var se_entretiene := true
## Al terminar una animación que no es de bucle, vuelve sola a la espera.
var vuelve := true
var con_sonido := true
var con_efectos := true
## El pajarito de la torre. Sin él queda el nido vacío.
var con_vigia := true
## Altura del suelo en (x, z), para que lo roto siga el terreno. Opcional.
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
var _v := {"oro": 0.0, "cuerno": 0.0, "apagado": 0.0, "golpe_f": 0.0}
var _ola := [-1.0, 0.0]
var _destello := 3.0
var _rato := 5.0
var _antes := Vector3.INF
var _arrastre := Vector3.ZERO
var _mirada := Vector2.ZERO
var _mirada_v := Vector2.ZERO
var _mirada_vm := Vector2.ZERO
var _tiron := 0.0
var _proa: MeshInstance3D
var _estela: MeshInstance3D
var _rastro: Array = []
var _lado := 0


func _init() -> void:
	process_priority = 10                                  # después de la animación


func _ready() -> void:
	var m: Node3D = MODELO.instantiate()
	add_child(m)
	anim = m.find_children("*", "AnimationPlayer", true, false)[0]
	esqueleto = m.find_children("*", "Skeleton3D", true, false)[0]
	_mat.shader = PIEL
	for q in m.find_children("*", "MeshInstance3D", true, false):
		q.material_override = _mat
		q.custom_aabb = AABB(Vector3(-1.4, -0.3, -1.5), Vector3(2.8, 2.6, 3.2))
		_pieles[str(q.name)] = q
	for c in Eventos.CLIPS:
		if anim.has_animation(c):
			anim.get_animation(c).loop_mode = Animation.LOOP_LINEAR if Eventos.CLIPS[c].bucle else Animation.LOOP_NONE
	for n in ["Rig_Cuello", "Rig_Cabeza", "Rig_Parpadeo_1", "Rig_Parpadeo_-1", "Vigia_Cabeza", "Cuerno", "Vigia"]:
		var i := esqueleto.find_bone(n)
		_h[n] = [i, esqueleto.get_bone_global_rest(i).basis.get_rotation_quaternion()]
	cabeza = BoneAttachment3D.new()
	cabeza.name = "Rig_Cabeza"
	esqueleto.add_child(cabeza)
	cabeza.bone_name = "Rig_Cabeza"
	fx = Efectos.new()
	fx.name = "BastionteVFX"
	add_child(fx)
	fx.ground_height = ground_height
	fx.anchor = self
	_armar_proa()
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
## El ataque básico: una cornada corta, un lado y después el otro. Si todavía está ocupado, no hace nada y devuelve false.
func basico() -> bool:
	if not puede_atacar(): return false
	_lado = 1 - _lado
	anima([&"cornada_1", &"cornada_2"][_lado], 0.08)
	return true


## Si puede empezar un ataque ahora mismo (no está en medio de otro, ni en el suelo).
func puede_atacar() -> bool:
	return not NO_PUEDE.has(_clip) and not (ENCADENA.has(_clip) and _t < float(ENCADENA[_clip]))


## Un Node3D, un Vector3 o nada, como lugar del mundo. alto: a qué altura apuntarle si es un nodo.
func punto(q: Variant, alto := 0.55) -> Vector3:
	if q is Vector3: return q
	if is_instance_valid(q) and q is Node3D: return (q as Node3D).global_position + Vector3.UP * alto
	return global_transform * Vector3(0, alto, 1.3)


func anima(nombre: StringName, mezcla := 0.16) -> void:
	if not anim.has_animation(nombre) or (anim.current_animation == nombre and Eventos.CLIPS[nombre].bucle):
		return
	var de := _clip
	_clip = nombre
	_t = 0.0
	anim.play(nombre, mezcla)
	if anim.current_animation_position > 0.0:
		anim.seek(0.0)
	_rato = randf_range(4.0, 9.0)
	_callar()
	if fx.stun_active() and not nombre in [&"aturdido", &"recuperar_aturdimiento"]:
		fx.stop_stun()
	if nombre == &"recuperar_aturdimiento" and de != &"aturdido" and con_efectos and not fx.stun_active():
		_mareo()
	_sucede(-0.0001, 0.0)


func clip() -> StringName: return _clip


## Le pegaron ahí (en el mundo): el oro se enciende en ese lugar. La animación la pide el juego aparte (recibir_golpe) si corresponde.
func golpe_en(donde: Vector3) -> void:
	_mat.set_shader_parameter("golpe", donde)
	_v.golpe_f = 1.4


## Un golpe que paró el escudo: la muralla se enciende donde le dieron.
func escudo_golpe(donde: Vector3) -> void:
	if fx.shield_hit(donde):
		suena(&"escudo_impacto", 0.8)
		_v.oro = maxf(_v.oro, 1.1)


func _sucede(de: float, a: float) -> void:
	var d: Dictionary = Eventos.CLIPS.get(_clip, {})
	for e in d.get("sonidos", []):
		if float(e[0]) > de and float(e[0]) <= a and con_sonido:
			if e[1] in EN_BUCLE:
				_en_bucle(e[1], float(e[2]))
			else:
				suena(e[1], float(e[2]), randf_range(0.93, 1.08) if e[1] == &"cornada" else 1.0)
	for e in d.get("efectos", []):
		if float(e[0]) > de and float(e[0]) <= a and con_efectos:
			_efecto(e[1])
	for e in d.get("eventos", []):
		if float(e[0]) > de and float(e[0]) <= a:
			if e[1] == &"golpe_recibido" and _v.golpe_f < 0.5:
				golpe_en(global_transform * Vector3(0, 0.70, 0.62))
			evento.emit(_clip, e[1])
			if e[1] == &"impacto_cuerno" and _clip in [&"cornada_1", &"cornada_2"]:
				pega.emit(BASICO, punto(enemigo), enemigo if enemigo is Vector3 or is_instance_valid(enemigo) else null, 0)


func _efecto(nombre: StringName) -> void:
	var frente := global_basis.z
	match nombre:
		&"stun_start":
			if not fx.stun_active():
				_mareo()
			return
		&"cornada": fx.horn_side = 1.0 if _clip == &"cornada_1" else -1.0
		&"horn_impact":
			fx.horn_style = {&"cuerno_barrido": &"barrido", &"cuerno_estocada": &"estocada", &"embestida": &"embestida"}.get(_clip, &"")
	fx.size_multiplier = global_basis.get_scale().x
	fx.play_effect(nombre, global_position, frente)


func _mareo() -> void:
	fx.size_multiplier = global_basis.get_scale().x
	fx.start_stun_over_head(cabeza, global_basis.z, 0.70 * global_basis.get_scale().x)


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
	if _clip == &"idle" and se_entretiene:
		_rato -= dt
		if _rato <= 0.0:
			anima(RATOS[randi() % RATOS.size()], 0.25)
	_pintar_oro(dt)
	_seguir_con_la_mirada(dt)
	_mover_proa(dt)
	if not con_vigia:
		esqueleto.set_bone_pose_scale(_h["Vigia"][0], Vector3.ONE * 0.001)
	if _antes.is_finite() and dt > 0.0:                    # el aire le lleva la bandera
		var v := global_basis.inverse() * ((global_position - _antes) / dt)
		_arrastre = _arrastre.lerp((-v * 0.5).limit_length(2.4), 1.0 - exp(-dt * 6.0))
	_antes = global_position
	_mat.set_shader_parameter("viento", _arrastre)
	_mat.set_shader_parameter("ondea", 1.0 + 0.6 * minf(_arrastre.length(), 1.5) + (0.7 if _clip in [&"correr", &"sprint", &"embestida"] else 0.0))


# ------------------------------------------------------------------ el oro
static func _pul(t: float, a: float, b: float, c: float, d: float) -> float:
	return smoothstep(a, b, t) * (1.0 - smoothstep(c, d, t))


## Cuánto se enciende en cada momento: junta fuerza antes de pegar, revienta en el golpe, se apaga si se desmaya.
func _pintar_oro(dt: float) -> void:
	var t := _t
	var oro := 0.0
	var cu := 0.0
	var ap := 0.0
	var ola := Vector2(-1.0, 0.0)                          # por dónde va y con cuánta fuerza
	match _clip:
		&"cornada_1", &"cornada_2":
			cu = 1.05 * _pul(t, 0.08, 0.27, 0.36, 0.62)
			oro = 0.40 * _pul(t, 0.29, 0.33, 0.37, 0.62)
		&"cuerno_barrido":
			ola = Vector2(1.05 - 1.1 * smoothstep(0.02, 0.46, t), _pul(t, 0.02, 0.10, 0.40, 0.52))
			cu = 1.35 * _pul(t, 0.20, 0.50, 0.60, 1.0)
			oro = 0.55 * _pul(t, 0.46, 0.56, 0.60, 0.95)
		&"cuerno_estocada":
			ola = Vector2(1.05 - 1.1 * smoothstep(0.02, 0.38, t), _pul(t, 0.02, 0.10, 0.32, 0.44))
			cu = 1.35 * _pul(t, 0.16, 0.42, 0.52, 0.9)
			oro = 0.55 * _pul(t, 0.40, 0.48, 0.52, 0.85)
		&"embestida":
			ola = Vector2(1.05 - 1.1 * fmod(t * 1.9, 1.0), 0.9 * _pul(t, 0.10, 0.30, 1.35, 1.46))
			oro = 0.45 * _pul(t, 0.20, 0.60, 1.40, 1.46) + 1.2 * _pul(t, 1.43, 1.46, 1.50, 1.95)
			cu = 1.45 * _pul(t, 0.25, 0.62, 1.52, 2.0)
		&"pisoton":
			oro = 0.55 * _pul(t, 0.10, 0.50, 0.66, 0.72) + 1.25 * _pul(t, 0.70, 0.735, 0.78, 1.30)
			cu = 0.6 * _pul(t, 0.2, 0.6, 0.8, 1.2)
		&"provocacion":
			ola = Vector2(1.05 - 1.1 * smoothstep(0.08, 0.56, t), _pul(t, 0.08, 0.16, 0.48, 0.60))
			oro = _pul(t, 0.54, 0.64, 1.28, 1.62) * (0.80 + 0.28 * sin(t * 56.0))
			cu = 1.1 * _pul(t, 0.50, 0.62, 1.30, 1.65)
		&"escudo":
			oro = 0.35 * _pul(t, 0.15, 0.40, 0.46, 0.50) + 1.25 * _pul(t, 0.48, 0.515, 0.54, 0.86) + 0.55 * _pul(t, 0.50, 0.60, 1.50, 1.74)
		&"interceptar":
			oro = 0.45 * _pul(t, 0.15, 0.40, 0.62, 0.69) + 1.2 * _pul(t, 0.67, 0.70, 0.75, 1.15)
		&"ko":
			ap = smoothstep(0.96, 1.45, t) * (1.0 if t > 1.30 or sin(t * 74.0) > -0.2 else 0.35)
		&"levantarse":
			ap = (1.0 - smoothstep(0.62, 0.98, t)) * (1.0 if t < 0.70 or sin(t * 64.0) > 0.0 else 0.4)
			ola = Vector2(1.2 * smoothstep(0.88, 1.45, t) - 0.1, 1.2 * _pul(t, 0.86, 0.94, 1.30, 1.48))
			oro = 0.7 * _pul(t, 0.88, 0.98, 1.05, 1.5)
		&"aturdido":
			ap = 0.45 + 0.25 * sin(t * TAU / 2.5 * 3.0)
		&"recuperar_aturdimiento":
			ap = 0.45 * (1.0 - smoothstep(0.10, 0.55, t))
			ola = Vector2(1.2 * smoothstep(0.62, 0.98, t) - 0.1, 1.1 * _pul(t, 0.62, 0.70, 0.88, 1.0))
		&"victoria":
			oro = 0.9 * _pul(t, 0.40, 0.47, 0.55, 0.95) + 0.8 * _pul(t, 1.06, 1.12, 1.20, 1.7)
		&"alegria":
			oro = _pul(t, 0.20, 0.45, 1.4, 1.85) * (0.32 + 0.22 * sin(t * 9.0))
		&"enojo":
			cu = 0.9 * _pul(t, 0.15, 0.42, 1.4, 1.9)
			oro = 0.55 * (_pul(t, 0.36, 0.44, 0.50, 0.80) + _pul(t, 0.98, 1.06, 1.14, 1.45))
		&"miedo":
			ap = _pul(t, 0.05, 0.30, 1.5, 1.95) * (0.55 + 0.35 * sin(t * 47.0))
		&"tristeza":
			ap = 0.70 * _pul(t, 0.2, 0.8, 1.5, 2.1)
		&"dormir":
			oro = 0.16 * (0.5 - 0.5 * cos(t * TAU / 2.8))
		&"afecto":
			oro = 0.42 * _pul(t, 0.3, 0.6, 1.3, 1.9) * (0.75 + 0.25 * sin(t * 6.0))
		&"despertar":
			ola = Vector2(1.2 * smoothstep(0.86, 1.36, t) - 0.1, _pul(t, 0.86, 0.94, 1.22, 1.38))
		_:                                                 # tranquilo: cada tanto le corre un reflejo de la nariz a la cola
			_destello -= dt
			if _destello < -1.5:
				_destello = randf_range(3.0, 7.0)
			if _destello < 0.0:
				var u := -_destello / 1.5
				ola = Vector2(-0.12 + 1.25 * u, 0.55 * sin(PI * u))
	for q in [["oro", oro], ["cuerno", cu], ["apagado", ap]]:
		var k: float = 30.0 if float(q[1]) > float(_v[q[0]]) else 12.0
		_v[q[0]] = lerpf(_v[q[0]], q[1], 1.0 - exp(-dt * k))
	_v.golpe_f = maxf(0.0, _v.golpe_f - dt * 2.4)
	for q in _v:
		_mat.set_shader_parameter(q, _v[q])
	_mat.set_shader_parameter("ola_x", ola.x)
	_mat.set_shader_parameter("ola", ola.y)


# ------------------------------------------------------------------ la mirada
func _seguir_con_la_mirada(dt: float) -> void:
	var w: float = TRANQUILO.get(_clip, 0.0)
	var meta := Vector2.ZERO
	if w > 0.0 and is_instance_valid(mira_a):
		var d := global_basis.inverse() * (mira_a.global_position + Vector3.UP * 0.9 - global_transform * Vector3(0, 0.75, 0.55))
		var lado := atan2(d.x, d.z)
		if absf(lado) < 2.2:                                # si lo tiene detrás, no se tuerce
			meta = Vector2(clampf(lado, -0.95, 0.95), clampf(atan2(d.y, Vector2(d.x, d.z).length()), -0.40, 0.45)) * w
			_tiron -= dt
			if _tiron <= 0.0:                                # el vigía mira a tirones, y llega antes
				_tiron = randf_range(0.18, 0.8)
				_mirada_vm = Vector2(clampf(lado, -1.7, 1.7), clampf(atan2(d.y - 0.6, Vector2(d.x, d.z).length()), -0.7, 0.4)) + Vector2(randf_range(-0.12, 0.12), 0.0)
	else:
		_mirada_vm = Vector2.ZERO
	_mirada = _mirada.lerp(meta, 1.0 - exp(-dt * 4.2))
	_mirada_v = _mirada_v.lerp(_mirada_vm, 1.0 - exp(-dt * 24.0))
	if _mirada.length() < 0.002 and _mirada_v.length() < 0.002:
		_puse.clear()
		return
	_gira("Rig_Cuello", _mirada * Vector2(0.40, 0.30))
	_gira("Rig_Cabeza", _mirada * Vector2(0.50, 0.62))
	_gira("Rig_Parpadeo_1", _mirada * Vector2(0.22, 0.10))
	_gira("Rig_Parpadeo_-1", _mirada * Vector2(0.22, 0.10))
	_gira("Vigia_Cabeza", _mirada_v)


## Suma un giro a un hueso, en los ejes del modelo. Si la animación ya terminó y nadie volvió a escribir la pose, parte de la guardada: si no, se acumula.
func _gira(n: String, a: Vector2) -> void:
	var i: int = _h[n][0]
	var ahora := esqueleto.get_bone_pose_rotation(i)
	if not (_puse.has(n) and ahora.is_equal_approx(_puse[n])):
		_base[n] = ahora
	var e: Quaternion = _h[n][1]
	var q := Quaternion(Vector3.UP, a.x) * Quaternion(Vector3.RIGHT, -a.y)
	var r := ((_base[n] as Quaternion) * (e.inverse() * q * e)).normalized()
	esqueleto.set_bone_pose_rotation(i, r)
	_puse[n] = r


# ------------------------------------------------------------------ lo que va pegado al cuerno
func _armar_proa() -> void:
	_proa = MeshInstance3D.new()
	_proa.mesh = Efectos._rejilla("proa", 28, 12, func(u: float, w: float) -> Array:
		var a := u * TAU
		var r := pow(w, 0.72)
		return [Vector3(sin(a) * r, cos(a) * r * 0.92, -1.55 * w), Vector3(sin(a), cos(a), 0.5).normalized(), Vector2(u, w)])
	var m := ShaderMaterial.new()
	m.shader = S_PROA
	m.set_shader_parameter("ruido", T_RUIDO)
	_proa.material_override = m
	_proa.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_proa.visible = false
	add_child(_proa)
	_estela = MeshInstance3D.new()
	_estela.mesh = ImmediateMesh.new()
	var q := ShaderMaterial.new()
	q.shader = S_ESTELA
	q.set_shader_parameter("ruido", T_RUIDO)
	_estela.material_override = q
	_estela.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_estela.top_level = true
	_estela.custom_aabb = AABB(Vector3(-4, -4, -4), Vector3(8, 8, 8))
	add_child(_estela)


func _mover_proa(_dt: float) -> void:
	var c := esqueleto.global_transform * esqueleto.get_bone_global_pose(_h["Cuerno"][0])
	var f := 0.0
	if con_efectos and _clip == &"embestida" and calidad < 3:
		f = _pul(_t, 0.62, 0.78, 1.40, 1.47)
	_proa.visible = f > 0.01
	if _proa.visible:
		var p := global_transform.affine_inverse() * (c * PUNTA)
		_proa.position = Vector3(0, p.y * 0.5 + 0.30, maxf(p.z, 1.0) + 0.34)
		_proa.scale = Vector3(0.80, 0.72, 0.86) * (0.7 + 0.3 * f)
		(_proa.material_override as ShaderMaterial).set_shader_parameter("fuerza", f)
	var pega := 0.0
	if con_efectos and calidad < 3:
		match _clip:
			&"cornada_1", &"cornada_2": pega = 0.85 * _pul(_t, 0.19, 0.25, 0.36, 0.47)
			&"cuerno_barrido": pega = _pul(_t, 0.34, 0.44, 0.62, 0.74)
			&"cuerno_estocada": pega = _pul(_t, 0.30, 0.38, 0.52, 0.62)
			&"embestida": pega = _pul(_t, 1.36, 1.42, 1.56, 1.70)
			&"victoria": pega = 0.6 * _pul(_t, 0.95, 1.05, 1.15, 1.3)
	_rastro.push_front([c * PIE_CUERNO, c * PUNTA, pega])
	if _rastro.size() > 11:
		_rastro.pop_back()
	var im: ImmediateMesh = _estela.mesh
	im.clear_surfaces()
	var hay := false
	for q in _rastro:
		hay = hay or q[2] > 0.01
	if not hay or _rastro.size() < 3:
		return
	_estela.global_transform = Transform3D(Basis.IDENTITY, global_position)
	im.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
	for i in _rastro.size():
		for w in 2:
			im.surface_set_color(Color(1, 1, 1, _rastro[i][2]))
			im.surface_set_uv(Vector2(float(i) / (_rastro.size() - 1), w))
			im.surface_set_normal(Vector3.UP)
			im.surface_add_vertex(_rastro[i][w] - global_position)
	im.surface_end()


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


func suena(nombre: StringName, volumen := 0.7, tono := 1.0) -> void:
	var s := _sonido(nombre)
	if s == null or not is_inside_tree():
		return
	var p := AudioStreamPlayer3D.new()
	p.bus = &"Efectos"
	p.stream = s
	p.volume_db = linear_to_db(clampf(volumen, 0.001, 1.0))
	p.pitch_scale = tono
	p.unit_size = 2.0
	p.max_distance = 22.0
	p.finished.connect(p.queue_free)
	add_child(p)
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
