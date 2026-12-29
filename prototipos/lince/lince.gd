extends "res://juego3d/jugador/montura.gd"
## Feral Wars · Lince real. Montura articulada, en unidades y coordenadas del juego.
## Usa los clips originales de monta. Ajusta cadera, rodillas, tobillos y riendas al arnés.
const MALLA := preload("res://prototipos/lince/lince_real.glb")
const ASIENTO := 1.315
const APOYO := Vector3(.516,1.098,.083)
# Alcance en bloques del muslo y la canilla del Maine Coon de referencia.
const ALCANCE_BASE := .6126
const VELOCIDAD_GALOPE := 7.2
const VELOCIDAD_TROTE := 2.4
var galope := 0.
var longitud := 0.
var apoyo_lento := 0.
var balance := 0.
var impulso_atras := 0.
var va_rapido := 0.
var desplazamiento := 0.
var jinete
var cuerpo: Node3D
var cabeza: Node3D
var fase := 0.0
var peso := 0.0
var postura := Transform3D.IDENTITY
var patas := []
var correas := ImmediateMesh.new()
var cuero := StandardMaterial3D.new()
var palma := Vector3(.18,1.72,.525)
var estribos := {}
var material_pelo := ShaderMaterial.new()
var control_patas := {}
var apareciendo := false

func malla_base() -> PackedScene:
	return MALLA

func perfil_apoyo(clave:String) -> Vector3:
	return HUELLAS[clave]

func largo_paso(v:float) -> float:
	return clampf(.6+v*(5./12.),1.12,4.12)

func cargar(m: String, _material: ShaderMaterial = null) -> void:
	id = m
	var raiz: Node3D = malla_base().instantiate()
	add_child(raiz)
	var partes_locales := {}
	var reposos := {}
	material_pelo.shader = preload("res://prototipos/lince/manto.gdshader")
	apareciendo = is_instance_valid(jinete) and not aislado
	if apareciendo: material_pelo.set_shader_parameter("borde_luz", global_position.y - .1)
	for a in raiz.find_children("*","Node3D",true,false):
		partes_locales[str(a.name)] = a
		reposos[str(a.name)] = a.transform
		if a is MeshInstance3D: a.material_override = material_pelo
	cuerpo = partes_locales.cuerpo
	cabeza = partes_locales.cabeza
	partes_locales.parpados.visible = false
	nodos = partes_locales
	base = reposos
	_cuadros.append(raiz)
	_partes.append(partes_locales)
	_reposo.append(reposos)
	_rng.randomize()
	process_priority = 12
	asiento.origin.y = ASIENTO - .41
	for clave in ["delD","delI","traD","traI"]:
		var delantera: bool = clave.begins_with("del")
		var a: Node3D = partes_locales[clave+"_brazo"]
		var b: Node3D = partes_locales[clave+"_ante"]
		var pie: Node3D = partes_locales[clave+"_pie"]
		var fin: Node3D = pie if delantera else partes_locales[clave+"_corvejon"]
		var reposo := global_transform.affine_inverse()*pie.global_transform
		var polo := Vector3(0,0,-1 if delantera else 1)
		patas.append([a,b,fin,pie,reposo.origin,b.position,fin.position,pie.position,polo,0.0 if clave in ["delD","traI"] else .5,clave])
	var riendas := MeshInstance3D.new()
	riendas.name = "Riendas"
	riendas.mesh = correas
	cuero.albedo_color = Color("552d24")
	cuero.cull_mode = BaseMaterial3D.CULL_DISABLED
	riendas.material_override = cuero
	add_child(riendas)

static func articulacion(origen: Vector3, meta: Vector3, a: float, b: float, polo: Vector3) -> Vector3:
	var seg := meta-origen
	var eje := seg.normalized()
	var d := clampf(seg.length(),absf(a-b)+.0001,a+b-.0001)
	var x := (a*a-b*b+d*d)/(2.0*d)
	return origen + eje*x + polo.slide(eje).normalized()*sqrt(maxf(0,a*a-x*x))

