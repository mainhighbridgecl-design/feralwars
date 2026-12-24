"""Sonido de los videos del Halcón Piloto: aleteos y viento que salen de su propio vuelo, su grito, el zumbido de Hélice, el estampido de la barrera del sonido y una música propia de aviación.

Los aleteos y el viento se leen del modelo (tiempos.json, que arma piloto_video.py tiempos): cada vez que el ala empieza a bajar suena, y el viento sube con la velocidad.
Lo usa piloto_video.py junta. Escuchar uno solo: python3 herramientas/piloto_sonido.py Picada_supersonica salida.wav
"""
import math, os, subprocess, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); sys.path.insert(0, os.path.join(AQUI, 'audio'))
from sinte import *
from ardilla_sonido import *
from comando_sonido import une_, porrazo, trapo, caida, chilla, chilla_largo, pio, pio_orden, tela, papel, crac_, zarpa, redoble, corazon, campanita, alarma, corneta, llora_, cancion
from sapo_sonido import llanto

# ------------------------------------------------------------------------------ sus ruidos
def kak(n=3, f=1.0, cada=.115):
    """El grito del halcón: ¡kak, kak, kak!"""
    y = np.zeros(int((n*cada + .16)*SR)); r = np.random.default_rng(4)
    for k in range(n):
        g = f*(1 + .05*math.sin(k*2.1)); m, t = T(.10); fr = (1750*g + 650*g*np.exp(-((t - .030)/.022)**2)); ph = 2*np.pi*np.cumsum(fr)/SR; x = sum(np.sin(h*ph + h)*a for h, a in ((1, 1), (2, .8), (3, .45), (4, .2)))*(1 - .55*(.5 + .5*np.sin(2*np.pi*118*t))) + .30*paso_banda(r.standard_normal(m), 2000, 6500); x *= np.minimum(t/.006, 1)*np.minimum((.10 - t)/.03, 1); a = int(k*cada*SR); y[a:a + m] += x
    return pico(y)
def kiii(seg=.7, f0=3100, f1=2050):
    """El grito largo de la picada."""
    n, t = T(seg); f = barrido(seg, f0, f1, 1.3)*(1 + .012*np.sin(2*np.pi*31*t)); ph = 2*np.pi*np.cumsum(f)/SR; x = np.sin(ph) + .55*np.sin(2*ph + .4) + .30*np.sin(3*ph); x = x*(1 - .38*(.5 + .5*np.sin(2*np.pi*74*t))) + .22*paso_banda(ruido(n, 3), 2200, 7000); return pico(x*np.minimum(t/.03, 1)*np.minimum((seg - t)/.16, 1).clip(0, 1))
def tzk(): return pico(paso_banda(np.random.default_rng(2).standard_normal(int(.07*SR)), 1200, 5200)*np.linspace(1, .2, int(.07*SR)))
def radio(n=5, f=1.0, semilla=1):
    """Lo que dice por la máscara: palabras de radio que no se entienden."""
    r = np.random.default_rng(semilla); y = [tzk()*.7]
    for _ in range(n): s = r.uniform(.07, .13); y += [voz(r.uniform(170, 260)*f, r.uniform(140, 220)*f, s, str(r.choice(['ae', 'oa', 'ei', 'ua'])), ronco=.5), np.zeros(int(.022*SR))]
    x = np.concatenate(y + [tzk()*.8]); x = paso_banda(np.tanh(x*2.4), 480, 2900) + .025*paso_banda(ruido(len(x), 7), 900, 4000); return pico(x)
def mm(f=205, seg=.24, g=.86): return pico(voz(f, f*g, seg, 'uo', ronco=.35))
def ah(f=300, seg=.22, g=.75): return pico(voz(f, f*g, seg, 'aa', ronco=.35))
def ay(f=520, seg=.35): return pico(mix(voz(f*1.1, f*.62, seg, 'aa', ronco=.5), kak(1, .9)*.35))
def flap(v=1.0, grave=1.0):
    """Un aletazo: el aire que empuja y las plumas que rozan."""
    s = .20/grave**.3; n = int(s*SR); t = np.arange(n)/SR; e = np.minimum(t/.030, 1)*np.exp(-np.maximum(t - .03, 0)/(.050*s/.2)); x = paso_banda(ruido(n), 110*grave, 900*grave)*1.3 + .35*paso_banda(ruido(n), 1500, 5200)*np.exp(-t/.05); return pico(x*e)*v
def helice(seg=.8, f=1.0, sube=0.0):
    """Hélice, la libélula que se cree helicóptero: zumba y hace tac-tac-tac."""
    n, t = T(seg); g = 233*f*(1 + sube*t/seg)*(1 + .03*np.sin(2*np.pi*3.1*t)); ph = 2*np.pi*np.cumsum(g)/SR; x = sum(np.sin(k*ph)/k**.75 for k in range(1, 9))*(.55 + .45*np.sign(np.sin(2*np.pi*23*t))*np.minimum(1, t/.08)); x = paso_banda(x, 260, 4200); return pico(x*np.minimum(t/.05, 1)*np.minimum((seg - t)/.08, 1).clip(0, 1))
def estampido(v=1.0):
    """La barrera del sonido: doble golpe, trueno y la cola que se va."""
    n, t = T(2.4); r = np.random.default_rng(6); a = pum(92, 26, .9, 900); b = np.concatenate([np.zeros(int(.055*SR)), pum(120, 30, .8, 1200)*.85]); tr = paso_bajo(r.standard_normal(n), 420)*np.exp(-t/.55)*2.4; ag = paso_banda(r.standard_normal(n), 1200, 7000)*np.exp(-t/.09)*.9; co = paso_banda(r.standard_normal(n), 160, 900)*np.exp(-t/.9)*.7*np.minimum(t/.05, 1); return pico(np.tanh(mix(a*1.4, b*1.3, tr, ag, co)*1.6))*v
