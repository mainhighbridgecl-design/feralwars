extends "res://juego3d/combate/criatura_comun.gd"
## Escorpión pistolero ("kit": "escorpion_pistolero" en monstruos.json, id escorpion_desierto): Siete Tiros, el marido de la Escorpiona. Es el último
## que queda en su pueblo fantasma y se cree el terror del desierto: el cartel lo busca por un peso. Lo común a todas las criaturas está en
## criatura_comun.gd; lo suyo:
##   tranquilo      practica su truco, arregla su cartel de «Se busca», mira el retrato de su mujer en el reloj, toca la armónica, duerme (la cola, no)
##   te ve          se echa el poncho al hombro: va en serio. Cuando se le pasa, lo baja
##   golpe normal   un tiro desde la cadera, un culatazo, la pinza grande o las botas. Mismo daño que el escorpión de antes
##   físicos        tiro rápido · culatazo y espuelas · el lazo · ¡Baila! · rodeo en Rulo · la moneda · voltereta · dinamita
##   mágicos        duelo al mediodía · espejismos · ¡Manos arriba! · espuelas de sol · remolino · aliento de ají · se para el reloj · el séptimo tiro
##   rabieta        una sola vez, con menos de la mitad de la vida: «¡MI SOMBRERO!», tres descargas cada vez más grandes y la cola
## Todo lo que pega se avisa en el piso con tiempo de salir caminando y cada especial va en lugar de golpes normales
## (pruebas/escorpion_pistolero.tscn lo mide). Los segundos y los lugares son los de las animaciones (herramientas/pistolero_ataques.py), en
## bloques: _en() los pasa al mundo. Los sonidos salen de pistolero_sonido.py --juego, en esos mismos segundos.
##
## EL ÚNICO QUE ATRAPA AL JUGADOR es el lazo, en ENCIERROS. Cuenta como un aturdido corto, se avisa con una marca, lo suelta solo y hasta el próximo
## pasan ENTRE_ENCIERROS segundos, aunque haya varios pistoleros. Cuando se para el reloj, el jugador NO queda quieto: sale caminando entre dos balas.

const Globo := preload("res://juego3d/combate/globo_texto.gd")

## ataque: [estado que le pone al jugador, segundos]. "aturdido" = ni camina ni ataca · "enredado" = no camina, pero ataca · 0 segundos = pega
## y no lo atrapa. La animación está hecha para este segundo: con menos, lo suelta antes.
const ENCIERROS := {"lazo": ["aturdido", 1.0]}
const ENTRE_ENCIERROS := 12.0

const ROJO := Color(1.0, 0.24, 0.18, 0.95)
const VENENO := Color(0.62, 1.0, 0.24)
const SOL := Color(1.0, 0.80, 0.34)
const POLVO := [[0.0, Color(0.86, 0.74, 0.54, 0.0)], [0.12, Color(0.88, 0.77, 0.58, 0.62)], [1.0, Color(0.93, 0.85, 0.70, 0.0)]]
const VIAJA := ["rodeo", "voltereta"]                  # en estos el monstruo de verdad va y vuelve con su cuerpo
const SIN_EFECTOS := ["Idle", "Guardia", "Caminar"]
const LEJOS := 1.75                                    # a cuántos bloques está el rival en las animaciones

## Cada ataque apunta una o más veces: [desde qué segundo mira al jugador, en cuál deja de apuntar, a cuánto delante suyo cae, cuánto se puede acercar o
## alejar (mínimo, máximo), entre qué segundos lo hace]. QUE_SE_MUEVE: "cuerpo" = va él, "suelo" = va solo lo que cae, "" = nada.
const PLAN := {
	"balacera": [[0.0, 0.24, 1.75, -0.9, 2.8, 0.26, 0.70], [1.36, 1.50, 1.75, -0.9, 2.8, 1.52, 1.80]],
	"culatazo": [[0.0, 0.18, 1.62, -0.5, 1.2, 0.18, 0.46]],
	"lazo": [[0.0, 0.70, 1.75, -0.9, 2.5, 1.18, 1.36]],
	"baila": [[0.0, 0.32, 1.75, -0.9, 2.7, 0.34, 0.72]],
	"rodeo": [[0.0, 0.62, 2.05, -0.8, 1.9, 1.36, 1.80]],
	"moneda": [[0.0, 0.72, 1.75, -0.9, 2.7, 0.74, 1.24]],
	"voltereta": [[0.0, 0.34, 1.75, -0.9, 2.5, 0.52, 1.44]],
	"dinamita": [[0.0, 0.50, 1.75, 0.0, 0.0, 0.0, 0.0], [2.28, 2.42, 1.75, -0.9, 2.7, 2.62, 2.96]],
	"duelo": [[0.0, 2.02, 1.75, 0.0, 0.0, 0.0, 0.0]],
	"espejismos": [[0.0, 0.52, 1.75, -0.7, 2.4, 0.52, 0.86]],
	"manos": [[0.0, 0.50, 1.75, -0.8, 2.3, 0.50, 0.90]],
	"espuelas": [[0.0, 0.50, 1.75, -0.8, 2.3, 0.50, 0.62], [1.60, 1.72, 1.75, -0.8, 2.3, 1.72, 1.84]],
	"remolino": [[0.0, 1.32, 1.75, -0.8, 2.3, 1.36, 1.60]],
	"aji": [[0.0, 0.96, 1.62, -0.6, 1.3, 0.98, 1.44]],
	"reloj": [[0.0, 0.70, 1.75, -0.9, 2.6, 0.70, 0.90]],
	"septimo": [[0.0, 0.24, 1.75, -0.9, 2.8, 0.26, 0.50]],
	"rabieta": [[0.0, 1.22, 1.75, -0.9, 2.4, 1.24, 1.70], [2.02, 2.04, 1.75, -0.9, 2.4, 2.06, 2.50], [2.58, 2.60, 1.75, -0.9, 2.4, 2.62, 3.10], [3.60, 3.80, 1.75, -0.9, 2.4, 3.84, 4.30]],
}
const QUE_SE_MUEVE := {"culatazo": "cuerpo", "rodeo": "cuerpo", "voltereta": "cuerpo", "aji": "cuerpo", "duelo": ""}      # los demás, "suelo"
const AVANZAN := ["lazo", "manos", "espuelas", "remolino"]      # lo que cae va saliendo de él: cerca suyo se corre poco y allá, entero
## [distancia mínima, máxima, segundos para repetirlo, qué tan seguido lo elige, con qué parte de la vida se le desbloquea]
const ATAQUES := {
	"balacera": [0.9, 4.5, 11.0, 2.4, 1.0], "culatazo": [0.0, 2.7, 10.0, 2.4, 1.0], "lazo": [1.0, 4.2, 24.0, 1.4, 0.95],
	"baila": [0.9, 4.4, 13.0, 2.2, 1.0], "rodeo": [1.3, 4.0, 16.0, 2.1, 1.0], "moneda": [0.9, 4.4, 13.0, 2.1, 1.0],
	"voltereta": [0.9, 4.2, 14.0, 2.2, 1.0], "dinamita": [0.9, 4.4, 20.0, 1.9, 1.0],
	"duelo": [0.9, 4.0, 22.0, 1.8, 0.9], "espejismos": [0.9, 4.1, 20.0, 1.7, 0.85], "manos": [0.9, 4.0, 15.0, 2.0, 1.0],
	"espuelas": [0.9, 4.0, 15.0, 2.0, 1.0], "remolino": [0.9, 4.0, 17.0, 1.9, 1.0], "aji": [0.0, 2.9, 17.0, 1.9, 1.0],
	"reloj": [0.9, 4.3, 24.0, 1.6, 0.8], "septimo": [0.9, 4.5, 34.0, 1.8, 0.65],
}
const ESPERA_DEL_RESTO := 1.8        # segundos hasta que otro pistolero cercano puede empezar un especial: no llueven todos juntos

