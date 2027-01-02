"""La voz y los ruidos del Husky siberiano jugable: juego/audio/efectos/hs_*.ogg y su volumen en indice.json.

    python3 herramientas/husky_siberiano_sonidos.py [nombre ...]

Los pone juego3d/jugador/personaje_vivo.gd (PROPIO) en el segundo exacto de cada gesto: acá cada sonido empieza en ese segundo. Un husky no ladra: reclama cantando. Su voz sube y
baja como un trineo («auú, uá-uá-uáuuu»), y cuando no puede hablar se le escapa igual, en susurros apurados: esos son los secretos. Lo demás es invierno: nieve que cruje, hielo que
se parte, los cascabeles del tiro, un sapo de goma, un tronco hueco y dos planchas de hierro. Van bajitos, porque los oye quien juega todo el rato.
De los sonidos del Golden, que se cargan en una copia privada, solo se usan los que sirven para cualquiera (melodías, crujidos, jadeos).
"""
import math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.join(AQUI, 'audio')]
from husky_siberiano_copias import copia
import efectos as ef
from sinte import SR, ruido, paso_bajo, paso_alto, paso_banda, frec, nota, marimba, flauta, campana, pizz, coro, timpani, caja
E = copia('golden_retriever_sonidos'); S, habla, N_, env, tin, tela, zum, resorte, suma, glup, bum, pisoton, traga, grune, aulla = (getattr(E, n) for n in ('S', 'habla', 'N_', 'env', 'tin', 'tela', 'zum', 'resorte', 'suma', 'glup', 'bum', 'pisoton', 'traga', 'grune', 'aulla'))
cruje, plaf, melodia, flauta_, orejas, jadeo, huele, gemido = E.cruje, E.plaf, E.melodia, E.flauta_, E.orejas, E.jadeo, E.huele, E.gemido

TAU = 2*math.pi; TALLA = .93; PON = lambda seg, *c: S.corto(seg, *c); J = {}
def suena(n, que): return lambda f: J.__setitem__('hs_' + n, (f, que))
# ------------------------------------------------------------------ su voz
def dice(seg, f, vs, amp=((0, 0), (.06, 1), (.72, .85), (1, 0)), v=1.0, sem=1, **k): return habla(seg, f, vs, amp, v=v*1.25, sem=sem, **{**dict(ronco=.16, aire=.15, talla=TALLA), **k})
def auu(seg=.5, f=230, sube=1.7, v=1.0, sem=4, **k):
    """El reclamo: parte en la garganta, sube a la nariz y se queda cantando."""
    return dice(seg, [(0, f*.86), (.22, f*sube), (.62, f*sube*.94), (1, f*.92)], [(0, 'a'), (.30, 'u'), (.75, 'u'), (1, 'u')], ((0, 0), (.08, 1), (.70, .9), (1, 0)), v=v, sem=sem, **{**dict(vib=.022, vib_hz=6.0), **k})
def rruu(n=3, f=226, v=1.0, sem=4, cada=.24):
    """Conversa: uáu, uáu, uáuuu, cada uno para otro lado."""
    alt = (1.0, 1.22, .92, 1.34, 1.06); return suma(*[(i*cada, dice(cada*(1.05 if i < n - 1 else 2.1), [(0, f*alt[i % 5]*.90), (.35, f*alt[i % 5]*1.42), (1, f*alt[i % 5]*.84)], [(0, 'u'), (.35, 'a'), (.75, 'o'), (1, 'u')], v=.95, sem=sem + i, vib=.018, vib_hz=7), 1) for i in range(n)])*v
def bu(f=205, v=1.0, sem=3, seg=.12): return dice(seg, [(0, f*1.12), (.3, f*1.45), (1, f*.82)], [(0, 'u'), (.4, 'a'), (1, 'u')], ((0, 0), (.06, 1), (1, 0)), v=v, sem=sem, sopla=.7, ronco=.32)      # «¡bu!»: lo más cerca que está de ladrar
def eh(seg=.28, f=238, sube=1.45, v=1.0, sem=4): return dice(seg, [(0, f*.94), (.45, f), (1, f*sube)], [(0, 'm'), (.4, 'e'), (1, 'e')], ((0, 0), (.12, .9), (.8, .75), (1, 0)), v=v*.85, sem=sem, aire=.2)
def ji(f=300, v=1.0, sem=1, seg=.10): x = dice(seg, [(0, f), (.3, f*1.3), (1, f*.85)], [(0, 'i'), (1, 'i')], v=v*.7, sem=sem, aire=.5); return ef.mix(paso_bajo(x, 2200), paso_banda(ruido(N_(seg), sem), 1500, 5200)*env(N_(seg), .01, seg*.6)*.30*v)      # la risa de ninja: puro aire
def ja(f=214, v=1.0, sem=1, seg=.13): return dice(seg, [(0, f*1.02), (.3, f*1.40), (1, f*.80)], [(0, 'a'), (1, 'a')], sopla=1.0, v=v, sem=sem, ronco=.30)
def queja(seg=.5, f=700, v=1.0, sem=5, baja=.72): return gemido(seg, f, v, sem, baja)
def suspiro(seg=.6, v=1.0, sem=4, f=190): n = N_(seg); u = np.linspace(0, 1, n); return ef.mix(paso_banda(ruido(n, sem), 420, 2700)*np.sin(math.pi*u**.6)*.36, dice(seg*.8, [(0, f*1.12), (1, f*.70)], [(0, 'a'), (1, 'u')], v=.34, sem=sem, aire=.7))*v
def achis(v=1.0, sem=6): return ef.mix(dice(.17, [(0, 460), (.3, 560), (1, 230)], [(0, 'i'), (1, 'i')], v=1.05, sem=sem, sopla=1.4, ronco=.3), paso_banda(ruido(N_(.26), sem), 2200, 8600)*env(N_(.26), .004, .20)*.75)*v
def silba(ns, v=1.0, sem=3):
    """Silba entre los colmillos. ns: (segundo, hercios al partir, al terminar, cuánto dura)."""
    def una(a, b, d, s): n = N_(d); u = np.linspace(0, 1, n); f = a + (b - a)*(3*u*u - 2*u*u*u) + 12*np.sin(TAU*5.5*u*d); return (np.sin(TAU*np.cumsum(f)/SR)*.32 + paso_banda(ruido(n, s), a*.8, b*1.3)*.06)*np.minimum(1, u*d/.025)*np.minimum(1, (1 - u)*d/.05)
    return suma(*[(t, una(a, b, d, sem + i), 1) for i, (t, a, b, d) in enumerate(ns)])*v
def secreto(seg=.7, v=1.0, sem=5, f=520, cada=.075):
    """Un secreto que se escapa: habla rapidísimo, en susurros, y no se le entiende nada."""
    r = np.random.default_rng(sem); vo = 'aeiou'; n = max(2, int(seg/cada)); return suma(*[(i*cada + r.uniform(0, .012), ef.mix(dice(cada*1.02, [(0, f*r.uniform(.8, 1.3)), (1, f*r.uniform(.8, 1.3))], [(0, vo[r.integers(5)]), (1, vo[r.integers(5)])], v=.55, sem=sem + i, aire=.75, talla=.62, ronco=0), paso_banda(ruido(N_(cada*.5), sem + 40 + i), 3000, 9000)*env(N_(cada*.5), .004, cada*.3)*.20), r.uniform(.55, 1)*math.sin(math.pi*(i + .8)/(n + .6))**.5) for i in range(n)])*v
# ------------------------------------------------------------------ su invierno
def nieve(v=1.0, sem=3, seg=.16):
    """Un paso en nieve seca: cruje como harina de maíz."""
    n = N_(seg); r = np.random.default_rng(sem); return ef.mix(paso_banda(ruido(n, sem), 900, 5200)*env(n, .010, seg*.6)*.40, suma(*[(r.uniform(0, seg*.8), paso_banda(ruido(N_(.012), sem + i), 1800, 7800)*env(N_(.012), .001, .009), r.uniform(.4, 1)) for i in range(int(90*seg) + 4)])*.75)*v
