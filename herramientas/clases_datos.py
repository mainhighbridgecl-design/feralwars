"""Las 3 clases de cada raza y el personaje prestado con que se prueban en la quest (juego/datos/clases.json).

    python3 herramientas/clases_datos.py

Cada clase tiene una casa: la raza con que nació. Sus habilidades (los ids empiezan con esa raza), su arma, su ropa y su stat siguen anotados con el
nombre de la casa en habilidades.json, equipo.json y forja.json; una raza con otra clase usa los de la casa de esa clase. Lo leen el juego
(juego3d/progresion/clases.gd) y el servidor (gatos_vs_perros.lua, P.CLASES).

orden: en qué se gastan los puntos de habilidad del personaje prestado, uno por nivel (los primeros N son un árbol válido para el nivel N).
Va resumido: [id, cuántas veces seguidas].
"""
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
H = json.loads((RAIZ / 'juego/datos/habilidades.json').read_text('utf8'))
CASA = {'guerrero': 'maine_coon', 'samurai': 'gato_rubio', 'monje': 'siames', 'arquero': 'mau_egipcio', 'ladron': 'gato_negro', 'mago': 'esfinge', 'clerigo': 'angora',
        'tanque': 'mastin_tibetano', 'berserker': 'rottweiler', 'guardian': 'pastor_aleman', 'chaman': 'golden_retriever', 'brujo': 'labrador', 'rastreador': 'beagle',
        'ninja': 'husky_siberiano'}
# las 3 de cada raza (aprobadas por el dueño el 27 dic 2026); la primera es con la que se empieza
RAZAS = {
    'maine_coon': ['guerrero', 'samurai', 'monje'], 'gato_rubio': ['samurai', 'guerrero', 'arquero'], 'siames': ['monje', 'clerigo', 'samurai'],
    'mau_egipcio': ['arquero', 'ladron', 'guerrero'], 'gato_negro': ['ladron', 'mago', 'monje'], 'esfinge': ['mago', 'clerigo', 'ladron'],
    'angora': ['clerigo', 'mago', 'arquero'],
    'mastin_tibetano': ['tanque', 'berserker', 'chaman'], 'rottweiler': ['berserker', 'tanque', 'guardian'], 'pastor_aleman': ['guardian', 'tanque', 'ninja'],
    'golden_retriever': ['chaman', 'guardian', 'rastreador'], 'labrador': ['brujo', 'chaman', 'rastreador'], 'beagle': ['rastreador', 'ninja', 'brujo'],
    'husky_siberiano': ['ninja', 'brujo', 'berserker'],
}
# arma y qué hace, para la tarjeta con que se elige
TEXTO = {
    'guerrero': ('Mandoble', 'Golpes grandes que alcanzan a varios, y armadura para aguantar la pelea de cerca.'),
    'samurai': ('Katana', 'Cortes seguidos al mismo enemigo, guardia que bloquea y contraataques.'),
    'monje': ('Puños', 'Muchos golpes rápidos, remolinos que atraen y meditación para recuperarse.'),
    'arquero': ('Arco', 'Pega desde lejos, amarra con enredaderas y salta atrás si se le acercan.'),
    'ladron': ('Dagas', 'Aparece por la espalda, envenena y se esconde en las sombras.'),
    'mago': ('Bastón', 'Fuego, hielo y rayos sobre áreas grandes. Carga sus hechizos y cuida la distancia.'),
    'clerigo': ('Bastón de luz', 'Cura, protege con escudos y castiga con luz desde lejos.'),
    'tanque': ('Maza y escudo', 'Pega con el escudo, castiga con luz y cuida a su grupo. El que más aguanta.'),
    'berserker': ('Dos hachas', 'Mientras más furia, más daño. Pega rápido y remata a los que quedan débiles.'),
    'guardian': ('Lanza y escudo', 'Pega un poco más lejos que los demás, cubre a sus aliados y detiene enemigos.'),
    'chaman': ('Tótem', 'Tótems que curan, agua que empuja y raíces que enredan.'),
    'brujo': ('Báculo', 'Maldiciones, veneno y espíritus que pelean por él.'),
    'rastreador': ('Escopeta, pistolas y rifle', 'Un arma para cada distancia, y la marca que delata al enemigo.'),
    'ninja': ('Shuriken y ninjatō', 'Veneno desde lejos, cortes de cerca y clones para confundir.'),
}
REPARTO = {'poder': 0.6, 'vitalidad': 0.25, 'agilidad': 0.15}      # los puntos de stat del prestado: el stat de su clase, Vitalidad y Agilidad
POR_FILA = H['reglas']['puntos_fila']
# las que no parten por su primera rama, para que el prestado también pueda cazar solo (0, 1, 2 = las ramas en el orden de siempre)
PRIMERO = {'clerigo': (2, 0, 1), 'chaman': (1, 0, 2), 'tanque': (1, 0, 2)}


