"""El Chamán del Mastín tibetano: un árbol propio, distinto del Chamán sanador del Golden retriever y del Labrador (29 dic 2026).

    python3 herramientas/mastin_chaman_datos.py && python3 herramientas/clases_datos.py        (con PRENDER=1 o PRENDER=0 cambia además el interruptor)

Pone sus tres ramas en juego/datos/habilidades.json, en «arboles», sin tocar las de las razas. Correrlo dos veces deja lo mismo.

- La clase sigue siendo «chaman» y su arma, su ropa y su stat siguen siendo los de siempre (la casa es golden_retriever); lo que cambia es de dónde salen sus habilidades: del árbol cuya
  «raza» y «clase_id» calzan con él. «apagado»: nadie lo usa todavía. Lo leen igual el juego (clases.gd, Clases.arbol) y el servidor (P.arbol): se prende en un solo lugar.
- El que ya tuviera puntos en las habilidades de antes los recupera solo, como cada vez que una habilidad deja de existir.
- Lo que hace cada una por dentro: juego3d/habilidades/chaman.gd. Cómo se ve: recetas_totem.gd y recetas_maldicion.gd.

Sus tres reglas:
  1. El tótem va y vuelve. Hay uno solo, el que lleva en la mano. Tocar un tótem lo planta; tocar el mismo otra vez lo llama de vuelta, y les hace algo a los que cruza; tocar otro
     tótem le cambia el elemento ahí mismo.
  2. Los elementos se mezclan. El animal que llega al tótem reacciona con él: hay seis mezclas (abajo). Con el mismo elemento dos veces, el animal sale gigante.
  3. La definitiva se gana jugando. Cada mezcla enciende una cara del tótem, y también juntar dos maldiciones distintas en el mismo enemigo. Con las tres, está lista. Después de usarla,
     las caras duermen «reglas.duermen» segundos.

Claves de «mecanica» (todas con forma "chaman"):
  hace           qué función de chaman.gd la hace
  elem           agua, fuego, tierra o rayo: con esto se mezclan
  apoyos         lo que les da a los suyos; cada uno es una mecánica chica (cura, escudo, mejora...) y se manda por su lugar en la lista
  caras          cuántas caras encendidas pide (las definitivas)
  espera         segundos entre una vez y la otra, en las dos pasivas que se ven (Vuelta del otro lado y Paso de espíritu)
  tope_golpes, tope_s, tope_pct   lo más que le acepta el servidor contra otros jugadores: cuántos golpes, por cuántos segundos y de cuánto cada uno
"""
import json, os, re, unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
HAB = RAIZ / 'juego/datos/habilidades.json'
YO = 'mastin_chaman'
FILA = {'a1': (0, 1), 'm1': (0, 2), 'a2': (1, 0), 'a3': (1, 2), 'm2': (2, 0), 'pas': (2, 1), 'a4': (3, 1), 'defin': (4, 1)}         # fila y columna, como en las demás clases
ORDEN = ['a1', 'm1', 'a2', 'a3', 'm2', 'pas', 'a4', 'defin']
ELEMENTO = {'agua': 'agua', 'fuego': 'fuego', 'tierra': 'naturaleza', 'rayo': 'electrico', 'sombra': 'oscuridad'}                         # el suyo -> el del juego (elementos.gd)
ICONO = {'agua': 'agua', 'fuego': 'fuego', 'tierra': 'tierra', 'rayo': 'electricidad', 'sombra': 'maldicion', '': 'espiritu'}             # para los colores y sonidos de siempre


