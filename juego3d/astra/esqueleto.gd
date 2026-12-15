extends Skeleton3D
## Solo para el jugador local. El origen y las medidas coinciden con exportar_equipo.py.
## Cada vértice del cuerpo y de la ropa usa el mismo espacio de 24 vóxeles por bloque.
const NOMBRES := ["Base","Pecho","Cabeza","BrazoI","BrazoD","PiernaI","PiernaD","Cola","Ojos","OrejaI","OrejaD"]
const PADRES := [-1,0,1,1,1,0,0,0,2,2,2]
const EJES := [Vector3.ZERO,Vector3(0,13,0),Vector3(0,24,0),Vector3(-10,21.5,0),Vector3(10,21.5,0),
	Vector3(-4,11,0),Vector3(4,11,0),Vector3(0,11,-3),Vector3(0,31.5,0),Vector3(-5,36,0),Vector3(5,36,0)]
var tiempo := 0.0
var fase := 0.0
var marcha := 0.0
var gato := true
var activa := false
var _piel: Skin
var _piezas: Array = []

func preparar(raza: String) -> void:
	gato = raza.begins_with("gato")
	for i in NOMBRES.size():
		add_bone(NOMBRES[i])
		var pivote: Vector3 = EJES[i]
		if PADRES[i]>=0:
			set_bone_parent(i,PADRES[i])
			pivote -= EJES[PADRES[i]]
		set_bone_rest(i,Transform3D(Basis.IDENTITY,pivote/24.0))
	reset_bone_poses()
	_piel = create_skin_from_rest_transforms()
	var ancho := 8.5 if raza=="perro_mastin_tibetano" else (8.0 if raza=="perro_rottweiler" else 7.5)
	for mi in get_parent().find_children("*","MeshInstance3D",true,false):
		if mi.mesh is ArrayMesh and mi.mesh.get_surface_count()==1:
			var original: ArrayMesh = mi.mesh
			var parte := original.resource_path.get_file().split(".glb")[0]
			var nueva := _vincular(original,parte,ancho)
			if nueva:
				_piezas.append([mi,original,nueva])
	activar(true)

func activar(si: bool) -> void:
	if activa == si:
		return
	activa = si
	for p in _piezas:
		var mi: MeshInstance3D = p[0]
		mi.mesh = p[2] if si else p[1]
		mi.skin = _piel if si else null
		mi.skeleton = mi.get_path_to(self) if si else NodePath("..")
	if not si:
		reposo()

func _vincular(original: ArrayMesh, parte: String, ancho: float) -> ArrayMesh:
	var datos := original.surface_get_arrays(0)
	var puntos: PackedVector3Array = datos[Mesh.ARRAY_VERTEX]
	if puntos.is_empty() or datos[Mesh.ARRAY_BONES]!=null:
		return null
	var huesos := PackedInt32Array()
	var pesos := PackedFloat32Array()
	huesos.resize(puntos.size()*4)
	pesos.resize(puntos.size()*4)
	var arma := parte.begins_with("arma_")
	var ojos := parte.begins_with("ojos_")
	var casco := parte.begins_with("casco_") or parte.begins_with("boca_")
	var coraza := parte.begins_with("armadura_")
	var cuerpo := parte.begins_with("cuerpo_")
	for i in puntos.size():
		var v := puntos[i]*24.0
		var x := absf(v.x)
		var lado := int(v.x>0)
		var hueso := 0
		var otro := 0
		var peso := 1.0
		if arma:
			hueso = 3+lado
		elif ojos:
			hueso = 8
		elif casco:
			hueso = 2
		elif cuerpo and v.z < -4.0 and x<4.5 and v.y<25.0:
			hueso = 7
			peso = smoothstep(4,7,-v.z)
		elif cuerpo and v.y>=24:
			hueso = 2
			otro = 1
			peso = smoothstep(24,26,v.y)
			if gato and v.y>36.0 and x>2.0:
				hueso = 9+lado
				otro = 2
				peso = smoothstep(36,39,v.y)
		elif (cuerpo or coraza) and x>=ancho-0.1 and v.y>6:
			hueso = 3+lado
			otro = 1
			peso = (1.0-smoothstep(19,23,v.y))*smoothstep(ancho-0.16,ancho+1.1,x)
		elif v.y < 12 and not coraza:
			hueso = 5+lado
			peso = (1.0-smoothstep(8,12,v.y))*smoothstep(0,1.15,x)
		else:
			hueso = 1
			peso = smoothstep(11,16,v.y)
		huesos[i*4] = hueso
		huesos[i*4+1] = otro
		pesos[i*4] = peso
		pesos[i*4+1] = 1.0-peso
	datos[Mesh.ARRAY_BONES] = huesos
	datos[Mesh.ARRAY_WEIGHTS] = pesos
	var malla := ArrayMesh.new()
	malla.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,datos)
	malla.custom_aabb = original.get_aabb().grow(0.35)
	return malla

func reposo() -> void:
	marcha = 0
	reset_bone_poses()

func animar(delta: float, andando: bool, paso: float, giro: float, cansancio: float) -> void:
	tiempo += delta
	marcha = move_toward(marcha,1.0 if andando else 0.0,delta*7.5)
	if marcha>0.0:
		fase = fmod(fase+PI*delta/paso,TAU)
	else:
		fase = 0.0
	var ciclo := sin(fase)*marcha
	var aire := sin(tiempo*(2.45+1.5*cansancio))
	set_bone_pose_rotation(1,Quaternion(Vector3.UP,-0.095*ciclo))
	set_bone_pose_rotation(2,Quaternion(Vector3.UP,giro+0.075*ciclo+0.07*sin(tiempo*1.23)*(1.0-marcha))*Quaternion(Vector3.RIGHT,0.025*aire))
	for i in 2:
		var signo := 1.0 if i==0 else -1.0
		set_bone_pose_rotation(3+i,Quaternion(Vector3.RIGHT,signo*ciclo*0.32+0.027*aire))
		set_bone_pose_rotation(5+i,Quaternion(Vector3.RIGHT,-signo*ciclo*0.46))
		var pie := get_bone_rest(5+i).origin
		pie.y += maxf(0,signo*cos(fase))*marcha*0.062
		set_bone_pose_position(5+i,pie)
		var oreja := pow(maxf(0,sin(tiempo*2.1+i*0.4)),16)
		set_bone_pose_rotation(9+i,Quaternion(Vector3.BACK,signo*oreja*0.12))
	var vaiven := sin(tiempo*(3.2 if gato else 6.1))*(0.17+0.16*marcha)
	set_bone_pose_rotation(7,Quaternion(Vector3.UP,vaiven))
	var parpadeo := maxf(0,1.0-absf(fmod(tiempo,3.7)-1.35)/0.095)
	set_bone_pose_scale(8,Vector3(1.0,1.0-parpadeo*0.87,1.0))
