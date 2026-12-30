extends "res://juego3d/mundo/fortaleza_alba.gd"
## Mercado de Bastión. Las cuatro mesas, los ocho tenderetes y las casas
## comparten el material de la muralla. En el plano local +Z da a la calle.
const TARIMA:=.34
const LONA:=20
const OFICIOS:=["FORJA","MERCADO","MONTURAS","HABILIDADES"]
const TINTES:=[Color("b63529"),Color("087f79"),Color("c77a20"),Color("674699")]
const FONDOS:=[Color("46232e"),Color("143e44"),Color("34422f"),Color("2f254b")]
const LISTAS:=["e65065","5edfbb","6a8aff","ffce4f"]
const MARFIL:=Color("fff0c3")
const TRIGO:=Color("f4bd54")
const SOMBREADO:=Color("3b2430")
const REDONDO:=Color("d8a251")
const VIGA_OSCURA:=Color("542f29")
const COLORES_CASA:=[Color("237267"),Color("9b2e3d"),Color("305d89"),Color("a06226")]
const NOMBRE_PIEZA:=["Forja","Mercado","Monturas","Habilidades"]
var tinte:Color
var fondo:Color

static func completo(plano:Dictionary)->bool:
	if plano.get("oficios",[]).size()!=4:return false
	var tipos:={}
	var ferias:=0
	var casas:=0
	var panel:=0
	for q in plano.piezas:
		match str(q.t):
			"puesto":
				var i:=int(q.i)
				if i<0 or i>=4 or tipos.has(i):return false
				var dato:Array=plano.oficios[i]
				var marca:=Vector3(q.p[0],q.p[1],q.p[2])+Z.rotated(U,q.g)*2.30
				if dato.size()<4 or absf(dato[3]-q.g)>.001:return false
				if marca.distance_to(Vector3(dato[0],dato[1],dato[2]))>.01:return false
				tipos[i]=true
			"tenderete":
				if not LISTAS.has(str(q.c)):return false
				ferias+=1
			"casa":casas+=1
			"tablero":
				if q.p[0]!=0 or q.p[2]!=51 or absf(q.g-PI)>.001:return false
				panel+=1
	return tipos.size()==4 and ferias==8 and casas==21 and panel==1

static func retirar_toldo(tramos:Array,primero:int,origen:Transform3D)->void:
	# Solo las dos filas de nueve franjas del toldo rectangular de capital.gd.
	var local:=origen.affine_inverse()
	for j in range(tramos.size()-1,primero-1,-1):
		var tr:Transform3D=local*tramos[j][0]
		var p:=tr.origin
		var s:=tr.basis.get_scale()
		if absf(p.x)>2.09:continue
		if (absf(p.z-3.77)<.001 and s.is_equal_approx(Vector3(.52,.17,1.58))) or (absf(p.z-4.51)<.001 and s.is_equal_approx(Vector3(.51,.35,.13))):
			tramos.remove_at(j)

func abrir(ciudad:Node3D,plano:Dictionary)->void:
	material=ciudad._anillo
	var piezas:={}
	var cuenta:={}
	for q in plano.piezas:
		var tipo:=str(q.t)
		if tipo not in ["casa","puesto","tenderete","tablero","salon"]:continue
		var origen:=Vector3(q.p[0],q.p[1],q.p[2])
		var giro:=float(q.g)
		var clave:=""
		var nombre:=""
		var i:=0
		var alta:=false
		var num:=int(cuenta.get(tipo,0))
		match tipo:
			"puesto":
				i=int(q.i)
				nombre="OficioAlba"+NOMBRE_PIEZA[i]
				clave=nombre
			"tenderete":
				i=LISTAS.find(str(q.c))
				nombre="FeriaAlba"+str(num)
				clave="Feria"+str(i)
			"casa":
				alta=int(q.a)==1
				i=posmod(num*3+int(alta),4)
				nombre="CasaAlba"+str(num)
				clave="Casa"+str(i)+str(alta)
			"salon":
				if q.w!=8 or q.d!=8 or q.h!=8:continue
				i=posmod(num,2)
				nombre="LonjaAlba"+str(num)
				clave="Lonja"+str(i)
			"tablero":
				nombre="CartelAlba"
				clave=nombre
				giro=0.
		if not piezas.has(clave):
			rng.seed=4300+num
			tinte=TINTES[i]
			fondo=FONDOS[i]
			nivel=0
			match tipo:
				"puesto":tienda(i)
				"tenderete":feria(i)
				"casa":fachada(i,alta)
				"salon":lonja(i)
				"tablero":orientacion(plano.oficios)
		var nodo:=poner(ciudad,nombre,origen,giro,piezas.get(clave))
		piezas[clave]=nodo.mesh
		cuenta[tipo]=num+1

func caja(p:Vector3,w:float,h:float,d:float,color:Color,tipo:=ROBLE)->void:
	losa(p,w,d,h,color,tipo)

func trazo(a:Vector3,b:Vector3,w:float,color:Color,tipo:=METAL)->void:
	var r:=(b-a).normalized()
	var d:=Z.cross(r)*w*.5
	var margen:=r*.31*w
	cara(a-margen-d,a-margen+d,b+margen+d,b+margen-d,Z,color,tipo)

