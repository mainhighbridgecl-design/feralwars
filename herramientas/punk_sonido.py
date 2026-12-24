"""El sonido de los videos de la Hiena Punk: una banda de garaje hecha con números. Bajo adelante, guitarra seca de acordes abiertos, batería apurada y un
coro de hienas para los ataques; ska con trombón para su vida. Todo va a 180 pulsos por minuto y las melodías son propias, compuestas para ella.

Cada escena dura compases enteros (4/3 de segundo) y su golpe cae al empezar uno: ahí entra la banda completa. Antes se oye la lata, un tac por pulso.
Uso: python3 herramientas/punk_sonido.py ataques|vida salida.wav      o      python3 herramientas/punk_sonido.py <Clip> salida.wav
"""
import math, os, subprocess, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); sys.path.insert(0, os.path.join(AQUI, 'audio'))
from sinte import *
from ardilla_sonido import *
from comando_sonido import une_, porrazo, trapo, caida, chilla, chilla_largo, tela, papel, crac_, corazon, campanita, alarma, llora_, bramido, rezonga, ja
from zorrillo_sonido import alitas, fuego, flama, plaf, estrellas, olfa, vuela_, bum, pisoton, pssh, tierra, rebota
from rockero_sonido import N_, ap, cuerda_, caja_, limpia, bom, taro, tom, plato, charles, palillo, nivelar, snif, suspiro_, llorar
from functools import lru_cache
B = 1/3; E_ = B/2; CP = 4*B          # un pulso, una corchea y un compás

# ------------------------------------------------------------------------------ la banda
@lru_cache(None)
def acorde(m, seg, muda=False, sem=0, tercera=4):
    """Guitarra de garaje: acorde abierto, poca distorsión y mucho rasguido."""
    n = int((seg + .05)*SR); f = frec(m)*(1 + .0025*(sem % 2*2 - 1)); T_ = ((1, 1.0), (1.4983, .8), (2, .8), (2*2**(tercera/12), .55), (2.9966, .4)); x = np.zeros(n)
    for i, (k, v) in enumerate(T_): d = int(.0035*i*SR); y = cuerda_(f*k, seg + .05, .25 if muda else .72, .970 if muda else .9975, sem + i)[:n - d]; x[d:] += v*y
    if muda: x = x*np.exp(-np.arange(n)/SR/.05)
    y = caja_(x, 4.2 if muda else 5.2, 1.25); return pico((y + .25*paso_alto(y, 2400))*ap(n, .002, .03))*(.75 if muda else 1.0)
@lru_cache(None)
def bajo_p(m, seg):
    """El bajo manda: con uñeta, gordo abajo y con dientes arriba."""
    n = int((seg + .03)*SR); t = np.arange(n)/SR; f = frec(m); x = sum(np.sin(2*np.pi*k*f*t)/k for k in range(1, 7))*(.5 + .5*np.exp(-t/.16)) + .9*cuerda_(f, seg + .03, .75, .996, 5)[:n] + .5*paso_banda(ruido(n, 3), 1400, 4200)*np.exp(-t/.006); y = np.tanh(1.9*x); return pico((paso_bajo(y, 1900) + .22*paso_banda(y, 900, 3200))*ap(n, .002, .025))
@lru_cache(None)
def octavas(m, seg, desde=None):
    """La primera guitarra, en octavas."""
    n = int((seg + .06)*SR); t = np.arange(n)/SR; f = np.full(n, frec(m)); d = min(.07, seg*.35)
    if desde: f *= 2**((desde - m)/12*np.clip(1 - t/d, 0, 1)**1.5)
    f *= 1 + .007*np.sin(2*np.pi*5.8*t)*np.clip((t - .14)/.2, 0, 1); ph = 2*np.pi*np.cumsum(f)/SR; x = sum((np.sin(k*ph) + .8*np.sin(2*k*ph))/k for k in range(1, 9)); return pico(caja_(x*np.exp(-t/1.6), 3.4, 1.2)*ap(n, .004, .05))
@lru_cache(None)
def trombon(m, seg, desde=None):
    """Un trombón que se resbala un poco en cada nota."""
    n = int((seg + .06)*SR); t = np.arange(n)/SR; f = np.full(n, frec(m)); d = min(.09, seg*.45); f *= 2**(((desde - m) if desde else -1.2)/12*np.clip(1 - t/d, 0, 1)**1.4); f *= 1 + .006*np.sin(2*np.pi*5.2*t)*np.clip((t - .15)/.2, 0, 1); ph = 2*np.pi*np.cumsum(f)/SR; br = np.clip(t/.05, 0, 1)*(.72 + .28*np.exp(-t/.12)); x = sum(np.sin(k*ph)*np.exp(-k*.30*(1.55 - br))*(1 if k < 9 else .6) for k in range(1, 15)); return pico(np.tanh(1.3*pico(x))*ap(n, .012, .06))
@lru_cache(None)
def rasgo(ns, seg=.07): n = int((seg + .06)*SR); x = np.zeros(n); [np.add.at(x, slice(int(.002*i*SR), n), cuerda_(frec(m), seg + .06, .60, .985, i)[:n - int(.002*i*SR)]) for i, m in enumerate(ns)]; return pico(paso_alto(np.tanh(1.5*pico(x)), 260)*ap(n, .001, .05))
@lru_cache(None)
def tarro_(v=1.0): n, t = T(.32); return pico(taro()[:n].copy() if False else np.sin(2*np.pi*np.cumsum(232 + 70*np.exp(-t/.02))/SR)*np.exp(-t/.05) + .55*metalico(640, .32, (1, 1.47, 2.09, 2.9), 14)[:n]*np.exp(-t/.09) + paso_banda(ruido(n, 13), 1500, 9500)*np.exp(-t/.06))*v          # caja con tapa de tarro de basura
@lru_cache(None)
def aro_(): return pico(mix(madera(1850, .05), madera(2900, .03)*.6))
def coro(vs='ei', f=300, seg=.20):
    """¡Ey! Un coro de hienas."""
    return pico(mix(*[voz(f*k*1.1, f*k*.86, seg, vs, ronco=.5)*v for k, v in ((.62, .9), (.8, 1.0), (1.0, .8), (1.32, .55))]))

