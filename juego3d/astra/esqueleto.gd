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
	_quieto = 0.0
	_accion = ""
	_peso = 0.0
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
	var rot := {}
	rot[1] = Quaternion(Vector3.UP,-0.095*ciclo)
	rot[2] = Quaternion(Vector3.UP,giro+0.075*ciclo+0.07*sin(tiempo*1.23)*(1.0-marcha))*Quaternion(Vector3.RIGHT,0.025*aire)
	var pies := {}
	for i in 2:
		var signo := 1.0 if i==0 else -1.0
		rot[3+i] = Quaternion(Vector3.RIGHT,signo*ciclo*0.32+0.027*aire)
		rot[5+i] = Quaternion(Vector3.RIGHT,-signo*ciclo*0.46)
		var pie := get_bone_rest(5+i).origin
		pie.y += maxf(0,signo*cos(fase))*marcha*0.062
		pies[5+i] = pie
		var oreja := pow(maxf(0,sin(tiempo*2.1+i*0.4)),16)
		rot[9+i] = Quaternion(Vector3.BACK,signo*oreja*0.12)
	var vaiven := sin(tiempo*(3.2 if gato else 6.1))*(0.17+0.16*marcha)
	rot[7] = Quaternion(Vector3.UP,vaiven)
	var parpadeo := maxf(0,1.0-absf(fmod(tiempo,3.7)-1.35)/0.095)
	var ojos := 1.0-parpadeo*0.87
	# pose ociosa: después de unos segundos sin hacer nada, se lame (gato) o se rasca (perro)
	_ocioso(delta, andando)
	if _peso > 0.001:
		var o := _pose_ociosa()
		for b in o["rot"]:
			rot[b] = (rot.get(b, Quaternion.IDENTITY) as Quaternion).slerp(o["rot"][b], _peso)
		ojos = lerpf(ojos, minf(ojos, float(o["ojos"])), _peso)
		for b in o["pos"]:
			pies[b] = (pies[b] as Vector3).lerp(o["pos"][b], _peso)
	for b in rot:
		set_bone_pose_rotation(b, rot[b])
	for b in pies:
		set_bone_pose_position(b, pies[b])
	set_bone_pose_scale(8,Vector3(1.0,ojos,1.0))


# ------------------------------------------------------------------ pose ociosa (idle)

const OCIO_ESPERA := 3.0                  # segundos quieto antes de empezar
const SON := preload("res://juego3d/audio/son.gd")
const ACCIONES_GATO := {"lamer_brazo": 3.6, "lamer_pierna": 3.8, "lavar_cara": 3.4, "estirarse": 2.6}
const ACCIONES_PERRO := {"rascar_oreja": 3.0, "rascar_pata": 2.6, "sacudirse": 1.5, "olfatear": 2.8}
var _quieto := 0.0
var _accion := ""
var _t_accion := 0.0
var _dur_accion := 0.0
var _peso := 0.0
var _pausa := 0.0
var _lado := 1.0                          # 1: brazo/pierna derecha (+x), -1: izquierda
var _anterior := ""
var _t_son := 0.0


func _ocioso(delta: float, andando: bool) -> void:
	if andando or marcha > 0.0:
		_quieto = 0.0
		_accion = ""
		_peso = move_toward(_peso, 0.0, delta * 7.0)
		return
	_quieto += delta
	if _accion == "":
		_peso = move_toward(_peso, 0.0, delta * 2.5)
		if _quieto >= OCIO_ESPERA and _peso <= 0.0:
			_pausa -= delta
			if _pausa <= 0.0:
				_empezar_accion()
		return
	_t_accion += delta
	var falta := _dur_accion - _t_accion
	_peso = move_toward(_peso, 1.0 if falta > 0.45 else 0.0, delta * 2.6)
	_sonidos(delta)
	if falta <= 0.0 and _peso <= 0.0:
		_accion = ""
		_pausa = randf_range(2.5, 6.0)


func _empezar_accion() -> void:
	var lista: Dictionary = ACCIONES_GATO if gato else ACCIONES_PERRO
	var nombres := lista.keys()
	nombres.erase(_anterior)                 # no repite la misma dos veces seguidas
	_accion = nombres.pick_random()
	_anterior = _accion
	_dur_accion = float(lista[_accion]) * randf_range(0.9, 1.25)
	_t_accion = 0.0
	_t_son = 0.35
	_lado = 1.0 if randf() < 0.5 else -1.0


