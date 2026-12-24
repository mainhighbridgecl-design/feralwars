extends Node3D
## León del Alba, jefe del Desierto de los Arenales ("kit": "leon_alba" en monstruos.json). Va de hijo del monstruo
## (monstruo3d.gd) y hace tres cosas: elige y mezcla sus animaciones, lanza sus ataques y dibuja su luz y su fuego.
## El golpe normal (zarpazos, con cada mano) lo maneja monstruo3d.gd con su aviso; los otros ocho están acá:
##   mordida     de cerca: agarra al jugador, lo sacude y lo lanza
##   coletazo    de cerca, sobre todo si lo rodean o lo atacan por atrás: gira y la cola en llamas barre un círculo (quema)
##   salto       de lejos: marca dónde cae y salta encima (derriba)
##   embestida   de lejos: marca una franja, corre envuelto en fuego y derriba al que alcanza
##   lanzas      a distancia: los nueve rayos de su espalda caen de a uno donde está el jugador; el último, el grande
##   mirada      a distancia: los ojos queman el piso de lado a lado y esa línea explota medio segundo después
##   caida       bajo el 80 % de vida: se para en dos patas, golpea el piso y cae una columna de luz en el círculo marcado
##   rugido      al ver al jugador por primera vez (solo asusta) y, bajo el 90 % de vida, de cerca (aterra)
##   aparta      si pelean pegados a él, a veces se aleja corriendo y vuelve con uno de los de lejos
## Todo lo que pega se avisa antes: los ojos se ponen rojos y el lugar se marca en el suelo. Las marcas dan tiempo de salir caminando
## (3 bloques por segundo) a quien reacciona en unos 0,4 s: por eso prepara lento (_a_ritmo) y pega rápido.
## Solo decide y daña en el juego que maneja al monstruo; en los de los demás se lo ve hacer lo mismo contra ese jugador (acto_red).
## Los segundos de cada golpe son los de las animaciones (herramientas/leon_alba_clips.py y leon_alba_ataques.py).

const Estados := preload("res://juego3d/habilidades/estados.gd")
const Son := preload("res://juego3d/audio/son.gd")
const Luz := preload("res://juego3d/combate/luces_suaves.gd")
const FACETADO := preload("res://juego3d/materiales/facetado.gdshader")

const ORO := Color(1.0, 0.76, 0.34)
const NARANJA := Color(1.0, 0.48, 0.12)
const ROJO := Color(1.0, 0.10, 0.08)
const BLANCO := Color(1.0, 0.96, 0.88)

## ataque: [distancia mínima, máxima, segundos para repetirlo, qué tan seguido lo elige, con qué parte de la vida se le desbloquea]
const ATAQUES := {
	"mordida": [0.0, 3.6, 9.0, 3.0, 1.0],
	"coletazo": [0.0, 4.6, 12.0, 2.0, 1.0],
	"salto": [3.8, 7.5, 9.0, 3.0, 1.0],
	"embestida": [4.0, 9.5, 14.0, 3.0, 1.0],
	"lanzas": [2.0, 11.0, 16.0, 2.5, 1.0],
	"mirada": [2.8, 9.5, 15.0, 2.5, 1.0],
	"caida": [0.0, 10.0, 20.0, 2.5, 0.8],
	"rugido": [0.0, 6.5, 26.0, 1.2, 0.9],
	"aparta": [0.0, 3.4, 14.0, 2.4, 1.0],
}
## Segundos en que, mientras lo hace, no se lo puede llevar otro jugador.
const RETIENE := {"mordida": 2.3, "coletazo": 2.0, "salto": 2.0, "embestida": 3.4, "lanzas": 3.3, "mirada": 2.8, "caida": 2.7, "rugido": 2.8, "aparta": 1.7}
const CLIPS := {
	"mordida": "Mordida", "coletazo": "Coletazo", "salto": "Salto_de_caza", "embestida": "Embestida_carga",
	"lanzas": "Lanzas_del_alba", "mirada": "Mirada_fulminante", "caida": "Caida_del_sol", "rugido": "Rugido",
	"aparta": "Correr",
}
## A qué velocidad (bloques/s) calza el paso de cada animación con el suelo.
const V_CAMINA := 1.31
const V_TROTA := 3.79
const V_CORRE := 10.0
const V_EMBISTE := 11.0
const V_APARTA := 8.0

var m: Node3D = null
var modelo: Node3D = null
var anim: AnimationPlayer = null
var esq: Skeleton3D = null
var mat: ShaderMaterial = null
var _calidad := 1
var _hueso := {}                    # nombre -> índice en el esqueleto
var _ancla := {}                    # nombre -> BoneAttachment3D (de ahí salen luces y partículas)

var _ataque := ""                   # el que está haciendo ("" = ninguno)
var _t := 0.0                       # segundos desde que empezó
var _t0 := 0.0                      # el mismo reloj, en el cuadro anterior
var _ritmo := 1.0                   # a qué velocidad va ese reloj con su animación (menos de 1 = prepara más lento)
var _espera := {}                   # ataque -> segundos que faltan para poder repetirlo
var _pausa := 1.2                   # respiro entre un especial y otro
var _ultimo := ""
var _rugio := false                 # ya rugió al ver al jugador
var _pego := false                  # este ataque ya le pegó al jugador
var _dolio := false                 # el último golpe le quitó vida (no lo esquivó ni lo tapó un escudo)
var _lado := 1                      # con qué mano va el próximo zarpazo
var _zarpa := -1.0                  # segundos del zarpazo en curso (< 0: ninguno)
var _rapidez := 1.0

var _desde := Vector3.ZERO
var _hasta := Vector3.ZERO
var _dir := Vector3.FORWARD
var _fase := ""
var _recorrido := 0.0
var _blancos: Array[Vector3] = []
var _explota := []                  # mirada: [segundo, lugar]
var _hazes := []
var _cola: MeshInstance3D = null    # la barrida de fuego
var _garras := []
var _quemado: MeshInstance3D = null
var _aura: Luz.Chorro = null         # el fuego que lo envuelve al embestir
var _aura2: Luz.Chorro = null

var _presa: Node3D = null           # el jugador en la boca
var _cuerpo: Node3D = null          # su modelo
var _cuerpo_base := Transform3D.IDENTITY
var _cuerpo_desde := Transform3D.IDENTITY
var _vuelo := -1.0

var _reloj := 0.0
var _v := 0.0
var _antes := Vector3.ZERO
var _descanso := 5.0
var _muerto := -1.0
var _estatua := false               # congelado o petrificado: no mueve ni un pelo
var _calor := 0.0
var _luz_pecho: OmniLight3D = null
var _luz_ojos: OmniLight3D = null
var _motas: CPUParticles3D = null
var _brasas: CPUParticles3D = null
var _estelas := []
var _malla_lanza: ArrayMesh = null
var _azar := RandomNumberGenerator.new()      # el de lo que tiene que caer en el mismo lugar en todos los juegos
var _acto_en := -99.0               # en las copias: cuándo avisaron el último ataque
var _golpe_en := -99.0              # en las copias: cuándo se vio el último golpe
var _agarra := false                # en las copias: avisaron que la mordida lo agarró


func preparar(monstruo: Node3D, _kit: String) -> void:
	m = monstruo
	name = "Especial"
	process_priority = 100              # después del jugador: así puede llevarlo en la boca
	for k in ATAQUES:
		_espera[k] = randf_range(0.0, 3.0)


func _ready() -> void:
	_calidad = int(m.calidad_actual)
	_antes = m.global_position
	m.set_meta("sus_tics_duelen", true)                    # su fuego quita vida (estados.gd)
	_montar()


## Busca el esqueleto y las animaciones del modelo y le cuelga sus luces.
func _montar() -> void:
	modelo = m._modelo
	mat = m._mat
	anim = modelo.find_child("AnimationPlayer", true, false) as AnimationPlayer
	var lista := modelo.find_children("*", "Skeleton3D", true, false)
	esq = lista[0] as Skeleton3D if not lista.is_empty() else null
	if anim == null or esq == null:
		push_warning("León del Alba: el modelo no trae esqueleto o animaciones")
		return
	_hueso.clear()
	_ancla.clear()
	for i in esq.get_bone_count():
		_hueso[esq.get_bone_name(i)] = i
	for n in ["Cabeza", "Cuello", "Grupa", "Mecha", "SolPecho", "FxFulgor"]:
		var b := BoneAttachment3D.new()
		b.bone_name = n
		esq.add_child(b)
		_ancla[n] = b
	for q in modelo.find_children("*", "MeshInstance3D", true, false):
		(q as MeshInstance3D).extra_cull_margin = 5.0
	_luz_pecho = OmniLight3D.new()
	_luz_pecho.light_color = Color(1.0, 0.72, 0.36)
	_luz_pecho.omni_range = 4.5
	_luz_pecho.shadow_enabled = false
	_ancla["SolPecho"].add_child(_luz_pecho)
	_luz_ojos = OmniLight3D.new()
	_luz_ojos.omni_range = 3.0
	_luz_ojos.position = Vector3(0, 0.1, 0.9)
	_luz_ojos.shadow_enabled = false
	_ancla["Cabeza"].add_child(_luz_ojos)
	_motas = Luz.soltar_en(_ancla["Cuello"], Vector3(0, -0.2, -0.5), {"tex": "destello", "n": 22, "vida": 2.6, "dura": -1.0,
			"forma": "caja", "caja": Vector3(1.5, 1.2, 2.0), "vel": [0.1, 0.4], "abre": 40.0, "tam": [0.06, 0.17], "curva": "brilla", "color": Luz.ORO})
	_brasas = Luz.soltar_en(_ancla["Mecha"], Vector3(0, 0.4, 0), {"tex": "suave", "n": 14, "vida": 0.9, "dura": -1.0, "r": 0.2,
			"vel": [0.4, 1.1], "abre": 25.0, "tam": [0.06, 0.16], "color": Luz.CHISPA})
	for sg in 2:
		var c: MeshInstance3D = Luz.cinta(m, false, 0.34, 0.075, BLANCO)
		c.empuje = Vector3(0, 0.9, 0)
		_estelas.append(c)
	_poner("Idle", 0.0)
	poner_calidad(_calidad)


