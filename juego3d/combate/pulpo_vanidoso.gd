extends "res://juego3d/combate/criatura_comun.gd"
## Pulpo vanidoso, jefe de Puerto Sardina y de Puerto Hocico ("kit": "pulpo" en monstruos.json). Se cree la estrella de un teatro de muelle:
## peluca de torre con un velero, un camarón que lo peina, un espejo y ocho brazos. Lo común a todas las criaturas está en criatura_comun.gd.
##   golpe normal   una bofetada con cada brazo o un abanicazo. Mismo daño y casi al mismo ritmo que el pulpo de antes
##   físicos        abanico de navajas · ocho cachetadas · pirueta · andanada de la peluca · cambio de look · falda · peinazo · espejazo
##   mágicos        devuelve lo que le tiran · salón de espejos · beso de tinta · hipnosis · perfume · autógrafo · reflejos · ovación
##   berrinche      una vez, con la mitad de la vida: se le cae la peluca, se pone rojo y patalea. Desde ahí va más rápido
## Va mostrando su repertorio de a poco: empieza con lo simple y guarda lo más vistoso para cuando le queda poca vida.
##
## Ninguno encierra al jugador. Cuatro lo agarran, y son un aturdimiento corto que se suelta solo, siempre con la marca roja antes (si te
## corres a tiempo, lo suelta en el aire y sigue): el cambio de look (1,4 s), la falda (1,1 s), la hipnosis (1,3 s) y el rayo del salón de
## espejos (0,8 s; los espejos no tapan el paso y después queda casi un segundo para salir antes de que revienten).
##
## Los segundos y los lugares son los de las animaciones (herramientas/pulpo_ataques.py), en medidas del modelo: _en() las pasa al mundo.
## Los sonidos los escribe herramientas/pulpo_juego_sonido.py, que lee PLAN de este archivo para correrlos igual.

const VELO := preload("res://juego3d/materiales/velo.gdshader")
const ROJO := Color(1.0, 0.22, 0.16, 0.95)
const ROSA := Color(1.0, 0.45, 0.70)
const TINTA := Color(0.16, 0.07, 0.24, 0.85)
const CIELO := Color(0.55, 0.95, 1.0)

## ataque: [segundo en que deja de apuntar, a cuánto delante suyo cae, [[desde, hasta qué segundo, a qué velocidad], ...]]
const PLAN := {
	"abanico": [0.10, 1.60, [[0.0, 0.36, 0.5]]],
	"cachetadas": [0.16, 1.55, [[0.0, 0.40, 0.7]]],
	"pirueta": [0.20, 1.10, [[0.20, 0.72, 0.75]]],
	"andanada": [0.55, 2.35, []],
	"look": [0.12, 2.05, [[0.0, 0.42, 0.5], [0.95, 2.45, 1.7], [2.90, 4.60, 1.25]]],
	"falda": [0.14, 1.75, [[0.0, 0.46, 0.8], [1.40, 2.55, 1.35]]],
	"peinazo": [0.30, 2.05, [[0.28, 0.60, 0.6]]],
	"espejazo": [0.34, 1.60, [[0.10, 0.64, 0.7]]],
	"devuelve": [1.70, 2.70, [[0.80, 1.14, 0.4]]],
	"salon": [0.44, 2.40, [[2.16, 2.60, 0.6], [3.10, 4.40, 1.2]]],
	"beso": [0.50, 2.50, [[0.08, 0.50, 0.8]]],
	"hipnosis": [0.50, 2.70, [[0.45, 1.20, 0.8], [1.30, 2.80, 1.7]]],
	"perfume": [0.56, 2.45, []],
	"autografo": [0.60, 2.30, [[0.74, 2.12, 1.5]]],
	"reflejos": [0.72, 2.35, []],
	"ovacion": [0.95, 2.45, []],
	"berrinche": [0.0, 0.0, []]
}
## [distancia mínima, máxima, segundos para repetirlo, qué tan seguido lo elige, con qué parte de la vida se le desbloquea]
const ATAQUES := {
	"abanico": [0.0, 3.6, 13.0, 2.6, 1.0], "cachetadas": [0.0, 2.8, 18.0, 2.2, 1.0], "peinazo": [0.6, 4.2, 14.0, 2.2, 1.0], "espejazo": [0.0, 3.0, 15.0, 2.2, 1.0],
	"andanada": [1.0, 5.0, 17.0, 2.2, 1.0], "beso": [1.0, 5.0, 14.0, 2.4, 1.0], "devuelve": [0.8, 5.5, 18.0, 2.2, 1.0], "perfume": [0.8, 5.0, 19.0, 2.0, 0.95],
	"pirueta": [0.0, 2.6, 18.0, 2.2, 0.9], "look": [0.5, 3.8, 26.0, 2.0, 0.85], "autografo": [0.8, 5.0, 20.0, 2.0, 0.85],
	"reflejos": [0.8, 5.0, 22.0, 2.2, 0.75], "hipnosis": [1.4, 5.5, 26.0, 2.2, 0.7], "falda": [0.8, 4.6, 24.0, 2.4, 0.7],
	"salon": [0.8, 5.0, 28.0, 2.8, 0.5], "ovacion": [0.8, 5.0, 28.0, 2.8, 0.5],
}
## Los que lo agarran: hasta qué segundo del clip lo tiene.
const SUELTA := {"look": 2.55, "falda": 2.667, "hipnosis": 3.10}
const RECIBE := [0.62, 1.16]         # entre estos segundos de "devuelve" tiene el espejo adelante