# Desfase de llegada, fracción de apoyo, posición de la huella por pata.
const HUELLAS := {
	"traD":Vector3(.000,.232,-.085), "traI":Vector3(.111,.228,.038),
	"delI":Vector3(.487,.245,-.028), "delD":Vector3(.601,.235,.085)
}
var aire := 0.
var largo := 0.
var cabeceo := 0.
var velocidad_anterior := 0.
var aceleracion := 0.
var impulso := 0.
var frontal := Transform3D.IDENTITY
var trasero := Transform3D.IDENTITY
var nodos: Dictionary
var base: Dictionary
var rumbo := 0.
var diferencia := 0.
var aislado := false
var arranque := 0.
var angulo_cola := -.10
var oscilacion := 0.

func animar(anda: bool, dt: float, _vuelo := false, _subiendo := false) -> bool:
	var v:=0.
	if anda:
		if jinete is CharacterBody3D:
			var real: Vector3 = jinete.get_real_velocity()
			v = Vector2(real.x, real.z).length()
			if v > 16.: v = Vector2(jinete.velocity.x, jinete.velocity.z).length()
		else:
			# El remoto interpola el estado del servidor y ya calcula su rapidez visual.
			v = clampf(jinete._rapidez, 0., 16.)
	if not aislado:
		var actual := global_basis.get_euler().y
		diferencia = lerpf(diferencia, clampf(angle_difference(rumbo,actual)*2.4,-1.,1.),1.-exp(-9.*dt))
		rumbo = actual
		_t_ruido -= dt
		if _t_ruido <= 0.:
			_t_ruido = _rng.randf_range(RUIDO_CADA.x,RUIDO_CADA.y)
			if is_inside_tree(): Son.ef("montura_"+_especie(),global_position+Vector3.UP*.8,-2.)
	return avanzar(v,dt)

static func _suave(x:float)->float:
	x=clampf(x,0.,1.)
	return x*x*x*(10.+x*(-15.+6.*x))

func avanzar(v: float, dt: float) -> bool:
	_reloj += dt
	var antes := fase
	# El avance físico gobierna el ciclo. A 7,2 bloques/s hay dos zancadas por segundo.
	var objetivo:=clampf(v/1.22,0.,1.)
	arranque=move_toward(arranque,objetivo,dt*(5.5 if v>0. else 4.6))
	peso=smoothstep(0.,1.,arranque)
	aceleracion=lerpf(aceleracion,clampf((v-velocidad_anterior)/maxf(.001,dt)*.035,-1.,1.),1.-exp(-14.*dt))
	velocidad_anterior=v
	if v>.01:
		va_rapido=move_toward(va_rapido,smoothstep(2.52,5.72,v),dt*6.4 if peso>.04 else 1.)
		longitud=largo_paso(v)
		desplazamiento=v*dt
		fase=fposmod(fase+desplazamiento/longitud,1.)
	elif peso==0.:
		fase=.105
		va_rapido=0.
		longitud=1.12
	galope=va_rapido
	var onda:=TAU*fase
	impulso_atras=sin(onda-1.06)
	apoyo_lento=cos(2.*(onda-1.20))
	balance=sin(onda-.94)
	largo=(cos(onda-2.66)+.095*sin(2.*onda-.87))*galope
	aire=lerpf(-.5*apoyo_lento,cos(2.*(onda-2.563)),galope)
	cabeceo=lerpf(.235*balance,cos(onda-4.21),galope)
	impulso=impulso_atras*galope
	_actualizar_gesto(dt)
	_columna()
	for pata in patas:_zancada(pata)
	_rostro()
	_rabo(dt)
	return v>.5 and (antes>fase or (antes<.487 and fase>=.487))

