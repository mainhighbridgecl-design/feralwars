extends RefCounted
## Un único sistema de coordenadas para los sectores que comparten una ladera.
const BOVEDA=preload("res://juego3d/mundo/boveda_hielo.gd")
const Y:=Vector3.UP
const E:=Vector3.RIGHT
const S:=Vector3.BACK
const T:=TAU
var semilla:=RandomNumberGenerator.new()

static func mezclar(a:Vector4i,b:Vector4i,c:Vector4i,d:Vector4i,x:float,z:float,t:int)->float:
	var p:=lerpf(1. if a.w%16==t else .0,1. if b.w%16==t else .0,x)
	var q:=lerpf(1. if c.w%16==t else .0,1. if d.w%16==t else .0,x)
	return lerpf(p,q,z)

func azar(a:float,b:float)->float:
	return semilla.randf_range(a,b)

# Las matas y las piedras pequeñas se apoyan en el mismo triángulo visible.
# Los cuatro vértices ya existen al terminar el panel superior de la celda.
func suelo(r,q:Vector2i,h:int,lugar:Vector3)->Vector3:
	var o:=Vector2(lugar.x-q.x,lugar.z-q.y)/.75
	var x:=clampi(floori(o.x),0,3)
	var z:=clampi(floori(o.y),0,3)
	var k:=Vector3i(q.x*4/3+x,h,q.y*4/3+z)
	var a:Vector3=r.v[r.muestras[k]]
	var b:Vector3=r.v[r.muestras[k+Vector3i.RIGHT]]
	var c:Vector3=r.v[r.muestras[k+Vector3i.BACK]]
	var d:Vector3=r.v[r.muestras[k+Vector3i.RIGHT+Vector3i.BACK]]
	var u:=clampf(o.x-x,0.,1.)
	var v:=clampf(o.y-z,0.,1.)
	if a.distance_squared_to(d)<b.distance_squared_to(c):
		return a*(1.-maxf(u,v))+b*maxf(u-v,0.)+c*maxf(v-u,0.)+d*minf(u,v)
	if u+v<=1.:return a*(1.-u-v)+b*u+c*v
	return d*(u+v-1.)+b*(1.-v)+c*(1.-u)

func canto(r,p:Vector3,u:Vector3,d:Vector3,ancho:float,fondo:float,alto:float,zona:int,col:Color)->void:
	var n:=semilla.randi_range(5,8)
	var giro:=azar(-.6,.6)
	var k:int=r.v.size()
	for i in n:
		var ang:=T*(i+azar(-.16,.16))/n+giro
		var radial:=(u*ancho*cos(ang)+d*fondo*sin(ang))*azar(.82,1.15)
		var a:=radial.normalized()
		r.punto(p+radial-Y*maxf(.078,alto),a,.0,.77,zona,22.,col.darkened(.16))
		r.punto(p+radial*azar(.69,.98)+Y*alto*azar(.48,.94),a*.45+Y,.6,1.,zona,22.,col)
	var m:int=r.punto(p+Y*alto,Y,1.,1.,zona,22.,col.lightened(.06))
	for i in n:
		var a:=k+2*i
		var b:=k+2*((i+1)%n)
		r.cara(a,b,a+1,b+1)
		r.idx.append_array(PackedInt32Array([a+1,b+1,m]))

