extends CanvasLayer
## El servidor conserva el registro. Este panel solo solicita cambios y dibuja su respuesta.
signal cerrado
const MARFIL := Color("fff0d1")
const ORO := Color("efbf70")
const GRIS := Color("abbfd3")
const MENTA := Color("73dfbc")
const TINTAS := ["147375","963d4d","514394","225699"]
const SIMBOLOS := [
	["100000001","110000011","111111111","111111111","100111001","111111111","011101110","001111100","000101000"],
	["001000100","011101110","001000100","100000001","110010011","000111000","001111100","011111110","011000110"],
	["000010000","100111001","110111011","111111111","011010110","001111100","000111000","000010000","000010000"],
	["000010000","000111000","001101100","011000110","110010011","011000110","001101100","000111000","000010000"]
]
const TAM := Vector2(1440,880)
var g := {}
var raiz := Control.new()
var fondo := ColorRect.new()
var cuerpo := Control.new()
var modo := "lista"
var etapa := 1
var plaza := false
var insignia := 1
var color := 1
var seleccionado := ""
var _mouse := Input.MOUSE_MODE_VISIBLE
var fondos := {}
var recurso := "oro"
var cantidad := 1
var retirar := false
var confirmar := false
var pendiente := false
var _cantidad_edit: LineEdit
var _refresco := 0.0
var _lista: ScrollContainer

class Escudo extends Control:
	var figura: Array
	var tinta: Color
	func _draw() -> void:
		var u := size.x/100.0
		draw_set_transform(Vector2.ZERO,0,Vector2.ONE*u)
		for i in 3:
			var k := float(i)*3.0
			var puntos := PackedVector2Array([Vector2(4+k,8+k),Vector2(50,1+k),Vector2(96-k,8+k),Vector2(96-k,58-k),Vector2(83-k,78-k),Vector2(50,101-k),Vector2(17+k,78-k),Vector2(4+k,58-k)])
			draw_colored_polygon(puntos,[Color("efbf70"),Color("352535"),tinta][i])
		draw_colored_polygon(PackedVector2Array([Vector2(50,7),Vector2(90,14),Vector2(90,52),Vector2(77,72),Vector2(50,95)]),Color(0,0,0,0.18))
		for y in 9:
			for x in 9:
				if figura[y][x]=="1":
					draw_rect(Rect2(23+x*6,21+y*6,6.1,6.1),Color("ffdf94"))
		draw_rect(Rect2(47,80,6,5),Color("ffdf94"))


func _estilo(base: String,perfil: String,radio := 12) -> StyleBoxFlat:
	var e := StyleBoxFlat.new()
	e.bg_color = Color(base)
	e.border_color = Color(perfil)
	e.set_border_width_all(2)
	e.set_corner_radius_all(radio)
	return e


func _caja(p: Control,x: float,y: float,w: float,h: float,base: String,perfil: String,radio := 12) -> Panel:
	var n := Panel.new()
	n.position = Vector2(x,y)
	n.size = Vector2(w,h)
	n.add_theme_stylebox_override("panel",_estilo(base,perfil,radio))
	n.mouse_filter = Control.MOUSE_FILTER_IGNORE
	p.add_child(n)
	return n


func _texto(p: Control,s: String,x: float,y: float,w: float,h: float,tam: int,c := MARFIL,alinear := HORIZONTAL_ALIGNMENT_LEFT) -> Label:
	var n := Label.new()
	n.position = Vector2(x,y)
	n.size = Vector2(w,h)
	n.text = s
	n.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	n.horizontal_alignment = alinear
	n.clip_text = true
	n.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	n.add_theme_font_size_override("font_size",tam)
	n.add_theme_color_override("font_color",c)
	p.add_child(n)
	return n


