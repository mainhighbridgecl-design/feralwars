extends "res://prototipos/zancada.gd"
## Dragón Esmeralda. La física de vuelo sigue en jugador3d.
const MONTURA:=preload("res://prototipos/dragon_esmeralda/dragon_esmeralda.glb")
const PASO:={
	"traI":Vector3(.0,.204,-.094),"traD":Vector3(.163,.20,-.009),
	"delI":Vector3(.471,.202,.038),"delD":Vector3(.611,.204,.096)
}
const SEGMENTOS:=["cola","cola_media","cola_punta","anillo1","anillo2","anillo3","anillo4","anillo5","anillo6","borla"]
var extension:=0.
var rugido:=0.
var elevar_alas:=0.
var en_aire:=false
var ascendiendo:=false
var aproxima:=0.
var ultimo_rumbo:=0.

func cargar(m:String, material:ShaderMaterial=null)->void:
	dragon=true
	super.cargar(m,material)
	if not aislado:
		for l in ["a","b"]:
			var e:=_estela()
			nodos["punta_"+l].add_child(e)
			_estelas.append(e)
	_alas()

func malla_base()->PackedScene:
	return MONTURA

func perfil_apoyo(clave:String)->Vector3:
	return PASO[clave]

func animar(anda:bool,dt:float,vuela_ahora:=false,sube:=false)->bool:
	en_aire=vuela_ahora
	ascendiendo=vuela_ahora and sube
	aproxima=0.
	if en_aire and not sube and jinete is CharacterBody3D and not jinete._sin_suelo:
		var distancia:float=jinete.global_position.y-(jinete._techo_vuelo-jinete.ALTURA_VUELO)
		aproxima=1.-smoothstep(.03,.58,distancia)
	return super.animar(anda,dt,vuela_ahora,sube) and not en_aire

func avanzar(v:float,dt:float)->bool:
	extension=move_toward(extension,1. if en_aire else 0.,dt*(3.45 if en_aire else 2.73))
	elevar_alas=smoothstep(0.,1.,extension)
	recogida=move_toward(recogida,1.-aproxima if en_aire else 0.,dt*5.9)
	aleteo=move_toward(aleteo,1. if ascendiendo else 0.,dt*3.78)
	var antes:=batido
	batido=fposmod(batido+dt*TAU*lerpf(.59,1.83333,aleteo),TAU)
	if antes<PI and batido>=PI and aleteo>.52 and not aislado and is_inside_tree():
		Son.ef("aleteo",global_position+Vector3.UP*1.2,-1.)
	var paso:=super.avanzar(v,dt)
	_alas()
	return paso and not en_aire

func reaccionar(gesto:String,direccion:float=-1.):
	if gesto=="rugido":
		modo=gesto
		tiempo=0.
		siguiente=3.1
		return
	super.reaccionar(gesto,direccion)

func _actualizar_gesto(dt:float):
	super._actualizar_gesto(dt)
	if automatico and not aislado and peso<.08 and _t_ruido<=.59 and _t_ruido+dt>.59:
		reaccionar("rugido")
	var grito:=smoothstep(.16,.641,tiempo)*(1.-smoothstep(1.61,2.21,tiempo))
	rugido=lerpf(rugido,grito*(1.-peso) if modo=="rugido" else 0.,1.-exp(-17.*dt))

func _columna():
	largo*=.80
	aire*=.88
	cabeceo*=.71
	super._columna()
	if recogida>.0:
		var f:=smoothstep(0.,1.,recogida)
		var oscila:=.068*aleteo*sin(batido+.48)+.022*(1.-aleteo)*sin(2.42*_reloj)
		var angulo:=lerpf(.069,-.156,aleteo)+.033*aleteo*sin(batido-.72)
		var giro:=Basis.from_euler(Vector3(angulo,.018*sin(_reloj*1.88),-.24*diferencia+.034*sin(_reloj*2.26)))
		var centro:=Vector3(0,ASIENTO,0)
		postura=postura.interpolate_with(Transform3D(giro,centro+Vector3.UP*oscila-giro*centro),f)
		cuerpo.transform=postura*base.cuerpo
		nodos.pecho.transform=nodos.pecho.transform.interpolate_with(base.pecho,f)
		nodos.grupa.transform=nodos.grupa.transform.interpolate_with(base.grupa,f)
		frontal=cuerpo.transform*nodos.pecho.transform
		trasero=cuerpo.transform*nodos.grupa.transform
		var vuelo:=postura*Transform3D(Basis(Vector3.RIGHT,.18+.069*aleteo),centro)*Transform3D(Basis.IDENTITY,Vector3.DOWN*.41)
		asiento=asiento.interpolate_with(vuelo,f)

