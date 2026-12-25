"""Sonido de los videos del Caracol ermitaño: la campana del templo, tejas y bisagras, barro, baba, fuegos fatuos, su voz de viejo, la vocecita de Ratito
y una música propia de pantano: koto, flauta de caña, taiko y palo de rezo, que se vuelve pelea, travesura, canción de cuna o baile según lo que pase.
El gato se queja con sus propios sonidos del juego. En «La hora del silencio» de verdad no suena NADA.

Lo usa caracol_video.py junta. Escuchar una escena sola: python3 herramientas/caracol_sonido.py Campanazo salida.wav
Medir si cada golpe se oye en un teléfono: python3 herramientas/caracol_sonido.py ataques pista.wav; python3 herramientas/caracol_sonido.py mide ataques pista.wav
"""
import math, os, subprocess, sys
import numpy as np
from scipy import signal
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); sys.path.insert(0, os.path.join(AQUI, 'audio')); RAIZ = os.path.dirname(AQUI)
from sinte import *
from ardilla_sonido import *
from comando_sonido import une_, porrazo, trapo, caida, tela, crac_, redoble
from zorrillo_sonido import plaf, gas, fuego, pst, forma, en, N_, R_, pssh
from piloto_sonido import al_video
import cangrejo_maestro_sonido as CM
import caracol_ataques as K
CM.FON.update(l=(360, 1300, 2700, .62, .0, 3000, 3000), x=(300, 1700, 2600, .0, 1.0, 3300, 2600), d=(230, 1500, 2500, .38, .0, 3000, 3000), p=(260, 900, 2300, .10, .0, 3000, 3000), j=(500, 1500, 2500, .10, .9, 2300, 2400))
G = K.GOLPES
def fin_(x, seg=.03): x = np.array(x, float); m = min(len(x), int(seg*SR)); x[-m:] *= np.linspace(1, 0, m); return x

# ------------------------------------------------------------------------------ Siglo: viejo, lento, de nariz y con algo de agua en la garganta
def siglo(tx, k=1.0, ronco=.34, viejo=1.0, gar=.77):
    x = CM.habla([(f, s, a*k, b*k) for f, s, a, b in tx], gar, ronco, viejo); t = np.arange(len(x))/SR; return pico(x*(1 + .10*np.sin(2*np.pi*13*t + 1.5*np.sin(2*np.pi*2.1*t))))
def mm(a=112, b=86, seg=.5, c=None): return siglo([('m', seg*.45, a, (a + b)/2 if c is None else c), ('m', seg*.55, (a + b)/2 if c is None else c, b)])
def hm(): return siglo([('j', .05, 110, 112), ('m', .16, 118, 92)])
def uf(seg=.5): return pico(mix(siglo([('u', .10, 122, 116), ('j', seg - .10, 110, 90)])*.8, CM.exhala(seg)*.5))
def ay(): return siglo([('a', .16, 168, 176), ('i', .20, 168, 104)], ronco=.5)
def ough(): return siglo([('o', .10, 176, 150), ('u', .16, 146, 96)], ronco=.7)
def shhh(seg=.8, v=1.0): n = int(seg*SR); t = np.arange(n)/SR; x = paso_banda(ruido(n, 5), 2100, 6200) + .5*paso_banda(ruido(n, 6), 1100, 2300); return pico(x*np.minimum(t/.05, 1)*np.minimum((seg - t)/.16, 1).clip(0, 1)*(1 + .10*np.sin(2*np.pi*21*t)))*v
def silencio_():
    """¡SI-LEN-CIOOO! El grito más fuerte del pantano: tres gargantas a la vez y saturado."""
    tx = [('s', .075, 200, 220), ('i', .105, 236, 252), ('l', .045, 256, 262), ('e', .150, 276, 290), ('n', .060, 286, 284), ('s', .085, 280, 280), ('i', .055, 292, 300), ('o', .50, 312, 214)]
    a = siglo(tx, 1.0, .75, .6, .84); b = siglo(tx, .5, .9, .8, .74); c = siglo(tx, 1.013, .9, .9, .90); n = min(len(a), len(b), len(c)); return pico(np.tanh((a[:n] + .75*b[:n] + .55*c[:n])*2.1))
def perdon(): return siglo([('p', .035, 118, 120), ('e', .10, 122, 116), ('r', .055, 114, 112), ('d', .05, 110, 112), ('o', .20, 118, 104), ('n', .22, 102, 78)], ronco=.18)
def ahh(seg=.7): return siglo([('a', seg*.35, 104, 118), ('a', seg*.65, 116, 78)], ronco=.2)
def canta(notas, paso):
    """Tararea bajito con la nariz: (nota, tiempo, largo)."""
    return une_(*[(siglo([('m', d*paso*.3, N_(q)*.97, N_(q)), ('u', d*paso*.7, N_(q), N_(q)*.985)], ronco=.12, viejo=.7), a*paso, .9) for q, a, d in notas])
def sorbe(): n = int(.52*SR); t = np.arange(n)/SR; return pico(paso_banda(ruido(n, 4), 900, 4200)*(t/.52)**1.2*(.55 + .45*np.sign(np.sin(2*np.pi*(34 + 30*t)*t)))*np.minimum((.52 - t)/.02, 1))
def ronca(k=0): return CM.ronca(k)*.9

# ------------------------------------------------------------------------------ Ratito: una babosa chica con mucha energía
def rati(tx, k=1.0): return pico(CM.habla([(f, s, a*k, b*k) for f, s, a, b in tx], 1.62, .04, 0.0))
def hola(): return rati([('o', .11, 560, 640), ('l', .05, 650, 660), ('a', .20, 720, 560)])
def ji(n=3, f=1.0, cada=.10): return une_(*[(rati([('j', .025, 700, 700), ('i', .060, 820*f*(1 - .05*i), 720*f*(1 - .05*i))]), i*cada, 1 - .10*i) for i in range(n)])
def yuju(seg=.55): return rati([('i', .08, 620, 760), ('u', .12, 800, 900), ('u', seg - .20, 960, 760)])
def aaa(seg=.45): return rati([('a', seg*.4, 700, 940), ('a', seg*.6, 940, 820)])
def oh_(): return rati([('o', .16, 620, 480)])
def pii(): return pico(chillido(1500, 2100, .09, .05))
def bosteza_(): return rati([('a', .22, 480, 640), ('a', .26, 640, 420)])
def tirita(seg=1.0): n = int(seg*SR); t = np.arange(n)/SR; x = rati([('e', seg, 640, 600)]); n = min(n, len(x)); return pico(x[:n]*(.5 + .5*np.sin(2*np.pi*13*t[:n]))**2)*.8
def patitas(seg, hz=11): return une_(*[(pop(620 + 70*(i % 3), .035)*.6, i/hz, 1.0) for i in range(int(seg*hz))])

# ------------------------------------------------------------------------------ el templo
def tolon(f=330, seg=2.4, v=1.0):
    """La campana: bronce chico, cascado y con mucho carácter."""
    n, t = T(seg); x = sum(a*np.sin(2*np.pi*f*r*t*(1 + d) + p)*np.exp(-t/(c*seg*.42)) for r, a, c, d, p in ((.5, .42, 1.3, 0, 0), (1, 1.0, 1.0, 0, .4), (1.005, .55, .95, 0, 1.0), (1.19, .56, .80, 0, .2), (1.51, .40, .66, 0, .7), (2.0, .72, .62, 0, .1), (2.52, .40, .46, 0, .9), (3.01, .40, .42, 0, .3), (4.17, .32, .34, 0, .5), (5.43, .24, .26, 0, .2), (6.79, .18, .20, 0, .8), (8.21, .13, .15, 0, .4), (10.9, .08, .09, 0, .1))); toque = metalico(f*6.4, .20, (1, 1.4, 2.1), 18)*.35; return pico(mix(x*np.minimum(t/.0012, 1), toque))*v
def cruje(seg=.5, f=640, sem=2):
    """Madera vieja que se queja: tirones de resina."""
    n, t = T(seg); r = R_(sem); y = np.zeros(n); a = 0.0
    while a < seg - .01: x = madera(f*r.uniform(.8, 1.35), .05)*r.uniform(.35, 1); i = int(a*SR); y[i:i + len(x)] += x[:n - i]; a += r.uniform(.012, .055)*(1 + .6*math.sin(a*9))
    return pico(paso_banda(y, 260, 4200)*np.minimum(t/.03, 1)*np.minimum((seg - t)/.05, 1).clip(0, 1))