# Alfabeto propio de trazos rectos. Se hornea en la cara del tablón.
const GLIFOS:={
	"A":["C63158E", "68"],
	"B":["C01576", "67BEDC"],
	"C":["2139DE"],
	"D":["C015BDC"],
	"E":["20CE", "67"],
	"F":["20C", "67"],
	"G":["2139DB87"],
	"H":["0C", "2E", "68"],
	"I":["02", "1D", "CE"],
	"J":["02", "2BD9"],
	"L":["0CE"],
	"M":["C072E"],
	"N":["C0E2"],
	"O":["15BD931"],
	"R":["C01576", "7E"],
	"S":["213678BDC"],
	"T":["02", "1D"],
	"U":["039DB52"]
}
func letra(p:Vector3,alto:float,titulo:String,color:Color)->void:
	# Índices de una retícula de 3 × 5. El índice A equivale a 10.
	var paso:=alto*.808
	for j in titulo.length():
		var centro:=p+X*((j-(titulo.length()-1)*.5)*paso)
		for linea in GLIFOS[titulo[j]]:
			var previo:=Vector3.ZERO
			for k in linea.length():
				var m:int=linea[k].hex_to_int()
				var q:=centro+X*float(m%3-1)*alto*.256+U*(2.-floorf(m/3.))*alto*.25
				if k>0:trazo(previo,q,alto*.116,color,BLASON)
				previo=q

func placa(p:Vector3,w:float,h:float,color:Color)->void:
	caja(p,w,h,.135,SOMBREADO)
	caja(p+Z*.081,w-.064,h-.063,.039,ORO,METAL)
	caja(p+Z*.12,w-.128,h-.127,.052,color,PIEDRA)
	for lado:int in [-1,1]:
		var u:=p+X*(lado*(w*.5-.122))+Z*.152
		disco(u,Z,.046,AMBAR,METAL,8)

func rotulo(i:int)->void:
	var p:=Vector3(0,3.565,4.495)
	placa(p,3.87,.725,fondo)
	for s:int in [-1,1]:
		liston(p+X*(s*1.42)-U*.114-Z*.046,p+X*(s*1.42)-U*.587-Z*.367,.134,.163,X,SOMBRA)
		var centro:=p+X*(s*1.66)+Z*.166
		cara(centro+X*.099,centro+U*.146,centro-X*.099,centro-U*.146,Z,TRIGO,BLASON)
	letra(p+Z*.166,minf(.366,3.48/OFICIOS[i].length()),OFICIOS[i],MARFIL)

func emblema(p:Vector3,i:int,r:float)->void:
	# La insignia del frontal se reconoce sin leer el letrero.
	disco(p,Z,r*1.06,SOMBRA,ROBLE,24)
	disco(p+Z*.013,Z,r,ORO,METAL,24)
	disco(p+Z*.022,Z,r*.87,fondo,PIEDRA,24)
	p+=Z*.036
	var linea:=r*.135
	match i:
		0:
			liston(p+Vector3(-.44,-.51,0)*r,p+Vector3(.28,.34,0)*r,r*.17,.027,Z,ORO,METAL)
			liston(p+Vector3(-.16,.55,.042)*r,p+Vector3(.62,-.08,.042)*r,r*.38,.064,Z,MARFIL,BLASON)
		1:
			disco(p-U*(r*.151),Z,r*.44,TRIGO,BLASON,12)
			trazo(p,p+U*(r*.473),r*.362,TRIGO,BLASON)
			trazo(p+Vector3(-.214,.51,0)*r,p+Vector3(.214,.51,0)*r,linea,MARFIL,BLASON)
			trazo(p+Vector3(-.211,-.17,.04)*r,p+Vector3(.208,-.17,.04)*r,linea,fondo)
		2:
			var anterior:=p+Vector3(-.441,.427,0)*r
			for j in 13:
				var a:=PI+j*PI/12.
				var q:=p+r*Vector3(.441*cos(a),.511*sin(a)-.045,0.)
				trazo(anterior,q,r*.186,MARFIL,BLASON)
				anterior=q
			trazo(anterior,p+r*Vector3(.441,.427,0),r*.186,MARFIL,BLASON)
			for s:int in [-1,1]:
				var m:=p+Vector3(s*.44,.455,0)*r
				trazo(m-X*r*.136,m+X*r*.136,linea,TRIGO,BLASON)
		3:
			for s:int in [-1,1]:
				var a:=p+X*(s*.066*r)-U*.416*r
				var b:=a+Vector3(s*.519,.151,0)*r
				cara(a,b,b+U*.663*r,a+U*.663*r,Z,MARFIL,BLASON)
				for j in 2:
					var q:=a+Vector3(s*.075,.237+j*.178,.034)*r
					trazo(q,q+Vector3(s*.34,.1,0)*r,.046*r,fondo)

func lienzo(p:Vector3,ancho:float,fondo_tela:float,panos:int,caida:float,pico:float,radio:float)->void:
	# p marca el comienzo trasero de la cubierta. Paños con nervadura,
	# frontón y festones curvos. Solo quedan libres las puntas de la tela.
	nivel=0
	for j in panos:
		var tono:=tinte if j%2==0 else MARFIL
		var inicio:=v.size()
		for k in 5:
			var a:=k*.25
			var t:float=(j+a)/panos-.5
			var cumbre:=p+X*(ancho*t)+U*(pico*(1.-absf(2.*t))+.038*sin(a*PI))
			for fila in 9:
				var b:=minf(fila*.2,1.)
				var y:=caida*b+.095*sin(b*PI)
				var pliegue:float=clampf((fila-5.)/3.,0.,1.)
				if fila==6:pliegue=.112
				if fila==7:pliegue=.79
				var borde:float=radio*(.47+.53*sin(a*PI))*pliegue
				var q:=cumbre+Z*(fondo_tela*b+.051*pliegue)-U*(y+borde)
				var normal:=Vector3(signf(t)*2.*pico/ancho,1.,(caida+.298*cos(b*PI))/fondo_tela).normalized()
				if fila>5:normal=Z
				punto(q,normal,tono,LONA,pliegue*.63)
				datos[-1]=Vector2(a,b+pliegue*.14)
		# La versión lejana conserva la cumbrera, el color y los anclajes.
		# Solo interpola la caída y el festón con menos segmentos.
		nivel=1
		for k in 4:
			for fila in 8:
				var r:=inicio+k*9+fila
				if fila==7:
					# Duplicar la costura para que la cenefa sea de color oro.
					var primera:=v.size()
					for id in [r,r+9,r+10,r+1]:
						punto(v[id],Z,TRIGO,LONA,uv[id].y)
						datos[-1]=datos[id]
					tri(primera,primera+1,primera+2)
					tri(primera,primera+2,primera+3)
				else:
					tri(r,r+9,r+10)
					tri(r,r+10,r+1)
		for k in [0,2]:
			for par in [[0,3],[3,5],[5,8]]:
				var r:int=inicio+k*9+par[0]
				var a:int=inicio+k*9+par[1]
				larga.append_array(PackedInt32Array([r,a,r+18,a,a+18,r+18]))
		nivel=0

