extends "res://juego3d/combate/vida_hielo.gd"
## Vida de los monstruos de la Sombra (c_sombra, dic 2026): partículas, luces, sonidos y la muerte propia de cada uno.
## Usa lo de vida_hielo.gd (partículas, estallidos, calidad, el cuerpo por piezas) con su cuerpo: cuerpo_sombra.gd.
## El rojo fuerte del sello (ROJO) es el color de la zona.
##   nube          Lunito            polvito de estrellas; muere: se duerme, se desinfla y suelta estrellas
##   diablillo     Sombrajo          brasas que le salen de las grietas; muere: revienta en brasas rojas
##   heraldo       Heraldo Cabrío    brasas del sello, velas; muere: el sello se abre y lo traga una columna de fuego
##   segador       Doliente          humo negro que arrastra, motas rojas que giran; muere: la túnica estalla en jirones
##   acechador     Acechador         gotea sombra, luz roja en el pecho; muere: cae y se deshace en un charco
##   ojo           Ojo del Abismo    gotas de sangre, luz del ojo; muere: revienta en sangre al caer
##   golem_abismo  Gólem Abismal     chorrea sangre, motas que orbitan; muere: el agujero negro traga todo y explota
##   engendro      Engendro del Velo humo, luz de la boca; muere: grita y se hunde en humo y grietas rojas
## Sonidos propios en juego/audio/efectos/sombra_*.ogg (herramientas/sonidos_sombra.py).

const CuerpoSombra := preload("res://juego3d/combate/cuerpo_sombra.gd")
const Son := preload("res://juego3d/audio/son.gd")
const ROJO := Color(1.0, 0.16, 0.16)
const ROJO_OSCURO := Color(0.55, 0.04, 0.06)

## [partículas, brillo, luz]
const TONOS_SOMBRA := {
	"nube": [Color(1.0, 0.95, 0.7), Color(0.8, 0.75, 1.0), Color(0.6, 0.55, 1.0)],
	"diablillo": [ROJO, Color(1.0, 0.5, 0.3), ROJO],
	"heraldo": [Color(1.0, 0.35, 0.15), ROJO, Color(1.0, 0.25, 0.12)],
	"segador": [Color(0.1, 0.08, 0.12), ROJO, Color(1.0, 0.15, 0.15)],
	"acechador": [Color(0.12, 0.08, 0.14), ROJO, ROJO],
	"ojo": [ROJO_OSCURO, ROJO, Color(1.0, 0.15, 0.1)],
	"golem_abismo": [ROJO, ROJO, Color(1.0, 0.1, 0.1)],
	"engendro": [Color(0.1, 0.05, 0.08), ROJO, Color(1.0, 0.1, 0.1)],
}
## Voz de cada uno: [al esperar, al atacar, al morir]
const VOZ := {
	"nube": ["sombra_nube", "sombra_nube", "sombra_nube_muere"],
	"diablillo": ["sombra_chillido", "sombra_chillido", "sombra_muerte"],
	"heraldo": ["sombra_rezo", "hab_fuego", "sombra_rezo"],
	"segador": ["sombra_susurro", "blandir_hacha", "sombra_muerte"],
	"acechador": ["sombra_cruje", "sombra_grunido", "sombra_grunido"],
	"ojo": ["sombra_latido", "sombra_latido", "sombra_muerte"],
	"golem_abismo": ["sombra_roca", "impacto_contundente", "sombra_roca"],
	"engendro": ["sombra_grunido", "sombra_grito", "sombra_grito"],
}

var _eventos: Array = []           # muerte: [segundos, nombre del evento]
var _t_muerto := 0.0
var _accion_antes := ""
var _fuego: CPUParticles3D = null  # columna de fuego del Heraldo al morir


func _nuevo_cuerpo() -> CuerpoHielo:
	return CuerpoSombra.new()


func _tonos() -> Array:
	return TONOS_SOMBRA.get(tipo, TONOS_SOMBRA["segador"])


