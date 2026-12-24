"""tema_lobo.py : la música de la película del Lobo Feroz. Una sola tonada (la del cuento: re la fa re | mi sol do# ...) que empieza en cajita de música, camina
con fagot y acordeón cuando él se pasea, se pone en serio en la pelea, sube medio tono con cada «soplaré» y termina de canción de cuna, en mayor."""
import sys, math
import numpy as np
sys.path[:0] = ['/home/claude/gatos-vs-perros/herramientas', '/home/claude/gatos-vs-perros/herramientas/audio', '/tmp/lobo']
from sinte import SR, frec, nota, pizz, flauta, clarinete, acordeon, marimba, campana, metal, cuerdas, coro, colchon, bajo, timpani, caja, bombo, crash, maraca, pandero, platillo_cerrado, platillo_inverso, paso_bajo
import efectos as ef
N = lambda s: int(round(s*SR)); F = lambda n: frec(nota(n))
A = [('D4', .75), ('A4', .25), ('F4', .5), ('D4', .5), ('E4', .75), ('G4', .25), ('C#4', 1), ('D4', .75), ('F4', .25), ('A4', .5), ('D5', .5), ('C5', .5), ('Bb4', .5), ('A4', 1), ('Bb4', .75), ('A4', .25), ('G4', .5), ('E4', .5), ('F4', .75), ('A4', .25), ('D4', 1), ('E4', .5), ('F4', .5), ('E4', .5), ('C#4', .5), ('D4', 2)]
B = [('A4', .75), ('D5', .25), ('D5', 1), ('C#5', .75), ('D5', .25), ('E5', 1), ('F5', .75), ('E5', .25), ('D5', .5), ('A4', .5), ('Bb4', 1), ('G4', 1), ('A4', .75), ('G4', .25), ('F4', .5), ('E4', .5), ('G4', .5), ('F4', .5), ('E4', .5), ('D4', .5), ('C#4', 1), ('E4', .5), ('A4', .5), ('D4', 2)]
RE, LA, SOL, SIB, SOL6 = ('D', 'F', 'A'), ('A', 'C#', 'G'), ('G', 'Bb', 'D'), ('Bb', 'D', 'F'), ('G', 'Bb', 'E')
AC_A = [RE, LA, RE, RE, SOL, RE, LA, RE]; AC_B = [RE, LA, SIB, SOL, RE, SOL6, LA, RE]                                       # un acorde cada dos tiempos
TERCERA = {'D': 3, 'A': 4, 'G': 3, 'Bb': 4}
MAYOR = {'F': 'F#', 'Bb': 'B', 'C': 'C#'}
def may(n): return MAYOR.get(n[:-1], n[:-1]) + n[-1] if n[-1].isdigit() else MAYOR.get(n, n)
class Mesa:
    def __init__(s, seg): s.x = np.zeros((N(seg) + SR*5, 2)); s.sube = 0
    def pon(s, t, y, v=1.0, pan=0.0):
        if t < 0: y = y[N(-t):]; t = 0
        i = N(t); k = min(len(y), len(s.x) - i)
        if k > 0: s.x[i:i + k, 0] += y[:k]*v*math.cos((pan + 1)*math.pi/4)*1.2; s.x[i:i + k, 1] += y[:k]*v*math.sin((pan + 1)*math.pi/4)*1.2
def swing(p, k=.62): e, f = divmod(p + 1e-6, 1.0); return e + (f/.5*k if f <= .5 else k + (f - .5)/.5*(1 - k))
def melodia(M, a, b, T, notas, f, v, oc=0, corto=.86, pan=0.0, sw=.62, vel=.8, mayor=False, desde=0.0):
    p = 0.0
    for n, d in notas:
        t = a + (swing(p, sw) if sw else p)*T; t2 = a + (swing(p + d, sw) if sw else p + d)*T; p += d
        if t >= b - .05: break
        if t < a + desde: continue
        M.pon(t, f(F(may(n) if mayor else n)*2**oc, max(.10, (t2 - t)*corto), vel), v, pan)
def nota_oc(c, o): return c + str(o)

