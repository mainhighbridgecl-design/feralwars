"""Sonido de los videos del Armadillo caballero: latas, bisagras y remaches, la visera que siempre hace ¡CLANC!, la lanza de madera, la bola de hierro que rueda, la colonia que trota,
la voz de Don Rodela (barítono de teatro; con la visera cerrada suena adentro de un balde), la de Miga (plana y corta: nunca se emociona... casi nunca) y música propia de torneo:
fanfarria de trompetas, una danza de laúd y pandero, el galope de la carga, un fagot para las tonteras, una nana, y el tema de la fanfarria tocado muy lento para el final.
El gato se queja con sus propios sonidos del juego.

Lo usa armadillo_video.py junta. Escuchar una escena sola: python3 herramientas/armadillo_sonido.py Lanzazo salida.wav
Medir si cada golpe se oye en un teléfono: python3 herramientas/armadillo_sonido.py ataques pista.wav; python3 herramientas/armadillo_sonido.py mide ataques pista.wav
"""
import functools
from caracol_sonido import *
from comando_sonido import papel, corneta
from zorrillo_sonido import tierra
from sinte import bombo, caja, platillo_cerrado, platillo_abierto, pandero, timbal, timpani, clarinete, metal, chip, coro
from pulga_sonido import palmada, lona, boing_, capa_, giro_, patas_, zeta_, loros, tribuna, desinfla, pasito, punteo
import armadillo_ataques as K
G = K.GOLPES
CM.FON.update(g=(240, 1650, 2300, .36, .0, 3000, 3000), k=(300, 1700, 2400, .0, .55, 1900, 1700))

# ------------------------------------------------------------------------------ Don Rodela: barítono, redondo, como si siempre hubiera público en las gradas
def adentro(x, k=1.0):
    """Con la visera cerrada: la voz rebota adentro del yelmo."""
    x = np.asarray(x, float); y = paso_banda(x, 320, 2300)*1.25; n = len(y) + int(.12*SR); z = np.zeros(n); z[:len(y)] = y
    for d, g in ((.0042, .55), (.0091, -.42), (.0147, .33), (.0231, -.24), (.0360, .16)): i = int(d*SR); z[i:i + len(y)] += y*g*k
    return pico(z)
def don(tx, k=1.0, ronco=.24, gar=.84, visera=False): x = CM.habla([(f, s, a*k, b*k) for f, s, a, b in tx], gar, ronco, .22); x = pico(x + .75*paso_banda(x, 800, 3400)); return adentro(x) if visera else x          # un barítono no se oye en un teléfono si no se le suben los agudos
def alto_ahi(v=False): return don([('a', .13, 150, 172), ('l', .06, 172, 172), ('t', .04, 170, 170), ('o', .30, 186, 160), ('a', .10, 150, 170), ('i', .34, 206, 132)], 1.0, .30, visera=v)
def quien_va(v=True): return don([('i', .10, 132, 142), ('e', .16, 146, 150), ('n', .06, 148, 142), ('b', .05, 138, 140), ('a', .42, 168, 116)], 1.0, .26, visera=v)
def a_la_carga(v=True): return don([('a', .14, 148, 160), ('l', .05, 160, 164), ('a', .16, 168, 172), ('j', .06, 170, 170), ('a', .30, 196, 206), ('r', .06, 200, 190), ('j', .06, 176, 170), ('a', .42, 178, 130)], 1.0, .42, visera=v)
def por_mi_honor(k=1.0): return don([('p', .04, 120, 124), ('o', .13, 134, 142), ('r', .05, 142, 144), ('m', .06, 144, 150), ('i', .14, 154, 158), ('o', .16, 166, 170), ('n', .06, 170, 168), ('o', .46, 182, 122), ('r', .08, 122, 112)], k, .28)
def disculpas(): return don([('m', .06, 150, 156), ('i', .12, 168, 176), ('l', .05, 172, 170), ('d', .04, 162, 162), ('i', .10, 172, 178), ('s', .08, 170, 170), ('u', .14, 176, 170), ('p', .05, 160, 160), ('a', .16, 168, 142), ('s', .10, 140, 140)], 1.05, .22)
def en_guardia(): return don([('e', .10, 142, 150), ('n', .06, 150, 150), ('g', .05, 146, 148), ('a', .20, 172, 176), ('r', .05, 168, 166), ('d', .04, 158, 156), ('i', .09, 160, 158), ('a', .24, 156, 118)], 1.0, .28)
def toma_(k=1.0): return don([('a', .08, 150, 178), ('j', .05, 180, 180), ('a', .22, 206, 134)], k, .5)
def ja_(n=2, f=1.0, cada=.21): return une_(*[(don([('j', .05, 138*f, 142*f), ('o', .14, 156*f*(1 - .04*i), 128*f*(1 - .04*i))], ronco=.30), i*cada, 1 - .08*i) for i in range(n)])
def jum(a=128, b=104, seg=.34, c=None, v=False): return don([('m', seg*.45, a, (a + b)/2 if c is None else c), ('m', seg*.55, (a + b)/2 if c is None else c, b)], 1.0, .2, visera=v)
def ejem(): return une_((don([('j', .10, 128, 120), ('m', .08, 118, 112)], ronco=.9), 0, 1), (don([('j', .08, 124, 118), ('m', .20, 122, 108)], ronco=.7), .22, 1))
def esfuerzo(seg=.4, a=118, b=172): return don([('m', seg*.4, a, (a + b)/2), ('e', seg*.6, (a + b)/2, b)], 1.0, .8)
def uf_(v=False): return don([('u', .12, 156, 126), ('j', .16, 112, 98)], 1.0, .6, visera=v)
def ay_(k=1.0, v=False): return don([('a', .14, 190, 208), ('i', .24, 204, 128)], k, .45, visera=v)
def grito_(seg=.5, v=False): return don([('a', seg*.35, 172, 262), ('a', seg*.65, 262, 196)], 1.0, .6, visera=v)
def suspira_(seg=.9): return pico(mix(don([('a', seg*.35, 142, 150), ('a', seg*.65, 146, 98)], ronco=.2)*.8, CM.exhala(seg)*.45))
def ooh_(seg=.6): return don([('o', seg*.4, 128, 168), ('o', seg*.6, 172, 138)], 1.0, .18)
def cosa(notas, paso, k=1.0): return une_(*[(don([('m', d*paso*.3, N_(q)*k*.97, N_(q)*k), ('a', d*paso*.7, N_(q)*k, N_(q)*k*.985)], 1.0, .14), a*paso, .9) for q, a, d in notas])
def lee(seg=1.3, k0=1.0, sem=5):
    """La lista de títulos: sílabas y sílabas en el mismo tono de escribano, cada vez más rápido."""
    r = R_(sem); q, t, i = [], 0.0, 0; fo = (('d', 'o'), ('n', 'e'), ('r', 'o'), ('d', 'e'), ('l', 'a'), ('m', 'e'), ('s', 'o'), ('b', 'a'), ('t', 'e'), ('p', 'i'))
    while t < seg - .10:
        c, v = fo[(i*7 + sem) % 10]; d = float(np.interp(t/seg, (0, 1), (.105, .070))); f = 138*k0*(1.0 + .05*math.sin(i*1.9)) if (i % 9) < 7 else 118*k0; q.append((don([(c, d*.35, f, f), (v, d*.75, f*1.04, f*.97)], ronco=.18), t, 1.0)); t += d*(1.12 if (i % 9) < 8 else 2.2); i += 1
    return pico(une_(*q))
def slurp(seg=.46): n, t = T(seg); x = paso_banda(ruido(n, 7), 420, 2600)*(.55 + .45*np.sin(2*np.pi*31*t))*np.sin(np.pi*t/seg)**1.3; return pico(mix(x*.8, sen(barrido(seg, 240, 620, 1.7)*(1 + .05*np.sin(2*np.pi*27*t)))*np.sin(np.pi*t/seg)**2*.5))
def lame_(): return pico(mix(slurp(.30), en(.14, plaf(1.5))*.8, en(.16, pop(420, .07))*.5))
def boca_(k=0): return pico(mix(pop(300 + 40*k, .05), en(.02, plaf(2.0))*.5))
def cruj_(seg=1.0, hz=6.2, sem=4): r = R_(sem); return une_(*[(pico(mix(hojas(.09, 9, .09), crac(k % 5)*.30, golpe_seco(300, 160, .04, .5, 2600)*.4)), k/hz + float(r.uniform(0, .02)), float(r.uniform(.6, 1))) for k in range(int(seg*hz))])

# ------------------------------------------------------------------------------ Miga: una nota y media. Lo ha visto todo.
def mig(tx, k=1.0): return pico(CM.habla([(f, s, a*k, b*k) for f, s, a, b in tx], 1.42, .05, 0.0))
def ya(k=1.0): return mig([('i', .04, 330, 334), ('a', .15, 340, 318)], k)
def mm_m(a=322, b=306, seg=.26): return mig([('m', seg*.5, a, (a + b)/2), ('m', seg*.5, (a + b)/2, b)])
def eh_(): return mig([('e', .12, 344, 330), ('j', .05, 320, 320)])
def otra_vez(): return mig([('o', .10, 330, 334), ('t', .04, 330, 330), ('r', .04, 330, 330), ('a', .10, 338, 332), ('b', .04, 326, 326), ('e', .14, 334, 316), ('s', .08, 310, 310)])
def por_aca(): return mig([('p', .03, 326, 326), ('o', .09, 332, 334), ('r', .04, 332, 332), ('a', .08, 336, 338), ('k', .04, 334, 334), ('a', .18, 344, 316)])
def suspiro_m(): return pico(mix(mig([('a', .16, 330, 322), ('j', .26, 312, 296)])*.7, CM.exhala(.42)*.5))
def achis_(): return pico(mix(mig([('a', .10, 340, 390), ('a', .09, 400, 440), ('t', .03, 440, 440), ('s', .05, 520, 520), ('i', .14, 600, 420), ('s', .08, 400, 400)])*.9, en(.24, pssh(.16, .004, 2400, 9000))*.8))
def ju_(): return mig([('j', .05, 352, 360), ('i', .09, 380, 400), ('j', .04, 390, 390), ('i', .12, 404, 350)])          # su única risa
def lloro_m(seg=.5): return mig([('u', seg*.45, 330, 372), ('u', seg*.55, 368, 290)])
def aupa(): return mig([('a', .09, 326, 332), ('u', .10, 336, 344), ('p', .04, 336, 336), ('a', .20, 350, 312)])
def silbo(): n, t = T(.42); f = np.interp(t, (0, .10, .16, .24, .42), (1480, 2350, 2350, 1760, 2960)); return pico((sen(f*(1 + .006*np.sin(2*np.pi*7*t))) + .25*paso_banda(ruido(n, 3), 1500, 4200))*np.interp(t, (0, .02, .13, .17, .20, .38, .42), (0, 1, 1, .15, 1, 1, 0)))
def colonia_(seg=1.0, sem=3):
    """La familia entera: cuarenta vocecitas planas que dicen lo mismo a destiempo."""
    r = R_(sem); q = []
    for i in range(10): s = float(seg*r.uniform(.5, .85)); f = float(r.uniform(300, 420)); q.append((pico(CM.habla([('e', s*.5, f, f*1.02), ('o', s*.5, f*1.02, f*.95)], float(r.uniform(1.5, 1.9)), .05, .1)), float(r.uniform(0, seg*.25)), float(r.uniform(.4, 1))))
    return pico(une_(*q))
