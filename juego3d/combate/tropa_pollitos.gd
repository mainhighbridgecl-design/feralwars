extends Node3D
## La tropa del Gallo espartano: cinco pollitos hoplitas que siguen a su general y hacen lo que él hace, a destiempo y como pueden. No pegan ni se les
## puede pegar: la pelea es con el gallo. La maneja gallo_espartano.gd:
##   preparar(kit)       empieza a traerlos (en otro hilo; van entrando de a uno)
##   haz("Estocada")     el general empezó esa animación: cada pollito recibe sus órdenes
##   avanza(delta, ve)   cada cuadro. ve = false: están lejos o no se ven, así que ni se mueven ni se dibujan; al volver ya están en su lugar
##   se_van()            el general se fue: cada uno se va en su nubecita
## Los lugares van en bloques respecto del general, que mira a +Z; +X es su izquierda. Cada pollito tiene su demora: Pulga llega siempre al final.
## Los modelos los escribe herramientas/gallo_espartano_juego.py (pollito_*.glb, una sola malla cada uno).

const CARPETA := "res://arte3d/monstruos/gallo_bravo/pollito_%s.glb"
const QUIENES := ["chispa", "nuez", "casquete", "bandera", "pulga"]
const DEMORA := [0.0, 0.12, 0.22, 0.06, 0.36]
const LUGARES := {
	"calma": [[1.85, 1.25, 215], [-1.95, 0.70, 115], [1.20, 2.25, 195], [-1.10, 2.10, 160], [2.45, -0.15, 255]],
	"duermen": [[1.85, 1.25, -28], [-1.95, 0.70, 18], [1.20, 2.25, -34], [-1.10, 2.10, 8], [2.45, -0.15, -12]],
	"fila": [[-1.80, 2.75, 172], [-0.90, 2.85, 176], [0.0, 2.90, 180], [0.90, 2.85, 184], [1.80, 2.75, 188]],
	"pelea": [[-1.40, -0.85, 4], [1.50, -0.75, -4], [-2.25, -1.65, 8], [2.35, -1.55, -8], [0.15, -2.15, 0]],
	"muralla": [[-1.32, 0.95, 0], [1.72, 0.95, 0], [-2.62, 0.85, 0], [3.02, 0.85, 0], [0.10, -1.25, 0]],
	"tortuga": [[-0.62, 0.42, 0], [0.62, 0.42, 0], [-0.70, -0.42, 0], [0.70, -0.42, 0], [0.0, -0.86, 0]],
	"estallan": [[-3.3, 1.5, 0], [3.4, 1.3, 0], [-3.2, -2.0, 0], [3.1, -2.2, 0], [0.3, -3.9, 0]],
	"espian": [[1.05, -1.15, 0], [0.45, -1.45, 0], [-0.35, -1.45, 0], [-1.0, -1.15, 0], [0.05, -2.05, 0]],
	"curiosos": [[0.85, 2.05, 200], [-0.95, 2.0, 160], [0.0, 2.45, 180], [1.65, 1.60, 225], [-1.75, 1.45, 130]],
	"columna": [[-0.75, -1.90, 0], [0.75, -1.95, 0], [-0.75, -2.85, 0], [0.75, -2.90, 0], [0.0, -3.80, 0]],
	"huyen": [[-1.95, -2.20, 20], [1.95, -2.15, -20], [-2.35, -0.95, 60], [2.35, -0.95, -60], [0.35, -3.10, 0]],
	"empujan": [[-0.75, -2.30, 0], [0.75, -2.30, 0], [-0.25, -2.50, 0], [0.28, -2.55, 0], [0.0, -3.05, 0]],
	"velan": [[-1.75, 1.75, 135], [-0.75, 2.20, 160], [0.35, 2.30, 180], [1.45, 2.00, 205], [2.35, 1.20, 235]],
	"buscan": [[-1.05, 5.15, 60], [-1.90, -1.30, 6], [2.30, -1.30, -6], [1.00, 5.25, -60], [0.15, -2.15, 0]],
}
## [segundo, quiénes ([] = todos), orden, ...]. Órdenes: "van" lugar, qué hacen al llegar, velocidad · "ruedan" lugar · "haz" gesto, qué hacen
## después · "monta" (se sube al escudo volador) · "baja"
const ORDENES := {
	"Idle": [[0.0, [], "van", "calma", "Descanso", 1.5]],
	"Guardia": [[0.0, [], "van", "pelea", "Guardia", 3.2]],
	"Caminar": [[0.0, [], "van", "columna", "Marcha", 2.2]],
	"Avanzar": [[0.0, [], "van", "columna", "Guardia", 2.2]],
	"Correr": [[0.0, [], "van", "columna", "Carrera", 4.6]],
	"Revista": [[0.0, [], "van", "fila", "Firme", 3.0], [1.3, [4], "haz", "", "Dormido"], [4.10, [4], "haz", "Susto", "Firme"], [4.22, [0, 1, 2, 3], "haz", "Au", "Firme"], [5.15, [], "haz", "Saludo", "Firme"]],
	"Lustrar": [[0.0, [], "van", "calma", "Descanso", 1.5], [3.4, [0], "haz", "Saludo", "Descanso"]],
	"Dibujo": [[1.5, [], "van", "espian", "Descanso", 0.9], [5.28, [], "haz", "Susto", "Descanso"], [5.95, [], "van", "calma", "Firme", 4.2]],
	"Maiz": [[0.0, [], "van", "calma", "Descanso", 1.5], [2.2, [], "van", "curiosos", "Firme", 1.6], [4.75, [], "haz", "Saludo", "Firme"]],
	"Escarbar": [[0.0, [], "van", "calma", "Descanso", 1.5], [1.9, [], "van", "curiosos", "Descanso", 2.4]],
	"Recluta": [[0.0, [], "van", "calma", "Descanso", 1.5]],
	"Siesta": [[0.0, [], "van", "calma", "Descanso", 1.5], [1.2, [], "van", "duermen", "Dormido", 1.5], [4.95, [], "haz", "Susto", "Firme"], [5.7, [], "van", "fila", "Firme", 4.4]],
	"Ejercicio": [[0.0, [], "van", "columna", "Guardia", 3.0], [1.22, [], "haz", "Estocada", "Guardia"], [3.20, [], "haz", "Au", "Firme"]],
	"Alerta": [[0.05, [], "haz", "Susto", "Guardia"], [0.55, [], "van", "pelea", "Guardia", 4.4], [1.45, [], "haz", "Au", "Guardia"]],
	"Descansar": [[0.3, [], "haz", "", "Festejo"], [1.5, [], "van", "calma", "Descanso", 1.8]],
	"Estocada": [[0.10, [], "haz", "Estocada", "Guardia"]],
	"Barrido": [[0.30, [], "haz", "Estocada", "Guardia"]],
	"Escudazo": [[0.12, [], "haz", "Estocada", "Guardia"]],
	"Doble": [[0.10, [], "haz", "Estocada", "Guardia"], [0.80, [0, 1, 3], "haz", "Estocada", "Guardia"]],
	"Patada": [[0.16, [], "haz", "Au", "Guardia"], [1.45, [], "haz", "Salto", "Festejo"], [2.3, [], "haz", "", "Guardia"]],
	"Espolonazo": [[0.55, [], "haz", "", "Festejo"], [1.55, [], "haz", "Salto", "Guardia"]],
	"Falange": [[0.30, [], "van", "muralla", "Guardia", 4.6], [1.02, [], "haz", "Estocada", "Guardia"], [1.77, [], "haz", "Estocada", "Guardia"], [2.52, [], "haz", "Estocada", "Guardia"], [3.2, [], "van", "pelea", "Guardia", 4.0]],
	"Lluvia": [[0.42, [], "haz", "Lanzar", "Guardia"], [1.50, [], "haz", "", "Techo"], [2.75, [], "haz", "", "Festejo"], [3.6, [], "haz", "", "Guardia"]],
	"Jabalina": [[0.0, [0, 3], "van", "buscan", "Empuja", 4.6], [2.36, [0, 3], "haz", "Lanzar", "Festejo"], [2.95, [], "van", "pelea", "Guardia", 4.6]],
	"Escudo_volador": [[0.62, [2], "monta"], [1.82, [2], "baja"], [1.0, [0, 1, 3, 4], "haz", "", "Festejo"], [2.1, [0, 1, 3, 4], "haz", "", "Guardia"]],
	"Testudo": [[0.0, [], "van", "tortuga", "Techo", 4.6], [2.72, [], "ruedan", "estallan"], [3.45, [], "haz", "", "Mareado"], [4.3, [], "van", "pelea", "Guardia", 3.6]],
	"Canto": [[0.0, [], "van", "pelea", "Firme", 3.0], [3.86, [], "haz", "Susto", "Festejo"], [5.45, [], "haz", "", "Festejo"], [6.4, [], "haz", "", "Guardia"]],
	"Furia": [[0.24, [], "haz", "Au", "Guardia"], [1.36, [], "haz", "Susto", "Festejo"], [2.5, [], "haz", "", "Guardia"]],
	"Impacto": [[0.04, [0, 4], "haz", "Susto", "Guardia"]],
	"Impacto_fuerte": [[0.06, [], "haz", "Susto", "Firme"], [0.30, [], "van", "huyen", "Firme", 4.4], [1.45, [], "van", "empujan", "Empuja", 3.2], [2.55, [], "van", "pelea", "Guardia", 3.4]],
	"Aturdido": [[0.0, [], "van", "pelea", "Firme", 3.0], [0.5, [0, 3], "haz", "Susto", "Lloro"], [0.4, [1, 2], "haz", "", "Mareado"]],
	"Victoria": [[0.0, [], "van", "curiosos", "Festejo", 4.2], [0.62, [], "haz", "Au", "Festejo"], [2.6, [], "haz", "Au", "Festejo"], [4.3, [], "haz", "", "Descanso"]],
	"Muerte": [[0.05, [], "haz", "Susto", "Firme"], [0.75, [], "van", "velan", "Firme", 3.4], [2.15, [], "haz", "Saludo", "Firme"], [3.46, [], "haz", "Susto", "Lloro"]],
	"Aparecer": [[0.0, [], "van", "velan", "Descanso", 3.0], [0.45, [], "haz", "", "Firme"], [1.42, [], "haz", "Susto", "Festejo"], [2.9, [], "van", "calma", "Descanso", 2.0]],
}
const PEGADOS := ["tortuga", "empujan", "espian"]            # lugares pegados al general: ahí no hay que esquivarlo
const PISADA := 0.44                                         # qué tan cerca se pueden parar uno del otro