const CACHETADAS_T := [0.60, 0.80, 1.0, 1.167, 1.333, 1.5, 1.667, 1.833]
const BERRINCHE_T := [1.80, 2.0, 2.20, 2.40, 2.60]
const SALON_T := [1.333, 1.467, 1.60, 1.733, 1.867, 2.0, 2.133]
const LOOK_T := [1.067, 1.40, 1.733, 2.067, 2.40]
const PERFUME_T := [1.867, 2.20, 2.533, 2.867]
const REFLEJO_T := [1.90, 2.20, 2.50]
const ROSA_T := 1.60                 # cae una cada 1/6 de segundo
const ROSAS := [[0.0, 2.45], [0.116, 1.979], [-0.474, 2.766], [0.647, 2.551], [-0.462, 1.872], [-0.055, 3.273], [0.658, 1.821], [-0.995, 2.471]]

var cae_sola := true                 # estados.gd no lo tumba de lado ni le pone estrellitas: tiene lo suyo
var dura_aviso := 0.80               # segundos del aviso de su golpe normal
var v_paseo := 0.85                  # pasea mirándose al espejo

var _dir := Vector3.FORWARD
var _desde := Vector3.ZERO
var _corre_ := 0.0                   # cuánto se acomoda, adelante o atrás, para que caiga donde está el jugador
var _dados := {}                     # qué partes de este ataque ya le pegaron
var _pausa := 1.2                    # respiro entre un especial y otro
var _espera := {}
var _hechos := []                    # los últimos que hizo: no los repite enseguida
var _furioso := false
var _berrinche := false              # ya lo hizo en esta pelea
var _guarda := 0                     # cuántos golpes recibió el espejo
var _vuelve := 0.0                   # cuánto más fuerte los devuelve
var _presa: Node3D = null            # a quién tiene agarrado
var _oculta := false                 # lo tapó la nube o la falda
var _agarro := false                 # en las copias: avisaron que lo agarró
var _fallo := false                  # y que no
var _sale := Vector3.ZERO            # en la falda: cuánto se alejó su cuerpo de su lugar
var _velos: MeshInstance3D = null
var _mat_velo: ShaderMaterial = null
var _voz: AudioStreamPlayer3D = null


func _init() -> void:
	v_camina = 0.85
	v_corre = 2.6
	desde_corre = 1.35
	espera_pelea = ["Guardia", 1.0]
	gestos = {"Retoque": [3.0, "pulpo_retoque"], "Colores": [2.2, "pulpo_colores"], "Estornudo": [1.8, "pulpo_estornudo"], "Duerme": [1.4, "pulpo_duerme"]}
	golpes = {"Bofetada_D": [0.44, 2.4, "pulpo_bofetada"], "Bofetada_I": [0.44, 2.4, "pulpo_bofetada"], "Abanicazo": [0.433, 2.0, "pulpo_abanicazo"]}
	acciones = {
		"sorpresa": ["Te_vio", 1.15, 2.2, "pulpo_te_vio"], "gana": ["Celebra", 1.0, 5.2, "pulpo_celebra"], "burla": ["Retoque", 1.1, 4.6, "pulpo_retoque"],
		"abanico": ["Abanico", 1.0, 2.15, "pulpo_abanico"], "cachetadas": ["Cachetadas", 1.0, 3.0, "pulpo_cachetadas"], "pirueta": ["Pirueta", 1.0, 2.9, "pulpo_pirueta"],
		"andanada": ["Andanada", 1.0, 2.8, "pulpo_andanada"], "look": ["Cambio_look", 1.0, 4.1, "pulpo_cambio_look"], "falda": ["Falda", 1.0, 3.6, "pulpo_falda"],
		"peinazo": ["Peinazo", 1.0, 2.4, "pulpo_peinazo"], "espejazo": ["Espejazo", 1.0, 3.2, "pulpo_espejazo"], "berrinche": ["Berrinche", 1.0, 4.4, "pulpo_berrinche"],
		"devuelve": ["Devuelve", 1.0, 3.1, "pulpo_devuelve"], "salon": ["Salon", 1.0, 3.8, "pulpo_salon"], "beso": ["Beso", 1.0, 2.4, "pulpo_beso"],
		"hipnosis": ["Hipnosis", 1.0, 3.9, "pulpo_hipnosis"], "perfume": ["Perfume", 1.0, 3.6, "pulpo_perfume"], "autografo": ["Autografo", 1.0, 3.7, "pulpo_autografo"],
		"reflejos": ["Reflejos", 1.0, 3.9, "pulpo_reflejos"], "ovacion": ["Ovacion", 1.0, 4.2, "pulpo_ovacion"],
	}
	voz = {"herido": ["pulpo_herido_1", "pulpo_herido_2", "pulpo_herido_3"], "alerta": [""], "muere": [""]}
	paso_sonido = "pulpo_paso"
	r_muerte = 1.08
	cuanto_cae = 8.1                                       # el final es largo: primero el camarón le tapa la pelada y lo saluda
	rebote = 0.80
	contacto_voz = 0.44
	humo = [[0.0, Color(1.0, 0.86, 0.94, 0.0)], [0.15, Color(1.0, 0.86, 0.94, 0.75)], [1.0, Color(0.95, 0.90, 1.0, 0.0)]]


const SIN_EFECTOS := ["Idle", "Guardia", "Caminar", "Correr"]      # los únicos clips que no usan nada de PielEfectos

