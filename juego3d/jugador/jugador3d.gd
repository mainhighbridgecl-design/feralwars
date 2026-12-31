extends CharacterBody3D
## Jugador 3D: modelos de vóxeles de arte3d/personajes/<raza>/{quieto,camina1,camina2}.glb.
## Se mueve con el joystick del HUD o, en PC, con WASD / flechas (relativo a la cámara), gira suave hacia donde camina
## (8 direcciones). Caminando sube solo desniveles de 1 bloque (sube_caminando); para 2 o más hay que SALTAR
## (Espacio en PC, botón de salto en el celular): sube hasta valores()["salto"] bloques (según la raza y la agilidad).
## Montura (G en PC, botón de montura en el celular): ver "montura" más abajo.

signal golpe_dado(objetivo: Node, danio: int)
signal vida_cambiada(actual: int, maximo: int)
signal derrotado                   # la vida llegó a 0 por un monstruo
signal montura_cambiada(id: String) # montó ("lince", "lobo"...) o se bajó ("")

const Ninja := preload("res://juego3d/habilidades/ninja.gd")
const Samurai := preload("res://juego3d/habilidades/samurai.gd")
const CartasCombate := preload("res://juego3d/combate/cartas_combate.gd")
const Razas := preload("res://juego3d/jugador/razas.gd")
const Clases := preload("res://juego3d/progresion/clases.gd")
## Con preload (y no el class_name): así funciona aunque la caché de clases de .godot no esté al día.
const Ataque := preload("res://juego3d/combate/ataque_basico.gd")
const Geometria := preload("res://juego3d/combate/geometria_combate.gd")
const GolpeArma := preload("res://juego3d/habilidades/golpe_arma.gd")
const Son := preload("res://juego3d/audio/son.gd")
const Estrellas := preload("res://juego3d/combate/estrellas.gd")
const Montura := preload("res://juego3d/jugador/montura.gd")
const MonturasMaine := preload("res://prototipos/monturas_maine.gd")
const Vivo := preload("res://juego3d/jugador/personaje_vivo.gd")

const VELOCIDAD := 3.0            # bloques por segundo
const GRAVEDAD := 30.0
const GIRO := 14.0                # rapidez del giro suave
const SUAVIZADO_SUBIDA := 14.0    # el modelo sube el escalón suave aunque el cuerpo salte
const TIEMPO_PASO := 0.16
const ALCANCE_ATAQUE := 1.6
const ENFRIAMIENTO_ATAQUE := 1.0  # ~1 golpe por segundo; la velocidad de ataque (stats, equipo, habilidades) lo acorta
## Animación del ataque básico (cuadros ataque1 = preparación, ataque2 = golpe) al ritmo del enfriamiento:
## dura ANIM_ATAQUE del enfriamiento, el daño entra al pasar a ataque2 (PREPARACION de la animación).
const ANIM_ATAQUE := 0.8
const PREPARACION := 0.4
## Dos armas: el golpe derecho entra a esta fracción de la animación (cuadro ataque1) y el izquierdo a esta otra
## (cuadro ataque2, que empieza en CAMBIO_DOS_ARMAS).
const GOLPES_DOS_ARMAS := [0.18, 0.62]
const CAMBIO_DOS_ARMAS := 0.45
const DANIO_MIN := 60             # sin progresión (jugador remoto de prueba)
const DANIO_MAX := 80

@export var raza := "gato_maine_coon"      # su cuerpo
var clase_id := ""                         # la clase que eligió ("" = la de siempre de su raza): poner_equipo la toma de su progreso
var oficio: String:                        # "gato_" + la casa de su clase (clases.gd): con ese nombre se busca todo lo de su arma
	get:
		return raza if clase_id == "" else Clases.oficio(raza, clase_id)
@export var sexo := "macho"         # "macho" o "hembra": cambia solo el modelo (razas.gd)
var cara := {"ojos": 0, "boca": 0}   # ojos y boca elegidos al crear el personaje (Razas.cara_de)
const SALTO_SIN_PROGRESO := 2.4  # bloques (jugador de prueba sin progresión)
var modo_ninja := ""                  # Ninja (Husky): "shuriken" o "ninjato" en el ataque en curso
var _pedir_salto := false
var _mirada_fija_hasta := 0.0
var _hab := [-100.0, 0.2, 1, 0.3]
var pose_forzada := -1            # cuadro que se queda puesto (el arco tensado del Disparo cargado); -1 = ninguno
var mundo: Node = null            # para saber qué suelo pisa (pasos)
var _critico := false             # el último daño tirado fue crítico (sonido de impacto crítico)    # animación de una habilidad de arma: [inicio s, golpe en s, veces, cada s]     # tras una habilidad que lo pone junto al objetivo: no se gira al caminar
var _en_el_aire := false
## Vuelo (monturas que vuelan, Montura.vuela): el salto despega; mantener Espacio (PC) o el botón de saltar
## (celular) sube, soltarlo planea hacia abajo hasta aterrizar. Se vuela por todo el mapa: los muros invisibles
## sobre el agua y la lava no frenan al que vuela (sobre el agua no aterriza: planea a ras hasta llegar a tierra),
## y si no hay suelo debajo (fuera del mapa) no baja. Solo un techo alto: ALTURA_VUELO bloques sobre el suelo.
const VUELO_SUBIDA := 5.0         # bloques por segundo
const VUELO_BAJADA := 1.8
const ALTURA_VUELO := 60.0
var volando := false
var _subiendo := false             # volando con el salto apretado: la montura aletea (si no, planea)
var salto_tactil := false         # el botón de saltar del celular está apretado (hud.salto_soltado lo suelta)
var _techo_vuelo := 0.0
var _sin_suelo := false           # volando sin suelo debajo: no baja
var _muros_ignorados: Array[Node] = []   # muros invisibles (agua, lava) que atraviesa volando

var entrada := Vector2.ZERO       # joystick (espacio de pantalla, largo 0..1)
var camara: Camera3D = null
var _modelos: Array[Node3D] = []
var _calidad_visual := 0                 # 0 máximo .. 3 celulares antiguos (lo pone CalidadAuto)
var _angulo := 0.0
var _moviendo := false
var _respiracion := 0.0
var _rumbo_visual := 0.0
var _balanceo := 0.0
var _fatiga := 0.0
var _max_visual := 0
const Esqueleto := preload("res://juego3d/astra/esqueleto.gd")
const PoseOciosa := preload("res://juego3d/jugador/pose_ociosa.gd")
var _ocio: PoseOciosa = null       # pose ociosa (en cuatro patas: se lame, se rasca...), ver pose_ociosa.gd
var _ocio_visible := false
var _esqueleto: Esqueleto
var _por_piezas := false
var _t_paso := 0.0
var _paso := 0
var _enfriamiento := 0.0
var _t_ataque := 0.0              # tiempo que queda de la animación de ataque
var _dur_ataque := 0.0
# --- aviso de ataque (avance 13 de Infinall) ---
var _mat_arma: ShaderMaterial = null    # material del arma equipada (brillo_extra)
var _brillo_arma_base := 0.6            # valor en reposo (razas.gd lo pone en 0.6)
var _brillo_arma := 0.6
var _impacto: Node3D = null       # objetivo que recibe el golpe al pasar a ataque2
var _danio_pendiente := 0
var _critico_pendiente := false
var cuadro_activo := 0           # cuadro que se ve (Razas.CUADROS): el arma en primera persona lo copia
var rarezas_equipo := {}          # {slot: rareza} puesto (para el arma en primera persona)


## Para el ataque básico: la raza si lleva arma; sin arma, "zarpazo" (todos rasguñan).
## El arma que cambia de forma (Beagle) suma la forma: "perro_beagle_pistolas", "perro_beagle_rifle".
func raza_ataque() -> String:
	if not rarezas_equipo.has("arma"):
		return Ataque.raza_sin_arma(oficio)
	return Ataque.raza_con_modo(oficio, modo_arma)


## Forma del arma del Beagle ("" escopeta, "pistolas", "rifle"): la pone la última habilidad que usó (lanzador.gd)
## y cambia el modelo, el ataque básico y el arma en primera persona. La red la manda ("ma").
var modo_arma := ""


## Clases de magia con su arma puesta: el elemento del golpe básico ("" si no aplica). Es el de la última habilidad que usó.
var _elemento := ""


func elemento_golpe() -> String:
	if progreso == null or not Ataque.magica(raza_ataque()):
		return ""
	return _elemento if _elemento != "" else progreso.elemento_inicial()


## La llama lanzador.gd al usar una habilidad con elemento. Si cambia, el arma suelta chispas de ese color y lo dice.
func poner_elemento(e: String) -> void:
	e = GolpeMagico.normal(e)
	if progreso == null or not progreso.golpe_magico().has(e):
		return
	var antes := elemento_golpe()
	_elemento = e
	if elemento_golpe() != antes and is_inside_tree():
		var c := GolpeMagico.color(e)
		Kit.estallido(get_tree().current_scene, global_position + Vector3(0, 1.2, 0) + frente_modelo() * 0.4, [c, c.lightened(0.5)], 12, 2.2, 0.35, 0.08)
		Kit.texto(get_tree().current_scene, global_position + Vector3(0, 2.7, 0), "Golpe de " + GolpeMagico.nombre(e, progreso.clase()), c, 36, 0.8)