def cohete(seg=.7): n, t = T(seg); return pico(np.tanh((paso_banda(ruido(n, 5), 120, 2600) + .6*paso_bajo(ruido(n, 6), 300)*2)*1.5)*np.minimum(t/.015, 1)*np.exp(-t/(seg*.45)))
def paracaidas(): return pico(mix(fuu(.26, 300, 1500, .75), np.concatenate([np.zeros(int(.16*SR)), pum(150, 60, .26, 1400)*1.0]), np.concatenate([np.zeros(int(.15*SR)), tela(.24)*.9])))
def silba_cae(seg=.5): return tobogan(2300, 620, seg, .01)
def plumazo(): return pico(mix(fuu(.13, 1200, 6200, .35)*.8, tobogan(1900, 900, .11, .0)*.28))
def clava(): return pico(mix(madera(520, .10)*.9, golpe_seco(260, 110, .07, .6, 3200)*.7))
def garra(k=0): return pico(mix(zarpa()*.9, ras(.12, 3600 + 300*k)*.5))
def pata_(k=0): return pico(mix(paso_(k, 240), ras(.05, 4200)*.35, madera(1500, .03)*.2))          # las uñas en la pista
def visera(): return pico(mix(ras(.10, 2600)*.5, np.concatenate([np.zeros(int(.09*SR)), madera(1350, .05)*.9, ]), np.concatenate([np.zeros(int(.10*SR)), tin(3000, .16)*.25])))
def bip(f=1568, seg=.07): n, t = T(seg); return pico(np.sign(np.sin(2*np.pi*f*t))*np.minimum(t/.004, 1)*np.minimum((seg - t)/.02, 1).clip(0, 1))*.8
def suspiro(seg=.55): return paso_bajo(pico(soplido(seg, 900, 320, .5, .25)), 1500)

def vuelo_de(q, reloj, dur, clip):
    """Viento según la velocidad y un aletazo en cada golpe de ala, en el tiempo del video."""
    va = np.array([v[:10] for v in q['va']], float); n = len(va); c = va[:, 2]; al = np.minimum(va[:, 5, 1], va[:, 6, 1]) - va[:, 0, 1]; sp = np.linalg.norm(np.gradient(c, axis=0)*30, axis=1); y = np.zeros(int(dur*SR) + 1); tv = np.arange(0, dur, 1/60); tc = np.array([reloj(t) for t in tv]); bucle = clip.endswith('_loop'); D = q['dura']; tc = tc % D if bucle else np.minimum(tc, D)
    aire_ = {'Planeo_loop': 7.0, 'Picada_loop': 9.0, 'Aleteo_loop': 6.0, 'Correr_loop': 2.0}.get(clip); s = np.interp(tc*30, np.arange(n), sp) if aire_ is None else np.full(len(tc), aire_); g = np.clip((s - 1.6)/8.5, 0, 1.15); k = np.hanning(9); g = np.convolve(np.pad(g, 4, mode='edge'), k/k.sum(), 'valid'); t = np.arange(len(y))/SR; G = np.interp(t, tv, g); r = ruido(len(y), 11); y += paso_banda(r, 180, 900)*G**1.1*.55 + paso_banda(r, 900, 3200)*G**1.8*.55 + paso_banda(ruido(len(y), 12), 3000, 8000)*G**2.6*.28
    L = []; z = al - np.convolve(np.pad(al, 6, mode='edge'), np.ones(13)/13, 'valid')          # aletazos: cuando la muñeca llega arriba y empieza a bajar
    for i in range(2, n - 2):
        if al[i] >= al[i - 1] and al[i] > al[i + 1] and al[i] - al[i:i + 6].min() > .16 and c[i, 1] > .3: L.append((i/30, min(1.0, (al[i] - al[i:i + 6].min())/.55)))
    return y*.8, L
