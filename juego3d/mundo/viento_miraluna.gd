extends RefCounted
## Un reloj climático para los materiales compartidos por los sectores.
## El movimiento continuo depende de TIME. Solo enviamos cambios de clima.
static var intensidad_objetivo:=1.0
static var clima:=Vector2(1.,0.)
static var _vivos:={}
static var _petalos:WeakRef
static var _pasado:=PackedVector2Array()
static var _resto:=0.0
static var _memoria:=0.0

static func registrar(mat:ShaderMaterial,flor:=false)->void:
	_vivos[mat.get_instance_id()]=weakref(mat)
	mat.set_shader_parameter("clima_mira",clima)
	if flor:
		_petalos=weakref(mat)
		_enviar_historia()

static func _enviar_historia()->void:
	if _petalos==null:return
	var mat:ShaderMaterial=_petalos.get_ref()
	if mat==null:return
	if _memoria>0.0:
		mat.set_shader_parameter("historia_mira",_pasado)
		mat.set_shader_parameter("resto_mira",_resto)
	else:
		mat.set_shader_parameter("resto_mira",-1.0)

static func avanzar(delta:float,nubes:float)->void:
	var objetivo:=Vector2(clampf(intensidad_objetivo,0.,1.7),clampf(nubes,0.,1.))
	if objetivo==clima and _memoria<=0.:return
	if _memoria<=0.:
		_pasado.resize(9)
		_pasado.fill(clima)
		_resto=0.
	var anterior:=clima
	clima=clima.move_toward(objetivo,delta*0.58)
	# Nueve muestras espaciadas medio segundo conservan el viento de salida
	# durante el vuelo. Cuando se estabiliza el tiempo dejan de actualizarse.
	_resto+=delta
	while _resto>=0.5:
		_resto-=0.5
		for i in range(8,0,-1):_pasado[i]=_pasado[i-1]
		_pasado[0]=anterior.lerp(clima,1.0-_resto/maxf(delta,0.00001))
	_memoria=4.6 if anterior!=clima else maxf(0.,_memoria-delta)
	if anterior!=clima:
		for id in _vivos.keys():
			var mat:ShaderMaterial=_vivos[id].get_ref()
			if mat==null:_vivos.erase(id)
			else:mat.set_shader_parameter("clima_mira",clima)
	_enviar_historia()