def trote(seg, hz=26, f=900): return pico(mix(patas_(seg, hz, f)*.8, patas_(seg, hz*.73, f*1.3)*.5, paso_alto(ruido(int(seg*SR), 5), 3500)*.02))

# ------------------------------------------------------------------------------ latas
def lata(f=520, seg=.5, v=1.0): n, t = T(seg); return pico(sum(a*np.sin(2*np.pi*f*q*t + i)*np.exp(-t/(c*seg)) for i, (q, a, c) in enumerate(((1, 1, .34), (1.47, .8, .26), (2.09, .7, .20), (2.76, .55, .15), (3.9, .4, .10), (5.3, .3, .07)))) + .5*paso_banda(ruido(n, 2), 900, 7000)*np.exp(-t/.010))*v
def clanc_(v=1.0): return pico(np.tanh(mix(bisagra(.07, 900, 1300)*.35, en(.045, lata(610, .55))*1.0, en(.045, golpe_seco(420, 180, .06, .9, 5200))*.9, en(.10, lata(980, .16))*.35, en(.155, lata(1040, .12))*.22)*1.35))*v
def abre_v(): return pico(mix(bisagra(.26, 560, 1150)*.7, en(.22, lata(760, .18))*.5))
def clang_(f=1.0, seg=1.1): return pico(np.tanh(mix(lata(330*f, seg), lata(495*f, seg*.7)*.6, golpe_seco(240*f, 90, .12, .9, 5200)*.9, en(.004, crac(2))*.4)*1.3))
def castanea(n=6, cada=.045, sem=2): r = R_(sem); return une_(*[(lata(float(r.uniform(900, 1700)), .10), cada*i + float(r.uniform(0, .012)), float(r.uniform(.4, 1))) for i in range(n)])          # las láminas del caparazón
def paso_h(k=0): return pico(mix(golpe_seco(150 + 14*k, 62, .10, .8, 1700), en(.012, lata(820 + 90*(k % 3), .12))*.32, en(.06, lata(1300, .07))*.12))
def lanza_v(f=1.0): return pico(mix(fuu(.24, 500*f, 3400*f, .7), en(.05, capa_(.18, 1.6))*.35))
def madera_(f=1.0): return pico(np.tanh(mix(golpe_seco(230*f, 90, .10, .9, 3000), madera(420*f, .14)*.9, en(.006, crac(4))*.45)*1.25))
def cierra_b(): return pico(np.tanh(mix(castanea(7, .038), en(.27, clang_(.8, .5))*.9, en(.27, golpe_seco(180, 70, .12, .8, 2200))*.8)*1.15))
def abre_b(): return pico(mix(castanea(8, .034, 5), en(.02, bisagra(.22, 420, 760))*.4))
def rueda_h(seg, v0=3.0, v1=8.0): n, t = T(seg); ph = np.cumsum(barrido(seg, v0, v1))/SR; x = paso_banda(ruido(n, 6), 70, 900)*(.55 + .45*np.sin(2*np.pi*ph)) + .5*paso_banda(ruido(n, 8), 1200, 4200)*np.maximum(0, np.sin(2*np.pi*ph*7))**6; return pico(np.tanh(x*2.2)*np.minimum(t/.05, 1)*np.minimum((seg - t)/.06, 1).clip(0, 1))
def patina(seg=.6): n, t = T(seg); return pico(mix(rueda_h(seg, 4, 17)*.9, paso_banda(ruido(n, 9), 900, 5200)*np.linspace(.2, 1, n)*np.minimum((seg - t)/.05, 1).clip(0, 1)*.5))
def bonc(f=1.0): n, t = T(.5); return pico(np.tanh(mix(clang_(.62*f, .8), boing_(190*f, 120*f, .34)*.9, pum(120, 40, .3, 700)*.8)*1.3))
def cava(seg=.9): r = R_(6); return une_(*[(pico(mix(ras(.10, float(r.uniform(900, 1700))), golpe_seco(170, 70, .06, .7, 1300)*.6)), float(a), float(r.uniform(.6, 1))) for a in np.arange(0, seg, .085)])
def temblor(seg=1.0): n, t = T(seg); return pico(paso_bajo(ruido(n, 4), 120)*(.6 + .4*np.sin(2*np.pi*13*t))*np.minimum(t/.1, 1)*np.minimum((seg - t)/.06, 1).clip(0, 1))
def lustra(seg=1.0, hz=5.4): return une_(*[(ras(.12, 2600 + 500*(k % 2))*(1 if k % 2 else .7), k/hz, 1.0) for k in range(int(seg*hz))])
def sal_(seg=.5, hz=9.5): return une_(*[(pico(mix(paso_alto(ruido(int(.05*SR), k + 2), 5200)*np.exp(-np.arange(int(.05*SR))/SR/.016), golpe_seco(1500, 900, .02, .4, 6000)*.25)), k/hz, 1.0) for k in range(int(seg*hz))])
def pergamino(): return pico(mix(papel(.40), en(.12, fuu(.34, 700, 2600, .4))*.4, en(.40, madera(520, .06))*.35))
def luz_(seg=.9, k=0): return pico(mix(brillitos((('G5', 'B5', 'D6'), ('D5', 'G5', 'B5'), ('B5', 'D6', 'G6'))[k % 3])*.9, tin(1568 if k % 2 else 1174, seg)*.5))
def honor_(): return pico(np.tanh(mix(brillitos(('G5', 'B5', 'D6', 'G6')), clang_(1.6, .9)*.35, pssh(.5, .02, 1800, 8000)*.5, coro_corto())*1.1))
def coro_corto(q=('G3', 'D4', 'G4', 'B4'), seg=.9): return pico(sum(coro(frec(nota(x)), seg, .7)[:int(seg*SR)] for x in q))
def galope(seg, paso=.213):
    """Cascos de hormiga, muchos: ta-ta-tán."""
    q = []; t = 0.0
    while t < seg - .05:
        for d, v in ((0, .7), (.058, .6), (.122, 1.0)): q.append((pico(mix(golpe_seco(190 + 60*(v < .9), 80, .055, .7, 2100), ras(.03, 2600)*.3)), t + d, v)) if t + d < seg else None
        t += paso
    return pico(une_(*q))
def caen_h(n=26, seg=.5, sem=9): r = R_(sem); return une_(*[(pop(float(r.uniform(500, 1300)), .04), float(r.uniform(0, 1))**.8*seg, float(r.uniform(.4, 1))) for _ in range(n)])