## 0-1 todo · 2 sin luces y con menos partículas · 3 la malla liviana y casi sin efectos.
func poner_calidad(n: int) -> void:
	_calidad = n
	if esq == null:
		return
	for q in modelo.find_children("Piel*", "MeshInstance3D", true, false):
		q.visible = (q.name == "PielBaja") == (n >= 3)
	_luz_pecho.visible = n < 2
	_luz_ojos.visible = n < 2
	_motas.emitting = n < 2
	_brasas.emitting = n < 3
	for c in _estelas:
		c.visible = n < 2


func _exit_tree() -> void:
	_soltar_ya()
	for h in _hazes:
		if is_instance_valid(h):
			h.queue_free()
	for c in [_cola, _quemado]:                              # están en el mundo, no en él: que se apaguen y se borren solas
		if c != null and is_instance_valid(c):
			c.sigue = false


# ------------------------------------------------------------------ lo que le pregunta monstruo3d.gd

func ocupado() -> bool:
	return _ataque != ""


## (En las copias, mientras dura un ataque lo mueve él y no la red.)
func en_acto() -> bool:
	return _ataque != ""


## El juego que lo maneja empezó este ataque ("" = se lo cortaron): acá hace lo mismo, contra ese jugador y sin tocar al que mira.
func acto_red(cual: String, p: Array) -> void:
	_acto_en = _reloj
	if cual == "+agarra":
		_agarra = _ataque == "mordida"
		return
	if _ataque != "":
		_cortar()
		_calor = 0.0
	if anim == null or not ATAQUES.has(cual) or p.size() < 5 or _estatua or _muerto >= 0.0 or not m.puede_atacar_estados:
		return
	_rugio = true
	_zarpa = -1.0
	_terminar_garras()
	_azar.seed = int(p[0])
	_hasta = Vector3(float(p[3]), 0, float(p[4]))
	_hasta.y = _suelo(_hasta)
	_arrancar(cual, Vector3(float(p[1]), 0, float(p[2])))
	_antes = m.global_position


## La caza pregunta si conviene un especial ahora. true = empezó uno.
func intentar(dist: float) -> bool:
	if _ataque != "" or _pausa > 0.0 or _zarpa >= 0.0 or anim == null or m.replica or not m.puede_mover_estados or not m.puede_atacar_estados:
		return false
	var j := _jugador()
	if j == null or absf(j.global_position.y - m.global_position.y) > 4.0:
		return false
	if not _rugio:                                        # el primer encuentro: ruge y recién después pelea
		_rugio = true
		if dist > 3.4:
			return _empezar("rugido")
	var opciones := []
	var total := 0.0
	var vida: float = float(m.vida) / maxf(1.0, float(m.vida_max))
	for k in ATAQUES:
		var a: Array = ATAQUES[k]
		if float(_espera[k]) > 0.0 or dist < float(a[0]) or dist > float(a[1]) or vida > float(a[4]) or k == _ultimo:
			continue
		var peso := float(a[3])
		if k == "coletazo" and _por_atras(j):
			peso *= 4.0
		elif k == "mordida" and _por_atras(j):
			continue
		opciones.append([k, peso])
		total += peso
	while not opciones.is_empty():
		var tiro := randf() * total
		var cual := 0
		for i in opciones.size():
			tiro -= float(opciones[i][1])
			if tiro <= 0.0:
				cual = i
				break
		if _empezar(str(opciones[cual][0])):
			return true
		total -= float(opciones[cual][1])                 # no pudo (no hay lugar para saltar o correr): prueba otro
		opciones.remove_at(cual)
	return false


## monstruo3d.gd empieza su golpe normal: un zarpazo, una vez con cada mano, con el contacto justo cuando llega el daño.
func al_atacar(contacto: float) -> void:
	if anim == null:
		return
	_lado = -_lado
	_zarpa = 0.0
	_rapidez = 0.42 / maxf(0.1, contacto)
	_poner("Zarpazo_D" if _lado > 0 else "Zarpazo_I", 0.10, _rapidez)
	Son.ef("lince_rugido", m.global_position, -5.0, 0.74)
	_garras.clear()
	if _calidad < 3:
		for k in 3:
			_garras.append(Luz.cinta(m, false, 0.20, 0.085, Color(1.0, 0.62, 0.20, 1.0)))


## El zarpazo alcanzó al jugador.
func golpe_visual(objetivo: Vector3) -> void:
	Son.ef("hab_garras", objetivo, -3.0, 0.85)
	Son.ef("impacto_corte", objetivo, -3.0, 0.8)
	_impacto(objetivo + Vector3.UP, 0.8, Vector3(-_lado, 0.4, 0.4))
	_sacudir(0.07, 0.2)


# ------------------------------------------------------------------ ayudas

## A quién le hace lo que está haciendo: el jugador de este juego o, si al monstruo lo maneja otro y están peleando, ese otro.
func _jugador() -> Node3D:
	var j: Node3D = m.victima()
	if j == null or not is_instance_valid(j) or j.get("ko") == true or j.get("invisible") == true:
		return null
	return j


func _mundo() -> Node:
	return m.get_parent() if m.get_parent() != null else m


func _plano(v: Vector3) -> Vector3:
	return Vector3(v.x, 0, v.z)


func _suelo(p: Vector3) -> float:
	return float(m.mundo.superficie(m.mundo.celda_de(p)))


func _en_suelo(p: Vector3) -> Vector3:
	return Vector3(p.x, _suelo(p) + 0.06, p.z)


func _celda_ok(p: Vector3, desde: Vector3) -> bool:
	var c: Vector2i = m.mundo.celda_de(p)
	if m.mundo.es_agua_o_lava(c) or _plano(p - m.origen).length() > float(m.LARGO_CORREA):
		return false
	return absf(float(m.mundo.superficie(c)) - float(m.mundo.superficie(m.mundo.celda_de(desde)))) <= float(m.SUBE_MAX) * 1.5


## ¿El jugador está al costado o detrás?
func _por_atras(j: Node3D) -> bool:
	var d := _plano(j.global_position - m.global_position)
	return d.length() > 0.2 and d.normalized().dot(_frente()) < 0.35


## Hacia dónde mira el cuerpo de verdad (el giro es suave).
func _frente() -> Vector3:
	return Vector3(sin(modelo.rotation.y), 0, cos(modelo.rotation.y))


func _costado() -> Vector3:                                 # el +x del modelo
	return Vector3(cos(modelo.rotation.y), 0, -sin(modelo.rotation.y))


func _mirar_jugador() -> void:
	var j := _jugador()
	if j != null:
		m._mirar(_plano(j.global_position - m.global_position))


## Dónde está un hueso ahora mismo (en el mundo).
func _h(nombre: String) -> Transform3D:
	return esq.global_transform * esq.get_bone_global_pose(int(_hueso.get(nombre, 0)))


func _poner(clip: String, mezcla := 0.18, rapidez := 1.0) -> void:
	if anim.has_animation(clip):
		if anim.current_animation == clip and not anim.get_animation(clip).loop_mode == Animation.LOOP_NONE:
			anim.speed_scale = rapidez
			return
		anim.speed_scale = rapidez
		anim.play(clip, mezcla)


func _pasa(s: float) -> bool:
	return _t0 < s and _t >= s


## Cambia la velocidad del ataque en curso (la animación y su reloj, juntos).
func _a_ritmo(r: float) -> void:
	_ritmo = r
	anim.speed_scale = r


## Otra parte del mismo ataque: su reloj empieza de nuevo.
func _pasar_a(fase: String, clip: String, mezcla := 0.10, ritmo := 1.0) -> void:
	_fase = fase
	_t = -0.0001                                             # apenas antes de 0: así _pasa(0.0) avisa el primer cuadro
	_ritmo = ritmo
	_poner(clip, mezcla, ritmo)