func candil(p:Vector3,grande:=true)->void:
	var r:=.187 if grande else .117
	nivel=0
	perfil(p-U*r*1.22,p+U*r*1.11,r*.88,r,Color("ffd592"),VIDRIO,8)
	perfil(p+U*r*1.09,p+U*r*1.91,r*1.37,r*.205,HIERRO,METAL,8)
	perfil(p-U*r*1.63,p-U*r*1.16,r*.56,r*1.19,HIERRO,METAL,8)
	nivel=1
	perfil(p-U*r*1.34,p-U*r*1.19,r*1.24,r*1.24,TRIGO,METAL,8)
	perfil(p+U*r,p+U*r*1.13,r*1.24,r*1.24,TRIGO,METAL,8)
	for k in 4:
		var lado:=Z.rotated(U,PI*.5*k+PI*.25)*r
		liston(p+lado*.86-U*r*1.22,p+lado+U*r*1.12,r*.136,r*.126,Z,SOMBRA)
	nivel=2
	perfil(p-U*r*1.61,p-U*r*2.,r*.292,.022,ORO,METAL,6)
	nivel=0

func tablones(p:Vector3,w:float,h:float,d:float)->void:
	nivel=0
	caja(p+U*h*.5,w,h,d,fondo)
	caja(p+U*(h-.082),w+.094,.147,d+.108,NOGAL)
	caja(p+U*(h-.021),w+.147,.042,d+.141,TABLAS[1])
	caja(p+U*.119,w+.036,.147,d+.031,NOGAL)
	var z:=p+Z*(d*.5+.023)
	for s:int in [-1,1]:
		var t:=z+X*(s*(w*.5-.16))
		caja(t+U*(h*.475),.149,h*.85,.131,MADERA)
		caja(t+U*.159,.171,.155,.164,ORO,METAL)
	nivel=1
	for j in 3:
		caja(p+U*(h+.004)+Z*((d+.128)*(j-1)/3.),w+.134,.014,(d+.128)/3.-.012,TABLAS[j])
	caja(z+U*(h-.108),w+.109,.032,.139,ORO,METAL)
	var sub:=roundi(w/.29)
	for j in sub:
		var x:=w*((j+.5)/sub-.5)
		caja(z+Vector3(x,h*.5,-.019),w/sub-.017,h-.39,.023,fondo.lightened(.052*(j%3)))
	nivel=2
	for lado:int in [-1,1]:
		for alto in [.242,h-.244]:remache(z+Vector3(lado*(w*.5-.16),alto,.076),Z,.024)
	nivel=0

func tienda(i:int)->void:
	tablones(Z*3.4,4.4,1.,.8)
	caja(Vector3(0,TARIMA*.5,2.262),1.67,TARIMA,1.45,NOGAL)
	caja(Vector3(0,TARIMA-.037,2.262),1.71,.074,1.46,TABLAS[0])
	for s:int in [-1,1]:
		for z in [1.3,4.0]:
			var pie:=Vector3(2.35*s,0,z)
			var h:=3.61 if z<2. else 3.10
			caja(pie+U*(h*.5),.179,h,.181,VIGA_OSCURA)
			caja(pie+U*.248,.266,.488,.267,fondo)
			caja(pie+U*.507,.299,.067,.292,ORO,METAL)
			liston(pie+U*(h-.694),pie+U*(h-.023)-X*(s*.619),.12,.14,Z,NOGAL)
			nivel=1
			for a in [h-.538,.603]:
				caja(pie+U*a,.212,.078,.212,REDONDO,METAL)
			nivel=0
		var p:=Vector3(2.35*s,3.05,4.0)
		liston(p,p+Vector3(0,.50,-2.7),.153,.144,X,NOGAL)
		caja(p+Z*.39,.129,.108,.83,NOGAL)
		perfil(p+Z*.737,p+Z*.737-U*.34,.021,.021,ORO)
		candil(p+Z*.737-U*.672)
		for a in [1.18,3.97]:
			liston(Vector3(0,3.715 if a>2 else 4.184,a),Vector3(s*2.56,3.04 if a>2 else 3.46,a),.133,.127,Z,NOGAL)
		for y in [.278,.708]:
			caja(Vector3(s*1.199,y,3.842),1.974,.043,.053,TINTES[i],METAL)
		caja(Vector3(s*1.097,.482,3.869),.917,.242,.06,tinte)
		var c0:=Vector3(s*1.097,.482,3.906)
		cara(c0-X*.369,c0+U*.113,c0+X*.369,c0-U*.113,Z,TRIGO,BLASON)
	caja(Vector3(0,2.989,4.139),4.761,.16,.184,SOMBRA)
	caja(Vector3(0,3.452,1.266),4.804,.17,.19,NOGAL)
	lienzo(Vector3(0,3.746,.93),5.33,3.24,11,.553,.733,.388)
	rotulo(i)
	emblema(Vector3(0,.48,3.972),i,.41)
	match i:
		0:forja()
		1:botica()
		2:monturas()
		3:libreria()
	nivel=0