def polvo(seg=.5, v=1.0, sem=4, f=(700, 6200)): n = N_(seg); u = np.linspace(0, 1, n); return paso_banda(ruido(n, sem), *f)*np.sin(math.pi*u**.42)*.38*v
def hielo(v=1.0, sem=4, k=8, seg=.30, f=(1500, 4600)):
    """Hielo que se parte: un chasquido grave y, detrás, vidrios chicos."""
    r = np.random.default_rng(sem); return ef.mix(ef.golpe_seco(900, 380, .030, 1.1, 6800)*.55, suma(*[(seg*(i/k)**1.5 + r.uniform(0, .02), ef.metalico(r.uniform(*f), .16, (1, 1.61, 2.73), 20), r.uniform(.05, .16)) for i in range(k)]), suma(*[(r.uniform(0, seg*.5), ef.golpe_seco(r.uniform(1400, 3000), 900, .010, 1.2, 8000), r.uniform(.15, .4)) for _ in range(6)]))*v
def grieta(seg=.5, v=1.0, sem=5): return ef.mix(cruje(seg, 1.1, sem, (620, 1900)), ef.golpe_seco(220, 80, .12, .9, 3200)*.6, zum(seg*.7, 1500, 300, .5, .4, .2, sem)*.5)*v      # el lago que se abre
def cristal(ns=('E6', 'B6'), cada=.07, v=1.0, dur=.7): return suma(*[(i*cada, ef.mix(campana(frec(nota(n)), dur)*.26, ef.metalico(frec(nota(n))*2.01, dur*.5, (1, 2.1), 6)*.05), 1) for i, n in enumerate(ns)])*v
def cascabel(k=4, cada=.10, v=1.0, sem=3): r = np.random.default_rng(sem); return suma(*[(i*cada + r.uniform(0, .012), ef.mix(ef.metalico(r.uniform(3300, 3900), .15, (1, 1.33, 1.78, 2.2), 17)*.20, paso_alto(ruido(N_(.03), sem + i), 5000)*env(N_(.03), .002, .02)*.12), 1 if i % 2 == 0 else .7) for i in range(k)])*v      # los cascabeles del tiro
def filo(v=1.0, sem=3, f=(900, 3600), seg=.17, canto=3100): return ef.mix(zum(seg, f[0], f[1], .8, .7, .55, sem), ef.metalico(canto, seg*1.8, (1, 1.52, 2.36), 10)*.09)*v      # la hoja que corta el aire
def saca(v=1.0, sem=4): n = N_(.16); u = np.linspace(0, 1, n); return ef.mix(paso_banda(ruido(n, sem), 2600, 9000)*u**1.4*.32, suma((.10, ef.metalico(2700, .55, (1, 1.49, 2.31, 3.9), 7)*.22, 1)))*v      # shiiing
def guarda(v=1.0, sem=4): n = N_(.14); u = np.linspace(0, 1, n); return ef.mix(paso_banda(ruido(n, sem), 2000, 7000)*(1 - u)**.8*.28, suma((.13, ef.golpe_seco(720, 340, .03, .9, 5200)*.55, 1)))*v      # …clac
def copo(v=1.0, sem=3, k=5): return ef.mix(suma(*[(i*.034, ef.metalico(3600 + 170*i, .06, (1, 1.7), 26)*.16*(1 - i/(k + 2)), 1) for i in range(k)]), zum(.034*k + .05, 1500, 3200, .6, .5, .3, sem)*.7)*v      # el shuriken que gira: zi-zi-zi-zi
def croac(v=1.0, sem=4, f=96, seg=.20):
    """El sapo de goma: croac con un chiflido adentro."""
    n = N_(seg); t = np.arange(n)/SR; g = (np.sin(TAU*(26 + 30*t/seg)*t) > -.2)*1.0; x = paso_banda((2*((f*(1 + .6*t/seg)*t) % 1) - 1), 260, 1700)*paso_bajo(g, 300); return ef.mix(x*np.minimum(1, t/.01)*np.minimum(1, (seg - t)/.03)*.75, dice(seg*.8, [(0, 520), (.6, 760), (1, 640)], [(0, 'o'), (1, 'a')], v=.18, sem=sem, talla=.7, aire=.4))*v
def goma(v=1.0, f=(620, 1150), seg=.16, sem=3): n = N_(seg); u = np.linspace(0, 1, n); q = f[0] + (f[1] - f[0])*np.sin(math.pi*u)**.6; return paso_banda(np.sign(np.sin(TAU*np.cumsum(q)/SR))*.5 + ruido(n, sem)*.3, 700, 5200)*np.sin(math.pi*u)**.4*.24*v      # ¡ñic!
def tronco(v=1.0, f=176, sem=3): return ef.mix(ef.golpe_seco(f, f*.62, .13, .5, 2600)*.85, marimba(f*1.5, .22)*.42, ef.golpe_seco(f*2.9, f*2.2, .04, .4, 3600)*.24)*v      # Don Tronco: hueco y formal
def fierro(v=1.0, f=640, sem=3, dur=.55): return ef.mix(ef.metalico(f, dur, (1, 1.83, 2.71, 4.13, 5.6), 7)*.36, ef.golpe_seco(420, 180, .06, 1.0, 5200)*.55)*v      # las planchas del freno
def tajo(v=1.0, sem=3): return ef.mix(zum(.16, 340, 1500, .9, .8, .6, sem), ef.golpe_seco(160, 70, .08, .8, 2200)*.45)*v      # el hachazo: más ancho y más grave que la espada
def aurora(seg=1.2, v=1.0, notas=('E4', 'B4', 'F#5'), sem=5): return ef.mix(suma(*[(.06*i, coro(frec(nota(n)), seg - .06*i, .7, vocal='u')*.30, 1) for i, n in enumerate(notas)]), polvo(seg, .25, sem, (2600, 9000)))*v      # el cielo cuando ondea
def boton(v=1.0): return ef.mix(glup(.8, 3, 1), pizz(frec(nota('B5')), .22)*.35)*v
def _p(x, n): return x[:n]