func _columna():
	var respira:=.012*(sin(_reloj*2.13)+.24*sin(_reloj*3.87-.3))*(1.-.82*peso)
	var torsion:=sin(TAU*(fase-.082))*peso*(1.-.26*galope)
	var lateral:=.008*sin(_reloj*1.71)+.015*torsion
	var cabeceo_silla:=.052*peso*cabeceo-.065*aceleracion+.033*olfatea-.028*sorpresa
	var giro:=Basis.from_euler(Vector3(cabeceo_silla,.014*torsion,lateral-.085*diferencia))
	var punto:=Vector3(0,1.06,0)
	# El asiento describe un arco corto. La zona lumbar recoge primero y las escápulas ceden después.
	var altura:=respira+peso*(.036*aire+.024*impulso-.031*galope)-.032*olfatea-.055*bravo-.043*absf(aceleracion)
	var offset:=Vector3(.73*respira+.016*torsion,altura,.021*peso*sin(TAU*(fase-.383))-.014*aceleracion)
	postura=Transform3D(giro,punto-giro*punto+offset)
	cuerpo.transform=postura*base.cuerpo
	var ext:=.119*largo*peso
	var eleva:=peso*(galope*(.078*cos(TAU*(fase-.174))-.036)-.009*apoyo_lento)
	var pelvis:=peso*(galope*(.078*cos(TAU*(fase-.634))-.005)-.008*apoyo_lento)
	var ondula:=peso*cos(TAU*(fase-.038))
	nodos.pecho.position=base.pecho.origin+Vector3(.011*torsion,respira+eleva-.053*olfatea-.075*bravo+.037*sorpresa,ext+.02*olfatea)
	nodos.pecho.rotation=Vector3(peso*(.085*cabeceo-.083*largo)+.117*olfatea-.074*sorpresa,.042*curioso+.041*torsion,.032*ondula)
	nodos.grupa.position=base.grupa.origin+Vector3(-.016*torsion,pelvis,-1.04*ext)
	nodos.grupa.rotation=Vector3(.175*peso*galope*cos(TAU*(fase-.376))-.043*aceleracion,-.042*torsion,-.029*ondula)
	frontal=cuerpo.transform*nodos.pecho.transform
	trasero=cuerpo.transform*nodos.grupa.transform
	var inclina:=peso*(.088+.108*galope)+.056*aceleracion-.78*cabeceo_silla+.018*peso*sin(TAU*(fase-.325))
	asiento=postura*Transform3D(Basis(Vector3.RIGHT,inclina),Vector3(0,ASIENTO,0))*Transform3D(Basis.IDENTITY,Vector3.DOWN*.41)
	for s in [-1.,1.]:
		var tela:Node3D=nodos["manta_d" if s>0. else "manta_i"]
		tela.rotation=Vector3(peso*(.094+.151*galope+.078*sin(TAU*(fase-.28-.047*s))+.028*galope*aire),0.,s*(.074+.197*peso-.063*peso*largo))