func _ready() -> void:
	var c: Array = _tonos()
	var principal: Color = c[0]
	var brillo: Color = c[1]
	# 1. lo que le cae o le sube del cuerpo
	match tipo:
		"nube":                                                    # polvito de estrellas que cae
			_escarcha = _gotas(10, 1.6, principal, 0.05, Vector3(0, alto * 0.2, 0), radio * 0.8, -0.8)
		"diablillo", "heraldo":                                    # brasas que suben
			_escarcha = _gotas(16 if tipo == "diablillo" else 24, 1.4, principal, 0.05,
					Vector3(0, alto * (0.4 if tipo == "diablillo" else 0.05), 0), radio * 1.1, 1.6)
		"ojo", "golem_abismo", "acechador":                         # gotea sangre / sombra
			_escarcha = _gotas(14 if tipo == "acechador" else 20, 1.2, ROJO if tipo != "acechador" else Color(0.08, 0.05, 0.1),
					0.07, Vector3(0, alto * 0.45, 0), radio * 0.7, -5.0)
		_:
			_escarcha = _gotas(12, 1.8, ROJO, 0.05, Vector3(0, alto * 0.5, 0), radio * 0.8, 0.6)
	add_child(_escarcha)
	# 2. destellos y humo
	_destellos = _particulas(int(clampf(alto * 3.0, 5.0, 16.0)), 0.7, brillo, alto * 0.015 + 0.03)
	_destellos.position = Vector3(0, alto * 0.5, 0)
	_destellos.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
	_destellos.emission_sphere_radius = maxf(radio, alto * 0.4)
	_destellos.gravity = Vector3.ZERO
	_destellos.initial_velocity_max = 0.0
	_destellos.scale_amount_curve = _curva_destello()
	add_child(_destellos)
	if tipo != "nube":                                             # humo negro a los pies
		_extra = _particulas(int(clampf(alto * 5.0, 10.0, 36.0)), 2.6, Color(0.05, 0.02, 0.06, 0.45), alto * 0.08 + 0.15, true)
		_extra.position = Vector3(0, alto * (0.25 if tipo == "segador" else 0.06), 0)
		_extra.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
		_extra.emission_sphere_radius = radio * 0.9
		_extra.gravity = Vector3(0, 0.15 if tipo != "segador" else -0.3, 0)
		_extra.initial_velocity_max = 0.3
		_extra.damping_min = 0.3
		_extra.damping_max = 0.6
		_extra.scale_amount_curve = _curva_niebla()
		add_child(_extra)
	if tipo in ["segador", "golem_abismo"]:                       # motas rojas que le giran alrededor
		var motas := _particulas(18, 3.0, ROJO, 0.06)
		motas.position = Vector3(0, alto * 0.55, 0)
		motas.emission_shape = CPUParticles3D.EMISSION_SHAPE_RING
		motas.emission_ring_axis = Vector3.UP
		motas.emission_ring_radius = radio * 1.8
		motas.emission_ring_inner_radius = radio * 1.2
		motas.emission_ring_height = alto * 0.5
		motas.tangential_accel_min = 0.5
		motas.tangential_accel_max = 0.9
		motas.gravity = Vector3(0, 0.1, 0)
		motas.initial_velocity_max = 0.0
		add_child(motas)
	# 3. la luz (velas, ojos, pecho, boca)
	_luz = OmniLight3D.new()
	_luz.light_color = c[2]
	_luz.shadow_enabled = false
	var pos_luz := {
		"nube": [Vector3(0, alto * 0.5, radio * 0.6), 0.35],
		"diablillo": [Vector3(0, alto * 0.65, radio * 0.9), 0.7],
		"heraldo": [Vector3(radio * 0.9, alto * 0.62, radio * 0.8), 1.3],
		"segador": [Vector3(0, alto * 0.84, radio * 0.25), 0.8],
		"acechador": [Vector3(0, alto * 0.6, radio * 0.9), 1.1],
		"ojo": [Vector3(0, alto * 0.55, radio * 0.75), 1.8],
		"golem_abismo": [Vector3(0, alto * 0.5, radio * 0.45), 1.8],
		"engendro": [Vector3(0, alto * 0.42, radio * 1.0), 1.7],
	}
	var pl: Array = pos_luz.get(tipo, [Vector3(0, alto * 0.5, 0), 0.6])
	_luz.position = pl[0]
	_luz_base = float(pl[1])
	_luz.omni_range = maxf(2.0, alto * 1.4 + radio * 2.0)
	_luz.light_energy = _luz_base
	add_child(_luz)
	poner_calidad(_calidad)


