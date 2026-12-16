extends Node3D
## La sala de un santuario: una arena redonda con el estilo de su elemento, lejos del mapa (cada grupo tiene la
## suya; el servidor da el lugar). Hace de "mundo" para el jefe y las habilidades: superficie plana y bordes.
## Coordenadas locales: el centro de la arena en el suelo (y = 0).

const Lotes := preload("res://juego3d/santuarios/lotes.gd")
const RADIO := 15

## fondo, piedra, acento, brillo de cada elemento
const PALETA := {
	"fuego": ["2a1714", "5b2c22", "c9572a", "ff9a2e"],
	"agua": ["14263a", "3d6f8f", "9fd8f0", "7fe8ff"],
	"naturaleza": ["1d2a17", "4a5e33", "86a34e", "c8ff6a"],
	"electrico": ["191c2e", "3c4370", "8f9ad8", "ffe23c"],
	"luz": ["4a4030", "b8a77e", "f3e2a8", "fff2b0"],
	"oscuridad": ["120d1c", "3a2a4e", "7a52a8", "c86eff"],
}

var enemigo: Node3D
var elemento := "fuego"
var _brillos: Array[MeshInstance3D] = []
var _t := 0.0


func celda_de(p: Vector3) -> Vector2i:
	return Vector2i(floori(p.x), floori(p.z))


func superficie(_c: Vector2i) -> float:
	return global_position.y


func es_agua_o_lava(c: Vector2i) -> bool:
	return Vector2(c.x + 0.5 - global_position.x, c.y + 0.5 - global_position.z).length() > RADIO - 1.2


func construir(s: Dictionary, numero: int) -> void:
	elemento = str(s.get("elemento", "fuego"))
	var p: Array = PALETA.get(elemento, PALETA["fuego"])
	var fondo := Color(p[0])
	var piedra := Color(p[1])
	var acento := Color(p[2])
	var brillo := Color(p[3])
	var l := Lotes.new()
	# suelo: losas en círculos, más oscuras hacia el borde, con un anillo de runas
	l.mover(0, 0, 0)
	l.pieza(0, -0.3, 0, 2 * RADIO + 9, 0.4, 2 * RADIO + 9, fondo.darkened(0.2))
	for x in range(-RADIO, RADIO + 1):
		for z in range(-RADIO, RADIO + 1):
			var r := Vector2(x, z).length()
			if r > RADIO + 0.5:
				continue
			var c := piedra.lerp(fondo, clampf(r / RADIO, 0.0, 1.0) * 0.6)
			if (x * 5 + z * 3) % 7 == 0:
				c = c.lightened(0.07)
			l.pieza(x, -0.1, z, 0.97, 0.2, 0.97, c)
			if absf(r - 6.0) < 0.5 or absf(r - 11.5) < 0.5:
				l.pieza(x, 0.01, z, 0.7, 0.03, 0.7, acento, absf(r - 6.0) < 0.5)
	for i in 6 * numero:
		var a := i * TAU / (6 * numero)
		l.pieza(cos(a) * 9.0, 0.03, sin(a) * 9.0, 0.5, 0.04, 0.5, brillo, true, a + PI / 4)
	l.solido(0, -0.5, 0, 2 * RADIO + 6, 1, 2 * RADIO + 6)
	# muro: columnas y rocas alrededor (tapan el vacío) y una pared invisible
	for i in 40:
		var a := i * TAU / 40.0
		var alto := 6.0 + float((i * 7) % 5) * 1.3
		var r := RADIO + 1.6
		l.mover(cos(a) * r, 0, sin(a) * r, -a - PI / 2)
		l.pieza(0, alto / 2, 0, 2.8, alto, 2.2, fondo.lerp(piedra, 0.25 + 0.1 * (i % 3)))
		l.pieza(0, alto + 0.15, 0, 3.0, 0.3, 2.4, acento.darkened(0.3))
		if i % 5 == 0:
			_columna(l, alto, acento, brillo)
		_adorno(l, i, alto, piedra, acento, brillo)
	l.mover(0, 0, 0)
	for k in 4:
		var a := k * PI / 2
		l.solido(cos(a) * (RADIO + 0.5), 8, sin(a) * (RADIO + 0.5), 1, 18, 2 * RADIO + 4, a)
	for i in 8:
		var a := i * TAU / 8 + PI / 8
		l.solido(cos(a) * (RADIO + 0.5), 8, sin(a) * (RADIO + 0.5), 1, 18, 14, a)
	l.volcar(self)
	# luz del elemento y una más blanca arriba
	var luz := OmniLight3D.new()
	luz.position = Vector3(0, 9, 0)
	luz.omni_range = 30
	luz.light_energy = 1.5
	luz.light_color = brillo.lerp(Color.WHITE, 0.55)
	add_child(luz)
	for k in 3:
		var a := k * TAU / 3
		var l2 := OmniLight3D.new()
		l2.position = Vector3(cos(a) * 11, 3, sin(a) * 11)
		l2.omni_range = 12
		l2.light_energy = 1.2
		l2.light_color = brillo
		add_child(l2)
	_motas(brillo)