func _montar() -> void:
	super()
	if anim == null:
		return
	_pecho = esq.find_bone("Cuello")
	if con_efectos.is_empty():
		for c in anim.get_animation_list():
			if c not in SIN_EFECTOS:
				con_efectos.append(c)
	_velos = modelo.find_child("PielVelos", true, false) as MeshInstance3D
	if _velos != null:                                     # la nube de perfume y el foco: transparentes
		_mat_velo = ShaderMaterial.new()
		_mat_velo.shader = VELO
		_velos.material_override = _mat_velo
		_velos.extra_cull_margin = 2.0
		_velos.lod_bias = 128.0
		_velos.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_velos.visible = false


func _exit_tree() -> void:
	_mostrar()
	_callar()


# ------------------------------------------------------------------ lo que le pregunta monstruo3d.gd

func _elegir_especial(dist: float) -> bool:
	var j := _jugador()
	if j == null or absf(j.global_position.y - m.global_position.y) > 2.4:
		return false
	var vida := float(m.vida) / maxf(1.0, float(m.vida_max))
	if not _berrinche and vida < 0.5:
		_berrinche = true
		return _hacer("berrinche", 0.10)
	if _pausa > 0.0:
		return false
	var opciones := {}
	for k in ATAQUES:
		var a: Array = ATAQUES[k]
		if float(_espera.get(k, 0.0)) <= 0.0 and dist >= float(a[0]) and dist <= float(a[1]) and vida <= float(a[4]) and k not in _hechos:
			opciones[k] = [float(a[3]) * (1.6 if _furioso and float(a[4]) < 0.8 else 1.0)]
	if opciones.is_empty():
		return false
	var cual := _sortear(opciones, 0)
	_anotar(cual)
	return _hacer(cual, 0.12)


func _anotar(cual: String) -> void:
	_espera[cual] = float(ATAQUES[cual][2])
	_hechos.append(cual)
	if _hechos.size() > 3:
		_hechos.pop_front()


## Con el espejo adelante casi nada le hace daño, y lo que le tiran vuelve por tres, más fuerte.
func al_recibir(danio: int, _de_bot: bool) -> int:
	if _que != ACCION or _nombre != "devuelve" or _t < float(RECIBE[0]) or _t > float(RECIBE[1]):
		return danio
	_guarda += 1
	_vuelve = minf(0.9, _vuelve + 0.3)
	var p := _hueso("Vidrio")
	Luz.destello(_mundo(), p, 1.7, 0.22, Color(CIELO, 0.95))
	if _calidad < 3:
		Luz.aro(_mundo(), p, _frente(), 0.15, 1.1, 0.35, Color(CIELO, 0.9))
	Son.ef("impacto_magia", p, -7.0, 1.5)
	return maxi(1, int(danio * 0.25))


# ------------------------------------------------------------------ ayudas

## De medidas del modelo (x a su izquierda, z adelante) al piso del mundo.
func _en(x: float, z: float) -> Vector3:
	var k := float(m._escala)
	var p := m.global_position - _sale + (_dir * z + Vector3(_dir.z, 0, -_dir.x) * x) * k
	p.y = _suelo(p)
	return p


func _hueso(nombre: String) -> Vector3:
	var i := esq.find_bone(nombre)
	return (esq.global_transform * esq.get_bone_global_pose(i)).origin if i >= 0 else m.global_position + Vector3.UP * 1.5


## A qué velocidad va la animación en ese segundo, y cuántos segundos de verdad hay entre dos momentos.
func _ritmo_en(accion: String, s: float) -> float:
	for q in PLAN[accion][2]:
		if s >= float(q[0]) and s < float(q[1]):
			return float(q[2])
	return 1.0


func _tarda(accion: String, a: float, b: float) -> float:
	var total := b - a
	for q in PLAN[accion][2]:
		var parte := maxf(0.0, minf(b, float(q[1])) - maxf(a, float(q[0])))
		total += parte / float(q[2]) - parte
	return total


func _a_ritmo(r: float) -> void:
	if not is_equal_approx(r, _ritmo):
		_ritmo = r
		anim.speed_scale = r


func _marcar(donde: Vector3, r: float, segundos: float, tex := "anillo") -> void:
	Luz.marca(_mundo(), donde + Vector3.UP * 0.05, r * float(m._escala), maxf(0.12, segundos), ROJO, tex, 0.8)


func _franja(a: Vector3, b: Vector3, ancho: float, segundos: float) -> void:
	Luz.franja(_mundo(), a + Vector3.UP * 0.05, b + Vector3.UP * 0.05, ancho * float(m._escala), maxf(0.12, segundos), ROJO)


## ¿Está el jugador en el círculo? (medido en el piso). Con `otro`, en toda la franja que va de uno a otro.
func _alcanza(centro: Vector3, r: float, otro := Vector3.INF) -> bool:
	var j := _jugador()
	if j == null:
		return false
	var cerca := centro
	if otro != Vector3.INF:
		var a := _plano(otro - centro)
		cerca = centro + a * clampf(_plano(j.global_position - centro).dot(a) / maxf(a.length_squared(), 0.001), 0.0, 1.0)
	return _plano(j.global_position - cerca).length() <= r * float(m._escala) and absf(j.global_position.y - centro.y) < 2.6


## Daña al jugador si lo alcanza. mult: veces su ataque. clave: esa parte pega una sola vez. En las copias se ve el golpe y nada más.
func _pegar(centro: Vector3, r: float, mult: float, clave := "", otro := Vector3.INF) -> bool:
	if (clave != "" and _dados.has(clave)) or not _alcanza(centro, r, otro):
		return false
	if clave != "":
		_dados[clave] = true
	return _danar(mult)


