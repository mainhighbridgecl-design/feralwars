extends RefCounted
## Pie de la cordillera, entre la bóveda, los cerezos y el camino sur.
## Todos los pesos proceden del mapa lógico, sin consultar mallas vecinas.
const AREA:=Rect2i(1017,90,159,162)
const Y:=Vector3.UP
const E:=Vector3.RIGHT
const S:=Vector3.BACK
var rng:=RandomNumberGenerator.new()

static func influencia(x:float,z:float)->float:
	return smoothstep(1017.,1024.,x)*smoothstep(90.,99.,z)*(1.-smoothstep(1137.,1174.,x))*(1.-smoothstep(228.,249.,z))

# La cota de la plataforma no depende de su cubierta. Un cambio de pasto a
# nieve no debe interrumpir la pendiente. Mantener un labio donde hay un salto.
func modelar(r,k:Vector3i,q:Vector2i,e:Vector2i,f:Vector2i,a:Vector4i,b:Vector4i,c:Vector4i,d:Vector4i,
		wx:float,wz:float,p:Vector3,normal:Vector3,capa:float,sombra:float,tipo:float,tono:Color)->int:
	var base:=Vector3(k.x*.75,k.y,k.z*.75)
	var fuerza:=influencia(base.x,base.z)
	var hi:=maxi(maxi(a.y,b.y),maxi(c.y,d.y))
	var lo:=mini(mini(a.y,b.y),mini(c.y,d.y))
	if fuerza<=0. or k.y<lo or a.z!=11 or b.z!=11 or c.z!=11 or d.z!=11:
		return r.punto(p,normal,capa,sombra,11,tipo,tono)
	var camino:=smoothstep(.08,.74,tono.r)
	var cambio:=hi-lo
	var u:Vector3=r.inclinacion(q).lerp(r.inclinacion(q+e),wx)
	var v:Vector3=r.inclinacion(q+f).lerp(r.inclinacion(q+e+f),wx)
	var rumbo:=u.lerp(v,wz).normalized()
	# Solo conservar las repisas entre dos celdas de camino. Un risco a un
	# lado del sendero no debe levantar un muro a lo ancho del camino.
	var salto:=.0
	if camino>.0 and cambio>=2:
		var a_b:=a.w==1 and b.w==1 and absi(a.y-b.y)>=2
		var c_d:=c.w==1 and d.w==1 and absi(c.y-d.y)>=2
		var a_c:=a.w==1 and c.w==1 and absi(a.y-c.y)>=2
		var b_d:=b.w==1 and d.w==1 and absi(b.y-d.y)>=2
		salto=maxf(lerpf(float(a_b),float(c_d),wz),lerpf(float(a_c),float(b_d),wx))*camino
	if wx!=0. or wz!=0.:
		var pendiente:=Vector3(lerpf(a.y-b.y,c.y-d.y,wz)*signi(e.x),0.,lerpf(a.y-c.y,b.y-d.y,wx)*signi(f.y))
		var piso:=lerpf(lerpf(a.y,b.y,wx),lerpf(c.y,d.y,wx),wz)
		var valle:float=r.ruido.get_noise_2d(base.x*.162,base.z*.143)
		var grano:float=r.ruido.get_noise_2d(base.z*.41,base.x*.47)
		var sillar:float=r.ruido.get_noise_2d(base.x*.273+base.z*.053,base.z*.21+23.)
		var caida:=float(k.y)-piso
		var borde:=clampf(caida/maxf(cambio,1.),-.58,.58)
		var frente:=pendiente.normalized()
		var filo:=clampf((absf(caida)*.22+.22)*salto,0.,1.)
		var linea:=Vector3(valle,0.,sillar)*lerpf(.41,.29,camino)
		var cerca:=clampf((wx+wz)*2.,.0,1.)
		# Las dos orillas de un paño vertical se separan en horizontal.
		# Compartir la ondulación en toda la columna evita pliegues y costuras.
		var objetivo:=base+linea*cerca-frente*borde*lerpf(.33,.46,salto)
		var desvio:=lerpf(.936-.21*smoothstep(5.,16.,cambio),.63,salto)
		var relieve:=(valle*.234+grano*.119+sillar*.086)*lerpf(1.,.37,camino)
		objetivo.y=lerpf(base.y,piso,desvio)+relieve*cerca
		p=p.lerp(objetivo,fuerza)
		if cambio>0:rumbo=rumbo.lerp((frente+Y*.23).normalized(),filo*.77)
		sombra=lerpf(sombra,1.-.105*filo,fuerza)
		capa=lerpf(capa,1.-.47*filo,fuerza)
	normal=normal.normalized().lerp(rumbo,fuerza*.982)
	# El alfa reserva la zona de transición. El material es opaco y mantiene
	# los tres pesos de V52 en los demás canales.
	tono.a=1.-fuerza
	return r.punto(p,normal,capa,sombra,11,tipo,tono)

