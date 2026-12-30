extends RefCounted
## Desembarco occidental. Coordenadas del terreno, en la misma malla que la senda.
var s
var rng:=RandomNumberGenerator.new()
const PALETA:=["c3afa0","b4a095","cbb6a1","a89994","b3a9a1","d0bdab","b6a395"]
const MURO:=["837779","918683","9d9084","8c8081","a69889"]

static func ancho(z:float)->float:
	return 1.32+0.97*smoothstep(495.5,499.3,z)

static func borde(p:Vector2,d:float)->float:
	if p.x<129 or p.y<489 or p.y>=504:return 0.0
	var fondo:=1.0-smoothstep(ancho(p.y)-0.32,ancho(p.y)+0.45,d)
	var ala:=smoothstep(133.58,134.74,p.x)*smoothstep(494.4,495.8,p.y)
	return maxf(ala,fondo)*smoothstep(489.5,495.4,p.y)

func losa(x:float,z:float,w:float,d:float,y:float,h:float,c:Color)->void:
	var a:=w*0.5
	var b:=d*0.5
	var r:=minf(a,b)*rng.randf_range(0.15,0.36)
	var k:int=s.v.size()
	var bisel:=minf(0.027,h*0.55)
	for q in [Vector2(-a+r,-b),Vector2(a-r,-b),Vector2(a,-b+r),Vector2(a,b-r),Vector2(a-r,b),Vector2(-a+r,b),Vector2(-a,b-r),Vector2(-a,-b+r)]:
		var u:Vector2=q+Vector2(rng.randf_range(-0.006,0.006),rng.randf_range(-0.006,0.006))
		var n:=Vector3(u.x/a,0,u.y/b).normalized()
		var p:=Vector3(x+u.x,y,z+u.y)
		s.punto(p,n,c.darkened(0.42))
		s.punto(p+Vector3.UP*(h-bisel),n+Vector3.UP*0.23,c.darkened(0.17))
		s.punto(p+Vector3.UP*h-n*bisel,Vector3.UP+n*0.13,c.lightened(rng.randf_range(0,0.055)))
	for i in 8:
		var j:=k+i*3
		var l:=k+((i+1)%8)*3
		for m in 2:
			s.tri(j+m,l+m,l+m+1)
			s.tri(j+m,l+m+1,j+m+1)
		if i>0 and i<7:s.tri(k+2,j+2,l+2)

# Recortar cada celda por las mediatrices de sus vecinas evita solapes.
func recortar(pol:PackedVector2Array,origen:Vector2,eje:Vector2)->PackedVector2Array:
	var resultado:=PackedVector2Array()
	if pol.is_empty():return resultado
	var a:=pol[-1]
	var da:=(a-origen).dot(eje)
	for b in pol:
		var db:float=(b-origen).dot(eje)
		if (da>0)!=(db>0):
			resultado.append(a.lerp(b,da/(da-db)))
		if db<=0:resultado.append(b)
		a=b
		da=db
	return resultado