# ------------------------------------------------------------------------------ qué suena en cada escena
def efectos(p, c):
    """p(sonido, segundo del clip, volumen, lado, eco)."""
    g = G.get(c, ()); r, z, mi = .26, -.20, -.34; cae = lambda t, v=.75: (p(caida(), t, v, r), p(tierra(), t + .01, .22, r)); grita = lambda t, v=.30, k=0: p(miau(k), t, v, r)
    if c == 'Idle_loop':
        p(paso_h(0), .02, .10, z); [p(bisagra(.12, 700, 520), q, .20, z) for q in (1.22, 1.92)]; [p(lata(1200, .10), q + .10, .16, z) for q in (1.22, 1.92)]; p(jum(120, 128, .3), 1.50, .20, z); p(bisagra(.20, 640, 480), 2.56, .22, z); p(lata(900, .14), 2.66, .22, z); p(une_((CM.inhala(.20), 0, .8), (pssh(.22, .01, 900, 5200), .22, 1)), 2.94, .30, z); p(capa_(.24, 1.6), 3.20, .20, z); p(ja_(1), 3.60, .30, z); p(mm_m(), 4.10, .16, mi); p(capa_(.5, .8), 4.6, .08, .1)
    elif c == 'Te_vio':
        p(crac_(), .22, .20, .1); p(ooh_(.24), .20, .28, z); p(lanza_v(), .56, .30, .1); p(alto_ahi(), .52, .95, z, .30); p(paso_h(2), .84, .34, z); p(clanc_(), 1.02, .95, z, .30); [p(paso_h(k), 1.24 + .15*k, .26, z) for k in range(3)]; p(quien_va(), 1.66, .74, z, .30); p(mm_m(330, 300), 1.22, .18, mi); p(ras(.10, 1500), 2.10, .20, mi); p(ras(.10, 1700), 2.52, .20, mi); [p(paso_h(k), q, .20, z) for k, q in enumerate((2.14, 2.28, 2.56, 2.70))]; p(por_aca(), 2.34, .34, mi); p(abre_v(), 2.92, .40, z); p(jum(110, 128, .26), 3.16, .24, z)
    elif c == 'Lanzazo': h = g[0]; p(capa_(.24), .12, .12, z); p(toma_(), h - .15, .46, z); p(paso_h(1), h - .10, .30, z); p(lanza_v(1.1), h - .17, .56); p(np.tanh(mix(madera_(1.1), porrazo(.9)*.7, lata(820, .3)*.3)*1.25), h, .98, r, .2); p(crac(1), h, .30, r); grita(h + .05); p(castanea(3), 1.50, .10, z)
    elif c == 'Escudazo': h = g[0]; p(paso_h(2), .30, .24, z); p(lata(700, .2), .34, .14, z); p(jum(112, 134, .3), .44, .28, z); p(esfuerzo(.34), h - .36, .36, z); p(fuu(.2, 400, 2600, .8), h - .18, .44); p(np.tanh(mix(clang_(.9), porrazo(1.2), pum(140, 40, .4, 900)*.6)*1.3), h, 1.0, .1, .35); grita(h + .05, .34, 1); p(ras(.42, 1100), h + .10, .24, r); cae(h + .62, .45); p(ja_(2), h + .50, .32, z)
    elif c == 'Colazo': h = g[0]; [p(paso_h(k), .20 + .16*k, .24, z) for k in range(3)]; p(jum(118, 142, .28), .52, .24, z); p(giro_(.34, 3, 6), h - .34, .50); p(castanea(5, .035), h - .20, .22, z); p(np.tanh(mix(porrazo(1.5), golpe_seco(200, 66, .16, .9, 2600), crac(3)*.6, lata(420, .4)*.4)*1.35), h, 1.0, r, .25); grita(h + .05, .34, 2); p(ay_(.95), h + .16, .0, z); p(mm_m(), 1.75, .16, mi); p(uf_(), 1.72, .22, z)
    elif c == 'Justa':
        h = g[0]; p(patas_(.34, 16), .12, .20, mi); p(aupa(), .30, .30, -.1); p(tobogan(320, 700, .22, .02, 8), .44, .14, z); p(uf_(), .64, .20, z); p(clanc_(), 1.00, .86, z, .25); [p(ras(.13, 1300), q, .34, -.1) for q in (1.12, 1.28, 1.44)]; p(a_la_carga(), 1.36, .92, z, .3); p(galope(.86), 1.52, .70, -.05); p(fuu(.5, 300, 1900, .5), 1.56, .34); p(np.tanh(mix(madera_(.8), porrazo(1.7), pum(140, 32, .6, 900)*.8, clang_(.8, .7)*.4)*1.4), h, 1.0, r, .3); grita(h + .05, .38, 1); p(tobogan(480, 1500, .5, .03, 8), h + .06, .12, r); p(aire_gato(.4), h + .22, .14, r); cae(h + .76, .80)
        p(ras(.26, 900), 2.36, .40, 0); p(castanea(7, .05), 2.42, .28, z); p(ay_(.95, True), 2.46, .34, z); p(loros(3), 2.7, .09, z); p(ya(), 3.02, .26, -.1); p(patas_(.85, 13), 2.95, .22, -.1); p(abre_v(), 3.58, .34, z); p(paso_h(1), 3.94, .34, z)
    elif c == 'Rodada':
        a, b = g; p(castanea(3), .12, .18, z); p(cierra_b(), .34, .56, z); p(patina(.62), .68, .60, z); p(esfuerzo(.44, 120, 170)*.6, .74, .20, z); p(rueda_h(.86, 6, 10), 1.26, .66, 0); p(np.tanh(mix(bonc(1.15)*.8, porrazo(1.3))*1.25), a, .96, r, .2); grita(a + .05, .30, 0); p(np.tanh(mix(bonc(.95), hojas(.4, 26, .3)*.7, pum(110, 36, .4, 700))*1.25), 2.12, .86, .40, .3); p(rueda_h(1.0, 10, 5), 2.14, .56, .1); p(np.tanh(mix(bonc(1.25)*.7, porrazo(1.1))*1.25), b, .90, r, .2); grita(b + .05, .28, 2)
        p(ras(.22, 900), 3.08, .26, z); p(abre_b(), 3.30, .40, z); p(paso_h(2), 3.40, .30, z); p(loros(4), 3.62, .10, z); p(don([('u', .3, 118, 150), ('o', .4, 150, 104)], ronco=.2), 3.66, .34, z); p(mm_m(), 4.12, .16, mi)
    elif c == 'Topo':
        h = g[0]; p(paso_h(0), .28, .28, z); p(toma_(), .42, .30, z); p(boing_(150, 460, .24), .44, .28, z); p(np.tanh(mix(tierra(), cava(.36), pum(130, 46, .3, 700)*.7)*1.2), .86, .70, z); p(cava(.95), .96, .42, -.05); p(temblor(1.36), 1.02, .60, .1); [p(golpe_seco(150 + 20*k, 70, .07, .7, 1400), 1.02 + .13*k, .28, .05*k) for k in range(7)]; [p(q, t, .16, r) for q, t in pasos_g(1.0, 1.78, .13)]; p(maulla(.24, 1.25), 1.86, .20, r); p(mm_m(312, 326), 1.40, .14, mi)
        p(np.tanh(mix(explota()*.7, tierra()*1.1, pum(150, 28, .9, 700), porrazo(1.6)*.8)*1.35), h, 1.0, r*.5, .35); p(crac(3), h, .5, r); p(toma_(1.1), h + .02, .46, 0, .3); p(miau(1), h + .06, .40, r); p(tobogan(420, 1700, .55, .03, 8), h + .10, .16, r); p(aire_gato(.6), h + .36, .16, r); cae(h + 1.02, .80); p(fuu(.3, 500, 1800, .5), 3.18, .22, z); p(castanea(4), 3.28, .20, z); p(paso_h(2), 3.60, .42, z); p(ja_(2), 3.74, .30, z)
    elif c == 'Catapulta':
        h, la = g[0], 1.40; p(patas_(.3, 16), .40, .18, mi); p(cierra_b(), .26, .46, z); p(aupa(), .70, .42, z); p(tobogan(260, 420, .24, .02, 6), .74, .16, z); p(estira(.30, 100, 240), 1.04, .30, z); p(np.tanh(mix(suelta(), fuu(.4, 300, 3200, .2)*.8)*1.2), la, .74, z); p(grito_(.86, True), la + .04, .34, 0, .4); p(tobogan(900, 2300, .42, .012, 9, .9), la + .04, .22, 0); p(tobogan(2300, 420, .46, .012, 9, .9), h - .48, .28, .1); p(maulla(.26, 1.3), 1.72, .20, r); p(ras(.09, 2600), 1.72, .20, mi); p(ras(.09, 2900), 1.90, .20, mi); p(ya(.96), 1.98, .30, mi)
        p(np.tanh(mix(bonc(.72), explota()*.6, pum(140, 26, 1.0, 600), porrazo(1.6))*1.4), h, 1.0, r*.6, .4); p(crac(2), h, .5, r); grita(h + .05, .36, 1); cae(h + .72, .60); p(ay_(.9), h + .42, .26, z); p(loros(5), h + .72, .10, .1); p(eh_(), 3.44, .34, mi); p(silbo()*.8, 3.40, .22, mi); p(cierra_b()*.7, 3.62, .30, .1); p(rueda_h(.46, 5, 9), 3.62, .40, .05); p(abre_b(), 4.10, .30, z); p(paso_h(1), 4.16, .34, z)
    elif c == 'Molinete':
        p(jum(118, 146, .34), .26, .28, z); p(esfuerzo(.44), .80, .30, z); p(capa_(.5, 1.2), .70, .20, z); [p(fuu(.34, 380 + 60*k, 2300 + 200*k, .6), 1.30 + .45*k - .06, .46 + .06*k, (.3, -.3, .3)[k]) for k in range(3)]; p(giro_(1.30, 2.2, 2.6, .8), 1.28, .40); p(capa_(1.2, 2.0), 1.32, .20)
        for i, h in enumerate(g): p(np.tanh(mix(madera_(1.0 - .08*i), porrazo(.8 + .3*i))*1.3), h, .86 + .07*i, r, .2); grita(h + .05, .18 + .07*i, i)
        p(don([('u', .34, 118, 160), ('o', .40, 160, 104)], ronco=.2), 2.70, .40, z); p(loros(6), 2.66, .12, z); [p(paso_h(k), 2.74 + .20*k, .24, z) for k in range(4)]; p(mm_m(), 3.20, .18, mi)
    elif c == 'Guantazo':
        h = g[0]; p(tela(.2), .20, .24, z); p(jum(116, 130, .30), .24, .26, z); [p(ras(.05, 2400), q, .20, z) for q in (.46, .56, .66)]; p(don([('t', .05, 128, 128), ('e', .22, 150, 158), ('r', .05, 156, 156), ('e', .24, 176, 150), ('t', .04, 150, 150), ('o', .26, 164, 112)], ronco=.30), .54, .70, z, .25); p(fuu(.22, 600, 3000, .8), h - .22, .44); p(np.tanh(mix(palmada(1.1), porrazo(.6)*.5, capa_(.14, 2)*.4)*1.25), h, .98, r, .25); p(crac(0), h, .30, r); grita(h + .08, .24, 0); p(plaf(1.6), h + .52, .18, r); p(maulla(.4, .8), h + .62, .24, r); p(timpani(62, .9), h + .40, .34, 0, .4); p(mm_m(), 2.30, .14, mi)
    elif c == 'Titulos':
        h = g[0]; p(ejem(), .10, .46, z); p(pergamino(), .56, .50, z); p(lee(1.40), .80, .70, z, .22); p(rueda_h(.5, 3, 5)*.6, .62, .10, .1); p(maulla(.34, .75), 1.40, .16, r); p(np.tanh(mix(pop(300, .10), tin(784, .8)*.7, golpe_seco(200, 80, .1, .7, 2400))*1.2), h, .74, r, .3); p(crac(2), h, .24, r); p(zeta_(0)*.6, h + .22, .22, r); p(maulla(.5, .62), h + .12, .22, r); p(lee(1.05, .92, 8), 2.36, .34, z, .22); p(lee(.4, .82, 3)*np.linspace(1, .4, len(lee(.4, .82, 3))), 3.10, .20, z); p(clanc_(.8), 3.60, .62, z, .3); p(adentro(zeta_(1)), 3.70, .34, z); p(ya(.98), 4.00, .30, mi); p(abre_v(), 4.24, .34, z); p(uf_(), 4.40, .24, z); p(papel(.24), 4.46, .20, z)
    elif c == 'Lenguazo':
        a, h = g; p(ooh_(.34), .24, .30, z); p(plaf(1.8), .46, .16, z); p(jum(150, 170, .30), .62, .30, z); p(pop(420, .08), .92, .34, z); p(tobogan(300, 1500, .32, .03, 8), a - .32, .30, 0); p(slurp(.30), a - .28, .40, 0); p(np.tanh(mix(plaf(1.0), palmada(1.2)*.8, pop(260, .12))*1.3), a, .92, r, .2); p(crac(0), a, .26, r); grita(a + .05, .26, 0); p(tobogan(1200, 420, .58, .03, 9), a + .06, .22, .1); p(ras(.56, 900), a + .08, .32, .15); p(maulla(.44, 1.2), a + .20, .22, r); p(np.tanh(mix(plaf(.9), porrazo(1.0))*1.25), h, .90, 0, .2); grita(h + .06, .26, 1); p(disculpas(), 2.02, .98, z, .25); p(slurp(.34), 2.34, .16, z); p(ya(), 3.02, .24, mi)
    elif c == 'Colonia':
        a, h = g; p(silbo(), .22, .64, mi, .35); [p(np.tanh(mix(pop(240, .12), tierra()*.4)*1.1), q, .40, s) for q, s in ((.42, -.3), (.46, .2))]; p(trote(1.12, 30), .54, .50, 0); p(colonia_(1.0), .72, .24, 0); p(maulla(.30, 1.2), 1.12, .22, r); p(np.tanh(mix(tobogan(300, 700, .2, .02, 6), porrazo(.6))*1.1), a, .70, r); p(crac(4), a, .24, r); grita(a + .06, .30, 1); p(trote(1.0, 34, 1000), 1.80, .56, .1); p(colonia_(.9, 6), 1.84, .30, .1); p(maulla(.5, 1.25), 2.02, .24, r); p(jum(116, 138, .3), 2.34, .26, z); p(fuu(.16, 500, 2400, .8), h - .16, .34); p(toma_(), h - .12, .38, z); p(np.tanh(mix(clang_(1.1, .6), porrazo(1.0))*1.25), h, .94, .1, .2); grita(h + .05, .28, 2); cae(h + .42, .46); p(trote(.55, 30), 2.98, .30, 0); p(ja_(1), 3.40, .28, z)
    elif c == 'Lluvia':
        p(lanza_v(.8), .30, .28, z); p(por_mi_honor(), .42, .95, z, .35); p(honor_(), .84, .62, 0, .45); p(tin(1568, 1.2), .86, .20, .1, .5); [p(q, t, .15, r) for q, t in pasos_g(1.12, 1.98, .14)]
        for i, h in enumerate(g): p(tobogan(2600 - 90*i, 900, .22, .01, 9, .9), h - .22, .22, r); p(np.tanh(mix(luz_(.6, i), madera_(1.3), porrazo(.6 + .3*(i == 3)))*1.25), h, .72 + .24*(i == 3), r, .3)
        p(crac(3), g[3], .40, r); grita(g[3] + .05, .34, 1); p(maulla(.24, 1.3), 1.46, .18, r); p(ja_(2), 2.72, .30, z); p(mm_m(330, 344), 1.2, .0, mi)
    elif c == 'Estandarte':
        h = g[0]; p(esfuerzo(.40, 116, 158), .60, .32, z); p(capa_(.4, .9), .46, .20, z); p(fuu(.24, 400, 2200, .8), h - .20, .44); p(np.tanh(mix(madera_(.62), pum(130, 30, .9, 700), clang_(.6, 1.2)*.6)*1.35), h, 1.0, 0, .4); p(honor_(), h + .04, .54, 0, .5); p(crac(2), h, .34, r); grita(h + .14, .24, 0); p(por_mi_honor(1.02), h + .38, .90, z, .40); p(coro_corto(('G3', 'D4', 'G4'), 1.3), h + .16, .22, 0, .6); p(tobogan(620, 300, .7, .05, 5), h + .30, .16, r); p(maulla(.6, .7), h + .80, .24, r); p(capa_(.9, .8), h + .2, .14, 0); p(madera_(.9), 3.14, .26, z)
    elif c == 'Muralla':
        h, h2 = g; [p(np.tanh(mix(clang_(1.0 + .06*i, .9), madera_(1.2)*.6)*1.25), q, .74 + .06*i, z, .35) for i, q in enumerate((.50, .80, 1.10))]; [p(luz_(.5, i), q + .05, .20, 0, .4) for i, q in enumerate((.50, .80, 1.10))]; p(jum(120, 140, .2), .18, .20, z); p(don([('a', .10, 160, 176), ('t', .04, 176, 176), ('r', .05, 176, 176), ('a', .32, 206, 140), ('s', .10, 140, 140)], ronco=.34), h - .10, .60, z, .3); p(honor_(), h, .54, 0, .45); p(fuu(1.1, 220, 1500, .2), h + .02, .50); p(np.tanh(mix(clang_(1.25, .8), porrazo(1.2))*1.3), h2, 1.0, r, .3); p(crac(1), h2, .40, r); grita(h2 + .05, .34, 1); cae(h2 + .62, .42); p(ya(), 2.62, .22, mi)
    elif c == 'Caballo':
        h, ca = g; p(silbo(), .30, .70, mi, .4); p(lanza_v(.8), .16, .24, z); [p(np.tanh(mix(pop(230 + 20*k, .12), tierra()*.4)*1.1), .50 + .06*k, .42, (-.35, .3, -.1)[k]) for k in range(3)]; p(trote(1.9, 34, 950), .64, .52, 0); p(colonia_(1.2, 4), .80, .24, 0); p(ooh_(.7), 1.12, .44, z); p(por_aca(), 1.24, .24, mi); [p(pop(420 + 45*k, .05), 1.10 + .105*k, .20, .1*math.sin(k)) for k in range(12)]; p(crece_f(1.3), 1.10, .20, 0); p(ooh_(.5), 2.02, .40, z, .3); p(corazon_(0), 2.34, .18, z, .4)
        p(une_((colonia_(.5, 7), 0, 1), (relincho(), .02, 1.2)), 2.62, .54, 0, .35); p(a_la_carga(False), 2.76, .74, z, .35); p(tierra(), 3.34, .46, 0); p(clanc_(), 3.28, .72, z, .3); p(galope(1.62, .200), 3.40, .84, 0); p(fuu(.86, 260, 2400, .4), 3.40, .44); p(maulla(.26, 1.3), 3.86, .22, r)
        p(np.tanh(mix(explota()*.7, porrazo(1.9), madera_(.7), pum(150, 26, 1.0, 800), clang_(.7, .9)*.4)*1.45), h, 1.0, r, .4); p(crac(2), h, .60, r); p(miau(1), h + .06, .42, r); p(tobogan(420, 1700, .8, .03, 8), h + .08, .14, r); p(aire_gato(.6), h + .40, .16, r); p(caen_h(34, .6), 4.62, .50, .1); p(colonia_(.4, 9), 4.64, .20, .1); p(don([('e', .16, 190, 210), ('j', .05, 200, 200)], ronco=.2, visera=True), 5.00, .40, z); cae(h + .95, .50); p(tobogan(700, 180, .30, .02, 8), 5.06, .22, .1); p(np.tanh(mix(bonc(.62), pum(140, 26, .9, 600), tierra()*.7)*1.4), ca, .96, .1, .4); p(castanea(9, .05, 7), ca + .06, .34, .1); p(ay_(.86, True), ca + .22, .30, 0)
        p(loros(4), 5.80, .10, 0); p(abre_v(), 6.26, .26, 0); p(don([('m', .3, 130, 118), ('i', .2, 124, 128), ('a', .5, 132, 88)], ronco=.2), 6.66, .44, 0, .3); p(patas_(.6, 12), 6.32, .18, -.2); p(ya(.95), 7.02, .40, -.2, .25); p(aupa(), 7.38, .36, -.1); p(trote(.84, 34, 950), 7.50, .56, 0); p(colonia_(.7, 5), 7.52, .24, 0); p(paso_h(2), 8.28, .40, z)
    elif c == 'Montura':
        h, re = g; p(uf_(), .16, .34, z); p(eh_(), .20, .36, mi); p(jum(140, 118, .26), .42, .22, z); p(cierra_b(), .60, .54, z); p(boing(300, 700, .16), .94, .26, z); p(madera_(1.3), 1.16, .26, z); p(patina(.54), 1.10, .60, z); p(rueda_h(1.36, 7, 12), 1.62, .70, 0); p(mig([('a', .10, 330, 336), ('l', .05, 334, 334), ('a', .10, 340, 342), ('j', .05, 340, 340), ('a', .16, 352, 350), ('r', .05, 340, 336), ('j', .05, 330, 330), ('a', .20, 336, 312)]), 1.72, .56, 0, .3); p(patas_(.9, 24, 900), 1.66, .26, 0); p(maulla(.24, 1.3), 2.20, .20, r)
        p(np.tanh(mix(bonc(.8), porrazo(1.8), madera_(.8), pum(140, 30, .7, 800))*1.45), h, 1.0, r, .35); p(crac(3), h, .5, r); p(miau(1), h + .05, .38, r); p(tobogan(420, 1500, .5, .03, 8), h + .06, .13, r); p(np.tanh(mix(bonc(.95), hojas(.4, 26, .3)*.7)*1.2), re, .72, .4, .3); cae(h + .66, .72); p(rueda_h(1.06, 9, 4), 3.04, .54, .05); p(abre_b(), 4.14, .38, z); p(paso_h(1), 4.46, .32, z); p(loros(5), 4.48, .11, z); p(don([('u', .3, 118, 156), ('o', .4, 150, 102)], ronco=.2), 4.50, .36, z); p(ju_(), 5.24, .0, mi); p(ya(1.03), 5.10, .36, mi)
    # ---- personalidad
    elif c == 'Caminar_loop':
        for k in range(8): p(paso_h(k), .02 + .60*k, .36, z); p(castanea(2, .05, k), .10 + .60*k, .07, z)
        p(patas_(4.7, 9, 840), .02, .10, mi); p(jum(118, 136, .3), 1.30, .20, z); p(ja_(1), 3.30, .24, z)
    elif c == 'Correr_loop': p(galope(2.75, .233), .02, .62, -.05); p(castanea(20, .13, 6), .05, .12, z); p(capa_(2.6, 1.1), .05, .14); p(don([('a', .10, 160, 176), ('i', .10, 190, 196), ('a', .40, 206, 160)], ronco=.35), .70, .46, z, .3); p(ya(.95), 1.80, .22, -.1)
    elif c == 'Reverencia':
        p(CM.inhala(.30), .22, .20, z); p(capa_(.5, .9), .56, .20, z); p(castanea(5, .07, 3), .70, .16, z); p(jum(128, 116, .3), .74, .26, z); p(clanc_(), 1.20, .95, z, .3); p(jum(150, 130, .20, v=True), 1.40, .32, z); p(mig([('a', .12, 330, 352)]), 1.62, .26, mi); p(mig([('a', .12, 350, 384)]), 1.82, .30, mi); p(achis_(), 1.90, .62, mi, .25); p(castanea(6, .04, 8), 2.08, .26, z); p(grito_(.16, True), 2.06, .30, z); p(abre_v(), 2.98, .42, z); p(tin(2093, .8), 3.68, .20, z, .4); p(brillitos(('G6', 'B6', 'D7')), 3.70, .10, z); p(ja_(1), 3.74, .32, z)
    elif c == 'La_lengua':
        p(olfa_(), .92, .40, z); p(ooh_(.40), 1.28, .28, z); p(slurp(.40), 1.52, .40, z); p(tobogan(260, 420, .44, .04, 5), 1.52, .20, z); p(plaf(2.0), 1.96, .14, z); p(tobogan(300, 520, .46, .04, 5), 2.12, .20, z); p(ooh_(.5), 2.10, .26, z); p(slurp(.30), 2.66, .30, z); p(lame_(), 2.92, .56, mi, .2); p(pergamino(), 3.02, .52, mi); p(ya(), 3.12, .44, mi); p(ay_(1.0), 3.30, .44, z, .25)
        for i, q in enumerate((3.62, 3.90, 4.18)): p(esfuerzo(.18, 130, 170), q - .10, .20, z); p(boing(260 + 60*i, 520 + 80*i, .10), q, .24, z); p(slurp(.14), q, .16, z)
        p(np.tanh(mix(pop(240, .14), plaf(1.2))*1.2), 4.40, .52, z); p(papel(.2), 4.40, .18, mi); p(ja_(2, 1.06, .18), 4.60, .34, z)
    elif c == 'Pule':
        p(lata(700, .16), .18, .20, z); p(jum(122, 140, .24), .50, .26, z); p(lustra(2.10), .84, .30, mi); p(cosa([('G2', 0, 1.0), ('B2', 1, .6), ('D3', 1.75, 1.0), ('B2', 3, .6), ('G2', 3.75, 1.2)], .40), .96, .30, z); [p(ras(.10, 3200), q, .16, z) for q in (1.04, 1.64)]; [p(boing(500, 1000, .10), q, .18, z) for q in (2.40, 2.78)]; p(tin(2637, 1.0), 3.28, .30, z, .5); p(brillitos(('G6', 'B6', 'D7')), 3.30, .14, z); p(don([('j', .05, 142, 146), ('e', .20, 158, 134)], ronco=.2), 3.36, .40, z); p(tin(1760, .3), 3.14, .12, mi); p(mig([('m', .12, 322, 340)]), 3.40, .26, mi); p(ja_(1), 3.92, .24, z); p(lata(700, .16), 4.10, .18, z)
    elif c == 'Aceite':
        p(CM.inhala(.3), .14, .20, z); p(fuu(.24, 400, 1800, .8), .40, .24, z); p(np.tanh(mix(bisagra(.34, 420, 880)*1.2, lata(520, .2)*.6)*1.2), .60, .70, z, .2); p(don([('e', .14, 168, 188), ('j', .05, 180, 180)], ronco=.3), .78, .38, z); [p(bisagra(.13, 700 + 40*k, 820 + 40*k), 1.00 + .26*k, .26, z) for k in range(6)]; [p(esfuerzo(.16, 128, 158), q, .20, z) for q in (1.02, 1.42)]; p(patas_(.5, 13), 1.10, .16, mi); p(patas_(.5, 13), 1.62, .16, .1); p(don([('m', .16, 150, 142), ('i', .12, 160, 168), ('m', .10, 160, 158), ('i', .18, 164, 132)], ronco=.2), 1.66, .34, z); p(une_((pop(520, .05), 0, 1), (pop(440, .05), .10, .8)), 2.32, .40, .1); p(gotota(1), 2.60, .50, .1); p(np.tanh(mix(pop(300, .08), lata(900, .2)*.5)), 2.62, .34, z); p(giro_(.80, 4.6, 1.8, 1.1), 2.76, .60, z); p(une_(*[(lata(620 + 30*k, .16), q, .9 - .1*k) for k, q in enumerate((0, .13, .28, .48, .72))]), 2.80, .30, z); p(ja_(3, 1.08, .19), 3.06, .46, z, .2); p(ya(), 3.42, .28, mi)
    elif c == 'Susto':
        p(capa_(.7, .5), .10, .08, .1); p(pop(900, .05), .95, .24, z); p(jum(130, 150, .26), 1.02, .28, z); p(tirita(.5)*.6, 1.14, .10, z); p(crac_(), 1.66, .30, z); p(grito_(.62), 1.66, .72, z, .3); p(np.tanh(mix(boing_(120, 960, .4), suelta()*.5)*1.2), 1.86, .66, z); p(fuu(.4, 400, 3400, .3), 1.86, .32, z); p(cierra_b(), 2.00, .44, z); p(np.tanh(mix(bonc(.80), tierra()*.4)*1.3), 2.52, .95, z, .3); p(bonc(1.2), 2.86, .50, z, .2); p(rueda_h(.30, 3, 2), 2.88, .22, z); p(abre_b(), 3.04, .30, z); p(patas_(.3, 14), 2.92, .16, mi); p(ya(), 3.24, .38, mi); p(don([('a', .14, 148, 152), ('j', .10, 140, 118)], ronco=.2), 3.52, .30, z); p(ejem(), 3.86, .30, z)
    elif c == 'Nombra_a_Miga':
        p(patas_(.7, 11), .12, .18, .1); p(lanza_v(.7), .60, .22, z); p(jum(112, 118, .4), .80, .30, z, .3); p(np.tanh(mix(madera_(1.5), tin(1174, 1.0)*.7)), 1.62, .50, .1, .45); p(mm_m(330, 316, .18), 1.68, .20, .1); p(fuu(.2, 400, 1400, .8), 2.26, .20, .1); p(np.tanh(mix(madera_(1.1), tin(1568, 1.2)*.6, golpe_seco(150, 60, .1, .7, 1500))*1.15), 2.46, .66, .1, .45); p(mig([('u', .12, 340, 280)]), 2.50, .34, .1); p(boing(280, 520, .14), 3.04, .24, .1); p(luz_(1.2, 2), 3.12, .46, .1, .5); p(brillitos(('G5', 'B5', 'D6', 'G6')), 3.16, .24, .1, .4); p(ju_(), 3.70, .66, .1, .3); p(corazon_(0), 3.74, .20, .1, .4); p(lloro_(.5), 3.98, .26, z, .3); p(ejem(), 4.86, .26, z); p(patas_(.7, 11), 4.66, .16, 0)
    elif c == 'Ensalada':
        p(patas_(.5, 11), .06, .18, .1); p(jum(124, 132, .24), .52, .24, z); p(hojas(.2, 10, .2), .98, .40, .1); p(boca_(0), 1.38, .34, z); p(cruj_(1.02), 1.44, .56, z); p(jum(118, 100, .6), 1.72, .30, z); p(boca_(1), 2.46, .22, z); p(jum(126, 142, .22), 2.60, .26, z); p(sal_(.52), 3.08, .56, .05); p(don([('m', .3, 128, 150)], ronco=.2), 3.66, .24, z); p(sal_(.50), 3.92, .62, .05); p(ooh_(.44), 3.98, .28, z); p(eh_(), 4.42, .56, .15, .2); p(don([('e', .08, 190, 200), ('j', .04, 190, 190)], ronco=.2), 4.52, .40, z); p(ja_(2, 1.08, .17), 4.74, .36, z)
    elif c == 'Victoria':
        p(lanza_v(.8), .30, .32, z); p(por_mi_honor(1.10), .52, .80, z, .45); p(castanea(5), .60, .16, z); p(patas_(.4, 14), .84, .18, mi); p(aupa(), 1.38, .40, 0); p(tobogan(280, 700, .3, .02, 8), 1.40, .16, z); p(mig([('i', .10, 350, 366), ('i', .10, 366, 350), ('i', .10, 352, 340), ('i', .16, 340, 312)]), 2.36, .42, 0, .3); p(don([('i', .10, 176, 206), ('i', .30, 214, 176), ('a', .20, 190, 150)], ronco=.4), 2.28, .46, z, .35); p(tin(1568, 1.2), 2.36, .22, .1, .5); p(clanc_(), 3.16, .95, z, .35); p(jum(140, 122, .2, v=True), 3.34, .26, z); p(suspiro_m(), 3.60, .30, 0); p(paso_h(1), 4.24, .32, z); p(abre_v(), 4.28, .34, z); p(ja_(1), 4.60, .24, z)
    elif c == 'Golpe_fuerte': p(np.tanh(mix(clang_(.8), porrazo(1.5))*1.35), .02, .95, .1, .25); p(crac(0), .02, .40, .1); p(ay_(.95), .06, .44, z); p(np.tanh(mix(bonc(.66), tierra()*.5)*1.35), .46, .92, z, .3); p(castanea(9, .06, 4), .54, .30, z); p(rueda_h(.8, 2, 3)*.7, .56, .22, z); p(esfuerzo(.3, 130, 180), .80, .28, z); p(esfuerzo(.3, 136, 190), 1.16, .28, z); p(patas_(.5, 13), .66, .20, mi); p(ya(.97), 1.30, .40, 0); p(tobogan(240, 520, .4, .02, 7), 1.52, .22, z); p(paso_h(2), 2.06, .50, z); p(uf_(), 2.16, .26, z)
    elif c == 'Aturdido_loop': p(loros(9, .18), .05, .15, z); p(don([('u', .6, 120, 158), ('o', .8, 156, 104)], ronco=.2), .15, .38, z); p(castanea(8, .2, 3), .1, .10, z); p(mm_m(), 1.2, .16, mi)
    elif c == 'Duerme_loop': [p(ronca(k % 2), .30 + 3.0*k, .44, z, .25) for k in range(2)]; [p(castanea(4, .05, k + 2), .62 + 3.0*k, .09, z) for k in range(2)]; [p(CM.exhala(.8), 1.80 + 3.0*k, .16, z) for k in range(2)]; p(bisagra(.5, 300, 360), 1.3, .06, 0); p(bisagra(.5, 360, 300), 4.3, .06, 0); p(mig([('m', .4, 300, 280)]), 2.7, .10, 0); p(don([('m', .16, 118, 124), ('i', .14, 130, 134), ('g', .04, 128, 128), ('a', .30, 130, 96)], ronco=.2), 5.30, .20, z, .3)
    elif c == 'Muerte':
        p(np.tanh(mix(clang_(.75), porrazo(1.6))*1.2), .03, .66, .1, .3); p(ay_(.9), .06, .46, z); [p(paso_h(k), .60 + .30*k, .28, z) for k in range(4)]; p(don([('u', .3, 130, 146), ('o', .5, 144, 100)], ronco=.35), .80, .34, z); p(uf_(), 1.50, .26, z); p(madera_(.9), 2.54, .34, .3, .3); p(np.tanh(mix(bonc(.55), caida()*.8, tierra()*.4)*1.35), 2.24, .95, z, .45); p(castanea(8, .07, 4), 2.32, .26, z); p(rueda_h(.9, 2, 1.4)*.6, 2.40, .16, z); p(patas_(.4, 12), 2.40, .16, mi); p(eh_(), 2.86, .30, mi, .3); p(suspira_(.9), 3.30, .30, z, .4)
        p(slurp(.40)*.8, 4.28, .26, z, .3); p(tobogan(240, 330, .5, .04, 4), 4.30, .12, z); p(slurp(.36)*.8, 4.94, .24, z, .3); p(lame_()*.7, 5.34, .36, mi, .4); p(mig([('m', .14, 330, 350), ('m', .16, 350, 326)]), 5.44, .34, mi, .4); p(don([('m', .26, 118, 124), ('i', .16, 126, 128), ('g', .04, 124, 124), ('a', .50, 124, 88)], ronco=.26), 5.80, .66, z, .5); p(clanc_()*.8, 6.38, .60, z, .5); p(suspira_(.8), 6.52, .0, z); p(lloro_m(.5), 6.78, .38, mi, .5); p(papel(.24), 6.86, .26, 0, .4); p(lata(520, .3), 7.44, .18, 0, .4); p(madera_(.8)*.6, 7.84, .20, 0, .4); p(aupa(), 7.94, .38, 0, .45); p(castanea(5, .05, 6), 8.10, .16, 0, .4); [p(patas_(.30, 12, 700), 8.50 + .34*k, .16, 0, .4) for k in range(6)]; p(luz_(1.4, 1), 6.9, .14, 0, .6)
