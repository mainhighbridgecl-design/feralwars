"""El sonido de los videos del Jabalí Rockero: una banda entera hecha con números. Guitarra de cuerdas pulsadas que pasan por una distorsión,
bajo, batería y los efectos de cada golpe. Todo va a 150 pulsos por minuto y los riffs son propios, compuestos para él.

Cada escena dura medios compases enteros y su golpe cae en el segundo 1.6: ahí entra la banda completa.
Uso: python3 herramientas/rockero_sonido.py ataques|vida salida.wav      o      python3 herramientas/rockero_sonido.py <Clip> salida.wav
"""
import math, os, subprocess, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); sys.path.insert(0, os.path.join(AQUI, 'audio'))
from sinte import *
from ardilla_sonido import *
from comando_sonido import une_, porrazo, trapo, caida, chilla, chilla_largo, tela, papel, crac_, corazon, campanita, alarma, llora_, bramido, rezonga, ja
from zorrillo_sonido import chi, chi_susto, chi_orden, alitas, fuego, flama, plaf, estrellas, olfa, vuela_, bum, pisoton, pssh, tierra, rebota
from piloto_sonido import al_video
from functools import lru_cache
P, S_ = .4, .1          # un pulso y una semicorchea
N_ = lambda q: frec(nota(q))
def ap(n, a=.004, c=.02): e = np.ones(n); i = min(n, int(a*SR)); j = min(n, int(c*SR)); e[:i] *= np.linspace(0, 1, i); e[n - j:] *= np.linspace(1, 0, j); return e

# ------------------------------------------------------------------------------ la banda
@lru_cache(None)
def cuerda_(f, seg, brillo=.55, dec=.996, sem=0):
    """Una cuerda pulsada: ruido corto que da vueltas y se va apagando."""
    n = int(seg*SR); L = SR/f - .5; k = int(L); fr = L - k; r = np.random.default_rng(int(f*10) + sem); x = np.zeros(n); q = min(n, k + 2); x[:q] = paso_bajo(r.uniform(-1, 1, max(q, 60)), 900 + 5200*brillo)[:q]; a = np.zeros(k + 3); a[0] = 1; a[k] -= dec*.5*(1 - fr); a[k + 1] -= dec*.5; a[k + 2] -= dec*.5*fr; return signal.lfilter([1.0], a, x)
def caja_(x, gana=9.0, voz_=1.0):
    """La distorsión y el parlante del amplificador."""
    x = paso_alto(x, 110); x = x/(np.max(np.abs(x)) + 1e-9); y = np.tanh(gana*x + .25) - math.tanh(.25); y = np.tanh(1.6*paso_banda(y, 90, 5200)); y = paso_bajo(y, 4300*voz_, 4); return y + .40*paso_banda(y, 1500, 2700) - .15*paso_banda(y, 380, 620) + .70*paso_banda(y, 100, 260)
@lru_cache(None)
def rif(m, seg, muda=False, sem=0, tercera=None):
    """Un acorde de quinta (o la cuerda sola tapada con la palma)."""
    f = frec(m)*(1 + .0022*(sem % 2*2 - 1)); n = int((seg + .05)*SR); T_ = ((1, 1.0), (1.4983, .85), (2, .7)) if not muda else ((1, 1.0), (1.4983, .45)); x = sum(v*cuerda_(f*k, seg + .05, .30 if muda else .6, .975 if muda else .9985, sem + i)[:n] for i, (k, v) in enumerate(T_))
    if tercera: x = x + .6*cuerda_(f*2*2**(tercera/12), seg + .05, .5, .9985, sem + 7)[:n]
    if muda: x = x*np.exp(-np.arange(n)/SR/.075)
    y = caja_(x, 7 if muda else 11); return pico(y*ap(n, .002, .035))*(.80 if muda else 1.0)
@lru_cache(None)
def solo_(m, seg, desde=None, vib=.012, hz=5.6, sem=0):
    """La primera guitarra: nota larga con estirón y vibrato."""
    n = int((seg + .06)*SR); t = np.arange(n)/SR; f = np.full(n, frec(m)); d = min(.09, seg*.4)
    if desde: f *= 2**((desde - m)/12*np.clip(1 - t/d, 0, 1)**1.5)
    f = f*(1 + vib*np.sin(2*np.pi*hz*t)*np.clip((t - .12)/.18, 0, 1)); ph = 2*np.pi*np.cumsum(f)/SR + sem; x = sum(np.sin(k*ph)/k**.9 for k in range(1, 13)); x = x*(.75 + .25*np.exp(-t/.05)); y = caja_(x*np.exp(-t/2.4), 5.0, 1.12); return pico(y*ap(n, .004, .05))
@lru_cache(None)
def limpia(m, seg, sem=0): n = int((seg + .3)*SR); x = cuerda_(frec(m), seg + .3, .38, .9975, sem)[:n]; return pico(paso_alto(np.tanh(1.3*pico(x)), 90)*ap(n, .002, .25))
@lru_cache(None)
def bajo_(m, seg): n = int((seg + .03)*SR); t = np.arange(n)/SR; f = frec(m); x = sum(np.sin(2*np.pi*k*f*t)/k**1.1 for k in range(1, 9))*(.55 + .45*np.exp(-t/.12)) + .4*cuerda_(f*2, seg + .03, .5, .99)[:n]; return pico(paso_bajo(np.tanh(1.8*x), 1500)*ap(n, .003, .03))
@lru_cache(None)
def bom(v=1.0): n, t = T(.32); return pico(np.sin(2*np.pi*np.cumsum(46 + 120*np.exp(-t/.022))/SR)*np.exp(-t/.11) + .35*paso_banda(ruido(n, 2), 1800, 5200)*np.exp(-t/.006))*v
@lru_cache(None)
def taro(v=1.0): n, t = T(.30); return pico(.9*np.sin(2*np.pi*np.cumsum(188 + 60*np.exp(-t/.02))/SR)*np.exp(-t/.07) + paso_banda(ruido(n, 3), 900, 8800)*(np.exp(-t/.085) + .5*np.exp(-t/.012)))*v
@lru_cache(None)
def tom(f, v=1.0): n, t = T(.34); return pico(np.sin(2*np.pi*np.cumsum(f*(1 + .5*np.exp(-t/.03)))/SR)*np.exp(-t/.13) + .15*paso_banda(ruido(n, 4), 700, 4200)*np.exp(-t/.02))*v
@lru_cache(None)
def plato(seg=1.6, sem=5): n, t = T(seg); x = paso_alto(ruido(n, sem), 3800)*.8 + paso_banda(ruido(n, sem + 1), 2200, 9000)*.6 + .10*sum(np.sin(2*np.pi*f*t) for f in (3170, 4210, 5330, 6470)); return pico(x*(np.exp(-t/(seg*.28)) + .35*np.exp(-t/.02))*ap(n, .001, .1))
@lru_cache(None)
def charles(ab=False): n, t = T(.22 if ab else .05); return pico(paso_alto(ruido(n, 8), 6500)*np.exp(-t/(.09 if ab else .014)))
@lru_cache(None)
def palillo(k=0): return pico(mix(madera(2300 + 170*(k % 2), .05), madera(3400, .03)*.5, ras(.02, 6200)*.25))
def acople_(seg, f0=1480, f1=2350):
    """El chillido del amplificador."""
    n, t = T(seg); f = barrido(seg, f0, f1, .6)*(1 + .010*np.sin(2*np.pi*6.5*t)); ph = 2*np.pi*np.cumsum(f)/SR; x = np.sin(ph) + .5*np.sin(2.01*ph) + .3*np.sin(.5*ph); return pico(np.tanh(2.6*x)*np.minimum(t/.05, 1)*np.minimum((seg - t)/.10, 1).clip(0, 1) + .12*paso_banda(ruido(n, 6), 1500, 6000)*np.minimum((seg - t)/.1, 1).clip(0, 1))