## Cuándo sale cada bala: la número tanto (FxBala<n>), en qué segundo
const BALAS := {
	"balacera": [0.80, 0.90, 1.0, 1.10, 1.20, 1.30, 2.0], "baila": [0.80, 1.10, 1.40, 1.70, 2.0, 2.30], "voltereta": [0.90, 1.0, 1.10],
	"espejismos": [-1.0, -1.0, -1.0, -1.0, -1.0, 2.60], "reloj": [0.96, 1.16, 1.36, 1.56, 1.76, 1.96], "septimo": [0.60, 0.90, 1.20, 1.50, 1.80, 2.10, 3.40, 3.40],
	"moneda": [1.30, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, -1.0, -1.0, -1.0], "rabieta": [1.80, 2.0, 2.60, 2.70, 2.80, 3.20, 3.30, 3.40, 3.50, 4.40],
}
const ABANICO := [-20.0, 12.0, -4.0, 20.0, -12.0, 4.0]                               # grados de cada bala del tiro rápido
const PASOS := [[-0.34, -0.12], [0.34, 0.10], [-0.34, 0.16], [0.34, -0.16], [-0.34, 0.0], [0.34, 0.04]]      # ¡Baila!: x, z desde el jugador
const RODEO_T := [1.02, 1.10, 1.20, 1.28, 1.36, 1.55, 1.65, 1.72, 1.80, 1.88, 1.96, 2.04, 2.12, 2.26, 2.36, 2.46, 2.56, 2.63, 2.70, 2.78, 2.86, 2.94, 3.02, 3.10, 3.20, 3.30, 3.38]
const RODEO_Z := [0.0, 0.09, 0.34, 0.53, 0.62, 0.77, 1.04, 1.32, 1.75, 2.33, 2.67, 2.82, 2.85, 2.85, 2.82, 2.68, 2.41, 2.12, 1.75, 1.15, 0.81, 0.65, 0.62, 0.61, 0.40, 0.11, 0.0]
const SALTO_T := [0.52, 0.62, 0.72, 0.82, 0.92, 1.02, 1.12, 1.22, 1.32, 1.42, 1.50, 1.98, 2.05, 2.12, 2.19, 2.26, 2.33, 2.42]
const SALTO_Z := [0.0, 0.05, 0.19, 0.39, 0.64, 0.90, 1.16, 1.40, 1.59, 1.72, 1.75, 1.75, 1.62, 1.30, 0.88, 0.45, 0.13, 0.0]
const SALTO_Y := [0.0, 0.57, 1.01, 1.32, 1.50, 1.55, 1.47, 1.27, 0.93, 0.46, 0.0, 0.0, 0.23, 0.37, 0.42, 0.37, 0.23, 0.0]
const COPIAS := [58.0, -58.0, 30.0, -30.0]                                           # espejismos: desde qué lado del jugador dispara cada uno
const COPIAS_T := [1.60, 1.80, 2.0, 2.20]
const FILAS := [[1.10, 0.80, 0.36], [1.40, 1.26, 0.66], [1.70, 1.75, 1.0]]           # cactus: segundo, z, radio
const LLAMAS_T := [1.60, 1.80, 2.0, 2.20]
const PUNTAS := [210.0, 270.0, 330.0, 30.0, 90.0, 150.0]                             # las seis puntas del séptimo tiro
const DESCARGAS := [[1.80, 0.52, 0.7], [2.60, 0.86, 0.8], [3.20, 1.0, 0.9], [4.40, 0.72, 1.2]]      # rabieta: segundo, radio, cuánto quita