## Daña al jugador si está en la zona. mult: veces su ataque. Con `otro`, la zona es toda la franja entre los dos puntos.
## En las copias se ve el golpe si lo alcanza, y nada más: devuelve false.
func _golpear(centro: Vector3, r: float, mult: float, estado := "", s := 0.0, valor := 0.0, otro := Vector3.INF) -> bool:
	var j: Node3D = m.victima()
	if j == null or not is_instance_valid(j) or j.get("ko") == true:
		return false
	var cerca := centro
	if otro != Vector3.INF:
		var a := _plano(otro - centro)
		cerca = centro + a * clampf(_plano(j.global_position - centro).dot(a) / maxf(a.length_squared(), 0.001), 0.0, 1.0)
	if _plano(j.global_position - cerca).length() > r or absf(j.global_position.y - centro.y) > 2.6:
		return false
	if m.replica:
		if _reloj - _golpe_en > 0.5:
			_golpe_en = _reloj
			_impacto(j.global_position + Vector3.UP, 0.9, Vector3.UP)
		return false
	if float(m.fallo_estados) > 0.0 and randf() < float(m.fallo_estados):
		return false
	var base: float = float(m.datos["ataque"]) * mult * float(m.mult_danio_estados)
	var danio := int(round(randf_range(base * 0.9, base * 1.1)))
	_dolio = false
	if j.has_method("recibir_danio"):
		var antes := float(j.get("vida"))                      # -1 = todavía no recibió ningún golpe
		j.recibir_danio(danio, m)
		_dolio = float(j.get("vida")) < antes or (antes < 0.0 and float(j.get("vida")) >= 0.0)
		if int(m.generacion) >= 0 and not m.impacto_sala.is_valid():
			Red.danio_fauna(m.indice_red, m.generacion, danio)      # para el reparto: quién aguantó más
	_estado(estado, s, valor, centro)
	return true


func _estado(cual: String, s: float, valor: float, desde: Vector3) -> void:
	var j: Node3D = m.jugador
	if cual == "" or m.replica or j == null or not is_instance_valid(j) or j.get("ko") == true:
		return
	var e := Estados.de(j)
	if e != null:
		e.aplicar(cual, s, valor, desde, m)


func _quemar(s: float, parte: float) -> void:
	_estado("quemado", s, float(m.datos["ataque"]) * parte, m.global_position)


func _sacudir(fuerza: float, dur: float) -> void:
	var j: Node3D = m.jugador
	if j == null or not is_instance_valid(j) or j.global_position.distance_to(m.global_position) > 22.0:
		return
	var cam = j.get("camara")
	if cam != null and cam.has_method("sacudir"):
		cam.sacudir(fuerza, dur)


## Golpe: chispas de oro, fogonazo y anillo.
func _impacto(pos: Vector3, f: float, dir: Vector3) -> void:
	var w := _mundo()
	Luz.destello(w, pos, 2.6 * f, 0.22, Color(1.0, 0.86, 0.52, 1.0))
	if _calidad >= 3:
		return
	Luz.soltar(w, pos, {"tex": "trazo", "larga": 4.0, "n": int(26 * f) + 4, "vida": 0.5, "r": 0.2, "dir": dir, "abre": 65.0,
			"vel": [3.0 * f, 9.0 * f], "freno": 6.0, "grav": Vector3(0, -8, 0), "tam": [0.07, 0.15], "color": Luz.CHISPA})
	Luz.soltar(w, pos, {"tex": "destello", "n": 9, "vida": 0.6, "r": 0.3, "dir": dir, "abre": 85.0, "vel": [0.8, 2.6], "freno": 3.0,
			"tam": [0.18, 0.42], "curva": "brilla", "color": Luz.ORO})
	if _calidad < 2:
		Luz.relampago(w, pos, ORO, 3.0 * f, 5.0, 0.26)


## Bola de fuego que se abre y sube.
func _fuego(pos: Vector3, f: float, n := 34, color: Array = Luz.FUEGO) -> void:
	if _calidad >= 3:
		n = int(n / 4.0)
	var w := _mundo()
	Luz.soltar(w, pos, {"tex": "llama", "n": n, "vida": 0.62, "r": 0.3 * f, "abre": 75.0, "vel": [1.0 * f, 3.8 * f], "freno": 3.4,
			"grav": Vector3(0, 1.8, 0), "tam": [0.55 * f, 1.25 * f], "curva": "llama", "color": color, "rueda": false, "gira": 40.0})
	if _calidad < 3:
		Luz.soltar(w, pos, {"tex": "trazo", "larga": 3.5, "n": int(n * 0.6), "vida": 0.65, "r": 0.15, "abre": 70.0,
				"vel": [2.5 * f, 7.5 * f], "freno": 2.0, "grav": Vector3(0, -9, 0), "tam": [0.06, 0.13], "color": Luz.CHISPA})


func _polvo(pos: Vector3, n: int, r: float, fuerza: float) -> void:
	if _calidad >= 3:
		n = int(n / 3.0)
	Luz.soltar(_mundo(), pos + Vector3.UP * 0.12, {"tex": "humo", "tapa": 1.0, "n": n, "vida": 0.9, "forma": "anillo", "r": r, "afuera": true,
			"alza": 0.35, "abre": 18.0, "vel": [fuerza * 0.5, fuerza], "freno": fuerza * 1.6, "tam": [0.5, 1.15], "curva": "crece", "color": Luz.POLVO})


# ------------------------------------------------------------------ cada cuadro

func _process(delta: float) -> void:
	if m == null or not is_instance_valid(m) or m._modelo == null:
		return
	if modelo != m._modelo:
		_montar()
	if anim == null:
		return
	_reloj += delta
	_pausa = maxf(0.0, _pausa - delta)
	for k in _espera:
		_espera[k] = maxf(0.0, float(_espera[k]) - delta)
	var paso := _plano(m.global_position - _antes).length() / maxf(delta, 0.001)
	if paso * delta > 2.5:                                 # lo cambiaron de lugar de golpe: que la estela no cruce el mapa
		for c in _estelas:
			if is_instance_valid(c):
				c.limpiar()
	_antes = m.global_position
	_v = lerpf(_v, minf(paso, 14.0), clampf(delta * 9.0, 0.0, 1.0))
	var e := Estados.si_hay(m)
	var estatua: bool = e != null and m._estado != "ko" and (e.tiene("congelado") or e.tiene("petrificado"))
	if estatua != _estatua:
		_estatua = estatua
		anim.speed_scale = 0.0 if estatua else 1.0
		mat.set_shader_parameter("piedra", 1.0 if estatua and e.tiene("petrificado") else 0.0)
	if not m.puede_atacar_estados and m._estado != "ko":      # lo aturdieron, congelaron, derribaron...: pierde el ataque
		if _ataque != "":
			m.le_cortaron()
			_cortar()
			_calor = 0.0
			if not estatua:
				_poner("Guardia", 0.25)
		_zarpa = -1.0
		_terminar_garras()
	_llevar_presa(delta)
	if estatua:
		_vivir(delta)
		return
	if m._estado == "ko":
		_morir(delta)
	elif _ataque != "":
		_t0 = _t
		_t += delta * _ritmo
		call("_" + _ataque, delta)
	elif _zarpa >= 0.0:
		_zarpazo(delta)
	else:
		if m._estado == "paseo" and _rugio and float(m.vida) >= float(m.vida_max) and not m.ajeno():
			_rugio = false                                # volvió a su lugar: el próximo encuentro empieza de nuevo
		_andar(delta)
	_vivir(delta)


## Camina, trota o corre según lo rápido que vaya; quieto, respira, vigila o se sacude la melena; en pelea, se pone en guardia.
func _andar(delta: float) -> void:
	if _v > 6.4:
		_poner("Correr", 0.16, clampf(_v / V_CORRE, 0.6, 1.4))
	elif _v > 2.4:
		_poner("Trotar", 0.18, clampf(_v / V_TROTA, 0.65, 1.7))
	elif _v > 0.25:
		_poner("Caminar", 0.22, clampf(_v / V_CAMINA, 0.6, 1.9))
	elif m._estado == "caza" or (m.replica and _reloj - _acto_en < 6.0):
		_poner("Guardia", 0.20)
	else:
		_descanso -= delta
		if _descanso <= 0.0:
			_descanso = randf_range(8.0, 15.0)
			if randf() < 0.5:
				_poner("Sacudir_melena", 0.3)
				Son.ef("perro_sacudir", m.global_position, -4.0, 0.66)
			else:
				_poner("Vigilar", 0.4)
				Son.ef("animal_pantera", m.global_position, -8.0, 0.6)
		elif not anim.is_playing() or not anim.current_animation in ["Sacudir_melena", "Vigilar"] or (_descanso < 5.0 and anim.current_animation == "Vigilar"):
			_poner("Idle", 0.35)
		return
	_descanso = maxf(_descanso, 4.0)


func _terminar_garras() -> void:
	for c in _garras:
		if is_instance_valid(c):
			c.sigue = false
	_garras.clear()


func _zarpazo(delta: float) -> void:
	_zarpa += delta * _rapidez
	var j := _jugador()
	if j != null and not m.replica and _zarpa > 0.16 and _zarpa < 0.42:          # se le va encima al dar el manotazo
		var d := _plano(j.global_position - m.global_position)
		if d.length() > 2.1:
			var p := m.global_position + d.normalized() * minf(3.2 * delta, d.length() - 2.1)
			if _celda_ok(p, m.global_position):
				p.y = lerpf(m.global_position.y, _suelo(p), clampf(12.0 * delta, 0.0, 1.0))
				m.global_position = p
	if not _garras.is_empty():
		if _zarpa > 0.27 and _zarpa < 0.52:                   # las tres estelas siguen a la zarpa
			var g := _h("GarraD" if _lado > 0 else "GarraI")
			var lado := g.basis.x.normalized() * 0.17
			for k in _garras.size():
				_garras[k].agregar(g.origin + lado * float(k - 1) + g.basis.z.normalized() * 0.25)
		elif _zarpa >= 0.52:
			_terminar_garras()
	if _zarpa >= 0.92 or (m._t_telegr < 0.0 and _zarpa > 0.60 and _v > 1.0):
		_zarpa = -1.0


