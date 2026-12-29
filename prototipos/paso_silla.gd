extends Node
## Se ejecuta después de la pose original y antes del ajuste de estribos.
## Sólo corrige la altura visual de la cadera durante el cambio de apoyo.
const SUBIR := .30
const BAJAR := .275
var inicio := 0.
var tiempo := 0.
var subir := false
var animal
var actor
var cuerpo

func altura() -> float:
	var esqueleto: Skeleton3D = cuerpo._esq
	var pelvis := esqueleto.get_bone_global_pose(cuerpo._h["Cadera"])
	return cuerpo.get_parent().to_local(esqueleto.to_global(pelvis.origin)).y

func iniciar(jinete, nueva) -> void:
	actor = jinete
	cuerpo = jinete.vivo
	animal = nueva
	subir = nueva != null
	if not is_instance_valid(cuerpo) or not cuerpo.is_inside_tree() or not is_instance_valid(cuerpo._esq):
		free()
		return
	inicio = altura()
	process_priority = 11
	cuerpo.add_child(self)

func _process(dt: float) -> void:
	if not is_instance_valid(actor) or actor.vivo != cuerpo or actor.ko or (subir and not is_instance_valid(animal)) or actor._montura != animal:
		queue_free()
		return
	var actual := altura()
	var meta := actual
	if subir:
		var u := clampf(tiempo / SUBIR, 0., 1.)
		# El clip Monta baja la cadera con respecto al origen. Evita sumar esa
		# diferencia al salto y mantiene el asiento móvil al final del recorrido.
		var asiento: float = animal.asiento.origin.y + cuerpo.SOBRE_SILLA + .214 * cuerpo.porte
		meta = lerpf(inicio, lerpf(asiento, actual, smoothstep(.18, SUBIR, tiempo)), 1. - (1.-u)*(1.-u))
		meta += .115 * sin(PI*u)
	else:
		# El último tramo del descenso coincide con el paso que está dando el jinete.
		var u := clampf(tiempo / BAJAR, 0., 1.)
		var suelo := lerpf(.735 * float(cuerpo.porte), actual, smoothstep(.14, BAJAR, tiempo))
		meta = lerpf(inicio, suelo, u*u) + .038*sin(PI*u)
	cuerpo.position.y += meta - actual
	if tiempo >= (SUBIR if subir else BAJAR):
		queue_free()
	tiempo += dt