func _zancada(pata:Array) -> void:
	var a:Node3D=pata[0]
	var b:Node3D=pata[1]
	var fin:Node3D=pata[2]
	var pie:Node3D=pata[3]
	var q:Vector3=pata[4]
	var u:Vector3=pata[5]
	var w:Vector3=pata[6]
	var h:Vector3=pata[7]
	var clave:String=pata[10]
	var delante:=fin==pie
	var lateral:=1. if clave.ends_with("D") else -1.
	var huella:Vector3=perfil_apoyo(clave)
	# El trote diagonal y el galope rotatorio tienen huellas y tiempos propios.
	var f:=fposmod(fase-huella.x,1.)
	var contacto:=huella.y
	var x:=clampf((f-contacto)/(1.-contacto),0.,1.)
	var curva:=sin(PI*x)
	var vertical:=curva*curva
	var sesgo:=(.024 if delante else -.021)*vertical
	var arco:=x+.0068*sin(TAU*x)-.0051*sin(TAU*x*2.)
	var avance:=huella.z+longitud*(contacto*.5-f+_suave(arco+sesgo))
	var elevar:=vertical*(.281 if delante else .199)+(.080 if delante else .059)*pow(sin(TAU*x),2.)
	elevar*=1.+(.234 if delante else -.065)*sin(TAU*x)
	var salida:=_suave((f-contacto+.081)/.204)
	var soltar:=_suave((x-.174)/(.527 if delante else .497))
	var estirar:=_suave((x-.458)/.264)*(1.-_suave((x-.749)/.204))
	var angulo:=(.938 if delante else .711)*salida*(1.-soltar)-(.192 if delante else .133)*estirar
	var lento:=fposmod(fase-float(pata[9]),1.)
	var apoyo:=.426
	var u_lento:=clampf((lento-apoyo)/(1.-apoyo),0.,1.)
	var levanta:=pow(sin(PI*u_lento),2.)
	var suelta:=_suave((lento-apoyo+.07)/.182)*(1.-_suave((u_lento-.135)/.563))
	angulo=lerpf((.477 if delante else .34)*suelta,angulo,galope)*peso
	avance=lerpf(longitud*(apoyo*.5-lento+_suave(u_lento)),avance,galope)
	elevar=lerpf((.166 if delante else .116)*levanta,elevar,galope)
	vertical=lerpf(levanta,vertical,galope)
	# La muñeca inicia el retorno antes de levantar el codo.
	# El desfase empieza después de soltar los dedos para no arrastrar el apoyo.
	var recoge_mano:=_suave(x/.203)*(1.-_suave((x-.32)/.29))
	if delante:
		avance+=.207*recoge_mano*galope
		elevar*=1.-.583*recoge_mano*galope
		angulo*=1.-.32*recoge_mano*galope
	var giro_pie:=Basis(Vector3.RIGHT,angulo)
	var puntera:=Vector3(0,-.154,.24)
	var extremo:=puntera if angulo>=0. else Vector3(0,-.154,-.098)
	var corr:=extremo-giro_pie*extremo
	corr.y*=1.-.39*vertical*peso
	var garra:=Vector3(0,-.136,.277)
	corr.y=maxf(corr.y,-.154-(giro_pie*garra).y-elevar*peso)
	corr.z*=1.-lerpf(_suave(u_lento/.489),_suave(x/.431),galope)
	var separar:=_suave(x/.196)*(1.-_suave((x-.21)/.297)) if delante else _suave((x-.343)/.339)*(1.-_suave((x-.773)/.227))
	var lado_pie:=lateral*(-.103 if delante else .244)*separar*galope
	q+=Vector3(lado_pie,elevar,avance)*peso+corr
	var flexion:=lerpf(.64*sin(TAU*(lento-.248)),sin(TAU*(f-.188)),galope)
	var talon:=Basis(Vector3.RIGHT,peso*(.419*flexion+.092*galope*sin(2.*TAU*(f-.272))-.147))
	if aceleracion<0. and peso<1.:
		var recoge:=sin(PI*peso)*minf(1.,-aceleracion*2.)
		q.y+=recoge*(.012 if delante else .078)
		q.z+=recoge*(.087 if delante else -.025)
	var destino:=q if delante else q-talon*h
	var origen:=frontal if delante else trasero
	var raiz:Vector3=origen*base[a.name].origin
	var carga:=lerpf(cos(TAU*(lento-.21)),cos(TAU*(f-.139)),galope)
	var adelante:=lerpf(.56*cos(TAU*(lento-.006)),cos(TAU*(f-.901)),galope)
	var brazo:=(.163 if delante else .094)*adelante
	var baja:=-.023*carga+.009*galope*cos(TAU*2.*(f-.035))
	raiz+=Vector3(lateral*.014*vertical,baja,brazo)*peso
	# La escápula se desliza bajo el petral, delante del estribo.
	# El corvejón se mantiene por detrás de la cincha al adelantar la rodilla.
	var guardia:=0.
	if delante:
		guardia=1.-smoothstep(.48,1.07,q.z)
		var umbral:=.708+.039*guardia
		var control:=.5*(umbral-raiz.z+sqrt(pow(umbral-raiz.z,2.)+.0016))
		raiz.z+=control*peso
		raiz.x-=lateral*.021*guardia*peso
		raiz.y+=.039*guardia*peso
		var freno:=maxf(0.,-aceleracion)*guardia*peso
		raiz.z+=.118*freno
		raiz.x-=.087*lateral*freno
	else:
		var retroceso:=.5*(raiz.z+.661+sqrt(pow(raiz.z+.661,2.)+.0025))
		raiz.z-=retroceso*peso
	var tramo:=destino-raiz
	var exceso:=tramo.length()-u.length()-w.length()+.023
	var margen:=.18
	if exceso > -margen:
		var c:=exceso+margen
		raiz+=tramo.normalized()*(c*c/(4.*margen) if exceso<margen else exceso)
	a.position=origen.affine_inverse()*raiz
	var polo:=Vector3(lateral*(.055+.718*guardia*peso*(1.-.41*maxf(0.,-aceleracion)) if delante else .119),0.,-1. if delante else 1.)
	var medio:=articulacion(raiz,destino,u.length(),w.length(),polo)
	var mat:=global_basis
	a.global_basis=mat*Basis(Quaternion(u.normalized(),(medio-raiz).normalized()))
	b.global_basis=mat*Basis(Quaternion(w.normalized(),(destino-medio).normalized()))
	if not delante:fin.global_basis=mat*talon
	pie.global_basis=mat*giro_pie
	control_patas[clave]=[f,(global_transform.affine_inverse()*pie.global_position).distance_to(q),contacto]
