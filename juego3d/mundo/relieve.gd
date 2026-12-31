extends RefCounted
## Relieve visible. El cargador conserva todas las caras originales para física.
## Una columna se describe por base, cota, región y cubierta.
const REGIONES:={"c_desierto":1,"c_canon":2,"c_espinazo":3,"c_islas":4,"c_crater":8,"c_selva":9,"c_sombra":10,"c_ruinas":11}
const OESTE=preload("res://juego3d/mundo/ladera_oeste.gd")
const TRAVESIA=preload("res://juego3d/mundo/travesia.gd")
const PERFILES=preload("res://juego3d/mundo/perfiles_astrava.gd")
const CRATER:=Rect2i(1143,207,189,198)
const ISLAS:=Rect2i(846,-1350,810,477)
const LADOS:=[Vector2i.RIGHT,Vector2i.DOWN,Vector2i.LEFT,Vector2i.UP]
const VACIO:=Vector4i(0,0,0,0)
const UP:=Vector3.UP
static var material:ShaderMaterial

static func leer(id:String,cubos:Dictionary,losas:Dictionary)->Dictionary:
	var tabla:={}
	if not REGIONES.has(id):return tabla
	var reg:int=REGIONES[id]
	var pisos:={}
	var fustes:={}
	for conjunto in [cubos,losas]:
		for lote in conjunto.values():
			for q in lote:
				var flags:=int(q[-1])
				if q[3]!=3 or (flags&3)!=0:continue
				var c:=Vector2i(q[0],q[2])
				var a:=int(q[1])
				if reg==4:pisos[c]=mini(a,int(pisos.get(c,a)))
				# Los puentes elevados son losas de madera sin tapa de terreno.
				if flags==0:
					# Distinguir los tambores color piedra de cubos de hielo o de edificios.
					if reg in [8,11] and q.size()==8 and q[4]>=167 and q[4]<=207 and int(q[4]-q[5]) in [5,6,7] and q[5]-q[6]>=18 and q[5]-q[6]<=25:
						if not fustes.has(c):fustes[c]={}
						fustes[c][a]=true
					continue
				var rojo:=(flags>>18)&255
				var verde:=(flags>>10)&255
				var azul:=(flags>>2)&255
				var tipo:=0
				match reg:
					8,10,11:
						if rojo>=170 and rojo>verde+24 and rojo>azul+47:tipo=1
						elif verde>rojo+22:tipo=2
						elif azul>=195 and rojo>=164 and verde>174:tipo=3
						elif reg==8 and azul<rojo+12:tipo=4
					9:
						if verde<rojo+30 or a+(int(q[4]) if q.size()==9 else 3)<=3:continue
						tipo=3
					1:
						if rojo<145 or azul<85:continue
					2:
						if azul>130:continue
						if verde+31>rojo:tipo=1
					3:
						if rojo>185 and azul<180:continue
						if azul>=200:tipo=2
						elif verde>rojo+18:tipo=3
					4:
						if verde<=rojo+26:continue
						tipo=3
				tabla[c]=Vector4i(0,a+(int(q[4]) if q.size()==9 else 3),reg,tipo)
	for c in fustes:
		if not tabla.has(c):continue
		var dato:Vector4i=tabla[c]
		var altura:=dato.y
		while fustes[c].has(altura):altura+=3
		if altura>dato.y:
			dato.w+=16*((altura-dato.y)/3)
			tabla[c]=dato
	if reg==4:
		for c in tabla:
			var a:Vector4i=tabla[c]
			a.x=pisos[c]
			tabla[c]=a
	return tabla