func _danar(mult: float) -> bool:
	var j := _jugador()
	if j == null:
		return false
	if m.replica:
		golpe_visual(j.global_position)
		return false
	if float(m.fallo_estados) > 0.0 and randf() < float(m.fallo_estados):
		return false
	var danio := maxi(1, int(round(float(m.datos["ataque"]) * mult * float(m.mult_danio_estados) * randf_range(0.9, 1.1))))
	if j.has_method("recibir_danio"):
		j.recibir_danio(danio, m)
		if int(m.generacion) >= 0 and not m.impacto_sala.is_valid():
			Red.danio_fauna(m.indice_red, m.generacion, danio)      # para el reparto: quién aguantó más
	golpe_visual(j.global_position)
	return true


func golpe_visual(objetivo: Vector3) -> void:
	Son.ef("impacto_corte", objetivo, -11.0, 1.15)
	if _calidad < 3:
		Luz.destello(_mundo(), objetivo + Vector3.UP * 0.9, 1.0, 0.14, Color(1.0, 0.85, 0.92, 0.9))


func _estado_a(cual: String, s: float, valor: float, desde: Vector3) -> void:
	if m.replica:
		return
	var j := _jugador()
	var e: Estados = Estados.de(j) if j != null else null
	if e != null:
		e.aplicar(cual, s, valor, desde, m)


## Lo empuja `bloques` hacia el otro lado de `desde`, pero nunca al agua (vive en un muelle), a un barranco ni lejos de su casa.
func _empujar(s: float, bloques: float, desde: Vector3) -> void:
	var j := _jugador()
	if j == null or m.replica:
		return
	var d := _plano(j.global_position - desde).normalized()
	for k in [1.0, 0.75, 0.5, 0.25]:
		var a: Vector3 = j.global_position + d * bloques * float(k)
		if not m.mundo.es_agua_o_lava(m.mundo.celda_de(a)) and _plano(a - m.origen).length() < float(m.LARGO_CORREA) - 6.0 and _suelo(j.global_position) - _suelo(a) < 1.6:
			_estado_a("empujado", s, bloques * float(k), desde)
			return


func _sacudir(fuerza: float, dur: float) -> void:
	var j: Node3D = m.jugador
	if j == null or not is_instance_valid(j) or j.global_position.distance_to(m.global_position) > 20.0:
		return
	var cam = j.get("camara")
	if cam != null and cam.has_method("sacudir"):
		cam.sacudir(fuerza, dur)


## El golpe en el piso: anillo, polvo rosado y un poco de luz si el celular da.
func _reventar(donde: Vector3, f: float, color := ROSA, polvo := true) -> void:
	Luz.onda(_mundo(), donde + Vector3.UP * 0.06, 0.3 * f, 2.2 * f, 0.42, Color(color, 0.9))
	if polvo:
		_nube(donde + Vector3.UP * 0.12, int(7 * f) + 2, 0.85 * f)
	if _calidad < 2:
		Luz.relampago(_mundo(), donde + Vector3.UP * 1.2, color, 2.6 * f, 5.0 * f, 0.3)


## Gotas y mancha de tinta.
func _entintar(donde: Vector3, f: float) -> void:
	Luz.mancha(_mundo(), donde + Vector3.UP * 0.04, 1.2 * f, 3.2, TINTA)
	if _calidad < 3:
		Luz.soltar(_mundo(), donde + Vector3.UP * 0.6, {"tex": "suave", "tapa": 1.0, "n": int(14 * f), "vida": 0.7, "r": 0.2 * f, "abre": 70.0, "vel": [1.8 * f, 4.2 * f], "freno": 1.0,
				"grav": Vector3(0, -9, 0), "tam": [0.10, 0.26], "color": [[0.0, Color(TINTA, 1.0)], [0.8, Color(TINTA, 1.0)], [1.0, Color(TINTA, 0.0)]]})


## Sus sonidos van calzados con la animación: siempre al mismo tono, y si lo interrumpen se callan.
func _sonar(nombre: String, db := 0.0, tono := 1.0, hasta := 26.0) -> void:
	if nombre == "":
		return
	var cam := get_viewport().get_camera_3d()
	if cam != null and cam.projection != Camera3D.PROJECTION_ORTHOGONAL and cam.global_position.distance_to(m.global_position) > hasta:
		return
	var v := Son.ef(nombre, m.global_position + Vector3.UP * 1.5, db, tono, 0.0)
	if nombre != paso_sonido:
		_callar()
		_voz = v


func _callar() -> void:
	var v := _voz
	_voz = null
	if v != null and is_instance_valid(v) and v.playing:
		var baja := v.create_tween()
		baja.tween_property(v, "volume_db", v.volume_db - 40.0, 0.16)
		baja.tween_callback(v.finished.emit)


# ------------------------------------------------------------------ apuntar y acomodarse

## Lo que tienen todos: mira al jugador, fija la puntería, se prepara lento y pega rápido.
func _preparar(accion: String) -> void:
	var p: Array = PLAN[accion]
	if _t < float(p[0]):
		_mirar_jugador()
	elif _pasa(float(p[0])):
		_fijar(accion, float(p[1]))
	else:
		m._mirar(_dir)
	_a_ritmo(_ritmo_en(accion, _t))


func _fijar(accion: String, lejos: float) -> void:
	var j := _jugador()
	var d := _plano(j.global_position - m.global_position) if j != null else _frente() * 3.0
	_dir = d.normalized() if d.length() > 0.1 else _frente()
	_desde = m.global_position
	_corre_ = 0.0
	if lejos > 0.0 and m.puede_mover_estados:
		var falta := clampf(d.length() - lejos * float(m._escala), -1.0, 1.8)
		for k in [1.0, 0.5]:
			if _celda_ok(_desde + _dir * falta * float(k), _desde):
				_corre_ = falta * float(k)
				break
	_avisar(accion)