def bisagra(seg=.45, f0=620, f1=940): n, t = T(seg); f = barrido(seg, f0, f1, 1.2)*(1 + .035*np.sin(2*np.pi*17*t)); g = .5 + .5*np.sign(np.sin(2*np.pi*(38 + 14*np.sin(2*np.pi*3*t))*t)); return pico(paso_banda((sen(f) + .5*sen(2.02*f) + .3*sen(3.1*f))*(.35 + .65*g), 400, 5200)*np.minimum(t/.05, 1)*np.minimum((seg - t)/.05, 1).clip(0, 1))
def tejas(n=6, seg=.3, sem=1): r = R_(sem); return une_(*[(pico(mix(madera(r.uniform(1050, 1900), .05), metalico(r.uniform(1800, 2900), .07, (1, 1.7), 40)*.3)), float(q), float(r.uniform(.4, 1))) for q in np.sort(r.uniform(0, seg, n))])
def portazo(f=1.0): return pico(mix(golpe_seco(190*f, 62, .20, .9, 2600), madera(230*f, .20)*.9, madera(395*f, .14)*.6, crac_()*.45, pum(120, 40, .30, 800)*.7, en(.03, tejas(7, .22, 4))*.30))
def templo_cae(): return pico(np.tanh(mix(pum(118, 27, .95, 700)*1.3, golpe_seco(150, 38, .34, 1.0, 1700)*1.0, portazo(.8)*.7, en(.02, tejas(16, .55, 8))*.42, en(.05, paso_banda(ruido(int(.7*SR), 4), 120, 1500)*forma(int(.7*SR), .01, .16))*.8)*1.3))
def soga(seg, v0, v1): n, t = T(seg); f = barrido(seg, v0, v1); return pico(paso_banda(ruido(n, 4), 240, 1500)*(np.maximum(0, np.sin(2*np.pi*np.cumsum(f)/SR))**2)*np.linspace(.45, 1, n)*np.minimum((seg - t)/.04, 1).clip(0, 1))
def rueda(seg, v0=2.0, v1=6.0):
    """La concha rodando: retumba, y cada vuelta golpean el alero y las tejas."""
    n, t = T(seg); f = barrido(seg, v0, v1); ph = np.cumsum(f)/SR; x = np.tanh(paso_banda(ruido(n, 9), 45, 260)*(1.2 + np.sin(2*np.pi*ph))*2.6)*.9; y = np.zeros(n)
    for k in range(int(ph[-1]*4)): i = int(np.searchsorted(ph, k/4)); q = mix(golpe_seco(150 + 40*(k % 4 == 0), 70, .07, .8, 1700)*.8, tejas(2, .03, k)*.4); y[i:i + len(q)] += q[:n - i]
    return pico((x + y*.55)*np.minimum(t/.05, 1)*np.minimum((seg - t)/.06, 1).clip(0, 1))

# ------------------------------------------------------------------------------ barro, baba, agua y fatuos
def chap(f=1.0): return pico(mix(plaf(.8*f), golpe_seco(120*f, 46, .14, .5, 900)*.6))
def barrazo(): return pico(np.tanh(mix(plaf(.6), pum(95, 32, .5, 600), en(.04, plaf(.9))*.7, en(.12, une_(*[(plaf(1.1 + .2*i)*.4, .07*i, 1) for i in range(4)]))*.6)*1.2))
def resbala(seg=.6, f0=500, f1=1500): n, t = T(seg); r = R_(7); x = paso_banda(ruido(n, 5), f0, f1)*(.6 + .4*np.sin(2*np.pi*7*t)); y = np.zeros(n); [y.__setitem__(slice(i, i + len(q)), y[i:i + len(q)] + q[:n - i]) for i, q in ((int(a*SR), pop(float(r.uniform(180, 420)), .06)*float(r.uniform(.15, .45))) for a in np.arange(.02, seg - .07, .045))]; return pico((x/np.abs(x).max()*.55 + y)*np.minimum(t/.05, 1)*np.minimum((seg - t)/.08, 1).clip(0, 1))
def pega_(): return pico(mix(resbala(.16, 300, 1100)*.7, en(.09, pop(190, .10)), en(.13, pop(260, .08))*.6))
def gotota(k=0): f = (150, 176, 132, 196, 164, 144, 184, 156, 118)[k % 9]; n, t = T(.5); return pico(mix(sen(f*(1 + 1.5*np.exp(-t/.02) + .9*t))*np.exp(-t/.07), pum(f*.9, 38, .22, 500)*.6, en(.012, paso_banda(ruido(int(.42*SR), 9 + k), 900, 7000)*forma(int(.42*SR), .006, .075))*.8, en(.10, une_(*[(pop(700 + 160*((i*3 + k) % 5), .05), .045*i, .3) for i in range(5)]))*.7))
def burbuja(f=300): n, t = T(.16); return pico(sen(f*(.7 + 1.3*(t/.16)**1.4))*np.minimum(t/.03, 1)*np.minimum((.16 - t)/.012, 1).clip(0, 1))
def hierve(seg=1.4, a=3, b=16):
    """Burbujas que empiezan de a una y terminan todas juntas."""
    r = R_(6); y, t = [], .02
    while t < seg - .1: y.append((burbuja(float(r.uniform(170, 420))), t, float(r.uniform(.25, .8)))); t += 1/float(np.interp(t, (0, seg), (a, b)))
    return une_(*y)
def fatuo(seg=.5, f0=520, f1=900): n, t = T(seg); f = barrido(seg, f0, f1, .8)*(1 + .02*np.sin(2*np.pi*8*t)); return pico((sen(f) + .4*sen(1.5*f) + .3*sen(2.01*f) + 1.0*paso_banda(ruido(n, 3), 700, 3600)*.5)*np.minimum(t/.05, 1)*np.minimum((seg - t)/.14, 1).clip(0, 1))
def fatuo_pega(k=0): return pico(mix(fuu(.30, 300, 2400, .2), pum(150, 60, .22, 900)*.7, campana(N_(('D6', 'F6', 'G6', 'A6')[k % 4]), .6, .6)*.35))
def succion(seg=.55): n, t = T(seg); return pico(paso_banda(ruido(n, 6), 200, 5200)*(t/seg)**3 + .6*sen(barrido(seg, 90, 420, 2.0))*(t/seg)**3)
def explota():
    n, t = T(2.6); r = R_(5); cu = np.tanh(paso_banda(r.standard_normal(n), 40, 1300)*np.exp(-t/.30)*2.8); gr = np.pad(pum(96, 22, 1.5, 420), (0, max(0, n - int(1.5*SR))))[:n]*1.4; br = sum(a*np.sin(2*np.pi*f*t + p)*np.exp(-t/c) for f, a, c, p in ((146.8, .30, .9, 0), (220, .24, .8, 1), (293.7, .20, .7, 2), (440, .12, .5, .5), (587, .09, .5, 1.5))); return pico(np.tanh((cu + gr + br*.9)*1.25))

# ------------------------------------------------------------------------------ el gato, con sus sonidos del juego
_OGG = {}
def del_juego(n, v=1.0, vel=1.0):
    if n not in _OGG:
        c = next((q for q in (os.path.join(r, 'juego/audio/efectos', n + '.ogg') for r in (RAIZ, os.environ.get('JUEGO', RAIZ))) if os.path.exists(q)), None)          # JUEGO = otra copia del repositorio, si esta no trae el audio
        _OGG[n] = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', c, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).astype(float) if c else pico(voz(500, 380, .3, 'iau'))
    x = _OGG[n]; x = np.interp(np.arange(0, len(x) - 1, vel), np.arange(len(x)), x) if vel != 1 else x; return pico(x)*v
