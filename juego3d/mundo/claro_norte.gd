extends "res://juego3d/mundo/espigas.gd"
## Transición hacia el límite norte del bosque. La colisión de la meseta
## sigue en mundo_zonas. Solo se recorta el dibujo en las celdas cubiertas.
const AREA_CLARO:=Rect2i(96,408,39,30)
const VEGA:=Rect2i(96,360,72,48)
const CEREZOS:=Rect2i(135,408,33,6)
const JARDIN:=Rect2i(171,582,60,18)
const VALLE:=Rect2i(72,300,96,60)
const ESTERO:=Rect2i(231,582,81,48)
var alturas_claro:={}

static func alcanza(rect:Rect2i)->bool:
	return rect.intersects(AREA_CLARO) or rect.intersects(VEGA) or rect.intersects(CEREZOS) or rect.intersects(JARDIN) or rect.intersects(VALLE) or rect.intersects(ESTERO)

static func cubre(o:Vector2i)->bool:
	return AREA_CLARO.has_point(o) or VEGA.has_point(o) or CEREZOS.has_point(o) or JARDIN.has_point(o) or VALLE.has_point(o) or ESTERO.has_point(o)


func altura(p:Vector2)->float:
	if alturas_claro.has(p):return alturas_claro[p]
	var unidad:=p/3.0-Vector2.ONE*0.5
	var o:=Vector2i(unidad.floor())
	var f:=unidad-Vector2(o)
	var ruido_largo:=ruido.get_noise_2dv(p*0.47)
	var grano:=ruido.get_noise_2dv(p*1.36)
	var empuje:=0.084*ruido_largo
	# Conservar las terrazas y redondear solo sus cantos.
	var suave:=maxf(1.-smoothstep(348.,360.,p.y),smoothstep(213.,223.,p.x)*smoothstep(580.,585.,p.y))
	var x:=smoothstep(0.378-0.298*suave,0.622+0.298*suave,f.x+empuje)
	var z:=smoothstep(0.378-0.298*suave,0.622+0.298*suave,f.y-0.066*grano)
	var a:=cota(o)
	var b:=cota(o+Vector2i.RIGHT)
	var d:=cota(o+Vector2i.ONE)
	var e:=cota(o+Vector2i.DOWN)
	if p.y>=580.0 or p.y<406.5:
		# El alto de la meseta se mantiene hasta el labio del cantil.
		var maximo:=maxf(maxf(a,b),maxf(d,e))
		var factor:=1.0-smoothstep(404.0,406.5,p.y) if p.y<408.0 else 1.0
		if a<4 and (p.x<231. or agua[o]):a=lerpf(a,maximo,factor)
		if b<4 and (p.x<231. or agua[o+Vector2i.RIGHT]):b=lerpf(b,maximo,factor)
		if d<4 and (p.x<231. or agua[o+Vector2i.ONE]):d=lerpf(d,maximo,factor)
		if e<4 and (p.x<231. or agua[o+Vector2i.DOWN]):e=lerpf(e,maximo,factor)
	var h:=lerpf(lerpf(a,b,x),lerpf(e,d,x),z)
	var peso:=smoothstep(0.0,0.6,minf(f.x,1-f.x)+minf(f.y,1-f.y))
	h+=peso*(ruido_largo*0.116+grano*0.053)
	# La costura con la ladera toma su altura exacta en el borde común.
	if p.y>436.8 and p.y<500.0:h=lerpf(h,super.altura(p),smoothstep(436.8,438.0,p.y))
	alturas_claro[p]=h
	return h

func tinte(p:Vector2,h:float,normal:Vector3)->Color:
	var base:=super.tinte(p,h,normal)
	var pasto:=smoothstep(0.64,0.95,normal.y)
	var altozano:=smoothstep(211.,221.,p.x)*smoothstep(580.,585.,p.y)
	pasto=lerpf(pasto,smoothstep(0.47,0.811,normal.y+0.136*ruido.get_noise_2dv(p*0.31)),altozano)
	var ruido_fino:=ruido.get_noise_2dv(p*1.35)
	var verde:=Color("39745b").lerp(Color("adc94e"),clampf(0.51+0.69*ruido.get_noise_2dv(p*0.237)+0.29*ruido_fino,0,1))
	var tierra:=Color("776150").lerp(Color("bd986c"),0.5+0.47*ruido_fino)
	var arena:=1.0-smoothstep(99.02,102.28,p.x+ruido_largo_costa(p))
	if p.y>580.0:
		verde=verde.lerp(Color("689f51"),0.23)
		verde=verde.lerp(Color("bbbc64"),altozano*0.49*smoothstep(-0.03,0.57,ruido.get_noise_2dv(p*0.154)))
		var arena_clara:=smoothstep(233.,261.,p.x)*(1.-smoothstep(5.2,9.14,h+0.54*ruido_fino))
		var piedra:=Color("846857").lerp(Color("cfb685"),0.49+ruido_fino*0.53)
		var brillo:=Color("d7b97c").lerp(Color("efdba1"),0.48+ruido_fino*0.66)
		return tierra.lerp(verde,pasto).lerp(piedra.lerp(brillo,pasto),arena_clara)
	var dorado:=smoothstep(-0.19,0.49,ruido.get_noise_2dv(p*0.14)+0.25*ruido_fino)
	var mezcla:=1.0-smoothstep(398.4,408.0,p.y)
	verde=verde.lerp(Color("cfbd56"),mezcla*(0.06+0.54*dorado))
	arena*=1.0-mezcla
	var color:=tierra.lerp(verde,pasto)
	color=color.lerp(Color("dfc17d").lerp(Color("f2d79c"),0.5+ruido_fino*0.45),arena*pasto)
	return color.lerp(base,smoothstep(435.0,438.0,p.y))