# ------------------------------------------------------------------ emociones (las tres clases)
@suena('hola', 'voz')                                                                                                 # 0.20: la reverencia; a los 0,70 se le olvida: ¡hola, hola!
def _(): return PON(1.65, (0, ef.mix(tela(.14, 4), ef.golpe_seco(300, 160, .04, .8, 3000)*.35), 1), (.06, dice(.24, [(0, 172), (1, 150)], [(0, 'm'), (1, 'm')], v=.6, sem=5, ronco=.35), 1), (.70, rruu(3, 246, 1.0, 5, .22), 1), (.74, cascabel(6, .12, .45, 5), 1))
@suena('risa', 'voz')                                                                                                 # 0.20: calladita; a los 0,86 ya no
def _(): return PON(2.1, *[(.02 + .12*i, ji(300 + 14*i, .7 + .05*i, 3 + i), 1) for i in range(6)], (.74, paso_banda(ruido(N_(.12), 5), 900, 4200)*env(N_(.12), .03, .08)*.6, 1), *[(.86 + .145*i, ja(226*(1.16, 1.05, 1.12, 1.0, 1.06, .94)[i], (1, 1, .95, .9, .75, .6)[i], 5 + i), 1) for i in range(6)], (1.72, auu(.32, 210, 1.5, .5, 8), 1))
@suena('enojo', 'voz')                                                                                                # 0.14: auú, uáu, uáuuu. A los 1,72: ¡hum!
def _(): return PON(2.55, (0, auu(.38, 226, 1.62, 1.0, 4), 1), (.36, dice(.30, [(0, 236), (.4, 356), (1, 214)], [(0, 'u'), (.4, 'a'), (1, 'u')], v=1.0, sem=6), 1), (.66, dice(.28, [(0, 262), (.4, 402), (1, 240)], [(0, 'u'), (.4, 'a'), (1, 'u')], v=1.05, sem=7), 1), (.94, auu(.66, 252, 1.72, 1.1, 8, vib=.035), 1), (1.72, dice(.22, [(0, 196), (.4, 232), (1, 168)], [(0, 'u'), (.4, 'm'), (1, 'm')], v=.8, sem=9, ronco=.3), 1), (2.04, bu(196, .4, 10), 1), (2.30, bu(188, .3, 11), 1))
@suena('triste', 'voz')                                                                                               # 0.40: a los 1,02 cae la lágrima: tin
def _(): return PON(2.5, (0, queja(.72, 560, .9, 5, .62), 1), (.86, hielo(.18, 5, 3, .06), 1), (1.02, tin(2637, 6, .5, 3, .6), 1), (1.10, tin(3136, 8, .22, 4, .4), 1), (1.36, auu(.62, 196, 1.42, .55, 6, aire=.35), 1), (2.02, suspiro(.42, .55, 7), 1))
@suena('susto', 'voz')                                                                                                # 0.06: ¡UÁ!, y cae en pose a los 0,28
def _(): return PON(1.2, (0, dice(.26, [(0, 300), (.2, 560), (1, 380)], [(0, 'u'), (.2, 'a'), (1, 'a')], ((0, 0), (.04, 1), (.6, .8), (1, 0)), v=1.15, sem=4, sopla=.7), 1), (.02, orejas(.20, 13, .4, 3), 1), (.27, ef.mix(nieve(1.1, 5), pisoton(.4, 4)), 1), (.80, suspiro(.36, .7, 6), 1))
@suena('carino', 'habito')                                                                                            # 0.30: saca el copo que no se derrite; a los 1,14 menea la cola
def _(): return PON(2.35, (0, cristal(('B5', 'E6', 'G#6'), .09, .9), 1), (.66, dice(.26, [(0, 176), (1, 160)], [(0, 'm'), (1, 'm')], v=.5, sem=5), 1), (1.12, eh(.34, 236, 1.5, .8, 6), 1), (1.16, cascabel(9, .11, .45, 7), 1), (1.52, rruu(2, 232, .5, 8, .22), 1))
@suena('orgullo', 'habito')                                                                                           # 0.30: el viento es él. 1,55: el destello
def _(): return PON(2.1, *[(.19*i, zum(.17, 420, 900, .35, .6, .5, 4 + i), 1) for i in range(9)], (.10, dice(.44, [(0, 166), (.4, 184), (1, 158)], [(0, 'm'), (.5, 'o'), (1, 'm')], v=.55, sem=5, ronco=.3), 1), (1.55, tin(3520, 6, .45, 3, .7), 1))
@suena('victoria', 'voz')                                                                                             # 0.24: se aguanta; a los 0,62 ¡AÚÚÚ! con aurora y todo
def _(): return PON(2.2, *[(.09*i, ji(280 + 22*i, .5, 3 + i), 1) for i in range(4)], (.46, polvo(.2, .8, 5), 1), (.58, auu(.98, 262, 1.85, 1.25, 7, vib=.03), 1), (.62, aurora(1.35, .9, ('A4', 'E5', 'A5')), 1), (.60, melodia(('A4', 'C#5', 'E5', 'A5', 'C#6'), .08, .7, pizz), 1), (.66, cascabel(10, .10, .7, 5), 1))
@suena('baile', 'habito')                                                                                             # 0.0: el baile del trineo, cuatro saltos en 2,00 y la da de nuevo
def _():
    c = .25; me = [(0, 'E5'), (.5, 'D5'), (1, 'C5'), (1.5, 'A4'), (2, 'C5'), (2.5, 'B4'), (3, 'A4'), (3.5, 'B4'), (4, 'C5'), (4.5, 'D5'), (5, 'E5'), (5.5, 'C5'), (6, 'B4'), (6.5, 'G#4'), (7, 'A4')]; b_ = [(0, 'A3'), (2, 'E3'), (4, 'A3'), (6, 'E3')]
    return PON(2.0, *[(i*c, pizz(frec(nota(n)), .24)*.36, 1) for i, n in me], *[(i*c, pizz(frec(nota(n)), .5)*.62, 1) for i, n in b_], *[(.5*i + .15, ef.mix(nieve(.9, 3 + i), pisoton(.35, 4 + i)), 1) for i in range(4)], *[(.5*i + .25, cascabel(2, .12, .6, 6 + i), 1) for i in range(4)], *[(.5*i + .12, bu(228 + 14*(i % 2), .42, 7 + i, .10), 1) for i in range(4)])

# ------------------------------------------------------------------ cuando nadie lo mira
@suena('sabe_algo', 'voz')                                                                                            # 0.40: ¿hay alguien? 1,04 junta aire; 1,30 se tapa la boca; a los 2,52 le sale igual
def _(): return PON(3.6, (0, eh(.20, 214, 1.18, .45, 4), 1), (.52, eh(.20, 220, 1.2, .45, 5), 1), (.92, paso_banda(ruido(N_(.32), 6), 700, 3600)*np.linspace(0, 1, N_(.32))**1.4*.5, 1), *[(1.32 + .115*i, dice(.10, [(0, 240 + 14*i), (.5, 300 + 16*i), (1, 250 + 14*i)], [(0, 'm'), (1, 'm')], v=.45 + .04*i, sem=5 + i), 1) for i in range(10)], (2.50, ef.mix(resorte(.4), polvo(.26, 1.0, 7)), 1), (2.54, secreto(.95, .9, 8), 1), (3.10, suspiro(.42, .8, 9), 1))
@suena('aulla', 'voz')                                                                                                # 0.68: se lo cuenta a la luna
def _(): return PON(2.75, (0, dice(1.86, [(0, 176), (.14, 330), (.34, 356), (.52, 318), (.70, 350), (.88, 300), (1, 210)], [(0, 'a'), (.12, 'u'), (.52, 'o'), (.70, 'u'), (1, 'u')], ((0, 0), (.10, 1), (.8, .8), (1, 0)), v=1.0, sem=5, vib=.020, vib_hz=5.2, ronco=.08), 1), (.35, _p(auu(1.4, 212, 1.62, .16, 8), N_(1.4)), 1), (2.10, eh(.26, 230, 1.3, .4, 6), 1))
@suena('tronco_oye', 'voz')                                                                                           # 0.98: le cuenta algo al oído
def _(): return PON(.80, (0, secreto(.72, 1.0, 6, 330, .085), 1))
@suena('tronco_no', 'voz')                                                                                            # 2.62: ¡¿cómo que no?!
def _(): return PON(.90, (0, rruu(3, 250, 1.0, 6, .20), 1), (.10, tronco(.4, 176), 1), (.40, tronco(.4, 176), 1))
@suena('tronco_ya', 'habito')                                                                                         # 3.72: bueno, ya. Un abrazo
def _(): return PON(1.0, (0, ef.mix(tela(.18, 4), tronco(.5, 176)), 1), (.16, dice(.52, [(0, 164), (.4, 200), (1, 168)], [(0, 'm'), (1, 'm')], v=.7, sem=5, aire=.25), 1), (.30, cascabel(5, .12, .4, 6), 1))
@suena('tronco_pone', 'habito')                                                                                       # tac: lo saca o lo guarda
def _(): return PON(.45, (0, tela(.12, 4), 1), (.12, tronco(.8, 176), 1))
@suena('huellas', 'voz')                                                                                              # 0.34: ¡huellas!
def _(): return PON(.55, (0, dice(.24, [(0, 236), (.3, 372), (1, 260)], [(0, 'u'), (.4, 'a'), (1, 'a')], v=.8, sem=5), 1))
@suena('barre', 'habito')                                                                                             # 1.02 a 2.30: con la cola
def _(): return PON(1.45, *[(.213*i, ef.mix(polvo(.20, .8, 4 + i, (800, 5600)), nieve(.5, 6 + i, .14)), 1) for i in range(6)])
@suena('silbando', 'habito')                                                                                          # 3.14: yo no fui
def _(): return PON(.75, (0, silba([(0, 1319, 1319, .11), (.13, 1568, 1568, .11), (.26, 1760, 1568, .12), (.40, 1319, 1319, .20)], .8, 4), 1))
@suena('bostezo', 'voz')                                                                                              # 0.90: y termina cantando
def _(): return PON(1.7, (0, dice(.62, [(0, 180), (.4, 262), (1, 230)], [(0, 'a'), (1, 'a')], ((0, 0), (.3, .9), (1, .4)), v=.75, sem=5, aire=.5), 1), (.56, auu(.62, 240, 1.75, .8, 6, vib=.04), 1), (1.22, suspiro(.40, .7, 7), 1))
@suena('sienta', 'golpe_')                                                                                            # 0.50
def _(): return PON(.75, (0, ef.mix(nieve(1.0, 4, .2), pisoton(.4, 3)), 1), (.20, suspiro(.42, .7, 5), 1))
@suena('sueno', 'habito')                                                                                             # dormido: respira, y a los 2,60 habla dormido
def _():
    a, b = N_(1.1), N_(1.0); u, w = np.linspace(0, 1, a), np.linspace(0, 1, b); x = paso_banda(ruido(a, 4), 420, 1900)*np.sin(math.pi*u**.8)*.28; y = paso_banda(ruido(b, 7), 360, 1600)*np.sin(math.pi*w**.6)*.20
    return PON(4.1, (0, x, 1), (1.15, y, 1), (2.60, secreto(.55, .5, 5, 260, .10), 1), *[(2.62 + .2*i, nieve(.22, 6 + i, .08), 1) for i in range(5)], (3.25, bu(190, .22, 9), 1), (3.45, y*.7, 1))
