"""Tabla de ataques de la Salamandra Malabarista. TODOS LOS NÚMEROS SON UNA PROPUESTA: el equilibrio lo decide wAr.

La idea: el semáforo avisa. En verde está tranquila; en amarillo viene un ataque; en rojo pega. No para de hacer malabares: cuando necesita las manos,
manda las bolas al cielo y las recibe al terminar.
Reglas que siguen todos:
  - Se puede esquivar siempre. El jugador camina a 3 bloques por segundo y reacciona en unos 0,47 s: el aviso dura por lo menos radio / 3 + 0,47.
  - Ningún golpe pasa de 2 veces su ataque (más que eso el servidor no lo cuenta).
  - Solo cuatro quitan el control (uno derriba, uno eleva, uno aturde, uno amarra) y ninguno junta dos. Después de uno, el jugador queda
    «firme» DESCANSO segundos (la regla del aguante de estados.gd: nunca más de 2 s seguidos sin mando).
  - Tres no se esquivan caminando: hay que quedarse quieto (¡Luz roja!), darle la espalda (Foquitazo) o meterse al paso de cebra (Gran final).
  - Cada ataque fuerte le deja al jugador un momento para pegarle («abre»).

danio, extra: veces su ATQ. extra = lo que hace el estado en total (fuego). valor: % del estado, o bloques si empuja.
alcance, radio: bloques. aviso, dura, espera, zona, abre: segundos. zona = cuánto queda lo que deja.

    python3 herramientas/malabarista_tabla.py      muestra la tabla y revisa sus reglas
    python3 herramientas/malabarista_tecnicas.py   la pasa al formato con que pelean los monstruos (criatura_tecnica.gd)
"""

VELOCIDAD, REACCION, DESCANSO, TOPE = 3.0, .47, 3.0, 2.0          # los mismos de ataques_monstruos.py y estados.gd
TIEMPO = 2/9                                                      # una corchea del organillo: seis hacen un compás (4/3 de segundo) y en cada una lanza una bola
CONTROL = ('derribado', 'elevado', 'aturdido', 'enredado', 'aterrorizado', 'arrastrado')
# estado -> (cómo se lee, color). Los mismos colores de los otros monstruos: un color, un estado.
ESTADOS = dict(empujado=('Empujado', '#e8e2d2'), derribado=('Derribado', '#ff9a3c'), elevado=('Elevado', '#5fe0f2'), aturdido=('Aturdido', '#ffe15a'), frenado=('Frenado', '#f2c22e'), cegado=('Cegado', '#a86be8'), debilitado=('Debilitado', '#6fa3d8'),
               quemado=('Quemado', '#ff5a2a'), enredado=('Enredado', '#d9a26a'), marcado=('Marcado', '#ff4a4a'), curada=('Se cura', '#8ee06a'))

def A(clip, nombre, danio, alcance, radio, aviso, espera, estados, esquiva, sirve, **k): return dict(dict(clip=clip, nombre=nombre, danio=danio, extra=0, golpes=1, alcance=alcance, radio=radio, aviso=round(aviso*TIEMPO, 3), espera=espera, zona=0, abre=0, estados=estados, vida=1.0, esquiva=esquiva, sirve=sirve), **k)
e = lambda n, dura, valor=0: dict(estado=n, dura=dura, valor=valor)