func mata(r,p:Vector3,l:float,zona:int,flor:bool)->void:
	var claro:=Color("bfca58") if zona==11 else (Color("73e0d7") if zona==10 else Color("c29adb"))
	var oscuro:=Color("455b25") if zona==11 else (Color("1e4f58") if zona==10 else Color("4e375f"))
	var tono:=oscuro.lerp(claro,azar(.19,.65))
	for j in semilla.randi_range(5,10):
		var ang:=T*j*.381966+azar(-.24,.24)
		var lado:=Vector3(cos(ang),0,sin(ang))
		var giro:=lado.cross(Y)*l*azar(.069,.148)
		var a:=p+lado*azar(.01,.11)-Y*.055
		var tallo:=l*azar(.72,1.34)
		var medio:=a+(lado*.21+Y*.69)*tallo
		var fin:=a+(lado*azar(.31,.86)+Y*azar(.64,1.21))*tallo
		var k:int=r.punto(a-giro*.5,Y,.0,1.,zona,-3.,oscuro)
		r.punto(a+giro*.5,Y,.0,1.,zona,-3.,oscuro)
		r.punto(medio-giro,Y-lado,.52,1.,zona,-3.,tono)
		r.punto(medio+giro,Y-lado,.52,1.,zona,-3.,tono)
		r.punto(fin,Y-lado*.37,1.,1.,zona,-3.,claro.lerp(tono,azar(.03,.73)))
		r.idx.append_array(PackedInt32Array([k,k+1,k+2,k+2,k+1,k+3,k+2,k+3,k+4]))
	if not flor:return
	var c:=Color("ffbe45") if semilla.randf()<.64 else Color("fff5d5")
	if zona!=11:c=Color("77d4f2") if zona==10 else Color("e4a2f8")
	var base:=p+Y*l*1.1
	var r0:int=r.punto(p-E*.013,Y,.0,1.,zona,-3.,oscuro)
	r.punto(p+E*.013,Y,.0,1.,zona,-3.,oscuro)
	r.punto(base-E*.009,Y,1.,1.,zona,-3.,claro)
	r.punto(base+E*.009,Y,1.,1.,zona,-3.,claro)
	r.cara(r0,r0+1,r0+2,r0+3)
	var tam:=azar(.052,.106)
	var centro:int=r.punto(base+Y*.017,Y,1.,1.,zona,-4.,Color("ff973e"))
	for j in 5:
		var t:=T*j*.2
		var u:=Vector3(cos(t),0,sin(t))
		var a:=base+u*tam*.77+Y*(.029+u.x*.032)
		var v:=u.cross(Y)*tam*.42
		var i:int=r.punto(a+v,Y,1.,1.,zona,-4.,c)
		r.punto(a-v,Y,1.,1.,zona,-4.,c)
		r.punto(a+u*tam*.45+Y*.021,Y,1.,1.,zona,-4.,c.lightened(.39))
		r.idx.append_array(PackedInt32Array([centro,i,i+1,i,i+1,i+2]))

func bordes(r,q:Vector2i,h:Vector4i)->void:
	var centro:=Vector3(q.x+1.5,h.y,q.y+1.5)
	var piedra:=Color("ad8864") if h.z==11 else (Color("655671") if h.z==10 else Color("806a87"))
	var huerto:=h.z==11 and q.y<207 and q.x>1070 and q.x<1344
	for l in r.LADOS:
		var t:Vector4i=r.mapa.get(q+l*3,Vector4i.ZERO)
		if t.z!=h.z or t.w%16==1:continue
		semilla.seed=hash(Vector4i(q.x,q.y,l.x,l.y))
		var d:=Vector3(l.x,0,l.y)
		var u:=Vector3(l.y,0,-l.x)
		if huerto or semilla.randf()<.61:
			var mitad:=azar(-.93,.93)
			var luz:=azar(.05,.29)
			for j in (4 if huerto else 2):
				var x:=clampf(mitad+azar(-.72,.72),-1.33,1.33)
				var sitio:=suelo(r,q,h.y,centro+d*azar(1.,1.38)+u*x)
				mata(r,sitio,azar(.14,.47),h.z,luz<.18 and j<2)
		if semilla.randf()<.78:
			var grupo:=azar(-1.04,1.04)
			for i in semilla.randi_range(2,5):
				var sitio:=suelo(r,q,h.y,centro+d*azar(.54,1.34)+u*(grupo+azar(-.36,.36)))
				var ancho:=azar(.054,.24)
				canto(r,sitio,u,d,ancho,ancho*azar(.46,.96),ancho*azar(.24,.61),h.z,piedra.darkened(azar(.02,.28)))
		# Restos dispersos de la antigua calzada, casi a ras de tierra.
		if huerto and absi(h.y-t.y)<=2:
			for i in 3:
				if semilla.randf()<.28:continue
				var a:=centro+u*(i-1.+azar(-.096,.096))+d*azar(.08,.56)
				var b:=suelo(r,q,h.y,a)
				var color:=piedra.lerp(Color("dfc8a5"),azar(.1,.71))
				canto(r,b,u,d,azar(.44,.72),azar(.42,.91),azar(.039,.085),h.z,color)
				if semilla.randf()<.66:
					var c:=suelo(r,q,h.y,centro+u*(i-1.+azar(-.19,.21))-d*azar(.77,1.18))
					canto(r,c,u,d,azar(.31,.74),azar(.36,.69),azar(.029,.065),h.z,color.darkened(azar(.02,.19)))

