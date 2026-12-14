extends Node3D
## Geometría y colisiones. El jugador, la cámara y los monstruos son los del mundo.
const RADIO := 11
const ALTURA := 32.0
var enemigo: Node3D
var sala := 0

static func boton(txt: String, ancho: float, alto := 70.0) -> Button:
	var b := Button.new()
	b.text = txt
	b.custom_minimum_size = Vector2(ancho, alto)
	b.focus_mode = Control.FOCUS_NONE
	b.add_theme_font_size_override("font_size", 24)
	for estado in ["normal","hover","pressed","disabled"]:
		var s := StyleBoxFlat.new()
		s.bg_color = Color("101d31f2") if estado == "normal" else Color("283c55f7")
		s.border_color = Color("e8bb70") if estado != "disabled" else Color("556478")
		s.set_border_width_all(2)
		s.set_corner_radius_all(11)
		b.add_theme_stylebox_override(estado,s)
	return b

func celda_de(p: Vector3) -> Vector2i:
	return Vector2i(floori(p.x),floori(p.z))

func superficie(_c: Vector2i) -> float:
	return ALTURA

func es_agua_o_lava(c: Vector2i) -> bool:
	return absf(c.x-global_position.x)>RADIO or absf(c.y-global_position.z)>RADIO

func _solido(tam: Vector3, centro: Vector3) -> void:
	var cuerpo := StaticBody3D.new()
	var forma := CollisionShape3D.new()
	forma.shape = BoxShape3D.new()
	forma.shape.size = tam
	cuerpo.position = centro
	cuerpo.add_child(forma)
	add_child(cuerpo)

func construir(p: Dictionary, numero: int) -> void:
	sala = numero
	var color := Color.from_string(p.color,Color.SLATE_GRAY)
	var bloques := []
	for x in range(-12,13):
		for z in range(-12,13):
			var borde := absi(x)==12 or absi(z)==12
			var alto := 0
			if borde:
				alto = 4+numero if posmod(x+z,4)==0 else 3
			for y in range(-1,alto):
				var tono := color.darkened(0.34+0.045*posmod(x*13+z*7,4))
				if borde:
					tono = color.lightened(0.25) if y==alto-1 else color.darkened(0.52)
				elif maxi(absi(x),absi(z))==numero+4:
					tono = color.darkened(0.16)
				bloques.append([Vector3(x,y+0.5,z),tono])
	var piezas := MultiMesh.new()
	var cubo := BoxMesh.new()
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true
	cubo.material = mat
	piezas.mesh = cubo
	piezas.transform_format = MultiMesh.TRANSFORM_3D
	piezas.use_colors = true
	piezas.instance_count = bloques.size()
	for i in bloques.size():
		piezas.set_instance_transform(i,Transform3D(Basis.IDENTITY,bloques[i][0]))
		piezas.set_instance_color(i,bloques[i][1])
	var inst := MultiMeshInstance3D.new()
	inst.multimesh = piezas
	add_child(inst)
	_solido(Vector3(25,1,25),Vector3(0,-0.5,0))
	for lado in [-12,12]:
		_solido(Vector3(1,12,25),Vector3(lado,6,0))
		_solido(Vector3(25,12,1),Vector3(0,6,lado))
	var luz := OmniLight3D.new()
	luz.position = Vector3(0,6,0)
	luz.omni_range = 23
	luz.light_color = color.lightened(0.42)
	luz.light_energy = 1.35
	add_child(luz)