# ------------------------------------------------------------------------------ sus cosas
@lru_cache(None)
def bolita_(k=0): return pico(mix(metalico(2100 + 160*(k % 3), .10, (1, 1.62, 2.75), 34), madera(900, .03)*.5, une_((metalico(2500 + 200*(k % 2), .08, (1, 1.7), 40)*.6, .055, 1.0))))
def psss(seg=.4, f=5200): n, t = T(seg); return pico(paso_banda(ruido(n, 21), f*.62, min(f*2.2, 15000))*np.minimum(t/.015, 1)*np.minimum((seg - t)/.05, 1).clip(0, 1)*(.85 + .15*np.sin(2*np.pi*23*t)) + .25*paso_banda(ruido(n, 22), 900, 2200)*np.exp(-t/.05))
def cadena(seg=.4, k=9, sem=0): r = np.random.default_rng(31 + sem); return une_(*[(metalico(2300 + 1500*r.random(), .10, (1, 1.53, 2.41), 38), seg*(i + r.random()*.6)/k, .35 + .55*r.random()) for i in range(k)])
def clanc(f=1.0): return pico(mix(golpe_seco(150*f, 62*f, .12, .8, 2200), metalico(560*f, .55, (1, 1.51, 2.27, 3.4, 4.9), 11)*.8, metalico(1900, .16, (1, 1.6), 26)*.4))
def rueda(seg, v0=.6, v1=1.0): n, t = T(seg); v = v0 + (v1 - v0)*t/seg; x = paso_banda(ruido(n, 24), 180, 1500)*.8 + paso_banda(ruido(n, 25), 2200, 5200)*.16; g = np.cumsum(v)/SR*5.2; x = x*(.55 + .45*np.exp(-((g % 1)/.10)))*v; return pico(x*np.minimum(t/.05, 1)*np.minimum((seg - t)/.08, 1).clip(0, 1))
def tablazo(): return pico(mix(madera(420, .10), madera(780, .06)*.7, golpe_seco(170, 80, .08, .6, 2400)))
def chirrido(seg=.35, f=1500): n, t = T(seg); fr = f*(1 - .35*t/seg)*(1 + .02*np.sin(2*np.pi*60*t)); ph = 2*np.pi*np.cumsum(fr)/SR; return pico((np.tanh(2.5*np.sin(ph) + 1.2*np.sin(2.02*ph)) + .5*paso_banda(ruido(n, 26), 1200, 6000))*np.minimum(t/.02, 1)*np.minimum((seg - t)/.08, 1).clip(0, 1))
def yip(f=520, seg=.13, g=1.55): return pico(voz(f, f*g, seg, 'ia', ronco=.22))
def risa_h(n=6, f=430, paso=.115, sube_=1.05):
    """La risa de hiena: aullidos cortos que suben y se quiebran."""
    r = np.random.default_rng(n*7 + int(f)); return une_(*[(pico(mix(voz(f*sube_**k*1.0, f*sube_**k*(1.75 if k % 2 == 0 else .72), paso*1.05, 'ia' if k % 2 == 0 else 'ae', ronco=.30), .25*paso_banda(ruido(int(paso*SR), k), 1200, 5200)*np.hanning(int(paso*SR)))), paso*k*(1 + .03*r.random()), .7 + .3*(k % 2)) for k in range(n)])
def oh_(f=330, seg=.2, g=1.35): return pico(voz(f, f*g, seg, 'oa', ronco=.25))
def ay_(f=430, seg=.28): return pico(voz(f*1.2, f*.62, seg, 'ai', ronco=.45))
def hum(f=270, seg=.22, g=.88): return pico(paso_bajo(voz(f, f*g, seg, 'uo', vib=.01, ronco=.30), 2100))
def grrr(seg=.5, f=150): n, t = T(seg); x = voz(f, f*1.2, seg, 'ao', ronco=1.0); m = min(n, len(x)); return pico(x[:m]*(.5 + .5*np.sign(np.sin(2*np.pi*27*t[:m]))) + .3*paso_banda(ruido(m, 3), 250, 1700)*np.hanning(m))
def pel(n=1, k=1.0):
    """Pelusa: un pío ronco de buitre chico."""
    return une_(*[(pico(mix(voz(820*k*(1 + .06*(i % 2)), 1180*k, .085, 'ia', ronco=.55), .3*paso_banda(ruido(int(.085*SR), 40 + i), 1800, 6000)*np.hanning(int(.085*SR)))), .11*i, .9) for i in range(n)])
def pel_susto(): return pico(voz(900, 1900, .22, 'ia', ronco=.5))
def silbido(ns, paso=B/2):
    out = []
    for i, q in enumerate(ns):
        if q is None: continue
        n, t = T(paso*1.05); f = N_(q); out.append((pico(np.sin(2*np.pi*np.cumsum(f*(1 + .012*np.sin(2*np.pi*6*t)))/SR) + .10*paso_banda(ruido(n, i), f*.8, f*1.3))*ap(n, .02, .04), paso*i, 1.0))
    return une_(*out)
def infla(seg=1.2): n, t = T(seg); f = 170 + 420*(t/seg)**1.4; return pico((np.tanh(2*np.sin(2*np.pi*np.cumsum(f)/SR))*(.6 + .4*np.sin(2*np.pi*19*t)) + .35*paso_banda(ruido(n, 9), 500, 2600))*np.minimum(t/.04, 1)*np.minimum((seg - t)/.04, 1).clip(0, 1))
def plop(): return pico(mix(pop(520, .10), golpe_seco(260, 90, .07, .8, 3000), paso_banda(ruido(int(.09*SR), 6), 900, 8000)*np.exp(-np.arange(int(.09*SR))/SR/.014)))
def mastica(k=3): return une_(*[(pop(210 + 40*(i % 2), .07), .27*i, .6) for i in range(k)], *[(pop(330, .05), .27*i + .10, .35) for i in range(k)])
def nam(): return pico(mix(golpe_seco(210, 90, .08, .9, 3200), madera(1300, .04), madera(1750, .03)*.7))

