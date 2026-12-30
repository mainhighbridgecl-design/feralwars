extends RefCounted
## Parterres de Miraluna. Cuatro mallas compartidas con dos niveles de detalle.
var rng := RandomNumberGenerator.new()
var v := PackedVector3Array()
var n := PackedVector3Array()
var tonos := PackedColorArray()
var uv := PackedVector2Array()
var idx := PackedInt32Array()
var lejos := PackedInt32Array()

func punto(p:Vector3,c:Color,flex:=0.0,normal:=Vector3.UP) -> void:
	v.append(p)
	n.append(normal)
	tonos.append(c)
	uv.append(Vector2(flex,0))

func cara(a:int,b:int,c:int,visible:bool) -> void:
	idx.append_array(PackedInt32Array([a,b,c]))
	if visible:
		lejos.append_array(PackedInt32Array([a,b,c]))

func dir(a:float) -> Vector3:
	return Vector3(cos(a),0,sin(a))

func flor(p:Vector3,h:float,tinte:Color) -> void:
	var centro := p+Vector3.UP*h
	var k := v.size()
	punto(p-Vector3.RIGHT*0.009,Color("37694a"))
	punto(p+Vector3.RIGHT*0.009,Color("37694a"))
	punto(centro,Color("85ac51"),0.9)
	cara(k,k+1,k+2,false)
	for j in 5:
		var eje := dir(j*TAU/5)
		var ancho := eje.cross(Vector3.UP)*0.024
		var punta := centro+eje*0.046+Vector3.UP*0.021
		k=v.size()
		punto(centro,Color("ffb63c"),0.9)
		punto(punta-ancho,tinte,0.9)
		punto(punta+eje*0.022,tinte,0.9)
		punto(punta+ancho,tinte,0.9)
		cara(k,k+1,k+2,false)
		cara(k,k+2,k+3,false)

func crear(tipo:int,silvestre:=false) -> ArrayMesh:
	rng.seed=7823+tipo*179
	# Una base de color continuo suaviza las manchas sin costuras entre celdas.
	for j in (0 if silvestre else 13):
		for i in 13:
			var p := Vector3(i*0.25-1.5,0.006,j*0.25-1.5)
			var f := sin(p.x*3.2+tipo)*cos(p.z*3.6)+rng.randf_range(-0.35,0.35)
			var color := Color("397655").lerp(Color("92b553"),0.48+0.32*f)
			if i==0 or j==0 or i==12 or j==12:
				color=Color("619447")
			punto(p,color)
			if i>0 and j>0:
				var k := v.size()-1
				cara(k-14,k-13,k,true)
				cara(k-14,k,k-1,true)
	for i in (36 if silvestre else 232):
		var p := Vector3(rng.randf_range(-1.46,1.46),0.002,rng.randf_range(-1.46,1.46))
		var vigor := 0.5+0.5*sin(p.x*3.2+tipo)*cos(p.z*3.6)
		var tam := rng.randf_range(0.10,0.24)*(0.72+vigor*0.85)
		var tono := Color("78b95c").lerp(Color("d3d967"),vigor*rng.randf())
		var giro := rng.randf()*TAU
		for j in (4 if silvestre else 6):
			var eje := dir(giro+j*2.4)
			var base := p+eje*rng.randf_range(0.012,0.092)
			var ancho := eje.cross(Vector3.UP)*rng.randf_range(0.015,0.034)
			var h := tam*rng.randf_range(0.58,1.25)
			var medio := base+(Vector3.UP*0.61+eje*0.19)*h
			var punta := base+(Vector3.UP+eje*rng.randf_range(0.48,0.96))*h
			var k := v.size()
			var normal := (Vector3.UP+eje*0.55).normalized()
			var raiz := Color("285a40")
			var verde := raiz.lerp(tono,0.65)
			punto(base-ancho,raiz)
			punto(base+ancho,raiz)
			punto(medio-ancho*0.65,verde,h,normal)
			punto(medio+ancho*0.65,verde,h,normal)
			punto(punta,tono,h*4,normal)
			cara(k,k+1,k+2,false)
			cara(k+1,k+3,k+2,false)
			cara(k+2,k+3,k+4,false)
			if j%2==0:
				lejos.append_array(PackedInt32Array([k,k+1,k+4]))
		if (i%49==0 and not silvestre) or (silvestre and i==7 and tipo!=0):
			var floracion := Color("fff6dc") if i%2 else Color("ffdc73")
			if silvestre:floracion=[Color.WHITE,Color("ffe38d"),Color("ffb1ad"),Color("eee4ff")][tipo]
			for j in 3:
				flor(p+dir(giro+j*2.1)*0.105,tam+rng.randf_range(0.045,0.123),floracion)
	return finalizar()