## Luces, estela de los ojos y brillo: lo que tiene siempre encendido.
func _vivir(delta: float) -> void:
	var furia := clampf(esq.get_bone_pose_scale(int(_hueso.get("FuriaD", 0))).x, 0.0, 1.3)
	var ojo := clampf(esq.get_bone_pose_scale(int(_hueso.get("OjoD", 0))).x, 0.0, 1.2)
	var rojo := clampf((furia - 0.55) * 2.2, 0.0, 1.0)
	var apaga := 1.0 if _muerto < 0.0 else 1.0 - clampf((_muerto - 1.2) / 1.6, 0.0, 1.0) * 0.9
	mat.set_shader_parameter("fuerza_luz", (1.0 + 0.06 * sin(_reloj * 2.6) + 0.22 * rojo) * apaga)
	mat.set_shader_parameter("calor", _calor)
	_luz_pecho.light_energy = (0.9 + 0.12 * sin(_reloj * 2.6) + 1.4 * _calor) * apaga
	_luz_ojos.light_color = BLANCO.lerp(ROJO, rojo)
	_luz_ojos.light_energy = (0.25 * ojo + 1.5 * rojo) * apaga
	if _calidad >= 2:
		return
	for i in 2:
		var c = _estelas[i]
		if not is_instance_valid(c):
			continue
		var o := _h("OjoD" if i == 0 else "OjoI")
		c.color = Color(BLANCO.lerp(ROJO, rojo), (0.55 + 0.45 * rojo) * minf(1.0, ojo + rojo) * apaga)
		c.ancho = 0.07 + 0.05 * rojo
		c.dura = 0.30 + 0.14 * rojo
		c.agregar(o.origin + _costado() * (0.10 if i == 0 else -0.10))


# ------------------------------------------------------------------ empezar y terminar

func _empezar(cual: String) -> bool:
	var j := _jugador()
	if j == null:
		return false
	var d := _plano(j.global_position - m.global_position)
	var dir := d.normalized() if d.length() > 0.1 else _frente()
	match cual:
		"salto":
			if not _celda_ok(m.global_position + dir * clampf(d.length() - 1.7, 1.5, 5.8), m.global_position):
				return false
		"embestida":
			if not _celda_ok(m.global_position + dir * 3.0, m.global_position):
				return false
		"aparta":
			var hay := false
			for giro in [0.0, 0.7, -0.7, 1.3, -1.3]:              # hacia atrás o en diagonal, por donde haya lugar
				var h: Vector3 = (-dir).rotated(Vector3.UP, giro)
				var largo := 0.0
				while largo < 6.5 and _celda_ok(m.global_position + h * (largo + 0.5), m.global_position + h * largo) \
						and _plano(m.global_position + h * (largo + 0.5) - m.origen).length() < float(m.LARGO_CORREA) - 2.0:
					largo += 0.5
				if largo >= 4.0:
					_hasta = m.global_position + h * largo
					hay = true
					break
			if not hay:
				return false
	_azar.seed = randi() % 100000
	_arrancar(cual, dir)
	m.avisar_acto(cual, float(RETIENE[cual]), [_azar.seed, dir.x, dir.z, _hasta.x, _hasta.z])
	return true


## Empieza de verdad (elegido acá, o avisado por el juego que lo maneja).
func _arrancar(cual: String, dir: Vector3) -> void:
	_agarra = false
	_ataque = cual
	_t = -0.0001
	_ritmo = 1.0
	_pego = false
	_fase = ""
	_recorrido = 0.0
	_dir = dir
	_desde = m.global_position
	_blancos.clear()
	_explota.clear()
	_espera[cual] = float(ATAQUES[cual][2])
	_ultimo = cual
	_poner("Acechar" if cual == "salto" else str(CLIPS[cual]), 0.14, V_APARTA / V_CORRE if cual == "aparta" else 1.0)


func _cortar() -> void:
	_ataque = ""
	_fase = ""
	var apuro := 0.65 if float(m.vida) < float(m.vida_max) * 0.4 else 1.0
	_pausa = randf_range(2.4, 3.8) * apuro                 # bajo el 40 % de vida ataca más seguido
	m._enfriamiento = maxf(float(m._enfriamiento), 0.35)
	for h in _hazes:
		if is_instance_valid(h):
			h.queue_free()
	_hazes.clear()
	for c in [_cola, _quemado]:
		if c != null and is_instance_valid(c):
			c.sigue = false
	_cola = null
	_quemado = null
	_apagar_aura()


func _apagar_aura() -> void:
	for a in [_aura, _aura2]:
		if a != null and is_instance_valid(a):
			a.apagar()
	_aura = null
	_aura2 = null


# ------------------------------------------------------------------ mordida

func _mordida(_delta: float) -> void:
	var donde := m.global_position + _dir * 2.45
	if _pasa(0.0):                                           # elige dónde va a morder y echa la cabeza atrás despacio
		_a_ritmo(0.45)
		Luz.marca(_mundo(), _en_suelo(donde), 1.4, 0.91, Color(1.0, 0.24, 0.08, 1.0), "anillo", 1.6)
	if _t < 0.45:
		m._mirar(_dir)
	if _pasa(0.38):
		_a_ritmo(1.0)
	if _pasa(0.10):
		Son.ef("lince_rugido", m.global_position, 0.0, 0.70)
	if _pasa(0.45):
		Son.ef("hab_garras", donde, 0.0, 0.72)
		if _golpear(donde, 1.2, 1.0, "", 0.0, 0.0, m.global_position + _dir * 1.0) and _dolio:              # si lo esquivó o lo tapó un escudo, muerde el aire
			_pego = true
			Son.ef("impacto_critico", donde, 0.0, 0.84)
			_impacto(m.jugador.global_position + Vector3.UP * 1.1, 1.0, _frente() + Vector3.UP * 0.5)
			_sacudir(0.12, 0.25)
			_agarrar(m.jugador)
		elif not _agarra:
			Son.ef("blandir_punos", donde, -2.0, 0.6)
	if _agarra and _t >= 0.45 and _t < 1.2:                   # en las copias: lo agarró
		_agarra = false
		_pego = true
		Son.ef("impacto_critico", donde, 0.0, 0.84)
		_agarrar(_jugador())
	if _pego and _t > 0.56 and _t < 1.24 and int(_t / 0.14) != int(_t0 / 0.14):       # cada sacudida
		Son.ef("perro_sacudir", m.global_position, -6.0, 0.6)
		_polvo(m.global_position + _frente() * 0.8, 6, 0.7, 1.4)
		if _calidad < 3:
			Luz.soltar(_mundo(), _h("FxFulgor").origin, {"tex": "destello", "n": 7, "vida": 0.45, "r": 0.3, "abre": 180.0, "vel": [1.0, 3.4],
					"freno": 2.0, "tam": [0.12, 0.28], "curva": "brilla", "color": Luz.ORO})
	if _pego and _pasa(1.30):
		_lanzar_presa()
	if _t >= (1.74 if _pego else 1.05):
		_cortar()


## Se lleva al jugador en la boca: no se puede mover, y su modelo cuelga de los dientes hasta que lo suelta.
func _agarrar(a: Node3D) -> void:
	_presa = a
	if a == null:
		return
	_estado("aturdido", 0.95, 0.0, m.global_position)
	_cuerpo = _presa.get("modelo" if _presa.get("modelo") != null else "_modelo") as Node3D
	var e := Estados.si_hay(_presa)
	if _cuerpo == null or _cuerpo == _presa or (not m.replica and _presa.get("ko") != true and (e == null or not e.tiene("aturdido"))):
		_presa = null                                         # es inmune: le pega, pero no se lo lleva
		return
	m.avisar_acto("+agarra")
	_cuerpo_base = _cuerpo.transform
	_cuerpo_desde = _cuerpo.global_transform
	_vuelo = -1.0


func _lanzar_presa() -> void:
	Son.ef("hab_viento", m.global_position, -4.0, 1.2)
	if _presa == null or not is_instance_valid(_presa):
		return
	var j := _presa
	var lejos := m.global_position - _costado() * -0.6
	if j.has_method("recibir_danio") and j.get("ko") != true:
		_golpear(j.global_position, 1.0, 0.8)
	_estado("empujado", 0.45, 3.5, lejos)
	_estado("derribado", 1.1, 0.0, lejos)
	_cuerpo_desde = _cuerpo.global_transform
	_vuelo = 0.0