## Lo que dice, por animación: [segundo, qué, si lo grita, cuánto dura, tamaño]. Los chicos son los de Rulo, su matojo.
const DICE := {
	"Malabares": [[2.45, "Ejem...", false, 0.8, 0.7], [3.45, "¡Guau!", false, 0.8, 0.55], [4.80, "Buen perro", false, 0.95, 0.7]],
	"Cartel": [[1.72, "¿¡UN PESO!?", true, 0.8, 0.8], [5.30, "Así está mejor", false, 0.8, 0.7]],
	"Retrato": [[1.75, "Mi vieja...", false, 1.0, 0.7], [4.60, "¿Qué mira?", false, 0.85, 0.7]],
	"Armonica": [[1.95, "¡Auuuu!", false, 0.8, 0.55], [3.35, "¡Auuuu!", false, 0.8, 0.55]],
	"Te_vio": [[1.45, "Desenfunde", false, 0.95, 0.85]],
	"Burla": [[1.48, "¿Eso es todo?", false, 1.2, 0.8]],
	"Celebra": [[3.10, "¡TA-DÁ!", true, 0.6, 0.85], [4.45, "...¿Nadie?", false, 0.9, 0.75]],
	"Tiro_rapido": [[1.58, "¿Y la cola?", false, 0.5, 0.75]],
	"El_lazo": [[0.50, "¡Yiiiha!", true, 0.65, 0.85], [1.72, "Quietito", false, 0.6, 0.75]],
	"Baila": [[0.26, "¡BAILA!", true, 0.7, 0.95]],
	"Rodeo": [[0.10, "¡Fiuuu!", false, 0.5, 0.7], [1.42, "¡YIIIHA!", true, 0.8, 0.95]],
	"La_moneda": [[2.30, "Mua", false, 0.5, 0.65]],
	"Dinamita": [[1.90, "¡NO, RULO, NO!", true, 0.75, 0.95]],
	"Duelo": [[3.02, "Las doce", false, 0.8, 0.8]],
	"Manos_arriba": [[0.14, "¡MANOS ARRIBA!", true, 0.8, 0.95], [2.45, "Usted no, Rulo", false, 0.65, 0.65]],
	"Aliento_de_aji": [[0.80, "¡Pica!", true, 0.6, 0.8], [2.72, "¡Agua!", true, 0.55, 0.75]],
	"Se_para_el_reloj": [[0.60, "Clic", false, 0.4, 0.65], [2.22, "Hora", false, 0.45, 0.8]],
	"Septimo_tiro": [[2.54, "¿Seis?", false, 0.48, 0.85], [3.06, "¡SIETE!", true, 0.6, 1.05]],
	"Rabieta": [[0.38, "¡MI SOMBRERO!", true, 0.72, 1.0], [1.14, "¿¡QUIÉN FUE!?", true, 0.6, 0.9], [5.10, "Ya, ya... sí, perrito", false, 0.8, 0.65]],
	"Muerte": [[1.40, "Díganle a mi vieja...", false, 0.8, 0.8], [2.84, "...que puse la ropa a lavar", false, 0.9, 0.75], [4.10, "¿Guau?", false, 0.6, 0.55]],
}

var cae_sola := true                 # estados.gd no lo tumba de lado: tiene lo suyo
var dura_aviso := 0.62               # segundos del aviso de su golpe normal
var v_paseo := 0.72                  # nunca tiene apuro

static var _turno := 0               # cuadro desde el que otro pistolero puede empezar un especial
static var _libre := 0               # cuadro desde el que alguno puede volver a atrapar al jugador

var _dir := Vector3.FORWARD          # hacia dónde va el ataque en curso
var _desde := Vector3.ZERO
var _etapa := -1                     # cuántas veces apuntó ya en este ataque (la última)
var _corre_ := 0.0                   # cuánto se corre, él o lo que cae, para que llegue donde está el jugador
var _venia := 0.0                    # lo mismo, de la puntería anterior
var _mas := 0.0                      # de eso, lo que hay que sumarle a los lugares de la animación
var _dados := {}                     # qué partes de este ataque ya le pegaron
var _alcanzo := false                # el último golpe lo agarró (también en las copias, donde no hace nada)
var _pausa := 1.2                    # respiro entre un especial y otro
var _espera := {}                    # ataque -> segundos para poder repetirlo
var _anterior := ""
var _rabio := false
var _al_hombro := false              # se echó el poncho al hombro para pelear y todavía no lo baja

var _sale := Vector3.ZERO            # cuánto se alejó de su lugar en Rulo o saltando: el monstruo de verdad va con su cuerpo
var _fx := []                        # huesos que caen lejos: [hueso, nombre, 0 = se queda con él · 1 = bala · 2 = va adonde cae, número de bala]
var _soga := []                      # los tramos de la soga del lazo, de la pinza al jugador
var _lazo := -1
var _puse := {}                      # hueso -> [dónde lo dejó la animación, dónde lo puse]

var _lo_atrapo := false              # en las copias: avisaron que agarró al jugador
var _preso: Node3D = null            # el jugador que tiene atrapado
var _movidos := {}                   # cuerpo de jugador -> [segundos que lleva en el aire, los que dura, cuánto sube, desde dónde]
var _voz: AudioStreamPlayer3D = null # el sonido de lo que está haciendo: si se lo cortan, se apaga con él