def paseo(M, a, b, v=1.0, T=.68, mayor=False, entra=0):
    """El paso del caballero (una negra por pisada): contrabajo, acordeón a contratiempo y el fagot, un clarinete muy grave, que se hace el elegante. La segunda
    vuelta la lleva Merienda, en flauta y marimba."""
    k = 0; s = a; q = (lambda c: tuple(may(x) for x in c)) if mayor else (lambda c: c)
    while s < b - .1:
        c = q((AC_A if (k//8 + entra) % 2 == 0 else AC_B)[k % 8]); an = (AC_A if (k//8 + entra) % 2 == 0 else AC_B)[k % 8 - 1]; g = c[0] if an[0] != (AC_A if (k//8 + entra) % 2 == 0 else AC_B)[k % 8][0] or k % 2 == 0 else {'D': 'A', 'A': 'E', 'G': 'D', 'Bb': 'F', 'B': 'F#'}[c[0]]
        M.pon(s, pizz(F(g + '2'), .5, .85), .52*v, -.10); M.pon(s, bajo(F(g + '2'), T*.50, .7), .13*v, 0); t = s + T
        if t < b - .05:
            for z in c: M.pon(t, acordeon(F(z + ('4' if z[0] in 'CDE' else '3')), T*.26, .7), .115*v, .25); M.pon(t, pizz(F(z + '4'), .28, .6), .13*v, .3)
            M.pon(t, platillo_cerrado(.3), .14*v, .35); M.pon(t + T*.62, pizz(F(g + '2')*2, .22, .6), .16*v, -.1)
        [M.pon(s + i*T + T*.62, maraca(.35), .060*v, -.4) for i in (0, 1) if s + i*T < b - .4]; s += 2*T; k += 1
    n = entra; s = a
    while s < b - .3:
        L = A if n % 2 == 0 else B
        if n % 2 == 0: melodia(M, s, b, T, L, clarinete, .30*v, -1, .62, -.12, mayor=mayor); melodia(M, s, b, T, L, acordeon, .060*v, 0, .50, .15, mayor=mayor)
        else: melodia(M, s, b, T, L, flauta, .16*v, 1, .60, .14, mayor=mayor); melodia(M, s, b, T, L, marimba, .24*v, 0, .8, .22, mayor=mayor); melodia(M, s, b, T, [(z[:-1] + '3' if z[-1] == '4' else z[:-1] + '4', d) for z, d in L], clarinete, .13*v, -1, .55, -.2, mayor=mayor)
        s += 16*T; n += 1
def pelea(M, a, b, v=1.0, T=.45, entra=0):
    """La misma tonada, sin elegancia: cuerdas que empujan, timbales, caja y los cuernos."""
    M.pon(a, crash(.7), .34*v); k = 0; s = a
    while s < b - .05:
        c = (AC_A if (k//8 + entra) % 2 == 0 else AC_B)[k % 8]; r = nota(c[0] + '2'); r = r - 12 if r > nota('A2') else r; te = TERCERA[c[0]]
        for i in range(4):
            t = s + i*T/2
            if t >= b - .04: break
            M.pon(t, cuerdas(frec(r + 12 + (0, 7, te, 7)[i]), T*.40, .9, corto=True), .28*v, -.35); M.pon(t, cuerdas(frec(r + 24 + (0, 7, te, 7)[i]), T*.36, .8, corto=True), .13*v, .20); M.pon(t + T/4, cuerdas(frec(r + 12), T*.20, .6, corto=True), .14*v, -.30)
            if i == 0 or (i == 3 and k % 2 == 0): M.pon(t, timpani(max(55, min(110, frec(r))), .9), .25*v, .08); M.pon(t, bombo(.7), .12*v)
            if i == 2: M.pon(t, caja(.75), .17*v, .15)
            if i == 3 and k % 2: M.pon(t, caja(.45), .09*v, .15); M.pon(t + T/4, caja(.55), .11*v, .15)
            if i % 2: M.pon(t, platillo_cerrado(.35), .08*v, .4)
        for z in (r, r + 7): M.pon(s, metal(frec(z), 1.1*T, .85), .08*v, .30)
        for z in c: M.pon(s, coro(frec(nota(z + '4')), 2*T*.97, .7), .036*v, .3); M.pon(s, coro(frec(nota(z + '3')), 2*T*.97, .7), .036*v, -.3)
        if k and k % 8 == 0: M.pon(s, crash(.5), .20*v)
        s += 2*T; k += 1
    n = entra; s = a
    while s < b - .2: L = A if n % 2 == 0 else B; o = 0 if n % 2 == 0 else 0; melodia(M, s, b, T, L, metal, .27*v, o, .88, -.10, 0, .95); melodia(M, s, b, T, L, metal, .13*v, o - 1, .88, .12, 0, .85); melodia(M, s, b, T, L, cuerdas, .11*v, 1, .92, .30, 0, .9); s += 16*T; n += 1
def portada(M, a, b, v=1.0, T=.55):
    """El título: los cuernos dicen la tonada entera, grande."""
    M.pon(a, crash(.8), .42*v); M.pon(a, timpani(73.4, 1.0), .42*v); M.pon(a, bombo(.9), .24*v)
    for q, p in (('D2', 0), ('A2', -.2), ('D3', .2)): M.pon(a, metal(F(q), 3.6*T, .9), .17*v, p)
    for i, (c, d) in enumerate(((('D3', 'F3', 'A3'), 2), (('C#3', 'E3', 'A3'), 2), (('D3', 'F3', 'A3'), 2), (('E3', 'A3', 'C#4'), 2), (('D3', 'A3', 'F4'), 4))):
        t = a + 2*i*T
        if t < b - .2: [M.pon(t, coro(F(q), min(d*T*1.02, b - t), .8), .085*v, z) for q, z in zip(c, (-.4, 0, .4))]; [M.pon(t, cuerdas(F(q), min(d*T, b - t), .7), .070*v, -z) for q, z in zip(c, (-.4, 0, .4))]
    TIT = [('D4', .75), ('A4', .25), ('F4', .5), ('D4', .5), ('E4', .75), ('G4', .25), ('C#4', 1), ('D4', .75), ('F4', .25), ('A4', .5), ('D5', .5), ('C#5', 1), ('E5', 1), ('D5', 3)]; melodia(M, a, b, T, TIT, metal, .27*v, 0, .92, -.1, 0, .95); melodia(M, a, b, T, TIT, metal, .17*v, -1, .92, .1, 0, .9)
    for i in range(12):
        t = a + i*T
        if 0 < i and t < b - .1: M.pon(t, timpani(73.4 if i % 4 in (0, 1) else 110, .7), (.14 + .08*(i % 4 == 0))*v)
def misterio(M, a, b, v=1.0):
    """Antes de que se abra el libro: un re grave que respira y unas campanitas."""
    d = b - a; e = np.linspace(.2, 1, N(d) + SR)
    for q, p in (('D2', 0), ('A2', -.4), ('D3', .4), ('F3', .1)): y = cuerdas(F(q), d, .5); M.pon(a, y*e[:len(y)], .11*v, p)
    y = coro(F('A3'), d, .5); M.pon(a, y*e[:len(y)], .06*v, .2); M.pon(b - 1.1, platillo_inverso(1.1, .6), .30*v)
def sueno(M, a, b, v=1.0, T=.62):
    """La siesta: canción de cuna en la flauta, con la cajita que marca el tres."""
    k = 0; s = a
    while s < b - .1:
        c = [('D', 'F#', 'A'), ('G', 'B', 'D'), ('A', 'C#', 'G'), ('D', 'F#', 'A')][k % 4]
        for i, z in enumerate((c[0] + '3', c[1] + '4', c[2] + '4')):
            if s + i*T < b - .05: M.pon(s + i*T, campana(F(z)*2, 1.2), .15*v, (-.3, .1, .35)[i]); M.pon(s + i*T, pizz(F(z), .4, .5), .16*v, -.1)
        [M.pon(s, cuerdas(F(z + '3'), 3*T, .4), .040*v, p) for z, p in zip(c, (-.3, 0, .3))]; s += 3*T; k += 1
    melodia(M, a, b, T, [('A4', 2), ('F#4', 1), ('B4', 2), ('G4', 1), ('A4', 1), ('G4', 1), ('E4', 1), ('F#4', 3), ('A4', 2), ('D5', 1), ('C#5', 2), ('B4', 1), ('A4', 3), ('D4', 3)], flauta, .15*v, 0, .92, .1, 0, .6)
def mareo(M, a, b, v=1.0, T=.36):
    """Los tres chanchitos: un vals de calesita que se marea."""
    k = 0; s = a
    while s < b - .1:
        c = [('D', 'F#', 'A'), ('A', 'C#', 'E')][k % 2]; M.pon(s, bajo(F(c[0] + '2'), T*.7, .8), .24*v)
        for i in (1, 2):
            if s + i*T < b - .05: [M.pon(s + i*T, acordeon(F(z + '4')*(1 + .012*math.sin(3.1*s + i)), T*.5, .6), .085*v, .2) for z in c]
        s += 3*T; k += 1
    melodia(M, a, b, T, [('F#5', 1), ('A5', 1), ('F#5', 1), ('E5', 1), ('G5', 1), ('E5', 1), ('D5', 1), ('F#5', 1), ('A5', 1), ('D6', 3)], lambda f_, d, ve: campana(f_*(1 + .010*math.sin(f_)), d + .4, ve), .20*v, 0, 1, -.15, 0)
def manada(M, a, b, v=1.0, T=.46):
    """El aullido: el cerro contesta (coro y cuerdas quietas) y abajo galopan los tambores."""
    d = b - a
    for i, c in enumerate((('D3', 'A3', 'D4', 'F4'), ('Bb2', 'F3', 'Bb3', 'D4'), ('G2', 'D3', 'Bb3', 'G4'), ('A2', 'E3', 'C#4', 'A4'))):
        t = a + i*d/4; [M.pon(t, coro(F(q), d/4*1.1, .8), .085*v, p) for q, p in zip(c, (0, -.4, .4, .1))]; [M.pon(t, cuerdas(F(q), d/4*1.05, .7), .075*v, -p) for q, p in zip(c, (0, -.4, .4, .1))]
    t = a + 1.0; i = 0
    while t < b - .05: M.pon(t, timpani((73.4, 73.4, 98)[i % 3], .85), (.16, .10, .22)[i % 3]*v*min(1, .5 + (t - a)/d)); t += T/3*(1 if i % 3 else 1); i += 1
def galope(M, a, b, v=1.0, T=.31):
    """En cuatro patas: el ostinato al galope."""
    t = a; i = 0; L = ('D3', 'D3', 'A3', 'D3', 'D3', 'Bb3', 'D3', 'D3', 'A3', 'G3', 'F3', 'E3')
    while t < b - .04:
        M.pon(t, cuerdas(F(L[i % 12]), T/3*.8, .9, corto=True), .24*v, -.3); M.pon(t, cuerdas(F(L[i % 12])*2, T/3*.7, .8, corto=True), .17*v, .3)
        if i % 3 == 0: M.pon(t, timpani(73.4 if i % 6 == 0 else 98, .9), .25*v); M.pon(t, bombo(.7), .11*v)
        if i % 3 == 2: M.pon(t, caja(.5), .10*v, .15)
        t += T/3; i += 1
    for i, q in enumerate(('D4', 'F4', 'G4', 'G#4', 'A4', 'C5', 'C#5', 'D5')):
        t = a + i*(b - a)/8; M.pon(t, metal(F(q), (b - a)/8*.95, .9), .20*v, -.1); M.pon(t, metal(F(q)/2, (b - a)/8*.95, .9), .14*v, .15)
def soplido(M, a, b, v=1.0, hitos=None):
    """Los tres «soplaré»: cada uno medio tono más arriba y con más gente. hitos = [empieza el 1.º, el 2.º, el 3.º, revienta, se acaba]."""
    h = hitos; T = .40
    for j in range(3):
        t0, t1 = h[j], h[j + 1]; st = 2**(j/12); d = t1 - t0
        for q, p in (('D2', 0), ('D3', -.3), ('F3', .3), ('A3', 0))[:2 + j]: y = cuerdas(F(q)*st, d, .7); M.pon(t0, y*np.linspace(.35, 1, len(y))*(1 + .25*np.sign(np.sin(2*np.pi*9*np.arange(len(y))/SR))*.6), (.12 + .03*j)*v, p)
        if j: [M.pon(t0, (lambda y: y*np.linspace(.2, 1, len(y))**1.4)(coro(F(q)*st, d, .8)), (.05 + .035*j)*v, p) for q, p in (('A3', -.4), ('D4', .4))]
        t = t0; i = 0; pa = (T, T, T/2)[j]
        while t < t1 - .05: M.pon(t, pizz(F(('D3', 'F3', 'E3', 'C#3')[i % 4])*st*(2 if i % 2 else 1), .3, .8), .26*v, .2*(-1)**i); M.pon(t, timpani(73.4*st, .5 + .4*(t - t0)/d), (.10 + .08*j)*v*(1 if i % 2 == 0 else .55)); t += pa; i += 1
        M.pon(t0, timpani(73.4*st, .95), .34*v)
    d = h[3] - h[2]; t = h[2] + d*.35
    while t < h[3] - .03: u = (t - h[2])/d; M.pon(t, timpani(82.4, .3 + .7*u), .19*u*v); t += .075
    M.pon(h[3] - 1.2, platillo_inverso(1.2, .8), .50*v); c = h[3]; d = h[4] - c; M.pon(c, crash(1.0), .52*v); M.pon(c, bombo(1.0), .30*v); M.pon(c, timpani(73.4, 1.0), .42*v)
    for q, p in (('D2', 0), ('D3', -.3), ('A3', .3), ('D4', -.2), ('F4', .2), ('A4', 0), ('D5', .1)): M.pon(c, metal(F(q), d*.96, .95), .16*v, p); M.pon(c, coro(F(q)*(2 if q[-1] == '2' else 1), d, .9), .085*v, -p)
    for i, q in enumerate(('A4', 'D5', 'C#5', 'D5', 'E5', 'F5')): M.pon(c + i*d/6, metal(F(q), d/6*.95, .95), .24*v, -.1); M.pon(c + i*d/6, timpani((73.4, 73.4, 110)[i % 3], .9), .20*v)
def lobito(M, a, b, v=1.0):
    """El soplidito de Merienda: la tonada de él, dos octavas más arriba y en puntas de pie."""
    L = ('D5', 'A5', 'F5', 'D5', 'E5', 'G5', 'C#6'); d = (b - a)/len(L)
    for i, q in enumerate(L): M.pon(a + i*d, pizz(F(q), .22, .7), .20*v, .15 + .05*i); M.pon(a + i*d, marimba(F(q)*2, .18), .13*v, -.15 + .08*i)
def plin(M, a, b, v=1.0): [M.pon(a + i*.17, pizz(F(q), .5, .8), .34*v, .1) for i, q in enumerate(('A4', 'D5'))]
def derrumbe(M, a, b, v=1.0):
    """El que se cae por un soplidito: escala que baja a los tropezones y ta-tán."""
    L = ('D6', 'C6', 'A5', 'G5', 'F5', 'D5', 'C5', 'A4', 'G4', 'F4', 'D4', 'A3'); d = (b - a)*.66
    for i, q in enumerate(L): t = a + d*(i/len(L))**1.15; M.pon(t, marimba(F(q), .3), .34*v, .3 - .05*i); M.pon(t, pizz(F(q), .3, .7), .16*v, -.2)
    for t, c in ((a + d + .10, ('A2', 'E3', 'C#4', 'G4')), (a + d + .46, ('D2', 'D3', 'F#4', 'A4', 'D5'))): [M.pon(t, metal(F(q), .26 if c[0] == 'A2' else .8, .9), .15*v) for q in c]; [M.pon(t, pizz(F(q), .5, .9), .16*v) for q in c]; M.pon(t, timpani(110 if c[0] == 'A2' else 73.4, .95), .46*v)
def nana(M, a, b, v=1.0, T=.60):
    """Colorín, colorado: la tonada en mayor, en la cajita, y las cuerdas que la tapan con la frazada."""
    P_ = [('D', 'F#', 'A'), ('A', 'C#', 'E'), ('B', 'D', 'F#'), ('G', 'B', 'D'), ('D', 'F#', 'A'), ('G', 'B', 'D'), ('A', 'C#', 'E'), ('D', 'F#', 'A')]; L = [('D5', 1), ('A5', 1), ('F#5', 1), ('E5', 1.5), ('G5', .5), ('C#5', 1), ('D5', 1), ('F#5', 1), ('A5', 1), ('B5', 2), ('G5', 1), ('F#5', 1.5), ('E5', .5), ('D5', 1), ('B4', 1), ('D5', 1), ('G5', 1), ('E5', 1), ('C#5', 1), ('E5', 1), ('D5', 3)]
    n = max(1, int(round((b - a - .9)/(3*T)))); n = min(n, 8); cola = b - (a + 3*T*(n - 1)); P_ = P_[:n - 1] + [P_[-1]] if n < 8 else P_
    for k, c in enumerate(P_):
        s = a + 3*T*k; d = 3*T if k < n - 1 else cola; [M.pon(s, cuerdas(F(z + '3'), d*1.02, .45), .085*v, p) for z, p in zip(c, (-.4, 0, .4))]; M.pon(s, cuerdas(F(c[0] + '2'), d, .4), .10*v)
        for i, z in enumerate((c[0] + '4', c[1] + '4', c[2] + '4')): M.pon(s + i*T, campana(F(z), 1.4), .13*v, (-.3, .1, .35)[i])
    q = []; p = 0.0
    for z, d in L:
        if p >= 3*(n - 1) - .01: break
        q.append((z, d)); p += d
    melodia(M, a, b, T, q + [('D5', 1), ('A5', 1), ('D6', 3)], lambda f_, d, ve: campana(f_, d + 1.0, ve), .27*v, 0, 1, .05, 0); melodia(M, a, b, T, q + [('D5', 3)], flauta, .070*v, 0, .95, -.2, 0, .5)
PARTES = dict(lobito=lobito, paseo=paseo, pelea=pelea, portada=portada, misterio=misterio, sueno=sueno, mareo=mareo, manada=manada, galope=galope, soplido=soplido, plin=plin, derrumbe=derrumbe, nana=nana)
def componer(L, total):
    """L: [(parte, desde, hasta, volumen[, {más}])] -> señal estéreo. Cada parte se apaga en 60 ms donde termina, para que no pise a la que sigue."""
    M = Mesa(total)
    for q in L:
        p, a, b, v = q[:4]; m = Mesa(total); PARTES[p](m, a, b, v, **(q[4] if len(q) > 4 else {})); i = N(b); f = N(.35 if p not in ('nana', 'soplido', 'derrumbe') else .9); e = np.ones(len(m.x)); e[i:i + f] = np.linspace(1, 0, f)[:max(0, len(e) - i)]; e[i + f:] = 0; M.x += m.x*e[:, None]
    x = M.x[:N(total)]; y = np.stack([ef.sala(x[:, i], 1.8, .30, .5)[:len(x)] for i in (0, 1)], 1); return np.tanh(y*1.1)*.85
if __name__ == '__main__':
    import wave; L = [('misterio', 0, 2.34, 1), ('portada', 2.34, 8.6, 1), ('paseo', 8.8, 26, 1), ('sueno', 26, 31, 1), ('pelea', 32, 50, 1), ('mareo', 50.2, 52.6, 1), ('manada', 53, 57, 1), ('galope', 57, 59.5, 1), ('soplido', 59.6, 66, 1, dict(hitos=[59.6, 61.5, 63.4, 64.7, 66])), ('plin', 66.6, 67, 1), ('derrumbe', 67.4, 70.4, 1), ('paseo', 70.6, 75, 1, dict(mayor=True)), ('nana', 78, 88, 1)]
    x = componer(L, 90); w = wave.open('/tmp/lobo/tema.wav', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1)*32000).astype(np.int16).tobytes()); w.close(); print(np.abs(x).max())
    from efectos import SR as S2
    for q in L: s = x[N(q[1]):N(q[2])].mean(1); X = np.abs(np.fft.rfft(s))**2; f = np.fft.rfftfreq(len(s), 1/SR); print('%-9s %5.1f dB  sobre 300 Hz %2.0f %%' % (q[0], 20*np.log10(np.sqrt((s**2).mean()) + 1e-9), 100*X[f > 300].sum()/X.sum()))