func _boton(p: Control,s: String,x: float,y: float,w: float,h: float,accion: Callable,activo := false) -> Button:
	var n := Button.new()
	n.text = s
	n.position = Vector2(x,y)
	n.size = Vector2(w,h)
	n.focus_mode = Control.FOCUS_NONE
	n.add_theme_font_size_override("font_size",23)
	n.add_theme_stylebox_override("normal",_estilo("eec17b" if activo else "20364e","ffdb91" if activo else "45617a",9))
	n.add_theme_stylebox_override("hover",_estilo("385572","f5cc81",9))
	n.add_theme_stylebox_override("pressed",_estilo("0f222f","e2b773",9))
	n.add_theme_color_override("font_color",Color("251c19") if activo else MARFIL)
	n.pressed.connect(accion)
	p.add_child(n)
	return n


func _escudo(p: Control,x: float,y: float,lado: float,f: int,t: int) -> void:
	var e := Escudo.new()
	e.figura = SIMBOLOS[f-1]
	e.tinta = Color(TINTAS[t-1])
	e.mouse_filter = Control.MOUSE_FILTER_IGNORE
	e.position = Vector2(x,y)
	e.size = Vector2.ONE*lado
	p.add_child(e)


func _barra(p: Control,x: float,y: float,w: float,fraccion: float,c: Color) -> void:
	_caja(p,x,y,w,12,"08111f","08111f",6)
	if fraccion>0:
		_caja(p,x,y,maxf(8,w*minf(fraccion,1)),12,c.to_html(),c.to_html(),6)


func _ready() -> void:
	layer = 25
	_mouse = Input.mouse_mode
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	fondo.color = Color("040b17c9")
	add_child(fondo)
	fondo.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	fondo.add_child(raiz)
	raiz.size = TAM
	raiz.add_child(cuerpo)
	cuerpo.size = TAM
	fondo.resized.connect(_ajustar)
	_ajustar()
	Red.banco.connect(_saldo)
	Red.social.connect(_recibir)
	Red.desconectado.connect(_cerrar)
	_recibir(Red.social_actual)
	if Red.en_mundo:
		Red.accion_social("gremio_consultar")


func _ajustar() -> void:
	var k := minf(fondo.size.x/(TAM.x+56),fondo.size.y/(TAM.y+56))
	raiz.scale = Vector2.ONE*k
	raiz.position = (fondo.size-TAM*k)*0.5


func _process(delta: float) -> void:
	_refresco += delta
	if _refresco>=20:
		_refresco = 0
		if Red.en_mundo:
			if pendiente and modo in ["banco","historial"]:
				Red.accion_social("banco_ver")
			Red.accion_social("gremio_consultar")


func _input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed:
		if is_instance_valid(_cantidad_edit) and _cantidad_edit.has_focus() and event.keycode!=KEY_ESCAPE:
			return
		if event.keycode==KEY_ESCAPE:
			if modo=="lista":
				_cerrar()
			else:
				_ir("lista")
		get_viewport().set_input_as_handled()


func _cerrar() -> void:
	if is_queued_for_deletion():
		return
	Input.mouse_mode = _mouse
	cerrado.emit()
	queue_free()


func _recibir(d: Dictionary) -> void:
	if not d.get("gremio") is Dictionary or d.gremio.is_empty():
		_cerrar()
		return
	var anterior := g
	g = d.gremio
	if modo=="fortaleza":
		if anterior.nombre!=g.nombre or anterior.bando!=g.bando:
			_cerrar()
		elif anterior.blason!=g.blason:
			_redibujar()
		return
	if modo in ["banco","historial"]:
		if g.nombre!=anterior.nombre:
			_cerrar()
			return
		if int(g.get("revision_banco",0))>int(fondos.get("revision",-1)) and not pendiente:
			confirmar = false
			Red.accion_social("banco_ver")
		if retirar and not _permiso():
			retirar = false
			confirmar = false
	elif modo=="salir":
		if anterior.nombre!=g.nombre or anterior.lider!=g.lider or anterior.miembros.size()!=g.miembros.size():
			modo = "lista"
	elif g.lider!=Red.usuario_id or (seleccionado!="" and _miembro().is_empty()):
		modo = "lista"
	_redibujar()