## Se desliza sobre los tentáculos hasta donde tiene que estar entre dos momentos de la animación.
func _acomodar(t0: float, t1: float) -> void:
	if _corre_ == 0.0 or _t0 > t1:
		return
	var p := _desde + _dir * _corre_ * smoothstep(t0, t1, _t) + _sale
	m.global_position = Vector3(p.x, lerpf(m.global_position.y, _suelo(p), 0.3), p.z)


## Dónde va a caer todo, en cuanto deja de apuntar.
func _avisar(accion: String) -> void:
	var fin := m.global_position
	m.global_position += _dir * _corre_                      # las marcas, desde donde va a estar cuando pegue
	match accion:
		"abanico":
			_marcar(_en(0, 1.50), 0.95, _tarda(accion, 0.10, 0.80))
		"cachetadas":
			_marcar(_en(0, 1.55), 0.95, _tarda(accion, 0.16, 0.60))
		"pirueta":
			_marcar(_en(0, 0), 1.80, _tarda(accion, 0.20, 0.867))
		"andanada":
			_marcar(_en(0, 2.35), 0.95, _tarda(accion, 0.55, 1.333))
		"look":
			_marcar(_en(0, 2.10), 0.85, _tarda(accion, 0.12, 0.50))
		"falda":
			_marcar(_en(0, 1.75), 1.20, _tarda(accion, 0.14, 1.30))
		"peinazo":
			_franja(_en(0.2, 0.9), _en(0, 2.9), 0.80, _tarda(accion, 0.30, 0.80))
		"espejazo":
			_marcar(_en(0, 1.62), 0.95, _tarda(accion, 0.34, 0.80))
		"devuelve":
			_marcar(_en(0, 2.75), 0.90, _tarda(accion, 1.70, 2.20))
		"salon":
			_marcar(_en(0, 2.40), 1.25, _tarda(accion, 0.44, 1.333), "runas")
		"beso":
			_franja(_en(0, 1.0), _en(0, 3.1), 0.75, _tarda(accion, 0.50, 1.10))
		"hipnosis":
			_franja(_en(0, 0.9), _en(0, 3.7), 0.90, _tarda(accion, 0.50, 1.20))
		"perfume":
			_marcar(_en(0, 2.45), 1.10, _tarda(accion, 0.56, 1.867))
		"autografo":
			_marcar(_en(0, 2.30), 1.20, _tarda(accion, 0.60, 2.80))
		"reflejos":
			_marcar(_en(0, 2.35), 0.95, _tarda(accion, 0.72, 1.90))
	m.global_position = fin


# ------------------------------------------------------------------ cada ataque

func _hacer(nombre: String, mezcla := 0.08) -> bool:
	_dados.clear()
	_corre_ = 0.0
	_guarda = 0
	_vuelve = 0.0
	_agarro = false
	_fallo = false
	if not super(nombre, mezcla):
		return false
	if PLAN.has(nombre):
		_a_ritmo(_ritmo_en(nombre, 0.0))
	return true


func _dura() -> float:
	return _tarda(_nombre, 0.0, minf(_planta, _fin)) if PLAN.has(_nombre) else super()


func _visto(accion: String, _puntos: Array) -> void:
	if ATAQUES.has(accion):
		_anotar(accion)
	elif accion == "berrinche":
		_berrinche = true


func acto_red(nombre: String, puntos: Array) -> void:
	match nombre:
		"+agarra":
			_agarro = SUELTA.has(_nombre) or _nombre == "salon"
		"+falla":
			_fallo = SUELTA.has(_nombre)
			_agarro = false
			_mostrar()
		"+devuelve":
			_guarda = 1
		_:
			super(nombre, puntos)


