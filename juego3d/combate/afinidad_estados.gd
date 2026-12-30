extends RefCounted
## Afinidades temporales: los estados alterados no cambian permanentemente el elemento de la criatura.
const ALIAS := {"hielo": "agua", "tierra": "naturaleza", "viento": "naturaleza", "electricidad": "electrico"}
const ESTADOS := {"congelado": "agua", "petrificado": "naturaleza", "quemado": "fuego",
	"electrificado": "electrico", "paralizado": "electrico"}
const VENCE := {"agua": "fuego", "fuego": "naturaleza", "naturaleza": "electrico", "electrico": "agua"}


static func normalizar(elemento: String) -> String:
	return str(ALIAS.get(elemento, elemento))


## Si coinciden estados, el último aplicado determina la afinidad; no acumula multiplicadores.
static func temporal(activos: Dictionary, ahora: float) -> String:
	var elemento := ""
	var orden := -1
	for estado in ESTADOS:
		var d: Dictionary = activos.get(estado, {})
		if float(d.get("hasta", -1.0)) <= ahora:
			continue
		var actual := int(d.get("orden_afinidad", 0))
		if actual > orden:
			orden = actual
			elemento = str(ESTADOS[estado])
	return elemento


static func multiplicador(ataque: String, defensa: String) -> float:
	ataque = normalizar(ataque)
	defensa = normalizar(defensa)
	if not VENCE.has(ataque) or not VENCE.has(defensa):
		return 1.0
	if VENCE[ataque] == defensa:
		return 2.0
	if VENCE[defensa] == ataque:
		return 0.5
	return 1.0
