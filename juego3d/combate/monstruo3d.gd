extends Node3D
## Un monstruo para farmear (datos en juego/datos/monstruos.json, modelo en arte3d/monstruos/<id>/modelo.glb).
## Las variantes del continente central usan el modelo de otro ("modelo"), más grande ("escala") y con otro tono ("tinte").
## Pasea cerca de su punto de aparición; si es agresivo y ve al jugador (o si le pegan) lo persigue y lo ataca.
## Camina sobre el mundo por columnas (sube o baja hasta 1 bloque del mapa, no pisa agua ni lava) y no se
## aleja más de LARGO_CORREA de su punto: si se aleja, vuelve a casa y se cura.
## Al quedar sin vida queda KO con estrellitas (sin sangre), da experiencia y reaparece después de "reaparece" s.
## Está en el grupo "objetivo_combate": el ataque del jugador lo encuentra igual que al muñeco.

signal derrotado(m: Node3D)

const NumeroFlotante := preload("res://juego/combate/numero_flotante.gd")
const Estrellas := preload("res://juego3d/combate/estrellas.gd")
const Son := preload("res://juego3d/audio/son.gd")
const TEX_VACIA := preload("res://arte/hud/barra_vacia.png")
const TEX_LLENA := preload("res://arte/hud/barra_vida_enemigo_llena.png")

const RADIO_PASEO := 6.0          # bloques alrededor del punto de aparición
const VISTA := 6.0                # a qué distancia ve al jugador (agresivos)
const LARGO_CORREA := 16.0        # más lejos que esto de su punto: vuelve
## Alcance en altura: el golpe llega si el jugador no está más arriba que la cabeza del monstruo + ALCANCE_ARRIBA ni
## más abajo que ALCANCE_ABAJO (si no, en la copa de un árbol te pegaban desde abajo). Si no lo alcanza por
## RENDIRSE segundos, se rinde y vuelve a su lugar.
const ALCANCE_ARRIBA := 0.9
const ALCANCE_ABAJO := 1.8
const RENDIRSE := 4.0
const SUBE_MAX := 3.2             # 1 bloque del mapa
const ALTO_BLOQUE_PX := 127.6
const TIEMPO_KO := 2.5            # segundos tumbado antes de desaparecer

var datos := {}
var mundo: Node = null
var jugador: Node3D = null
var capa: Control = null          # superposición en pantalla (barras y números)
var origen := Vector3.ZERO
var vida := 1.0
var vida_max := 1.0
var radio := 0.5                  # para que el ataque del jugador alcance a los grandes
# efectos de estado de las habilidades (juego3d/habilidades/estados.gd)
var mult_estados := 1.0
var puede_mover_estados := true
var puede_atacar_estados := true
var fallo_estados := 0.0
var mult_danio_estados := 1.0     # debilitado
var mult_cadencia_estados := 1.0  # pulgas: ataca más lento

