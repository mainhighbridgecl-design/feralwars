"""La voz y los ruidos del Labrador jugable: juego/audio/efectos/lb_*.ogg y su volumen en indice.json.

    python3 herramientas/labrador_luna_sonidos.py [nombre ...]

Los pone juego3d/jugador/personaje_vivo.gd (PROPIO) en el segundo exacto de cada gesto: acá cada sonido empieza en ese segundo. Tiene la voz más grave de todos los perros, redonda y
lenta, como de alguien que habla con la boca llena, porque casi siempre la tiene. Lo que más se le oye no es la voz: es la panza que cruje, la lengua que se relame, el ñam y el eructo.
Su magia suena a loza de la abuela, a cuchara contra la olla y a una luna de vidrio que se quiebra de a pedazos. Van bajitos, porque los oye quien juega todo el rato.
De los sonidos del Golden, que se cargan en una copia privada, se usan los que sirven para cualquiera (el bastón, el agua, las raíces).
"""
import math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.join(AQUI, 'audio')]
from labrador_luna_copias import copia
import efectos as ef
from sinte import SR, ruido, paso_bajo, paso_alto, paso_banda, frec, nota, marimba, flauta, campana, pizz, coro
E = copia('golden_retriever_sonidos'); S, habla, N_, env, tin, tela, zum, resorte, suma, glup, bum, pisoton, traga, grune, aulla = (getattr(E, n) for n in ('S', 'habla', 'N_', 'env', 'tin', 'tela', 'zum', 'resorte', 'suma', 'glup', 'bum', 'pisoton', 'traga', 'grune', 'aulla'))
cruje, plaf, melodia, orejas, jadeo, huele, gemido, toc, cola = E.cruje, E.plaf, E.melodia, E.orejas, E.jadeo, E.huele, E.gemido, E.toc, E.cola
TAU = 2*math.pi; TALLA = 1.16; PON = lambda seg, *c: S.corto(seg, *c); J = {}
def suena(n, que): return lambda f: J.__setitem__('lb_' + n, (f, que))
# ------------------------------------------------------------------ su voz
def dice(seg, f, vs, amp=((0, 0), (.06, 1), (.72, .85), (1, 0)), v=1.0, sem=1, **k): return habla(seg, f, vs, amp, v=v*1.25, sem=sem, **{**dict(ronco=.20, aire=.14, talla=TALLA), **k})
def guof(f=122, v=1.0, sem=3, seg=.20): return dice(seg, [(0, f*1.05), (.25, f*1.55), (1, f*.78)], [(0, 'u'), (.35, 'o'), (.7, 'o'), (1, 'u')], ((0, 0), (.05, 1), (.6, .7), (1, 0)), v=v, sem=sem, sopla=.8, ronco=.42)      # su ladrido: más «guof» que «guau»
def mmm(seg=.5, f=(118, 150, 112), v=1.0, sem=5): return dice(seg, [(0, f[0]), (.45, f[1]), (1, f[2])], [(0, 'm'), (1, 'm')], ((0, 0), (.15, 1), (.7, .8), (1, 0)), v=v*.62, sem=sem, ronco=.10, vib=.015, vib_hz=5.5)      # qué rico
def ah(seg=.34, f=142, v=1.0, sem=4, baja=.72): return dice(seg, [(0, f*1.15), (.3, f*1.2), (1, f*baja)], [(0, 'a'), (.7, 'a'), (1, 'o')], ((0, 0), (.08, 1), (1, 0)), v=v*.85, sem=sem, aire=.45)
def eh(f=150, v=1.0, sem=4, seg=.26, sube=1.5): return dice(seg, [(0, f*.94), (.45, f), (1, f*sube)], [(0, 'm'), (.35, 'e'), (1, 'e')], ((0, 0), (.12, .9), (.8, .75), (1, 0)), v=v*.85, sem=sem, aire=.2)
def jo(f=132, v=1.0, sem=1, seg=.15): return dice(seg, [(0, f), (.3, f*1.34), (1, f*.80)], [(0, 'o'), (1, 'o')], sopla=1.0, v=v, sem=sem, ronco=.30)      # se ríe con la panza: jo, jo
def llora(seg=.5, f=430, v=1.0, sem=5, baja=.74): return gemido(seg, f, v, sem, baja)
# ------------------------------------------------------------------ lo que hace con la boca y la panza
def lame(v=1.0, sem=3, seg=.15): n = N_(seg); u = np.linspace(0, 1, n); return ef.mix(paso_banda(ruido(n, sem), 700, 3600)*np.sin(math.pi*u**.55)*.42, glup(.5, sem, 1)[:n] if len(glup(.5, sem, 1)) > n else glup(.5, sem, 1))*v      # slurp
def nam(v=1.0, sem=3): return ef.mix(ef.golpe_seco(240, 110, .05, 1.0, 2600)*.55, dice(.15, [(0, 150), (.4, 172), (1, 116)], [(0, 'a'), (.45, 'a'), (.8, 'm'), (1, 'm')], v=.9, sem=sem, sopla=.5), paso_banda(ruido(N_(.06), sem), 900, 4200)*env(N_(.06), .003, .05)*.4)*v
def masca(k=4, v=1.0, sem=4, cada=.15): return suma(*[(i*cada, ef.mix(paso_banda(ruido(N_(.07), sem + i), 500, 3000)*env(N_(.07), .008, .05)*.45, cruje(.07, .6, sem + i, (420, 1100))), 1 - .12*i) for i in range(k)])*v      # crunch, crunch
def tripa(seg=.8, v=1.0, sem=5, f=62):
    """La panza vacía: un trueno chico que se da vuelta adentro."""
    n = N_(seg); u = np.linspace(0, 1, n); r = np.random.default_rng(sem); q = f*(1 + .55*np.sin(TAU*(1.3*u + .2)) + .25*np.sin(TAU*4.1*u)); w = .5 + .5*np.sin(TAU*np.cumsum(9 + 7*np.sin(TAU*2.2*u))/SR); x = np.sin(TAU*np.cumsum(q)/SR)*.6 + paso_banda(ruido(n, sem), 90, 420)*1.3
    return ef.mix(x*(.25 + .75*w)*np.sin(math.pi*u**.7)*.62, suma(*[(r.uniform(.05, seg*.85), glup(r.uniform(.3, .7), sem + i, 1), 1) for i in range(4)])*.5)*v