@suena('despierta', 'voz')                                                                                            # 0.22: ¿quién habló?
def _(): return PON(1.25, (0, dice(.20, [(0, 280), (.3, 430), (1, 330)], [(0, 'u'), (.3, 'a'), (1, 'a')], v=.9, sem=4), 1), (.46, eh(.24, 214, 1.3, .7, 5), 1), (.80, eh(.26, 208, 1.4, .7, 6), 1))

# ------------------------------------------------------------------ pelea (las tres clases)
@suena('esfuerzo1', 'esfuerzo')
def _(): return PON(.22, (0, bu(212, 1.0, 4), 1))
@suena('esfuerzo2', 'esfuerzo')
def _(): return PON(.34, (0, dice(.26, [(0, 216), (.25, 344), (1, 206)], [(0, 'i'), (.3, 'a'), (1, 'a')], ((0, 0), (.05, 1), (.5, .8), (1, 0)), v=1.1, sem=5, ronco=.24, sopla=.6), 1))
@suena('duele', 'esfuerzo')
def _(): return PON(.46, (0, dice(.18, [(0, 420), (.2, 560), (1, 320)], [(0, 'a'), (1, 'i')], ((0, 0), (.05, 1), (1, 0)), v=1.0, sem=4), 1), (.18, queja(.24, 700, .5, 6, .74), 1))
@suena('mareo', 'voz')
def _(): return PON(1.2, (0, dice(.9, [(0, 210), (.2, 262), (.4, 196), (.6, 252), (.8, 190), (1, 172)], [(0, 'u'), (.3, 'o'), (.6, 'u'), (1, 'u')], v=.65, sem=5, vib=.02), 1), *[(.15*i, tin(3000 + 200*(i % 3), 10, .10, 3 + i, .3), 1) for i in range(6)])
@suena('cae', 'golpe_')                                                                                               # 0.10: la muerte del actor; cae a los 0,67
def _(): return PON(1.35, (0, auu(.52, 236, 1.5, .8, 5, vib=.05, vib_hz=8), 1), (.67, ef.mix(pisoton(.8, 5), nieve(1.4, 6, .26)), 1), (.78, cascabel(3, .07, .5, 6), 1), (.98, bu(172, .4, 7), 1))
@suena('levanta', 'esfuerzo')                                                                                         # 0.24: a los 0,34 se sacude entero
def _(): return PON(1.3, (0, eh(.20, 220, 1.3, .7, 5), 1), (.34, orejas(.50, 12, .9, 5), 1), (.34, polvo(.5, .8, 6), 1), (.36, cascabel(6, .08, .5, 7), 1), (.98, dice(.22, [(0, 180), (1, 164)], [(0, 'm'), (1, 'm')], v=.7, sem=8, ronco=.3), 1))
@suena('uf', 'voz')                                                                                                   # herido: «estoy bien»
def _(): return PON(.75, (0, jadeo(3, .19, .8, 5), 1), (.52, queja(.2, 640, .3, 6, .8), 1))