# ------------------------------------------------------------------------------ qué suena en cada escena
FUERTE = dict(Picada_supersonica=(0,), Pasada_rasante=(0,), Garras=(5,), Picoteo=(7,), Tonel_y_aletazo=(1,), Rizo_y_patada=(0,), Agarra_y_suelta=(1,), Frenada=(0,), Aletazos=(3,), Tirabuzon=(0,), Cabezazo_de_casco=(0,), Cortina_de_humo=(2,), Desde_el_sol=(0,), Eyeccion=(1,), Pluma_teledirigida=(2,), Vendaval=(), Rafaga_de_plumas=(), Barrera_del_sonido=(3,))
CAIDA = dict(Picada_supersonica=(1,), Pasada_rasante=(1,), Garras=(6,), Picoteo=(8,), Tonel_y_aletazo=(2,), Rizo_y_patada=(1,), Agarra_y_suelta=(2,), Frenada=(1,), Vendaval=(5,), Aletazos=(4,), Tirabuzon=(2,), Cabezazo_de_casco=(1,), Cortina_de_humo=(3,))
def efectos(p, clip, T_):
    """p(sonido, segundo del clip, volumen, lado, eco)."""
    q = T_[clip]; I = T_['_pega'].get(clip, [])
    if clip in FUERTE:
        for i, a in enumerate(I):
            lado = .12*(-1)**i
            if i in CAIDA.get(clip, ()): p(caida(), a, .72, .2); p(chilla(i, .18), a + .04, .20, .25); continue
            if i in FUERTE[clip]: p(fuu(.26, 500, 3600, .7), a - .19, .50, -lado); p(porrazo(1.0), a, 1.0, lado); p(pum(88, 34, .5, 500), a, .55); p(chilla(i), a + .03, .28, .25); p(platillo_abierto(.5), a, .16, .2, .3)
        for t, x, y, z, s in q['suelo'][-1:]: p(pata_(), t, .34); p(tela(.12), t + .02, .16)
    if clip == 'Idle_loop': p(mm(190, .26), .55, .20); p(helice(.42), 2.15, .10, .2); p(tela(.18), 4.35, .10)
    elif clip == 'Te_vio': p(alarma(), .42, .34, 0, .3); p(helice(.5, 1.15, .2), .46, .14, .2); p(mm(230, .16, 1.2), .66, .24); p(visera(), .92, .60); p(bip(), 1.04, .14, 0, .2); p(bip(2093), 1.13, .14, 0, .2); p(flap(1, .8), 1.24, .6); p(kiii(.62, 2900, 2300), 1.36, .36, 0, .35); p(pum(90, 40, .3, 500), 1.36, .4)
    elif clip == 'Picada_supersonica': p(radio(4), .10, .22); p(kiii(.75), 1.98, .34, 0, .4); p(tobogan(520, 2100, .85, .006), 2.02, .10, 0, .2); p(estampido(.7), 2.62, .42, 0, .3); p(crepitar(.4, 420, .8), I[0], .24)
    elif clip == 'Rafaga_de_plumas': [(p(plumazo(), a - .16, .48, -.15), p(clava(), a, .46, .3), p(chilla(k, .08), a + .02, .10, .3) if k % 3 == 0 else None) for k, a in enumerate(I)]; [p(flap(1, 1.3), a, .5) for a in (I[0] - .22, I[3] - .22, I[6] - .24)]; p(kak(2), I[6] - .42, .36); p(porrazo(.8), I[8], .75, .2); p(chilla_largo(.4), I[8] + .02, .22, .3); p(caida(), I[8] + .62, .60, .3); p(suspiro(.3), 2.95, .22)
    elif clip == 'Garras': [(p(garra(k), a - .03, .55, .1*(-1)**k), p(porrazo(.5), a, .42), p(chilla(k, .08), a + .02, .12, .25)) for k, a in enumerate(I[:5])]; p(kak(5, 1.0, .14), .50, .30, 0, .2); p(kiii(.35, 2600, 2200), I[5] - .30, .36)
    elif clip == 'Pasada_rasante': p(radio(3, 1.1, 5), .08, .20); p(fuu(1.0, 200, 1700, .85), 1.35, .44, -.3); p(fuu(.7, 1800, 260, .15), I[0] + .02, .44, .4); p(chilla_largo(.7), I[0] + .06, .24, .3)
    elif clip == 'Pluma_teledirigida': [p(bip(1318), .40 + .22*k, .14, 0, .2) for k in range(4)]; p(bip(2093, .30), 1.32, .16, 0, .2); p(plumazo(), 1.70, .60); p(tobogan(700, 1300, .85, .05, 9), 1.76, .11, .2, .2); p(ah(330, .2, 1.3), I[0], .10, .3); p(fuu(.3, 700, 3800, .5), I[0] - .12, .34, .4); p(tobogan(1300, 800, .5, .05, 9), I[0] + .05, .10, .4, .2); [p(clava(), a, .42, .3) for a in I[1:2]]; p(chilla(2, .2), I[1] + .02, .2, .3); p(kak(2, .9), I[2] + .7, .28)
    elif clip == 'Picoteo': p(pata_(), I[0] - .22, .4, .1); [(p(madera(880 + 40*(k % 2), .07), a, .60, .1), p(chilla(k, .07), a + .02, .10, .2)) for k, a in enumerate(I[:6])]; p(crac_(), I[6], .7, .1); p(chilla(3, .25), I[6] + .03, .22, .2); p(metalico(1300, .5, (1, 1.5, 2.6), 7), I[7] + .30, .12, .4, .3)
    elif clip == 'Tonel_y_aletazo': p(fuu(.5, 300, 2400, .6), .72, .44, -.2); p(tobogan(500, 1000, .45, .0), .72, .08); p(ah(260, .14), I[1] - .06, .30)
    elif clip == 'Rizo_y_patada': p(fuu(.55, 260, 2600, .65), .32, .46); p(kak(1, 1.1), I[0] - .06, .44)
    elif clip == 'Agarra_y_suelta': p(tela(.2), I[0], .5); p(garra(), I[0] - .02, .4); p(chilla(1, .2), I[0] + .06, .26, .2); [p(chilla(k, .09), 1.45 + .42*k, .12, .2) for k in range(4)]; p(mm(180, .3, 1.15), 2.55, .30); p(silba_cae(.45), I[1] + .25, .16, 0, .3); p(chilla_largo(.6), I[1] + .10, .24, .1); p(kak(2, .95), I[1] + .55, .26)
    elif clip == 'Frenada': p(fuu(.45, 1500, 260, .3), 1.28, .56); p(flap(1, .7), 1.42, .8); p(kiii(.3, 2500, 2100), I[0] - .24, .4)
    elif clip == 'Vendaval': [(p(flap(1, .62), a - .02, .85, -.1), p(fuu(.42, 200, 1500 + 200*k, .35), a, .46, .2)) for k, a in enumerate(I[:5])]; p(paso_banda(ruido(int(2.0*SR), 21), 260, 1500)*np.hanning(int(2.0*SR)), I[0], .30, .2, .2); p(chilla_largo(1.0), I[2], .15, .4); p(kiii(.4, 2700, 2300), I[4] - .30, .4); p(chilla_largo(.6), I[4] + .05, .22, .4)
    elif clip == 'Aletazos': [(p(fuu(.17, 500, 2900, .7), a - .11, .44, .2*(-1)**k), p(cachetada(), a, .55, .2*(-1)**k), p(porrazo(.6), a, .5), p(chilla(k, .10), a + .02, .16, .25)) for k, a in enumerate(I[:3])]; p(kak(1), I[0] - .04, .3); p(kak(1, 1.08), I[1] - .04, .3)
    elif clip == 'Tirabuzon': p(tobogan(420, 1500, .75, .10, 13), .76, .11); [p(fuu(.12, 700, 3000, .5), .80 + .12*k, .30, .5*(-1)**k) for k in range(6)]; [p(ras(.09, 2400 + 200*k), I[0] + .07*k, .32) for k in range(6)]; p(chilla_largo(.5), I[0] + .05, .24, .1); p(porrazo(.7), I[1], .6)
    elif clip == 'Cabezazo_de_casco': p(ras(.18, 1400), .50, .24); p(mm(170, .3, 1.2), .55, .34); p(coco(), I[0], .8); p(metalico(700, .6, (1, 1.5, 2.3, 3.1), 6), I[0], .20, 0, .3); p(helice(.3, 1.3), I[0] + .10, .12, .2)
    elif clip == 'Cortina_de_humo': [p(madera(700, .05), .50 + .05*k, .30) for k in range(3)]; p(pop(300, .10), I[0] + .08, .5); p(paso_banda(ruido(int(1.4*SR), 9), 500, 4200)*np.exp(-np.arange(int(1.4*SR))/SR/.5), I[0] + .06, .42); [p(pico(voz(240, 170, .11, 'eo', ronco=.9)), a, .20, .2) for a in (1.30, 1.62)]; [p(pizz(frec(nota(n)), .16, .8), a, .28, -.1) for n, a in (('E4', 2.0), ('G4', 2.3), ('F#4', 2.6))]; p(clava(), 2.76, .3, .1); p(clava(), 2.88, .3, .1); p(kiii(.45, 3000, 2400), I[1], .36, 0, .3); p(chilla(2, .2), I[1] + .08, .26)
    elif clip == 'Desde_el_sol': p(radio(3, 1.0, 9), .1, .20); p(campanita('E6'), 1.45, .14, 0, .5); [p(cuerdas(frec(nota(n)), 1.1, .8), 1.45, .10, 0, .4) for n in ('E5', 'G#5', 'B5')]; p(mm(240, .24, 1.25), 1.70, .12, .3); p(kiii(.7, 3200, 2200), 2.02, .38, 0, .4); p(crepitar(.4, 420, .8), I[0], .26); p(mm(170, .3), 3.75, .24)
    elif clip == 'Eyeccion': p(chilla(0, .12), .30, .16, .2); p(ah(330, .2, 1.4), .70, .26); p(bip(1760, .16), I[0] - .22, .2); p(pum(120, 40, .4, 1500), I[0], .9); p(cohete(.9), I[0], .75); p(tobogan(300, 1500, .6, .0), I[0] + .02, .12, 0, .2); p(paracaidas(), I[0] + .72, .62); [p(pizz(frec(nota(n)), .2, .7), 2.05 + .32*k, .24, .1, .3) for k, n in enumerate(('E5', 'C5', 'D5', 'B4', 'C5'))]; p(chilla(1, .2), 3.0, .10, .3); p(silba_cae(.42), I[1] - .44, .20, 0, .2); p(tela(.4), I[1] + .35, .3); p(suspiro(.4), 5.2, .2)
    elif clip == 'Barrera_del_sonido': p(radio(4, 1.0, 12), .10, .24); [(p(fuu(.22, 500, 3400, .7), a - .16, .5, .3*(-1)**k), p(porrazo(.75), a, .72, .1*(-1)**k), p(garra(k), a, .3), p(chilla(k), a + .03, .22, .2)) for k, a in enumerate(I[:3])]; p(kak(2), I[0] - .1, .3); p(tobogan(180, 900, 1.1, .01), 4.85, .10); p(platillo_inverso(.9, .8), I[3] - .92, .50); p(kiii(.8, 3300, 2300), I[3] - .95, .42, 0, .4); p(estampido(1.0), I[3], 1.25, 0, .4); p(crash(.7), I[3], .26, 0, .4); p(crepitar(1.0, 260, .7), I[3] + .1, .30); p(caida(), I[3] + .62, .5, .3); p(suspiro(.3), 7.6, .22); p(tela(.12), 7.95, .16); p(campanita('B6'), 8.02, .14, 0, .4)
    elif clip == 'Saludo': p(pata_(), .30, .3); p(pata_(1), .42, .6); p(tela(.2), .82, .26); p(corneta([('E5', 0, .9), ('B4', 1, .4), ('E5', 1.5, .4), ('G#5', 2, .9), ('B5', 3, 3.2)], .13), .90, .34, 0, .35); p(helice(.4, 1.2), .98, .10, .2); p(campanita('E6'), 1.76, .16, 0, .4); p(mm(200, .16), 1.80, .18)
    elif clip == 'Lentes_de_aviador': p(tela(.12), .30, .20); p(visera(), .84, .20); p(fuu(.16, 700, 2800), 1.20, .24); p(clava(), 1.36, .34); p(campanita('B6'), 1.42, .24, 0, .5); p(mm(170, .34, .8), 1.62, .30); p(campanita('G#6'), 2.72, .16, 0, .5); p(tobogan(900, 420, .16, .0), 3.36, .22); p(ah(380, .10, 1.3), 3.50, .22); p(clava(), 4.44, .34); p(campanita('B6'), 4.48, .18, 0, .5); p(tela(.12), 5.4, .16)
    elif clip == 'Se_le_cayo_una_pluma': p(tela(.12), .60, .16); p(mm(210, .22), .30, .18); p(cancion([('B6', 0, 1), ('A6', 1, 1), ('F#6', 2, 1), ('D#6', 3, 1.4)], .42, lambda f, d, v: marimba(f, d, v)), .75, .16, 0, .4); p(mm(250, .16, 1.3), 1.46, .2); p(alarma(), 2.44, .3, 0, .3); p(kiii(.5, 3300, 2600), 2.46, .28, 0, .4); p(pata_(), 3.30, .4); p(llora_(1.3), 3.62, .60, 0, .25); p(kiii(.55, 2700, 1700)*.8, 4.50, .20, 0, .4); [p(aspira(.14, 380, 520), a, .2) for a in (4.95, 5.30)]; p(helice(.9, 1.05), 3.75, .08, -.3); p(papel(.1), 5.60, .16); p(mm(220, .2, 1.2), 6.20, .22); p(clava(), 6.70, .5, .1); p(flap(1, 1.1), 7.18, .5); p(campanita('B6'), 7.4, .2, 0, .4); p(campanita('E7'), 7.6, .16, 0, .4); p(mm(180, .3), 7.55, .28)
    elif clip == 'Avioncito': [p(tela(.05), a, .10) for a in (.42, .78)]; p(papel(.24), 1.48, .34); p(aspira(.3, 360, 520), 1.95, .22); p(helice(.3), 3.1, .10, .2); p(fuu(.3, 500, 2400, .5), 2.96, .42); p(ah(420, .3, 1.35), 3.40, .26); [p(fuu(.34, 600, 1900, .5), a, .20, l) for a, l in ((3.65, .5), (4.25, .2), (4.75, -.3), (5.2, -.5))]; p(clava(), 5.62, .6); p(boing(420, 260, .2), 5.64, .2); [p(ah(300 + 25*(k % 2), .09), 6.36 + .17*k, .28) for k in range(4)]; p(corazon(), 6.5, .2, 0, .4); p(papel(.18), 7.38, .24); p(suspiro(.7), 7.70, .22); p(papel(.14), 8.32, .18); p(mm(240, .10, 1.2), 8.46, .22); p(tela(.08), 8.66, .12)
    elif clip == 'Leccion_de_vuelo':
        [p(flap(1, .9), a, .46) for a in (.92, 1.44)]; [p(flap(.8, 2.4), .98 + .11*k, .10, -.2) for k in range(15)]; p(mm(200, .22), 2.10, .24); p(pio(1, 1.1), 2.35, .2, -.2); p(boing(300, 720, .14), 2.92, .22, -.2); p(pio(3, 1.2, .08), 2.96, .24, -.2); p(caida()*.8, 3.32, .42, -.1); p(ay(360, .2)*.6, 3.40, .2); p(pio(1, .72), 4.0, .22, -.2); p(suspiro(.3), 4.15, .18); p(pio(1, .8), 4.5, .18, -.2); [p(tela(.06), a, .14, -.1) for a in (4.76, 4.92, 5.06)]; p(mm(190, .3, 1.15), 5.15, .24); p(pio_orden(), 5.42, .2, -.2)
        [p(flap(1, .75), 5.62 + .28*k, .60) for k in range(6)]; [p(flap(.8, 2.4), 5.72 + .10*k, .11, -.1) for k in range(23)]; p(pio(6, 1.25, .11), 6.10, .24, -.1, .2); p(ah(330, .25, 1.4), 6.30, .26); p(tobogan(500, 1500, .8, .03), 7.0, .08); p(pio(4, 1.4, .1), 7.40, .22, 0, .2); p(clava(), 8.10, .4); p(kak(3), 8.45, .32); p(corazon(), 8.55, .3, 0, .4); p(pio_orden(), 8.80, .28, .1, .2); p(helice(1.6, 1.1), 7.7, .07, .2)
    elif clip == 'Se_peina': [p(tela(.05), a, .10) for a in (.36, .58)]; p(visera(), .95, .3); p(pop(300, .1), 1.28, .5); p(boing(300, 900, .3), 1.40, .24); p(clava(), 1.70, .36); p(mm(200, .4, .85), 2.25, .30); p(campanita('G#6'), 2.40, .16, 0, .4); [p(ras(.14, 2600 + 200*k), a, .34) for k, a in enumerate((3.30, 3.62, 3.88))]; p(mm(180, .3), 4.40, .30); p(campanita('B6'), 4.72, .22, 0, .4); p(boing(240, 1100, .28), 5.20, .42); p(ah(420, .16, 1.3), 5.26, .26); p(suspiro(.6), 6.05, .30); p(clava(), 6.75, .2); p(pop(220, .12), 7.30, .6); p(helice(.5, 1.2), 5.25, .10, .3); p(helice(.6), 7.0, .08, .2); p(mm(190, .2), 7.75, .22); p(visera(), 7.94, .24)
    elif clip == 'Plan_de_vuelo': p(papel(.3), .42, .4); p(tela(.1), .60, .2); p(helice(.9, 1.1), .95, .10, -.2); p(radio(6, 1.0, 3), 1.35, .26); [p(pata_(k), a, .28) for k, a in enumerate((1.40, 1.80, 2.06, 2.36))]; [p(clava(), a, .44) for a in (2.50, 2.78)]; p(radio(3, 1.1, 8), 2.85, .24); [p(helice(.16, 1.3 + .1*(k % 2)), 3.50 + .17*k, .16, .1) for k in range(4)]; p(helice(.4, 1.0, .4), 4.45, .14); p(mm(240, .22, 1.35), 4.70, .3); p(alarma()*.7, 5.30, .22, 0, .3); [p(tela(.05), a, .14) for a in (5.96, 6.26)]; p(papel(.45), 6.72, .40); p(pata_(), 7.36, .3); p(radio(2, .9, 6), 7.50, .24); p(helice(.5, 1.25), 7.62, .10, -.2); p(papel(.25), 8.52, .34)
    elif clip == 'Caminar_loop':
        for k in range(4): p(pata_(k % 2), .04 + .465*k, .50, .12*(-1)**k); p(pizz(frec(nota('E3' if k % 2 else 'B3')), .2, .8), .04 + .465*k, .2)
    elif clip == 'Correr_loop': [p(pata_(k % 2), .02 + .235*k, .46, .1*(-1)**k) for k in range(6)]; [p(flap(.9, 1.4), .10 + .47*k, .34) for k in range(3)]
    elif clip == 'Planeo_loop': p(kiii(.7, 2500, 2050), 1.1, .30, 0, .5); p(helice(1.0, 1.0), 2.3, .05, .2)
    elif clip == 'Golpe_fuerte': p(porrazo(1.0), .04, .9); p(ay(480, .3), .07, .5); p(fuu(.4, 500, 1500), .10, .3); p(helice(1.1, 1.3, .2), .2, .10, .3); p(kak(2, .92), 1.05, .3); p(pata_(), 1.36, .5); p(pum(110, 45, .2, 700), 1.36, .3); p(suspiro(.3), 1.75, .2)
    elif clip == 'Aturdido_loop': [p(pajaro(k % 3), .06 + .20*k, .10, .6*math.sin(2*np.pi*.6*(.06 + .2*k)), .3) for k in range(9)]; p(tobogan(420, 520, 1.7, .13, 1.1), .02, .08); p(mm(260, .4, .8), .6, .2)
    elif clip == 'Duerme_loop': [p(ronquido()*.8, a, .15) for a in (.35, 2.5)]; p(paso_bajo(helice(.5, .6), 900), 1.5, .05, .2); p(mm(200, .16), 3.62, .18)
    elif clip == 'Victoria': p(kak(3, 1.05), .16, .34); p(fuu(.8, 400, 2000, .5), 1.4, .22, -.4); p(tobogan(500, 1300, 1.2, .0), 1.46, .06, -.3); p(tobogan(1300, 500, 1.2, .0), 2.8, .06, .3); p(helice(1.6, 1.1), 2.0, .05); p(pata_(), 4.86, .5); p(corazon(), 5.0, .3, 0, .5); p(flap(1, .9), 5.44, .5); p(campanita('E7'), 5.66, .22, 0, .5); p(campanita('B6'), 5.80, .18, 0, .5); p(mm(190, .3), 5.95, .28)
    elif clip == 'Muerte': p(porrazo(.9), .05, .8); p(ay(420, .35), .08, .4); [p(pata_(k), a, .3) for k, a in enumerate((.80, 1.28, 1.72))]; p(ah(300, .5, .7), 1.95, .30); p(kiii(.6, 2300, 1500), 2.32, .20, 0, .4); p(aspira(.2, 330, 260), 2.95, .2); p(fuu(.3, 700, 300), 3.10, .26); p(caida(), 3.40, .9); p(pum(85, 34, .5, 500), 3.40, .6); p(mm(260, .10, 1.4), 4.05, .26); p(clava(), 4.32, .3); p(paracaidas(), 4.40, .7); p(mm(220, .16, 1.3), 5.05, .24); p(fuu(.4, 900, 300), 5.05, .3); p(paso_bajo(trapo(), 900), 5.42, .8); p(tela(.5), 5.44, .3); p(helice(.7, 1.0, -.3), 5.6, .10, -.2); p(tela(.12), 6.75, .2); p(campanita('B6'), 7.32, .16, 0, .5); p(paso_bajo(trapo(), 700), 7.92, .36)