func _miembro() -> Dictionary:
	for m in g.miembros:
		if m.id==seleccionado:
			return m
	return {}


func _ir(destino: String,uid := "") -> void:
	confirmar = false
	modo = destino
	seleccionado = uid
	if modo=="blason":
		var clave := str(g.blason).split("-")
		insignia = int(clave[0])
		color = int(clave[1])
	_redibujar()


func _enviar(op: String,valor: String) -> void:
	Red.accion_social(op,valor)
	_ir("lista")


func _redibujar() -> void:
	var scroll := _lista.scroll_vertical if is_instance_valid(_lista) else 0
	for n in cuerpo.get_children():
		cuerpo.remove_child(n)
		n.queue_free()
	_caja(cuerpo,0,0,1440,880,"0b1729","b5884c",20)
	if modo=="fortaleza":
		_fortaleza()
		return
	_caja(cuerpo,14,14,1412,189,"152941","304461",14)
	var clave := str(g.get("blason","1-1")).split("-")
	_escudo(cuerpo,53,35,142,int(clave[0]),int(clave[1]))
	var faccion := "REINO FELINO" if g.get("bando","")=="gatos" else "REINO CANINO"
	_texto(cuerpo,"GREMIO    /    "+faccion,231,37,555,34,21,ORO)
	_texto(cuerpo,g.nombre,229,68,594,65,44)
	var conectados := (g.miembros as Array).filter(func(m): return m.aqui).size()
	_texto(cuerpo,"%d de 50 miembros     ·     %d en línea" % [g.miembros.size(),conectados],231,138,555,36,23,MENTA)
	var meta := int(g.get("meta",500))
	var actual := int(g.get("renombre",0))%meta
	_texto(cuerpo,"Nivel %d" % int(g.get("nivel",1)),848,53,180,44,31,ORO)
	_texto(cuerpo,"%d / %d" % [actual,meta],1040,57,230,40,24,MARFIL,HORIZONTAL_ALIGNMENT_RIGHT)
	_barra(cuerpo,848,111,422,float(actual)/meta,ORO)
	_texto(cuerpo,"Renombre para el siguiente nivel",848,133,475,40,21,GRIS)
	_boton(cuerpo,"×",1333,40,64,62,_cerrar)
	if modo=="blason":
		_heraldica()
		return
	if modo in ["banco","historial"]:
		_banco(scroll)
		return
	_roster(scroll)
	if modo=="lista":
		_misiones()
	elif modo=="salir":
		_salida()
	else:
		_cargos()


func _roster(scroll: int) -> void:
	_texto(cuerpo,"Miembros",48,231,174,55,32)
	if g.has("blason"):
		_boton(cuerpo,"Fortaleza",222,230,156,56,_ir.bind("fortaleza"))
	if g.has("revision_banco"):
		_boton(cuerpo,"Banco",390,230,164,56,_abrir_banco,true)
	if g.lider==Red.usuario_id and g.has("blason"):
		_boton(cuerpo,"Editar emblema",570,230,235,56,_ir.bind("blason"))
	_texto(cuerpo,"PERSONAJE",69,304,285,37,19,GRIS)
	_texto(cuerpo,"RANGO",383,304,175,37,19,GRIS)
	_texto(cuerpo,"APORTES",573,304,127,37,19,GRIS)
	_lista = ScrollContainer.new()
	_lista.position = Vector2(45,350)
	_lista.size = Vector2(776,481)
	_lista.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	cuerpo.add_child(_lista)
	var filas := Control.new()
	filas.custom_minimum_size = Vector2(756,80*g.miembros.size())
	_lista.add_child(filas)
	for i in g.miembros.size():
		var m: Dictionary = g.miembros[i]
		var y: int = i*80
		_caja(filas,0,y,753,72,"1f3751" if seleccionado==m.id else "13263e","1d354d",8)
		_caja(filas,21,y+29,14,14,"6fddad" if m.aqui else "526077","6fddad" if m.aqui else "526077",7)
		_texto(filas,m.nombre,51,y,267,72,24)
		var cargo := str(m.get("rango","Miembro"))
		_texto(filas,cargo,338,y,176,72,23,{"Líder":ORO,"Oficial":MENTA}.get(cargo,GRIS))
		_texto(filas,str(int(m.get("aporte",0))),532,y,81,72,25,MARFIL,HORIZONTAL_ALIGNMENT_CENTER)
		if g.lider==Red.usuario_id and m.id!=g.lider and g.has("blason"):
			_boton(filas,"•••",658,y+8,76,56,_ir.bind("cargo",str(m.id)))
	_lista.set_deferred("scroll_vertical",scroll)


