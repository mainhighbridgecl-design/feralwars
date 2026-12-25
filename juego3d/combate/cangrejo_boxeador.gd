extends "res://juego3d/combate/criatura_comun.gd"
## Cangrejo boxeador (Puerto Sardina y su gemelo de la otra isla), en lugar del cangrejo de cajas ("kit": "cangrejo" en monstruos.json).
## Un peso pesado: guardia alta, juego de pies y técnica. Lo común a todos está en criatura_comun.gd; lo suyo:
##   golpe normal   jab, uno-dos, gancho, uppercut o gancho al hígado. Mismo daño y mismo ritmo de siempre: cambia el gesto
##   pies           mientras espera para pegar no se queda parado: te rodea de lado y entra o sale un paso
##   combo          la combinación completa: cinco golpes avanzando. Dando dos pasos atrás se corta
##   péndulo        se balancea y pega de los dos lados; mientras tanto esquiva la mitad de lo que le tiran
##   arpon          de lejos: carga el gancho, queda marcado por dónde va a pasar, y lo tira como una lanza que atraviesa y empuja
##   perla          de lejos: junta el agua entre los guantes y la empuja; revienta donde quedó marcado, moja (frena) y empuja
##   fuego          de cerca, con menos vida: raspa el guante en el piso, se le prende y sube girando con el puño en alto (derriba y quema)
##   aparta         si peleas pegado a él, a veces se tira para atrás y te tira algo de lejos
##   contra         cuando le pegan, a veces lo esquiva y contesta
##   cubre          si le pegan seguido cierra la guardia y recibe menos
##   maestro        si anda tranquilo y ve cerca a un Cangrejo gigante, lo saluda («¡Master!»), se inclina y le muestra lo que sabe
## Todo lo que pega se ve venir con tiempo de salir caminando. Los decide y dañan solo en el juego que lo maneja; los demás los ven igual.
## Los segundos son los de las animaciones (herramientas/cangrejo_clips.py); los sonidos, de cangrejo_boxeador_sonido.py; el modelo y lo
## que tira, de cangrejo_juego.py. El Cangrejo gigante, su maestro, pelea con este mismo script agrandado (cangrejo_maestro.gd).

const Globo := preload("res://juego3d/combate/globo_texto.gd")
const FACETADO := preload("res://juego3d/materiales/facetado.gdshader")
const SUELTAS := "res://arte3d/monstruos/cangrejo/%s.glb"
const PUNO := Vector3(0, 0.165, 0)                     # el centro del guante, desde la muñeca

## ataque: [distancia mínima, máxima, segundos para repetirlo, qué tan seguido lo elige, con qué parte de la vida se le desbloquea]
var ataques := {
	"arpon": [2.7, 9.0, 9.0, 3.0, 1.0],
	"perla": [2.9, 8.0, 10.0, 3.0, 1.0],
	"fuego": [0.0, 1.7, 11.0, 4.0, 0.90],
	"combo": [0.0, 1.8, 8.0, 2.6, 1.0],
	"pendulo": [0.0, 1.7, 13.0, 1.6, 0.85],
	"aparta": [0.0, 1.7, 12.0, 2.0, 1.0],
}
# --- arpón
const ARPON_JUNTA := 0.34
const ARPON_FIJA := 0.86                               # desde acá ya no te sigue: es el momento de correrse
const ARPON_APURA := 1.02
const ARPON_SALE := 1.24
const ARPON_LARGO := 10.0
const ARPON_ANCHO := 0.80                              # a cuánto de la línea pega
const ARPON_VEL := 17.0
const ARPON_LATE := [0.46, 0.70, 0.92]
const ARPON_SOPLA := [2.04, 2.36]
# --- perla
const PERLA_JUNTA := 0.30
const PERLA_FIJA := 0.70
const PERLA_SALE := 1.22
const PERLA_VEL := 6.6
const PERLA_RADIO := 1.25
# --- uppercut de fuego
const FUEGO_RASPA := 0.22
const FUEGO_PRENDE := 0.46
const FUEGO_PEGA := 0.76
const FUEGO_ARRIBA := 1.26
const FUEGO_CAE := 1.80
const FUEGO_RADIO := 1.45
# --- golpes de cada serie: [segundo, veces su ataque, alcance]
const COMBO := [[0.185, 0.35, 1.65], [0.435, 0.35, 1.65], [0.695, 0.5, 1.7], [1.075, 0.6, 1.6], [1.725, 1.0, 1.6]]
const PENDULO := [[0.665, 0.45, 1.6], [1.365, 0.45, 1.6], [2.045, 0.5, 1.6], [2.415, 0.8, 1.65]]
const CONTRA_PEGA := 0.65
const V_LADO := 0.80                                   # bloques/s con que te rodea
const V_ATRAS := 0.80
const PIE_LADO := 0.625                                # bloques/s a los que calza con el suelo el paso de costado, y el de atrás
const PIE_ATRAS := 0.70

const ORO := Color(1.0, 0.66, 0.20, 1.0)
const ORO_CLARO := Color(1.0, 0.88, 0.56, 1.0)
const CELESTE := Color(0.36, 0.80, 1.0, 1.0)
const BRASA := Color(1.0, 0.42, 0.08, 1.0)
const AVISO := Color(1.0, 0.36, 0.10, 0.95)
const LUZ_ORO := [[0.0, Color(1.0, 0.86, 0.5, 0.0)], [0.15, Color(1.0, 0.80, 0.40, 1.0)], [1.0, Color(1.0, 0.36, 0.06, 0.0)]]
const HUMITO := [[0.0, Color(0.82, 0.85, 0.94, 0.0)], [0.2, Color(0.82, 0.85, 0.94, 0.55)], [1.0, Color(0.92, 0.94, 1.0, 0.0)]]
const ARENA := [[0.0, Color(0.80, 0.72, 0.56, 0.0)], [0.12, Color(0.80, 0.72, 0.56, 0.50)], [1.0, Color(0.84, 0.77, 0.64, 0.0)]]

# --- lo que cambia el maestro, que mide el doble
var talla := 1.0                                       # veces el porte del boxeador: agranda las distancias
var grande := 1.0                                      # veces lo que tira y sus marcas en el piso
var lento := 1.0                                       # velocidad de sus ataques
var grave := 1.0                                       # tono de sus sonidos
var vuela_a := 0.92                                    # a cuántos bloques del piso vuela el arpón
var espera_fija := 1.0                                 # cuánto se frena con la franja ya roja: más ancha, más tiempo hay que dar para salirse
var quiere_estar := 1.12                               # a cuántos bloques se para a pelear
var clip_lado := "Lateral"
var clip_atras := "Retrocede"
var pie_lado := PIE_LADO
var pie_atras := PIE_ATRAS
var porte_arpon := 1.0                                 # veces el arpón del boxeador
var arpones := [0.0]                                   # hacia dónde salen, en radianes desde el frente
var con_luces := ["arpon", "perla", "fuego"]           # acciones que dejan cosas encendidas: si se cortan, hay que apagarlas

static var _turno := 0                                 # cuadro desde el que otro cangrejo puede tirar algo: no te llueven de a cinco
var _espera_de := {}                                   # ataque -> segundos que faltan
var _pausa := 1.0                                      # respiro entre un especial y otro
var _ultimo_esp := ""
var _sigue := ""                                       # el ataque que viene después de apartarse
var _seguidos := []                                    # cuándo le pegaron
var _prox_contra := 3.0
var _prox_cubre := 0.0
var _pego := false                                     # este ataque ya le pegó

var _baila := false                                    # está haciendo pasos cortos alrededor del jugador
var _lado := 1.0
var _t_lado := 0.0
var _sentido := 1.0
var _entra := 0.0                                      # bloques/s hacia el jugador

var _destino := Vector3.ZERO
var _carriles: Array[Carril] = []
var _fulgor: Fulgor = null
var _brilla := 0.0                                     # cuánto, y de qué color
var _tono := [ORO, ORO_CLARO]
var _mano: Node3D = null                               # va pegada al guante derecho: de ahí salen chispas y fuego
var _perla: Perla = null
var _cintas := []                                      # [cinta, hueso]
var _espiras: Array[Node3D] = []
var _espira_y := INF
var _espira_giro := 0.0
var _chorros := []

# --- con su maestro
const VE_AL_MAESTRO := 8.5                             # bloques
const GRITA := 0.60                                    # segundos del clip Saluda: cuándo grita y cuándo ya está inclinado
const SE_INCLINA := 1.40
var _maestro: WeakRef = null
var _de_cara := false                                  # lo que está haciendo lo hace mirando a su maestro
var _prox_mirada := 1.0                                # cada cuánto mira si anda cerca
var _prox_saludo := 0.0
var _luego := ""                                       # lo que hace después de saludar
var _ganchos := 0                                      # los que le quedan por practicar
var _contesta := false                                 # cuando termina de practicar, contesta
var _globo = null                                      # lo que está diciendo