func _paso(accion: String, delta: float) -> void:
	if not PLAN.has(accion):
		return
	if accion == "berrinche":
		_patalear()
		return
	_preparar(accion)
	match accion:
		"abanico":
			_acomodar(0.10, 0.40)
			if _pasa(0.433):
				_pegar(_en(0, 1.50), 0.95, 0.35)
			if _pasa(0.80):
				_pegar(_en(0, 1.50), 0.95, 0.35)
				_franja(_en(0, 1.4), _en(0, 4.2), 0.80, 0.55)
			if _t > 1.30 and _t < 1.72:                      # las cinco navajas
				_pegar(_en(0, 1.62 + 2.7 * (_t - 1.30) / 0.42), 0.80, 0.6, "navajas")
		"cachetadas":
			_acomodar(0.16, 0.54)
			for i in CACHETADAS_T.size():
				if _pasa(float(CACHETADAS_T[i])):
					_pegar(_en(0, 1.55), 0.95, 0.13)
			if _pasa(2.0):
				_marcar(_en(0, 1.65), 1.0, 0.267)
			if _pasa(2.267):
				_reventar(_en(0, 1.7), 0.8)
				_sacudir(0.12, 0.25)
				if _pegar(_en(0, 1.65), 1.0, 0.7):
					_empujar(0.3, 2.0, m.global_position)
		"pirueta":
			_acomodar(0.20, 0.80)
			if _pasa(0.62):
				_nube(m.global_position + Vector3.UP * 0.1, 9, 1.1)
			for i in 3:
				if _pasa(0.867 + 0.267 * i):
					if _pegar(_en(0, 0), 1.80, 0.55) and i == 2:
						_empujar(0.35, 2.2, m.global_position)
		"andanada":
			_acomodar(0.55, 0.95)
			for i in 3:
				if _pasa(0.98 + 0.2 * i):
					_sacudir(0.05, 0.12)
				if _pasa(1.333 + 0.2 * i):
					_reventar(_en(0, 2.35), 0.55)
					_pegar(_en(0, 2.35), 0.95, 0.5)
		"look":
			_cambio_look(delta)
		"falda":
			_falda(delta)
		"peinazo":
			_acomodar(0.30, 0.60)
			if _pasa(0.80) and _pegar(_en(0.2, 0.9), 0.80, 0.65, "", _en(0, 2.9)):
				_sacudir(0.05, 0.12)
			if _pasa(0.90):
				_franja(_en(-0.4, 3.0), _en(0, 1.0), 0.80, 0.40)
			if _pasa(1.30):
				_pegar(_en(0, 1.0), 0.80, 0.65, "", _en(-0.2, 2.9))
		"espejazo":
			_acomodar(0.34, 0.74)
			if _pasa(0.80):
				_reventar(_en(0, 1.62), 1.2, CIELO)
				_sacudir(0.16, 0.3)
				if _pegar(_en(0, 1.62), 0.95, 1.5):
					_empujar(0.25, 1.5, m.global_position)
		"devuelve":
			_devolver()
		"salon":
			_salon()
		"beso":
			_acomodar(0.50, 0.95)
			for i in 3:
				if _pasa([1.10, 1.367, 1.667][i]):
					var c := _en(0, 2.55)
					if i == 2:
						_entintar(c, 1.0)
					if _pegar(_en(0, 1.0), 0.75, [0.35, 0.45, 0.70][i], "", _en(0, 3.1)) and i == 2:
						_estado_a("cegado", 2.0, 30.0, c)
		"hipnosis":
			_hipnotizar(delta)
		"perfume":
			_acomodar(0.56, 1.20)
			for i in PERFUME_T.size():
				if _pasa(float(PERFUME_T[i])) and _pegar(_en(0, 2.45), 1.10, 0.42):
					_estado_a("frenado", 1.2, 25.0, _en(0, 2.45))
		"autografo":
			_acomodar(0.60, 0.95)
			if _pasa(2.80):
				var c := _en(0, 2.30)
				_reventar(c, 1.3, Color(0.55, 0.30, 0.85), false)
				_entintar(c, 1.4)
				_sacudir(0.16, 0.35)
				if _pegar(c, 1.20, 1.8):
					_estado_a("frenado", 1.6, 30.0, c)
		"reflejos":
			_acomodar(0.72, 1.40)
			for i in REFLEJO_T.size():
				if _pasa(float(REFLEJO_T[i])):
					_pegar(_en(0, 2.35), 0.95, 0.38)
			if _pasa(2.933):
				_reventar(_en(0, 2.35), 0.9, CIELO)
				_sacudir(0.12, 0.25)
				if _pegar(_en(0, 2.35), 1.0, 0.9):
					_empujar(0.25, 1.4, m.global_position)
		"ovacion":
			_acomodar(0.95, 1.45)
			for i in ROSAS.size():
				var cae := ROSA_T + i / 6.0
				var c := _en(float(ROSAS[i][0]), float(ROSAS[i][1]))
				if _pasa(maxf(0.95, cae - 0.80)):
					_marcar(c, 0.52, cae - maxf(0.95, cae - 0.80))
				if _pasa(cae):
					if _calidad < 3:
						Luz.onda(_mundo(), c + Vector3.UP * 0.06, 0.1, 0.8, 0.3, Color(ROSA, 0.8))
					_pegar(c, 0.56, 0.6)


## Se le cae la peluca: silencio, y pataleta de ocho brazos en redondo. Desde ahí, más rápido.
func _patalear() -> void:
	_encarar()
	_dir = _frente()
	if _pasa(1.0):
		_marcar(m.global_position, 2.35, 0.80)
	for i in BERRINCHE_T.size():
		if _pasa(float(BERRINCHE_T[i])):
			_reventar(m.global_position, 0.9 + 0.12 * i, Color(1.0, 0.30, 0.22), i % 2 == 0)
			_sacudir(0.08, 0.15)
			_pegar(m.global_position, 2.35, 0.25)
	if _pasa(2.40):
		_marcar(m.global_position, 2.7, 0.53)
	if _pasa(2.933):
		_reventar(m.global_position, 1.9, Color(1.0, 0.25, 0.18))
		_sacudir(0.26, 0.5)
		if _pegar(m.global_position, 2.7, 0.9):
			_empujar(0.4, 3.0, m.global_position)
		_furioso = true
		m.mult_furia = 1.25


## Lo que tienen los que agarran: en `s` prueba si el jugador está ahí. Si no está, desde `libre` lo suelta y sigue con otra cosa (devuelve false).
## Solo decide el juego que lo maneja; las copias esperan su aviso.
func _agarrar(s: float, centro: Vector3, r: float, otro := Vector3.INF) -> void:
	if not _pasa(s) or m.replica:
		return
	var j := _jugador()
	if j == null or not _alcanza(centro, r, otro):
		_fallo = true
		m.avisar_acto("+falla")
		return
	_estado_a("aturdido", _tarda(_nombre, s, float(SUELTA[_nombre])), 0.0, m.global_position)
	var e := Estados.si_hay(j)
	if e == null or not e.tiene("aturdido"):                   # es inmune: le pega, pero no lo agarra
		_danar(0.8)
		_fallo = true
		m.avisar_acto("+falla")
		return
	_agarro = true
	_presa = j
	m.avisar_acto("+agarra")