## Gotas o brasas: caen (gravedad < 0) o suben (> 0) desde una esfera alrededor del cuerpo.
func _gotas(cantidad: int, vida: float, color: Color, tam: float, pos: Vector3, r: float, gravedad: float) -> CPUParticles3D:
	var p := _particulas(cantidad, vida, color, tam)
	p.position = pos
	p.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
	p.emission_sphere_radius = r
	p.direction = Vector3.UP if gravedad > 0.0 else Vector3.DOWN
	p.spread = 20.0
	p.gravity = Vector3(0, gravedad, 0)
	p.initial_velocity_min = 0.05
	p.initial_velocity_max = 0.4
	return p


func _process(delta: float) -> void:
	super._process(delta)
	if m == null or not is_instance_valid(m) or _muerto or _cuerpo == null:
		return
	# la voz: cuando empieza una acción de espera, y cuando golpea
	var ahora: String = str(_cuerpo.get("_accion"))
	if ahora != _accion_antes and ahora != "":
		_voz(0, -8.0)
	_accion_antes = ahora
	if _cuerpo.golpe_ahora:
		_voz(1, -4.0)


func _voz(cual: int, db: float) -> void:
	var v: Array = VOZ.get(tipo, [])
	if v.size() > cual:
		var tono := 1.0
		if tipo == "nube":
			tono = 1.3 if cual < 2 else 1.1
		elif tipo in ["engendro", "golem_abismo"]:
			tono = 0.8
		Son.ef(str(v[cual]), m.global_position + Vector3.UP * alto * 0.5, db, tono)


func _luz_viva(e: float) -> float:
	match tipo:
		"heraldo":                                       # velas que tiemblan
			return e * (0.75 + 0.2 * sin(_t * 13.0) * sin(_t * 5.1) + randf() * 0.12)
		"golem_abismo":                                  # el agujero negro late
			var p := fmod(_t * 0.8 + _fase, 1.0)
			return e * (0.5 + 0.7 * (exp(-pow((p - 0.1) * 12.0, 2.0)) + 0.6 * exp(-pow((p - 0.3) * 12.0, 2.0))))
		"ojo":
			return e * (0.85 + 0.15 * sin(_t * 2.2))
		"engendro", "acechador":
			return e * (0.7 + 0.3 * (0.5 + 0.5 * sin(_t * 2.6)))
		"diablillo":
			return e * (0.8 + 0.2 * sin(_t * 7.0))
	return e


func _al_pisar() -> void:
	if _calidad >= 3:
		return
	match tipo:
		"golem_abismo", "engendro":
			_brote(m.global_position + Vector3.UP * 0.1, 0.7, 10, Color(0.08, 0.05, 0.08), -6.0, 2.0)
			_brote(m.global_position + Vector3.UP * 0.1, 0.4, 4, ROJO, -6.0, 1.6)
		"diablillo":
			_brote(m.global_position + Vector3.UP * 0.05, 0.3, 3, Color(0.1, 0.07, 0.08), -5.0, 1.0)


func _al_golpear() -> void:
	var adelante: Vector3 = m._adelante()
	adelante.y = 0.0
	adelante = adelante.normalized() if adelante.length_squared() > 0.001 else Vector3.FORWARD
	var donde: Vector3 = m.global_position + adelante * (radio + alto * 0.2)
	match tipo:
		"nube":
			_brote(donde + Vector3.UP * alto * 0.5, 0.3, 10, Color(1.0, 0.95, 0.7), -3.0, 1.5)
		"golem_abismo", "engendro":
			_brote(donde + Vector3.UP * 0.1, maxf(0.6, radio * 0.6), 22, Color(0.1, 0.06, 0.08), -9.0, 3.0)
			_brote(donde + Vector3.UP * 0.1, maxf(0.4, radio * 0.5), 18, ROJO, -9.0, 3.5)
		_:
			_brote(donde + Vector3.UP * alto * 0.4, 0.4, 14, ROJO, -6.0, 2.5)
	_destello = 2.0