# ------------------------------------------------------------------ ninja
@suena('tajo', 'golpe_')
def _(): return PON(.34, (0, filo(1.0, 4), 1))
@suena('tajo_hondo', 'golpe_')                                                                                        # el tercero: gira y baja
def _(): return PON(.60, (0, filo(.7, 5, (500, 1900), .20, 2500), 1), (.16, ef.mix(filo(1.1, 6, (700, 3900), .15), nieve(1.3, 7, .2), ef.golpe_seco(190, 80, .07, .8, 2600)*.5), 1))
@suena('copo', 'golpe_')                                                                                              # sale un copo
def _(): return PON(.32, (0, copo(1.0, 4), 1))
@suena('escarba', 'golpe_')
def _(): return PON(.40, *[(.11*i, nieve(1.1, 4 + i, .12), 1) for i in range(3)])
@suena('patada', 'golpe_')
def _(): return PON(.42, (0, zum(.22, 260, 1000, .9, .8, .6, 5), 1), (.02, dice(.24, [(0, 250), (.3, 430), (1, 300)], [(0, 'u'), (.3, 'a'), (1, 'a')], v=.8, sem=5), 1))
@suena('abanico', 'golpe_')                                                                                           # 0.06: abre la mano como naipes, y a los 0,14 los reparte
def _(): return PON(.70, *[(.018*i, ef.golpe_seco(2200 + 160*i, 1500, .008, .9, 8000)*.35, 1) for i in range(5)], *[(.14 + .022*i, copo(.8, 4 + i, 5), 1) for i in range(5)])
@suena('sapo', 'habito')                                                                                              # 0.10: saca al sapo
def _(): return PON(.60, (0, croac(.9, 4), 1), (.10, zum(.14, 300, 900, .7, .7, .5, 4), 1), (.38, eh(.20, 226, .82, .5, 5), 1))
@suena('escupe', 'golpe_')                                                                                            # 0.10: aprieta la panza, y a los 0,095 ¡ptu!
def _(): return PON(.50, (0, goma(1.0, (560, 1250), .11, 4), 1), (.095, ef.mix(ef.golpe_seco(620, 240, .05, .9, 5200)*.7, zum(.14, 1400, 3600, .7, .6, .2, 5), glup(.6, 4, 1)), 1), (.26, croac(.45, 6, 104, .14), 1))
@suena('agita', 'golpe_')                                                                                             # 0.03: lo agita; a los 0,17 suelta la niebla
def _(): return PON(1.25, *[(.035*i, goma(.55, (520 + 90*(i % 2), 900 + 120*(i % 2)), .045, 4 + i), 1) for i in range(4)], (.17, ef.mix(polvo(.86, 1.5, 5, (500, 5200)), ef.burbujas(.8, 18, 380, 1500, 6)*.5), 1), (.30, croac(.35, 7, 90, .5), 1), (.62, dice(.26, [(0, 250), (1, 190)], [(0, 'u'), (1, 'e')], v=.55, sem=6), 1))
@suena('mil', 'golpe_')                                                                                               # 0.16: arriba, girando. 2,97: abajo, mareado
def _(): return PON(3.5, (0, zum(.3, 260, 1300, .9, .8, .7, 5), 1), *[(.20 + .10*i, copo(.42 + .1*(i % 3 == 0), 4 + i, 4), 1) for i in range(24)], *[(.25 + .5*i, zum(.48, 300, 620, .5, .7, .5, 6 + i), 1) for i in range(5)], (2.97, ef.mix(nieve(1.3, 7, .24), pisoton(.5, 6)), 1), (3.06, dice(.38, [(0, 210), (.3, 256), (.6, 196), (1, 224)], [(0, 'u'), (.5, 'o'), (1, 'u')], v=.6, sem=6), 1))
@suena('relampago', 'golpe_')                                                                                         # 0.06; a los 0,64 guarda la espada
def _(): return PON(1.0, (0, ef.mix(zum(.12, 500, 5200, 1.0, .8, .75, 4), saca(.8, 5)), 1), (.08, ef.mix(filo(1.2, 6, (1200, 5200), .13, 3600), ef.golpe_seco(1500, 500, .03, 1.1, 8000)*.4), 1), (.30, polvo(.5, .6, 7), 1), (.64, guarda(.9, 6), 1))
@suena('escucha', 'habito')                                                                                           # 0.12: los ojos cerrados. A los 0,80, el tajo
def _(): return PON(1.35, (0, suspiro(.36, .6, 4, 160), 1), (.10, cristal(('B5',), .1, .35, .8), 1), (.80, ef.mix(saca(1.0, 5), filo(1.1, 6, (900, 4600), .16)), 1), (1.12, guarda(.8, 7), 1))
@suena('iaido', 'golpe_')                                                                                             # 0.0: te lo devolvió
def _(): return PON(.95, (0, saca(1.1, 4), 1), (.06, ef.mix(filo(1.3, 6, (1000, 5600), .14, 3300), hielo(.8, 6, 7, .2)), 1), (.52, guarda(.9, 5), 1))
@suena('cruz', 'golpe_')                                                                                              # 0.10 y 0.25: dos tajos
def _(): return PON(.62, (0, filo(1.0, 4), 1), (.15, filo(1.1, 6, (1100, 4200), .15, 3500), 1), (.16, bu(230, .6, 5), 1))
@suena('viento_norte', 'rugido')                                                                                      # 0.12
def _(): return PON(1.4, (0, ef.mix(filo(1.2, 4, (400, 2600), .22, 2100), bum(.7, 58, 4)[:N_(.8)]*.5), 1), (.08, ef.soplido(1.05, 420, 1500, .7, .25, 6)*1.2, 1), (.10, polvo(1.0, 1.0, 7), 1), (.10, dice(.40, [(0, 210), (.3, 340), (1, 220)], [(0, 'u'), (.3, 'a'), (1, 'u')], v=.9, sem=5), 1), (.30, cristal(('E6', 'B6', 'F#6'), .11, .5), 1))
@suena('danza', 'golpe_')                                                                                             # 0.12: seis tajos, uno cada 0,33; a los 2,08, la pose
def _(): return PON(2.7, *[(.33*i, ef.mix(filo(.85 + .05*i, 4 + i, (700 + 90*i, 3200 + 260*i), .17, 2700 + 200*i), pizz(frec(nota(('E5', 'F#5', 'G5', 'B5', 'C6', 'E6')[i])), .4)*.42), 1) for i in range(6)], (1.98, cristal(('E6', 'B6', 'E7'), .10, .9, .9), 1))
@suena('le_explica', 'habito')                                                                                        # Sustitución, 0.24: lo para y le da las instrucciones
def _(): return PON(.92, (0, ef.mix(tronco(.9, 176), nieve(.7, 4)), 1), (.20, secreto(.34, .9, 5, 330, .07), 1), (.68, bu(210, .4, 6), 1), (.78, tronco(.35, 210), 1))
@suena('no_estaba', 'golpe_')                                                                                         # sale: ¡puf!, rueda y se ríe calladito a los 0,42
def _(): return PON(1.0, (0, ef.mix(polvo(.34, 1.3, 4, (300, 4200)), resorte(.4)), 1), (.02, tronco(1.0, 176), 1), (.22, nieve(1.0, 5, .2), 1), *[(.44 + .085*i, ji(290 + 8*i, .8, 6 + i, .08), 1) for i in range(4)])
@suena('kunai', 'golpe_')                                                                                             # 0.10; y tira a los 0,30 · 0,45 · 0,60
def _(): return PON(1.05, (0, ef.mix(zum(.12, 900, 3000, .9, .7, .4, 4), ef.metalico(2600, .20, (1, 1.6), 14)*.14), 1), (.12, ef.mix(ef.golpe_seco(520, 210, .05, 1.0, 5200)*.6, cascabel(3, .04, .6, 5)), 1), *[(.32 + .15*i, ef.mix(bu(214 + 14*i, .9, 5 + i), cruje(.10, .6, 6 + i, (260, 520)), nieve(.6, 7 + i, .10)), 1) for i in range(3)])
@suena('humo', 'golpe_')                                                                                              # 0.18: ¡paf!; a los 0,58 pica; a los 0,725 ¡achís!
def _(): return PON(1.2, (0, ef.mix(ef.golpe_seco(420, 120, .07, 1.2, 5200)*.8, polvo(.60, 1.5, 5, (240, 3200))), 1), (.44, dice(.13, [(0, 240), (1, 310)], [(0, 'a'), (1, 'a')], v=.55, sem=5, aire=.7), 1), (.58, dice(.14, [(0, 260), (1, 372)], [(0, 'a'), (1, 'a')], v=.7, sem=6, aire=.7), 1), (.725, achis(1.0), 1))
@suena('sello', 'habito')                                                                                             # los sellos con las manos: tac, tac, ¡ta!
def _(): return PON(.42, *[(.075*i, ef.mix(ef.golpe_seco(620 + 90*i, 320, .02, .8, 4600)*.5, tela(.04, 4 + i)), 1) for i in range(3)], (.16, cristal(('E6',), .1, .4, .4), 1))
@suena('clones', 'golpe_')                                                                                            # 0.12: el sello, y a los 0,08 salen los otros
def _(): return PON(1.25, (0, ef.golpe_seco(700, 340, .02, .8, 4600)*.5, 1), (.08, ef.mix(polvo(.4, 1.2, 5, (300, 4200)), resorte(.5)), 1), (.12, resorte(.4), 1), (.42, eh(.18, 300, 1.4, .5, 6), 1), (.62, dice(.24, [(0, 196), (.5, 214), (1, 170)], [(0, 'm'), (.5, 'e'), (1, 'e')], v=.7, sem=7), 1))
@suena('pacto', 'rugido')                                                                                             # 0.18: clava la espada; a los 0,50 le sube la sombra
def _(): return PON(1.5, (0, ef.mix(ef.metalico(1500, .7, (1, 1.52, 2.4), 6)*.20, nieve(1.1, 4), ef.golpe_seco(240, 90, .08, 1.0, 3200)*.7), 1), (.06, dice(.42, [(0, 150), (1, 128)], [(0, 'm'), (.5, 'o'), (1, 'm')], v=.8, sem=5, ronco=.4), 1), (.42, zum(.7, 130, 420, .9, .8, .8, 6), 1), (.55, grune(.55, .55, 84, 5, 24), 1), (.60, aurora(.85, .6, ('E3', 'B3', 'E4')), 1))