## Una columna con un cristal que brilla arriba.
func _columna(l: Lotes, alto: float, acento: Color, brillo: Color) -> void:
	l.pieza(0, alto + 1.4, 0, 1.0, 2.6, 1.0, acento.darkened(0.2))
	l.pieza(0, alto + 3.1, 0, 0.8, 0.8, 0.8, brillo, true, PI / 4, PI / 4)


## Lo propio de cada elemento, apoyado en el muro.
func _adorno(l: Lotes, i: int, alto: float, piedra: Color, acento: Color, brillo: Color) -> void:
	match elemento:
		"fuego":
			if i % 2 == 0:   # lava que cae del muro y corre por el borde
				l.pieza(0, alto * 0.5, -1.15, 0.6, alto, 0.1, brillo, true)
				l.pieza(0, 0.04, -1.8, 0.9, 0.06, 1.4, Color("ff6a1e"), true)
			else:
				l.pieza(0.6, 2.2, -1.5, 0.7, 4.4, 0.7, piedra.darkened(0.5), false, 0.3, 0.25)
		"agua":
			for k in 3:      # cristales de hielo
				l.pieza(-0.8 + k * 0.8, 1.2 + k * 0.6, -1.5, 0.5, 2.4 + k, 0.5, acento.lerp(Color.WHITE, 0.3), k == 1, 0.2 * k, 0.25 - 0.2 * k)
		"naturaleza":
			if i % 3 == 0:   # árbol
				l.pieza(0, 2.0, -1.8, 0.7, 4.0, 0.7, Color("5a3d24"))
				l.pieza(0, 4.6, -1.8, 3.0, 2.0, 3.0, acento)
				l.pieza(0, 5.8, -1.8, 2.0, 1.2, 2.0, acento.lightened(0.15))
			else:            # raíces y musgo
				l.pieza(0, 0.2, -1.6, 2.4, 0.4, 0.5, Color("5a3d24"), false, 0.4)
				l.pieza(0.4, 0.06, -2.0, 1.2, 0.1, 1.2, brillo.darkened(0.3))
		"electrico":
			if i % 2 == 0:   # torre con bobinas
				l.pieza(0, 2.5, -1.6, 0.5, 5.0, 0.5, piedra.darkened(0.3))
				for k in 3:
					l.pieza(0, 1.2 + k * 1.4, -1.6, 1.1, 0.15, 1.1, acento)
				l.pieza(0, 5.3, -1.6, 0.6, 0.6, 0.6, brillo, true, PI / 4, PI / 4)
		"luz":
			if i % 2 == 0:   # estandarte de oro
				l.pieza(0, alto * 0.55, -1.2, 1.6, alto * 0.7, 0.08, Color("f6e6b4"))
				l.pieza(0, alto * 0.55, -1.25, 0.4, 0.4, 0.06, brillo, true, 0, PI / 4)
		"oscuridad":
			if i % 2 == 1:   # obelisco con runa
				l.pieza(0, 2.5, -1.7, 0.9, 5.0, 0.9, Color("1a1226"))
				l.pieza(0, 3.0, -1.24, 0.3, 0.9, 0.05, brillo, true)
				l.pieza(0, 5.2, -1.7, 0.5, 0.6, 0.5, Color("1a1226"), false, PI / 4)


## Motas del elemento que flotan por la arena.
func _motas(color: Color) -> void:
	var p := CPUParticles3D.new()
	p.position = Vector3(0, 0.5, 0)
	p.amount = 90
	p.lifetime = 6.0
	p.preprocess = 6.0
	p.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	p.emission_box_extents = Vector3(RADIO - 1, 0.3, RADIO - 1)
	p.direction = Vector3.UP
	p.spread = 25.0
	p.gravity = Vector3(0, 0.25 if elemento != "agua" else -0.2, 0)
	p.initial_velocity_min = 0.1
	p.initial_velocity_max = 0.5
	p.scale_amount_min = 0.04
	p.scale_amount_max = 0.09
	var m := BoxMesh.new()
	m.size = Vector3.ONE
	p.mesh = m
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.albedo_color = color
	p.material_override = mat
	if elemento == "agua":
		p.position.y = 9.0
		p.direction = Vector3.DOWN
	add_child(p)