func _misiones() -> void:
	var tarjeta := _caja(cuerpo,848,226,548,611,"112338","314960")
	_texto(tarjeta,"Misiones semanales",26,17,507,57,32)
	var horas := int(g.get("restantes",0))/3600
	_texto(tarjeta,("Reinicio en %d d y %d h" % [horas/24,horas%24]) if horas>0 else "Reinicio en menos de una hora",27,68,497,37,21,GRIS)
	var i := 0
	for m in g.get("misiones",[]):
		var y := 122+i*130
		var fin: bool = m.valor>=m.meta
		_texto(tarjeta,m.titulo,26,y,357,37,24)
		_texto(tarjeta,("+%d" % int(m.xp)) if not fin else "Lograda",370,y,150,37,22,MENTA if fin else ORO,HORIZONTAL_ALIGNMENT_RIGHT)
		_texto(tarjeta,"Participantes distintos" if m.tipo=="personas" else "Aportes de mazmorra",26,y+40,375,35,21,GRIS)
		_texto(tarjeta,"%d / %d" % [mini(int(m.valor),int(m.meta)),int(m.meta)],380,y+40,140,35,22,MARFIL,HORIZONTAL_ALIGNMENT_RIGHT)
		_barra(tarjeta,27,y+88,491,float(m.valor)/m.meta,MENTA if fin else ORO)
		i += 1
	_texto(tarjeta,"Cada miembro que completa una",27,520,495,34,21,GRIS)
	_texto(tarjeta,"mazmorra suma 25 de renombre.",27,551,495,34,21,GRIS)


func _cargos() -> void:
	var m := _miembro()
	var t := _caja(cuerpo,848,226,548,611,"112338","314960")
	_texto(t,"GESTIÓN DE RANGO",30,30,482,40,21,ORO)
	_texto(t,m.nombre,30,83,480,55,35)
	_texto(t,m.rango,30,144,480,40,25,MENTA)
	if modo=="confirmar":
		_texto(t,"¿Ceder el liderazgo?",30,216,485,48,30)
		_texto(t,"Pasarás a ser oficial. Solo el nuevo líder",30,274,490,40,22,GRIS)
		_texto(t,"podrá devolverte el cargo.",30,313,490,40,22,GRIS)
		_boton(t,"Confirmar traspaso",30,410,486,66,_enviar.bind("gremio_transferir",seleccionado),true)
	elif m.rango=="Oficial":
		_boton(t,"Volver a miembro",30,232,486,68,_enviar.bind("gremio_degradar",seleccionado))
		_boton(t,"Ceder liderazgo",30,328,486,68,_ir.bind("confirmar",seleccionado))
	else:
		_texto(t,"Los oficiales tienen prioridad para",30,211,485,39,23,GRIS)
		_texto(t,"suceder al líder si deja el gremio.",30,250,485,39,23,GRIS)
		_boton(t,"Ascender a oficial",30,339,486,68,_enviar.bind("gremio_ascender",seleccionado),true)
	_boton(t,"Volver",30,508,486,66,_ir.bind("lista"))