def slug(n): return re.sub(r'[^a-z0-9]+', '_', unicodedata.normalize('NFD', n).encode('ascii', 'ignore').decode().lower()).strip('_')
def ide(n): return f'{YO}__{slug(n)}'
def A(nombre, dibujo, elem, mana, enf, texto, mec, efecto): return dict(tipo='activa', nombre=nombre, dibujo=dibujo, elem=elem, mana=mana, enfriamiento=enf, texto=texto, mecanica=mec, efecto=efecto)
def P(nombre, dibujo, elem, texto, mec=None): return dict(tipo='pasiva', nombre=nombre, dibujo=dibujo, elem=elem, texto=texto, **(dict(mecanica=mec) if mec else {}))
def mas(nombre, de, dibujo, elem): return dict(tipo='mejora', nombre=nombre, dibujo=dibujo, elem=elem, texto=f'{de}: +10% de efecto por rango.', mejora=dict(habilidad=ide(de), danio=10), requiere=ide(de))
def stat(nombre, s, pct, que, dibujo, elem): return dict(tipo='mejora', nombre=nombre, dibujo=dibujo, elem=elem, texto=f'+{pct}% de {que} por rango.', mejora=dict(stat=s, pct=pct))


# ------------------------------------------------------------------ las seis mezclas: tótem de un elemento + animal del otro
R_TOTEM = 3.6                                       # el círculo del tótem
MEZCLAS = {
    'corriente': dict(nombre='Corriente', de=['agua', 'rayo'], pct=110, radio=5, mojados=9, estado=dict(tipo='paralizado', s=1.2), texto='El rayo corre por el agua: les pega a todos los mojados y los deja tiesos.'),
    'barro': dict(nombre='Barro', de=['agua', 'tierra'], pct=60, radio=4.6, estado=dict(tipo='enredado', s=2.5), texto='Quedan pegados al suelo.'),
    'vapor': dict(nombre='Vapor', de=['agua', 'fuego'], pct=60, radio=5, estado=dict(tipo='cegado', s=4, valor=60), texto='Una nube donde los enemigos fallan sus golpes.'),
    'lava': dict(nombre='Lava', de=['fuego', 'tierra'], pct=34, radio=4.2, golpes=7, cada=.5, texto='El suelo hierve 3 segundos y medio.'),
    'estallido': dict(nombre='Estallido', de=['fuego', 'rayo'], pct=145, radio=5, estado=dict(tipo='elevado', s=1.1, valor=2.4), texto='Revienta y los manda por el aire.'),
    'iman': dict(nombre='Imán', de=['tierra', 'rayo'], pct=80, radio=6.5, retraso=.6, estado=dict(tipo='aturdido', s=.9), texto='Los junta a todos en el medio.'),
}
GIGANTE = dict(pct=1.5, radio=1.45, porte=1.55)      # el mismo elemento dos veces
REGLAS = dict(radio=R_TOTEM, vuelta_ancho=1.7, vuelta_pct=60, lejos=20, duermen=15, llama=12, gigante=GIGANTE,
              que_es='radio: el círculo del tótem. vuelta_*: lo que le pega a los que cruza al volver. lejos: si su dueño se aleja más que esto, el tótem vuelve solo. duermen: segundos en que las '
                     'caras no se encienden después de una definitiva. llama: desde cuán lejos el tótem llama a los animales. gigante: cuánto más pega, abarca y mide el animal del mismo elemento.')


def totem(elem, dur, apoyos, **k):
    return dict(forma='chaman', hace='totem', elem=elem, alcance=8, radio=R_TOTEM, duracion=dur, cada=1, pct=REGLAS['vuelta_pct'], apoyos=apoyos, **k)