def olfa_(): return une_((CM.inhala(.12), 0, 1), (CM.inhala(.12), .17, 1), (CM.inhala(.18), .34, 1.1))
def lloro_(seg=.5): return don([('u', seg*.5, 150, 170), ('u', seg*.5, 168, 120)], 1.0, .2)
def crece_f(seg=1.2): n, t = T(seg); f = barrido(seg, 220, 660, 1.4); return pico((sen(f) + .4*sen(1.5*f) + .2*sen(2*f))*np.linspace(.2, 1, n)*np.minimum(t/.05, 1)*np.minimum((seg - t)/.05, 1).clip(0, 1))
def relincho():
    """Setenta y dos hormigas haciendo de caballo, lo mejor que pueden."""
    q = []; r = R_(11)
    for i in range(7): f = float(r.uniform(.86, 1.16)); q.append((pico(CM.habla([('i', .10, 620*f, 860*f), ('i', .12, 860*f, 700*f), ('i', .10, 760*f, 620*f), ('e', .10, 660*f, 540*f), ('e', .16, 560*f, 400*f)], float(r.uniform(1.3, 1.7)), .2, .5)), float(r.uniform(0, .07)), float(r.uniform(.5, 1))))
    x = une_(*q); t = np.arange(len(x))/SR; return pico(x*(.62 + .38*np.sin(2*np.pi*15*t)))