class Pollito:
	var n: Node3D
	var ap: AnimationPlayer
	var malla: MeshInstance3D
	var i := 0
	var x := Vector2.ZERO                                    # dónde está, en el piso
	var suelo := 0.0
	var y := 0.0                                             # cuánto saltó
	var vy := 0.0
	var giro := 0.0
	var v := 0.0
	var vel := 3.0
	var lugar := "calma"
	var al := "Descanso"                                     # qué hace cuando llega
	var una := ""                                            # el gesto que está haciendo, y cuánto le queda
	var quedan := 0.0
	var pend := []
	var anda := false
	var monta := false
	var rueda := false
	var clip := ""
	var ritmo := 1.0

var kit: Node3D = null
var pollos: Array[Pollito] = []
var _reloj := 0.0
var _accion := "Idle"
var _pidio := 0                                              # cuántos ya mandó a cargar
var _lejos := true
var _mat := ShaderMaterial.new()


func preparar(del_general: Node3D) -> void:
	kit = del_general
	name = "Tropa"
	top_level = true
	_mat.shader = preload("res://juego3d/materiales/facetado.gdshader")
	_mat.set_shader_parameter("fuerza_rebote", kit.rebote)


func poner_calidad(n: int) -> void:
	visible = n < 3
	_mat.set_shader_parameter("calidad", n)