## Se le pasó antes el aturdimiento (una carta, un aliado que se lo quita): se suelta en ese momento, no lo retiene.
func _revisar_presa() -> void:
	if m.replica or not _agarro or _presa == null or _t > float(SUELTA[_nombre]) - 0.12:
		return
	var e := Estados.si_hay(_presa) if is_instance_valid(_presa) else null
	if e != null and e.tiene("aturdido") and _presa.get("ko") != true:
		return
	_mostrar()
	_agarro = false
	_fallo = true
	_presa = null
	m.avisar_acto("+falla")


## En las copias, en ese segundo ya tiene que saberse. true = todavía no: que espere.
func _sin_aviso(s: float, delta: float) -> bool:
	if not m.replica or _agarro or _fallo or _t < s:
		return false
	return _aguarda(s, delta)


## Lo agarra con dos brazos, lo mete en una nube de peinetas y tijeras y lo devuelve con peluca nueva.
func _cambio_look(delta: float) -> void:
	_acomodar(0.12, 0.44)
	_agarrar(0.50, _en(0, 2.10), 0.90)
	if _pasa(0.50) and _agarro:
		_danar(0.25)
		_estado_a("atraido", 0.28, maxf(0.0, _plano(_presa.global_position - m.global_position).length() - 1.45) if _presa != null else 0.0, m.global_position)
	if _sin_aviso(0.78, delta):
		return
	_revisar_presa()
	if _t >= 0.78 and _t < 2.55 and not _agarro:
		_soltar()
		return
	if _t >= 0.84 and _t < 2.50 and _agarro and not _oculta:
		_tapar()
	for s in LOOK_T:
		if _pasa(float(s)):
			_danar(0.16)
	if _pasa(2.55):
		var j := _jugador()
		_mostrar()
		_presa = null
		if j != null:
			_nube(j.global_position + Vector3.UP * 0.9, 9, 0.9)
			_peluquear(j)
			_danar(0.35)


## Salta, se abre como un paraguas y cae encima. Si lo agarra: tres apretones y lo escupe.
func _falda(delta: float) -> void:
	_acomodar(0.14, 1.20)
	var cuerpo := _hueso("Cuerpo")
	sube = maxf(0.0, cuerpo.y - m.global_position.y - esq.get_bone_global_rest(esq.find_bone("Cuerpo")).origin.y * float(m._escala)) if _t < 1.30 else 0.0
	var puesto: Vector3 = m.global_position - _sale            # el monstruo de verdad va con su cuerpo: se le puede pegar donde está
	_sale = _plano(cuerpo - puesto) if _t < 3.5 else Vector3.ZERO
	m.global_position = puesto + _sale
	m._pivote.position = Vector3(-_sale.x, 0, -_sale.z)
	if _pasa(1.30):
		_reventar(_en(0, 1.75), 1.4)
		_sacudir(0.20, 0.35)
	_agarrar(1.30, _en(0, 1.75), 1.20)
	if _pasa(1.30) and _agarro:
		_danar(0.9)
		_tapar()
	_revisar_presa()
	if m.replica and _agarro and not _oculta and _t < 2.6:
		_tapar()
	if _sin_aviso(1.40, delta):
		return
	if _t >= 1.40 and _t < 2.55 and not _agarro:               # no hay nadie abajo: se levanta enseguida
		_callar()
		_a_ritmo(3.2)
		return
	for s in [1.70, 2.033, 2.367]:
		if _pasa(s) and _agarro:
			_danar(0.2)
			_sacudir(0.05, 0.12)
	if _pasa(2.667) and _agarro:
		_mostrar()
		_presa = null
		_danar(0.3)
		_empujar(0.3, 2.2, _en(0, 1.4))


## Los anillos de colores lo alcanzan, camina solo hasta él y le toca la cachetada.
func _hipnotizar(delta: float) -> void:
	_acomodar(0.50, 1.10)
	_agarrar(1.20, _en(0, 0.9), 0.95, _en(0, 3.7))
	if _pasa(1.30) and _presa != null:
		_estado_a("atraido", _tarda("hipnosis", 1.30, 2.80), maxf(0.0, _plano(_presa.global_position - m.global_position).length() - 1.52), m.global_position)
	if _sin_aviso(1.50, delta):
		return
	_revisar_presa()
	if _t >= 1.50 and _t < 3.10 and not _agarro:
		_soltar()
		return
	if _pasa(3.10):
		_presa = null
		_reventar(_en(0, 1.52), 0.9)
		_sacudir(0.14, 0.3)
		if _pegar(_en(0, 1.52), 1.2, 1.5):
			_empujar(0.3, 2.4, m.global_position)


## El rayo rebota en los seis espejos: mientras tanto aturde. Después revientan, con tiempo de salir caminando entre ellos.
func _salon() -> void:
	_acomodar(0.44, 1.10)
	for i in SALON_T.size():
		if _pasa(float(SALON_T[i])):
			var dio := _pegar(_en(0, 2.40), 1.25, 0.12)
			if i == 0 and dio:
				_estado_a("aturdido", _tarda("salon", 1.333, 2.133), 0.0, m.global_position)
	if _pasa(2.133):
		_marcar(_en(0, 2.40), 1.30, _tarda("salon", 2.133, 2.667))
	if _pasa(2.667):
		_reventar(_en(0, 2.40), 1.4, CIELO)
		_sacudir(0.18, 0.35)
		_pegar(_en(0, 2.40), 1.30, 1.0)