RAMAS = [
    # ------------------------------------------------------------------ Tótems: el que lleva en la mano, que va y vuelve
    dict(nombre='Tótems', icono='espiritu', habilidades=dict(
        a1=A('Tótem de agua', 'ch_totem_agua', 'agua', 14, 13, 'Lo planta 12 s. Moja a los enemigos que tiene cerca y cada segundo cura 5% al tuyo que esté peor. Tócalo de nuevo: vuelve, y cura 10% a los tuyos que cruza.',
             totem('agua', 12, [dict(cura=5, uno=True), dict(cura=10)], moja=4),
             'El tótem gira por el aire, se clava y le brota un charco. Al volver deja una estela de agua.'),
        m1=mas('Cara de oso', 'Tótem de agua', 'ch_cara_oso', 'agua'),
        a2=A('Tótem de fuego', 'ch_totem_fuego', 'fuego', 14, 13, 'Lo planta 12 s. Los golpes de los tuyos que estén cerca de él queman (25% en 3 s). Tócalo de nuevo: vuelve, y deja un camino de fuego (30% cada medio segundo).',
             totem('fuego', 12, [dict(mejora=dict(arde=25), duracion=1.7)], camino=dict(s=3, cada=.5, pct=30, ancho=1.7)),
             'Llamas alrededor del tótem, y las manos de los suyos encendidas.'),
        a3=A('Tótem de tierra', 'ch_totem_tierra', 'tierra', 16, 15, 'Lo planta 12 s. Cada 4 s les pone a los tuyos que estén cerca un escudo de piedra (10% de su vida). Tócalo de nuevo: vuelve, y trae arrastrando a los enemigos que cruza.',
             totem('tierra', 12, [dict(escudo=10, duracion=4.6, piedras=True)], escudo_cada=4, arrastra=True),
             'Piedras que flotan alrededor del tótem y de los suyos.'),
        m2=stat('Madera honda', 'vida', 2, 'vida máxima', 'ch_madera', 'tierra'),
        pas=P('Vuelta del otro lado', 'ch_vuelta', 'agua', 'Si caes, te levantas solo con 35% de tu vida. Una vez cada 3 minutos.', dict(forma='chaman', hace='vuelta', cura=35, espera=180, duracion=1.75, pct=40, radio=4, tope_golpes=8, tope_s=5, tope_pct=40)),
        a4=A('Tótem de tormenta', 'ch_totem_tormenta', 'rayo', 18, 15, 'Lo planta 10 s. Cada segundo le tira un rayo (50%) a un enemigo que tenga cerca. Tócalo de nuevo: vuelve, y aturde 1,2 s a los que cruza.',
             totem('rayo', 10, [], rayo=50, aturde=1.2),
             'Una nube encima del tótem, que va repartiendo rayos.'),
        defin=A('Gran espíritu', 'ch_gran_espiritu', '', 34, 1, 'Pide las tres caras encendidas. Levanta a los tuyos que estén caídos a 8 bloques, y por 4 s nadie de tu grupo puede caer. Además cura 15%.',
                dict(forma='chaman', hace='gran', radio=8, apoyos=[dict(cura=15, mejora=dict(sin_ko=1), duracion=4)], revive=40, caras=3),
                'El espíritu del mastín, enorme, se para detrás de él y los abraza a todos.'))),
    # ------------------------------------------------------------------ Espíritus: animales que pasan, pegan y se van
    dict(nombre='Espíritus', icono='alma', habilidades=dict(
        a1=A('Zorro de fuego', 'ch_zorro', 'fuego', 10, 6, 'Un zorro salta de un enemigo a otro, hasta 3 (110% a cada uno), y los deja quemándose. Si hay un tótem plantado, pasa por él.',
             dict(forma='chaman', hace='zorro', elem='fuego', alcance=9, pct=110, saltos=3, estado=dict(tipo='quemado', s=3, valor=30)),
             'El zorro corre envuelto en llamas y se deshace en chispas.'),
        m1=mas('Patas de brasa', 'Zorro de fuego', 'ch_huella', 'fuego'),
        a2=A('Yak de tierra', 'ch_yak', 'tierra', 12, 9, 'Un yak embiste derecho 10 bloques: 130% a los que choca, y los empuja.',
             dict(forma='chaman', hace='yak', elem='tierra', alcance=10, ancho=2.6, pct=130, estado=dict(tipo='empujado', s=.35, valor=2.2)),
             'El yak levanta polvo y piedras a cada paso.'),
        a3=A('Ballena', 'ch_ballena', 'agua', 16, 13, 'Una ballena salta del suelo y cae encima de los enemigos (140%). Los deja mojados, y a los tuyos que estén ahí los cura 12%.',
             dict(forma='chaman', hace='ballena', elem='agua', alcance=9, radio=3.2, pct=140, retraso=1.05, moja=4, apoyos=[dict(cura=12)]),
             'El suelo se abre como si fuera mar.'),
        m2=stat('Aliento del monte', 'mana', 3, 'maná máximo', 'ch_aliento', 'rayo'),
        pas=P('Paso de espíritu', 'ch_paso', 'agua', 'Con menos de 35% de vida te vuelves luz 4 s: corres 45% más rápido y te hacen la mitad del daño. Una vez cada 40 s.', dict(forma='chaman', hace='luz', bajo=35, espera=40, duracion=4)),
        a4=A('Águila del trueno', 'ch_aguila', 'rayo', 18, 10, 'Un águila baja en picada con un rayo: 210% a los que estén donde cae, y los aturde medio segundo.',
             dict(forma='chaman', hace='aguila', elem='rayo', alcance=9, radio=2, pct=210, retraso=.52, estado=dict(tipo='aturdido', s=.5)),
             'Cae del cielo, frena con las alas abiertas y se deshace.'),
        defin=A('Estampida', 'ch_estampida', '', 36, 1, 'Pide las tres caras encendidas. Pasan los cuatro animales juntos: 4 golpes de 80% a todo lo que tengan por delante, y salen volando. Si el tótem está plantado, reacciona con todos.',
                dict(forma='chaman', hace='estampida', alcance=14, ancho=6, pct=80, golpes=4, retraso=.35, caras=3, estado=dict(tipo='elevado', s=1, valor=2.4)),
                'El yak, el zorro, la ballena y el águila pasan corriendo a su lado.'))),
    # ------------------------------------------------------------------ Maldiciones: cada una le hace algo distinto
    dict(nombre='Maldiciones', icono='maldicion', habilidades=dict(
        a1=A('Cuervo en la cabeza', 'ch_cuervo', 'sombra', 10, 8, 'Un cuervo se le para encima 8 s. Cada vez que ese enemigo ataca, lo pica (45%).',
             dict(forma='chaman', hace='cuervo', alcance=10, pct=45, golpes=9, estado=dict(tipo='cuervo', s=8)),
             'El cuervo sale del farol, da la vuelta y se le acomoda en la cabeza.'),
        m1=mas('Pico afilado', 'Cuervo en la cabeza', 'ch_pico', 'sombra'),
        a2=A('Vuélvete ratón', 'ch_raton', 'sombra', 14, 18, 'Lo convierte en ratón 3 s: no puede atacar. Si el yak lo choca, sale volando como pelota (150%). A los jefes no los cambia: los deja más débiles.',
             dict(forma='chaman', hace='raton', alcance=9, pct=60, patada=150, estado=dict(tipo='raton', s=3), jefe=dict(tipo='debilitado', s=4, valor=25)),
             'Una nube morada, y donde estaba hay un ratoncito que tiembla.'),
        a3=A('Sombra clavada', 'ch_sombra', 'sombra', 12, 13, 'Le clava la sombra al suelo con tres clavos (30% cada uno). Por 6 s no puede irse de ahí: si lo intenta, la sombra lo trae de vuelta.',
             dict(forma='chaman', hace='sombra', alcance=9, pct=30, golpes=3, estado=dict(tipo='clavado', s=6, valor=2.4)),
             'La sombra se estira como elástico.'),
        m2=stat('Voz baja', 'ataque', 2, 'ataque', 'ch_voz', 'sombra'),
        pas=P('Maldición sobre maldición', 'ch_mas', 'sombra', 'Por cada maldición distinta que tenga encima un enemigo, le haces 6% más de daño.'),
        a4=A('Hilo maldito', 'ch_hilo', 'sombra', 20, 18, 'Ata hasta 4 enemigos con un hilo, 8 s (40% a cada uno). El 35% de lo que le hagas a uno les llega a los otros, y las mezclas los alcanzan a todos.',
             dict(forma='chaman', hace='hilo', alcance=9, radio=6, max_objetivos=4, pct=40, reparte=35, estado=dict(tipo='hilo', s=8)),
             'Un hilo morado que late y va de uno a otro.'),
        defin=A('Ojos de la lechuza', 'ch_lechuza', 'sombra', 36, 1, 'Pide las tres caras encendidas. Revienta todas las maldiciones a 12 bloques: un golpe de 130% por cada una, y 45% más fuertes por cada otra distinta que tenga ese enemigo.',
                dict(forma='chaman', hace='ojos', radio=12, pct=130, mas=45, retraso=1.27, caras=3, estado=dict(tipo='elevado', s=.9, valor=1.7)),
                'La lechuza abre las alas detrás de él, abre los ojos, y todo lo maldito revienta.'))),
]