# Lomos dentados. La sección de la roca se va afinando y girando hacia el filo.
# Un generador local por saliente conserva el mismo trazo al recargar el trozo.
func filo(r,pie:Vector3,punta:Vector3,ancho:float,fondo:float,d:Vector3,zona:int,clave:int,forma:=20.)->void:
	semilla.seed=clave
	var eje:=Vector3(d.z,0.,-d.x)
	var n:=semilla.randi_range(11,15)
	var altura:=punta.y-pie.y
	var fase:=azar(.05,.55)
	var lado:=azar(-.44,.44)
	var lomo:=azar(-.19,.19)
	var semitono:=azar(.71,1.08)
	var contorno:=PackedVector3Array()
	var tintes:=PackedFloat32Array()
	var crestas:=PackedFloat32Array()
	for i in n:
		var ang:=fase+T*(i+azar(-.23,.23))/n
		var radio:=azar(.61,.84) if i%2==1 else azar(.98,1.37)
		contorno.append((eje*ancho*cos(ang)+d*fondo*sin(ang))*radio)
		tintes.append(azar(.65,1.)*semitono)
		crestas.append(azar(-.061,.055)+sin(ang+fase)*.084)
	var uno:=azar(.23,.39)
	var dos:=azar(.55,.71)
	var tres:=azar(.79,.91)
	var niveles:=[0.,.123,uno-.042,uno,dos-.025,dos,tres-.03,tres,.956,1.]
	var escalas:=[.88,1.,.81,.89,.57,.61,.32,.35,.137,.026]
	var k:int=r.v.size()
	for j in niveles.size():
		var h:float=niveles[j]
		var esc:float=escalas[j]
		var sesgo:=sin(PI*h)
		var l:=pie.lerp(punta,h)+sesgo*(eje*ancho*lado+d*fondo*lomo)
		l+=eje*azar(-.067,.067)*ancho*esc
		for i in n:
			var a:=contorno[i]
			var v:=l+a*esc*azar(.86,1.13)
			v.y+=altura*esc*crestas[i]*sin(2.6*h)+esc*azar(-.014,.014)*altura
			var normal:=(a.normalized()+Y*(.23+.28*h))
			var c:=Color(tintes[i],.5+.45*sin(i+fase),.6+.35*cos(i*4.+fase))
			r.punto(v,normal,h,.74+.26*h,zona,forma,c)
		if j>0:r.perfiles.unir(r,k+(j-1)*n,k+j*n,n)
	r.perfiles.tapa(r,k,n,r.punto(pie-Y*.25,-Y,0.,.64,zona,forma,Color(.68,.5,.6)))
	r.perfiles.tapa(r,k+(niveles.size()-1)*n,n,r.punto(punta+Y*.12,Y,1.,1.,zona,forma,Color(.9,.55,.7)))