func _elegir(f: int,t: int) -> void:
	insignia = f
	color = t
	_redibujar()


func _heraldica() -> void:
	var t := _caja(cuerpo,46,230,520,602,"13263e","45556a")
	_texto(t,"VISTA PREVIA",0,35,520,48,22,ORO,HORIZONTAL_ALIGNMENT_CENTER)
	_escudo(t,96,113,328,insignia,color)
	_texto(t,g.nombre,23,475,474,63,33,MARFIL,HORIZONTAL_ALIGNMENT_CENTER)
	_texto(cuerpo,"Emblema del gremio",624,231,722,64,36)
	_texto(cuerpo,"Selecciona una figura y un color para tu estandarte.",625,304,760,41,24,GRIS)
	for i in 4:
		var x := 626+191*i
		_boton(cuerpo,"",x,391,160,156,_elegir.bind(i+1,color),i+1==insignia)
		_escudo(cuerpo,x+22,409,116,i+1,color)
		_boton(cuerpo,"",x,579,160,76,_elegir.bind(insignia,i+1),i+1==color)
		_caja(cuerpo,x+10,589,140,56,TINTAS[i],TINTAS[i],6)
	_boton(cuerpo,"Cancelar",626,750,340,73,_ir.bind("lista"))
	var clave := "%d-%d" % [insignia,color]
	_boton(cuerpo,"Guardar emblema",1000,750,359,73,_enviar.bind("gremio_blason",clave),true).disabled = clave==g.blason

func _salida() -> void:
	var t := _caja(cuerpo,848,226,548,611,"112338","314960")
	_texto(t,"¿Abandonar el gremio?",30,40,490,64,33,ORO)
	if g.miembros.size()==1 and g.get("fondos",false):
		_texto(t,"Aún hay recursos en el banco.",30,159,490,44,24)
		_texto(t,"Retíralos antes de salir.",30,202,490,44,24)
		_boton(t,"Ir al banco",30,410,486,66,_abrir_banco,true)
		_boton(t,"Cancelar",30,508,486,66,_ir.bind("lista"))
		return
	if g.miembros.size()==1:
		_texto(t,"Eres el último miembro. Si sales,",30,159,490,44,24)
		_texto(t,"el gremio se disolverá y perderás",30,202,490,44,24)
		_texto(t,"todo el renombre acumulado.",30,245,490,44,24)
	elif g.lider==Red.usuario_id:
		_texto(t,"El liderazgo pasará a otra persona.",30,159,490,44,24)
		_texto(t,"Los oficiales tienen prioridad.",30,202,490,44,24)
	else:
		_texto(t,"Para volver tendrás que recibir",30,159,490,44,24)
		_texto(t,"otra invitación.",30,202,490,44,24)
	_boton(t,"Confirmar salida",30,410,486,66,_enviar.bind("gremio_salir",""))
	_boton(t,"Cancelar",30,508,486,66,_ir.bind("lista"),true)


func _abrir_banco() -> void:
	fondos = {}
	pendiente = false
	recurso = "oro"
	cantidad = 1
	confirmar = false
	retirar = false
	_ir("banco")
	Red.enviar_progreso()
	Red.accion_social("banco_ver")


func _saldo(d: Dictionary) -> void:
	if modo not in ["banco","historial"] or d.get("nombre","")!=g.nombre:
		return
	if int(d.revision)<int(fondos.get("revision",-1)):
		return
	pendiente = false
	confirmar = false
	fondos = d
	if not d.materiales is Dictionary:
		fondos.materiales = {}
	if not d.bolsa is Dictionary:
		fondos.bolsa = {}
	if not d.historial is Array:
		fondos.historial = []
	cantidad = 1
	_redibujar()