# ------------------------------------------------------------------ brujo
@suena('susurra', 'habito')                                                                                           # quieto, 1.34: se lo cuenta; a los 1,30 el secreto le contesta
def _(): return PON(2.6, (0, secreto(.62, .7, 5, 300, .09), 1), (1.02, secreto(.42, .75, 8, 640, .06), 1), (1.68, eh(.20, 224, 1.2, .5, 6), 1), (2.05, silba([(0, 1319, 1397, .14), (.18, 1175, 1175, .18)], .45, 4), 1))
@suena('varillazo', 'golpe_')
def _(): return PON(.50, (0, ef.mix(zum(.16, 300, 1100, .9, .8, .6, 4), cascabel(2, .05, .4, 5)), 1), (.08, secreto(.26, .7, 6, 560, .06), 1))
@suena('baculazo', 'golpe_')                                                                                          # el tercero: silencio en la sala
def _(): return PON(.85, (0, ef.mix(tronco(.9, 150), nieve(1.0, 5), cascabel(3, .05, .6, 4)), 1), (.05, cristal(('E5', 'B5'), .05, .8, .6), 1), (.10, secreto(.50, .8, 7, 600, .055), 1))
@suena('conjura', 'habito')                                                                                           # mientras carga: da la vuelta en 1,20
def _(): return PON(1.20, (0, secreto(1.12, .85, 5, 250, .085), 1), (.10, aurora(1.05, .45, ('E4', 'G4', 'B4')), 1))
@suena('orbe', 'golpe_')                                                                                              # 0.10: a los 0,085, ¡fuuu!
def _(): return PON(1.0, (0, boton(.6), 1), (.085, ef.mix(paso_banda(ruido(N_(.34), 4), 500, 3400)*np.sin(math.pi*np.linspace(0, 1, N_(.34))**.5)*.5, zum(.30, 300, 1000, .7, .7, .4, 5)), 1), (.14, secreto(.72, .8, 6, 520), 1), (.10, cristal(('B4', 'E5', 'G5', 'B5'), .06, .7), 1))
@suena('garras', 'golpe_')                                                                                            # 0.14: engancha; a los 0,215 tira
def _(): return PON(1.15, (0, ef.mix(nieve(1.2, 4, .2), cruje(.20, .8, 5, (300, 900))), 1), (.20, ef.mix(grieta(.55, 1.1, 6), bum(.6, 60, 5)[:N_(.8)]*.55), 1), (.24, grune(.46, .6, 92, 6, 26), 1), *[(.30 + .06*i, filo(.45, 5 + i, (900, 2600), .10, 2300), 1) for i in range(4)], (.22, bu(220, .8, 7), 1))
@suena('rayo', 'rugido')                                                                                              # 0.14
def _(): return PON(1.15, (0, zum(.10, 300, 2400, .9, .7, .9, 4), 1), (.05, ef.mix(ef.soplido(.62, 2600, 700, .6, .12, 5)*1.2, bum(.8, 54, 4)[:N_(.9)]*.6), 1), (.05, aurora(.95, 1.1, ('E4', 'B4', 'E5', 'G#5')), 1), (.08, melodia(('E6', 'D#6', 'B5', 'G#5', 'E5'), .055, .6, pizz), 1), (.10, dice(.44, [(0, 220), (.3, 330), (1, 200)], [(0, 'u'), (.3, 'a'), (1, 'u')], v=.85, sem=6), 1), (.42, nieve(.9, 7, .2), 1))
@suena('shh', 'habito')                                                                                               # Vacío, 0.10: shhh. Y el mundo le hace caso
def _():
    n = N_(.52); u = np.linspace(0, 1, n); x = paso_banda(ruido(n, 4), 2400, 7800)*np.sin(math.pi*u**.6)*.50; y = zum(.95, 900, 70, .9, .7, .7, 5); return PON(1.75, (0, x, 1), (.46, y, 1), (.60, ef.mix(bum(.8, 44, 5)[:N_(1.0)]*.7, grieta(.5, .6, 6)), 1), (.82, aurora(.85, .55, ('E3', 'A#3', 'E4')), 1))
@suena('eclipse', 'rugido')                                                                                           # 0.20: levanta el báculo; a los 0,14 cae la noche
def _(): return PON(2.2, (0, paso_banda(ruido(N_(.3), 6), 500, 2600)*np.linspace(0, 1, N_(.3))**1.5*.5, 1), (.14, ef.mix(bum(1.2, 40, 5)[:N_(1.4)]*.8, timpani(62, .8)[:N_(1.2)]*.5), 1), (.16, aurora(1.95, 1.2, ('A3', 'E4', 'C5', 'G5')), 1), *[(.30 + .22*i, cristal((('A5', 'C6', 'E6', 'G6', 'B6')[i],), .1, .45, 1.0), 1) for i in range(5)], (.26, dice(.86, [(0, 180), (.3, 262), (1, 240)], [(0, 'u'), (.4, 'o'), (1, 'o')], v=.7, sem=6, vib=.02), 1))
@suena('pulgas', 'habito')                                                                                            # 0.02: se rasca; a los 0,17 las presenta
def _(): return PON(1.05, *[(.032*i, ef.mix(tela(.03, 4 + i, (900, 5200)), ef.golpe_seco(300, 200, .012, .8, 3600)*.3), 1) for i in range(5)], (.17, eh(.24, 224, 1.4, .8, 5), 1), *[(.19 + .055*i, resorte(.16), .7) for i in range(9)], (.24, secreto(.60, .45, 7, 900, .045), 1))
@suena('mirada', 'habito')                                                                                            # 0.22: fijo, fijo; a los 0,54 le lloran los ojos
def _(): return PON(1.1, (0, cristal(('E6', 'F6'), .02, .9, .9), 1), (.02, zum(.42, 1600, 1750, .4, .3, .5, 4), 1), (.26, ef.mix(cruje(.34, .9, 5, (360, 820)), hielo(.45, 6, 6, .3)), 1), (.56, queja(.30, 620, .6, 7, .8), 1))
@suena('mal_ojo', 'habito')                                                                                           # 0.18: a los 0,24 pestañea
def _(): return PON(.80, (0, ef.mix(resorte(.35), cristal(('B4', 'F5'), .05, .8, .6)), 1), (.24, ef.golpe_seco(480, 260, .03, .7, 3600)*.55, 1), (.30, eh(.22, 206, 1.2, .5, 5), 1))
@suena('plaga', 'golpe_')                                                                                             # 0.18: abre el abrigo; a los 0,38 le da el escalofrío
def _(): return PON(1.35, (0, tela(.20, 4, (300, 3000))*1.3, 1), *[(.04 + .040*i, resorte(.12), .55 + .3*(i % 3 == 0)) for i in range(16)], (.06, polvo(.80, .9, 6, (300, 2600)), 1), (.38, dice(.42, [(0, 250), (.5, 300), (1, 230)], [(0, 'u'), (.5, 'i'), (1, 'i')], v=.8, sem=6, vib=.06, vib_hz=13), 1))
@suena('ancestral', 'rugido')                                                                                         # 0.24: clava el báculo a los 0,055 y le contestan los abuelos
def _():
    x = dice(1.2, [(0, 120), (.15, 214), (.5, 232), (1, 140)], [(0, 'a'), (.15, 'u'), (.6, 'o'), (1, 'u')], v=.9, sem=6, talla=1.25, vib=.02); return PON(2.1, (.055, ef.mix(tronco(1.0, 130), bum(1.0, 48, 5)[:N_(1.2)]*.7, nieve(1.2, 5, .2)), 1), (.20, x, 1), (.42, paso_banda(x, 260, 2000)*.55, 1), (.62, paso_banda(x, 260, 1600)*.30, 1), (.10, aurora(1.8, .9, ('E3', 'B3', 'E4', 'B4')), 1), (.25, cascabel(10, .12, .45, 7), 1))