var cumbres:={}
# Pendiente entre centros de nieve. Se interpola en toda la celda para
# que la iluminación no haga visibles las filas de la cuadrícula.
func inclinacion(q:Vector2i)->Vector3:
	if cumbres.has(q):return cumbres[q]
	var h:Vector4i=mapa.get(q,VACIO)
	var oeste:Vector4i=mapa.get(q-Vector2i(3,0),h)
	var este:Vector4i=mapa.get(q+Vector2i(3,0),h)
	var norte:Vector4i=mapa.get(q-Vector2i(0,3),h)
	var sur:Vector4i=mapa.get(q+Vector2i(0,3),h)
	var v0:=Vector3(oeste.y-este.y,6.,norte.y-sur.y).normalized()
	cumbres[q]=v0
	return v0

var ladera_oeste
var sendero
var perfiles
var mundo
var mapa:Dictionary
var ruido:=FastNoiseLite.new()
var dados:=RandomNumberGenerator.new()
var v:=PackedVector3Array()
var n:=PackedVector3Array()
var col:=PackedColorArray()
var uv:=PackedVector2Array()
var uv2:=PackedVector2Array()
var idx:=PackedInt32Array()
var muestras:={}
var borde:={}

func _init()->void:
	ruido.seed=651735
	ruido.frequency=1.
	ruido.fractal_octaves=2
	ruido.fractal_gain=.34

func punto(p:Vector3,normal:Vector3,capa:float,sombra:float,reg:int,tipo:float,tono:=Color.WHITE)->int:
	var k:=v.size()
	v.append(p)
	n.append(normal.normalized())
	col.append(tono)
	uv.append(Vector2(capa,sombra))
	uv2.append(Vector2(float(reg),tipo))
	return k

func cara(a:int,b:int,c:int,d:int)->void:
	if v[a].distance_squared_to(v[d])<v[b].distance_squared_to(v[c]):
		idx.append_array(PackedInt32Array([a,b,d,a,d,c]))
	else:
		idx.append_array(PackedInt32Array([a,b,c,c,b,d]))

# Los puntos de contacto con puentes, agua y caminos se calculan también
# al cargar un trozo vecino. En las islas puede haber aire bajo la superficie.
func exterior(c:Vector2i)->Vector4i:
	if borde.has(c):return borde[c]
	var p:=VACIO
	var losa=mundo._losa_en.get(c)
	if losa!=null:
		p=Vector4i(int(losa[0]),int(losa[0])+int(losa[1]),0,0)
	var ys=mundo._columnas.get(Vector3i(c.x,c.y,3))
	if ys!=null and not ys.is_empty():
		var techo:=int(ys.back())+3
		if techo>=p.x:
			p.x=int(ys[0])
			p.y=maxi(techo,p.y)
	borde[c]=p
	return p

func vecino(c:Vector2i)->Vector4i:
	if mapa.has(c):return mapa[c]
	return exterior(c)

func peso(datos:Vector4i,y:int)->float:
	if datos.x==datos.y:return 0.
	if y<datos.x or y>datos.y:return 0.
	if y==datos.x or y==datos.y:return .5
	return 1.

