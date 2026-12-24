extends "res://juego3d/combate/cangrejo_boxeador.gd"
## Cangrejo gigante, el maestro del Cangrejo boxeador ("kit": "cangrejo_maestro"): vive en las Colinas del Paso Oeste, y hay uno en cada puerto,
## con sus alumnos. Pelea con el script de su alumno, al doble de tamaño y más lento. Lo que es solo suyo:
##   una mano     pelea con la derecha y deja la izquierda atrás. Con media vida se pone serio: la saca, pisa fuerte y usa las dos
##   pulgada      de cerca: te apoya el guante, cierra los ojos y con un empujón de nada te manda lejos (queda marcado dónde pega)
##   arpón        cuando va en serio tira tres, en abanico
##   desvía       si le pegan seguido lo para con una mano, bostezando
##   alumnos      si uno lo saluda lo mira con una ceja alzada y asiente. Cada tanto muestra un gancho en cámara lenta y todos lo practican
##   pierde       no lo noquean: se arrodilla y te reconoce
##   puertos      entre sus alumnos es tranquilo: solo pelea si le pegas
## Mismo nivel, vida, daño y experiencia que tuvo siempre el Cangrejo gigante. Los segundos son los de herramientas/cangrejo_maestro_clips.py;
## los sonidos, de cangrejo_maestro_sonido.py (y los de su alumno, más graves).

const SERIO := 0.5                                     # con esta parte de la vida saca la otra mano
const PULGADA_MARCA := 0.50
const PULGADA_PEGA := 1.25
const PULGADA_RADIO := 1.25
const SERIO_PISA := 1.32
const KI := Color(1.0, 0.80, 0.42, 1.0)
const KI_CLARO := Color(1.0, 0.96, 0.84, 1.0)
const LUZ_KI := [[0.0, Color(1.0, 0.94, 0.78, 0.0)], [0.2, Color(1.0, 0.90, 0.66, 1.0)], [1.0, Color(1.0, 0.62, 0.20, 0.0)]]
const AIRE := [[0.0, Color(0.92, 0.88, 0.80, 0.0)], [0.12, Color(0.92, 0.88, 0.80, 0.55)], [1.0, Color(0.94, 0.92, 0.88, 0.0)]]

## Sus golpes normales y sus acciones según con cuántas manos pelea.
const GOLPES_UNA := {
	"Palmazo": [0.245, 3.0, "maestro_palmazo"], "Gancho_una": [0.475, 2.4, "maestro_gancho"], "Uppercut_una": [0.555, 1.3, "maestro_uppercut"],
}
const GOLPES_DOS := {
	"Uno_dos": [0.465, 3.0, "cangrejo_unodos"], "Gancho": [0.435, 2.4, "cangrejo_gancho"], "Uppercut": [0.545, 1.8, "cangrejo_uppercut"],
}
const ACCIONES_UNA := {
	"contra": ["Contra_una", 0.95, 1.0, "cangrejo_contra"], "cubre": ["Para", 0.95, 1.6, "maestro_para"], "arpon": ["Arpon_una", 0.90, 2.45, ""],
	"perla": ["Perla_una", 0.90, 1.9, ""], "aparta": ["Retrocede_una", 2.4, 1.3, "cangrejo_aparta"],
}
const ACCIONES_DOS := {
	"contra": ["Contragolpe", 0.95, 1.0, "cangrejo_contra"], "cubre": ["Cubre", 0.90, 1.6, "cangrejo_cubre"], "arpon": ["Gancho_arpon", 0.90, 2.45, ""],
	"perla": ["Perla_de_marea", 0.90, 1.9, ""], "aparta": ["Retrocede", 2.4, 1.3, "cangrejo_aparta"],
}

var _serio := false                                    # ya usa las dos manos
var _golpe_en := Vector3.ZERO                          # dónde va a pegar la pulgada
var _alumno: WeakRef = null                            # a quién está mirando
var _prox_clase := 12.0
var _a_media := 0.0                                    # en las copias: segundos con media vida sin que avisen que se puso serio