func poner_modo_arma(m: String) -> void:
	if not Razas.MODOS_ARMA.has(oficio) or m == modo_arma or not (m == "" or m in Razas.MODOS_ARMA[oficio]):
		return
	modo_arma = m
	if vivo != null:
		vivo.poner_modo(m)
	elif _por_piezas:
		var cuadro := cuadro_activo
		poner_equipo(rarezas_equipo)
		for i in _modelos.size():
			_modelos[i].visible = i == cuadro
	if rarezas_equipo.has("arma"):
		Kit.estallido(get_tree().current_scene, global_position + Vector3(0, 0.9, 0) + frente_modelo() * 0.4,
				[Color(0.75, 0.75, 0.73), Color(0.55, 0.56, 0.6), Color(1.0, 0.85, 0.45)], 12, 2.2, 0.35, 0.08)
		Son.ef("cambio_arma", global_position + Vector3(0, 1, 0))
var punto_ataque := Vector3.ZERO  # adonde va el último ataque (la red lo manda: los demás ven el proyectil)
var _soltar_pendiente := false
var _golpes_pendientes: Array = []   # dos armas: fracciones de la animación en que entra cada golpe
var golpes := 0                   # ataques hechos (la red lo manda para que los demás vean la animación)
var ko := false                   # KO: tumbado con estrellitas, no se mueve ni ataca
var _estrellas: Node3D = null
var progreso: Progresion = null   # stats del personaje (juego3d/progresion/progresion.gd)
var vida := -1.0                  # vida actual contra monstruos (-1 = llena al empezar)
var _sin_danio := 0.0
## Recuperación de vida: poca y fija según el nivel (no según la vida máxima, y sin el arranque rápido al salir de
## combate): REGENERA_BASE + REGENERA_POR_NIVEL × nivel por segundo; la mitad los REGENERA_TRAS s después de un golpe.
const REGENERA_TRAS := 4.0
const REGENERA_BASE := 1.0
const REGENERA_POR_NIVEL := 0.1          # nivel 1: 1,1/s · nivel 25: 3,5/s · nivel 50: 6/s
const REGENERA_EN_COMBATE := 0.5

# habilidades y efectos de estado (juego3d/habilidades/): los escriben Lanzador y Estados
var lanzador: Node = null         # Lanzador: maná, enfriamientos y mejoras activas
var mascota: Node = null          # la que lo acompaña (juego3d/mascotas/companera.gd), o null
var mult_estados := 1.0           # frenado
var puede_mover_estados := true   # congelado, aturdido, derribado, enredado
var puede_atacar_estados := true
var mult_cadencia_estados := 1.0  # pulgas (Maldición de pulgas): ataca más lento
var fallo_estados := 0.0          # cegado: probabilidad de fallar el golpe
var control_externo := false      # una habilidad lo está moviendo (embestida, salto, teletransporte)
var invisible := false            # los monstruos no lo ven
var inderribable_hasta := 0.0
var inmune_hasta := 0.0           # no lo frenan, aturden ni derriban (Imparable)

# montura (juego3d/jugador/montura.gd)
const COMBATE_MONTURA := 5.0      # segundos sin dar ni recibir golpes antes de poder montar
var montura := ""                 # id de la montura en la que va ("" = a pie); la red lo manda a los demás
var _montura: Montura = null
var _combate_hasta := 0.0

var vivo: Vivo = null             # el modelo con esqueleto, si su raza ya lo tiene (null: cuadros de vóxeles)
var _kit: Node3D:                 # estados.gd: el que se marea y se cae solo no lleva estrellitas ni se tumba
	get:
		return vivo

@onready var modelo: Node3D = $Modelo


func _ready() -> void:
	add_to_group("jugador")                               # el de esta pantalla: los demás personajes con esqueleto también lo saludan
	vida_cambiada.connect(func(_v: int, maximo: int): _max_visual = maximo)
	_modelos = Razas.cargar_modelos(raza, modelo, sexo, cara)
	_tomar_vivo()
	poner_calidad_visual(_calidad_visual)
	_ajustar_jinete()
	# mirando hacia abajo-izquierda de la pantalla al empezar (como frente_izq)
	_angulo = 0.0
	modelo.rotation.y = _angulo


## Cambia la raza, el sexo y la cara (los modelos). c: {"ojos": n, "boca": n}.
func poner_raza(r: String, s := "macho", c := {}) -> void:
	raza = r
	sexo = Razas.sexo_valido(s)
	cara = Razas.cara_de(c)
	_esqueleto = null
	_por_piezas = false
	for m in _modelos:
		m.queue_free()
	_modelos = Razas.cargar_modelos(raza, modelo, sexo, cara)
	_tomar_vivo()
	poner_calidad_visual(_calidad_visual)
	desmontar()
	_ajustar_jinete()


## El modelo con esqueleto que vino con los cuadros (si su raza lo tiene): se le dice quién lo maneja.
func _tomar_vivo() -> void:
	vivo = Vivo.de(_modelos)
	if vivo != null:
		vivo.es_mio = true
		vivo.poner_quien(self)


## Lo que su modelo con esqueleto necesita saber, en cada cuadro (personaje_vivo.gd).
func contar_a(v: Vivo) -> void:
	v.moviendo = _moviendo and not control_externo
	v.rapidez = Vector2(velocity.x, velocity.z).length()
	v.suelo = is_on_floor() or volando
	v.vy = velocity.y
	v.ko = ko
	v.vida = vida
	v.vida_max = float(_max_visual) if _max_visual > 0 else float(vida_max())
	v.golpes = golpes
	v.dur_ataque = _dur_ataque
	v.de_lejos = modo_ninja == "shuriken"
	v.montado = _montura != null
	v.monta_corre = _moviendo
	v.transform = _montura.asiento * Transform3D(Basis.IDENTITY, Vector3(0, Vivo.SOBRE_SILLA, 0)) if _montura != null else Transform3D.IDENTITY
	v.preparando = pose_forzada >= 0 or (lanzador != null and lanzador.casteando())
	v.control = control_externo
	v.borrado = invisible
	v.tensando = lanzador.tension() if lanzador != null else -1.0
	v.estados = Vivo.Estados.si_hay(self)
	if _t_ataque > 0.0 and is_instance_valid(_impacto):
		v.enemigo_cerca = _impacto
	elif v.enemigo_cerca != null and (not v.en_pelea() or not _sigue_cerca(v.enemigo_cerca)):
		v.enemigo_cerca = null


func _sigue_cerca(o) -> bool:
	return is_instance_valid(o) and _vivo(o) and global_position.distance_to((o as Node3D).global_position) < 7.0


## Cuánto más alto que un gato común es su modelo (el Maine Coon es el más grande): sube el nombre, los avisos y la cámara.
func sobra() -> float:
	return vivo.sobra() if vivo != null and is_instance_valid(vivo) else 0.0


## Una pisada de su modelo con esqueleto.
func pisar() -> void:
	if is_on_floor() and _montura == null:
		Son.ef(sonido_paso(), global_position, -4.0)


var _efectos: Node3D = null


## Cambia la calidad visual de los materiales del personaje (0 máximo .. 3 casi plano).
## La llama CalidadAuto para celulares antiguos.
var _materiales_pose: Array[ShaderMaterial] = []