func _permiso() -> bool:
	if Red.usuario_id==g.lider:
		return true
	for m in g.miembros:
		if m.id==Red.usuario_id:
			return m.rango=="Oficial" and recurso!="oro"
	return false


func _elegir_recurso(k: String, salida: bool) -> void:
	if pendiente:
		return
	recurso = k
	retirar = salida and _permiso()
	cantidad = 1
	confirmar = false
	fondos.aviso = ""
	_redibujar()


func _saldo_de(k: String, comun: bool) -> int:
	if k=="oro":
		return int(fondos.oro if comun else fondos.personal)
	return int((fondos.materiales if comun else fondos.bolsa).get(k,0))


func _maximo() -> int:
	var limite := (999999999 if recurso=="oro" else 9999)-_saldo_de(recurso,true)
	if retirar:
		limite = 999999999 if recurso=="oro" else int(fondos.pila)-_saldo_de(recurso,false)
	return maxi(0,mini(_saldo_de(recurso,retirar),limite))


func _ajustar_cantidad(n: int) -> void:
	cantidad = clampi(n,1,maxi(1,_maximo()))
	confirmar = false
	fondos.aviso = ""
	_redibujar()


func _mover() -> void:
	if pendiente or cantidad>_maximo() or (retirar and not _permiso()):
		return
	if not confirmar and is_instance_valid(_cantidad_edit):
		var valor := _cantidad_edit.text
		if not valor.is_valid_int() or int(valor)<1 or int(valor)>_maximo():
			fondos.aviso = "Elige una cantidad entre 1 y %d." % _maximo()
			fondos.ok = false
			_redibujar()
			return
		cantidad = int(valor)
	if confirmar:
		pendiente = true
		Red.operar_banco("banco_retirar" if retirar else "banco_depositar",g.nombre,int(fondos.revision),recurso,cantidad)
	confirmar = not confirmar
	_redibujar()


func _nombre(k: String) -> String:
	return "Oro" if k=="oro" else str(Progresion.cosa(k).get("nombre",k))


func _filas_banco(ancho: int, alto: int, scroll: int) -> Control:
	_lista = ScrollContainer.new()
	_lista.position = Vector2(45,353)
	_lista.size = Vector2(ancho,480)
	_lista.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	cuerpo.add_child(_lista)
	var filas := Control.new()
	filas.custom_minimum_size = Vector2(ancho-22,alto)
	_lista.add_child(filas)
	_lista.set_deferred("scroll_vertical",scroll)
	return filas


func _banco(scroll: int) -> void:
	_texto(cuerpo,"Banco del gremio",46,218,487,76,36)
	_boton(cuerpo,"Consejo",1170,226,221,60,_ir.bind("lista"))
	if fondos.is_empty():
		_texto(cuerpo,"Consultando saldos…",49,324,568,55,26,GRIS)
		_boton(cuerpo,"Actualizar",924,226,225,60,_abrir_banco)
		return
	_boton(cuerpo,"Historial",924,226,225,60,_ir.bind("historial"),modo=="historial")
	_boton(cuerpo,"Almacén",689,226,215,60,_ir.bind("banco"),modo=="banco")
	if modo=="historial":
		_historial(scroll)
		return
	_texto(cuerpo,"RECURSO",63,299,330,42,20,GRIS)
	_texto(cuerpo,"PERSONAL",429,299,160,42,20,GRIS,HORIZONTAL_ALIGNMENT_RIGHT)
	_texto(cuerpo,"GREMIO",623,299,143,42,20,GRIS,HORIZONTAL_ALIGNMENT_RIGHT)
	var claves: Array = fondos.bolsa.keys()
	for k in fondos.materiales:
		if not claves.has(k):
			claves.append(k)
	claves.sort()
	claves.push_front("oro")
	var filas := _filas_banco(770,claves.size()*80,scroll)
	for i in claves.size():
		var k: String = claves[i]
		var y := i*80
		var b := _boton(filas,"",0,y,746,72,_elegir_recurso.bind(k,retirar))
		b.add_theme_stylebox_override("normal",_estilo("213c54" if k==recurso else "13263e","e9b761" if k==recurso else "263f56",10))
		var tinta := ORO if k=="oro" else Color(str(Progresion.cosa(k).get("color","#7cddbc")))
		_caja(b,18,22,7,28,tinta.to_html(false),tinta.to_html(false),3)
		_texto(b,_nombre(k),43,0,363,72,25,ORO if k=="oro" else MARFIL)
		_texto(b,str(_saldo_de(k,false)),410,0,134,72,25,GRIS,HORIZONTAL_ALIGNMENT_RIGHT)
		_texto(b,str(_saldo_de(k,true)),560,0,161,72,26,MENTA,HORIZONTAL_ALIGNMENT_RIGHT)
	_operacion()