func _init() -> void:
	super()
	talla = 2.0
	grande = 1.6
	lento = 0.90
	grave = 0.80
	vuela_a = 1.15
	espera_fija = 0.40
	porte_arpon = 1.38
	quiere_estar = 2.15
	v_camina = 0.98
	v_corre = 2.15
	desde_corre = 1.5
	pie_lado = 0.84
	pie_atras = 0.90
	ataques = {
		"pulgada": [0.0, 2.7, 11.0, 4.0, 1.0],
		"arpon": [4.2, 11.0, 9.0, 3.0, 1.0],
		"perla": [4.2, 10.0, 10.0, 3.0, 1.0],
		"fuego": [0.0, 2.6, 11.0, 4.0, SERIO],
		"combo": [0.0, 2.8, 8.0, 2.6, SERIO],
		"pendulo": [0.0, 2.7, 13.0, 1.6, SERIO],
		"aparta": [0.0, 2.7, 12.0, 2.0, 1.0],
	}
	gestos = {"Acaricia": [3.0, "maestro_acaricia"], "Lustra": [1.5, "maestro_lustra"], "Dormita": [1.3, "maestro_dormita"]}
	acciones = {
		"sorpresa": ["Te_vio", 1.35, 2.2, "maestro_te_vio"], "aparece": ["Sale", 1.15, 2.3, "maestro_sale"], "gana": ["Victoria", 1.0, 3.6, "maestro_victoria"],
		"burla": ["Burla", 1.0, 2.3, "maestro_burla"], "combo": ["Combo", 0.90, 2.0, "cangrejo_combo"], "pendulo": ["Pendulo", 0.95, 2.6, "cangrejo_pendulo"],
		"fuego": ["Uppercut_de_fuego", 0.90, 2.25, ""], "pulgada": ["Pulgada", 0.90, 1.9, ""], "serio": ["Se_pone_serio", 1.0, 2.6, "maestro_serio"],
	}
	con_efectos = ["Lustra", "Dormita", "Ensena", "Palmazo", "Gancho_una", "Uppercut_una", "Pulgada", "Contra_una", "Se_pone_serio", "Uno_dos", "Gancho", "Uppercut",
		"Combo", "Pendulo", "Contragolpe", "Impacto", "Impacto_fuerte", "Muerte", "Sale"]
	con_luces = ["arpon", "perla", "fuego", "pulgada"]
	voz = {"herido": ["maestro_herido_1", "maestro_herido_2", "maestro_herido_3"], "alerta": [""], "muere": ["maestro_muere"]}
	paso_sonido = "maestro_paso"
	r_muerte = 1.25
	cuanto_cae = 3.35
	_poner_manos(false)


func preparar(monstruo: Node3D, k: String) -> void:
	super(monstruo, k)
	alto = 1.3                                             # lo que mide su modelo, igual que su alumno; el doble se lo da "escala"
	_prox_clase = randf_range(6.0, 16.0)
	if _de_visita():                                       # en los puertos, entre sus alumnos, no busca pelea: pelea si le pegas
		m.datos = m.datos.duplicate()
		m.datos["agresivo"] = false


## ¿Está en una zona donde solo hay uno suelto? ("visita" en monstruos.json)
func _de_visita() -> bool:
	var w = m.mundo
	if w == null or not w.has_method("zona_en") or not (w.get("zonas") is Array):
		return false
	var z: int = w.zona_en(w.celda_de(m.global_position))
	return z >= 0 and z < w.zonas.size() and str(w.zonas[z].get("id", "")) in (m.datos.get("visita", []) as Array)


func _poner_manos(dos: bool) -> void:
	_serio = dos
	golpes = GOLPES_DOS if dos else GOLPES_UNA
	acciones.merge(ACCIONES_DOS if dos else ACCIONES_UNA, true)
	clip_lado = "Lateral" if dos else "Lateral_una"
	clip_atras = "Retrocede" if dos else "Retrocede_una"
	corre_con = "Correr_serio" if dos else "Correr"
	v_corre = 2.68 if dos else 2.15
	espera_pelea = ["Guardia" if dos else "Guardia_una", 1.0]
	arpones = [0.0, -0.52, 0.52] if dos else [0.0]
	_espera_de["pulgada"] = INF if dos else 0.0            # eso es de cuando pelea tranquilo


