extends Node3D
## Piedra y metal de caras planas en una malla por edificio.
## La colisión principal es independiente de las molduras.
var azar := RandomNumberGenerator.new()
var obra := SurfaceTool.new()
var cuerpo := StaticBody3D.new()

func iniciar() -> void:
	azar.seed = 73421
	obra.begin(Mesh.PRIMITIVE_TRIANGLES)
	add_child(cuerpo)

func terminar() -> void:
	obra.index()
	var fachada := MeshInstance3D.new()
	fachada.name = "Fachada"
	fachada.mesh = obra.commit()
	var mat := ShaderMaterial.new()
	mat.shader = preload("res://juego3d/mundo/piedra_astrava.gdshader")
	mat.set_shader_parameter("grano",preload("res://juego3d/materiales/grano_ladera.png"))
	fachada.material_override = mat
	add_child(fachada)

func solido(x: float, y: float, z: float, ancho: float, alto: float, fondo: float) -> void:
	var forma := CollisionShape3D.new()
	var bloque := BoxShape3D.new()
	bloque.size = Vector3(ancho,alto,fondo)
	forma.shape = bloque
	forma.position = Vector3(x,y,z)
	cuerpo.add_child(forma)

func variar(c: Color, variacion := 0.1) -> Color:
	var k := azar.randf_range(1.0-variacion,1.0+variacion)
	return Color(c.r*k,c.g*k,c.b*k)

func _cara(a: Vector3,b: Vector3,c: Vector3,d: Vector3,tono: Color,luz: float) -> void:
	var n := (b-a).cross(c-a).normalized()
	obra.set_normal(n)
	obra.set_color(tono)
	obra.set_uv(Vector2(luz,0))
	obra.add_vertex(a)
	obra.add_vertex(c)
	obra.add_vertex(b)
	if d != c:
		obra.add_vertex(a)
		obra.add_vertex(d)
		obra.add_vertex(c)

func _unir(a: PackedVector3Array,b: PackedVector3Array,c: Color,luz: float) -> void:
	for i in a.size():
		var j := (i+1)%a.size()
		_cara(a[i],a[j],b[j],b[i],c,luz)
		if i>0 and j>0:
			_cara(a[0],a[j],a[i],a[i],c,luz)
			_cara(b[0],b[i],b[j],b[j],c,luz)

func caja(x: float,y: float,z: float,w: float,h: float,d: float,c: Color,luz := 0.0, giro := 0.0, arriba := 1.0) -> void:
	var centro := Vector3(x,y,z)
	var rot := Basis(Vector3.UP,giro)
	var a := PackedVector3Array()
	var b := PackedVector3Array()
	for k in [Vector2(-1,1),Vector2(1,1),Vector2(1,-1),Vector2(-1,-1)]:
		var radio := rot*Vector3(k.x*w*.5,0,k.y*d*.5)
		a.append(centro+radio-Vector3.UP*h*.5)
		b.append(centro+radio*arriba+Vector3.UP*h*.5)
	_unir(a,b,c,luz)

func vara(inicio: Vector3,fin: Vector3,r: float,c: Color,luz := 0.0, punta := -1.0, lados := 7) -> void:
	var eje := (fin-inicio).normalized()
	var u := eje.cross(Vector3.UP if absf(eje.y)<.98 else Vector3.BACK).normalized()
	var v := eje.cross(u)
	var a := PackedVector3Array()
	var b := PackedVector3Array()
	for i in lados:
		var ang := TAU*i/lados
		var dir := u*cos(ang)+v*sin(ang)
		a.append(inicio+dir*r)
		b.append(fin+dir*(punta if punta>=0 else r))
	_unir(a,b,c,luz)

func columna(x: float,y: float,z: float,r: float,h: float,c: Color,luz := 0.0,punta := -1.0,lados := 10) -> void:
	vara(Vector3(x,y,z),Vector3(x,y+h,z),r,c,luz,punta,lados)

func cristal(base: Vector3,extremo: Vector3,r: float,c: Color,luz := .28) -> void:
	var hombro := base.lerp(extremo,.68)
	vara(base,hombro,r*.76,c,luz,r,5)
	vara(hombro,extremo,r,c.lightened(.29),luz+.12,.008,5)

func linea(a: Vector2,b: Vector2,z: float,r: float,c: Color,luz := 0.0) -> void:
	vara(Vector3(a.x,a.y,z),Vector3(b.x,b.y,z),r,c,luz,-1,6)

func trazo(puntos: Array,z: float,r: float,c: Color,luz := 0.0) -> void:
	for i in range(1,puntos.size()):
		linea(puntos[i-1],puntos[i],z,r,c,luz)

## Dovelas de una bóveda. El desfase entre piezas deja juntas visibles.
func arco(centro: Vector2,z: float,interior: float,exterior: float,fondo: float,c: Color,
		luz := 0.0,desde := 0.0,hasta := PI,n := 16,junta := 0.006) -> void:
	var paso := (hasta-desde)/n
	for i in n:
		var v := Vector2.from_angle(desde+i*paso+junta)
		var w := Vector2.from_angle(desde+(i+1)*paso-junta)
		var a := PackedVector3Array()
		var b := PackedVector3Array()
		for p in [v*interior,v*exterior,w*exterior,w*interior]:
			var q: Vector2 = p+centro
			a.append(Vector3(q.x,q.y,z-fondo*.5))
			b.append(Vector3(q.x,q.y,z+fondo*.5))
		_unir(a,b,variar(c,.075),luz)

func roca(p: Vector3,escala: Vector3,c: Color,semilla := .0) -> void:
	var a := PackedVector3Array()
	var b := PackedVector3Array()
	var n := 7
	for i in n:
		var ang := TAU*i/n + semilla
		var v := Vector3(cos(ang),0,-sin(ang))*escala
		a.append(p+v*azar.randf_range(.87,1.12))
		b.append(p+v*azar.randf_range(.52,.76)+Vector3(escala.x*.12,escala.y*azar.randf_range(.68,1.0),0))
	for i in n:
		var j := (i+1)%n
		_cara(a[i],a[j],b[j],b[i],variar(c,.14),0.)
		var punta := p+Vector3(0,escala.y*1.09,0)
		_cara(b[i],b[j],punta,punta,variar(c.lightened(.07)),0.)

func velo(ancho: float,alto: float,forma: int,tono: Color,flujo := 1.) -> void:
	var nodo := MeshInstance3D.new()
	nodo.name = "Umbral"
	var m := QuadMesh.new()
	m.size = Vector2(ancho,alto)
	nodo.mesh = m
	nodo.position = Vector3(0,alto*.5+.015,.075)
	var mat := ShaderMaterial.new()
	mat.shader = preload("res://juego3d/mundo/velo_astrava.gdshader")
	mat.set_shader_parameter("tinta",tono)
	mat.set_shader_parameter("forma",forma)
	mat.set_shader_parameter("flujo",flujo)
	mat.set_shader_parameter("grano",preload("res://juego3d/materiales/grano_ladera.png"))
	nodo.material_override = mat
	nodo.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(nodo)