# ------------------------------------------------------------------------------ música: mi mayor, de película de aviones
AC = {'E': (4, 8, 11), 'B': (11, 3, 6), 'C#m': (1, 4, 8), 'A': (9, 1, 4), 'F#m': (6, 9, 1), 'G#m': (8, 11, 3), 'C': (0, 4, 7), 'D': (2, 6, 9), 'Em': (4, 7, 11)}
PROG = ['E', 'A', 'C#m', 'B', 'E', 'A', 'F#m', 'B']; PROG_P = ['Em', 'C', 'D', 'Em', 'Em', 'C', 'D', 'B']; BAJ = {'E': 28, 'A': 33, 'C#m': 25, 'B': 35, 'F#m': 30, 'G#m': 32, 'C': 36, 'D': 38, 'Em': 28}
TEMA = [[('E5', 0, 1.4), ('B4', 1.5, .45), ('E5', 2, .9), ('G#5', 3, .9)], [('A5', 0, 1.9), ('G#5', 2, .45), ('F#5', 2.5, .45), ('E5', 3, .9)], [('G#5', 0, 1.4), ('F#5', 1.5, .45), ('E5', 2, .9), ('C#5', 3, .9)], [('F#5', 0, 2.8), ('B4', 3, .45), ('D#5', 3.5, .45)], [('E5', 0, 1.4), ('B4', 1.5, .45), ('E5', 2, .9), ('G#5', 3, .9)], [('C#6', 0, 1.9), ('B5', 2, .9), ('A5', 3, .9)], [('A5', 0, .9), ('G#5', 1, .9), ('F#5', 2, .9), ('E5', 3, .9)], [('D#5', 0, .9), ('F#5', 1, .9), ('B5', 2, 1.8)]]
TEMA_P = [[('E5', 0, .9), ('G5', 1, .45), ('F#5', 1.5, .45), ('E5', 2, .9), ('B5', 3, .9)], [('C6', 0, 1.4), ('B5', 1.5, .45), ('A5', 2, .9), ('G5', 3, .9)], [('F#5', 0, .9), ('A5', 1, .45), ('G5', 1.5, .45), ('F#5', 2, .9), ('D5', 3, .9)], [('E5', 0, 2.7), ('B4', 3, .45), ('D5', 3.5, .45)], [('E5', 0, .9), ('B5', 1, .9), ('E6', 2, 1.8)], [('D6', 0, .9), ('C6', 1, .9), ('B5', 2, .9), ('G5', 3, .9)], [('A5', 0, .9), ('B5', 1, .45), ('A5', 1.5, .45), ('F#5', 2, .9), ('D5', 3, .9)], [('D#5', 0, 1.4), ('F#5', 1.5, .45), ('B5', 2, 1.8)]]
GALAN = [[(0, 'E3'), (.75, 'G3'), (1.5, 'A3'), (2.5, 'A#3'), (3, 'B3')], [(0, 'B3'), (.75, 'A3'), (1.5, 'G3'), (2.5, 'E3'), (3.25, 'D3')]]
PATO = [[('E4', 0), ('B3', 1), ('G#4', 2), ('B3', 3)], [('A4', 0), ('E4', 1), ('C#5', 2), ('B4', 3)], [('G#4', 0), ('F#4', .5), ('E4', 1), ('C#4', 2), ('D4', 3)], [('D#4', 0), ('F#4', 1), ('B4', 2)]]
CAJITA = [('B5', 0, .9), ('E6', 1, .9), ('G#6', 2, .9), ('F#6', 0, .9), ('E6', 1, .45), ('C#6', 1.5, .45), ('B5', 2, .9), ('C#6', 0, .9), ('E6', 1, .9), ('A5', 2, .9), ('B5', 0, 2.6)]
def _voc(n, desde, k=3):
    P_, m, o = AC[n], desde, []
    while len(o) < k:
        if m % 12 in P_: o.append(m)
        m += 1
    return o