func _init() -> void:
	v_camina = 0.92
	v_corre = 2.75
	desde_corre = 1.45
	espera_pelea = ["Guardia", 1.0]
	gestos = {
		"Malabares": [2.4, "pistolero_malabares"], "Cartel": [2.2, "pistolero_cartel"], "Retrato": [2.2, "pistolero_retrato"], "Armonica": [1.8, "pistolero_armonica"],
		"Siesta": [1.4, "pistolero_siesta"],
	}
	golpes = {
		"Disparo": [0.42, 3.4, "pistolero_disparo"], "Culata": [0.40, 2.4, "pistolero_culata"], "Tenazazo": [0.40, 2.4, "pistolero_tenazazo"],
		"Espolazo": [0.42, 1.8, "pistolero_espolazo"],
	}
	contacto_voz = 0.341
	acciones = {
		"sorpresa": ["Te_vio", 1.0, 2.0, "pistolero_te_vio"], "gana": ["Celebra", 1.0, 5.3, "pistolero_celebra"], "burla": ["Burla", 1.0, 2.9, "pistolero_burla"],
		"balacera": ["Tiro_rapido", 1.0, 2.50, "pistolero_tiro_rapido"], "culatazo": ["Culatazo", 1.0, 2.30, "pistolero_culatazo"],
		"lazo": ["El_lazo", 1.0, 2.75, "pistolero_lazo"], "baila": ["Baila", 1.0, 2.75, "pistolero_baila"],
		"rodeo": ["Rodeo", 1.0, 3.95, "pistolero_rodeo"], "moneda": ["La_moneda", 1.0, 2.45, "pistolero_moneda"],
		"voltereta": ["Voltereta", 1.0, 2.60, "pistolero_voltereta"], "dinamita": ["Dinamita", 1.0, 3.85, "pistolero_dinamita"],
		"duelo": ["Duelo", 1.0, 3.45, "pistolero_duelo"], "espejismos": ["Espejismos", 1.0, 3.10, "pistolero_espejismos"],
		"manos": ["Manos_arriba", 1.0, 2.60, "pistolero_manos_arriba"], "espuelas": ["Espuelas_de_sol", 1.0, 2.85, "pistolero_espuelas"],
		"remolino": ["Remolino", 1.0, 3.00, "pistolero_remolino"], "aji": ["Aliento_de_aji", 1.0, 3.00, "pistolero_aji"],
		"reloj": ["Se_para_el_reloj", 1.0, 3.45, "pistolero_reloj"], "septimo": ["Septimo_tiro", 1.0, 4.20, "pistolero_septimo"],
		"rabieta": ["Rabieta", 1.0, 5.60, "pistolero_rabieta"],
	}
	voz = {"herido": ["pistolero_herido_1", "pistolero_herido_2", "pistolero_herido_3"], "alerta": [""], "muere": [""]}
	paso_sonido = "pistolero_paso"
	cuanto_cae = 6.2                   # hasta que sale el séptimo tiro
	rebote = 0.78
	humo = POLVO


func preparar(monstruo: Node3D, k: String) -> void:
	super(monstruo, k)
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
	_soga.clear()
	_puse.clear()
	for i in esq.get_bone_count():
		var n := esq.get_bone_name(i)
		if n.begins_with("FxSoga"):
			_soga.append([n.trim_prefix("FxSoga").to_int(), i])
		elif n == "FxLazo":
			_lazo = i
		elif n.begins_with("FxBala"):
			_fx.append([i, n, 1, n.trim_prefix("FxBala").to_int()])
		elif n.begins_with("Fx"):
			var suyo := false
			for q in ["FxFogon", "FxCasq", "FxSudor", "FxZeta", "FxNota", "FxCorazon", "FxAviso"]:
				suyo = suyo or n.begins_with(q)
			_fx.append([i, n, 0 if suyo else 2, 0])
	_soga.sort()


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
		if k in VIAJA and not _camino_libre(j, dist + (1.1 if k == "rodeo" else 0.0)):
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
	_etapa = -1
	_corre_ = 0.0
	_venia = 0.0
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
	_al_hombro = true
	super(contacto)


# ------------------------------------------------------------------ ayudas

func _se_mueve(accion: String) -> String:
	return str(QUE_SE_MUEVE.get(accion, "suelo"))


## Qué parte de lo que se corre el ataque le toca a algo que en la animación está en (x, z): lo que está a su lado se queda con él y lo que cae
## donde el jugador va entero, sin deformarse. Los huesos de los efectos (_animar) usan la misma cuenta: lo que se ve y lo que pega están en el mismo lugar.
func _parte(x: float, z: float) -> float:
	if _nombre in AVANZAN:
		return clampf((z - 0.45) / 1.05, 0.0, 1.0)
	if _nombre == "espejismos" and absf(x) > 0.5:
		return 1.0
	if _nombre == "dinamita":
		return clampf((z - 1.0) / 0.5, 0.0, 1.0)
	if _nombre == "moneda":
		return clampf((z - 0.60) / 0.6, 0.0, 1.0)
	return clampf((z - 0.66) / 0.14, 0.0, 1.0)


## De medidas del modelo (x a su izquierda, z adelante) al piso del mundo.
func _en(x: float, z: float) -> Vector3:
	var corre := _mas * (_parte(x, z) if _se_mueve(_nombre) == "suelo" else 1.0)
	var p := m.global_position - _sale + (_dir * (z + corre) + Vector3(_dir.z, 0, -_dir.x) * x) * float(m._escala)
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


# ------------------------------------------------------------------ el que atrapa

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
	if j != null:
		_preso = j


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

## Mira al jugador, fija la puntería, avisa en el piso y se acerca lo que haga falta. Los que pegan en varias tandas apuntan de nuevo antes de cada una.
func _preparar(accion: String) -> void:
	var etapas: Array = PLAN[accion]
	var k := 0
	for i in etapas.size():
		if _t >= float(etapas[i][0]):
			k = i
	var p: Array = etapas[k]
	if _t < float(p[1]):
		var j := _jugador()
		if j != null:
			m._mirar(_plano(j.global_position - m.global_position + _sale))      # (si ya se movió, desde donde empezó)
	elif _etapa < k:
		_etapa = k
		_fijar(accion, p)
	else:
		m._mirar(_dir)
	if _se_mueve(accion) == "cuerpo":
		_acomodar(accion, p)


func _fijar(accion: String, p: Array) -> void:
	var cuerpo := _se_mueve(accion) == "cuerpo"
	var j := _jugador()
	_desde = m.global_position - _sale
	var d := _plano(j.global_position - _desde) if j != null else _frente() * float(p[2])
	_dir = d.normalized() if d.length() > 0.1 else _frente()
	var falta := clampf(d.length() - float(p[2]) * float(m._escala), float(p[3]), float(p[4]))
	_venia = _corre_
	_corre_ = 0.0
	if not cuerpo:
		_corre_ = falta / float(m._escala)
	elif m.puede_mover_estados:
		for k in [1.0, 0.5]:
			if _celda_ok(_desde + _dir * falta * k, _desde):
				_corre_ = falta * k
				break
	_mas = _corre_ / float(m._escala) if cuerpo else _corre_      # las marcas, donde va a pegar
	_avisar(accion)
	if cuerpo:
		_mas = 0.0


