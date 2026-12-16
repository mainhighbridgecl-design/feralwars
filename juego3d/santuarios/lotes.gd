extends RefCounted
## Cubos de colores agrupados en dos MultiMesh (uno con luz y sombra, otro que brilla sin sombra) y cajas de
## colisión. Lo usan el Círculo de los Elementos (circulo.gd) y las salas de los santuarios (sala.gd).

var _formas := [[], []]          # [Transform3D, Color] por lote: 0 piedra, 1 brilla
var marco := Transform3D.IDENTITY
var cuerpo := StaticBody3D.new()


## Un cubo de w×h×d con centro en (x, y, z) (coordenadas del marco). giro: alrededor del eje Y.
func pieza(x: float, y: float, z: float, w: float, h: float, d: float, color: Color, brilla := false,
		giro := 0.0, inclina := 0.0) -> void:
	var b := Basis(Vector3.UP, giro)
	if inclina != 0.0:
		b = b * Basis(Vector3.RIGHT, inclina)
	_formas[int(brilla)].append([marco * Transform3D(b.scaled_local(Vector3(w, h, d)), Vector3(x, y, z)), color])


## Caja de colisión (en el marco actual).
func solido(x: float, y: float, z: float, w: float, h: float, d: float, giro := 0.0) -> void:
	var c := CollisionShape3D.new()
	var caja := BoxShape3D.new()
	caja.size = Vector3(w, h, d)
	c.shape = caja
	c.transform = marco * Transform3D(Basis(Vector3.UP, giro), Vector3(x, y, z))
	cuerpo.add_child(c)


## Mueve el marco: lo que sigue se arma girado en "angulo" y corrido a (x, y, z).
func mover(x: float, y: float, z: float, angulo := 0.0) -> void:
	marco = Transform3D(Basis(Vector3.UP, angulo), Vector3(x, y, z))


## Arma los MultiMesh y el cuerpo de colisión dentro de "nodo".
func volcar(nodo: Node3D, sombra := true) -> void:
	for n in 2:
		var lista: Array = _formas[n]
		if lista.is_empty():
			continue
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_colors = true
		mm.mesh = BoxMesh.new()
		mm.instance_count = lista.size()
		for i in lista.size():
			mm.set_instance_transform(i, lista[i][0])
			mm.set_instance_color(i, lista[i][1])
		var mat := StandardMaterial3D.new()
		mat.vertex_color_use_as_albedo = true
		mat.roughness = 0.9
		var mi := MultiMeshInstance3D.new()
		if n == 1:
			mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		elif not sombra:
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.material_override = mat
		mi.multimesh = mm
		nodo.add_child(mi)
	_formas = [[], []]
	if cuerpo.get_child_count() > 0:
		nodo.add_child(cuerpo)