func _init() -> void:
	v_camina = 0.70
	v_corre = 2.40
	gestos = {
		"Sombra": [3.0, "cangrejo_sombra"], "Cuerda": [2.4, "cangrejo_cuerda"], "Afloja": [2.0, "cangrejo_afloja"],
		"Cambio_de_pies": [1.6, "cangrejo_pies"], "Descansa": [1.4, "cangrejo_descansa"], "Provoca": [0.4, "cangrejo_provoca"],
	}
	golpes = {
		"Jab": [0.195, 3.0, "cangrejo_jab"], "Uno_dos": [0.465, 3.0, "cangrejo_unodos"], "Gancho": [0.435, 2.4, "cangrejo_gancho"],
		"Higado": [0.445, 1.7, "cangrejo_gancho"], "Uppercut": [0.545, 1.3, "cangrejo_uppercut"],
	}
	acciones = {
		"sorpresa": ["Te_vio", 1.5, 1.15, "cangrejo_te_vio"], "aparece": ["Sale", 1.2, 1.7, "cangrejo_sale"],
		"gana": ["Victoria", 1.0, 4.1, "cangrejo_victoria"], "burla": ["Provoca", 1.1, 2.4, "cangrejo_provoca"],
		"combo": ["Combo", 1.0, 2.0, "cangrejo_combo"], "pendulo": ["Pendulo", 1.08, 2.6, "cangrejo_pendulo"],
		"aparta": ["Retrocede", 2.6, 1.3, "cangrejo_aparta"], "contra": ["Contragolpe", 1.15, 1.0, "cangrejo_contra"],
		"cubre": ["Cubre", 1.0, 1.6, "cangrejo_cubre"], "arpon": ["Gancho_arpon", 1.0, 2.45, ""],
		"perla": ["Perla_de_marea", 1.0, 1.9, ""], "fuego": ["Uppercut_de_fuego", 1.0, 2.25, ""],
	}
	con_efectos = ["Jab", "Uno_dos", "Gancho", "Uppercut", "Higado", "Combo", "Contragolpe", "Pendulo", "Cambio_de_pies", "Te_vio", "Sombra", "Victoria",
		"Impacto", "Impacto_fuerte", "Muerte", "Sale", "Cuerda", "Descansa"]
	voz = {"herido": ["cangrejo_herido_1", "cangrejo_herido_2", "cangrejo_herido_3"], "alerta": [""], "muere": ["cangrejo_muere"]}
	paso_sonido = "cangrejo_paso"
	r_muerte = 1.18
	cuanto_cae = 2.95
	rebote = 0.72
	humo = ARENA


func preparar(monstruo: Node3D, k: String) -> void:
	super(monstruo, k)
	for a in ataques:
		_espera_de[a] = randf_range(0.0, 3.0)
	_prox_contra = randf_range(2.0, 6.0)
	_prox_mirada = randf_range(0.6, 2.5)


func _ready() -> void:
	super()
	add_to_group("cangrejo_alumno" if talla <= 1.0 else "cangrejo_maestro")
	if talla <= 1.0:
		m.set_meta("sus_tics_duelen", true)                # su fuego quita vida (estados.gd); el del maestro, todavía no
	for n in ["arpon", "perla", "remolino", "estrella"]:      # que no se carguen en plena pelea
		_malla(n)


func _exit_tree() -> void:
	_limpiar()


# ------------------------------------------------------------------ qué ataque conviene

func _elegir_especial(dist: float) -> bool:
	if _pausa > 0.0 or _jugador() == null or not m._alcanza_altura() or Engine.get_physics_frames() < _turno:
		return false
	if dist < 1.7 * talla and float(m._enfriamiento) <= 0.0 and randf() < 0.5:      # de cerca, la mitad de las veces pega un golpe común
		_pausa = 0.5
		return false
	var vida := float(m.vida) / maxf(1.0, float(m.vida_max))
	var tabla := {}
	for k in ataques:
		var a: Array = ataques[k]
		if float(_espera_de[k]) > 0.0 or dist < float(a[0]) or dist > float(a[1]) or vida > float(a[4]) or k == _ultimo_esp:
			continue
		if k == "aparta" and float(_espera_de["arpon"]) > 0.0 and float(_espera_de["perla"]) > 0.0:
			continue
		tabla[k] = [float(a[3])]
	if tabla.is_empty():
		return false
	return _empezar(_sortear(tabla, 0))


func _empezar(k: String) -> bool:
	_ultimo_esp = k
	_espera_de[k] = float(ataques[k][2]) * randf_range(0.85, 1.25)
	_pausa = randf_range(1.3, 2.6)
	_pego = false
	if k == "aparta":
		_sigue = "arpon" if float(_espera_de["perla"]) > 0.0 or (float(_espera_de["arpon"]) <= 0.0 and randf() < 0.5) else "perla"
	else:
		_pedir_turno()
	m._enfriamiento = maxf(float(m._enfriamiento), 0.6)
	if not _hacer(k):
		return false
	if k == "aparta":
		_fin = 1.6                                         # el paso para atrás es un bucle corto: que dure lo que dura el salto
	return true


## Lo hizo en el juego que lo maneja: acá quedan las mismas cuentas.
func _visto(accion: String, _puntos: Array) -> void:
	_pego = false
	if ataques.has(accion):
		_ultimo_esp = accion
		_espera_de[accion] = float(ataques[accion][2])
		_pausa = randf_range(1.3, 2.6)
	elif accion == "contra":
		_prox_contra = randf_range(7.0, 11.0)
	elif accion == "cubre":
		_prox_cubre = randf_range(9.0, 13.0)


func acto_red(nombre: String, puntos: Array) -> void:
	super(nombre, puntos)
	if nombre == "aparta" and _nombre == nombre:
		_fin = 1.6


## Se prepara más lento de lo que pega, y la perla tiene que llegar.
func _dura() -> float:
	return super() + (1.0 if _nombre == "perla" else 0.4)


func _pedir_turno() -> void:
	_turno = Engine.get_physics_frames() + int(1.6 * Engine.physics_ticks_per_second)


## Su golpe normal: cada uno tarda lo suyo (algo más de aviso que los demás monstruos), y va calzado con el daño.
func al_atacar(_contacto: float) -> void:
	if anim == null:
		return
	_pelea = _reloj
	var clip := _sortear(golpes, 1, _ultimo)
	_ultimo = clip
	var g: Array = golpes[clip]
	var llega := maxf(0.24, float(g[0]) / (1.25 * lento))
	m._dur_telegr = llega / float(m.CONTACTO)
	_una_vez(clip, GOLPE, 0.06, float(g[0]) / llega, float(g[0]) + 0.12, str(g[2]))
	_pega = float(g[0])


func golpe_visual(objetivo: Vector3) -> void:
	_punetazo_visual(objetivo + Vector3.UP * 0.95, 1.0)


## Le van a pegar. Con la guardia cerrada recibe menos; en el péndulo, y a veces de repente, lo esquiva. Devuelve el daño que pasa.
func al_recibir(danio: int, _de_bot: bool) -> int:
	if m._estado == "ko" or anim == null:
		return danio
	if _nombre == "cubre" and _t > 0.12 and _t < 1.5:
		_son("guardia", m.global_position + Vector3.UP * talla, 0.0)
		_estrella(_delante(0.45, talla), 0.7 * grande)
		Kit.texto(_mundo(), _delante(0.3, alto * float(m._escala) + 0.25), "¡Guardia!", Color(1.0, 0.86, 0.5), 32, 0.55)
		return maxi(1, int(danio * 0.35))
	if _nombre == "pendulo" and _t > 0.3 and _t < 2.5 and randf() < 0.5:
		_esquivo()
		return maxi(1, int(danio * 0.15))
	if m.replica or not m.puede_atacar_estados or m._estado != "caza" or float(m.vida) - danio <= 0.0 or danio < 0.012 * float(m.vida_max):
		return danio                                       # las quemaduras y los venenos no cuentan
	_seguidos.append(_reloj)
	while not _seguidos.is_empty() and _reloj - float(_seguidos[0]) > 2.6:
		_seguidos.pop_front()
	if _que >= ACCION:
		return danio
	var j := _jugador()
	var cerca := j != null and _plano(j.global_position - m.global_position).length() < 2.1 * talla
	if cerca and _prox_contra <= 0.0 and danio < 0.35 * float(m.vida_max) and randf() < 0.45:
		_prox_contra = randf_range(7.0, 11.0)
		_pego = false
		if _hacer("contra", 0.05):
			m._terminar_telegr()
			_esquivo()
			return maxi(1, int(danio * 0.15))
	if _seguidos.size() >= 3 and _prox_cubre <= 0.0 and randf() < 0.6:
		_prox_cubre = randf_range(9.0, 13.0)
		_seguidos.clear()
		if _hacer("cubre", 0.06):
			m._terminar_telegr()
	return danio


func _esquivo() -> void:
	_son("esquiva", m.global_position + Vector3.UP, 0.0)
	Kit.texto(_mundo(), _delante(0.3, alto * float(m._escala) + 0.25), "¡Esquivó!", Color(0.72, 0.92, 1.0), 32, 0.55)


# ------------------------------------------------------------------ ayudas

func _malla(cual: String) -> Mesh:
	if not _mallas.has(cual):
		var n: Node = (load(SUELTAS % cual) as PackedScene).instantiate()
		_mallas[cual] = (n.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D).mesh
		n.free()
	return _mallas[cual]

static var _mallas := {}
static var _mat_suelto: ShaderMaterial = null


static func _pieza(malla: Mesh) -> MeshInstance3D:
	if _mat_suelto == null:
		_mat_suelto = ShaderMaterial.new()
		_mat_suelto.shader = FACETADO
	var mi := MeshInstance3D.new()
	mi.mesh = malla
	mi.material_override = _mat_suelto
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return mi


func _h(nombre: String) -> Transform3D:
	return esq.global_transform * esq.get_bone_global_pose(esq.find_bone(nombre))


## El centro de un guante ("I" la derecha, la del gancho; "D" la izquierda, la del jab).
func _guante(l: String) -> Vector3:
	return _h("Guante" + l) * PUNO


func _delante(z: float, y: float) -> Vector3:
	return m.global_position + _frente() * z * float(m._escala) + Vector3.UP * y


func _en_suelo(p: Vector3) -> Vector3:
	return Vector3(p.x, _suelo(p) + 0.06, p.z)


func _son(nombre: String, pos: Vector3, db := 0.0, tono := 1.0) -> void:
	Son.ef("cangrejo_" + nombre, pos, db, tono * grave)


func _a_ritmo(r: float) -> void:
	_ritmo = r * lento
	anim.speed_scale = _ritmo


func _n(cuantas: int) -> int:                          # menos partículas en los celulares viejos
	return cuantas if _calidad < 2 else maxi(2, int(cuantas * (0.55 if _calidad == 2 else 0.25)))