# Reacciones. Los valores de cada gesto se interpolan y pueden coexistir con la carrera.
var curioso := 0.
var sorpresa := 0.
var calma := 0.
var bravo := 0.
var olfatea := 0.
var bostezo := 0.
var cerrar := 0.
var reojo := 0.
var orejas := 0.
var lado := -1.
var tics := 0.
var tiempo := 0.
var modo := "atento"
var automatico := true
var siguiente := 1.8
var fatiga := 0.
var agita := 0.
var reaccion := 0.
var ciclo := 0
var mirada_vertical := 0.
var parpadeo := -1.
var rapido := false

func reaccionar(gesto:String, direccion:float=-1.) -> void:
	if gesto not in ["atento","curioso","alerta","tranquilo","olfato","bostezo","enfado"]:return
	modo=gesto
	lado=signf(direccion) if direccion!=0. else -1.
	tiempo=0.
	siguiente=_rng.randf_range(2.15,3.85) if gesto!="bostezo" else 3.0
	agita=1.

func _actualizar_gesto(dt:float):
	tiempo+=dt
	if automatico:
		if peso>.25:
			rapido=true
			tiempo=0.
		elif rapido:
			rapido=false
			reaccionar("alerta",1.)
		elif tiempo>siguiente:
			var orden:=["curioso","olfato","alerta","tranquilo","bostezo","atento","enfado","curioso","tranquilo"]
			reaccionar(orden[ciclo%orden.size()],lado * -1.)
			ciclo+=1
	var suave:=1.-exp(-6.6*dt)
	var chispa:=1.-exp(-14.*dt)
	var sentado:=1.-peso
	var activo:=sentado*(1.-smoothstep(1.28,2.05,tiempo))
	curioso=lerpf(curioso,lado*activo if modo=="curioso" else 0.,suave)
	sorpresa=lerpf(sorpresa,activo if modo=="alerta" else 0.,chispa)
	olfatea=lerpf(olfatea,activo if modo=="olfato" else 0.,suave)
	bravo=lerpf(bravo,activo if modo=="enfado" else 0.,suave)
	calma=lerpf(calma,activo if modo=="tranquilo" else 0.,suave)
	var abre:=smoothstep(.15,.98,tiempo)*(1.-smoothstep(1.09,1.83,tiempo))
	bostezo=lerpf(bostezo,abre*sentado if modo=="bostezo" else 0.,chispa)
	agita=move_toward(agita,0.,dt*1.3)
	fatiga=lerpf(fatiga,peso,1.-exp(-dt*(.82 if peso>fatiga else .46)))
	_t_parpadeo-=dt
	if _t_parpadeo<0.:
		_t_parpadeo=_rng.randf_range(2.25,4.76)
		parpadeo=0.
	if parpadeo>=0.:
		parpadeo+=dt
		if parpadeo>.255:parpadeo=-1.
	cerrar=smoothstep(0.,.083,parpadeo)*(1.-smoothstep(.106,.249,parpadeo))
	cerrar=maxf(cerrar,maxf(calmado(),smoothstep(.12,.77,bostezo)))
	_t_oreja-=dt
	if _t_oreja<=0.:
		_t_oreja=_rng.randf_range(1.1,3.75)
		_oreja=.0
		_cual_oreja=_rng.randi_range(0,1)
	if _oreja>=0.:
		_oreja+=dt
		if _oreja>.39:_oreja=-1.
	_t_mirada-=dt
	if _t_mirada<=0.:
		_mirada_meta=_rng.randf_range(-1.,1.)
		_t_mirada=_rng.randf_range(.65,2.43)
	var vigila:=lado*activo if modo=="curioso" or modo=="alerta" else .41*_mirada_meta*sentado
	reojo=lerpf(reojo,vigila*(1.-.70*smoothstep(.3,.58,tiempo)),1.-exp(-24.*dt))
	_mirada=lerpf(_mirada,vigila*(1.-bostezo)*(1.-bravo),suave)
	mirada_vertical=lerpf(mirada_vertical,.018*sorpresa-.023*olfatea,chispa)
	tics=sin(_reloj*16.4)*olfatea

