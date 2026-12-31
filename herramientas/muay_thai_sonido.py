"""El sonido de los videos del Tigre (fuego) y de la Pantera (electricidad): sus golpes, las dos ultis y el desafío. Todo es sintetizado acá.

Cada elemento tiene su familia de sonidos: el fuego sopla, revienta y crepita; la electricidad chasquea, zumba y truena. Lo que se ve en EVENTOS suena solo, en su segundo justo.
La música es la de siempre: una escala que sube, y el golpe cae donde iría la octava. El Tigre la toca con los tambores del templo, bronces y coro. La Pantera, con sus dos tambores, los platillos y una cuerda que zumba como la corriente.
En la ulti, cada arma que se enciende es una nota de la escala. Falta la octava: es el dragón.

    python3 herramientas/muay_thai_sonido.py pista ultis salida.wav         tigre, pantera, desafio o ultis
    python3 herramientas/muay_thai_sonido.py mide ultis salida.wav          lo que no se puede escuchar, en números
Lo usa muay_thai_video.py junta <video> salida.mp4
"""
import math, os, subprocess, sys
import numpy as np
from scipy import signal
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); sys.path.insert(0, os.path.join(AQUI, 'audio'))
from tigre_sonido import *
from tigre_sonido import _marco, _e
import tigre_sonido as TS, pantera_sonido as PS, muay_thai_video as V, pantera_ataques as AP, tigre_ataques as AT, desafio_clips as DC
from pantera_sonido import _reloj, klong, ching, sonoridad
from caracol_rival import pose

# ------------------------------------------------------------------------------ el fuego
def _remolino(t, seg, r, a=.42, paso=.028): x = np.arange(0, seg + 2*paso, paso); return np.interp(t, x, r.uniform(a, 1, len(x)))
@una
def llamarada(seg=.5, k=0, ataque=.018, claro=1.0):
    """El fuego que sale: aire que ruge, con remolinos y brasas."""
    n, t = T(seg); r = R_(400 + k); u = t/seg; w = _remolino(t, seg, r); b = lambda a, c: pico(paso_banda(r.standard_normal(n), a, c)); return pico((b(70, 420) + .85*b(380, 1700)*(1 - .4*u) + .42*claro*b(1700, 5600)*(1 - u))*w*np.minimum(1, t/ataque)*(1 - u)**.9)
@una
def junta_f(seg=.6, k=0):
    """El fuego que se junta antes de salir: crece, sube y cada vez tirita más rápido."""
    n, t = T(seg); r = R_(420 + k); u = t/seg; w = .62 + .38*np.sin(2*np.pi*np.cumsum(9 + 26*u)/SR); b = lambda a, c: pico(paso_banda(r.standard_normal(n), a, c)); return pico((b(80, 380)*(1 - .4*u) + b(360, 1500)*u + .7*b(1400, 5200)*u**2)*w*u**1.4*_marco(n, .03, .015))
@una
def fuego_g(k=1.0, j=0): return pico(np.tanh(mix(golpe_seco(236 - 10*j, 62, .18, .9, 3600)*.75, pum(118 - 4*j, 34, .46, 800)*.85, llamarada(.34 + .26*k, j)*.95, en(.05, crepitar(.30 + .30*k, 300, 1.0, 3 + j))*.32)*1.25))          # un golpe que prende
@una
def revienta(k=1, j=0):
    """La bola de fuego: el golpe, la panza que se cierra y los pedazos que caen. k: 1 a 3."""
    seg = .9 + .55*k; n, t = T(seg); r = R_(440 + 7*k + j); q = .55 + .45*k; b = lambda a, c, d: pico(paso_banda(r.standard_normal(n), a, c))*np.exp(-t/d); x = b(36, 170, .30*q) + .95*b(150, 700, .19*q) + .80*b(650, 2800, .085*q) + .55*b(2600, 9000, .030*q); return pico(np.tanh(mix(pico(x*_remolino(t, seg, r, .55, .035)), pum(100 - 8*k, 23, .7 + .3*k, 460)*.95, golpe_seco(260, 48, .16, .95, 5200)*.55, en(.06, crepitar(seg*.8, 340, 1.0, 9 + j)*np.exp(-np.arange(int(seg*.8*SR))/SR/(.30*q)))*.34, en(.14, piedra(j % 4, .3 + .25*k))*.16)*1.3)*_marco(n, .0008, .3))
@una
def queda_f(seg=1.0, k=0): n, t = T(seg); r = R_(470 + k); return pico((.5*pico(paso_banda(r.standard_normal(n), 90, 700)*_remolino(t, seg, r)) + .9*crepitar(seg, 170, 1.0, 20 + k)[:n])*_marco(n, .06, .5*seg))          # las brasas que quedan en el piso

# ------------------------------------------------------------------------------ la electricidad
@una
def chasca(k=0, seg=.20):
    """El chispazo: un chasquido y un silbido que se cae."""
    n, t = T(seg); r = R_(500 + k); f = (4600 + 420*(k % 4))*np.exp(-t/.020) + 170 + 24*(k % 5); return pico(1.1*r.standard_normal(n)*np.exp(-t/.0030) + .75*np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*np.exp(-t/.034) + .45*paso_alto(r.standard_normal(n), 2800)*np.exp(-t/.018))