## Mueve el modelo del jugador: en la boca mientras lo sacude y por el aire cuando lo lanza.
func _llevar_presa(delta: float) -> void:
	if _presa == null:
		return
	if not is_instance_valid(_presa) or not is_instance_valid(_cuerpo):
		_presa = null
		return
	if _vuelo < 0.0:
		if _ataque != "mordida":
			_soltar_ya()
			return
		var cab := _h("Cabeza").basis.orthonormalized()
		var boca := _h("FxFulgor").origin
		var b := Basis(-cab.z, cab.x, -cab.y)               # atravesado en la boca, panza abajo
		var destino := Transform3D(b, boca + cab * Vector3(0, -0.10, 0.16) - b * Vector3(0, 0.9, 0))
		var f := smoothstep(0.0, 0.17, _t - 0.45)
		_cuerpo.global_transform = _cuerpo_desde.orthonormalized().interpolate_with(destino, f)
		return
	_vuelo += delta / 0.62
	var base := _presa.global_transform * _cuerpo_base
	var tumbado := Transform3D(base.basis.orthonormalized() * Basis(Vector3.BACK, PI / 2.2), base.origin)
	var k := clampf(_vuelo, 0.0, 1.0)
	var t := _cuerpo_desde.orthonormalized().interpolate_with(tumbado, k)
	var eje := _costado()
	t.basis = Basis(eje, -TAU * k) * t.basis                 # una vuelta entera en el aire
	t.origin.y += 4.0 * 0.9 * k * (1.0 - k)
	_cuerpo.global_transform = t
	if _vuelo >= 1.0:
		_polvo(_presa.global_position, 14, 0.5, 2.4)
		Son.ef("aterrizar", _presa.global_position, 0.0, 0.9)
		var e := Estados.si_hay(_presa)
		var cae := e != null and e.tiene("derribado")
		var c := _cuerpo
		_soltar_ya()
		if cae:
			c.rotation.z = PI / 2.2                             # cae ya tumbado (estados.gd lo levanta cuando se le pasa)


func _soltar_ya() -> void:
	if _cuerpo != null and is_instance_valid(_cuerpo) and _presa != null:
		_cuerpo.transform = _cuerpo_base
		if is_instance_valid(_presa) and _presa.get("ko") == true:
			_cuerpo.rotation.x = -PI / 2.0                      # quedó KO en la boca: queda tendido, como siempre
	_presa = null
	_cuerpo = null
	_vuelo = -1.0


# ------------------------------------------------------------------ coletazo de fuego

const COLA_RADIO := 4.2

func _coletazo(_delta: float) -> void:
	var c := m.global_position - _frente() * 0.35
	if _pasa(0.0):
		_a_ritmo(0.6)
		Luz.marca(_mundo(), _en_suelo(c), COLA_RADIO, 0.87, Color(1.0, 0.36, 0.08, 0.95), "anillo", 0.8)
		Son.ef("animal_pantera", m.global_position, 0.0, 0.56)
	if _pasa(0.40):
		_a_ritmo(1.0)
		Son.ef("salto", m.global_position, 0.0, 0.7)
		Son.ef("hab_fuego", m.global_position, 2.0, 0.82)
		_polvo(m.global_position, 14, 0.9, 1.8)
		_cola = Luz.cinta(_mundo(), true, 0.42, 0.0, Color(1, 1, 1, 1)) if _calidad < 3 else null
	if _t > 0.42 and _t < 1.02 and _cola != null and is_instance_valid(_cola):
		var h := _h("Mecha")
		_cola.agregar(h * Vector3(0, -0.15, 0), h * Vector3(0, 0.95, 0) + Vector3.UP * 0.35)
	if _pasa(0.54):
		if _calidad < 3:
			Luz.soltar(_mundo(), _en_suelo(c), {"tex": "llama", "n": 120 if _calidad < 2 else 50, "vida": 0.62, "dura": 0.42, "forma": "anillo",
					"r": COLA_RADIO - 0.3, "hueco": 0.86, "abre": 14.0, "vel": [1.2, 3.2], "tam": [0.7, 1.4], "curva": "llama", "color": Luz.FUEGO, "rueda": false, "gira": 30.0})
		if _calidad < 2:
			Luz.relampago(_mundo(), c + Vector3.UP * 1.6, NARANJA, 5.0, 9.0, 0.55)
	if _pasa(0.60):
		Luz.onda(_mundo(), _en_suelo(c), 0.6, COLA_RADIO + 0.6, 0.55, Color(1.0, 0.46, 0.10, 0.95))
		if _golpear(c, COLA_RADIO, 1.4):
			_quemar(3.0, 0.45)
			_estado("empujado", 0.35, 2.5, c)
			Son.ef("impacto_contundente", m.jugador.global_position, 0.0, 0.86)
			_impacto(m.jugador.global_position + Vector3.UP * 1.2, 1.0, _plano(m.jugador.global_position - c).normalized() + Vector3.UP * 0.4)
			_sacudir(0.12, 0.25)
	if _pasa(0.96):
		_polvo(m.global_position, 20, 1.0, 2.6)
		Son.ef("aterrizar", m.global_position, 1.0, 0.62)
		_sacudir(0.08, 0.2)
	if _t >= 1.02 and _cola != null and is_instance_valid(_cola):
		_cola.sigue = false
	if _t >= 1.60:
		_cortar()


# ------------------------------------------------------------------ salto de caza

const SALTO_RADIO := 2.1

func _salto(_delta: float) -> void:
	if _fase == "":                                          # acecha agazapado: mide la distancia y elige dónde caer
		if _t < 0.25:
			_mirar_jugador()
		if _pasa(0.0):
			Son.ef("animal_pantera", m.global_position, 0.0, 0.55)
		if _pasa(0.25):
			var j := _jugador()
			var d := _plano(j.global_position - m.global_position) if j != null else _frente() * 5.0
			_dir = d.normalized() if d.length() > 0.1 else _frente()
			_desde = m.global_position
			_hasta = _desde + _dir * clampf(d.length() - 1.7, 1.2, 5.8)
			if not _celda_ok(_hasta, _desde):
				_hasta = _desde + _dir * 1.2
			_hasta.y = _suelo(_hasta)
			Luz.marca(_mundo(), _en_suelo(_hasta + _dir * 1.6), SALTO_RADIO, 1.12, Color(1.0, 0.30, 0.08, 1.0), "anillo", 1.2)
		if _t > 0.25:
			m._mirar(_dir)
		if _t >= 0.45:
			_pasar_a("salta", "Salto_de_caza", 0.12)
		return
	m._mirar(_dir)
	if _pasa(0.46):
		Son.ef("salto", m.global_position, 0.0, 0.7)
		Son.ef("lince_rugido", m.global_position, 0.0, 0.66)
		_polvo(m.global_position - _dir, 16, 0.6, 2.2)
	if _t >= 0.46 and _t0 < 0.92:
		var k := clampf((_t - 0.46) / 0.46, 0.0, 1.0)
		m.global_position = _desde.lerp(_hasta, k * (2.0 - k) * 0.5 + k * 0.5)
	if _pasa(0.92):
		m.global_position = _hasta
		var c := _hasta + _dir * 1.6
		_polvo(c, 24, 0.9, 3.4)
		Luz.onda(_mundo(), _en_suelo(c), 0.4, 3.2, 0.5, Color(1.0, 0.48, 0.12, 0.95))
		Son.ef("aterrizar", c, 2.0, 0.6)
		Son.ef("impacto_contundente", c, 0.0, 0.8)
		_sacudir(0.16, 0.35)
		if _golpear(c, SALTO_RADIO, 1.6, "derribado", 0.9):
			_impacto(m.jugador.global_position + Vector3.UP, 1.15, _dir + Vector3.UP * 0.6)
	if _t >= 1.48:
		_cortar()


# ------------------------------------------------------------------ se aparta y vuelve

## Corre a tomar distancia y ataca desde ahí: el que pelea pegado también ve los ataques de lejos.
func _aparta(delta: float) -> void:
	var d := _plano(_hasta - m.global_position)
	var p := m.global_position + d.normalized() * minf(V_APARTA * delta, d.length())
	if d.length() > 0.3 and _t < 1.6 and _celda_ok(p, m.global_position):
		p.y = lerpf(m.global_position.y, _suelo(p), clampf(14.0 * delta, 0.0, 1.0))
		m.global_position = p
		m._mirar(d)
		if int(_t / 0.22) != int(_t0 / 0.22):
			_polvo(p - d.normalized(), 5, 0.4, 1.4)
			Son.ef("paso_piedra", p, -4.0, 0.7)
		return
	_ataque = ""
	var j := _jugador()
	if j != null and not m.replica:                          # (en las copias, con qué vuelve lo avisa el que lo maneja)
		var dist := _plano(j.global_position - m.global_position).length()
		var quiere := ["embestida", "salto", "mirada", "lanzas"]
		quiere.shuffle()
		for k in quiere:
			if float(_espera[k]) <= 0.0 and dist >= float(ATAQUES[k][0]) and dist <= float(ATAQUES[k][1]) and _empezar(k):
				return
	_cortar()


# ------------------------------------------------------------------ embestida solar