func calmado()->float:
	return calma*(.36+.85*smoothstep(.34,.70,tiempo)*(1.-smoothstep(1.02,1.45,tiempo)))

func _rostro():
	var respira:=sin(_reloj*2.13-.32)
	var vaiven:=sin(TAU*(fase-.283))
	var acompasa:=peso*(.041*vaiven+.009*aire-.059*aceleracion)
	var sube:=-.23*bostezo-.117*sorpresa+.44*olfatea+.087*bravo+.05*calma-.083*absf(curioso)+.033*tics
	var angulo:=sube+.029*respira+.029*peso+acompasa
	var lado_cabeza:=.39*_mirada+.044*sin(_reloj*1.74)*(1.-.56*peso)+.018*peso*sin(TAU*(fase-.24))+.22*diferencia
	var ladeo:=-.32*curioso+.095*_mirada-.035*respira
	# El cuello absorbe el balanceo para conservar la línea de visión.
	cabeza.position=base.cabeza.origin+Vector3(.033*_mirada,.038*sorpresa-.116*olfatea+.05*bostezo-.112*peso-.061*bravo+.014*respira,.048*olfatea+.056*peso)
	var nuca:=frontal*cabeza.position
	var horizonte:=1.247-.077*galope+.031*galope*cos(TAU*(fase-.295))+.012*aire+.008*respira
	nuca.y=lerpf(nuca.y,horizonte,.817*peso)
	nuca.z=lerpf(nuca.z,1.045+.059*galope+.082*largo,.76*peso)
	cabeza.position=frontal.affine_inverse()*nuca
	cabeza.basis=frontal.basis.inverse()*Basis.from_euler(Vector3(angulo,lado_cabeza,ladeo))
	var par:=sin(_reloj*8.8-.3)
	var apertura:=.012+.012*respira+.718*bostezo+.255*bravo+.061*sorpresa+fatiga*(.105+.012*par)+.016*olfatea*(1.+tics)
	nodos.mandibula.rotation.x=apertura-.176*(1.-smoothstep(.036,.251,apertura))
	nodos.garganta.scale.y=maxf(.002,apertura*1.07)
	nodos.parpados.visible=cerrar>.91
	nodos.parpados.scale.y=1. if cerrar>.91 else .002
	var redondo:=1.+.41*absf(curioso)+.67*sorpresa-.22*bravo-.15*peso-.26*calma
	for i in 2:
		var s:=1. if i==0 else -1.
		var l:="a" if i==0 else "b"
		var ojo:Node3D=nodos["ojo_"+l]
		var iris:Node3D=nodos["iris_"+l]
		var pupila:Node3D=nodos["pupila_"+l]
		var ceja:Node3D=nodos["ceja_"+l]
		var oreja:Node3D=nodos["oreja_"+l]
		var mechon:Node3D=nodos["pincel_"+l]
		var pelos:Node3D=nodos["bigote_"+l]
		ojo.scale.y=maxf(.002, (1.-cerrar)*redondo) if cerrar<=.91 else .002
		ojo.visible=cerrar<=.91
		var dx:=.026*reojo+.008*absf(curioso)*s
		iris.position=base[iris.name].origin+Vector3(dx,mirada_vertical*.34,-.398*s*dx)
		pupila.scale.x=1.+1.19*sorpresa+.88*absf(curioso)-.27*bravo-.20*peso
		pupila.position.z=base[pupila.name].origin.z+.008*sorpresa+.006*absf(curioso)
		var alza:=.036*sorpresa+.022*absf(curioso)+.021*s*curioso-.015*bravo-.022*cerrar
		ceja.position=base[ceja.name].origin+Vector3(0,alza,.008)
		ceja.rotation.z=s*(.258*bravo-.291*sorpresa-.159*absf(curioso)+.079*cerrar)
		var sacude:=0.
		if i==_cual_oreja:
			sacude=smoothstep(0.,.121,_oreja)*(1.-smoothstep(.122,.36,_oreja))
		var r:=.044*sin(_reloj*2.8+s)+.087*peso*sin(TAU*fase-.81-.31*s)
		var atenta:=maxf(0.,s*_mirada)
		oreja.rotation=Vector3(r-.48*sacude-peso*(.189+.314*galope)-.79*bravo-.21*calma+.20*sorpresa-.25*bostezo+.18*atenta,
			.54*_mirada-.16*s*sorpresa+s*.25*bravo,s*(-.47*bravo-.20*peso+.28*sorpresa-.21*calma-.15*bostezo-.26*sacude-.14*atenta))
		mechon.rotation=Vector3(.16*peso*sin(TAU*fase-1.53)+.043*peso*aire-.27*sacude+.12*respira,0.,s*.114*sin(_reloj*4.4+s))
		pelos.rotation=Vector3(.056*respira+.088*tics-.109*bravo+.062*peso*sin(TAU*fase-.87),s*(.45*peso-.24*sorpresa-.22*bravo),s*(.09*par+.18*sorpresa-.27*calma-.15*bostezo))

