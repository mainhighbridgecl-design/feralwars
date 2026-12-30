extends "res://juego3d/mundo/ladera.gd"
## Manchones de luz y espigas sobre la meseta. La espiga se arquea a favor
## del viento y las dos caras del penacho comparten la fase del tallo.

func espiga(origen:Vector3,h:float,d:Vector3,tono:Color)->void:
	var punta:=origen+(Vector3.UP*0.72+d*0.26)*h
	var extremo:=origen+(Vector3.UP*0.95+d*0.51)*h
	var n:=Vector3.UP.lerp(d,0.24).normalized()
	var k:=v.size()
	var borde:=d.cross(Vector3.UP).normalized()
	var bajo:=Color("5d802e").lerp(tono,0.21)
	var medio:=origen+(Vector3.UP*0.43+d*0.081)*h
	for lado in [-1.0,1.0]:
		for a in [origen,medio,punta]:
			var pos:Vector3=a+borde*(0.009*h*lado)
			punto(pos,n,bajo.lerp(tono,0.6*(pos.y-origen.y)))
			viento.append(Vector2(0.51*(pos.y-origen.y),1))
	for i in 2:
		tri(k+i,k+i+3,k+i+1)
		tri(k+i+1,k+i+3,k+i+4)
	for ala in [borde,d*0.77-Vector3.UP*0.59]:
		k=v.size()
		for j in 5:
			var u:=j*0.25
			var r:float=[0.011,0.054,0.046,0.036,0.004][j]*h
			var p:=punta.lerp(extremo,u)+Vector3.UP*sin(PI*u)*0.029*h
			for signo in [-1.0,1.0]:
				var pos:Vector3=p+ala*signo*r
				punto(pos,n,tono.lightened(u*0.48).darkened(0.1 if j==0 else 0.0))
				viento.append(Vector2(0.51*(p.y-origen.y),1))
			if j>0:
				var i:=k+2*j
				tri(i-2,i-1,i)
				tri(i-1,i+1,i)

func espigar(celda:Vector2i)->void:
	var base:=Vector2(celda*3)
	rng.seed=hash(Vector3i(celda.x,28503,celda.y))
	var sur:=base.y>550
	var laguna:=base.x<110.0
	var bruma:=ruido.get_noise_2dv(base*0.127)
	var flor:=Color("f37965") if bruma>0.05 else Color("9a8afa")
	if sur:flor=Color("ffbac2") if bruma> -0.07 else Color("fff9de")
	for i in (25 if sur else 19):
		var p:=base+Vector2(rng.randf_range(0.12,2.88),rng.randf_range(0.12,2.88))
		if normal_en(p).y<(0.61 if sur and p.x>231. else 0.72):continue
		var h:=altura(p)
		if h<8 or (sur and p.x>215.4 and p.x<222.6):continue
		var q:=Vector3(p.x,h-0.038,p.y)
		var claro:=ruido.get_noise_2dv(p*0.285)
		var mancha:=ruido.get_noise_2dv(p*0.75)
		if i<4 and sombra_copa(p)>0.18:
			helecho(q,rng.randf_range(0.32,0.64))
		elif i<5 and claro>0.01 and mancha> -0.27:
			for j in 4:
				var pos:=p+Vector2.RIGHT.rotated(j*2.4)*j*0.107
				if absf(altura(pos)-h)<0.13:
					campanula(apoyo(pos,-0.018),rng.randf_range(0.28,0.58),Color("fff4b7") if j==0 else flor)
		elif i<8 and (mancha>0.11 or laguna) and not sur and sombra_copa(p)<0.03:
			var a:=rng.randf_range(-0.24,1.01)
			var d:=Vector3(cos(a),0,sin(a))
			espiga(q,rng.randf_range(0.46,0.97),d,Color("e1b658").lerp(Color("fff3bc"),rng.randf()))
		else:
			var k:=v.size()
			vegetacion(q,rng.randf_range(0.67,1.41))
			for j in range(k,v.size()):viento.append(Vector2(maxf(0,v[j].y-q.y),1))

func playa(celda:Vector2i)->void:
	var base:=Vector2(celda*3)
	rng.seed=hash(Vector3i(celda.x,29671,celda.y))
	for i in 15:
		var p:=base+Vector2(azar_costa(),azar_costa())
		var a:=altura(p)
		var mancha:=ruido.get_noise_2dv(p*0.57)
		if a<3.29:continue
		if i<2 and mancha<0.05:
			var r:=rng.randf_range(0.032,0.17)
			incrustar(apoyo(p,-0.024),Vector3(1.5*r,0.54*r,r),Color("826f64").lerp(Color("f0cc89"),rng.randf()),false)
			viento.resize(v.size())
		elif a>4.08 and mancha>0.07 and normal_en(p).y>0.66:
			var pos:=apoyo(p,-0.03)
			if i<3:espiga(pos,rng.randf_range(0.31,0.73),Vector3(0.86,0.,0.49),Color("e9bc6e"))
			else:
				var inicio:=v.size()
				vegetacion(pos,rng.randf_range(0.49,0.97))
				for j in range(inicio,v.size()):viento.append(Vector2(maxf(0,v[j].y-pos.y),1.))

func azar_costa()->float:
	return rng.randf_range(0.09,2.91)