func volumen(p:Vector3,r:Vector3,color:Color,tipo:=PIEDRA)->void:
	# Óvalo facetado con polos individuales.
	var k:=v.size()
	punto(p-U*r.y,-U,color.darkened(.22),tipo)
	for j in [-1,0,1]:
		for i in 8:
			var d:=Z.rotated(U,TAU*i/8.)*cos(j*.792)+U*sin(j*.792)
			punto(p+r*d,d,color.lightened(j*.06+.06),tipo)
	punto(p+U*r.y,U,color.lightened(.113),tipo)
	for i in 8:
		var a:=k+1+i
		var b:=k+1+(i+1)%8
		tri(k,a,b)
		for j in [0,8]:
			tri(a+j,b+j,a+j+8)
			tri(a+j+8,b+j,b+j+8)
		tri(a+16,b+16,k+25)

func forja()->void:
	# Bigornia sobre un tocón, martillo, lingotes biselados y horno de ladrillo.
	var p:=Vector3(-1.49,1.011,3.48)
	perfil(p,p+.14*U,.34,.299,NOGAL,ROBLE,10)
	caja(p+U*.181,.74,.129,.453,HIERRO,METAL)
	perfil(p+.222*U,p+.437*U,.23,.154,GRIS,METAL)
	caja(p+U*.483,.817,.182,.362,Color("48546c"),METAL)
	caja(p+U*.591,.884,.057,.394,Color("a6b2c4"),METAL)
	perfil(p+U*.489-X*.368,p+U*.561-X*.779,.132,.014,Color("737e91"),METAL,8)
	nivel=1
	liston(p+Vector3(.195,.735,.044),p+Vector3(.633,.078,.277),.073,.076,Z,MADERA)
	liston(p+Vector3(.031,.621,.044),p+Vector3(.325,.856,.044),.161,.164,Z,GRIS,METAL)
	for j in 6:
		var fila:=0 if j<3 else (1 if j<5 else 2)
		var x:float=(j-1 if j<3 else (j-3.5 if j<5 else 0.))
		var q:=Vector3(1.49+x*.388,1.014+.157*fila,3.516)
		var oro:=Color("ffb339") if fila!=1 else Color("b6c1d5")
		for s:int in [-1,1]:
			var a:=q+Z*s*.235
			cara(a-X*.181,a+X*.181,a+U*.149+X*.136,a+U*.149-X*.136,Z*s,oro,METAL)
			cara(q+X*s*.181-Z*.235,q+X*s*.181+Z*.235,q+X*s*.136+U*.149+Z*.235,q+X*s*.136+U*.149-Z*.235,X*s,oro.darkened(.14),METAL)
		caja(q+U*.149,.275,.012,.47,oro.lightened(.195),METAL)
	nivel=0
	p=Vector3(-1.418,0,1.31)
	caja(p+U*.93,1.428,1.86,.873,Color("50333a"),PIEDRA)
	caja(p+U*1.192+Z*.449,.944,.647,.062,Color("f45018"),VIDRIO)
	caja(p+U*1.928,1.525,.166,.964,GRIS,PIEDRA)
	perfil(p+U*1.982,p+U*2.526,.856,.321,HIERRO,METAL,8)
	perfil(p+U*2.5,p+U*4.626,.277,.277,HIERRO,METAL,8)
	for j in [4.27,4.63]:perfil(p+U*j,p+U*(j+.102),.353,.353,LATON,METAL,8)
	disco(p+U*4.732,U,.35,OSCURO,PIEDRA,8)
	nivel=1
	for j in 7:
		var q:=p+Vector3((j-3)*.127,.88,.527)
		perfil(q,q+Vector3(.087,.197+.243*absf(sin(j*8.)),0),.083,.005,AMBAR,VIDRIO)
		liston(q+Z*.059,q+U*.64+Z*.059,.035,.037,Z,HIERRO,METAL)
	for j in 6:
		for s:int in [-1,1]:
			caja(p+Vector3(.587*s,.163+j*.302,.497),.254,.274,.135,Color("966454") if j%2 else Color("975044"),PIEDRA)

func frasco(p:Vector3,r:float,h:float,color:Color)->void:
	volumen(p+U*(h*.352),Vector3(r,h*.354,r),color,BLASON)
	perfil(p+U*h*.562,p+U*h*.815,r*.402,r*.327,color.lightened(.22),METAL,8)
	perfil(p+U*h*.787,p+U*h*.868,r*.461,r*.461,ORO,METAL,8)
	perfil(p+U*h*.86,p+U*h,r*.277,r*.338,CABO,ROBLE,7)
	disco(p+U*h,U,r*.338,TRIGO,ROBLE,7)
	if nivel<2:
		nivel=2
		volumen(p+Vector3(-r*.39,h*.506,r*.804),Vector3(.027,.044,.026),MARFIL,VIDRIO)
		nivel=1