const Aviso := preload("res://juego3d/astra/aviso.gd")
const EspecialAnimal := preload("res://juego3d/combate/especial_animal.gd")
const CONTACTO := 0.55
var _aviso: Aviso
var _modelo: Node3D = null
# --- avance 10 (Infinall): material propio, sombra según calidad, jefes con brillo y luz ---
static var calidad_actual := 2      # la última que pidió CalidadAuto (los que aparecen después la toman)
var _mat: ShaderMaterial = null
var _mallas: Array[MeshInstance3D] = []
var _luz_jefe: OmniLight3D = null
# --- avance 11 (Infinall): animación procedural sobre un pivote que envuelve al modelo ---
var _pivote: Node3D = null          # respira, se estira/aplasta y se inclina; _modelo (dentro) gira hacia donde mira
var _t_anim := 0.0
var _fase := 0.0                    # desfase por monstruo, para que no respiren sincronizados
var _pos_previa := Vector3.ZERO
var _vel_suave := Vector3.ZERO
var _anim_activa := true
var _salto_previo := 0.0
# --- avance 12 (Infinall): telégrafo de ataque. El golpe llega después del aviso, así se puede esquivar ---
var _t_telegr := -1.0               # < 0 = apagado; 0..1 = progreso
var _dur_telegr := 0.0
var _golpe_pendiente := false       # el daño se aplica al empezar la fase de golpe (55 %)
var _luz_telegr: OmniLight3D = null
# --- avance 14 (Infinall): destello de impacto al recibir un golpe ---
var _t_flash := -1.0
var _dur_flash := 0.14
var _flash_inicial := 0.0
var _escala_golpe := Vector3.ONE    # _animar_vida multiplica la escala del pivote por esto
var _estado := "paseo"            # paseo | caza | vuelta | ko
var _destino := Vector3.ZERO
var _espera := 0.0
var _enfriamiento := 0.0
var _t := 0.0
var _t_ko := 0.0
var _angulo := 0.0
var _barra: TextureProgressBar = null
var _nombre: Label = null
var _estrellas: Node3D = null
var _escena_modelo: PackedScene  # Compartida por ResourceLoader mientras haya ejemplares vivos.
var _escala := 1.0                # variantes del continente central: más grandes
var _sin_alcance := 0.0           # segundos con el jugador cerca pero fuera de su alcance en altura
# Minijefes de las monturas ("cuadros" en monstruos.json): el modelo trae varias poses (quieto, camina1, camina2,
# carga, golpe, especial) y se muestra una a la vez. Sus especiales viven en especial_animal.gd.
const CUADROS := ["quieto", "camina1", "camina2", "carga", "golpe", "especial"]
var _cuadros := {}                # nombre -> nodo de esa pose (vacío si el modelo es de una pieza)
var _cuadro := ""
var _andando := false
var cuadro_forzado := ""          # el especial elige la pose mientras dura
var mult_furia := 1.0             # furia del lobo alfa: más rápido y ataca más seguido
var _especial: Node = null
const VIDA_ANIMAL := preload("res://juego3d/combate/vida_animal.gd")
var _vida: RefCounted = null      # minijefes animales con partes: parpadean, orejas, cola, ruidos (vida_animal.gd)
const VIDA_HIELO := preload("res://juego3d/combate/vida_hielo.gd")
const VIDA_SOMBRA := preload("res://juego3d/combate/vida_sombra.gd")
var _hielo: Node3D = null         # monstruos de hielo del Glaciar: escarcha, luces, puntas, estallido (vida_hielo.gd)
const TIRO_HIELO := preload("res://juego3d/combate/tiro_hielo.gd")
var _tiro: Node3D = null          # ataque a distancia ("distancia" en los datos; tiro_hielo.gd)
# Criaturas facetadas con esqueleto y animaciones propias ("kit" en los datos): un solo script hace su cuerpo, sus efectos y sus
# ataques. Usan facetado.gdshader en vez del de vóxeles y no llevan los saltitos ni las inclinaciones de los demás.
# Los comunes, que se ven de a muchos, parten de criatura_comun.gd (la ardilla es anterior y trae lo suyo).
const KITS := {"leon_alba": "res://juego3d/combate/leon_alba.gd", "raton_ladron": "res://juego3d/combate/raton_ladron.gd",
		"ardilla_bellotera": "res://juego3d/combate/ardilla_bellotera.gd", "mapache": "res://juego3d/combate/ardilla_bellotera.gd",
		"buho": "res://juego3d/combate/buho_hechicero.gd", "cangrejo": "res://juego3d/combate/cangrejo_boxeador.gd",
		"bisonte_blindado": "res://juego3d/combate/bisonte_blindado.gd",
		"cangrejo_maestro": "res://juego3d/combate/cangrejo_maestro.gd", "lobo_alfa": "res://juego3d/combate/lobo_feroz.gd",
		"gallo_bravo": "res://juego3d/combate/gallo_espartano.gd", "erizo": "res://juego3d/combate/erizo_espadachin.gd",
		"oso_nieves": "res://juego3d/combate/oso_forzudo.gd", "gaviota": "res://juego3d/combate/gaviota_chillona.gd",
		"pulpo": "res://juego3d/combate/pulpo_vanidoso.gd", "cocodrilo": "res://juego3d/combate/cocodrilo_tirano.gd",
		"cabra_montes": "res://juego3d/combate/cabra_montanista.gd",
		"murcielago": "res://juego3d/combate/murcielago_dramatico.gd", "aguila_cumbres": "res://juego3d/combate/aguila_valkiria.gd",
		"sapo_ninja": "res://juego3d/combate/criatura_tecnica.gd", "lince_comando": "res://juego3d/combate/criatura_tecnica.gd",
		"halcon_piloto": "res://juego3d/combate/criatura_tecnica.gd",
		"tigre_muay_thai": "res://juego3d/combate/muay_thai.gd", "pantera_muay_thai": "res://juego3d/combate/muay_thai.gd",
		"hiena_punk": "res://juego3d/combate/hiena_punk.gd", "hiena_carronera": "res://juego3d/combate/hiena_carronera.gd",
		"jabali_rockero": "res://juego3d/combate/jabali_rockero.gd",
		"zorrillo_granadero": "res://juego3d/combate/zorrillo_granadero.gd",
		"salamandra_malabarista": "res://juego3d/combate/salamandra_malabarista.gd",
		"cuervo_agorero": "res://juego3d/combate/cuervo_agorero.gd",
		"escorpion": "res://juego3d/combate/escorpiona_sobreprotectora.gd",
		"escorpion_pistolero": "res://juego3d/combate/escorpion_pistolero.gd",
		"rata_granjera": "res://juego3d/combate/criatura_disenada.gd",
		"pulga_luchadora": "res://juego3d/combate/criatura_disenada.gd",
		"caracol_ermitano": "res://juego3d/combate/criatura_disenada.gd",
		"armadillo_caballero": "res://juego3d/combate/criatura_disenada.gd",
		"heraldo_abismo": "res://juego3d/combate/criatura_disenada.gd",
		"dragon_esmeralda": "res://juego3d/combate/dragon_esmeralda.gd"}
var _kit: Node = null
var _cubierto := 0.0               # qué parte del daño le tapa otro monstruo, y hasta cuándo (cubrir)
var _cubierto_hasta := -1.0
var renacido := false             # reaparece en su lugar después de derrotado (monstruos.gd): el kit puede hacer su entrada


func preparar(d: Dictionary, punto: Vector3) -> void:
	datos = d
	vida_max = float(d["vida"])
	vida = vida_max
	radio = float(d.get("radio", 0.5))
	origen = punto
	global_position = punto
	_destino = punto
	add_to_group("objetivo_combate")
	_mat = ShaderMaterial.new()
	_mat.shader = load("res://juego3d/materiales/%s.gdshader" % ("facetado" if d.has("kit") else "voxel"))
	if d.has("tinte"):                                    # variantes del continente central: otro tono
		var t: Array = d["tinte"]
		_mat.set_shader_parameter("luz_calida", Color(float(t[0]), float(t[1]), float(t[2])))
	if _es_jefe():
		_mat.set_shader_parameter("brillo_extra", 0.13)   # los jefes relucen un poco siempre
		_mat.set_shader_parameter("fuerza_rim", 0.75)     # y se recortan más del fondo
	_escala = float(d.get("escala", 1.0))
	_pivote = Node3D.new()
	add_child(_pivote)
	# Elegir antes de instanciar evita mantener dos modelos hasta el fin del cuadro.
	var ligero := "res://arte3d/monstruos_bajo/%s/modelo.glb" % _id_modelo()
	if calidad_actual>=3 and not d.has("kit") and ResourceLoader.exists(ligero):      # los de kit traen su malla liviana adentro
		_poner_modelo(ligero,true)
	else:
		_poner_modelo("res://arte3d/monstruos/%s/modelo.glb" % _id_modelo(),false)
	add_to_group("monstruos")                             # CalidadAuto les baja la calidad en celulares viejos
	if _es_jefe():
		_luz_jefe = OmniLight3D.new()                     # aura cálida que anuncia al jefe
		_luz_jefe.position = Vector3(0, float(d.get("alto", 2.0)) * 0.6, 0)
		_luz_jefe.light_color = Color(Aviso.TONOS.get(str(d.get("id","")),"ffb86b"))
		_luz_jefe.light_energy = 1.05
		_luz_jefe.omni_range = float(d.get("radio", 1.5)) * 6.0 + 6.0
		_luz_jefe.shadow_enabled = false
		add_child(_luz_jefe)
	if KITS.has(d.get("kit", "")):
		_kit = load(KITS[d["kit"]]).new()
		_kit.preparar(self, str(d["kit"]))
		_especial = _kit                                  # la caza le pregunta a él qué ataque usar
		add_child(_kit)
	elif d.has("especial"):
		_especial = EspecialAnimal.new()
		_especial.name = "Especial"
		_especial.preparar(self, str(d["especial"]))
		add_child(_especial)
	if d.has("hielo"):
		_hielo = VIDA_HIELO.new()
		_hielo.preparar(self, str(d["hielo"]), calidad_actual)
		add_child(_hielo)
	elif d.has("sombra"):                                 # los de la Sombra: cuerpo_sombra.gd + vida_sombra.gd
		_hielo = VIDA_SOMBRA.new()
		_hielo.preparar(self, str(d["sombra"]), calidad_actual)
		add_child(_hielo)
	if d.has("distancia") and not replica:
		_tiro = TIRO_HIELO.new()
		_tiro.preparar(self, d["distancia"], calidad_actual)
		add_child(_tiro)
	_angulo = randf() * TAU
	_modelo.rotation.y = _angulo
	_pos_previa = punto
	_fase = float(hash(str(d.get("id", "")) + str(get_instance_id())) % 1000) / 1000.0 * TAU
	poner_calidad(calidad_actual)
	if capa != null:
		_barra = TextureProgressBar.new()
		_barra.texture_under = TEX_VACIA
		_barra.texture_progress = TEX_LLENA
		_barra.max_value = vida_max
		_barra.value = vida
		_barra.scale = Vector2.ONE * 0.3
		capa.add_child(_barra)
		_nombre = Label.new()
		_nombre.text = "Nv %d  %s" % [int(d["nivel"]), str(d["nombre"])]
		_nombre.add_theme_font_size_override("font_size", 22 if d["rango"] == "normal" else 28)
		_nombre.add_theme_color_override("font_color", Color(1, 0.86, 0.5) if d["rango"] != "normal" else Color.WHITE)
		_nombre.add_theme_color_override("font_outline_color", Color(0.1, 0.07, 0.1))
		_nombre.add_theme_constant_override("outline_size", 8)
		capa.add_child(_nombre)