def miau(k=0): return del_juego('gato_herido', 1.0, (1.0, 1.10, .92, 1.05)[k % 4])
def maulla(seg=.5, f=1.0): return pico(np.concatenate([voz(500*f, 760*f, seg*.45, 'ia', vib=.01), voz(760*f, 430*f, seg*.55, 'aou', vib=.02)]))
def aire_gato(seg=.6): return pico(maulla(seg, 1.15)*np.linspace(1, .5, int(len(maulla(seg, 1.15)))))
def tos(k=0): return pico(np.concatenate([voz(330 + 20*k, 210, .10, 'ae', ronco=.6), np.zeros(int(.06*SR)), voz(300, 190, .12, 'ae', ronco=.6)]))
def pasos_g(t0, t1, cada=.17): return [(paso_(k % 2, 150), t0 + cada*k) for k in range(int((t1 - t0)/cada) + 1)]

# ------------------------------------------------------------------------------ qué suena en cada escena
def efectos(p, c):
    """p(sonido, segundo del clip, volumen, lado, eco)."""
    g = G.get(c, ()); r, z = .26, -.22; cae = lambda t, v=.75, k=0: (p(caida(), t, v, r), p(chap(), t + .02, .22, r))
    grita = lambda t, v=.30, k=0: p(miau(k), t, v, r)
    if c == 'Idle_loop': p(cruje(.35, 520), .35, .16, z); p(mm(110, 88, .55, 120), 1.15, .34); p(pii(), 1.55, .10, -.3); p(ji(2), 2.45, .13, -.3); p(tejas(3, .2), 2.9, .10, z); p(uf(.6), 3.35, .20)
    elif c == 'Te_vio': p(crac_(), .02, .30, .4); p(tobogan(240, 760, .30, .02, 9), .16, .24); p(oh_(), .30, .20, -.3); p(mm(120, 104, .26, 136), .72, .34); p(tobogan(700, 300, .18, .02, 9), 1.10, .14); p(shhh(.78), 1.42, .55, 0, .3); p(ji(2, 1.1), 1.95, .12, -.3); p(golpe_seco(120, 52, .14, .5, 900), 2.32, .55); p(cruje(.3, 560), 2.30, .2, z); p(hm(), 2.40, .42); p(tin(1568, .5), 2.42, .10)
    elif c == 'Farolazo': h = g[0]; p(cruje(.30, 600), .18, .22, z); p(fuu(.28, 260, 1500, .75), h - .24, .50); p(fatuo(.34, 700, 380), h - .20, .22); p(porrazo(1.1), h, .85, r); p(fatuo_pega(1), h, .42, r); p(tin(1175, .7), h + .02, .22, r); grita(h + .05); p(aaa(.22), h - .02, .12, -.3); p(hm(), h + .40, .26)
    elif c == 'Bigotazo':
        for i, h in enumerate(g): p(fuu(.20, 700, 3800, .7), h - .16, .50, -.1*(-1)**i); p(cachetada(), h, .80 + .1*i, r); p(resbala(.14, 600, 2200), h - .10, .18); grita(h + .04, .26 + .06*i, i)
        p(porrazo(.8), g[1], .55, r); p(ras(.34, 700), g[1] + .06, .30, r); p(ji(3), g[1] + .42, .13, -.3); p(mm(100, 84, .3), g[1] + .55, .26)
    elif c == 'Portazo':
        h = g[0]; p(succion(.30), .10, .22); p(resorte(190, .4), .12, .14); p(portazo(.9), .46, .62, z); p(tejas(5, .3, 3), .52, .16, z); [p(q, t, .16, r) for q, t in pasos_g(.60, 1.08)]; p(maulla(.34, 1.05), 1.10, .20, r); p(cruje(.40, 760, 5), 1.10, .20, z); p(redoble(.32), 1.16, .10, z)
        p(np.tanh(mix(portazo(1.2), pum(140, 36, .6, 900)*.8)*1.5), h, 1.0, 0, .3); p(tin(900, .5), h + .01, .12); grita(h + .03, .42, 1); p(tobogan(420, 1300, .42, .03, 9), h + .06, .13, r); p(aire_gato(.5), h + .22, .16, r); cae(h + .78, .8); p(cruje(.4, 640, 3), h + .35, .15, z); p(ji(4, 1.1), h + .55, .18, -.3); p(mm(116, 92, .34, 128), h + 1.10, .34, z)
    elif c == 'Cuello_de_resorte': h = g[0]; p(estira(.62, 90, 210), .42, .20, z); p(mm(96, 100, .55), .48, .24); p(cruje(.3, 480, 8), .80, .14, z); p(pii(), 1.05, .10, -.3); p(tin(1760, .3), 1.12, .14); p(mix(suelta(), fuu(.16, 500, 4200, .8)), h - .07, .70); p(porrazo(1.6), h, 1.0, r, .25); p(coco(), h, .55, r); grita(h + .04, .36, 2); p(resorte(140, .9), h + .10, .42); p(tobogan(520, 200, .55, .06, 9), h + .28, .12); p(une_(*[(pajaro(i % 3)*.6, i*.17, .8) for i in range(6)]), h + .50, .12, r); p(ay(), h + .62, .26, z)
    elif c == 'Concha_rodante':
        h = g[0]; p(succion(.28), .10, .22); p(portazo(1.0), .42, .5, z); p(cruje(.24, 520), .48, .22, z); p(chap(.8), .72, .55, z); p(rueda(1.05, 1.2, 5.5), .74, .58, -.1); p(yuju(.5), .82, .16, -.2); p(patitas(1.7, 15), .95, .10); p(np.tanh(mix(porrazo(1.6), portazo(.8)*.7)*1.3), h, .95, r); grita(h + .03, .40, 1); p(tobogan(400, 1500, .5, .03, 8), h + .05, .13, r)
        p(rueda(.62, 6.0, 3.0), h + .05, .50, .3); p(chap(1.0), h + .14, .34, .3); cae(h + .92, .85); p(rueda(.72, 3.0, 5.5), 2.06, .48, .1); p(cruje(.3, 460, 4), 2.70, .24, z); p(portazo(.7), 2.88, .50, z); p(bisagra(.2, 700, 1000), 3.08, .12, z); p(siglo([('u', .5, 110, 150), ('o', .55, 150, 96)], ronco=.3, viejo=2.6), 3.42, .34, z); p(une_(*[(pajaro(i % 3)*.6, i*.17, .8) for i in range(7)]), 3.40, .11, z); p(yuju(.45), 2.86, .20, -.2); p(ji(4), 4.20, .16, -.3)
    elif c == 'Templazo':
        h = g[0]; p(chap(.7), .16, .25, z); p(siglo([('u', .34, 98, 128), ('m', .55, 128, 152)], ronco=.55, viejo=1.8), .34, .38, z); p(cruje(.95, 420, 3), .30, .34, z); p(tejas(12, .9, 6), .50, .18, z); p(aaa(.28), .74, .13, -.3); p(fuu(.12, 1800, 300, .7), h - .10, .35); p(templo_cae(), h, 1.0, 0, .35); p(tolon(330, 1.4), h + .02, .22, z); p(barrazo(), h + .03, .42); grita(h + .08, .40, 1); p(tobogan(300, 1300, .7, .03, 7), h + .08, .16, r); p(yuju(.7), h + .22, .20, -.2); cae(h + 1.06, .85); p(ahh(.5), h + .55, .34, z)
    elif c == 'Campanazo':
        h = g[0]; p(tolon(420, .7), .36, .30, z); p(crac_(), .44, .34, z); p(aaa(.25), .46, .15, -.3); p(soga(1.05, 1.6, 5.2), .60, .52); [p(tolon(300, .5), .62 + t, .10 + .04*i) for i, t in enumerate((.35, .62, .82, .97))]; p(fuu(.34, 1500, 260, .75), 1.66, .55, r); p(siglo([('i', .06, 160, 180), ('a', .22, 190, 150)], ronco=.6), 1.70, .32, z); p(maulla(.22, 1.2), 1.60, .18, r)
        p(np.tanh(mix(tolon(262, 2.6)*1.2, tolon(131, 2.6)*.6, pum(130, 34, .6, 800)*1.0)*1.5), h, 1.0, r, .35); p(barrazo(), h + .01, .40, r); p(globo(.18, 300, 900), h + .42, .30, r); p(pop(300, .1), h + .54, .45, r); p(del_juego('hab_aturdido', 1.0), h + .62, .14, r); p(tobogan(700, 1500, .4, .03, 8), 2.58, .10); p(tolon(420, .9), 3.05, .26, z); p(ji(3), 2.75, .15, -.3); p(mm(110, 84, .4), 3.12, .30, z)
    elif c == 'Coletazo': h = g[0]; p(chap(.8), .30, .30, z); p(chap(1.1), .52, .30, z); p(cruje(.22, 520), .70, .18, z); p(fuu(.44, 260, 2100, .72), .84, .60); p(resbala(.40, 300, 1500), .88, .34); p(yuju(.4), .92, .16, -.2); p(np.tanh(mix(barrazo(), porrazo(.8)*.6)*1.3), h, .95, r); p(plaf(.9), h + .06, .55, r); grita(h + .10, .28, 2); [p(plaf(1.3 + .2*i), h + .55 + .33*i, .16, r) for i in range(4)]; p(maulla(.42, .92), h + .70, .20, r); p(ji(4, 1.05), h + .62, .13, -.3); p(mm(104, 86, .34), h + .95, .24, z)
    elif c == 'Rastro_de_baba':
        p(siglo([('j', .10, 100, 100), ('a', .06, 130, 130), ('p', .05, 120, 120), ('u', .07, 130, 90)], ronco=.5), .22, .34, z); p(plaf(1.2), .36, .46); p(resbala(1.70, 500, 2600), .98, .52, 0); p(fuu(1.5, 500, 1900, .5), 1.0, .42); p(tejas(18, 1.5, 9), 1.05, .13); p(yuju(1.1), 1.20, .20); p(cruje(.5, 520), 2.30, .20, z); p(maulla(.3, 1.1), 1.7, .14); [p(q, t, .18, r) for q, t in pasos_g(2.72, 3.0, .14)]; [p(pega_(), 3.05 + .33*i, .50, r) for i in range(3)]; p(maulla(.5, .95), 3.20, .26, r); p(hm(), 3.05, .28, z)
    elif c == 'Shhh': h = g[0]; p(CM.inhala(.45), .42, .28, z); p(shhh(.62), 1.0, .80, -.1, .35); p(maulla(.36, 1.05), .62, .28, r); p(maulla(.34, 1.12), 1.05, .30, r); p(fatuo(.5, 420, 260), 1.08, .20); p(globo(.12, 200, 420), h, .30, r); p(pop(180, .12), h + .02, .40, r); p(ji(1), 2.45, .08, -.3); p(mm(104, 88, .4), 2.55, .26, z)
    elif c == 'Fuegos_fatuos':
        p(tin(1320, .5), .34, .18, z); p(fatuo(.6, 420, 880), .46, .30); [p(fatuo(.4, 520 + 90*i, 700 + 90*i), .56 + .10*i, .14, -.2 + .15*i) for i in range(4)]; p(oh_(), .70, .16, -.3); p(siglo([('i', .05, 150, 160), ('a', .16, 164, 120)]), 1.24, .28, z)
        for i, h in enumerate(g): p(fatuo(.40, 640 + 60*i, 1100), h - .38, .20, .1); p(fatuo_pega(i), h, .62, r); grita(h + .03, .18 + .05*i, i)
        p(fuego(1.25), 2.30, .34, r); p(maulla(.5, 1.2), 2.62, .26, r); [p(q, t, .16, r) for q, t in pasos_g(2.45, 3.4, .12)]; p(ji(3, 1.1), 2.75, .13, -.3)
    elif c == 'Burbujas_de_pantano':
        for a in (.34, .62, .90): p(golpe_seco(130, 52, .15, .6, 1100), a, .62, z); p(chap(.8), a + .01, .30, z); p(tin(880, .2), a, .08, z)
        p(hierve(1.6), .45, .42, r)
        for i, h in enumerate(g): p(pop(260 - 30*i, .10), h, .5 if i < 4 else .8, r); p(plaf(1.1 - .1*i), h + .01, .40 if i < 4 else .8, r)
        p(barrazo(), g[4], .85, r); p(gas(1.2), g[4] + .10, .22, r); grita(g[0] + .03, .20, 1); grita(g[4] + .05, .34, 2); p(tos(0), 2.72, .30, r); p(tos(1), 3.12, .32, r); p(ji(3), 2.5, .12, -.3); p(caida(), 2.60, .28, r)
    elif c == 'Lluvia_de_un_siglo':
        p(siglo([('o', .5, 96, 124), ('m', .4, 124, 110)], ronco=.2), .45, .28, z); p(fatuo(.8, 300, 620), .48, .16); [p(tin(N_(('D6', 'F6', 'G6', 'A6', 'C7', 'D7', 'A6', 'G6', 'F6')[i]), .8), .52 + .055*i, .13, -.2 + .05*i) for i in range(9)]; p(maulla(.24, 1.15), .92, .18, r)
        for i, h in enumerate(g[:8]): p(gotota(i), h, .52, .1 + .22*(-1)**i)
        [p(q, t, .15, r) for q, t in pasos_g(1.62, 3.05, .15)]; h = g[8]; p(gotota(8), h, 1.0, r, .3); p(barrazo(), h, .35, r); p(globo(.14, 420, 200), h + .02, .20, r); [p(gotota(i)*.5, h + .32 + .22*i, .10, r) for i in range(4)]; p(maulla(.62, .78), h + .52, .30, r); p(ji(4), h + .50, .15, -.3)
    elif c == 'Espiral_de_barro':
        a, b = g; p(fatuo(.95, 360, 760), .30, .24, z); p(mm(100, 122, .8), .34, .20, z); p(chap(.6), a, .60, r); p(resbala(1.05, 160, 900), a, .55, r); p(np.tanh(soga(1.05, 2.0, 7.0)*1.4), a, .30, r); p(maulla(.5, 1.1), a + .12, .28, r); p(aire_gato(.4), a + .62, .22, r); p(barrazo(), b, 1.0, r, .3); p(globo(.20, 500, 140), b + .02, .26, r); [p(burbuja(200 + 40*i), b + .35 + .16*i, .22, r) for i in range(4)]; p(maulla(.5, .85), b + .40, .28, r); p(pop(150, .16), 3.42, .60, r); p(plaf(.8), 3.43, .45, r); p(ji(3), 2.95, .13, -.3); p(hm(), 2.85, .26, z)
    elif c == 'Meditacion':
        p(tin(784, 1.4), .30, .26, z, .5); p(siglo([('o', .55, 88, 92), ('m', 1.05, 92, 88)], ronco=.10, viejo=.4), .55, .44, z, .5); p(fatuo(1.4, 300, 420), .62, .12); p(tin(1175, 1.2), 1.35, .10, z, .5); p(brillitos(('D6', 'A6', 'D7')), 1.05, .12, z); p(brillitos(('F6', 'C7', 'F7')), 1.75, .12, z); [p(q, t, .13, r) for q, t in pasos_g(1.50, 2.22, .18)]
        for i, h in enumerate(g): p(porrazo(.9 + .3*i), h, .62 + .14*i, 0); p((hm, ough, ay)[i](), h + .02, .34 + .08*i, z)
        h = g[2]; p(pop(520, .08), h + .02, .35, z); p(tobogan(700, 220, .20, .02, 9), h + .04, .20, z); p(mix(templo_cae()*.6, chap()), h + .22, .80, z); p(tolon(330, 1.0), h + .24, .16, z); p(aaa(.3), h + .20, .16, -.3); p(une_(*[(pajaro(i % 3)*.6, i*.17, .8) for i in range(6)]), h + .55, .12, z); p(maulla(.4, 1.25), 3.95, .26, r); p(uf(.6), 4.5, .24, z)
    elif c == 'La_hora_del_silencio':
        c1, c2, c3, h = g; p(cruje(.4, 460), .12, .20, z); p(tejas(4, .2, 2), .30, .14, z); [p(madera(520, .1), q + .02, .30, z) for q in (.40, c1 + .12, c2 + .12, c3 + .12)]
        for i, q in enumerate((c1, c2, c3)): p(tolon((349, 311, 262)[i], 2.6), q, .72 + .10*i, z, .55); p(pum(90, 40, .5, 400), q, .30 + .08*i); p(apaga(i), q + .03, .16, z)
        p(maulla(.26, 1.1), c1 + .1, .14, r); p(maulla(.24, 1.2), c2 + .1, .14, r); p(succion(.50), c3 + .02, .42)
        p(explota(), h, 1.0, 0, .55); p(tolon(131, 3.0), h, .50, 0, .6); p(shhh(.9), h + .02, .30); p(miau(1), h + .12, .30, r); p(aire_gato(.6), h + .22, .18, r); cae(h + .80, .70); [p(ronca(k), h + 1.35 + 1.05*k, .34, z) for k in range(2)]; p(bosteza_(), h + 1.05, .13, -.3)
    elif c == 'Silencio':
        h, f = g[0], 2.62; [p(tolon(420 + 12*i, .9), q, .46 + .05*i, z) for i, q in enumerate((.22, .55, .88, 1.16))]; p(ji(3, 1.15), .36, .20, -.3); p(yuju(.3), .98, .22, -.3); p(siglo([('m', .9, 92, 168)], ronco=.8, viejo=2.2), .72, .40, z); p(CM.inhala(.30), h - .32, .34, z)
        p(silencio_(), h, 1.0, -.08, .5); p(pum(110, 34, .9, 500), h, .60); p(np.tanh(fuu(.95, 300, 1700, .35)*1.5), h + .02, .40, .2); p(aire_gato(.8), h + .10, .22, r); p(ras(.8, 600), h + .15, .30, r); [p(tejas(3, .2, i), h + .2 + .2*i, .10, z) for i in range(4)]
        p(tin(2093, .6), f + .50, .08); p(oh_(), f + 1.0, .14, -.3); p(siglo([('e', .12, 124, 130), ('j', .06, 110, 110), ('m', .22, 118, 96)], ronco=.2), f + 1.20, .32, z); p(perdon(), f + 1.95, .62, z, .3); p(ji(2, .95), f + 2.75, .13, -.3)
    # ---- personalidad
    elif c == 'Caminar_loop':
        for k in range(2): p(resbala(.9, 260, 900), .05 + 1.7*k, .20, z); p(golpe_seco(118, 54, .10, .5, 900), .42 + 1.2*k, .30, z); p(cruje(.24, 560, k), .55 + 1.2*k, .12, z)
        p(golpe_seco(118, 54, .10, .5, 900), 2.82, .30, z); p(mm(108, 90, .4), 1.6, .24, z); p(ji(2), 2.5, .10, -.3)
    elif c == 'Deslizar_loop': p(resbala(2.3, 500, 2600), 0, .46, 0); p(fuu(2.2, 500, 1700, .5), 0, .40); p(tejas(16, 2.0, 3), .1, .12, z); p(yuju(.9), .25, .24, -.2); p(yuju(.6), 1.45, .20, -.2)
    elif c == 'Contador':
        p(cruje(.24, 560), .70, .14, z); p(tela(.2), .95, .16); p(madera(620, .1), 1.22, .42, -.3); p(tejas(3, .12, 2), 1.24, .14, -.3); p(brillitos(('A5', 'D6', 'F6')), 1.34, .16, -.2); p(mm(108, 98, .42, 126), 1.62, .40, z); p(ahh(.6), 2.55, .34, z); p(patitas(1.2, 10), 2.35, .12, -.3); p(ji(1, 1.1), 3.35, .10, -.3)
        p(tolon(392, 2.4), 3.95, .85, z, .45); p(hola(), 4.35, .34, -.3); p(siglo([('m', .5, 104, 78)], ronco=.4), 4.95, .36, z); p(madera(520, .1), 6.06, .42, -.3); p(tobogan(330, 180, .34, .02, 5), 5.56, .16, -.3); p(tejas(3, .10, 4), 5.90, .16, -.3); p(uf(.7), 6.55, .30, z); p(ji(3), 7.0, .14, -.3)
    elif c == 'Toma_te': p(tin(1568, .3), .70, .12, z); p(tela(.16), .60, .14); p(mm(104, 116, .4), 1.05, .30, z); p(sorbe(), 1.95, .50, z); p(ahh(.8), 2.70, .42, z); p(patitas(.6, 12), 2.2, .10, -.3); p(ji(2), 3.05, .14, -.3); p(mm(118, 92, .5, 128), 3.7, .32, z); p(rati([('m', .3, 540, 600), ('m', .3, 600, 480)]), 3.95, .16, -.3); p(tin(1318, .3), 5.0, .10, z)
    elif c == 'Buenas_noches':
        p(succion(.3), .55, .10); p(resbala(.6, 260, 900), .6, .18, z); p(patitas(.6, 11), .75, .12, -.2); p(bisagra(.30, 900, 600), 1.28, .14, z); p(portazo(1.1), 1.60, .34, z); [p(apaga(i), 1.78 + .2*i, .16, z) for i in range(3)]; p(tirita(1.1), 2.10, .24, -.1); p(oh_(), 3.3, .10, -.1); p(bisagra(.34, 560, 880), 3.06, .16, z); p(tela(.3), 3.5, .20, 0); p(rati([('m', .16, 560, 700)]), 3.55, .18, -.1); p(tela(.25), 4.25, .26, 0); p(mm(100, 88, .5, 108), 4.35, .24, z)
        [p(corazon_(i), 5.0 + .42*i, .22, 0, .4) for i in range(2)]; [p(tela(.10), 4.85 + .37*i, .10) for i in range(3)]; p(rati([('m', .3, 520, 600), ('m', .4, 600, 440)]), 5.15, .20, -.1); p(bisagra(.30, 860, 560), 6.40, .12, z); p(portazo(1.3)*.6, 6.82, .22, z); [p(rati([('j', .28, 400, 380)]), 7.1 + .55*i, .07, -.1) for i in range(2)]; p(bosteza_(), 8.15, .16, -.1); p(bisagra(.24, 600, 940), 8.12, .14, z); p(resbala(.6, 260, 900), 8.6, .18, z); p(ahh(.5), 9.0, .22, z)
    elif c == 'Baila':
        p(tela(.14), .30, .10); p(hm(), .66, .18, z); p(tela(.14), .95, .10); [p(tolon(392 if k % 2 else 440, .45), 1.55 + .5*k, .30, z) for k in range(7)]; [p(tejas(3, .1, k), 1.68 + .5*k, .16, z) for k in range(7)]; [p(cruje(.12, 520 + 60*(k % 2), k), 1.55 + .5*k, .14, z) for k in range(7)]; p(ji(4, 1.05), 2.2, .16, -.3); p(yuju(.4), 3.6, .16, -.3)
        p(ras(.10, 2400), 5.05, .40); p(siglo([('e', .10, 170, 190), ('j', .05, 120, 120)], ronco=.3), 5.12, .40, z); p(siglo([('e', .07, 116, 118), ('j', .05, 110, 110), ('e', .07, 118, 114), ('m', .20, 112, 92)], ronco=.4), 5.95, .36, z); p(ji(3), 6.4, .15, -.3)
    elif c == 'Se_esconde': p(ough(), .02, .30, z); p(succion(.30), .06, .30); p(portazo(1.0), .42, .70, z); p(tejas(6, .3, 3), .47, .18, z); p(aaa(.2), .34, .12, -.3)
    elif c == 'Espia': p(bisagra(.50, 520, 860), .40, .20, z, .3); p(cruje(.3, 700, 5), .55, .14, z); p(mm(116, 124, .22), 1.05, .22, z); p(tela(.10), 1.12, .06); p(tela(.10), 1.62, .06); p(mm(124, 116, .22), 1.62, .20, z); p(tin(1976, .35), 2.12, .18); p(siglo([('i', .10, 190, 230)], ronco=.3), 2.13, .34, z); p(portazo(1.15), 2.63, .85, z); p(tejas(6, .3, 4), 2.68, .20, z); p(ji(4, 1.05), 2.95, .24, -.3)
    elif c == 'Golpe_fuerte': p(porrazo(1.5), .02, .85, .1); p(ough(), .05, .46, z); p(cruje(.5, 420, 2), .12, .34, z); p(tejas(14, .5, 5), .15, .24, z); p(tolon(330, 1.0), .14, .22, z); p(aaa(.45), .12, .22, -.3); p(templo_cae()*.8, .62, .60, z)
    elif c == 'Aturdido_loop': p(une_(*[(pajaro(i % 3)*.6, i*.18, .8) for i in range(9)]), .05, .14, z); p(siglo([('u', .7, 110, 146), ('o', .8, 146, 98)], ronco=.25, viejo=2.8), .15, .34, z)
    elif c == 'Duerme_loop': [p(ronca(k), .35 + 1.9*k, .40, z) for k in range(2)]; [p(rati([('j', .22, 420, 400), ('u', .10, 460, 420)]), 1.45 + 1.9*k, .10, -.1) for k in range(2)]
    elif c == 'Muerte':
        p(porrazo(1.3), .02, .75, .1); p(ough(), .05, .42, z); p(golpe_seco(118, 54, .12, .5, 900), .72, .34, z); p(uf(.9), .85, .44, z); p(mm(98, 76, .6), 1.6, .32, z); p(resbala(.8, 220, 800), 2.2, .24, z); p(siglo([('a', .3, 108, 100), ('u', .4, 100, 70)], ronco=.15), 2.35, .26, z); p(portazo(.8), 3.30, .60, z, .4); p(tejas(5, .4, 2), 3.36, .14, z); p(golpe_seco(240, 120, .08, .5, 1800), 3.72, .34, .1); p(tin(784, .6), 3.74, .10, .1); [p(apaga(i), 3.57 + .28*i, .20, z) for i in range(3)]
        p(patitas(.6, 8), 3.62, .11, -.1); [p(mix(madera(420, .10), golpe_seco(200, 110, .06, .4, 1500)*.5), q, .42, 0, .35) for q in (4.55, 4.85)]; p(patitas(.6, 8), 5.78, .10, -.2); p(madera(620, .1), 6.86, .42, -.2, .4); p(tin(1175, 1.4), 6.95, .13, -.2, .5); p(patitas(.5, 8), 7.3, .10, -.1); p(bisagra(.36, 520, 840), 7.98, .18, 0, .3); p(mm(100, 92, .4, 112), 8.45, .30, 0); p(oh_(), 8.5, .16, 0); [p(corazon_(i), 8.55 + .35*i, .22, 0, .4) for i in range(2)]; p(ji(2, .95), 9.05, .16, 0); p(patitas(.5, 10), 9.28, .10, 0); p(portazo(1.2)*.7, 10.08, .30, 0, .5)