func botica()->void:
	caja(Vector3(1.479,1.121,3.285),1.32,.212,.38,MADERA)
	var paleta:=[Color("4ccfb4"),Color("b54164"),Color("5882de"),Color("ffaa3c")]
	for j in 4:
		frasco(Vector3(.973+j*.331,1.228,3.273),.151,.488+.159*(j%2),paleta[j])
		nivel=1
	for j in 3:frasco(Vector3(1.144+j*.371,1.012,3.65),.165,.408,paleta[3-j])
	nivel=0
	# Balanza de dos platillos suspendidos en tres cadenas.
	var p:=Vector3(-1.391,1.014,3.504)
	perfil(p,p+U*.068,.277,.219,HIERRO,METAL,8)
	perfil(p+U*.069,p+U*.813,.069,.035,ORO,METAL,8)
	liston(p+U*.744-X*.613,p+U*.799+X*.613,.069,.086,Z,TRIGO,METAL)
	disco(p+Z*.054+U*.773,Z,.084,ORO,METAL,10)
	for s:int in [-1,1]:
		var q:=p+Vector3(s*.5,.773+s*.022,0)
		perfil(q-U*.516,q-U*.421,.104,.232,ORO,METAL,10)
		disco(q-U*.42,U,.227,REDONDO,METAL)
		nivel=1
		for j in 3:
			perfil(q,q-U*.421+Z.rotated(U,TAU*j/3.)*.221,.012,.012,HIERRO)
		nivel=0
	estante(1)
	estante(-1)
	nivel=2
	for j in 2:
		for k in 4:frasco(Vector3(.952+k*.357,1.08+j*.724,1.59),.12,.463,paleta[(k+j)%4])
	nivel=1
	frutero(Vector3(-1.436,1.092,1.604),0)
	nivel=1
	for j in 3:
		var maceta:=Vector3(-1.926+j*.417,1.817,1.61)
		perfil(maceta,maceta+U*.208,.103,.138,Color("a35539"),ROBLE,8)
		perfil(maceta+U*.186,maceta+U*.249,.161,.161,Color("ce7752"),ROBLE,8)
		disco(maceta+U*.25,U,.149,SOMBRA,ROBLE,8)
		for k in 8:
			var dir:=Z.rotated(U,k*TAU/8.)
			hoja(maceta+U*.229,dir*.187+U*azar(.185,.346),dir,.089,Color("69a951"))
		for k in 3:
			nivel=2
			volumen(maceta+Vector3(azar(-.086,.086),.494,azar(.027,.11)),Vector3(.049,.077,.059),[Color("ff9169"),TRIGO,Color("e5a4e6")][j])
		nivel=1

func estante(lado:int)->void:
	nivel=0
	var p:=Vector3(lado*1.49,0,1.42)
	caja(p+U*1.352,1.541,2.704,.174,SOMBRA)
	for s:int in [-1,1]:
		caja(p+Vector3(s*.71,1.395,.181),.106,2.79,.442,NOGAL)
	for j in 4:
		caja(p+Vector3(0,.322+j*.723,.205),1.49,.092,.503,TABLAS[1])
	nivel=1

func monturas()->void:
	var p:=Vector3(-1.516,1.015,3.513)
	# Fardos con dos vueltas de cuerda y un haz de espigas.
	for j in 3:
		var q:=p+Vector3((j*2-1)*.273 if j<2 else 0.,.155+floorf(j*.5)*.31,0.)
		caja(q,.521,.307,.497,Color("d7a449") if j<2 else TRIGO)
		nivel=1
		for s:int in [-1,1]:
			caja(q+X*s*.153,.037,.323,.51,NOGAL)
		nivel=2
		for k in 4:
			var a:=q+Vector3(0,-.107+k*.073,.251)
			trazo(a-X*.114,a+X*.114,.015,LINO)
		nivel=0
	p=Vector3(1.44,1.017,3.41)
	# Silla de cuero, manta de vivos turquesa, cincha y estribos.
	caja(p+U*.144,.874,.288,.393,NOGAL)
	volumen(p+U*.286,Vector3(.602,.182,.327),Color("297068"))
	volumen(p+U*.423,Vector3(.553,.123,.29),Color("994226"))
	for lado:int in [-1,1]:
		var q:=p+Vector3(lado*.431,.478,0.)
		volumen(q,Vector3(.139,.181,.272),Color("6b3325"))
		nivel=1
		caja(p+Vector3(lado*.223,.294,.301),.078,.356,.044,SOMBRA)
		aro(p+Vector3(lado*.223,.135,.324),Z,.101,.018,ORO,METAL,8)
		nivel=0
	perfil(p-X*.447+U*.544,p-X*.478+U*.753,.086,.042,NOGAL,ROBLE,7)
	disco(p+Vector3(-.478,.754,0.),U,.087,ORO,METAL,8)
	p=Vector3(1.453,.798,1.566)
	nivel=1
	aro(p,Z,.71,.077,NOGAL,ROBLE,16)
	aro(p+Z*.007,Z,.813,.033,HIERRO,METAL,16)
	for j in 10:liston(p,p+X.rotated(Z,TAU*j/10.)*.69,.048,.077,Z,TABLAS[0])
	perfil(p-Z*.118,p+Z*.122,.153,.122,MADERA,ROBLE,8)
	disco(p+Z*.126,Z,.125,ORO,METAL,8)
	var poste:=Vector3(-1.597,0,1.344)
	caja(poste+U*1.098,.15,2.196,.15,NOGAL)
	caja(poste+U*2.014,.899,.125,.173,TABLAS[0])
	for j in 3:aro(poste+Vector3(0,1.544,.118+j*.048),Z,.483,.032,CABO,ROBLE,15)
	nivel=2
	for k in 9:
		var q:=Vector3(-1.673+k*.042,1.219,3.164)
		var d:=Vector3((k-4)*.101,.832+azar(.03,.315),azar(-.142,.04))
		perfil(q,q+d,.013,.011,TRIGO)
		volumen(q+d,Vector3(.048,.126,.045),AMBAR)

