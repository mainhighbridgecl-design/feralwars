extends "res://juego3d/combate/criatura_comun.gd"
## Escorpiona sobreprotectora ("kit": "escorpion" en monstruos.json): Doña Ponzoña, mamá de siete, que le puso un corcho a su propio aguijón para
## que los niños no se pinchen. Lo común a todas las criaturas está en criatura_comun.gd; lo suyo:
##   tranquila      pasea con los siete a cuestas, los cuenta (siempre le falta Siete, que está en su moño), teje, les limpia la cara, les canta
##   te ve          se saca el corcho, ¡pop!, y pelea sin él. Cuando se le pasa, pasa revista y lo vuelve a poner
##   golpe normal   pinza de un lado o del otro, picada o tenaza. Mismo daño que el escorpión de antes
##   físicos        pinzazos · aguijonazos · agarra y pican · la chancla · estampida · coletazo · ¡Lánzame, mamá! · por abajo
##   mágicos        lluvia de veneno · canción de cuna · brillo de luna · ovillo gigante · punto cruz · ¡Todos adentro! · siete colas · hasta tres
##   rabieta        una sola vez, con menos de la mitad de la vida: «¿¡Y SIETE!?», tres ondas cada vez más grandes
## Todo lo que pega se avisa en el piso con tiempo de salir caminando y cada especial va en lugar de golpes normales
## (pruebas/escorpiona_sobreprotectora.tscn lo mide). Los segundos y los lugares son los de las animaciones (herramientas/escorpiona_ataques.py), en
## bloques: _en() los pasa al mundo. Los sonidos salen de escorpiona_sonido.py --juego, en esos mismos segundos.
##
## LOS QUE ATRAPAN AL JUGADOR están en ENCIERROS, para ajustarlos en un solo lugar. Cuentan como un aturdido corto, se avisan con una marca, lo
## sueltan solos y entre uno y otro pasan ENTRE_ENCIERROS segundos, aunque haya varias escorpionas.

const Globo := preload("res://juego3d/combate/globo_texto.gd")

## ataque: [estado que le pone al jugador, segundos]. "aturdido" = ni camina ni ataca · "enredado" = no camina, pero ataca · 0 segundos = pega
## y no lo atrapa. Las animaciones están hechas para estos segundos: con menos, lo suelta antes.
const ENCIERROS := {"agarra": ["aturdido", 1.0], "cuna": ["aturdido", 1.0]}
const ENTRE_ENCIERROS := 12.0

const ROJO := Color(1.0, 0.24, 0.18, 0.95)
const VENENO := Color(0.62, 1.0, 0.24)
const LUNA := Color(0.42, 0.93, 1.0)
const POLVO := [[0.0, Color(0.78, 0.70, 0.60, 0.0)], [0.12, Color(0.82, 0.74, 0.64, 0.6)], [1.0, Color(0.88, 0.82, 0.74, 0.0)]]
const VIAJA := ["estampida", "abajo"]                  # en estos el monstruo de verdad va y vuelve con su cuerpo
const SIN_EFECTOS := ["Idle", "Guardia", "Caminar", "Correr", "Burla"]

## ataque: [segundo en que deja de apuntar, a cuánto delante suyo cae, cuánto se puede acercar o alejar (mínimo, máximo), entre qué segundos lo hace,
## y qué se mueve: "cuerpo" = va ella, "suelo" = va solo lo que cae (ella se queda en su lugar)]
const PLAN := {
	"pinzazos": [0.18, 1.55, -0.4, 1.2, 0.18, 0.40, "cuerpo"],
	"aguijonazos": [0.22, 1.66, -0.6, 1.4, 0.22, 0.53, "cuerpo"],
	"agarra": [0.14, 1.70, -0.6, 1.0, 0.16, 0.66, "cuerpo"],
	"chancla": [0.28, 1.75, 0.0, 0.0, 0.0, 0.0, ""],
	"estampida": [0.38, 2.45, -0.8, 2.0, 0.76, 1.24, "cuerpo"],
	"coletazo": [0.12, 1.20, 0.0, 0.0, 0.0, 0.0, ""],
	"lanzame": [0.75, 1.75, -0.9, 2.9, 0.80, 0.98, "suelo"],
	"abajo": [1.05, 1.75, -0.9, 2.6, 1.05, 1.42, "cuerpo"],
	"lluvia": [0.60, 1.75, -0.9, 2.7, 0.60, 0.90, "suelo"],
	"cuna": [0.40, 1.75, -0.9, 2.5, 0.40, 0.85, "suelo"],
	"brillo": [0.62, 1.75, 0.0, 0.0, 0.0, 0.0, ""],
	"ovillo": [0.42, 1.75, 0.0, 1.6, 0.84, 1.17, "suelo"],
	"cruz": [0.35, 1.80, -0.8, 2.3, 0.35, 0.36, "suelo"],
	"adentro": [0.30, 1.75, 0.0, 0.0, 0.0, 0.0, ""],
	"colas": [0.35, 1.65, -0.8, 2.8, 0.35, 0.58, "suelo"],
	"tres": [0.42, 1.75, -0.9, 3.1, 0.42, 0.90, "suelo"],
}
## [distancia mínima, máxima, segundos para repetirlo, qué tan seguido lo elige, con qué parte de la vida se le desbloquea]
const ATAQUES := {
	"pinzazos": [0.0, 2.7, 10.0, 2.4, 1.0], "aguijonazos": [0.8, 3.0, 12.0, 2.3, 1.0], "agarra": [0.0, 2.6, 24.0, 1.3, 0.95],
	"chancla": [0.9, 3.1, 12.0, 2.4, 1.0], "estampida": [1.4, 4.4, 13.0, 2.3, 1.0], "coletazo": [0.0, 2.0, 14.0, 2.0, 1.0],
	"lanzame": [0.9, 4.6, 16.0, 2.1, 1.0], "abajo": [0.9, 4.3, 18.0, 1.9, 0.9],
	"lluvia": [0.9, 4.4, 15.0, 2.1, 1.0], "cuna": [0.9, 4.2, 26.0, 1.3, 1.0], "brillo": [1.0, 2.8, 20.0, 1.8, 0.85],
	"ovillo": [1.0, 3.8, 14.0, 2.2, 1.0], "cruz": [0.9, 4.0, 14.0, 2.1, 1.0], "adentro": [0.0, 2.1, 22.0, 1.5, 0.8],
	"colas": [0.8, 4.4, 15.0, 2.1, 1.0], "tres": [0.8, 4.8, 32.0, 1.8, 0.65],
}
const ESPERA_DEL_RESTO := 1.8        # segundos hasta que otra escorpiona cercana puede empezar un especial: no llueven todos juntos