# X y Z están en cuartos de celda, Y en unidades de altura del mapa.
# Todos los paneles comparten la misma clave en el espacio mundial.
func vertice(k:Vector3i)->int:
	if muestras.has(k):return muestras[k]
	var x:=floori(float(k.x)/4.)*3
	var z:=floori(float(k.z)/4.)*3
	var q:=Vector2i(x,z)
	var i:=posmod(k.x,4)
	var j:=posmod(k.z,4)
	var ax:=mini(i,4-i)
	var az:=mini(j,4-j)
	var dx:=-1 if i<2 else 1
	var dz:=-1 if j<2 else 1
	var e:=Vector2i(dx*3,0)
	var f:=Vector2i(0,dz*3)
	var a:=vecino(q)
	var b:=vecino(q+e) if ax<2 else a
	var c:=vecino(q+f) if az<2 else a
	var d:=vecino(q+e+f) if ax<2 and az<2 else (c if ax==2 else b)
	var peso_x:=.5 if ax==0 else (.176 if ax==1 else 0.)
	var peso_z:=.5 if az==0 else (.176 if az==1 else 0.)
	var p:=Vector3(.75*k.x,k.y,.75*k.z)
	var y:=k.y
	var aa:=peso(a,y)
	var bb:=peso(b,y)
	var cc:=peso(c,y)
	var dd:=peso(d,y)
	var grad:=Vector2(lerpf(aa-bb,cc-dd,peso_z)*dx*peso_x*2.,lerpf(aa-cc,bb-dd,peso_x)*dz*peso_z*2.)
	var w:=lerpf(lerpf(aa,bb,peso_x),lerpf(cc,dd,peso_x),peso_z)
	var capa:=0.
	var tipo:=0.
	var reg:=0
	var inferior:=false
	var torno:=false
	var pie:=false
	var liso:=false
	var maximo:=0
	var minimo:=10000
	for h in [a,b,c,d]:
		if h.z==0:
			if y>=h.x and y<=h.y and (ax==0 or az==0):liso=true
			continue
		if y>=h.x and y<=h.y:
			if reg==0:reg=h.z
			if y==h.x and h.x>0:inferior=true
			if h.y==y:
				reg=h.z
				tipo=float(h.w%16)
				capa=1.
			if y>h.x and y<h.y:pie=true
		maximo=maxi(maximo,h.y)
		minimo=mini(minimo,h.y)
		if y<h.x or y>h.y:torno=true
	var superior:=capa>.5
	var plano:=maximo==minimo and superior and not torno and not pie
	var firme:=ax==2 and az==2
	var sgn:=1. if superior else (-1. if inferior else 0.)
	var dir:=Vector3(grad.x,0.,grad.y)
	var normal:=dir+UP*sgn*(1.6 if plano else .74)
	if normal.length_squared()<.0001:normal=UP if superior else Vector3.DOWN
	var sombra:=1.0
	if superior and pie:sombra=.76
	elif inferior:sombra=.81
	if not superior and not inferior and y>=maximo-1:capa=.18
	if not firme and not liso and y>0:
		var fuerza:=minf(1.,grad.length()*1.85)
		var fuera:=dir.normalized()
		var m:=ruido.get_noise_3dv(p*Vector3(.21,.148,.21))
		var fosa:=ruido.get_noise_3dv(p*Vector3(.44,.36,.44)+Vector3(73.,11.,51.))
		var largo:=ruido.get_noise_3dv(p*Vector3(.096,.037,.096)+Vector3(17.,5.,63.))
		var altura:=0.
		var correr:=0.
		var esquina:=1. if ax==0 and az==0 else 0.
		if superior or inferior:
			# Biselar la arista exterior y abombar el pie del talud.
			var diferencia:=w-.5
			var suave:=not inferior and maximo-minimo<=1 and not torno
			altura=clampf(diferencia*(1.58 if suave else 1.19),-.413,.413)*sgn
			altura+=m*.094+fosa*.058
			correr=clampf(diferencia*1.5,-.47,.47)
			if diferencia<0.:correr-=esquina*.14
			elif diferencia>0.:correr+=esquina*.11
			if suave:capa=1.
		else:
			correr=(w-.5)*esquina*1.67
			altura=.265*m+.149*fosa
		var grosor:=.57 if reg in [1,2] else .69
		var irregular:=(largo*grosor+.27*m+.104*fosa)*(.63 if superior else 1.)
		if reg==4 and not superior:irregular+=.05
		correr=clampf(correr+irregular,-.695,.64)
		var ajuste:=fuera*correr*fuerza
		ajuste.y=clampf(altura,-.441,.441)
		if ax!=0 and az!=0:ajuste*=.62
		p+=ajuste
		if plano or superior and grad.length_squared()<.001:normal=Vector3.UP
	var tono:=Color.WHITE
	if reg in [8,10,11]:
		var original:=Vector3(.75*k.x,y,.75*k.z)
		if not firme and not liso and y>3:
			# Una misma arista tiene idéntica ondulación en los cuatro trozos.
			var detalle:=ruido.get_noise_3dv(original*Vector3(.32,.163,.29)+Vector3(6.2,1.,35.))
			var onda:=ruido.get_noise_3dv(original*Vector3(.11,.057,.11)+Vector3(22.,19.,7.))
			var ajuste:=p-original
			var deriva:=Vector3(detalle,0.,onda)
			if superior:
				var suave:=maximo-minimo<=1 and not torno
				var estrecho:=reg==10 or reg==11
				var limite:=.147 if estrecho else .19
				var abombar:=dir.normalized()*clampf((w-.5)*2.26+.42*onda+.36*detalle,-.72,.61)*minf(1.,grad.length()*2.)
				var desvio:=(ajuste.lerp(abombar,.65)+deriva*.31)
				ajuste.x=clampf(desvio.x,-.49,.49) if ax==0 else (desvio.x*.29 if ax==1 else .0)
				ajuste.z=clampf(desvio.z,-.49,.49) if az==0 else (desvio.z*.29 if az==1 else .0)
				var margen:=.19 if suave else limite
				if ax>0 and az>0:margen=.039
				if plano:margen=.029
				ajuste.y=clampf((w-.5)*.69+.069*onda+.044*detalle,-margen,margen)
				if grad.length_squared()<.001:normal=UP
				elif suave:normal=dir*.71+UP
				if pie:sombra=.69
			else:
				ajuste=ajuste*.83+deriva*.36
				ajuste.y=clampf(ajuste.y+detalle*.21,-.41,.41)
			# Sobre el límite del cráter las paredes exteriores caen contra los caminos.
			if reg==8 and (absf(original.x-1237.5)>93. or absf(original.z-306.)>97.):
				ajuste.x=clampf(ajuste.x,-.168,.168)
				ajuste.z=clampf(ajuste.z,-.168,.168)
			p=original+ajuste
		# Mezclar las coberturas por pesos independientes. Interpolar el número
		# de material hacía aparecer tierra entre una pradera y la nieve.
		var wx:=.5 if ax==0 else (.235 if ax==1 else .0)
		var wz:=.5 if az==0 else (.235 if az==1 else .0)
		var huella:=TRAVESIA.mezclar(a,b,c,d,wx,wz,1)
		var nieve:=TRAVESIA.mezclar(a,b,c,d,wx,wz,3)
		var hierba:=TRAVESIA.mezclar(a,b,c,d,wx,wz,2)
		tono=Color(huella,nieve,hierba,1.)
		var dif:=maximo-minimo
		if dif>0 and y>=minimo and y<=maximo and y>3 and not liso and not firme and a.z>0 and b.z>0 and c.z>0 and d.z>0:
			var alpino:=reg==11 and nieve>.02
			var anillo:=reg==8 and Vector2(original.x-1237.5,original.z-306.).length_squared()>4489.
			if dif<=3 or (alpino and dif<=11) or (anillo and dif<=10):
				var pendiente:=Vector3(lerpf(a.y-b.y,c.y-d.y,wz)*dx,0.,lerpf(a.y-c.y,b.y-d.y,wx)*dz)
				var piso:=lerpf(lerpf(a.y,b.y,wx),lerpf(c.y,d.y,wx),wz)
				var mezcla:=.75 if dif==1 else (.6 if dif==2 else .49)
				if alpino:mezcla=.924
				elif anillo:mezcla=.79
				if huella>.01:mezcla=minf(mezcla,.66 if dif==1 else (.39 if dif==2 else .21))
				var sesgo:=clampf((y-piso)/dif,-.5,.5)
				var recorte:=.67 if dif<=3 else .38
				var rugoso:=ruido.get_noise_3dv(original*Vector3(.25,.12,.25))
				var lateral:=pendiente.normalized()*(-sesgo*recorte)
				var antes:=p-original
				p=original+lateral+Vector3(antes.x,0.,antes.z)*.217
				p.y=lerpf(y,piso,mezcla)+rugoso*minf(.12,dif*.025)
				normal=normal.lerp((pendiente*.38+UP).normalized(),minf(.98,mezcla+.16))
				if dif<=2 or alpino or anillo:
					capa=maxf(capa,.93)
					sombra=lerpf(sombra,1.,.79)
		if reg==11 and nieve>.02 and not liso and y>=minimo and dif<=11:
			var fila_a:=inclinacion(q).lerp(inclinacion(q+e),wx)
			var fila_b:=inclinacion(q+f).lerp(inclinacion(q+e+f),wx)
			normal=normal.lerp(fila_a.lerp(fila_b,wz),smoothstep(0.,.51,nieve)*.983)
		if superior and ax==2 and az==2 and mundo._arboles.has(q+Vector2i.ONE):sombra*=.64
	elif reg==9:
		if superior:
			var original:=Vector3(.75*k.x,y,.75*k.z)
			var ajuste:=p-original
			ajuste.y=clampf(ajuste.y*.31,-.115,.115)*.24
			p=original+ajuste
		tono=mundo._transicion.color_en(Vector2i(roundi(p.x),roundi(p.z)))
	elif reg>=5:
		# Todos los vértices se calculan a partir de la misma clave mundial.
		# Conservar el plano inferior de agua, los muelles, caminos y el centro exacto.
		var original:=Vector3(.75*k.x,y,.75*k.z)
		if not firme and not liso and y>3:
			var onda:=ruido.get_noise_3dv(original*Vector3(.185,.094,.185)+Vector3(17.,13.,4.))
			var ond:=ruido.get_noise_3dv(original*Vector3(.12,.11,.11)+Vector3(52.,.4,22.))
			var ajuste:=p-original
			var variacion:=Vector3(ond,0.,onda)*.29
			if superior:
				# La huella de apoyo se extiende desde el centro hasta el anillo interior.
				# Limitar por eje evita que un bisel diagonal retroceda bajo los pies.
				# Sobre la misma arista ambos paneles calculan exactamente el mismo punto.
				var retiro:=clampf((w-.5)*2.05,-.49,.49)
				var curva:=dir.normalized()*clampf(retiro+.32*onda+.27*ond,-.65,.65)*clampf(grad.length()*2.65,0.,1.)
				var desvio:=ajuste.lerp(curva,.62)+variacion
				var margen:=.147 if not plano else .119
				ajuste.x=clampf(desvio.x*.47,-margen,margen) if ax==0 else (dx*.32+clampf(desvio.x*.045,-.021,.021) if ax==1 else 0.)
				ajuste.z=clampf(desvio.z*.47,-margen,margen) if az==0 else (dz*.32+clampf(desvio.z*.045,-.021,.021) if az==1 else 0.)
				var anillo:=ax>0 and az>0
				var ondulacion:=.022*onda+.012*ond
				ajuste.y=clampf(ondulacion*.55,-.015,.015) if anillo else clampf((w-.5)*.16+ondulacion,-.043,.043)
				if pie:sombra=.73
			else:
				ajuste=ajuste*.66+variacion*.78
			p=original+ajuste
		if y<=3:p=original
		tono=mundo._transicion.color_en(Vector2i(roundi(original.x),roundi(original.z)))
		if tipo==5.:tono=Color("575d67")
		var distancia:=100.
		if y==a.y or y==b.y or y==c.y or y==d.y:
			for t in [q,q+e,q+f,q+e+f]:
				var arbol=mundo._arboles.get(t+Vector2i.ONE)
				if arbol!=null and arbol.y==y:
					distancia=minf(distancia,Vector2(p.x,p.z).distance_squared_to(Vector2(t)+Vector2(1.5,1.5)))
		sombra*=.54+.46*smoothstep(.08,3.1,distancia)
	var id:int
	if reg==11 and ladera_oeste!=null and y>3 and not liso:
		id=ladera_oeste.modelar(self,k,q,e,f,a,b,c,d,.5 if ax==0 else (.235 if ax==1 else .0),.5 if az==0 else (.235 if az==1 else .0),p,normal,capa,sombra,tipo,tono)
	else:id=punto(p,normal,capa,sombra,reg,tipo,tono)
	muestras[k]=id
	return id