func _rabo(dt:float):
	var alerta:=.37*sorpresa+.17*absf(curioso)-.15*bravo-.093*calma
	var quieta:=-.092+alerta+.032*sin(_reloj*2.07)
	var correr:=.226+.146*galope+.097*sin(TAU*(fase-.272))-.48*trasero.basis.get_euler().x
	var meta:=lerpf(quieta,correr,peso)+.126*aceleracion
	angulo_cola=lerpf(angulo_cola,meta,1.-exp(-19.*dt))
	var lado_base:=-.17*_mirada+.067*sin(1.72*_reloj)*(1.-peso)+.055*peso*cos(TAU*fase)+.28*diferencia
	oscilacion=lerpf(oscilacion,lado_base,1.-exp(-10.*dt))
	var gesto:=agita*sin((1.-agita)*TAU)
	nodos.cola.rotation=Vector3(angulo_cola,oscilacion,0.)
	for i in 3:
		var parte:Node3D=nodos[["cola_media","cola_punta","borla"][i]]
		var fi:=float(i)
		var retardo:=sin(TAU*(fase-.327-.063*fi))
		var vaiven:=.052*peso*retardo+.022*sin(2.1*_reloj-.38*fi)*(1.-peso)
		var toque:=(.052+.026*fi)*gesto+.051*bravo*sin(11.*_reloj-fi*.3)
		parte.rotation=Vector3(vaiven+.066*peso+.041*alerta,.29*oscilacion+toque,0.)