func ruido_largo_costa(p:Vector2)->float:
	return ruido.get_noise_2dv(p*0.31)*1.66+1.42*sin(0.49*p.y)

func pradera(celda:Vector2i)->void:
	rng.seed=hash(Vector3i(celda.x,27199,celda.y))
	var o:=Vector2(celda*3)
	var tono:=Color("ffb354") if ruido.get_noise_2dv(o*0.092)>0.06 else Color("9b88ed")
	for i in 37:
		var p:=o+Vector2(rng.randf_range(0.12,2.88),rng.randf_range(0.12,2.88))
		var suave:=normal_en(p).y
		var humedad:=ruido.get_noise_2dv(p*0.48)
		var costa:=p.x+ruido_largo_costa(p)<100.8
		var sombra:=sombra_copa(p)
		if suave<0.70 or costa:
			if i<5:
				var r:=rng.randf_range(0.038,0.11) if costa else rng.randf_range(0.15,0.37)
				incrustar(apoyo(p,-0.026),Vector3(r*1.33,r*0.64,r),Color("796358").lerp(Color("c0aa81"),rng.randf()),not costa and humedad>0.19)
				viento.resize(v.size())
			continue
		if sombra>0.15 and i<4 and humedad> -0.3:
			helecho(apoyo(p,-0.025),rng.randf_range(0.33,0.61))
		elif humedad>0.11 and i<4:
			for j in 4:
				var q:=p+Vector2.RIGHT.rotated(2.4*j)*0.057*j
				campanula(apoyo(q,-0.025),rng.randf_range(0.23,0.47),tono if j%3 else Color("fff6df"))
		elif humedad>rng.randf_range(-0.92,0.19):
			var q:=apoyo(p,-0.029)
			var k:=v.size()
			vegetacion(q,rng.randf_range(0.54,1.25))
			for j in range(k,v.size()):viento.append(Vector2(maxf(0,v[j].y-q.y),1))

