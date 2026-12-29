extends "res://prototipos/lince/lince.gd"
## Marcha por distancia. Una sola trayectoria para el pie en cada instante.
## El pie que ya soporta peso conserva su huella durante un cambio de ritmo.
var huellas_fijas := {}
var correcciones := {}
var mezcla := 0.0
var paso_dt := 0.0
var recogida := 0.0
var batido := 0.0
var dragon := false

func largo_paso(v:float) -> float:
	var maximo := 9.0 if dragon else 8.4
	return clampf(maximo / 12.0 + v * (5.0 / 12.0), 1.1, maximo * .57)

func avanzar(v:float,dt:float) -> bool:
	paso_dt = dt
	# No cambiar el orden de los apoyos de un cuadro al siguiente.
	if peso < .01:
		mezcla = smoothstep(3.15, 6.8, v)
		huellas_fijas.clear()
		correcciones.clear()
	else:
		mezcla = move_toward(mezcla, smoothstep(3.15,6.8,v), dt*1.86)
	return super.avanzar(v,dt)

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
	var perfil:=perfil_apoyo(clave)
	var inicio:=float(pata[9])
	var llegada:=inicio + wrapf(perfil.x-inicio,-.5,.5)*mezcla
	var f:=fposmod(fase-llegada,1.)
	var contacto:=lerpf(.421,perfil.y,mezcla)
	var x:=clampf((f-contacto)/(1.-contacto),0.,1.)
	var curva:=pow(sin(PI*x),2.)
	var vertical:=curva
	var paso:=longitud*(contacto*.5-f+_suave(x+(.017 if delante else -.017)*curva))
	var avance:=perfil.z*mezcla+paso
	# Los cascos traseros describen un arco por fuera del tórax y llegan
	# por detrás de la cincha, incluso si se acelera en mitad del trote.
	if not delante:
		var margen_hasta_silla:=.582-avance
		avance-=.5*(sqrt(margen_hasta_silla*margen_hasta_silla+.004)-margen_hasta_silla)*_suave(x/.38)*(1.-_suave((x-.826)/.119))
	else:
		avance+=.093*mezcla
	var elevar:=lerpf(.142 if delante else .111,.255 if delante else .19,mezcla)*vertical
	elevar+=mezcla*(.052 if delante else .045)*pow(sin(TAU*x),2.)
	elevar*=1.+(.117 if delante else -.056)*sin(TAU*x)
	var recoge_mano:=_suave((x-.025)/.16)*(1.-_suave((x-.30)/.277))
	if delante:
		avance+=.236*recoge_mano*mezcla
		elevar*=1.-.436*recoge_mano*mezcla
	var separa:=_suave((x-.033)/.17)*(1.-_suave((x-.235)/.284)) if delante else _suave((x-.274)/.295)*(1.-_suave((x-.774)/.185))
	var sale:=_suave(x/.211)*(1.-_suave((x-.215)/.412))
	var estira:=_suave((x-.483)/.195)*(1.-_suave((x-.731)/.211))
	var angulo:=(lerpf(.34,.585 if delante else .49,mezcla)*sale-.143*estira*mezcla)*peso
	var lado_pie:=lateral*(-.088 if delante else .245)*separa*smoothstep(.04,.68,mezcla)
	var g:=Basis(Vector3.RIGHT,angulo)
	var borde:=Vector3(0,-.154,.24 if angulo>=0. else -.095)
	var ajuste:=borde-g*borde
	ajuste.y*=1.-.32*vertical
	ajuste.z*=1.-_suave(x/.429)
	q+=Vector3(lado_pie,elevar,avance)*peso+ajuste
	if f<=contacto and peso>.99 and recogida==0.:
		if huellas_fijas.has(clave):
			var nz:float=huellas_fijas[clave]-velocidad_anterior*paso_dt
			correcciones[clave]=nz-q.z
			q.z=nz
		else:
			correcciones[clave]=0.
		huellas_fijas[clave]=q.z
	else:
		huellas_fijas.erase(clave)
		q.z+=float(correcciones.get(clave,0.))*(1.-_suave(x/.396))*peso
		if x>.56 or peso<.99:correcciones.erase(clave)
		if delante:
			# Al dejar el suelo, adelantar la mano antes de subir el codo.
			var c:=.296-q.z
			q.z+=.5*(c+sqrt(c*c+.0016))*_suave(x/.152)
	var flexion:=sin(TAU*(f-.201))
	var talon:=Basis(Vector3.RIGHT,peso*(.37*flexion+.069*mezcla*sin(2.*TAU*(f-.262))-.135))
	if recogida>0.:
		# Las muñecas se doblan hacia atrás y las patas posteriores salen de la estela.
		var vuelo:=Vector3(lateral*(.246 if delante else .327),.507 if delante else .588,.797 if delante else -1.325)
		vuelo.y+=.028*sin(batido-.3*lateral)
		q=q.lerp(postura*vuelo,recogida)
		g=Basis(Vector3.RIGHT,lerpf(angulo,1.12 if delante else 1.43,recogida))
		talon=Basis(Vector3.RIGHT,lerpf(talon.get_euler().x,.914,recogida))
	var destino:=q if delante else q-talon*h
	var origen:=frontal if delante else trasero
	var raiz:Vector3=origen*base[a.name].origin
	var carga:=cos(TAU*(f-.14))
	var adelanta:=cos(TAU*(f-.907))
	var brazo:=(.118 if delante else .079)*adelanta
	raiz+=Vector3(lateral*.012*vertical,-.022*carga,brazo)*peso*(1.-recogida)
	var guardia:=0.
	if delante:
		guardia=1.-smoothstep(.53,1.14,q.z)
		var d:=.78+.058*guardia-raiz.z
		raiz.z+=.5*(d+sqrt(d*d+.0016))
		raiz.x-=lateral*(.037+.045*guardia*peso)
		raiz.y+=.031*guardia*peso
	else:
		var d:=raiz.z+.764
		raiz.z-=.5*(d+sqrt(d*d+.0025))
	var tramo:=destino-raiz
	var exceso:=tramo.length()-u.length()-w.length()+.024
	var margen:=.171
	if exceso > -margen:
		var c:=exceso+margen
		raiz+=tramo.normalized()*(c*c/(4.*margen) if exceso<margen else exceso)
	a.position=origen.affine_inverse()*raiz
	var polo:=Vector3(lateral*(.028+.313*guardia*peso if delante else .091),0.,-1. if delante else 1.)
	var medio:=articulacion(raiz,destino,u.length(),w.length(),polo)
	var mat:=global_basis
	a.global_basis=mat*Basis(Quaternion(u.normalized(),(medio-raiz).normalized()))
	b.global_basis=mat*Basis(Quaternion(w.normalized(),(destino-medio).normalized()))
	if not delante:fin.global_basis=mat*talon
	pie.global_basis=mat*g
	control_patas[clave]=[f,(global_transform.affine_inverse()*pie.global_position).distance_to(q),contacto if recogida<.01 else -1.]