## Se corre entre dos momentos de la animación. En Rulo y en la voltereta, además, el monstruo de verdad va con su cuerpo: se le pega donde está.
func _acomodar(accion: String, p: Array) -> void:
	var viaja: bool = accion in VIAJA
	if not viaja and (_t < float(p[1]) or _corre_ == 0.0):
		return
	var q := _desde
	if _t >= float(p[1]):
		q += _dir * _corre_ * smoothstep(float(p[5]), float(p[6]), _t)
	if viaja:
		_sale = _frente() * float(m._escala) * (_entre(RODEO_T, RODEO_Z, _t) if accion == "rodeo" else _entre(SALTO_T, SALTO_Z, _t))
		q += _sale
	m.global_position = Vector3(q.x, lerpf(m.global_position.y, _suelo(q), 0.3), q.z)
	if viaja:
		m._pivote.position = Vector3(-_sale.x, m._pivote.position.y, -_sale.z)


## Dónde va a caer todo, en cuanto deja de apuntar. (Lo que avisa más tarde, porque pega varias veces, lo marca cada ataque.)
func _avisar(accion: String) -> void:
	var t0 := float(PLAN[accion][_etapa][1])
	match accion:
		"balacera":
			if _etapa == 0:
				for i in ABANICO.size():
					_franja(_en(0.0, 0.55), _rayo(ABANICO[i], 2.55 + _mas), 0.15, float(BALAS["balacera"][i]) - t0)
			else:
				_franja(_en(0, 0.45), _en(0, 2.35), 0.34, 2.14 - t0)
		"culatazo":
			_marcar(_en(0, 1.55), 0.92, 1.70 - t0)
		"lazo":
			_marcar(_en(0, LEJOS), 0.74, 1.40 - t0)
		"rodeo":
			_franja(_en(0, 0.3 - _mas), _en(0, 3.35), 0.80, 1.80 - t0)
		"moneda":
			_marcar(_en(0, LEJOS), 0.50, 1.40 - t0)
			for s in [-0.80, 0.80]:
				_marcar(_en(s, LEJOS + 0.05), 0.42, 1.43 - t0)
		"voltereta":
			_marcar(_en(0, LEJOS), 0.98, 1.50 - t0)
		"dinamita":
			if _etapa == 1:
				_marcar(_en(0, LEJOS), 1.10, 3.10 - t0)
		"duelo":
			_franja(_en(0, 0.55), _en(0, 4.25), 0.46, 2.70 - t0)
		"espejismos":
			for i in COPIAS.size():
				var q := _copia(i)
				_franja(_en(q.x * 0.72, LEJOS + (q.y - LEJOS) * 0.72), _en(-q.x * 0.32, LEJOS - (q.y - LEJOS) * 0.32), 0.18, float(COPIAS_T[i]) - t0)
		"espuelas":
			if _etapa == 0:
				_marcar(_en(0, LEJOS), 0.66, 1.70 - t0)
				for s in [1.0, -1.0]:
					var a := _rueda(s, 0.06)
					for k in 4:
						var b := _rueda(s, 0.06 + 0.22 * float(k + 1))
						_franja(_en(a.x, a.y), _en(b.x, b.y), 0.15, 1.62 - t0)
						a = b
			else:
				_franja(_en(0, 0.60), _en(0, 3.05), 0.50, 2.40 - t0)
		"remolino":
			_franja(_en(0, 0.60), _en(0, 2.45), 0.62, 2.0 - t0)
		"aji":
			for g in [-22.0, -11.0, 0.0, 11.0, 22.0]:
				_franja(_en(0, 0.55), _rayo(g, 2.50 + _mas), 0.24, 1.60 - t0)
		"reloj":
			_marcar(_en(0, LEJOS), 1.02, 2.70 - t0)
		"rabieta":
			_marcar(_en(0, LEJOS), float(DESCARGAS[_etapa][1]) + 0.04, float(DESCARGAS[_etapa][0]) - t0)


## El punto que está a `largo` bloques de él, `grados` hacia un lado de donde apunta.
func _rayo(grados: float, largo: float) -> Vector3:
	var p := m.global_position - _sale + _dir.rotated(Vector3.UP, deg_to_rad(grados)) * largo * float(m._escala)
	p.y = _suelo(p)
	return p


## Dónde se para cada espejismo (x, z del modelo): a dos bloques del jugador, dos por cada lado.
func _copia(i: int) -> Vector2:
	var a := deg_to_rad(float(COPIAS[i]))
	return Vector2(sin(a) * 2.0, LEJOS - cos(a) * 2.0)


## Por dónde va una de las dos ruedas de sol que dan la vuelta (u: 0 = sale, 1 = llega).
func _rueda(s: float, u: float) -> Vector2:
	return Vector2(s * (0.42 + 1.05 * sin(PI * pow(u, 0.9)) * (1.0 - u * u * u) - 0.42 * u * u), 0.45 + (LEJOS - 0.45) * pow(u, 1.15))


# ------------------------------------------------------------------ cada ataque