## Carga el modelo dentro del pivote con el material del monstruo (normal o ligero).
func _poner_modelo(ruta: String, es_bajo: bool) -> void:
	var rot := Vector3.ZERO
	if _modelo != null and is_instance_valid(_modelo):
		rot = _modelo.rotation
		_modelo.queue_free()
	_escena_modelo = load(ruta) as PackedScene
	_cuadros.clear()
	_cuadro = ""
	if not es_bajo and bool(datos.get("cuadros", false)):
		_modelo = Node3D.new()                            # una pose por hijo; se ve una sola
		var carpeta := ruta.get_base_dir()
		for nombre in CUADROS:
			var r := ruta if nombre == "quieto" else "%s/%s.glb" % [carpeta, nombre]
			if not ResourceLoader.exists(r):
				continue
			var pose: Node3D = (_escena_modelo if nombre == "quieto" else load(r) as PackedScene).instantiate()
			pose.visible = nombre == "quieto"
			_modelo.add_child(pose)
			_cuadros[nombre] = pose
		_cuadro = "quieto"
		_vida = VIDA_ANIMAL.new()
		if not _vida.preparar(_id_modelo(), _cuadros):
			_vida = null
	else:
		_vida = null
		_modelo = _escena_modelo.instantiate()
	_modelo.rotation = rot
	_modelo.scale = Vector3.ONE * _escala
	_modelo.set_meta("es_bajo", es_bajo)
	_mallas.clear()
	for mi in _modelo.find_children("*", "MeshInstance3D", true, false):
		var mesh := mi as MeshInstance3D
		mesh.material_override = _mat
		_mallas.append(mesh)
	_pivote.add_child(_modelo)


## Las variantes del centro usan el modelo de otro monstruo ("modelo" en monstruos.json: también decide qué material sueltan). "malla": se ven
## con otro, porque el de su base cambió (el Búho del Rey y el nival siguen siendo el búho de cajas) o porque tienen el suyo (Cangrejo gigante).
func _id_modelo() -> String:
	return str(datos.get("malla", datos.get("modelo", datos.get("id", ""))))


## CalidadAuto lo llama (grupo "monstruos"). 0-1 = sombra y animación · 2 = sin sombra ·
## 3 = sin sombra, sin aura, sin animación y modelo ligero.
func poner_calidad(n: int) -> void:
	calidad_actual = n
	_anim_activa = n < 3
	if n >= 2:
		_apagar_luz_ataque()
	if not _anim_activa and _pivote != null:
		_modelo.rotation.x = 0
		if _estado!="ko":
			_modelo.rotation.z = 0
		_pivote.scale = Vector3.ONE
		_pivote.position = Vector3.ZERO
		_pivote.rotation = Vector3.ZERO
	if _mat != null:
		_mat.set_shader_parameter("calidad", n)
	var ruta_bajo := "res://arte3d/monstruos_bajo/%s/modelo.glb" % _id_modelo()
	if _modelo != null and is_instance_valid(_modelo):
		var es_bajo: bool = _modelo.get_meta("es_bajo", false)
		if n >= 3 and not es_bajo and not datos.has("kit") and ResourceLoader.exists(ruta_bajo):
			_poner_modelo(ruta_bajo, true)
		elif n < 3 and es_bajo:
			_poner_modelo("res://arte3d/monstruos/%s/modelo.glb" % _id_modelo(), false)
	for mi in _mallas:
		if is_instance_valid(mi):
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if n < 2 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if _luz_jefe != null and is_instance_valid(_luz_jefe):
		_luz_jefe.visible = n < 3
	if _hielo != null and is_instance_valid(_hielo):
		_hielo.poner_calidad(n)
	if _kit != null and is_instance_valid(_kit) and _kit.is_inside_tree():
		_kit.poner_calidad(n)
	if _tiro != null and is_instance_valid(_tiro):
		_tiro.poner_calidad(n)


func _exit_tree() -> void:
	if _es_jefe():
		Son.jefe_suelta(self)
	if is_instance_valid(_barra):
		_barra.queue_free()
	if is_instance_valid(_nombre):
		_nombre.queue_free()