def tinn(): n, t = T(.9); f = 1150*(1 - .55*np.clip(t/.25, 0, 1)); return pico(np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/.16) + .8*metalico(2600, .9, (1, 1.51, 2.73, 4.1), 7)[:n] + .5*paso_banda(ruido(n, 7), 2500, 9000)*np.exp(-t/.008))
def raspa_(seg=.35, sube=True): n, t = T(seg); f = barrido(seg, 700, 2600, 1.2) if sube else barrido(seg, 2600, 500, .8); return pico(np.tanh(3*np.sin(2*np.pi*np.cumsum(f)/SR)*(.5 + .5*np.sign(np.sin(2*np.pi*np.cumsum(f*.045)/SR))) + paso_banda(ruido(n, 9), 1200, 5000)*.8)*np.minimum(t/.02, 1)*np.minimum((seg - t)/.05, 1).clip(0, 1))
def oinc(f=150, seg=.20): n, t = T(seg); x = voz(f*1.25, f*.8, seg, 'uo', ronco=1.0); m = min(n, len(x)); return pico(x[:m]*(.45 + .55*np.sign(np.sin(2*np.pi*31*t[:m]))) + .35*paso_banda(ruido(m, 3), 250, 1700)*np.hanning(m))
def groa(seg=1.0): return pico(mix(bramido(125, seg), bramido(62, seg)*.9, paso_banda(ruido(int(seg*SR), 4), 180, 1500)*np.hanning(int(seg*SR))**.5*.35))
def hum(f=155, seg=.24, g=.88): return pico(paso_bajo(voz(f, f*g, seg, 'uo', vib=.01, ronco=.35), 1700))
def oh_(f=190, seg=.22, g=1.35): return pico(voz(f, f*g, seg, 'oa', ronco=.30))
def ay_(f=260, seg=.30): return pico(voz(f*1.2, f*.65, seg, 'ai', ronco=.55))
def snif(): return pico(np.concatenate([paso_banda(ruido(int(.09*SR), 5), 900, 4200)*np.hanning(int(.09*SR)), np.zeros(int(.07*SR)), paso_banda(ruido(int(.12*SR), 6), 1100, 5200)*np.hanning(int(.12*SR))]))
def llorar(seg=1.0): return pico(paso_bajo(mix(llora_(seg)*.6, voz(210, 150, seg, 'ua', vib=.12, ronco=.6)), 2300))
def grillos(seg): n, t = T(seg); x = np.sin(2*np.pi*4300*t)*(.5 + .5*np.sign(np.sin(2*np.pi*42*t)))*(np.sin(2*np.pi*1.25*t) > .35); return pico(paso_alto(x, 2500))
def barro_(): return pico(mix(plaf(.7), une_(*[(pop(180 + 40*(k*3 % 4), .07), .03*k, .7) for k in range(5)])))
def funda(): return pico(mix(golpe_seco(120, 60, .14, .7, 1500), madera(420, .1)*.5, une_((metalico(900, .2, (1, 1.6, 2.4), 16)*.2, .02, 1.0))))