func _paso(accion: String, _delta: float) -> void:
	if PLAN.has(accion):
		_preparar(accion)
	match accion:
		"balacera":
			for i in ABANICO.size():
				if _pasa(BALAS["balacera"][i]):
					_sacudir(0.03, 0.08)
					_bala_en(_en(0.0, 0.5), _rayo(ABANICO[i], 2.55 + _mas), 0.24, 0.32)
			if _pasa(2.15):
				_sacudir(0.14, 0.25)
				if _bala_en(_en(0, 0.45), _en(0, 2.35), 0.42, 0.9):
					_empujar(0.32, 1.8, m.global_position)
				if _alcanzo:
					_volar(_jugador(), 0.42, 0.6)
		"culatazo":
			if _pasa(0.60):
				_pegar(_en(0, 1.50), 0.68, 0.3)
			if _pasa(1.10):
				_pegar(_en(0, 1.55), 0.68, 0.35)
			if _pasa(1.70):
				_levantar(_en(0, 1.62), 0.8, SOL)
				_sacudir(0.14, 0.25)
				if _pegar(_en(0, 1.58), 0.84, 0.95):
					_empujar(0.32, 1.9, m.global_position)
				if _alcanzo:
					_volar(_jugador(), 0.42, 0.6)
		"lazo":
			_enlaza()
		"baila":
			for i in PASOS.size():
				var c := _en(PASOS[i][0], LEJOS + PASOS[i][1])
				if _pasa(float(BALAS["baila"][i]) - 0.44):
					_marcar(c, 0.50, 0.44)
				if _pasa(float(BALAS["baila"][i]) + 0.06):
					_sacudir(0.04, 0.1)
					if _pegar(c, 0.48, 0.28) and i == 5:
						_empujar(0.2, 0.7, m.global_position)
					if _alcanzo:
						_volar(_jugador(), 0.24, 0.28)                 # ¡baila!
		"rodeo":
			sube = 0.66 * smoothstep(1.02, 1.28, _t) * (1.0 - smoothstep(3.10, 3.36, _t))
			if _pasa(2.02):
				_franja(_en(0, 0.1), _en(0, 3.2), 0.80, 0.62)
			if _t > 1.40 and _t < 3.0:
				var ida := _t < 2.2
				if _pegar(m.global_position + _frente() * (0.30 if ida else -0.10) * float(m._escala), 0.78, 0.95 if ida else 0.75, "ida" if ida else "vuelta"):
					_empujar(0.28, 0.9, m.global_position - _dir * (0.8 if ida else -0.8))
					_sacudir(0.14, 0.25)
				if _alcanzo:
					_volar(_jugador(), 0.42, 0.7)
		"moneda":
			if _pasa(1.40):
				_sacudir(0.08, 0.15)
				_levantar(_en(0, LEJOS), 0.5, SOL)
				_pegar(_en(0, LEJOS), 0.46, 1.5, "cae")
			if _pasa(1.43):
				for s in [-0.80, 0.80]:
					_levantar(_en(s, LEJOS + 0.05), 0.4, SOL)
					_pegar(_en(s, LEJOS + 0.05), 0.38, 1.0, "cae")
		"voltereta":
			sube = _entre(SALTO_T, SALTO_Y, _t)
			if _pasa(1.50):
				var c: Vector3 = m.global_position
				_levantar(c, 1.2)
				_sacudir(0.20, 0.35)
				if _pegar(c, 0.92, 1.75):
					_empujar(0.28, 1.1, c - _dir * 0.3)
				if _alcanzo:
					_aplastar(_jugador(), Vector3(1.40, 0.45, 1.40))
		"dinamita":
			if _pasa(3.10):
				var c := _en(0, LEJOS)
				_levantar(c, 1.7)
				_sacudir(0.28, 0.5)
				if _pegar(c, 1.06, 2.1):
					_empujar(0.38, 2.4, c - _dir * 0.5)
				if _alcanzo:
					_volar(_jugador(), 0.60, 1.3)
		"duelo":
			for t in [0.60, 1.0, 1.40, 1.80]:                    # tac... tac...
				if _pasa(t):
					_sacudir(0.03, 0.08)
			if _pasa(2.72):
				_sacudir(0.26, 0.4)
				if _pegar(_en(0, 0.5), 0.48, 2.2, "", _en(0, 4.20)):
					_empujar(0.38, 2.6, m.global_position)
				if _alcanzo:
					_volar(_jugador(), 0.52, 0.8)
		"espejismos":
			for i in COPIAS.size():
				if _pasa(float(COPIAS_T[i]) + 0.08):
					var q := _copia(i)
					_bala_en(_en(q.x * 0.72, LEJOS + (q.y - LEJOS) * 0.72), _en(-q.x * 0.32, LEJOS - (q.y - LEJOS) * 0.32), 0.32, 0.25)
			if _pasa(1.92):
				_franja(_en(0, 0.55), _en(0, 2.35), 0.30, 0.68)      # el de verdad tira último
			if _pasa(2.66):
				_sacudir(0.12, 0.2)
				if _bala_en(_en(0, 0.5), _en(0, 2.35), 0.38, 0.85):
					_empujar(0.28, 1.4, m.global_position)
				if _alcanzo:
					_volar(_jugador(), 0.36, 0.4)
		"manos":
			for f in FILAS:
				if _pasa(maxf(float(f[0]) - 0.62, 0.52)):
					_marcar(_en(0, f[1]), float(f[2]) + 0.04, float(f[0]) - maxf(float(f[0]) - 0.62, 0.52))
				if _pasa(f[0]):
					var ultima := float(f[0]) > 1.6
					var c := _en(0, f[1])
					_levantar(c, 1.0 if ultima else 0.6)
					_sacudir(0.16 if ultima else 0.07, 0.25)
					if _pegar(c, f[2], 1.5 if ultima else 0.4) and ultima:
						_empujar(0.24, 0.8, m.global_position)
					if _alcanzo:
						_volar(_jugador(), 0.70 if ultima else 0.3, 1.3 if ultima else 0.4)
		"espuelas":
			_espuelas()
		"remolino":
			_remolino()
		"aji":
			_aji()
		"reloj":
			if _pasa(0.58):
				_sacudir(0.05, 0.12)
			if _pasa(2.77):
				var c := _en(0, LEJOS)
				_levantar(c, 1.1, VENENO)
				_sacudir(0.20, 0.35)
				if _pegar(c, 0.96, 2.0):
					_empujar(0.30, 1.3, c - _dir * 0.5)
				if _alcanzo:
					_volar(_jugador(), 0.42, 0.7)
		"septimo":
			_septimo()
		"rabieta":
			_rabieta()