func tomo(p:Vector3,h:float,w:float,color:Color)->void:
	caja(p+U*h*.5,w,h,.359,color)
	caja(p+U*(h-.012)-Z*.026,w*.793,.021,.284,MARFIL)
	for a in [.144,.82]:
		caja(p+Vector3(0,h*a,.181),w+.006,.035,.023,ORO,METAL)
	nivel=2
	disco(p+U*h*.56+Z*.186,Z,w*.274,AMBAR,BLASON,4)
	nivel=1

func libreria()->void:
	var paleta:=[Color("633879"),Color("ac4046"),Color("264773"),MARINO,Color("6d363d")]
	for s:int in [-1,1]:
		estante(s)
		for k in 7:
			for j in 3:
				if j==1 and k<3 and s<0:continue
				tomo(Vector3(s*1.487+(k-3)*.179,.369+j*.723,1.627),azar(.363,.639),.158,paleta[(k*3+j)%5])
	var p:=Vector3(-1.345,1.029,3.474)
	nivel=0
	# Libro de consulta con lomo, cantos y hojas curvadas.
	for s:int in [-1,1]:
		var a:=p+U*.063
		var b:=a+Vector3(s*.568,.11,0.)
		liston(a,b,.675,.054,Vector3(-s*.194,1.,0.).normalized(),fondo)
		liston(a+U*.067,b+U*.067,.646,.086,Vector3(-s*.194,1.,0.).normalized(),MARFIL,PIEDRA)
		nivel=1
		var h:=a+U*.119
		var extremo:=b+U*.134
		var medio:=h.lerp(extremo,.503)+U*.06
		for tr in [[h,medio],[medio,extremo]]:
			nivel=1
			var q:Vector3=tr[0]
			var e:Vector3=tr[1]
			cara(q-Z*.324,q+Z*.324,e+Z*.324,e-Z*.324,U,MARFIL,PIEDRA)
			nivel=2
			for j in 6:
				var l:=Vector3(0,.004,-.203+j*.079)
				liston(q.lerp(e,.14)+l,q.lerp(e,.8)+l,.014,.003,U,NOGAL)
		nivel=0
		caja(p+Vector3(s*.391,.098,0),.146,.192,.333,NOGAL)
	p=Vector3(1.352,1.012,3.443)
	for j in 4:tomo(p+X*(j-1.5)*.219,[.576,.704,.524,.639][j],.192,paleta[j])
	for j in 2:
		var a:=Vector3(1.972,1.024,3.377+.268*j)
		var b:=a+U*(.52-.21*j)
		perfil(a,b,.086,.077,MARFIL,PIEDRA,8)
		disco(b,U,.077,MARFIL,PIEDRA,8)
		perfil(b,b+U*.164,.061,.004,AMBAR,VIDRIO)
	for k in 2:
		var inicio:=Vector3(-2.+k*.225,1.092,1.67)
		perfil(inicio,inicio+U*.402,.109,.101,MARFIL,PIEDRA,8)
		perfil(inicio+U*.182,inicio+U*.234,.109,.109,ROJO,ROBLE,8)
		disco(inicio+U*.404,U,.101,LINO,PIEDRA,8)

func frutero(p:Vector3,i:int)->void:
	var color:Color=[Color("d83434"),Color("76ae46"),Color("80529f"),Color("ff9b33")][i]
	nivel=0
	perfil(p,p+U*.195,.214,.331,CABO,ROBLE,10)
	disco(p+U*.175,U,.313,SOMBRA,ROBLE,10)
	perfil(p+U*.16,p+U*.206,.337,.344,MADERA,ROBLE,10)
	volumen(p+U*.248,Vector3(.209,.177,.218),color)
	nivel=1
	for j in 7:
		var q:=p+U*.257+Z.rotated(U,j*TAU/7.)*.221
		volumen(q,Vector3(.112,.117,.119),color.lightened(.072*(j%3)))
		nivel=2
		hoja(q+U*.099,Vector3(.102,.096,.022),Z,.048,Color("599443"))
		nivel=1
	nivel=2
	for j in 3:
		volumen(p+U*.38+X.rotated(U,TAU*j/3.)*.123,Vector3(.114,.114,.114),color.lightened(.13))
	nivel=0

func feria(i:int)->void:
	tinte=[Color("bf354c"),Color("128975"),Color("395c9a"),Color("cd7324")][i]
	tablones(Vector3.ZERO,2.2,.967,1.)
	for s:int in [-1,1]:
		for t:int in [-1,1]:
			var o:=Vector3(s*1.134,0,t*.925)
			caja(o+U*1.2,.098,2.4,.098,SOMBRA)
			caja(o+U*.21,.14,.421,.141,NOGAL)
			caja(o+U*2.047,.134,.077,.136,ORO,METAL)
			liston(o+U*1.909,o+U*2.332-X*(s*.386),.088,.083,Z,NOGAL)
		caja(Vector3(0,2.348,s*.925),2.504,.119,.126,VIGA_OSCURA)
		caja(Vector3(s*1.134,2.372,0),.116,.121,1.916,SOMBRA)
	lienzo(Vector3(0,2.606,-1.123),2.682,2.31,7,.163,.513,.273)
	perfil(Vector3(-1.158,2.337,1.139),Vector3(-1.158,2.12,1.139),.018,.019,HIERRO)
	candil(Vector3(-1.158,1.904,1.139),false)
	for k in 3:
		var p:=Vector3((k-1)*.69,.982,0)
		match i:
			0,1:frutero(p,(k*3+i)%4)
			2:
				frasco(p-Z*.179,.205,.719,[MARINO,ROJO,Color("426bb8")][k])
				frasco(p+Z*.215,.161,.42,[TRIGO,Color("ad5094"),Color("1e8e8d")][k])
				nivel=0
			3:
				caja(p+U*.033,.67,.067,.852,TABLAS[2])
				for j in 3:
					var m:=p+Vector3(0,.188+j*.027,(j-1)*.224)
					volumen(m,Vector3(.313,.139,.128),[Color("de8b37"),TRIGO,Color("bf6925")][j])
					nivel=2
					for q in [-1,0,1]:
						var u:=m+Vector3(q*.136,.132-.019*absf(q),0)
						perfil(u-Z*.066-X*.022,u+Z*.066+X*.022,.014,.012,MARFIL)
					nivel=0