# ------------------------------------------------------------------------------ efectos de cada clip
def efectos(p, clip, T_):
    """p(sonido, segundo del clip, volumen, lado, eco)."""
    from rockero_ataques import cu; import rockero_ataques2, rockero_tabla as TB
    q = T_[clip]; I = T_['_pega'].get(clip, []); D = q['dura']; r, z = .22, -.12          # el rival a la derecha, él un poco a la izquierda
    def cae(t, k=0, v=.8): p(caida(), t, v, r); p(chilla(k, .20), t + .05, .20, r)
    def cuenta(L, v=.50): [p(palillo(k), t, v, .05, .22) for k, t in enumerate(L)]
    def pega(t, f=1.0, v=.8, k=0): p(porrazo(f), t, v, r); p(chilla(k, .16), t + .04, .20, r)
    def aire(t, f0=350, f1=2600, v=.45, seg=.22): p(fuu(seg, f0, f1, .6), t - seg*.75, v, z)
    pa = lambda t, k=0, v=.3: p(pisoton(), t, v, z)
    if clip in TB.DE and clip != 'Solo_final': cuenta(cu(clip))
    if clip == 'Idle_loop': p(oinc(150, .16), .72, .10, z); p(chi(2), 1.62, .08, .1); p(oinc(135, .2), 2.9, .10, z)
    elif clip == 'Te_vio': p(oinc(180, .16), I[0] - .12, .32, z); p(alarma(), I[0], .30, 0, .3); p(chi_susto(), I[0] + .04, .16, .1); p(oh_(210, .2, 1.4), I[0] + .05, .34, z); p(fuu(.44, 300, 1900, .5), I[1] - .42, .42, z); p(madera(700, .08), I[1] + .02, .34, z); cuenta((I[1], I[1] + P)); p(ja(150), I[2] + .28, .34, z)
    elif clip == 'Hachazo': h = I[0]; p(rezonga(120, .22), h - .5, .30, z); aire(h); p(crac_(), h, .62, r); pega(h, 1.1, .95); p(metalico(1500, .5, (1, 1.52, 2.3, 3.7), 8), h, .20, z, .3)
    elif clip == 'Riff_de_hachazos': [(aire(t, 400 + 80*k, 2600 + 300*k, .40), pega(t, .95 + .1*k, .70 + .12*k, k)) for k, t in enumerate(I)]; p(crac_(), I[2], .5, r); cae(I[2] + .55, 1, .75)
    elif clip == 'Acorde_de_poder': h = I[0]; p(raspa_(.30), h - .30, .22, z); p(pum(90, 30, .6, 700), h, .8); p(fuu(.5, 500, 3200, .3), h, .45, .1); pega(h + .06, .8, .55); p(ras(.5, 900), h + .15, .30, r); p(chilla_largo(.5), h + .08, .16, r); p(tela(.3), h + .7, .22, r)
    elif clip == 'Puas_de_regalo': a, h = I; [p(vuela_(.32, 1900 + 140*k, 900 + 60*k), a + .012*k, .08, -.1 + .1*k, .2) for k in range(5)]; p(ja(165), a - .45, .26, z); pega(h, .7, .6); [p(rebota(k), h + .06*k, .16, r + .1*k, .2) for k in range(4)]
    elif clip == 'Mosh': h = I[0]; [pa(h - .60 + .13*k, k, .42) for k in range(5)]; p(bramido(150, .6), h - .62, .42, z); p(bum(.7), h, .45); pega(h, 1.3, 1.0); cae(h + .52, 2, .9); p(estrellas(5, .18), h + .8, .12, r)
    elif clip == 'Colmillazo': h, s0 = I; p(oinc(120, .3), h - .75, .34, z); [p(ras(.10, 700), h - .5 + .13*k, .16, z) for k in range(3)]; aire(h, 260, 2900, .55, .26); pega(h, 1.1, .9); p(tobogan(500, 1500, .5, .02, 6), h + .04, .13, r, .3); p(tobogan(1500, 420, .45, .02, 6), s0 - .48, .12, r, .3); cae(s0, 2, 1.0); p(bum(.5), s0, .30, r); p(estrellas(5, .18), s0 + .3, .12, r)
    elif clip == 'Acople': h = I[0]; p(tela(.2), h - 1.1, .16, z); p(madera(1500, .05), h - .35, .30, z); p(acople_(1.25), h, .19, 0, .35); p(crepitar(1.0, 60, .8), h, .16, z); p(ay_(420, .3), h + .2, .10, r); p(tobogan(700, 260, .6, .04, 7), h + 1.0, .13, r)
    elif clip == 'Bombo': [(p(bom(1.0), t, 1.0, z), p(pum(80, 26, .7, 500), t, .75), p(tierra(), t + .02, .22), ) for t in I]; p(boing(300, 620, .16), I[0] - .05, .16, r); p(boing(320, 660, .16), I[1] - .05, .16, r); pega(I[2] + .10, .8, .55); p(tobogan(620, 240, .5, .04, 6), I[2] + .35, .12, r)
    elif clip == 'Cuerda_suelta': a, b = I[:2]; p(tinn(), a, .40, .05, .3); p(fuu(.2, 1200, 5200, .4), a - .06, .3, .1); p(papel(.12), a + .1, .2, r); p(estira(.5, 130, 340), a + .2, .22, .1); p(suelta(), a + .66, .28, .1); aire(b); pega(b, 1.1, .9, 1); p(crac_(), b, .4, r)
    elif clip == 'Platillazo': a, h, c, s0 = I[:4]; p(fuu(.3, 500, 2400, .5), a - .22, .34, z); p(vuela_(max(.2, h - a), 2300, 1700), a, .10, .1, .25); p(plato(1.4), h, .42, r, .25); pega(h, .8, .6); p(vuela_(max(.2, c - h - .1), 1500, 2300), h + .1, .09, .1, .25); p(plato(1.2, 9), c, .36, r, .25); pega(c, .9, .7, 1); p(metalico(1900, .5, (1, 1.5, 2.6), 9), s0, .26, z, .3); cae(c + .5, 1, .6)
    elif clip == 'Parlante_plantado': p(tela(.22), .40, .2, z); p(rezonga(115, .3), .8, .30, z); p(funda(), I[0], .9, z); [(p(pum(85, 30, .45, 600), t, .85, z), p(fuu(.3, 400, 2400, .25), t, .34, .1)) for t in I]; [pega(t + .06, .6, .42, k) for k, t in enumerate(I[1:4])]; p(ras(.4, 900), I[1] + .1, .2, r); p(ras(.4, 900), I[2] + .1, .2, r); p(madera(520, .12), 5.2, .3, z)
    elif clip == 'Salto_del_escenario': h = I[0]; p(bramido(170, .55), h - .62, .44, z); p(pisoton(), h - .58, .5, z); p(tobogan(420, 1100, .36, .02, 5), h - .52, .12, z, .3); p(bum(1.2, 3), h, .85); p(pum(70, 24, .8, 400), h, .9); p(crac_(), h + .02, .5); p(chilla_largo(.6), h + .05, .18, r); p(estrellas(5, .18), h + .8, .12, r); p(oinc(140, .2), h + 1.4, .22, z)
    elif clip == 'Molinete': a, b = I; [p(fuu(.24, 380 + 70*k, 2300 + 200*k, .5), a - .45 + .20*k, .36, -.3 + .2*k) for k in range(5)]; [(pega(a + .03*k, .9, .5, k)) for k in range(3)]; pega(b, 1.0, .6, 1); cae(b + .35, 1, .7); p(caida(), b + .45, .5, -.4); p(tobogan(900, 420, .6, .05, 7), b + .5, .12, z)
    elif clip == 'Grito_gutural': h = I[0]; p(aspira(.7, 260, 420), h - .8, .34, z); p(groa(1.15), h, .95, 0, .4); p(pum(80, 28, .7, 500), h, .6); p(chi_susto(), h + .1, .14, .1); p(chilla_largo(.7), h + .15, .20, r); [p(paso_(k, 260), h + .6 + .11*k, .26 - .02*k, r + .06*k) for k in range(8)]
    elif clip == 'Balada_triste': a, b = I[:2]; p(funda(), .92, .5, z); p(tela(.2), 1.25, .2, z); p(snif(), a + .1, .24, z); p(llorar(1.0), 2.5, .16, z, .4); p(chi(1, .7), 3.0, .08, .1); p(llorar(.8), 4.0, .15, z, .4); p(brillitos(('D6', 'F6', 'A6', 'D7')), b, .30, z, .4); p(oh_(230, .25, 1.4), b + .2, .32, z); p(papel(.1), 4.4, .1, r)
    elif clip == 'Barro_en_primera_fila': a, h = I[:2]; p(oinc(150, .2), a - .6, .3, z); p(fuu(.24, 300, 1500, .6), a - .18, .4, z); p(barro_(), a, .5, z); p(plaf(.75), h, .8, r); p(chilla(1, .2), h + .05, .2, r); [p(pop(200 + 30*k, .08), h + .4 + .3*k, .12, r) for k in range(4)]; p(ja(160), a + .75, .3, z); p(ja(145), a + .98, .3, z)
    elif clip == 'Derrape_de_rodillas': h = I[0]; [pa(h - .7 + .15*k, k, .38) for k in range(4)]; p(ras(1.0, 1700), h - .14, .40, z); p(crepitar(1.0, 130, .9), h - .1, .28, z); pega(h, 1.1, .9); p(flama(), h + .1, .42); p(fuego(2.2), h + .1, .34, z); [p(ay_(500 + 40*k, .14), h + .5 + .28*k, .10, r) for k in range(5)]; p(olfa(2), 2.75, .3, z); p(ay_(250, .4), 3.2, .42, z); [p(cachetada(), 3.62 + .16*k, .26, z) for k in range(4)]; p(hum(150, .3), 4.3, .26, z)
    elif clip == 'Solo_final':
        h, c = I[:2]; cuenta((.02, .4, .8, 1.2)); cuenta((3.2, 3.6, 4.0, 4.4), .55); p(bramido(160, .5), 4.25, .36, z); p(pisoton(), 4.30, .4, z); p(bum(1.6, 3), h, .85, 0, .35); p(pum(60, 22, 1.0, 300), h, .9); p(pssh(1.0, .02, 2600, 9800), h, .22); p(chilla_largo(.7), h + .1, .18, r); p(estrellas(7, .17), h + .3, .15, r)
        p(tinn(), c, .55, z, .4); p(oh_(260, .16, 1.5), c + .06, .30, z); p(chi_susto(), c + .15, .14, .1); p(hum(180, .5, .7), c + .7, .26, z); p(trapo(), 7.1, .4, z); p(llorar(1.3), 7.45, .30, z, .4); p(chi(2, .8), 7.7, .08, .1); [p(trapo(), t, .16, r) for t in (8.5, 8.75)]; p(snif(), 8.6, .28, z); p(oh_(200, .3, 1.3), 8.95, .28, z)
    elif clip == 'Saludo': p(oh_(180, .3, 1.2), 1.5, .28, z); p(chi(3), 1.7, .10, .1); p(hum(170, .3, 1.2), 3.05, .26, z); p(oinc(160, .14), 3.6, .16, z)
    # ------------------------------------------------------------------ la vida
    elif clip == 'Prueba_de_sonido': a, b, c, ok = I; [(p(pum(150, 70, .16, 900), t, .55, z, .35), p(madera(300, .08), t, .3, z)) for t in (a, b)]; p(hum(150, .16, 1.0), 1.78, .34, z, .35); p(hum(135, .18, .9), 2.14, .34, z, .35); p(aspira(.25, 240, 380), 2.5, .24, z); p(acople_(1.15, 1700, 2600), c, .16, 0, .4); p(crepitar(.9, 60, .8), c, .16); p(chi_susto(), c + .1, .16, .1); p(ay_(260, .3), c + .12, .22, z); p(tobogan(520, 260, .4, .05, 7), 4.1, .10, z); p(oh_(170, .22, 1.2), ok, .30, z); p(chi(2), ok + .25, .10, .1)
    elif clip == 'Afina': p(tinn(), I[0], .55, .1, .35); p(cachetada(), I[0] + .04, .42, z); p(ay_(300, .45), I[0] + .10, .42, z); p(chi_susto(), I[0] + .1, .15, .1); p(llorar(.9), 3.9, .20, z, .3); p(rezonga(120, .25), 4.95, .32, z); p(ja(150), 6.02, .3, z); p(hum(165, .2, .8), 1.25, .22, z); p(rezonga(130, .4), 2.75, .24, z)
    elif clip == 'Cancion_de_cuna': a = I[0]; p(hum(150, .15), .4, .16, z); p(snif(), .9, .14, z); p(corazon(), 5.72, .22, .1); [p(paso_bajo(soplido(.6, 500, 300, .4, .3), 1200), 4.6 + 1.1*k, .08, .1) for k in range(5)]; p(alarma(), a, .22, 0, .3); p(oh_(280, .16, 1.5), a + .03, .34, z); p(groa(.7), a + .5, .55, z, .3); p(corazon(), 8.7, .14, .1)
    elif clip == 'La_carta': a, g = I; p(hum(150, .14), .35, .14, z); p(papel(.35), a - .35, .32, .05); p(papel(.12), 2.2, .14); p(hum(190, .3, 1.2), 2.7, .20, z); p(snif(), 3.8, .24, z); p(llorar(.9), 4.3, .16, z, .4); p(papel(.2), g, .20); p(corazon(), g + .2, .26, .1); p(oh_(250, .16, 1.5), 6.7, .32, z); p(papel(.16), 6.95, .24); p(rezonga(125, .3), 7.25, .34, z)
    elif clip == 'Miedo_escenico': c, g = I; [(p(bom(.7), .2 + .8*k*(1 - .02*k), .34), p(bom(.5), .42 + .8*k*(1 - .02*k), .22)) for k in range(5)]; [p(madera(1900 + 200*(k % 3), .025), .5 + .11*k, .10, z) for k in range(10)]; [p(paso_bajo(aspira(.16, 300, 420), 2600), 2.08 + .34*k, .22, z) for k in range(4)]; [p(suspiro_(.15), 2.26 + .34*k, .20, z) for k in range(4)]; p(chi_orden(), 3.35, .14, .1); p(cachetada(), c, .80, .05, .3); p(ay_(300, .3), c + .04, .40, z); p(chi_orden(), 4.45, .14, .1); p(hum(130, .3), 4.9, .30, z); p(fuu(.3, 500, 2600, .5), 5.3, .4); p(groa(.7), g + .03, .5, z, .3); p(pssh(.8, .02, 2600, 9800), g, .18)
    elif clip == 'Firma_autografos': a, fi, da = I; p(tela(.18), .55, .16); [p(ras(.09, 3300 + 300*(k % 3)), a + .13*k, .20, .05) for k in range(12)]; p(madera(1300, .05), fi - .05, .34); p(ja(160), fi + .1, .28, z); p(oh_(170, .25, 1.2), fi + .6, .24, z); p(hum(160, .45, .7), da + .05, .26, z); [p(pop(300 + 30*(k % 2), .05), da + .2 + .25*k, .10, -.4) for k in range(5)]; p(oh_(260, .2, 1.45), 4.62, .34, z); p(pajaro(1), 4.9, .12, -.4); p(corazon(), 5.4, .28, -.2); p(papel(.14), 5.3, .16)
    elif clip == 'Se_peina': ge, li, ca = I; p(barro_(), ge, .34, .1); [p(ras(.12, 900), 1.6 + .2*k, .14, z) for k in range(8)]; p(madera(900, .06), 3.32, .2); [p(ras(.10, 2600), 3.75 + .16*k, .20, z) for k in range(4)]; p(brillitos(('D6', 'A6', 'D7', 'F7')), li, .30, .05, .4); p(oh_(180, .25, 1.25), li + .1, .28, z); p(tobogan(620, 150, .42, .03, 6), ca + .02, .26, 0, .2); p(trapo(), ca + .45, .30); p(pop(420, .1), 6.0, .24); p(hum(170, .2, .7), 6.1, .20, z); p(fuu(.14, 700, 2600), 6.72, .3); p(boing(300, 700, .14), 6.82, .20); p(tobogan(560, 170, .30, .03, 6), 7.02, .18); p(rezonga(130, .3), 7.4, .24, z)
    elif clip == 'Caminar_loop': [p(pisoton(), .4*k + .02, .34, z) for k in range(4)]; [p(metalico(3200, .12, (1, 1.5, 2.4), 20), .4*k + .06, .06, .1) for k in range(4)]
    elif clip == 'Correr_loop': [p(pisoton(), .25*k + .02, .42, z) for k in range(7)]; [p(oinc(150, .12), .5*k + .12, .16, z) for k in range(3)]
    elif clip == 'Golpe': p(porrazo(1.0), .05, .8, r); p(oinc(170, .18), .08, .4, z)
    elif clip == 'Bloqueo': b = I[0]; p(porrazo(1.1), b, .85, .1); p(rif(38, .5, sem=3), b, .30, z, .35); p(oh_(230, .14, 1.4), .62, .26, z); p(tela(.12), 1.15, .22, z); p(ras(.10, 2600), 1.35, .16, z); p(ras(.10, 2900), 1.6, .16, z); p(corazon(), 1.9, .28, .05)
    elif clip == 'Golpe_fuerte': h, s0 = I; p(porrazo(1.3), h, 1.0, .1); p(ay_(280, .4), h + .03, .40, z); p(rif(38, .4, sem=5), .5, .22, .2, .3); p(bum(.6), s0, .4); p(caida(), s0, .95); p(funda(), s0 + .1, .4, .25); p(chi_susto(), s0 + .05, .14, .1); p(rezonga(120, .3), 1.5, .34, z); p(fuu(.16, 500, 2000), 2.0, .3); p(madera(600, .08), 2.4, .3)
    elif clip == 'Aturdido_loop': p(estrellas(8, .2), 0, .20, .1); p(hum(150, .7, .7), .2, .22, z)
    elif clip == 'Duerme_loop': [p(paso_bajo(ronquido(), 800), .35 + 2.4*k, .50, z, .2) for k in range(2)]; [p(hum(140, .12), 2.1 + 2.4*k, .08, z) for k in range(2)]
    elif clip == 'Victoria': a, gr, si, ot = I; p(groa(.6), a + .03, .40, z, .3); p(pssh(.8, .02, 2600, 9800), a, .16); p(oh_(190, .24, 1.2), gr, .36, z, .3); p(oh_(175, .30, 1.1), gr + .32, .34, z, .3); p(tela(.3), 3.6, .16); p(grillos(2.0), 4.5, .10, .3, .3); p(hum(180, .5, .65), si + .05, .26, z); p(snif(), 6.9, .26, z); [p(pop(300 + 30*(k % 2), .05), 6.6 + .22*k, .10, -.4) for k in range(6)]; [p(pajaro(k % 2), ot + .1 + .2*k, .16, -.4) for k in range(5)]; p(oh_(270, .25, 1.5), 8.35, .40, z); p(chi(3), 8.6, .12, .1); p(groa(.5), 9.64, .34, z, .3)
    elif clip == 'Muerte': h, ro, ca, _ = I; p(porrazo(1.2), h, .95, .1); p(ay_(270, .35), h + .03, .36, z); p(hum(150, .4, .7), .8, .24, z); p(trapo(), 2.05, .5, z); p(suspiro_(.5), 2.2, .2, z); p(caida(), ca + .34, 1.0); p(bum(.7), ca + .34, .45); p(funda(), ca + .42, .5, .25); p(crepitar(.9, 40, .7), 3.0, .10); p(alitas(.35), 3.65, .12, .1); p(chi(1, .7), 4.45, .10, .1); p(chi(2, .65), 5.5, .09, .1)