@suena('hueso', 'golpe_')                                                                                             # 0.10: ¡ve!; a los 0,24 sus patas ya partieron; a los 0,60 disimula
def _(): return PON(1.05, (0, zum(.20, 300, 1200, .9, .7, .6, 4), 1), (.08, bu(230, .8, 5), 1), (.10, melodia(('E5', 'G5', 'B5'), .05, .6, marimba), 1), *[(.26 + .06*i, nieve(.7, 5 + i, .06), 1) for i in range(5)], (.62, dice(.12, [(0, 200), (1, 170)], [(0, 'u'), (1, 'u')], v=.6, sem=6, sopla=.9), 1), (.78, dice(.14, [(0, 196), (1, 168)], [(0, 'u'), (1, 'm')], v=.5, sem=7, sopla=.7), 1))
@suena('firma', 'golpe_')                                                                                             # Sello de piedra, 0.10: a los 0,10 la patada
def _(): return PON(1.05, (0, zum(.10, 260, 700, .7, .7, .5, 4), 1), (.10, ef.mix(bum(.7, 60, 4)[:N_(.8)]*.7, hielo(1.2, 5, 12, .4), nieve(1.2, 6, .2)), 1), (.14, cristal(('E5', 'B5', 'E6'), .05, .8, .9), 1), (.42, dice(.26, [(0, 176), (.4, 196), (1, 158)], [(0, 'm'), (.4, 'a'), (1, 'a')], v=.6, sem=6), 1))
@suena('guardian', 'habito')                                                                                          # 0.10: el silbido; baja el primer lobo
def _(): return PON(1.55, (0, silba([(0, 1175, 1760, .20), (.22, 1760, 1480, .16)], .8, 4), 1), (.26, aurora(1.2, .9, ('B3', 'F#4', 'B4')), 1), (.34, dice(.52, [(0, 130), (.3, 196), (1, 150)], [(0, 'u'), (.5, 'o'), (1, 'u')], v=.55, sem=6, talla=1.2, aire=.4), 1), (.80, rruu(2, 250, .45, 7, .18), 1))
@suena('aullido', 'rugido')                                                                                           # 0.17
def _(): return PON(1.9, (0, dice(1.05, [(0, 190), (.12, 392), (.45, 440), (.75, 410), (1, 262)], [(0, 'a'), (.12, 'u'), (.6, 'o'), (1, 'u')], ((0, 0), (.06, 1), (.8, .85), (1, 0)), v=1.25, sem=6, vib=.026, vib_hz=5.6), 1), *[(.26 + .16*i, dice(.90, [(0, 170 + 26*i), (.2, 300 + 40*i), (.6, 320 + 34*i), (1, 210 + 20*i)], [(0, 'u'), (.5, 'o'), (1, 'u')], v=.26, sem=8 + i, talla=1.1, aire=.35), 1) for i in range(4)], (.05, aurora(1.7, .8, ('A3', 'E4', 'A4')), 1))
@suena('manada', 'rugido')                                                                                            # 0.17: silba, y llegan de a uno. Uno, dos, tres, cuatro
def _(): return PON(2.1, (0, silba([(0, 1319, 2093, .22), (.25, 2093, 1568, .20)], 1.0, 4), 1), (.10, aurora(1.6, .9, ('E4', 'B4', 'E5')), 1), *[(.30 + .14*i, bu(168 + 22*i, .75, 5 + i, .13), 1) for i in range(4)], *[(.26 + .062*i, nieve(.55, 6 + i, .07), 1) for i in range(14)], (.30, cascabel(12, .09, .7, 5), 1), *[(.89 + .12*i, dice(.09, [(0, 206), (1, 180)], [(0, 'm'), (1, 'm')], v=.4, sem=9 + i), 1) for i in range(4)])
@suena('cuenta', 'habito')                                                                                            # cuenta secretos, 0.44: uno, dos, tres… ¿y el otro?
def _(): return PON(1.65, *[(.17*i, ef.mix(cristal((('E5', 'F#5', 'G#5', 'A5')[i],), .1, .5, .4), dice(.10, [(0, 206), (1, 186)], [(0, 'm'), (1, 'm')], v=.45, sem=4 + i)), 1) for i in range(4)], (1.02, eh(.34, 212, 1.55, .8, 6), 1))
@suena('pilla', 'voz')                                                                                                # 2.44: ¡te pillé!, y a los 0,90 lo reta
def _(): return PON(1.75, (0, bu(236, 1.0, 5), 1), (.06, ef.mix(tela(.10, 4), boton(.7)), 1), (.10, secreto(.40, .6, 7, 700, .05), 1), *[(.92 + .14*i, dice(.11, [(0, 224 + 14*(i % 2)), (1, 186)], [(0, 'e'), (1, 'e')], v=.75, sem=5 + i, ronco=.15), 1) for i in range(5)])
@suena('anota', 'habito')                                                                                             # 0.48: el lápiz, muy contento
def _(): r = np.random.default_rng(5); return PON(1.25, *[(.066*i, paso_banda(ruido(N_(.05), 4 + i), 2400, 7800)*env(N_(.05), .006, .035)*.34, r.uniform(.6, 1)) for i in range(15)], (.10, melodia(('E5', 'G5', 'F#5', 'A5'), .22, .28, flauta), 1))
@suena('llave', 'voz')                                                                                                # 1.72: ¿la llave? A los 0,50 se palpa; a los 1,74 estaba en el cuaderno
def _(): return PON(2.35, (0, eh(.30, 220, 1.5, .8, 5), 1), *[(.52 + .18*i, ef.mix(tela(.07, 4 + i), ef.golpe_seco(240, 140, .02, .7, 2200)*.4), 1) for i in range(7)], (.98, eh(.22, 236, 1.6, .6, 6), 1), (1.74, tin(3136, 7, .5, 4, .7), 1), (1.86, dice(.38, [(0, 232), (.3, 266), (1, 176)], [(0, 'a'), (.5, 'a'), (1, 'm')], v=.75, sem=7), 1))

# ------------------------------------------------------------------ berserker
@suena('hachazo1', 'golpe_')
def _(): return PON(.40, (0, tajo(1.0, 4), 1))
@suena('hachazo2', 'golpe_')
def _(): return PON(.42, (0, tajo(1.0, 6), 1), (.10, polvo(.18, .6, 5), 1))
@suena('frenazo', 'golpe_')                                                                                           # el tercero: las dos juntas, ¡a frenar!
def _(): return PON(.85, (0, ef.mix(tajo(1.2, 5), fierro(.6, 520, 4)), 1), (.05, ef.mix(nieve(1.6, 6, .30), hielo(.8, 6, 8, .26), bum(.4, 66, 4)[:N_(.5)]*.5), 1), (.0, bu(204, .8, 7), 1))
@suena('doble', 'golpe_')                                                                                             # 0.18 y 0.38
def _(): return PON(.75, (0, ef.mix(tajo(1.1, 4), hielo(.5, 5, 5, .16)), 1), (.20, ef.mix(tajo(1.2, 7), hielo(.7, 7, 6, .18), fierro(.35, 560, 5)), 1), (.02, bu(210, .7, 5), 1), (.22, bu(232, .8, 6), 1))
@suena('torbellino', 'golpe_')                                                                                        # 0.14: tres vueltas y se marea a los 0,66
def _(): return PON(1.25, *[(.125*i, zum(.17, 260 + 30*i, 1000 + 70*i, .9, .8, .5, 4 + i), 1) for i in range(5)], (.02, polvo(.70, 1.0, 5), 1), (.02, dice(.60, [(0, 220), (.5, 330), (1, 300)], [(0, 'u'), (.3, 'a'), (1, 'a')], v=.9, sem=6, vib=.05, vib_hz=8), 1), (.70, dice(.40, [(0, 220), (.3, 256), (.6, 190), (1, 214)], [(0, 'o'), (1, 'u')], v=.6, sem=7), 1))
@suena('barrida', 'golpe_')
def _(): return PON(.80, (0, ef.mix(zum(.24, 220, 1100, 1.0, .8, .6, 5), tajo(.8, 6)), 1), (.05, ef.mix(polvo(.55, 1.4, 6), nieve(1.2, 7, .3)), 1), (.02, bu(200, .8, 6, .15), 1))
@suena('voladora', 'golpe_')                                                                                          # 0.18: ¡allá va!; vuelve a los 0,78: clac
def _(): return PON(1.35, (0, bu(226, .8, 5), 1), *[(.055*i, zum(.075, 420, 1200, .75 - .035*i, .7, .5, 4 + i), 1) for i in range(14)], (.78, ef.mix(fierro(.5, 700, 5, .3), ef.golpe_seco(260, 130, .05, .9, 3000)*.6), 1), (.92, ja(230, .7, 6), 1))
@suena('ejecuta', 'rugido')                                                                                           # 0.16: silencio… a los 0,28, abajo
def _(): return PON(1.35, (0, paso_banda(ruido(N_(.24), 5), 600, 3000)*np.linspace(0, 1, N_(.24))**1.3*.5, 1), (.28, ef.mix(tajo(1.4, 5), bum(1.0, 48, 4)*.9, hielo(1.2, 6, 12, .4), fierro(.6, 430, 6)), 1), (.27, dice(.38, [(0, 176), (.2, 262), (1, 140)], [(0, 'a'), (1, 'a')], v=1.0, sem=6, ronco=.6, sopla=.6), 1))
@suena('rabia', 'rugido')                                                                                             # 0.16: tirita; a los 0,28 ¡RAAA!
def _(): return PON(1.7, *[(.04*i, ef.golpe_seco(1800 + 200*(i % 2), 1200, .008, 1.0, 7000)*.35, 1) for i in range(6)], (.28, dice(.86, [(0, 150), (.15, 280), (.6, 250), (1, 150)], [(0, 'u'), (.12, 'a'), (.8, 'a'), (1, 'a')], ((0, 0), (.05, 1), (.75, .9), (1, 0)), v=1.2, sem=7, ronco=.75, sopla=.6), 1), (.28, ef.mix(bum(.9, 50, 5)*.7, grieta(.6, .9, 6)), 1), (.50, polvo(.9, .8, 7, (400, 5000)), 1))
@suena('salta', 'golpe_')                                                                                             # Salto furioso, 0.09: a los 0,36 cae
def _(): return PON(1.35, (0, ef.mix(nieve(1.2, 4), zum(.30, 260, 1100, .8, .7, .6, 5)), 1), (.02, dice(.32, [(0, 230), (.5, 420), (1, 360)], [(0, 'u'), (.3, 'a'), (1, 'a')], v=1.0, sem=5), 1), (.36, ef.mix(bum(1.1, 46, 4), hielo(1.4, 6, 14, .45), grieta(.6, 1.0, 7), fierro(.6, 480, 5)), 1))
@suena('clonc', 'golpe_')                                                                                             # 0.18: con el casco. Le queda sonando
def _(): return PON(1.25, (0, ef.mix(ef.metalico(392, 1.0, (1, 2.02, 2.99, 4.2), 4)*.42, ef.golpe_seco(240, 100, .09, 1.0, 3600)*.9), 1), (.28, dice(.52, [(0, 200), (.3, 236), (.6, 186), (1, 206)], [(0, 'u'), (.5, 'o'), (1, 'u')], v=.6, sem=6), 1))
@suena('pisoton', 'rugido')                                                                                           # 0.18
def _(): return PON(1.15, (0, ef.mix(bum(1.1, 46, 4), pisoton(1.0, 5), hielo(1.2, 6, 12, .4), grieta(.5, 1.0, 7)), 1), (.0, bu(196, .9, 6, .16), 1))
@suena('partida', 'golpe_')                                                                                           # Frenesí, 0.12: las patas solas, cada vez más rápido
def _():
    L = []; t = 0.0; i = 0
    while t < 1.05: L.append((t, nieve(.9, 4 + i, .08), 1)); t += .125 - .070*t; i += 1
    return PON(1.45, *L, (0, cascabel(12, .085, .7, 5), 1), (0, dice(1.0, [(0, 210), (1, 420)], [(0, 'u'), (.3, 'a'), (1, 'i')], ((0, 0), (.1, .7), (.9, 1), (1, 0)), v=.9, sem=6, vib=.05, vib_hz=9), 1))