func _process(_dt: float):
	if apareciendo:
		apareciendo = _reloj < .235
		var alto := global_position.y - .10 + 2.59 * smoothstep(.035,.235,_reloj)
		material_pelo.set_shader_parameter("borde_luz", alto if apareciendo else 1e8)
		if _reloj < .075: return
	if not is_instance_valid(jinete) or jinete._montura != self or not is_instance_valid(jinete.vivo): return
	var v = jinete.vivo
	if not v.montado: return
	var sk: Skeleton3D = v._esq
	var rel := global_transform.affine_inverse() * sk.global_transform
	for k in [-1,1]:
		_pierna(sk,rel,k,"D" if k == 1 else "I")
	if apareciendo and _reloj < .196: return
	palma = rel * (sk.get_bone_global_pose(sk.find_bone("ManoD")) * Vector3(-.016,-.084,.042))
	_riendas()

func _girar(sk: Skeleton3D, rel: Transform3D, i: int, seg: int, hacia: Vector3) -> void:
	var pose := sk.get_bone_global_pose(i)
	var eje := (sk.get_bone_global_pose(seg).origin-pose.origin).normalized()
	var d := (rel.basis.inverse()*hacia).normalized()
	var padre := sk.get_bone_global_pose(sk.get_bone_parent(i)).basis.orthonormalized()
	sk.set_bone_pose_rotation(i,(padre.inverse()*Basis(Quaternion(eje,d))*pose.basis.orthonormalized()).get_rotation_quaternion())

func _pierna(sk: Skeleton3D,rel: Transform3D,s: int,l: String) -> void:
	var fem := sk.find_bone("Muslo"+l)
	var tib := sk.find_bone("Canilla"+l)
	var pie := sk.find_bone("Pie"+l)
	var dedo := sk.find_bone("Garra"+l)
	if mini(mini(fem,tib),mini(pie,dedo)) < 0: return
	var o := rel * sk.get_bone_global_pose(fem).origin
	var r := rel * sk.get_bone_global_pose(tib).origin
	var a := rel * sk.get_bone_global_pose(pie).origin
	var muslo := o.distance_to(r)
	var canilla := r.distance_to(a)
	# En la variante más pequeña, acercar el pie al borde interior del estribo evita estirar
	# la rodilla hasta el tope al subir la cadera. Conserva la altura y el talón.
	var ancho := clampf(APOYO.x * (muslo + canilla) / ALCANCE_BASE, .478, APOYO.x)
	var meta := postura * Vector3(ancho*s,APOYO.y,APOYO.z)
	if apareciendo:
		meta = a.lerp(meta, smoothstep(.075,.187,_reloj))
	var codo := articulacion(o,meta,muslo,canilla,Vector3(.95*s,.20,1.12))
	_girar(sk,rel,fem,tib,codo-o)
	_girar(sk,rel,tib,pie,meta-codo)
	_girar(sk,rel,pie,dedo,postura.basis * Vector3(.16*s,-.35,1.))
	estribos[l] = meta.distance_to(rel*sk.get_bone_global_pose(pie).origin)

func _riendas():
	correas.clear_surfaces()
	var cr := global_transform.affine_inverse()*cabeza.global_transform
	for s in [-1,1]:
		var aro := cr*Vector3(.497*s,.032,.156)
		var salida := cr*Vector3(.535*s,.091,-.08)
		var control := postura*Vector3(.48*s,1.51,.441)
		correas.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
		for i in 17:
			var t := i/16.0
			var centro := aro.bezier_interpolate(salida,control,palma,t)
			var costado := Vector3(.011*s,.013,-.003)
			for a in [1,-1]:
				correas.surface_set_normal(Vector3(s,.65,0).normalized())
				correas.surface_add_vertex(centro+costado*a)
		correas.surface_end()