def suspiro_(seg=.5): return paso_bajo(pico(soplido(seg, 900, 320, .5, .25)), 1500)

# ------------------------------------------------------------------------------ los riffs, en re menor. (semicorchea, semitonos desde re, cuánto dura, c = acorde o p = tapada)
RE = 38
RIFFS = dict(
    marcha=[(0, 0, 2, 'c'), (2, 0, 1, 'p'), (3, 0, 1, 'p'), (4, 0, 1, 'p'), (5, 0, 1, 'p'), (6, 8, 2, 'c'), (8, 0, 1, 'p'), (9, 0, 1, 'p'), (10, 7, 2, 'c'), (12, 3, 2, 'c'), (14, -2, 2, 'c')],
    pesado=[(0, 0, 3, 'c'), (3, 0, 1, 'p'), (4, 1, 2, 'c'), (6, 0, 1, 'p'), (7, 0, 1, 'p'), (8, -2, 3, 'c'), (11, 0, 1, 'p'), (12, -4, 2, 'c'), (14, -2, 2, 'c')],
    galope=[(0, 0, 2, 'c'), (2, 0, 1, 'p'), (3, 0, 1, 'p'), (4, 0, 2, 'p'), (6, 0, 1, 'p'), (7, 0, 1, 'p'), (8, 3, 2, 'c'), (10, 3, 1, 'p'), (11, 3, 1, 'p'), (12, 7, 2, 'c'), (14, 5, 1, 'c'), (15, 3, 1, 'c')],
    salto=[(0, 0, 2, 'c'), (3, 0, 1, 'p'), (4, 10, 2, 'c'), (6, 0, 1, 'p'), (7, 8, 2, 'c'), (9, 0, 1, 'p'), (10, 7, 2, 'c'), (13, 5, 1, 'c'), (14, 7, 2, 'c')])
