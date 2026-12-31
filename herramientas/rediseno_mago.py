"""Primera migración jugable del Mago sin cambiar los IDs, niveles ni talentos existentes."""
import json
from pathlib import Path

CAMBIOS = {
 "columna_de_fuego": ("Torrente infernal", 15, "Mantén pulsado hasta 6 s: cono de llamas, 60% AP cada 0,5 s; quema, consume 4% de maná máximo/s y reduce movimiento al 50%.", {"forma":"cono","alcance":5,"angulo":65,"pct":60,"canal_mantenido":True,"duracion":6,"cada":0.5,"golpes":12,"mana_pct_s":4,"movimiento_pct":50,"estado":{"tipo":"quemado","s":2,"valor":15}}),
 "dardo_de_fuego": ("Llamarada reveladora", 12, "Onda de fuego alrededor del mago: 120% AP; revela enemigos e impide su sigilo durante 5 s.", {"forma":"circulo","radio":4,"pct":120,"revela_s":5}),
 "fragmentos_de_hielo": ("Prisión de hielo", 45, "Estasis propia de 3 s: no puede actuar, recibir daño, curación ni nuevos estados.", {"forma":"propio","duracion":3,"estasis":True,"receta":"prision_de_hielo"}),
 "bola_de_fuego": ("Bola de fuego", 4, "Explosión de fuego: 180% AP en área.", {"pct":180,"casteo":0.6}),
 "muro_de_llamas": ("Muro de llamas", 10, "Muro de fuego: 60% AP por impacto, bloquea, quema y empuja enemigos; aliados pasan libremente.", {"bloquea_enemigos":True,"pct":60,"casteo":0.8,"estado":{"tipo":"empujado","s":0.3,"valor":0.8},"estado2":{"tipo":"quemado","s":3,"valor":15}}),
 "meteoro": ("Lluvia de meteoros", 40, "Ocho meteoros en seis segundos: 150% AP por impacto, 20% de aturdir 1 s.", {"pct":150,"meteoros":8,"cada":0.75,"duracion":6,"casteo":3.0,"estado":{"tipo":"aturdido","s":1,"prob":20}}),
 "lanza_de_hielo": ("Lanza de hielo", 5, "Lanza perforante: 180% AP y ralentización de 35% durante 2 s.", {"pct":180,"casteo":1.0,"estado":{"tipo":"frenado","s":2,"valor":35}}),
 "nova_helada": ("Nova congelante", 14, "150% AP en área; 35% de congelar a cada enemigo durante 3 s.", {"pct":150,"casteo":1.0,"estado":{"tipo":"congelado","s":3,"prob":35}}),
 "prision_de_hielo": ("Sello glacial", 8, "Sello individual: 100% AP; 65% de congelar durante 3 s.", {"pct":100,"casteo":0.8,"estado":{"tipo":"congelado","s":3,"prob":65}}),
 "ventisca": ("Ventisca", 40, "Doce impactos en seis segundos: 55% AP y 20% de congelar 3 s por impacto y enemigo.", {"pct":55,"golpes":12,"cada":0.5,"duracion":6,"casteo":3.0,"estado":{"tipo":"congelado","s":3,"prob":20}}),
 "chispa": ("Descarga eléctrica", 4, "Descarga individual: 160% AP.", {"pct":160,"rebotes":0,"casteo":0.6}),
 "descarga": ("Relámpago celestial", 10, "Esfera eléctrica: cinco impactos de 60% AP, empuja en cada impacto.", {"pct":60,"golpes":5,"cada":0.12,"casteo":1.5}),
 "teletransporte": ("Paso relámpago", 35, "Se teletransporta hasta ocho bloques; enfriamiento de 35 s.", {"mov":{"tipo":"adelante","dist":8}}),
 "campo_estatico": ("Tormenta encadenada", 15, "Rayo que salta hasta cinco enemigos distintos: 200% AP por objetivo.", {"forma":"cadena","alcance":7,"rebotes":4,"pct":200,"casteo":1.5,"receta":"chispa","limita_cadena":True}),
 "tormenta_electrica": ("Cólera de los cielos", 40, "Diez oleadas de rayos en cinco segundos: 80% AP por impacto; 20% de cegar.", {"forma":"area","alcance":7,"radio":3.5,"pct":80,"golpes":10,"cada":0.5,"duracion":5,"retraso":0.5,"casteo":3.0,"estado":{"tipo":"cegado","s":3,"valor":30,"prob":20},"receta":"campo_estatico"}),
}
ELEMENTOS = {"columna_de_fuego":"fuego","dardo_de_fuego":"fuego","fragmentos_de_hielo":"agua","bola_de_fuego":"fuego","muro_de_llamas":"fuego","meteoro":"fuego","lanza_de_hielo":"agua","nova_helada":"agua","prision_de_hielo":"agua","ventisca":"agua","chispa":"electrico","descarga":"electrico","campo_estatico":"electrico","tormenta_electrica":"electrico"}