def eructo(seg=.55, v=1.0, sem=5, f=74): n = N_(seg); u = np.linspace(0, 1, n); q = f*(1.05 + .5*np.sin(math.pi*u) - .35*u); g = 2*((np.cumsum(q)/SR) % 1) - 1; return ef.mix(paso_banda(g*(.55 + .45*np.sign(np.sin(TAU*np.cumsum(24 + 20*u)/SR))), 160, 1500)*np.minimum(1, u*seg/.03)*(1 - u)**.5*.85, dice(seg*.9, [(0, f*1.5), (.5, f*2.1), (1, f*1.3)], [(0, 'u'), (.3, 'o'), (.8, 'a'), (1, 'a')], v=.55, sem=sem, ronco=.9))*v      # brrrp
def chasca(v=1.0, sem=4): return ef.mix(ef.golpe_seco(820, 260, .05, 1.2, 6800)*.75, ef.golpe_seco(180, 70, .10, .9, 2400)*.55, paso_banda(ruido(N_(.05), sem), 1800, 7000)*env(N_(.05), .001, .04)*.5)*v      # ¡chac! los dientes que se cierran
# ------------------------------------------------------------------ su magia: loza, cuchara y luna
def luna(ns=('E5', 'B5', 'F#6'), cada=.06, v=1.0, dur=.9): return suma(*[(i*cada, ef.mix(campana(frec(nota(n)), dur)*.24, marimba(frec(nota(n))*.5, dur*.5)*.20, ef.metalico(frec(nota(n))*2.02, dur*.4, (1, 2.3), 8)*.04), 1) for i, n in enumerate(ns)])*v
def quiebra(v=1.0, sem=5, k=7, seg=.28): r = np.random.default_rng(sem); return ef.mix(ef.golpe_seco(620, 260, .05, 1.0, 5600)*.45, suma(*[(seg*(i/k)**1.4 + r.uniform(0, .015), ef.metalico(r.uniform(1300, 3300), .18, (1, 1.52, 2.6), 16), r.uniform(.06, .16)) for i in range(k)]))*v      # un pedazo de luna que se parte, como un plato
def noche(seg=1.0, v=1.0, sem=5, f=(90, 520)): n = N_(seg); u = np.linspace(0, 1, n); return ef.mix(paso_banda(ruido(n, sem), *f)*np.sin(math.pi*u**.6)*.9, suma(*[(0, coro(frec(nota(q)), seg, .6, vocal='u')*.26, 1) for q in ('E3', 'B3')]))*v      # lo oscuro: un soplo grave y voces muy abajo
def cuchara(v=1.0, f=880, sem=3): return ef.mix(ef.metalico(f, .5, (1, 2.4, 3.9, 5.7), 9)*.30, ef.golpe_seco(520, 240, .03, .8, 5200)*.35)*v      # clin: la olla
def campanazo(v=1.0, f=392): return ef.mix(campana(f, 1.3)*.5, ef.metalico(f*2.01, .9, (1, 1.5, 2.1, 2.9), 5)*.14, ef.golpe_seco(900, 420, .03, .9, 6000)*.3)*v
def perrito(v=1.0, sem=4, f=420): return dice(.13, [(0, f), (.3, f*1.35), (1, f*.85)], [(0, 'u'), (.4, 'a'), (1, 'u')], v=v*.6, sem=sem, talla=.62, aire=.4, ronco=.05)      # el cachorro que no existe
def aspira(seg=.6, v=1.0, sem=4): return ef.soplido(seg, 300, 1500, .9, .85, sem)*v