CORTO = dict(corriente='quedan tiesos', barro='quedan pegados', vapor='fallan sus golpes', lava='el suelo quema', estallido='salen volando', iman='los junta')
QUIEN = dict(fuego=('zorro', 'el zorro'), tierra=('yak', 'el yak'), agua=('ballena', 'la ballena'), rayo=('águila', 'el águila')); EL = dict(agua='agua', fuego='fuego', tierra='tierra', rayo='tormenta')
def ayuda(k, h):
    """Lo que no cabe en el texto y hay que saber para jugarla: con qué se mezcla y cómo se encienden las caras. El panel lo muestra debajo."""
    m = h.get('mecanica', {}); e = m.get('elem')
    if h['tipo'] != 'activa': return None
    if k == 'defin': return 'Una cara se enciende con cada mezcla, y también cuando un mismo enemigo tiene dos maldiciones distintas. Después de la definitiva duermen 15 s.'
    if not e: return 'Dos maldiciones distintas en el mismo enemigo encienden una cara del tótem.'
    mz = lambda a, b: next((x, CORTO[c]) for c, y in MEZCLAS.items() for x in [y['nombre']] if set(y['de']) == {a, b})
    if m['hace'] == 'totem': return 'Mezclas: ' + ', '.join(f'{QUIEN[x][0]} = {mz(e, x)[0]} ({mz(e, x)[1]})' for x in QUIEN if x != e) + f'. {QUIEN[e][1].capitalize()} sale gigante.'
    return 'Con un tótem plantado: ' + ', '.join(f'{EL[x]} = {mz(e, x)[0]} ({mz(e, x)[1]})' for x in QUIEN if x != e) + f'. Con el de {EL[e]} sale gigante.'