func poner_calidad_visual(nivel: int) -> void:
	_calidad_visual = clampi(nivel, 0, 3)
	if vivo != null:
		vivo.poner_calidad(_calidad_visual)
	if vivo == null and _por_piezas and _calidad_visual<=1 and _esqueleto==null and not _modelos.is_empty():
		_esqueleto = Esqueleto.new()
		_modelos[0].add_child(_esqueleto)
		_esqueleto.preparar(raza)
	if _esqueleto:
		_esqueleto.activar(_calidad_visual<=1)
	_materiales_pose.clear()
	for raiz in _modelos:
		if raiz == null or not is_instance_valid(raiz):
			continue
		for mi in raiz.find_children("*", "MeshInstance3D", true, false):
			# la sombra del personaje sigue la calidad: solo en 0 y 1 (en 2 y 3 el sol tampoco tiene sombras)
			(mi as MeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if _calidad_visual < 2 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			var mat := (mi as MeshInstance3D).material_override as ShaderMaterial
			if mat != null:
				mat.set_shader_parameter("calidad", _calidad_visual)
				if not _materiales_pose.has(mat):
					_materiales_pose.append(mat)
	if _montura != null:
		_montura.poner_calidad_visual(_calidad_visual)


## Viste al personaje con lo que lleva puesto ({slot: rareza}): cuerpo sin arma + piezas de equipo.
## Épico y legendario además sueltan partículas; el legendario lleva su propia luz.
func poner_equipo(rarezas: Dictionary) -> void:
	_esqueleto = null
	for m in _modelos:
		m.queue_free()
	_por_piezas = true
	rarezas_equipo = rarezas.duplicate()
	if progreso != null and progreso.clase_id != clase_id:      # estrena clase (o devolvió la prestada)
		clase_id = progreso.clase_id
		modo_arma = ""
		_elemento = ""
	_modelos = Razas.cargar_modelos_equipo(raza, modelo, rarezas, null, sexo, cara, modo_arma, clase_id)
	_tomar_vivo()
	poner_calidad_visual(_calidad_visual)
	_ajustar_jinete()
	_buscar_mat_arma()
	if _efectos != null:
		_efectos.queue_free()
		_efectos = null
	var leg := 0
	var epi := 0
	for s in rarezas:
		if rarezas[s] == "legendario":
			leg += 1
		elif rarezas[s] == "epico":
			epi += 1
	if leg + epi == 0:
		return
	_efectos = Node3D.new()
	_efectos.scale = Vector3.ONE * (vivo.porte if vivo != null else 1.0)      # que rodeen todo el cuerpo, también el del más grande
	modelo.add_child(_efectos)
	if leg > 0:
		_efectos.add_child(_particulas([Color8(255, 236, 150), Color8(255, 228, 140), Color.WHITE, Color8(130, 250, 255)], 10 + leg * 6, 0.05))
		_efectos.add_child(_particulas([Color.WHITE], 1 + leg, 0.09, true))      # plumitas
		var luz := OmniLight3D.new()
		luz.light_color = Color8(255, 214, 140)
		luz.light_energy = 0.12 + 0.05 * leg
		luz.omni_range = 3.5
		luz.position = Vector3(0, 1.2, 0)
		_efectos.add_child(luz)
	if epi > 0 and Samurai.es_samurai(oficio):          # Samurái épico: pétalos de cerezo que caen
		_efectos.add_child(_particulas([Color8(255, 160, 208), Color8(255, 212, 234), Color8(255, 236, 244)], 6 + epi * 4, 0.07, true))
	elif epi > 0:
		_efectos.add_child(_particulas([Color8(214, 130, 255), Color8(255, 196, 255), Color8(170, 90, 255)], 6 + epi * 4, 0.045))


## Salió de la peluquería con otra cara u otros colores (Razas.cara_de): lleva puesto lo mismo.
func poner_cara(c: Dictionary) -> void:
	cara = Razas.cara_de(c)
	poner_equipo(rarezas_equipo)


## Guarda el material del arma equipada (uno solo, compartido entre los cuadros) para animar su brillo.
## Sin arma (zarpazo) no hay nodo Arma: el aviso del arma no corre y el destello de habilidad sigue igual.
func _buscar_mat_arma() -> void:
	_mat_arma = null
	for raiz in _modelos:
		if not is_instance_valid(raiz):
			continue
		var arma := raiz.get_node_or_null("Arma")
		if arma == null:
			continue
		for mi in arma.find_children("*", "MeshInstance3D", true, false):
			var m := (mi as MeshInstance3D).material_override as ShaderMaterial
			if m != null:
				_mat_arma = m
				var b = m.get_shader_parameter("brillo_extra")
				_brillo_arma_base = float(b) if b != null else 0.6
				_brillo_arma = _brillo_arma_base
				return


## El arma se carga durante la preparación del ataque básico, pica en el golpe y luego baja.
func _aviso_arma(delta: float) -> void:
	if _mat_arma == null:
		return
	var objetivo := _brillo_arma_base
	if _t_ataque > 0.0 and _dur_ataque > 0.0 and _calidad_visual < 3:
		var p := clampf(1.0 - _t_ataque / _dur_ataque, 0.0, 1.0)
		var pico := 2.0 if _calidad_visual == 0 else (1.6 if _calidad_visual == 1 else 1.1)
		if p < PREPARACION:
			var t := p / maxf(PREPARACION, 0.001)
			objetivo = lerpf(_brillo_arma_base, pico, t * t)
		elif p < PREPARACION + 0.12:
			objetivo = pico
		else:
			var t2 := clampf((p - PREPARACION - 0.12) / maxf(1.0 - PREPARACION - 0.12, 0.001), 0.0, 1.0)
			objetivo = lerpf(pico, _brillo_arma_base, t2)
	_brillo_arma = lerpf(_brillo_arma, objetivo, clampf(delta * 18.0, 0.0, 1.0))
	_mat_arma.set_shader_parameter("brillo_extra", _brillo_arma)


## Destello breve del color de la habilidad al lanzarla (golpe_arma.empezar lo llama).
func destello_habilidad(color: Color = Color(1.0, 0.9, 0.6), fuerte := false) -> void:
	if _calidad_visual >= 3 or vivo != null:           # el que tiene esqueleto ya hace su gesto, con su luz (recetas_leon.gd)
		return
	var escala := 1.6 if fuerte else 1.0
	var flash := MeshInstance3D.new()
	var esfera := SphereMesh.new()
	esfera.radius = 0.5
	esfera.height = 1.0
	esfera.radial_segments = 10
	esfera.rings = 6
	flash.mesh = esfera
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.albedo_color = Color(color.r, color.g, color.b, 0.6)
	flash.material_override = m
	flash.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	flash.position = Vector3(0, 1.0, 0)
	flash.scale = Vector3.ONE * 0.3 * escala
	modelo.add_child(flash)
	var luz: OmniLight3D = null
	if _calidad_visual < 2:
		luz = OmniLight3D.new()
		luz.light_color = color
		luz.light_energy = 3.5 * escala
		luz.omni_range = 4.0 * escala
		luz.position = Vector3(0, 1.0, 0)
		luz.shadow_enabled = false
		modelo.add_child(luz)
	var tw := create_tween()
	tw.set_parallel(true)
	tw.tween_property(flash, "scale", Vector3.ONE * 1.6 * escala, 0.28).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.tween_property(m, "albedo_color:a", 0.0, 0.28)
	if luz != null:
		tw.tween_property(luz, "light_energy", 0.0, 0.28)
	tw.chain().tween_callback(func() -> void:
		if is_instance_valid(flash):
			flash.queue_free()
		if luz != null and is_instance_valid(luz):
			luz.queue_free()
	)


## Cubitos que suben alrededor del personaje y se apagan (estilo del juego: partículas cuadradas).
func _particulas(colores: Array, cantidad: int, tam: float, plumas := false) -> CPUParticles3D:
	var p := CPUParticles3D.new()
	var caja := BoxMesh.new()
	caja.size = Vector3(tam, tam * (0.5 if plumas else 1.0), tam * (1.6 if plumas else 1.0))
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.vertex_color_use_as_albedo = true
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	caja.material = mat
	p.mesh = caja
	p.amount = cantidad
	p.lifetime = 2.2 if plumas else 1.6
	p.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
	p.emission_sphere_radius = 0.7
	p.position = Vector3(0, 0.9, 0)
	p.direction = Vector3.UP
	p.spread = 25.0
	p.gravity = Vector3(0, -0.15 if plumas else 0.0, 0)
	p.initial_velocity_min = 0.15 if plumas else 0.3
	p.initial_velocity_max = 0.35 if plumas else 0.7
	p.angular_velocity_min = -90.0
	p.angular_velocity_max = 90.0
	var g := Gradient.new()
	g.set_color(0, colores[0])
	g.set_color(1, Color(colores[-1], 0.0))
	for i in range(1, colores.size() - 1):
		g.add_point(float(i) / colores.size(), colores[i])
	p.color_ramp = g
	return p


## KO: se tumba de espaldas y le salen estrellitas sobre la cabeza (sin sangre).
func poner_ko(valor: bool) -> void:
	if valor and not ko:
		Son.ef(sonido_voz("ko"), global_position + Vector3(0, 1, 0))
	if valor:
		desmontar()
	ko = valor
	entrada = Vector2.ZERO
	modelo.rotation.x = -PI / 2.0 if ko and vivo == null else 0.0      # el que tiene esqueleto se cae solo
	if ko and _estrellas == null and vivo == null:
		_estrellas = Estrellas.new()
		modelo.add_child(_estrellas)
	elif not ko and _estrellas != null:
		_estrellas.queue_free()
		_estrellas = null


func angulo() -> float:
	return _angulo


func caminando() -> bool:
	return _moviendo


func colocar(punto: Vector3) -> void:
	global_position = punto + Vector3(0, 0.05, 0)
	velocity = Vector3.ZERO


func en_estasis() -> bool:
	return lanzador != null and lanzador.estasis_activa()


func _physics_process(delta: float) -> void:
	_enfriamiento = maxf(0.0, _enfriamiento - delta)
	if en_estasis():
		velocity = Vector3.ZERO
		_moviendo = false
		_t_ataque = 0.0
		_soltar_pendiente = false
		_golpes_pendientes.clear()
		_animar(delta)
		return
	_avanzar_ataque(delta)
	_aviso_arma(delta)
	_regenerar(delta)
	_informar_cura(delta)
	if control_externo:
		_animar(delta)
		return
	var dir := Vector3.ZERO if ko or not puede_mover_estados else _direccion_mundo()
	_moviendo = dir != Vector3.ZERO
	var rapidez := VELOCIDAD * _mult_velocidad()
	velocity.x = dir.x * rapidez
	velocity.z = dir.z * rapidez
	var en_suelo := is_on_floor()
	if volando:
		var sube := _salto_mantenido() and not ko and puede_mover_estados
		_subiendo = sube
		var sobre_agua := en_suelo and sonido_paso() == "paso_agua"
		if en_suelo and not sube and not sobre_agua:
			volando = false                              # aterrizó planeando
			velocity.y = 0.0
		else:
			_actualizar_techo_vuelo()
			if sube:
				velocity.y = VUELO_SUBIDA if global_position.y < _techo_vuelo else 0.0
			else:
				velocity.y = 0.0 if sobre_agua or _sin_suelo else -VUELO_BAJADA
	elif en_suelo:
		velocity.y = 0.0
	else:
		velocity.y -= GRAVEDAD * delta
	if not volando:
		_subiendo = false
	if _pedir_salto:
		_pedir_salto = false
		if en_suelo and not ko and puede_mover_estados and _montura != null and Montura.vuela(montura):
			volando = true                               # despega
			_subiendo = true
			_actualizar_techo_vuelo()
			velocity.y = VUELO_SUBIDA
			Son.ef("salto", global_position)
			en_suelo = false
		elif en_suelo and not ko and puede_mover_estados:
			velocity.y = sqrt(2.0 * GRAVEDAD * (altura_salto() + 0.12))
			Son.ef("salto", global_position)
			modelo.scale = Vector3(1.15, 0.72, 1.15) if vivo == null else Vector3(1.05, 0.92, 1.05)          # se encoge al despegar
			en_suelo = false
	if _moviendo and Time.get_ticks_msec() / 1000.0 >= _mirada_fija_hasta:
		if mira_con_camara():
			_angulo = atan2(dir.x, dir.z)               # detrás: se gira suave hacia donde va (sin las 8 direcciones)
		else:
			_mirar_hacia(dir)
		if en_suelo:
			_subir_escalon(Vector3(velocity.x, 0, velocity.z) * delta)
	var y_antes := global_position.y
	var antes_muro := global_position
	move_and_slide()
	if preload("res://juego3d/habilidades/muro_fuego.gd").bloquea(self, antes_muro, global_position, true):
		global_position.x = antes_muro.x
		global_position.z = antes_muro.z
		velocity.x = 0.0
		velocity.z = 0.0
	_muros_al_volar(en_suelo)
	if _montura != null and _moviendo and en_suelo and sonido_paso() == "paso_agua":
		desmontar()                                # en el agua (o la lava) se baja
	_animar_salto(delta)
	# el cuerpo puede saltar el escalón de golpe; el modelo lo sigue suave
	var salto := global_position.y - y_antes
	if salto > 0.3:
		modelo.position.y -= salto
	modelo.position.y = lerpf(modelo.position.y, 0.0, clampf(SUAVIZADO_SUBIDA * delta, 0.0, 1.0))
	if en_primera_persona():
		_angulo = atan2(vista().x, vista().z)        # mira (y lo ven mirar) hacia donde mira la cámara
	modelo.rotation.y = lerp_angle(modelo.rotation.y, _angulo, clampf(GIRO * delta, 0.0, 1.0))
	_animar(delta)


## Joystick (pantalla) o WASD / flechas -> dirección en el suelo según la cámara.
func _direccion_mundo() -> Vector3:
	var teclas := Vector2(
		float(Input.is_physical_key_pressed(KEY_D) or Input.is_physical_key_pressed(KEY_RIGHT))
				- float(Input.is_physical_key_pressed(KEY_A) or Input.is_physical_key_pressed(KEY_LEFT)),
		float(Input.is_physical_key_pressed(KEY_S) or Input.is_physical_key_pressed(KEY_DOWN))
				- float(Input.is_physical_key_pressed(KEY_W) or Input.is_physical_key_pressed(KEY_UP)))
	var foco := get_viewport().gui_get_focus_owner()
	if foco is LineEdit or foco is TextEdit:         # escribiendo (chat, precio del mercado): las letras no mueven
		teclas = Vector2.ZERO
	var ent := entrada if teclas == Vector2.ZERO else teclas.normalized()
	var largo: float = minf(ent.length(), 1.0)
	if largo < 0.15 or camara == null:
		return Vector3.ZERO
	var derecha := camara.global_basis.x
	derecha.y = 0.0
	var abajo := camara.global_basis.z     # hacia la cámara = abajo en la pantalla
	abajo.y = 0.0
	var d := derecha.normalized() * ent.x + abajo.normalized() * ent.y
	return d.normalized() * largo


## 8 direcciones: el modelo mira al frente por +Z.
func _mirar_hacia(dir: Vector3) -> void:
	var a := atan2(dir.x, dir.z)
	_angulo = snappedf(a, PI / 4.0)


## Salto (Espacio / botón): sube hasta altura_salto() bloques.
func saltar() -> void:
	if not control_externo:
		_pedir_salto = true


func altura_salto() -> float:
	return SALTO_SIN_PROGRESO if progreso == null else float(progreso.valores()["salto"])


## Caminando: si choca con un desnivel de hasta 1 bloque (sube_caminando), lo sube sin saltar.
func _subir_escalon(mov: Vector3) -> void:
	if mov.length() < 0.0001 or not test_move(global_transform, mov.normalized() * 0.1):
		return
	var tope := (1.0 if progreso == null else float(progreso.valores()["sube_caminando"])) + 0.1   # + margen de contacto
	if test_move(global_transform, Vector3(0, tope, 0)):
		return   # techo encima
	var subir := -1.0
	for h in [0.35, 0.6, 0.85, tope]:
		if not test_move(global_transform.translated(Vector3(0, h, 0)), mov.normalized() * 0.4):
			subir = h
			break
	if subir < 0.0:
		return   # más alto que 1 bloque: hay que saltar
	var h := subir
	global_position.y += h
	modelo.position.y -= h               # el modelo lo sigue suave


## Encoge al despegar, se estira en el aire y se aplasta un poco al caer.
func _animar_salto(delta: float) -> void:
	var en_suelo := is_on_floor()
	var meta := Vector3.ONE
	if not en_suelo and velocity.y > 1.0 and not volando:
		meta = Vector3(0.9, 1.14, 0.9) if vivo == null else Vector3(0.97, 1.04, 0.97)
	if en_suelo and _en_el_aire:
		modelo.scale = Vector3(1.14, 0.8, 1.14) if vivo == null else Vector3(1.05, 0.93, 1.05)          # aterriza
		Son.ef("chapuzon" if sonido_paso() == "paso_agua" else "aterrizar", global_position)
	_en_el_aire = not en_suelo
	modelo.scale = modelo.scale.lerp(meta, clampf(10.0 * delta, 0.0, 1.0))


func _animar(delta: float) -> void:
	if _moviendo:
		_t_paso += delta
		if _t_paso >= TIEMPO_PASO:
			_t_paso = 0.0
			_paso = 1 - _paso
			if is_on_floor() and _paso == 0 and _montura == null and vivo == null:
				Son.ef(sonido_paso(), global_position, -4.0)
	else:
		_t_paso = 0.0
		_paso = 0
	var activo := 0 if not _moviendo else (1 if _paso == 0 else 2)
	if _montura != null:
		activo = 0                                       # el jinete va quieto; la que trota es la montura
		if _montura.animar(_moviendo, delta, volando, _subiendo) and is_on_floor():
			Son.ef(sonido_paso(), global_position, -4.0)
	if _t_ataque > 0.0 and _modelos.size() > Razas.CUADRO_ATAQUE2:
		var hecho := _dur_ataque - _t_ataque
		var cambio := CAMBIO_DOS_ARMAS if Ataque.dos_armas(raza_ataque()) else PREPARACION
		activo = Razas.CUADRO_ATAQUE1 if hecho < _dur_ataque * cambio else Razas.CUADRO_ATAQUE2
		activo = Razas.cuadro_ataque(activo, modo_ninja == "shuriken", _modelos.size())   # ninja: de lejos, solo el shuriken
	var c_hab := GolpeArma.cuadro(Time.get_ticks_msec() / 1000.0 - float(_hab[0]), float(_hab[1]), int(_hab[2]),
			float(_hab[3]), Ataque.dos_armas(raza_ataque()))
	if c_hab >= 0 and _modelos.size() > Razas.CUADRO_ATAQUE2:
		activo = Razas.cuadro_ataque(c_hab, _hab.size() > 4 and _hab[4] == true, _modelos.size())
	elif pose_forzada >= 0 and pose_forzada < _modelos.size() and _montura == null:
		activo = pose_forzada                        # tensando el arco: camina con el arco en alto
	if _esqueleto and _esqueleto.activa:
		if activo<=2 and not ko and _montura==null and is_on_floor() and not en_primera_persona():
			activo = 0
			_esqueleto.animar(delta,_moviendo,TIEMPO_PASO,_balanceo,_fatiga)
		else:
			_esqueleto.reposo()
	cuadro_activo = activo
	if vivo != null:
		_rumbo_visual = _angulo
		return                                       # se anima solo con lo que le cuenta contar_a()
	for i in _modelos.size():
		_modelos[i].visible = i == activo
	var ocioso := activo == 0 and not _moviendo and not ko and _montura == null and is_on_floor() \
			and not en_primera_persona() and _t_ataque <= 0.0 and c_hab < 0 and pose_forzada < 0 and not control_externo and _calidad_visual < 3
	_ocio_visible = _pose_ociosa(delta, ocioso)
	if activo < _modelos.size():
		_animar_postura(_modelos[activo], delta, c_hab >= 0)


## Pose ociosa: quieto unos segundos, se sienta como un animal (pose_ociosa.gd). La copia en piezas se arma la primera
## vez y se rehace si cambiaron los modelos (equipo, raza, sexo). true mientras se ve.
func _pose_ociosa(delta: float, quieto: bool) -> bool:
	if _ocio != null and (not is_instance_valid(_ocio) or _modelos.is_empty() or _ocio.fuente != _modelos[0]):
		if is_instance_valid(_ocio):
			_ocio.queue_free()
		_ocio = null
	if _ocio == null:
		if not quieto or _modelos.is_empty():
			return false
		_ocio = PoseOciosa.new()
		_ocio.name = "PoseOciosa"
		modelo.add_child(_ocio)
		_ocio.transform = _modelos[0].transform
		_ocio.preparar(_modelos[0], raza)
	var ve := _ocio.animar(delta, quieto, self)
	if ve:
		for m in _modelos:
			m.visible = false
		if _esqueleto and _esqueleto.activa:
			_esqueleto.reposo()
	return ve


## Solo la pose visible. No mueve la cámara, el cuerpo físico ni el punto de impacto.
func _animar_postura(pose: Node3D, delta: float, habilidad: bool) -> void:
	var giro := angle_difference(_rumbo_visual,_angulo)
	_rumbo_visual = _angulo
	var apoyo := _moviendo and not ko and not habilidad and _montura == null and is_on_floor()
	var giro_suave := clampf(giro/maxf(delta,0.001),-5,5) if apoyo else 0.0
	_balanceo = lerpf(_balanceo,giro_suave*0.025,1.0-exp(-9.0*delta))
	var herido := vida>0 and vida<0.25*_max_visual
	_fatiga = move_toward(_fatiga,1.0 if herido else 0.0,delta*1.8)
	_respiracion = fmod(_respiracion + delta * (2.45+1.5*_fatiga), TAU)
	# montado, el jinete va en el asiento de la montura (que respira, sube y baja con las alas y se inclina)
	pose.transform = _montura.asiento if _montura != null else Transform3D.IDENTITY
	var articulacion := Vector3.ZERO
	if _calidad_visual < 3 and not ko and not habilidad and _montura == null and is_on_floor() and not en_primera_persona():
		if _t_ataque > 0.0:
			var fase_golpe := 1.0 - _t_ataque / maxf(0.001, _dur_ataque)
			articulacion.y = -0.12 * sin(TAU * fase_golpe)
		elif _moviendo:
			articulacion.z = 0.16 * sin(PI * _t_paso / TIEMPO_PASO) * (1 if _paso == 0 else -1)
			articulacion.y = -articulacion.z * 0.36
			articulacion.x = _balanceo*1.15
		else:
			articulacion.x = 0.065 * sin(_respiracion * 0.52)
	if (_esqueleto and _esqueleto.activa and cuadro_activo==0) or _ocio_visible:
		articulacion = Vector3.ZERO
	for mat in _materiales_pose:
		mat.set_shader_parameter("articulacion", articulacion)
	if ko or habilidad or _montura != null or not is_on_floor() or en_primera_persona():
		return
	if _t_ataque > 0.0 and _dur_ataque > 0.0:
		var fase := clampf(1.0 - _t_ataque / _dur_ataque, 0.0, 1.0)
		var golpe := CAMBIO_DOS_ARMAS if Ataque.dos_armas(raza_ataque()) else PREPARACION
		var carga := sin(PI * minf(fase / golpe, 1.0))
		var avance := smoothstep(golpe - 0.10, golpe, fase) * (1.0 - smoothstep(golpe, 1.0, fase))
		pose.rotation.x = 0.055 * avance - 0.035 * carga
		pose.position.z = 0.085 * avance - 0.035 * carga
	elif _moviendo:
		var paso := PI * _t_paso / TIEMPO_PASO
		pose.position.y = 0.045 * sin(paso)
		pose.rotation.z = 0.032 * sin(paso) * (1.0 if _paso == 0 else -1.0)
	else:
		pose.scale.y = 1.0 + (0.012+0.010*_fatiga)*sin(_respiracion)
		pose.rotation.x = 0.09*_fatiga
	if _calidad_visual < 3:
		pose.rotation.z += _balanceo


# ------------------------------------------------------------------ primera persona

func en_primera_persona() -> bool:
	return camara != null and camara.get("primera_persona") == true


## "gato_herido" / "perro_ko"... según el bando de la raza.
func sonido_voz(que: String) -> String:
	return ("perro_" if raza.begins_with("perro_") else "gato_") + que


## Paso según el suelo: agua (o lava) / piedra (pueblo, puerto, montaña, fortaleza) / pasto (bosque, pantano).
func sonido_paso() -> String:
	if mundo == null or not mundo.has_method("celda_de"):
		return "paso_pasto"
	var c: Vector2i = mundo.celda_de(global_position)
	if mundo.has_method("es_agua_o_lava") and mundo.es_agua_o_lava(c):
		return "paso_agua"
	if mundo.has_method("zona_en") and mundo.get("zonas") is Array:
		var r: int = mundo.zona_en(c)
		if r >= 0 and r < mundo.zonas.size():
			var id := str(mundo.zonas[r].get("id", ""))
			for piedra in ["pueblo", "puerto", "montana", "fort"]:
				if id.begins_with(piedra):
					return "paso_piedra"
	return "paso_pasto"


## Habilidad de arma: anima `veces` golpes cada `cada` s, el golpe de cada uno a los `en` s (golpe_arma.gd).
## lanza: la habilidad se lanza (shuriken, kunai, bomba): el ninja la anima con el brazo del shuriken.
func animar_golpe(en: float, veces := 1, cada := 0.3, lanza := false) -> void:
	_hab = [Time.get_ticks_msec() / 1000.0, en, veces, cada, lanza]


## Queda mirando justo hacia `punto` (habilidades que lo dejan junto al objetivo) y lo mantiene `fijar` segundos
## aunque siga caminando; en primera persona también gira la vista.
func mirar_a(punto: Vector3, fijar := 0.7) -> void:
	var h := punto - global_position
	h.y = 0.0
	if h.length() < 0.05:
		return
	_angulo = atan2(h.x, h.z)
	modelo.rotation.y = _angulo
	_mirada_fija_hasta = Time.get_ticks_msec() / 1000.0 + fijar
	if en_primera_persona():
		camara.mirar_giro = atan2(-h.x, -h.z)


## Vista detrás del personaje o primera persona: el ataque y las habilidades apuntan con la cámara.
func mira_con_camara() -> bool:
	return camara != null and (camara.get("primera_persona") == true or camara.get("detras") == true)


## Hacia dónde mira la cámara (en el suelo) en esas vistas; ZERO en la vista normal.
func vista() -> Vector3:
	return camara.frente_vista() if mira_con_camara() else Vector3.ZERO


## En primera persona el cuerpo se esconde (no tapa la vista); el arma la pone la cámara.
func poner_primera_persona(si: bool) -> void:
	modelo.visible = not si


## Enfriamiento del ataque básico ahora (1 s a velocidad normal, menos con velocidad de ataque).
func enfriamiento_ataque() -> float:
	var va := 1.0 if progreso == null else float(progreso.valores()["velocidad_ataque"])   # agilidad
	var gatillo := 1.0                    # Gatillo fácil (Beagle): más rápido con las pistolas
	if lanzador and Ataque.arma(raza_ataque()) == "pistolas" and lanzador._pasiva("cazador_astuto"):
		gatillo = 1.0 + lanzador._pv("cazador_astuto") / 100.0
	var s: float = ENFRIAMIENTO_ATAQUE * Ataque.cadencia(raza_ataque()) * mult_cadencia_estados \
			/ (va * gatillo * mult_estados * (lanzador.mult_ataque() if lanzador else 1.0))
	return maxf(s, 1.0 / Progresion.golpes_por_s(Progresion.regla("aspd_tope")))      # con todas las mejoras encima, tampoco pasa del tope de ASPD


## Ataque cuerpo a cuerpo: anima el golpe y le pega al objetivo más cercano dentro del alcance
## cuando el arma baja (cuadro ataque2).
func atacar() -> void:
	if en_estasis() or _enfriamiento > 0.0 or ko or not puede_atacar_estados or control_externo:
		return
	if lanzador and (lanzador.casteando() or lanzador.canalizando()):
		return                                     # cargando una habilidad: no ataca (se queda quieto cargando)
	desmontar()                                    # atacar baja de la montura
	marcar_combate()
	_enfriamiento = enfriamiento_ataque()
	_dur_ataque = _enfriamiento * ANIM_ATAQUE
	_t_ataque = _dur_ataque
	_impacto = null
	_soltar_pendiente = true
	_golpes_pendientes = GOLPES_DOS_ARMAS.duplicate() if Ataque.dos_armas(raza_ataque()) else []
	golpes += 1
	var mejor := elegir_objetivo()
	# Ninja: shuriken a distancia o ninjatō de cerca, según dónde está el objetivo
	modo_ninja = Ninja.modo_para(self, mejor) if Ataque.arma(raza_ataque()) == "ninja" else ""
	var frente := frente_modelo()
	if mejor != null:
		var hacia := mejor.global_position - global_position
		hacia.y = 0.0
		if hacia.length() > 0.01 and not _moviendo and not en_primera_persona():
			_angulo = atan2(hacia.x, hacia.z)         # quieto: se gira hacia él (auto-giro)
			modelo.rotation.y = _angulo
		punto_ataque = mejor.global_position
	else:
		punto_ataque = global_position + frente * alcance_ataque()
	if mejor == null:
		return
	if not _golpes_pendientes.is_empty():
		_impacto = mejor                               # dos armas: cada golpe tira su daño al bajar su arma
		return
	var danio := maxi(1, int(round(_tirar_danio() * Ataque.mult_danio(raza_ataque()))))   # escopeta y fusil pegan más
	if fallo_estados > 0.0 and randf() < fallo_estados:
		Kit.texto(get_tree().current_scene, mejor.global_position + Vector3(0, 2.2, 0), "Falló", Color(0.85, 0.85, 0.9), 48)
		return
	_impacto = mejor
	_danio_pendiente = danio
	_critico_pendiente = _critico


## Daño de un golpe básico (con su propia tirada de crítico).
func _tirar_danio() -> int:
	var danio := randi_range(DANIO_MIN, DANIO_MAX)
	if progreso != null:
		var v := progreso.valores()
		danio = randi_range(int(v["ataque_min"]), int(v["ataque_max"]))
		_critico = randf() < float(v["prob_critico"]) + Samurai.critico_extra(lanzador) \
				+ (lanzador.critico_pasivas() if lanzador != null else 0.0)
		if _critico:
			danio = int(danio * float(v["danio_critico"]))
	return danio


## ¿Sigue en pie para recibir golpes?
static func _vivo(o: Node3D) -> bool:
	return o != null and is_instance_valid(o) and o.is_in_group("objetivo_combate") and o.get("ko") != true \
			and (o.get("vida") == null or float(o.get("vida")) > 0.0)


## Dos armas: golpe con la mano que baja. Si el objetivo ya cayó, va al siguiente dentro del alcance (o se pierde).
func _golpe_mano() -> void:
	var obj := _impacto if _vivo(_impacto) and delante(_impacto, alcance_ataque() + 0.6) else elegir_objetivo()
	_impacto = obj
	if obj == null or ko:
		if obj == null:
			Son.ef("fallo", global_position + Vector3(0, 1, 0))
		return
	if fallo_estados > 0.0 and randf() < fallo_estados:
		Kit.texto(get_tree().current_scene, obj.global_position + Vector3(0, 2.2, 0), "Falló", Color(0.85, 0.85, 0.9), 48)
		return
	Son.arma(Ataque.arma(raza_ataque()), global_position + Vector3(0, 1, 0))     # dos armas: un sonido por mano
	var danio := maxi(1, int(round(_tirar_danio() * Ataque.DANIO_DOS_ARMAS)))
	if Ataque.a_distancia(raza_ataque()):
		# pistolas (Beagle): cada mano dispara su bala; el daño entra al llegar
		var lado := frente_modelo().cross(Vector3.UP).normalized() * (0.18 if _golpes_pendientes.size() % 2 == 0 else -0.18)
		var desde := global_position + Vector3(0, 1.0, 0) + frente_modelo() * 0.5 + lado
		var crit := _critico
		Ataque.disparar(get_tree().current_scene, raza_ataque(), str(rarezas_equipo.get("arma", "normal")), desde,
				obj.global_position + Vector3(0, 0.9, 0), func() -> void: _golpear(obj, danio, true, crit), "", self)
		return
	if Ataque.es_zarpazo(raza_ataque()):
		Ataque.efecto_zarpazo(get_tree().current_scene, obj.global_position + Vector3(0, 0.9, 0), frente_modelo())
	Kit.estallido(get_tree().current_scene, obj.global_position + Vector3(0, 0.9, 0),
			[Color(1, 1, 0.85), Color(1, 0.85, 0.4), Color.WHITE], 10, 3.0, 0.3)   # chispa de impacto
	_golpear(obj, danio, false, _critico)


## Alcance del ataque básico: el del arma + Ojo de cazador (pasiva de clase del Arquero, +2 con el arco)
## + mejoras de habilidades (Ojo del halcón: +4 por 8 s).
const PASIVAS_ALCANCE := {"mau_egipcio__ojo_de_cazador": 2.0}


func alcance_ataque() -> float:
	var a := Ataque.alcance(raza_ataque())
	if progreso != null:
		var ids: Array = [str(progreso.pasiva_clase().get("id", ""))] + Array(progreso.pasivas)
		for id in ids:
			a += float(PASIVAS_ALCANCE.get(str(id), 0.0))
	if lanzador != null and Ataque.a_distancia(raza_ataque()):
		a += lanzador.mejora_valor("alcance")
	if lanzador != null and Ataque.arma(raza_ataque()) == "lanza_escudo" and lanzador._pasiva("alcance"):
		a += lanzador._pv("alcance")                   # Alcance (Pastor alemán): la lanza llega más lejos
	return a


## Hacia dónde mira el modelo del personaje (en el suelo): para ahí salen el ataque básico y las habilidades.
func frente_modelo() -> Vector3:
	return Vector3(sin(_angulo), 0.0, cos(_angulo))


## ¿`o` está delante del personaje (cono frontal de CONO_FRONTAL) y dentro de `alcance`?
const CONO_FRONTAL := 0.5          # coseno del medio ángulo: 60° a cada lado (cono de 120°)


func _distancia_basica(o: Node3D, forzar_cuerpo := false) -> float:
	var cuerpo := forzar_cuerpo or not Ataque.a_distancia(raza_ataque())
	if not forzar_cuerpo and Ataque.arma(raza_ataque()) == "ninja":
		cuerpo = Ninja.modo_para(self, o) == "ninjato"
	return Geometria.distancia_objetivo(global_position, o, cuerpo)


func delante(o: Node3D, alcance: float, forzar_cuerpo := false) -> bool:
	var v := o.global_position - global_position
	v.y = 0.0
	if _distancia_basica(o, forzar_cuerpo) > alcance:
		return false
	return v.length() < 0.35 or v.normalized().dot(frente_modelo()) >= CONO_FRONTAL


## El enemigo más cercano dentro del alcance y del cono frontal (hacia donde mira el MODELO, no la cámara).
## Si no hay y el jugador está quieto, el más cercano dentro del alcance (atacar() lo gira hacia él);
## si se está moviendo, no se gira: pega hacia donde camina.
func elegir_objetivo() -> Node3D:
	var alcance := alcance_ataque()
	var en_cono: Node3D = null
	var d_cono := alcance
	var cualquiera: Node3D = null
	var d_cual := alcance
	for o in get_tree().get_nodes_in_group("objetivo_combate"):
		if o.get("ko") == true or (o.get("invisible") == true and o.get("visto") != true):
			continue                                   # a un jugador invisible no se le apunta
		var d := _distancia_basica(o as Node3D)
		if d > alcance:
			continue
		if delante(o, alcance) and d <= d_cono:
			en_cono = o
			d_cono = d
		if d <= d_cual:
			cualquiera = o
			d_cual = d
	if en_cono != null or _moviendo or en_primera_persona():
		return en_cono
	return cualquiera


## Lleva la animación del ataque. Al pasar a ataque2 suelta el golpe: cuerpo a cuerpo el daño entra ahí;
## a distancia sale el proyectil y el daño entra cuando llega.
func _avanzar_ataque(delta: float) -> void:
	if _t_ataque <= 0.0:
		return
	_t_ataque = maxf(0.0, _t_ataque - delta)
	if not _golpes_pendientes.is_empty():
		var hecho := _dur_ataque - _t_ataque
		while not _golpes_pendientes.is_empty() and hecho >= _dur_ataque * float(_golpes_pendientes[0]):
			_golpes_pendientes.pop_front()
			_golpe_mano()
		if _golpes_pendientes.is_empty():
			_soltar_pendiente = false
		return
	if not _soltar_pendiente or _dur_ataque - _t_ataque < _dur_ataque * PREPARACION:
		return
	_soltar_pendiente = false
	var mejor: Node3D = _impacto if is_instance_valid(_impacto) else null      # pudo irse del mapa a mitad del golpe
	_impacto = null
	if ko:
		return
	Son.arma(Ataque.arma(raza_ataque()), global_position + Vector3(0, 1, 0))
	if Ataque.a_distancia(raza_ataque()) or modo_ninja == "shuriken":
		# El blanco puede haberse alejado durante la preparación.
		if not _vivo(mejor) or Geometria.distancia_objetivo(global_position, mejor, false) > alcance_ataque() + 0.6:
			mejor = null
		var desde := global_position + Vector3(0, 1.0, 0) + Vector3(sin(_angulo), 0, cos(_angulo)) * 0.45
		var hasta := punto_ataque + Vector3(0, 0.9, 0)
		if mejor != null and is_instance_valid(mejor):
			hasta = mejor.global_position + Vector3(0, 0.9, 0)
		var danio := _danio_pendiente
		var crit := _critico_pendiente
		var elem := elemento_golpe()                 # el que lleva al salir: no cambia en el aire
		Ataque.disparar(get_tree().current_scene, raza_ataque(), str(rarezas_equipo.get("arma", "normal")), desde, hasta,
				func() -> void: _golpear(mejor, danio, true, crit, elem), elem, self)
		if Ataque.arma(raza_ataque()) == "ballesta":
			_perdigones_cono(mejor, danio)
	else:
		if Ataque.es_zarpazo(raza_ataque()):
			var p_garra := global_position + Vector3(0, 0.9, 0) + frente_modelo() * 0.8
			if mejor != null and is_instance_valid(mejor):
				p_garra = mejor.global_position + Vector3(0, 0.9, 0)
			Ataque.efecto_zarpazo(get_tree().current_scene, p_garra, frente_modelo())
		_golpear(mejor, _danio_pendiente, false, _critico_pendiente)


## Escopeta (Beagle): los perdigones abren en cono; todos los enemigos dentro del alcance y del cono reciben el
## mismo daño que el objetivo.
const CONO_ESCOPETA := 0.82        # coseno del medio ángulo: unos 35° a cada lado
const ESCOPETA_OTROS := 1.0


func _perdigones_cono(principal: Node3D, danio: int) -> void:
	var alcance := alcance_ataque() + 0.4
	var f := frente_modelo()
	for o in get_tree().get_nodes_in_group("objetivo_combate"):
		if o == principal or o.get("ko") == true or not (o is Node3D) or (o.get("invisible") == true and o.get("visto") != true):
			continue
		var v: Vector3 = (o as Node3D).global_position - global_position
		v.y = 0.0
		if Geometria.distancia_objetivo(global_position, o as Node3D, false) > alcance or v.length() < 0.01 or v.normalized().dot(f) < CONO_ESCOPETA:
			continue
		var d := maxi(1, int(round(danio * ESCOPETA_OTROS)))
		var obj := o as Node3D
		get_tree().create_timer(v.length() / 26.0).timeout.connect(func() -> void:
			if is_instance_valid(obj) and obj.get("ko") != true and obj.has_method("recibir_golpe"):
				Kit.estallido(get_tree().current_scene, obj.global_position + Vector3(0, 0.9, 0), [Color(0.6, 0.6, 0.62), Color.WHITE], 6, 2.0, 0.2)
				obj.recibir_golpe(d)
				golpe_dado.emit(obj, d))


func _golpear(mejor: Node3D, danio: int, a_distancia := false, critico := false, elemento := "") -> void:
	if mejor == null or not is_instance_valid(mejor) or not mejor.is_in_group("objetivo_combate"):
		if not a_distancia:
			Son.ef("fallo", global_position + Vector3(0, 1, 0))
		return
	if not a_distancia and not delante(mejor, (Ninja.ALCANCE_NINJATO if modo_ninja == "ninjato" else alcance_ataque()) + 0.6, true):
		Son.ef("fallo", global_position + Vector3(0, 1, 0))
		return                                         # quedó detrás o lejos: el golpe falla al aire
	if not critico and _esquiva_monstruo(mejor):
		Kit.texto(get_tree().current_scene, mejor.global_position + Vector3(0, 2.2, 0), "Falló", Color(0.85, 0.85, 0.9), 48)
		Son.ef("fallo", global_position + Vector3(0, 1, 0))
		return
	Son.ef("impacto_critico" if critico else Ataque.sonido_impacto(raza_ataque()), mejor.global_position + Vector3(0, 1, 0))
	preload("res://juego3d/astra/impacto.gd").emitir(get_tree().current_scene, mejor.global_position + Vector3.UP, critico, _calidad_visual)
	if lanzador and modo_ninja != "":
		danio = Ninja.golpe_basico(lanzador, mejor, danio, modo_ninja)
	if lanzador and Ataque.arma(raza_ataque()) == "katana" and not a_distancia:     # Samurái: serie de la katana
		danio = Samurai.golpe_basico(lanzador, mejor, danio)
	if lanzador:
		danio = lanzador.al_atacar(mejor, danio)
	danio = CartasCombate.al_golpear(self, mejor, danio)        # cartas del equipo
	if elemento != "" and not (lanzador and lanzador._es_remoto(mejor)):      # contra monstruos cuenta el elemento, como en las habilidades
		danio = maxi(1, int(round(danio * GolpeMagico.ElementosG.multiplicador_objetivo(elemento, mejor))))
	if critico and lanzador:
		lanzador.robo_critico(danio)                # stat Suerte: los críticos curan parte de su daño
	if lanzador and lanzador._es_remoto(mejor):
		# otro jugador: el daño (calculado igual que contra un monstruo) va al servidor y él aplica sus defensas
		var extra := {}
		if critico:
			extra["cr"] = true                        # crítico: ignora parte de su defensa (stat Suerte, servidor)
		if Ataque.arma(raza_ataque()) == "katana" and not a_distancia and int(lanzador.samurai.get("golpes", -1)) == 0 \
				and int(lanzador.samurai.get("objetivo", 0)) == mejor.get_instance_id():
			extra["corte"] = true                     # 4.º golpe de la serie: ignora 30% de su reducción
		if lanzador.mejora_valor("pacto") > 0.0 and float(mejor.get("vida")) <= 0.1 * float(mejor.get("vm")):
			extra["ejecuta"] = true                   # Pacto de sombra
		mejor.recibir_ataque(danio, extra)
	elif critico and mejor.has_method("recibir_critico"):
		mejor.recibir_critico(danio)
	else:
		mejor.recibir_golpe(danio)
	golpe_dado.emit(mejor, danio)
	if elemento != "" and is_instance_valid(mejor):
		GolpeMagico.tras_golpe(self, mejor, danio, elemento, progreso.clase() if progreso != null else "")


## Precisión: un monstruo esquiva mi golpe básico según su nivel contra mi nivel + Destreza. Un crítico no lo esquiva (Ragnarok). Entre
## jugadores lo tira el que recibe (lanzador.al_recibir). El muñeco de práctica no tiene nivel: nunca esquiva.
func _esquiva_monstruo(obj: Node3D) -> bool:
	var n := Progresion.nivel_de_monstruo(obj)
	return progreso != null and n > 0 and randf() < Progresion.prob_esquivar(Progresion.esquive_monstruo(n), float(progreso.valores()["precision"]))


func _mult_velocidad() -> float:
	var m := 1.0 if progreso == null else float(progreso.valores()["velocidad"])
	m *= mult_estados
	if lanzador:
		m *= lanzador.mult_movimiento()
	if montura != "":
		m *= Montura.velocidad(montura)
	return m


# ------------------------------------------------------------------ vida contra monstruos

func vida_max() -> int:
	if progreso == null:
		return 600
	var v := int(progreso.valores()["vida_max"])
	return v


func recibir_danio(danio: int, de: Node = null) -> void:
	if ko or en_estasis():
		return
	if vida < 0.0:
		vida = vida_max()
	danio = CartasCombate.al_recibir(self, danio, de)          # cartas: esquivar, menos daño, espinas
	if danio <= 0:
		return
	if lanzador:
		danio = lanzador.al_recibir(danio, de as Node3D)
		if danio <= 0:
			return
	marcar_combate()
	desmontar()                                    # un golpe lo baja de la montura
	var final := danio if progreso == null else progreso.danio_tras_defensa(danio)
	if lanzador:
		final = lanzador.repartir_cubierto(final)       # Cubrir aliado: su parte se la lleva el Pastor
	if is_instance_valid(mascota):
		final = mascota.cubre(final, de)                # Bastionte recibe su parte; las otras se enteran de quién fue
	if lanzador:
		if final >= vida and vida >= 1.0 and lanzador.usar_siete_vidas():
			final = int(vida) - 1                          # Gato negro: Siete vidas
	vida = maxf(0.0, vida - final)
	_sin_danio = 0.0
	Son.ef(sonido_voz("herido"), global_position + Vector3(0, 1, 0))
	vida_cambiada.emit(int(vida), vida_max())
	if vida <= 0.0:
		poner_ko(true)
		derrotado.emit()
	else:
		CartasCombate.tras_recibir(self)


## Lo que va quitando el veneno (o el fuego) que le puso un monstruo. No es un golpe: no se esquiva ni lo tapa un escudo, pero la defensa lo baja
## igual. Nunca lo derrota: lo deja en 1.
func recibir_tic(danio: int) -> void:
	if ko or en_estasis() or danio <= 0:
		return
	if vida < 0.0:
		vida = vida_max()
	marcar_combate()
	var queda := float(danio)
	if progreso != null:
		queda *= (1.0 - float(progreso.valores()["reduccion_golpes"])) * (1.0 + progreso.ajuste_clase("recibe") / 100.0)
	vida = maxf(minf(vida, 1.0), vida - maxi(1, int(round(queda))))
	_sin_danio = 0.0
	vida_cambiada.emit(int(vida), vida_max())


## Golpe de otro jugador (PvP): el que pegó ya calculó su daño con todo lo suyo, como contra un monstruo; aquí va
## lo mío, igual que contra un monstruo: cartas (esquivar, menos daño, espinas), esquivas, guardias, Iaidō, Kawarimi
## (solo golpes físicos), escudos, sin KO y mi reducción: defensa contra el ataque básico, resistencia contra las
## habilidades. Devuelve lo que me quitó (0 si lo evité) para avisarle al servidor. No llega a 0 aquí: el KO del PvP
## lo avisa el servidor.
## no_esquiva: el que pegó tiene Peso pesado (Mastín): no se esquiva (cartas ni habilidades).
## precision: su nivel + Destreza (servidor), contra mi esquive. critico: solo lo salva el esquive perfecto.
## con_defensa: aunque no sea un golpe básico, lo frena mi defensa (habilidades de las clases de Fuerza y Destreza) y no mi defensa mágica.
func recibir_golpe_pvp(danio: int, de: Node3D, fisico: bool, ignora := 0.0, ejecuta := false, no_esquiva := false,
		precision := -1.0, critico := false, con_defensa := false) -> int:
	if ko or en_estasis() or danio <= 0:
		return 0
	if vida < 0.0:
		vida = vida_max()
	danio = CartasCombate.al_recibir(self, danio, de, no_esquiva)
	if danio <= 0:
		return 0
	if lanzador:
		danio = lanzador.al_recibir(danio, de, fisico, no_esquiva, precision, critico)
		if danio <= 0:
			return 0
	marcar_combate()
	desmontar()
	var final := danio
	if not ejecuta and progreso != null:
		final = progreso.danio_tras_defensa(danio, fisico or con_defensa, ignora)
	if is_instance_valid(mascota):
		final = mascota.cubre(final, de)
	vida = maxf(1.0, vida - final)
	_sin_danio = 0.0
	Son.ef(sonido_voz("herido"), global_position + Vector3(0, 1, 0))
	vida_cambiada.emit(int(vida), vida_max())
	CartasCombate.tras_recibir(self)
	return final


## Golpe de otro jugador que resolvió el servidor (no contesté a tiempo): quita esa fracción de la vida máxima.
## No llega a 0 aquí: el KO del PvP lo avisa el servidor.
func perder_vida_pvp(fraccion: float) -> void:
	if ko or fraccion <= 0.0:
		return
	if vida < 0.0:
		vida = vida_max()
	marcar_combate()
	desmontar()
	vida = maxf(1.0, vida - fraccion * vida_max())
	_sin_danio = 0.0
	vida_cambiada.emit(int(vida), vida_max())


## Vida que me devuelve el servidor sin ser una cura (no se le informa): la parte de un golpe que se llevó el Pastor
## que me cubre. Con tope, deja la vida en ese tope como mucho (Siete vidas: 1).
func devolver_vida(cantidad: int, tope := -1.0) -> void:
	if ko or vida < 0.0:
		return
	vida = minf(vida_max(), vida + cantidad)
	if tope >= 0.0:
		vida = minf(vida, tope)
	vida_cambiada.emit(int(vida), vida_max())


## Curación de habilidades (no pasa de la vida máxima).
func curar(cantidad: int) -> void:
	if ko or en_estasis():
		return
	if vida < 0.0:
		vida = vida_max()
	var antes := vida
	vida = minf(vida_max(), vida + cantidad)
	_cura_red += vida - antes
	vida_cambiada.emit(int(vida), vida_max())


## En línea, lo curado (habilidades, pociones, robo de vida, regeneración) se le informa al servidor, que lleva la
## vida del PvP (y solo acepta lo que permiten mis habilidades y pociones).
var _cura_red := 0.0
var _t_cura_red := 0.0


func _informar_cura(delta: float) -> void:
	_t_cura_red += delta
	if _t_cura_red < 0.25:
		return
	_t_cura_red = 0.0
	if _cura_red >= 1.0 and Red.en_mundo:
		Red.cura(int(_cura_red))
	_cura_red = 0.0


func curar_todo() -> void:
	vida = vida_max()
	vida_cambiada.emit(int(vida), vida_max())


func _regenerar(delta: float) -> void:
	if ko or vida < 0.0:
		return
	_sin_danio += delta
	var m := vida_max()
	if vida < m:
		var antes := int(vida)
		var previa := vida
		vida = minf(m, vida + regenera_vida() * delta)
		_cura_red += vida - previa
		if int(vida) != antes:
			vida_cambiada.emit(int(vida), m)


## Vida que recupera por segundo ahora (sube con el nivel; la mitad poco después de recibir daño).
func regenera_vida() -> float:
	var nivel := progreso.nivel if progreso != null else 1
	var r := REGENERA_BASE + REGENERA_POR_NIVEL * nivel
	if progreso != null:
		r += float(progreso.valores()["regen_vida"])              # Vitalidad
		r *= float(progreso.efectos_cartas()["regeneracion"])      # carta del Dragón Esmeralda Anciano
	return r * (REGENERA_EN_COMBATE if _sin_danio < REGENERA_TRAS else 1.0)


## Estados sobre este jugador (estados.gd): 0 = inmune (cartas), si no multiplica la duración.
func mult_duracion_estado(tipo: String) -> float:
	if progreso == null:
		return 1.0
	var ef: Dictionary = progreso.efectos_cartas()
	if ef["inmune"].has(tipo):
		return 0.0
	return float(ef["duracion"].get(tipo, 1.0)) * progreso.mult_estado(tipo)   # Vitalidad / Inteligencia los acortan


## Probabilidad de que un estado no le entre (Vitalidad, Inteligencia y Suerte; estados.gd la tira).
func prob_resistir_estado(tipo: String) -> float:
	return progreso.prob_resistir(tipo) if progreso != null else 0.0


## Estados que aplica este jugador (quemaduras al doble con la carta del Dragón de Fuego Anciano).
func mult_duracion_que_aplica(tipo: String) -> float:
	if tipo == "quemado" and progreso != null and bool(progreso.efectos_cartas()["quemado_doble"]):
		return 2.0
	return 1.0


# ------------------------------------------------------------------ montura

## Golpe dado o recibido: por COMBATE_MONTURA segundos no puede montar.
func marcar_combate() -> void:
	_combate_hasta = Time.get_ticks_msec() / 1000.0 + COMBATE_MONTURA


## Botón de montura (G en PC): monta la elegida en la pestaña Monturas si va a pie; se baja si va montado.
func alternar_montura() -> void:
	if montura != "":
		desmontar()
		return
	var m := ""
	var motivo := "Crea una montura en la pestaña Monturas"
	if progreso != null:
		m = progreso.montura
		motivo = progreso.motivo_no_montar(m)
	if motivo == "":
		if ko or control_externo or not puede_mover_estados:
			motivo = "Ahora no puedes montar"
		elif Time.get_ticks_msec() / 1000.0 < _combate_hasta:
			motivo = "No puedes montar en combate"
		elif not is_on_floor() or sonido_paso() == "paso_agua":
			motivo = "Aquí no puedes montar"
	if motivo != "":
		Kit.texto(get_tree().current_scene, global_position + Vector3(0, 2.4, 0), motivo, Color(1, 0.6, 0.55), 40)
		Son.ef("ui_error")
		return
	montar(m)


## Sube a la montura `m` (sin revisar reglas: para eso alternar_montura).
func montar(m: String) -> void:
	if not Montura.existe(m) or m == montura:
		return
	desmontar()
	montura = m
	_montura = MonturasMaine.crear(m, self)
	_montura.name = "Montura"
	modelo.add_child(_montura)
	_montura.cargar(m)
	_montura.poner_calidad_visual(_calidad_visual)
	_ajustar_jinete()
	Kit.estallido(get_tree().current_scene, global_position + Vector3(0, 0.6, 0),
			[Color(1, 1, 0.9), Color(0.95, 0.85, 0.6), Color.WHITE], 14, 2.5, 0.35)   # nubecita al aparecer
	Son.ef("salto", global_position)
	montura_cambiada.emit(montura)


## Se baja de la montura (si va montado).
func desmontar() -> void:
	if montura == "":
		return
	montura = ""
	volando = false                                    # en el aire: cae
	if _montura != null:
		MonturasMaine.retirar(_montura)
		_montura = null
	_ajustar_jinete()
	if is_inside_tree():
		Kit.estallido(get_tree().current_scene, global_position + Vector3(0, 0.6, 0),
				[Color(1, 1, 0.9), Color(0.95, 0.85, 0.6), Color.WHITE], 10, 2.0, 0.3)
	montura_cambiada.emit("")


## El jinete va sentado sobre la silla: sube sus modelos lo que diga la montura.
func _ajustar_jinete() -> void:
	var alto := Montura.silla(montura) if montura != "" else 0.0
	for m in _modelos:
		if is_instance_valid(m):
			m.position.y = alto


## Volando: Espacio mantenido (PC, si no está escribiendo) o el botón de saltar apretado (celular).
func _salto_mantenido() -> bool:
	if salto_tactil:
		return true
	var foco := get_viewport().gui_get_focus_owner()
	if foco is LineEdit or foco is TextEdit:
		return false
	return Input.is_physical_key_pressed(KEY_SPACE)


## Techo del vuelo: ALTURA_VUELO bloques sobre el suelo que tiene debajo. Sin suelo debajo (fuera del mapa):
## _sin_suelo, deja el techo que tenía.
func _actualizar_techo_vuelo() -> void:
	var desde := global_position + Vector3(0, 0.2, 0)
	var q := PhysicsRayQueryParameters3D.create(desde, desde - Vector3(0, ALTURA_VUELO + 60.0, 0), collision_mask, [get_rid()])
	var r := get_world_3d().direct_space_state.intersect_ray(q)
	_sin_suelo = r.is_empty()
	if not _sin_suelo:
		_techo_vuelo = float(r["position"].y) + ALTURA_VUELO
	elif _techo_vuelo == 0.0:
		_techo_vuelo = global_position.y + ALTURA_VUELO


## Volando, los muros invisibles sobre el agua y la lava (cuerpos "Muros" de mundo_zonas.gd) no lo frenan: al
## chocar uno, lo atraviesa. Se vuelven a respetar cuando está en tierra firme, sin volar.
func _muros_al_volar(en_suelo: bool) -> void:
	if volando:
		for i in get_slide_collision_count():
			var c := get_slide_collision(i).get_collider()
			if c is StaticBody3D and str(c.name).begins_with("Muros") and not c in _muros_ignorados:
				add_collision_exception_with(c)
				_muros_ignorados.append(c)
	elif not _muros_ignorados.is_empty() and en_suelo and sonido_paso() != "paso_agua":
		for c in _muros_ignorados:
			if is_instance_valid(c):
				remove_collision_exception_with(c)
		_muros_ignorados.clear()