## Van entrando a medida que terminan de cargar, uno por cuadro: así no hay tirón.
func _traer() -> void:
	var i := pollos.size()
	if i >= QUIENES.size():
		return
	var ruta: String = CARPETA % QUIENES[i]
	if _pidio <= i:
		_pidio = i + 1
		if not ResourceLoader.exists(ruta) or ResourceLoader.load_threaded_request(ruta) != OK:
			_pidio = 99
		return
	if _pidio > QUIENES.size() or ResourceLoader.load_threaded_get_status(ruta) != ResourceLoader.THREAD_LOAD_LOADED:
		return
	var p := Pollito.new()
	p.i = i
	p.n = (ResourceLoader.load_threaded_get(ruta) as PackedScene).instantiate()
	add_child(p.n)
	p.malla = p.n.find_children("*", "MeshInstance3D", true, false)[0]
	p.malla.material_override = _mat
	p.malla.extra_cull_margin = 0.4
	p.malla.lod_bias = 128.0                                 # sus caras de repuesto (dormido, riendo, asustado) nacen chiquitas: que no se las borre
	p.ap = p.n.find_children("*", "AnimationPlayer", true, false)[0]
	p.ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	p.ap.deterministic = true                                # lo que el gesto nuevo no mueve vuelve a su reposo (las Z del que dormía)
	pollos.append(p)
	_ordenar(p)
	_al_lugar(p)