func azar(a:float,b:float)->float:
	return rng.randf_range(a,b)

# Lajas de granito. La cara rota mira al valle. El fondo se entierra dentro
# del talud y la cornisa conserva el perfil angular de la misma fractura.
func laja(r,c:Vector3,d:Vector3,radio:float,fondo:float,alto:float,frio:float,labio:=false)->void:
	var u:=Vector3(d.z,0.,-d.x)
	var base:=[Vector2(-.87,-.62),Vector2(-.36,-.95),Vector2(.78,-.83),Vector2(1.,.08),Vector2(.62,.81),Vector2(.21,1.),Vector2(-.76,.72),Vector2(-1.,.09)]
	var lado:=azar(-.21,.21)*radio
	var inclina:=azar(-.215,.16)*minf(radio,alto)* (1.08 if labio else 1.)
	var cae:=azar(.082,.42)*minf(fondo,alto)*(.82 if labio else 1.)
	var linea:=azar(.65,.84)
	var tintes:=Color(azar(.26,.83),frio,azar(.19,.73))
	var clave:=29. if labio else 27.
	var fuste:=[-.25,.04,linea-.31,linea-.19,.94,1.]
	if labio:fuste=[-.25,.09,linea-.22,linea-.13,.86,1.]
	var tam:=[.76,1.,.86,1.03,.914,.721]
	if labio:tam=[.86,1.02,.74,1.075,.83,.58]
	var sombra:=[.51,.69,.778,.85,.951,1.]
	var pie:=d*fondo*(1.18 if labio else .09)+u*lado
	var k:int=r.v.size()
	var perfil:=PackedVector2Array()
	var desnivel:=PackedFloat32Array()
	for v in base:
		var p:Vector2=v*azar(.82,1.17)
		perfil.append(p)
		desnivel.append(inclina*p.x-cae*p.y+azar(-.041,.037)*minf(radio,alto))
	for j in fuste.size():
		var t:float=fuste[j]
		var centro:=c+pie*(1.-t)+Y*(alto*(t-1.))
		for i in 8:
			var a:=perfil[i]
			var punto:=centro+(u*(a.x*radio)+d*(a.y*fondo))*float(tam[j])*azar(.943,1.064)
			punto.y+=desnivel[i]*t
			var n:=(d*a.y+u*a.x).normalized()
			n+=Y*float([.03,.13,.49,-.14,.44,1.7][j])
			r.punto(punto,n,t,float(sombra[j]),11,clave,tintes)
		if j>0:r.perfiles.unir(r,k+8*(j-1),k+8*j,8)
	r.perfiles.tapa(r,k,8,r.punto(c+pie-Y*alto*1.29,-Y,0.,.6,11,clave,tintes))
	r.perfiles.tapa(r,k+40,8,r.punto(c+Y*minf(.071*alto,.1),Y,1.,1.,11,clave,tintes))

# El abanico se apoya sobre el panel real y se pierde entre las piezas.
func suelo_lajas(r,q:Vector2i,h:int,centro:Vector3,u:Vector3,d:Vector3,ancho:float,fondo:float)->void:
	var cuenta:=rng.randi_range(6,9)
	var t:=azar(.0,1.)
	var c:=Color(azar(.34,.76),.02,azar(.4,.96))
	var v:Vector3=r.sendero.suelo(r,q,h,centro)
	var medio:int=r.punto(v+Y*azar(.039,.088),Y,1.,1.,11,29.,c)
	var k:=medio+1
	for i in cuenta:
		var a:=TAU*(float(i)+t+azar(-.14,.14))/cuenta
		var eje:=u*cos(a)+d*sin(a)
		var borde:=centro+(u*ancho*cos(a)+d*fondo*sin(a))*azar(.77,1.04)
		borde.x=clampf(borde.x,q.x+.032,q.x+2.968)
		borde.z=clampf(borde.z,q.y+.032,q.y+2.968)
		var p:Vector3=r.sendero.suelo(r,q,h,borde)
		r.punto(p-Y*.185,eje,.0,.69,11,29.,c)
		r.punto(p.lerp(v,.16)+Y*azar(.018,.058),Y+eje*.19,.91,.948,11,29.,c)
	for i in cuenta:
		var a:=k+2*i
		var b:=k+2*((i+1)%cuenta)
		r.cara(a,b,a+1,b+1)
		r.idx.append_array(PackedInt32Array([medio,a+1,b+1]))

