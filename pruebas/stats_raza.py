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
    """Todo parte de base (10) y se cuenta desde ahí: queda lo de la raza + los puntos + el equipo. R = lo que da cada punto; e = lo que trae el equipo."""
    R, e = D['habilidades']['reglas']['stats'], dict.fromkeys(SEIS, 0)
    base, eq = R['base'], D['habilidades']['reglas']['equilibrio']['clases'][raza['clase']]      # eq: lo que su clase hace y recibe de más o de menos
    for id in equipo.values():
        pieza, *resto = id.split('|')
        r = int(resto[0][1:]) if resto else 0
        for k, b in OBJ[pieza]['bonos'].items(): e[k] += b + (red(b * D['forja']['refinado']['bono_por_nivel'] * r) if b > 0 else 0)
    s = {k: raza['stats'].get(k, 0) + puntos.get(k, 0) + e[k] for k in SEIS}
    fu, ag, vi, it, de, su = (s[k] for k in SEIS)
    nv, (que, pct) = nivel - 1, PCT.get(raza['id'], ('', 0))
    da = lambda k: pct if que == k else 0
    acota = lambda x, tope: max(0, min(tope, x)) / 100
    aporte = lambda k, que: R[que] * s[k] + R['premio'] * (max(0, s[k] + base) // 10) ** 2 + R[que + '_equipo'] * e[k]
    con_arma, main = 'arma' in equipo and raza['id'] in DISTANCIA, raza['stat_poder']
    poder = red(40 + aporte(main, 'poder') + 2 * nv)
    if con_arma and main == 'inteligencia': golpe = poder * D['habilidades']['reglas']['golpe_magico']['parte_poder'] / 100      # magia: parte del poder
    else: golpe = aporte('destreza' if con_arma else 'fuerza', 'ataque')
    mitad = R['defensa_mitad'] + R['defensa_mitad_nivel'] * nivel
    m, mr = R['defensa_base'] + e['vitalidad'], R['defensa_base'] + R['resistencia_equipo_inteligencia'] * e['inteligencia'] + R['resistencia_equipo_vitalidad'] * e['vitalidad']
    df, dm = min(.75, m / (m + mitad)), min(.75, mr / (mr + mitad))
    ff, fm = max(0, R['defensa_vitalidad'] * vi), max(0, R['resistencia_inteligencia'] * it)

    def queda(d, pc, fija, ignora=0):
        d *= 1 - pc * (1 - ignora)
        return max(1, red((d - min(d / 2, fija * (1 - ignora))) * (1 + eq['recibe'] / 100)))
    entre = (1 - (R['aspd_agilidad'] * ag + R['aspd_destreza'] * de) / 100) * (1 - min(R['aspd_equipo_tope'], R['aspd_equipo'] * e['agilidad']) / 100)
    return {'vida_max': red((600 + R['vida'] * vi + R['vida_equipo'] * e['vitalidad'] + 20 * nv) * (1 + da('vida') / 100)),
            'poder': red(poder * (1 + eq['danio'] / 100)),
            'ataque_max': red((55 + golpe + 2 * nv) * (1 + da('ataque') / 100) * (1 + eq['danio'] / 100)),
            'reduccion_golpes': df, 'reduccion_habilidades': dm, 'defensa_fija': ff, 'resistencia_fija': fm,
            'velocidad': min(1.6, (1 + (R['movimiento'] * ag + R['movimiento_equipo'] * e['agilidad']) / 100) * (1 + da('movimiento') / 100)),
            'velocidad_ataque': min(50 / (200 - R['aspd_tope']), 1 / entre),
            'prob_critico': min(.6, .05 + (R['critico'] * su + R['critico_equipo'] * e['suerte'] + da('critico')) / 100), 'resiste_estados': da('estados') / 100,
            'danio_critico': 1.5 + (R['critico_danio'] * su + R['critico_danio_equipo'] * e['suerte']) / 100, 'critico_ignora': acota(R['critico_ignora'] * su, 30),
            'resiste_critico': acota(R['resiste_critico'] * su, 15), 'evita_critico': acota(R['evita_critico'] * su, 30),
            'precision': nivel + base + de, 'esquive': nivel + base + ag, 'esquive_perfecto': acota(R['esquive_perfecto'] * su, R['esquive_perfecto_tope']),
            'casteo': max(0, 1 - de / (150 - base)), 'regen_vida': max(0, R['regen_vida'] * vi), 'regen_mana': max(0, R['regen_mana'] * it),
            'resistir_fisicos': acota(R['estado'] * vi + R['estado_suerte'] * su, R['estado_tope']), 'resistir_mentales': acota(R['estado'] * it + R['estado_suerte'] * su, R['estado_tope']),
            # lo que le queda a un golpe de 300: de un arma, de magia, y de un arma que ignora 30% de la defensa; y a uno de 20
            'quedan': [queda(300, df, ff), queda(300, dm, fm), queda(300, df, ff, .3), queda(20, df, ff)]}


def casos():
    for z in D['habilidades']['razas']:
        ropa = lambda pre, rar: {s: next(i for i, o in OBJ.items() if i.startswith(pre) and o['slot'] == s and o['rareza'] == rar and z['id'] in o['razas'])
                                 for s in ('casco', 'armadura', 'pantalones', 'zapatos', 'arma')}
        yield z, 1, {}, {}
        yield z, 12, {z['stat_poder']: 21, 'vitalidad': 9, 'suerte': 3}, {}
        eq = ropa('f4_', 'superior'); eq['arma'] += '|+5'
        yield z, 40, {z['stat_poder']: 75, 'agilidad': 42}, eq
        eq = ropa('f8_', 'legendario'); eq = {k: v + '|+10' for k, v in eq.items()}
        yield z, 80, {'destreza': 89, 'agilidad': 89, 'suerte': 59}, eq


if __name__ == '__main__':
    lista = []
    for z, nivel, puntos, equipo in casos():
        assert sum(z['stats'].values()) == 0, z['id']
        lista.append({'raza': z['bando'][:-1] + '_' + z['id'], 'nivel': nivel, 'stats': {k: puntos.get(k, 0) for k in SEIS}, 'equipo': equipo,
                      'inicial': {k: D['habilidades']['reglas']['stats']['base'] + z['stats'].get(k, 0) for k in SEIS}, 'da': valores(z, nivel, puntos, equipo)})
    (RAIZ / 'pruebas/stats_raza.json').write_text(json.dumps({'casos': lista}, ensure_ascii=False, indent=1) + '\n', 'utf8')
    print(len(lista), 'personajes en pruebas/stats_raza.json')
