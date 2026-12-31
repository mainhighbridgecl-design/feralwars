extends RefCounted
## Las escenas se cargan con el sector de su centro, en coordenadas de mundo.
const SITIOS={
	Vector2i(38,29): "selva", Vector2i(50,-12): "valle",
	Vector2i(51,7): "rey", Vector2i(51,25): "volcan",
	Vector2i(62,4): "rayo", Vector2i(51,12): "gema"
}
const CAPAS={
	"AstravaCalima":preload("res://juego3d/mundo/astrava/calima.gdshader"),
	"AstravaCuarzo":preload("res://juego3d/mundo/astrava/cuarzo.gdshader"),
	"AstravaRayos":preload("res://juego3d/mundo/astrava/rayos.gdshader"),
	"AstravaCaldera":preload("res://juego3d/mundo/astrava/caldera.gdshader"),
	"AstravaTalla":preload("res://juego3d/mundo/astrava.gdshader"),
	"AstravaPulso":preload("res://juego3d/mundo/astrava/flujo.gdshader"),
	"AstravaVelo":preload("res://juego3d/mundo/astrava/velos.gdshader")
}
static var materiales:={}
static var sol:=Vector3(-.48,.78,.26)
static func luz(hacia_sol:Vector3)->void:
	sol=hacia_sol
	if materiales.has("AstravaRayos"):materiales["AstravaRayos"].set_shader_parameter("direccion",sol)

static func montar(t:Vector2i,nodo:Node3D)->void:
	if not SITIOS.has(t):return
	var escena:PackedScene=load("res://juego3d/mundo/astrava/%s.scn"%SITIOS[t])
	if escena==null:return
	var grupo:=escena.instantiate()
	for m in grupo.get_children():
		var clave:=str(m.name)
		if not materiales.has(clave):
			var mat=ShaderMaterial.new()
			mat.shader=CAPAS[clave]
			mat.set_shader_parameter("grano",preload("res://juego3d/materiales/grano_ladera.png"))
			if clave=="AstravaCalima":
				mat.render_priority=-5
			elif clave=="AstravaCuarzo":
				mat.render_priority=-2
			elif clave not in ["AstravaPulso","AstravaCaldera"]:
				preload("res://juego3d/mundo/viento_miraluna.gd").registrar(mat)
			if clave=="AstravaRayos":
				mat.set_shader_parameter("direccion",sol)
				mat.render_priority=1
			materiales[clave]=mat
		m.material_override=materiales[clave]
	nodo.add_child(grupo)