# ------------------------------------------------------------------------------ música del torneo (sol mayor de fanfarria; re dórico para las tonteras y la pelea)
@functools.lru_cache(4096)
def laud(f, dur, vel=.8): return punteo(f, max(.25, dur*1.3), vel, brillo=.9)
@functools.lru_cache(4096)
def fagot(f, dur, vel=.8):
    """Fagot de juguete: dos lengüetas, seco y con algo de nariz."""
    n, t = T(dur + .05); v = 1 + .006*np.sin(2*np.pi*5.2*t)*np.minimum(t/.2, 1); ph = 2*np.pi*np.cumsum(f*v)/SR; x = sum(a*np.sin(k*ph) for k, a in ((1, .7), (2, 1.0), (3, .85), (4, .5), (5, .42), (6, .22), (7, .15))); return paso_bajo(x*np.minimum(t/.018, 1)*np.exp(-t/(dur*1.1))*np.minimum((dur + .05 - t)/.05, 1).clip(0, 1), 1700)*vel*.30
@functools.lru_cache(4096)
def trompeta(f, dur, vel=.8): x = metal(f, dur, vel, **{}); return x
AC = dict(G=(7, 11, 2), C=(0, 4, 7), D=(2, 6, 9), Em=(4, 7, 11), Am=(9, 0, 4), Dm=(2, 5, 9), F=(5, 9, 0), Bm=(11, 2, 6), A=(9, 1, 4)); BAJ = dict(G=43, C=36, D=38, Em=40, Am=45, Dm=38, F=41, Bm=47, A=45)
def _voc(n, desde, k=3):
    P_, m, o = AC[n], desde, []
    while len(o) < k:
        if m % 12 in P_: o.append(m)
        m += 1
    return o
