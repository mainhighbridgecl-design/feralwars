"""musica.py : el tema del Gallo Espartano, hecho para acompañar la película: una marcha de gallinero que, cuando hay pelea, se vuelve en serio."""
import sys, math
import numpy as np
sys.path[:0] = ['/home/claude/gatos-vs-perros/herramientas', '/home/claude/gatos-vs-perros/herramientas/audio', '/tmp/gallo']
from sinte import SR, frec, nota, pizz, flauta, clarinete, metal, cuerdas, coro, timpani, caja, bombo, crash, platillo_cerrado, platillo_inverso, punteo, paso_bajo
import efectos as ef
N = lambda s: int(round(s*SR)); T = .60                                                                                # la negra: 100 por minuto
TEMA = [('D4', 1.5), ('A4', .5), ('A4', 1), ('G4', .5), ('A4', .5), ('Bb4', 1), ('A4', .5), ('G4', .5), ('F4', 1), ('E4', 1), ('D4', 1.5), ('F4', .5), ('A4', 1), ('D5', 1), ('C5', 1), ('A4', .5), ('G4', .5), ('A4', 2)]
ALEGRE = {'F4': 'F#4', 'Bb4': 'B4', 'C5': 'C#5'}
RESP = [('F4', 1.5), ('G4', .5), ('A4', 1), ('Bb4', 1), ('C5', 1.5), ('Bb4', .5), ('A4', 2), ('G4', 1), ('A4', .5), ('Bb4', .5), ('A4', 1), ('F4', 1), ('E4', 1), ('C#4', 1), ('D4', 2)]
ALEGRE_R = {'F4': 'F#4', 'Bb4': 'B4', 'C5': 'D5'}
ACORDES = dict(menor=[('D', 'F', 'A'), ('G', 'Bb', 'D'), ('D', 'F', 'A'), ('A', 'C#', 'E'), ('Bb', 'D', 'F'), ('F', 'A', 'C'), ('G', 'Bb', 'D'), ('A', 'C#', 'E')], mayor=[('D', 'F#', 'A'), ('G', 'B', 'D'), ('D', 'F#', 'A'), ('A', 'C#', 'E'), ('B', 'D', 'F#'), ('G', 'B', 'D'), ('G', 'B', 'D'), ('A', 'C#', 'E')])
class Mesa:
    def __init__(s, seg): s.x = np.zeros((N(seg) + SR*4, 2))
    def pon(s, t, y, v=1.0, pan=0.0):
        if t < 0: y = y[N(-t):]; t = 0
        i = N(t); k = min(len(y), len(s.x) - i)
        if k > 0: s.x[i:i + k, 0] += y[:k]*v*math.cos((pan + 1)*math.pi/4)*1.2; s.x[i:i + k, 1] += y[:k]*v*math.sin((pan + 1)*math.pi/4)*1.2
def melodia(M, t0, t1, f, notas, v, oct_=0, corto=.92, pan=0.0, t=None):
    s = t0
    for n, d in notas:
        if s >= t1 - .05: break
        M.pon(s, f(frec(nota(n))*2**oct_, max(.12, d*T*corto), .8), v, pan); s += d*T
def vuelta(modo, resp): L = (RESP if resp else TEMA); D = {} if modo == 'menor' else (ALEGRE_R if resp else ALEGRE); return [(D.get(n, n), d) for n, d in L]
def calma(M, a, b, fuerte=1.0):
    k = 0; s = a
    while s < b - .1:
        c = ACORDES['mayor'][k % 8]
        for i in range(4):
            t = s + i*T
            if t >= b - .05: break
            if i % 2 == 0: M.pon(t, pizz(frec(nota(c[0 if i == 0 else 2] + '2')), .5, .8), .50*fuerte, -.2)
            else: [M.pon(t, pizz(frec(nota(q + '4')), .3, .6), .20*fuerte, .25) for q in c]
            if i in (1, 3): M.pon(t, platillo_cerrado(.25), .10*fuerte, .4)
        s += 4*T; k += 1
    n = 0; s = a
    while s < b - .2: melodia(M, s, b, clarinete if n % 2 == 0 else flauta, vuelta('mayor', n % 2 == 1), .17*fuerte, 0 if n % 2 == 0 else 1, .62, .1 if n % 2 else -.1); s += 16*T; n += 1
