"""Tabla de ataques de la Hiena Carroñera. TODOS LOS NÚMEROS SON UNA PROPUESTA: el equilibrio lo decide wAr.

La idea: el tambor cuenta. Tizón, el murciélago, le pega al tambor de la espalda, y cada golpe suelta un aro del color del estado que viene; al último,
pega ella. Es lenta y pesada: cada ataque se ve venir, pero duele más que los de los demás. Y tiene una debilidad: nunca les pega a sus soldados.
Reglas que siguen todos:
  - Se puede esquivar siempre. El jugador camina a 3 bloques por segundo y reacciona en unos 0,47 s: el aviso dura por lo menos radio / 3 + 0,47.
  - Ningún golpe pasa de 2 veces su ataque (más que eso el servidor no lo cuenta).
  - Solo cinco quitan el control (uno aturde, uno eleva, uno derriba, uno enreda, uno asusta) y ninguno junta dos. Después de uno, el jugador queda
    «firme» DESCANSO segundos (la regla del aguante de estados.gd: nunca más de 2 s seguidos sin mando).
  - Tres tienen un lugar seguro que hay que encontrar: el costado (Cuerno), el hueco entre las sombras (Mil voces) y sus propios soldados (La horda entera).
  - Los más fuertes la dejan abierta un momento («abre»).

danio, extra: veces su ATQ. extra = lo que hace el estado en total (fuego, veneno). valor: % del estado, o bloques si empuja.
alcance, radio: bloques. aviso, dura, espera, zona, abre: segundos. zona = cuánto queda lo que deja.

    python3 herramientas/carronera_tabla.py      muestra la tabla y revisa sus reglas
    python3 herramientas/carronera_juego.py tabla   la pasa al formato con que pelean los monstruos (carronera_tecnicas.py, criatura_tecnica.gd)
"""

VELOCIDAD, REACCION, DESCANSO, TOPE = 3.0, .47, 3.0, 2.0          # los mismos de ataques_monstruos.py y estados.gd
TIEMPO = .5                                                       # un tiempo del tambor: 120 por minuto
CONTROL = ('derribado', 'elevado', 'aturdido', 'enredado', 'aterrorizado')
# estado -> (cómo se lee, color). Los mismos colores de los otros monstruos: un color, un estado.
ESTADOS = dict(empujado=('Empujado', '#e8e2d2'), derribado=('Derribado', '#ff9a3c'), elevado=('Elevado', '#5fe0f2'), aturdido=('Aturdido', '#ffe14a'), frenado=('Frenado', '#f2c22e'), cegado=('Cegado', '#a86be8'), debilitado=('Debilitado', '#6fa3d8'),
               quemado=('Quemado', '#ff5a2a'), veneno=('Veneno', '#7ed63a'), aterrorizado=('Asustado', '#ff6fa8'), enredado=('Enredado', '#d9a26a'), marcado=('Marcado', '#ff4a4a'), se_cura=('Se cura', '#58e08a'), enfurecida=('Pega más fuerte', '#ff3b2e'))

def A(clip, nombre, danio, alcance, radio, aviso, espera, estados, esquiva, sirve, **k): return dict(dict(clip=clip, nombre=nombre, danio=danio, extra=0, golpes=1, alcance=alcance, radio=radio, aviso=round(aviso*TIEMPO, 3), espera=espera, zona=0, abre=0, estados=estados, vida=1.0, esquiva=esquiva, sirve=sirve), **k)
e = lambda n, dura, valor=0: dict(estado=n, dura=dura, valor=valor)