# la melodía de Barro Pesado: (semicorchea, nota, cuánto dura, desde dónde se estira)
TEMA = [[(0, 'A4', 3, None), (3, 'C5', 1, None), (4, 'D5', 4, 'C5'), (8, 'F5', 2, None), (10, 'E5', 2, None), (12, 'C5', 4, None)], [(0, 'D5', 2, None), (2, 'E5', 2, None), (4, 'F5', 3, 'E5'), (7, 'D5', 1, None), (8, 'A5', 6, 'G5'), (14, 'G5', 2, None)], [(0, 'F5', 3, None), (3, 'E5', 1, None), (4, 'D5', 2, None), (6, 'C5', 2, None), (8, 'A4', 4, None), (12, 'C5', 4, 'A#4')], [(0, 'D5', 10, 'C5'), (12, 'E5', 2, None), (14, 'G5', 2, None)]]
CARRERA = ['D5', 'F5', 'G5', 'A5', 'C6', 'A5', 'G5', 'F5', 'D5', 'F5', 'A5', 'C6', 'D6', 'C6', 'A5', 'G5', 'E5', 'G5', 'A#5', 'D6', 'C6', 'A#5', 'A5', 'G5', 'A5', 'C6', 'D6', 'F6', 'E6', 'D6', 'C6', 'E6']
NANA = [[('A4', 0, 2), ('D5', 2, 1), ('F5', 3, 1)], [('E5', 0, 2), ('C5', 2, 2)], [('D5', 0, 1), ('A#4', 1, 1), ('G4', 2, 2)], [('A4', 0, 3), ('C5', 3, 1)], [('F5', 0, 2), ('E5', 2, 1), ('D5', 3, 1)], [('C5', 0, 2), ('A4', 2, 2)], [('A#4', 0, 1), ('D5', 1, 1), ('C5', 2, 1), ('E4', 3, 1)], [('D5', 0, 4)]]
ARP = [(50, 57, 62, 65), (48, 55, 60, 64), (46, 53, 58, 62), (45, 52, 57, 61)]; ARP_N = [(50, 57, 62, 65), (48, 55, 60, 64), (43, 50, 58, 62), (45, 52, 57, 60), (46, 53, 58, 62), (45, 53, 57, 60), (43, 50, 55, 58), (50, 57, 62, 66)]
class Banda:
    """Toca dentro de un tramo: nada suena después de `fin`, salvo lo que se deja sonar a propósito."""
    def __init__(s, Z, t0, fin, vol): s.Z, s.t0, s.fin, s.vol = Z, t0, fin, vol
    def pon(s, x, t, v, lado=0.0, eco=.10, cola=.0):
        a = s.t0 + t
        if a >= s.fin - .02 or t < -.01: return
        n = int((s.fin - a + cola)*SR); x = np.asarray(x)
        if len(x) > n: x = x[:n].copy(); m = min(int(.03*SR), n); x[-m:] *= np.linspace(1, 0, m)
        s.Z.poner(x, a, v*s.vol, lado, eco)
    def guita(s, m, t, seg, muda=False, v=1.0, tercera=None): [s.pon(rif(m, seg, muda, k, tercera), t + .004*k, .30*v, l, .07) for k, l in enumerate((-.75, .75))]; s.pon(bajo_(m - 12 if m > 34 else m, seg), t, .40*v, 0, .02)
    def riff(s, nombre, t0, t1, bate='roca', v=1.0, desde=0):
        k = desde; t = t0 - (desde*S_)
        while t < t1 - .01:
            for a, st, d, q in RIFFS[nombre]:
                x = t + a*S_
                if t0 - .001 <= x < t1 - .01: s.guita(RE + st, x, min(d*S_*(.96 if q == 'c' else 1), t1 - x), q == 'p', v)
            t += 16*S_
        s.bate(bate, t0, t1, v)
    def bate(s, tipo, t0, t1, v=1.0):
        G = dict(roca=('x...x...x...x...', '....x.......x...', 'x..x......x.....', 0), doble=('x.x.x.x.x.x.x.x.', '....x.......x...', 'x.xxx.xxx.xxx.xx', 0), medio=('x...x...x...x...', '........x.......', 'x.....x...x.....', 1), marcha=('x...x...x...x...', '....x.......x.x.', 'x.......x.......', 0))[tipo]; k = 0
        while t0 + k*S_ < t1 - .01:
            i = k % 16; t = t0 + k*S_
            if G[0][i] == 'x': s.pon(charles(G[3]), t, .16*v, .35, .05)
            if G[1][i] == 'x': s.pon(taro(), t, .52*v, .05, .22)
            if G[2][i] == 'x': s.pon(bom(), t, .62*v, 0, .03)
            k += 1
    def golpe(s, t, st=0, seg=1.2, v=1.1): s.guita(RE + st, t, seg, False, v); s.pon(plato(), t, .34*v, .3, .25); s.pon(plato(1.6, 11), t, .26*v, -.35, .25); s.pon(bom(), t, .8*v); s.pon(taro(), t, .45*v, .05, .3)
    def sube(s, t0, t1, st=0, v=.8):
        """La cuerda tapada que va creciendo antes del golpe, con un redoble de tarros al final."""
        n = int(round((t1 - t0)/.2)); [s.guita(RE + st + (12 if k % 4 == 3 else 0)*0, t0 + .2*k, .18, True, v*(.45 + .55*k/max(1, n - 1))) for k in range(n)]; [s.pon(charles(), t0 + .4*k, .14*v, .35) for k in range(int(round((t1 - t0)/.4)))]; [s.pon(tom((190, 190, 150, 118)[k]), t1 - .4 + .1*k, (.36 + .08*k)*v, .3 - .2*k, .12) for k in range(4)]
    def tema(s, c, t, v=1.0, oct=0): [s.pon(solo_(nota(q) + 12*oct, d*S_*.97, nota(b) + 12*oct if b else None), t + a*S_, .26*v, .12, .30) for a, q, d, b in TEMA[c % 4]]
    def arpegio(s, t0, t1, L=ARP, v=1.0, paso=.2, comp=1.6):
        k = 0
        while t0 + k*paso < t1 - .02: ac = L[int(k*paso/comp + 1e-6) % len(L)]; s.pon(limpia(ac[(0, 1, 2, 3, 2, 1, 2, 3)[k % 8]], paso*4), t0 + k*paso, .26*v, (-.2, .2)[k % 2], .35, .25); k += 1
    def nana(s, t0, t1, v=1.0, inst='caja', p_=.4):
        c = 0
        while t0 + c*4*p_ < t1 - .02:
            for q, a, d in NANA[c % 8]: x = t0 + (c*4 + a)*p_; x < t1 - .02 and s.pon(campana(N_(q)*2, d*p_, .7) if inst == 'caja' else limpia(nota(q) + 12, d*p_*1.2), x, (.24 if inst == 'caja' else .32)*v, .08, .45, .3)
            c += 1
        s.arpegio(t0, t1, ARP_N, .55*v, p_, 4*p_)