def apaga(i=0): return pico(mix(pop(420 - 70*i, .07)*.8, CM.exhala(.16)*.5))
def corazon_(i=0): return pico(mix(marimba(frec(nota(('F6', 'A6')[i % 2])), .4), en(.09, marimba(frec(nota(('A6', 'C7')[i % 2])), .5))))

# ------------------------------------------------------------------------------ música del pantano
def cana(f, dur, vel=.8):
    """Flauta de caña: sopla más de lo que suena y tiembla al final."""
    n = int((dur + .12)*SR); t = np.arange(n)/SR; sube = np.minimum(t/.09, 1); ph = 2*np.pi*np.cumsum(f*(1 - .035*np.exp(-t/.05))*(1 + .011*np.sin(2*np.pi*5.1*t)*np.clip((t - .25)/.4, 0, 1)))/SR; x = np.sin(ph) + .30*np.sin(2*ph) + .16*np.sin(3*ph) + .05*np.sin(4*ph); a = paso_banda(ruido(n, int(f) % 97), max(300, f*.9), min(9000, f*3.2)); e = sube*np.minimum(1, np.maximum(0, (dur + .10 - t)/.12)); return (x*.55 + a*(.30 + .9*np.exp(-t/.05)))*e*vel*.42
def taiko(f=78, v=.9): n, t = T(.7); return pico(np.tanh((np.sin(2*np.pi*np.cumsum(f*(1 + 1.1*np.exp(-t/.028)))/SR)*np.exp(-t/.19) + .5*paso_banda(ruido(n, 3), 200, 2600)*np.exp(-t/.016))*1.6))*v
def palo(f=560): return pico(mix(madera(f, .12), madera(f*1.5, .08)*.5))
AC = dict(Dm=(2, 5, 9), Gm=(7, 10, 2), Am=(9, 0, 4), Bb=(10, 2, 5), C=(0, 4, 7), F=(5, 9, 0), A=(9, 1, 4), Eb=(3, 7, 10)); BAJ = dict(Dm=38, Gm=43, Am=45, Bb=46, C=36, F=41, A=45, Eb=39)
PROG = ['Dm', 'Dm', 'Gm', 'Dm', 'Bb', 'C', 'Dm', 'Dm']; PROG_P = ['Dm', 'Dm', 'Eb', 'Dm', 'Gm', 'Dm', 'Eb', 'A']; PROG_N = ['F', 'C', 'Dm', 'Bb', 'F', 'C', 'Bb', 'F']
CALMA = [[('A4', 0, 2.4), ('G4', 2.5, .5), ('A4', 3, .9)], [('D5', 0, 3.4)], [('A#4', 0, 1.4), ('A4', 1.5, .5), ('G4', 2, 1.8)], [('F4', 0, .9), ('G4', 1, .9), ('D4', 2, 1.9)], [('D5', 0, 1.4), ('F5', 1.5, .5), ('D5', 2, 1.8)], [('C5', 0, 1.4), ('A4', 1.5, .5), ('G4', 2, 1.8)], [('A4', 0, .9), ('A#4', 1, .4), ('A4', 1.5, .4), ('G4', 2, .9), ('F4', 3, .9)], [('D4', 0, 3.4)]]
PELEA = [[('D5', 0, .7), ('D5', .75, .2), ('F5', 1, .45), ('G5', 1.5, .45), ('A5', 2, 1.4)], [('G5', 0, .45), ('F5', .5, .45), ('G5', 1, .45), ('D5', 1.5, 1.2), ('C5', 3, .45), ('D5', 3.5, .45)], [('D#5', 0, .7), ('D#5', .75, .2), ('G5', 1, .45), ('A#5', 1.5, .45), ('A5', 2, 1.4)], [('G5', 0, .45), ('F5', .5, .45), ('D5', 1, 1.9)],
         [('A#5', 0, .7), ('A5', .75, .2), ('G5', 1, .45), ('A5', 1.5, .45), ('D6', 2, 1.4)], [('C6', 0, .45), ('A5', .5, .45), ('G5', 1, .45), ('F5', 1.5, 1.2)], [('G5', 0, .45), ('A#5', .5, .45), ('A5', 1, .45), ('G5', 1.5, .45), ('D#5', 2, 1.4)], [('E5', 0, .7), ('G5', .75, .2), ('A5', 1, 1.6)]]