## Una bala: le pega al que esté en la línea que va de `a` a `b`.
func _bala_en(a: Vector3, b: Vector3, r: float, mult: float) -> bool:
	return _pegar(a, r, mult, "", b)


## Lo pesca, le da un tirón y lo tiene quieto: aturdido de 1 segundo. El nudo se suelta solo.
func _enlaza() -> void:
	if _pasa(1.40) and _pegar(_en(0, LEJOS), 0.70, 0.3):
		_encerrar()
	if _lo_atrapo and _preso == null and _t < 2.40:
		_atrapar(_jugador())
	if _preso == null or not _lo_tiene(2.40):
		return
	m._mirar(_plano(_preso.global_position - m.global_position))
	if _pasa(1.62):                                              # el tirón: lo trae hasta dejarlo a un paso
		var d := _plano(_preso.global_position - m.global_position).length()
		_sacudir(0.08, 0.15)
		_pegar(_preso.global_position, 1.0, 0.45)
		if _preso != null and d > 1.35:
			_empujar(0.24, minf(1.6, d - 1.30), _preso.global_position + _plano(_preso.global_position - m.global_position).normalized())
	if _t >= 2.40:
		_pegar(_preso.global_position, 1.0, 0.4)
		_soltar_preso(false)


## Las dos de los lados se le juntan encima y la tercera va derecho.
func _espuelas() -> void:
	for i in 2:
		var sale := 0.60 + 0.20 * i
		if _t > sale + 0.15 and _t < 1.74:
			var q := _rueda(1.0 if i == 0 else -1.0, clampf((_t - sale) / (1.70 - sale), 0.0, 1.0))
			if _pegar(_en(q.x, q.y), 0.44, 0.35, "lado%d" % i):
				_sacudir(0.06, 0.15)
	if _pasa(1.70):
		_levantar(_en(0, LEJOS), 0.8, SOL)
		_pegar(_en(0, LEJOS), 0.62, 0.3)
	if _t > 1.80 and _t < 3.05:
		var c := _en(0, minf(0.55 + 1.714 * (_t - 1.70), 3.05))
		if _pegar(c, 0.48, 0.9, "derecho"):
			_sacudir(0.10, 0.2)
			_empujar(0.28, 1.3, c - _dir)
		if _alcanzo:
			_volar(_jugador(), 0.36, 0.4)


## La tolvanera va hasta él, da vueltas en ese lugar un rato y se aleja.
func _remolino() -> void:
	if _t < 1.50 or _t > 2.75:
		return
	var c := _en(0.0, lerpf(0.55, LEJOS, smoothstep(1.50, 2.0, _t)))
	if _pegar(c, 0.58, 1.0, "sube"):
		_sacudir(0.10, 0.3)
	if _alcanzo:
		_volar(_jugador(), 0.95, 1.4)                             # sube dando vueltas y lo suelta
	if _t > 2.40 and _pegar(c, 0.58, 0.6, "sigue"):
		_empujar(0.30, 1.2, m.global_position)


## Cuatro bocanadas en un abanico: el que se para a su costado no se quema.
func _aji() -> void:
	for i in LLAMAS_T.size():
		if _pasa(LLAMAS_T[i]):
			_sacudir(0.05, 0.2)
			var j := _jugador()
			if j == null:
				return
			var d := _plano(j.global_position - m.global_position) / float(m._escala)
			var a := absf(wrapf(atan2(d.x, d.z) - atan2(_dir.x, _dir.z), -PI, PI))
			if d.length() < 2.55 and (a < deg_to_rad(27.0) or d.length() < 0.6) and _pegar(j.global_position, 1.0, 0.42) and i == 3:
				_empujar(0.24, 1.0, m.global_position)


## Uno, dos, tres, cuatro, cinco, seis... ¿Seis? Y el siete es la cola: revienta todo lo que quedó adentro de las seis puntas.
func _septimo() -> void:
	for i in PUNTAS.size():
		var a := deg_to_rad(float(PUNTAS[i]))
		var c := _en(sin(a) * 0.92, LEJOS + cos(a) * 0.92)
		var t := float(BALAS["septimo"][i])
		if _pasa(maxf(t - 0.42, 0.26)):
			_marcar(c, 0.32, t - maxf(t - 0.42, 0.26))
		if _pasa(t + 0.06):
			_sacudir(0.04, 0.1)
			_pegar(c, 0.32, 0.3)
	if _pasa(2.56):
		_marcar(_en(0, LEJOS), 1.10, 3.46 - 2.56)
	if _pasa(3.46):
		var c := _en(0, LEJOS)
		_levantar(c, 1.8, VENENO)
		_sacudir(0.32, 0.55)
		if _pegar(c, 1.06, 2.6):
			_empujar(0.38, 2.0, c - _dir * 0.6)
		if _alcanzo:
			_volar(_jugador(), 0.60, 1.3)


## «¡MI SOMBRERO!»: alguien le hizo un hoyo. Tres descargas, cada una más ancha, clic, clic... y la cola. Después Rulo lo calma.
func _rabieta() -> void:
	for i in DESCARGAS.size():
		var d: Array = DESCARGAS[i]
		var cola := i == 3
		if _pasa(float(d[0]) + (0.08 if cola else 0.05)):
			var c := _en(0, LEJOS)
			_levantar(c, 0.6 + 0.35 * i, VENENO if cola else SOL)
			_sacudir(0.10 + 0.05 * i, 0.3)
			if _pegar(c, d[1], d[2]) and cola:
				_empujar(0.34, 1.9, m.global_position)
			if _alcanzo and cola:
				_volar(_jugador(), 0.45, 0.8)
			return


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


## Lo que dice en este pedacito de la animación. Las gracias, solo si se lo ve de cerca: con varios en el mismo claro sería una feria.
func _hablar(antes: float, ahora: float) -> void:
	if not DICE.has(_clip) or not _se_ve or _tam < (0.09 if _que == GESTO else 0.03):
		return
	for d in DICE[_clip]:
		if antes < float(d[0]) and ahora >= float(d[0]):
			Globo.decir(_mundo(), m, (alto + 0.36) * float(m._escala), str(d[1]), bool(d[2]), float(d[3]), float(d[4]))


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


