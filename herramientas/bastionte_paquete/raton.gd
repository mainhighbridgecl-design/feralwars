extends Node3D
## Un Ratón ladrón de utilería para la demostración: solo su modelo y sus animaciones. Corre, pega al aire, sale volando, se levanta y vuelve a su puesto.
const MODELO := preload("res://demo/raton.glb")
const PIEL := preload("res://demo/facetado.gdshader")

var puesto := Vector3.ZERO
var a_quien: Node3D                                        # a quién mira cuando está en su puesto
var v := Vector3.ZERO
var meta := Vector3.INF
var rapidez := 2.6
var mira := 0.0
var volando := false
var tumbado := 0.0
var libre := 0.0                                           # segundos hasta volver a su puesto
var ap: AnimationPlayer
var _m: Node3D
var _gira := Vector3.ZERO


func _ready() -> void:
	_m = MODELO.instantiate()
	add_child(_m)
	var mat := ShaderMaterial.new()
	mat.shader = PIEL
	for q in _m.find_children("*", "MeshInstance3D", true, false):
		q.material_override = mat
		q.visible = str(q.name) == "Piel" or str(q.name) == "PielEfectos"
	ap = _m.find_children("*", "AnimationPlayer", true, false)[0]
	a_su_puesto()


func a_su_puesto() -> void:
	position = puesto
	v = Vector3.ZERO
	meta = Vector3.INF
	volando = false
	tumbado = 0.0
	libre = 0.0
	_m.transform = Transform3D.IDENTITY
	clip("Vigilar", 0.0)
	ap.seek(randf() * 2.0)


func clip(c: String, mezcla := 0.12, ritmo := 1.0) -> void:
	if ap.current_animation != c or not ap.is_playing() or not ap.get_animation(c).loop_mode:
		ap.play(c, mezcla, ritmo)


func en_pie() -> bool:
	return not volando and tumbado <= 0.0


## Que haga algo un rato antes de volver a su puesto.
func hace(c: String, segundos: float, ritmo := 1.0) -> void:
	if en_pie():
		meta = Vector3.INF
		libre = segundos
		clip(c, 0.08, ritmo)


func va(a: Vector3, r := 2.6, segundos := 1.0) -> void:
	if en_pie():
		meta = a
		rapidez = r
		libre = segundos


func vuela(hacia: Vector3, fuerza: float, sube: float) -> void:
	if volando:
		return
	meta = Vector3.INF
	v = Vector3(hacia.x, 0, hacia.z).normalized() * fuerza + Vector3(0, sube, 0)
	volando = true
	_gira = Vector3(-7.5, 0, 2.0) * clampf(fuerza / 5.0, 0.5, 1.4)
	clip("Impacto_fuerte", 0.05)


func empuja(hacia: Vector3, fuerza: float) -> void:
	if en_pie():
		meta = Vector3.INF
		libre = 0.9
		v = Vector3(hacia.x, 0, hacia.z).normalized() * fuerza
		clip("Impacto", 0.04)


func _process(dt: float) -> void:
	if volando:
		v.y -= 13.0 * dt
		position += v * dt
		_m.rotation += _gira * dt
		if position.y <= 0.0 and v.y < 0.0:
			position.y = 0.0
			volando = false
			v *= Vector3(0.45, 0, 0.45)
			tumbado = 1.1
			_m.rotation = Vector3(-PI * 0.46, 0, 0)
			_m.position = Vector3(0, 0.20, 0.30)
			clip("Aturdido", 0.1)
		return
	if meta != Vector3.INF:
		var d := meta - position
		d.y = 0.0
		if d.length() > 0.08:
			position += d.normalized() * minf(rapidez * dt, d.length())
			mira = atan2(d.x, d.z)
			clip("Correr" if rapidez > 2.0 else "Caminar", 0.15, rapidez / 3.4)
		else:
			meta = Vector3.INF
			clip("Vigilar", 0.2)
	else:
		position += v * dt
		v = v.lerp(Vector3.ZERO, 1.0 - exp(-6.0 * dt))
		if not ap.is_playing():
			clip("Vigilar", 0.2)
		if a_quien != null and tumbado <= 0.0:
			var d := a_quien.position - position
			mira = atan2(d.x, d.z)
	if tumbado > 0.0:
		tumbado -= dt
		if tumbado <= 0.0:
			_m.transform = Transform3D.IDENTITY
			clip("Voltereta", 0.0)
			libre = 0.6
	elif libre > 0.0:
		libre -= dt
	elif meta == Vector3.INF and position.distance_to(puesto) > 0.12:
		va(puesto, 4.2, 0.0)
	rotation.y = lerp_angle(rotation.y, mira, 1.0 - exp(-10.0 * dt))
