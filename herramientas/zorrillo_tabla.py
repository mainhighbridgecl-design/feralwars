"""Tabla de ataques del Zorrillo Granadero, como los juega. Para cambiar el equilibrio se tocan estos números y se corre zorrillo_juego.py tabla.

La idea: pelea de lejos y el color de cada granada dice qué estado pone, así el jugador aprende a leerlo.
Reglas que siguen todos:
  - Se puede esquivar siempre. El jugador camina a 3 bloques por segundo y reacciona en unos 0,47 s: el aviso dura por lo menos radio / 3 + 0,47.
  - Ningún golpe pasa de 2 veces su ataque (más que eso el servidor no lo cuenta).
  - Solo cinco quitan el control (derribado, elevado, aturdido, enredado, aterrorizado) y solo UNO eleva. Después de uno, el jugador queda «firme» DESCANSO segundos (la regla del
    aguante de estados.gd: nunca más de 2 s seguidos sin mando).
  - Cada ataque fuerte le deja al jugador un momento para pegarle («abre»).

danio, extra: veces su ATQ. extra = lo que hace el estado en total (veneno, fuego) o el segundo golpe. valor: % del estado, o bloques si empuja.
alcance, radio: bloques. aviso, dura, espera, zona, abre: segundos. zona = cuánto queda el charco, la nube o la mina.

    python3 herramientas/zorrillo_tabla.py      muestra la tabla y revisa sus reglas
    python3 herramientas/zorrillo_juego.py tabla   la pasa al formato con que pelean los monstruos (zorrillo_granadero.gd)
"""

VELOCIDAD, REACCION, DESCANSO, TOPE = 3.0, .47, 3.0, 2.0          # los mismos de ataques_monstruos.py y estados.gd
CONTROL = ('derribado', 'elevado', 'aturdido', 'enredado', 'aterrorizado')
# estado -> (cómo se lee, color)
ESTADOS = dict(veneno=('Veneno', '#7ed63a'), cegado=('Cegado', '#a86be8'), frenado=('Frenado', '#f2c22e'), quemado=('Quemado', '#ff5a2a'), debilitado=('Debilitado', '#6fa3d8'), derribado=('Derribado', '#ff9a3c'),
               elevado=('Elevado', '#5fe0f2'), aturdido=('Aturdido', '#ffe15a'), enredado=('Enredado', '#d9a26a'), empujado=('Empujado', '#e8e2d2'), aterrorizado=('Asustado', '#ff6fa8'))

def A(clip, nombre, danio, alcance, radio, aviso, espera, estados, esquiva, sirve, **k): return dict(dict(clip=clip, nombre=nombre, danio=danio, extra=0, golpes=1, alcance=alcance, radio=radio, aviso=aviso, espera=espera, zona=0, abre=0, estados=estados, vida=1.0, esquiva=esquiva, sirve=sirve), **k)
e = lambda n, dura, valor=0: dict(estado=n, dura=dura, valor=valor)