func panel(inicio:Vector3i,eje:Vector3i,paso:Vector3i,filas:int)->void:
	var tabla:=PackedInt32Array()
	tabla.resize(5*(filas+1))
	for j in filas+1:
		for i in 5:
			var k:=j*5+i
			tabla[k]=vertice(inicio+eje*i+paso*j)
			if i*j>0:cara(tabla[k-6],tabla[k-5],tabla[k-1],tabla[k])

func celda(q:Vector2i,h:Vector4i)->void:
	var medio:=Vector3i(q.x*4/3+2,h.y,q.y*4/3+2)
	var base:=Vector3i(medio.x,h.x,medio.z)
	var poniente:=h.z==11 and ladera_oeste!=null and OESTE.influencia(q.x+1.5,q.y+1.5)>.48
	panel(medio-Vector3i(2,0,2),Vector3i.RIGHT,Vector3i.BACK,4)
	if h.x>3:panel(base+Vector3i(-2,0,2),Vector3i.RIGHT,Vector3i.FORWARD,4)
	for l in LADOS:
		var otro:=vecino(q+l*3)
		var eje:=Vector3i(l.y,0,-l.x)
		var fuera:=Vector3i(l.x,0,l.y)
		var inicio:=medio+(fuera-eje)*2
		var alto:=h.y-maxi(h.x,otro.y)
		if alto>0:
			panel(inicio,eje,Vector3i.DOWN,alto)
		var bajo:=mini(h.y,otro.x)-h.x
		if bajo>0:
			panel(base+(fuera-eje)*2,eje,Vector3i.UP,bajo)
		if h.z in [8,10,11]:
			if alto>=1 and not poniente:perfiles.frente(self,inicio,eje,fuera,alto,h)
		elif alto>=2:detalle(inicio,eje,fuera,alto,h)
		if h.z==4 and bajo>=3:detalle(base+(fuera-eje)*2+Vector3i.UP*bajo,eje,fuera,bajo,h,true)
	if h.z in [8,11] and h.w>=16:perfiles.columna(self,q,h)
	if poniente:ladera_oeste.vestir(self,q,h)
	elif h.z in [8,10,11] and h.w==1:sendero.bordes(self,q,h)