def topes(m):
    """Lo más que el servidor le acepta contra otros jugadores."""
    por = 8                                          # a cuántos a la vez, como en las demás de área
    mez = max((MEZCLAS[k]['pct'], MEZCLAS[k].get('golpes', 1)) for k in MEZCLAS if m.get('elem') in MEZCLAS[k]['de']) if m.get('elem') and m['hace'] != 'totem' else (0, 0)
    n_mez = max([MEZCLAS[k].get('golpes', 1) for k in MEZCLAS if m.get('elem') in MEZCLAS[k]['de']] or [0]) if m['hace'] != 'totem' else 0
    if m['hace'] == 'totem':
        n = m['duracion']/m['cada'] if m.get('rayo') else 0
        return dict(tope_golpes=int(n + por*(1 + (m['camino']['s']/m['camino']['cada'] if m.get('camino') else 0))), tope_s=round(m['duracion'] + 5, 1), tope_pct=max(m['pct'], m.get('rayo', 0)))
    if m['hace'] == 'gran': return dict(tope_golpes=0, tope_s=5, tope_pct=0)
    if m['hace'] == 'estampida': return dict(tope_golpes=por*(4 + 3 + 7), tope_s=7, tope_pct=max(m['pct'], max(x['pct'] for x in MEZCLAS.values())))
    if m['hace'] == 'ojos': return dict(tope_golpes=por*4, tope_s=5, tope_pct=m['pct'] + 3*m['mas'])
    s = m.get('estado', {}).get('s', 0)
    base = {'zorro': m.get('saltos', 1), 'yak': por, 'ballena': por, 'aguila': por, 'cuervo': m.get('golpes', 1) + 1, 'raton': 1, 'sombra': 3, 'hilo': 4}[m['hace']]
    return dict(tope_golpes=int(base + por*n_mez), tope_s=round(4 + (s if m['hace'] in ('cuervo', 'raton') else 3), 1), tope_pct=round(max(m['pct']*(GIGANTE['pct'] if m.get('elem') else 1), mez[0], m.get('patada', 0))))