def aplicar(datos):
    raza = next(r for r in datos["razas"] if r["id"] == "esfinge")
    encontrados = set()
    for rama in raza["ramas"]:
        for h in rama["habilidades"]:
            if h["id"] == "esfinge__conductor":
                h["texto"] = "Descarga eléctrica hace +10% de daño por rango."
            slug = h["id"].split("__",1)[1]
            if slug not in CAMBIOS:
                continue
            nombre, cd, texto, mec = CAMBIOS[slug]
            h.update(nombre=nombre,enfriamiento=cd,texto=texto)
            if slug in ("campo_estatico","tormenta_electrica","dardo_de_fuego","fragmentos_de_hielo","columna_de_fuego"):
                h["mecanica"] = dict(mec)
            else:
                h["mecanica"].update(mec)
            if slug in ELEMENTOS:
                h["elemento"] = ELEMENTOS[slug]
                if slug != "fragmentos_de_hielo":
                    h["mecanica"].update(escala_ap=1.0)
            if slug=="columna_de_fuego":
                h["mana"] = 0  # coste por pulso, no coste inicial
                h["efecto"]="Chorro cónico de llamas, brasas y luz que sigue la dirección de cada pulso."
            if slug=="dardo_de_fuego":
                h["efecto"]="Onda de fuego expansiva en todas direcciones."
            if slug=="fragmentos_de_hielo":
                h["efecto"]="Cristales de hielo rodean al mago tres segundos y se rompen al terminar."
            if slug=="meteoro":
                h["efecto"]="Ocho meteoros en seis segundos, con un aviso circular antes de cada impacto."
            if slug=="ventisca":
                h["efecto"]="Torbellino de hielo durante seis segundos, con doce pulsos de escarcha."
                for k in ("congela_al","congela_s","empuja"):
                    h["mecanica"].pop(k,None)
            if slug=="prision_de_hielo":
                h["mecanica"]["sello_glacial"] = True
                h["efecto"]="Sello breve de escarcha con cristales; el estado congelado aparece solo si entra."
            if slug=="campo_estatico":
                h["efecto"]="Rayo ramificado que conecta hasta cinco objetivos distintos."
            if slug=="tormenta_electrica":
                h["efecto"]="Nubes de tormenta con diez oleadas de rayos en el área."
            if slug=="nova_helada":
                h["efecto"]="Onda de cristales con destellos de impacto; solo se congelan los objetivos afectados por el estado."
            encontrados.add(slug)
    assert encontrados==set(CAMBIOS), set(CAMBIOS)-encontrados
    return datos

if __name__=="__main__":
    p=Path(__file__).resolve().parents[1]/"juego/datos/habilidades.json"
    p.write_text(json.dumps(aplicar(json.loads(p.read_text())),ensure_ascii=False,indent=1)+"\n")
    print("15 hechizos del Mago ajustados; IDs conservados")