## Se le pasó: una vuelta a la pistola, a la funda, y el poncho otra vez en su lugar.
func _andar(delta: float) -> void:
	if _en_pelea():
		_al_hombro = true
	elif _al_hombro and _v <= 0.3 and m._estado == "paseo":
		_al_hombro = false
		if _se_ve:
			_una_vez("Se_calma", GESTO, 0.16, 1.0)
			_sonar("pistolero_se_calma", 0.0, 1.0, 14.0)
			if not m.replica:
				m._espera = maxf(float(m._espera), _fin + 0.2)
			return
	super(delta)


## Corre lo que cae hasta donde está el jugador. Las balas salen de su pistola y llegan corridas; el fogonazo y los casquillos se quedan con él.
func _animar(delta: float) -> void:
	super(delta)
	if not _se_ve and m._estado != "ko":
		return
	if _que != ACCION or not PLAN.has(_nombre) or _etapa < 0:
		_reponer()
		return
	var p: Array = PLAN[_nombre][_etapa]
	var u := smoothstep(float(p[5]), float(p[6]), _t)
	var salta := _nombre == "voltereta"
	var va := 0.0
	var y := 0.0
	if _se_mueve(_nombre) == "suelo":
		va = lerpf(_venia, _corre_, u)
		if absf(va) > 0.3:                                       # si el piso de allá está más alto o más bajo
			y = clampf(_suelo(_en(0, LEJOS)) - m.global_position.y, -1.6, 1.6) / float(m._escala)
	elif salta:
		va = _corre_ / float(m._escala) * (1.0 - u)              # lo que le falta para llegar: las balas ya caen allá
	if _nombre == "lazo":
		_tender_lazo(va, y)
	if va == 0.0:
		_reponer()
		return
	for f in _fx:
		if int(f[2]) == 0 and _nombre != "espejismos":
			continue
		if esq.get_bone_pose_scale(f[0]).x < 0.05:
			continue
		var r := _en_reposo(f[0])
		var q := _parte(r.x, r.z)
		if int(f[2]) == 1:
			q = maxf(_vuelo(int(f[3])), q if _nombre in ["espejismos", "moneda"] and int(f[3]) != 5 else 0.0)
		elif int(f[2]) == 0:
			q = 1.0 if absf(r.x) > 0.6 else 0.0                  # los fogonazos de los espejismos, con ellos
		elif str(f[1]).begins_with("FxHumo"):
			q *= clampf((r.z - 1.15) / 0.3, 0.0, 1.0)
		if salta and int(f[2]) == 2 and r.z < 0.6:               # la polvareda de donde saltó se queda ahí
			_correr_hueso(f[0], Vector3(0, 0, -(_corre_ / float(m._escala)) * u))
			continue
		_correr_hueso(f[0], Vector3(0, y * q, va * q))


## Cuánto lleva volado una bala (0 = en el cañón, 1 = llegó).
func _vuelo(n: int) -> float:
	var ts: Array = BALAS.get(_nombre, [])
	if n >= ts.size():
		return 1.0
	if float(ts[n]) < 0.0:
		return 1.0
	var cola := (_nombre == "balacera" and n == 6) or (_nombre == "septimo" and n == 7) or (_nombre == "rabieta" and n == 9)      # la de la cola sale de más atrás
	return clampf((_t - float(ts[n])) / (0.18 if cola else 0.08), 0.0, 1.0)


## La soga va de la pinza al lazo, esté donde esté el jugador; mientras lo tiene, el lazo va con él.
func _tender_lazo(va: float, y: float) -> void:
	if _lazo < 0 or _soga.is_empty() or esq.get_bone_pose_scale(_lazo).x < 0.02:
		return
	var l := _en_reposo(_lazo)
	var corre := Vector3(0, y, va) * _parte(l.x, l.z)
	if _preso != null and is_instance_valid(_preso):
		var d: Vector3 = (_plano(_preso.global_position - m.global_position) / float(m._escala)).rotated(Vector3.UP, -modelo.rotation.y)
		corre = Vector3(d.x, y, d.z) - Vector3(l.x, 0, l.z)
	if corre.length() < 0.02:
		return
	_correr_hueso(_lazo, corre)
	if esq.get_bone_pose_scale(_soga[0][1]).x < 0.05:
		return
	var a := _en_reposo(_soga[0][1])                             # el primer tramo nace en la pinza
	var b := l + corre - Vector3(0, 0, 0.30 * signf(l.z + corre.z))
	var largo := a.distance_to(b)
	var n := clampi(ceili(largo / 0.20), 1, _soga.size())
	var flojo := 0.05 + 0.05 * largo * (1.0 - clampf((_t - 1.40) / 0.2, 0.0, 1.0))
	for i in _soga.size():
		var h: int = _soga[i][1]
		if i >= n:
			esq.set_bone_pose_scale(h, Vector3.ONE * 0.002)
			continue
		var p0 := a.lerp(b, float(i) / n) - Vector3(0, flojo * 4.0 * (float(i) / n) * (1.0 - float(i) / n), 0)
		var p1 := a.lerp(b, float(i + 1) / n) - Vector3(0, flojo * 4.0 * (float(i + 1) / n) * (1.0 - float(i + 1) / n), 0)
		var medio := (p0 + p1) * 0.5
		var d := p1 - p0
		_puse[h] = [_en_reposo(h), medio]
		esq.set_bone_pose_position(h, medio)
		esq.set_bone_pose_rotation(h, Quaternion(Basis.looking_at(-d.normalized(), Vector3.UP if absf(d.normalized().y) < 0.95 else Vector3.RIGHT)))
		esq.set_bone_pose_scale(h, Vector3.ONE * maxf(0.4, d.length() / 0.184 * 1.06))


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
		_sonar("pistolero_muere")
	else:
		_hablar(antes * r_muerte, _muerto * r_muerte)