def musica(Z, t0, t1, tipo, vol):
    """tipo: vuelo, pelea, marcha, galan, pato, cajita, sigilo, drama o epica."""
    P_ = dict(vuelo=.42, pelea=.38, marcha=.46, galan=.50, pato=.44, cajita=.52, sigilo=.42, drama=.62, epica=.44)[tipo]; comp = 3 if tipo == 'cajita' else 4; k = 0; men = tipo in ('pelea', 'sigilo', 'drama')
    while t0 + k*comp*P_ < t1 - .05:
        b = t0 + k*comp*P_; c = k % 8; ac = (PROG_P if men else PROG)[c]; A = _voc(ac, 55); B_ = BAJ[ac]
        def n(inst, m, a, d, v, lado=0.0, eco=.2, **q):
            if b + a*P_ < t1 - .02: Z.poner(inst(frec(m), min(d*P_, t1 - b - a*P_ + .05), .8, **q), b + a*P_, v*vol, lado, eco)
        def g(x, a, v, lado=0.0, eco=.12):
            if b + a*P_ < t1 - .02: Z.poner(x, b + a*P_, v*vol, lado, eco)
        if tipo in ('vuelo', 'pelea', 'epica'):
            for a in ((0, 1.5, 2, 3.5) if tipo != 'epica' else (0, 2)): g(bombo(.9), a, .50)
            for a in (1, 3): g(caja(.9), a, .46, .1, .2)
            for a in (1.75, 2.75, 3.5, 3.75): g(caja(.5), a, .16, .1, .15)
            for a in np.arange(0, 4, .25): n(cuerdas, A[int(a*4) % 3] + 12, float(a), .24, .16 + .06*(a % 1 == 0), .3, .2, corto=True)          # el galope de las cuerdas
            for a in np.arange(0, 4, .5): n(bajo, B_ + 12*(a % 1 > 0), float(a), .46, .56, 0, .04); g(platillo_cerrado(.6), float(a), .18, .3)
            for m in A: n(colchon, m, 0, 4, .30, 0, .3)
            if c in (0, 4): g(crash(.6), 0, .28, .2, .3)
            if c % 4 == 3: [g(timbal(140 - 14*q, .9), 3 + .25*q, .42, -.3 + .2*q) for q in range(4)]
            for q, a, d in (TEMA_P if men else TEMA)[c]: m = nota(q); n(metal, m, a, d*1.02, .44, -.12, .3); n(metal, m - 12, a, d, .28, .15, .25); n(cuerdas, m + 12*(k >= 8), a, d, .30, .25, .35)
        elif tipo == 'marcha':
            for a, v in ((0, 1), (1, .7), (1.5, .35), (1.75, .35), (2, .9), (3, .7), (3.25, .35), (3.5, .35), (3.75, .4)): g(caja(.7), a, .22*v, .1, .15)
            for a in (0, 2): g(bombo(.7), a, .34); n(bajo, B_ + 12, a, .8, .42, 0, .05)
            for a in (1, 3): [n(pizz, m, a, .4, .22, .2, .15) for m in A]
            for q, a, d in TEMA[c]: n(flauta, nota(q) + 12, a, d*.85, .20, -.2, .3); n(metal, nota(q), a, d*.8, .20, .1, .25)
        elif tipo == 'galan':
            for a, q in GALAN[k % 2]: n(punteo, nota(q), a, .6, .62, -.1, .3); n(bajo, nota(q), a, .5, .5, 0, .05)
            for a in (1, 3): g(caja(.6), a, .30, .1, .3); g(aplauso(.5), a, .16, -.1, .3)
            for a in np.arange(0, 4, .5): g(platillo_cerrado(.6), float(a) + (.08 if a % 1 else 0), .22, .3)
            for a in (0, 2.5): g(bombo(.8), a, .42)
            if k % 2: [n(metal, m + 12, 3.5, .4, .15, .2, .3) for m in _voc('Em', 55)]
        elif tipo == 'pato':
            for a in (0, 2): n(bajo, B_ + 12, a, .5, .5, 0, .05); g(bombo(.6), a, .22)
            for a in (1, 3): [n(pizz, m, a, .3, .22, .2, .15) for m in A]
            for q, a in PATO[c % 4]: n(clarinete, nota(q), a, .42, .34, -.1, .2); n(pizz, nota(q) + 12, a, .3, .28, .1, .2)
        elif tipo == 'cajita':
            ca = ('E', 'E', 'A', 'B')[k % 4]; [n(marimba, m + 12, a, 1.2, .30, .15, .4) for m, a in zip(_voc(ca, 55), (0, 1, 2))]; n(cuerdas, _voc(ca, 48)[0], 0, 3, .14, 0, .5)
            for q, a, d in (CAJITA[:3], CAJITA[3:7], CAJITA[7:10], CAJITA[10:])[k % 4]: n(campana, nota(q), a, d, .24, .05, .5); n(flauta, nota(q) - 12, a, d, .12, -.2, .5)
        elif tipo == 'sigilo':
            n(bajo, B_ + 12, 0, .5, .42, 0, .1); n(bajo, B_ + 12, 2.5, .4, .30, 0, .1); [g(platillo_cerrado(.5), a, .20, .3) for a in (.5, 1.5, 2.5, 3.5)]; g(madera(900, .05), 1, .16, -.3, .3)
            for j, m in enumerate((A[0], A[1], A[2], A[1] + 1)): n(pizz, m + 12, j, .4, .42, .1, .2)
        elif tipo == 'drama':
            for m in A: n(cuerdas, m, 0, 4, .34, .1, .5)
            n(cuerdas, B_ + 24, 0, 4, .30, -.2, .4); n(punteo, A[0] + 12, 0, 2, .2, .2, .4); n(punteo, A[2] + 12, 2, 2, .2, .2, .4)
            for q, a, d in TEMA_P[c][:3]: n(clarinete, nota(q), a, d*1.1, .24, .15, .5)
        k += 1