func _embestida(delta: float) -> void:
	match _fase:
		"":
			if _pasa(0.0):
				_a_ritmo(0.8)
			if _t < 0.50:
				_mirar_jugador()
			if _pasa(0.05):
				Son.ef("jabali_bufido", m.global_position, 0.0, 0.7)
				Son.ef("hab_cargar", m.global_position, -3.0, 0.8)
			for s in [0.40, 0.80]:
				if _pasa(s):                                  # escarba
					_polvo(_h("PieFrenteD").origin * Vector3(1, 0, 1) + Vector3.UP * m.global_position.y, 9, 0.2, 1.4)
					Son.ef("hab_tierra", m.global_position, -6.0, 1.25)
			if _pasa(0.50):                                  # ya eligió por dónde: marca la franja
				var j := _jugador()
				var d := _plano(j.global_position - m.global_position) if j != null else _frente()
				_dir = d.normalized() if d.length() > 0.1 else _frente()
				_desde = m.global_position
				var largo := 0.0
				while largo < 7.5 and _celda_ok(_desde + _dir * (largo + 0.5), _desde + _dir * largo):
					largo += 0.5
				_recorrido = maxf(1.0, largo)
				_hasta = _desde + _dir * _recorrido
				Luz.franja(_mundo(), _en_suelo(_desde + _dir * 1.5), _en_suelo(_hasta + _dir * 2.4), 1.6, 0.85, Color(1.0, 0.30, 0.08, 1.0))
			if _t > 0.50:
				m._mirar(_dir)
				_calor = minf(1.0, _calor + delta * 3.0)
			if _pasa(0.85) and _calidad < 3:
				var cuantas := 1.0 if _calidad < 2 else 0.4
				_aura = Luz.soltar_en(_ancla["Cuello"], Vector3(0, -0.1, -0.1), {"tex": "llama", "n": int(110 * cuantas), "vida": 0.42, "dura": -1.0,
						"forma": "bola", "r": 1.10, "dir": Vector3.UP, "abre": 70.0, "vel": [0.3, 1.8], "tam": [0.8, 1.7], "curva": "llama", "color": Luz.FUEGO,
						"rueda": false, "gira": 40.0})
				_aura2 = Luz.soltar_en(_ancla["Grupa"], Vector3(0, 0.1, 0.3), {"tex": "llama", "n": int(70 * cuantas), "vida": 0.45, "dura": -1.0,
						"forma": "bola", "r": 0.85, "dir": Vector3.UP, "abre": 70.0, "vel": [0.3, 1.8], "tam": [0.7, 1.4], "curva": "llama", "color": Luz.FUEGO,
						"rueda": false, "gira": 40.0})
			if _t >= 1.08:
				_pasar_a("corre", "Embestida")
				anim.speed_scale = V_EMBISTE / 13.66
				Son.ef("jefe_rugido", m.global_position, -2.0, 1.12)
				Son.ef("hab_fuego", m.global_position, 2.0, 0.7)
				_fuego(m.global_position + Vector3.UP * 1.2 - _dir * 0.4, 1.2, 40)
				Luz.onda(_mundo(), _en_suelo(m.global_position), 0.6, 4.2, 0.45, Color(1.0, 0.46, 0.10, 0.95))
				_sacudir(0.10, 0.3)
		"corre":
			_calor = 1.0
			var antes := m.global_position
			var hecho := _plano(antes - _desde).length()
			var paso := minf(V_EMBISTE * delta * clampf(_t / 0.12, 0.3, 1.0), maxf(0.0, _recorrido - hecho))
			var nueva: Vector3 = antes + _dir * paso
			nueva.y = lerpf(antes.y, _suelo(nueva), clampf(14.0 * delta, 0.0, 1.0))
			m.global_position = nueva
			m._mirar(_dir)
			if _calidad < 3 and int(_t / 0.05) != int(_t0 / 0.05):       # va dejando el piso en llamas
				Luz.soltar(_mundo(), _en_suelo(nueva - _dir * 0.6), {"tex": "llama", "n": 12 if _calidad < 2 else 5, "vida": 1.1, "forma": "caja",
						"caja": Vector3(0.8, 0.05, 0.8), "abre": 14.0, "vel": [0.5, 1.8], "tam": [0.7, 1.5], "curva": "llama", "color": Luz.FUEGO, "rueda": false, "gira": 30.0})
			if _pasa(0.02) or int(_t / 0.115) != int(_t0 / 0.115):
				Son.ef("paso_piedra", nueva, 0.0, 0.66)
			if not _pego and _golpear(nueva + _dir * 1.9, 1.45, 1.7, "", 0.0, 0.0, nueva):
				_pego = true
				_estado("empujado", 0.4, 4.0, nueva - _dir)
				_estado("derribado", 0.9, 0.0, nueva)
				Son.ef("impacto_critico", m.jugador.global_position, 1.0, 0.84)
				Son.ef("impacto_contundente", m.jugador.global_position, 1.0, 0.74)
				_impacto(m.jugador.global_position + Vector3.UP * 1.1, 1.25, _dir + Vector3.UP * 0.7)
				_sacudir(0.18, 0.35)
			if hecho + paso >= _recorrido - 0.01 or _t > 1.4:
				_pasar_a("frena", "Embestida_frena")
				_desde = m.global_position
				Son.ef("hab_tierra", m.global_position, 0.0, 0.75)
				_apagar_aura()
		"frena":
			_calor = maxf(0.0, _calor - delta * 2.2)
			var f := clampf(_t / 0.45, 0.0, 1.0)
			var p := _desde + _dir * 1.3 * (1.0 - (1.0 - f) * (1.0 - f))
			if _celda_ok(p, m.global_position):
				p.y = lerpf(m.global_position.y, _suelo(p), clampf(12.0 * delta, 0.0, 1.0))
				m.global_position = p
			if _t < 0.42 and int(_t / 0.08) != int(_t0 / 0.08):
				_polvo(m.global_position + _dir * 1.2, 8, 0.6, 2.2)
			if _t >= 1.0:
				_calor = 0.0
				_cortar()


# ------------------------------------------------------------------ lanzas del alba

const ORDEN_LANZAS := [0, 16, 2, 14, 4, 12, 6, 10, 8]
const LANZA_SALE := 1.12
const LANZA_CADA := 0.125
const LANZA_VUELA := 0.26
const LANZA_AVISA := 0.62

func _lanzas(_delta: float) -> void:
	if _t < 0.9:
		_mirar_jugador()
	if _pasa(0.10):
		Son.ef("hab_luz", m.global_position, 0.0, 0.8)
		Son.ef("hab_cargar", m.global_position, -4.0, 0.95)
	for k in ORDEN_LANZAS.size():
		var i: int = ORDEN_LANZAS[k]
		var sale := LANZA_SALE + LANZA_CADA * k
		var final := k == ORDEN_LANZAS.size() - 1
		if _pasa(0.16 + 0.035 * k) and _calidad < 3:
			Luz.soltar(_mundo(), _h("Rayo%d" % i).origin, {"tex": "destello", "n": 6, "vida": 0.55, "r": 0.15, "abre": 180.0, "vel": [0.4, 1.8],
					"tam": [0.12, 0.30], "curva": "brilla", "color": Luz.ORO})
		if _pasa(sale + LANZA_VUELA - LANZA_AVISA):       # marca dónde cae: alrededor del jugador; la última, justo encima
			var j := _jugador()
			var c := j.global_position if j != null else m.global_position + _frente() * 5.0
			if not final:
				var a := _azar.randf() * TAU
				c += Vector3(cos(a), 0, sin(a)) * _azar.randf_range(0.2, 1.7)
			c = _en_suelo(c)
			_blancos.append(c)
			Luz.marca(_mundo(), c, 1.35 if final else 0.85, LANZA_AVISA, Color(1.0, 0.24, 0.08, 1.0), "anillo", 2.0)
		if _pasa(sale) and k < _blancos.size():
			_soltar_lanza(_h("Rayo%d" % i).origin, _blancos[k], final)
	if _pasa(2.68):
		Son.ef("hab_luz", m.global_position, -5.0, 1.3)
	if _t >= 3.25:
		_cortar()


func _soltar_lanza(desde: Vector3, hasta: Vector3, grande: bool) -> void:
	Son.ef("disparo_arco", desde, -1.0, 0.9)
	var w := _mundo()
	var largo := 1.45 if grande else 0.95
	var a := Kit.animado(w, desde, LANZA_VUELA)
	var mi := MeshInstance3D.new()
	mi.mesh = _lanza()
	mi.material_override = _mat_lanza()
	mi.scale = Vector3(1.5 if grande else 1.0, largo, 1.5 if grande else 1.0)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	a.add_child(mi)
	var y := (hasta - desde).normalized()
	var x := y.cross(Vector3.RIGHT if absf(y.x) < 0.9 else Vector3.UP).normalized()
	a.global_basis = Basis(x, y, x.cross(y))
	var cinta: MeshInstance3D = Luz.cinta(w, false, 0.26, 0.20 if grande else 0.13, Color(1.0, 0.62, 0.20, 1.0)) if _calidad < 3 else null
	_volar_lanza(weakref(self), a, cinta, desde, hasta - y * largo * 0.55, hasta, grande)


## Aparte y estática: la lanza sigue en el aire aunque el león ya no exista (lo derrotaron o el jugador se fue lejos).
static func _volar_lanza(leon: WeakRef, a: Node3D, cinta: Variant, desde: Vector3, fin: Vector3, hasta: Vector3, grande: bool) -> void:
	a.paso = func(n: Node3D, f: float, _dt: float) -> void:
		n.global_position = desde.lerp(fin, pow(f, 1.6))
		if is_instance_valid(cinta):
			cinta.agregar(n.global_position)
	a.al_final = func(n: Node3D) -> void:
		if is_instance_valid(cinta):
			cinta.sigue = false
		var l = leon.get_ref()
		if l != null and l.is_inside_tree():
			l._clavar_lanza(fin, n.global_basis, hasta, grande)