func _sonidos(delta: float) -> void:
	_t_son -= delta
	if _t_son > 0.0 or _peso < 0.6 or not is_inside_tree():
		return
	var donde := global_position + Vector3(0, 1.2, 0)
	match _accion:
		"lamer_brazo", "lamer_pierna", "lavar_cara":
			SON.ef("gato_lamer", donde, -6.0, randf_range(0.9, 1.15))
			_t_son = randf_range(0.5, 0.8)
		"rascar_oreja", "rascar_pata":
			SON.ef("perro_rascar", donde, -6.0, randf_range(0.9, 1.1))
			_t_son = 1.1
		"sacudirse":
			SON.ef("perro_sacudir", donde, -4.0)
			_t_son = 99.0
		"olfatear":
			SON.ef("perro_olfatear", donde, -7.0, randf_range(0.95, 1.1))
			_t_son = randf_range(0.9, 1.4)
		_:
			_t_son = 99.0


## Rotación que lleva un hueso que cuelga hacia abajo (brazo, pierna) a apuntar en `dir` (en el espacio del padre).
func _apuntar(dir: Vector3) -> Quaternion:
	return Quaternion(Vector3.DOWN, dir.normalized())


func _pose_ociosa() -> Dictionary:
	var t := _t_accion
	var L := _lado
	var b_brazo := 4 if L > 0 else 3
	var b_otro := 3 if L > 0 else 4
	var b_pierna := 6 if L > 0 else 5
	var r := {}
	var pos := {}
	var ojos := 1.0
	match _accion:
		"lamer_brazo":
			# la pata delantera sube a la boca y la lengua pasa una y otra vez; la cabeza acompaña cada lamida
			var lamida := maxf(0.0, sin(t * 8.5))
			r[b_brazo] = _apuntar(Vector3(-0.55 * L, 0.5, 0.67)) * Quaternion(Vector3.RIGHT, -0.08 * lamida)
			r[1] = Quaternion(Vector3.RIGHT, 0.08)
			r[2] = Quaternion(Vector3.UP, 0.22 * L) * Quaternion(Vector3.RIGHT, 0.3 + 0.13 * lamida) * Quaternion(Vector3.BACK, -0.08 * L)
			r[b_otro] = Quaternion(Vector3.RIGHT, -0.12)
			ojos = 0.35
		"lavar_cara":
			# se moja la pata con la lengua y se la pasa por la cara y por detrás de la oreja
			var ciclo := fmod(t, 1.5) / 1.5
			var lamer := ciclo < 0.45
			var barrido := smoothstep(0.45, 0.95, ciclo)
			var dir := Vector3(-0.55 * L, 0.5, 0.67) if lamer else Vector3(-0.35 * L, 0.6 + 0.35 * barrido, 0.75 - 0.6 * barrido)
			r[b_brazo] = _apuntar(dir)
			var lamida := maxf(0.0, sin(t * 9.0)) if lamer else 0.0
			r[2] = Quaternion(Vector3.UP, 0.2 * L) * Quaternion(Vector3.RIGHT, (0.3 + 0.12 * lamida) if lamer else (0.18 - 0.1 * barrido)) * Quaternion(Vector3.BACK, -0.18 * L * barrido)
			r[1] = Quaternion(Vector3.RIGHT, 0.06)
			r[9 if L < 0 else 10] = Quaternion(Vector3.BACK, 0.35 * L * barrido)
			ojos = 0.3 if lamer else 0.12
		"lamer_pierna":
			# levanta la pierna adelante, se dobla sobre ella y la lame (sobre una pata, como un gato acróbata)
			var lamida := maxf(0.0, sin(t * 8.0))
			r[1] = Quaternion(Vector3.RIGHT, 0.38)
			r[2] = Quaternion(Vector3.RIGHT, 0.32 + 0.12 * lamida) * Quaternion(Vector3.UP, 0.15 * L)
			r[b_pierna] = Quaternion(Vector3.RIGHT, -1.35) * Quaternion(Vector3.BACK, 0.12 * L)
			r[b_brazo] = _apuntar(Vector3(-0.2 * L, -0.55, 0.8))
			r[b_otro] = _apuntar(Vector3(0.25 * L, -0.75, 0.6))
			var otra := 5 if b_pierna == 6 else 6
			r[otra] = Quaternion(Vector3.RIGHT, 0.12)
			ojos = 0.35
		"estirarse":
			# se estira con los brazos adelante, arquea el lomo y bosteza
			var f := smoothstep(0.0, 0.8, t) * (1.0 - smoothstep(_dur_accion - 0.9, _dur_accion, t))
			for b in [3, 4]:
				r[b] = _apuntar(Vector3(0.0, 0.15 + 0.25 * f, 1.0))
			r[1] = Quaternion(Vector3.RIGHT, 0.32 * f)
			r[2] = Quaternion(Vector3.RIGHT, -0.38 * f)
			r[7] = Quaternion(Vector3.RIGHT, 0.5 * f)                # la cola para arriba
			ojos = 0.2
		"rascar_oreja":
			# se rasca detrás de la oreja con la mano, rapidísimo, con la cabeza ladeada y cara de gusto
			var rasca := sin(t * 26.0)
			r[b_brazo] = _apuntar(Vector3(0.12 * L, 1.0, 0.18)) * Quaternion(Vector3.RIGHT, 0.14 * rasca)
			r[2] = Quaternion(Vector3.BACK, -0.32 * L) * Quaternion(Vector3.RIGHT, -0.08) * Quaternion(Vector3.UP, 0.1 * L)
			r[1] = Quaternion(Vector3.BACK, -0.08 * L)
			r[7] = Quaternion(Vector3.UP, 0.3 * sin(t * 14.0))
			ojos = 0.1
		"rascar_pata":
			# levanta la pata de atrás hacia el costado y la sacude contra la oreja (la cabeza se le baja hacia ella)
			var rasca := sin(t * 24.0)
			r[b_pierna] = Quaternion(Vector3.BACK, (0.95 + 0.12 * rasca) * L) * Quaternion(Vector3.RIGHT, -0.35)
			r[1] = Quaternion(Vector3.BACK, 0.12 * L)
			r[2] = Quaternion(Vector3.BACK, -0.5 * L) * Quaternion(Vector3.RIGHT, 0.1)
			r[b_brazo] = Quaternion(Vector3.BACK, 0.25 * L)
			r[b_otro] = Quaternion(Vector3.BACK, 0.15 * L)
			r[7] = Quaternion(Vector3.UP, 0.25 * sin(t * 12.0))
			ojos = 0.12
		"sacudirse":
			# se sacude entero como al salir del agua: empieza por la cabeza y baja por el cuerpo hasta la cola
			var fuerza := sin(PI * clampf(t / maxf(0.1, _dur_accion - 0.3), 0.0, 1.0))
			var sac := sin(t * 30.0) * fuerza
			r[2] = Quaternion(Vector3.UP, 0.42 * sac) * Quaternion(Vector3.BACK, 0.2 * sin(t * 30.0 - 0.5) * fuerza)
			r[1] = Quaternion(Vector3.UP, 0.22 * sin(t * 30.0 - 0.9) * fuerza)
			r[7] = Quaternion(Vector3.UP, 0.6 * sin(t * 30.0 - 1.6) * fuerza)
			r[3] = Quaternion(Vector3.BACK, -0.25 - 0.15 * sac)
			r[4] = Quaternion(Vector3.BACK, 0.25 - 0.15 * sac)
			ojos = 0.1
		"olfatear":
			# baja la nariz y olfatea a un lado y al otro, moviendo la cola contento
			var mira := sin(t * 1.3)
			r[1] = Quaternion(Vector3.RIGHT, 0.22)
			r[2] = Quaternion(Vector3.RIGHT, 0.42 + 0.05 * sin(t * 15.0) * maxf(0.0, sin(t * 2.2))) * Quaternion(Vector3.UP, 0.4 * mira)
			r[7] = Quaternion(Vector3.UP, 0.45 * sin(t * 13.0))
			for b in [3, 4]:
				r[b] = Quaternion(Vector3.RIGHT, -0.25)
	return {"rot": r, "pos": pos, "ojos": ojos}