func _sonar(nombre: String, db := 0.0, tono := 1.0, hasta := 26.0) -> void:
	super(nombre, db, tono * (grave if nombre.begins_with("cangrejo_") else 1.0), hasta)


## Con una mano, la perla flota delante de la palma.
func _entre() -> Vector3:
	return super() if _serio else _h("GuanteI") * Vector3(0, 0.40, 0)


func golpe_visual(objetivo: Vector3) -> void:
	_punetazo_visual(objetivo + Vector3.UP * 0.95, 1.35)


func al_recibir(danio: int, de_bot: bool) -> int:
	if _nombre == "serio" and _t < 2.2:                    # mientras se pone serio no se inmuta
		return maxi(1, int(danio * 0.3))
	return super(danio, de_bot)


# ------------------------------------------------------------------ cada cuadro

func _vivir(delta: float) -> void:
	super(delta)
	if _muerto >= 0.0:
		var t := _muerto * r_muerte
		if t >= 2.02 and t - delta * r_muerte < 2.02:
			_dice("Bien hecho.", false, 1.3, 0.80)               # de rodillas, y ya sin nombre ni barra
		return
	var f := float(m.vida) / maxf(1.0, float(m.vida_max))
	if _serio and f > SERIO + 0.1 and m._estado != "caza":
		_poner_manos(false)
	elif not _serio and f <= SERIO and m._estado == "caza":
		if m.replica:                                      # la escena la hacen todos cuando avisa el que lo maneja (_paso "serio")
			_a_media += delta
			if _a_media > 6.0 and _nombre != "serio":
				_poner_manos(true)
		elif _que < GOLPE and float(m._t_telegr) < 0.0 and m.puede_mover_estados and m.puede_atacar_estados and not _estatua:
			_hacer("serio", 0.12)
	_con_los_alumnos(delta)


## Con cuántas manos pelea: de eso depende qué animación usa cada ataque.
func _puntos_de(_accion: String) -> Array:
	return [1.0 if _serio else 0.0]


func _visto(accion: String, puntos: Array) -> void:
	super(accion, puntos)
	_a_media = 0.0
	if not puntos.is_empty() and (float(puntos[0]) > 0.5) != _serio:
		_poner_manos(not _serio)


func _paso(accion: String, delta: float) -> void:
	match accion:
		"pulgada":
			_pulgada()
		"serio":
			_ponerse_serio()
		_:
			super(accion, delta)


# ------------------------------------------------------------------ el golpe de una pulgada

func _pulgada() -> void:
	if _t < PULGADA_MARCA:
		_mirar_jugador()
	if _pasa(0.01):
		_sonar("maestro_pulgada_carga")
	if _pasa(PULGADA_MARCA):                               # el guante ya está donde va a pegar: de acá en adelante hay que salirse
		_a_ritmo(0.80)                                     # con tiempo para salir del círculo
		_golpe_en = _en_suelo(_delante(1.12, 0.0))
		Luz.marca(_mundo(), _golpe_en, PULGADA_RADIO, (PULGADA_PEGA - PULGADA_MARCA) / _ritmo + 0.05, AVISO, "anillo", 1.6)
		_poner_fulgor()
		_tono = [KI, KI_CLARO]
		_en_la_mano()
		if _calidad < 3:
			_chorros.append(Luz.soltar_en(_mano, Vector3.ZERO, {"tex": "trazo", "larga": 5.0, "n": _n(44), "vida": 0.40, "dura": 0.72, "forma": "bola", "r": 1.9, "afuera": true, "abre": 4.0,
					"vel": [-5.2, -4.0], "tam": [0.06, 0.13], "curva": "brilla", "color": LUZ_KI}))
			_chorros.append(Luz.soltar(_mundo(), _en_suelo(m.global_position), {"tex": "humo", "tapa": 0.7, "n": _n(12), "vida": 0.9, "dura": 0.7, "forma": "anillo", "r": 1.5, "afuera": true, "abre": 10.0,
					"vel": [-1.6, -0.9], "tam": [0.35, 0.8], "curva": "crece", "color": AIRE}))
	if _t >= PULGADA_MARCA and _t < PULGADA_PEGA:
		_brilla = 0.12 + 0.80 * clampf((_t - PULGADA_MARCA) / (PULGADA_PEGA - PULGADA_MARCA), 0.0, 1.0)
	elif _fulgor != null:
		_brilla = maxf(0.0, 1.15 - (_t - PULGADA_PEGA) / 0.30)
		if _t > PULGADA_PEGA + 0.36:
			_fulgor.apagar()
			_fulgor = null
	if _pasa(PULGADA_PEGA):
		_a_ritmo(1.0)
		_empujon()