# ------------------------------------------------------------------ combate

## de_bot: el golpe es de un bot (juego3d/bots): si es el que lo derrota, el jugador no gana experiencia ni botín.
var ultimo_de_bot := false


var impacto_sala: Callable
var indice_red := -1
var generacion := -1
var replica := false
var esperando_red := false
var _pred_hasta := 0                    # ms: hasta cuándo se respeta el daño mostrado antes de que confirme el servidor
var destino_red := Vector3.ZERO
var _celda_red := Vector2i(999999, 999999)
var _altura_red := 0.0
# Los ataques especiales los ve todo el que está cerca: el juego que maneja al monstruo avisa cada uno (avisar_acto → servidor → monstruos.gd)
# y en los demás lo repite el mismo script que lo hace (acto_red), apuntado al jugador que lo maneja y sin tocar al que mira.
var al_acto: Callable                   # (acto, segundos, puntos, corta): a dónde se avisa (monstruos.gd)
const MEMORIA := 8.0                    # segundos que una copia recuerda contra quién pelea: hay cosas que vuelan después de terminado el ataque
var _blanco: Node3D = null              # ese jugador, visto desde acá (jugador_remoto.gd)
var _blanco_hasta := -1.0
var _alcanza_en := 0.0                  # segundos que espera quieto, después de un ataque, a que la posición de la red llegue adonde terminó


## Contra quién es lo que está haciendo: el jugador de este juego o, si lo maneja otro, ese otro. null = nadie a la vista.
func victima() -> Node3D:
	if ajeno():
		return _blanco if is_instance_valid(_blanco) else null
	return jugador


## ¿Está peleando con otro jugador? (lo maneja él, y hace poco que avisó un ataque)
func ajeno() -> bool:
	return replica and _t < _blanco_hasta


## Sigue en lo mismo aunque no lleguen avisos (el Búho flotando entre un ataque y otro).
func recuerda(s: float) -> void:
	_blanco_hasta = maxf(_blanco_hasta, _t + s)


## Empezó un ataque especial: que lo vean los demás. dura: segundos en que ningún otro se lo puede llevar. puntos: números para que salga igual.
## acto "" = se lo cortaron; "+algo" = algo que pasó en medio. corta: lo maneja otro, pero acá lo aturdieron: se lo corta y lo pasa a manejar este juego.
func avisar_acto(acto: String, dura := 0.0, puntos := [], corta := false) -> void:
	if al_acto.is_valid() and generacion >= 0 and replica == corta:
		al_acto.call(acto, dura, puntos, corta)


## Lo que hizo en este juego un aturdido (o un hielo, un derribo...) le cortó el ataque: se lo dice a los demás.
func le_cortaron() -> void:
	avisar_acto("", 0.0, [], replica)


## El que lo maneja avisó: d = {gen, a, x, z, p}; de: ese jugador.
func acto_red(d: Dictionary, de: Node3D) -> void:
	if _estado == "ko" or esperando_red or int(d.get("gen", -1)) != generacion:
		return
	replica = true                                    # si lo avisa otro, es que ya no lo manejo yo
	_terminar_telegr()
	_blanco = de
	_blanco_hasta = _t + MEMORIA
	var acto := str(d.get("a", ""))
	var puntos: Array = d.p if d.get("p") is Array else []
	var quien: Node = _tiro if acto == "tiro" else _especial
	var otro: Node = _especial if acto == "tiro" else _tiro      # los que tienen de los dos (salto y telaraña): empieza uno, se termina el otro
	if otro != null and otro.en_acto() and not acto.begins_with("+"):
		otro.acto_red("", [])
	if quien == null:
		return
	if acto != "" and not acto.begins_with("+") and puede_atacar_estados:
		_ir_a(float(d.x), float(d.z), quien.has_method("llega_de_golpe") and quien.llega_de_golpe(acto))
	quien.acto_red(acto, puntos)


## Lo pone donde estaba en el juego del que lo maneja; el cuerpo no salta: se desliza hasta ahí (_modelo.position vuelve sola a cero).
func _ir_a(x: float, z: float, de_golpe: bool) -> void:
	var falta := _plano(global_position - Vector3(x, 0, z))
	destino_red = Vector3(x, global_position.y, z)
	global_position = destino_red
	if de_golpe or falta.length() > 4.0:
		_modelo.position = Vector3.ZERO
		global_position.y = mundo.superficie(mundo.celda_de(global_position))
	else:
		_modelo.position += falta


## Con un ataque de estos, a las copias las mueve el ataque y no la red.
func _en_acto() -> bool:
	return (_especial != null and _especial.en_acto()) or (_tiro != null and _tiro.en_acto())


func aplicar_red(d: Dictionary) -> void:
	esperando_red = false
	if _estado == "ko":
		return
	var primera := generacion != int(d.gen)
	generacion = int(d.gen)
	replica = not bool(d.local_ai)
	destino_red = Vector3(float(d.x), global_position.y, float(d.z))
	if primera or replica:
		_terminar_telegr()
	if primera:
		global_position = destino_red
		_celda_red = mundo.celda_de(destino_red)
		_altura_red = mundo.superficie(_celda_red)
		global_position.y = _altura_red
	var diferencia := int(vida) - int(d.hp)
	if diferencia < 0 and not primera and Time.get_ticks_msec() < _pred_hasta:
		return                                          # el servidor aún no cuenta el golpe que ya mostramos
	if diferencia > 0 and not primera:
		_aplicar_dano(diferencia, false)
	else:
		vida = float(d.hp)
		if _barra:
			_barra.value = vida
		if vida <= 0:
			_caer()

## Otro monstruo lo tapa con su escudo (Bisonte Blindado): por `s` segundos recibe esa parte menos. true = recién lo empieza a tapar.
func cubrir(parte: float, s: float) -> bool:
	var nuevo := _t >= _cubierto_hasta
	_cubierto = parte
	_cubierto_hasta = _t + s
	return nuevo


func recibir_critico(danio: int) -> void:
	recibir_golpe(danio, false, true)


