extends Node3D
## Misma escala física, cámara ortográfica fija y luz para las dos generaciones.
## El avance se queda en el sitio para ver el ciclo entero de perfil y de frente.
const Selector:=preload("res://prototipos/monturas_maine.gd")
const Fuente:=preload("res://juego/fuentes/Cardo-Bold.ttf")
var nombre:Label
var paso:Label
var cam:=Camera3D.new()

func _letra(x:float,y:float,w:float,t:String,f:int,tono:Color,titulo:=false) -> Label:
	var l:=Label.new()
	l.position=Vector2(x,y)
	l.size.x=w
	l.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	l.text=t
	l.add_theme_font_size_override("font_size",f)
	l.add_theme_color_override("font_color",tono)
	if titulo:l.add_theme_font_override("font",Fuente)
	add_child(l)
	return l

func _linea(x:float,y:float,w:float,h:float,tono:String):
	var r:=ColorRect.new()
	r.position=Vector2(x,y)
	r.size=Vector2(w,h)
	r.color=Color(tono)
	add_child(r)

func _ready():
	if get_node_or_null("/root/Sonido"):get_node("/root/Sonido").name="PruebaLocal"
	get_viewport().msaa_3d=Viewport.MSAA_2X
	add_child(cam)
	cam.projection=Camera3D.PROJECTION_ORTHOGONAL
	cam.size=7.96
	cam.position=Vector3(0.,0.,12.)
	cam.make_current()
	var e:=Environment.new()
	e.background_mode=Environment.BG_COLOR
	e.background_color=Color("172a39")
	e.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color=Color("d8edff")
	e.ambient_light_energy=.74
	cam.environment=e
	for v in [[Vector3(-43,-32,0),1.52,"fff5e6"],[Vector3(-18,139,0),1.12,"ffe5b3"]]:
		var sol:=DirectionalLight3D.new()
		add_child(sol)
		sol.rotation_degrees=v[0]
		sol.light_energy=v[1]
		sol.light_color=Color(v[2])
	_linea(960,124,1,894,"486377")
	_linea(63,126,1794,1,"486377")
	nombre=_letra(0,19,1920,"",56,Color("fff8e7"),true)
	paso=_letra(0,88,1920,"",24,Color("ffc773"))
	_letra(0,151,960,"MODELO ORIGINAL",27,Color("b3cdda"))
	_letra(960,151,960,"NUEVA MONTURA   /   V1",27,Color("78e8cb"))
	for p in [557.,1006.]:
		for x in [92.,1052.]:_linea(x,p,776,2,"527080")
	for id in ["jabali","dragon_esmeralda"]:
		await _comparar(id)
	print("COMPARACIÓN DE MONTURAS OK")
	get_tree().quit()

func _comparar(id:String):
	var dragon:=id=="dragon_esmeralda"
	var vmax:=9.0 if dragon else 8.4
	nombre.text="Dragón Esmeralda" if dragon else "Jabalí"
	var pares:=[]
	for lado in 2:
		for vista in 2:
			var m=Selector.Montura.new() if lado==0 else Selector.MODELOS[id].new()
			add_child(m)
			if lado==1:
				m.aislado=true
				m.automatico=false
			m.cargar(id)
			m.position=Vector3((-1. if lado==0 else 1.)*7.96*4./9.,(540.-(557. if vista==0 else 1006.))*7.96/1080.,0)
			m.rotation.y=PI*.5 if vista==0 else 0.
			if vista==0 and dragon:m.position.x+=.458 if lado==1 else .13
			if vista==0 and not dragon and lado==1:m.position.x-=.247
			m._rng.seed=355
			m._t_ruido=88.
			m._t_parpadeo=1.76
			m._t_oreja=2.25
			pares.append(m)
	var t:=0.
	var dt:=1./30.
	while t<6.6-.00001:
		var v:=vmax*(smoothstep(.46,1.15,t)+2.*smoothstep(2.68,3.26,t))/3.*(1.-smoothstep(5.22,5.94,t))
		paso.text="REPOSO" if v<.01 else ("FRENADA" if t>5.22 else ("TROTE" if t<2.68 else "CARRERA"))
		for m in pares:
			if m is Selector.Lince:m.avanzar(v,dt)
			else:m.animar(v>.1,dt)
		await get_tree().process_frame
		dt=get_process_delta_time()
		t+=dt
	for m in pares:m.free()