const CRIAS_T := [1.00, 1.13, 1.27, 1.40, 1.53, 1.67]                                 # cuándo pica cada hijo
const CHANCLA_T := [0.73, 0.82, 0.91, 1.00, 1.09, 1.18, 1.27, 1.36, 1.45, 1.54, 1.63, 1.72]
const CHANCLA_X := [0.0, -0.05, -0.09, -0.10, -0.07, -0.03, 0.17, 0.42, 0.55, 0.50, 0.29, 0.0]
const CHANCLA_Z := [0.95, 1.83, 2.45, 2.83, 3.03, 3.10, 3.09, 3.00, 2.77, 2.36, 1.76, 0.95]
const CORRE_T := [0.0, 0.20, 0.40, 0.55, 0.70, 0.80, 1.20, 1.30, 1.40, 1.55, 1.70, 1.80, 1.90, 2.00, 2.10, 2.20, 2.30, 2.45]
const CORRE_Z := [0.0, -0.02, -0.09, -0.12, -0.11, 0.24, 2.48, 2.86, 2.95, 2.95, 2.73, 2.39, 1.96, 1.48, 0.99, 0.56, 0.22, 0.0]      # la estampida
const CAVA_T := [0.70, 0.80, 0.90, 1.00, 1.10, 1.20, 1.30, 1.40, 1.50, 2.35, 2.50, 2.60, 2.70, 2.80, 2.90, 3.05]
const CAVA_Z := [0.0, 0.12, 0.31, 0.39, 0.69, 1.12, 1.52, 1.74, 1.75, 1.75, 1.54, 1.24, 0.87, 0.51, 0.21, 0.0]      # y por debajo del piso
const CHARCOS := [[1.40, 0.0, 1.75], [1.57, 1.32, 1.05], [1.73, 0.88, 2.38]]          # segundo, x, z
const RAYOS := [[1.20, 0.0], [1.80, 22.5]]                                            # segundo y cuántos grados corridos
const OVILLO_T := [0.84, 1.17, 1.24, 1.34, 1.44, 1.54, 1.74, 1.94, 2.14]
const OVILLO_Z := [0.95, 1.33, 1.68, 2.07, 2.36, 2.59, 2.90, 3.09, 3.20]
const PUNTADAS := [[0.83, 0.42, 0.98, 0.52, 0.5], [1.10, -0.40, 1.32, 0.52, 0.5], [1.37, 0.34, 1.66, 0.52, 0.5], [1.70, 0.0, 2.02, 0.66, 1.1]]      # segundo, x, z, radio, cuánto quita
const ESTRELLAS_T := [0.80, 0.93, 1.07, 1.20, 1.33, 1.47]
const ONDAS := [[1.33, 1.10], [1.83, 1.60], [2.40, 2.15]]

## Lo que dice, por animación: [segundo, qué, si lo grita, cuánto dura, tamaño]. Los chicos son los de sus hijos.
const DICE := {
	"Cuenta": [[0.50, "Uno, dos...", false, 1.1, 0.7], [1.74, "...cinco, seis...", false, 0.7, 0.7], [2.44, "¿¡Y SIETE!?", true, 1.3, 0.8], [4.10, "¡Aquí!", false, 1.0, 0.6]],
	"Teje": [[0.70, "Se va a resfriar...", false, 1.6, 0.7], [3.55, "¡Pica!", false, 1.0, 0.6]],
	"Limpia": [[0.95, "Quieto, una manchita", false, 1.4, 0.7]],
	"Arrulla": [[0.80, "Arrorró, mis siete...", false, 2.4, 0.7]],
	"Te_vio": [[0.12, "¡Niños, atrás!", true, 0.9, 0.85]],
	"Se_calma": [[1.25, "¿Están todos?", false, 1.0, 0.75]],
	"Burla": [[0.40, "¡No, no y no!", true, 1.6, 0.85]],
	"Celebra": [[1.50, "Ya, ya... a dormir", false, 1.7, 0.8]],
	"Pinzazos": [[1.30, "¡CLAC!", true, 0.7, 0.8]],
	"Agarra_y_pican": [[0.62, "¡Quieto!", true, 0.7, 0.8]],
	"Chancla": [[0.66, "¡LA CHANCLA!", true, 0.9, 0.9]],
	"Estampida": [[0.56, "¡A UN LADO!", true, 0.8, 0.85]],
	"Lanzame_mama": [[0.40, "¡Lánzame, mamá!", false, 0.7, 0.65], [1.10, "¡NOOO!", true, 0.8, 0.85]],
	"Cancion_de_cuna": [[0.40, "Duérmete ya...", false, 1.1, 0.75]],
	"Todos_adentro": [[0.12, "¡TODOS ADENTRO!", true, 0.9, 0.85]],
	"Siete_colas": [[0.28, "¡Ahora, niños!", true, 0.7, 0.8]],
	"Hasta_tres": [[0.40, "¡Uno!", true, 0.48, 0.8], [0.94, "¡Dos!", true, 0.48, 0.9], [1.48, "¡TRES!", true, 0.8, 1.0]],
	"Muerte": [[1.05, "Pórtense bien...", false, 1.7, 0.75], [5.35, "Buenas noches, mamá", false, 0.9, 0.55]],
	"Rabieta": [[0.18, "¿¡Y SIETE!?", true, 1.1, 1.0], [2.78, "¡Aquí!", false, 0.7, 0.6], [3.60, "Ay, mi amor...", false, 1.0, 0.75]],
}

var cae_sola := true                 # estados.gd no la tumba de lado: tiene lo suyo
var dura_aviso := 0.62               # segundos del aviso de su golpe normal
var v_paseo := 0.75                  # pasea sin apuro, para no despertar a Cinco

static var _turno := 0               # cuadro desde el que otra escorpiona puede empezar un especial
static var _libre := 0               # cuadro desde el que alguna puede volver a atrapar al jugador

var _dir := Vector3.FORWARD          # hacia dónde va el ataque en curso
var _desde := Vector3.ZERO
var _corre_ := 0.0                   # cuánto se corre, ella o lo que cae, para que llegue donde está el jugador
var _mas := 0.0                      # de eso, lo que hay que sumarle a los lugares de la animación
var _va := 0.0                       # en «por abajo»: lo que ya se corrió ella (el hoyo por donde se metió se queda donde estaba)
var _dados := {}                     # qué partes de este ataque ya le pegaron
var _alcanzo := false                # el último golpe lo agarró (también en las copias, donde no hace nada)
var _pausa := 1.2                    # respiro entre un especial y otro
var _espera := {}                    # ataque -> segundos para poder repetirlo
var _anterior := ""
var _rabio := false
var _sin_corcho := false             # se lo sacó para pelear y todavía no lo vuelve a poner

var _sale := Vector3.ZERO            # cuánto se alejó de su lugar corriendo o por abajo: el monstruo de verdad va con su cuerpo
var _fx := []                        # huesos que caen lejos: [hueso, nombre]
var _puse := {}                      # hueso -> [dónde lo dejó la animación, dónde lo puse]