# ------------------------------------------------------------------ órdenes

func haz(accion: String) -> void:
	_accion = accion
	_reloj = 0.0
	for p in pollos:
		_ordenar(p)


func _ordenar(p: Pollito) -> void:
	p.pend = []
	for o in ORDENES.get(_accion, []):
		if o[1].is_empty() or p.i in o[1]:
			p.pend.append([float(o[0]) + float(DEMORA[p.i]) * (0.15 if _accion == "Testudo" else 1.0)] + o.slice(2))
	p.pend.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])


func _cumple(p: Pollito, o: Array) -> void:
	match str(o[1]):
		"van":
			p.lugar = o[2]
			p.al = o[3]
			p.vel = float(o[4])
			p.rueda = false
		"ruedan":
			p.lugar = o[2]
			p.al = "Bola"
			p.vel = 6.0
			p.rueda = true
			p.una = ""
		"haz":
			p.al = o[3]
			p.rueda = false
			if str(o[2]) != "":
				_gesto(p, o[2])
		"monta":
			p.monta = true
			p.una = ""
		"baja":
			_baja(p)


func _gesto(p: Pollito, cual: String, segundos := 0.0) -> void:
	p.una = cual
	p.quedan = segundos if segundos > 0.0 else p.ap.get_animation(cual).length
	p.clip = ""
	_toca(p, cual, 1.0)


func _baja(p: Pollito) -> void:
	if p.monta:
		p.monta = false
		p.vy = 1.4
		_gesto(p, "Mareado", 1.5)


func _toca(p: Pollito, clip: String, ritmo: float) -> void:
	p.ritmo = ritmo
	if p.clip != clip:
		p.clip = clip
		p.ap.play(clip, 0.10)


# ------------------------------------------------------------------ dónde

func _rumbo() -> float:
	return kit.modelo.rotation.y


## El lugar que le toca. Si ahí hay agua o un barranco, más cerca del general.
func _destino(p: Pollito) -> Vector2:
	var l: Array = LUGARES[p.lugar][p.i]
	var de: Vector3 = kit.m.global_position
	for k in [1.0, 0.6, 0.3]:
		var q := de + Vector3(float(l[0]) * k, 0, float(l[1]) * k).rotated(Vector3.UP, _rumbo())
		var c: Vector2i = kit.m.mundo.celda_de(q)
		if not kit.m.mundo.es_agua_o_lava(c) and absf(float(kit.m.mundo.superficie(c)) - de.y) < 2.2:
			return Vector2(q.x, q.z)
	return Vector2(de.x, de.z)


func _al_lugar(p: Pollito) -> void:
	p.x = _destino(p)
	p.suelo = kit._suelo(Vector3(p.x.x, 0, p.x.y))
	p.giro = _rumbo() + deg_to_rad(float(LUGARES[p.lugar][p.i][2]))
	p.y = 0.0
	p.vy = 0.0
	p.v = 0.0
	p.una = ""
	p.monta = false
	p.rueda = false
	p.anda = false
	p.clip = ""
	_toca(p, p.al if p.al != "Bola" else "Guardia", 1.0)
	p.ap.seek(p.i * 0.37, true)
	_poner(p)


# ------------------------------------------------------------------ cada cuadro