def rama(r):
    L = []
    for k in ORDEN:
        h = r['habilidades'][k]; f, c = FILA[k]
        d = dict(tipo=h['tipo'], nombre=h['nombre'], icono=ICONO[h['elem']], dibujo=h['dibujo'])
        for q in ('mana', 'enfriamiento', 'texto'):
            if q in h: d[q] = h[q]
        if k == 'defin': d['definitiva'] = True
        if 'mecanica' in h: d['mecanica'] = {**h['mecanica'], **(topes(h['mecanica']) if h['tipo'] == 'activa' else {})}
        for q in ('efecto', 'mejora'):
            if q in h: d[q] = h[q]
        if ayuda(k, h): d['ayuda'] = ayuda(k, h)
        if h['tipo'] == 'activa' and h['elem']: d['elemento'] = ELEMENTO[h['elem']]
        d.update(fila=f, col=c, nivel=5*f + 1, rango_max=3 if k == 'defin' else 5)
        if k == 'defin': d['requiere'] = ide(r['habilidades']['a4']['nombre'])
        elif 'requiere' in h: d['requiere'] = h['requiere']
        d['id'] = ide(h['nombre']); L.append(d)
    return dict(nombre=r['nombre'], icono=r['icono'], habilidades=L)


# el golpe básico queda con el elemento de lo último que usó (golpe_magico.gd): lo que puede dejar cada uno
GOLPE = {'agua': dict(estado='frenado', prob=20, s=2, valor=30), 'fuego': dict(estado='quemado', prob=25, s=3, valor=30), 'naturaleza': dict(estado='enredado', prob=10, s=1),
         'electrico': dict(estado='paralizado', prob=10, s=.7), 'oscuridad': dict(estado='debilitado', prob=20, s=3, valor=15)}
EQUILIBRIO = dict(danio=4, recibe=-2)


def main():
    D = json.loads(HAB.read_text('utf8'))
    antes = next((a for a in D.get('arboles', []) if a['id'] == YO), {})
    pide = os.environ.get('PRENDER')
    apagado = antes.get('apagado', True) if pide is None else pide != '1'
    yo = dict(id=YO, raza='mastin_tibetano', clase_id='chaman', apagado=apagado, clase='Chamán', bando='perros', stat_poder='inteligencia', arma='Tótem',
              texto='Planta su tótem, lo llama de vuelta y mezcla los elementos con animales de luz. Y maldice.',
              reglas=REGLAS, mezclas=MEZCLAS, ramas=[rama(r) for r in RAMAS])
    D['arboles'] = [a for a in D.get('arboles', []) if a['id'] != YO] + [yo]
    D['reglas']['equilibrio']['clases']['Chamán'] = EQUILIBRIO
    D['reglas']['golpe_magico']['clases']['Chamán'] = GOLPE
    D['reglas']['arboles'] = ('«arboles»: habilidades propias de una raza con una clase que comparte con otras (herramientas/mastin_chaman_datos.py). Mientras «apagado» sea true nadie lo usa. '
                              'El arma, la ropa y el stat siguen siendo los de la casa de la clase.')
    ids = [h['id'] for r in yo['ramas'] for h in r['habilidades']]; assert len(set(ids)) == 24, ids
    dib = [h['dibujo'] for r in yo['ramas'] for h in r['habilidades']]; assert len(set(dib)) == 24, dib
    HAB.write_text(json.dumps(D, ensure_ascii=False, indent=1), 'utf8')
    for r in yo['ramas']:
        print(r['nombre'] + ':')
        for h in r['habilidades']: print('   %-26s %s' % (h['nombre'], {k: v for k, v in h.get('mecanica', h.get('mejora', {})).items() if k.startswith('tope') or k in ('pct', 'stat', 'danio')}))
    print('apagado' if apagado else 'PRENDIDO')


if __name__ == '__main__': main()