var _lo_atrapo := false              # en las copias: avisaron que agarró al jugador
var _preso: Node3D = null            # el jugador que tiene atrapado
var _movidos := {}                   # cuerpo de jugador -> [segundos que lleva en el aire, los que dura, cuánto sube, desde dónde]
var _voz: AudioStreamPlayer3D = null # el sonido de lo que está haciendo: si se lo cortan, se apaga con él


func _init() -> void:
	v_camina = 0.95
	v_corre = 2.7
	desde_corre = 1.45
	espera_pelea = ["Guardia", 1.0]
	gestos = {
		"Cuenta": [2.6, "escorpiona_cuenta"], "Teje": [2.2, "escorpiona_teje"], "Limpia": [2.2, "escorpiona_limpia"], "Arrulla": [2.0, "escorpiona_arrulla"],
		"Siesta": [1.4, "escorpiona_siesta"],
	}
	golpes = {
		"Pinza": [0.40, 3.0, "escorpiona_pinza"], "Zurda": [0.40, 3.0, "escorpiona_zurda"], "Picada": [0.42, 2.4, "escorpiona_picada"],
		"Tenaza": [0.42, 1.6, "escorpiona_tenaza"],
	}
	contacto_voz = 0.341
	acciones = {
		"sorpresa": ["Te_vio", 1.0, 1.8, "escorpiona_te_vio"], "gana": ["Celebra", 1.0, 4.0, "escorpiona_celebra"], "burla": ["Burla", 1.0, 2.4, "escorpiona_burla"],
		"pinzazos": ["Pinzazos", 1.0, 2.00, "escorpiona_pinzazos"], "aguijonazos": ["Aguijonazos", 1.0, 2.40, "escorpiona_aguijonazos"],
		"agarra": ["Agarra_y_pican", 1.0, 2.70, "escorpiona_agarra"], "chancla": ["Chancla", 1.0, 2.25, "escorpiona_chancla"],
		"estampida": ["Estampida", 1.0, 2.50, "escorpiona_estampida"], "coletazo": ["Coletazo", 1.0, 1.75, "escorpiona_coletazo"],
		"lanzame": ["Lanzame_mama", 1.0, 3.05, "escorpiona_lanzame"], "abajo": ["Por_abajo", 1.0, 3.15, "escorpiona_por_abajo"],
		"lluvia": ["Lluvia_de_veneno", 1.0, 2.75, "escorpiona_lluvia"], "cuna": ["Cancion_de_cuna", 1.0, 3.00, "escorpiona_cuna"],
		"brillo": ["Brillo_de_luna", 1.0, 2.70, "escorpiona_brillo"], "ovillo": ["Ovillo", 1.0, 2.40, "escorpiona_ovillo"],
		"cruz": ["Punto_cruz", 1.0, 2.70, "escorpiona_punto_cruz"], "adentro": ["Todos_adentro", 1.0, 2.60, "escorpiona_todos_adentro"],
		"colas": ["Siete_colas", 1.0, 2.40, "escorpiona_siete_colas"], "tres": ["Hasta_tres", 1.0, 3.50, "escorpiona_hasta_tres"],
		"rabieta": ["Rabieta", 1.0, 4.50, "escorpiona_rabieta"],
	}
	voz = {"herido": ["escorpiona_herida_1", "escorpiona_herida_2", "escorpiona_herida_3"], "alerta": [""], "muere": [""]}
	paso_sonido = "escorpiona_paso"
	r_muerte = 1.2
	cuanto_cae = 5.0                   # hasta que Siete le pone el corcho y le da las buenas noches
	rebote = 0.78
	humo = POLVO


func preparar(monstruo: Node3D, k: String) -> void:
	super(monstruo, k)
	m.set_meta("sus_tics_duelen", true)                      # su veneno le quita vida de a poco al jugador (estados.gd)
	for a in ATAQUES:
		_espera[a] = randf_range(0.0, 2.5)


func _ready() -> void:
	super()
	if m.renacido and _se_ve and _tam > 0.02:
		_nube(m.global_position + Vector3.UP * 0.6, 12, 1.2 * float(m._escala))


func _montar() -> void:
	super()
	if anim == null or esq == null:
		return
	if con_efectos.is_empty():
		for c in anim.get_animation_list():
			if c not in SIN_EFECTOS:
				con_efectos.append(c)
	_fx.clear()
	_puse.clear()
	for i in esq.get_bone_count():
		var n := esq.get_bone_name(i)
		if n.begins_with("Fx") or n == "C6":                   # C6 es Siete: se dispara solo contra el jugador
			_fx.append([i, n])


func _exit_tree() -> void:
	_callar()
	_devolver_todos()


# ------------------------------------------------------------------ qué ataque conviene

func _elegir_especial(dist: float) -> bool:
	var j := _jugador()
	if j == null or _pausa > 0.0 or absf(j.global_position.y - m.global_position.y) > 2.2 or Engine.get_physics_frames() < _turno:
		return false
	var vida := float(m.vida) / maxf(1.0, float(m.vida_max))
	if not _rabio and vida < 0.5 and dist < 4.0:
		_rabio = true
		_pedir_turno()
		return _hacer("rabieta", 0.12)
	var opciones := {}
	for k in ATAQUES:
		var a: Array = ATAQUES[k]
		if float(_espera.get(k, 0.0)) > 0.0 or dist < float(a[0]) or dist > float(a[1]) or vida > float(a[4]) or k == _anterior:
			continue
		if ENCIERROS.has(k) and not _puede_encerrar(j):
			continue
		if k in ["estampida", "abajo"] and not _camino_libre(j, dist + (0.6 if k == "estampida" else 0.0)):
			continue
		opciones[k] = [float(a[3])]
	if opciones.is_empty():
		return false
	var cual := _sortear(opciones, 0)
	_anterior = cual
	_espera[cual] = float(ATAQUES[cual][2]) * randf_range(0.85, 1.2)
	_pedir_turno()
	return _hacer(cual, 0.12)


## ¿Puede correr derecho hasta ahí? (ni agua, ni lava, ni barrancos en el camino)
func _camino_libre(j: Node3D, largo: float) -> bool:
	var d := _plano(j.global_position - m.global_position).normalized()
	var antes: Vector3 = m.global_position
	for i in 4:
		var p: Vector3 = m.global_position + d * largo * float(i + 1) / 4.0
		if not _celda_ok(p, antes):
			return false
		antes = p
	return true


func _pedir_turno() -> void:
	_turno = Engine.get_physics_frames() + int(ESPERA_DEL_RESTO * Engine.physics_ticks_per_second)


