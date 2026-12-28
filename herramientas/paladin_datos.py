"""El Paladín: la clase del Mastín tibetano, que también pueden elegir el Rottweiler y el Pastor alemán. Era el Tanque hasta el 28 dic 2026.

    python3 herramientas/paladin_datos.py && python3 herramientas/clases_datos.py

Pone sus tres ramas en juego/datos/habilidades.json, sin tocar nada más. Correrlo dos veces deja lo mismo.

Las ramas son los tres oficios del paladín de toda la vida (pegar con el escudo, castigar con luz, cuidar a los suyos), pero con nombres, cosas y maneras propias: todo sale de la
puerta del refugio, del farol y de la cuerda del Mastín. La de la lanza no está: esa ya es del Guardián.

- La clase sigue siendo «tanque» por dentro (clases.json): así los personajes guardados no pierden nada. Las habilidades que ya no existen devuelven sus puntos solas, en el juego
  (progresion.gd, desde_diccionario) y en el servidor.
- Cinco vienen de las de antes: Portazo (Golpe de escudo), Echar la tranca (Coraza de montaña), Refugio (Bastión), Pisotón de luz (Temblor) y Provocar, que queda igual.
- Las diez que salieron (Empujón, Mazazo, Golpe sísmico, Terremoto, Avalancha, Pelaje de nieve, Aullido helado, Bola de nieve, Alud y Guardián del Himalaya) siguen guardadas: sus
  datos en habilidades.py y habilidades_extra.py, sus efectos en recetas_montana.gd y sus gestos en mastin_tibetano_pelea.py (GUARDADAS).
- Lo que hace cada una por dentro: juego3d/habilidades/paladin.gd. Cómo se ve: juego3d/habilidades/recetas_paladin.gd.

Claves nuevas de «mecanica»:
  vuelve        lo que pega la puerta al volver, en % (Puerta voladora)
  cuesta_vida   % de la vida máxima que paga al lanzarla; nunca baja de 1        cuesta_golpe   lo mismo, por cada golpe normal (Sacrificio)
  quieto        segundos que se queda en el lugar
  forma "cruz"  los cuatro brazos de una cruz: alcance (hacia cada lado) y ancho
  sigue         el golpe persigue al que eligió aunque camine                    ignora         % de la defensa del otro que no cuenta (entre jugadores)
  pvp           % de ese daño que le hace a otro jugador
  herido        cura al que tenga menos vida, él incluido                        detras         a los aliados que tiene detrás
  max_aliados   a cuántos amarra (Cordada)                                        canta          bendiciones y maldiciones del Canto de la montaña
Mejoras nuevas (suben con el rango): tranca (% de bloquear un golpe entero), refleja (% que devuelve al que pega de cerca), refugio (% menos de lo que viene de lejos), sacrificio (%
de su vida máxima que suma cada golpe normal).
"""
import json, re, unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
HAB = RAIZ / 'juego/datos/habilidades.json'
WEB = RAIZ / 'servidor/web/datos/razas.json'
RAZA = 'mastin_tibetano'
CLASE, ANTES = 'Paladín', 'Tanque'
FILA = {'a1': (0, 1), 'm1': (0, 2), 'a2': (1, 0), 'a3': (1, 2), 'm2': (2, 0), 'pas': (2, 1), 'a4': (3, 1), 'defin': (4, 1)}         # fila y columna de cada una, como en las demás clases
ORDEN = ['a1', 'm1', 'a2', 'a3', 'm2', 'pas', 'a4', 'defin']