def pelea(M, a, b, fuerte=1.0, entra=0):
    M.pon(a, crash(.6), .30*fuerte); k = 0; s = a; OST = ('D3', 'D3', 'F3', 'D3', 'G3', 'D3', 'A3', 'G3')
    while s < b - .05:
        c = ACORDES['menor'][k % 8]
        for i in range(8):
            t = s + i*T/2
            if t >= b - .04: break
            q = nota(c[0] + '2') if i % 4 else nota(c[0] + '2') ; M.pon(t, cuerdas(frec(q + (0, 12, 7, 12, 0, 12, 7, 5)[i]), T*.42, .8, corto=True), .20*fuerte, -.35)
            if i in (0, 3, 6): M.pon(t, timpani(frec(nota(c[0] + '2')) if frec(nota(c[0] + '2')) < 120 else 73.4, .9), .34*fuerte, .1)
            if i in (2, 6): M.pon(t, caja(.7), .15*fuerte, .15)
            if i == 7 and k % 2: M.pon(t + T*.25, caja(.45), .10*fuerte, .15)
        for q in c: M.pon(s, coro(frec(nota(q + '3')), 4*T*.96, .7), .055*fuerte, .3)
        s += 4*T; k += 1
    n = entra; s = a + (0 if entra == 0 else 0)
    while s < b - .2: melodia(M, s, b, metal, vuelta('menor', n % 2 == 1), .20*fuerte, -1 if n % 2 == 0 else 0, .90, -.1); s += 16*T; n += 1
def subida(M, a, b, fuerte=1.0):
    d = b - a; [M.pon(a, coro(frec(nota(q)), d, .8)*np.linspace(.15, 1, len(coro(frec(nota(q)), d, .8)))**1.5, .10*fuerte, p) for q, p in (('D3', -.4), ('A3', .4), ('D4', 0))]; t = a
    while t < b - .05: u = (t - a)/d; M.pon(t, timpani(73.4, .3 + .7*u), (.06 + .22*u)*fuerte); t += T/2 if u < .5 else T/4
    M.pon(b - 1.5, platillo_inverso(1.5, .6), .35*fuerte)
def alba(M, a, b, fuerte=1.0):
    M.pon(a, crash(.8), .45*fuerte)
    for q, p in (('D2', 0), ('D3', -.3), ('A3', .3), ('D4', -.2), ('F#4', .2), ('A4', 0)): M.pon(a, metal(frec(nota(q)), 2.6*T, .9), .16*fuerte, p); M.pon(a, coro(frec(nota(q))*(2 if q[-1] == '2' else 1), b - a, .8), .075*fuerte, -p)
    melodia(M, a + 2*T, b, metal, [('A4', .5), ('A4', .5), ('D5', 1), ('C#5', .5), ('D5', .5), ('E5', 1), ('F#5', 2)], .20*fuerte, 0, .95); s = a
    while s < b - .1: M.pon(s, timpani(73.4 if int((s - a)/T) % 2 == 0 else 110, .9), .30*fuerte); s += T
def adios(M, a, b, fuerte=1.0):
    k = 0; s = a
    while s < b - .1:
        c = ACORDES['menor' if k < 4 else 'mayor'][k % 8]; [M.pon(s, cuerdas(frec(nota(q + '3')), 4*T*1.25*1.02, .5), .075*fuerte, p) for q, p in zip(c, (-.4, 0, .4))]; M.pon(s, bombo(.6), .20*fuerte); M.pon(s + 2.5*T, bombo(.5), .13*fuerte); s += 4*T*1.25; k += 1
    s = a + .2
    for n, d in vuelta('mayor', False)[:9] + [('E4', 1), ('D4', 3)]:
        if s < b - .3: M.pon(s, metal(frec(nota(n)), d*T*1.25*.97, .45), .17*fuerte, .05)
        s += d*T*1.25
PARTES = dict(calma=calma, pelea=pelea, subida=subida, alba=alba, adios=adios)
def componer(L, total):
    """L: [(parte, desde, hasta, volumen)] -> señal estéreo."""
    M = Mesa(total)
    for p, a, b, v in L: PARTES[p](M, a, b, v)
    x = M.x[:N(total)]; y = np.stack([ef.sala(x[:, i], 1.6, .30, .5)[:len(x)] for i in (0, 1)], 1); return np.tanh(y*1.1)*.85
if __name__ == '__main__':
    import wave; x = componer([('calma', 0, 9.6, 1), ('pelea', 9.6, 28.8, 1), ('subida', 28.8, 32.4, 1), ('alba', 32.4, 37.2, 1), ('adios', 37.2, 50, 1)], 52); w = wave.open('/tmp/gallo/tema.wav', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1)*32000).astype(np.int16).tobytes()); w.close(); print(np.abs(x).max())