# Lajas ancladas al frente rocoso. El perfil se recoge al pie del muro.
# En el archipiélago los prismas crecen hacia abajo, nunca sobre la meseta.
func laja(p:Vector3,eje:Vector3,frente:Vector3,alto:float,h:Vector4i,colgante:bool)->void:
	var k:=v.size()
	var rad:=dados.randf_range(.69,1.46)
	var avance:=dados.randf_range(.66,1.05)
	var giro:=dados.randf_range(-.34,.34)
	var sesgo:=dados.randf_range(-.47,.47)
	var color:=Color.WHITE.darkened(dados.randf_range(.013,.18))
	var vertical:=-UP if colgante else UP
	if colgante:
		rad*=1.19
		avance*=1.20
	var cantos:=7 if h.z!=3 else 5
	var perfiles:=[1.09,1.10,.93,.81,.83,.61,.43]
	var alturas:=[0.,.13,.32,.65,.76,.93,1.]
	if colgante:
		perfiles=[.62,1.1,1.06,.88,.62,.37,.04]
	if h.z==3:
		perfiles=[1.03,1.07,.88,.77,.72,.63,.38]
	var filo:=dados.randf_range(.047,.21)
	for i in 7:
		var t:float=alturas[i]
		var centro:=p+vertical*(t*alto)+eje*(sesgo*t)-frente*(.18+.22*absf(t-.5))
		for j in cantos:
			var a:=giro+TAU*j/cantos
			var escala:float=perfiles[i]*dados.randf_range(.89,1.09)
			var lado:=eje*cos(a)
			var normal:=(lado+frente*sin(a)+vertical*(.83 if i==6 else .11)).normalized()
			var pos:=centro+(lado*rad+frente*sin(a)*avance)*escala
			pos.y+=minf(alto*.038,.14)*dados.randf_range(-1.,1.)+cos(a)*filo*escala
			var capa:=.65 if i==6 and not colgante else .0
			punto(pos,normal,capa,.75 if i<2 else 1.,h.z,h.w,color)
		if i>0:
			for j in cantos:
				var b:=k+(i-1)*cantos+j
				var c:=k+(i-1)*cantos+(j+1)%cantos
				cara(b,c,b+cantos,c+cantos)
	var cima:=punto(p+vertical*(alto+.064)+eje*sesgo-frente*.29,vertical,.8 if not colgante else .0,1.,h.z,h.w,color)
	var inicio:=punto(p-frente*.29-vertical*.072,-vertical,.0,.76,h.z,h.w,color)
	for j in cantos:
		var a:=k+j
		var b:=k+(j+1)%cantos
		idx.append_array(PackedInt32Array([a,b,inicio,a+6*cantos,b+6*cantos,cima]))