# Tangente del suelo en el lugar preciso donde se adhiere un detalle.
func apoyo(r,q:Vector2i,h:int,b:Vector3)->Vector3:
	var p:=Vector3(clampf(b.x,q.x+.05,q.x+2.95),b.y,clampf(b.z,q.y+.05,q.y+2.95))
	var u:Vector3=r.sendero.suelo(r,q,h,p+E*.049)-r.sendero.suelo(r,q,h,p-E*.049)
	var v:Vector3=r.sendero.suelo(r,q,h,p+S*.049)-r.sendero.suelo(r,q,h,p-S*.049)
	return v.cross(u).normalized()

func orilla(r,q:Vector2i,h:int,p:Vector3,d:Vector3,u:Vector3)->void:
	var flores:=rng.randf()<.51
	var grupo:=azar(-.81,.81)
	var tam:=azar(.14,.41)
	for j in rng.randi_range(4,8):
		var b:=p+d*azar(.96,1.479)+u*clampf(grupo+azar(-.83,.83),-1.43,1.43)
		if apoyo(r,q,h,b).y<.75:continue
		var suelo:Vector3=r.sendero.suelo(r,q,h,b)
		if flores and j<3:flor(r,suelo,azar(.245,.49),smoothstep(17.,28.,h))
		else:r.sendero.mata(r,suelo,tam*azar(.56,1.43),11,j<1)
	for j in rng.randi_range(1,4):
		var sitio:=p+d*azar(.64,1.295)+u*azar(-1.3,1.3)
		if apoyo(r,q,h,sitio).y<.71:continue
		var pie:Vector3=r.sendero.suelo(r,q,h,sitio)
		var radio:=azar(.053,.31)
		r.sendero.canto(r,pie,u,d,radio,radio*azar(.41,1.07),radio*azar(.28,.71),11,Color("716457").lightened(azar(.0,.27)))

func senda(r,q:Vector2i,h:int,centro:Vector3)->void:
	var dir:=E if (q.y<192 and q.x>1062) or (q.y in [216,219] and q.x<1056) else S
	var eje:=Vector3(dir.z,0.,-dir.x)
	var frio:=smoothstep(16.,35.,h)
	for l in r.LADOS:
		var t:Vector4i=r.mapa.get(q+l*3,Vector4i.ZERO)
		if t.z!=11:continue
		var d:=Vector3(l.x,0,l.y)
		var u:=Vector3(l.y,0,-l.x)
		if t.w!=1:
			orilla(r,q,h,centro,d,u)
			continue
		if h-t.y<2:continue
		# Dos o tres cantos separados rompen la línea recta sin tapar el salto.
		var n:=rng.randi_range(2,3)
		for j in n:
			var y:=(float(j)+azar(.41,.59))*3./n-1.5
			var a:=centro+d*1.48+u*y
			var b:Vector3=r.sendero.suelo(r,q,h,a)
			var altura:=float(h-t.y)
			var labio:=b-d*azar(.002,.105)-Y*azar(-.039,.115)
			laja(r,labio,d,azar(1.67,2.12)/n,azar(.398,.62),altura*azar(.56,.78),frio,true)
	var capa:=azar(-.34,.34)
	for j in 3:
		if azar(.0,1.)<.21:continue
		var pos:=centro+dir*(j-1+azar(-.189,.189))+eje*(capa+azar(-.46,.46))
		if apoyo(r,q,h,pos).y>.78:suelo_lajas(r,q,h,pos,eje,dir,azar(.49,.91),azar(.39,.68))