PROG = dict(fanfarria=['G', 'G', 'C', 'D', 'G', 'Em', 'C', 'G'], final=['G', 'Em', 'C', 'D', 'G', 'Em', 'C', 'G'], danza=['Dm', 'Dm', 'C', 'Dm', 'F', 'C', 'Am', 'Dm'], carga=['Dm', 'C', 'F', 'C', 'Dm', 'Am', 'G', 'Dm'], bufon=['Dm', 'G', 'Dm', 'A', 'Dm', 'G', 'A', 'Dm'], nana=['G', 'D', 'Em', 'C', 'G', 'D', 'C', 'G'])
FANFA = [[('G4', 0, .9), ('G4', 1, .3), ('G4', 1.33, .3), ('G4', 1.67, .3), ('B4', 2, .9), ('D5', 3, .9)], [('G5', 0, 1.8), ('D5', 2, .9), ('B4', 3, .9)], [('C5', 0, .9), ('C5', 1, .3), ('C5', 1.33, .3), ('C5', 1.67, .3), ('E5', 2, .9), ('G5', 3, .9)], [('F#5', 0, 1.4), ('E5', 1.5, .4), ('D5', 2, 1.8)],
         [('G5', 0, .9), ('F#5', 1, .4), ('E5', 1.5, .4), ('D5', 2, .9), ('B4', 3, .9)], [('E5', 0, 1.4), ('D5', 1.5, .4), ('B4', 2, 1.8)], [('C5', 0, .4), ('D5', .5, .4), ('E5', 1, .9), ('D5', 2, .4), ('C5', 2.5, .4), ('A4', 3, .9)], [('G4', 0, .9), ('B4', 1, .4), ('A4', 1.5, .4), ('G4', 2, 1.8)]]
DANZA = [[('D5', 0, .9), ('D5', 1, .4), ('E5', 1.5, .4), ('F5', 2, .4), ('E5', 2.5, .4), ('D5', 3, .9)], [('A4', 0, .9), ('A4', 1, .4), ('B4', 1.5, .4), ('C5', 2, .4), ('B4', 2.5, .4), ('A4', 3, .9)], [('G4', 0, .4), ('A4', .5, .4), ('C5', 1, .9), ('E5', 2, .4), ('D5', 2.5, .4), ('C5', 3, .9)], [('D5', 0, .9), ('A4', 1, .9), ('D5', 2, 1.8)],
         [('F5', 0, .9), ('F5', 1, .4), ('G5', 1.5, .4), ('A5', 2, .4), ('G5', 2.5, .4), ('F5', 3, .9)], [('E5', 0, .9), ('C5', 1, .4), ('D5', 1.5, .4), ('E5', 2, 1.8)], [('C5', 0, .4), ('D5', .5, .4), ('E5', 1, .4), ('F5', 1.5, .4), ('E5', 2, .4), ('D5', 2.5, .4), ('C#5', 3, .9)], [('D5', 0, .9), ('A4', 1, .4), ('F4', 1.5, .4), ('D4', 2, 1.8)]]