RIF_DE = ('marcha', 'pesado', 'galope', 'salto')
def musica(Z, video, G, t0, d):
    """Cada escena es un pedazo de la misma canción: cuenta, golpe y riff."""
    k = 0
    for i, e in enumerate(G):
        c = e['clip']; D = d[i]; ult = i == len(G) - 1; b = lambda v=1.0, corta=0.0: Banda(Z, t0[i], t0[i] + D - corta + (.35 if ult else 0), v)
        if video == 'ataques':
            B = b(.95)
            if c == 'Idle_loop': B.golpe(0, 0, .75, .8); B.riff('marcha', .8, 3.2, v=.85, desde=8)
            elif c == 'Te_vio': B.pon(rif(RE, .8, sem=2), 0, .16, -.5, .3); B.sube(1.6, 2.4, 0, .8); B.golpe(2.4, 0, .8)
            elif c == 'Balada_triste': B.arpegio(1.6, 4.8, v=1.15); [B.pon(solo_(nota(q), n, nota(x) if x else None, .018, 5.0), t, .15, .1, .45) for t, q, n, x in ((1.6, 'A4', .8, 'G4'), (2.4, 'F5', .8, 'E5'), (3.2, 'E5', .4, None), (3.6, 'D5', .8, None), (4.4, 'C#5', .4, None))]; B.riff('marcha', 4.8, 6.4, v=.7)
            elif c == 'Solo_final':
                B.sube(0, 1.6, 0, .7); B.riff('pesado', 1.6, 3.2, 'doble', .72); B.riff('galope', 3.2, 4.4, 'doble', .8); [B.pon(solo_(nota(q), .098, None, 0), 1.6 + .1*j, .27, .1, .28) for j, q in enumerate(CARRERA[:28])]; B.pon(solo_(nota('D6'), .42, nota('C6'), .02), 4.4, .28, .1, .3); [B.pon(tom((200, 170, 140, 110)[j]), 4.4 + .1*j, .5, .3 - .2*j) for j in range(4)]
                B.golpe(4.8, 0, 1.15, 1.35); B.pon(solo_(nota('A5'), 1.1, nota('G5'), .02), 4.8, .20, .1, .4); [B.pon(limpia(m, .8), t, .22, .05, .5, .3) for t, m in ((7.2, 62), (7.6, 65), (8.0, 64), (8.4, 60), (8.8, 62), (9.2, 69))]
            elif c == 'Saludo': B.sube(0, .8, 0, .6); B.golpe(.8, 0, .7, 1.0); B.riff('marcha', 1.6, 3.2, v=.75); B.tema(3, 1.6, .8); B.golpe(3.2, 0, 1.1, 1.0)
            else:
                IM = e['_i']; h = IM[0]; n = RIF_DE[k % 4]; B.sube(0, h, 0, .75)
                if c == 'Acople': B.riff(n, h + .8, D, 'medio', .7)
                elif c == 'Grito_gutural': B.pon(bom(), h, .8); B.pon(plato(), h, .3, .3, .3); B.riff(n, h + 1.2, D, v=.85, desde=12)
                elif c == 'Bombo': [(B.golpe(t, (0, -2, 3)[j], .34, .9)) for j, t in enumerate(IM)]; B.riff(n, IM[-1] + .4, D, v=.85, desde=12)
                elif c == 'Riff_de_hachazos': [B.golpe(t, (0, 3, 7)[j], .36, .95) for j, t in enumerate(IM)]; B.riff(n, IM[-1] + .4, D, v=.85, desde=12)
                elif c == 'Parlante_plantado': [B.golpe(t, (0, -2, 3, 1, 0)[j], .38, .85) for j, t in enumerate(IM)]; [B.riff('galope', t + .4, t + .8, 'marcha', .7, desde=4) for t in IM[:-1]]
                elif c == 'Puas_de_regalo': [B.pon(solo_(nota(q), .075, None, 0), h + .08*j, .24, -.4 + .2*j, .25) for j, q in enumerate(('A5', 'C6', 'D6', 'F6', 'G6'))]; B.golpe(h + .4, 0, .38, .9); B.riff(n, h + .8, D, v=.85, desde=8)
                elif c == 'Cuerda_suelta': B.pon(plato(.8), h, .2, .3); B.sube(h + .4, IM[1], 0, .7); B.golpe(IM[1], 0, .38, 1.0); IM[1] + .4 < D and B.riff(n, IM[1] + .4, D, v=.85, desde=12)
                else: B.golpe(h, 0, .38, 1.1); B.riff(n, h + .4, D, 'doble' if c in ('Mosh', 'Derrape_de_rodillas', 'Molinete') else 'roca', .9, desde=4); (k % 3 == 2 and B.tema(k // 3, h + .8, .75))
                k += 1
        else:
            B = b(.95); p = lambda *a: B.pon(*a)
            if c == 'Idle_loop': B.golpe(0, 0, .75, .8); B.riff('pesado', .8, 3.2, v=.8, desde=8); B.tema(0, 1.6, .7)
            elif c == 'Prueba_de_sonido': B.golpe(5.2, 0, .3, .7); B.golpe(5.6, -2, .3, .6); B.golpe(6.0, 0, .4, .7)
            elif c == 'Miedo_escenico': [p(limpia(62 + (k_ % 2), .12), .1*k_, .07 + .05*k_/34, .2*(-1)**k_, .35) for k_ in range(35)]; B.sube(4.8, 5.6, 0, .75); B.golpe(5.6, 0, .75, 1.2); B.riff('marcha', 6.4, 8.0, 'doble', .85); B.tema(1, 6.4, .9)
            elif c == 'Afina': [(p(limpia(m, .7), t + .05, .42, z_, .25), p(limpia(m + g, .7), t + .06, .36, -z_, .25)) for t, m, g, z_ in ((.8, 57, .62, .1), (1.6, 57, .30, .1), (2.4, 57, .10, .1))]; p(estira(.6, 90, 260), 2.6, .12, 0, .1); B.golpe(5.6, 0, .75, .9)
            elif c in ('Se_peina', 'Firma_autografos'):
                fin = 5.6 if c == 'Se_peina' else 4.0; L = (0, 0, 3, 5, 0, 7, 5, 3); j = 0
                while j*.2 < fin - .02:
                    a = j*.2; m = RE - 12 + 12 + L[(j // 2) % 8]; j % 2 == 0 and p(bajo_(m, .17), a, .42, 0, .04); j % 4 == 2 and (p(taro(.6), a, .22, .1, .15), [p(limpia(x, .10), a, .15, .3, .15) for x in (62, 65, 69)]); j % 4 == 0 and p(bom(), a, .40); p(charles(), a, .12, .35); j += 1
                if c == 'Se_peina': [p(solo_(nota(q), n_, None, .02), t, .16, .1, .3) for t, q, n_ in ((5.6, 'D5', .18), (5.8, 'C#5', .18), (6.0, 'C5', .18), (6.2, 'B4', .55))]
                else: [p(limpia(m, .7), t, .30, .05, .4) for t, m in ((4.0, 65), (4.4, 62))]; B.nana(4.8, 6.4, .9, 'caja', .2)
            elif c == 'La_carta': B.arpegio(1.6, 6.6, v=1.0); [p(limpia(nota(q) + 12, n_), t, .26, .1, .45) for t, q, n_ in ((1.6, 'A4', .8), (2.4, 'D5', .8), (3.2, 'E5', .8), (4.0, 'C5', .8), (4.8, 'D5', .8), (5.6, 'F5', 1.0))]; B.golpe(7.2, 0, .7, .8)
            elif c == 'Headbang_loop': B.riff('galope', 0, 3.2, 'doble', 1.0); B.tema(2, 0, .9); B.tema(3, 1.6, .9)
            elif c == 'Caminar_loop': B.riff('pesado', 0, D, 'marcha', .85)
            elif c == 'Correr_loop': B.riff('galope', 0, D, 'doble', .9)
            elif c == 'Golpe_fuerte': B.sube(2.0, 2.4, 0, .6); B.golpe(2.6, 0, .55, .9)
            elif c == 'Aturdido_loop': [p(solo_(nota('D5') + x, .19, None, .05, 9), .2*j, .13, .3*(-1)**j, .3) for j, x in enumerate((0, 1, 0, -1, 0, 1, -1, -2))]
            elif c == 'Cancion_de_cuna': B.nana(1.6, 6.8, 1.25, 'caja'); B.nana(8.2, 9.6, .8, 'caja')
            elif c == 'Duerme_loop': B.nana(0, 4.8, .8, 'caja', .4)
            elif c == 'Victoria': B.riff('marcha', 0, 1.2, 'doble', .9); B.golpe(1.6, 0, 1.5, 1.2); [p(limpia(m, .8), t, .28, .05, .45) for t, m in ((6.0, 65), (6.4, 64), (6.8, 60), (7.2, 62))]; B.nana(8.0, 9.2, 1.0, 'caja', .2); B.sube(9.2, 9.6, 0, .6); B.golpe(9.6, 0, .38, 1.1); B.riff('galope', 10.0, 11.2, 'doble', .9, desde=4); B.tema(3, 9.6, .8, 1)
            elif c == 'Muerte': B.golpe(1.6, 0, 1.4, .8); p(solo_(nota('A4'), 1.0, nota('A#4'), .02), 1.6, .16, .1, .4); B.nana(4.0, 8.0, 1.0, 'caja'); [p(taro(.5), 6.0 + .1*j, .12 + .012*j, .05, .3) for j in range(8)]; p(taro(.7), 6.8, .3, .05, .35)
def nivelar(x):
    """Acerca lo suave a lo fuerte, despacio, para que las canciones de cuna no se pierdan al lado del rock."""
    e = np.sqrt(np.maximum(paso_bajo((x**2).mean(0), .45), 1e-7)); g = (e/np.sqrt((x**2).mean()))**-.38; return x*np.clip(g, .72, 1.9)
def pista(video):
    import rockero_video as V
    T_ = V.tiempos(); G = [dict(e, _i=T_['_pega'].get(e['clip'], [])) for e in V.guiones(T_)[video]]; d = [V.cuadros_de(e)/V.FPS for e in G]; t0 = np.concatenate([[0], np.cumsum(d)]); total = float(t0[-1]); S, M = Mezcla(total + .4, False), Mezcla(total + .4, False)
    for i, e in enumerate(G):
        def p(x, t, v=.5, lado=0.0, eco=.16):
            if -.05 < t < d[i] - .03 and v > 0: t = max(0.0, t); q = int((d[i] - t + .25)*SR); x = np.asarray(x)[:q].copy(); m = min(int(.05*SR), len(x)); x[-m:] *= np.linspace(1, 0, m); S.poner(x, float(t0[i]) + t, v, lado, eco)
        efectos(p, e['clip'], T_)
    musica(M, video, G, t0, d); ir = respuesta_sala(1.2, .45, 9); out = []
    for Z in (S, M): moj = np.array([signal.oaconvolve(Z.envio[c], ir[c])[:Z.n] for c in range(2)]); out.append(Z.seco + moj*.9)
    sfx, mus = out; e = paso_bajo(np.abs(sfx).max(0), 6); du = 1/(1 + np.clip(e, 0, 1)*1.5); x = sfx*.90 + mus*du*(.95 if video == 'ataques' else 1.05); n = int(total*SR); x = x[:, :n]; t = np.arange(n)/SR; x = x*np.minimum(1, (total - t)/.7).clip(0, 1); return dominar(nivelar(paso_alto(x, 35)), -17.0, .72)
def junta(video, salida, crf=26):
    import rockero_video as V
    G = V.guiones(V.tiempos())[video]; l = f'{V.OUT}/{video}.txt'; open(l, 'w').writelines(f"file '{V.OUT}/{video}_{i:02d}.mp4'\n" for i in range(len(G))); w = f'{V.OUT}/{video}.wav'; x = pista(video); guardar(x, w); tmp = salida.replace('.mp4', '.tmp.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', l, '-i', w, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', str(crf), '-pix_fmt', 'yuv420p', '-af', 'alimiter=limit=.52:level=0:attack=2:release=60', '-c:a', 'aac', '-aac_coder', 'fast', '-b:a', '256k', '-movflags', '+faststart', '-shortest', tmp], check=True); os.replace(tmp, salida); print(salida, round(x.shape[1]/SR, 2), 's', round(os.path.getsize(salida)/1e6, 1), 'MB')

if __name__ == '__main__':
    if sys.argv[1] in ('ataques', 'vida'): guardar(pista(sys.argv[1]), sys.argv[2])
    else:
        import rockero_video as V
        Z = Mezcla(12, False); q = lambda x, t, v=.5, lado=0.0, eco=.16: Z.poner(np.asarray(x), t, v, lado, eco); efectos(q, sys.argv[1], V.tiempos()); guardar(Z.seco, sys.argv[2])