func _clavar_lanza(fin: Vector3, base: Basis, piso: Vector3, grande: bool) -> void:
	var w := _mundo()
	var f := 1.35 if grande else 0.75
	Son.ef("impacto_flecha", piso, 0.0, 0.72)
	Son.ef("impacto_critico" if grande else "impacto_magia", piso, 1.0 if grande else -3.0, 0.8 if grande else 0.95)
	Luz.onda(w, piso, 0.2, 1.9 * f, 0.4, Color(1.0, 0.48, 0.12, 0.95))
	_fuego(piso + Vector3.UP * 0.2, 0.75 * f, 26 if grande else 12)
	_impacto(piso + Vector3.UP * 0.4, 0.95 * f, Vector3.UP)
	if grande:
		_sacudir(0.16, 0.35)
		_polvo(piso, 18, 0.6, 2.8)
	if _golpear(piso, 1.45 if grande else 0.95, 1.1 if grande else 0.55, "derribado" if grande else "", 0.7):
		pass
	# queda clavada un momento y se deshace en luz
	var a := Kit.animado(w, fin, 0.42)
	var mi := MeshInstance3D.new()
	mi.mesh = _lanza()
	mi.material_override = _mat_lanza()
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	a.add_child(mi)
	a.global_basis = base
	_deshacer_lanza(a, mi, 1.5 if grande else 1.0, 1.45 if grande else 0.95, _calidad)


static func _deshacer_lanza(a: Node3D, mi: MeshInstance3D, ancho: float, largo: float, calidad: int) -> void:
	a.paso = func(_n: Node3D, k: float, _dt: float) -> void:
		var e := 1.0 - smoothstep(0.7, 1.0, k)
		mi.scale = Vector3(ancho * e + 0.001, largo * e + 0.001, ancho * e + 0.001)
		mi.rotation.x = sin(k * 60.0) * 0.05 * (1.0 - k)
	a.al_final = func(n: Node3D) -> void:
		if calidad < 3 and n.get_parent() != null:
			Luz.soltar(n.get_parent(), n.global_position, {"tex": "destello", "n": 9, "vida": 0.6, "r": 0.3, "abre": 180.0, "vel": [0.6, 2.4], "freno": 2.0, "tam": [0.12, 0.32],
					"curva": "brilla", "color": Luz.ORO})


## Un rayo de sol suelto: dos pirámides largas de cuatro caras, con el mismo material que brilla del león.
func _lanza() -> ArrayMesh:
	if _malla_lanza != null:
		return _malla_lanza
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var r := 0.085
	var anillo := [Vector3(r, -0.35, 0), Vector3(0, -0.35, r), Vector3(-r, -0.35, 0), Vector3(0, -0.35, -r)]
	for i in 4:
		var a: Vector3 = anillo[i]
		var b: Vector3 = anillo[(i + 1) % 4]
		for t in [[a, b, Vector3(0, 1, 0)], [b, a, Vector3(0, -1, 0)]]:
			var p0: Vector3 = t[0]
			var p1: Vector3 = t[1]
			var p2: Vector3 = t[2]
			var n := (p2 - p0).cross(p1 - p0).normalized()
			if n.dot(p0 * Vector3(1, 0, 1)) < 0.0:
				n = -n
			var tono := Color(1.0, 0.84, 0.62, 0.47) if i % 2 == 0 else Color(1.0, 0.72, 0.42, 0.45)
			for p in [p0, p1, p2]:
				st.set_color(tono)
				st.set_normal(n)
				st.add_vertex(p)
	_malla_lanza = st.commit()
	return _malla_lanza


static var _mat_luz: ShaderMaterial = null

static func _mat_lanza() -> ShaderMaterial:
	if _mat_luz == null:
		_mat_luz = ShaderMaterial.new()
		_mat_luz.shader = FACETADO
		_mat_luz.set_shader_parameter("fuerza_luz", 1.1)
	return _mat_luz


# ------------------------------------------------------------------ mirada fulminante

const MIRADA_0 := 1.00
const MIRADA_1 := 2.05
const MIRADA_DEMORA := 0.46

## Dónde queman los ojos en el piso (u de 0 a 1): entra por un lado, pasa por donde estaba el jugador y se va por el otro.
func _punto_mirada(u: float) -> Vector3:
	var x := lerpf(2.7, -2.7, u)
	var z := -0.35 * pow(absf(u * 2.0 - 1.0), 2.0)
	return _en_suelo(_hasta + _costado_fijo * x + _dir * z)


var _costado_fijo := Vector3.RIGHT

func _mirada(_delta: float) -> void:
	var w := _mundo()
	if _t < 0.62:
		_mirar_jugador()
	if _pasa(0.12):
		Son.ef("animal_pantera", m.global_position, 0.0, 0.5)
		Son.ef("hab_cargar", m.global_position, 0.0, 0.85)
		if _calidad < 3:
			Luz.soltar_en(_ancla["Cabeza"], Vector3(0, 0.1, 0.35), {"tex": "suave", "n": 40, "vida": 0.45, "dura": 0.6, "forma": "bola", "r": 0.9, "vel": [0.0, 0.2],
					"grav": Vector3.ZERO, "tam": [0.05, 0.14], "curva": "brilla", "color": Luz.FURIA})
	if _pasa(0.62):                                          # ahí apunta: marca la línea y queda tiempo de salirse
		var j := _jugador()
		var hacia := _plano(j.global_position - m.global_position) if j != null else _frente() * 5.0
		_dir = hacia.normalized() if hacia.length() > 0.1 else _frente()
		_costado_fijo = Vector3(_dir.z, 0, -_dir.x)
		_hasta = m.global_position + _dir * clampf(hacia.length(), 3.4, 9.0)
		Luz.franja(w, _punto_mirada(0.0), _punto_mirada(1.0), 0.75, 0.95, Color(1.0, 0.08, 0.05, 1.0))
	if _t > 0.62:
		m._mirar(_dir)
	if _pasa(MIRADA_0):
		Son.ef("hab_electricidad", m.global_position, 1.0, 0.75)
		Son.ef("lince_rugido", m.global_position, 0.0, 0.6)
		_sacudir(0.08, 0.9)
		for k in 2:
			var h: Node3D = Luz.Haz.new(Color(1.0, 0.10, 0.06), Color(1.0, 0.72, 0.62))
			w.add_child(h)
			_hazes.append(h)
		_quemado = Luz.cinta(w, true, 1.5, 0.0, Color(1, 1, 1, 0.9))
	if _t >= MIRADA_0 and _t < MIRADA_1 + 0.10 and _hazes.size() == 2:
		var u := clampf((_t - MIRADA_0) / (MIRADA_1 - MIRADA_0), 0.0, 1.0)
		var g := _punto_mirada(u)
		var fuerza := smoothstep(0.0, 0.05, _t - MIRADA_0) * (1.0 - smoothstep(MIRADA_1, MIRADA_1 + 0.10, _t)) * randf_range(0.9, 1.1)
		var lado := _costado_fijo * 0.10
		_hazes[0].apuntar(_h("OjoD").origin + _frente() * 0.05, g + lado, 0.075, fuerza)
		_hazes[1].apuntar(_h("OjoI").origin + _frente() * 0.05, g - lado, 0.075, fuerza)
		if _t < MIRADA_1:
			_quemado.agregar(g - _dir * 0.35 + Vector3.UP * 0.02, g + _dir * 0.35 + Vector3.UP * 0.02)
			if int(_t / 0.035) != int(_t0 / 0.035):
				Luz.destello(w, g + Vector3.UP * 0.2, randf_range(1.6, 2.4), 0.09, Color(1.0, 0.40, 0.22, 0.9))
				if _calidad < 3:
					Luz.soltar(w, g, {"tex": "trazo", "larga": 4.0, "n": 9, "vida": 0.5, "r": 0.1, "abre": 62.0, "vel": [3.0, 8.5], "freno": 2.0,
							"grav": Vector3(0, -11, 0), "tam": [0.06, 0.13], "color": Luz.CHISPA})
			if int(u * 11.0) != int(clampf((_t0 - MIRADA_0) / (MIRADA_1 - MIRADA_0), 0.0, 1.0) * 11.0) or _explota.is_empty():
				_explota.append([_t + MIRADA_DEMORA, g])
			if not _pego and _golpear(g, 0.9, 0.9):
				_pego = true
				_quemar(3.0, 0.35)
				_impacto(m.jugador.global_position + Vector3.UP, 0.7, Vector3.UP)
	elif _t >= MIRADA_1 + 0.10 and not _hazes.is_empty():
		for h in _hazes:
			h.queue_free()
		_hazes.clear()
	while not _explota.is_empty() and float(_explota[0][0]) <= _t:      # la línea quemada explota en cadena
		var p: Vector3 = _explota[0][1]
		_explota.pop_front()
		_fuego(p + Vector3.UP * 0.15, 0.95, 14, Luz.FURIA)
		Luz.onda(w, p, 0.2, 1.5, 0.34, Color(1.0, 0.34, 0.16, 0.9))
		if _calidad < 2:
			Luz.relampago(w, p + Vector3.UP * 0.8, Color(1.0, 0.36, 0.16), 2.6, 4.5, 0.28)
		Son.ef("impacto_magia", p, -1.0, randf_range(0.7, 0.85))
		if _fase != "exploto" and _golpear(p, 1.35, 0.8, "empujado", 0.3, 2.0):
			_fase = "exploto"                                 # las explosiones le pegan una sola vez
			_sacudir(0.14, 0.3)
	if _t >= 2.70:
		_cortar()


# ------------------------------------------------------------------ caída del sol

