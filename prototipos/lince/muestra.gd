extends Node3D
## Visor local. F6, arrastrar para girar, rueda para acercar, Espacio para correr, R para volver.
const Actor = preload("res://juego3d/jugador/jugador3d.tscn")

const Sendero = preload("res://prototipos/lince/sendero.gd")
var cam := Camera3D.new()
var marcha := Camera3D.new()
var jinete = Actor.instantiate()
var giro := -37.
var alto := 11.
var distancia := 6.45
var andar := false
var arrastra := false
var empuje := 0.
var detalle := false
var solo := false
var trote := false
var mando := 1.
var huellas:=preload("res://prototipos/lince/huellas.gd").new()
var enfoque := 0.
const GESTOS := ["atento","curioso","alerta","enfado","olfato","bostezo","tranquilo"]
var grabando := OS.has_environment("TOMA_LINCE")

func preparar_montura():
	jinete.montar("lince")

func _ready():
	if grabando and get_node_or_null("/root/Sonido"):get_node("/root/Sonido").name = "PruebaSinAudio"
	get_viewport().msaa_3d=Viewport.MSAA_2X
	add_child(Sendero.new())
	add_child(huellas)
	add_child(cam)
	cam.fov=33.
	cam.far=60.
	add_child(marcha)
	cam.make_current()
	add_child(jinete)
	jinete.poner_raza("gato_maine_coon")
	jinete.camara=marcha
	jinete.vida=600
	jinete.colocar(Vector3.ZERO)
	preparar_montura()
	if not jinete._montura.has_method("avanzar"):
		push_error("Instala Monturas.patch en la copia del proyecto antes de abrir el visor.")
		set_process(false)
		set_physics_process(false)
		set_process_unhandled_input(false)
		return
	jinete._montura._rng.seed=7439
	jinete._montura._t_parpadeo=2.7
	jinete._montura._t_oreja=1.5
	jinete._montura._t_mirada=4.25
	_mirar()
	if grabando: _capturar()

func ver_solo(valor:bool):
	solo=valor
	jinete.vivo.visible=not valor
	jinete._montura.get_node("Riendas").visible=not valor

func _physics_process(_dt):
	if not grabando and jinete.position.z>39.:
		andar=false
		if empuje<=0.:_reiniciar()
	empuje=move_toward(empuje,1. if andar else 0.,_dt*(2.23 if andar else 2.15))
	mando=move_toward(mando,1./3. if trote else 1.,_dt*2.06)
	jinete.entrada=Vector2.DOWN*smoothstep(0.,1.,empuje)*mando

func _process(_dt):
	huellas.avanzar(jinete._montura,_dt)
	if solo:jinete.vivo.hide()
	if not grabando:_mirar()

func _mirar():
	var a:=deg_to_rad(giro)
	var e:=deg_to_rad(alto)
	var mira: Vector3=jinete.global_position+Vector3(0,1.023 if solo else 1.51,.12)
	enfoque=lerpf(enfoque,1. if detalle else 0.,.15)
	mira=mira.lerp(jinete._montura.cabeza.global_transform*Vector3(0,.116,.255),enfoque)
	var radio := lerpf(distancia*(.742 if solo else 1.),3.02,enfoque)
	# Al girar desde el bosque, descarta el primer plano sin cortar al jinete ni la cola.
	cam.near = maxf(.05, radio - 3.55)
	cam.position = mira + radio * Vector3(cos(e)*sin(a),sin(e),cos(e)*cos(a))
	cam.look_at(mira)

func _reiniciar():
	andar=false
	jinete.colocar(Vector3.ZERO)
	giro=-37.
	detalle=false
	empuje=0.
	alto=11.
	distancia=6.45

func _unhandled_input(e):
	if grabando:return
	if e is InputEventMouseButton:
		if e.button_index==MOUSE_BUTTON_LEFT:arrastra=e.pressed
		if e.button_index==MOUSE_BUTTON_WHEEL_UP:distancia=maxf(4.65,distancia-.35)
		if e.button_index==MOUSE_BUTTON_WHEEL_DOWN:distancia=minf(9.0,distancia+.35)
	if e is InputEventMouseMotion and arrastra:
		giro-=e.relative.x*.4
		alto=clampf(alto+e.relative.y*.27,3.,55.)
	if e is InputEventKey and e.pressed and not e.echo:
		if e.keycode==KEY_T:trote=not trote
		if e.keycode==KEY_J:ver_solo(not solo)
		if e.keycode==KEY_SPACE:
			andar=not andar
			if andar:jinete._montura.automatico=true
		if e.keycode==KEY_R:
			_reiniciar()
			jinete._montura.automatico=true
			jinete._montura.reaccionar("atento")
		if e.keycode==KEY_F:
			detalle=not detalle
			if detalle:
				giro=-17.
				alto=6.
		if e.keycode>=KEY_1 and e.keycode<=KEY_7:
			andar=false
			jinete._montura.automatico=false
			jinete._montura.reaccionar(GESTOS[e.keycode-KEY_1],-1.)
		if e.keycode==KEY_0:
			jinete._montura.automatico=true
			jinete._montura.reaccionar("atento")


func _capturar():
	pass
