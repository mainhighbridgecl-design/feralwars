"""Primera fase jugable de Arquero: cinco ataques de Puntería con IDs estables.
Las ramas anteriores siguen disponibles hasta que se implemente Bestias/Trampas.
"""
import json
from pathlib import Path

CAMBIOS = {
    "tiro_rapido": ("Ataque triple", 4, "Tres flechas consecutivas al mismo enemigo: 85% AD cada una.",
        {"forma":"proyectil","alcance":9,"pct":85,"golpes":3,"cada":0.18,"triple_flecha":True},
        "Tres flechas consecutivas, cada una con su estela y destello de impacto."),
    "flecha_perforante": ("Disparo evasivo", 8, "Dispara una flecha (150% AD) y retrocede hasta 4 bloques, sin atravesar obstáculos.",
        {"forma":"proyectil","alcance":10,"pct":150,"mov":{"tipo":"atras","dist":4,"sin_escalon":True},"receta":"salto_atras","animacion":"mau_egipcio__salto_atras"},
        "Flecha individual, impulso hacia atrás y remolino de hojas donde estaba."),
    "disparo_de_retirada": ("Abanico repelente", 7, "Abanico de flechas: 110% AD y empuja a todos los enemigos alcanzados hasta 2 bloques.",
        {"forma":"cono","alcance":5,"angulo":60,"pct":110,"flechas":5,"estado":{"tipo":"empujado","s":0.35,"valor":2}},
        "Cinco flechas en abanico y un soplo de polvo al disparar."),
    "disparo_cargado": ("Disparo cargado", 6, "Mantén pulsado hasta 1,5 s: de 120% a 320% AD, alcance de 7 a 15 bloques. Atraviesa enemigos; cada uno recibe 15% menos.",
        {"forma":"linea","alcance":15,"pct":320,"perfora":True,"ancho":0.9,"carga":{"max":1.5,"tope":4.0,"alcance_min":7,"pct_min":120,"cae":15,"lento":35}},
        "Una flecha tensada con brillo que crece con la carga."),
    "lluvia_de_flechas": ("Lluvia de flechas", 28, "Lluvia sobre un área durante 6 s: 100% AD por segundo.",
        {"forma":"area","alcance":7,"radio":3,"pct":100,"cada":1,"duracion":6,"golpes":6,"retraso":0.6},
        "Lluvia de flechas durante seis segundos y aviso de área en el suelo."),
}

def aplicar(datos):
    raza = next(r for r in datos["razas"] if r["id"] == "mau_egipcio")
    vistos = set()
    for rama in raza["ramas"]:
        for h in rama["habilidades"]:
            slug = h["id"].split("__", 1)[1]
            if slug not in CAMBIOS:
                continue
            nombre, cd, texto, mec, efecto = CAMBIOS[slug]
            h.update(nombre=nombre, enfriamiento=cd, texto=texto, efecto=efecto,
                     mecanica={**mec, "escala_ad":1.0}, icono="flecha")
            h.pop("elemento", None)
            vistos.add(slug)
    assert vistos == set(CAMBIOS)
    return datos

if __name__ == "__main__":
    p = Path(__file__).resolve().parents[1] / "juego/datos/habilidades.json"
    p.write_text(json.dumps(aplicar(json.loads(p.read_text())), ensure_ascii=False, indent=1) + "\n")