# Una vara curva con dos filas de hojas y bayas agrupadas en su extremo.
# Las dos mitades de cada hoja se separan a partir del nervio levantado.
func zarza() -> ArrayMesh:
	rng.seed=335526
	var arriba:=Vector3.UP
	for i in 12:
		var angulo:=i*2.39996
		var lado:=dir(angulo)
		var frente:=lado.cross(arriba)
		var h:=rng.randf_range(0.49,0.68) if i<8 else rng.randf_range(0.74,0.88)
		var radio:=rng.randf_range(0.41,0.54) if i<8 else rng.randf_range(0.13,0.26)
		var raiz:=lado*0.08
		var tono:=Color("245344").lerp(Color("517d39"),rng.randf())
		for j in 8:
			var t:=j/7.0
			var rama:=raiz+lado*radio*t*t+arriba*h*(1.61*t-0.61*t*t)
			var k:=v.size()
			var borde:=frente*(0.018-0.009*t)
			punto(rama-borde,Color("544530"),t*0.59)
			punto(rama+borde,Color("6b603a"),t*0.59)
			if j>0:
				cara(k-2,k-1,k,true)
				cara(k,k-1,k+1,true)
			if j<2:continue
			for signo in [-1,1]:
				var eje:=dir(angulo+float(signo)*rng.randf_range(0.52,1.51))
				var ancho:=eje.cross(arriba)*rng.randf_range(0.057,0.096)
				var punta:=rama+eje*rng.randf_range(0.16,0.27)+arriba*rng.randf_range(-0.086,0.134)
				var centro:=rama.lerp(punta,0.48)+arriba*0.052
				var tinta:=tono.lerp(Color("a5bd57"),t*t*rng.randf_range(.14,.82))
				var normal:=(arriba+0.46*eje).normalized()
				var mostrar:=j%2==0 or j==7
				k=v.size()
				punto(rama,tono,t*0.59,normal)
				punto(centro-ancho,tinta,t*0.59+.14,(normal-ancho*5).normalized())
				punto(centro+arriba*.031,tinta.lightened(.16),t*.59+.14,normal)
				punto(centro+ancho,tinta,t*0.59+.14,(normal+ancho*5).normalized())
				punto(punta,tinta.lightened(.07),t*.59+.23,normal)
				cara(k,k+1,k+2,mostrar)
				cara(k,k+2,k+3,mostrar)
				cara(k+2,k+1,k+4,mostrar)
				cara(k+2,k+4,k+3,mostrar)
			if j==7 and i%3!=1:
				for u in 3:
					var q:=rama+dir(u*TAU/3.)*0.046+arriba*(.064+.019*u)
					var baya:=Color("ac2948").lerp(Color("ff7250"),rng.randf())
					k=v.size()
					punto(q+arriba*.054,baya.lightened(.29),.59)
					punto(q-arriba*.052,baya.darkened(.34),.59,Vector3.DOWN)
					for f in 6:
						var eje:=dir(TAU*f/6.)
						punto(q+eje*.051,baya,.59,eje)
					for f in 6:
						cara(k,k+f+2,k+(f+1)%6+2,true)
						cara(k+1,k+(f+1)%6+2,k+f+2,true)
	return finalizar()