func enredadera(p:Vector3,eje:Vector3,frente:Vector3)->void:
	var largo:=dados.randf_range(1.26,4.8)
	var pasos:=ceili(largo*4.2)
	var fase:=dados.randf()*TAU
	var verde:=Color("315f53").lerp(Color("699143"),dados.randf())
	var anterior:=0
	for i in pasos+1:
		var t:=float(i)/pasos
		var centro:=p+frente*(.72*(1.-exp(-t*23.))+.08*sin(t*6.1))-UP*(largo*t)+eje*(.255*sin(4.*t)*cos(t*5.+fase))
		var tono:=verde.lerp(Color("b1c960"),t*.55)
		var k:=punto(centro-eje*.026,frente,t,1.,4,-1.,tono.darkened(.25))
		punto(centro+eje*.026,frente,t,1.,4,-1.,tono.darkened(.25))
		if i>0:cara(anterior,anterior+1,k,k+1)
		anterior=k
		if i==0:continue
		for signo in [-1.,1.]:
			var dir:Vector3=(eje*signo*dados.randf_range(.48,1.32)+frente*.48-UP*.75).normalized()
			var lado:=dir.cross(frente).normalized()
			var l:=dados.randf_range(.25,.52)*(1.-t*.43)
			var hoja:=tono.lightened(dados.randf_range(.0,.19))
			var fin:=centro+dir*l
			var u:=punto(centro,frente,t,1.,4,-1.,verde)
			punto(centro.lerp(fin,.4)+lado*l*.31,frente+lado*.5,t,1.,4,-1.,hoja)
			punto(centro.lerp(fin,.5)+frente*.058,frente+UP*.34,t,1.,4,-1.,hoja.lightened(.09))
			punto(centro.lerp(fin,.45)-lado*l*.31,frente-lado*.6,t,1.,4,-1.,hoja)
			punto(fin,frente,t,1.,4,-1.,hoja)
			idx.append_array(PackedInt32Array([u,u+1,u+2,u+2,u+3,u,u+1,u+2,u+4,u+2,u+3,u+4]))