func _empujon() -> void:
	var w := _mundo()
	var d := _frente()
	var p := _guante("I") + d * 0.45
	_sonar("maestro_pulgada", 0.0, 1.0, 40.0)
	Luz.destello(w, p, 4.2, 0.16, Color(1.0, 0.97, 0.88, 1.0))
	Luz.aro(w, p, d, 0.25, 2.1, 0.30, Color(1.0, 0.95, 0.82, 0.95))
	Luz.aro(w, p + d * 0.9, d, 0.35, 3.0, 0.42, Color(1.0, 0.86, 0.56, 0.75))
	Luz.onda(w, _golpe_en, 0.3, 2.7, 0.42, Color(1.0, 0.84, 0.52, 0.9))
	_polvo(m.global_position, 12, 0.3, 1.5)
	Luz.soltar(w, _golpe_en + Vector3.UP * 0.2, {"tex": "humo", "tapa": 1.0, "n": _n(26), "vida": 0.85, "r": 0.4, "dir": d + Vector3.UP * 0.12, "abre": 26.0, "vel": [4.0, 12.0], "freno": 7.0,
			"tam": [0.55, 1.3], "curva": "crece", "color": ARENA})      # la arena sale barrida para adelante
	if _calidad < 3:
		Luz.soltar(w, p, {"tex": "trazo", "larga": 6.0, "n": _n(34), "vida": 0.30, "r": 0.35, "dir": d, "abre": 20.0, "vel": [9.0, 22.0], "freno": 6.0, "tam": [0.08, 0.17], "color": LUZ_KI})
	if _calidad < 2:
		Luz.relampago(w, p, KI, 2.0, 7.0, 0.22)
	_sacudir(0.14, 0.26)
	var j := _jugador()
	if j == null or _plano(j.global_position - _golpe_en).length() > PULGADA_RADIO or absf(j.global_position.y - m.global_position.y) > 2.4:
		return
	_punetazo_visual(j.global_position + Vector3.UP * 0.95, 1.6)
	if _danar(1.7, "empujado", 0.5, 5.0):
		_pego = true
		_sacudir(0.20, 0.32)


# ------------------------------------------------------------------ se pone serio

func _ponerse_serio() -> void:
	if _t > 1.1:
		_mirar_jugador()
	if _pasa(0.70):
		_dice("Bueno...", false, 0.5)
	if not _pasa(SERIO_PISA):
		return
	_poner_manos(true)
	var w := _mundo()
	var p := _en_suelo(m.global_position)
	_dice("¡Ahora en serio!", true, 1.6)
	Luz.onda(w, p, 0.4, 4.2, 0.50, Color(1.0, 0.72, 0.34, 0.95))
	Luz.onda(w, p, 0.3, 2.6, 0.34, Color(1.0, 0.92, 0.70, 0.9))
	_polvo(m.global_position, 22, 0.4, 3.0)
	if _calidad < 3:
		Luz.soltar(w, p, {"tex": "trazo", "larga": 5.0, "n": _n(40), "vida": 0.55, "dura": 0.5, "forma": "anillo", "r": 1.1, "abre": 8.0, "vel": [3.0, 8.0], "freno": 2.0, "tam": [0.07, 0.15],
				"curva": "brilla", "color": LUZ_KI})
	if _calidad < 2:
		Luz.relampago(w, p + Vector3.UP * 1.5, KI, 1.8, 7.0, 0.35)
	_sacudir(0.16, 0.40)
	var j := _jugador()
	if j == null or m.replica or _plano(j.global_position - m.global_position).length() > 3.4:
		return
	var e := Estados.de(j)                                 # el pisotón te corre para atrás, sin daño
	if e != null:
		e.aplicar("empujado", 0.35, 2.2, m.global_position, m)