CUNA = [[('A5', 0, 1.8), ('C6', 2, .9)], [('G5', 0, 1.8), ('E5', 2, .9)], [('F5', 0, .9), ('A5', 1, .9), ('D6', 2, .9)], [('C6', 0, 1.8), ('A5', 2, .9)], [('A5', 0, 1.8), ('C6', 2, .9)], [('G5', 0, .9), ('A5', 1, .9), ('C6', 2, .9)], [('D6', 0, .9), ('C6', 1, .9), ('G5', 2, .9)], [('F5', 0, 2.6)]]
PIC = [[('D4', 0), ('F4', .75), ('G4', 1), ('A4', 2), ('G4', 3)], [('G4', 0), ('A4', .5), ('C5', 1), ('A4', 2)], [('A#4', 0), ('A4', .75), ('G4', 1), ('F4', 2), ('E4', 3)], [('D4', 0), ('A3', 1), ('D4', 2)]]
def _voc(n, desde, k=3):
    P_, m, o = AC[n], desde, []
    while len(o) < k:
        if m % 12 in P_: o.append(m)
        m += 1
    return o
def musica(Z, t0, t1, tipo, vol, paso=None):
    """tipo: calma, pelea, picaro, cuna, baile o final. t0 cae en el primer pulso."""
    P_ = paso or dict(calma=.62, pelea=.395, picaro=.45, cuna=.52, baile=.25, final=.56)[tipo]; comp = 3 if tipo in ('cuna', 'final') else 4; k = 0
    while t0 + k*comp*P_ < t1 - .05:
        b = t0 + k*comp*P_; c = k % 8; ac = (PROG_P if tipo == 'pelea' else PROG_N if comp == 3 or tipo == 'baile' else PROG)[c]; A = _voc(ac, 57); B_ = BAJ[ac]
        def n(inst, m, a, d, v, lado=0.0, eco=.25, **q):
            if b + a*P_ < t1 - .02: Z.poner(inst(frec(m), min(d*P_, t1 - b - a*P_ + .05), .8, **q), b + a*P_, v*vol, lado, eco)
        def g(x, a, v, lado=0.0, eco=.18):
            if b + a*P_ < t1 - .02: Z.poner(x, b + a*P_, v*vol, lado, eco)
        if tipo == 'calma':
            for a, i in ((0, 0), (.5, 1), (1, 2), (1.5, 1), (2, 2), (3, 1)): n(punteo, [B_ + 12, *A][(i + 1) if a else 0], a, 1.4, .34, .25 - .1*i, .4)
            n(cuerdas, B_ + 12, 0, 4, .12, 0, .5); n(punteo, A[0] + 12, 2.5, 1.0, .20, -.3, .5); g(palo(520), 0, .13, -.35, .4); g(palo(440), 2, .10, -.35, .4); g(tin(784, 1.6), 0, .06, .3, .6) if c % 4 == 0 else None
            for q, a, d in CALMA[c]: n(cana, nota(q), a, d*1.02, .46, -.12, .45)
        elif tipo == 'pelea':
            for a, v in ((0, 1), (.75, .55), (1.5, .8), (2, .95), (3, .7), (3.5, .6)): g(taiko(74, .9), a, .44*v, -.1, .2)
            for a in (1, 2.5, 3.25, 3.75): g(taiko(128, .8), a, .20, .25, .2)
            for a in np.arange(0, 4, .5): g(palo(620 if a % 1 else 470), float(a), .12 if a % 1 else .16, -.35, .15); n(punteo, (B_ + 12, A[0], B_ + 13 if ac == 'Dm' else A[1], A[1], A[2], A[0], A[1], A[2])[int(a*2)], float(a), .5, .34, .22, .2)
            for a in (0, 1.5, 2, 3.5): n(bajo, B_, a, .5, .46, 0, .05)
            n(cuerdas, B_ + 24, 0, 4, .12, .2, .3); [n(cuerdas, m, a, .25, .13, .3, .2, corto=True) for a in (1, 3) for m in A[:2]]
            if c in (0, 4): g(crash(.5), 0, .18, .2, .3); g(tin(1175, 1.0), 0, .10, .3, .4)
            if c % 4 == 3: [g(taiko(92 + 16*q, .9), 3 + .25*q, .32, -.3 + .2*q) for q in range(4)]
            for q, a, d in PELEA[c]: n(cana, nota(q), a, d*.98, .50, -.12, .30); n(punteo, nota(q), a, d, .26, .12, .25)
        elif tipo == 'picaro':
            for a in (0, 2): n(pizz, B_ + 12, a, .5, .44, 0, .1)
            for a in (1, 3): [n(pizz, m, a, .3, .20, .2, .2) for m in A]; g(palo(560), a, .20, -.3, .2)
            g(palo(740), 3.5, .12, -.3, .2)
            for q, a in PIC[c % 4]: n(punteo, nota(q) + 12, a, .6, .40, -.1, .25); n(cana, nota(q), a, .38, .26, .1, .25)
        elif tipo in ('cuna', 'final'):
            [n(marimba, m + 12, a, 1.2, .20, .15, .45) for m, a in zip(A, (0, 1, 2))]; n(cuerdas, B_ + 24, 0, 3, .16, 0, .5)
            if tipo == 'final': [n(cuerdas, m, 0, 3, .13, .1, .5) for m in A]
            for q, a, d in CUNA[c]: n(campana, nota(q), a, d, .20, .05, .55); n(cana, nota(q) - 12, a, d, .24, -.2, .5)
        elif tipo == 'baile':          # cuatro semicorcheas por compás: el pulso (0,5 s) es el paso del baile
            s_ = k % 8
            if k % 1 == 0: g(taiko(82, .9), 0, .40, -.1, .12); g(taiko(82, .8), 2, .34, -.1, .12)
            g(palo(620), 1, .16, -.3, .15); g(palo(760), 3, .18, -.3, .15); g(aplauso(.8), 2, .26, .2, .2); g(maraca(.6), 1, .16, .3, .1); g(maraca(.6), 3, .16, .3, .1)
            m = ('F', 'F', 'C', 'C', 'Bb', 'Bb', 'C', 'F')[s_]; Bb_ = BAJ[m]; V_ = _voc(m, 60); n(bajo, Bb_ + (0 if Bb_ > 38 else 12), 0, 1.6, .52, 0, .05); n(bajo, Bb_ + 12, 3, .8, .40, 0, .05); [n(pizz, v_, a, .7, .20, .25, .15) for a in (1, 3) for v_ in V_]
            for q, a in ((('A5', 0), ('C6', 1), ('A5', 2), ('F5', 3)), (('G5', 0), ('A5', 2)), (('G5', 0), ('A5', 1), ('G5', 2), ('E5', 3)), (('C5', 0), ('E5', 2)), (('D5', 0), ('F5', 1), ('A5', 2), ('F5', 3)), (('A5', 0), ('G5', 2)), (('G5', 0), ('E5', 1), ('G5', 2), ('A5', 3)), (('F5', 0), ('C6', 2)))[s_]: n(marimba, nota(q), a, 1.0, .40, .1, .25); n(cana, nota(q), a, .9, .20, -.15, .3)
        k += 1