func _mover(p: Vector3, delta: float) -> bool:
	if not _celda_ok(p, m.global_position):
		return false
	p.y = lerpf(m.global_position.y, _suelo(p), clampf(14.0 * delta, 0.0, 1.0))
	m.global_position = p
	return true


func _sacudir(fuerza: float, dur: float) -> void:
	var j: Node3D = m.jugador
	if j == null or not is_instance_valid(j) or j.global_position.distance_to(m.global_position) > 14.0:
		return
	var cam = j.get("camara")
	if cam != null and cam.has_method("sacudir"):
		cam.sacudir(fuerza, dur)


## Le quita vida al jugador (mult: veces su ataque) y le pone un estado. true = le dolió.
func _danar(mult: float, estado := "", s := 0.0, valor := 0.0, desde := Vector3.INF) -> bool:
	var j := _jugador()
	if m.replica or j == null or not j.has_method("recibir_danio"):
		return false
	if float(m.fallo_estados) > 0.0 and randf() < float(m.fallo_estados):
		return false
	var base: float = float(m.datos["ataque"]) * mult * float(m.mult_danio_estados)
	var danio := maxi(1, int(round(randf_range(base * 0.9, base * 1.1))))
	var antes := float(j.get("vida"))                       # -1 = todavía no recibió ningún golpe
	j.recibir_danio(danio, m)
	if int(m.generacion) >= 0 and not m.impacto_sala.is_valid():
		Red.danio_fauna(m.indice_red, m.generacion, danio)      # para el reparto: quién aguantó más
	var dolio := float(j.get("vida")) < antes or (antes < 0.0 and float(j.get("vida")) >= 0.0)
	if estado != "" and dolio and j.get("ko") != true:
		var e := Estados.de(j)
		if e != null:
			e.aplicar(estado, s, valor, m.global_position if desde == Vector3.INF else desde, m)
	return dolio


## Un golpe de una serie: pega si lo tiene delante y al alcance.
func _punetazo(mult: float, alcance: float, estado := "", s := 0.0, valor := 0.0) -> bool:
	var j := _jugador()
	if j == null or not m._alcanza_altura():
		return false
	var d := _plano(j.global_position - m.global_position)
	if d.length() > alcance * float(m._escala) or (d.length() > 0.3 and d.normalized().dot(_frente()) < 0.35):
		return false
	_punetazo_visual(j.global_position + Vector3.UP * 0.95 - d.normalized() * 0.25, (0.75 + 0.45 * mult) * (0.5 + 0.5 * grande))
	if not _danar(mult, estado, s, valor):
		return false
	_pego = true
	_sacudir(0.03 + 0.05 * mult, 0.12)
	return true


func _punetazo_visual(pos: Vector3, f: float) -> void:
	_estrella(pos, 1.15 * f)
	_son("pega", pos, -2.0 + 3.0 * (f - 1.0), randf_range(0.94, 1.06) / sqrt(maxf(0.5, f)))
	if _calidad < 3:
		Luz.soltar(_mundo(), pos, {"tex": "trazo", "larga": 3.0, "n": _n(int(9 * f)), "vida": 0.28, "r": 0.1, "dir": _frente(), "abre": 70.0,
				"vel": [2.5 * f, 6.5 * f], "freno": 6.0, "tam": [0.06, 0.12], "color": Luz.CHISPA})


## La estrella de los golpes: sale de un salto, gira y se va. Siempre mira a la cámara.
func _estrella(pos: Vector3, tam := 1.0, dur := 0.25) -> void:
	if _tam < 0.03:
		return
	var a := Kit.animado(_mundo(), pos, dur)
	var mi := _pieza(_malla("estrella"))
	mi.scale = Vector3.ONE * 0.01
	a.add_child(mi)
	var gira := randf() * TAU
	a.paso = func(n: Node3D, f: float, _dt: float) -> void:
		var cam := n.get_viewport().get_camera_3d()
		if cam == null:
			return
		var k := tam * (minf(1.0, f * 7.0) * (1.0 - smoothstep(0.55, 1.0, f)) + 0.12 * sin(f * PI)) + 0.001
		mi.global_transform = Transform3D(cam.global_basis.orthonormalized() * Basis(Vector3.BACK, gira + f * 1.4) * Basis().scaled(Vector3.ONE * k), n.global_position)


func _polvo(pos: Vector3, n: int, r: float, fuerza: float) -> void:
	fuerza *= grande
	Luz.soltar(_mundo(), pos + Vector3.UP * 0.10 * grande, {"tex": "humo", "tapa": 1.0, "n": _n(n), "vida": 0.8, "forma": "anillo", "r": r * talla, "afuera": true,
			"alza": 0.35, "abre": 18.0, "vel": [fuerza * 0.5, fuerza], "freno": fuerza * 1.6, "tam": [0.35 * grande, 0.85 * grande], "curva": "crece", "color": ARENA})


## Pasó algo por acá entre a y b: ¿tocó al jugador?
func _cruza(a: Vector3, b: Vector3, r: float) -> bool:
	var j := _jugador()
	if j == null:
		return false
	var pecho := j.global_position + Vector3(0, 0.95, 0)
	var d := b - a
	var q := a + d * clampf((pecho - a).dot(d) / maxf(d.length_squared(), 0.0001), 0.0, 1.0)
	return _plano(pecho - q).length() <= r and absf(pecho.y - q.y) < 1.25


## Borra lo que quedó de un ataque a medias (se terminó, lo aturdieron, murió).
func _limpiar() -> void:
	for c in _carriles:
		if is_instance_valid(c):
			c.queue_free()
	_carriles.clear()
	if _fulgor != null and is_instance_valid(_fulgor):
		_fulgor.apagar()
	_fulgor = null
	if _perla != null and is_instance_valid(_perla):
		_perla.apagar()                                    # la que ya voló sigue sola
	_perla = null
	for c in _cintas:
		if is_instance_valid(c[0]):
			c[0].sigue = false
	_cintas.clear()
	for c in _chorros:
		if is_instance_valid(c):
			c.apagar()
	_chorros.clear()
	_espiras.clear()
	if _mano != null and is_instance_valid(_mano):         # se borra sola cuando termina de apagarse lo que salía de ahí, aunque él ya no esté
		Kit.animado(_mano, _mano.position, 1.6).al_final = _mano.queue_free.unbind(1)
	_mano = null


## Otra cosa (un golpe común, un respingo) le corta el final de un especial: que no quede nada encendido.
func _una_vez(clip: String, que: int, mezcla: float, ritmo: float, planta := 0.0, sonido := "", db := 0.0, tono := 1.0) -> void:
	if _nombre in con_luces:
		_limpiar()
	super(clip, que, mezcla, ritmo, planta, sonido, db, tono)


func _soltar() -> void:
	if _nombre in con_luces:
		_limpiar()
	_sigue = "" if _nombre != "aparta" else _sigue
	super()


# ------------------------------------------------------------------ cada cuadro

func _vivir(delta: float) -> void:
	_pausa = maxf(0.0, _pausa - delta)
	_prox_contra = maxf(0.0, _prox_contra - delta)
	_prox_cubre = maxf(0.0, _prox_cubre - delta)
	if m._estado == "caza":
		for k in _espera_de:
			_espera_de[k] = maxf(0.0, float(_espera_de[k]) - delta)
	_pies(delta)
	_con_el_maestro(delta)


## Juego de pies: te rodea de costado sin sacarte los ojos de encima, y entra o sale un paso para quedar a la distancia de su golpe.
func _pies(delta: float) -> void:
	_baila = false
	if _que != NADA or m.replica or _estatua or m._estado != "caza" or float(m._t_telegr) >= 0.0 or not m.puede_mover_estados or float(m._enfriamiento) < 0.10:
		return
	var j := _jugador()
	if j == null:
		return
	var d := _plano(j.global_position - m.global_position)
	var dist := d.length()
	if dist > float(m.datos["alcance"]) - 0.02 or dist < 0.1:
		return
	_t_lado -= delta
	if _t_lado <= 0.0:
		_t_lado = randf_range(0.8, 2.0)
		_lado = 0.0 if randf() < 0.25 else (1.0 if randf() < 0.5 else -1.0)
	var frente := d / dist
	var v := Vector3(frente.z, 0, -frente.x) * _lado * V_LADO + frente * clampf((dist - quiere_estar) * 1.6, -V_ATRAS, 0.5)
	if v.length() < 0.25 or not _mover(m.global_position + v * delta, delta):
		_lado = -_lado
		return
	m._mirar(d)
	_baila = true
	_sentido = _lado
	_entra = v.dot(frente)


func _andar(delta: float) -> void:
	if _baila:
		if _sentido != 0.0:
			_tocar(clip_lado, 0.12, V_LADO / pie_lado * _sentido)
		elif _entra < 0.0:
			_tocar(clip_atras, 0.14, maxf(0.7, -_entra / pie_atras))
		else:
			_tocar("Caminar", 0.14, maxf(0.7, _entra / v_camina))
		return
	super(delta)


## No tiene cabeza: mira con el cuerpo y con las antenas.
func _girar_cabeza(delta: float) -> void:
	var quiere := 0.0
	var p := _que_mira()
	if p != Vector3.INF:
		var d := _plano(p - m.global_position)
		var a := wrapf(atan2(d.x, d.z) - modelo.rotation.y, -PI, PI)
		if absf(a) < 2.1:
			quiere = clampf(a, -0.95, 0.95)
	_giro = lerpf(_giro, quiere, 1.0 - exp(-7.0 * delta))
	if absf(_giro) > 0.02:
		_torcer(_pecho, Vector3.UP, _giro * 0.35)
		_torcer(esq.find_bone("TalloD"), Vector3.UP, _giro * 0.55)
		_torcer(esq.find_bone("TalloI"), Vector3.UP, _giro * 0.55)