# el aviso va en golpes de tambor: 2 = 1 segundo, 3 = 1,5
ATAQUES = [
    A('Tajo', 'Tajo de chatarra', .9, 2.6, .9, 2, 2, [], 'un paso al lado', 'El ataque básico: Herrumbre cae de arriba y se clava en la tierra.'),
    A('Tres_tajos', 'Marcha de tajos', .45, 3.0, 1.0, 2, 8, [e('marcado', 4, 20)], 'sal en diagonal: avanza con cada tajo', 'Uno por golpe de tambor. El tercero te deja marcado.', golpes=3),
    A('Reves', 'Revés oxidado', .7, 3.0, 1.5, 2, 9, [e('debilitado', 4, 30)], 'aléjate un paso o pégate a su espalda', 'Barre todo lo que tiene adelante. El óxido te quita fuerza.'),
    A('Cabezazo', 'Cabezazo de olla', .6, 1.8, .9, 2, 11, [e('aturdido', 1.0)], 'hazte a un lado cuando baje la cabeza', 'Suena como una campana. A ella también le queda sonando.'),
    A('Desentierro', 'Desentierro', .8, 2.4, 1.0, 2, 12, [e('elevado', 1.0)], 'corre cuando clave la cuchilla en la tierra', 'Hace palanca con todo el cuerpo y te saca volando con tierra y todo. Es el único que eleva.'),
    A('Aplaston', 'Cae la jefa', 1.3, 6, 1.8, 3, 14, [e('derribado', .8)], 'sal del círculo antes de que caiga', 'Salta y aterriza sentada. Después le cuesta levantarse.', abre=1.2),
    A('Bocado', 'Bocado con sal', 1.0, 1.8, .9, 2, 13, [e('se_cura', 0, 4)], 'retrocede cuando saque el salero', 'Te echa sal, te muerde y se cura con eso.'),
    A('Cuchilla', 'Herrumbre al vuelo', .6, 8, .8, 2, 12, [], 'sal de la línea y quédate afuera: va a buscarla corriendo', 'La tira de lejos y después embiste para recuperarla.', golpes=2),
    A('Red', 'Red de trapos', .3, 6, 1.0, 2, 13, [e('enredado', 1.2)], 'camina de lado cuando la haga girar', 'Te deja los pies pegados. Todavía puedes pegar.'),
    A('Tambor', 'Tambor de guerra', .35, 4.6, 1.0, 3, 14, [e('frenado', 2, 45)], 'salta con cada golpe', 'Tres ondas por el piso, a ritmo. Si llevas el compás, no te toca ninguna.', golpes=3),
    A('Cuerno', 'Cuerno de guerra', .3, 5, 1.5, 3, 12, [e('empujado', 0, 4)], 'ponte a su costado cuando tome aire', 'Un soplido que te saca de encima.'),
    A('Estandarte', 'Estandarte', 0, 0, 0, 4, 26, [e('enfurecida', 8, 25)], 'rómpelo: aguanta tres golpes', 'Mientras el trapo siga en pie, pega más fuerte.', vida=.7),
    A('Aliento', 'Aliento de dragón', .4, 4.6, 1.5, 3, 14, [e('quemado', 3)], 'ponte a su espalda: Tizón escupe solo adelante', 'Tizón se cree dragón. Ella le pone el aceite y nadie le ha contado.', extra=.6),
    A('Estofado', 'Estofado vencido', .3, 6, 1.6, 3, 15, [e('veneno', 4)], 'no pises el caldo verde', 'Vuelca la olla de la semana pasada: ese pedazo de piso queda malo.', extra=.6, zona=4),
    A('Soldado', 'Soldado volador', .7, 8, 1.0, 3, 15, [e('cegado', 3, 40)], 'muévete cuando el balde esté en el aire', 'Lanza a Balde con una cuchara gigante. El balde te queda puesto.'),
    A('Ariete', 'Ariete de la horda', 1.4, 8, 1.2, 3, 18, [], 'sal de la franja: si no te pilla, choca y queda mareada', 'Todos arriba del tronco. Ella empuja, ellos animan.', abre=2.0),
    A('Mil_voces', 'Mil voces', .3, 7, .8, 4, 18, [e('aterrorizado', .9)], 'métete en el hueco entre dos sombras', 'Toca tan fuerte que su horda de mentira parece de verdad.', vida=.7),
    A('Horda', 'La horda entera', 1.6, 5.5, 4.5, 8, 40, [], 'abraza a un soldado: a ellos nunca les pega', 'Te rodea con sus tres soldados y cae con todo al medio.', vida=.35, abre=3.0)]
DE = {a['clip']: a for a in ATAQUES}

def num(x): return f'{round(x, 2):g}'.replace('.', ',')
def aviso(a): return num(round(a['aviso'], 1))
def texto_estado(q):
    n = ESTADOS[q['estado']][0]
    if q['estado'] == 'empujado': return f"{n} {num(q['valor'])} bloques"
    if q['estado'] == 'se_cura': return f"{n} {num(q['valor'])} %"
    return n + (f" {q['valor']} %" if q['valor'] else '') + f" {num(q['dura'])} s"
def color(q): return ESTADOS[q['estado']][1]
def revisa():
    """Que la propuesta cumpla sus propias reglas."""
    mal = []
    for a in ATAQUES:
        if a['radio'] and a['aviso'] + 1e-6 < a['radio']/VELOCIDAD + REACCION: mal.append(f"{a['nombre']}: avisa {a['aviso']} s y salir toma {a['radio']/VELOCIDAD + REACCION:.2f}")
        if a['danio'] > TOPE: mal.append(a['nombre'] + ': pasa el tope de daño')
        if sum(q['estado'] in CONTROL for q in a['estados']) > 1: mal.append(a['nombre'] + ': dos controles')
        for q in a['estados']:
            if q['estado'] in CONTROL and q['dura'] > 1.5: mal.append(a['nombre'] + ': control muy largo')
    if sum(any(q['estado'] == 'elevado' for q in a['estados']) for a in ATAQUES) != 1: mal.append('eleva más de uno')
    if sum(any(q['estado'] in CONTROL for q in a['estados']) for a in ATAQUES) > 5: mal.append('demasiados quitan el control')
    return mal

if __name__ == '__main__':
    for a in ATAQUES: print(f"{a['nombre']:22} {num(a['danio'])}{'x' + str(a['golpes']) if a['golpes'] > 1 else ''}{' +' + num(a['extra']) if a['extra'] else '':6} alc {num(a['alcance']):4} aviso {aviso(a):5} cada {num(a['espera']):4} {', '.join(map(texto_estado, a['estados'])) or '-':28} {a['esquiva']}")
    print(len(ATAQUES), revisa() or 'cumple sus reglas')