def ambiente(total, sem=4):
    """El pantano de noche: grillos, ranas a lo lejos, gotas y un poco de viento."""
    n = int(total*SR); t = np.arange(n)/SR; r = R_(sem); y = np.zeros((2, n))
    for f, hz, la, v in ((4350, 23, .3, .050), (4720, 19, .7, .040), (3900, 27, .5, .030)): e = np.clip(np.sin(2*np.pi*hz*t), 0, 1)**1.5*(np.sin(2*np.pi*.31*t*(1 + la) + la*9) > -.35); e = np.convolve(e, np.ones(90)/90, 'same'); x = np.sin(2*np.pi*f*t)*e*v; y[0] += x*(1 - la); y[1] += x*la
    a = .6
    while a < total - .5:          # ranas
        f = r.uniform(62, 84); d = r.uniform(.22, .42); m = int(d*SR); q = np.arange(m)/SR; x = paso_banda(np.sign(np.sin(2*np.pi*f*q))*(.6 + .4*np.sin(2*np.pi*f*.5*q)), 380, 1500)*np.sin(np.pi*q/d)**.7; x = x/np.abs(x).max()*r.uniform(.03, .07); la = r.uniform(.1, .9); i = int(a*SR); y[0, i:i + m] += (x*(1 - la))[:n - i]; y[1, i:i + m] += (x*la)[:n - i]; a += d + (r.uniform(.06, .14) if r.random() < .5 else r.uniform(.9, 2.6))
    a = .3
    while a < total - .4: x = pop(float(r.uniform(700, 1500)), .07)*r.uniform(.02, .06); la = r.uniform(.1, .9); i = int(a*SR); m = len(x); y[0, i:i + m] += (x*(1 - la))[:n - i]; y[1, i:i + m] += (x*la)[:n - i]; a += r.uniform(.5, 2.2)
    v = paso_banda(ruido(n, 9), 160, 700); v = v/np.abs(v).max()*(.035 + .02*np.sin(2*np.pi*.11*t)); return y + v