func detalle(inicio:Vector3i,eje:Vector3i,fuera:Vector3i,alto:int,h:Vector4i,bajo:=false)->void:
	dados.seed=hash(Vector4i(inicio.x,inicio.y,inicio.z,fuera.x+fuera.z*3))
	var frente:=Vector3(fuera)
	var tangente:=Vector3(eje)
	var centro:=inicio+eje*dados.randi_range(1,3)
	var p:=v[vertice(centro)]
	if h.z==4:
		if not bajo and alto>=4 and dados.randf()<.57:
			for i in dados.randi_range(2,5):
				var q:=p+tangente*dados.randf_range(-.71,.71)
				enredadera(q-frente*.18+UP*.032,tangente,frente)
		if dados.randf()<(.56 if bajo else .73):
			var ancla:=p-UP*(.17*alto)-frente*.08
			var largo:=minf(ancla.y-3.05,alto*dados.randf_range(.68,1.19)+dados.randf_range(.04,2.22))
			if largo>1.1:laja(ancla,tangente,frente,largo,h,true)
		return
	if h.z==9 and alto<5:return
	if alto<3:return
	var tasa:=.80 if alto>=6 else (.37 if h.z!=3 else .29)
	if dados.randf()>tasa:return
	var total:=dados.randi_range(1,3) if alto>=6 else dados.randi_range(1,2)
	for j in total:
		var t:=dados.randf_range(.41,.94)
		var base:=v[vertice(centro-Vector3i.UP*alto)]
		if j>0:
			base+=tangente*dados.randf_range(-.85,.85)
		# El flanco inferior entra en la pared y en el suelo a la vez.
		base.y=float(centro.y-alto)-.32
		laja(base-frente*.19,tangente,frente,alto*t+.18,h,false)