func vestir(r,q:Vector2i,h:Vector4i)->void:
	if h.w>3:return
	var centro:=Vector3(q.x+1.5,h.y,q.y+1.5)
	var clave:=hash(Vector3i(q.x,53795,q.y))
	rng.seed=clave
	r.sendero.semilla.seed=clave+137
	if h.w==1:
		senda(r,q,h.y,centro)
		return
	if r.mundo._arboles.has(q+Vector2i.ONE):return
	if q.x>=1041 and q.x<=1068 and q.y>=144 and q.y<=171:return
	var n:Vector3=r.inclinacion(q)
	var d:=Vector3(n.x,.0,n.z)
	var borde:=false
	for l in r.LADOS:
		var t:Vector4i=r.mapa.get(q+l*3,Vector4i.ZERO)
		if t.z==11 and t.w==1:
			borde=true
			break
	var trazo:float=r.ruido.get_noise_2d(centro.x*.134,centro.z*.141)
	var hielo:=smoothstep(16.,39.,h.y)
	var chance:=.031+.185*(1.-smoothstep(.49,.92,n.y))+.18*trazo+(.243 if borde else 0.)
	if d.length_squared()<.01:d=E
	else:d=d.normalized()
	var u:=Vector3(d.z,0.,-d.x)
	if h.y>27 and n.y>.76 and trazo>.056 and not borde and rng.randf()<.33:
		nevero(r,q,h.y,centro,d,u)
		return
	if rng.randf()<chance and n.y>.54:
		var situ:=centro+E*azar(-.39,.39)+S*azar(-.39,.39)
		var suelo:Vector3=r.sendero.suelo(r,q,h.y,situ)
		var radio:=azar(.62,1.42) if borde else azar(.649,1.93)
		var alto:=radio*azar(.53,1.09)
		if borde:alto=minf(alto,1.07)
		var punta:=suelo+Y*alto*.53-d*radio*.128
		var anclaje:=1.+(1.-n.y)*3.8
		laja(r,punta,d,radio,radio*azar(.5,.84),alto*anclaje,hielo)
		for j in rng.randi_range(0,1):
			var parte:=radio*azar(.31,.65)
			var b:=centro+u*minf(radio,1.36)*azar(-.89,.89)+d*radio*.25
			var pie:Vector3=r.sendero.suelo(r,q,h.y,b)
			laja(r,pie+Y*parte*.391,d,parte,parte*.71,parte*anclaje*1.34,hielo)
	if n.y<.68 or h.y>30 or rng.randf()>(.72 if borde else .14+.187*trazo):return
	var tam:=azar(.18,.57)
	var grupo:=rng.randf()<.48
	var sitio:=centro+d*azar(-.35,.82)+u*azar(-.52,.52)
	for j in rng.randi_range(3,5):
		var punto:=sitio+E*azar(-.6,.6)+S*azar(-.61,.61)
		if apoyo(r,q,h.y,punto).y<.76:continue
		var a:Vector3=r.sendero.suelo(r,q,h.y,punto)
		if grupo and j<2:flor(r,a,azar(.212,.44),hielo)
		else:r.sendero.mata(r,a,tam*azar(.45,1.23),11,j==2)

# El arco de pizarra envuelve el cuenco de la bóveda. Nace bajo la montaña
# y se inclina al oeste, dejando abierta la aproximación desde el sur.
const DORSAL:=[
	[1031.,147.,9.,6.6,71.,-8.5,-4.],
	[1036.,156.,7.4,6.1,60.,-6.,-.8],
	[1038.,168.,8.,7.7,63.1,-7.8,-1.3],
	[1044.,178.,6.3,7.1,56.,-5.,-4.3],
	[1048.,185.,5.4,5.1,49.5,-3.4,-2.9],
	[1034.,183.,9.6,8.1,75.,-7.8,-7.7],
	[1037.,193.,8.3,6.1,66.5,-7.4,-3.7],
	[1046.,198.,6.5,5.,50.3,-5.2,-3.2],
	[1039.,205.,8.6,5.9,53.8,-6.4,-4.3],
	[1028.,202.,6.9,7.7,62.6,-3.9,-7.1],
	[1050.,204.,4.3,3.7,40.6,-4.8,-2.6],
	[1048.,210.,4.3,4.6,35.8,-5.3,-2.8],
]
func dorsal(r,rect:Rect2i)->void:
	for i in DORSAL.size():
		var a:Array=DORSAL[i]
		var centro:=Vector2i(a[0],a[1])
		if not rect.has_point(centro):continue
		var unico:=59643+i*1731
		var pie:=Vector3(a[0],19. if i>8 else 24.,a[1])
		var punta:=Vector3(a[0]+a[5],a[4],a[1]+a[6])
		var d:=Vector3(-a[5],0.,-a[6]).normalized()
		var u:=Vector3(d.z,0.,-d.x)
		r.sendero.filo(r,pie,punta,a[2],a[3],d,11,unico)
		for j in 4:
			rng.seed=unico+91*j
			var signo:=-1. if j%2 else 1.
			var radio:float=a[2]*azar(.29,.59)
			var base:=pie+u*signo*radio*.86+d*azar(.32,1.56)
			var alto:=azar(.48,.86) if j<2 else azar(.68,.94)
			var fin:=pie.lerp(punta,alto)+u*signo*radio*1.38+d*azar(1.8,4.7)
			r.sendero.filo(r,base,fin,radio,radio*1.39,d,11,unico+11+j)

