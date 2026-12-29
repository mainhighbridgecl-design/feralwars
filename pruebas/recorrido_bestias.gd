extends Node3D
## Recorrido local en pista plana. No escribe el progreso del jugador.
## Se puede ejecutar con F6 o grabar con --fixed-fps 30 --write-movie pista.avi.
const Actor := preload("res://juego3d/jugador/jugador3d.tscn")
const Progreso := preload("res://juego3d/progresion/progresion.gd")
const Sendero := preload("res://prototipos/lince/sendero.gd")
const Polvo := preload("res://prototipos/lince/huellas.gd")
const Selector := preload("res://prototipos/monturas_maine.gd")
var jinete
var cam := Camera3D.new()
var marcha := Camera3D.new()
var polvo := Polvo.new()
var bosque := Sendero.new()
var leyenda := Control.new()
var cabecera := Label.new()
var nombre := Label.new()
var ambiente:Environment
var intervalo:=1./30.

func _ready():
	if DisplayServer.get_name()=="headless" and get_node_or_null("/root/Sonido"):
		get_node("/root/Sonido").name="PruebaLocal"
	get_viewport().msaa_3d = Viewport.MSAA_2X
	add_child(bosque)
	ambiente=bosque.find_children("*","WorldEnvironment",true,false)[0].environment
	add_child(polvo)
	add_child(cam)
	add_child(marcha)
	cam.make_current()
	cam.fov=33.
	cam.far=65.
	_rotulo()
	var toma:=OS.get_environment("TOMA_BESTIAS")
	for id in ["jabali","dragon_esmeralda"]:
		if toma!="" and id!=toma:continue
		await _paseo(id)
	print("RECORRIDO DE MONTURAS OK")
	get_tree().quit()

func _rotulo():
	add_child(leyenda)
	var fondo:=TextureRect.new()
	var tex:=GradientTexture2D.new()
	var g:=Gradient.new()
	g.offsets=PackedFloat32Array([0.,.42,1.])
	g.colors=PackedColorArray([Color("0d1b2cec"),Color("0e1a2ac6"),Color("0e1a2a00")])
	tex.gradient=g
	fondo.texture=tex
	fondo.size=Vector2(802,150)
	fondo.position=Vector2(0,854)
	leyenda.add_child(fondo)
	var marca:=ColorRect.new()
	marca.color=Color("efbf68")
	marca.size=Vector2(5,94)
	marca.position=Vector2(57,882)
	leyenda.add_child(marca)
	cabecera.position=Vector2(87,873)
	var fuente:=FontVariation.new()
	fuente.base_font=ThemeDB.fallback_font
	fuente.variation_embolden=.42
	cabecera.add_theme_font_override("font",fuente)
	cabecera.add_theme_font_size_override("font_size",27)
	cabecera.add_theme_color_override("font_outline_color",Color("162330"))
	cabecera.add_theme_constant_override("outline_size",4)
	cabecera.add_theme_color_override("font_color",Color("ffdc8a"))
	leyenda.add_child(cabecera)
	nombre.position=Vector2(84,902)
	nombre.add_theme_font_override("font",load("res://juego/fuentes/Cardo-Bold.ttf"))
	nombre.add_theme_font_size_override("font_size",61)
	nombre.add_theme_color_override("font_color",Color("fff9e2"))
	leyenda.add_child(nombre)

