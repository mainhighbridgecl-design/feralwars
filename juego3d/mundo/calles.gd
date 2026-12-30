extends RefCounted
## Paños de tres metros con juntas oscuras y cantos tallados.
var v:=PackedVector3Array()
var n:=PackedVector3Array()
var color:=PackedColorArray()
var caras:=PackedInt32Array()
var lejos:=PackedInt32Array()
var rng:=RandomNumberGenerator.new()

func punto(pos:Vector3,tono:Color,normal:=Vector3.UP) -> void:
	v.append(pos)
	n.append(normal)
	color.append(tono)

func piedra(x:float,z:float,w:float,d:float) -> void:
	var a:=w*0.5-0.005
	var b:=d*0.5-0.005
	var h:=rng.randf_range(0.018,0.025)
	var brillo:=rng.randf_range(0.8,1.0)
	var matiz:=rng.randf_range(-0.036,0.036)
	var tono:=Color(brillo+matiz,brillo,brillo-matiz)
	var k:=v.size()
	for p in [Vector2(-a+0.036,-b),Vector2(a-0.043,-b),Vector2(a,-b+0.038),Vector2(a,b-0.043),Vector2(a-0.04,b),Vector2(-a+0.035,b),Vector2(-a,b-0.032),Vector2(-a,-b+0.046)]:
		var u:Vector2=p+Vector2(rng.randf_range(-0.004,0.004),rng.randf_range(-0.004,0.004))
		var normal:=Vector3(u.x/a,0,u.y/b).normalized()
		punto(Vector3(x+u.x,0.003,z+u.y),tono.darkened(0.25),(normal*0.69+Vector3.UP).normalized())
		punto(Vector3(x+u.x,h,z+u.y)-normal*0.021,tono)
	for j in 8:
		var i:=k+2*j
		var sig:=k+2*((j+1)%8)
		caras.append_array(PackedInt32Array([i,sig,sig+1,i,sig+1,i+1]))
		if j>0 and j<7:
			caras.append_array(PackedInt32Array([k+1,i+1,sig+1]))
	lejos.append_array(PackedInt32Array([k+1,k+5,k+9,k+1,k+9,k+13]))

func crear(tipo:int) -> ArrayMesh:
	rng.seed=381+tipo
	for p in [Vector3(-1.5,0.002,-1.5),Vector3(1.5,0.002,-1.5),Vector3(1.5,0.002,1.5),Vector3(-1.5,0.002,1.5)]:
		punto(p,Color("898081"))
	caras.append_array(PackedInt32Array([0,1,2,0,2,3]))
	lejos.append_array(caras)
	for j in 8:
		var a:=-1.5
		var impar:=j%2
		for i in range(5+impar):
			var b:=1.5 if i==4+impar else -1.5+0.6*(i+1-0.5*impar)+rng.randf_range(-0.09,0.09)
			piedra((a+b)*0.5,-1.5+(j+0.5)*0.375,b-a,0.375)
			a=b
	var datos:=[]
	datos.resize(Mesh.ARRAY_MAX)
	datos[Mesh.ARRAY_VERTEX]=v
	datos[Mesh.ARRAY_NORMAL]=n
	datos[Mesh.ARRAY_COLOR]=color
	datos[Mesh.ARRAY_INDEX]=caras
	var m:=ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,datos,[],{0.021:lejos})
	return m

static func pavimentar(c,p:Dictionary) -> void:
	c._marco3(0,0,0)
	for j in p.filas.size():
		var fila:String=p.filas[j]
		for i in fila.length():
			var t:=fila[i]
			if t not in ["l","c","z","T","1","2"]:
				continue
			var x:float=p.x0+i*3+1.5
			var z:float=p.z0+j*3+1.5
			# El paseo del canal ya tiene losas propias y pétalos.
			if c.felina and x>9 and x<42 and (is_equal_approx(z,27.5) or is_equal_approx(z,39.5)):
				continue
			var y:float=c.ALZA.get(t,0)
			var tono:=Color(str(p.suelos[t][0])).lerp(Color("eacdb5"),0.21)
			var variante:=posmod(hash(Vector2i(i,j)),4)
			c._forma("adoquin"+str(variante),x,y,z,1,1,1,tono.to_html(false))

static func jardineras(c,p:Dictionary) -> void:
	if p.t!="casa":
		return
	var rng_local:=RandomNumberGenerator.new()
	rng_local.seed=hash(Vector2i(roundi(p.p[0]*10),roundi(p.p[2]*10)))
	var gama:=["ff8e87","fff0bb","dc8ccb","ffba51"]
	var flor:String=gama[rng_local.randi_range(0,3)]
	for lado in [-1,1]:
		var x:float=lado*1.6
		c._forma("fachada",x,0.852,3.28,1.065,0.235,0.38,"91523e")
		c._forma("fachada",x,0.954,3.28,1.12,0.074,0.41,"c67a50")
		c._forma("mortero",x,0.995,3.28,1.01,0.025,0.318,"442e31")
		for s in [-1,1]:
			c._forma("mortero",x+s*0.36,0.819,3.29,0.066,0.23,0.395,"4a3640")
		for k in 7:
			var dx:=x+(k-3)*0.15
			var z:=3.29+rng_local.randf_range(-0.079,0.079)
			var y:=rng_local.randf_range(1.115,1.205)
			c._forma("petalo",dx,1.04,z,0.26,0.145,0.28,"397350" if k%2 else "5b9846",false,k*1.3)
			for signo in [-1,1]:
				var angulo:float=signo*(0.5+0.31*(k%3))
				var longitud:=0.24+0.04*(k%3)
				var giro:=Basis(Vector3.UP,angulo)*Basis(Vector3.RIGHT,0.61)
				var posicion:=Vector3(dx,1.06,3.385)+giro.z*longitud*0.42
				var tr:=Transform3D(giro.scaled_local(Vector3(0.11,0.047,longitud)),posicion)
				var hoja:=Color("448359") if signo<0 else Color("7eab4c")
				c._extra["petalo|0"].append([c._origen*tr,hoja])
			if k%3==0:
				for j in 3:
					var giro:=Basis(Vector3.FORWARD,0.69 if j%2 else -0.69)
					var posicion:=Vector3(dx+0.032*(j%2),0.992-0.061*j,3.514)
					var tr:=Transform3D(giro.scaled_local(Vector3(0.076,0.145,0.04)),posicion)
					c._extra["petalo|0"].append([c._origen*tr,Color("598d49")])
			for a in 4:
				var ang:=a*PI*0.5+k
				c._forma("petalo",dx+cos(ang)*0.049,y+sin(ang)*0.049,z+0.078,0.102,0.098,0.082,flor if k%3 else "fff3cf")
			c._forma("petalo",dx,y,z+0.117,0.061,0.061,0.057,"ffb333")