func _rostro():
	super._rostro()
	var vista:=frontal.basis*cabeza.basis
	var nuca:=frontal*cabeza.position
	nuca.y+=.275*peso+.094*rugido
	nuca.z+=.085*peso+.053*rugido
	nuca=nuca.lerp(frontal*(base.cabeza.origin+Vector3(.022*_mirada,-.127,.117)),recogida)
	cabeza.position=frontal.affine_inverse()*nuca
	cabeza.basis=frontal.basis.inverse()*vista*Basis(Vector3.RIGHT,-.4*rugido+.029*recogida-.037*peso)
	nodos.mandibula.rotation.x=.017+.012*sin(_reloj*1.97)+.555*maxf(rugido,bostezo)+.178*bravo+.078*fatiga+.033*sin(tiempo*18.)*rugido
	nodos.garganta.scale.y=maxf(.002,nodos.mandibula.rotation.x*.93)
	for l in ["a","b"]:
		nodos["oreja_"+l].rotation.x*=.58
		nodos["oreja_"+l].rotation.z*=.48

func _rabo(dt:float):
	var reposo:=.082+.153*sorpresa+.109*rugido+.04*sin(_reloj*2.38)
	var corre:=.185+.065*sin(TAU*fase-.89)-.49*trasero.basis.get_euler().x
	var meta:=lerpf(lerpf(reposo,corre,peso),.304-.139*aleteo+.043*sin(batido-.8),recogida)
	angulo_cola=lerpf(angulo_cola,meta,1.-exp(-12.*dt))
	ultimo_rumbo=lerpf(ultimo_rumbo,diferencia,1.-exp(-6.*dt))
	for i in SEGMENTOS.size():
		var parte:Node3D=nodos[SEGMENTOS[i]]
		var t:=float(i)
		var onda:=.038*sin(2.42*_reloj-.45*t)+.022*peso*sin(TAU*fase-.47*t)
		onda=lerpf(onda,.025*sin(batido-.46*t)-.006,recogida)
		var lado:=.058*sin(2.13*_reloj-.47*t)+.033*peso*sin(TAU*fase-.52*t)-.076*ultimo_rumbo
		parte.rotation=Vector3(angulo_cola if i==0 else onda, lado if i>0 else lado*1.63-.097*_mirada, .026*sin(1.62*_reloj-.36*t))

func _alas():
	var f:=elevar_alas
	for s in [-1.,1.]:
		var l:="a" if s>0. else "b"
		var brazo:Node3D=nodos["ala_"+l]
		var mano:Node3D=nodos["ala_"+l+"_punta"]
		var vigilia:=.042*sin(_reloj*2.03+.27*s)+.064*peso*sin(TAU*fase-.52)+.144*rugido
		var empuje:float=.137+.025*sin(1.49*_reloj)-.161*s*diferencia
		var a:=lerpf(empuje,.179+.589*sin(batido),aleteo)
		var retorno:=lerpf(-.093+.034*sin(1.49*_reloj-.7),.446*sin(batido-.98)-.073,aleteo)
		brazo.rotation=Vector3(lerpf(.094,.056*cos(batido)*aleteo,f),s*lerpf(.083,-.125*cos(batido)*aleteo,f),s*lerpf(.67+vigilia,a,f))
		brazo.scale=Vector3(.71,.72,.49).lerp(Vector3.ONE,f)
		mano.rotation=Vector3(lerpf(-.113,.18*aleteo*cos(batido-1.),f),s*lerpf(1.296,.058+.077*aleteo*cos(batido),f),s*lerpf(-.613,retorno,f))
		mano.scale=Vector3(1.38,1.,.47).lerp(Vector3.ONE,f)
	for e in _estelas:e.emitting=en_aire and extension>.93 and _calidad<=1