func _paseo(id:String):
	var dragon:=id=="dragon_esmeralda"
	var nivel:=50 if dragon else 30
	jinete=Actor.instantiate()
	add_child(jinete)
	jinete.poner_raza("gato_maine_coon")
	jinete.camara=marcha
	jinete.vida=600
	jinete.progreso=Progreso.nueva(jinete.raza,{"nivel":nivel,"monturas":[id],"montura":id})
	jinete.colocar(Vector3(0,0,-8 if dragon else -4))
	var v:float=jinete.VELOCIDAD*jinete._mult_velocidad()
	var vmax:float=v*(3. if dragon else 2.8)
	var tiempo:=0.
	var inicio:=false
	var despegue:=false
	var planeo:=false
	var alza:=0.
	var maxima:=0.
	var termino:=12.0 if dragon else 9.5
	cabecera.text="NIVEL 50    /    VELOCIDAD ×3" if dragon else "NIVEL 30    /    VELOCIDAD ×2,8"
	nombre.text="Dragón Esmeralda" if dragon else "Jabalí"
	var original=jinete.vivo
	while tiempo<termino-.00001:
		var t:=tiempo
		if t>=.4 and not inicio and jinete.is_on_floor():
			jinete.alternar_montura()
			inicio=true
			assert(jinete.montura==id and jinete.vivo==original)
			jinete._montura._rng.seed=4971
			jinete._montura._t_parpadeo=2.24
			jinete._montura._t_mirada=3.33
		var entrada:=.0
		if dragon:
			entrada=smoothstep(2.44,3.48,t)*(1.-smoothstep(9.37,10.36,t))
			entrada*=1.-.395*smoothstep(4.12,5.03,t)*(1.-smoothstep(8.15,9.16,t))
			if t>=3.97 and not despegue:
				jinete._pedir_salto=true
				despegue=true
			jinete.salto_tactil=despegue and t<5.33
			alza=maxf(alza,jinete.position.y)
			if t>5.8 and jinete.volando and jinete._montura.aleteo<.08:planeo=true
		else:
			entrada=(smoothstep(2.17,2.76,t)/3.+(2./3.)*smoothstep(3.75,4.44,t))*(1.-smoothstep(7.34,8.24,t))
		jinete.entrada=Vector2.DOWN*entrada
		maxima=maxf(maxima,jinete.velocity.z)
		if jinete._montura!=null:polvo.avanzar(jinete._montura,intervalo)
		_encuadre(t,dragon)
		leyenda.modulate.a=smoothstep(.15,.6,t)*(1.-smoothstep(2.47,2.99,t))
		if Engine.get_frames_drawn()%30==0 and DisplayServer.get_name()!="headless":
			print(id,"  tiempo ",snappedf(t,.01),"  centro ",jinete.position,"  velocidad ",jinete.velocity)
		await get_tree().process_frame
		intervalo=get_process_delta_time()
		tiempo+=intervalo
	print(id," · pie ",v," · velocidad máxima ",maxima," · altura ",alza," · aterrizado ",jinete.is_on_floor())
	assert(inicio and absf(maxima-vmax)<.01 and jinete.is_on_floor())
	if dragon:assert(alza>5.5 and planeo and not jinete.volando)
	jinete.queue_free()
	polvo.patas.clear()

func _encuadre(t:float,dragon:bool):
	var p:=smoothstep(.22,.79,t)
	var ang:float
	var altura:float
	var dist:float
	var centro:Vector3
	var sube:=smoothstep(3.43,4.41,t)*(1.-smoothstep(8.9,9.83,t)) if dragon else 0.
	if dragon:
		ang=-28.-29.*smoothstep(.12,2.66,t)-38.*smoothstep(2.07,4.08,t)
		ang-=77.*smoothstep(3.92,6.34,t)+94.*smoothstep(6.48,9.88,t)+46.*smoothstep(9.52,12.,t)
		altura=10.+13.*sube+9.*smoothstep(5.74,7.22,t)*(1.-smoothstep(7.35,8.89,t))
		dist=lerpf(5.55,7.482,p)+4.06*sube+.43*smoothstep(2.34,3.6,t)-.64*smoothstep(9.68,11.8,t)
		centro=Vector3(0,lerpf(1.093,1.508,p)+.11*sube,p*(-.29+.63*(1.-smoothstep(.94,2.85,t))+.46*smoothstep(9.86,11.84,t)))
	else:
		ang=-21.-39.*smoothstep(.03,2.96,t)-30.*smoothstep(2.54,4.57,t)-66.*smoothstep(5.91,8.92,t)
		altura=9.6-3.2*smoothstep(2.75,4.41,t)+16.*smoothstep(6.06,8.91,t)
		dist=lerpf(5.62,7.125,p)-.269*smoothstep(.78,1.86,t)+.338*smoothstep(2.26,4.59,t)
		centro=Vector3(0,lerpf(1.067,1.538,p),p*(.37-.162*smoothstep(2.44,4.2,t)))
	var giro:=deg_to_rad(ang)
	var el:=deg_to_rad(altura)
	var mira:Vector3=jinete.position+centro
	cam.near=maxf(.08,dist-lerpf(3.21,4.6,sube))
	cam.position=mira+dist*Vector3(cos(el)*sin(giro),sin(el),cos(el)*cos(giro))
	cam.look_at(mira)
	ambiente.fog_depth_begin=6.87+sube*5.4
	ambiente.fog_depth_end=27.+sube*11.4