func recibir_golpe(danio: int, de_bot := false, critico := false) -> void:
	if esperando_red:
		return
	if _t < _cubierto_hasta:
		danio = maxi(1, int(round(danio * (1.0 - _cubierto))))
	if _estado != "ko" and _kit != null and _kit.has_method("al_recibir"):
		danio = _kit.al_recibir(danio, de_bot)            # la ardilla a veces se tapa con la cola
	if generacion >= 0:
		if not de_bot and _estado != "ko":
			if impacto_sala.is_valid():
				impacto_sala.call(danio)
			else:
				Red.golpear_fauna(indice_red, generacion, danio)
			# predicción: el golpe se ve y se siente al instante (número, destello, barra); el servidor confirma
			# después. Nunca lo derriba localmente: el KO y el premio los decide el servidor.
			_pred_hasta = Time.get_ticks_msec() + 1500
			_aplicar_dano(mini(danio, maxi(0, int(vida) - 1)), false, critico)
		return
	_aplicar_dano(danio, de_bot, critico)


func _posicion_danio() -> Vector2:
	var cam := get_viewport().get_camera_3d()
	if cam == null or cam.is_position_behind(global_position):
		return Vector2(-1000, -1000)
	return _en_pantalla(float(datos["alto"]) * ALTO_BLOQUE_PX + 30.0)


func _aplicar_dano(danio: int, de_bot: bool, critico := false) -> void:
	if _estado == "ko":
		return
	ultimo_de_bot = de_bot
	vida = maxf(0.0, vida - danio)
	if _barra:
		_barra.value = vida
	if capa:
		NumeroFlotante.crear(capa, _posicion_danio(), danio, critico or float(danio) >= vida_max * 0.12, self, _posicion_danio)
	var fuerte := float(danio) >= vida_max * 0.12           # golpes grandes: destello más largo
	if _anim_activa:
		var desde := Vector3.ZERO
		if not de_bot and jugador != null and is_instance_valid(jugador):
			desde = jugador.global_position
		flash_impacto(fuerte, desde)
	else:
		_modelo.scale = Vector3(1.15, 0.85, 1.15) * _escala   # celulares viejos: el aplastón simple de antes
		flash_impacto(fuerte)
	if vida <= 0.0:
		_caer()
	else:
		if randf() < 0.5:
			_grito("herido", _tono_voz())
		_empezar_caza()


func _caer() -> void:
	_terminar_telegr()
	_estado = "ko"
	_t_ko = TIEMPO_KO
	_grito("muere")
	if _es_jefe():
		Son.ef("victoria_jefe")
		Son.jefe_suelta(self)
	remove_from_group("objetivo_combate")
	if _kit == null:                                      # los de kit caen con su propia animación
		_modelo.rotation.z = PI / 2.0                       # tumbado de lado
		var soporte := Node3D.new()
		soporte.position.y = float(datos["alto"]) - 1.9
		add_child(soporte)
		_estrellas = Estrellas.new()
		soporte.add_child(_estrellas)
	derrotado.emit(self)
	if is_inside_tree():                                  # los personajes con esqueleto que peleaban cerca, en todas las pantallas
		get_tree().call_group("personajes_vivos", "vio_caer", self, str(datos.get("rango", "normal")) != "normal")


## Empieza el ataque: primero el aviso (brillo, carga hacia atrás, luz naranja) y el golpe llega después.
func _atacar() -> void:
	_enfriamiento = float(datos["enfriamiento"]) * mult_cadencia_estados / mult_furia
	_t_telegr = 0.0
	var suyo = _kit.get("dura_aviso") if _kit != null else null
	_dur_telegr = float(suyo) if suyo != null else (0.75 if _es_jefe() else 0.45)
	_golpe_pendiente = true
	if _kit != null:
		_kit.al_atacar(_dur_telegr * CONTACTO)
	if not _aviso:
		_aviso = Aviso.new()
		add_child(_aviso)
		_aviso.preparar(str(datos.get("id","")),_radio_golpe())
	_aviso.actualizar(0,0,_es_jefe() and calidad_actual<2)

func _radio_golpe() -> float:
	return float(datos["alcance"]) * 1.25


## El golpe de verdad (al pasar la carga del aviso). Si el jugador se alejó a tiempo, lo esquiva.
func _golpear() -> void:
	_golpe_pendiente = false
	if _estado == "ko" or not puede_atacar_estados or jugador == null or not is_instance_valid(jugador):
		return
	if _plano(jugador.global_position - global_position).length() > _radio_golpe() \
			or not _alcanza_altura():
		Son.ef("blandir_punos", global_position, -6.0, _tono_voz())
		return
	var base := float(datos["ataque"])
	var danio := int(round(randf_range(base * 0.85, base * 1.15) * mult_danio_estados))
	if _kit == null:
		_modelo.position += _adelante() * 0.25              # embestida corta
	Son.ef("blandir_punos", global_position, -4.0, _tono_voz())
	if fallo_estados > 0.0 and randf() < fallo_estados:
		return
	if jugador.has_method("recibir_danio"):
		jugador.recibir_danio(danio, self)
		if generacion >= 0 and not impacto_sala.is_valid():
			Red.danio_fauna(indice_red, generacion, danio)      # para el reparto: quién aguantó más
		if _especial != null:
			_especial.golpe_visual(jugador.global_position)


## Pasa a perseguir al jugador (sonido de alerta la primera vez; los jefes rugen y cambian la música).
func _empezar_caza() -> void:
	if _estado == "caza":
		return
	_estado = "caza"
	if _es_jefe():
		Son.ef("jefe_rugido", global_position)
		Son.jefe_caza(self)
	else:
		_grito("alerta", _tono_voz())


## Su voz ("herido", "alerta" o "muere"). Las criaturas de kit pueden traer la suya ("voz" en el kit); si no, la de todos.
func _grito(cual: String, tono := 1.0) -> void:
	var propias = _kit.get("voz") if _kit != null else null
	if propias is Dictionary and propias.has(cual):
		var suya := str((propias[cual] as Array).pick_random())
		if suya != "":
			Son.ef(suya, global_position, 0.0, 0.85 if _es_jefe() else 1.0)
	else:
		Son.ef("monstruo_" + cual, global_position, 0.0, tono)


func _es_jefe() -> bool:
	return str(datos.get("rango", "normal")) == "jefe"


## Los monstruos grandes suenan más graves.
func _tono_voz() -> float:
	return clampf(1.5 - float(datos.get("alto", 1.0)) * 0.12, 0.6, 1.4)