## Atrapar al que otro ya tiene aturdido, o al que acaban de soltar, sería no dejarlo jugar.
func _puede_encerrar(j: Node3D) -> bool:
	var e := Estados.si_hay(j)
	return Engine.get_physics_frames() >= _libre and (e == null or not e.con_control())


func _hacer(nombre: String, mezcla := 0.08) -> bool:
	_dados.clear()
	_corre_ = 0.0
	_mas = 0.0
	_desde = m.global_position - _sale
	if not super(nombre, mezcla):
		return false
	if ENCIERROS.has(nombre) and not m.replica:
		_libre = Engine.get_physics_frames() + int(ENTRE_ENCIERROS * Engine.physics_ticks_per_second)
	return true


## Lo hizo en el juego que lo maneja: acá quedan las mismas cuentas.
func _visto(accion: String, _puntos: Array) -> void:
	if ATAQUES.has(accion):
		_anterior = accion
		_espera[accion] = float(ATAQUES[accion][2])
	elif accion == "rabieta":
		_rabio = true


func acto_red(nombre: String, puntos: Array) -> void:
	if nombre == "+preso":
		_lo_atrapo = ENCIERROS.has(_nombre)
	else:
		super(nombre, puntos)


func al_atacar(contacto: float) -> void:
	_sin_corcho = true
	super(contacto)


## Debajo de la colcha de luz casi nada la toca.
func al_recibir(danio: int, _de_bot: bool) -> int:
	if _nombre != "adentro" or _t < 0.56 or _t > 1.62:
		return danio
	if _calidad < 3:
		Luz.onda(_mundo(), m.global_position + Vector3.UP * 0.7, 0.9, 1.5, 0.25, Color(LUNA, 0.8))
	return maxi(1, int(danio * 0.15))


# ------------------------------------------------------------------ ayudas

## De medidas del modelo (x a su izquierda, z adelante) al piso del mundo. Lo que cae lejos se corre entero; lo que está a su lado, casi nada: igual
## que los huesos de los efectos (_animar), así lo que se ve y lo que pega están en el mismo lugar.
func _en(x: float, z: float) -> Vector3:
	var k := float(m._escala)
	var corre := _mas
	if PLAN.has(_nombre) and str(PLAN[_nombre][6]) == "suelo":
		corre *= clampf(z / (float(PLAN[_nombre][1]) * 0.85), 0.0, 1.0)
	var p := m.global_position - _sale + (_dir * (z + corre) + Vector3(_dir.z, 0, -_dir.x) * x) * k
	p.y = _suelo(p)
	return p


func _marcar(donde: Vector3, r: float, segundos: float) -> void:
	Luz.marca(_mundo(), donde + Vector3.UP * 0.05, r * float(m._escala), maxf(0.12, segundos), ROJO, "anillo", 0.8)


## (la franja se desvanece hacia los bordes: se dibuja más ancha de lo que pega, para que lo rojo tape todo)
func _franja(a: Vector3, b: Vector3, ancho: float, segundos: float) -> void:
	Luz.franja(_mundo(), a + Vector3.UP * 0.05, b + Vector3.UP * 0.05, ancho * 1.4 * float(m._escala), maxf(0.12, segundos), ROJO)


## Daña al jugador si está en el círculo o, con `otro`, en toda la franja. mult: veces su ataque. clave: esa parte pega una sola vez.
## En las copias se ve el golpe y nada más: devuelve false, así no lo empuja, ni lo aturde, ni le sacude la cámara al que mira.
func _pegar(centro: Vector3, r: float, mult: float, clave := "", otro := Vector3.INF) -> bool:
	_alcanzo = false
	var j := _jugador()
	if j == null or (clave != "" and _dados.has(clave)):
		return false
	var cerca := centro
	if otro != Vector3.INF:
		var a := _plano(otro - centro)
		cerca = centro + a * clampf(_plano(j.global_position - centro).dot(a) / maxf(a.length_squared(), 0.001), 0.0, 1.0)
	if _plano(j.global_position - cerca).length() > r * float(m._escala) or absf(j.global_position.y - centro.y) > 2.2:
		return false
	if clave != "":
		_dados[clave] = true
	_alcanzo = true
	if m.replica:
		golpe_visual(j.global_position)
		return false
	if float(m.fallo_estados) > 0.0 and randf() < float(m.fallo_estados):
		_alcanzo = false
		return false
	var danio := maxi(1, int(round(float(m.datos["ataque"]) * mult * float(m.mult_danio_estados) * randf_range(0.9, 1.1))))
	if j.has_method("recibir_danio"):
		j.recibir_danio(danio, m)
		if int(m.generacion) >= 0 and not m.impacto_sala.is_valid():
			Red.danio_fauna(m.indice_red, m.generacion, danio)      # para el reparto: quién aguantó más
	golpe_visual(j.global_position)
	return true


func _estado_a(cual: String, s: float, valor: float, desde: Vector3) -> void:
	if m.replica:
		return
	var j := _jugador()
	var e: Estados = Estados.de(j) if j != null else null
	if e != null:
		e.aplicar(cual, s, valor, desde, m)


## Lo empuja `bloques` hacia el otro lado de `desde`, pero nunca al agua, a la lava, a un barranco ni tan lejos de su casa que después tenga que dejarlo.
func _empujar(s: float, bloques: float, desde: Vector3) -> void:
	var j := _jugador()
	if j == null or m.replica:
		return
	var hacia := _plano(j.global_position - desde)
	if hacia.length() < 0.05:
		hacia = _dir
		desde = j.global_position - _dir
	var a := j.global_position + hacia.normalized() * bloques
	if not m.mundo.es_agua_o_lava(m.mundo.celda_de(a)) and _plano(a - m.origen).length() < float(m.LARGO_CORREA) - 5.0 and _suelo(j.global_position) - _suelo(a) < 1.6:
		_estado_a("empujado", s, bloques, desde)


func _sacudir(fuerza: float, dur: float) -> void:
	var j: Node3D = m.jugador
	if m.replica or j == null or not is_instance_valid(j) or j.global_position.distance_to(m.global_position) > 12.0:
		return
	var cam = j.get("camara")
	if cam != null and cam.has_method("sacudir"):
		cam.sacudir(fuerza, dur)


func _callar() -> void:
	var v := _voz
	_voz = null
	if v != null and is_instance_valid(v) and v.playing:
		var baja := v.create_tween()
		baja.tween_property(v, "volume_db", v.volume_db - 40.0, 0.16)
		baja.tween_callback(v.finished.emit)


## Un valor entre dos momentos de una tabla (segundos, valores).
func _entre(ts: Array, vs: Array, t: float) -> float:
	if t <= float(ts[0]):
		return float(vs[0])
	for i in range(1, ts.size()):
		if t < float(ts[i]):
			return lerpf(float(vs[i - 1]), float(vs[i]), (t - float(ts[i - 1])) / (float(ts[i]) - float(ts[i - 1])))
	return float(vs[-1])