# ------------------------------------------------------------------ con sus alumnos

## A él no lo saluda nadie: es él el que recibe.
func _con_el_maestro(_delta: float) -> void:
	pass


## ¿Está como para que lo saluden? (tranquilo, y no mirando ya a otro)
func recibe() -> bool:
	return m._estado == "paseo" and _muerto < 0.0 and not _estatua and (_que == NADA or (_que == GESTO and _clip != "Mira" and _clip != "Ensena"))


func _su_alumno() -> Node3D:
	var a := _alumno.get_ref() as Node3D if _alumno != null else null
	return a if a != null and is_instance_valid(a) and a.is_inside_tree() else null


## Uno de sus alumnos acaba de saludarlo: lo mira.
func lo_saludan(quien: Node3D) -> void:
	if not recibe():
		return
	_alumno = weakref(quien)
	_atiende("Mira", "maestro_mira")


func _atiende(clip: String, sonido: String) -> void:
	_una_vez(clip, GESTO, 0.20, 1.0)
	_sonar(sonido, 0.0, 1.0, 18.0)
	_descanso = randf_range(5.0, 10.0)
	if not m.replica:
		m._espera = maxf(float(m._espera), _fin + 1.0)


func _con_los_alumnos(delta: float) -> void:
	_prox_clase -= delta
	var a := _su_alumno()
	if _que == GESTO and _clip in ["Mira", "Ensena"]:
		if a != null:
			_volverse(a.m.global_position, 0.42 if _clip == "Mira" else 0.0, delta)
		if _clip == "Mira":
			if _pasa(0.80):
				_dice("...", false, 1.1)
			if _pasa(3.15):
				_dice("Mmm.", false, 1.1)
			return
		if _pasa(2.55):
			_dice("Así.", false, 1.3)
		if _pasa(3.20):
			var primero := true
			for q in _clase():
				q.practica(self, primero)
				primero = false
		return
	if _prox_clase > 0.0 or not _tranquilo() or not _se_ve or _v > 0.3:
		return
	var clase := _clase()
	if clase.is_empty():
		_prox_clase = 3.0
		return
	_prox_clase = randf_range(26.0, 45.0)
	_alumno = weakref(clase[0])
	_atiende("Ensena", "maestro_ensena")


## Los alumnos que tiene cerca y están tranquilos, del más cercano al más lejano.
func _clase() -> Array:
	var r := []
	for q in get_tree().get_nodes_in_group("cangrejo_alumno"):
		var d: float = _plano(q.m.global_position - m.global_position).length()
		if d < VE_AL_MAESTRO and q._tranquilo():
			r.append([d, q])
	r.sort_custom(func(x: Array, y: Array) -> bool: return float(x[0]) < float(y[0]))
	return r.map(func(x: Array): return x[1])


## Se da vuelta de a poco, como quien no tiene apuro, hasta quedar a menos de `margen` radianes: lo que falta lo ponen los ojos.
func _volverse(p: Vector3, margen: float, delta: float) -> void:
	var d := _plano(p - m.global_position)
	if d.length() < 0.1:
		return
	var falta := wrapf(atan2(d.x, d.z) - modelo.rotation.y, -PI, PI)
	if absf(falta) > margen:
		modelo.rotation.y += signf(falta) * minf(absf(falta) - margen, 2.0 * delta)
		m._angulo = modelo.rotation.y


func _que_mira() -> Vector3:
	if _que == GESTO and _clip in ["Mira", "Ensena"]:
		var a := _su_alumno()
		return a.m.global_position if a != null else Vector3.INF
	return super()