# ------------------------------------------------------------------------------ efectos de cada clip
def efectos(p, clip, T_):
    """p(sonido, segundo del clip, volumen, lado, eco)."""
    from punk_ataques import bolita; import punk_ataques2, punk_tabla as TB
    q = T_[clip]; I = T_['_pega'].get(clip, []); D = q['dura']; r, z = .22, -.12          # el rival a la derecha, ella un poco a la izquierda
    def cae(t, k=0, v=.8): p(caida(), t, v, r); p(chilla(k, .20), t + .05, .20, r)
    def lata(L, v=.42): [p(bolita_(k), t, v, z, .2) for k, t in enumerate(L)]
    def pega(t, f=1.0, v=.8, k=0): p(porrazo(f), t, v, r); p(chilla(k, .16), t + .04, .20, r)
    def aire(t, f0=350, f1=2600, v=.42, seg=.22): p(fuu(seg, f0, f1, .6), t - seg*.75, v, z)
    def gira_(a, b, n, v=.26): [p(fuu(.20, 420 + 40*k, 1500 + 160*k, .5), a + (b - a)*k/n, v*(.6 + .4*k/n), -.25 + .2*(k % 2)) for k in range(n)]; p(cadena(b - a, 3*n), a, .16, z)
    if clip in TB.DE and clip not in ('Pogo', 'Carcajada', 'Obra_maestra', 'Globo_de_chicle'): lata(bolita(clip) if clip != 'Firma_pegajosa' else (.06, .34, .60))
    if clip == 'Idle_loop': p(mastica(3), .5, .10, z); p(pel(1), 1.5, .10, z); p(cadena(.3, 4), 2.0, .08)
    elif clip == 'Te_vio': p(mastica(3), .1, .20, z); p(alarma(), I[0], .24, 0, .3); p(pel_susto(), I[0] + .04, .18, z); p(oh_(380, .18, 1.4), I[0] + .05, .30, z); gira_(I[1], I[2] - .3, 6); p(clanc(1.0), I[2], .62, .05, .25); p(grrr(.45), I[2] + .06, .30, z)
    elif clip == 'Candadazo': h = I[0]; gira_(.12, 1.0, 5); aire(h); p(clanc(1.05), h, .70, r, .2); pega(h, 1.0, .72); p(clanc(.8), h + .15, .34, r); p(cadena(.4, 8), h + .15, .26, .1); p(estrellas(4, .18), h + .35, .10, r); p(suspiro_(.25), 2.62, .24, z); p(yip(480, .12), 3.05, .22, z)
    elif clip == 'Vaiven': gira_(.35, 1.2, 4); [(aire(t, 380 + 80*k, 2700, .50), p(clanc(1.15 + .1*k), t, .50, r, .2), pega(t, .95, .72, k), p(cadena(.3, 7, k), t, .28, .1)) for k, t in enumerate(I)]
    elif clip == 'Rompehuesos': h = I[0]; p(grrr(.5, 140), h - .62, .34, z); p(nam(), h, .75, r); p(crac_(), h + .01, .75, r); pega(h, 1.0, .72); p(chilla_largo(.4), h + .1, .16, r); [p(nam(), h + .35 + .22*k, .26, z) for k in range(3)]; p(yip(500, .14), 2.6, .24, z)
    elif clip == 'Pintura_en_la_cara': h = I[0]; p(psss(.55), h - .05, .44, .05); p(chilla(1, .2), h + .06, .2, r); p(tobogan(620, 300, .5, .05, 7), h + .5, .11, r); p(hum(300, .3, .8), 2.2, .24, z); p(psss(.12), 2.92, .42, .05); p(yip(470, .13), 3.10, .24, z); [p(paso_(k, 260), 2.0 + .3*k, .14, r) for k in range(5)]
    elif clip == 'Firma_pegajosa': h = I[0]; [p(psss(.12, 4600 + 300*(k % 2)), .82 + .125*k, .34, .05) for k in range(4)]; p(plaf(.5), h, .5, r); p(risa_h(5, 430), 2.1, .24, z); [p(estira(.28, 120, 320), t, .16, r) for t in (1.8, 2.4, 3.0)]; [p(pop(240 + 30*k, .08), t, .22, r) for k, t in enumerate((2.08, 2.68, 3.28))]; p(hum(300, .4, 1.2), 3.2, .20, z)
    elif clip == 'Raya_caliente': h = I[0]; p(psss(.40), .72, .36, .05); aire(h - .02, 300, 2200, .4); p(clanc(1.2), h - .03, .44, .05); p(cadena(.35, 9), h - .15, .34); p(flama(), h, .62, .1); p(fuego(2.2), h, .36, .1); pega(h + .04, .8, .6); [p(ay_(520 + 40*k, .14), h + .5 + .34*k, .10, r) for k in range(4)]; p(suspiro_(.2), 3.0, .16, z)
    elif clip == 'Paseo': h = I[0]; p(tablazo(), .30, .34, z); gira_(.4, 1.05, 3); aire(h); p(cadena(.35, 10), h - .15, .36, .1); p(clanc(1.2), h, .52, r); pega(h, .8, .6); p(rueda(2.3, .5, 1.2), h + .25, .34, 0); p(chilla_largo(.8), h + .5, .18, r); [p(caida(), t, .24, r) for t in (1.95, 2.35, 2.75, 3.1)]; p(chirrido(.35), 3.28, .20, z); p(yip(520, .14), 2.2, .26, z)
    elif clip == 'Candado_al_tobillo': h = I[0]; gira_(.1, 1.0, 4, .2); p(ras(.3, 1500), h - .26, .28, .1); p(cadena(.3, 9), h - .2, .34, .1); p(clanc(1.3), h, .50, r); p(candado_(), h + .05, .50, r); pega(h, .6, .42); p(estira(.4, 130, 300), h + .5, .18, r); [p(cadena(.2, 5, k), h + .65 + .32*k, .20, r) for k in range(3)]; p(yip(480, .13), 2.3, .22, z)
    elif clip == 'Palanca': a, b = I; p(tablazo(), .5, .30, z); p(pisoton(), a, .6, z); p(tablazo(), a, .8, .05); pega(a, .9, .75); p(tobogan(480, 1500, .45, .02, 6), a + .04, .13, r, .3); p(tobogan(1500, 420, .40, .02, 6), b - .42, .12, r, .3); cae(b, 2, 1.0); p(bum(.5), b, .30, r); p(estrellas(5, .18), b + .3, .12, r); p(oh_(330, .3, 1.2), b - .5, .24, z)
    elif clip == 'Patineta_suelta': a, b = I; p(tablazo(), .92, .44, z); p(rueda(.42, 1.0, 1.3), .92, .40, .05); p(tablazo(), a, .60, r); pega(a, .8, .62); cae(a + .55, 1, .7); p(rueda(.9, 1.2, .8), a + .35, .24, .3); p(tablazo(), b, .50, r); pega(b, .6, .45, 1); p(tablazo(), 3.1, .34, z); p(yip(500, .13), 3.25, .24, z)
    elif clip == 'Derrape': h = I[0]; p(tablazo(), .55, .30, z); p(rueda(.75, .5, 1.3), .58, .40, z); p(chirrido(.5, 1700), h - .16, .30, .05); p(ras(.5, 1900), h - .1, .34, .05); pega(h, 1.1, .9); p(ras(.4, 900), h + .15, .24, r); cae(h + .72, 1, .6)
    elif clip == 'Hoyo_pintado': h = I[0]; p(psss(.5, 3600), .42, .36, z); p(tobogan(900, 160, .42, .02, 5), .98, .20, z, .4); p(boing(320, 160, .2), 1.36, .22, z, .5); p(pel(2), 1.7, .14, -.3); p(burbujeo(), 1.75, .20, r, .4); [p(paso_bajo(golpe_seco(90, 50, .1, .6, 700), 500), h - .72 + .18*k, .30 + .06*k, r) for k in range(4)]; p(bum(.9), h, .60, r); p(grrr(.4, 170), h - .05, .44, r); p(nam(), h + .02, .7, r); pega(h, 1.2, .95); p(tobogan(500, 1300, .35, .02, 6), h + .05, .12, r, .3); cae(h + .72, 2, .9); p(estrellas(5, .18), h + .95, .12, r)
    elif clip == 'Carcajada': h = I[0]; [p(hum(330 + 20*k, .10, 1.1), .35 + .42*k, .22 + .03*k, z) for k in range(3)]; p(aspira(.9, 260, 420), h - .98, .34, z); p(risa_h(13, 420, .115, 1.03), h, .62, -.05, .45); p(risa_h(11, 640, .125, 1.02), h + .06, .20, .35, .7); p(risa_h(9, 300, .14, 1.02), h + .1, .20, -.4, .7); p(chilla_largo(.7), h + .15, .18, r); [p(paso_(k, 260), h + .3 + .10*k, .26 - .02*k, r + .06*k) for k in range(8)]; p(suspiro_(.4), 4.5, .24, z)
    elif clip == 'Bombardeo': p(silbido(('E6', 'A6'), .12), .34, .12, z); p(alitas(.8), .5, .16, -.2); p(pel(2), .75, .16, -.1); [(p(tobogan(1700 - 150*k, 700, .28, .01, 5), t - .30, .10, r, .3), p(plop(), t, .55, r), p(plaf(.5), t + .01, .42, r), p(metalico(1500 + 200*k, .3, (1, 1.6, 2.4), 16), t, .24, r), p(chilla(k, .16), t + .05, .18, r)) for k, t in enumerate(I)]; p(alitas(.6), 2.8, .14, -.2); p(pel(3), 3.1, .18, z)
    elif clip == 'Remolino': [p(fuu(.26, 380 + 60*k, 2300 + 180*k, .5), .45 + .22*k, .34, -.3 + .2*(k % 4)) for k in range(8)]; p(cadena(1.6, 26), .5, .26, z); [(p(clanc(1.0 + .1*k), t, .46, (-.3, .3, .1)[k], .2), pega(t + .02, .9, .6, k)) for k, t in enumerate(I)]; cae(I[2] + .4, 1, .7); p(caida(), I[2] + .5, .5, -.4); p(tobogan(900, 420, .5, .05, 7), I[2] + .7, .12, z)
    elif clip == 'Globo_de_chicle': h = I[0]; p(mastica(3), .05, .30, z); p(infla(.75), .95, .16, z); p(suelta(), 1.72, .20, z); p(tobogan(420, 620, .85, .05, 4), 1.75, .10, .1, .3); p(plop(), h, .85, r); p(plaf(.6), h + .02, .60, r); p(chilla(1, .2), h + .06, .2, r); [p(estira(.3, 120, 330), t, .18, r) for t in (3.1, 3.7, 4.3)]; p(yip(500, .14), 3.2, .24, z); p(mastica(2), 4.5, .18, z)
    elif clip == 'Pogo': h = I[0]; [(p(pisoton(), t, .5, z), p(tierra(), t, .16)) for t in (1.333, 2.0)]; [p(coro('ei', 300 + 40*k, .16), t, .30, (-.4, .4, -.2, .2)[k % 4], .3) for k, t in enumerate((1.0, 1.333, 1.667, 2.0))]; p(bum(.9), h, .60); p(coro('ei', 360, .30), h, .55, 0, .4); p(grrr(.6, 170), h + .05, .40, z); p(crepitar(1.0, 90, .8), h, .12)
    elif clip == 'Obra_maestra':
        h = I[0]; p(silbido(('B5', None, 'D6', 'E6', None, 'D6', 'B5')), .1, .10, z); lata((.10, .333, .667, 1.0), .5); p(tablazo(), 1.1, .34, z); p(rueda(3.6, .7, 1.1), 1.2, .28, 0); p(psss(3.2, 4800), 1.45, .20, .1); [p(chirrido(.2, 1900), 1.9 + .8*k, .08, -.3 + .2*k) for k in range(4)]; p(pel_susto(), 4.5, .16, -.2); p(cadena(.4, 10), h - .4, .36); p(clanc(1.3), h - .02, .55); p(flama(), h, .95); p(bum(1.5, 3), h, .80, 0, .35); p(fuego(2.2), h, .55); p(chilla_largo(.7), h + .15, .20, r); p(risa_h(8, 420), h + .7, .36, z, .3); [p(ay_(520 + 40*k, .14), h + .6 + .34*k, .10, r) for k in range(4)]
        p(hum(290, .6, .8), 7.55, .28, z); p(pel(1), 8.15, .16, z); p(papel(.10), 8.10, .22, z); p(rezonga(200, .3), 8.6, .30, z)
    elif clip == 'Saludo': lata((.35, .68, 1.01)); p(psss(.95), I[0], .44, 0); p(risa_h(7, 430), I[1] + .05, .34, z, .2); p(pel(3), I[1] + .2, .14, z); p(yip(520, .16), 3.6, .28, z)
    # ------------------------------------------------------------------ la vida
    elif clip == 'Firma_el_muro': a, b, c, pe, ca = I; lata((.45, .72, 1.0), .34); [p(psss(.32, 5000 + 300*k), t, .36, (-.2, 0, .2)[k]) for k, t in enumerate((a, b, c))]; p(yip(470, .14), 3.5, .26, z); p(risa_h(3, 430), 3.7, .22, z); p(silbido((None, 'E6')), 4.1, .05); p(oh_(300, .22, .8), 4.35, .24, z); [p(psss(.07, 6500), pe + .09*k, .20) for k in range(6)]; p(tela(.2), 5.95, .16); p(golpe_seco(200, 90, .08, .7, 2400), ca, .40); p(madera(700, .06), ca, .3); p(hum(320, .22, 1.2), ca + .3, .22, z); p(brillitos(('E6', 'A6')), 7.02, .16, z, .3)
    elif clip == 'Recicla': va, ti = I; lata((.35, .75, 1.15), .16); p(papel(.06), 1.6, .1); p(oh_(320, .3, .75), va, .26, z); p(pel(1), va + .2, .14, z); p(rezonga(210, .25), 2.5, .24, z); p(tablazo(), 2.98, .40, .3); p(silbido(('C6', 'E6')), 3.35, .07, z); p(fuu(.4, 600, 2000, .4), ti - .6, .22, .1); p(metalico(1300, .4, (1, 1.6, 2.5), 13), ti, .42, .3, .25); p(metalico(900, .3, (1, 1.6), 16), ti + .13, .24, .3, .25); p(coro('ei', 320, .18), ti + .30, .20, 0, .3); p(pel(3), ti + .15, .18, z); p(yip(480, .14), 4.9, .26, z)
    elif clip == 'Truco': ca, br, si = I; p(tablazo(), .30, .36); p(hum(300, .2, 1.1), .75, .20, z); p(tablazo(), 1.18, .55); p(fuu(.3, 500, 2200, .4), 1.2, .3); p(tobogan(700, 1200, .2, .02, 5), 1.36, .10, z); p(caida(), ca, .95); p(bum(.4), ca, .30); p(ay_(430, .35), ca + .04, .38, z); p(tablazo(), ca + .16, .30, .35); p(risa_h(4, 760, .10), ca + .35, .12, z); p(estrellas(4, .18), ca + .4, .10); p(rezonga(200, .3), 2.5, .30, z); p(tablazo(), 2.9, .34); p(aspira(.35, 300, 480), 3.6, .22, z); p(tablazo(), br - .52, .60); p(fuu(.42, 500, 3000, .45), br - .5, .40); p(tablazo(), br, .70); p(rueda(.3, .8, .4), br, .20); p(coro('ei', 340, .3), br + .22, .42, 0, .4); p(risa_h(5, 440), br + .35, .30, z); p(papel(.10), si, .26, z); p(campanita(), si + .02, .22, z, .3); p(oh_(430, .2, 1.4), si + .36, .32, z); [p(voz(420 + 40*(k % 2), 380, .09, 'ae', ronco=.6), si + .74 + .13*k, .24, z) for k in range(5)]; p(pel(2, .8), 7.2, .16, z); p(rezonga(190, .3), 7.55, .24, z)
    elif clip == 'Globo': pi, su = I; p(mastica(2), .05, .26, z); [p(infla(d), t, .15, z) for t, d in ((.8, .28), (1.18, .4), (1.68, .5), (2.28, .6))]; p(oh_(420, .2, 1.5), 2.3, .26, z); p(tobogan(320, 640, 1.2, .03, 4), 2.4, .10, 0, .4); p(alitas(.7), 3.05, .16, -.2); p(pel(1), 3.5, .16, -.2); p(plop(), pi, .95, 0, .2); p(tobogan(1200, 300, .5, .02, 5), pi + .1, .16, z); p(ay_(480, .35), pi + .12, .34, z); p(caida(), su, 1.0); p(bum(.5), su, .34); p(estrellas(6, .18), su + .3, .12); p(risa_h(5, 430), 5.75, .30, z); p(pel(3), 5.9, .16, z)
    elif clip == 'Cruce': a = I[0]; [p(pisoton(), t, .30, z) for t in (.30, .62)]; [p(madera(2100 + 260*(k % 4), .02), .3 + .16*k, .05, -.2 + .012*k) for k in range(38)]; p(chirrido(.16, 1900), a, .16); p(alarma(), a, .20, 0, .3); p(oh_(430, .2, 1.5), a + .02, .32, z); p(cadena(.4, 7), a, .20); p(silbato_(), 2.3, .14, z, .2); p(silbato_(), 2.85, .12, z, .2); p(hum(340, .3, 1.25), 3.85, .24, z); p(pop(500, .06), 4.32, .30); p(tobogan(700, 1300, .2, .02, 5), 4.33, .08); p(corazon(), 4.75, .28, .05); p(yip(430, .16), 5.45, .20, z)
    elif clip == 'Cresta_de_Pelusa': pi, es = I; p(pel(1, .8), .5, .20, .05); p(hum(300, .25, .85), 1.0, .22, z); p(oh_(330, .2, 1.4), 1.45, .26, z); lata((1.62, 1.95, 2.28), .34); p(pel(1), 2.55, .14); [p(psss(.13, 5600), pi + .16*k, .26) for k in range(6)]; p(yip(470, .14), 4.0, .22, z); p(fuu(.2, 700, 2400), 4.6, .2); p(metalico(1700, .4, (1, 1.6, 2.6), 11), 4.85, .16, -.1, .3); p(pel_susto(), es + .05, .24, .05); p(brillitos(('E6', 'G#6', 'B6', 'E7')), es + .55, .24, .05, .4); [p(pel(1, 1.1 + .04*k), es + .64 + .16*k, .20, .05) for k in range(6)]; p(alitas(.3), 7.05, .18); p(corazon(), 7.45, .34, z); p(trapo(), 7.36, .20, z); p(hum(330, .5, 1.1), 7.6, .28, z); p(pel(2, .85), 8.3, .16, z)
    elif clip == 'Risa_triste': cr, ri, ab = I; p(olfa(3), .25, .28, z); p(hum(330, .3, 1.2), .95, .26, z); p(crac_(), cr, .85); p(madera(1500, .05), cr, .4); p(oh_(400, .15, .8), cr + .12, .20, z); p(yip(430, .10, 1.3), ri, .30, z); p(yip(440, .10, 1.3), ri + .42, .32, z); p(risa_h(12, 420, .118, 1.015), ri + .8, .44, z, .25); p(llorar(1.1), 4.7, .26, z, .35); p(llorar(.8), 5.7, .24, z, .35); p(snif(), 6.65, .28, z); [p(trapo(), ab + .10 + .44*k, .14, z) for k in range(3)]; p(pel(1, .75), 6.4, .18, z); p(pel(2, .8), 7.7, .16, z); p(hum(300, .5, 1.1), 7.95, .28, z); p(corazon(), 8.3, .26, z)
    elif clip == 'Baila_loop': [p(pisoton(), .667*k + .333*0, .22, z) for k in range(4)]
    elif clip == 'Camina_loop': [p(pisoton(), .4*k + .02, .24, z) for k in range(7)]; p(ras(2.5, 1500), 0, .13, -.2); [p(cadena(.3, 5, k), .4*k, .12, -.1) for k in range(6)]
    elif clip == 'Patina_loop': p(rueda(2.6, 1.0, 1.0), 0, .34); [p(ras(.12, 900), .28 + .667*k, .14, z) for k in range(4)]; p(risa_h(4, 440), 1.2, .22, z)
    elif clip == 'Bloqueo': b = I[0]; p(tablazo(), .20, .24, z); p(porrazo(1.1), b, .85, .1); p(metalico(420, .6, (1, 1.5, 2.3, 3.3), 9), b, .40, z, .3); p(oh_(400, .16, 1.4), .66, .26, z); p(ras(.10, 2600), 1.2, .14, z); p(rezonga(200, .25), 1.58, .26, z)
    elif clip == 'Golpe_fuerte': h, s0 = I; p(porrazo(1.3), h, 1.0, .1); p(ay_(440, .4), h + .03, .36, z); p(caida(), s0, .95); p(bum(.6), s0, .4); p(clanc(.9), s0 + .12, .26, .2); p(alitas(.4), .1, .14, z); p(estrellas(5, .18), s0 + .3, .12); p(risa_h(6, 410), 1.85, .40, z); p(rezonga(190, .3), 2.75, .28, z)
    elif clip == 'Golpe': p(porrazo(1.0), .05, .8, r); p(ay_(440, .2), .08, .3, z)
    elif clip == 'Aturdido_loop': p(estrellas(7, .2), 0, .20, .1); p(hum(280, .6, .7), .3, .22, z)
    elif clip == 'Duerme_loop': [p(paso_bajo(ronquido(), 1000), .30 + 2.667*k, .44, z, .2) for k in range(2)]; [p(pel(1, .55)*.7, 1.7 + 2.667*k, .10, z) for k in range(2)]; p(risa_h(4, 330, .13), 3.0, .16, z)
    elif clip == 'Victoria': a, b, c, pe, se = I; [(p(pisoton(), t, .40, z), p(coro('ei', 300 + 30*k, .2), t - .15, .34 + .05*k, 0, .4)) for k, t in enumerate((a, b, c))]; p(oh_(400, .16, 1.4), 2.4, .22, z); p(pel_susto(), 2.75, .16, .05); p(pel(4, 1.1), pe + .1, .28, .05, .3); p(coro('oa', 300, .5), pe, .30, 0, .5); p(risa_h(3, 430), 4.4, .22, z); p(tela(.25), se - .2, .18); p(hum(310, .4, 1.2), se, .26, z); p(risa_h(8, 430), 6.8, .38, z, .25)
    elif clip == 'Muerte': h, av, ca = I; p(porrazo(1.2), h, .95, .1); p(ay_(440, .35), h + .03, .34, z); p(hum(280, .4, .7), .65, .22, z); p(alarma(), 1.30, .16, 0, .3); p(oh_(380, .16, 1.4), 1.42, .28, z); p(tela(.18), 1.8, .16); p(golpe_seco(180, 90, .10, .8, 2200), av, .50, .15); p(tierra(), av, .24, .15); p(hum(320, .25, 1.2), 2.7, .24, z); p(suspiro_(.35), 3.05, .20, z); p(caida(), ca, 1.0); p(bum(.7), ca, .42); p(cadena(.4, 8), ca + .05, .24, .2); p(alitas(.5), 3.3, .14, z); p(pel(1, .8), 5.3, .20, .15); p(pel(1, .6), 6.5, .16, .15)