func golpe_visual(objetivo: Vector3) -> void:
	Son.ef("impacto_contundente", objetivo, -11.0, 1.1)
	if _calidad < 3:
		Luz.destello(_mundo(), objetivo + Vector3.UP * 0.8, 0.8, 0.12, Color(1.0, 0.92, 0.70, 0.85))


## Polvo que salta y un fogonazo donde pega fuerte (las ondas, grietas y piedras vienen en la animación).
func _levantar(donde: Vector3, f: float, color := Color(1.0, 0.80, 0.42)) -> void:
	if _calidad >= 3:
		return
	Luz.soltar(_mundo(), donde + Vector3.UP * 0.2, {"tex": "humo", "tapa": 1.0, "n": int(8 * f), "vida": 0.6, "r": 0.3 * f, "abre": 80.0, "vel": [1.0 * f, 2.6 * f], "freno": 4.0,
			"grav": Vector3(0, -1.2, 0), "tam": [0.22 * f, 0.55 * f], "curva": "crece", "color": POLVO})
	if _calidad < 2:
		Luz.relampago(_mundo(), donde + Vector3.UP * 0.9, color, 1.6 * f, 3.6 * f, 0.25)


## El que pisa el charco queda envenenado un par de segundos. Mientras siga adentro, sigue; no se suma sin fin.
func _envenenar(centro: Vector3, r: float) -> void:
	var j := _jugador()
	if j == null or m.replica or _plano(j.global_position - centro).length() > r * float(m._escala) or absf(j.global_position.y - centro.y) > 1.2:
		return
	var e := Estados.si_hay(j)
	if e == null or not e.tiene("veneno"):
		_estado_a("veneno", 1.5, 0.55 * float(m.datos["ataque"]) * float(m.mult_danio_estados), centro)


## Sus sonidos van calzados con la animación: siempre al mismo tono, y si la interrumpen se callan.
func _sonar(nombre: String, db := 0.0, tono := 1.0, hasta := 26.0) -> void:
	if nombre == "":
		return
	var cam := get_viewport().get_camera_3d()
	if cam != null and cam.projection != Camera3D.PROJECTION_ORTHOGONAL and cam.global_position.distance_to(m.global_position) > hasta:
		return
	var v := Son.ef(nombre, m.global_position + Vector3.UP * 0.9, db, tono, 0.0)
	if nombre != paso_sonido:
		_callar()
		_voz = v


# ------------------------------------------------------------------ lo que le pasa al cuerpo del jugador (solo su modelo: el jugador de verdad no se mueve)

## El modelo de un jugador: el de este juego o uno de la red.
func _cuerpo_de(j: Node3D) -> Node3D:
	for p in ["modelo", "_modelo"]:
		if j != null and j.get(p) is Node3D:
			return j.get(p)
	return null


## Lo lanza por el aire: sube `alto_` bloques y cae en su lugar (lo que lo corre es el empujón).
func _volar(j: Node3D, dura: float, alto_: float) -> void:
	var c := _cuerpo_de(j)
	if c != null and c != j:
		_movidos[c] = [0.0, dura, alto_, Vector3(c.position.x, 0, c.position.z)]


func _aplastar(j: Node3D, escala: Vector3) -> void:
	var c := _cuerpo_de(j)
	if c != null and c != j and not m.replica:               # se endereza solo (jugador3d.gd)
		c.scale = escala


func _mover_cuerpos(delta: float) -> void:
	for c in _movidos.keys():
		if not is_instance_valid(c):
			_movidos.erase(c)
			continue
		var d: Array = _movidos[c]
		if float(d[1]) <= 0.0:                               # lo tiene atrapado: lo mueve el ataque
			continue
		d[0] = float(d[0]) + delta
		var u := clampf(float(d[0]) / float(d[1]), 0.0, 1.0)
		var q: Vector3 = Vector3(d[3]) * (1.0 - smoothstep(0.0, 0.8, u))
		c.position = Vector3(q.x, float(d[2]) * 4.0 * u * (1.0 - u), q.z)
		if u >= 1.0:
			_movidos.erase(c)


## Deja a los jugadores en su lugar y a la vista, pase lo que pase (los soltó, los derrotaron, se fue).
func _devolver_todos() -> void:
	_soltar_preso()
	for c in _movidos:
		if is_instance_valid(c):
			c.position = Vector3.ZERO
	_movidos.clear()


# ------------------------------------------------------------------ los que atrapan

## Le pone el estado de ENCIERROS. true = quedó atrapado (el que es inmune recibe el golpe, pero no queda preso).
func _encerrar() -> void:
	var q: Array = ENCIERROS[_nombre]
	if m.replica or float(q[1]) <= 0.0:
		return
	_estado_a(str(q[0]), float(q[1]), 0.0, m.global_position)
	var j := _jugador()
	var e := Estados.si_hay(j) if j != null else null
	if e != null and e.tiene(str(q[0])):
		_atrapar(j)
		m.avisar_acto("+preso")


func _atrapar(j: Node3D) -> void:
	_lo_atrapo = false
	if j == null:
		return
	_preso = j
	var c := _cuerpo_de(j)
	if c == null or c == j:
		return
	if _nombre == "agarra":
		_movidos[c] = [0.0, 0.0, 0.0, Vector3.ZERO]


## Lo tiene hasta el segundo `t1` de la animación. false = ya no (se libró antes con una carta o un escudo, o lo derrotaron).
func _lo_tiene(t1: float) -> bool:
	if _lo_atrapo and _preso == null and _t < t1:
		_atrapar(_jugador())
	if _preso == null:
		return false
	var e := Estados.si_hay(_preso) if is_instance_valid(_preso) else null
	if _jugador() != _preso or (not m.replica and _t < t1 - 0.05 and (e == null or not e.tiene(str(ENCIERROS[_nombre][0])))):
		_soltar_preso()
		return false
	return true


## Lo suelta: a la vista y en su lugar. Si a ella la interrumpieron, el jugador también queda libre en ese momento.
func _soltar_preso(corta := true) -> void:
	var j := _preso
	_preso = null
	_lo_atrapo = false
	if j == null or not is_instance_valid(j):
		return
	var c := _cuerpo_de(j)
	if c != null and c != j and is_instance_valid(c):
		if not c.visible:                                      # por las dudas
			var cam = j.get("camara")
			c.visible = not (cam != null and is_instance_valid(cam) and cam.get("primera_persona") == true) \
					and not (j.has_method("oculto") and j.get("_enemigo") == true and j.oculto())      # uno de la red que se volvió invisible
		if _movidos.has(c):
			var y := maxf(0.0, c.position.y)
			_movidos.erase(c)
			c.position = Vector3.ZERO
			if y > 0.15 and corta:
				_volar(j, 0.35, y * 0.5)
	if corta and m != null and is_instance_valid(m) and not m.replica:
		var e := Estados.si_hay(j)
		for cual in ["aturdido", "enredado"]:
			if e != null and e.activos.has(cual) and e.activos[cual]["quien"] == m:
				e.activos[cual]["hasta"] = e._ahora()