def al_video(e):
    """Del segundo del clip al del video: en los golpes grandes la cámara lenta corre lo que viene después."""
    def f(t):
        v = t
        for a, d in sorted(e.get('lento', ()), reverse=True):
            if t > a: v = a + (t - a)/.18 if t < a + .18*d else v + .82*d
        return v
    return f
def del_video(e):
    def f(t):
        x = t
        for a, d in e.get('lento', ()):
            if x > a: x = a + max(.18*min(x - a, d), x - a - d*.82)
        return x
    return f
def pista(video):
    import piloto_video as V
    G = V.guiones(V.tiempos())[video]; T_ = V.tiempos(); d = [V.cuadros_de(e)/V.FPS for e in G]; t0 = np.concatenate([[0], np.cumsum(d)]); total = float(t0[-1]); S, M = Mezcla(total + .4, False), Mezcla(total + .4, False)
    for i, e in enumerate(G):
        f = al_video(e); c = e['clip']
        def p(x, t, v=.5, lado=0.0, eco=.16):
            a = f(t)
            if -.02 < a < d[i] - .03:
                a = max(0.0, a); q = int((d[i] - a + (.7 if i == len(G) - 1 or G[i + 1]['clip'] not in V_CALLA else .12))*SR); x = np.asarray(x)[:q].copy(); m = min(int(.05*SR), len(x)); x[-m:] *= np.linspace(1, 0, m); S.poner(x, float(t0[i]) + a, v, lado, eco)
        efectos(p, c, T_); w, L = vuelo_de(T_[c], del_video(e), d[i], c); m = int(.04*SR); w[:m] *= np.linspace(0, 1, m); w[-m:] *= np.linspace(1, 0, m); S.poner(w, float(t0[i]), .55, 0, .08)
        if c not in ('Leccion_de_vuelo', 'Vendaval', 'Correr_loop', 'Aturdido_loop', 'Caminar_loop'): [p(flap(1, 1.15), t, .34*v + .06, .1*(-1)**k, .1) for k, (t, v) in enumerate(L)]
    j = {}; [j.setdefault(e['clip'], i) for i, e in enumerate(G)]; s = lambda c, x=0.0: float(t0[j[c]]) + x; z = lambda c: float(t0[j[c] + 1])
    if video == 'ataques':
        M.poner(redoble(1.9, .06, .7), s('Te_vio') - 1.95, .22); musica(M, 0, s('Te_vio'), 'marcha', .75); musica(M, s('Te_vio', 2.05), s('Cortina_de_humo', .70), 'vuelo', .46); musica(M, s('Cortina_de_humo', 1.1), s('Cortina_de_humo', 2.85), 'sigilo', .60); musica(M, s('Cortina_de_humo', 3.0), s('Desde_el_sol', 1.3), 'vuelo', .46); musica(M, s('Desde_el_sol', 2.75), s('Eyeccion', 1.0), 'vuelo', .46); musica(M, s('Eyeccion', 4.6), s('Barrera_del_sonido'), 'vuelo', .40); musica(M, s('Barrera_del_sonido'), s('Barrera_del_sonido', 5.35), 'pelea', .52); musica(M, s('Barrera_del_sonido', 7.7), s('Saludo', .8), 'epica', .46)
    else:
        musica(M, 0, z('Idle_loop'), 'marcha', .75); musica(M, s('Lentes_de_aviador', 1.42), s('Lentes_de_aviador', 3.32), 'galan', .85); musica(M, s('Lentes_de_aviador', 4.46), z('Lentes_de_aviador'), 'galan', .7); musica(M, s('Se_le_cayo_una_pluma', 3.3), s('Se_le_cayo_una_pluma', 5.6), 'drama', .9); musica(M, s('Se_le_cayo_una_pluma', 7.2), z('Se_le_cayo_una_pluma'), 'epica', .4); musica(M, s('Avioncito', 1.45), s('Avioncito', 5.55), 'cajita', .95); musica(M, s('Avioncito', 6.3), s('Avioncito', 8.35), 'cajita', .85)
        musica(M, s('Leccion_de_vuelo'), s('Leccion_de_vuelo', 2.9), 'pato', .60); musica(M, s('Leccion_de_vuelo', 4.4), s('Leccion_de_vuelo', 5.9), 'cajita', .7); musica(M, s('Leccion_de_vuelo', 5.95), s('Leccion_de_vuelo', 8.05), 'epica', .42); musica(M, s('Leccion_de_vuelo', 8.2), z('Leccion_de_vuelo'), 'cajita', .9); musica(M, s('Se_peina', 1.4), s('Se_peina', 5.15), 'galan', .7); musica(M, s('Se_peina', 6.6), z('Se_peina'), 'pato', .5); musica(M, s('Plan_de_vuelo'), s('Plan_de_vuelo', 5.25), 'sigilo', .60); musica(M, s('Plan_de_vuelo', 6.6), z('Plan_de_vuelo'), 'pato', .55); musica(M, s('Caminar_loop'), z('Caminar_loop'), 'pato', .60); musica(M, s('Correr_loop'), z('Planeo_loop'), 'vuelo', .46)
        musica(M, s('Duerme_loop'), z('Duerme_loop'), 'cajita', .6); musica(M, s('Victoria', .4), z('Victoria'), 'epica', .50); musica(M, s('Muerte', .9), s('Muerte', 3.3), 'drama', .85); musica(M, s('Muerte', 5.7), total, 'drama', .8)
    ir = respuesta_sala(1.1, .5, 9); out = []
    for Z in (S, M): moj = np.array([signal.oaconvolve(Z.envio[c], ir[c])[:Z.n] for c in range(2)]); out.append(Z.seco + moj*.9)
    sfx, mus = out; e = paso_bajo(np.abs(sfx).max(0), 6); du = 1/(1 + np.clip(e, 0, 1)*2.2); x = sfx*.92 + mus*du*.95; n = int(total*SR); x = x[:, :n]; t = np.arange(n)/SR; x = x*np.minimum(1, (total - t)/.7).clip(0, 1); return dominar(paso_alto(x, 35), -17.0, .72)