func cultivar(padre:Node3D,pisos:Dictionary,pasto:Dictionary,grupos:Array,m)->void:
	mundo=m
	for c in pisos:
		var o:Vector2i=c*3
		if not cubre(o) or m.clase_en(o+Vector2i.ONE)!=0:continue
		celdas[c]=true
		pasto.erase(c)
		var inicio:=v.size()
		var origen:=Vector2(o)
		for j in N+1:
			for i in N+1:
				var p:=origen+Vector2(i,j)*PASO
				var h:=altura(p)
				var nor:=normal_en(p)
				var k:=v.size()
				var color:=tinte(p,h,nor)
				var sombra:=sombra_copa(p)*0.88
				punto(Vector3(p.x,h,p.y),nor,color.lerp(color*Color(0.42,0.57,0.68),sombra))
				if i>0 and j>0:
					tri(k-N-2,k-N-1,k)
					tri(k-N-2,k,k-1)
		for dir in [Vector2i.UP,Vector2i.LEFT,Vector2i.RIGHT,Vector2i.DOWN]:
			var otro:Vector2i=c+dir
			cota(otro)
			if (cubre(otro*3) or ZONA.has_point(otro*3)) and not agua[otro]:continue
			var k:=inicio+(N if dir.x>0 else 0)+(N*(N+1) if dir.y>0 else 0)
			var paso:=N+1 if dir.x!=0 else 1
			for j in N:ribete(v[k+j*paso],v[k+(j+1)*paso],Vector3(dir.x,0,dir.y))
	if celdas.is_empty():return
	for c in celdas:
		var arbol:Vector2i=c*3+Vector2i.ONE
		if not mundo._arboles.has(arbol):continue
		var centro:=Vector2(arbol)+Vector2(0.5,0.5)
		var a:=arbol.x*0.57+arbol.y*0.31
		raices(centro,centro+Vector2.RIGHT.rotated(a)*1.04)
		raices(centro,centro-Vector2.RIGHT.rotated(a)*1.02)
	viento.resize(v.size())
	fino=true
	var intermedio:=lejos.duplicate()
	for c in celdas:
		var inicio:=idx.size()
		if ESTERO.has_point(c*3) and cota(c)<9.0:playa(c)
		elif AREA_CLARO.has_point(c*3):pradera(c)
		else:espigar(c)
		# Las plantas se descartan por grupos completos, jamás por triángulo.
		if posmod(hash(c),3)!=2:intermedio.append_array(idx.slice(inicio))
	for i in range(grupos.size()-1,-1,-1):
		var q:Vector3=grupos[i][1]
		if grupos[i][4]:continue
		var nuevo:bool=contiene(floori(q.x),floori(q.z)) and grupos[i][0] in [0,6,7,8,9,11]
		if nuevo or (grupos[i][0] in [0,6,7] and Rect2(96,408,39,33).has_point(Vector2(q.x,q.z))):
			mata(grupos[i])
			grupos.remove_at(i)
	var datos:=[]
	datos.resize(Mesh.ARRAY_MAX)
	datos[Mesh.ARRAY_VERTEX]=v
	datos[Mesh.ARRAY_NORMAL]=n
	datos[Mesh.ARRAY_COLOR]=col
	datos[Mesh.ARRAY_TEX_UV]=viento
	datos[Mesh.ARRAY_INDEX]=idx
	var malla:=ArrayMesh.new()
	var niveles:={}
	if lejos.size()<intermedio.size() and intermedio.size()<idx.size():niveles[0.015]=intermedio
	if lejos.size()<idx.size():niveles[0.035]=lejos
	malla.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,datos,[],niveles)
	if material==null:
		material=ShaderMaterial.new()
		material.shader=preload("res://juego3d/mundo/ladera.gdshader")
		preload("res://juego3d/mundo/viento_miraluna.gd").registrar(material)
		material.set_shader_parameter("grano",preload("res://juego3d/materiales/grano_ladera.png"))
	var obj:=MeshInstance3D.new()
	var primero:Vector2i=celdas.keys()[0]*3
	var es_claro:=AREA_CLARO.intersects(Rect2i(Vector2i(primero.x/24,primero.y/24)*24,Vector2i(24,24)))
	obj.name="ClaroNorte" if es_claro else ("JardinSur" if primero.y>=580 else "VegaNorte")
	if primero.y<360:obj.name="ValleNorte"
	elif primero.x>=240 or primero.y>=600:obj.name="LaderaEste"
	obj.mesh=malla
	obj.material_override=material
	obj.extra_cull_margin=0.26
	padre.add_child(obj)

# Mantener el origen, la especie y el tamaño dados por Distribución.
func mata(item:Array)->void:
	var origen:Vector3=item[1]
	var radio:float=item[2]
	var centro:=Vector2(origen.x,origen.z)
	rng.seed=hash(Vector3i(roundi(centro.x*100),27488,roundi(centro.y*100)))
	if item[0]<6:
		incrustar(apoyo(centro,-0.027),Vector3(0.87,0.47,0.67)*radio,Color("806b60"),true)
		viento.resize(v.size())
		return
	for i in 38:
		var dir:=Vector2.RIGHT.rotated(i*2.4)
		var r:=sqrt(rng.randf())
		var q:=apoyo(centro+dir*0.54*r*radio,-0.054)
		var tallo:=Vector3(dir.x*0.21,0.85-0.42*r,dir.y*0.21)*radio*rng.randf_range(0.78,1.17)
		var oscuro:=Color("135040").lerp(Color("41754b"),rng.randf())
		brote(q,q+tallo,0.066*radio,oscuro,q.y)
		for j in 6:
			var lado:=Vector3.RIGHT.rotated(Vector3.UP,j*2.4+i*1.9)
			var inicio:=q+tallo*(0.46+0.09*j)
			var tono:=oscuro.lerp(Color("a9c953"),0.08*j+rng.randf_range(0.02,0.32))
			var d:=(lado*0.26+Vector3.UP*(0.055+0.025*j))*radio
			brote(inicio,inicio+d,0.092*radio,tono,q.y)
		if item[0]==7 and i%3==0:
			var cima:=q+tallo
			bulto(cima,Vector3.ONE*0.071*radio,Color("ee5e65"),false)
			viento.resize(v.size())