func adoquin(pol:PackedVector2Array,f:float,umbral:=false)->void:
	if pol.size()<3:return
	var centro:=Vector2.ZERO
	for p in pol:centro+=p
	centro/=pol.size()
	var contorno:=PackedVector2Array()
	var escala:=rng.randf_range(0.94,0.979)*lerpf(0.65,1.0,smoothstep(0.1,0.77,f))
	var c:=Color(PALETA[rng.randi_range(0,6)]).darkened(rng.randf_range(0,0.14))
	if umbral:c=c.lerp(Color("c5986e"),0.44)
	if f<0.7:c=c.lerp(Color("a58765"),0.3)
	# Cortes asimétricos y pequeñas mellas en los cantos largos.
	for i in pol.size():
		var a:=pol[i]
		var b:=pol[(i+1)%pol.size()]
		if a.distance_to(b)<0.024:continue
		contorno.append(a.lerp(b,rng.randf_range(0.055,0.24)))
		if a.distance_to(b)>0.22:
			var t:=rng.randf_range(0.38,0.62)
			var mella:=rng.randf()<0.18
			if mella:contorno.append(a.lerp(b,t-0.12))
			contorno.append(a.lerp(b,t).lerp(centro,rng.randf_range(0.08,0.21) if mella else rng.randf_range(0.0,0.034)))
			if mella:contorno.append(a.lerp(b,t+0.13))
		contorno.append(a.lerp(b,rng.randf_range(0.75,0.94)))
	if contorno.size()<3:return
	var h:=rng.randf_range(15.042,15.058)
	var pendiente:=Vector2(rng.randf_range(-0.011,0.011),rng.randf_range(-0.011,0.011))
	var cima:=Vector3(centro.x,h,centro.y)
	var normal:=Vector3(-pendiente.x,1,-pendiente.y).normalized()
	var k:int=s.v.size()
	s.punto(cima,normal,c.lightened(0.041))
	var tapa:=PackedVector3Array()
	var musgo:=rng.randf()<0.28
	for p in contorno:
		var r:Vector2=(p-centro)*escala
		var lateral:=Vector3(r.x,0,r.y).normalized()
		var pie:=Vector3(centro.x+r.x,15.008,centro.y+r.y)
		var u:=r*maxf(0.72,1.0-rng.randf_range(0.011,0.033)/maxf(r.length(),0.01))
		var q:=cima+Vector3(u.x,u.dot(pendiente),u.y)
		var arista:=c.darkened(rng.randf_range(0.12,0.33))
		if musgo and sin(p.x*12+p.y*6)>0:arista=arista.lerp(Color("68753e"),0.67)
		s.punto(pie,lateral,arista.darkened(0.23))
		s.punto(Vector3(pie.x,q.y-rng.randf_range(0.012,0.022),pie.z),lateral+Vector3.UP*0.46,arista)
		s.punto(q,normal+lateral*0.17,c.darkened(rng.randf_range(0,0.075)))
		tapa.append(q)
	for i in tapa.size():
		var j:=k+1+3*i
		var l:=k+1+3*((i+1)%tapa.size())
		for m in 2:
			s.tri(j+m,l+m,l+m+1)
			s.tri(j+m,l+m+1,j+m+1)
		s.tri(k,j+2,l+2)
	# Picaduras en el plano de la piedra y grietas finas que se estrechan.
	s.fino=true
	for i in rng.randi_range(3,10):
		var a:=rng.randi_range(0,tapa.size()-1)
		var q:=cima.lerp(tapa[a],rng.randf_range(0.25,0.75))+normal*0.0012
		var tono:=c.darkened(rng.randf_range(0.09,0.24)) if i%3 else c.lightened(0.14)
		var r:=minf(0.027,tapa[a].distance_to(cima)*0.12)*rng.randf_range(0.28,1.0)
		var ini:int=s.v.size()
		for j in 5:
			var t:=TAU*j/5
			var u:=Vector2(cos(t),sin(t)*0.68)*r*rng.randf_range(0.64,1.09)
			s.punto(q+Vector3(u.x,u.dot(pendiente),u.y),normal,tono)
			if j>1:s.tri(ini,ini+j-1,ini+j)
	if rng.randf()<0.21:
		var a:=tapa[rng.randi_range(0,tapa.size()-1)]
		var lado:=normal.cross(cima-a).normalized()
		var fin:=rng.randf_range(0.41,0.97)
		for j in 7:
			var t:=j/6.0
			var q:=a.lerp(cima,fin*t)+normal*0.0018+lado*rng.randf_range(-0.024,0.024)*sin(t*PI)
			var k0:int=s.v.size()
			for signo in [-1,1]:
				s.punto(q+lado*signo*(0.006-0.0056*t),normal,c.darkened(0.53))
			if j>0:
				s.tri(k0-2,k0-1,k0)
				s.tri(k0-1,k0+1,k0)
	s.fino=false

func empedrar()->void:
	var semillas:=PackedVector2Array()
	for j in 31:
		for i in 9:
			var p:=Vector2(129.47+i*0.60+rng.randf_range(-0.23,0.23),490.15+j*0.45+rng.randf_range(-0.19,0.19))
			if p.y>=497.83 and p.x<132.21:continue
			if rng.randf()<0.086:continue
			semillas.append(p)
	for p in semillas:
		var f:=borde(p,s.distancia(p))
		if f<0.1 or rng.randf()>f+0.14:continue
		var pol:=PackedVector2Array([Vector2(129.2,489.9),Vector2(134.55,489.9),Vector2(134.55,503.81),Vector2(129.2,503.81)])
		for q in semillas:
			if p==q or p.distance_squared_to(q)>4:continue
			var eje:Vector2=(q-p)*Vector2(0.62,1)
			pol=recortar(pol,(p+q)*0.5,eje)
		if p.y>=497.83:pol=recortar(pol,Vector2(132.19,498),Vector2.LEFT)
		elif p.x<132.4:pol=recortar(pol,Vector2(132,497.83),Vector2.DOWN)
		adoquin(pol,f)
	# El canto de unión sigue el tablón, con juntas oblicuas.
	var a:=495.0
	var b:=a
	for i in 12:
		var u:=495.0+(i+1)*0.75+(rng.randf_range(-0.19,0.19) if i<11 else 0.0)
		var v:=u+(rng.randf_range(-0.12,0.12) if i<11 else 0.0)
		adoquin(PackedVector2Array([Vector2(134.55,a),Vector2(135,b),Vector2(135,v),Vector2(134.55,u)]),1.0,true)
		a=u
		b=v