CRAC = dict(Templazo=.95, Concha_rodante=.80, Espiral_de_barro=.70, Meditacion=.62, Portazo=.60, Rastro_de_baba=.55, Bigotazo=.50, Farolazo=.34, Silencio=.50)
def crac(i=0): return pico(mix(golpe_seco(520 - 20*i, 210, .11, .9, 4200), madera(880 + 40*i, .07)*.55, golpe_seco(300, 150, .16, .6, 1800)*.6))
def pista(video):
    import caracol_video as V, caracol_ataques as K
    pegan = []; GU = V.guiones()[video]; d = [V.cuadros_de(e)/V.FPS for e in GU]; t0 = np.concatenate([[0], np.cumsum(d)]); total = float(t0[-1]); S, M = Mezcla(total + .4, False), Mezcla(total + .4, False); calla = []          # calla: (desde, hasta, cuánto queda del ambiente y la música, cuánto queda de los efectos)
    for i, e in enumerate(GU):
        f = al_video(e); c = e['clip']
        def p(x, t, v=.5, lado=0.0, eco=.22):
            a = f(t)
            if -.05 < a < d[i] - .03 and v > 0: a = max(0.0, a); q = int((d[i] - a + (.7 if i == len(GU) - 1 else .45))*SR); x = np.asarray(x, float)[:q].copy(); m = min(int(.05*SR), len(x)); x[-m:] *= np.linspace(1, 0, m); S.poner(x, float(t0[i]) + a, v, lado, eco)
        efectos(p, c)
        for h in K.GOLPES.get(c, ()):          # el crujido del golpe, que es lo único que se oye en el parlante de un teléfono; la música se agacha un instante
            pegan.append((float(t0[i]) + f(h), .62 if c in CRAC else .30)); p(crac(int(h*100) % 7), h, CRAC[c], .12, .10) if c in CRAC else None
    j = {}; [j.setdefault(e['clip'], i) for i, e in enumerate(GU)]; s = lambda c, x=0.0: float(t0[j[c]]) + al_video(GU[j[c]])(x); z = lambda c: float(t0[j[c] + 1]); mu = lambda a, b, tipo, v, **k: musica(M, a, b, tipo, v, **k)
    if video == 'ataques':
        mu(.15, s('Te_vio', .02), 'calma', .95); mu(s('Te_vio', 2.32), s('Portazo', .46), 'pelea', .60); mu(s('Portazo', .58), s('Portazo', 1.50), 'picaro', .80, paso=.30); mu(s('Portazo', 1.90), s('Concha_rodante', 3.05), 'pelea', .60); mu(s('Concha_rodante', 3.2), z('Concha_rodante'), 'picaro', .72); mu(s('Templazo'), s('Campanazo', 2.0), 'pelea', .60); mu(s('Campanazo', 2.40), z('Campanazo'), 'picaro', .70)
        mu(s('Coletazo'), s('Shhh', 1.40), 'pelea', .60); mu(s('Shhh', 1.45), z('Shhh'), 'pelea', .60); calla.append((s('Shhh', 1.42), s('Shhh', 2.78), .10, .8)); mu(s('Fuegos_fatuos'), s('Meditacion', .02), 'pelea', .60); mu(s('Meditacion', .30), s('Meditacion', 2.50), 'calma', .85); mu(s('Meditacion', 3.6), z('Meditacion'), 'picaro', .72)
        a, b = s('La_hora_del_silencio', G['La_hora_del_silencio'][2] + .52), s('La_hora_del_silencio', G['La_hora_del_silencio'][3]); calla.append((a, b, 0.0, 0.0)); mu(s('La_hora_del_silencio', 5.0), z('La_hora_del_silencio'), 'cuna', .80); mu(s('Silencio', .22), s('Silencio', 1.58), 'pelea', .55); mu(s('Silencio', 3.3), total, 'cuna', .95)
    else:
        mu(.15, z('Caminar_loop'), 'calma', .95); mu(s('Deslizar_loop'), z('Deslizar_loop'), 'pelea', .55, paso=.30); mu(s('Contador', .3), s('Contador', 3.90), 'picaro', .80); mu(s('Contador', 4.9), z('Contador'), 'picaro', .62); mu(s('Toma_te', .1), z('Toma_te'), 'calma', .95, paso=.56); mu(s('Baila', 1.55), s('Baila', 5.05), 'baile', .95); mu(s('Se_esconde', .5), s('Espia', 2.10), 'picaro', .78); mu(s('Espia', 2.8), z('Espia'), 'picaro', .6)
        mu(s('Buenas_noches', 2.0), z('Buenas_noches'), 'cuna', 1.0); mu(s('Aturdido_loop'), z('Aturdido_loop'), 'picaro', .6); mu(s('Duerme_loop'), z('Duerme_loop'), 'cuna', .85); mu(s('Muerte', 1.1), s('Muerte', 3.3), 'calma', .62); mu(s('Muerte', 6.95), total, 'final', 1.05)
        calla.append((s('Muerte', 4.6), s('Muerte', 6.9), .35, 1.0))
    ir = respuesta_sala(1.5, .5, 9); out = []
    for Z in (S, M): moj = np.array([signal.oaconvolve(Z.envio[c], ir[c])[:Z.n] for c in range(2)]); out.append(Z.seco + moj*.95)
    sfx, mus = out; am = ambiente(total + .4)[:, :sfx.shape[1]]; e = paso_bajo(np.abs(sfx).max(0), 6); du = 1/(1 + np.clip(e, 0, 1)*2.3); n = sfx.shape[1]; g1, g2 = np.ones(n), np.ones(n); t = np.arange(n)/SR
    for a, b, q1, q2 in calla:
        k = np.clip((t - a)/.10, 0, 1)*np.clip((b - t)/.012, 0, 1); g1 *= 1 - k*(1 - q1); g2 *= 1 - k*(1 - q2)
    for h, q in pegan: k = (t >= h)*np.exp(-np.clip(t - h, 0, None)/.13); du *= 1 - q*k
    x = sfx*.95*g2 + (mus*du*.95 + am*1.15*(.4 + .6*du))*g1; n = int(total*SR); x = x[:, :n]; t = t[:n]; x = x*np.minimum(1, (total - t)/.7).clip(0, 1)*np.minimum(1, t/.25); return dominar(paso_alto(x, 32), -16.5, .82)