## Adónde van los ojos ahora: al jugador, si lo tiene cerca y no está en otra cosa.
func _que_mira() -> Vector3:
	if _que != NADA or (m.replica and _en_pelea() and not m.ajeno()):
		return Vector3.INF
	var j := _jugador()
	if j == null or _plano(j.global_position - m.global_position).length() > (12.0 if _en_pelea() else 6.5):
		return Vector3.INF
	return j.global_position


func _paso(accion: String, delta: float) -> void:
	match accion:
		"combo":
			_serie(COMBO, delta)
		"pendulo":
			_serie(PENDULO, delta)
		"contra":
			_mirar_jugador()
			if _t > 0.42 and _t < CONTRA_PEGA:
				_avanzar(2.4, 0.95, delta)
			if _pasa(CONTRA_PEGA):
				_punetazo(1.35, 1.8, "empujado", 0.3, 1.2)
		"cubre":
			_mirar_jugador()
		"aparta":
			_apartarse(delta)
		"arpon":
			_arpon(delta)
		"perla":
			_tirar_perla(delta)
		"fuego":
			_fuego(delta)


# ------------------------------------------------------------------ su maestro, el Cangrejo gigante

## Nadie lo molesta: ni pelea, ni vuelve corriendo a su lugar, ni está en medio de otra cosa.
func _tranquilo() -> bool:
	return m._estado == "paseo" and _que == NADA and not _estatua and m.puede_mover_estados and not _en_pelea()


func _suyo() -> Node3D:
	return _maestro.get_ref() as Node3D if _maestro != null else null


func _con_el_maestro(delta: float) -> void:
	_prox_saludo = maxf(0.0, _prox_saludo - delta)
	var ma := _suyo()
	if ma == null or not is_instance_valid(ma) or not ma.is_inside_tree() or m._estado != "paseo":
		_de_cara = false
		_ganchos = 0
		_luego = ""
	elif _de_cara and _que == GESTO:
		m._mirar(_plano(ma.m.global_position - m.global_position))
		if _clip == "Saluda":
			if _pasa(GRITA):
				_dice("¡Master!", true, 1.35)
				_sonar("cangrejo_master", 0.0, randf_range(0.94, 1.08), 24.0)
			if _pasa(SE_INCLINA):
				ma.lo_saludan(self)
		return
	elif _que == NADA and _ganchos > 0:                    # practica el gancho que le acaban de mostrar
		_ganchos -= 1
		_ensaya("Gancho", "cangrejo_gancho", -5.0)
		return
	elif _que == NADA and _luego != "":
		var n := _luego
		_luego = ""
		_ensaya(n, "cangrejo_" + n.to_lower(), -2.0)
		return
	elif _que == NADA and _de_cara:
		_de_cara = false
		if _contesta:
			_contesta = false
			_dice("¡Sí, master!", false, 1.3)
			_sonar("cangrejo_si", -2.0, randf_range(0.94, 1.08), 20.0)
	_prox_mirada -= delta
	if _prox_mirada > 0.0:
		return
	_prox_mirada = randf_range(0.4, 0.7)
	if _prox_saludo > 0.0 or not _tranquilo() or not _se_ve or _tam < 0.03:
		return
	var cual: Node3D = null
	var cerca := VE_AL_MAESTRO
	for q in get_tree().get_nodes_in_group("cangrejo_maestro"):
		var d: float = _plano(q.m.global_position - m.global_position).length()
		if d < cerca and d > 1.2 and q.recibe():
			cerca = d
			cual = q
	if cual == null:
		return
	if _v > 0.3:                                           # va caminando: primero se detiene
		m._espera = maxf(float(m._espera), 0.8)
		_prox_mirada = 0.12
		return
	_maestro = weakref(cual)
	_prox_saludo = randf_range(55.0, 100.0)
	_ensaya("Saluda", "cangrejo_saluda", 0.0)
	if randf() < 0.6:
		_luego = "Sombra"


## Hace algo mirando a su maestro.
func _ensaya(clip: String, sonido: String, db: float) -> void:
	_una_vez(clip, GESTO, 0.12, 1.0)
	_de_cara = true
	_sonar(sonido, db, 1.0, 16.0)
	_descanso = randf_range(4.0, 9.0)
	if not m.replica:
		m._espera = maxf(float(m._espera), _fin + 0.4)


## El maestro acaba de mostrar un gancho (lo llama él): lo practica dos veces.
func practica(ma: Node3D, contesta: bool) -> void:
	if not _tranquilo():
		return
	_maestro = weakref(ma)
	_ganchos = 2
	_contesta = contesta
	if not m.replica:
		m._espera = maxf(float(m._espera), 3.0)


## Globo de historieta sobre su cabeza (arriba del nombre y la barra).
func _dice(texto: String, grito := false, dura := 1.4, parado := 1.0) -> void:      # parado: qué parte de su altura tiene ahora
	if _globo != null and is_instance_valid(_globo):       # uno a la vez
		_globo.queue_free()
	_globo = null
	if _tam > 0.03:
		_globo = Globo.decir(_mundo(), m, alto * float(m._escala) * parado + (0.58 if parado >= 1.0 else 0.15), texto, grito, dura, 1.0 if talla <= 1.0 else 1.12)


# ------------------------------------------------------------------ de cerca

func _avanzar(v: float, hasta: float, delta: float) -> void:
	var j := _jugador()
	if j == null:
		return
	hasta *= talla
	var d := _plano(j.global_position - m.global_position)
	if d.length() > hasta:
		_mover(m.global_position + d.normalized() * minf(v * delta, d.length() - hasta), delta)


## Una seguidilla: entra un paso con cada golpe. El último empuja.
func _serie(tabla: Array, delta: float) -> void:
	_mirar_jugador()
	for i in tabla.size():
		var g: Array = tabla[i]
		var s := float(g[0])
		if _t > s - 0.16 and _t < s:
			_avanzar(1.9, 0.95, delta)
		if _pasa(s):
			if i == tabla.size() - 1:
				_punetazo(float(g[1]), float(g[2]), "empujado", 0.3, 1.4)
			else:
				_punetazo(float(g[1]), float(g[2]))


## Un salto para atrás, a los pasitos, y de ahí tira.
func _apartarse(delta: float) -> void:
	_mirar_jugador()
	var j := _jugador()
	if j != null and _t < 1.25:
		var d := _plano(m.global_position - j.global_position)
		var va := d.normalized() if d.length() > 0.1 else -_frente()
		var v := 6.8 * (1.0 - 0.45 * _t)
		if not _mover(m.global_position + va * v * delta, delta):
			_mover(m.global_position + va.rotated(Vector3.UP, 0.9) * v * delta, delta)
	if _pasa(0.02) or _pasa(0.6):
		_polvo(m.global_position, 7, 0.2, 1.4)
	if _t >= 1.25:
		var q := _sigue
		_sigue = ""
		if q != "" and j != null and not m.replica and Engine.get_physics_frames() >= _turno:
			_pedir_turno()
			_espera_de[q] = float(ataques[q][2]) * randf_range(0.85, 1.25)
			_ultimo_esp = q
			_pego = false
			_hacer(q, 0.08)
		else:
			_soltar()


# ------------------------------------------------------------------ gancho arpón

func _arpon(delta: float) -> void:
	if _t < ARPON_FIJA:
		_mirar_jugador()
	if _pasa(0.01):
		_sonar("cangrejo_aparta", -6.0)
	if _pasa(ARPON_JUNTA):
		_a_ritmo(0.80)
		_sonar("cangrejo_arpon_carga")
		for a in arpones:
			var nuevo := Carril.new()
			_mundo().add_child(nuevo)
			_carriles.append(nuevo)
		_poner_fulgor()
		_tono = [ORO, ORO_CLARO]
		_en_la_mano()
		if _calidad < 3:
			_chorros.append(Luz.soltar_en(_mano, Vector3.ZERO, {"tex": "trazo", "larga": 5.0, "n": _n(46), "vida": 0.38, "dura": 0.80, "forma": "bola", "r": 1.35 * grande,
					"afuera": true, "abre": 4.0, "vel": [-3.8 * grande, -2.9 * grande], "tam": [0.05 * grande, 0.10 * grande], "curva": "brilla", "color": LUZ_ORO}))
			_chorros.append(Luz.soltar_en(_mano, Vector3.ZERO, {"tex": "destello", "n": _n(16), "vida": 0.4, "dura": 0.85, "r": 0.28 * grande, "abre": 180.0, "vel": [0.3, 1.0],
					"tam": [0.10 * grande, 0.26 * grande], "curva": "brilla", "color": LUZ_ORO}))
	if _t >= ARPON_JUNTA and _t < ARPON_SALE:
		var f := clampf((_t - ARPON_JUNTA) / (ARPON_APURA - ARPON_JUNTA), 0.0, 1.0)
		for i in _carriles.size():
			_carriles[i].poner(m.global_position + Vector3.UP * 0.05, _frente().rotated(Vector3.UP, float(arpones[i])), ARPON_LARGO, ARPON_ANCHO * _porte_arpon(), 0.5 * talla, f, _t >= ARPON_FIJA)
		var late := 0.0
		for s in ARPON_LATE:
			late = maxf(late, 1.0 - absf(_t - float(s)) / 0.09)
			if _pasa(float(s)) and _calidad < 2:
				Luz.aro(_mundo(), _guante("I"), _mira_camara(_guante("I")), 0.85 * grande, 0.12, 0.16, Color(ORO, 0.8), "anillo")
		_brilla = 0.25 + 0.75 * f + 0.45 * maxf(0.0, late)
	elif _fulgor != null:
		_brilla = maxf(0.0, 1.0 - (_t - ARPON_SALE) / 0.45)
		if _t > ARPON_SALE + 0.5:
			_fulgor.apagar()
			_fulgor = null
	if _pasa(ARPON_FIJA):
		_a_ritmo(0.80 * espera_fija)
	if _pasa(ARPON_APURA):
		_a_ritmo(1.0)
		_cinta("GuanteI", 0.18, 0.20, Color(1.0, 0.56, 0.16, 0.9))
	if _pasa(ARPON_SALE):
		_soltar_arpon()
	if _pasa(ARPON_SALE + 0.10):
		for c in _cintas:
			c[0].sigue = false
		_cintas.clear()
	if _pasa(1.5) and _calidad < 3 and _mano != null:
		_chorros.append(Luz.soltar_en(_mano, Vector3.UP * 0.1 * grande, {"tex": "humo", "tapa": 1.0, "n": _n(10), "vida": 0.9, "dura": 1.0, "r": 0.06 * grande, "abre": 12.0,
				"vel": [0.35, 0.75], "tam": [0.14 * grande, 0.30 * grande], "curva": "crece", "color": HUMITO}))
	for s in ARPON_SOPLA:                                  # sopla el guante, como si fuera un revólver
		if _pasa(float(s)):
			_sonar("cangrejo_sopla", -3.0, 1.0, 14.0)
			if _calidad < 3:
				Luz.soltar(_mundo(), _guante("I") + Vector3.UP * 0.12 * grande, {"tex": "humo", "tapa": 1.0, "n": _n(9), "vida": 0.5, "r": 0.06 * grande, "dir": _frente() + Vector3.UP * 0.35,
						"abre": 16.0, "vel": [1.4 * grande, 2.8 * grande], "freno": 3.0, "tam": [0.16 * grande, 0.36 * grande], "curva": "crece", "color": HUMITO})