# ------------------------------------------------------------------ movimiento

func _process(delta: float) -> void:
	_t += delta
	var escala := Vector3.ONE * _escala
	var actual := _modelo.scale
	if actual != escala:
		_modelo.scale = actual.lerp(escala, clampf(10.0 * delta, 0.0, 1.0))
	var pos := _modelo.position
	if pos != Vector3.ZERO:
		_modelo.position = pos.lerp(Vector3.ZERO, clampf(8.0 * delta, 0.0, 1.0))
	_actualizar_barra()
	_animar_vida(delta)
	if _estado == "ko":
		_t_ko -= delta
		if _t_ko <= 0.0:
			queue_free()
		return
	if esperando_red:
		return
	if replica:
		if _en_acto():
			_alcanza_en = 0.7
			_animar(false)
			return
		var desplazamiento := _plano(destino_red - global_position)
		if _alcanza_en > 0.0:
			_alcanza_en -= delta
			if desplazamiento.length_squared() > 0.8:
				_animar(false)
				return                                # la red viene atrás: que no retroceda para volver a avanzar
			_alcanza_en = 0.0
		var andando := desplazamiento.length_squared() > 0.001
		var arriba: bool = _kit != null and _kit.get("en_el_aire") == true      # volando, la altura y hacia dónde mira son cosa suya
		if andando:
			if not arriba:
				_mirar(desplazamiento)
			global_position += desplazamiento * (1.0 - exp(-14.0 * delta))
		var celda: Vector2i = mundo.celda_de(global_position)
		if celda != _celda_red:
			_celda_red = celda
			_altura_red = mundo.superficie(celda)
		if not arriba:
			global_position.y = lerpf(global_position.y, _altura_red, minf(1.0, delta * 12.0))
		_animar(andando)
		return
	_enfriamiento = maxf(0.0, _enfriamiento - delta)
	if _especial != null and _especial.ocupado():
		return                                        # el especial mueve al monstruo mientras dura
	if _kit != null and _t_telegr >= 0.0 and _estado == "caza":
		if jugador != null and is_instance_valid(jugador):
			_mirar(_plano(jugador.global_position - global_position))
		return                                        # pega plantado, sin patinar (el paso adelante lo da el kit)
	if _tiro != null and _tiro.ocupado():
		_animar(false)
		return                                        # quieto mientras lanza su ataque a distancia
	var jug_ok: bool = jugador != null and is_instance_valid(jugador) and not (jugador.get("ko") == true) \
			and not (jugador.get("invisible") == true)
	var dist_jug := _plano(jugador.global_position - global_position).length() if jug_ok else INF
	var lejos_casa := _plano(global_position - origen).length()

	if _estado == "paseo" and jug_ok and bool(datos["agresivo"]) and dist_jug < VISTA:
		_empezar_caza()
	if _estado == "caza" and (not jug_ok or lejos_casa > LARGO_CORREA):
		_estado = "vuelta"
		if _es_jefe():
			Son.jefe_suelta(self)

	var objetivo := global_position
	var rapidez := float(datos["velocidad"]) * mult_estados * mult_furia
	match _estado:
		"caza":
			if _especial != null and _t_telegr < 0.0 and _especial.intentar(dist_jug):
				return
			if _tiro != null and _t_telegr < 0.0 and puede_atacar_estados and _alcanza_altura() and _tiro.intentar(dist_jug):
				return
			if dist_jug <= float(datos["alcance"]):
				_mirar(_plano(jugador.global_position - global_position))
				if not _alcanza_altura():
					# arriba de un árbol o de un muro: no llega; después de un rato se rinde y vuelve
					_sin_alcance += delta
					if _sin_alcance >= RENDIRSE:
						_sin_alcance = 0.0
						_estado = "vuelta"
						if _es_jefe():
							Son.jefe_suelta(self)
					_animar(false)
					return
				_sin_alcance = 0.0
				if _enfriamiento <= 0.0 and puede_atacar_estados:
					_atacar()
				return
			_sin_alcance = 0.0
			objetivo = jugador.global_position
			if _tiro != null:                             # los de distancia: se alejan o esperan a buena distancia
				var huir: Vector3 = _tiro.retirada(dist_jug)
				if huir != Vector3.ZERO:
					objetivo = huir
				elif _tiro.en_puesto(dist_jug):
					_mirar(_plano(jugador.global_position - global_position))
					_animar(false)
					return
		"vuelta":
			objetivo = origen
			rapidez *= 1.6
			if generacion < 0:
				vida = minf(vida_max, vida + vida_max * 0.5 * delta)
			if _plano(origen - global_position).length() < 0.6:
				_estado = "paseo"
				_espera = 1.0
		"paseo":
			_espera -= delta
			if _espera > 0.0:
				_animar(false)
				return
			if _plano(_destino - global_position).length() < 0.4:
				var a := randf() * TAU
				var r := randf() * RADIO_PASEO
				_destino = origen + Vector3(cos(a) * r, 0, sin(a) * r)
				_espera = randf_range(1.5, 4.0)
				return
			objetivo = _destino
			var paseo = _kit.get("v_paseo") if _kit != null else null      # los de kit pueden pasear a su propio paso
			rapidez = float(paseo) * mult_estados if paseo != null else rapidez * 0.5
	if not puede_mover_estados:
		_animar(false)
		return
	_caminar(objetivo, rapidez, delta)


func _caminar(objetivo: Vector3, rapidez: float, delta: float) -> void:
	var d := _plano(objetivo - global_position)
	if d.length() < 0.05:
		_animar(false)
		return
	var paso := d.normalized() * minf(rapidez * delta, d.length())
	var nueva := global_position + paso
	if preload("res://juego3d/habilidades/muro_fuego.gd").bloquea(self, global_position, nueva, false, radio):
		_animar(false)
		return
	var c0: Vector2i = mundo.celda_de(global_position)
	var c1: Vector2i = mundo.celda_de(nueva)
	if c1 != c0:
		var h0: float = mundo.superficie(c0)
		var h1: float = mundo.superficie(c1)
		if absf(h1 - h0) > SUBE_MAX or mundo.es_agua_o_lava(c1):
			if _kit != null and _kit.has_method("sin_paso") and _kit.sin_paso(objetivo, rapidez * delta):
				return                                        # el que sabe volar pasa igual
			_destino = global_position                    # no puede pasar: busca otro lado
			if _estado == "caza":
				_estado = "vuelta"
			_animar(false)
			return
	global_position.x = nueva.x
	global_position.z = nueva.z
	var suelo: float = mundo.superficie(c1)
	global_position.y = lerpf(global_position.y, suelo, clampf(12.0 * delta, 0.0, 1.0))
	_mirar(d)
	_animar(true)