def slug(n): return re.sub(r'[^a-z0-9]+', '_', unicodedata.normalize('NFD', n).encode('ascii', 'ignore').decode().lower()).strip('_')
def ide(n): return f'{RAZA}__{slug(n)}'
def A(nombre, mana, enf, texto, mec, efecto): return dict(tipo='activa', nombre=nombre, mana=mana, enfriamiento=enf, texto=texto, mecanica=mec, efecto=efecto)
def P(nombre, texto): return dict(tipo='pasiva', nombre=nombre, texto=texto)
def mas(nombre, de): return dict(tipo='mejora', nombre=nombre, texto=f'{de} hace +10% de daño por rango.', mejora=dict(habilidad=ide(de), danio=10), requiere=ide(de))
def antes(nombre, de): return dict(tipo='mejora', nombre=nombre, texto=f'{de} se recarga 1 s antes por rango.', mejora=dict(habilidad=ide(de), enfriamiento=-1), requiere=ide(de))
def stat(nombre, s, pct, que): return dict(tipo='mejora', nombre=nombre, texto=f'+{pct}% de {que} por rango.', mejora=dict(stat=s, pct=pct))


RAMAS = [
    # ------------------------------------------------------------------ Escudo: pega con la puerta
    dict(nombre='Escudo', icono='escudo', luz=(), habilidades=dict(
        a1=A('Portazo', 8, 6, 'Golpe con la puerta (120%) que empuja al enemigo y lo aturde 1 s.',
             dict(forma='objetivo', alcance=2, pct=120, estado=dict(tipo='aturdido', s=1), estado2=dict(tipo='empujado', s=.35, valor=2)),
             'La puerta sale hecha luz un paso más adelante que la de madera.'),
        m1=mas('Puerta reforzada', 'Portazo'),
        a2=A('Puerta voladora', 12, 8, 'Lanza la puerta girando 8 bloques: 130% a todos los que cruza, y 70% más cuando le vuelve al brazo.',
             dict(forma='linea', alcance=8, ancho=1.4, pct=130, perfora=True, retraso=.1, vuelve=70),
             'La puerta vuela acostada, dando vueltas, con una estela de luz de farol, y vuelve sola.'),
        a3=A('Echar la tranca', 10, 22, '10 s con la tranca puesta: 30% de probabilidad de bloquear un golpe entero.',
             dict(forma='propio', duracion=10, mejora=dict(tranca=30)),
             'Una tranca de luz cruza la puerta; cada golpe que bloquea la hace sonar.'),
        m2=antes('Bisagras aceitadas', 'Puerta voladora'),
        pas=P('Puerta maciza', 'Mientras más defensa tienes, más pegas con la puerta: el 50% de lo que tu defensa le baja a los golpes se suma al daño de Portazo, Puerta voladora y '
              'Cinco portazos.'),
        a4=A('Aldabazo', 18, 22, '8 s: la cara de oro de la puerta le devuelve el 40% del daño a quien te pega de cerca.',
             dict(forma='propio', duracion=8, mejora=dict(refleja=40)),
             'La aldaba golpea sola y su cara de oro crece delante de la puerta; cada golpe que devuelve sale de su boca.'),
        defin=A('Cinco portazos', 32, 28, 'Cinco portazos seguidos al mismo enemigo (85% cada uno). El último lo derriba 1,2 s.',
                dict(forma='objetivo', alcance=2.6, pct=85, golpes=5, cada=.26, estado_ultimo=dict(tipo='derribado', s=1.2)),
                'De frente, de un lado, del otro, desde abajo y de lleno: cada uno deja una puerta de luz marcada en el aire.'))),
    # ------------------------------------------------------------------ Gran Cruz: pega con la luz del farol
    dict(nombre='Gran Cruz', icono='luz', luz=('a1', 'a2', 'a3', 'a4', 'defin'), habilidades=dict(
        a1=A('Mazazo en cruz', 10, 5, 'Dos mazazos de luz cruzados (90% cada uno). El segundo puede cegar 2 s (25%).',
             dict(forma='objetivo', alcance=2.2, pct=90, golpes=2, cada=.22, estado_ultimo=dict(tipo='cegado', s=2, valor=30, prob=25)),
             'Uno de arriba abajo y otro de lado: queda una cruz de luz en el aire.'),
        m1=mas('Mecha nueva', 'Mazazo en cruz'),
        a2=A('Luz del farol', 14, 12, 'Levanta el farol y cura al que esté peor, tú o un aliado a 6 bloques: 12% de su vida máxima.',
             dict(forma='aliado', alcance=6, cura=12, herido=True, retraso=.3),
             'La luz del farol se abre en rayos tibios y envuelve al que cura.'),
        a3=A('Pisotón de luz', 14, 12, 'Un pisotón de luz golpea a todos los que tienes a 3 bloques (110%) y los empuja.',
             dict(forma='circulo', radio=3, pct=110, retraso=.15, estado=dict(tipo='empujado', s=.35, valor=2.5)),
             'La luz revienta debajo de su pata y corre por las grietas del suelo.'),
        m2=antes('Aceite de farol', 'Luz del farol'),
        pas=P('Fe', '+6% de vida máxima. Le haces 12% más de daño a la Oscuridad, y ella te hace 12% menos.'),
        a4=A('Gran cruz', 22, 16, 'La luz sale por la mirilla y dibuja una cruz en el piso, 5 bloques hacia cada lado: 4 golpes de 75% que pueden cegar. Te cuesta el 10% de tu vida.',
             dict(forma='cruz', alcance=5, ancho=2.2, pct=75, golpes=4, cada=.35, retraso=.55, quieto=1.7, cuesta_vida=10, estado=dict(tipo='cegado', s=2, valor=30, prob=15)),
             'Se arrodilla detrás de la puerta plantada y la luz del farol pasa por la mirilla: una cruz enorme en el suelo que late cuatro veces.'),
        defin=A('Cae la cumbre', 34, 35, 'Una cumbre de luz le cae encima a un enemigo a 8 bloques: 400% sin importar su defensa (240% a otro jugador), y lo derriba 1,2 s.',
                dict(forma='objetivo', alcance=8, pct=400, retraso=.9, sigue=True, ignora=100, pvp=60, estado=dict(tipo='derribado', s=1.2)),
                'La cumbre de su casco, hecha luz y del porte de una casa, baja del cielo y se le clava encima.'))),
    # ------------------------------------------------------------------ Devoción: cuida al grupo
    dict(nombre='Devoción', icono='devocion', luz=(), habilidades=dict(
        a1=A('Provocar', 10, 12, 'Los enemigos cercanos te atacan a ti 5 s.',
             dict(forma='circulo', radio=5, estado=dict(tipo='provocado', s=5)),
             'Tres portazos en el suelo y una flecha roja sobre cada enemigo que apunta hacia él.'),
        m1=antes('Voz de trueno', 'Provocar'),
        a2=A('Cordada', 18, 24, 'Ata con una cuerda de luz a tus aliados a 8 bloques (hasta 4) por 10 s: la mitad del daño que les hagan lo recibes tú. A todos les da 10% de defensa.',
             dict(forma='circulo', radio=8, duracion=10, aliados=True, cubre=50, max_aliados=4, mejora=dict(defensa=10)),
             'Una cuerda de luz va de su pecho a cada aliado; cuando le pegan a uno, el golpe corre por la cuerda hasta él.'),
        a3=A('Refugio', 16, 24, 'Planta la puerta 8 s: tú y los aliados que tengas detrás reciben 40% menos del daño que viene de lejos.',
             dict(forma='circulo', radio=4.5, duracion=8, aliados=True, detras=True, mejora=dict(refugio=40)),
             'De la puerta se abren a los dos lados otras puertas de luz, como un biombo.'),
        m2=stat('Piel de yak', 'vida', 2, 'vida máxima'),
        pas=P('Inamovible', 'No te pueden empujar ni derribar.'),
        a4=A('Sacrificio', 20, 20, '8 s: cada golpe normal suma el 4% de tu vida máxima como daño, y te cuesta el 2% de tu vida.',
             dict(forma='propio', duracion=8, mejora=dict(sacrificio=4), cuesta_golpe=2),
             'Se golpea el pecho con el mazo y el corazón se le enciende; con cada golpe, un latido de luz roja.'),
        defin=A('Canto de la montaña', 38, 60, 'Canta 6 s sin moverse. Cada 1,5 s tu grupo (a 6 bloques) recibe una bendición al azar, y los enemigos un golpe de 40% y una maldición.',
                dict(forma='circulo', radio=6, pct=40, cada=1.5, duracion=6, retraso=.6, quieto=6.4, canta=dict(
                    bendice=[dict(nombre='Fuerza de la montaña', mejora=dict(danio=20), s=6), dict(nombre='Piel de roca', mejora=dict(defensa=30), s=6),
                             dict(nombre='Sopa caliente', cura=8), dict(nombre='Viento a favor', mejora=dict(velocidad_ataque=20, velocidad=15), s=6),
                             dict(nombre='Aire puro', quita_estados=True, cura=4)],
                    maldice=[dict(tipo='frenado', s=3, valor=40), dict(tipo='debilitado', s=4, valor=25), dict(tipo='cegado', s=3, valor=35), dict(tipo='marcado', s=4, valor=20),
                             dict(tipo='aturdido', s=1)])),
                'Canta con la voz de abajo de la garganta: el aire tiembla en aros, y de cada nota sale una bandera de luz o una piedra que cae.'))),
]


