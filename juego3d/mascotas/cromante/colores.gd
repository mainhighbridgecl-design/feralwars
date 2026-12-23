extends RefCounted
## Los colores de Cromante. Cada uno: fondo, dibujo, punta y panza de la piel; cuánto lleva de llamas, escarcha y rayas, y cuánta luz propia;
## y el modo: ópalo, arcoíris, mate, fuerza del dibujo. «filo» es la luz del borde cuando ese color avanza por el cuerpo.
const TABLA := {
	&"perla": {"fondo": "#e9e2f6", "dibujo": "#d8cdf0", "punta": "#ffd9ea", "panza": "#fff8ee", "lleva": Vector4(0, 0, 0, 0.0), "modo": Vector4(1, 0, 0, 0), "filo": "#ffffff"},
	&"fuego": {"fondo": "#b81e14", "dibujo": "#ff5a18", "punta": "#ffd84a", "panza": "#ff9c38", "lleva": Vector4(1, 0, 0, 0.85), "modo": Vector4(0, 0, 0, 1), "filo": "#ffb030"},
	&"hielo": {"fondo": "#5ab4f2", "dibujo": "#d2f1ff", "punta": "#ffffff", "panza": "#e2f6ff", "lleva": Vector4(0, 1, 0, 0.55), "modo": Vector4(0, 0, 0, 1), "filo": "#c8f4ff"},
	&"rayo": {"fondo": "#ffdf2e", "dibujo": "#43209a", "punta": "#fff9b8", "panza": "#fff4b4", "lleva": Vector4(0, 0, 1, 0.80), "modo": Vector4(0, 0, 0, 1), "filo": "#fff7b0"},
	&"prisma": {"fondo": "#ffffff", "dibujo": "#ffffff", "punta": "#ffffff", "panza": "#ffffff", "lleva": Vector4(0.6, 0, 0, 0.9), "modo": Vector4(0, 1, 0, 1), "filo": "#ffffff"},
	&"gris": {"fondo": "#bdbac8", "dibujo": "#a19eac", "punta": "#d6d3df", "panza": "#d8d5de", "lleva": Vector4(0, 0, 0, 0.0), "modo": Vector4(0, 0, 1, 0), "filo": "#d8d4e4"},
	&"miedo": {"fondo": "#dbe8c6", "dibujo": "#a9c08e", "punta": "#eef6d8", "panza": "#f3f5e2", "lleva": Vector4(0, 0, 0.5, 0.10), "modo": Vector4(0.25, 0, 0, 1), "filo": "#f4ffe0"},
	&"enojo": {"fondo": "#9c2c74", "dibujo": "#ff5638", "punta": "#ffc040", "panza": "#d04062", "lleva": Vector4(0, 0, 1, 0.70), "modo": Vector4(0, 0, 0, 1), "filo": "#ff5a4a"},
	&"carino": {"fondo": "#ff9dbb", "dibujo": "#ffd0dc", "punta": "#fff2e0", "panza": "#ffe3e2", "lleva": Vector4(0.7, 0, 0, 0.25), "modo": Vector4(0.15, 0, 0, 0.8), "filo": "#ffd6e4"},
	&"pena": {"fondo": "#86a0cc", "dibujo": "#6480b0", "punta": "#c0d4ee", "panza": "#cbd8ea", "lleva": Vector4(0, 0, 0.6, 0.08), "modo": Vector4(0, 0, 0.35, 0.8), "filo": "#c4d6ee"},
	&"hoja": {"fondo": "#64b84a", "dibujo": "#a2da62", "punta": "#f0fab0", "panza": "#def2b4", "lleva": Vector4(0.8, 0, 0, 0.15), "modo": Vector4(0, 0, 0, 1), "filo": "#e2ffb0"},
	&"alegria": {"fondo": "#62e0ba", "dibujo": "#ffe974", "punta": "#ffa6ca", "panza": "#fff3c8", "lleva": Vector4(0.8, 0.35, 0, 0.35), "modo": Vector4(0.10, 0, 0, 1), "filo": "#fff6c0"},
}


static func filas(antes: StringName, ahora: StringName) -> Dictionary:
	var r := {}
	for q in ["fondo", "dibujo", "punta", "panza"]:
		var v := PackedVector3Array()
		for n in [antes, ahora]:
			var c := Color(str(TABLA[n][q])).srgb_to_linear()
			v.append(Vector3(c.r, c.g, c.b) * (0.76 if q != "punta" else 0.92))          # el sol del juego dobla lo que ilumina
		r[q] = v
	for q in ["lleva", "modo"]:
		r[q] = PackedVector4Array([TABLA[antes][q], TABLA[ahora][q]])
	r["filo"] = Color(str(TABLA[ahora]["filo"]))
	return r