func _operacion() -> void:
	var p := _caja(cuerpo,838,306,557,530,"112338","314960")
	_texto(p,_nombre(recurso),27,14,502,58,31)
	_boton(p,"Depositar",27,86,242,62,_elegir_recurso.bind(recurso,false),not retirar)
	_boton(p,"Retirar",286,86,242,62,_elegir_recurso.bind(recurso,true),retirar).disabled = not _permiso()
	var maximo := _maximo()
	_texto(p,"Cantidad",28,164,205,49,24,GRIS)
	if confirmar or pendiente or maximo==0:
		_texto(p,str(cantidad if maximo>0 else 0),238,158,285,56,35,ORO,HORIZONTAL_ALIGNMENT_RIGHT)
	else:
		_cantidad_edit = LineEdit.new()
		_cantidad_edit.position = Vector2(242,158)
		_cantidad_edit.size = Vector2(286,56)
		_cantidad_edit.alignment = HORIZONTAL_ALIGNMENT_RIGHT
		_cantidad_edit.virtual_keyboard_type = LineEdit.KEYBOARD_TYPE_NUMBER
		_cantidad_edit.max_length = 9
		_cantidad_edit.text = str(cantidad)
		_cantidad_edit.add_theme_stylebox_override("normal",_estilo("091a30","46647f",8))
		_cantidad_edit.add_theme_color_override("font_color",ORO)
		_cantidad_edit.add_theme_font_size_override("font_size",32)
		_cantidad_edit.text_submitted.connect(func(_s: String): _mover())
		p.add_child(_cantidad_edit)
	for i in 5:
		var n: int = [-1,1,10,100,0][i]
		_boton(p,["−1","+1","+10","+100","Máx."][i],27+i*102,222,94,60,_sumar_cantidad.bind(n)).disabled = pendiente or maximo==0
	var aviso := str(fondos.get("aviso",""))
	var mensaje := "Solo el líder puede retirar oro." if recurso=="oro" else "Retiran materiales el líder y los oficiales."
	if aviso!="":
		mensaje = aviso
	if confirmar:
		mensaje = "Saldo del gremio tras confirmar   %d" % (_saldo_de(recurso,true)+(-cantidad if retirar else cantidad))
	if pendiente:
		mensaje = "Guardando movimiento…"
	_texto(p,mensaje,26,295,508,49,21,MENTA if fondos.get("ok",true) else ORO)
	var accion := "Retirar" if retirar else "Depositar"
	if confirmar:
		_boton(p,"Cancelar",27,364,186,72,_ajustar_cantidad.bind(cantidad))
		_boton(p,"Confirmar "+str(cantidad),227,364,301,72,_mover,true)
	else:
		_boton(p,accion if maximo>0 else "Sin saldo o espacio",27,364,501,72,_mover,maximo>0).disabled = pendiente or maximo==0
	_texto(p,"Máximo disponible para esta operación   %d" % maximo,28,453,511,48,20,GRIS)