def junta(video, salida, crf=28):          # 28: se ve bien y pesa poco para mandarlo al teléfono
    import caracol_video as V
    GU = V.guiones()[video]; l = f'{V.OUT}/{video}.txt'; open(l, 'w').writelines(f"file '{V.OUT}/{video}_{i:02d}.mp4'\n" for i in range(len(GU))); w = f'{V.OUT}/{video}.wav'; x = pista(video); guardar(x, w); tmp = salida.replace('.mp4', '.tmp.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', l, '-i', w, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', str(crf), '-pix_fmt', 'yuv420p', '-af', 'aresample=192000,alimiter=limit=.84:level=0:attack=2:release=60,aresample=48000', '-c:a', 'aac', '-b:a', '224k', '-movflags', '+faststart', '-shortest', tmp], check=True); os.replace(tmp, salida); print(salida, round(x.shape[1]/SR, 2), 's', round(os.path.getsize(salida)/1e6, 1), 'MB')
def mide(video, wav):
    """Lo que no se puede escuchar, se mide: cuánto sobresale cada golpe del promedio de su escena, con todo y en el parlante de un teléfono (sobre 250 Hz). Menos de 3 dB no se nota."""
    from scipy import signal
    from scipy.io import wavfile
    import caracol_video as V, caracol_ataques as K
    sr, x = wavfile.read(wav); x = x.T.astype(float); x /= 32768.0 if np.abs(x).max() > 4 else 1.0; y = signal.sosfiltfilt(signal.butter(4, 250, 'high', fs=sr, output='sos'), x)
    GU = V.guiones()[video]; t0 = np.concatenate([[0], np.cumsum([V.cuadros_de(e)/V.FPS for e in GU])]); db = lambda z, a, b: 20*math.log10(math.sqrt((z[:, int(a*sr):int(b*sr)]**2).mean()) + 1e-9)
    for i, e in enumerate(GU):
        f = al_video(e); G = K.GOLPES.get(e['clip'], ()); mx = lambda z, h: max(db(z, t0[i] + f(h) + a, t0[i] + f(h) + a + .03) for a in (0, .02, .04, .06)) - db(z, t0[i], t0[i + 1])
        print(f"{t0[i]:6.2f} s  {e['clip']:22s} {db(x, t0[i], t0[i + 1]):6.1f} dB  golpes:", ' '.join(f'{h:.2f} s {mx(x, h):+.0f}/{mx(y, h):+.0f}' for h in G) or '-')
if __name__ == '__main__':
    if sys.argv[1] == 'mide': mide(*sys.argv[2:4])
    elif sys.argv[1] in ('ataques', 'vida'): guardar(pista(sys.argv[1]), os.path.abspath(sys.argv[2]))
    else: Z = Mezcla(12, False); efectos(lambda x, t, v=.5, lado=0.0, eco=.16: Z.poner(np.asarray(x, float), max(0, t), v, lado, eco), sys.argv[1]); guardar(Z.seco*.8, os.path.abspath(sys.argv[2]))