func brotes(p:Vector3,longitud:float,lado:int)->void:
	var inicio:=p
	var cuenta:=maxi(4,roundi(longitud/.182))
	for j in cuenta:
		var u:=float(j)/cuenta
		var d:=Vector3(sin(1.37*j)*.076,-longitud/cuenta,.019*cos(j))
		var q:=inicio+d
		nivel=2
		perfil(inicio,q,.017,.013,Color("4b633c"),ROBLE,4)
		nivel=1
		for s:int in [-1,1]:
			var e:=Vector3(s*azar(.13,.286)+lado*.027,-azar(.116,.23),azar(.072,.149))
			var color:=Color("276048").lerp(Color("99b947"),azar(.06,.93))
			hoja(inicio,e,Z,.111-.043*u,color)
		if j%4==2:
			nivel=2
			var centro:=q+Z*.116+X*(lado*.084)
			for f in 5:
				var e:=U.rotated(Z,TAU*f*.2)
				hoja(centro,e*.079+Z*.027,Z,.036,MARFIL,FLOR)
			disco(centro+Z*.036,Z,.029,TRIGO,METAL,6)
		inicio=q
	nivel=0

func ojo(p:Vector3,r:float)->void:
	disco(p,Z,r,VIGA_OSCURA,ROBLE,20)
	disco(p+Z*.022,Z,r*.876,ORO,METAL,20)
	disco(p+Z*.037,Z,r*.779,Color("ffc473"),VIDRIO,16)
	nivel=1
	for j in 4:
		var e:=U.rotated(Z,PI*j/4.)
		trazo(p+Z*.044-e*r*.742,p+Z*.044+e*r*.742,r*.11,NOGAL)
	disco(p+Z*.048,Z,r*.183,tinte,METAL,8)
	nivel=0

func fachada(i:int,alta:bool)->void:
	tinte=COLORES_CASA[i]
	var h:=5.6 if alta else 4.
	var z:=3.593
	var claro:=tinte.lerp(MARFIL,.291)
	# La cubierta a dos aguas del plano tiene el frente sobre la cota 3,55.
	# Se rellenan los hastiales y se les da un ojo de buey que cambia con la hora.
	for lado:int in [-1,1]:
		var origen:=Vector3(0,h+.054,z*lado)
		var punta:=origen+U*2.267
		var k:=v.size()
		for a in [origen-X*3.031,origen+X*3.031,punta]:
			punto(a,Z*lado,Color("e2c295") if i%2 else Color("e2d1b2"),PIEDRA)
		tri(k,k+1,k+2)
		var d:=Z*(lado*.094)
		caja(origen+d,6.154,.171,.165,NOGAL)
		for s:int in [-1,1]:
			liston(origen+d+X*(s*3.119)-U*.039,punta+d+U*.054,.213,.224,Z,VIGA_OSCURA)
			nivel=1
			liston(origen+d*2.26+X*(s*3.061),punta+d*2.26,.043,.036,Z,TRIGO,METAL)
			liston(origen+d+X*(s*.951),origen+d+X*(s*.951)+U*1.517,.111,.111,Z,NOGAL)
			liston(origen+d+X*(s*2.178),origen+d+X*(s*.948)+U*1.029,.103,.105,Z,NOGAL)
			nivel=0
		if lado==1:ojo(origen+U*.913+Z*.111,.595)
		else:caja(origen+U*1.076+d,.183,2.194,.131,NOGAL)
	# Marquesina curva, postigos, ménsulas y tiradores.
	lienzo(Vector3(0,3.375,3.097),4.779,1.466,9,.474,.209,.267)
	caja(Vector3(0,2.898,4.45),4.578,.108,.127,SOMBRA)
	for s:int in [-1,1]:
		var p:=Vector3(s*2.21,2.809,3.185)
		liston(p,p+Z*1.273,.102,.117,X,NOGAL)
		liston(p-U*.633,p+Z*1.087,.121,.116,X,NOGAL)
		caja(Vector3(s*.772,1.408,3.315),.119,2.791,.128,fondo)
		# Placas de esmalte entre las ventanas.
		nivel=1
		for b:int in [-1,1]:
			var q:=Vector3(s*1.6+b*.628,1.774,3.229)
			caja(q,.233,1.58,.098,tinte)
			for y in [-.552,.552]:caja(q+U*y+Z*.064,.267,.067,.039,HIERRO,METAL)
			nivel=2
			for j in 9:caja(q+Z*.056+U*((j-4)*.116),.195,.077,.028,claro)
			nivel=1
		var asa:=Vector3(s*.162,1.256,3.437)
		disco(asa,Z,.113,HIERRO,METAL,10)
		aro(asa+Z*.031-U*.077,Z,.078,.018,ORO,METAL,8)
		nivel=0
		for lado:int in [-1,1]:
			var a:=Vector3(2.554*s,h-.153,2.743*lado)
			liston(a-U*.68,a-Z*(lado*.673),.121,.114,X,NOGAL)
			caja(a+X*(s*.135),.328,.293,.25,REDONDO,METAL)
		if s==1 or i%2==1:
			brotes(Vector3(2.561*s,h-.02,3.403),1.18 if alta else .91,s)
	if alta:
		caja(Vector3(0,3.396,3.422),4.836,.162,.736,VIGA_OSCURA)
		caja(Vector3(0,4.021,3.777),4.794,.087,.094,NOGAL)
		caja(Vector3(0,3.509,3.77),4.808,.049,.092,ORO,METAL)
		for s:int in [-1,1]:
			caja(Vector3(s*2.332,3.763,3.465),.126,.584,.12,NOGAL)
			caja(Vector3(s*2.332,4.021,3.486),.135,.085,.65,NOGAL)
		for j in 13:
			var p:=Vector3((j-6)*.384,3.743,3.763)
			caja(p,.063,.523,.067,tinte)
			nivel=1
			if j%2==0:
				disco(p+Z*.054,Z,.105,ORO,METAL,4)
			nivel=0
		for s:int in [-1,1]:
			caja(Vector3(s*1.517,3.869,3.801),.81,.169,.26,NOGAL)
			for j in 6:
				nivel=1
				hoja(Vector3(s*1.517+(j-2.5)*.125,3.932,3.874),Vector3(azar(-.22,.22),azar(.159,.291),.124),Z,.094,Color("67833e"))
			nivel=0
		brotes(Vector3(-1.771,3.942,3.939),.818,-1)
	else:
		for s:int in [-1,1]:
			caja(Vector3(s*1.487,3.582,3.191),1.57,.178,.091,tinte)
			nivel=1
			for j in 3:disco(Vector3(s*1.487+(j-1)*.376,3.578,3.252),Z,.078,TRIGO,METAL,4)
			nivel=0

