extends Node3D
## Partículas instanciadas. El arco y la luz solo se activan en calidad alta.
const Elementos := preload("res://juego3d/combate/elementos.gd")
var piezas := MultiMesh.new()
var edad := 0.0
static var _mallas := {}
var arco: MeshInstance3D
var luz: OmniLight3D
var elemento := ""

var frente := Vector3.FORWARD
var radial := false
var radio := 1.0

static func lanzar(ctx: Dictionary, elemento: String, nivel: int) -> void:
	var escena: Node = ctx.escena
	if not is_instance_valid(escena) or nivel >= 3:
		return
	if escena.get_tree().get_node_count_in_group("astra_pulso") >= (8 if nivel < 2 else 3):
		return
	var p := new()
	escena.add_child(p)
	p.add_to_group("astra_pulso")
	p.elemento = elemento
	p.frente = Vector3(ctx.dir.x,0,ctx.dir.z).normalized()
	if p.frente.is_zero_approx():
		p.frente = Vector3.FORWARD
	p.radial = str(ctx.mec.get("forma", "")) in ["circulo", "propio", "area", "aliado", "invocar"]
	p.radio = clampf(float(ctx.mec.get("radio", 1.2)), 0.7, 3.8)
	p.global_position = ctx.punto if ctx.mec.get("forma") in ["area", "aliado", "invocar"] else ctx.desde
	var tono := Elementos.color(elemento) if elemento != "" else Color("ffcf77")
	if nivel < 2:
		p._estela(tono,nivel)
	p.armar(tono,24 if nivel < 2 else 12)

func _estela(tono: Color,nivel: int) -> void:
	var m := ShaderMaterial.new()
	m.shader = preload("res://juego3d/astra/estela.gdshader")
	m.set_shader_parameter("tinte",tono)
	m.set_shader_parameter("circular",radial)
	# Cuatro variantes como máximo, compartidas incluso entre lanzamientos simultáneos.
	var clave := int(radial)*2 + int(elemento=="electrico")
	if not _mallas.has(clave):
		_mallas[clave] = _malla_estela()
	arco = MeshInstance3D.new()
	arco.mesh = _mallas[clave]
	arco.material_override = m
	arco.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(arco)
	if nivel==0 and get_tree().get_node_count_in_group("luces_pulso")<2:
		luz = OmniLight3D.new()
		luz.light_color = tono
		luz.omni_range = 3.8
		luz.shadow_enabled = false
		add_child(luz)
		luz.add_to_group("luces_pulso")
		luz.position = Vector3.UP*0.85 + (Vector3.ZERO if radial else frente)

func _malla_estela() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var tramos := 48 if radial else 24
	for i in range(tramos+1):
		var u := float(i)/tramos
		var a := u*TAU if radial else (u-0.5)*1.8
		var eje := Vector3.BACK.rotated(Vector3.UP,a)
		var y := 0.0 if radial else (u-0.5)*0.82
		if elemento=="electrico":
			y += 0.085*sin(float(i%tramos)*7.81)
		for lado in 2:
			st.set_uv(Vector2(u,lado))
			var ancho := float(lado)*2.0-1.0
			var v := eje*(1.0+ancho*0.14) if radial else eje+Vector3.UP*ancho*0.22
			st.add_vertex(v+Vector3.UP*y)
		if i>0:
			var k := 2*i
			for indice in [k-2,k-1,k,k,k-1,k+1]:
				st.add_index(indice)
	return st.commit()

func armar(tinte: Color, cantidad: int) -> void:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.vertex_color_use_as_albedo = true
	var caja := BoxMesh.new()
	caja.material = m
	piezas.transform_format = MultiMesh.TRANSFORM_3D
	piezas.use_colors = true
	piezas.mesh = caja
	piezas.instance_count = cantidad
	for i in cantidad:
		piezas.set_instance_color(i, tinte.lerp(Color.WHITE, 0.58 if i % 3 == 0 else 0.0))
	var nodo := MultiMeshInstance3D.new()
	nodo.multimesh = piezas
	nodo.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(nodo)
	_process(0.0)

func _process(delta: float) -> void:
	edad += delta
	if edad >= 0.45:
		queue_free()
		return
	var t := edad / 0.45
	var avance := 1.0 - (1.0 - t) * (1.0 - t)
	if arco:
		var escala := (0.28+avance*0.72)*radio if radial else 0.48+avance*1.25
		arco.scale = Vector3(escala,1,escala)
		arco.position.y = 0.13+t*t*0.45 if radial else 0.83+sin(t*PI)*0.32
		arco.rotation.y = atan2(frente.x,frente.z) + (t*0.48 if radial else (t-0.35)*0.38)
		arco.material_override.set_shader_parameter("fase",t)
	if luz:
		luz.light_energy = 3.0*(1.0-smoothstep(0.1,1.0,t))
	for i in piezas.instance_count:
		var u := float(i) / piezas.instance_count
		var a := TAU * u + t * 0.48 if radial else (u - 0.5) * 1.35
		var dir := frente.rotated(Vector3.UP, a)
		var pos := dir * ((0.28 + avance * 0.72) * radio if radial else 0.48 + avance * (1.1 + 0.3 * (i % 3)))
		pos.y = 0.12 + t * t * 0.45 if radial else 0.83 + sin(t * PI) * 0.32 + (u - 0.5) * 0.65
		var vuelo := float((i*13)%9)/8.0
		if elemento in ["fuego","luz"]:
			pos.y += t*(0.42+vuelo*1.35)
		elif elemento in ["agua","naturaleza","tierra"]:
			pos.y += (0.22+vuelo*0.74)*4.0*t*(1.0-t)
		elif elemento == "oscuridad":
			pos = pos.rotated(Vector3.UP,1.4*t)
			pos.y += t*vuelo*1.5
		var tam := Vector3(0.17, 0.06, 0.056) if radial else Vector3(0.044, 0.048, 0.24)
		var base := Basis(Vector3.UP, atan2(dir.x, dir.z)) * Basis.from_scale(tam * (1.0 - t))
		piezas.set_instance_transform(i, Transform3D(base, pos))