func pared(a:Vector2,b:Vector2,filas:int)->void:
	var largo:=a.distance_to(b)
	var eje:=(b-a).normalized()
	var horizontal:=absf(eje.x)>0.5
	for j in range(-1,filas):
		var cantidad:=ceili(largo/0.8)
		var paso:=largo/cantidad
		var inicio:=0.0
		for i in cantidad+1:
			if inicio>=largo-0.001:break
			var fin:=minf(largo,inicio+paso*(0.5 if j%2==0 and i==0 else 1.0))
			var p:=a+eje*((inicio+fin)*0.5)
			var ancho_bloque:=fin-inicio-0.012
			var espesor:=0.395 if j<0 else rng.randf_range(0.31,0.353)
			var c:=Color(MURO[rng.randi_range(0,4)]).darkened(maxi(j,0)*0.034)
			if j<0:c=Color("bea893")
			elif rng.randf()<0.22:c=c.lerp(Color("6a7846"),0.33)
			losa(p.x,p.y,ancho_bloque if horizontal else espesor,espesor if horizontal else ancho_bloque,14.99-(j+1)*0.35,0.151 if j<0 else 0.342,c)
			inicio=fin

func crear(senda)->void:
	s=senda
	s.fino=false
	rng.seed=7182
	empedrar()
	rng.seed=83719
	# Los muros siguen las caras expuestas del talud, sin invadir el eje del camino.
	pared(Vector2(132,503.8),Vector2(132,498.16),11)
	pared(Vector2(131.82,498),Vector2(129,498),3)
	pared(Vector2(129,497.81),Vector2(129,495.0),3)
	pared(Vector2(132,504),Vector2(135,504),6)
	pared(Vector2(135,494.79),Vector2(135,491.3),3)
	for z in [495.12,503.88]:
		losa(135,z,0.54,0.54,14.67,0.57,Color("88797a"))
		losa(135,z,0.62,0.62,15.242,0.12,Color("cfb998"))
	# Desprendimientos y vegetación en el pie del borde escalonado.
	s.rng.seed=12087
	for i in 44:
		var z:=rng.randf_range(498.2,503.91)
		var x:=rng.randf_range(130.3,131.96)
		var y:=14.0 if z<501 else 11.0
		var r:=rng.randf_range(0.32,0.84)
		s.bulto(Vector3(x,y,z),Vector3(r,0.89*r,r*0.87),Color("827879"),true)
	for i in 86:
		var p:=Vector2(rng.randf_range(129.2,134.88),rng.randf_range(489.5,503.8))
		if p.x<132.23 and p.y>497.8:continue
		var d:float=s.distancia(p)
		var f:=borde(p,d)
		if f>0.68 or d<1.04:continue
		var q:=Vector3(p.x,15.022,p.y)
		var r:=rng.randf_range(0.045,0.145)
		s.bulto(q,Vector3(r,r*0.43,r*0.81),Color("918175"),rng.randf()<0.29)
		if f<0.28:s.vegetacion(q,0.65)
	# El relleno de grava cubre el perímetro irregular del adoquinado.
	s.fino=true
	for i in 1500:
		var p:=Vector2(rng.randf_range(129.26,134.51),rng.randf_range(491.5,503.77))
		if p.x<132.23 and p.y>497.77:continue
		var d:float=s.distancia(p)
		var f:=borde(p,d)
		if d<1.05 or f>0.89 or (f<0.015 and rng.randf()<0.67):continue
		var r:=rng.randf_range(0.013,0.073)
		var pos:=Vector3(p.x,15.017,p.y)
		if f<0.19 and i%4==0:
			s.vegetacion(pos,0.55)
		else:
			s.bulto(pos,Vector3(r,r*0.41,r*0.84),Color("74634f").lerp(Color("c8b696"),rng.randf()),false)
	s.fino=false
	for base in [Vector3(132.51,15.017,502.57),Vector3(133.78,15.017,495.54),Vector3(130.0,15.017,497.61)]:
		for j in 5:
			var p:Vector3=base+Vector3(rng.randf_range(-0.24,0.24),0,rng.randf_range(-0.22,0.22))
			var r:=rng.randf_range(0.11,0.29)
			s.bulto(p,Vector3(r,r*0.73,r*0.87),Color("827b78"),true)
		for j in 35:
			var a:=TAU*j/35
			var p:Vector3=base+Vector3(cos(a)*0.38,0,sin(a)*0.34)
			s.vegetacion(p,rng.randf_range(0.7,1.22))
	s=null