func avanza(dt: float, ve: bool) -> void:
	if not visible:
		return
	if not ve:
		if not _lejos:
			_lejos = true
			for p in pollos:
				p.n.visible = false
		return
	_traer()
	_reloj += dt
	var vuelve := _lejos
	_lejos = false
	for p in pollos:
		while not p.pend.is_empty() and float(p.pend[0][0]) <= _reloj:
			_cumple(p, p.pend.pop_front())
		if vuelve:
			p.n.visible = true
			_al_lugar(p)
		p.malla.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if kit._con_sombra else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if p.monta:
			_en_el_escudo(p, dt)
			continue
		if p.y > 0.0 or p.vy > 0.0:
			p.vy -= 9.8 * dt
			p.y = maxf(0.0, p.y + p.vy * dt)
			if p.y <= 0.0:
				p.vy = 0.0
		if p.una != "":
			p.quedan -= dt
			if p.quedan <= 0.0:
				p.una = ""
		var falta := _destino(p) - p.x
		if p.una == "" and falta.length() > (0.05 if p.anda else 0.12):
			_ir(p, falta, dt)
		else:
			p.anda = false
			p.v = 0.0
			p.giro = lerp_angle(p.giro, _rumbo() + deg_to_rad(float(LUGARES[p.lugar][p.i][2])), 1.0 - exp(-dt * 9.0))
			if p.una == "":
				_toca(p, p.al, 1.0)
		for q in pollos:                                     # no se pisan
			if q.i < p.i and not q.monta:
				var s := p.x - q.x
				if s.length() < PISADA and s.length() > 0.001:
					p.x += s.normalized() * (PISADA - s.length()) * minf(1.0, dt * 9.0)
		var piso: float = kit._suelo(Vector3(p.x.x, 0, p.x.y))
		if piso > p.suelo + 0.3 and p.y <= 0.0:              # un escalón: lo salta
			p.vy = 1.6
		p.suelo = lerpf(p.suelo, piso, 1.0 - exp(-dt * 12.0))
		p.ap.advance(dt * p.ritmo)
		_poner(p)


func _ir(p: Pollito, falta: Vector2, dt: float) -> void:
	var lejos := falta.length()
	p.anda = true
	p.v = lerpf(p.v, clampf(lejos * 5.0, 0.35, maxf(p.vel, kit._v * 1.25)), 1.0 - exp(-dt * 10.0))
	p.x += falta / lejos * minf(p.v * dt, lejos)
	p.giro = lerp_angle(p.giro, atan2(falta.x, falta.y), 1.0 - exp(-dt * 13.0))
	if p.rueda:
		_toca(p, "Bola", clampf(p.v / 2.4, 0.6, 2.2))
	elif p.v > 1.10:
		_toca(p, "Carrera", clampf(p.v / 1.08, 0.9, 2.7))
	else:
		_toca(p, "Marcha", clampf(p.v / 0.40, 0.7, 2.4))
	if p.lugar in PEGADOS:
		return
	var estorbos := [[Vector2(kit.m.global_position.x, kit.m.global_position.z), 0.85]]
	var j: Node3D = kit.m.jugador
	if j != null and is_instance_valid(j):
		estorbos.append([Vector2(j.global_position.x, j.global_position.z), 0.55])
	for e in estorbos:                                       # da la vuelta por el lado que le queda más cerca
		var s: Vector2 = p.x - e[0]
		if s.length() < float(e[1]):
			var lado := s.normalized() if s.length() > 0.01 else Vector2.RIGHT
			var vuelta := Vector2(-falta.y, falta.x).normalized()
			p.x = e[0] + (lado + vuelta * 0.25 * signf(lado.dot(vuelta) + 0.001)).normalized() * float(e[1])


## Casquete viaja arriba del escudo volador, dando vueltas como en un carrusel.
func _en_el_escudo(p: Pollito, dt: float) -> void:
	var h: int = kit.esq.find_bone("Escudo")
	var t: Transform3D = kit.esq.global_transform * kit.esq.get_bone_global_pose(h)
	var arriba := -t.basis.z.normalized()
	var c := t.origin + arriba * 0.19
	p.x = Vector2(c.x, c.z)
	p.suelo = kit._suelo(c)
	p.y = maxf(0.0, c.y - p.suelo)
	p.giro += dt * 15.0
	_toca(p, "Festejo", 1.2)
	p.ap.advance(dt * 1.2)
	var f := Vector3(sin(p.giro), 0, cos(p.giro))
	var d := arriba.cross(f).normalized()
	p.n.global_transform = Transform3D(Basis(d, arriba, d.cross(arriba)), c)


func _poner(p: Pollito) -> void:
	p.n.global_transform = Transform3D(Basis(Vector3.UP, p.giro), Vector3(p.x.x, p.suelo + p.y, p.x.y))


## Le cortaron lo que hacía: el que iba arriba del escudo se baja.
func cortan() -> void:
	for p in pollos:
		_baja(p)


func se_van() -> void:
	for p in pollos:
		if p.n.visible:
			kit._nube(p.n.global_position + Vector3.UP * 0.2, 5, 0.6)
	visible = false