# el aviso va en corcheas: 4 = 0,9 s, 5 = 1,1 s, 6 = 1,3 s
ATAQUES = [
    A('Bola_caliente', 'Bola caliente', .7, 8, .7, 4, 1.5, [], 'un paso al lado', 'El ataque básico: una bola se le sale del arcoíris. A propósito.'),
    A('Clavazo', 'Clavazo', .45, 1.8, 1.0, 4, 3, [], 'retrocede: solo pega de cerca', 'Si te acercas, baja de la pelota y pega con dos clavas.', golpes=2),
    A('Cinco_al_hilo', 'Cinco al hilo', .25, 8, .6, 5, 9, [e('quemado', 2)], 'corre de lado: cada bola va a donde estabas', 'Cinco bolas, una por corchea. No falla ni una nota.', golpes=5, extra=.3),
    A('Lluvia_de_bolas', 'Lluvia de bolas', .5, 8, 1.0, 6, 13, [e('quemado', 3)], 'mira el piso, no el cielo', 'Las manda todas arriba y espera, silbando, a que caigan.', golpes=5, extra=.4, zona=2),
    A('Clavas_que_vuelven', 'Clavas que vuelven', .4, 7, .8, 4, 10, [e('marcado', 4, 20)], 'quédate al lado hasta que vuelvan', 'Pegan de ida y de vuelta. Después recibes más daño.', golpes=2),
    A('Luz_roja', '¡Luz roja!', 1.0, 6, 0, 6, 18, [e('quemado', 3)], 'quédate quieto mientras esté en rojo', 'Un, dos, tres... El que se mueve, se quema.', extra=.5, abre=.6),
    A('Malabar_con_publico', 'Malabar con público', .9, 1.7, .9, 4, 14, [e('elevado', 1.3)], 'aléjate cuando abre los brazos', 'Necesita un voluntario. Te lanza al arcoíris con las bolas.'),
    A('Salto_por_el_aro', 'Salto por el aro', .8, 7, 1.0, 5, 12, [e('aturdido', .8)], 'date vuelta: sale por el otro aro', 'Entra por un aro y sale por otro, a tu espalda.'),
    A('Aro_apretado', 'Aro apretado', .4, 7, .9, 4, 13, [e('enredado', 1.2)], 'sigue caminando: cae donde estabas', 'Te emboca un aro y te amarra. Todavía puedes pegar.'),
    A('Ula_ula', 'Ula ula', .35, 2.4, 2.1, 6, 10, [e('empujado', 0, 1.5)], 'sal del círculo', 'Para cuando la rodean varios: aros en la cola y en la cintura.', golpes=3),
    A('Trago_de_fuego', 'Trago de fuego', .9, 3.4, 1.2, 5, 12, [e('quemado', 4)], 'ponte a su costado cuando muerde el ají', 'Se come un ají entero y sopla la llama de una clava.', extra=.7),
    A('Pelotazo', 'Pelotazo', .9, 7, 1.0, 5, 12, [e('derribado', .9)], 'sal de la franja', 'Te pasa por encima con la pelota y te deja como estampilla.', abre=.9),
    A('Rebote', 'Rebote', .35, 6, 1.6, 5, 12, [e('frenado', 2, 40)], 'sal del círculo entre bote y bote', 'Tres botes, y en cada uno se te acerca más.', golpes=3),
    A('Foquitazo', 'Foquitazo', .1, 6, 0, 5, 12, [e('cegado', 3, 40)], 'dale la espalda al destello', 'Foquito se infla de orgullo y alumbra como un sol.'),
    A('Sombrero_prestado', 'Sombrero prestado', .3, 6, 1.0, 5, 14, [e('debilitado', 4, 30)], 'sal de la sombra que crece', 'Te pone su bombín, que crece hasta taparte los brazos. Pegas menos.'),
    A('Semaforazo', 'Semaforazo', 1.4, 3.4, .8, 6, 13, [], 'sal de la sombra del poste', 'Equilibra el semáforo en la nariz... y se le cae para tu lado.', abre=1.2),
    A('Aplausos', 'Aplausos', 0, 0, 0, 4, 24, [e('curada', 4, 12)], 'tres golpes le cortan el saludo', 'Saluda y espera el aplauso. Si nadie se lo corta, se cura.', vida=.7),
    A('Gran_final', 'Gran final', 1.5, 6, 4.2, 12, 40, [e('quemado', 3)], 'métete al paso de cebra: ahí nadie te toca', 'Todo en el aire al mismo tiempo. Después espera que alguien aplauda.', extra=.5, vida=.35, abre=3.0)]
DE = {a['clip']: a for a in ATAQUES}

def num(x): return f'{round(x, 2):g}'.replace('.', ',')
def aviso(a): return num(round(a['aviso'], 1))
def texto_estado(q):
    n = ESTADOS[q['estado']][0]
    if q['estado'] == 'empujado': return f"{n} {num(q['valor'])} bloques"
    if q['estado'] == 'curada': return f"{n} {q['valor']} %"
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