func montar(m,padre:Node3D,rect:Rect2i,tabla:Dictionary,lista:Array=[])->void:
	mundo=m
	mapa=tabla
	perfiles=PERFILES.new()
	sendero=TRAVESIA.new()
	if OESTE.AREA.intersects(rect.grow(3)):ladera_oeste=OESTE.new()
	for z in range(rect.position.y,rect.end.y,3):
		for x in range(rect.position.x,rect.end.x,3):
			var c:=Vector2i(x,z)
			if tabla.has(c):
				celda(c,tabla[c])
	if perfiles.AREA.intersects(rect):
		sendero.montar(self,rect)
		if ladera_oeste!=null:ladera_oeste.dorsal(self,rect)
		for c in lista:
			if perfiles.fragmento(c,tabla):perfiles.restos(self,c)
	if idx.is_empty():return
	var a:=[]
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX]=v
	a[Mesh.ARRAY_NORMAL]=n
	a[Mesh.ARRAY_COLOR]=col
	a[Mesh.ARRAY_TEX_UV]=uv
	a[Mesh.ARRAY_TEX_UV2]=uv2
	a[Mesh.ARRAY_INDEX]=idx
	var geo:=ArrayMesh.new()
	geo.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a)
	if material==null:
		material=ShaderMaterial.new()
		material.shader=preload("res://juego3d/mundo/relieve.gdshader")
		preload("res://juego3d/mundo/viento_miraluna.gd").registrar(material)
		material.set_shader_parameter("grano",preload("res://juego3d/materiales/grano_ladera.png"))
	var obj:=MeshInstance3D.new()
	obj.name="Estratos"
	obj.extra_cull_margin=.28
	obj.mesh=geo
	obj.material_override=material
	padre.add_child(obj)

# Desde una isla se ve más allá de los 25 sectores cargados. Completar el
# mar solo dentro de los límites del archipiélago, bajo el agua local.
static func horizonte(agua:Material)->MeshInstance3D:
	var st:=SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var o:=Vector3(ISLAS.position.x,2.92,ISLAS.position.y)
	var e:=Vector3(ISLAS.size.x,0,0)
	var s:=Vector3(0,0,ISLAS.size.y)
	for p in [o,o+e,o+e+s,o,o+e+s,o+s]:
		st.set_color(Color8(66,140,210))
		st.set_normal(Vector3.UP)
		st.set_uv(Vector2(1.,1.))
		st.set_uv2(Vector2(1.,48.))
		st.add_vertex(p)
	st.index()
	var obj:=MeshInstance3D.new()
	obj.name="MarLejano"
	obj.mesh=st.commit()
	obj.material_override=agua
	obj.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return obj