# ------------------------------------------------------------------ apuntar y acomodarse

## Mira al jugador, fija la puntería, avisa en el piso y se acerca lo que haga falta.
func _preparar(accion: String) -> void:
	var p: Array = PLAN[accion]
	if _t < float(p[0]):
		var j := _jugador()
		if j != null:
			m._mirar(_plano(j.global_position - m.global_position + _sale))      # (si ya se movió, desde donde empezó)
	elif _pasa(float(p[0])):
		_fijar(accion)
	else:
		m._mirar(_dir)
	if str(p[6]) == "cuerpo":
		_acomodar(accion)


func _fijar(accion: String) -> void:
	var p: Array = PLAN[accion]
	var j := _jugador()
	_desde = m.global_position - _sale
	var d := _plano(j.global_position - _desde) if j != null else _frente() * float(p[1])
	_dir = d.normalized() if d.length() > 0.1 else _frente()
	var falta := clampf(d.length() - float(p[1]) * float(m._escala), float(p[2]), float(p[3]))
	_corre_ = 0.0
	if str(p[6]) == "suelo":
		_corre_ = falta / float(m._escala)
	elif str(p[6]) == "cuerpo" and m.puede_mover_estados:
		for k in [1.0, 0.5]:
			if _celda_ok(_desde + _dir * falta * k, _desde):
				_corre_ = falta * k
				break
	_mas = _corre_ if str(p[6]) == "suelo" else _corre_ / float(m._escala)      # las marcas, donde va a pegar
	_avisar(accion)
	if str(p[6]) == "cuerpo":
		_mas = 0.0


## Se corre entre dos momentos de la animación. En la estampida y por abajo, además, el monstruo de verdad va con su cuerpo: se le pega donde está.
func _acomodar(accion: String) -> void:
	var p: Array = PLAN[accion]
	var viaja: bool = accion in VIAJA
	if not viaja and (_t < float(p[0]) or _corre_ == 0.0):
		return
	var q := _desde
	if _t >= float(p[0]):
		q += _dir * _corre_ * smoothstep(float(p[4]), float(p[5]), _t)
	if viaja:
		_sale = _frente() * float(m._escala) * (_entre(CORRE_T, CORRE_Z, _t) if accion == "estampida" else _entre(CAVA_T, CAVA_Z, _t))
		q += _sale
	m.global_position = Vector3(q.x, lerpf(m.global_position.y, _suelo(q), 0.3), q.z)
	if viaja:
		m._pivote.position = Vector3(-_sale.x, m._pivote.position.y, -_sale.z)


## Dónde va a caer todo, en cuanto deja de apuntar. (Lo que avisa más tarde, porque pega varias veces, lo marca cada ataque.)
func _avisar(accion: String) -> void:
	var t0 := float(PLAN[accion][0])
	match accion:
		"pinzazos":
			_marcar(_en(0, 1.60), 0.92, 1.40 - t0)
		"aguijonazos":
			_marcar(_en(0, 1.66), 0.74, 1.53 - t0)
		"agarra":
			_marcar(_en(0, 1.70), 0.82, 0.70 - t0)
		"chancla":
			_franja(_en(0.20, 0.5), _en(0.20, 3.3), 0.74, 1.40 - t0)
		"estampida":
			_franja(_en(0, 0.3 - _mas), _en(0, 3.5), 0.85, 1.24 - t0)
		"coletazo":
			_marcar(_en(0, 0.1), 1.95, 0.83 - t0)
		"lanzame":
			_marcar(_en(0, 1.75), 0.88, 1.50 - t0)
		"abajo":
			_marcar(_en(0, 1.75), 0.90, 1.70 - t0)
		"lluvia":
			for c in CHARCOS:
				_marcar(_en(c[1], c[2]), 0.62, float(c[0]) - t0)
		"cuna":
			_marcar(_en(0, 1.75), 0.98, 1.10 - t0)
		"brillo":
			_lineas(RAYOS[0], float(RAYOS[0][0]) - t0)
		"ovillo":
			_franja(_en(0, 0.7), _en(0, 3.4), 0.66, 1.60 - t0)
		"colas":
			_marcar(_en(0, 1.65), 0.74, 1.47 - t0)
		"tres":
			_marcar(_en(0, 1.75), 1.10, 2.33 - t0)


## Las ocho líneas de la luna: el que se para entre dos no recibe nada.
func _lineas(r: Array, segundos: float) -> void:
	for i in 8:
		var d := _dir.rotated(Vector3.UP, deg_to_rad(45.0 * i + float(r[1]))) * float(m._escala)
		var a := m.global_position + d * 0.55
		var b := m.global_position + d * 2.75
		a.y = _suelo(a)
		b.y = _suelo(b)
		_franja(a, b, 0.24, segundos)


# ------------------------------------------------------------------ cada ataque