## Cuando salen varios, cada uno es algo más chico: entre franja y franja tiene que quedar lugar para pararse.
func _porte_arpon() -> float:
	return porte_arpon if arpones.size() == 1 else porte_arpon * 0.88


func _soltar_arpon() -> void:
	for c in _carriles:
		if is_instance_valid(c):
			c.irse()
	_carriles.clear()
	var d := _frente()
	var p := _delante(1.35, 0.92 * float(m._escala))
	for ang in arpones:
		var a := Arpon.new()
		a.duena = weakref(self)
		a.dir = d.rotated(Vector3.UP, float(ang))
		a.queda = ARPON_LARGO - talla
		a.vel = ARPON_VEL
		a.alto = vuela_a
		a.g = _porte_arpon()
		a.calidad = _calidad
		a.malla = _malla("arpon")
		a.position = p if float(ang) == 0.0 else m.global_position + a.dir * 1.35 * float(m._escala) + Vector3.UP * (p.y - m.global_position.y)      # cada uno por su franja
		a.rotation.y = atan2(a.dir.x, a.dir.z)
		_mundo().add_child(a)
	_sonar("cangrejo_arpon_sale", 0.0, 1.0, 40.0)
	Luz.destello(_mundo(), p, 2.6 * grande, 0.16, Color(ORO_CLARO, 0.95))
	Luz.onda(_mundo(), _en_suelo(_delante(0.4, 0.0)), 0.3, 1.9 * grande, 0.35, Color(1.0, 0.62, 0.20, 0.8))
	_polvo(_delante(-0.3, 0.0), 12, 0.3, 2.4)
	if _calidad < 3:
		Luz.soltar(_mundo(), p, {"tex": "trazo", "larga": 5.0, "n": _n(26), "vida": 0.30, "r": 0.1, "dir": d, "abre": 26.0, "vel": [6.0 * grande, 16.0 * grande], "freno": 5.0,
				"tam": [0.07 * grande, 0.14 * grande], "color": LUZ_ORO})
	if _calidad < 2:
		Luz.relampago(_mundo(), p, ORO, 1.5, 5.0 * grande, 0.22)
	_sacudir(0.05 * grande, 0.14)


## El arpón pasó por acá en este cuadro (lo llama él): pega una vez y sigue de largo.
func _arpon_paso(a: Arpon, desde: Vector3, hasta: Vector3) -> void:
	if a.pego or _pego or not _cruza(desde, hasta, ARPON_ANCHO * a.g):
		return
	a.pego = true
	_pego = true                                           # si salieron varios, pega uno solo
	var p := (_jugador().global_position as Vector3) + Vector3.UP * 0.95
	_reventon(_mundo(), p, a.g, _calidad)
	_son("arpon_pega", p, 0.0)
	if _danar(1.6, "empujado", 0.35, 2.4, p - a.dir * 2.0):
		_sacudir(0.12, 0.22)


## Estallido de luz dorada: donde pega el arpón o contra lo que choca.
static func _reventon(w: Node, p: Vector3, f: float, calidad: int) -> void:
	Luz.destello(w, p, 2.8 * f, 0.20, Color(1.0, 0.86, 0.52, 1.0))
	if calidad >= 3:
		return
	var q := 1.0 if calidad < 2 else 0.5
	Luz.soltar(w, p, {"tex": "trazo", "larga": 4.0, "n": int(30 * q * f), "vida": 0.5, "r": 0.2, "abre": 180.0, "vel": [3.0 * f, 9.0 * f], "freno": 5.0,
			"grav": Vector3(0, -7, 0), "tam": [0.07, 0.15], "color": Luz.CHISPA})
	Luz.soltar(w, p, {"tex": "destello", "n": int(12 * q), "vida": 0.6, "r": 0.3, "abre": 180.0, "vel": [0.8, 3.0], "freno": 3.0, "tam": [0.18, 0.42],
			"curva": "brilla", "color": Luz.ORO})
	if calidad < 2:
		Luz.relampago(w, p, ORO, 1.5 * f, 5.0, 0.26)


# ------------------------------------------------------------------ perla de marea

func _tirar_perla(delta: float) -> void:
	if _t < PERLA_FIJA:
		_mirar_jugador()
	if _pasa(0.01):
		_sonar("cangrejo_aparta", -8.0)
	if _pasa(PERLA_JUNTA):
		_a_ritmo(0.92)
		_sonar("cangrejo_perla_carga")
		_perla = Perla.new()
		_perla.duena = weakref(self)
		_perla.calidad = _calidad
		_perla.malla = _malla("perla")
		_perla.agua = _malla("remolino")
		_perla.g = grande
		_perla.position = _entre()
		_mundo().add_child(_perla)
		if _calidad < 3:
			_chorros.append(Luz.soltar(_mundo(), _en_suelo(m.global_position), {"tex": "burbuja", "tapa": 0.8, "n": _n(16), "vida": 0.9, "dura": 0.85, "forma": "anillo", "r": 0.6 * talla,
					"abre": 15.0, "vel": [0.5 * grande, 1.3 * grande], "tam": [0.06 * grande, 0.17 * grande], "curva": "brilla", "color": Luz.BURBUJA}))
	if _pasa(PERLA_FIJA):                                  # ya eligió dónde va a reventar
		var j := _jugador()
		var d := _plano(j.global_position - m.global_position) if j != null else _frente() * 5.0
		_destino = _en_suelo(m.global_position + d.normalized() * clampf(d.length(), 2.4 * talla * 0.8 if talla > 1.0 else 2.4, float(ataques["perla"][1])))
		m._mirar(d)
		_a_ritmo(0.75)                                     # con tiempo para salir del círculo
		var tarda := (PERLA_SALE - PERLA_FIJA) / _ritmo + maxf(0.05, (_plano(_destino - m.global_position).length() - 1.15 * talla) / PERLA_VEL)
		Luz.marca(_mundo(), _destino, PERLA_RADIO * grande, tarda + 0.05, Color(0.16, 0.62, 1.0, 1.0), "anillo", 2.4)
	if _pasa(PERLA_SALE):
		_a_ritmo(1.0)
		_sonar("cangrejo_perla_sale", 0.0, 1.0, 40.0)
		var p := _delante(1.15, 0.84 * float(m._escala))
		Luz.aro(_mundo(), p, _frente(), 0.25 * grande, 1.2 * grande, 0.30, Color(0.55, 0.92, 1.0, 0.9))
		_polvo(_delante(-0.3, 0.0), 8, 0.3, 1.8)
		if _calidad < 3:
			Luz.soltar(_mundo(), p, {"tex": "gotita", "tapa": 1.0, "larga": 1.8, "n": _n(34), "vida": 0.6, "forma": "bola", "r": 0.3 * grande, "afuera": true, "alza": 0.4, "abre": 12.0,
					"vel": [1.8 * grande, 4.4 * grande], "grav": Vector3(0, -8, 0), "tam": [0.05 * grande, 0.12 * grande], "curva": "brilla", "color": Luz.GOTA})
		if _perla != null and is_instance_valid(_perla):
			_perla.global_position = p
			_perla.lanzar(_destino)
		_perla = null


## La perla reventó (lo avisa ella): moja y empuja a quien esté en el círculo.
func _perla_revento(p: Vector3) -> void:
	var j := _jugador()
	if j == null or _plano(j.global_position - p).length() > PERLA_RADIO * grande or absf(j.global_position.y - p.y) > 1.8:
		return
	if _danar(1.3, "empujado", 0.3, 1.5, p):
		var e := Estados.de(j)
		if e != null and j.get("ko") != true:
			e.aplicar("frenado", 1.6, 30.0, p, m)             # empapado: camina más pesado
		_sacudir(0.12, 0.25)