def candado_(): return pico(mix(metalico(1500, .08, (1, 1.7), 40), une_((metalico(1150, .10, (1, 1.6), 36), .07, 1.0))))
def silbato_(): n, t = T(.22); return pico((np.sin(2*np.pi*2650*t) + .6*np.sin(2*np.pi*2790*t))*(.6 + .4*np.sign(np.sin(2*np.pi*38*t)))*ap(n, .01, .03))
def burbujeo(): return une_(*[(pop(150 + 50*(k*3 % 4), .07), .13*k, .6) for k in range(7)])

# ------------------------------------------------------------------------------ canciones. Punk en mi; ska en la menor. Corcheas: (corchea, nota, cuánto dura, desde dónde se resbala)
MI = 40
VUELTAS = dict(a=(0, 3, -2, 5), b=(0, 0, 5, 7), c=(0, 8, 3, -2), d=(5, 0, 7, 3)); TER = {0: 4, 3: 4, -2: 4, 5: 4, 7: 4, 8: 4}
TEMA = [[(0, 'B4', 1, None), (1, 'B4', 1, None), (2, 'D5', 1, None), (3, 'E5', 2, 'D5'), (5, 'D5', 1, None), (6, 'B4', 2, None)], [(0, 'G4', 1, None), (1, 'B4', 1, None), (2, 'D5', 2, None), (4, 'B4', 1, None), (5, 'A4', 1, None), (6, 'G4', 2, None)], [(0, 'A4', 1, None), (1, 'B4', 1, None), (2, 'D5', 1, None), (3, 'F#5', 2, 'E5'), (5, 'E5', 1, None), (6, 'D5', 2, None)], [(0, 'E5', 4, 'D5'), (4, 'C#5', 2, None), (6, 'B4', 2, None)]]
SKA_AC = [(57, 60, 64), (57, 62, 65), (55, 59, 62), (55, 60, 64), (57, 60, 64), (57, 62, 65), (56, 59, 64), (57, 60, 64)]; SKA_BA = [(45, 48, 52, 48), (50, 53, 57, 53), (43, 47, 50, 47), (48, 52, 55, 52), (45, 48, 52, 55), (50, 53, 57, 53), (40, 44, 47, 44), (45, 52, 45, 40)]
SKA_T = [[(0, 'A4', 1, None), (1, 'C5', 1, None), (2, 'E5', 2, 'D5'), (4, 'D5', 1, None), (5, 'C5', 1, None), (6, 'A4', 2, None)], [(0, 'D5', 1, None), (1, 'F5', 1, None), (2, 'A5', 2, 'G5'), (4, 'G5', 1, None), (5, 'F5', 1, None), (6, 'D5', 2, None)], [(0, 'G5', 1, None), (1, 'F5', 1, None), (2, 'D5', 1, None), (3, 'B4', 2, None), (5, 'G4', 1, None), (6, 'B4', 1, None), (7, 'D5', 1, None)], [(0, 'E5', 3, 'D5'), (3, 'C5', 1, None), (4, 'G4', 3, None)],
         [(0, 'E5', 1, None), (1, 'E5', 1, None), (2, 'C5', 1, None), (3, 'E5', 2, None), (5, 'A5', 3, 'G5')], [(0, 'F5', 2, None), (2, 'D5', 2, None), (4, 'A4', 2, None), (6, 'D5', 2, None)], [(0, 'E5', 1, None), (1, 'D5', 1, None), (2, 'B4', 1, None), (3, 'G#4', 2, None), (5, 'B4', 1, None), (6, 'E5', 2, None)], [(0, 'A4', 5, 'G#4')]]