# Las agujas parten de los frentes empinados. Se dejan libres el camino bajo,
# la cueva, los valles transitables y la entrada suroeste del cráter.
const CORDON:=[
	[1034.,46.,133.,1030.,80.5,108.,7.2,6.9],
	[1042.,41.,136.,1042.,92.,106.,10.,8.3],
	[1048.,42.,135.,1052.,109.,103.,10.6,10.3],
	[1052.,33.,140.,1058.,87.,111.,8.,6.8],
	[1059.,35.,136.,1066.,98.,112.,7.,6.8],
	[1067.,32.,138.,1070.,92.,115.,5.9,6.9],
	[1072.,30.,139.,1078.,84.,109.,6.2,7.2],
	[1080.,26.,141.,1087.,92.,110.,9.3,8.2],
	[1087.,19.,142.,1093.,72.,118.,6.1,7.4],
	[1096.,17.,144.,1100.,65.,114.,7.2,6.6],
	[1104.,17.,146.,1108.,56.,114.,8.5,6.2],
	[1115.,15.,146.,1117.,49.,122.,7.8,6.7],
	[1123.,19.,140.,1122.,43.,119.,6.,5.5]
]
func cordon(r,rect:Rect2i)->void:
	for i in CORDON.size():
		var f:Array=CORDON[i]
		var pie:=Vector3(f[0],f[1],f[2])
		var punta:=Vector3(f[3],f[4],f[5])
		var eje:=(pie-punta)*Vector3(1,0,1)
		var d:=eje.normalized()
		var u:=Vector3(d.z,0.,-d.x)
		var clave:=7513+i*1277
		# El dueño es el sector por el que pasa el eje de la roca a media altura.
		var centro:=pie.lerp(punta,.42)
		if rect.has_point(Vector2i(floori(centro.x),floori(centro.z))):
			filo(r,pie,punta,f[6],f[7],d,11,clave)
		for j in 4:
			semilla.seed=clave+89*j
			var lado:=(-1. if j%2==0 else 1.)
			var w:float=f[6]*azar(.35,.62)
			var h:=azar(.58,.91) if j<2 else azar(.21,.52)
			var a:=pie+u*lado*w+d*azar(-.1,3.2)-Y*azar(.9,3.1)
			var b:=pie.lerp(punta,h)+u*lado*w*1.45+d*azar(2.,6.8)
			var q:=a.lerp(b,.5)
			if rect.has_point(Vector2i(floori(q.x),floori(q.z))):
				filo(r,a,b,w,w*1.15,d,11,clave+519+j)

	# Romper el corte del zócalo bajo la cueva con costillas cortas.
	if rect.has_point(Vector2i(1068,156)):
		for j in 10:
			semilla.seed=9251+j
			var alto:=azar(30.,34.7)
			var z:=147.+j*2.49
			var pie:=Vector3(1074.2+azar(-.97,.95),20.1,z)
			var punta:=Vector3(1069.4+azar(-.73,.42),alto,z+azar(-1.9,1.9))
			filo(r,pie,punta,azar(1.47,2.65),azar(1.04,2.57),E,11,92158+j)

func anfiteatro(r,rect:Rect2i)->void:
	var origen:=Vector3(1237.5,0.,306.)
	for i in 58:
		semilla.seed=36171+i*1127
		var a:=T*(i+azar(-.29,.27))/58.
		var d:=Vector3(cos(a),0.,sin(a))
		var u:=Vector3(-d.z,0.,d.x)
		var a1:=origen+d*azar(74.,78.)
		var b1:=origen+d*azar(84.,91.)+u*azar(-7.,6.)
		if a1.x<1210. and a1.z>355.:continue
		var centro:=a1.lerp(b1,.5)
		if not rect.has_point(Vector2i(floori(centro.x),floori(centro.z))):continue
		var amp:=pow(.5+.5*sin(5.*a+1.1*sin(3.*a)+.47*cos(9.*a)),2.8)
		var tam:=azar(5.7,9.3)
		var alt:=azar(42.,51.)+amp*azar(12.,23.)
		var clave:=24151+i*831
		a1.y=19.
		b1.y=alt
		filo(r,a1,b1,tam,tam*.84,-d,8,clave,21.)
		for j in 2:
			semilla.seed=clave+19+j
			var k:=1. if j else -1.
			var base:=a1+u*tam*k*.43+d*azar(-1.,2.)-Y*.72
			var pico:=a1.lerp(b1,azar(.48,.93))+u*tam*k*.81
			filo(r,base,pico,tam*.46,tam*.47,-d,8,clave+41+j,21.)

func montar(r,rect:Rect2i)->void:
	if rect.has_point(Vector2i(1057,157)):BOVEDA.new().montar(r)
	if rect.intersects(Rect2i(1017,90,120,84)):cordon(r,rect)
	if rect.intersects(Rect2i(1143,207,189,198)):anfiteatro(r,rect)