@una
def arco_e(seg=.6, k=0, crece=0.0):
    """La corriente que no se corta: zumba, salta y vuelve. crece: 0 pareja, 1 cada vez más."""
    n, t = T(seg); r = R_(520 + k); u = t/seg; c = int(.0072*SR); g = np.repeat(r.uniform(0, 1, n//c + 1)**(2.2 - 1.2*crece), c)[:n]; g = np.convolve(g, np.ones(70)/70, 'same'); h = 100 + 14*(k % 4); z = np.sign(np.sin(2*np.pi*h*t + 2.4*np.sin(2*np.pi*h*.5*t))); y = paso_banda(z*1.1 + r.standard_normal(n)*1.3, 700, 9000)*g + .30*paso_banda(z, 90, 700); m = int(seg*(22 + 26*crece)); [y.__setitem__(slice(i, i + 240), y[i:i + 240] + r.uniform(1, 3)*(r.standard_normal(240)*np.exp(-np.arange(240)/60.0))[:n - i]) for i in (r.uniform(0, max(.001, seg - .01), m)*SR).astype(int)]; return pico(y*((1 - crece) + crece*u**1.3)*_marco(n, .010, .04 + .10*(1 - crece)))
@una
def junta_e(seg=.6, k=0):
    """La carga: sube de tono como un motor de alta tensión y se llena de chispas."""
    n, t = T(seg); u = t/seg; f = 82*(10.5**u); ph = 2*np.pi*np.cumsum(f)/SR; x = sum(np.sin(h*ph)*h**-.75 for h in range(1, 14)); si = np.sin(2*np.pi*np.cumsum(1300*(3.6**u))/SR); return pico((pico(paso_bajo(x, 4200))*(.6 + .4*np.sin(2*np.pi*np.cumsum(14 + 46*u)/SR)) + .16*si*u + .95*arco_e(seg, k, 1.0)[:n])*u**1.1*_marco(n, .03, .012))
@una
def rayo_g(k=1.0, j=0): return pico(np.tanh(mix(chasca(j)*1.0, golpe_seco(268 - 8*j, 74, .14, .9, 5200)*.70, pum(132 - 5*j, 42, .34, 900)*.72, en(.008, zumba(j, .26 + .24*k))*.85, en(.015, crac_())*.35)*1.25))          # un golpe que da corriente
@una
def descarga(k=1, j=0): return pico(np.tanh(mix(truenazo(60 + 5*j + k, 1.2 + .7*k, 1.0)*1.0, chasca(j, .26)*.75, en(.01, arco_e(.35 + .2*k, j))*.50, pum(92, 25, .8 + .3*k, 420)*.60)*1.2))          # el rayo que cae. k: 1 a 3

# ------------------------------------------------------------------------------ el dragón
def _env(x, m=.02): return pico(np.convolve(np.abs(x), np.hanning(int(m*SR))/np.hanning(int(m*SR)).sum(), 'same'))
@una
def garganta(cual, seg=1.5, f=44, k=0):
    """El rugido del dragón: tres gargantas, la más grande una octava bajo la del Tigre. La del rayo se corta sesenta veces por segundo, como un cable suelto."""
    x = mix(ruge(seg, f, 1.6, 60 + k), .75*PS.rugido(seg, f*2.0, 1.4, 61 + k), .55*PS.rugido(seg*.92, f*3.1, 1.1, 62 + k)); n = len(x); t = np.arange(n)/SR; x = pico(x); e = _env(x)
    y = mix(x, llamarada(seg*.98, 30 + k, .05)*e[:int(seg*.98*SR)][:len(llamarada(seg*.98, 30 + k, .05))]*.75) if cual == 'fuego' else mix(x*(.50 + .50*np.sign(np.sin(2*np.pi*61*t + 3*np.sin(2*np.pi*7*t)))), paso_alto(x, 900)*.6, pico(arco_e(n/SR, 7 + k)[:n]*e[:len(arco_e(n/SR, 7 + k)[:n])])*.70); return pico(np.tanh(pico(y)*1.9))
@una
def cuerpo_d(cual, seg=1.3, k=0):
    """El cuerpo largo que pasa ondulando: ocho aletazos de aire y su elemento detrás."""
    n, t = T(seg); r = R_(560 + k); u = t/seg; on = (.45 + .55*np.abs(np.sin(np.pi*7.5*t)))*np.minimum(1, t/.05)*np.clip((1 - u)/.35, 0, 1); a = pico(paso_banda(r.standard_normal(n), 120, 900)) + .6*pico(paso_banda(r.standard_normal(n), 800, 3600)); return pico(mix(pico(a*on), (llamarada(seg, 40 + k, .06) if cual == 'fuego' else arco_e(seg, 9 + k)*.8)))
@una
def sale_d(cual):
    x = np.tanh(mix((revienta(3, 1) if cual == 'fuego' else descarga(3, 1))*1.0, garganta(cual, 1.35, 46, 0)*.95, en(.04, cuerpo_d(cual, 1.35, 0))*.45, pum(70, 21, 1.3, 300)*.55)*1.15); t = np.arange(len(x))/SR; return pico(x*(.16 + .84*np.exp(-np.clip(t - .16, 0, None)/.30)))          # revienta y se agacha, para que se oiga cómo sube
@una
def cae_d(cual): return pico(np.tanh(mix((revienta(3, 2) if cual == 'fuego' else mix(descarga(3, 2), en(.05, revienta(2, 5))*.45))*1.15, pum(60, 19, 1.9, 280)*.8, en(.05, piedra(1, 1.2))*.30, en(.09, piedra(3, 1.0))*.22, en(.02, golpe_seco(210, 40, .3, .95, 3000))*.5)*1.25))

# ------------------------------------------------------------------------------ los golpes: el arma y, encima, su elemento
@una
def pata_s(k=0): n, t = T(.16); return pico(mix(paso_(k % 2, 118), pum(94 - 6*(k % 2), 44, .16, 700)*.70, pico(paso_banda(ruido(n, 60 + k), 900, 5600)*np.exp(-t/.032))*.42))          # pisa descalzo y pesado
@una
def garra_s(k=0): return pico(np.tanh(mix(une_(*[(filo(.15, 5200 - 500*i, 700, .30), .016*i, 1 - .1*i) for i in range(4)])*.8, en(.02, golpe_seco(240, 60, .20, .95, 4200))*.8)*1.3))          # cuatro garras seguidas
@una
def latigo_s(k=0): return pico(np.tanh(mix(filo(.11, 900, 6200, .92)*.55, en(.085, mix(cachetada(), golpe_seco(300 + 40*k, 80, .16, .9, 4200)*.9, pum(120, 40, .34, 900)*.8))*1.0)*1.3))          # la cola: el chasquido llega .085 s después
def arma_s(q, j, tig):
    """q: p puño, P puñetazo grande, k codo, r rodilla, c canilla, C canillazo grande, T patada de freno, n cola, g garras, f solo el elemento."""
    return dict(p=lambda: PS.puno_s((1.10, .96)[j % 2] if tig else (1.2, 1.05)[j % 2]), P=lambda: pico(mix(PS.puno_s(.84), PS.pisa_s(.8)*.35)), k=PS.codo_s, r=lambda: PS.rodilla_s(j % 3), c=lambda: PS.canilla_s((1.14, 1.02)[j % 2]), C=lambda: PS.canilla_s(.88), T=PS.teep_s, n=lambda: latigo_s(j % 2), g=garra_s, f=lambda: pum(120, 40, .3, 900))[q]()
ARMAS = dict(Volado='ppP', Tres_canillas='ccC', Paso_del_tigre='r', Codo_en_picada='pk', La_novena='nn', Clinch='rrkk', Codos_que_suben='kk', Puno_meteoro='P', Dos_llamaradas='f', Zarpazo_de_fuego='g', Molino_de_fuego='c', Juramento='P', Cola_que_corta='f', Dos_palmas='f', La_octava='pckrCP',
             Uno_dos='ppk', Canillazo='C', Teep='T', Rodillazo_volador='r', Codo_giratorio='k', Barrida='c', Contragolpe='k', Rayo_alto='f', Gancho_de_trueno='P', Ocho_armas='f', Cien_patadas='ccccccccC', Paso_del_rayo='pkrcP', Wai_khru='f', Por_fin='ppkkrrccP', Prueba_la_chispa='f')

# ------------------------------------------------------------------------------ qué suena en cada escena
JUEGO = False          # en el juego no van ni el golpe contra el cuerpo ni el muñeco: eso suena aparte, y solo si te alcanza
def efectos(p, i, e, r):
    """p(sonido, segundo del clip, volumen, lado, eco). El mob a la izquierda y el rival a la derecha; la escena dada vuelta los cambia."""
    c = e['clip']; q_ = e['q']; duo = q_ == 'duo'; tig = q_ != 'pantera'; z, x_ = (-.24, .28) if not duo else (.32, -.32); W = ARMAS.get(c, 'p'); j = es = tr = 0; a0 = e['t0'] - .05; rep = c in V.LENTO
    voz_g = (lambda n: tss(n)) if tig else (lambda n: PS.esh(n)); EL = (lambda k, n: fuego_g(round(min(1.6, k), 1), n % 4)) if tig else (lambda k, n: rayo_g(round(min(1.6, k), 1), n % 5)); BU = (lambda k, n: revienta(k, n % 5)) if tig else (lambda k, n: descarga(k, n % 5)); JU = junta_f if tig else junta_e
    for t, q, _, _, k in r.ev:
        if q == 'golpe':
            w = W[min(j, len(W) - 1)]; j += 1
            if t < a0: continue
            v = min(1.0, .54 + .27*k)*(.80 if rep and k < 1.05 else 1.0)
            if w != 'f' or c in ('Rayo_alto',): p(filo(.22, 330, 3400 + 160*(j % 5), .82), t - .19, .22 + .14*k, z, .2); p(latigo_s(j % 2) if JUEGO and w == 'n' else arma_s(w, j - 1, tig), t - (.085 if w == 'n' else 0), v*(1 if not JUEGO or w == 'n' else 0), .06, .26); p(voz_g(j - 1), t - .035, .20 + .08*k, z, .15)
            p(EL(k, j - 1), t, v*(.74 if w != 'f' else .95), .10, .30); JUEGO or p(trapo(), t + .01, .14 + .09*k, x_, .15)
        elif t < a0: continue
        elif q == 'cae': JUEGO or (p(caida(), t, .44 + .28*k, x_, .3), p(paja(.3, 5), t + .02, .20, x_))
        elif q == 'pie': p(pata_s(int(t*10) % 2), t, .30 + .24*k, z, .15)
        elif q == 'piso': p(PS.pisa_s(1.0 + .1*k), t, .28 + .26*k, 0, .35); p(piedra(int(t*7) % 4), t + .03, .10 + .08*k, .1, .3)
        elif q == 'estalla': es += 1; p(BU(1 if k < 1.0 else 2 if k < 1.9 else 3, es), t, min(1.0, .46 + .24*k)*(.84 if c == 'Siete_punos' and k < 1.4 else 1), .12*(-1)**es, .36)
        elif q == 'trueno': tr += 1; p(descarga(1 if k < 1 else 2 if k < 1.8 else 3, tr), t, min(1.0, .50 + .24*k), .1*(-1)**tr, .4)
        elif q == 'fogonazo': p((llamarada(.5 + .25*k, 5) if tig else arco_e(.4 + .2*k, 4)), t, .26 + .16*k, .1, .3)
        elif q == 'junta': p(JU(round(.52, 2), int(t*3) % 3), t, .50 + .14*k, z, .25)
        elif q == 'lanza': p(filo(.24, 320, 3600, .85), t - .19, .40, z); p((mix(llamarada(.75, 1 + int(t*3) % 3), pum(120, 38, .3, 800)*.5) if tig else mix(rayo_g(1.2, 1 + int(t*3) % 3), en(.03, arco_e(.55, 2))*.7)), t - .01, (.54 + .20*k)*(.60 if c == 'Siete_punos' else 1), .05, .3); p(voz_g(1), t - .02, .28, z)
        elif q == 'corre': p(llamarada(.9, 8, .10), t, .34 + .24*k, 0, .3)
        elif q == 'crece': p(JU(round(.9 if k < 1.2 else 1.35, 2), 4), t, .34 + .22*k, z*.5, .35)
        elif q == 'ruge' and not duo: p((ruge(round(.6 + .4*k, 2), 66 - 6*k, 1.0 + .3*k, 2 + i % 5) if tig else PS.rugido(round(.5 + .4*k, 2), 92, 1.0 + .3*k, 2 + i % 5)), t - .02, .32 + .24*k, z*.5, .5)
        elif q == 'agarra': p(mix(cachetada()*.7, tela(.2)*.6, golpe_seco(180, 80, .12, .6, 1500)*.6), t, .60, .05); p(soga_s(.35, 3), t + .06, .24, z)
        elif q == 'soga': p(tiron(int(t), .62), t - .36, .50 + .28*k, z, .2); p(bufa(.26, 1), t + .10, .20, z)
        elif q == 'toc' and not duo and not JUEGO: p(PS.puno_s(1.2), t, .40 + .28*k, 0, .2); p(aguanta(j) if tig else PS.nariz(.3), t + .03, .30, z)
        elif q == 'zas': p(filo(.18, 500, 3600, .8), t - .12, .40, x_)
        elif q == 'nota' and c == 'La_octava': p(np.tanh(mix(PS.puno_s(.9), piedra(int(t*5) % 4, .3)*.3)*1.1), t, .56, z*.5, .25); p(llamarada(.30, int(t*9) % 4), t, .30, 0, .3)
        elif q == 'nota' and c == 'Siete_punos': p(pico(mix(golpe_seco(420, 180, .07, .8, 3600), llamarada(.18, 2)*.5)), t, .30, z, .2)
    if e.get('ulti'):          # ---- las ocho armas, la carga y el dragón
        cual = 'fuego' if tig else 'rayo'; H = (AT if tig else AP).GOLPES[c]; h, b = H[8:10]; s_ = 1 if tig else -1
        for n in range(8): t = H[n]; p(filo(.16, 420, 2800 + 200*n, .8), t - .13, .22 + .02*n, z, .2); p(EL(.5 + .06*n, n), t, .44 + .035*n, z*.5, .3); p(voz_g(n), t - .03, .24 + .02*n, z, .15); p(pata_s(n), t + .02, .24, z)
        p((ruge(.9, 60, 1.1, 41) if tig else PS.rugido(.9, 88, 1.1, 41)), h - .98, .42, z*.4, .4); p(JU(.98, 1), h - 1.02, .74, 0, .3); p(toma_aire(.30), h - .30, .26, z, .2)
        p(sale_d(cual), h, 1.0, .05, .45); p((llamarada if tig else arco_e)(1.4, 6), h + .20, .20, .25*s_, .30)
        p(filo(.80, 240, 2600, .75), h + .64, .30, .35*s_, .4); p(cuerpo_d(cual, 1.2, 3), h + .72, .26, .35*s_, .4); p(garganta(cual, 1.25, 50, 5), h + 1.38, .92, .15*s_, .6)
        p(viene(.50), b - .52, .40, .1, .3); p(filo(.46, 3900, 320, .92), b - .44, .74, .05, .25); p(cae_d(cual), b, 1.0, 0, .5); p((queda_f(1.6, 1) if tig else mix(arco_e(1.1, 3)*.6, en(.25, truenazo(44, 2.0, .2))*.8)), b + .25, .46, 0, .4); JUEGO or (p(trapo(), b + .02, .4, 0, .3), p(caida(), b + .72, .52, .3*s_, .3)); p(bufa(.5) if tig else PS.nariz(.5), b + .86, .26, z, .3)
    # ---- lo propio de cada una
    if c == 'Te_vio': p(grunido(.9, 50), .70, .42, z, .35); [p(llamarada(.30, n), .80 + .15*n, .20 + .03*n, z + .05*n, .3) for n in range(5)]; p(toma_aire(.35), 1.32, .32, z); p(ruge(1.05, 58, 1.4, 4), 1.76, .66, 0, .5); p(queda_f(.9), 2.10, .30, 0, .3)
    elif c == 'Volado': p(pata_s(0), .62, .30, z); p(grunido(.35, 58, 1), 1.18, .26, z)
    elif c == 'Tres_canillas': p(grunido(.45, 58), 2.10, .30, z); p(pata_s(1), 1.30, .28, z)
    elif c == 'Paso_del_tigre': p(grunido(.6, 56, 1), .45, .36, z); p(ruge(.55, 72, .9, 9), 1.08, .46, z, .35); p(filo(.34, 260, 2600, .9), 1.05, .42, 0)
    elif c == 'Codo_en_picada': p(filo(.40, 300, 1500, .5), 1.16, .34, z, .3); p(viene(.36), 1.41, .30, 0); p(ruge(.45, 74, .9, 6), 1.44, .34, z, .4)
    elif c == 'La_novena': p(filo(.36, 240, 2200, .85), .98, .40, z); p(filo(.34, 300, 3200, .88), 1.44, .48, 0)
    elif c == 'Clinch' and tig: p(grunido(.6, 54, 2), 1.02, .40, z); p(tiron(2, .5), 2.45, .40, z); p(filo(.44, 240, 1900, .8), 2.92, .48, 0, .3); p(ruge(.50, 68, 1.0, 11), 2.86, .42, z, .35)
    elif c == 'Clinch': p(tela(.2), .86, .30, 0); p(PS.grr(.5, 74), 1.0, .30, z); p(arco_e(1.1, 1), .95, .26, 0, .2)
    elif c == 'Codos_que_suben': p(junta_f(.42, 2), .74, .42, z); p(ruge(.40, 76, .8, 13), 1.36, .34, z, .3)
    elif c == 'Puno_meteoro': p(llamarada(.6, 3), .67, .50, 0, .3); p(viene(.50), 1.40, .46, 0); p(filo(.34, 3800, 420, .9), 1.55, .62, 0); p(ruge(.80, 64, 1.3, 14), 1.16, .54, z, .5)
    elif c == 'Zarpazo_de_fuego': p(junta_f(.85, 1), .92, .60, z); p(grunido(.9, 48), .90, .36, z, .4); p(ruge(.55, 60, 1.2, 15), 1.62, .50, z, .45); p(filo(.30, 300, 4200, .9), 1.58, .60, 0)
    elif c == 'Siete_punos': p(grunido(.5, 52), 1.0, .32, z); p(ruge(.5, 66, 1.0, 16), 3.10, .42, z, .4)
    elif c == 'Molino_de_fuego': [p(filo(.30, 260, 1700, .5), 1.40 + .267*n, .34, .25*(-1)**n) for n in range(7)]; p(llamarada(1.9, 11, .2), 1.45, .40, 0, .3); p(garg([('o', .30, 120, 84), ('u', .34, 84, 60)], 1.0, .8), 3.52, .40, z); p(pata_s(0), 3.62, .28, z); p(pata_s(1), 3.98, .26, z)
    elif c == 'Juramento': p(grunido(.6, 48, 2), 2.10, .38, z); p(ruge(.7, 58, 1.2, 17), 2.96, .46, z, .4); p(junta_f(.70, 2), 2.88, .52, z); p(filo(.30, 300, 3800, .86), 3.32, .52, 0)
    elif c == 'Cola_que_corta': p(filo(.44, 260, 2400, .85), .80, .50, z); p(latigo_s(1), 1.15, .78, 0, .3); p(llamarada(.8, 9), 1.24, .60, .1, .3); p(queda_f(1.0, 2), 1.40, .34, .1, .3); p(viene(.40), 1.86, .30, 0)
    elif c == 'Dos_palmas': p(ruge(.45, 70, .9, 18), .95, .36, z, .3); p(llamarada(1.1, 12, .08), 1.30, .56, -.4, .3); p(llamarada(1.1, 13, .08), 1.30, .56, .4, .3); p(viene(.36), 1.94, .36, 0)
    elif c == 'La_octava': p(jadeo_(1), 1.62, .24, z); p(mix(ruge(1.6, 50, 1.6, 19), en(.03, ruge(1.4, 74, 1.4, 23))*.6), 2.90, .62, 0, .6); [p(filo(.26, 260, 1500, .5), t - .30, .30, (.4, -.4)[n % 2]) for n, t in enumerate(AT.GOLPES['La_octava'][:5])]; p(grunido(1.2, 44, 2), 6.04, .42, 0, .5); p(ruge(.95, 40, 1.6, 24), 6.76, .66, 0, .6); p(viene(.50), 7.22, .50, 0); p(queda_f(1.0, 3), 8.0, .36, 0, .4)
    elif c == 'Prueba_la_chispa': p(PS.nariz(.5), .42, .22, z); p(arco_e(2.05, 2), .78, .44, 0, .25); p(PS.grr(.7, 72), 1.7, .26, z, .3); p(chasca(3), 2.84, .62, 0, .3)
    elif c == 'Uno_dos': p(pata_s(0), .50, .28, z)
    elif c == 'Rodillazo_volador': p(PS.grito(0), .92, .34, z, .3); p(filo(.34, 260, 2600, .9), .86, .42, 0); p(arco_e(.45, 5), .72, .34, z)
    elif c == 'Codo_giratorio': p(filo(.30, 300, 2600, .7), .66, .44, z)
    elif c == 'Barrida': p(filo(.36, 260, 1800, .7), .82, .46, z); p(arco_e(.5, 6), 1.15, .34, 0)
    elif c == 'Contragolpe': p(arco_e(.72, 3), .50, .24, z, .2); p(PS.grr(.4, 76), .70, .24, z); p(PS.grito(1), 1.34, .36, z, .3)
    elif c == 'Rayo_alto': p(PS.grito(2), .90, .36, z, .3); p(arco_e(.7, 8), .98, .44, .15, .3)
    elif c == 'Rayo_bajo': p(PS.grito(1), .96, .34, z, .3); p(arco_e(1.0, 9), 1.05, .50, .15, .3); p(filo(.24, 300, 1500, .6), 1.22, .24, x_)
    elif c == 'Gancho_de_trueno': p(junta_e(.48, 2), .30, .50, z); p(PS.rugido(.6, 96, 1.2, 12), .84, .50, z, .4)
    elif c == 'Ocho_armas': p(descarga(1, 3), .80, .74, 0, .35); p(arco_e(.55, 1), .82, .40, 0, .3); p(descarga(2, 1), 1.67, .86, 0, .4); p(PS.rugido(.6, 96, 1.1, 13), 1.56, .44, z, .4)
    elif c == 'Cien_patadas': p(arco_e(1.9, 4), 1.02, .30, 0, .2); [p(PS.grito(n % 3), t, .28 + .05*n, z, .25) for n, t in enumerate((1.36, 2.03, 3.20))]
    elif c == 'Paso_del_rayo': [p(chasca(n), t - .16, .50, (-.5, .5, -.4, .4, 0)[n], .3) for n, t in enumerate(AP.GOLPES['Paso_del_rayo'][:5])]; p(PS.rugido(.6, 94, 1.1, 14), 2.52, .46, 0, .4)
    elif c == 'Wai_khru': p(PS.mm(98, 84, .5), 1.12, .24, z, .3); p(junta_e(.95, 1), 1.72, .52, z)
    elif c == 'Por_fin': p(PS.rugido(.95, 90, 1.5, 15), .72, .78, 0, .55); p(arco_e(.9, 5), .66, .52, 0, .3); p(junta_e(.55, 2), 3.62, .52, 0); p(PS.grito(0), 4.10, .44, z, .3)
    elif c == 'Victoria' and tig: p(filo(.34, 300, 1700, .7), 2.52, .34, z); p(ruge(1.0, 56, 1.3, 5), 2.92, .60, 0, .5); p(bufa(.5), 3.92, .24, z, .3)
    elif c == 'Victoria': p(filo(.34, 300, 1900, .7), 1.70, .34, z); p(PS.rugido(.95, 92, 1.3, 9), 2.10, .56, 0, .5); p(arco_e(.9, 6), 2.10, .32, 0, .4)
    elif c == 'Desafio':          # Ocho a la derecha y Nin a la izquierda
        p(grunido(1.0, 48), .60, .38, .35, .4); p(PS.grr(.9, 72), .66, .36, -.35, .4); p(arco_e(.8, 1), .70, .26, -.3); p(llamarada(.8, 2, .1), .70, .28, .3); p(filo(.16, 500, 2800, .85), 1.35, .44, 0)
        t = DC.T_FR; p(choque(1.1), t, 1.0, 0, .5); p(descarga(2, 1), t + .01, .60, -.25, .5); p(revienta(2, 1), t + .01, .62, .25, .5); p(ruge(1.35, 58, 1.4, 4), 1.62, .62, .42, .5); p(PS.rugido(1.30, 96, 1.2, 8), 1.68, .54, -.42, .5); p(arco_e(1.4, 3), 1.85, .28, -.3, .3); p(llamarada(1.4, 4, .15), 1.85, .30, .3, .3)
        p(bufa(.40), 3.30, .36, .3, .3); p(PS.nariz(.45), 3.40, .32, -.3, .3); t = DC.T_PUNO; p(junta_e(.30, 3), t - .30, .34, -.3); p(junta_f(.30, 3), t - .30, .34, .3); p(rayo_g(1.2, 2), t, .72, -.3, .4); p(fuego_g(1.2, 2), t, .72, .3, .4); p(arco_e(.8, 4), t + .05, .26, -.3); p(queda_f(.9, 4), t + .05, .30, .3); p(tela(.24), 5.52, .18, .3); p(tela(.24), 5.60, .16, -.3)
        t = DC.T_CA; p(filo(.26, 300, 3600, .86), t - .24, .54, .3); p(filo(.26, 340, 4000, .86), t - .23, .50, -.3); p(PS.esh(1), t - .05, .32, -.3); p(tss(2), t - .04, .34, .3); p(choque(1.2), t, .95, 0, .5); p(descarga(3, 1), t, .85, -.2, .5); p(revienta(3, 3), t, .80, .2, .5)
    elif c == 'Duelo_loop':
        D = DC.DU; O, N = .34, -.34; de = lambda x, t, v, la, wh=.34: (p(filo(.22, 340, 3600, .82), t - .19, wh, la), p(x, t, v, la*.4, .28)); F_, E_ = (lambda n: fuego_g(1.0, n)), (lambda n: rayo_g(1.0, n)); de(mix(PS.puno_s(1.1), F_(0)*.7), D['jab'], .60, O); de(mix(PS.puno_s(.95), F_(1)*.8), D['cruz'], .70, O, .40); de(mix(PS.canilla_s(1.0), E_(0)*.8), D['baja'], .82, N, .44); p(filo(.30, 420, 4600, .7), D['codo'] - .12, .52, N, .3); p(arco_e(.3, 5), D['codo'] - .05, .30, N); de(mix(PS.rodilla_s(0), F_(2)*.8), D['rodilla'], .86, O, .42)
        de(mix(PS.puno_s(.84), choque(.9)*.7), D['punos'], .95, 0, .5); p(descarga(2, 3), D['punos'], .62, N, .4); p(revienta(2, 4), D['punos'], .62, O, .4); p(filo(.34, 380, 4400, .7), D['alta'] - .16, .58, N, .3); p(filo(.26, 420, 3600, .8), D['sube'] - .16, .52, O, .3); de(choque(1.1), D['canillas'], .95, 0, .56); p(descarga(2, 4), D['canillas'], .72, N, .4); p(revienta(2, 2), D['canillas'], .72, O, .4)
        for k, (t, la) in enumerate(((.27, O), (.57, O), (1.13, N), (1.73, N), (2.27, O), (3.13, O), (3.13, N), (3.97, N), (4.50, O), (5.13, O), (5.13, N))): p(tss(k) if la > 0 else PS.esh(k), t - .035, .32, la, .15)
        [p(pata_s(k % 2), t, .28, la, .15) for k, (t, la) in enumerate(((.12, O), (.80, N), (1.40, O), (1.58, N), (2.02, O), (2.62, N), (3.52, O), (3.56, N), (4.20, O), (4.72, N), (5.52, O), (5.56, N)))]; p(grunido(.5, 52), 2.66, .30, O); p(PS.grr(.5, 74), 2.78, .28, N)
    elif c == 'Los_dos': JUEGO or (p(PS.puno_s(1.1), .05, .66, 0, .25), p(uh_(), .10, .30, .1)); p(tela(.2), .34, .26, .35); p(tela(.2), .38, .24, -.35); p(PS.nariz(.4), .80, .26, -.35, .3); p(bufa(.4), .86, .28, .35, .3); p(rayo_g(1.4, 1), 1.67, .74, -.3, .4); p(fuego_g(1.4, 1), 1.67, .74, .3, .4); p(ruge(.85, 60, 1.1, 5), 1.68, .60, .38, .45); p(PS.rugido(.80, 98, 1.0, 9), 1.70, .52, -.38, .45); p(arco_e(.85, 2), 1.70, .32, -.3, .3); p(llamarada(.85, 3, .05), 1.70, .36, .3, .3)

def vida(p, q, c):
    """Lo que suena en los gestos y en la muerte: solo van en el juego."""
    z = 0.0
    if q == 'pantera':
        if c == 'Te_vio': p(PS.grr(.6, 72), .30, .34, z); p(tela(.18), .80, .22, z); p(filo(.24, 420, 2600, .7), 1.22, .34, z); p(PS.nariz(.45), 1.86, .30, z); p(junta_e(.50, 2), 1.98, .36, z); p(chasca(1), 2.50, .60, z, .3); p(arco_e(.55, 2), 2.50, .52, z, .3); p(PS.rugido(.70, 92, 1.2, 9), 2.46, .62, z, .4)
        elif c == 'Saluda': p(tela(.22), .25, .22, z); p(PS.mm(88, 80, .7), 1.05, .34, z, .3); p(tela(.18), 2.10, .16, z)
        elif c == 'Espera': p(PS.soga_s(.35), .48, .24, z); p(PS.nariz(.5), .80, .30, z); [p(pico(paso_(1, 105)), t, .32, z) for t in (.60, 1.20, 1.80, 2.40, 3.00)]; p(PS.mm(112, 88, .3), 2.75, .36, z)
        elif c == 'Te_invita': p(filo(.16, 700, 3000, .6), .30, .28, z); [p(tela(.08), t, .24, z) for t in (.86, 1.20)]; p(PS.mm(116, 128, .22), .88, .42, z)
        elif c == 'Se_venda': p(PS.soga_s(.3, 1), .62, .30, z); p(PS.soga_s(.35, 2), .96, .40, z); p(PS.soga_s(.45, 3), 1.38, .44, z); p(PS.puno_s(1.2), 2.45, .30, z); p(chasca(2), 2.50, .40, z); p(arco_e(.50, 1), 2.50, .36, z)
        elif c == 'Cruje': p(crac_(), .72, .44, z); p(crac_()[::1], 1.36, .52, z); p(PS.nariz(.5), 2.0, .28, z)
        elif c == 'Sombra':
            for n, (t, v) in enumerate(((.37, .5), (.67, .56), (1.04, .60), (1.64, .64), (2.54, .82))): p(filo(.22, 380, 3600 + 200*n, .80), t - .17, .44 + .06*n, z, .2); p(PS.esh(n), t - .03, .34 + .03*n, z); p(chasca(n), t, .26 + .08*n, z, .25)
            p(arco_e(.40, 3), 2.50, .40, z)
        elif c == 'Medita': p(PS.nariz(.8), .30, .20, z); p(arco_e(4.0, 1), .95, .16, z, .3); p(junta_e(1.30, 1), 2.80, .30, z, .3); p(chasca(4), 4.12, .46, z, .3); p(PS.mm(92, 78, .4), 4.70, .28, z)
        elif c == 'Prueba_la_chispa': p(rayo_g(.7, 1), .75, .50, z); p(arco_e(1.9, 2), .90, .40, z, .2); p(PS.grr(.6, 72), 1.7, .24, z); p(chasca(3), 2.84, .52, z, .3); p(PS.nariz(.4), 3.3, .22, z)
        elif c == 'Muerte':
            p(garg([('u', .14, 150, 118), ('o', .28, 112, 74)], 1, .9), .04, .56, z, .3); [p(chasca(n), .06 + .155*n, .44 - .035*n, z, .3) for n in range(8)]; p(arco_e(1.1, 5)[::-1], .05, .34, z, .3); p(PS.pisa_s(.8), 1.42, .50, z, .3); p(PS.nariz(.6), 1.60, .30, z); p(PS.pisa_s(.6), 2.28, .34, z, .3); [p(PS.latido(), t, .40 - .06*n) for n, t in enumerate((1.10, 1.95, 2.90))]; p(PS.nariz(.5), 2.98, .24, z); p(PS.mm(84, 74, .6), 3.70, .30, z, .4)
            p(chasca(5), 5.00, .34, z, .4); p(arco_e(2.4, 6), 5.05, .16, z, .4); p(PS.mm(82, 88, .7), 7.60, .26, z, .4); p(PS.nariz(.9), 8.90, .20, z, .4); p(tela(.25), 9.40, .18, z)
        elif c == 'Se_calma': p(PS.nariz(.5), .40, .26, z); p(tela(.2), 1.1, .20, z)
        return
    if c == 'Saludo': p(tela(.22), .30, .22, z); p(bufa(.5), .95, .30, z, .3); p(tela(.18), 2.0, .16, z)
    elif c == 'Wai_khru': p(tela(.3), 1.0, .22, z); p(soga_s(.3, 4), 1.16, .18, z); p(PS.nariz(.7), 1.95, .22, z); p(toma_aire(.6), 4.10, .26, z); p(llamarada(.55, 1, .05), 4.74, .44, z, .3)
    elif c == 'Sombra':
        for n, (t, v) in enumerate(((.27, .5), (.59, .56), (1.0, .60), (1.51, .64), (2.10, .84))): p(filo(.22, 340, 3400 + 200*n, .80), t - .17, .46 + .06*n, z, .2); p(tss(n), t - .03, .34 + .03*n, z); p(llamarada(.30 + .04*n, n % 4), t, .26 + .07*n, z, .25)
        p(PS.pisa_s(.9), 2.44, .44, z, .3)
    elif c == 'Cuenta_rayas': [p(pico(mix(tela(.06), paso_(0, 150)*.5)), .60 + .30*n, .24, z) for n in range(7)]; p(tela(.2), 3.08, .24, z); [p(golpe_seco(190, 120, .10, .35, 1500), t, .55, z, .3) for t in (3.52, 3.86)]; p(bufa(.5, 2), 4.02, .32, z, .3)
    elif c == 'Aprieta_soga': p(tiron(0, .50), .60, .60, z, .2); p(tiron(1, .50), 1.12, .70, z, .2); p(filo(.16, 500, 2600, .8), 1.96, .32, z); p(mix(PS.puno_s(.9), cachetada()*.6), 2.10, .80, z, .3); p(fuego_g(.8, 1), 2.10, .46, z, .3); p(bufa(.40), 2.42, .34, z)
    elif c == 'Respira_brasas': p(toma_aire(.9), 1.60, .40, z); p(llamarada(.95, 2, .08), 2.60, .60, z, .3); p(crepitar(1.2, 200, .9, 4), 2.90, .16, z, .3); p(bufa(.5, 1), 3.90, .28, z)
    elif c == 'Pega_tu': p(grunido(.7, 52, 1), .50, .40, z, .3); p(tela(.14), 1.0, .22, z)
    elif c == 'Parate': p(pata_s(0), .34, .40, z); p(pata_s(1), .50, .34, z); p(bufa(.55), .86, .36, z, .3); p(grunido(.55, 50), 1.26, .36, z, .3); p(tela(.14), 1.98, .18, z)
    elif c == 'Se_calma': p(bufa(.6), .40, .30, z, .3); p(tela(.2), 1.0, .20, z)
    elif c == 'Muerte':
        p(PS.pisa_s(.8), .70, .50, z, .3); p(jadeo_(1), .84, .42, z, .3); p(tiron(0, .4), 1.36, .24, z); p(grunido(.9, 46, 2), 1.40, .42, z, .3); p(PS.pisa_s(.7), 2.80, .46, z, .3); p(aguanta(0), 2.82, .40, z, .3); p(jadeo_(2), 3.02, .40, z, .3); p(jadeo_(3), 3.82, .30, z, .3); p(tela(.3), 5.36, .20, z); p(PS.nariz(.7), 5.98, .20, z)
        p(llamarada(1.3, 4, .25), 6.88, .42, z, .4); p(bufa(.9, 2), 7.76, .26, z, .4); p(np.tanh(mix(pum(92, 34, .6, 600), trapo()*.7)), 9.42, .60, z, .4); p(queda_f(1.6, 5), 9.40, .28, z, .4); p(bufa(1.2, 3), 10.0, .18, z, .4)

# ------------------------------------------------------------------------------ la música
@una
def corriente(s, seg=.11, b=1.0, v=1.0):
    """La cuerda eléctrica de la Pantera: tres sierras apenas desafinadas que se cierran al apagarse."""
    f = nt(s); n, t = T(seg + .04); x = sum(2*((f*2**(c/1200)*t + .13*c) % 1) - 1 for c in (-8, 0, 7)); cl = paso_bajo(x, 900 + 3200*b); os_ = paso_bajo(x, 420 + 500*b); e = np.exp(-t/(seg*.30)); return pico(np.tanh((cl*e + os_*(1 - e))*1.5)*np.minimum(1, t/.0015)*np.exp(-t/(seg*.85))*_marco(n, .001, .03))*v
def electrica(M, R, ac, golpes, vol=1.0):
    """Encima de la banda: la corriente que salta por las notas del acorde, cada vez más abierta hasta el golpe."""
    N = len(R) - 1; H = sorted(int(np.argmin(np.abs(R - h))) for h, k in golpes.items() if k >= 2); tr = 0
    for s in range(N):
        if s in H: tr += 1
        a, b, c = AC[ac[tr % len(ac)]]; p = s % 16; f = (s - max([0] + [h for h in H if h <= s]))/max(1, (min([h for h in H if h > s] + [N]) - max([0] + [h for h in H if h <= s]))); x = (a, a + 12, c, a + 12, b + 12, a, c, a + 12, a, c + 12, a + 12, c, b + 12, a + 12, c, b)[p]
        M.poner(corriente(x, round(float(R[s + 1] - R[s])*.95, 2), round(.35 + .55*f, 1)), R[s], (.115 if p % 4 == 0 else .072)*vol, .28*(-1)**s, .16)
MU = dict(Volado=('pelea', ('re', 'sib'), 'ab'), Tres_canillas=('pelea', ('sol', 're'), 'da'), Paso_del_tigre=('pelea', ('sib', 'do'), 'be'), Codo_en_picada=('pelea', ('sol', 'la'), 'cd'), La_novena=('pelea', ('re', 'mib'), 'ae'), Clinch=('pelea', ('re', 'sib'), 'cb'), Codos_que_suben=('pelea', ('sib', 're'), 'ea'), Puno_meteoro=('tormenta', ('sol', 're'), 'de'), Dos_llamaradas=('tormenta', ('re', 'sol'), 'de'), Zarpazo_de_fuego=('tormenta', ('mib', 'la'), 'e'), Siete_punos=('tormenta', ('re', 'sib'), 'c'), Cola_que_corta=('tormenta', ('sib', 'do'), 'b'), Dos_palmas=('tormenta', ('sol', 're'), 'ed'),
          Uno_dos=('nin', ('re', 'do'), 'a'), Canillazo=('nin', ('sib', 'do'), 'b'), Teep=('nin', ('re', 'sol'), 'd'), Rodillazo_volador=('nin', ('sib', 'fa'), 'c'), Codo_giratorio=('nin', ('sol', 're'), 'e'), Barrida=('nin', ('sib', 'do'), 'b'), Contragolpe=('nin', ('re', 'fa'), 'a'), Rayo_alto=('nin', ('sib', 'do'), 'c'), Rayo_bajo=('nin', ('sol', 'la'), 'd'), Gancho_de_trueno=('nin', ('re', 'sib'), 'e'), Ocho_armas=('nin', ('sol', 'do'), 'b'), Cien_patadas=('nin', ('mib', 're'), 'a'), Paso_del_rayo=('nin', ('sib', 're'), 'c'))
def tocar(M, GU, idx, s, z, EV):
    """M: la mezcla. s(escena, segundo del clip), z(escena): en qué segundo del video pasa y cuándo termina. Las escenas se nombran por su lugar en el video."""
    po = lambda x, t, v, la=0.0, eco=.3: M.poner(np.asarray(x, float), t, v, la, eco)
    ha = lambda f, a, b, v, la=0.0, eco=.4, fin=.25: b - a > .08 and po(corta(f(round(b - a, 2))[:int((b - a + fin)*SR)], fin), a, v, la, eco)
    def ba(a, b, tipo, ac, v=1.0, golpes={}, elec=False, **k):
        an = [a, *sorted(h for h in golpes if a + .10 < h < b - .10), b]; R = rejilla(an); g = {h: q for h, q in golpes.items() if a - .02 < h < b - .05}; banda(M, R, tipo, ac, v, g, **k)
        if elec: electrica(M, R, ac, g, v)
    for i, n in enumerate(idx):
        e = GU[n]; c = e['clip']; tig = e['q'] != 'pantera'; t = lambda x: s(i, x); a, b = t(e['t0']), z(i); fin = i == len(idx) - 1
        if e.get('ulti'): _ulti(po, ha, ba, t, a, b, tig); continue
        if c in MU:
            tp, ac, ca = MU[c]; H = {}
            for x, q, _, _, k in EV[n]:
                if q in ('golpe', 'estalla', 'choca') and k >= .75 and e['t0'] + .10 < x < e['t1'] - .12:
                    x = t(x)
                    if all(abs(x - y) > .24 for y in H): H[x] = 1 if k < 1.25 else 2 if k < 1.85 else 3
            if c in ('Siete_punos', 'Cien_patadas', 'Paso_del_rayo') and H: u = max(H); H = {x: (3 if c != 'Paso_del_rayo' else 2) if x == u else 1 for x in H if x == u or (u - x) > .9}
            ba(a + .02, b, tp, ac, .98 if tp == 'tormenta' else .94, H, elec=not tig, canto=tuple(ca)); continue
        if c == 'Te_vio' or c == 'Prueba_la_chispa':          # quién es
            h = t(52/30 if tig else .75); po(gong_(-12, 3.6), a + .02, .36, 0, .5); po(tambor(0), a + .02, .42, 0, .4)
            if tig: ha(lambda d: tiemblan((-12, 0, 7), d, .12, 1.0), a + .10, h - .05, .17, 0, .4, .03); [(po(bronce(CUENTA[k] + 12, .20), a + (h - a)*(k + 1)/8, .06 + .015*k, -.2, .3), po(tambor(1 if k < 4 else 2), a + (h - a)*(k + 1)/8, .16 + .04*k, 0, .2)) for k in range(7)]; po(golpazo(3), h, .78, 0, .5); ha(lambda d: voces_((12, 15, 19, 24), d, 1.0, 'a', .02), h, h + .85, .21, .1, .6); ha(lambda d: bronce(0, d), h, h + .8, .18, -.2, .4); ba(h + .50, b, 'tambores', ('re',), .84)
            else: po(ching(True), h, .24, -.3, .5); po(golpazo(1), h, .44, 0, .4); ha(lambda d: tiemblan((-12, 0), d, .10, .9), h, b - .06, .13, 0, .4, .03); R = np.linspace(h, b, 19); [po(corriente((0, 12, 7, 12, 15, 0, 7, 12)[k % 8] , .10, round(.2 + .04*k, 1)), R[k], .05 + .006*k, .3*(-1)**k, .2) for k in range(18)]; [po(klong('tung' if k % 4 == 0 else 'ting' if k % 4 == 2 else 'ja'), R[k*2], .20 + .03*k, -.1, .2) for k in range(9)]; po(arco([(0, .5, 31), (.5, .8, 34), (.8, 1.5, 36)], 1.0, 6), h + .30, .20, .15, .5)
            continue
        if c == 'Molino_de_fuego':          # siete vueltas, siete notas. Después, la escala se marea
            g_ = [x for x, q, _, _, _ in EV[n] if q == 'golpe']; ba(a + .02, t(g_[0]), 'tormenta', ('re',), .96)
            for k in range(7): x = t(g_[k]); y = t(g_[k + 1]) if k < 6 else x + .30; po(golpazo(2 if k in (0, 6) else 1), x, .34 + .025*k, 0, .3); ha(lambda d, k=k: bronce(CUENTA[k] + 12, d), x, y, .15 + .012*k, -.2, .35, .05); ha(lambda d, k=k: voces_((CUENTA[k] + 24, CUENTA[k] + 12), d, 1.0, 'a', .02), x, y, .10 + .01*k, .2, .4, .05); [(po(chelo(CUENTA[k] + 12, .11), x + (y - x)*m/2, .20 - .05*m, -.1, .1), po(tambor(2 + m), x + (y - x)*m/2, .16 - .05*m, .15, .1)) for m in range(2)]
            po(hueco(), t(g_[6] + .32), .66, .1, .5); po(arco([(0, .22, 30), (.22, .44, 28.6), (.44, .70, 27.2), (.70, 1.05, 24.8)], 1.0, 12), t(3.55), .19, .1, .5); continue
        if c == 'Juramento':
            h = t(AT.GOLPES[c][-1]); x = t(2.72); po(tambor(0), a + .04, .34, 0, .3); ha(lambda d: tiemblan((-12, 0), d, .10, .6), a, x, .12, 0, .3, .03); po(bramido(.9, (-9, -2, 3)), x, .34, 0, .3); po(tambor(0), x, .42, 0, .3); ha(lambda d: tiemblan((3, 10, 15), d, .30, 1.0), x, h - .05, .18, .1, .3, .03); R = np.linspace(x, h, 9); [po(tambor(2 if k % 2 else 1), R[k], .14 + .035*k, .15*(-1)**k, .15) for k in range(1, 8)]; po(golpazo(3), h, .76, 0, .45); ha(lambda d: voces_((0, 12, 15, 19), d, 1.0, 'a', .02), h, b, .18, .1, .6); continue
        if c == 'La_octava':
            g_ = AT.GOLPES[c]; h = t(2.40); K_ = [x for x, q, _, _, _ in EV[n] if q == 'nota' and x >= e['t0'] - .02]
            for k, x in enumerate(K_[-4:]): po(tambor(0), t(x), .30 + .05*k, 0, .3); po(tambor(1), t(x), .22 + .04*k, 0, .2); po(chelo(CUENTA[3 + k] + 12, .18), t(x), .26, -.1, .2); po(bronce(CUENTA[3 + k] + 12, .19), t(x), .12 + .03*k, -.2, .3)
            po(golpazo(3), h, .90, 0, .6); po(gong_(-12, 4.0), h, .30, 0, .6); ha(lambda d: voces_((6, 12, 18, 24), d, 1.0, 'a', .02), h, t(3.40), .22, .1, .6); ha(lambda d: bronce(0, d), h, t(3.4), .18, -.25, .4); ha(lambda d: tiemblan((0, 6, 12), d, .5, 1.0), h + .1, t(3.42), .15, 0, .4, .03)
            H = [t(x) for x in g_[:5]]; ba(t(3.42), t(6.02), 'pelea', ('re', 'fa', 'sol', 'sib', 'la'), 1.04, {x: 2 if j in (0, 4) else 1 for j, x in enumerate(H)}, sube_=False, canto=('a',)); x0, x1 = t(6.04), t(7.58)
            for k in range(7): x = x0 + (x1 - x0)*k/7; y = x + (x1 - x0)/7; ha(lambda d, k=k: bronce(CUENTA[k], d), x, y, .17 + .022*k, -.2, .4, .05); ha(lambda d, k=k: bramido(d + .1, (CUENTA[k] - 12, CUENTA[k])), x, y, .10 + .02*k, .1, .3, .05); po(tambor(0), x, .28 + .04*k, 0, .3); po(tambor(1), (x + y)/2, .16 + .03*k, 0, .2)
            ha(lambda d: tiemblan((0, 12, 24), d, .08, 1.0, 14), x0, x1, .17, 0, .4, .02); h = t(g_[5]); po(golpazo(3), h, .96, 0, .6); po(gong_(-12, 4.0), h, .36, 0, .6); ha(lambda d: voces_((0, 12, 16, 19, 24), d, 1.0, 'a', .02), h, b, .22, .1, .6, .1); ha(lambda d: bronce(0, d), h, b, .18, -.2, .4, .1); continue
        if c == 'Wai_khru': h = t(AP.GOLPES[c][-1]); ha(lambda d: cuerdas_((-12, 0, 7), d, 1.0, .3), a, h - .1, .12, 0, .5); po(arco([(0, .40, 31), (.40, .70, 32), (.70, 1.0, 31), (1.0, 1.45, 27)], 1.0, 8), a + .06, .20, .12, .6); R = np.linspace(a, h, 13); [po(klong('tung' if k % 4 == 0 else 'ting'), R[k], .12 + .03*k, -.1, .2) for k in range(12)]; ha(lambda d: tiemblan((0, 12), d, .08, 1.0), t(1.7), h - .05, .16, 0, .3, .03); po(golpazo(2), h, .70, 0, .5); ba(h + .02, b, 'nin', ('re',), .95, elec=True); continue
        if c == 'Por_fin':
            g_ = AP.GOLPES[c]; x = t(1.50); po(gong_(-12, 3.0), a + .02, .34, 0, .5); ha(lambda d: tiemblan((-12, 0, 6), d, .2, 1.0), a, x - .04, .17, 0, .4, .03); po(golpazo(2), t(1.16), .58, 0, .4); H = [t(q) for q in g_[:9]]; ba(x, H[8] - .02, 'nin', ('re', 'mib', 'sol', 'la'), 1.05, {q: 1 for j, q in enumerate(H[:8]) if j in (4, 6, 7)}, elec=True, canto=('c', 'a'), sube_=False); y = H[7]; [(po(chelo(CUENTA[k] + 12, .10), y + .10 + (H[8] - y - .16)*k/7, .24, -.1, .2), po(corriente(CUENTA[k] + 12, .10, .9), y + .10 + (H[8] - y - .16)*k/7, .15, .2, .2)) for k in range(7)]; po(golpazo(3), H[8], .92, 0, .55); ha(lambda d: voces_((0, 12, 16, 19, 24), d, 1.0, 'a', .02), H[8], min(b, H[8] + 1.1), .22, .1, .6); ba(H[8] + .55, b, 'nin', ('RE',), .85, elec=True); continue
        if c == 'Victoria':
            h = t(86/30 if tig else 2.02); ha(lambda d: tiemblan((0, 7, 12), d, .15, 1.0), a, h - .05, .16, 0, .4, .03); [po(tambor(1 if k % 2 else 0) if tig else klong('ting' if k % 2 else 'tung'), a + (h - a)*k/6, .22 + .05*k, 0, .25) for k in range(6)]; po(golpazo(3), h, .84, 0, .55); po(gong_(0, 4.5), h, .30, 0, .6); f = b - .25; ha(lambda d: voces_((0, 12, 16, 19, 24), d, 1.0, 'a', .03), h, f, .22, .1, .6, .5); ha(lambda d: bronce(0, d), h, f, .17, -.2, .4, .4); ha(lambda d: bronce(4, d), h, f, .11, .2, .4, .4)
            [(po(chelo((0, 4, 7, 12, 16, 19)[k] + 12, .16), h + .15*k, .20, -.1, .3), tig or po(corriente((0, 4, 7, 12, 16, 19)[k] + 12, .14, .8), h + .15*k, .12, .2, .3)) for k in range(6)]; po(tambor(0), h + .95, .40, 0, .5); po(gong_(-12, 3.0), h + .95, .26, 0, .6); continue
        if c == 'Desafio':
            f1, f2, f3 = t(DC.T_FR), t(DC.T_PUNO), t(DC.T_CA); po(gong_(-12, 4.0), a + .02, .34, 0, .5); ha(lambda d: tiemblan((-12, 0, 6), d, .10, 1.0), a + .05, f1 - .06, .19, 0, .4, .02); po(golpazo(3), f1, .86, 0, .55); ha(lambda d: voces_((0, 12, 18, 24), d, 1.0, 'a', .02), f1, t(3.05), .18, .1, .6); ha(lambda d: bronce(0, d), f1, t(2.6), .16, .25, .4); ha(lambda d: bronce(6, d), f1, t(2.6), .12, -.25, .4)
            for k, x in enumerate(np.arange(t(1.95), f2 - .3, .42)): po(tambor(0) if k % 2 == 0 else klong('tung'), x, .34, (.4, -.4)[k % 2], .4); po(tambor(1) if k % 2 == 0 else klong('ting'), x + .15, .18, (.4, -.4)[k % 2], .3)
            ha(lambda d: tiemblan((0, 7), d, .10, .8), t(3.3), f2 - .04, .14, 0, .4, .03); po(golpazo(2), f2, .60, 0, .45); po(ching(True), f2, .20, -.35, .5); ha(lambda d: cuerdas_((-12, 0, 7), d, 1.0, .1), f2, t(5.4), .13, 0, .5); po(arco([(0, .30, 31), (.30, .55, 32), (.55, 1.0, 36)], 1.0, 7), f2 + .10, .19, .1, .6); po(campana_(24, 2.0), t(5.34), .16, 0, .6)
            x0 = t(5.55); R = [x0]; q = .26
            while R[-1] + q < f3 - .05: R.append(R[-1] + q); q = max(.055, q*.86)
            for k, x in enumerate(R): u = k/len(R); po(tambor(1 if k % 2 else 0), x, .18 + .26*u, .4, .2); po(klong('tung' if k % 2 else 'ting'), x + .02, .16 + .24*u, -.4, .2); po(chelo(CUENTA[min(6, int(7*u))], .10), x, .12 + .16*u, .1, .1); po(corriente(CUENTA[min(6, int(7*u))] + 12, .09, .8), x, .06 + .10*u, -.2, .15)
            po(golpazo(3), f3, 1.0, 0, .6); po(gong_(-12, 4.0), f3, .34, 0, .6); ha(lambda d: voces_((0, 12, 15, 19, 24), d, 1.0, 'a', .02), f3, b, .23, .1, .6, .1); ha(lambda d: bronce(0, d), f3, b, .18, .2, .4, .1); ha(lambda d: bronce(7, d), f3, b, .14, -.2, .4, .1); continue
        if c == 'Duelo_loop': D = DC.DU; H = {t(D[k]): q for k, q in dict(baja=1, rodilla=1, punos=3, canillas=3).items()}; ba(a, b, 'duelo', ('re', 'sib', 'sol'), 1.0, H, canto=('a', 'e', 'c')); ba(a, b, 'nin', ('re', 'sib', 'sol'), .55, H, sin='mvb', lado=-.35, elec=True); continue
        if c == 'Los_dos': h = t(DC.T_SE); po(tambor(0), a + .03, .40, 0, .4); ha(lambda d: tiemblan((11, 12), d, .10, 1.0), t(.60), h - .05, .13, 0, .5, .02); po(tambor(1), t(1.02), .22, 0, .5); po(tambor(1), t(1.32), .26, 0, .5); po(golpazo(3), h, .96, 0, .6); po(gong_(-12, 5.0), h, .36, 0, .7); ha(lambda d: voces_((0, 12, 15, 19, 24), d, 1.0, 'a', .02), h, b, .22, .1, .6, .4); ha(lambda d: bronce(0, d), h, b, .18, .2, .4, .4); continue
def _ulti(po, ha, ba, t, a, b_, tig):
    """La ulti: ocho armas y siete notas; la octava es el dragón. Sube con él, se queda colgada arriba y cae de golpe."""
    H = (AT.GOLPES['Dragon_de_fuego'] if tig else AP.GOLPES['Dragon_de_rayo']); h, b = t(H[8]), t(H[9]); g = [t(x) for x in H[:8]]; TA = (lambda k, x, v, la=0.0: po(tambor(k), x, v, la, .3)) if tig else (lambda k, x, v, la=0.0: (po(klong(('tung', 'tang', 'ting', 'ja')[k]), x, v*1.1, la, .25), k == 0 and po(tambor(0), x, v*.7, 0, .3)))
    po(gong_(-12, 4.0), a + .02, .34, 0, .5); ha(lambda d: cuerdas_((-12, 0), d, 1.0, .2), a, h - .10, .14, 0, .4, .04)
    for k in range(8):
        TA(0, g[k], .26 + .03*k); TA(2, g[k], .20 + .02*k, .2*(-1)**k); d = (g[k + 1] if k < 7 else g[7] + .28) - g[k]; TA(3, g[k] + d*.5, .10 + .015*k, -.2*(-1)**k)
        if k < 7: po(chelo(CUENTA[k] + 12, .20), g[k], .26, -.1, .2); po(chelo(CUENTA[k], .20), g[k], .20, .1, .2); po(bronce(CUENTA[k] + 12, .22), g[k], .11 + .010*k, -.2, .3); ha(lambda q, k=k: voces_((CUENTA[k] + 12,), q, 1.0, 'o', .03), g[k], g[k] + d, .05 + .012*k, .2, .5, .06)
        else: po(hueco(), g[k], .74, .1, .5)
        if not tig: [po(corriente(CUENTA[min(6, k)] + (12, 24)[m % 2], .10, round(.3 + .07*k, 1)), g[k] + d*m/3, .085 + .008*k, .3*(-1)**m, .2) for m in range(3)]
    c0 = g[7] + .10; ha(lambda d: tiemblan((-12, 0, 11), d, .12, 1.0, 14), c0, h - .09, .21, 0, .4, .02); ha(lambda d: tiemblan((11, 23), d, .10, 1.0, 16), c0 + .1, h - .09, .13, .2, .5, .02); ha(lambda d: voces_((11, 17, 23), d, 1.0, 'a', .5), c0 + .1, h - .09, .15, .1, .5, .03); po(viene(.60), h - .68, .17, 0, .3); R = [c0]; q = .16
    while R[-1] + q < h - .14: R.append(R[-1] + q); q = max(.042, q*.86)
    [TA(1 if k % 2 == 0 else 2, x, .12 + .26*k/len(R), .2*(-1)**k) for k, x in enumerate(R)]
    # sale: la octava
    po(golpazo(3), h, 1.0, 0, .6); po(gong_(-12, 4.5), h, .34, 0, .6); po(plato(2.4), h, .16, .2, .4); ha(lambda d: voces_((0, 12, 19, 24), d, 1.0, 'a', .02), h, h + .92, .26, .1, .6, .1); ha(lambda d: bronce(0, d), h, h + .60, .21, -.25, .4, .05); ha(lambda d: bronce(7, d), h, h + .60, .17, .25, .4, .05); m = (b - h - .10)/18; X = [h + m*k for k in range(19)]          # sube con él: tres tambores por nota y un tono más arriba cada vez
    for k in range(18):
        if k >= 16: continue
        TA((0, 2, 1, 0, 2, 2, 0, 1, 2, 0, 2, 1, 0, 1, 1, 0)[k], X[k], (.40 if k % 3 == 0 else .24) + .006*k, .2*(-1)**k); nt_ = (0, 0, 12, 0, 3, 15, 5, 5, 17, 7, 7, 19, 8, 10, 11, 12)[k]; po(chelo(nt_, round(m*.95, 2)), X[k], .24 + .006*k, -.15, .12); po(chelo(nt_ + 12, round(m*.95, 2)), X[k], .16, .15, .12); tig or po(corriente(nt_ + 12, round(m*.95, 2), .9), X[k], .13, .3*(-1)**k, .2)
    for (k0, k1, q) in ((5, 8, (3, 10)), (8, 11, (5, 12)), (11, 12, (8, 15))): ha(lambda d, q=q: bronce(q[0] + 12, d), X[k0], X[k1], .17, -.25, .4, .05); ha(lambda d, q=q: bronce(q[1], d), X[k0], X[k1], .14, .25, .4, .05); ha(lambda d, q=q: voces_((q[0] + 12, q[1] + 12), d, 1.0, 'a', .04), X[k0], X[k1], .15, .1, .5, .06)
    r_ = t(4.86); po(golpazo(2), r_, .60, 0, .5); ha(lambda d: voces_((12, 15, 19, 24, 27), d, 1.0, 'a', .03), r_, b - .16, .25, .1, .6, .03); ha(lambda d: bronce(12, d), r_, b - .16, .19, -.2, .4, .03); ha(lambda d: bronce(8, d), r_, b - .16, .15, .2, .4, .03); ha(lambda d: tiemblan((12, 24), d, .5, 1.0, 16), r_ + .1, b - .12, .16, 0, .5, .02)
    # cae
    po(golpazo(3), b, 1.0, 0, .7); po(tambor(0), b + .012, .70, -.2, .5); po(tambor(0), b + .024, .60, .2, .5); po(gong_(-12, 5.0), b, .46, 0, .7); po(plato(2.8), b, .18, -.2, .5); ha(lambda d: voces_((0, 12, 16, 19, 24), d, 1.0, 'a', .02), b, b_, .25, .1, .7, .25); ha(lambda d: bronce(0, d), b, b_, .21, -.2, .5, .25); ha(lambda d: bronce(7, d), b, b_, .16, .2, .5, .25); [po(tambor(0), b + x, v, 0, .5) for x, v in ((.42, .34), (.84, .26))]

# ------------------------------------------------------------------------------ la mezcla
CRAC = {'Siete_punos': .30, 'Molino_de_fuego': .34, 'Cien_patadas': .30, 'Prueba_la_chispa': .30}
def _golpes(e, r):
    """Los golpes de una escena, para el chasquido, la música que se agacha y la medición: [(segundo, fuerza)]."""
    c = e['clip']; D = DC.DU
    if c == 'Desafio': return [(DC.T_FR, 1.4), (DC.T_CA, 2.0)]
    if c == 'Duelo_loop': return [(D[k], q) for k, q in dict(jab=.5, cruz=.7, baja=1.0, rodilla=1.1, punos=1.6, canillas=1.7).items()]
    if c == 'Los_dos': return [(DC.T_SE, 1.6)]
    if e.get('ulti'): H = (AT if e['q'] == 'tigre' else AP).GOLPES[c]; return [(x, .4) for x in H[:8]] + [(H[8], 2.2), (H[9], 2.4)]
    o = []
    for t, q, _, _, k in r.ev:
        if q in ('golpe', 'estalla', 'trueno', 'lanza') and e['t0'] - .02 <= t < e['t1'] - .05 and all(abs(t - x) > .07 for x, _ in o): o.append((t, k))
    return o
def _relojes(cual):
    GU = V.guion(); idx = V.VIDEOS[cual]; RO = [V.Rodaje(n) for n in idx]; d = [r.cuadros()/V.FPS for r in RO]; return GU, idx, RO, d, np.concatenate([[0], np.cumsum(d)]), [_reloj(r) for r in RO]
def pista(cual, partes=False):
    GU, idx, RO, d, t0, F = _relojes(cual); total = float(t0[-1]); S, M = Mezcla(total + .4, False), Mezcla(total + .4, False); pegan, calla = [], []; EV = {n: r.ev for n, r in zip(idx, RO)}
    for i, n in enumerate(idx):
        e = GU[n]; W_ = e['tomas'][0]['W'] or e['W']; dv = -1 if e['tomas'][-1]['q'][0][1][0] < 0 and not e.get('ulti') and e['q'] != 'duo' and W_[2] < 0 else 1
        def p(x, t, v=.5, lado=0.0, eco=.22, i=i, dv=dv):
            a = F[i](t)
            if -.30 < a < d[i] - .03 and v > 0:
                x = np.asarray(x, float)
                if a < 0: x = x[int(-a*SR):]; a = 0.0
                S.poner(corta(x[:int((d[i] - a + (1.6 if i == len(idx) - 1 else .50))*SR)], .06), float(t0[i]) + a, v, lado*dv, eco)
        efectos(p, i, e, RO[i])
        for j, (h, k) in enumerate(_golpes(e, RO[i])):          # el golpe en el parlante de un teléfono; la música se agacha un instante
            q = CRAC.get(e['clip'], min(.74, .30 + .22*k))
            if -.05 < F[i](h) < d[i]: pegan.append((float(t0[i]) + F[i](h), .24 if k < .6 else .50)); p(chasquido(j % 8), h, q, .10, .10)
            if k >= 2.0: calla.append((float(t0[i]) + F[i](h) - (.12 if e.get('ulti') else .09), float(t0[i]) + F[i](h) - .012, .02, .25))          # el silencio justo antes también pega
    s = lambda i, x=0.0: float(t0[i]) + min(d[i], max(0.0, F[i](x))); z = lambda i: float(t0[i + 1]); tocar(M, GU, idx, s, z, EV); ir = respuesta_sala(1.9, .50, 9); out = []
    for Z in (S, M): moj = np.array([signal.oaconvolve(Z.envio[c], ir[c])[:Z.n] for c in range(2)]); out.append(Z.seco + moj*.95)
    sfx, mus = tono(out[0], TONO_S), tono(out[1], TONO[1]); n = sfx.shape[1]; r = R_(5); am = np.array([paso_banda(r.standard_normal(n), 180, 1100) for _ in range(2)]); am *= .011/np.std(am); t = np.arange(n)/SR; e = paso_bajo(np.abs(sfx).max(0), 6); du = 1/(1 + np.clip(e, 0, 1)*1.5); g1, g2 = np.ones(n), np.ones(n)
    for a, b, q1, q2 in calla: k = np.clip((t - a)/.04, 0, 1)*np.clip((b - t)/.010, 0, 1); g1 *= 1 - k*(1 - q1); g2 *= 1 - k*(1 - q2)
    for h, q in pegan: du *= 1 - q*(t >= h + .004)*np.exp(-np.clip(t - h, 0, None)/.10)
    S_, M_ = sfx*NIVEL[0]*g2, mus*du*NIVEL[1]*g1; x = S_ + M_ + am*du; n = int(total*SR); x = x[:, :n]; t = t[:n]; x = x*np.minimum(1, (total - t)/.7).clip(0, 1)*np.minimum(1, t/.05)
    if partes: return S_[:, :n], M_[:, :n], x
    x = paso_alto(x, 30); k = int(.01*SR); m = n//k; L = np.sqrt((x[:, :m*k].reshape(2, m, k)**2).mean((0, 2))); L = np.convolve(np.pad(L**2, 70, mode='edge'), np.hanning(141)/np.hanning(141).sum(), 'valid')[:m]; q = np.clip((-15.5 - 10*np.log10(L + 1e-6))*.27, -4.0, 3.0); q = np.convolve(np.pad(q, 50, mode='edge'), np.hanning(101)/np.hanning(101).sum(), 'valid')[:m]          # la mano en la perilla: acerca lo muy fuerte y lo muy bajito, tan despacio que no se nota
    return dominar(x*10**(np.interp(np.arange(n), np.arange(m)*k + k/2, q)/20), -15.5, .84)
NIVEL = (.92, 1.16)          # efectos y música
TONO_S = ((30, -4), (80, -1.5), (200, -.5), (400, .8), (900, 1.0), (1800, .4), (3500, -1.5), (8000, -3.5), (16000, -4))          # el fuego y la corriente ya traen agudos: se les baja la punta para que no cansen
def limpias(idx):
    """Las escenas filmadas, sin los puntitos que deja la luz en los bordes que se mueven: c_NN.mp4. Solo rehace las que cambiaron."""
    import cv2; from tigre_video import sin_motas; o = []
    for n in idx:
        e, c = f'{V.OUT}/e_{n:02d}.mp4', f'{V.OUT}/c_{n:02d}.mp4'; assert os.path.exists(e), f'falta la escena {n}'; o.append(c)
        if os.path.exists(c) and os.path.getmtime(c) > os.path.getmtime(e): continue
        v = cv2.VideoCapture(e); p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{V.W}x{V.H}', '-r', str(V.FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '11', '-pix_fmt', 'yuv420p', c + '.tmp.mp4'], stdin=subprocess.PIPE)
        while True:
            ok, f = v.read()
            if not ok: break
            p.stdin.write(sin_motas(f).tobytes())
        p.stdin.close(); p.wait(); os.replace(c + '.tmp.mp4', c)
    return o
def junta(cual, salida, tasa=8.0):
    """Une las escenas con su sonido a -14 LUFS. tasa: millones de bits por segundo, en dos vueltas. Si solo cambió el sonido, el video no se vuelve a comprimir."""
    C_ = limpias(V.VIDEOS[cual]); O = V.OUT; l, mudo, so, w = f'{O}/{cual}.txt', f'{O}/{cual}_mudo.mp4', f'{O}/{cual}.m4a', f'{O}/{cual}.wav'; open(l, 'w').writelines(f"file '{c}'\n" for c in C_); x = pista(cual); guardar(x, w)
    def af(g, tasa_='256k', q=()): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', w, '-af', f'volume={g:.3f},aresample=192000,alimiter=limit=.67:level=0:attack=5:release=80,aresample=48000,lowpass=f=16500', '-c:a', 'aac', '-b:a', tasa_, *q, so], check=True); return sonoridad(so)
    ga = 10**((-14 - sonoridad(w)[0])/20); ga *= 10**((-14 - af(ga)[0])/20)
    for prueba in (('256k',), ('252k',), ('264k',), ('256k', ('-aac_coder', 'fast')), ('288k',)):
        lu, pi = af(ga, *prueba)
        if pi < -1.5: break
    print('sonido', lu, 'LUFS, pico', pi)
    if not os.path.exists(mudo) or os.path.getmtime(mudo) < max(os.path.getmtime(c) for c in C_):
        vi = ['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', l, '-map', '0:v', '-an', '-c:v', 'libx264', '-preset', 'medium', '-b:v', f'{tasa}M', '-maxrate', f'{2.2*tasa}M', '-bufsize', f'{3*tasa}M', '-pix_fmt', 'yuv420p', '-passlogfile', f'{O}/vueltas_{cual}']; subprocess.run([*vi, '-pass', '1', '-f', 'null', '-'], check=True); subprocess.run([*vi, '-pass', '2', mudo], check=True)
    tmp = salida.replace('.mp4', '.tmp.mp4'); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mudo, '-i', so, '-map', '0:v', '-map', '1:a', '-c', 'copy', '-movflags', '+faststart', tmp], check=True); os.replace(tmp, salida); print(salida, round(x.shape[1]/SR, 2), 's', round(os.path.getsize(salida)/1e6, 1), 'MB', 'sonoridad', sonoridad(salida))
