"""Genera un catálogo exclusivo del visor, nunca reemplaza las habilidades activas."""
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Perfil de cada habilidad por orden de sus tres ramas. Forma:paleta:duración:radio:repeticiones.
PROFILES = {
    "guerrero": "barrido:acero:.65:2.2:1 impacto:oro:.8:2.5:1 ascenso:acero:.7:5:1 corte:oro:.75:2.8:1 equis:fuego:1.1:6:2 impacto:acero:.65:2.2:1 onda:oro:1:5:1 escudo:acero:4:1.6:1 corte:acero:.7:2.5:1 escudo:oro:8:2:1 equis:acero:.65:2.5:2 barrido:acero:1.8:2.6:6 ascenso:acero:.8:4:2 aura:oro:8:1.3:1 barrido:oro:3:3.2:12",
    "samurai": "corte:cerezo:.8:2.5:2 barrido:cerezo:.65:2.8:1 ascenso:cerezo:.8:6:1 corte:cerezo:1.8:3:6 barrido:cerezo:3.4:3:8 onda:oro:1:5:1 escudo:espiritu:3:1.5:1 escudo:espiritu:8:1.8:1 vinculo:espiritu:6:5:1 escudo:oro:6:2.2:1 ascenso:cerezo:.55:6:1 onda:espiritu:1:5:1 onda:cerezo:1.1:4:1 marca:cerezo:8:1:1 campo:espiritu:8:5:1",
    "mago": "proyectil:fuego:.9:6:1 onda:fuego:.9:4:1 muro:fuego:4:4:1 haz:fuego:6:5:12 lluvia:fuego:6:4:8 marca:hielo:3:1:1 proyectil:hielo:.8:7:1 escudo:hielo:3:1.3:1 onda:hielo:1:4:1 lluvia:hielo:6:4:12 proyectil:rayo:.65:7:1 haz:rayo:1.5:7:5 ascenso:rayo:.55:8:1 vinculo:rayo:1.3:7:5 lluvia:rayo:5:4:10",
    "arquero": "proyectil:acero:.8:8:3 ascenso:acero:.65:4:1 cono:acero:.7:5:5 proyectil:oro:1.2:9:1 lluvia:acero:6:4:6 bestia:oro:1.5:1.8:1 bestia:naturaleza:1.5:1.3:1 bestia:cielo:1.5:1.2:1 marca:oro:.9:2:1 aura:naturaleza:12:1.5:1 trampa:fuego:1.3:3:1 trampa:hielo:1.3:3:1 trampa:naturaleza:1.3:3:1 trampa:rayo:1.3:3:1 campo:naturaleza:4:5:4",
    "clerigo": "aura:oro:2:2:1 aura:cielo:2:2:1 onda:oro:1.5:4:1 aura:oro:2:2:1 campo:oro:12:5:1 columna:vida:1:1.4:1 escudo:oro:4:1.4:1 campo:vida:6:4:6 onda:vida:1:3:1 columna:oro:2:2:1 columna:oro:1:1.2:1 impacto:oro:.8:2.4:1 aura:oro:10:1.7:1 onda:oro:.9:3.5:1 lluvia:oro:3:4:6",
    "ladron": "equis:sombra:.6:2.4:2 corte:sombra:.6:2:1 cono:veneno:1:5:5 aura:sombra:8:1.3:1 barrido:sombra:3:2.5:12 corte:acero:.6:2.4:3 corte:rojo:.8:2.7:1 corte:acero:1.6:2.5:8 aura:rojo:8:1.4:1 equis:rojo:.9:2.7:1 nube:sombra:2:3:1 nube:sombra:1.2:1.8:1 ascenso:sombra:.6:5:1 marca:sombra:6:1:2 marca:rojo:6:1.5:2",
    "monje": "proyectil:espiritu:1.1:6:2 impacto:oro:1.3:2:5 ascenso:oro:.7:3:1 impacto:espiritu:.8:2.5:1 columna:oro:1.2:3:1 aura:vida:2:1.6:1 escudo:acero:5:1.6:1 aura:oro:10:1.6:1 ascenso:espiritu:.8:5:1 aura:espiritu:5:1.8:1 dragon:fuego:1.4:7:1 dragon:hielo:1.4:7:1 columna:naturaleza:1.2:3:1 dragon:rayo:1.4:7:1 dragon:cuatro:3.2:7:4",
    "paladin": "impacto:oro:.7:2.5:1 onda:oro:1:5:1 escudo:oro:4:2:1 escudo:oro:6:2:1 escudo:oro:8:2.3:1 impacto:oro:.7:2.5:1 impacto:naturaleza:1:3.5:1 proyectil:oro:1:6:1 martillo:rayo:1.7:8:3 impacto:rojo:2:2.5:5 columna:vida:1:1.3:1 vinculo:oro:10:5:1 escudo:oro:5:2.5:1 columna:oro:1.2:1.5:1 campo:oro:8:5:1",
    "berserker": "equis:rojo:.7:2.5:2 corte:rojo:.85:2.8:1 proyectil:acero:.9:6:1 barrido:rojo:3:3:6 corte:rojo:1.1:3:1 onda:rojo:1:4:1 impacto:rojo:.9:3:1 aura:rojo:8:1.6:1 aura:fuego:8:1.5:1 aura:fuego:12:2:1 aura:rojo:8:1.6:1 columna:vida:1.3:1.5:1 onda:rojo:1:4:1 escudo:rojo:5:1.6:1 aura:rojo:6:2:1",
}
def slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "_", s).strip("_")

def build():
    result = []
    current = None
    for line in (ROOT / "diseno/REDISENO_PROFESIONES.md").read_text().splitlines():
        if line.startswith("### ") and (m := re.search(r"\((\w+)\)$", line)):
            current = "paladin" if m[1] == "tanque" else m[1]
        if not line.startswith("| ") or current not in PROFILES:
            continue
        cells = [x.strip() for x in line.strip("|").split("|")]
        if len(cells) != 5 or not cells[1].isdigit():
            continue
        branch, order, name, mechanic, scale = cells
        index = sum(r["clase"] == current for r in result)
        form, palette, duration, radius, count = PROFILES[current].split()[index].split(":")
        result.append({
            "id": current + "__" + slug(name), "clase": current, "rama": branch,
            "orden": int(order), "nombre": name, "mecanica_diseno": mechanic,
            "escalado": scale, "vfx": {"forma": form, "paleta": palette,
                "duracion": float(duration), "radio": float(radius), "repeticiones": int(count)}
        })
        if name == "Corte del rey":
            result[-1]["vfx"].update(duracion=1.0, intervalo=0.28, velocidad=12.0)
    assert len(result) == 135 and len({x["id"] for x in result}) == 135
    assert all(sum(x["clase"] == c for x in result) == 15 for c in PROFILES)
    return {"estado": "prototipo_visual_no_activo", "habilidades": result}

if __name__ == "__main__":
    output = ROOT / "juego/datos/rediseno_vfx.json"
    output.write_text(json.dumps(build(), ensure_ascii=False, indent=2) + "\n")
    print("Catálogo: 135 habilidades, 9 profesiones")