def orden(c, z):
    """80 puntos, uno a uno: primero la activa de abajo de cada rama y después las ramas enteras, de la primera a la última."""
    ramas, r, sale = [z['ramas'][i] for i in PRIMERO.get(c, (0, 1, 2))], {}, []
    en = lambda rama, fila: sum(r.get(h['id'], 0) for h in rama['habilidades'] if h['fila'] < fila)

    def vale(rama, h):
        return r.get(h['id'], 0) < h['rango_max'] and en(rama, h['fila']) >= POR_FILA * h['fila'] and (not h.get('requiere') or r.get(h['requiere']))

    def pone(h): r[h['id']] = r.get(h['id'], 0) + 1; sale.append(h['id'])
    for rama in ramas: pone(next(h for h in rama['habilidades'] if h['fila'] == 0 and h['tipo'] == 'activa'))
    for rama in ramas:
        while len(sale) < 80:
            ops = [h for h in rama['habilidades'] if vale(rama, h)]
            if not ops: break
            nueva = [h for h in ops if h['id'] not in r and h['tipo'] != 'mejora']
            pone(max(nueva, key=lambda h: h['fila']) if nueva else min(ops, key=lambda h: (h['tipo'] == 'mejora', h['fila'])))
    assert len(sale) == 80, (z['id'], len(sale))
    corto = []
    for i in sale:
        if corto and corto[-1][0] == i: corto[-1][1] += 1
        else: corto.append([i, 1])
    return corto


Z = {z['id']: z for z in H['razas']}
assert sorted(CASA.values()) == sorted(Z) == sorted(RAZAS)
for raza, cs in RAZAS.items():
    assert len(set(cs)) == 3 and CASA[cs[0]] == raza and all(Z[CASA[c]]['bando'] == Z[raza]['bando'] for c in cs), raza
D = {
    'que_es': 'Las clases (herramientas/clases_datos.py). casa: la raza cuyo nombre llevan sus habilidades, arma, ropa y stat en los otros datos. razas: las 3 que puede '
              'elegir cada una, una sola vez y para siempre, en la quest de nivel "nivel"; antes de elegir juega con la primera. prestado: el personaje listo con que '
              'prueba cada clase en la quest (reparto de los puntos de stat y orden de los de habilidad).',
    'nivel': 10,
    'razas': RAZAS,
    'clases': {c: {'nombre': Z[k]['clase'], 'casa': k, 'bando': Z[k]['bando'], 'arma': TEXTO[c][0], 'texto': TEXTO[c][1]} for c, k in CASA.items()},
    'prestado': {'reparto': REPARTO, 'orden': {c: orden(c, Z[k]) for c, k in CASA.items()}},
}
destino = RAIZ / 'juego/datos/clases.json'
if len(sys.argv) == 3 and sys.argv[1] == '--solo':
    clase = sys.argv[2]
    actual = json.loads(destino.read_text('utf8'))
    actual['prestado']['orden'][clase] = D['prestado']['orden'][clase]
    D = actual
elif len(sys.argv) != 1:
    raise SystemExit("Uso: clases_datos.py [--solo CLASE]")
destino.write_text(json.dumps(D, ensure_ascii=False, indent=1), 'utf8')
print(len(CASA), 'clases,', sum(len(v) for v in RAZAS.values()), 'combinaciones ->', 'juego/datos/clases.json')