## Reventón de agua: fogonazo, una corona de chorros que se abre desde el piso, manotazos, gotas, espuma, y la arena queda mojada.
static func _salpicon(w: Node, p: Vector3, f: float, calidad: int) -> void:
	Son.ef("cangrejo_perla_revienta", p, 0.0)
	var piso := Vector3(p.x, p.y - 0.78 * f, p.z)
	var q := 1.0 if calidad < 2 else (0.55 if calidad == 2 else 0.25)
	Luz.mancha(w, piso - Vector3.UP * 0.02, 1.45 * f, 3.4, Color(0.09, 0.14, 0.20, 0.22))
	Luz.onda(w, piso, 0.3, 1.9 * f, 0.45, Color(0.45, 0.88, 1.0, 0.9))
	Luz.destello(w, p, 3.4 * f, 0.36, Color(0.22, 0.68, 1.0, 0.60), "suave")
	Luz.destello(w, p, 3.0 * f, 0.18, Color(0.80, 0.97, 1.0, 1.0))
	Luz.soltar(w, p, {"tex": "humo", "tapa": 0.95, "n": maxi(5, int(16 * q)), "vida": 0.55, "r": 0.35 * f, "abre": 180.0, "vel": [1.2 * f, 3.6 * f], "freno": 4.0, "grav": Vector3(0, 1.2, 0),
			"tam": [0.6 * f, 1.3 * f], "curva": "crece", "color": Luz.ESPUMA})
	Luz.soltar(w, piso + Vector3.UP * 0.12, {"tex": "chorro", "tapa": 1.0, "larga": 2.5, "n": maxi(8, int(34 * q)), "vida": 0.70, "forma": "anillo", "r": 0.40 * f, "hueco": 0.4, "afuera": true, "alza": 1.9, "abre": 20.0,
			"vel": [2.6 * f, 7.0 * f], "grav": Vector3(0, -12, 0), "tam": [0.14 * f, 0.34 * f], "curva": "baja", "color": Luz.AGUA})
	Luz.soltar(w, p, {"tex": "gotita", "tapa": 1.0, "larga": 1.6, "n": int(70 * q), "vida": 0.95, "r": 0.3 * f, "abre": 95.0, "vel": [2.5 * f, 7.8 * f], "freno": 0.8, "grav": Vector3(0, -11, 0),
			"tam": [0.04, 0.14], "curva": "brilla", "color": Luz.GOTA})
	for t in ["salpica", "salpica2"]:
		Luz.soltar(w, p, {"tex": t, "tapa": 1.0, "n": maxi(2, int(5 * q)), "vida": 0.55, "r": 0.25 * f, "abre": 88.0, "vel": [1.8 * f, 5.0 * f], "freno": 1.8, "grav": Vector3(0, -9, 0),
				"tam": [0.32 * f, 0.70 * f], "curva": "baja", "color": Luz.AGUA, "gira": 130.0})
	if calidad >= 3:
		return
	Luz.soltar(w, p, {"tex": "trazo", "larga": 5.0, "n": int(26 * q), "vida": 0.30, "r": 0.2, "abre": 180.0, "vel": [5.0 * f, 12.0 * f], "freno": 6.0, "tam": [0.07, 0.14], "color": Luz.LUZ_AGUA})
	Luz.soltar(w, p, {"tex": "burbuja", "tapa": 0.8, "n": int(18 * q), "vida": 1.7, "r": 0.6 * f, "abre": 180.0, "vel": [0.4, 2.2], "freno": 2.4, "grav": Vector3(0, 0.6, 0),
			"tam": [0.08, 0.26], "curva": "brilla", "color": Luz.BURBUJA})
	Luz.onda(w, piso, 0.6, 2.7 * f, 0.70, Color(0.30, 0.72, 1.0, 0.55))
	if calidad < 2:
		Luz.relampago(w, p, CELESTE, 1.8, 5.5, 0.30)


# ------------------------------------------------------------------ uppercut de fuego

func _fuego(delta: float) -> void:
	if _t < 0.35:
		_mirar_jugador()
	if _pasa(0.01):
		Luz.marca(_mundo(), _en_suelo(_delante(0.35, 0.0)), FUEGO_RADIO * grande, 1.10 / lento, AVISO, "anillo", 1.6)
	if _pasa(FUEGO_RASPA):
		_a_ritmo(0.60)
		_sonar("cangrejo_fuego_carga")
		_en_la_mano()
		if _calidad < 3:
			_chorros.append(Luz.soltar_en(_mano, Vector3.DOWN * 0.10 * grande, {"tex": "trazo", "larga": 4.5, "n": _n(60), "vida": 0.42, "dura": 0.52, "r": 0.05 * grande,
					"dir": _frente() * 0.85 + Vector3.UP * 0.55, "abre": 36.0, "vel": [2.6 * grande, 7.0 * grande], "freno": 0.8, "grav": Vector3(0, -9, 0), "tam": [0.05 * grande, 0.11 * grande], "color": Luz.CHISPA}))
		Luz.franja(_mundo(), _en_suelo(_guante("I")), _en_suelo(_guante("I") - _frente() * 0.55 * talla), 0.17 * grande, 1.6, Color(1.0, 0.40, 0.08, 0.9))
	if _pasa(FUEGO_PRENDE):
		_poner_fulgor()
		_tono = [BRASA, Color(1.0, 0.80, 0.42, 1.0)]
		if _mano != null:
			_chorros.append(Luz.soltar_en(_mano, Vector3.ZERO, {"tex": "fogata", "tapa": 0.55, "n": _n(34), "vida": 0.42, "dura": 1.45, "r": 0.15 * grande, "abre": 26.0, "vel": [0.5 * grande, 1.6 * grande],
					"grav": Vector3(0, 1.8, 0), "tam": [0.34 * grande, 0.78 * grande], "curva": "llama", "color": Luz.FUEGO}))
	if _pasa(0.64):
		_a_ritmo(1.0)
	_brilla = clampf((_t - FUEGO_PRENDE) / 0.25, 0.0, 1.0) * (1.0 - smoothstep(FUEGO_ARRIBA + 0.05, FUEGO_ARRIBA + 0.40, _t))
	if _pasa(FUEGO_PEGA - 0.03):
		_explota_fuego()
	if _pasa(FUEGO_PEGA):
		var j := _jugador()
		var c := _delante(0.35, 0.0)
		if j != null and _plano(j.global_position - c).length() <= FUEGO_RADIO * grande and absf(j.global_position.y - m.global_position.y) < 2.4:
			_punetazo_visual(j.global_position + Vector3.UP * 1.1, 1.5)
			_son("fuego_pega", j.global_position + Vector3.UP, 0.0)
			if _danar(1.8, "derribado", 0.8):
				_sacudir(0.16, 0.28)
				var e := Estados.de(j)
				if e != null and j.get("ko") != true:
					e.aplicar("quemado", 2.5, float(m.datos["ataque"]) * 0.4, m.global_position, m)
	if _pasa(FUEGO_ARRIBA):
		for c in _cintas:
			c[0].sigue = false
		_cintas.clear()
		_espiras.clear()
	if _pasa(FUEGO_CAE):
		_polvo(m.global_position, 14, 0.3, 2.2)
		_sonar("cangrejo_cae", -2.0)


func _explota_fuego() -> void:
	var w := _mundo()
	var p := _en_suelo(m.global_position)
	_sonar("cangrejo_fuego_sube", 0.0, 1.0, 40.0)
	Luz.onda(w, p, 0.3, 2.0 * grande, 0.40, Color(1.0, 0.46, 0.10, 0.95))
	_polvo(m.global_position, 14, 0.4, 3.2)
	Luz.soltar(w, p, {"tex": "fogata", "tapa": 0.55, "n": _n(44), "vida": 0.60, "forma": "anillo", "r": 0.42 * talla, "afuera": true, "alza": 0.55, "abre": 14.0, "vel": [2.0 * grande, 5.0 * grande], "freno": 5.0,
			"tam": [0.55 * grande, 1.15 * grande], "curva": "llama", "color": Luz.FUEGO})
	_chorros.append(Luz.soltar(w, p, {"tex": "fogata", "tapa": 0.55, "n": _n(70), "vida": 0.62, "dura": 0.45, "forma": "anillo", "r": 0.48 * talla, "abre": 9.0, "vel": [2.2 * grande, 5.4 * grande],
			"tam": [0.55 * grande, 1.15 * grande], "curva": "llama", "color": Luz.FUEGO}))
	_cinta("GuanteI", 0.30, 0.26, Color(1.0, 0.44, 0.08, 0.95))
	Luz.mancha(w, p - Vector3.UP * 0.02, 0.90 * grande, 3.6, Color(0.14, 0.09, 0.08, 0.46))
	_espira_y = INF
	_espira_giro = modelo.rotation.y
	for k in 2:
		var n := Node3D.new()
		w.add_child(n)
		n.global_position = p
		_espiras.append(n)
		Kit.animado(n, p, 1.6).al_final = n.queue_free.unbind(1)
		_chorros.append(Luz.soltar_en(n, Vector3.ZERO, {"tex": "fogata", "tapa": 0.55, "n": _n(44), "vida": 0.55, "dura": 0.46, "r": 0.09 * grande, "abre": 40.0, "vel": [0.1, 0.8],
				"grav": Vector3(0, 0.6, 0), "tam": [0.42 * grande, 0.86 * grande], "curva": "llama", "color": Luz.FUEGO}))
		var c := Luz.cinta(w, true, 0.40, 0.24, Color(1, 1, 1, 0.95))
		c.material_override.set_shader_parameter("escala", 2.2)
		c.material_override.set_shader_parameter("viva", 1.0)
		_cintas.append([c, n])
	if _calidad < 3:
		Luz.soltar(w, p + Vector3.UP * 0.3, {"tex": "chispa", "n": _n(40), "vida": 1.3, "r": 0.5 * grande, "abre": 45.0, "vel": [2.0 * grande, 6.5 * grande], "freno": 1.6, "grav": Vector3(0, -3, 0),
				"tam": [0.07 * grande, 0.16 * grande], "curva": "brilla", "color": Luz.ORO})
	if _calidad < 2:
		Luz.relampago(w, p + Vector3.UP * 0.8 * talla, BRASA, 2.2, 6.0 * grande, 0.8)
	_sacudir(0.07, 0.18)