## Con el espejo adelante recibe lo que le tiren (al_recibir) y lo devuelve por tres.
func _devolver() -> void:
	_acomodar(1.70, 2.05)
	if _pasa(float(RECIBE[0])) and _calidad < 3:
		Luz.aro(_mundo(), _hueso("Vidrio"), _frente(), 0.5, 0.2, 0.5, Color(CIELO, 0.7))
	if _pasa(float(RECIBE[1])) and _guarda > 0:
		m.avisar_acto("+devuelve")
	for i in 3:
		if _pasa([2.20, 2.333, 2.467][i]):
			var c := _en(0.16 * (i - 1), 2.75)
			_reventar(c, 0.6 + 0.12 * i + (0.35 if _guarda > 0 else 0.0), ROSA)
			if _pegar(_en(0, 2.75), 0.92, 0.45 + _vuelve / 3.0) and i == 2:
				_empujar(0.22, 1.2, m.global_position)


# ------------------------------------------------------------------ tapar y devolver al jugador

## El modelo de un jugador: el de este juego o uno de la red.
func _cuerpo_de(j: Node3D) -> Node3D:
	for p in ["modelo", "_modelo"]:
		if j != null and is_instance_valid(j) and j.get(p) is Node3D and j.get(p) != j:
			return j.get(p)
	return null


## Lo tapó la nube o la falda: no se lo ve (en primera persona ya no se veía).
func _tapar() -> void:
	if m.replica:
		_presa = _jugador()
	var cuerpo := _cuerpo_de(_presa)
	if cuerpo != null:
		_oculta = true
		cuerpo.visible = false


## Lo devuelve a la vista, pase lo que pase (lo soltó, lo derrotaron, se fue).
func _mostrar() -> void:
	if not _oculta:
		return
	_oculta = false
	var j := _presa
	var cuerpo := _cuerpo_de(j)
	if cuerpo != null:
		var cam = j.get("camara")
		cuerpo.visible = not (cam != null and is_instance_valid(cam) and cam.get("primera_persona") == true) \
				and not (j.has_method("oculto") and j.get("_enemigo") == true and j.oculto())      # uno de la red que se volvió invisible


## La peluca que le queda puesta un ratito.
class Postiza extends Node3D:
	var de: Node3D = null
	var cuerpo: Node3D = null
	var t := 0.0
	func _process(dt: float) -> void:
		t += dt
		if t > 4.0 or not is_instance_valid(de) or not is_instance_valid(cuerpo):
			queue_free()
			return
		visible = cuerpo.is_visible_in_tree()
		var tam := 1.3 * minf(1.0, t * 9.0) * (1.0 - smoothstep(3.6, 4.0, t)) + 0.001
		var baila := Basis.from_euler(Vector3(0.05 * sin(t * 7.0) * exp(-t), 0.0, 0.09 * sin(t * 9.0) * exp(-t * 0.8)))
		global_transform = Transform3D((cuerpo.global_basis.orthonormalized() * baila).scaled(Vector3.ONE * tam),
				cuerpo.to_global(Vector3(0, 1.52, 0)) + Vector3.UP * 1.4 * maxf(0.0, t - 3.6))

func _peluquear(j: Node3D) -> void:
	var cuerpo := _cuerpo_de(j)
	if cuerpo == null or _calidad >= 3:
		return
	var p := Postiza.new()
	p.de = j
	p.cuerpo = cuerpo
	var n: Node3D = (load("res://arte3d/monstruos/pulpo/peluca.glb") as PackedScene).instantiate()
	var mat := ShaderMaterial.new()
	mat.shader = m._mat.shader
	mat.set_shader_parameter("calidad", _calidad)
	for q in n.find_children("*", "MeshInstance3D", true, false):
		(q as MeshInstance3D).material_override = mat
	p.add_child(n)
	_mundo().add_child(p)
	p.global_position = j.global_position + Vector3.UP * 1.5


# ------------------------------------------------------------------ lo que cambia de las demás criaturas

func _vivir(delta: float) -> void:
	_pausa = maxf(0.0, _pausa - delta)
	for k in _espera:
		_espera[k] = maxf(0.0, float(_espera[k]) - delta)
	if m._estado == "paseo" and float(m.vida) >= float(m.vida_max):
		_furioso = false                                       # volvió a su lugar: el próximo encuentro empieza de nuevo
		_berrinche = false
		m.mult_furia = 1.0
	if _nombre != "falda" and _sale != Vector3.ZERO:           # se lo cortaron debajo de la falda: vuelve a su lugar donde quedó
		_sale = Vector3.ZERO
		m._pivote.position = Vector3.ZERO
	if _velos != null:
		_velos.visible = _efectos != null and _efectos.visible


func _una_vez(clip: String, que: int, mezcla: float, ritmo: float, planta := 0.0, sonido := "", db := 0.0, tono := 1.0) -> void:
	_callar()
	_mostrar()
	_presa = null
	super(clip, que, mezcla, ritmo, planta, sonido, db, tono)


func _soltar() -> void:
	var era := _nombre
	if _t < _fin - 0.15:
		_callar()
	super()
	_mostrar()
	_presa = null
	if ATAQUES.has(era) or era == "berrinche":
		_pausa = randf_range(0.9, 1.6) if _furioso else randf_range(1.5, 2.6)
		m._enfriamiento = maxf(float(m._enfriamiento), 0.5)


func _cambio(venia: String, ahora: String) -> void:
	if ahora == "caza" and venia == "paseo":
		_pausa = 1.2
	super(venia, ahora)


func _morir(delta: float) -> void:
	if _muerto < 0.0:
		super(delta)
		_sonar("pulpo_muere")
		return
	super(delta)