func _historial(scroll: int) -> void:
	for col in [["FECHA UTC",64],["PERSONAJE",301],["RECURSO",593],["MOVIMIENTO",979],["SALDO",1266]]:
		_texto(cuerpo,col[0],col[1],300,216,42,20,GRIS)
	var filas := _filas_banco(1355,fondos.historial.size()*76,scroll)
	if fondos.historial.is_empty():
		_texto(filas,"Aún no hay movimientos.",20,13,730,60,26,GRIS)
	for i in fondos.historial.size():
		var m: Dictionary = fondos.historial[i]
		var y: int = i*76
		var fecha := Time.get_datetime_string_from_unix_time(int(m.fecha),true).substr(5,11)
		_caja(filas,0,y,1330,68,"13263e","263d54",8)
		_texto(filas,fecha,19,y,218,68,23,GRIS)
		_texto(filas,m.nombre,256,y,276,68,24)
		_texto(filas,_nombre(m.recurso),548,y,369,68,24)
		_texto(filas,"%+d" % int(m.delta),934,y,225,68,26,MENTA if m.delta>0 else ORO)
		_texto(filas,str(int(m.saldo)),1221,y,107,68,23)

func _sumar_cantidad(n: int) -> void:
	var actual := cantidad
	if not confirmar and is_instance_valid(_cantidad_edit):
		actual = int(_cantidad_edit.text)
	_ajustar_cantidad(_maximo() if n==0 else actual+n)

func _cambiar_vista(n: int, detalle: bool) -> void:
	etapa = n
	plaza = detalle
	_redibujar()


func _fortaleza() -> void:
	var clave := str(g.blason).split("-")
	var figura: Array = SIMBOLOS[int(clave[0])-1]
	var tinta: String = TINTAS[int(clave[1])-1]
	var titulo := "Ciudadela lunar" if g.bando=="gatos" else "Bastión de hierro"
	_escudo(cuerpo,32,16,70,int(clave[0]),int(clave[1]))
	_texto(cuerpo,titulo,116,10,392,46,32)
	_texto(cuerpo,"VISTA PREVIA   /   "+str(g.nombre),117,55,395,29,19,ORO)
	for i in 3:
		var n: int = [1,5,10][i]
		_boton(cuerpo,"Nivel "+str(n),526+139*i,22,129,60,_cambiar_vista.bind(n,plaza),etapa==n)
	_boton(cuerpo,"Vista aérea" if plaza else "Ver plaza",962,22,188,60,_cambiar_vista.bind(etapa,not plaza))
	_boton(cuerpo,"Volver al consejo",1165,22,244,60,_ir.bind("lista"))
	var v := preload("res://juego3d/mundo/vista_fortaleza.gd").new()
	v.name = "VistaFortaleza"
	v.position = Vector2(18,101)
	v.size = Vector2(1404,718)
	cuerpo.add_child(v)
	v.preparar(g.bando,etapa,figura,tinta,plaza)
	var nombres := {1:"Campamento",5:"Castillo",10:"Fortaleza imperial"}
	_texto(cuerpo,nombres[etapa],37,822,600,51,25,ORO)
	if g.get("sede",false) and Red.en_mundo and not Red.en_batalla:
		var nivel := int(g.get("nivel",1))
		var real := 10 if nivel>=10 else (5 if nivel>=5 else 1)
		_texto(cuerpo,"Arrastra para girar la cámara",518,824,445,49,22,GRIS)
		_boton(cuerpo,"Entrar a la sede · Nv. %d" % real,1035,822,370,52,_entrar_sede,true)
	else:
		_texto(cuerpo,"Arrastra para girar la cámara",734,824,666,49,22,GRIS,HORIZONTAL_ALIGNMENT_RIGHT)


func _entrar_sede() -> void:
	if Red.en_mundo and not Red.en_batalla and not is_queued_for_deletion():
		Red.enviar_progreso()
		Red.visitar("entrar")
		_cerrar()
