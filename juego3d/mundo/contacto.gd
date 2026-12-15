extends MultiMeshInstance3D
## Un lote por trozo estático y otro reutilizable para actores cercanos.
const SOMBRA := preload("res://juego3d/materiales/contacto.gdshader")
var usados := 0

func _init() -> void:
	name = "Contacto"
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	visibility_range_end = 62.0
	var mat := ShaderMaterial.new()
	mat.shader = SOMBRA
	material_override = mat
	var m := MultiMesh.new()
	m.transform_format = MultiMesh.TRANSFORM_3D
	m.use_custom_data = true
	var plano := PlaneMesh.new()
	plano.size = Vector2.ONE
	m.mesh = plano
	multimesh = m

func iniciar(capacidad: int) -> void:
	usados = 0
	multimesh.visible_instance_count = 0
	if multimesh.instance_count<capacidad:
		multimesh.instance_count = capacidad

func pieza(pos: Vector3, tam: Vector2, datos: Color, giro := 0.0) -> void:
	var base := Basis(Vector3.UP,giro).scaled_local(Vector3(tam.x,1.0,tam.y))
	multimesh.set_instance_transform(usados,Transform3D(base,pos+Vector3.UP*0.024))
	multimesh.set_instance_custom_data(usados,datos)
	usados += 1

func fijas(padre: Node3D, lista: Array) -> void:
	if lista.is_empty():
		free()
		return
	iniciar(lista.size())
	for p in lista:
		pieza(p[0],p[1],Color(0,0,-p[2],p[3]),p[4])
	multimesh.visible_instance_count = usados
	padre.add_child(self)

# Recortar al suelo real impide que el óvalo sobresalga de un precipicio.
func actor(p: Vector3, radio: float, suelo: Dictionary) -> void:
	var medio := Vector2(p.x,p.z)
	var centro := Vector2i((medio/3.0).floor())
	var y := int(suelo.get(centro,-1))
	var altura := p.y-y
	if y<0 or altura< -0.10 or altura>=1.8:
		return
	var fuerza := 0.44*(1.0-smoothstep(0.08,1.8,altura))
	var area := Rect2(medio-Vector2.ONE*radio,Vector2.ONE*radio*2)
	var inicio := Vector2i((area.position/3.0).floor())
	var fin := Vector2i((area.end/3.0).floor())
	for x in range(inicio.x,fin.x+1):
		for z in range(inicio.y,fin.y+1):
			if suelo.get(Vector2i(x,z),-1)!=y:
				continue
			var parte := area.intersection(Rect2(x*3,z*3,3,3))
			if parte.has_area():
				var c := parte.get_center()
				pieza(Vector3(c.x,y+0.013,c.y),parte.size,Color(c.x-p.x,c.y-p.z,radio,fuerza))

func actualizar(jugador: Node3D, mundo: Node, suelo: Dictionary, nivel: int) -> void:
	var limite := [32,24,16,8][nivel] as int
	iniciar(4*(limite+1))
	if jugador.is_visible_in_tree() and jugador.get("invisible")!=true and jugador.get("volando")!=true:
		actor(jugador.global_position,1.1,suelo)
	var alcance := [32.0,28.0,23.0,16.0][nivel] as float
	for m in get_tree().get_nodes_in_group("monstruos"):
		if m.get("mundo")!=mundo or not m.is_visible_in_tree():
			continue
		if jugador.global_position.distance_squared_to(m.global_position)>alcance*alcance:
			continue
		actor(m.global_position,clampf(m.radio*1.55,0.55,1.45),suelo)
		limite -= 1
		if limite==0:
			break
	multimesh.visible_instance_count = usados