func _mirar(dir: Vector3) -> void:
	if dir.length() > 0.01:
		_angulo = atan2(dir.x, dir.z)
	_modelo.rotation.y = lerp_angle(_modelo.rotation.y, _angulo, 0.2)


## Saltitos al caminar (los de una pieza; los de varias poses además cambian de pose, ver _elegir_cuadro).
func _animar(moviendo: bool) -> void:
	_andando = moviendo
	if _hielo != null or _kit != null:                    # los de hielo dan pasos de verdad (cuerpo_hielo.gd); los de kit, también
		return
	var salto := absf(sin(_t * 9.0)) * 0.12 if moviendo else 0.0
	_modelo.position.y = maxf(_modelo.position.y, salto)


## Minijefes de varias poses: el especial manda; si no, carga/golpe en el aviso, paso al caminar y quieto.
func _elegir_cuadro() -> void:
	if _cuadros.is_empty():
		return
	var quiere := "quieto"
	if _estado == "ko":
		quiere = "quieto"
	elif cuadro_forzado != "":
		quiere = cuadro_forzado
	elif _t_telegr >= 0.0:
		quiere = "carga" if _t_telegr < CONTACTO else ("golpe" if _t_telegr < 0.85 else "quieto")
	elif _andando:
		var ritmo := float(datos.get("velocidad", 3.0)) * mult_furia * 1.6
		quiere = ["camina1", "quieto", "camina2", "quieto"][int(_t * ritmo) % 4]
	if quiere == _cuadro or not _cuadros.has(quiere):
		return
	if _cuadros.has(_cuadro):
		_cuadros[_cuadro].visible = false
	_cuadros[quiere].visible = true
	_cuadro = quiere


## Avance 11: respiración, estirar/aplastar con los saltitos e inclinación hacia donde corre.
## Mueve solo el pivote (escala, altura, inclinación): no toca vértices ni colisiones.
func _animar_vida(delta: float) -> void:
	if _pivote == null:
		return
	_elegir_cuadro()
	if _vida != null and _cuadros.has(_cuadro):
		_vida.vivir(delta, _cuadros[_cuadro], _andando, self, _estado == "ko" or (_cuadro == "especial" and _vida.especie in ["armadillo", "cangrejo"]))
	_actualizar_telegr(delta)
	_actualizar_flash(delta)
	if _kit != null:                                      # respira, se inclina y pega con sus animaciones
		_pos_previa = global_position
		return
	if not _anim_activa or _estado == "ko":
		var escala := _pivote.scale
		if escala != Vector3.ONE:
			_pivote.scale = escala.lerp(Vector3.ONE, clampf(delta * 10.0, 0.0, 1.0))
		if _pivote.rotation != Vector3.ZERO:
			_pivote.rotation = Vector3.ZERO
		_pos_previa = global_position
		return
	_t_anim += delta
	var v := (global_position - _pos_previa) / maxf(delta, 0.0001)
	_pos_previa = global_position
	_vel_suave = _vel_suave.lerp(v, clampf(delta * 6.0, 0.0, 1.0))
	var rapidez := Vector2(_vel_suave.x, _vel_suave.z).length()
	# respiración: más rápida cuanto más se mueve
	var ritmo := 1.6 + rapidez * 0.6
	var resp := sin((_t_anim + _fase) * ritmo) * 0.03
	# estira al subir en el saltito y aplasta al bajar (conserva el volumen)
	var vy := (_modelo.position.y - _salto_previo) / maxf(delta, 0.0001)
	_salto_previo = _modelo.position.y
	var est := resp + clampf(vy * 0.08, -0.14, 0.14)
	_pivote.scale = Vector3(1.0 - est * 0.5, 1.0 + est, 1.0 - est * 0.5) * _escala_golpe
	# se echa hacia donde avanza
	var k := clampf(delta * 6.0, 0.0, 1.0)
	_pivote.rotation.x = lerp_angle(_pivote.rotation.x, clampf(_vel_suave.z * 0.05, -0.25, 0.25), k)
	_pivote.rotation.z = lerp_angle(_pivote.rotation.z, clampf(-_vel_suave.x * 0.05, -0.25, 0.25), k)


## Avance 12: tres fases. 0–55 % carga (brillo sube, se echa atrás, la luz parpadea),
## 55–80 % golpe (aquí llega el daño; se lanza adelante, brillo al máximo), 80–100 % vuelve al reposo.
func _actualizar_telegr(delta: float) -> void:
	if _t_telegr < 0.0:
		return
	if _estado == "ko":
		_terminar_telegr()
		return
	_t_telegr += delta / maxf(_dur_telegr, 0.001)
	var tt := clampf(_t_telegr, 0.0, 1.0)
	if _aviso:
		_aviso.actualizar(minf(tt/CONTACTO,1.0),maxf(0.0,(tt-CONTACTO)/(1.0-CONTACTO)),_es_jefe() and calidad_actual<2)
	if _golpe_pendiente and tt >= CONTACTO:
		_golpear()
	var carga := smoothstep(0.0, 0.55, tt) * (1.0 - smoothstep(0.55, 0.80, tt))
	var golpe := smoothstep(0.55, 0.80, tt) * (1.0 - smoothstep(0.80, 1.0, tt))
	if _anim_activa:
		if _mat != null:
			var b := carga * 0.55 + golpe * 1.6
			if _es_jefe():
				b = maxf(b * 0.45, 0.13)
			elif _kit != null:
				b *= 0.35                                 # los facetados son más claros: con todo el brillo no se ve el gesto
			_mat.set_shader_parameter("brillo_extra", b)
		if _kit == null:
			var vuelo := _id_modelo() in ["buho_antiguo","cuervo","gaviota","gaviota_antiguo","murcielago_antiguo"]
			var fuerza := 1.0 if _es_jefe() else 0.6
			_modelo.rotation.x = fuerza*(-0.17*carga+0.25*golpe)
			_modelo.rotation.z = fuerza*(0.08*carga-0.11*golpe)
			var dz := -carga * 0.18 + golpe * 0.28           # atrás al cargar, adelante al golpear
			_pivote.position = _pivote.position.lerp(_adelante() * dz + Vector3.UP*(0.52*carga if vuelo else 0.12*golpe), clampf(delta * 18.0, 0.0, 1.0))
		if _luz_telegr == null and calidad_actual < 2:
			_luz_telegr = _crear_luz_telegr()             # solo mientras avisa: una luz por monstruo pesa mucho
		if _luz_telegr != null:
			var parpadeo := absf(sin(_t_telegr * TAU * 3.5)) if tt < 0.55 else 1.0
			_luz_telegr.light_energy = clampf(carga + golpe, 0.0, 1.0) * parpadeo * (1.65 if _es_jefe() else (1.2 if _kit == null else 0.5))
	if _t_telegr >= 1.0:
		_terminar_telegr()