V_CALLA = ('Duerme_loop', 'Avioncito')          # antes de estas escenas se corta el eco

def junta(video, salida, crf=25):
    import piloto_video as V
    G = V.guiones(V.tiempos())[video]; l = f'{V.OUT}/{video}.txt'; open(l, 'w').writelines(f"file '{V.OUT}/{video}_{i:02d}.mp4'\n" for i in range(len(G))); w = f'{V.OUT}/{video}.wav'; x = pista(video); guardar(x, w); tmp = salida.replace('.mp4', '.tmp.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', l, '-i', w, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', str(crf), '-pix_fmt', 'yuv420p', '-af', 'alimiter=limit=.60:level=0:attack=2:release=60', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-shortest', tmp], check=True); os.replace(tmp, salida); print(salida, round(x.shape[1]/SR, 2), 's', round(os.path.getsize(salida)/1e6, 1), 'MB')

if __name__ == '__main__':
    if sys.argv[1] in ('ataques', 'vida'): guardar(pista(sys.argv[1]), sys.argv[2])
    else:
        import piloto_video as V
        Z = Mezcla(11, False); c = sys.argv[1]; T_ = V.tiempos(); q = lambda x, t, v=.5, lado=0.0, eco=.16: Z.poner(np.asarray(x), t, v, lado, eco); efectos(q, c, T_); w, L = vuelo_de(T_[c], lambda t: t, T_[c]['dura'], c); Z.poner(w, 0, .55, 0, .08); [q(flap(1, 1.15), t, .34*v + .06) for t, v in L]; print('aletazos', [round(t, 2) for t, _ in L]); guardar(Z.seco, sys.argv[2])