# ------------------------------------------------------------------ emociones
@suena('hola', 'voz')
def _(): return PON(1.55, (0, guof(122, .95, 3), 1), (.27, guof(134, 1.0, 6), 1), (.56, jadeo(3, .18, .5), 1), (1.10, lame(.9, 4), 1))
@suena('risa', 'voz')
def _(): return PON(2.1, *[(.02 + .175*i, jo(132*(1.12, 1.05, 1.1, 1.0, 1.06, .96, .9)[i], (.85, 1, .95, 1, .9, .8, .7)[i], 3 + i), 1) for i in range(7)], (1.30, ah(.24, 150, .7, 5), 1), (1.52, lame(.8, 6), 1))
@suena('enojo', 'voz')
def _(): return PON(2.1, (0, grune(.70, 1.0, 58, 4, 24), 1), (.74, guof(112, .8, 4), 1), (1.10, tripa(.62, .9, 6), 1), (1.70, eh(138, .6, 6), 1))
@suena('triste', 'voz')                                                                                               # la olla vacía: suena a los 1,0 al darla vuelta; a los 1,9 el suspiro
def _(): return PON(2.9, (0, llora(.55, 430, .9, 5, .66), 1), (.92, cuchara(.7, 620), 1), (1.16, cuchara(.5, 560, 5), 1), (1.34, tripa(.5, .7, 7), 1), (1.92, dice(.66, [(0, 168), (1, 104)], [(0, 'a'), (1, 'u')], v=.6, sem=6, aire=.6), 1))
@suena('susto', 'voz')
def _(): return PON(1.45, (0, guof(168, .9, 5, .15), 1), (.16, orejas(.26, 10, .6, 3), 1), (.70, ah(.30, 150, .7, 5), 1), (1.05, lame(.8, 4), 1))
@suena('carino', 'voz')
def _(): return PON(2.2, (0, mmm(.66, (104, 138, 100), 1.0, 5), 1), (.80, llora(.28, 560, .45, 6, .95), 1), (1.12, mmm(.5, (110, 132, 98), .9, 8), 1), (1.74, lame(1.0, 5), 1), (1.92, lame(.8, 7), 1))
@suena('orgullo', 'voz')                                                                                              # 0.72 y 0.98: dos palmadas en la panza
def _(): return PON(1.75, (0, ef.mix(bum(.55, 84, 3)[:N_(.3)]*.8, tela(.08, 4)*.6), 1), (.26, ef.mix(bum(.62, 92, 5)[:N_(.3)]*.8, tela(.08, 6)*.6), 1), (.62, dice(.50, [(0, 118), (.4, 156), (1, 126)], [(0, 'o'), (.6, 'o'), (1, 'm')], v=.9, sem=5), 1), (1.14, lame(1.0, 4), 1))
@suena('victoria', 'voz')
def _(): return PON(2.1, (0, guof(128, 1.0, 3), 1), (.24, guof(142, 1.05, 6), 1), (.50, aulla(.60, .7, 196, 7), 1), (1.02, lame(1.0, 5), 1), (1.20, lame(.8, 7), 1), (1.42, mmm(.5, (116, 152, 110), 1.0, 6), 1))
@suena('baile', 'voz')                                                                                                # un compás de 1,92: bombo de panza, marimba y mmm
def _(): return PON(1.92, *[(i*.48, ef.mix(bum(.45, 78, 3 + i)[:N_(.26)]*.8, tela(.05, 4 + i)*.5), 1) for i in range(4)], *[(t, marimba(frec(nota(n)), .30)*.34, 1) for t, n in ((0, 'A3'), (.24, 'C4'), (.36, 'E4'), (.60, 'D4'), (.84, 'C4'), (.96, 'A3'), (1.20, 'G4'), (1.32, 'E4'), (1.56, 'D4'), (1.74, 'E4'))], (.24, jo(140, .45, 4, .11), 1), (1.20, jo(150, .45, 6, .11), 1))
# ------------------------------------------------------------------ cuando lo dejan solo
@suena('lame', 'habito')
def _(): return PON(.30, (0, lame(1.0, 4, .18), 1))
@suena('tripa', 'habito')
def _(): return PON(.95, (0, tripa(.80, 1.0, 5), 1))
@suena('huele', 'habito')
def _(): return PON(.60, (0, huele(1.0, 3, 4), 1))
@suena('rastro', 'habito')                                                                                            # Olfatea, 0.35: sigue el rastro; a los 3,02, ¡achís!
def _(): return PON(3.25, *[(.0 + .47*i, huele(.8 + .08*i, 3 + i, 3), 1) for i in range(4)], (1.66, eh(150, .7, 4), 1), (2.24, dice(.32, [(0, 150), (1, 236)], [(0, 'a'), (1, 'a')], v=.6, sem=5, aire=.7), 1), (2.66, ef.mix(dice(.17, [(0, 260), (.3, 320), (1, 130)], [(0, 'i'), (1, 'o')], v=1.1, sem=6, sopla=1.4, ronco=.4), paso_banda(ruido(N_(.26), 6), 1800, 7600)*env(N_(.26), .004, .20)*.7), 1), (2.96, lame(.6, 5), 1))
@suena('cava', 'habito')                                                                                              # Cava, 1.22: cuatro paladas, el hueso a los 2,30, y lo tapa desde los 3,80
def _(): tie = lambda s, v=1.0: paso_banda(ruido(N_(.15), s), 260, 2600)*env(N_(.15), .012, .12)*.7*v; return PON(3.6, *[(.24*i, tie(4 + i), 1) for i in range(4)], (1.06, mmm(.30, (120, 168, 150), .9, 5), 1), (1.48, huele(.9, 4, 4), 1), *[(2.58 + .17*i, ef.mix(pisoton(.28, 4 + i), tie(6 + i, .5)), 1) for i in range(5)], (3.44, lame(.7, 5), 1))
@suena('comparte', 'habito')                                                                                          # Comparte, 0.45: la luna; 1,50 el perrito; 4,15 la mitad; 4,62 mastica
def _(): return PON(5.3, (0, luna(('E5', 'B5'), .07, .6), 1), (.18, lame(.9, 4), 1), (1.05, perrito(.9, 4), 1), (1.34, eh(140, .7, 5), 1), (1.72, llora(.34, 620, .35, 5, .95), 1), (2.20, dice(.5, [(0, 148), (1, 104)], [(0, 'm'), (.3, 'a'), (1, 'u')], v=.5, sem=6, aire=.6), 1), (3.68, quiebra(.55, 5, 5, .14), 1), (3.86, perrito(1.0, 6, 470), 1), (4.02, perrito(1.0, 8, 500), 1), (4.18, masca(6, .9, 4, .15), 1), (5.02, mmm(.24, (118, 150, 126), .7, 6), 1))
@suena('pide', 'habito')                                                                                              # Pide, 0.35
def _(): return PON(2.9, (0, llora(.40, 520, .8, 5, .92), 1), (.52, cola(2.0, 5.2, .45, 4), 1), (.95, tripa(.55, .7, 6), 1), (1.50, lame(.9, 4), 1), (1.78, llora(.55, 560, .9, 8, .84), 1))
@suena('sacude', 'habito')
def _(): return PON(1.5, (0, orejas(1.15, 8.2, 1.15, 3), 1), (.05, paso_banda(ruido(N_(1.0), 4), 900, 4600)*np.sin(math.pi*np.linspace(0, 1, N_(1.0)))*.22, 1), (1.18, ah(.24, 130, .5, 5), 1))
@suena('bostezo', 'habito')
def _(): return PON(1.75, (0, dice(.98, [(0, 112), (.35, 164), (.7, 150), (1, 112)], [(0, 'a'), (.6, 'a'), (1, 'o')], ((0, 0), (.3, .9), (.8, .8), (1, 0)), v=.85, sem=5, aire=.5), 1), (1.02, lame(.8, 4), 1), (1.24, mmm(.4, (106, 118, 92), .6, 6), 1))
@suena('sienta', 'habito')
def _(): return PON(.70, (0, ef.mix(pisoton(.75, 3), tela(.22, 4, (260, 2200))*1.1), 1), (.16, ah(.24, 118, .55, 4), 1))
@suena('sueno', 'habito')                                                                                             # ronca, y sueña que come
def _(): return PON(1.95, (0, dice(.62, [(0, 64), (.6, 74), (1, 60)], [(0, 'o'), (1, 'o')], ((0, 0), (.3, .9), (.8, .8), (1, 0)), v=.6, sem=5, ronco=1.0, aire=.5), 1), (.84, dice(.50, [(0, 120), (1, 84)], [(0, 'u'), (1, 'u')], v=.30, sem=6, aire=.9), 1), (1.44, masca(2, .4, 5, .18), 1))
@suena('despierta', 'habito')
def _(): return PON(.95, (0, eh(146, .9, 4), 1), (.36, huele(.8, 4, 3), 1), (.74, lame(.8, 5), 1))
@suena('investiga', 'habito')                                                                                         # Investiga, 0.40
def _(): return PON(3.1, (0, ef.metalico(2100, .12, (1, 1.6), 24)*.12, 1), (.20, huele(.9, 3, 3), 1), (.84, eh(144, .7, 4), 1), (1.30, mmm(.36, (112, 128, 150), .8, 5), 1), (2.02, nam(.9, 4), 1), (2.20, masca(3, .8, 5), 1), (2.76, mmm(.30, (118, 150, 120), .8, 6), 1))
# ------------------------------------------------------------------ pelea
@suena('esfuerzo1', 'esfuerzo')
def _(): return PON(.24, (0, guof(132, 1.0, 4, .16), 1))
@suena('esfuerzo2', 'esfuerzo')
def _(): return PON(.36, (0, guof(112, 1.1, 5, .26), 1))
@suena('martillo', 'golpe_')                                                                                          # Ataque1, 0.24
def _(): return PON(.60, (0, zum(.12, 260, 900, .9, .8, .6, 3), 1), (.08, ef.mix(bum(.8, 60, 4)[:N_(.4)]*.8, quiebra(.5, 5, 5, .16)), 1))
@suena('barrigazo', 'golpe_')                                                                                         # Ataque2, 0.24: ¡pom!
def _(): return PON(.60, (0, zum(.10, 200, 620, .8, .7, .6, 4), 1), (.08, ef.mix(bum(1.0, 74, 3)[:N_(.42)]*.9, tela(.12, 5, (240, 1800))*.8, resorte(.25)), 1))
@suena('muerde', 'golpe_')                                                                                            # Ataque3, 0.20: gruñe, ¡chac! a los 0,32 y mastica
def _(): return PON(.80, (0, grune(.14, .9, 84, 5, 30), 1), (.12, chasca(1.3, 4), 1), (.13, guof(120, .5, 5, .12), 1), (.28, masca(3, .8, 5, .13), 1))
@suena('duele', 'voz')
def _(): return PON(.48, (0, guof(176, .8, 4, .14), 1), (.15, llora(.26, 470, .8, 6, .70), 1))
@suena('mareo', 'voz')
def _(): return PON(.95, (0, dice(.74, [(0, 124), (.25, 158), (.5, 118), (.75, 150), (1, 104)], [(0, 'u'), (.4, 'o'), (1, 'u')], v=.6, sem=5), 1))
@suena('cae', 'voz')
def _(): return PON(1.35, (0, guof(118, .7, 5), 1), (.24, ef.mix(bum(.7, 58, 4)[:N_(.5)]*.6, pisoton(1.0, 6), tela(.24, 6, (260, 2200))*1.1), 1), (.55, tripa(.62, .8, 6), 1))
@suena('levanta', 'voz')
def _(): return PON(1.25, (0, dice(.40, [(0, 100), (.5, 128), (1, 92)], [(0, 'u'), (1, 'm')], v=.9, sem=5, ronco=.45), 1), (.58, orejas(.38, 9, .8, 4), 1), (1.02, lame(.7, 4), 1))
@suena('uf', 'voz')
def _(): return PON(.55, (0, ah(.44, 122, .9, 5, .66), 1))
# ------------------------------------------------------------------ Brujo
@suena('conjura', 'golpe_')                                                                                           # mientras carga, 1,2 s: mastica migas y la luna zumba
def _(): return PON(1.55, (0, noche(1.4, .55, 5), 1), (.05, masca(6, .6, 4, .19), 1), (.0, luna(('E5', 'F#5', 'B5', 'C#6'), .28, .5, 1.0), 1))
@suena('orbe', 'golpe_')                                                                                              # 0.14: el eructo
def _(): return PON(1.05, (0, eructo(.50, 1.1, 5), 1), (.05, noche(.6, .8, 6), 1), (.70, ah(.20, 150, .4, 4), 1))
@suena('garras', 'golpe_')                                                                                            # 0.06
def _(): tie = lambda s: paso_banda(ruido(N_(.10), s), 260, 2600)*env(N_(.10), .008, .08)*.8; return PON(1.25, (0, tie(4), 1), (.10, tie(5), 1), (.20, tie(6), 1), *[(.26 + .07*i, ef.mix(cruje(.16, .9, 6 + i, (120, 420)), pisoton(.5, 4 + i), chasca(.35, 5 + i)), 1) for i in range(5)], (.24, grune(.7, .8, 54, 6, 20), 1))
@suena('rayo', 'golpe_')                                                                                              # 0.16
def _(): return PON(1.15, (0, aspira(.14, .6, 4), 1), (.03, ef.mix(zum(.62, 1400, 260, 1.0, .9, .3, 5), suma(*[(0, coro(frec(nota(q)), .62, .5, vocal='a')*.34, 1) for q in ('E4', 'B4', 'E5')])), 1), (.03, dice(.56, [(0, 150), (.3, 178), (1, 120)], [(0, 'a'), (1, 'a')], v=.9, sem=5), 1), (.66, quiebra(.5, 6, 6, .3), 1))
@suena('vacio', 'golpe_')                                                                                             # 0.10: aspira
def _(): return PON(1.55, (0, aspira(1.05, 1.1, 4), 1), (.05, noche(1.1, .8, 6), 1), (1.06, chasca(.9, 5), 1), (1.18, traga(.12, .8, 3), 1), (1.36, eructo(.16, .35, 6, 96), 1))
@suena('eclipse', 'rugido')                                                                                           # 0.20: se la come
def _(): return PON(2.1, (0, chasca(1.3, 5), 1), (.02, quiebra(1.0, 6, 11, .4), 1), (.05, noche(1.9, 1.3, 7, (60, 380)), 1), (.40, masca(5, 1.0, 5, .18), 1), (1.42, mmm(.5, (110, 146, 104), 1.0, 6), 1))
@suena('pulgas', 'golpe_')                                                                                            # 0.02: se sacude
def _(): return PON(.95, (0, orejas(.58, 12, 1.2, 3), 1), *[(.16 + .06*i, ef.mix(resorte(.16), pizz(frec(nota(('E6', 'G6', 'B6', 'D7', 'A6', 'C7')[i])), .10)*.3), 1) for i in range(6)], (.66, jo(150, .5, 5, .11), 1))
@suena('mirada', 'golpe_')                                                                                            # 0.10: uuuh
def _(): return PON(1.25, (0, llora(.52, 560, 1.0, 5, 1.12), 1), (.10, luna(('B5', 'E6', 'G#6'), .09, .8), 1), (.48, ef.mix(cruje(.30, 1.1, 6, (160, 620)), pisoton(.6, 5), ef.golpe_seco(340, 180, .06, .8, 3600)*.6), 1))
@suena('mal_ojo', 'golpe_')                                                                                           # 0.14
def _(): return PON(1.05, (0, ef.mix(zum(.22, 320, 1250, .7, .6, .5, 4), noche(.8, .6, 5)), 1), (.24, suma(*[(0, coro(frec(nota(q)), .55, .5, vocal='u')*.26, 1) for q in ('F4', 'B4')]), 1), (.56, glup(.9, 5, 1), 1), (.70, jo(112, .5, 5), 1))
@suena('plaga', 'golpe_')                                                                                             # 0.16: la olla va; se vuelca a los 0,40
def _(): return PON(1.55, (0, guof(132, .7, 4), 1), (.02, zum(.26, 300, 760, .7, .7, .6, 4), 1), (.26, ef.mix(cuchara(1.0, 480), ef.golpe_seco(240, 100, .08, 1.0, 3400)*.7, plaf(1.0, 5)), 1), *[(.44 + .09*i, glup(.9 - .05*i, 4 + i, 1), 1) for i in range(9)], (.48, ef.burbujas(.9, 14, 240, 900, 6)*.5, 1))
@suena('ancestral', 'rugido')                                                                                         # 0.20: arranca la hoja y se la come
def _(): pa = paso_banda(ruido(N_(.22), 4), 1500, 7200)*env(N_(.22), .02, .16)*.7; return PON(1.95, (0, pa, 1), (.16, masca(3, .8, 5, .12), 1), (.50, ef.mix(bum(1.0, 46, 5), noche(1.3, 1.2, 6, (60, 420))), 1), (.50, suma(*[(0, coro(frec(nota(q)), 1.1, .7, vocal='o')*.34, 1) for q in ('E3', 'A#3', 'E4')]), 1), (1.42, dice(.10, [(0, 190), (1, 290)], [(0, 'i'), (1, 'i')], v=.6, sem=6, sopla=.9), 1))
@suena('hueso', 'golpe_')                                                                                             # 0.12
def _(): return PON(.95, (0, guof(140, .7, 4, .15), 1), *[(.05*i, zum(.07, 420, 1100, .6 - .05*i, .7, .5, 4 + i), 1) for i in range(6)], (.18, perrito(1.0, 5, 460), 1), (.34, perrito(1.0, 7, 500), 1), (.52, llora(.30, 480, .6, 6, .80), 1))
@suena('sello', 'rugido')                                                                                             # 0.18: cae sentado
def _(): return PON(1.35, (0, ef.mix(bum(1.2, 44, 4), pisoton(1.2, 5), cruje(.45, 1.0, 7, (110, 360))), 1), (.05, luna(('E4', 'B4', 'E5'), .03, .8), 1), *[(.06 + .035*i, ef.golpe_seco(420 + 60*i, 220, .04, .8, 3600)*.35, 1) for i in range(8)], (.70, ah(.34, 168, .7, 5, .60), 1))
@suena('guardian', 'golpe_')                                                                                          # 0.14: crac, toma
def _(): return PON(1.55, (0, quiebra(.9, 5, 7, .2), 1), (.18, luna(('B4', 'E5', 'G#5', 'B5'), .09, .9), 1), (.34, perrito(1.0, 4, 440), 1), (.52, perrito(1.0, 6, 480), 1), (.80, mmm(.42, (116, 148, 120), .8, 5), 1))
@suena('aullido', 'rugido')                                                                                           # 0.14
def _(): return PON(1.95, (0, aulla(1.15, 1.2, 168, 6), 1), (.30, noche(1.3, .8, 6), 1), (1.20, tripa(.66, 1.3, 7, 70), 1))
@suena('manada', 'rugido')                                                                                            # 0.18: ¡a comer!
def _(): return PON(2.1, *[(.24*i, campanazo(1.0 - .12*i), 1) for i in range(4)], (.10, guof(138, .8, 4), 1), *[(.62 + .13*i, perrito(1.0, 4 + i, 400 + 45*(i % 4)), 1) for i in range(7)])
# ------------------------------------------------------------------ Chamán y Rastreador: lo que le agrega a los del Golden
@suena('reza', 'voz')
def _(): return PON(.95, (0, mmm(.52, (106, 138, 120), 1.0, 5), 1), (.54, masca(2, .7, 5, .16), 1))
@suena('raspa', 'golpe_')                                                                                             # el pescado que se comió
def _(): return PON(.80, (0, E.agua(.40, .8, 5), 1), (.05, suma(*[(.045*i, ef.golpe_seco(1500 + 180*i, 800, .018, .8, 6200)*.4, 1) for i in range(5)]), 1), (.24, chasca(.9, 6), 1))
@suena('huesote', 'rugido')                                                                                           # 0.36: cae a los 0,60
def _(): return PON(1.45, (0, zum(.24, 900, 180, .8, .9, .8, 4), 1), (.24, ef.mix(bum(1.3, 42, 4), marimba(110, .5)*.7, ef.golpe_seco(300, 130, .12, .9, 3000)*.8, pisoton(1.2, 6)), 1), (.30, cruje(.5, .9, 8, (140, 520)), 1), (.90, lame(.7, 5), 1))
@suena('carga', 'golpe_')                                                                                             # mete galletas por la trompeta: crunch, clac
def _(): return PON(.42, (0, masca(1, 1.1, 5), 1), (.11, ef.mix(ef.golpe_seco(520, 260, .035, 1.2, 5200)*.55, ef.metalico(1250, .10, (1, 1.7, 2.6), 22)*.14), 1))
@suena('probo', 'voz')                                                                                                # después de disparar, se come una
def _(): return PON(.70, (0, nam(.9, 4), 1), (.17, masca(3, .7, 5, .13), 1))
@suena('quieto', 'voz')                                                                                               # apunta sin respirar; se le oye la panza
def _(): return PON(.95, (0, dice(.22, [(0, 120), (1, 112)], [(0, 'm'), (1, 'm')], v=.4, sem=5), 1), (.30, tripa(.55, .9, 6), 1))
@suena('pica', 'voz')                                                                                                 # las de ají: ¡uuh!
def _(): return PON(.95, (0, dice(.34, [(0, 130), (.5, 236), (1, 210)], [(0, 'u'), (.5, 'a'), (1, 'a')], v=.9, sem=5, aire=.4), 1), (.40, jadeo(4, .12, .9, 5), 1))
@suena('busca', 'voz')
def _(): return PON(.70, (0, huele(.9, 3, 3), 1), (.36, guof(140, .7, 4, .15), 1))

if __name__ == '__main__': S.FUERTE.update(voz=-28.0, habito=-34.0, golpe_=-28.0, esfuerzo=-31.5, rugido=-23.5); S.guarda(J, [n if n.startswith('lb_') else 'lb_' + n for n in sys.argv[1:]] or None)