func _paso(accion: String, _delta: float) -> void:
	if PLAN.has(accion):
		_preparar(accion)
	match accion:
		"pinzazos":
			if _pasa(0.40):
				_pegar(_en(0, 1.40), 0.66, 0.3)
			if _pasa(0.77):
				_pegar(_en(0, 1.55), 0.66, 0.3)
			if _pasa(1.40):
				_levantar(_en(0, 1.70), 0.8, LUNA)
				_sacudir(0.14, 0.25)
				if _pegar(_en(0, 1.66), 0.80, 1.0):
					_empujar(0.32, 1.9, m.global_position)
				if _alcanzo:
					_volar(_jugador(), 0.42, 0.6)
		"aguijonazos":
			if _pasa(0.53):
				_pegar(_en(-0.10, 1.66), 0.56, 0.3)
			if _pasa(0.97):
				_pegar(_en(0.10, 1.66), 0.56, 0.3)
			if _pasa(1.53):
				_levantar(_en(0, 1.66), 0.7, VENENO)
				_sacudir(0.10, 0.2)
				_pegar(_en(0, 1.66), 0.68, 0.6)
			if _t > 1.53 and _t < 2.35:                          # el charco que deja
				_envenenar(_en(0, 1.66), 0.52)
		"agarra":
			_agarra()
		"chancla":
			if _t > 0.76 and _t < 1.70:
				var va := _t < 1.22
				var c := _en(_entre(CHANCLA_T, CHANCLA_X, _t), _entre(CHANCLA_T, CHANCLA_Z, _t))
				if _pegar(c, 0.46, 0.8, "ida" if va else "vuelta"):
					_empujar(0.20, 0.5, m.global_position if va else m.global_position + _dir * 6.0)      # de ida lo aleja, de vuelta lo trae
					_sacudir(0.08, 0.15)
		"estampida":
			if _t > 0.76 and _t < 1.44:
				if _pegar(m.global_position + _dir * 0.55 * float(m._escala), 0.80, 1.6, "pasa"):
					_empujar(0.32, 1.7, m.global_position - _dir)
					_sacudir(0.16, 0.3)
				if _alcanzo:
					_volar(_jugador(), 0.45, 0.6)
		"coletazo":
			if _pasa(0.83):
				_levantar(_en(0, 1.2), 0.9)
				_sacudir(0.14, 0.25)
				if _pegar(_en(0, 0.1), 1.90, 1.5):
					_empujar(0.36, 2.2, m.global_position)
				if _alcanzo:
					_volar(_jugador(), 0.48, 0.9)
		"lanzame":
			if _pasa(1.50):
				var c := _en(0, 1.75)
				_levantar(c, 1.2)
				_sacudir(0.18, 0.3)
				if _pegar(c, 0.82, 1.8):
					_empujar(0.22, 0.8, c - _dir * 0.6)
				if _alcanzo:
					_aplastar(_jugador(), Vector3(1.45, 0.4, 1.45))
		"abajo":
			oculto = _t > 0.62 and _t < 1.66                     # bajo tierra no hay nombre que valga
			if _pasa(0.40):
				_levantar(_en(0, 0.0), 0.7)
			if _pasa(1.70):
				var c := _en(0, 1.75)
				_levantar(c, 1.3)
				_sacudir(0.20, 0.35)
				if _pegar(c, 0.85, 1.8):
					_empujar(0.32, 1.5, c - _dir * 0.3)
				if _alcanzo:
					_volar(_jugador(), 0.55, 1.2)
		"lluvia":
			for i in CHARCOS.size():
				var q: Array = CHARCOS[i]
				var c := _en(q[1], q[2])
				if _pasa(q[0]):
					_levantar(c, 0.6, VENENO)
					_pegar(c, 0.58, 0.95)
				if _t > float(q[0]) and _t < 2.65:
					_envenenar(c, 0.56)
		"cuna":
			_cuna()
		"brillo":
			if _pasa(float(RAYOS[1][0]) - 0.55):
				_lineas(RAYOS[1], 0.55)
			for r in RAYOS:
				if _pasa(r[0]):
					_sacudir(0.10, 0.2)
					_rayos(r)
		"ovillo":
			if _t > 0.86 and _t < 2.20:
				var c := _en(0, _entre(OVILLO_T, OVILLO_Z, _t))
				if _pegar(c, 0.64, 0.6 if _t < 1.45 else 0.4, "va%d" % int((_t - 0.86) / 0.42)):
					_empujar(0.36, 0.9, c - _dir * 0.8)
					_sacudir(0.08, 0.2)
				if _alcanzo:
					_aplastar(_jugador(), Vector3(1.15, 0.7, 1.15))
		"cruz":
			for q in PUNTADAS:
				if _pasa(maxf(float(q[0]) - 0.48, 0.36)):
					_marcar(_en(q[1], q[2]), float(q[3]) + 0.06, minf(0.48, float(q[0]) - 0.36))
				if _pasa(q[0]):
					var c := _en(q[1], q[2])
					_levantar(c, 0.5, LUNA)
					if _pegar(c, float(q[3]), float(q[4])) and float(q[4]) > 1.0:
						_empujar(0.28, 1.3, m.global_position)
						_sacudir(0.12, 0.25)
		"adentro":
			if _pasa(0.72):
				_marcar(m.global_position, 2.10, 1.67 - 0.72)
			if _pasa(1.67):
				_sacudir(0.16, 0.3)
				if _pegar(m.global_position, 2.05, 1.4):
					_empujar(0.36, 2.0, m.global_position)
				if _alcanzo:
					_volar(_jugador(), 0.42, 0.4)
		"colas":
			for i in ESTRELLAS_T.size():
				if _pasa(ESTRELLAS_T[i]):
					var ultima := i == ESTRELLAS_T.size() - 1
					if _pegar(_en(0, 1.65), 0.70, 0.4 if ultima else 0.24) and ultima:
						_empujar(0.26, 1.2, m.global_position)
						_sacudir(0.10, 0.2)
		"tres":
			for t in [0.96, 1.50]:                               # cada número se siente un poco más
				if _pasa(t):
					_sacudir(0.05 if t < 1.0 else 0.09, 0.15)
			if _pasa(2.33):
				var c := _en(0, 1.75)
				_levantar(c, 1.6, VENENO)
				_sacudir(0.28, 0.5)
				if _pegar(c, 1.05, 2.5):
					_empujar(0.36, 1.6, c - _dir * 0.6)
				if _alcanzo:
					_volar(_jugador(), 0.55, 1.1)
		"rabieta":
			_rabieta()


## Lo toma con las pinzas y las crías saltan a picarlo. Aturdido de 1 segundo; después lo suelta sola.
func _agarra() -> void:
	if _pasa(0.70) and _pegar(_en(0, 1.70), 0.76, 0.3):
		_encerrar()
	if not _lo_tiene(1.70):
		return
	var lugar := _preso.global_position - _dir * 1.70 * float(m._escala)      # que quede justo entre las pinzas
	if _t < 1.1 and m.puede_mover_estados and _celda_ok(lugar, m.global_position):
		var p := m.global_position.lerp(lugar, 0.25)
		m.global_position = Vector3(p.x, m.global_position.y, p.z)
	var c := _cuerpo_de(_preso)
	if c != null and c != _preso:
		c.position = Vector3(0, 0.22 * smoothstep(0.70, 0.86, _t) * (1.0 - smoothstep(1.58, 1.70, _t)), 0)
	for i in CRIAS_T.size():
		if _pasa(CRIAS_T[i]):
			if _tam > 0.03 and i % 2 == 0:
				Globo.decir(_mundo(), _preso, 1.5 + 0.14 * i, "¡Pica!", false, 0.4, 0.55)
			_pegar(_preso.global_position, 1.0, 0.2)
			if _jugador() != _preso:
				return
	if _t >= 1.70:
		_pegar(_preso.global_position, 1.0, 0.2)
		_soltar_preso(false)
		_empujar(0.25, 1.2, m.global_position)


## Le canta y se queda dormido 1 segundo. Con el que ya salió del círculo no pasa nada.
func _cuna() -> void:
	if _pasa(1.10) and _pegar(_en(0, 1.75), 0.92, 0.4):
		_encerrar()
	if not _lo_tiene(2.10):
		return
	if not _dados.has("zzz"):
		_dados["zzz"] = true
		_aplastar(_preso, Vector3(1.12, 0.82, 1.12))
		if _tam > 0.03:
			Globo.decir(_mundo(), _preso, 2.0, "Zzz...", false, 0.95, 0.75)
	if _t >= 2.10:
		_pegar(_preso.global_position, 1.0, 0.5)               # el bichito de luz lo despierta de un picotón
		_soltar_preso(false)