## Estallido de un color dado (se borra solo).
func _brote(donde: Vector3, tam: float, cantidad: int, color: Color, gravedad: float, fuerza: float, blando := false) -> CPUParticles3D:
	var padre := m.get_parent() if m != null and m.get_parent() != null else get_parent()
	if padre == null:
		return null
	var p := _particulas(maxi(3, cantidad), 1.0 if not blando else 1.8, color, clampf(tam * 0.12, 0.05, 0.4) * (3.0 if blando else 1.0), blando)
	p.preprocess = 0.0
	p.one_shot = true
	p.explosiveness = 0.92
	p.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
	p.emission_sphere_radius = tam * 0.4
	p.direction = Vector3.UP
	p.spread = 85.0
	p.initial_velocity_min = fuerza * 0.4
	p.initial_velocity_max = fuerza
	p.gravity = Vector3(0, gravedad, 0)
	if blando:
		p.damping_min = 1.0
		p.damping_max = 2.0
		p.scale_amount_curve = _curva_niebla()
	padre.add_child(p)
	p.global_position = donde
	p.emitting = true
	p.get_tree().create_timer(2.2).timeout.connect(p.queue_free)
	return p


# ------------------------------------------------------------------ muertes propias

func _al_morir() -> void:
	_voz(2, -2.0)
	_t_muerto = 0.0
	var c := m.global_position
	match tipo:
		"nube":
			_eventos = [[0.9, "estrellas"], [1.7, "puf"]]
		"diablillo":
			_eventos = [[0.0, "chispas"], [1.0, "brasas"]]
		"heraldo":
			_eventos = [[0.0, "sello"], [0.2, "columna"], [2.2, "apagar"]]
		"segador":
			_eventos = [[0.0, "humo"], [1.0, "jirones"], [2.0, "puf"]]
		"acechador":
			_eventos = [[0.4, "gotas"], [1.2, "charco"]]
		"ojo":
			_eventos = [[0.0, "sangre_ojo"], [1.1, "sangre"]]
		"golem_abismo":
			_eventos = [[0.0, "tragar"], [0.7, "explota"], [1.6, "sangre"]]
		"engendro":
			_eventos = [[0.1, "grito"], [1.4, "humo"], [1.6, "grietas"]]
		_:
			_estallar(c + Vector3.UP * alto * 0.5, alto)


func _muerte(delta: float) -> void:
	_t_muerto += delta
	while not _eventos.is_empty() and float(_eventos[0][0]) <= _t_muerto:
		var ev: String = str(_eventos[0][1])
		_eventos.pop_front()
		_evento_muerte(ev)
	if _fuego != null and is_instance_valid(_fuego):
		_fuego.global_position = Vector3(m.global_position.x, m.global_position.y + 0.1, m.global_position.z)


