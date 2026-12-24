"""Tabla de ataques de la Hiena Punk. TODOS LOS NÚMEROS SON UNA PROPUESTA: el equilibrio lo decide wAr.

La idea: pinta el piso y el piso pelea por ella. Antes de cada ataque agita la lata y el color de la pintura dice qué te va a
hacer: amarillo te pega, rojo te quema, morado te ciega. Con la cadena llega lejos; con la patineta, a todas partes.
Reglas que siguen todos:
  - Se puede esquivar siempre. El jugador camina a 3 bloques por segundo y reacciona en unos 0,47 s: el aviso dura por lo menos radio / 3 + 0,47.
  - Ningún golpe pasa de 2 veces su ataque (más que eso el servidor no lo cuenta).
  - Solo cinco quitan el control (uno derriba, uno eleva, uno amarra, uno asusta, uno arrastra) y ninguno junta dos. Después de uno, el jugador queda
    «firme» DESCANSO segundos (la regla del aguante de estados.gd: nunca más de 2 s seguidos sin mando).
  - Tres tienen un lugar seguro que hay que encontrar: pegarse a ella (Vaivén), la espalda (Carcajada) y los ojos del dibujo (Obra maestra).
  - Cada ataque fuerte le deja al jugador un momento para pegarle («abre»).

danio, extra: veces su ATQ. extra = lo que hace el estado en total (fuego). valor: % del estado, o bloques si empuja.
alcance, radio: bloques. aviso, dura, espera, zona, abre: segundos. zona = cuánto queda lo que deja.

    python3 herramientas/punk_tabla.py      muestra la tabla y revisa sus reglas
    python3 herramientas/punk_tecnicas.py   la pasa al formato con que pelean los monstruos (criatura_tecnica.gd)
"""

VELOCIDAD, REACCION, DESCANSO, TOPE = 3.0, .47, 3.0, 2.0          # los mismos de ataques_monstruos.py y estados.gd
TIEMPO = 1/3                                                      # un tiempo de la música: 180 por minuto
CONTROL = ('derribado', 'elevado', 'aturdido', 'enredado', 'aterrorizado', 'arrastrado')
# estado -> (cómo se lee, color). Los mismos colores de los otros monstruos: un color, un estado.
ESTADOS = dict(empujado=('Empujado', '#e8e2d2'), derribado=('Derribado', '#ff9a3c'), elevado=('Elevado', '#5fe0f2'), frenado=('Frenado', '#f2c22e'), cegado=('Cegado', '#a86be8'), debilitado=('Debilitado', '#6fa3d8'),
               quemado=('Quemado', '#ff5a2a'), aterrorizado=('Asustado', '#ff6fa8'), arrastrado=('Arrastrado', '#7ee08a'), enredado=('Enredado', '#d9a26a'), marcado=('Marcado', '#ff4a4a'), acelerada=('Se acelera', '#c8f02e'))

def A(clip, nombre, danio, alcance, radio, aviso, espera, estados, esquiva, sirve, **k): return dict(dict(clip=clip, nombre=nombre, danio=danio, extra=0, golpes=1, alcance=alcance, radio=radio, aviso=round(aviso*TIEMPO, 3), espera=espera, zona=0, abre=0, estados=estados, vida=1.0, esquiva=esquiva, sirve=sirve), **k)
e = lambda n, dura, valor=0: dict(estado=n, dura=dura, valor=valor)

