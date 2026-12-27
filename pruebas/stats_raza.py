"""Stats de raza y poder por clase (27 dic 2026): calcula a mano, desde los datos, lo que debe valer cada personaje y lo deja en
pruebas/stats_raza.json. El juego (pruebas/stats_raza.tscn) y el servidor (python3 pruebas/lua.py stats_raza) tienen que dar lo mismo.

    python3 pruebas/stats_raza.py        vuelve a escribir la tabla (al cambiar stats de raza, fórmulas o equipo)
"""
import json, math
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
D = {k: json.loads((RAIZ / f'juego/datos/{k}.json').read_text('utf8')) for k in ('habilidades', 'equipo', 'forja')}
OBJ = {o['id']: o for o in D['equipo']['objetos'] + D['forja']['piezas']}
SEIS = ('fuerza', 'agilidad', 'vitalidad', 'inteligencia', 'destreza', 'suerte')
DISTANCIA = {'esfinge', 'mau_egipcio', 'angora', 'golden_retriever', 'labrador', 'beagle'}
# pasivas de raza que suben un %
PCT = {'maine_coon': ('vida', 8), 'mastin_tibetano': ('vida', 15), 'rottweiler': ('ataque', 10), 'mau_egipcio': ('movimiento', 8),
       'angora': ('estados', 15), 'gato_rubio': ('critico', 5), 'husky_siberiano': ('regen_mana', 20)}


def red(x): return math.floor(x + 0.5)


def valores(raza, nivel, puntos, equipo):
    """Todo parte de 5 y se cuenta desde 5: queda lo de la raza + los puntos + el equipo."""
    s = {k: raza['stats'].get(k, 0) + puntos.get(k, 0) for k in SEIS}
    for id in equipo.values():
        base, *resto = id.split('|')
        r = int(resto[0][1:]) if resto else 0
        for k, b in OBJ[base]['bonos'].items(): s[k] += b + (red(b * D['forja']['refinado']['bono_por_nivel'] * r) if b > 0 else 0)
    nv, (que, pct) = nivel - 1, PCT.get(raza['id'], ('', 0))
    da = lambda k: pct if que == k else 0
    con_arma, poder = 'arma' in equipo and raza['id'] in DISTANCIA, 40 + 6 * s[raza['stat_poder']] + 2 * nv
    golpe = 5 * (s['destreza'] if con_arma else s['fuerza'])
    if con_arma and raza['stat_poder'] == 'inteligencia': golpe = poder * D['habilidades']['reglas']['golpe_magico']['parte_poder'] / 100      # magia: parte del poder
    d, r = max(0, 10 + 6 * s['vitalidad']), max(0, 10 + 6 * s['inteligencia'])
    return {'vida_max': red((600 + 40 * s['vitalidad'] + 20 * nv) * (1 + da('vida') / 100)),
            'poder': poder,
            'ataque_max': red((55 + golpe + 2 * nv) * (1 + da('ataque') / 100)),
            'reduccion_golpes': min(.75, d / (d + 100)), 'reduccion_habilidades': min(.75, r / (r + 100)),
            'velocidad': min(1.6, (1 + .01 * s['agilidad']) * (1 + da('movimiento') / 100)), 'velocidad_ataque': min(1.8, 1 + .02 * s['agilidad'] + .005 * s['destreza']),
            'prob_critico': min(.6, .05 + .02 * s['suerte'] + da('critico') / 100), 'resiste_estados': da('estados') / 100,
            'danio_critico': 1.5 + .02 * s['suerte'], 'critico_ignora': max(0, min(.3, .01 * s['suerte'])),
            'resiste_critico': max(0, min(.15, .005 * s['suerte'])), 'precision': max(0, .005 * s['destreza'])}


def casos():
    for z in D['habilidades']['razas']:
        ropa = lambda pre, rar: {s: next(i for i, o in OBJ.items() if i.startswith(pre) and o['slot'] == s and o['rareza'] == rar and z['id'] in o['razas'])
                                 for s in ('casco', 'armadura', 'pantalones', 'zapatos', 'arma')}
        yield z, 1, {}, {}
        yield z, 12, {z['stat_poder']: 7, 'vitalidad': 3, 'suerte': 1}, {}
        eq = ropa('f4_', 'superior'); eq['arma'] += '|+5'
        yield z, 40, {z['stat_poder']: 25, 'agilidad': 14}, eq


if __name__ == '__main__':
    lista = []
    for z, nivel, puntos, equipo in casos():
        assert sum(z['stats'].values()) == 0, z['id']
        lista.append({'raza': z['bando'][:-1] + '_' + z['id'], 'nivel': nivel, 'stats': {k: puntos.get(k, 0) for k in SEIS}, 'equipo': equipo,
                      'inicial': {k: 5 + z['stats'].get(k, 0) for k in SEIS}, 'da': valores(z, nivel, puntos, equipo)})
    (RAIZ / 'pruebas/stats_raza.json').write_text(json.dumps({'casos': lista}, ensure_ascii=False, indent=1) + '\n', 'utf8')
    print(len(lista), 'personajes en pruebas/stats_raza.json')