class Banda:
    """Toca dentro de un tramo: nada suena después de `fin`, salvo lo que se deja sonar a propósito."""
    def __init__(s, Z, t0, fin, vol): s.Z, s.t0, s.fin, s.vol = Z, t0, fin, vol
    def pon(s, x, t, v, lado=0.0, eco=.10, cola=.0):
        a = s.t0 + t
        if a >= s.fin - .02 or t < -.01: return
        n = int((s.fin - a + cola)*SR); x = np.asarray(x)
        if len(x) > n: x = x[:n].copy(); m = min(int(.03*SR), n); x[-m:] *= np.linspace(1, 0, m)
        s.Z.poner(x, a, v*s.vol, lado, eco)
    def guita(s, m, t, seg, muda=False, v=1.0): [s.pon(acorde(m, seg, muda, k), t + .005*k, .27*v, l, .06) for k, l in enumerate((-.7, .7))]
    def punk(s, vuelta, t0, t1, bate='punk', v=1.0, desde=0, guit=True):
        """Corcheas parejas: un acorde por compás, el bajo corre por debajo."""
        k = 0
        while t0 + k*E_ < t1 - .01:
            t = t0 + k*E_; c = (desde + k) // 8; i = (desde + k) % 8; st = VUELTAS[vuelta][c % 4]; nx = VUELTAS[vuelta][(c + 1) % 4]
            if guit: s.guita(MI + st, t, E_*.94, i % 2 == 1 and i != 7, v)
            s.pon(bajo_p(MI - 12 + st + (0, 0, 7, 0, 12, 0, 7, (nx - st) // 2 if abs(nx - st) > 2 else 10)[i], E_*.95), t, .46*v, 0, .02); k += 1
        s.bate(bate, t0, t1, v, desde)
    def bate(s, tipo, t0, t1, v=1.0, desde=0):          # corcheas: charles, caja, bombo
        G = dict(punk=('xxxxxxxx', '..x...x.', 'x..xx...'), doble=('x.x.x.x.', '.x.x.x.x', 'x.x.x.x.'), medio=('x.x.x.x.', '....x...', 'x..x..x.'), ska=('.x.x.x.x', '........', '....x...'), marcha=('x.x.x.x.', '..x...xx', 'x...x...'))[tipo]; k = 0
        while t0 + k*E_ < t1 - .01:
            i = (desde + k) % 8; t = t0 + k*E_
            if G[0][i] == 'x': s.pon(charles(tipo == 'ska' or tipo == 'medio'), t, .15*v, .35, .05)
            if G[1][i] == 'x': s.pon(tarro_(), t, .46*v, .05, .20)
            if G[2][i] == 'x': s.pon(bom(), t, .60*v, 0, .03)
            if tipo == 'ska' and i == 4: s.pon(aro_(), t, .30*v, .1, .2)
            k += 1
    def golpe(s, t, st=0, seg=.9, v=1.1, gritan=False):
        s.guita(MI + st, t, seg, False, v*1.1); s.pon(bajo_p(MI - 12 + st, seg), t, .55*v, 0, .02); s.pon(plato(), t, .32*v, .3, .25); s.pon(plato(1.6, 11), t, .24*v, -.35, .25); s.pon(bom(), t, .8*v); s.pon(tarro_(), t, .42*v, .05, .3)
        if gritan: s.pon(coro('ei', 310, .20), t, .30*v, -.2, .35); s.pon(coro('ei', 350, .20), t + .01, .24*v, .3, .35)
    def sube(s, t0, t1, st=0, v=.8):
        """El bajo solo, apurándose; en el último pulso entra el redoble."""
        n = int(round((t1 - t0)/E_)); [s.pon(bajo_p(MI - 12 + st + (12 if k % 4 == 3 else 0), E_*.9), t0 + E_*k, .50*v*(.6 + .4*k/max(1, n - 1)), 0, .03) for k in range(n)]; [s.pon(charles(), t0 + B*k, .14*v, .35) for k in range(int(round((t1 - t0)/B)))]; [s.guita(MI + st, t1 - E_*(4 - k), E_*.8, True, v*(.4 + .15*k)) for k in range(4)]; [s.pon(tarro_(), t1 - B + B/4*k, (.18 + .08*k)*v, .1, .12) for k in range(4)]
    def tema(s, c, t, v=1.0, oct=0, L=TEMA, inst=octavas): [s.pon(inst(nota(q) + 12*oct, d*E_*.96, nota(b) + 12*oct if b else None), t + a*E_, .24*v, .12, .28) for a, q, d, b in L[c % len(L)]]
    def ska(s, t0, t1, v=1.0, c0=0, tema=True, inst=trombon, oct=-1, bate=True, guit=True):
        c = c0; t = t0
        while t < t1 - .01:
            for i in range(4):
                x = t + i*B
                if x < t1 - .01: s.pon(bajo_p(SKA_BA[c % 8][i], B*.86), x, .46*v, 0, .03)
                if guit and x + E_ < t1 - .01: s.pon(rasgo(tuple(m + 12 for m in SKA_AC[c % 8])), x + E_, .30*v, .35, .12)
            if tema: [s.pon(inst(nota(q) + 12*oct, d*E_*.92, nota(b) + 12*oct if b else None), t + a*E_, .24*v, -.15, .22) for a, q, d, b in SKA_T[c % 8] if t + a*E_ < t1 - .01]
            c += 1; t += CP
        if bate: s.bate('ska', t0, t1, v)
    def suave_(s, t0, t1, v=1.0, c0=0, inst='caja'):
        """La misma canción, cantada bajito: cajita de música y cuerdas."""
        c = c0; t = t0
        while t < t1 - .01:
            [s.pon(campana(N_(q)*2, d*E_*1.4, .7) if inst == 'caja' else limpia(nota(q), d*E_*1.5), t + a*E_, (.20 if inst == 'caja' else .28)*v, .1, .45, .3) for a, q, d, _ in SKA_T[c % 8] if t + a*E_ < t1 - .02]; A = SKA_AC[c % 8]; [s.pon(limpia(A[(0, 1, 2, 1)[j]], B*1.6), t + B*j, .17*v, (-.2, .2)[j % 2], .35, .25) for j in range(4) if t + B*j < t1 - .02]; c += 1; t += CP
def musica(Z, video, G, t0, d):
    """Cada escena es un pedazo de la misma canción: la lata, el golpe y la vuelta."""
    k = 0
    for i, e in enumerate(G):
        c = e['clip']; D = d[i]; ult = i == len(G) - 1; b = lambda v=1.0, corta=0.0: Banda(Z, t0[i], t0[i] + D - corta + (.35 if ult else 0), v); B_ = b(.95); IM = e['_i']
        if video == 'ataques':
            if c == 'Idle_loop': B_.golpe(0, 0, .30, .9, True); B_.punk('a', B, D, v=.9, desde=2); B_.tema(0, CP, .8)
            elif c == 'Te_vio': B_.pon(bajo_p(28, .8), 0, .3); B_.sube(CP, 2*CP, 0, .8); B_.golpe(2*CP, 0, .9, 1.1, True)
            elif c == 'Carcajada': B_.sube(0, CP, 0, .6); B_.pon(bajo_p(28, 1.2), CP, .35); B_.golpe(2*CP, 0, .5, .9); B_.punk('c', 2*CP + 4*B, D, 'medio', .8)
            elif c == 'Hoyo_pintado': B_.sube(0, CP*.75, 0, .6); [B_.pon(bajo_p(28 + (0, 0, 1, 0)[j % 4], E_*.8), CP + E_*j, .22 + .03*j, 0, .1) for j in range(7)]; B_.golpe(2*CP, 0, .35, 1.2, True); B_.punk('b', 2*CP + B, D, v=.9, desde=2)
            elif c == 'Pogo': B_.bate('marcha', 0, CP, .7); [B_.pon(bajo_p(28, E_*.9), E_*j, .40) for j in range(8)]; B_.punk('a', CP, 2*CP, 'doble', .8); B_.golpe(2*CP, 0, .3, 1.25, True); B_.punk('a', 2*CP + B, D, 'doble', 1.0, desde=2); B_.tema(0, 2*CP, .8, 1)
            elif c == 'Globo_de_chicle': B_.ska(0, CP, .7, 0, False, bate=True); B_.pon(bajo_p(33, 1.2), CP, .3); B_.golpe(2*CP, 5, .35, 1.0); B_.punk('d', 2*CP + B, D, v=.85, desde=2)
            elif c == 'Obra_maestra':
                B_.bate('marcha', 0, CP, .6); [B_.pon(bajo_p(28 + (0, 0, 3, 5)[j // 2], E_*.9), E_*j, .42) for j in range(8)]; B_.punk('a', CP, 3*CP, 'punk', .72); [B_.tema(j, CP*(1 + j), .85) for j in range(2)]; B_.punk('c', 3*CP, 4*CP - .01, 'doble', .85); B_.tema(2, 3*CP, .9, 1); B_.golpe(4*CP, 0, 1.2, 1.4, True); B_.punk('b', 5*CP, 5.5*CP, 'doble', .9); [B_.pon(trombon(nota(q) - 12, n_, None), 5.75*CP + t, .16, .1, .35) for t, q, n_ in ((0, 'E5', .18), (.2, 'D#5', .18), (.4, 'D5', .18), (.6, 'C#5', .5))]
            elif c == 'Saludo': B_.sube(0, CP, 0, .7); B_.punk('b', CP, 7*B - .01, 'medio', .5, guit=False); B_.golpe(7*B, 0, .3, 1.1, True); B_.punk('a', 8*B, 3*CP - B, v=.9); B_.golpe(3*CP - B, 0, 1.2, 1.1, True)
            else:
                h = IM[0]; n = 'abcd'[k % 4]; B_.sube(0, h, VUELTAS[n][0], .78)
                if c in ('Vaiven', 'Bombardeo'): [B_.golpe(t, (0, 3, 5)[j], .30, .95) for j, t in enumerate(IM)]; B_.punk(n, IM[-1] + 2*B, D, v=.9, desde=4)
                elif c == 'Remolino': [B_.golpe(t, (0, 3, 5)[j], .28, .9) for j, t in enumerate(IM)]; B_.punk(n, IM[-1] + B, D, 'doble', .9, desde=6)
                elif c in ('Palanca', 'Patineta_suelta'): B_.golpe(IM[0], VUELTAS[n][0], .3, 1.05); B_.punk(n, IM[0] + B, IM[1] - .01, v=.7, desde=2); B_.golpe(IM[1], 0, .3, 1.1, True); B_.punk(n, IM[1] + B, D, v=.9, desde=2)
                else: B_.golpe(h, VUELTAS[n][0], .30, 1.1, k % 2 == 0); B_.punk(n, h + B, D, 'doble' if c in ('Paseo', 'Derrape') else 'punk', .9, desde=2); k % 3 == 1 and B_.tema(k // 3, h + CP, .8)
                k += 1
        else:
            p = lambda *a: B_.pon(*a)
            if c == 'Idle_loop': B_.golpe(0, 0, .30, .9, True); B_.punk('a', B, CP, v=.85, desde=2); B_.ska(CP, D, 1.0, 0)
            elif c == 'Firma_el_muro': B_.ska(0, 2.5*CP, .85, 1, True); [p(trombon(nota(q) - 12, .15), 3*CP + t, .14, 0, .3) for t, q in ((0, 'E5'), (.17, 'G5'))]; p(bajo_p(33, .3), 3.25*CP, .3); B_.suave_(3.75*CP, 4.75*CP, 1.1, 2); B_.ska(4.75*CP, D, .8, 5, True)
            elif c == 'Recicla': B_.ska(0, 1.5*CP, .8, 2, True); B_.ska(2*CP, 3.25*CP - .02, .7, 5, False); B_.golpe(3.25*CP, 5, .3, .7); B_.ska(3.5*CP, D, .95, 7)
            elif c == 'Truco': B_.sube(0, .9*CP, 0, .6); [p(trombon(nota(q) - 12, n_, None), 1.75*CP + t, .16, .1, .3) for t, q, n_ in ((0, 'E5', .16), (.18, 'D#5', .16), (.36, 'D5', .5))]; B_.sube(2.25*CP, 3*CP, 0, .7); B_.golpe(3.5*CP, 0, .35, 1.2, True); B_.punk('a', 3.5*CP + B, 4.5*CP - .01, 'doble', .9, desde=2); B_.tema(0, 3.5*CP, .8, 1); [p(trombon(nota(q) - 12, .16), 5*CP + t, .14, .1, .3) for t, q in ((.34, 'A4'), (.5, 'E4'))]
            elif c == 'Globo': B_.ska(0, 1.5*CP, .75, 0, False); [p(limpia(m, .7), 1.75*CP + B*j, .20, .1, .45) for j, m in enumerate((69, 72, 76, 81))]; B_.golpe(3.5*CP, 0, .3, .7); B_.ska(4*CP, D, .9, 6)
            elif c == 'Cruce': B_.ska(0, CP - .05, .85, 3); B_.suave_(1.5*CP, D, 1.1, 0, 'cuerda')
            elif c == 'Baila_loop': B_.ska(0, D, 1.15, 0)
            elif c == 'Camina_loop': B_.ska(0, D, 1.05, 4)
            elif c == 'Patina_loop': B_.punk('a', 0, D, 'doble', .95); B_.tema(0, 0, .9); B_.tema(1, CP, .9)
            elif c == 'Cresta_de_Pelusa': B_.suave_(0, 4*CP - .02, 1.05, 0); B_.suave_(4*CP, 5*CP, .9, 4); B_.ska(5*CP + 2*B, D, .75, 6, True)
            elif c == 'Risa_triste': B_.ska(0, 1.2*CP, .8, 1); B_.suave_(2.25*CP, D, 1.05, 4, 'cuerda')
            elif c == 'Bloqueo': B_.golpe(B, 0, .4, .8); B_.ska(CP, D, .85, 6)
            elif c == 'Golpe_fuerte': B_.sube(2*CP - 2*B, 2*CP, 0, .6); B_.golpe(2.25*CP, 0, .5, .9)
            elif c == 'Aturdido_loop': [p(trombon(nota('A4') - 12 + x, .16), E_*j, .12, .3*(-1)**j, .3) for j, x in enumerate((0, 1, 0, -1, 0, 1, -1, -2))]
            elif c == 'Duerme_loop': B_.suave_(0, D, .85, 0)
            elif c == 'Victoria': B_.sube(0, .5*CP, 0, .7); B_.punk('a', .5*CP, 1.75*CP, 'doble', .95); B_.golpe(2.5*CP, 0, 1.0, 1.1, True); B_.suave_(3.5*CP, 5*CP - .02, 1.0, 6); B_.punk('b', 5*CP, D, v=.95); B_.tema(3, 5*CP, .9)
            elif c == 'Muerte': p(bajo_p(28, 1.0), .5*CP, .34); [p(trombon(nota(q) - 12, .15), 1.5*CP + t, .13, 0, .3) for t, q in ((0, 'E5'), (.17, 'A5'))]; B_.golpe(ca_ := IM[2], 0, .8, .7); B_.suave_(3*CP + 2*B, D, 1.0, 6)
def ecualiza(x, g):          # graves, medios y brillo en dB: que la guitarra se oiga también en un teléfono
    f = np.fft.rfftfreq(x.shape[1], 1/SR); q = np.interp(np.log10(f + 1), np.log10([1, 90, 170, 500, 1500, 3500, 7000, 12000]), [g[0], g[0], 0, g[1]*.5, g[1], g[2], g[2]*1.2, g[2]]); return np.fft.irfft(np.fft.rfft(x)*10**(q/20), x.shape[1])
def pista(video):
    import punk_video as V
    T_ = V.tiempos(); G = [dict(e, _i=T_['_pega'].get(e['clip'], [])) for e in V.guiones(T_)[video]]; d = [V.cuadros_de(e)/V.FPS for e in G]; t0 = np.concatenate([[0], np.cumsum(d)]); total = float(t0[-1]); S, M = Mezcla(total + .4, False), Mezcla(total + .4, False)
    for i, e in enumerate(G):
        def p(x, t, v=.5, lado=0.0, eco=.16):
            if -.05 < t < d[i] - .03 and v > 0: t = max(0.0, t); q = int((d[i] - t + .25)*SR); x = np.asarray(x)[:q].copy(); m = min(int(.05*SR), len(x)); x[-m:] *= np.linspace(1, 0, m); S.poner(x, float(t0[i]) + t, v, lado, eco)
        efectos(p, e['clip'], T_)
    musica(M, video, G, t0, d); ir = respuesta_sala(1.0, .42, 9); out = []
    for Z in (S, M): moj = np.array([signal.oaconvolve(Z.envio[c], ir[c])[:Z.n] for c in range(2)]); out.append(Z.seco + moj*.9)
    sfx, mus = out; e = paso_bajo(np.abs(sfx).max(0), 6); du = 1/(1 + np.clip(e, 0, 1)*1.5); x = sfx*.95 + mus*du*(.90 if video == 'ataques' else 1.0); n = int(total*SR); x = x[:, :n]; t = np.arange(n)/SR; x = x*np.minimum(1, (total - t)/.7).clip(0, 1)*np.minimum(1, t/.06); x = ecualiza(x, (-4.0, 1.5, 1.8) if video == 'ataques' else (-2.0, 1.0, 5.0)); return dominar(nivelar(paso_alto(x, 35)), -17.0, .72)
def junta(video, salida, crf=26):
    import punk_video as V
    G = V.guiones(V.tiempos())[video]; l = f'{V.OUT}/{video}.txt'; open(l, 'w').writelines(f"file '{V.OUT}/{video}_{i:02d}.mp4'\n" for i in range(len(G))); w = f'{V.OUT}/{video}.wav'; x = pista(video); guardar(x, w); tmp = salida.replace('.mp4', '.tmp.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', l, '-i', w, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', str(crf), '-pix_fmt', 'yuv420p', '-af', 'alimiter=limit=.52:level=0:attack=2:release=60', '-c:a', 'aac', '-aac_coder', 'fast', '-b:a', '256k', '-movflags', '+faststart', '-shortest', tmp], check=True); os.replace(tmp, salida); print(salida, round(x.shape[1]/SR, 2), 's', round(os.path.getsize(salida)/1e6, 1), 'MB')

if __name__ == '__main__':
    if sys.argv[1] in ('ataques', 'vida'): guardar(pista(sys.argv[1]), sys.argv[2])
    else:
        import punk_video as V
        Z = Mezcla(12, False); q = lambda x, t, v=.5, lado=0.0, eco=.16: Z.poner(np.asarray(x), t, v, lado, eco); efectos(q, sys.argv[1], V.tiempos()); guardar(Z.seco, sys.argv[2])