ATAQUES = [
    A('Granadazo', 'Granadazo', .7, 12, .7, .75, 1.8, [], 'un paso al lado', 'El ataque básico: obliga a no caminar en línea recta.'),
    A('Bomba_de_tufo', 'Bomba de tufo', .3, 10, 2.0, 1.2, 9, [e('veneno', 4)], 'sal del círculo verde', 'Deja una nube: te quita ese pedazo de piso.', extra=.8, zona=5),
    A('Chispazo', 'Chispazo', 1.3, 12, 2.2, 1.25, 14, [], 'no pises la nube cuando prende la mecha', 'Prende la nube de tufo. Si lo atraes adentro, explota él.', abre=1.0),
    A('Bomba_de_cebolla', 'Bomba de cebolla', .3, 10, 1.8, 1.3, 10, [e('cegado', 3, 40)], 'corre de lado, y ciego no gastes lo fuerte', 'Tus golpes fallan más: te hace esperar.'),
    A('Huevo_podrido', 'Huevo podrido', .4, 9, 1.5, 1.1, 8, [e('frenado', 2.5, 45)], 'rodea el charco', 'Te frena para que no lo alcances.', zona=4),
    A('Aji_picante', 'Granada de ají', .5, 9, 1.2, 1.0, 10, [e('quemado', 3)], 'cruza la franja por la punta', 'Una pared de fuego de 4 bloques entre él y tú.', extra=.6, zona=3),
    A('Rafaga_del_tambor', 'Ráfaga del tambor', .3, 9, .7, .8, 12, [], 'corre en círculo y pégale cuando recarga', 'Vacía el tambor y queda sin balas: tu mejor momento.', golpes=6, abre=2.2),
    A('Mortero', 'Mortero', .9, 14, 1.6, 1.2, 12, [e('derribado', .8)], 'no pares: cae donde estabas', 'Tres tiros que te persiguen, para el que se queda quieto.', golpes=3, abre=.8),
    A('Mina', 'Mina saltarina', .2, 6, 1.0, .9, 15, [e('elevado', 1.0)], 'mira la luz roja y rodéala', 'Te lanza al aire. Es el único que eleva.', extra=.6, zona=12),
    A('Patada_a_la_granada', 'Patada a la granada', .8, 8, .8, .8, 9, [e('empujado', 0, 2.5)], 'sáltala', 'Te aleja cuando ya estabas llegando.'),
    A('Boleadoras', 'Boleadoras', .2, 8, .7, 1.05, 14, [e('enredado', 1.2)], 'sáltalas: vienen a ras de piso', 'Te amarra las patas y al final revienta.', extra=.6),
    A('El_calcetin', 'El calcetín', .2, 8, .8, 1.3, 14, [e('debilitado', 4, 30)], 'deja que caiga al piso', 'Pegas menos mientras lo tengas encima.'),
    A('Culatazo', 'Culatazo', .8, 1.6, .8, .8, 7, [e('aturdido', .6)], 'retrocede cuando lo levanta', 'De cerca también muerde.'),
    A('Coletazo', 'Coletazo', .5, 2.2, 2.2, 1.25, 8, [e('empujado', 0, 2)], 'sal del círculo o salta', 'Para cuando lo rodean varios.'),
    A('Salto_cohete', 'Salto cohete', .3, 1.25, 1.25, .9, 12, [e('cegado', 1, 30)], 'sepárate cuando apunta al piso', 'Se escapa 5 bloques hacia atrás.', abre=.6),
    A('Trinchera', 'Trinchera', 0, 0, 0, 1.0, 20, [], 'rodéalo: solo se cubre por delante', 'Recibe 60 % menos por delante durante 5 s.', zona=5),
    A('Cola_en_alto', 'Cola en alto', .6, 6, 2.8, 2.2, 25, [e('veneno', 4), e('cegado', 3, 50), e('aterrorizado', .8)], 'corre a su espalda; tres golpes lo tumban', 'El último aviso de un zorrillo. Asusta solo a 3 bloques.', extra=1.0, vida=.5, abre=2.0),
    A('Todo_el_cinturon', 'Todo el cinturón', .7, 10, 1.5, 1.6, 40, [e('veneno', 3), e('cegado', 2, 40), e('frenado', 2, 45), e('quemado', 2)], 'elige bien el hueco: cada color pone lo suyo', 'Tira las seis granadas a la vez y se queda sin nada.', extra=.4, golpes=6, vida=.3, abre=3.0)]
DE = {a['clip']: a for a in ATAQUES}

def num(x): return f'{x:g}'.replace('.', ',')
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
    if sum(any(q['estado'] == 'elevado' for q in a['estados']) for a in ATAQUES) != 1: mal.append('eleva más de uno')
    return mal

if __name__ == '__main__':
    for a in ATAQUES: print(f"{a['nombre']:22} {num(a['danio'])}{'x' + str(a['golpes']) if a['golpes'] > 1 else ''}{' +' + num(a['extra']) if a['extra'] else '':6} alc {num(a['alcance']):4} aviso {num(a['aviso']):5} cada {num(a['espera']):4} {', '.join(map(texto_estado, a['estados'])) or '-':50} {a['esquiva']}")
    print(revisa() or 'cumple sus reglas')