# el aviso va en tiempos de la música: 3 = 1 segundo, 4 = 1,33
ATAQUES = [
    A('Candadazo', 'Candadazo', .8, 2.6, .8, 3, 2, [], 'un paso al lado', 'El ataque básico: el candado cae de arriba.'),
    A('Vaiven', 'Vaivén', .5, 3.2, 2.0, 4, 8, [], 'pégate a ella: la cadena pega solo de lejos', 'Castiga al que se cree a salvo a tres bloques.', golpes=2),
    A('Rompehuesos', 'Rompehuesos', 1.2, 1.7, .9, 3, 10, [e('marcado', 4, 20)], 'retrocede cuando abre la boca', 'La mordida más fuerte de la isla: después recibes más daño.'),
    A('Pintura_en_la_cara', 'Pintura en la cara', .2, 3, 1.2, 3, 11, [e('cegado', 3, 40)], 'ponte a su costado', 'Tus golpes fallan más mientras te limpias.'),
    A('Firma_pegajosa', 'Firma pegajosa', .2, 5, 1.6, 4, 12, [e('frenado', 2, 45)], 'sal del charco amarillo', 'Firma el piso: ese pedazo ya no es tuyo.', zona=4),
    A('Raya_caliente', 'Raya caliente', .5, 6, .9, 4, 14, [e('quemado', 3)], 'cruza la raya antes de que raspe la cadena', 'Pinta una raya y la prende con las chispas.', extra=.6, zona=3),
    A('Paseo', 'Te saca a pasear', .5, 5, .6, 3, 16, [e('arrastrado', 1.2)], 'un paso al lado cuando la lanza', 'Te engancha y te lleva seis bloques detrás de la patineta.'),
    A('Candado_al_tobillo', 'Candado al tobillo', .4, 6, .6, 3, 13, [e('enredado', 1.2)], 'sáltalo: viene a ras de piso', 'Te amarra los pies. Todavía puedes pegar.'),
    A('Palanca', 'Palanca', .8, 1.7, .9, 3, 12, [e('elevado', 1.0)], 'aléjate de la punta de la patineta', 'Pisa la cola y la punta te manda al cielo. Es la única que eleva.'),
    A('Patineta_suelta', 'Patineta suelta', .6, 8, .6, 3, 10, [e('derribado', .8)], 'sáltala, y ojo que vuelve', 'La tira sola: si la pisas, te vas de espalda.', golpes=2),
    A('Derrape', 'Derrape', .7, 6, 1.0, 4, 11, [e('empujado', 0, 3)], 'sal de la franja', 'Se te viene encima patinando y frena de lado.', abre=.7),
    A('Hoyo_pintado', 'Hoyo pintado', 1.3, 8, 1.2, 4, 15, [], 'camina cuando el piso se ponga negro', 'Pinta un hoyo, se mete, y sale mordiendo debajo de ti.', abre=1.0),
    A('Carcajada', 'Carcajada', .3, 3.6, 3.0, 5, 16, [e('aterrorizado', .9)], 'ponte a su espalda', 'Sales corriendo. Es la risa de siempre, ahora con eco.'),
    A('Bombardeo', 'Bombardeo de Pelusa', .35, 8, .9, 3, 13, [], 'no pares de caminar', 'Pelusa te sigue por el aire y suelta tres latas.', golpes=3),
    A('Remolino', 'Remolino de cadena', .35, 2.4, 2.2, 4, 10, [e('empujado', 0, 1.5)], 'sal del círculo', 'Para cuando la rodean varios.', golpes=3),
    A('Globo_de_chicle', 'Globo de chicle', .4, 6, 1.0, 6, 14, [e('debilitado', 4, 30)], 'reviéntalo de lejos: te sigue lento', 'El chicle de arándano se te pega en las manos: pegas menos.'),
    A('Pogo', 'Pogo', 0, 0, 0, 4, 24, [e('acelerada', 6, 25)], 'tres golpes le cortan el baile', 'Salta hasta enojarse: después pega y patina más rápido.', vida=.7),
    A('Obra_maestra', 'Obra maestra', 1.4, 5, 4.0, 12, 40, [e('quemado', 3)], 'métete en un ojo del dibujo: es lo único que no arde', 'Pinta su cara en el piso y la prende entera. Después se queda mirándola.', extra=.5, vida=.35, abre=3.0)]
DE = {a['clip']: a for a in ATAQUES}

def num(x): return f'{round(x, 2):g}'.replace('.', ',')
def aviso(a): return num(round(a['aviso'], 1))
def texto_estado(q):
    n = ESTADOS[q['estado']][0]
    if q['estado'] == 'empujado': return f"{n} {num(q['valor'])} bloques"
    return n + (f" {q['valor']} %" if q['valor'] else '') + f" {num(q['dura'])} s"
def color(q): return ESTADOS[q['estado']][1]
def revisa():
    """Que la propuesta cumpla sus propias reglas."""
    mal = []
    for a in ATAQUES:
        if a['aviso'] + 1e-6 < a['radio']/VELOCIDAD + REACCION and a['radio']: mal.append(f"{a['nombre']}: avisa {a['aviso']} s y salir toma {a['radio']/VELOCIDAD + REACCION:.2f}")
        if max(a['danio'], a['danio'] + (a['extra'] if not a['estados'] else 0)) > TOPE: mal.append(a['nombre'] + ': pasa el tope de daño')
        if sum(q['estado'] in CONTROL for q in a['estados']) > 1: mal.append(a['nombre'] + ': dos controles')
        for q in a['estados']:
            if q['estado'] in CONTROL and q['dura'] > 1.5: mal.append(a['nombre'] + ': control muy largo')
    if sum(any(q['estado'] == 'elevado' for q in a['estados']) for a in ATAQUES) != 1: mal.append('eleva más de una')
    if sum(any(q['estado'] in CONTROL for q in a['estados']) for a in ATAQUES) > 5: mal.append('demasiados quitan el control')
    return mal

if __name__ == '__main__':
    for a in ATAQUES: print(f"{a['nombre']:22} {num(a['danio'])}{'x' + str(a['golpes']) if a['golpes'] > 1 else ''}{' +' + num(a['extra']) if a['extra'] else '':6} alc {num(a['alcance']):4} aviso {aviso(a):5} cada {num(a['espera']):4} {', '.join(map(texto_estado, a['estados'])) or '-':28} {a['esquiva']}")
    print(len(ATAQUES), revisa() or 'cumple sus reglas')