@suena('grunido', 'rugido')                                                                                           # 0.14
def _(): return PON(1.05, (0, grune(.86, 1.2, 74, 5, 24), 1), (.02, grune(.80, .6, 110, 7, 31), 1), (.10, cruje(.6, .35, 6, (700, 1500)), 1))
@suena('come_nieve', 'habito')                                                                                        # 0.22: ñam; a los 0,45 se sacude; a los 1,02: ¡ah!
def _(): return PON(1.45, (0, nieve(1.0, 4, .16), 1), *[(.18 + .085*i, ef.mix(nieve(.5, 5 + i, .05), glup(.5, 4 + i, 1)), 1) for i in range(3)], (.45, ef.mix(orejas(.40, 12, .9, 5), polvo(.4, .8, 6)), 1), (1.00, suspiro(.36, 1.0, 7, 210), 1), (.98, cristal(('G5', 'C6', 'E6'), .07, .6), 1))
@suena('reto', 'rugido')                                                                                              # 0.20: ¡clang!, a los 0,18 ¡clang!, y a los 0,32: ¡HEEEY!
def _(): return PON(1.55, (0, fierro(1.0, 620, 4), 1), (.18, fierro(1.1, 700, 5), 1), (.32, dice(.66, [(0, 200), (.18, 372), (.7, 350), (1, 230)], [(0, 'e'), (.5, 'e'), (.8, 'i'), (1, 'i')], ((0, 0), (.06, 1), (.8, .9), (1, 0)), v=1.25, sem=6, ronco=.45, sopla=.5), 1), (.36, bum(.7, 56, 5)[:N_(.8)]*.5, 1))
@suena('hierro', 'golpe_')                                                                                            # 0.14: se tapa entero; que nieve
def _(): return PON(1.2, (0, tela(.20, 4, (240, 2200))*1.4, 1), (.05, ef.mix(fierro(.9, 330, 5, .8), ef.golpe_seco(170, 80, .10, .9, 2400)*.6), 1), *[(.12 + .05*i, ef.metalico(900 + 130*i, .3, (1, 1.8, 2.7), 11)*.18, 1) for i in range(6)], (.46, dice(.26, [(0, 150), (1, 138)], [(0, 'm'), (1, 'm')], v=.6, sem=6, ronco=.4), 1), (.64, cascabel(2, .10, .3, 5), 1))
@suena('toro', 'golpe_')                                                                                              # Imparable, 0.20 y 0.40: escarba y resopla; a los 0,50, ¡vamos!
def _(): res = lambda s: paso_banda(ruido(N_(.16), s), 300, 2400)*env(N_(.16), .02, .11)*.6; return PON(1.35, (0, ef.mix(nieve(1.3, 4, .15), res(5)), 1), (.20, ef.mix(nieve(1.3, 6, .15), res(7)), 1), (.50, dice(.48, [(0, 200), (.25, 340), (1, 250)], [(0, 'u'), (.2, 'a'), (1, 'a')], v=1.1, sem=6, ronco=.4), 1), (.49, ef.mix(bum(.6, 58, 4)[:N_(.7)]*.6, cascabel(6, .08, .7, 5)), 1))
@suena('su_cola', 'voz')                                                                                              # 0.28: ¡algo lo sigue! 0,62 a la siga; a los 1,45 se marea; a los 2,30: ah, eres tú
def _(): return PON(3.2, (0, eh(.24, 236, 1.6, .9, 4), 1), *[(.40 + .13*i, nieve(.6, 4 + i, .08), 1) for i in range(8)], (.44, rruu(4, 250, .8, 6, .22), 1), (1.45, dice(.60, [(0, 210), (.3, 250), (.6, 186), (1, 204)], [(0, 'o'), (1, 'u')], v=.6, sem=7), 1), (2.32, dice(.46, [(0, 226), (.4, 262), (1, 200)], [(0, 'a'), (.4, 'u'), (1, 'u')], v=.7, sem=8), 1), (2.40, cascabel(5, .11, .4, 6), 1))
@suena('lame', 'habito')                                                                                              # 1.16: se le pegó; tira a los 0,50 · 0,86 · 1,22; ¡PLOP! a los 1,30
def _(): return PON(2.25, (0, ef.mix(hielo(.4, 4, 4, .10), eh(.26, 300, 1.2, .6, 4)), 1), *[(.42 + .36*i, ef.mix(goma(.6, (420, 760), .14, 4 + i), dice(.18, [(0, 262), (1, 330)], [(0, 'e'), (1, 'a')], v=.7, sem=5 + i, talla=.8), cruje(.12, .5, 6 + i, (500, 900))), 1) for i in range(3)], (1.32, ef.mix(ef.golpe_seco(420, 900, .05, .5, 4600)*.9, resorte(.8)), 1), (1.44, dice(.30, [(0, 240), (.3, 300), (1, 210)], [(0, 'e'), (1, 'u')], v=.8, sem=9), 1), (1.86, dice(.22, [(0, 180), (1, 166)], [(0, 'm'), (1, 'm')], v=.5, sem=10), 1))

if __name__ == '__main__': S.FUERTE.update(voz=-28.0, habito=-34.0, golpe_=-28.0, esfuerzo=-31.5, rugido=-23.5); S.guarda(J, [n if n.startswith('hs_') else 'hs_' + n for n in sys.argv[1:]] or None)