const SOL_GOLPE := 1.34
const SOL_CAE := 1.47
const SOL_RADIO := 2.3
const SOL_MARCA := 0.22

func _caida(_delta: float) -> void:
	var w := _mundo()
	var j := _jugador()
	if _t < 1.0:
		_mirar_jugador()
	if _pasa(0.05):
		Son.ef("animal_pantera", m.global_position, 0.0, 0.52)
	if _pasa(SOL_MARCA):                                     # el círculo aparece bajo el jugador: poco más de un segundo para salir
		_hasta = _en_suelo(j.global_position if j != null else m.global_position + _frente() * 5.0)
		Luz.marca(w, _hasta, SOL_RADIO, SOL_CAE - SOL_MARCA, Color(1.0, 0.66, 0.24, 1.0), "runas", 0.9)
		Luz.marca(w, _hasta, SOL_RADIO * 1.10, SOL_CAE - SOL_MARCA, Color(1.0, 0.40, 0.10, 0.9), "anillo", 0.0)
		var hilo := Luz.columna(w, _hasta, 0.10, 16.0, SOL_CAE - SOL_MARCA + 0.04, ORO, BLANCO)
		hilo.name = "Hilo"
		if _calidad < 3:
			Luz.soltar(w, _hasta, {"tex": "destello", "n": 40, "vida": 0.9, "dura": 0.9, "forma": "caja", "caja": Vector3(SOL_RADIO * 0.7, 0.05, SOL_RADIO * 0.7),
					"abre": 6.0, "vel": [1.0, 3.0], "tam": [0.10, 0.28], "curva": "brilla", "color": Luz.ORO})
	if _pasa(0.76):
		Son.ef("jefe_rugido", m.global_position, 2.0, 0.86)
		Son.ef("hab_luz", m.global_position, 0.0, 0.7)
	if _pasa(SOL_GOLPE):
		var c := m.global_position + _frente() * 0.9
		_polvo(c, 24, 0.8, 3.4)
		Luz.onda(w, _en_suelo(c), 0.4, 3.4, 0.45, Color(1.0, 0.50, 0.14, 0.95))
		Son.ef("impacto_contundente", c, 2.0, 0.6)
		Son.ef("hab_tierra", c, 0.0, 0.8)
		_sacudir(0.16, 0.3)
		_golpear(c, 2.2, 0.8)
	if _pasa(SOL_CAE):
		Luz.columna(w, _hasta, SOL_RADIO * 0.98, 22.0, 0.95, Color(1.0, 0.56, 0.16), Color(1.0, 0.92, 0.70))
		Luz.destello(w, _hasta + Vector3.UP * 1.8, 11.0, 0.32, Color(1.0, 0.80, 0.46, 0.85), "suave")
		Luz.onda(w, _hasta, 0.8, 6.4, 0.60, Color(1.0, 0.56, 0.16, 1.0))
		Luz.onda(w, _hasta, 0.4, 8.4, 0.85, Color(1.0, 0.34, 0.08, 0.85))
		Luz.marca(w, _hasta, SOL_RADIO, 1.7, Color(1.0, 0.60, 0.22, 0.8), "runas", 0.9)
		Luz.relampago(w, _hasta + Vector3.UP * 2.2, Color(1.0, 0.72, 0.38), 9.0 if _calidad < 2 else 3.0, 15.0, 1.1)
		_polvo(_hasta, 40, SOL_RADIO * 0.7, 6.5)
		if _calidad < 3:
			Luz.soltar(w, _hasta, {"tex": "llama", "n": 110 if _calidad < 2 else 40, "vida": 0.65, "dura": 0.70, "forma": "anillo", "r": SOL_RADIO, "hueco": 0.75,
					"abre": 20.0, "vel": [1.6, 5.2], "tam": [0.9, 1.9], "curva": "llama", "color": Luz.FUEGO, "rueda": false, "gira": 30.0})
			Luz.soltar(w, _hasta + Vector3.UP * 0.4, {"tex": "trazo", "larga": 4.5, "n": 90, "vida": 1.0, "r": 1.0, "abre": 78.0, "vel": [5.0, 15.0], "freno": 2.0,
					"grav": Vector3(0, -12, 0), "tam": [0.09, 0.19], "color": Luz.CHISPA})
			Luz.soltar(w, _hasta + Vector3.UP * 9.0, {"tex": "trazo", "larga": 9.0, "n": 70, "vida": 0.34, "dura": 0.62, "forma": "caja",
					"caja": Vector3(SOL_RADIO * 0.7, 4.0, SOL_RADIO * 0.7), "dir": Vector3.DOWN, "abre": 0.5, "vel": [24.0, 34.0], "tam": [0.12, 0.24],
					"curva": "brilla", "color": Luz.ORO})
		if _calidad < 2:
			Luz.soltar(w, _hasta + Vector3.UP * 1.4, {"tex": "destello", "n": 70, "vida": 1.7, "dura": 1.0, "forma": "caja", "caja": Vector3(2.4, 1.4, 2.4),
					"abre": 45.0, "vel": [0.4, 1.8], "tam": [0.10, 0.28], "curva": "brilla", "color": Luz.ORO})
		Son.ef("impacto_critico", _hasta, 4.0, 0.62)
		Son.ef("hab_fuego", _hasta, 4.0, 0.6)
		Son.ef("jefe_aparece", _hasta, 0.0, 0.8)
		_sacudir(0.34, 0.8)
		if _golpear(_hasta, SOL_RADIO, 2.0, "derribado", 1.0):
			_quemar(3.0, 0.4)
			_impacto(m.jugador.global_position + Vector3.UP, 1.4, Vector3.UP)
	if _t >= 2.65:
		_cortar()


# ------------------------------------------------------------------ rugido del alba

func _rugido(_delta: float) -> void:
	if _t < 0.8:
		_mirar_jugador()
	if _pasa(0.08):
		Son.ef("animal_pantera", m.global_position, -2.0, 0.6)
	if _pasa(0.84):
		Son.ef("jefe_rugido", m.global_position, 4.0, 0.92)
		Son.ef("animal_pantera", m.global_position, 2.0, 0.5)
		_sacudir(0.20, 1.2)
		_polvo(m.global_position, 26, 1.4, 4.2)
	for s in [0.88, 1.18, 1.48, 1.78]:
		if _pasa(s):
			var b := _h("FxFulgor").origin
			Luz.onda(_mundo(), _en_suelo(m.global_position), 0.8, 7.0, 0.7, Color(1.0, 0.48, 0.12, 0.95))
			Luz.destello(_mundo(), b + _frente() * 0.4, 2.8, 0.3, Color(1.0, 0.74, 0.36, 0.7))
			if _calidad < 3:
				Luz.soltar(_mundo(), b, {"tex": "trazo", "larga": 7.0, "n": 18, "vida": 0.5, "r": 0.2, "dir": _frente(), "abre": 22.0, "vel": [7.0, 14.0],
						"tam": [0.10, 0.22], "color": Luz.ORO})
				Luz.soltar(_mundo(), _h("Cuello").origin, {"tex": "destello", "n": 26, "vida": 1.0, "r": 1.1, "afuera": true, "abre": 25.0, "vel": [1.4, 4.4], "freno": 2.0,
						"tam": [0.12, 0.34], "curva": "brilla", "color": Luz.ORO})
	if _pasa(0.95) and _espera["rugido"] > 0.0 and float(m.vida) < float(m.vida_max):
		if _golpear(m.global_position, 6.5, 0.35, "aterrorizado", 1.3):
			Kit.texto(_mundo(), m.jugador.global_position + Vector3(0, 2.4, 0), "¡Aterrado!", ORO, 40, 0.8)
	if _t >= 2.75:
		_cortar()


# ------------------------------------------------------------------ muerte

func _morir(delta: float) -> void:
	if _muerto < 0.0:
		_cortar()
		_soltar_ya()
		_muerto = 0.0
		_t = 0.0
		_t0 = -0.001
		_calor = 0.0
		_zarpa = -1.0
		m._t_ko = 5.0
		mat.set_shader_parameter("piso", m.global_position.y)
		_poner("Muerte", 0.12)
		return
	_t0 = _muerto
	_muerto += delta
	_t = _muerto
	var c := m.global_position
	if _pasa(1.06):                                          # se le doblan las manos
		_polvo(c + _frente() * 1.0, 12, 0.5, 1.6)
		Son.ef("aterrizar", c, -2.0, 0.7)
	if _pasa(1.62):                                          # cae de lado
		_polvo(c, 30, 1.0, 3.0)
		Son.ef("aterrizar", c, 3.0, 0.55)
		Son.ef("impacto_contundente", c, -2.0, 0.65)
		_sacudir(0.12, 0.35)
	if _pasa(1.80):
		_polvo(c + _frente() * 1.9, 9, 0.35, 1.4)
	if _pasa(1.9) and _calidad < 3:                          # la luz se le va hacia arriba
		Luz.soltar(_mundo(), c + Vector3.UP * 0.8, {"tex": "destello", "n": 60, "vida": 1.8, "dura": 2.6, "forma": "caja", "caja": Vector3(1.0, 0.5, 1.7),
				"abre": 16.0, "vel": [0.4, 1.5], "tam": [0.10, 0.28], "curva": "brilla", "color": Luz.ORO})
	if _muerto > 3.5:
		mat.set_shader_parameter("disuelve", clampf((_muerto - 3.5) / 1.35, 0.0, 1.0))