BUFON = [[('D3', 0, .4), ('F3', 1, .4), ('A3', 2, .4), ('F3', 3, .4)], [('G3', 0, .4), ('B3', 1, .4), ('A3', 2, .4), ('G3', 3, .4)], [('F3', 0, .4), ('E3', .5, .4), ('D3', 1, .8), ('A2', 2.5, .4), ('D3', 3, .6)], [('C#3', 0, .4), ('E3', 1, .4), ('A3', 2, .8)]]
NANA = [[('B4', 0, 1.8), ('D5', 2, .9)], [('A4', 0, 1.8), ('F#4', 2, .9)], [('G4', 0, .9), ('A4', 1, .9), ('B4', 2, .9)], [('E5', 0, 1.8), ('C5', 2, .9)], [('D5', 0, 1.8), ('B4', 2, .9)], [('A4', 0, .9), ('B4', 1, .9), ('A4', 2, .9)], [('G4', 0, .9), ('E4', 1, .9), ('A4', 2, .9)], [('G4', 0, 2.6)]]
def musica(Z, t0, t1, tipo, vol, paso=None, desde=0):
    """tipo: fanfarria, danza (pelea), carga (galope), bufon, nana o final. t0 cae en el primer pulso; desde: en qué compás arranca."""
    P_ = paso or dict(fanfarria=.46, danza=.345, carga=.40, bufon=.40, nana=.54, final=.62)[tipo]; comp = dict(nana=3, carga=2)[tipo] if tipo in ('nana', 'carga') else 4; k = 0
    while t0 + k*comp*P_ < t1 - .05:
        b = t0 + k*comp*P_; c = (k + desde) % 8; ac = PROG[tipo][c]; A = _voc(ac, 55); B_ = BAJ[ac]
        def n(inst, m, a, d, v, lado=0.0, eco=.22, **q):
            if b + a*P_ < t1 - .02: Z.poner(inst(frec(m), min(d*P_, t1 - b - a*P_ + .05), .8, **q), b + a*P_, v*vol, lado, eco)
        def g(x, a, v, lado=0.0, eco=.12):
            if b + a*P_ < t1 - .02: Z.poner(x, b + a*P_, v*vol, lado, eco)
        if tipo == 'fanfarria':
            for a, v in ((0, 1), (2, .8), (3, .6)): g(timpani(65.4 if ac in ('C', 'G') else 73.4, .9), a, .40*v, 0, .15)
            for a, v in ((1, 1), (1.33, .5), (1.67, .5), (3, .9), (3.5, .6)): g(caja(.6), a, .20*v, .10, .16)
            n(bajo, B_, 0, 1.8, .34, 0, .05); n(bajo, B_ + 7, 2, 1.8, .30, 0, .05); [n(cuerdas, m, 0, 3.9, .10, .2, .4) for m in A]
            for q, a, d in FANFA[c]: m = nota(q); n(metal, m, a, d*.96, .42, -.12, .30); n(metal, _bajo_acorde(m, ac), a, d*.92, .24, .20, .30); n(metal, m - 12, a, d*.92, .13, .05, .3)
            if c in (0, 4): g(crash(.5), 0, .18, .2, .3)
        elif tipo == 'danza':
            for a, v in ((0, 1), (1.5, .6), (2, .85), (3.5, .5)): g(bombo(.85), a, .46*v, 0, .05)
            for a, v in ((.5, .5), (1, 1), (1.5, .5), (2.5, .5), (3, 1), (3.5, .6)): g(pandero(.6), a, .22*v, .28, .10)
            for a, v in ((1, 1), (3, 1), (3.75, .5)): g(caja(.7), a, .20*v, .05, .14)
            for a, m in ((0, 0), (1, 7), (2, 0), (3, 7)): n(bajo, B_ + m, a, .8, .42, 0, .04)
            for a in np.arange(0, 4, .5): [n(laud, m + 12, float(a), .4, .10 if a % 1 else .15, -.26, .2) for m in A[:2 + (a % 1 == 0)]]
            for q, a, d in DANZA[c]: n(flauta, nota(q), a, d*.94, .30, .14, .28); n(laud, nota(q), a, d, .30, -.10, .25); n(fagot, nota(q) - 24, a, d*.9, .24, 0, .15)
            if c >= 4: [n(metal, nota(q) - 12, a, d*.92, .20, .24, .24) for q, a, d in DANZA[c]]
            if c in (0, 4): g(crash(.4), 0, .15, .2, .3)
            if c % 4 == 3: [g(timbal(120 - 12*q, .9), 3 + .25*q, .28, -.3 + .2*q, .15) for q in range(4)]
        elif tipo == 'carga':          # 6/8: cada pulso, tres corcheas
            for a in (0, 1): g(timpani(73.4 if a == 0 else 65.4, .9), a, .44, 0, .14); g(caja(.7), a + 2/3, .18, .08, .12); g(caja(.8), a + 1/3, .10, .08, .12); g(bombo(.9), a, .44, 0, .04)
            for i in range(6): n(bajo, B_ + (0, 0, 7, 0, 7, 12)[i], i/3, .30, .34 if i % 3 == 0 else .22, 0, .03); [n(cuerdas, m, i/3, .26, .14, -.2, .2) for m in A]
            m0 = (('D5', 'D5', 'E5', 'F5'), ('E5', 'E5', 'D5', 'C5'), ('F5', 'F5', 'G5', 'A5'), ('G5', 'E5', 'C5', 'E5'), ('D5', 'D5', 'E5', 'F5'), ('E5', 'C5', 'E5', 'A5'), ('G5', 'F5', 'D5', 'B4'), ('D5', 'A4', 'D5', 'D5'))[c]
            for q, a, d in zip(m0, (0, 2/3, 1, 5/3), (.62, .30, .62, .30)): n(metal, nota(q), a, d, .40, .10, .26); n(metal, _bajo_acorde(nota(q), ac), a, d, .22, -.2, .26)
            if c % 4 == 0: g(crash(.5), 0, .18, .2, .3)
        elif tipo == 'bufon':
            for a in (0, 2): n(pizz, B_ + 12, a, .5, .34, 0, .1)
            for a in (1, 3): [n(pizz, m + 12, a, .3, .15, .22, .2) for m in A]; g(madera(620, .1), a, .15, -.3, .2)
            for q, a, d in BUFON[c % 4]: n(fagot, nota(q), a, d, .62, -.08, .16)
            if c % 2: [n(pizz, m + 24, a, .3, .13, .2, .3) for m, a in zip(A, (1.5, 2.5, 3.5))]
        elif tipo == 'nana':
            [n(laud, m, a, 1.4, .24, .18, .45) for m, a in zip(A, (0, 1, 2))]; n(cuerdas, B_ + 12, 0, 3, .13, 0, .5)
            for q, a, d in NANA[c]: n(flauta, nota(q), a, d, .22, -.1, .5); n(campana, nota(q) + 12, a, d, .10, .15, .55)
        elif tipo == 'final':          # la misma fanfarria con que lo presentan, muy lenta y sin trompetas
            n(cuerdas, B_ + 12, 0, 4, .20, 0, .5); [n(cuerdas, m, 0, 4, .12, .1, .5) for m in A]; n(coro, A[0] + 12, 0, 4, .08, -.1, .6)
            for a, i in ((0, 0), (1, 1), (2, 2), (3, 1)): n(laud, A[i], a, 1.2, .20, .2, .45)
            for q, a, d in [q for q in FANFA[c] if q[1] not in (1.33, 1.67)]: n(flauta, nota(q), a, d, .26, .05, .5); n(campana, nota(q), a, d, .15, -.1, .55)
        k += 1
def _bajo_acorde(m, ac):
    """La segunda voz: la nota del acorde que queda justo abajo."""
    q = m - 3
    while q % 12 not in AC[ac]: q -= 1
    return q