func lonja(i:int)->void:
	# Siete salones menores de 8 × 8. La entrada y el escudo se mantienen.
	tinte=Color("453771") if i else Color("215870")
	for s:int in [-1,1]:
		for l:int in [-1,1]:
			var a:=Vector3(s*3.693,0,l*3.694)
			caja(a+U*4.,.772,7.941,.773,Color("635465"),PIEDRA)
			caja(a+U*.602,.947,1.16,.942,GRIS,PIEDRA)
			for h in [1.203,2.973,7.462]:
				caja(a+U*h,.931,.152,.933,REDONDO,METAL)
			nivel=1
			for h in [1.354,3.085,7.29]:caja(a+U*h,.878,.071,.886,LINO,PIEDRA)
			nivel=0
		var a:=Vector3(s*2.376,6.928,4.121)
		caja(a,.143,1.721,.151,NOGAL)
		liston(a-U*.826,a+X*(s*.993)+U*.657,.149,.129,Z,NOGAL)
		var e:=Vector3(s*4.136,0,0)
		caja(e+U*5.201,.136,4.471,.17,NOGAL)
		for l:int in [-1,1]:
			liston(e+U*4.128,e+Z*l*2.537+U*7.438,.158,.141,X,NOGAL)
		caja(a-U*1.688,.888,1.854,.11,tinte)
		caja(a-U*2.609,.98,.129,.159,ORO,METAL)
		disco(a-U*1.735+Z*.081,Z,.258,AMBAR,BLASON,4)
		brotes(Vector3(s*3.812,7.489,4.158),2.508+s*.632,s)
		brotes(Vector3(s*3.565,7.479,4.141),1.669,s)
	caja(Vector3(0,7.435,0),8.399,.2,8.391,NOGAL)
	caja(Vector3(0,7.281,0),8.298,.097,8.29,ORO,METAL)
	caja(Vector3(0,6.165,4.147),6.722,.144,.191,NOGAL)
	ojo(Vector3(0,6.79,4.146),.521)

func orientacion(oficios:Array)->void:
	# El tablero da al palacio. El reverso da a la llegada del puente sur.
	# Las flechas se calculan con los destinos, mirando al norte.
	for k in 4:
		var i:int=[3,1,0,2][k]
		var centro:=Vector3(0,2.451-k*.427,.141)
		caja(centro,3.137,.409,.096,FONDOS[i])
		caja(centro+U*.191+Z*.055,3.103,.021,.023,ORO,METAL)
		caja(centro+Z*.066-X*1.491,.104,.344,.047,TINTES[i])
		var dir:=Vector2(float(oficios[i][0]),51.-float(oficios[i][2])).normalized()
		var rumbo:=X*dir.x+U*dir.y
		var fin:=centro+Z*.096+X*1.288+rumbo*.157
		trazo(fin-rumbo*.292,fin,.049,MARFIL,BLASON)
		for s:int in [-1,1]:trazo(fin,fin-rumbo*.126+Z.cross(rumbo)*s*.105,.047,MARFIL,BLASON)
		nivel=0
		letra(centro+Z*.085-X*.098,.239,OFICIOS[i],MARFIL)
		nivel=0
	for s:int in [-1,1]:
		caja(Vector3(s*1.701,1.501,.13),.128,2.761,.128,NOGAL)
		for y in [.716,2.812]:caja(Vector3(s*1.701,y,0),.278,.138,.391,ORO,METAL)
		perfil(Vector3(s*1.902,3.11,.194),Vector3(s*1.902,2.68,.194),.032,.032,ORO)
		candil(Vector3(s*1.902,2.566,.194),false)
	nivel=1
	for k in 6:
		var p:=Vector3(1.-k%3,1.35+floorf(k/3.)*.85,-.134)
		for j in 3:
			var q:=p+U*(.107-j*.076)
			caja(q,.374-.038*j,.019,.014,NOGAL)
		disco(p+Vector3(-.169,-.116,-.019),-Z,.069,ROJO,METAL,8)
		disco(p+Vector3(0,.19,-.017),-Z,.028,ORO,METAL,6)
	nivel=0