def mide(cual, wav):
    """Cuánto sobresale cada golpe del promedio de su escena, entero y en el parlante de un teléfono (sobre 250 Hz). Menos de 1 dB no se nota."""
    from scipy.io import wavfile
    sr, x = wavfile.read(wav); x = x.T.astype(float)/32768.0; y = signal.sosfiltfilt(signal.butter(4, 250, 'high', fs=sr, output='sos'), x); GU, idx, RO, d, t0, F = _relojes(cual); db = lambda q, a, b: 20*math.log10(math.sqrt((q[:, max(0, int(a*sr)):int(b*sr)]**2).mean()) + 1e-9)
    for i, n in enumerate(idx):
        f = F[i]; H = [(h, k) for h, k in _golpes(GU[n], RO[i]) if -.05 < f(h) < d[i]]; mx = lambda q, h: max(db(q, t0[i] + f(h) + a, t0[i] + f(h) + a + .03) for a in (0, .02, .04, .06)) - db(q, t0[i], t0[i + 1]); print(f"{n:2d} {t0[i]:6.2f} s  {GU[n]['clip']:18s} {db(x, t0[i], t0[i + 1]):6.1f} dB  golpes:", ' '.join(f'{h:.2f}s {mx(x, h):+.0f}/{mx(y, h):+.0f}' for h, _ in H) or '-')
if __name__ == '__main__':
    if sys.argv[1] == 'mide': mide(sys.argv[2], sys.argv[3])
    elif sys.argv[1] == 'pista': guardar(pista(sys.argv[2]), os.path.abspath(sys.argv[3])); print(sonoridad(sys.argv[3]))
    elif sys.argv[1] == 'junta': junta(sys.argv[2], sys.argv[3])