CRAC = dict(Lanzazo=.40, Escudazo=.55, Colazo=.60, Justa=.75, Rodada=.50, Topo=.70, Catapulta=.80, Molinete=.40, Guantazo=.35, Lenguazo=.30, Colonia=.30, Lluvia=.35, Estandarte=.45, Muralla=.45, Caballo=.90, Montura=.75, Titulos=.20)
def pista(video):
    import armadillo_video as V
    pegan = []; GU = V.guiones()[video]; d = [V.cuadros_de(e)/V.FPS for e in GU]; t0 = np.concatenate([[0], np.cumsum(d)]); total = float(t0[-1]); S, M = Mezcla(total + .4, False), Mezcla(total + .4, False); calla = []
    for i, e in enumerate(GU):
        f = al_video(e); c = e['clip']
        def p(x, t, v=.5, lado=0.0, eco=.20):
            a = f(t)
            if -.05 < a < d[i] - .03 and v > 0: a = max(0.0, a); q = int((d[i] - a + (.7 if i == len(GU) - 1 else .45))*SR); x = np.asarray(x, float)[:q].copy(); m = min(int(.05*SR), len(x)); x[-m:] *= np.linspace(1, 0, m); S.poner(x, float(t0[i]) + a, v, lado, eco)
        efectos(p, c)
        for h in K.GOLPES.get(c, ()):          # el crujido del golpe, que es lo único que se oye en el parlante de un teléfono; la música se agacha un instante
            pegan.append((float(t0[i]) + f(h), .62 if c in CRAC else .30)); p(crac(int(h*100) % 7), h, CRAC[c], .12, .10) if c in CRAC else None
    j = {}; [j.setdefault(e['clip'], i) for i, e in enumerate(GU)]; s = lambda c, x=0.0: float(t0[j[c]]) + al_video(GU[j[c]])(x); z = lambda c: float(t0[j[c] + 1]); mu = lambda a, b, tipo, v, **k: musica(M, a, b, tipo, v, **k)
    if video == 'ataques':
        mu(.10, s('Te_vio', .50), 'fanfarria', .95); mu(s('Te_vio', 1.66), z('Te_vio'), 'bufon', .55, paso=.24); mu(s('Lanzazo'), s('Justa', 1.00), 'danza', .70); mu(s('Justa', 1.50), s('Justa', 2.90), 'carga', .74, paso=.352); mu(s('Justa', 2.96), z('Justa'), 'bufon', .66, paso=.30)
        mu(s('Rodada'), s('Rodada', 3.30), 'danza', .66, desde=4); mu(s('Rodada', 3.62), z('Rodada'), 'bufon', .60, paso=.28); mu(s('Topo'), s('Topo', .86), 'danza', .66); mu(s('Topo', 1.02), s('Topo', 1.90), 'bufon', .62, paso=.17); mu(s('Topo', 2.46), s('Catapulta', .70), 'danza', .66, desde=4); mu(s('Catapulta', 2.90), s('Catapulta', 4.10), 'bufon', .60, paso=.30); mu(s('Catapulta', 4.12), s('Guantazo', 1.40), 'danza', .66)
        mu(s('Guantazo', 1.84), z('Guantazo'), 'danza', .60, desde=5); mu(s('Titulos', .56), s('Titulos', 2.00), 'bufon', .62, paso=.36); mu(s('Titulos', 2.30), s('Titulos', 3.58), 'bufon', .44, paso=.62, desde=2); mu(s('Lenguazo'), s('Lenguazo', .60), 'danza', .62); mu(s('Lenguazo', 2.02), z('Lenguazo'), 'bufon', .56, paso=.33); mu(s('Colonia', .54), s('Colonia', 2.84), 'bufon', .80, paso=.23); mu(s('Colonia', 2.98), s('Lluvia', .42), 'danza', .62, desde=2)
        mu(s('Lluvia', .86), s('Estandarte', 1.50), 'danza', .66, desde=4); mu(s('Estandarte', 1.90), z('Estandarte'), 'fanfarria', .62, paso=.40); mu(s('Muralla', 1.36), z('Muralla'), 'danza', .66, desde=4); mu(s('Caballo', .62), s('Caballo', 2.62), 'fanfarria', .62, paso=.50, desde=2); mu(s('Caballo', 3.38), s('Caballo', 5.00), 'carga', 1.0, paso=.40)
        mu(s('Caballo', 6.62), s('Caballo', 7.36), 'final', .60, paso=.37); mu(s('Caballo', 7.50), z('Caballo'), 'bufon', .80, paso=.19); mu(s('Montura', .20), s('Montura', .60), 'bufon', .55, paso=.20); mu(s('Montura', 1.62), s('Montura', 4.10), 'carga', .86, paso=.38); mu(s('Montura', 4.44), total, 'fanfarria', .90, desde=6, paso=.34)
        calla.append((s('Caballo', 5.02), s('Caballo', 5.34), .55, 1.0))
    else:
        mu(.10, z('Caminar_loop'), 'fanfarria', .95); mu(s('Correr_loop'), z('Correr_loop'), 'carga', .84, paso=.35); mu(s('Reverencia', .10), s('Reverencia', 1.18), 'fanfarria', .56, desde=4, paso=.36); mu(s('Reverencia', 2.30), z('Reverencia'), 'bufon', .60, paso=.34); mu(s('La_lengua', .10), s('La_lengua', 2.94), 'bufon', .78, paso=.355); mu(s('La_lengua', 4.42), z('La_lengua'), 'bufon', .66, paso=.32); mu(s('Pule', .10), z('Pule'), 'danza', .50, paso=.40)
        mu(s('Aceite', .05), s('Aceite', .58), 'fanfarria', .56, paso=.26); mu(s('Aceite', 1.0), s('Aceite', 2.58), 'bufon', .62, paso=.40); mu(s('Aceite', 2.76), z('Aceite'), 'danza', .70, paso=.32); mu(s('Susto', .05), s('Susto', .93), 'nana', .60, paso=.44); mu(s('Susto', 2.94), z('Susto'), 'bufon', .60, paso=.33); mu(s('Nombra_a_Miga', .20), s('Nombra_a_Miga', 4.44), 'final', .92, paso=.565); mu(s('Nombra_a_Miga', 4.46), z('Nombra_a_Miga'), 'fanfarria', .56, desde=7, paso=.36); mu(s('Ensalada', .05), s('Ensalada', 4.42), 'bufon', .76, paso=.364); mu(s('Ensalada', 4.70), z('Ensalada'), 'bufon', .60, paso=.24, desde=2)
        mu(s('Victoria', .56), s('Victoria', 3.14), 'fanfarria', 1.0, paso=.36, desde=0); mu(s('Victoria', 3.60), z('Victoria'), 'bufon', .60, paso=.33); mu(s('Golpe_fuerte', .66), z('Golpe_fuerte'), 'bufon', .66, paso=.26); mu(s('Aturdido_loop'), z('Aturdido_loop'), 'bufon', .60, paso=.45); mu(s('Duerme_loop'), z('Duerme_loop'), 'nana', 1.0, paso=.50); mu(s('Muerte', 3.10), total, 'final', 1.0, paso=.60)
    ir = respuesta_sala(1.2, .5, 9); out = []
    for Z in (S, M): moj = np.array([signal.oaconvolve(Z.envio[c], ir[c])[:Z.n] for c in range(2)]); out.append(Z.seco + moj*.85)
    sfx, mus = out; am = ambiente_liza(total + .4)[:, :sfx.shape[1]]; e = paso_bajo(np.abs(sfx).max(0), 6); du = 1/(1 + np.clip(e, 0, 1)*2.3); n = sfx.shape[1]; g1, g2 = np.ones(n), np.ones(n); t = np.arange(n)/SR
    for a, b, q1, q2 in calla: k = np.clip((t - a)/.10, 0, 1)*np.clip((b - t)/.25, 0, 1); g1 *= 1 - k*(1 - q1); g2 *= 1 - k*(1 - q2)
    for h, q in pegan: k = (t >= h)*np.exp(-np.clip(t - h, 0, None)/.13); du *= 1 - q*k
    x = sfx*.95*g2 + (mus*du*.95 + am*1.0*(.4 + .6*du))*g1; n = int(total*SR); x = x[:, :n]; t = t[:n]; x = x*np.minimum(1, (total - t)/.7).clip(0, 1)*np.minimum(1, t/.25); return dominar(paso_alto(x, 32), -16.5, .82)
def ambiente_liza(total, sem=6):
    """El patio al atardecer: viento en los pendones, el fuego de los braseros y una golondrina de vez en cuando."""
    n = int(total*SR); r = R_(sem); t = np.arange(n)/SR; o = []
    for c in range(2):
        w = paso_banda(ruido(n, sem + c), 160, 620)*(.5 + .5*np.sin(2*np.pi*t/7.3 + c)**2)*.030; f = paso_banda(ruido(n, sem + 7 + c), 90, 420)*.020; k = np.zeros(n)
        for _ in range(int(total*5)): i = int(r.uniform(0, n - 900)); m = 420; k[i:i + m] += r.normal(0, 1, m)*np.exp(-np.arange(m)/60)*float(r.uniform(.2, 1))
        o.append(w + f + paso_banda(k, 900, 5200)*.018)
    a = np.array(o)
    for _ in range(int(total/6)): x = pajaro(int(r.integers(0, 3)))*.022; i = int(r.uniform(0, max(1, n - len(x)))); m = min(len(x), n - i); a[int(r.integers(0, 2)), i:i + m] += x[:m]
    return a
def junta(video, salida, crf=28):          # 28: se ve bien y pesa poco para mandarlo al teléfono
    import armadillo_video as V
    GU = V.guiones()[video]; l = f'{V.OUT}/{video}.txt'; open(l, 'w').writelines(f"file '{V.OUT}/{video}_{i:02d}.mp4'\n" for i in range(len(GU))); w = f'{V.OUT}/{video}.wav'; x = pista(video); guardar(x, w); tmp = salida.replace('.mp4', '.tmp.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', l, '-i', w, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', str(crf), '-pix_fmt', 'yuv420p', '-af', 'aresample=192000,alimiter=limit=.79:level=0:attack=2:release=60,aresample=48000', '-c:a', 'aac', '-b:a', '224k', '-movflags', '+faststart', '-shortest', tmp], check=True); os.replace(tmp, salida); print(salida, round(x.shape[1]/SR, 2), 's', round(os.path.getsize(salida)/1e6, 1), 'MB')
def mide(video, wav):
    """Lo que no se puede escuchar, se mide: cuánto sobresale cada golpe del promedio de su escena, con todo y en el parlante de un teléfono (sobre 250 Hz). Menos de 3 dB no se nota."""
    from scipy.io import wavfile
    import armadillo_video as V
    sr, x = wavfile.read(wav); x = x.T.astype(float); x /= 32768.0 if np.abs(x).max() > 4 else 1.0; y = signal.sosfiltfilt(signal.butter(4, 250, 'high', fs=sr, output='sos'), x)
    GU = V.guiones()[video]; t0 = np.concatenate([[0], np.cumsum([V.cuadros_de(e)/V.FPS for e in GU])]); db = lambda z, a, b: 20*math.log10(math.sqrt((z[:, int(a*sr):int(b*sr)]**2).mean()) + 1e-9)
    for i, e in enumerate(GU):
        f = al_video(e); g = K.GOLPES.get(e['clip'], ()); mx = lambda z, h: max(db(z, t0[i] + f(h) + a, t0[i] + f(h) + a + .03) for a in (0, .02, .04, .06)) - db(z, t0[i], t0[i + 1])
        print(f"{t0[i]:6.2f} s  {e['clip']:22s} {db(x, t0[i], t0[i + 1]):6.1f} dB  golpes:", ' '.join(f'{h:.2f} s {mx(x, h):+.0f}/{mx(y, h):+.0f}' for h in g) or '-')
if __name__ == '__main__':
    if sys.argv[1] == 'mide': mide(*sys.argv[2:4])
    elif sys.argv[1] in ('ataques', 'vida'): guardar(pista(sys.argv[1]), os.path.abspath(sys.argv[2]))
    else: Z = Mezcla(12, False); efectos(lambda x, t, v=.5, lado=0.0, eco=.16: Z.poner(np.asarray(x, float), max(0, t), v, lado, eco) if v > 0 else None, sys.argv[1]); guardar(Z.seco*.8, os.path.abspath(sys.argv[2]))