## Destello blanco y aplastón hacia los lados según de dónde vino el golpe (fuerte = más largo y grande).
func flash_impacto(fuerte := false, pos_atacante := Vector3.ZERO) -> void:
	_t_flash = 0.0
	_dur_flash = 0.22 if fuerte else 0.14
	_flash_inicial = 0.88 if fuerte else 0.68
	if _mat != null and calidad_actual < 3:
		_mat.set_shader_parameter("flash_blanco", _flash_inicial)
	if _anim_activa:
		var c := 0.30 if fuerte else 0.18
		var sx := 1.0 + c * 0.40
		var sz := 1.0 + c * 0.40
		var dir := global_position - pos_atacante
		dir.y = 0.0
		if pos_atacante != Vector3.ZERO and dir.length_squared() > 0.001:
			var ld := dir.normalized()                        # el pivote no gira: el eje del mundo sirve
			sx = 1.0 + (absf(ld.z) * 0.6 - absf(ld.x) * 0.2) * c
			sz = 1.0 + (absf(ld.x) * 0.6 - absf(ld.z) * 0.2) * c
		_escala_golpe = Vector3(sx, 1.0 - c * 0.5, sz)


func _actualizar_flash(delta: float) -> void:
	if _t_flash < 0.0:
		return
	_t_flash += delta / maxf(_dur_flash, 0.001)
	var tt := clampf(_t_flash, 0.0, 1.0)
	if _mat != null and calidad_actual < 3:
		_mat.set_shader_parameter("flash_blanco", _flash_inicial * (1.0 - tt) * (1.0 - tt))
	_escala_golpe = _escala_golpe.lerp(Vector3.ONE, clampf(delta * 14.0, 0.0, 1.0))
	if _t_flash >= 1.0:
		_t_flash = -1.0
		_escala_golpe = Vector3.ONE
		if _mat != null:
			_mat.set_shader_parameter("flash_blanco", 0.0)


func _crear_luz_telegr() -> OmniLight3D:
	var l := OmniLight3D.new()
	l.position = Vector3(0.0, float(datos.get("alto", 1.5)) * 0.75, 0.0)
	l.light_color = _aviso.tono if _aviso else Color(1.0, 0.45, 0.12)
	l.light_energy = 0.0
	l.omni_range = float(datos.get("radio", 1.0)) * 3.5 + 2.0
	l.shadow_enabled = false
	add_child(l)
	return l


func _terminar_telegr() -> void:
	if _aviso:
		_aviso.hide()
	if _modelo and _estado!="ko":
		_modelo.rotation.x = 0
		_modelo.rotation.z = 0
	_t_telegr = -1.0
	_golpe_pendiente = false
	if _mat != null:
		_mat.set_shader_parameter("brillo_extra", 0.13 if _es_jefe() else 0.0)
	_apagar_luz_ataque()
	if _pivote != null and _kit == null:                  # el pivote de los de kit es asunto suyo (el Búho hechicero lo usa para volar)
		_pivote.position = Vector3.ZERO


func _apagar_luz_ataque() -> void:
	if _luz_telegr:
		_luz_telegr.hide()
		_luz_telegr.queue_free()
		_luz_telegr = null


func _adelante() -> Vector3:
	return Vector3(sin(_angulo), 0, cos(_angulo))


## ¿Le llega el golpe en altura? (su cabeza + ALCANCE_ARRIBA hacia arriba, ALCANCE_ABAJO hacia abajo)
func _alcanza_altura() -> bool:
	var v := victima()
	if v == null or not is_instance_valid(v):
		return false
	var dy := v.global_position.y - global_position.y
	var alto := float(datos.get("alto", 1.0)) * _escala
	return dy <= alto + ALCANCE_ARRIBA and dy >= -ALCANCE_ABAJO


func _plano(v: Vector3) -> Vector3:
	return Vector3(v.x, 0, v.z)


# ------------------------------------------------------------------ barra y nombre en pantalla

func _en_pantalla(sobre_px: float) -> Vector2:
	var cam := get_viewport().get_camera_3d()
	if cam == null:
		return Vector2.ZERO
	var p0 := cam.unproject_position(global_position)
	var p1 := cam.unproject_position(global_position + Vector3.UP)
	var escala := p0.distance_to(p1) / ALTO_BLOQUE_PX
	return p0 + Vector2(0, -sobre_px) * escala


func _actualizar_barra() -> void:
	if _barra == null:
		return
	var cam := get_viewport().get_camera_3d()
	var visible_: bool = cam != null and not cam.is_position_behind(global_position) and _estado != "ko" and not (_kit != null and _kit.get("oculto") == true)
	_barra.visible = visible_
	_nombre.visible = visible_
	if not visible_:
		return
	var sube = _kit.get("sube") if _kit != null else null      # saltó: el nombre y la barra van con él
	var arriba := _en_pantalla((float(datos["alto"]) + (float(sube) if sube != null else 0.0)) * ALTO_BLOQUE_PX + 24.0)
	_barra.value = vida
	_barra.position = arriba - Vector2(_barra.texture_under.get_width() * _barra.scale.x / 2.0, 0)
	_nombre.position = arriba - Vector2(_nombre.size.x / 2.0, _nombre.size.y + 2.0)