## Dos brazos de fuego que suben girando alrededor de él. Dan casi una vuelta en cada cuadro: la cinta lleva puntos intermedios.
func _espirales(delta: float) -> void:
	if _espiras.is_empty() or _t < FUEGO_PEGA - 0.05:
		return
	var y := _h("Cuerpo").origin.y - 0.38 * talla
	if _espira_y == INF:
		_espira_y = y
	var pasos := 6
	for k in _espiras.size():
		var n := _espiras[k]
		if not is_instance_valid(n):
			continue
		for i in range(1, pasos + 1):
			var h := float(i) / pasos
			var u := clampf((lerpf(_t0, _t, h) - FUEGO_PEGA) / 0.50, 0.0, 1.0)
			var a := TAU * 2.2 * (1.0 - pow(1.0 - u, 1.7)) + PI * k + _espira_giro
			var p := Vector3(m.global_position.x, lerpf(_espira_y, y, h) + 0.40 * talla * u, m.global_position.z) + Vector3(sin(a), 0, cos(a)) * (0.80 - 0.26 * u) * float(m._escala)
			for c in _cintas:
				if c[1] is Node3D and c[1] == n and is_instance_valid(c[0]):
					c[0].agregar(p - Vector3.UP * 0.10 * talla, p + Vector3.UP * (0.46 - 0.16 * u) * talla, delta * (1.0 - h))
			n.global_position = p
	_espira_y = y


# ------------------------------------------------------------------ luces que siguen a los guantes

func _en_la_mano() -> void:
	_mano = Node3D.new()
	_mundo().add_child(_mano)
	_mano.global_position = _guante("I")


func _poner_fulgor() -> void:
	_fulgor = Fulgor.new()
	_fulgor.g = grande
	_mundo().add_child(_fulgor)


func _mira_camara(p: Vector3) -> Vector3:
	var cam := get_viewport().get_camera_3d()
	return (cam.global_position - p).normalized() if cam != null else Vector3.BACK


func _cinta(hueso: String, segundos: float, grosor: float, c: Color) -> void:
	if _calidad < 3:
		_cintas.append([Luz.cinta(_mundo(), false, segundos, grosor * grande, c), hueso])


## Lo que va pegado a los guantes se pone en su lugar cuando los huesos ya se movieron: el puño va tan rápido que, si no, queda atrás.
func _animar(delta: float) -> void:
	super(delta)
	if _que != ACCION:
		return
	var g := _guante("I")
	if _mano != null and is_instance_valid(_mano):
		_mano.global_position = g
	if _fulgor != null and is_instance_valid(_fulgor):
		_fulgor.poner(g, _brilla, _tono[0], _tono[1])
	for c in _cintas:
		if c[1] is String and is_instance_valid(c[0]):
			c[0].agregar(_h(c[1]) * PUNO)
	if _nombre == "perla":
		_entre_guantes()
	elif _nombre == "fuego":
		_espirales(delta)
		sube = maxf(0.0, _h("Cuerpo").origin.y - m.global_position.y - esq.get_bone_global_rest(esq.find_bone("Cuerpo")).origin.y * esq.global_basis.y.length())


## Dónde junta la perla: entre los dos guantes.
func _entre() -> Vector3:
	return (_guante("I") + _guante("D")) * 0.5


## La perla crece entre los dos guantes, y al empujarla sale de ahí hacia adelante.
func _entre_guantes() -> void:
	if _perla == null or not is_instance_valid(_perla) or _perla.vuela:
		return
	_perla.tam = 0.12 + 0.88 * clampf((_t - PERLA_JUNTA) / (1.06 - PERLA_JUNTA), 0.0, 1.0)
	var p := _entre()
	if _t > 1.08:
		p = p.lerp(_delante(1.15, 0.84 * float(m._escala)), pow(clampf((_t - 1.08) / (PERLA_SALE - 1.08), 0.0, 1.0), 1.6))
	_perla.global_position = p


## Resplandor que se pone por delante de un guante, hacia la cámara: así el cuero se ve caliente.
class Fulgor extends Node3D:
	const CAPAS := [["suave", 1.5, 0.40], ["suave", 0.80, 0.62], ["destello", 1.9, 0.55]]
	var g := 1.0
	var _q := []
	var _luz: OmniLight3D = null
	var _se_va := -1.0
	var _k := 0.0
	var _t := 0.0

	func _init() -> void:
		top_level = true
		for c in CAPAS:
			var mi := MeshInstance3D.new()
			mi.mesh = Luz.quad()
			mi.material_override = Luz._mat_plano(str(c[0]), Color(1, 1, 1, 0), true, 0.18)
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(mi)
			_q.append(mi)
		_luz = OmniLight3D.new()
		_luz.omni_range = 3.6 * g
		_luz.light_energy = 0.0
		add_child(_luz)

	func poner(p: Vector3, k: float, color: Color, nucleo: Color) -> void:
		var cam := get_viewport().get_camera_3d()
		global_position = p + ((cam.global_position - p).normalized() * 0.30 * g if cam != null else Vector3.ZERO)
		_k = k
		for i in CAPAS.size():
			var c: Array = CAPAS[i]
			_q[i].scale = Vector3.ONE * float(c[1]) * g * (0.35 + 0.65 * minf(1.3, k))
			var tono := color if i == 0 else nucleo
			(_q[i].material_override as ShaderMaterial).set_shader_parameter("color", Color(tono, float(c[2]) * clampf(k, 0.0, 1.25)))
		_luz.light_color = color
		_luz.light_energy = 1.2 * k

	func apagar() -> void:
		_se_va = 0.16

	func _process(dt: float) -> void:
		_t += dt
		if _se_va < 0.0:
			return
		_se_va -= dt
		var f := maxf(0.0, _se_va / 0.16)
		for i in _q.size():
			_q[i].scale = Vector3.ONE * float(CAPAS[i][1]) * g * f * 0.8 + Vector3.ONE * 0.001
		_luz.light_energy = 1.2 * _k * f
		if _se_va <= 0.0:
			queue_free()


## La franja del piso por donde va a pasar el arpón. Mientras apunta late; cuando queda fija se pone roja.
class Carril extends Node3D:
	var _m: ShaderMaterial = null
	var _mi := MeshInstance3D.new()
	var _t := 0.0
	var _se_va := -1.0
	var _color := Color(1, 1, 1, 0)

	func _init() -> void:
		top_level = true
		_m = Luz._mat_plano("carril", _color, false, 0.75)
		_mi.mesh = Luz._piso()
		_mi.material_override = _m
		_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(_mi)

	func poner(desde: Vector3, dir: Vector3, largo: float, ancho: float, sale: float, f: float, fijo: bool) -> void:
		var l := largo * minf(1.0, 0.35 + f * 1.6)
		global_position = desde + dir * (sale + l * 0.5)
		rotation.y = atan2(dir.x, dir.z)
		_mi.scale = Vector3(ancho, 1.0, l * 0.5)
		_color = Color(1.0, 0.16, 0.05) if fijo else Color(1.0, 0.60, 0.14)
		_color.a = 1.0 if fijo else (0.55 + 0.30 * f) * (0.80 + 0.20 * sin(_t * 15.0))
		_m.set_shader_parameter("color", _color)

	func irse() -> void:
		_se_va = 0.18

	func _process(dt: float) -> void:
		_t += dt
		if _se_va < 0.0:
			return
		_se_va -= dt
		_m.set_shader_parameter("color", Color(_color, _color.a * maxf(0.0, _se_va / 0.18)))
		if _se_va <= 0.0:
			queue_free()


## El gancho hecho lanza: vuela derecho pegado al relieve, atraviesa al jugador y se deshace al final o contra una pared.
class Arpon extends Node3D:
	var duena: WeakRef = null
	var dir := Vector3.FORWARD
	var vel := 17.0
	var queda := 9.0
	var alto := 0.92                                       # a cuánto del piso vuela
	var g := 1.0                                           # cuántas veces más grande
	var calidad := 0
	var malla: Mesh = null
	var pego := false
	var _t := 0.0
	var _hecho := 0.0
	var _mi: MeshInstance3D = null
	var _hilos := []
	var _luz: OmniLight3D = null

	func _ready() -> void:
		var esc := load("res://juego3d/combate/cangrejo_boxeador.gd")
		_mi = esc._pieza(malla)
		_mi.scale = Vector3.ONE * 0.4
		add_child(_mi)
		for q in [["suave", 1.35, 0.42, Color(1.0, 0.50, 0.12)], ["destello", 1.7, 0.75, Color(1.0, 0.84, 0.48)]]:
			var mi := MeshInstance3D.new()
			mi.mesh = Luz.quad()
			mi.material_override = Luz._mat_plano(str(q[0]), Color(q[3], float(q[2])), true, 0.2)
			mi.scale = Vector3.ONE * float(q[1]) * g
			mi.position.z = (0.1 if q[0] == "suave" else 0.95) * g
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(mi)
		_hilos = [[Luz.cinta(get_parent(), false, 0.26, 0.17 * g, Color(1.0, 0.62, 0.20, 0.95)), 0.0, 0.0]]
		if calidad < 3:
			for k in 2:
				_hilos.append([Luz.cinta(get_parent(), false, 0.20, 0.055 * g, Color(1.0, 0.80, 0.42, 0.9)), 0.26 * g, PI * k])
			Luz.soltar_en(self, Vector3(0, 0, -0.4 * g), {"tex": "trazo", "larga": 3.5, "n": 34 if calidad < 2 else 16, "vida": 0.40, "dura": 0.7, "r": 0.14 * g, "abre": 180.0,
					"vel": [0.5, 2.4 * g], "grav": Vector3(0, -3, 0), "tam": [0.05 * g, 0.11 * g], "color": Luz.CHISPA})
		if calidad < 2:
			_luz = OmniLight3D.new()
			_luz.light_color = Color(1.0, 0.66, 0.26)
			_luz.light_energy = 1.2
			_luz.omni_range = 4.5 * g
			add_child(_luz)

	func _process(dt: float) -> void:
		_t += dt
		_mi.scale = Vector3.ONE * lerpf(0.4, 1.0, minf(1.0, _t / 0.05)) * g
		_mi.rotation.z += 26.0 * dt
		var paso := minf(vel * dt, queda)
		var a := global_position
		var b := a + dir * paso
		var o = duena.get_ref() if duena != null else null
		var choca := false
		if o != null and is_instance_valid(o) and o.is_inside_tree():
			var piso: float = o._suelo(b)
			choca = piso > b.y - 0.15
			b.y = lerpf(b.y, piso + alto, clampf(9.0 * dt, 0.0, 1.0)) if absf(piso + alto - b.y) < 1.4 else b.y
			o._arpon_paso(self, a - dir * 0.3, b + dir * 1.05 * g)
		else:
			pego = true
		global_position = b
		for h in _hilos:
			if is_instance_valid(h[0]):
				var gira: float = _t * 40.0 + float(h[2])
				h[0].agregar(b - dir * 0.35 * g + (Vector3.UP * cos(gira) + dir.cross(Vector3.UP).normalized() * sin(gira)) * float(h[1]))
		_hecho += paso
		if _hecho > 0.85 and calidad < 3:                  # deja aros de aire y levanta polvo
			_hecho = 0.0
			Luz.aro(get_parent(), b, dir, 0.16 * g, 0.80 * g, 0.30, Color(1.0, 0.78, 0.40, 0.75))
			if o != null and is_instance_valid(o) and calidad < 2:
				Luz.soltar(get_parent(), Vector3(b.x, o._suelo(b) + 0.08, b.z), {"tex": "humo", "tapa": 1.0, "n": 5, "vida": 0.7, "r": 0.15 * g, "abre": 70.0, "vel": [0.7, 2.0 * g], "freno": 2.6,
						"tam": [0.30 * g, 0.70 * g], "curva": "crece", "color": ARENA})
		queda -= paso
		if queda <= 0.001 or choca:
			var esc := load("res://juego3d/combate/cangrejo_boxeador.gd")
			esc._reventon(get_parent(), b + dir * (0.6 if choca else 0.2), (0.7 if choca else 0.45) * g, calidad)
			for h in _hilos:
				if is_instance_valid(h[0]):
					h[0].sigue = false
			queue_free()

	func _exit_tree() -> void:
		for h in _hilos:
			if is_instance_valid(h[0]):
				h[0].sigue = false