# Pétalos ahuecados y hojas en roseta en los recodos húmedos.
func flor(r,p:Vector3,tam:float,frio:float)->void:
	var lila:=Color("7180ff") if frio>.5 else Color("c173db")
	var claro:=lila.lightened(.45)
	var ang:=azar(-PI,PI)
	var lado:=Vector3(cos(ang),0.,sin(ang))
	var transversal:=lado.cross(Y)
	var oliva:=Color("466330")
	var lima:=Color("9cba4e")
	var cima:=p+(Y+lado*.236)*tam
	var i:int=r.punto(p-transversal*.013-Y*.046,Y,.0,1.,11,-3.,oliva)
	r.punto(p+transversal*.013-Y*.046,Y,.0,1.,11,-3.,oliva)
	r.punto(cima-transversal*.008,transversal,1.,1.,11,-3.,lima)
	r.punto(cima+transversal*.008,transversal,1.,1.,11,-3.,lima)
	r.cara(i,i+1,i+2,i+3)
	for j in 3:
		var t:=ang+TAU*j/3.
		var u:=Vector3(sin(t),.0,cos(t))
		var a:=p+Y*tam*(.06+.085*j)
		var b:=a+(u*.22+Y*.2)*tam
		var d:=u.cross(Y)*tam*.077
		i=r.punto(a,Y,.0,1.,11,-3.,oliva)
		r.punto(b-d,Y,.36,1.,11,-3.,lima)
		r.punto(b+d,Y,.36,1.,11,-3.,oliva)
		r.punto(a+(u*.55+Y*.35)*tam,Y,.54,1.,11,-3.,lima)
		r.cara(i,i+1,i+2,i+3)
	var k:int=r.punto(cima+Y*.017,Y,1.,1.,11,-4.,Color("ffd57a"))
	for j in 5:
		var t:=ang+TAU*j/5.
		var u:=Vector3(sin(t),.0,cos(t))
		var d:=u.cross(Y)*tam*.087
		var b:=cima+(u*.176+Y*(.111+.07*u.z))*tam
		i=r.punto(b-d,Y-u,1.,1.,11,-4.,lila)
		r.punto(b+d,Y-u,1.,1.,11,-4.,lila)
		r.punto(b+(u*.115+Y*.087)*tam,Y-u,1.,1.,11,-4.,claro)
		r.idx.append_array(PackedInt32Array([k,i,i+1,i,i+1,i+2]))

# Ventisquero de perfil bajo. Hundir el contorno en los mismos paños.
func nevero(r,q:Vector2i,h:int,p:Vector3,d:Vector3,u:Vector3)->void:
	var alto:=azar(.126,.326)
	var n:=9
	var color:=Color(.6,.99,.85)
	var k:int=r.v.size()
	for i in n:
		var t:=TAU*(i+azar(-.197,.197))/n
		var eje:=(u*cos(t)*1.33+d*sin(t)*.94)*azar(.816,1.07)
		var radial:=eje.normalized()
		for j in 3:
			var dir:=p+eje*float([1.,.86,.54][j])
			var v:Vector3=r.sendero.suelo(r,q,h,dir)
			var normal:=radial*float([.95,.42,.14][j])+Y
			r.punto(v+Y*float([-.14,alto*.41,alto*.833][j]),normal,1.,.82+.081*j,11,28.,color)
	var c:int=r.punto(p+Y*alto,Y,1.,1.,11,28.,color)
	for i in n:
		var a:=k+3*i
		var b:=k+3*((i+1)%n)
		r.cara(a,b,a+1,b+1)
		r.cara(a+1,b+1,a+2,b+2)
		r.idx.append_array(PackedInt32Array([a+2,b+2,c]))