func finalizar()->ArrayMesh:
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX]=v
	a[Mesh.ARRAY_NORMAL]=n
	a[Mesh.ARRAY_COLOR]=tonos
	a[Mesh.ARRAY_TEX_UV]=uv
	a[Mesh.ARRAY_INDEX]=idx
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a,[],{0.052:lejos})
	return m

static func sembrar(ciudad,plano:Dictionary) -> void:
	var mat := ShaderMaterial.new()
	mat.shader=preload("res://juego3d/mundo/pradera.gdshader")
	preload("res://juego3d/mundo/viento_miraluna.gd").registrar(mat)
	var banco := {}
	var lotes := {}
	for j in plano.filas.size():
		var fila:String=plano.filas[j]
		for i in fila.length():
			if fila[i]!="p" and fila[i]!="j":
				continue
			var pos := Vector3(plano.x0+i*3+1.5,float(ciudad.ALZA.get(fila[i],0)),plano.z0+j*3+1.5)
			var semilla := hash(Vector2i(i,j))
			var tipo := semilla%4
			var clave := Vector3i(floori(pos.x/24),tipo,floori(pos.z/24))
			if not lotes.has(clave):
				lotes[clave]=[]
			lotes[clave].append(Transform3D(Basis(Vector3.UP,((semilla>>3)%4)*PI/2),pos))
	for clave in lotes:
		if not banco.has(clave.y):
			banco[clave.y]=new().crear(clave.y)
		var centro := Vector3(clave.x*24+12,0,clave.z*24+12)
		var mm := MultiMesh.new()
		mm.transform_format=MultiMesh.TRANSFORM_3D
		mm.mesh=banco[clave.y]
		mm.instance_count=lotes[clave].size()
		for i in mm.instance_count:
			var t:Transform3D=lotes[clave][i]
			t.origin-=centro
			mm.set_instance_transform(i,t)
		var lote := MultiMeshInstance3D.new()
		lote.name="PastoMiraluna"
		lote.multimesh=mm
		lote.position=centro
		lote.material_override=mat
		lote.extra_cull_margin=0.13
		lote.visibility_range_end=53.0
		lote.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		ciudad.add_child(lote)

# El suelo queda a cargo del terreno. Cuatro variantes de hierba comparten
# geometría entre todos los sectores. Solo el tono y la escala cambian por celda.
static var silvestres:={}
static var material_mundo:ShaderMaterial

static func poblar(padre,manchas:Dictionary)->Array:
	var lotes:=[]
	for variante in manchas:
		var lista:Array=manchas[variante]
		if lista.is_empty():continue
		if material_mundo==null:
			material_mundo=ShaderMaterial.new()
			material_mundo.shader=preload("res://juego3d/mundo/pradera.gdshader")
			preload("res://juego3d/mundo/viento_miraluna.gd").registrar(material_mundo)
		if not silvestres.has(variante):
			if variante>=5:
				silvestres[variante]=preload("res://juego3d/mundo/flora_baja.gd").new().nueva(variante)
			else:
				silvestres[variante]=new().zarza() if variante==4 else new().crear(variante,true)
		var mm:=MultiMesh.new()
		mm.transform_format=MultiMesh.TRANSFORM_3D
		mm.use_colors=true
		mm.mesh=silvestres[variante]
		mm.instance_count=lista.size()
		for i in lista.size():
			mm.set_instance_transform(i,lista[i][0])
			mm.set_instance_color(i,lista[i][1])
		var obj:=MultiMeshInstance3D.new()
		obj.name=("FloraBaja" if variante>=5 else "PradoMundo")+str(variante)
		if variante>=5:obj.set_meta("flora36",variante)
		obj.multimesh=mm
		obj.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		obj.extra_cull_margin=0.18
		obj.material_override=material_mundo
		padre.add_child(obj)
		lotes.append(obj)
	return lotes