## ¿Lo tocó alguno de los ocho rayos? Cerca de ella el hueco es angosto; a dos pasos, cabe parado.
func _rayos(r: Array) -> void:
	var j := _jugador()
	if j == null:
		return
	var d := _plano(j.global_position - m.global_position) / float(m._escala)
	var largo := d.length()
	if largo > 2.85:
		return
	var a := wrapf(atan2(d.x, d.z) - atan2(_dir.x, _dir.z) - deg_to_rad(float(r[1])), -PI / 8.0, PI / 8.0)
	if largo * absf(sin(a)) < minf(0.34, largo * sin(deg_to_rad(13.0))) and _pegar(j.global_position, 1.0, 1.25):
		_empujar(0.22, 0.6, m.global_position)


## «¿¡Y SIETE!?»: no lo encuentra y golpea el piso tres veces, cada vez más grande. Siempre estuvo en su moño.
func _rabieta() -> void:
	_encarar()
	for o in ONDAS:
		var t := float(o[0])
		var r := float(o[1])
		if _pasa(t - 0.82):
			_marcar(m.global_position, r + 0.08, 0.82)
		if _pasa(t):
			_levantar(m.global_position, 0.7 * r)
			_sacudir(0.10 + 0.06 * r, 0.35)
			if _pegar(m.global_position, r, 0.95):
				_empujar(0.22, 0.6, m.global_position)


# ------------------------------------------------------------------ lo que cambia de las demás criaturas

func _vivir(delta: float) -> void:
	_pausa = maxf(0.0, _pausa - delta)
	for k in _espera:
		_espera[k] = maxf(0.0, float(_espera[k]) - delta)
	if m._estado == "paseo" and float(m.vida) >= float(m.vida_max):
		_rabio = false                                           # volvió a su lugar: el próximo encuentro empieza de nuevo
	_mover_cuerpos(delta)
	if _que != NADA and _muerto < 0.0:
		_hablar(_t0, _t)
	if _sale != Vector3.ZERO and _nombre not in VIAJA:           # se lo cortaron: se queda donde estaba su cuerpo
		_sale = _sale.move_toward(Vector3.ZERO, 6.0 * delta)
		m._pivote.position = Vector3(-_sale.x, m._pivote.position.y, -_sale.z)


## Lo que dice en este pedacito de la animación. Las gracias, solo si se la ve de cerca: con varias en el mismo claro sería una feria.
func _hablar(antes: float, ahora: float) -> void:
	if not DICE.has(_clip) or not _se_ve or _tam < (0.09 if _que == GESTO else 0.03):
		return
	for d in DICE[_clip]:
		if antes < float(d[0]) and ahora >= float(d[0]):
			Globo.decir(_mundo(), m, (alto + 0.42) * float(m._escala), str(d[1]), bool(d[2]), float(d[3]), float(d[4]))


func _una_vez(clip: String, que: int, mezcla: float, ritmo: float, planta := 0.0, sonido := "", db := 0.0, _tono := 1.0) -> void:
	_callar()
	if _preso != null:
		_soltar_preso()
	super(clip, que, mezcla, ritmo, planta, sonido, db, 1.0)


func _soltar() -> void:
	var era := _nombre
	if _t < _fin - 0.2:
		_callar()
	super()
	if _preso != null:
		_soltar_preso()
	_lo_atrapo = false
	if era != "":
		m._enfriamiento = maxf(float(m._enfriamiento), 1.0)              # y toma aire antes de volver a pegar
	if ATAQUES.has(era) or era in ["rabieta", "sorpresa"]:
		_pausa = randf_range(0.4, 1.0) if era == "sorpresa" else randf_range(2.0, 3.6)


## Se le pasó el susto: cuenta a los niños y vuelve a taparse el aguijón.
func _andar(delta: float) -> void:
	if _en_pelea():
		_sin_corcho = true
	elif _sin_corcho and _v <= 0.3 and m._estado == "paseo":
		_sin_corcho = false
		if _se_ve:
			_una_vez("Se_calma", GESTO, 0.16, 1.0)
			_sonar("escorpiona_se_calma", 0.0, 1.0, 14.0)
			if not m.replica:
				m._espera = maxf(float(m._espera), _fin + 0.2)
			return
	super(delta)


## Corre lo que cae hasta donde está el jugador (Siete incluido). Por abajo, el hoyo por donde se metió se queda en su lugar aunque ella se corra.
func _animar(delta: float) -> void:
	super(delta)
	if not _se_ve and m._estado != "ko":
		return
	var va := 0.0
	var y := 0.0
	var meta := 1.0
	_va = 0.0
	if _que == ACCION and PLAN.has(_nombre):
		var p: Array = PLAN[_nombre]
		meta = float(p[1]) * 0.85
		if _t >= float(p[0]) and (str(p[6]) == "suelo" or _nombre == "abajo"):
			var u := smoothstep(float(p[4]), float(p[5]), _t)
			if str(p[6]) == "suelo":
				va = _corre_ * u
				if absf(va) > 0.3:                               # si el piso de allá está más alto o más bajo
					y = clampf(_suelo(_en(0, float(p[1]))) - m.global_position.y, -1.6, 1.6) / float(m._escala)
			else:
				va = _corre_ / float(m._escala)
				_va = va * u
	if va == 0.0:
		_reponer()
		return
	for f in _fx:
		if (str(f[1]) == "C6" and _nombre != "lanzame") or esq.get_bone_pose_scale(f[0]).x < 0.05:
			continue
		var q := clampf(_en_reposo(f[0]).z / meta, 0.0, 1.0)
		_correr_hueso(f[0], Vector3(0, y * q, va * q - _va))


## Dónde dejó la animación un hueso, aunque ya lo haya corrido.
func _en_reposo(b: int) -> Vector3:
	var p := esq.get_bone_pose_position(b)
	return _puse[b][0] if _puse.has(b) and p.is_equal_approx(_puse[b][1]) else p


func _correr_hueso(b: int, cuanto: Vector3) -> void:
	var p := _en_reposo(b)
	_puse[b] = [p, p + cuanto]
	esq.set_bone_pose_position(b, p + cuanto)


func _reponer() -> void:
	for b in _puse:
		if esq.get_bone_pose_position(b).is_equal_approx(_puse[b][1]):
			esq.set_bone_pose_position(b, _puse[b][0])
	_puse.clear()


func _morir(delta: float) -> void:
	var antes := _muerto
	if antes < 0.0:
		_devolver_todos()
	super(delta)
	if antes < 0.0:
		_sonar("escorpiona_muere")
	else:
		_hablar(antes * r_muerte, _muerto * r_muerte)