func _evento_muerte(ev: String) -> void:
	if _calidad >= 3 and ev not in ["sangre", "brasas", "explota"]:
		return
	var c := m.global_position
	var medio := c + Vector3.UP * alto * 0.5
	match ev:
		"estrellas":                                     # Lunito: suelta estrellitas hacia arriba
			_brote(medio, 0.5, 26, Color(1.0, 0.94, 0.6), 1.2, 2.0)
			_brote(medio, 0.5, 14, Color(0.7, 0.65, 1.0), 0.6, 1.4)
		"puf":
			_brote(c + Vector3.UP * alto * 0.3, maxf(0.5, radio), 16, Color(0.15, 0.1, 0.2, 0.5), 0.3, 1.2, true)
		"chispas":
			_brote(medio, 0.4, 10, ROJO, -5.0, 2.0)
		"brasas":                                        # Sombrajo: revienta en brasas rojas
			_brote(medio, 0.8, 50, ROJO, -6.0, 5.0)
			_brote(medio, 0.8, 30, Color(1.0, 0.55, 0.25), -4.0, 3.5)
			_brote(medio, 0.8, 12, Color(0.06, 0.03, 0.05, 0.6), 0.5, 1.5, true)
			Son.ef("impacto_magia", medio, -4.0, 0.7)
		"sello":                                         # Heraldo: el sello se enciende
			var anillo := _brote(c + Vector3.UP * 0.05, 0.3, 60, ROJO, 0.5, 0.6)
			if anillo != null:
				anillo.emission_shape = CPUParticles3D.EMISSION_SHAPE_RING
				anillo.emission_ring_axis = Vector3.UP
				anillo.emission_ring_radius = alto * 0.38
				anillo.emission_ring_inner_radius = alto * 0.32
				anillo.emission_ring_height = 0.05
		"columna":                                       # ...y una columna de fuego negro y rojo lo traga
			_fuego = _particulas(70, 1.2, ROJO, 0.14)
			_fuego.preprocess = 0.0
			_fuego.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
			_fuego.emission_sphere_radius = radio * 1.2
			_fuego.direction = Vector3.UP
			_fuego.spread = 8.0
			_fuego.gravity = Vector3(0, 4.0, 0)
			_fuego.initial_velocity_min = 2.0
			_fuego.initial_velocity_max = 4.5
			var padre := m.get_parent()
			if padre != null:
				padre.add_child(_fuego)
				_fuego.global_position = c
				_fuego.emitting = true
				_fuego.get_tree().create_timer(3.2).timeout.connect(_fuego.queue_free)
			Son.ef("hab_fuego", c, -1.0, 0.6)
		"apagar":
			if _fuego != null and is_instance_valid(_fuego):
				_fuego.emitting = false
		"humo":
			_brote(medio, maxf(0.6, radio), 18, Color(0.04, 0.02, 0.05, 0.6), 0.4, 1.4, true)
		"jirones":                                       # Doliente: la túnica estalla en jirones negros
			_brote(medio + Vector3.UP * alto * 0.2, maxf(0.8, radio), 40, Color(0.06, 0.04, 0.07), 0.8, 4.0)
			_brote(medio + Vector3.UP * alto * 0.2, maxf(0.6, radio), 24, ROJO, 0.5, 3.0)
			Son.ef("aleteo", medio, -3.0, 0.7)
		"gotas":
			_brote(medio, 0.6, 16, Color(0.06, 0.03, 0.08), -7.0, 2.0)
		"charco":                                        # Acechador: cae y se deshace
			_brote(c + Vector3.UP * 0.1, maxf(0.8, radio), 30, Color(0.05, 0.03, 0.07), -9.0, 3.0)
			_brote(c + Vector3.UP * 0.1, maxf(0.6, radio), 18, ROJO, -9.0, 2.5)
			_brote(c + Vector3.UP * 0.2, maxf(0.8, radio), 14, Color(0.03, 0.02, 0.04, 0.6), 0.2, 1.2, true)
			Son.ef("chapuzon", c, -6.0, 0.6)
		"sangre_ojo":
			_brote(c + Vector3.UP * alto * 0.6, 0.6, 24, ROJO, -8.0, 3.0)
		"sangre":                                        # revienta en sangre
			_brote(c + Vector3.UP * alto * 0.25, maxf(0.8, radio * 0.8), 60, ROJO, -9.0, 4.5)
			_brote(c + Vector3.UP * alto * 0.25, maxf(0.8, radio * 0.8), 30, ROJO_OSCURO, -9.0, 3.0)
			Son.ef("impacto_critico", c, -4.0, 0.6)
		"tragar":                                        # Gólem: el agujero negro se traga todo
			var p := _brote(medio, maxf(1.5, radio * 1.6), 70, ROJO, 0.0, 0.1)
			if p != null:
				p.emission_sphere_radius = maxf(1.5, radio * 1.6)
				p.radial_accel_min = -9.0
				p.radial_accel_max = -6.0
				p.explosiveness = 0.3
			if _luz != null:
				_luz.visible = _calidad < 2
				_luz.light_energy = _luz_base * 3.0
		"explota":
			_brote(medio, maxf(1.0, radio), 80, ROJO, -8.0, 7.0)
			_brote(medio, maxf(1.0, radio), 40, Color(0.05, 0.03, 0.06), -8.0, 5.0)
			_brote(medio, maxf(1.0, radio), 16, Color(0.04, 0.02, 0.05, 0.6), 0.2, 2.0, true)
			if _luz != null:
				_luz.visible = false
			Son.ef("impacto_contundente", medio, 2.0, 0.5)
		"grito":
			_brote(c + Vector3.UP * alto * 0.45, radio, 30, ROJO, 0.0, 3.0)
		"grietas":                                       # Engendro: se abren grietas rojas en el suelo
			var g := _brote(c + Vector3.UP * 0.05, 0.3, 70, ROJO, 1.5, 0.8)
			if g != null:
				g.emission_shape = CPUParticles3D.EMISSION_SHAPE_RING
				g.emission_ring_axis = Vector3.UP
				g.emission_ring_radius = radio * 2.2
				g.emission_ring_inner_radius = radio * 0.6
				g.emission_ring_height = 0.05