## La perla de marea: primero crece entre los guantes; cuando la empuja vuela hasta donde quedó marcado (o hasta chocar con alguien).
class Perla extends Node3D:
	var duena: WeakRef = null
	var calidad := 0
	var malla: Mesh = null
	var agua: Mesh = null
	var g := 1.0                                           # cuántas veces más grande
	var tam := 0.1
	var vuela := false
	var _hasta := Vector3.ZERO
	var _falta := 0.0
	var _dir := Vector3.FORWARD
	var _t := 0.0
	var _hecho := 0.0
	var _bola: MeshInstance3D = null
	var _vueltas: MeshInstance3D = null
	var _halos := []
	var _hilos := []
	var _luz: OmniLight3D = null
	var _junta = null

	func _ready() -> void:
		var esc := load("res://juego3d/combate/cangrejo_boxeador.gd")
		_bola = esc._pieza(malla)
		_vueltas = esc._pieza(agua)
		add_child(_bola)
		add_child(_vueltas)
		for q in [["suave", 1.80, 0.55, Color(0.08, 0.50, 1.0)], ["anillo", 0.95, 0.75, Color(0.45, 0.90, 1.0)], ["suave", 0.55, 0.30, Color(0.78, 0.97, 1.0)], ["destello", 1.7, 0.45, Color(0.70, 0.95, 1.0)]]:
			var mi := MeshInstance3D.new()
			mi.mesh = Luz.quad()
			mi.material_override = Luz._mat_plano(str(q[0]), Color(q[3], float(q[2])), true, 0.22)
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(mi)
			_halos.append([mi, float(q[1])])
		if calidad < 2:
			_luz = OmniLight3D.new()
			_luz.light_color = CELESTE
			_luz.omni_range = 4.0 * g
			add_child(_luz)
		if calidad < 3:
			_junta = Luz.soltar_en(self, Vector3.ZERO, {"tex": "trazo", "larga": 5.0, "n": 44 if calidad < 2 else 20, "vida": 0.40, "dura": -1.0, "forma": "bola", "r": 1.15 * g, "afuera": true,
					"abre": 14.0, "vel": [-3.2 * g, -2.4 * g], "tam": [0.05 * g, 0.10 * g], "curva": "brilla", "color": Luz.LUZ_AGUA})

	func lanzar(hasta: Vector3) -> void:
		vuela = true
		_hasta = hasta
		var d := hasta - global_position
		d.y = 0.0
		_falta = maxf(0.05, d.length())
		_dir = d.normalized()
		_t = 0.0
		_hilos = []
		for k in 3 if calidad < 3 else 1:
			_hilos.append([Luz.cinta(get_parent(), false, 0.34, 0.12 * g, Color(0.32, 0.78, 1.0, 0.9)), TAU * k / 3.0])
		if _junta != null and is_instance_valid(_junta):
			_junta.apagar()
		var dura := _falta / PERLA_VEL
		var q := 1.0 if calidad < 2 else (0.55 if calidad == 2 else 0.3)
		for t in ["salpica", "salpica2"]:                  # el agua que va dejando atrás
			Luz.soltar_en(self, Vector3.ZERO, {"tex": t, "tapa": 1.0, "n": int(15 * q), "vida": 0.38, "dura": dura, "r": 0.16 * g, "dir": -_dir + Vector3.UP * 0.15, "abre": 35.0, "vel": [0.4, 1.8 * g],
					"freno": 2.0, "tam": [0.26 * g, 0.48 * g], "curva": "baja", "color": Luz.AGUA, "gira": 160.0})
		Luz.soltar_en(self, Vector3.ZERO, {"tex": "humo", "tapa": 0.6, "n": int(26 * q), "vida": 0.45, "dura": dura, "r": 0.14 * g, "dir": -_dir, "abre": 20.0, "vel": [0.2, 0.9],
				"tam": [0.40 * g, 0.72 * g], "curva": "baja", "color": Luz.LUZ_AGUA})
		Luz.soltar_en(self, Vector3.ZERO, {"tex": "gotita", "tapa": 1.0, "larga": 1.6, "n": int(40 * q), "vida": 0.60, "dura": dura, "forma": "bola", "r": 0.28 * g, "abre": 180.0, "vel": [0.5, 2.2 * g],
				"grav": Vector3(0, -7, 0), "tam": [0.05 * g, 0.12 * g], "curva": "brilla", "color": Luz.GOTA})
		if calidad < 2:
			Luz.soltar_en(self, Vector3.ZERO, {"tex": "burbuja", "tapa": 0.8, "n": 16, "vida": 1.0, "dura": dura, "forma": "bola", "r": 0.28 * g, "abre": 180.0, "vel": [0.2, 0.9],
					"grav": Vector3(0, 0.7, 0), "tam": [0.06 * g, 0.17 * g], "curva": "brilla", "color": Luz.BURBUJA})

	func apagar() -> void:
		if vuela:
			return
		if _junta != null and is_instance_valid(_junta):
			_junta.apagar()
		queue_free()

	func _process(dt: float) -> void:
		_t += dt
		_bola.rotate_object_local(Vector3(0.4, 1, 0.2).normalized(), 6.0 * dt)
		_vueltas.rotation = Vector3(0.25 * sin(_t * 3.0), _vueltas.rotation.y - 17.0 * dt, 0.25)
		var k := g * tam * (1.0 + 0.05 * sin(_t * 40.0))
		_bola.scale = Vector3.ONE * maxf(0.001, k * 0.85)
		_vueltas.scale = Vector3.ONE * maxf(0.001, k * 1.12)
		var cam := get_viewport().get_camera_3d()
		var delante := (cam.global_position - global_position).normalized() * 0.30 * k if cam != null else Vector3.ZERO      # por delante de la bola: así se ve encendida
		for h in _halos:
			h[0].scale = Vector3.ONE * maxf(0.001, float(h[1]) * k * 1.05)
			h[0].position = delante
		if _luz != null:
			_luz.light_energy = 1.3 * tam
		if not vuela:
			return
		tam = minf(1.4, tam + 0.9 * dt)
		var paso := minf(PERLA_VEL * dt, _falta)
		var a := global_position
		var b := a + _dir * paso
		var o = duena.get_ref() if duena != null else null
		var fin := false
		if o != null and is_instance_valid(o) and o.is_inside_tree():
			var piso: float = o._suelo(b)
			fin = piso > b.y - 0.1 or o._cruza(a, b + _dir * 0.2 * g, 0.55 * g)
			b.y = lerpf(b.y, piso + 0.84 * g, clampf(9.0 * dt, 0.0, 1.0)) if absf(piso + 0.84 * g - b.y) < 1.4 else b.y
		global_position = b
		_falta -= paso
		for h in _hilos:
			if is_instance_valid(h[0]):
				var gira: float = -_t * 22.0 + float(h[1])
				h[0].agregar(b - _dir * 0.1 * g + (Vector3.UP * cos(gira) + _dir.cross(Vector3.UP).normalized() * sin(gira)) * 0.30 * g * tam)
		_hecho += paso
		if _hecho > 0.75 and calidad < 3:
			_hecho = 0.0
			Luz.aro(get_parent(), b, _dir, 0.25 * g, 0.95 * g, 0.36, Color(0.50, 0.90, 1.0, 0.65))
		if _falta <= 0.001 or fin:
			var esc := load("res://juego3d/combate/cangrejo_boxeador.gd")
			esc._salpicon(get_parent(), b, g, calidad)
			if o != null and is_instance_valid(o):
				o._perla_revento(b - Vector3.UP * 0.84 * g)
			queue_free()

	func _exit_tree() -> void:
		for h in _hilos:
			if is_instance_valid(h[0]):
				h[0].sigue = false