def rama(r):
    L = []
    for k in ORDEN:
        h = r['habilidades'][k]; f, c = FILA[k]
        d = dict(tipo=h['tipo'], nombre=h['nombre'], icono=r['icono'])
        for q in ('mana', 'enfriamiento', 'texto'):
            if q in h: d[q] = h[q]
        if k == 'defin': d['definitiva'] = True
        for q in ('mecanica', 'efecto', 'mejora'):
            if q in h: d[q] = h[q]
        if k in r['luz']: d['elemento'] = 'luz'
        d.update(fila=f, col=c, nivel=5*f + 1, rango_max=3 if k == 'defin' else 5)
        if k == 'defin': d['requiere'] = ide(r['habilidades']['a4']['nombre'])
        elif 'requiere' in h: d['requiere'] = h['requiere']
        d['id'] = ide(h['nombre']); L.append(d)
    return dict(nombre=r['nombre'], icono=r['icono'], habilidades=L)


def main():
    D = json.loads(HAB.read_text('utf8')); Z = next(z for z in D['razas'] if z['id'] == RAZA)
    Z['clase'] = CLASE; Z['ramas'] = [rama(r) for r in RAMAS]
    E = D['reglas']['equilibrio']['clases']
    if ANTES in E: D['reglas']['equilibrio']['clases'] = {(CLASE if k == ANTES else k): v for k, v in E.items()}
    ids = [h['id'] for r in Z['ramas'] for h in r['habilidades']]; assert len(set(ids)) == 24, ids
    HAB.write_text(json.dumps(D, ensure_ascii=False, indent=1), 'utf8')
    for r in Z['ramas']: print(r['nombre'] + ':', ', '.join(h['nombre'] for h in r['habilidades']))
    # la web muestra cuatro por rama (dos activas, la pasiva y la definitiva), con los niveles de siempre
    W = json.loads(WEB.read_text('utf8'))
    for z in W.values(): z['clase'], z['clases'] = CLASE if z['clase'] == ANTES else z['clase'], [CLASE if c == ANTES else c for c in z['clases']]
    ver = lambda h, k, niv: dict(nombre=h['nombre'], nivel=niv, tipo='definitiva' if k == 'defin' else h['tipo'], texto=h['texto'])
    W['perro_' + RAZA]['ramas'] = [dict(nombre=r['nombre'], habilidades=[ver(r['habilidades'][k], k, n) for k, n in zip(('a1', q, 'pas', 'defin'), (1, 10, 20, 30))])
                                   for r, q in zip(RAMAS, ('a2', 'a4', 'a2'))]
    WEB.write_text(json.dumps(W, ensure_ascii=False, separators=(',', ':')), 'utf8')


if __name__ == '__main__': main()
