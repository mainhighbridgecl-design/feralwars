"""Sonido de los videos del Lince Comando: golpes, caídas de trapo, el chillido de goma del recluta, el pío del Cabo Cascarón, la armónica y una música propia de película de acción.

Usa la caja de sonidos de ardilla_sonido.py. Los segundos de cada golpe salen del modelo (tiempos.json, que arma comando_video.py tiempos).
Lo usa comando_video.py junta. Escuchar uno solo: python3 herramientas/comando_sonido.py Combo_de_combate salida.wav
"""
import math, os, subprocess, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); sys.path.insert(0, os.path.join(AQUI, 'audio'))
from sinte import *
from ardilla_sonido import *
from sapo_sonido import llanto

# ------------------------------------------------------------------------------ sus ruidos
def une_(*q):
    """(sonido, segundo, volumen) en una sola pista."""
    y = np.zeros(int(max(t + len(x)/SR for x, t, _ in q)*SR) + 1)
    for x, t, v in q: a = int(t*SR); y[a:a + len(x)] += x*v
    return pico(y)
def porrazo(f=1.0): return pico(mix(cachetada()*(.9 - .2*f), golpe_seco(230/f, 62, .17 + .06*f, .75, 2200)*.9, pum(150/f, 42, .20 + .14*f, 1100)*(.5 + .4*f), pico(paso_banda(ruido(int(.05*SR)), 1800, 7000))*.25))          # un golpe de película
def trapo(): return pico(mix(golpe_seco(150, 70, .16, .8, 900)*.9, pico(paso_banda(ruido(int(.22*SR)), 300, 2400)*np.exp(-np.arange(int(.22*SR))/SR/.05))*.5, hojas(.25, 14, .3)*.18))          # el saco de paja
def caida(): return pico(mix(trapo(), pum(105, 40, .36, 700)*1.0, np.concatenate([np.zeros(int(.15*SR)), trapo()*.35])))
def chilla(k=0, seg=.13):
    """El recluta tiene un pito de goma adentro."""
    f = 760*(1 + .13*(k % 4)); a = chillido(f, f*1.62, seg*.45); b = chillido(f*1.5, f*.78, seg*.75); return pico(np.concatenate([a, b*.8]))
def chilla_largo(seg=.7): n, t = T(seg); f = barrido(seg, 1500, 520, .8)*(1 + .05*np.sin(2*np.pi*9*t)); return pico((sen(f) + .5*sen(2*f) + .25*sen(3*f))*np.minimum(t/.02, 1)*np.minimum((seg - t)/.08, 1).clip(0, 1))
def ja(f=170, seg=.17): return pico(voz(f*1.25, f*.78, seg, 'aa', ronco=.75))          # ¡ja!
def bramido(f=140, seg=.55): return pico(mix(voz(f*1.35, f*.72, seg, 'aa', vib=.03, ronco=.9), voz(f*.68, f*.40, seg, 'oa', ronco=.8)*.5))
def rezonga(f=125, seg=.22): return pico(voz(f, f*.80, seg, 'uo', ronco=.8))
def carraspea(): return pico(np.concatenate([rezonga(135, .13), np.zeros(int(.07*SR)), rezonga(118, .16)]))
def pio(n=1, f=1.0, cada=.13):
    """El Cabo Cascarón."""
    y = np.zeros(int((n*cada + .14)*SR))
    for k in range(n): x = chillido(2500*f*(1 + .05*(k % 2)), 3350*f, .055); z = chillido(3350*f, 2300*f, .06)*.8; x = np.concatenate([x, z]); a = int(k*cada*SR); y[a:a + len(x)] += x[:len(y) - a]
    return pico(y)
def pio_orden(): return pico(np.concatenate([pio(1, .92), np.zeros(int(.03*SR)), pio(3, 1.08, .10)]))
def tela(seg=.20): return pico(paso_banda(ruido(int(seg*SR)), 700, 4200)*np.hanning(int(seg*SR))**.6)
def papel(seg=.25): return pico(hojas(seg, 22, .15)*.8 + .3*np.pad(ras(seg*.6, 5200), (0, max(0, int(seg*SR) - len(ras(seg*.6, 5200)))))[:int(seg*SR)])
def crac_(): return pico(mix(madera(620, .14)*1.0, madera(1250, .08)*.6, golpe_seco(300, 90, .10, .9, 5200)*.8, crepitar(.12, 900, 1.0)*.5))
def zarpa(): return pico(mix(soplido(.26, 5200, 900, .8, .15)*.9, ras(.22, 3000)*.6, metalico(1900, .5, (1, 1.52, 2.3, 3.4), 8)*.25))
def bota(k=0): return pico(mix(paso_(k, 130), golpe_seco(90, 50, .09, .5, 700)*.6, pico(paso_banda(ruido(int(.05*SR)), 900, 3500))*.12))
def redoble(seg, v0=.15, v1=1.0, hz=17):
    y = np.zeros(int((seg + .35)*SR)); n = int(seg*hz)
    for k in range(n): x = caja(.8)*(v0 + (v1 - v0)*k/n)*(1 if k % 2 == 0 else .75); a = int(k/hz*SR); y[a:a + len(x)] += x[:len(y) - a]
    return pico(y)
def armonica(f, dur, vel=.8):
    """Armónica de verdad: dos lengüetas casi iguales, aire y un temblor que llega tarde."""
    n, t = T(dur + .10); e = np.minimum(t/.045, 1)*np.minimum((dur + .10 - t)/.11, 1).clip(0, 1); vib = np.minimum(np.maximum(t - .22, 0)/.35, 1); x = np.zeros(n)
    for c in (-7, 6): g = f*2**(c/1200)*(1 + .0045*vib*np.sin(2*np.pi*5.4*t) - .018*np.exp(-t/.035)); ph = 2*np.pi*np.cumsum(g)/SR; x += sum(a*np.sin(k*ph + k) for k, a in enumerate((1, .62, .72, .34, .40, .20, .16, .10, .07), 1))
    x = paso_banda(x, 260, 5200) + .05*paso_banda(ruido(n), 1500, 6000); return x*e*(1 - .22*vib*(.5 + .5*np.sin(2*np.pi*5.4*t)))*vel*.20
def cancion(notas, paso, inst=armonica, v=.8): return une_(*[(inst(frec(nota(q)), d*paso, v), a*paso, 1.0) for q, a, d in notas])
CASA = [('D5', 0, 1), ('F5', 1, 1), ('A5', 2, 1.8), ('G5', 4, .9), ('F5', 5, .9), ('E5', 6, 1.9), ('F5', 8, .45), ('E5', 8.5, .45), ('D5', 9, .8)]          # la canción de su casa: la misma que vuelve cuando lee la carta
def corazon(): return pico(mix(marimba(frec(nota('F6')), .3), np.concatenate([np.zeros(int(.09*SR)), marimba(frec(nota('A6')), .4)])))
def campanita(q='A6'): return campana(frec(nota(q)), .6, .7)
def alarma(): return pico(mix(metal(frec(nota('A5')), .10, .9), np.concatenate([np.zeros(int(.07*SR)), metal(frec(nota('D6')), .22, .9)])))
def corneta(notas, paso=.11): return une_(*[(metal(frec(nota(q)), d*paso, .85), a*paso, 1.0) for q, a, d in notas])
DIANA = [('D5', 0, .9), ('D5', 1, .4), ('D5', 1.5, .4), ('A5', 2, .9), ('F5', 3, .9), ('A5', 4, .4), ('D6', 4.5, 3.4)]
def llora_(seg=1.2): return pico(paso_bajo(mix(llanto(seg), voz(260, 200, seg, 'ua', vib=.10, ronco=.5)*.6), 2600))

FUERTE = dict(Combo_de_combate=(3,), Patada_frontal=(0,), Defensa_360=(5,), Rodillazos=(2,), Guadana=(2,), Lanzamiento_de_cadera=(0,), Escape_abrazo=(3,), Escape_ahorcamiento=(1,), Codo_giratorio=(0,), Patada_baja_y_alta=(1,), Salto_de_lince=(0,), Tacle=(1, 5), Barrida_y_hachazo=(1,), Rodeado=(2, 3), Furia_de_lince=(11,))
MUDO = dict(Llave_de_brazo=range(9), Emboscada=range(9), Desarme=range(9), Rodeado=())
def efectos(p, clip, T_):
    """p(sonido, segundo del clip, volumen, lado, eco)."""
    q = T_[clip]; I = T_['_pega'].get(clip, []); cerca = lambda L, t, d=.07: any(abs(a[0] - t) < d for a in L); paso = lambda t, v=.24, k=0: p(bota(k), t, v)
    salta = lambda t, v=.34: (p(fuu(.24, 400, 2000), t, v), p(rezonga(165, .10), t, v*.7)); cae = lambda t, v=.6: (p(bota(1), t, v), p(pum(110, 46, .20, 700), t, v*.7))
    # -------- lo común de todos los ataques: soplido antes, golpe en su cuadro, chillido de goma y caída de trapo
    if clip in FUERTE or clip in MUDO:
        k = 0
        for i, a in enumerate(I):
            fu = i in FUERTE.get(clip, ())
            if i in MUDO.get(clip, ()): continue
            if cerca(q['golpes'], a) or fu:
                rap = clip == 'Furia_de_lince' and i < 11; lado = .12*(-1)**i; p(fuu(.16 if not fu else .24, 500, 2800 if not fu else 3600, .7), a - (.10 if not fu else .17), .30 if not fu else .55, -lado); p(porrazo(1.0 if fu else .55), a, 1.0 if fu else (.50 if rap else .68), lado); p(chilla(k), a + .025, .30 if fu else (.13 if rap else .20), .25); k += 1
                if fu: p(bramido(150, .42), a - .10, .60); p(platillo_abierto(.5), a, .16, .2, .3)
                elif not rap or i % 3 == 0: p(ja(178 + 10*(i % 3), .12), a - .03, .30)
            if cerca(q['suelo'], a, .09) and not (clip == 'Salto_de_lince' and i < 2): p(caida(), a, .75, .15); p(chilla(k + 1, .20), a + .03, .22, .25)
    if clip == 'Idle_loop': p(paso_bajo(pico(soplido(1.0, 500, 260, .5, .5)), 900), .15, .10); p(rezonga(120, .26), 1.15, .22); p(pio(2), 1.95, .13, .05, .2); p(tela(), 2.7, .06)
    elif clip == 'Te_vio': p(alarma(), .42, .34, 0, .3); p(pio(4, 1.1, .09), .47, .22, .05, .2); p(rezonga(150, .20), .74, .36); p(crac_(), 1.02, .62); p(ja(160, .10), 1.02, .16); p(crac_()*.9, 1.30, .62, .1); [p(crepitar(.12, 700, 1.0), a, .30, .1*(-1)**k) for k, a in enumerate((1.62, 1.80))]; p(bota(), 1.02, .3); p(pum(90, 45, .25, 500), 2.10, .25)
    elif clip == 'Combo_de_combate': paso(.24); paso(.78); p(tela(.12), 2.02, .12); p(rezonga(135, .14), 2.12, .24)
    elif clip == 'Patada_frontal': paso(.40); p(chilla_largo(.55), .70, .22, .4, .3); [p(cachetada()*.5, a, .16) for a in (1.76, 2.02)]; p(rezonga(130, .16), 1.66, .20)
    elif clip == 'Defensa_360': [(p(coco(), a, .34, -.2 if i % 2 else .2), p(fuu(.22, 400, 1500), a - .20, .22, .3)) for i, a in enumerate(I[:3])]
    elif clip == 'Rodillazos': paso(.50); p(tela(.16), .52, .30); p(chilla(2, .24), .60, .18, .2); p(rezonga(150, .18), .66, .30); [p(crepitar(.10, 700, 1.0), a, .28) for a in (2.46, 2.64)]
    elif clip == 'Guadana': p(tela(.18), .46, .28); p(chilla(1), .50, .15, .2); p(fuu(.30, 500, 3200, .6), I[0] - .06, .50); p(cachetada(), I[0], .5); p(chilla_largo(.26), I[0] + .02, .24, .2)
    elif clip == 'Lanzamiento_de_cadera': p(tela(.18), .44, .28); paso(.66); paso(.90, .24, 1); p(bramido(130, .50), 1.02, .42); p(fuu(.42, 350, 2600, .6), 1.14, .60); p(chilla_largo(.36), 1.16, .26, .1, .3); p(pum(80, 32, .7, 500), I[0], .8); p(metalico(900, .5, (1, 1.6, 2.7), 7), 1.40, .10, .4, .3); [p(cachetada()*.5, a, .13) for a in (2.98, 3.12)]
    elif clip == 'Llave_de_brazo': p(fuu(.24, 400, 2400), .34, .4, .3); p(cachetada(), .50, .55); p(tela(.2), .60, .34); p(chilla(1, .2), .66, .22, .1); paso(.86); p(fuu(.3, 1400, 400), 1.0, .3); p(caida(), I[1], .85); p(crepitar(.22, 260, .8), 1.66, .35); p(chilla_largo(.5), 1.62, .22); [(p(madera(300, .10), a, .60, -.25), p(cachetada()*.6, a, .30, -.25), p(chilla(k, .10), a + .05, .15, -.1)) for k, a in enumerate(I[2:])]; p(rezonga(125, .30), 1.95, .22); p(pio(3, 1.1), 2.75, .14, 0, .2); p(tela(), 3.30, .2)
    elif clip == 'Escape_abrazo': p(tela(.25), .20, .34); p(estira(.35, 110, 170), .30, .10); p(rezonga(150, .25), .42, .30); p(rezonga(165, .18), .80, .25); p(chilla_largo(.55), I[3] + .03, .22, -.4, .3); p(cachetada()*.5, 3.2, .10)
    elif clip == 'Escape_ahorcamiento': p(estira(.45, 130, 190), .10, .12); p(pico(voz(210, 170, .35, 'ii', ronco=.9)), .28, .22); p(pio(5, 1.15, .10), .45, .20, 0, .2); p(cachetada(), 1.00, .5); p(tela(.14), .98, .36)
    elif clip == 'Codo_giratorio': p(fuu(.42, 350, 2400, .7), .36, .45, -.2); paso(.55); p(tobogan(620, 900, 1.0, .16, 1.6), 1.05, .07, .2); [p(pajaro(k % 3), 1.05 + .17*k, .09, .3 + .3*math.sin(k*2)) for k in range(6)]
    elif clip == 'Patada_baja_y_alta': p(fuu(.28, 450, 3400, .6), I[1] - .26, .4, .1); paso(.88); [p(pajaro(k % 3), 1.45 + .15*k, .06, .3) for k in range(3)]
    elif clip == 'Barrida_y_hachazo': p(fuu(.34, 350, 2400, .7), .42, .55, -.2); p(pico(paso_banda(ruido(int(.3*SR)), 500, 2600)*np.linspace(1, .1, int(.3*SR))), .58, .30); p(chilla_largo(.5), I[0] + .04, .24, .2); p(pum(75, 32, .6, 500), I[1], .7)
    elif clip == 'Tacle': [paso(.20 + .12*k, .28, k % 2) for k in range(4)]; p(bramido(135, .42), .42, .5); p(porrazo(.7), I[0], .7); p(chilla(0, .22), I[0] + .02, .25, .2); p(pum(85, 34, .6, 500), I[1], .7); p(platillo_abierto(.4), I[5], .15, 0, .3)
    elif clip == 'Desarme': p(fuu(.30, 350, 2000, .7), .34, .5, .3); p(ja(230, .14), .40, .14, .4); p(coco(), I[0], .8); p(madera(480, .18), I[0], .5); p(porrazo(.5), I[0] + .02, .5, .1); p(chilla(1), I[0] + .05, .2, .25); p(tela(.14), .85, .24); p(rezonga(150, .2), 1.02, .3); p(fuu(.2, 700, 2600), 1.04, .32); p(chilla(3, .2), 1.42, .14, .2); p(ja(165, .16), I[1] - .04, .5); p(crac_(), I[1], 1.0, 0, .2); p(crac_()*.8, I[1] + .03, .5, .1); p(chilla(2, .2), I[1] + .12, .25, .25); p(rezonga(130, .2), 2.45, .2); [p(madera(620 + 260*k, .10), 2.86 + .05*k, .34, -.3 + .6*k) for k in range(2)]; p(estira(.3, 160, 260), 3.18, .10); p(pop(420, .09), I[2], .7); p(tin(1900, .3), I[2], .16, 0, .3); p(chilla(0, .09), I[2] + .04, .24, .2); p(tobogan(700, 260, .42, .02), 3.62, .10, .2); p(caida(), I[3], .9, .2); p(chilla(3, .2), I[3] + .04, .2, .25); p(rezonga(140, .14), 4.18, .22)
    elif clip == 'Emboscada': [p(hojas(.22, 12), a, .28 + .04*k, -.1) for k, a in enumerate((.30, .78, 1.26, 1.72))]; [p(pizz(frec(nota(n)), .16, .8), a, .26, -.1) for n, a in (('D4', .30), ('F4', .78), ('E4', 1.26), ('G#4', 1.72))]; p(pio(1, 1.1), 1.95, .12); p(hojas(.5, 16), 2.24, .8, 0, .2); p(bramido(150, .4), 2.26, .6); p(chilla(3, .3), 2.40, .3, .2); r = np.random.default_rng(5); [(p(porrazo(.5), a, .50, float(r.uniform(-.4, .4))), p(chilla(k), a + .03, .20, float(r.uniform(-.4, .4)))) for k, a in enumerate(np.arange(I[0], 3.95, .19))]; [p(hojas(.18, 16), a, .35) for a in np.arange(I[0], 3.9, .28)]; [p(ja(170 + 12*k, .10), 2.6 + .42*k, .28) for k in range(3)]; p(pop(260, .12), 4.10, .3); p(chilla_largo(.42), 4.18, .28, .2); p(caida(), I[1], .9); p(hojas(.3, 12), 5.0, .3); p(pio(2, 1.1), 5.5, .16, 0, .2)
    elif clip == 'Rodeado': [paso(a, .26, k % 2) for k, a in enumerate((.45, 1.05, 1.75, 2.9))]; p(rezonga(150, .2), .10, .24); [p(chilla(k, .10), .08 + .10*k, .12, (-.4, .4, 0)[k]) for k in range(3)]; p(fuu(.3, 400, 2400), 3.12, .35)
    elif clip == 'Salto_de_lince': salta(.50, .55); p(tobogan(320, 1500, .34, .0), .54, .10); p(rezonga(150, .15), .34, .24); [p(chilla(k, .09), a, .13, .3) for k, a in enumerate((1.00, 1.42))]; p(tobogan(2100, 420, I[0] - 1.40, .01), 1.40, .14, 0, .3); p(pum(70, 26, 1.0, 500), I[0], 1.0); p(crepitar(.5, 400, .8), I[0], .26); p(chilla_largo(.30), I[0] + .06, .26); p(globo(.35, 260, 620), 2.72, .26, .1); p(boing(200, 620, .2), 3.02, .22); [p(pajaro(k % 3), 3.1 + .16*k, .07, .3) for k in range(4)]
    elif clip == 'Furia_de_lince': p(rezonga(110, .5), .10, .45); p(bramido(125, .75), .34, .85, 0, .3); p(pico(paso_bajo(ruido(int(.8*SR), 5), 700)*np.linspace(.1, 1, int(.8*SR))**2), .34, .30); p(pum(70, 30, .5, 500), .95, .5); p(platillo_inverso(.42, .8), I[11] - .44, .5); p(zarpa(), I[11], 1.0, 0, .3); p(pum(66, 26, 1.0, 500), I[11], .9); p(crash(.6), I[11], .22, 0, .3); [paso(a, .24, k % 2) for k, a in enumerate((3.35, 3.75, 4.15))]; p(tela(.16), 3.6, .16); p(caida(), I[12], .75, -.3); p(pio(2, 1.05), 4.95, .16, 0, .2)
    elif clip == 'Saludo': p(bota(), .30, .55); p(cachetada()*.7, .32, .3); p(tela(.14), .40, .25); p(corneta(DIANA, .115), .50, .34, 0, .35); p(pio(1, 1.1), .68, .16); p(rezonga(130, .16), 2.08, .2)
    elif clip == 'Rodar': p(tela(.2), .14, .25); p(fuu(.4, 400, 1500), .22, .4); p(golpe_seco(120, 60, .16, .7, 700), .34, .5); p(crepitar(.1, 400, .8), .5, .15); cae(.74, .5); p(ja(170, .1), .78, .25)
    elif clip == 'Golpe_fuerte': p(porrazo(1.0), .04, .9); p(ja(210, .30), .06, .4); p(fuu(.4, 500, 1400), .12, .25); p(pum(110, 40, .40, 800), .52, .9); p(crepitar(.2, 600, .8), .53, .3); p(pio(3, 1.2, .08), .56, .22); p(rezonga(120, .3), 1.0, .4); paso(1.05)
    elif clip == 'Aturdido_loop': [p(pajaro(k % 3), .06 + .20*k, .11, .6*math.sin(2*np.pi*.6*(.06 + .2*k)), .3) for k in range(9)]; p(tobogan(420, 520, 1.7, .13, 1.1), .02, .08); p(rezonga(150, .4), .7, .2)
    elif clip == 'Caminar_loop':
        for k in range(4): p(bota(k % 2), .02 + .46*k, .42); p(caja(.7), .02 + .46*k, .20); [p(caja(.5), .25 + .46*k + .058*j, .08) for j in range(3)]
        p(pio(1), .02, .09); p(pio(1), .94, .09)
    elif clip == 'Correr_loop': [p(bota(k % 2), .02 + .28*k, .50, .1*(-1)**k) for k in range(6)]; [p(paso_banda(pico(soplido(.16, 700, 1500, .6, .5)), 500, 3000), .10 + .56*k, .16) for k in range(3)]
    elif clip == 'Acechar_loop': [p(paso_bajo(bota(k % 2), 500), .10 + .85*k, .22) for k in range(2)]; p(pio(1, .8)*.6, 1.20, .07); [p(hojas(.2, 12), a, .10, .3) for a in (.5, 1.3)]
    # ---------------------------------------------------------------- los de su vida
    elif clip == 'Carta_de_mama': p(tela(.12), .16, .10); p(papel(.22), .52, .34); p(papel(.35), .82, .5); [p(papel(.09), a, .10) for a in (1.8, 2.5, 3.2)]; p(rezonga(150, .3), 2.35, .14); p(cancion(CASA[:4], .62), 1.35, .26, 0, .5); p(aspira(.25, 300, 420), 3.45, .20); p(llora_(1.55), 3.82, .62, 0, .25); [p(aspira(.14, 380, 520), a, .20) for a in (4.35, 4.95)]; p(pio(1, .75), 4.25, .12); p(papel(.2), 5.45, .3); p(corazon(), 5.70, .28, 0, .4); p(alarma(), 6.60, .30, 0, .3); p(papel(.12), 6.74, .4); p(pio(1, 1.2), 6.62, .2); p(silbido([('D6', 0, .18), ('F6', .24, .16), ('A6', .46, .34)]), 6.98, .15, -.1, .3); p(tela(.16), 8.22, .2); p(papel(.12), 8.50, .26); p(carraspea(), 8.95, .28)
    elif clip == 'Pasa_revista': p(boing(300, 760, .15), .14, .2); p(paso_(2, 210), .62, .25); p(pio_orden(), .70, .25, .1, .2); [p(paso_bajo(bota(k % 2), 900), a, .22) for k, a in enumerate((1.30, 1.75, 2.20))]; p(rezonga(120, .3), 1.45, .28); p(rezonga(130, .3), 2.15, .28); p(madera(1100, .06), 3.32, .7); p(tin(2600, .3), 3.32, .25); p(pio(1, 1.25), 3.42, .22); p(tela(.08), 3.86, .16); p(pio_orden(), 3.98, .26, .1, .2); p(corazon(), 4.36, .34, 0, .4); p(brillitos(('D6', 'F6', 'A6')), 4.45, .16, 0, .4); p(tobogan(700, 420, .16, .0), 5.20, .16); p(carraspea(), 5.72, .5); p(boing(300, 760, .15), 6.14, .2); p(pop(330, .08), 6.60, .3)
    elif clip == 'Armonica': p(tela(.3), .20, .2); p(bota(), .44, .3); p(tela(.1), .60, .14); p(boing(280, 640, .12), .72, .14); p(paso_(2, 210), 1.12, .16); p(cancion(CASA, .50), 1.08, .62, 0, .55); [p(pio(1, 1 + .12*(k % 2)), 1.62 + 1.0*k, .09, -.3, .2) for k in range(4)]; p(paso_bajo(pico(soplido(.8, 500, 240, .5, .3)), 1100), 6.0, .22); p(aspira(.2, 330, 450), 6.45, .2); p(campanita('A5'), 6.55, .12, 0, .6)
    elif clip == 'Flexiones': p(bota(), .32, .4); p(boing(280, 700, .13), .54, .16); p(pop(330, .08), .86, .25); [(p(pio(1, 1.05 + .05*k), a, .22, 0, .2), p(paso_banda(pico(soplido(.22, 1400, 600, .6, .3)), 400, 3000), a - .24, .22), p(rezonga(150, .16), a + .02, .22)) for k, a in enumerate((1.36, 1.96, 2.70, 3.30))]; p(rezonga(135, .7), 3.72, .32); p(tobogan(300, 700, .7, .06, 14), 3.75, .07); p(pio(1, 1.25), 4.30, .2); p(alarma()*.8, 4.60, .10); p(caida(), 4.86, .9); p(pum(90, 38, .4, 600), 4.86, .5); p(pio(4, 1.2, .08), 4.92, .22); p(paso_bajo(pico(soplido(.9, 500, 220, .5, .3)), 900), 5.35, .28); p(pio(2, .85), 5.95, .16)
    elif clip == 'Sombra': [(p(fuu(.15, 500, 3000, .6), a - .08, .45, .12*(-1)**k), p(tela(.07), a, .34), p(ja(178 + 8*(k % 3), .10), a - .02, .26)) for k, a in enumerate(I[:5])]; p(fuu(.28, 450, 3800, .7), I[5] - .16, .6); p(bramido(150, .40), I[5] - .06, .6); p(cachetada(), I[5], .30); p(paso_bajo(pico(soplido(.5, 700, 300, .5, .3)), 1300), 2.75, .26); p(tela(.24), 3.30, .24); p(splash_(), 3.80, .34, .2); p(rezonga(130, .16), 3.85, .24)
    elif clip == 'Mariposa': p(pico(paso_banda(ruido(int(2.8*SR), 3), 2500, 7000)*np.abs(np.sin(2*np.pi*9*np.arange(int(2.8*SR))/SR))**3), .10, .05, .2); p(alarma()*.6, .98, .08); p(rezonga(170, .2), 1.48, .24); p(fuu(.14, 700, 3000), 1.70, .34); [p(tela(.05), 2.04 + .09*k, .10) for k in range(4)]; salta(2.58, .6); p(cachetada()*.6, 2.66, .3); cae(2.86, .4); p(tin(1760, .3), 3.30, .16, 0, .4); p(corazon(), 3.88, .36, 0, .4); p(brillitos(('D6', 'F6', 'A6', 'D7')), 4.0, .22, 0, .5); p(rezonga(170, .5), 4.0, .10); p(tobogan(700, 420, .16, .0), 4.90, .16); p(carraspea(), 5.42, .5); p(pio(2, 1.1), 5.10, .16)
    elif clip == 'Curita': p(tela(.1), .34, .14); p(tin(1400, .15), .90, .12); p(pop(700, .05), .90, .3); p(aspira(.2, 380, 620), .92, .3); p(tobogan(520, 420, 1.2, .14, 5), 1.35, .08); p(rezonga(190, .35), 1.55, .16); p(boing(280, 700, .13), 2.32, .18); p(pio_orden(), 2.88, .22, .1, .2); [p(estira(.2, 200, 260 + 40*k), 3.20 + .21*k, .12) for k in range(3)]; p(pop(900, .06), 3.88, .5); p(pico(voz(420, 250, .72, 'aa', vib=.05, ronco=.55)), 3.90, .75, 0, .35); p(pio(2, 1.2, .09), 4.12, .16); p(llora_(.45), 4.50, .3); p(aspira(.16, 360, 500), 4.98, .2); p(pio(1, .95), 5.12, .25); p(corazon(), 5.24, .34, 0, .4); p(brillitos(('D6', 'F6', 'A6')), 5.40, .16, 0, .4); p(boing(300, 760, .15), 5.98, .18); p(tela(.18), 6.34, .22); p(paso_bajo(pico(ronroneo(.95)), 700), 6.45, .30); p(tobogan(700, 420, .14, .0), 7.30, .14); p(carraspea(), 7.62, .3)
    elif clip == 'Mantita': p(rezonga(130, .5), .10, .16); p(tela(.4), .80, .5); p(fuu(.3, 900, 300), 1.0, .26); [p(paso_bajo(pico(golpe_seco(120, 70, .10, .5, 600)), 700), 1.55 + .34*k, .24, .1*(-1)**k) for k in range(7)]; p(paso_bajo(pico(ronroneo(2.2)), 700), 1.60, .34); p(tela(.12), 4.02, .16); p(pico(voz(300, 160, .55, 'aa', vib=.04, ronco=.4)), 4.22, .30); p(boing(300, 720, .13), 4.48, .14); p(paso_bajo(pum(100, 45, .25, 500), 700), 4.95, .4); p(tela(.2), 4.98, .2); [p(paso_bajo(pico(ronquido()), 1300), a, .34, 0, .25) for a in (5.35, 7.0)]; [p(pio(1, .7)*.7, a, .08, -.3, .3) for a in (6.55, 7.75)]
    elif clip == 'Victoria': p(ja(180, .16), .50, .3); p(fuu(.3, 500, 2600), .62, .4); p(tobogan(500, 1500, .32, .0), .66, .10); p(pio(3, 1.2, .1), .74, .26, 0, .2); p(tobogan(1500, 600, .3, .0), 1.10, .07); p(tela(.1), 1.42, .2); p(pio(3, 1.25, .1), 1.24, .2, 0, .2); p(tela(.16), 2.35, .24); p(corazon(), 2.62, .30, 0, .4); p(paso_bajo(pico(ronroneo(1.4)), 700), 2.55, .28); p(aspira(.16, 340, 460), 3.35, .16); p(carraspea(), 4.55, .3); p(pio_orden(), 5.0, .2, 0, .2)
    elif clip == 'Muerte': p(porrazo(.9), .05, .8); p(ja(220, .3), .08, .4); [paso(a, .24, k % 2) for k, a in enumerate((.40, .66))]; p(bota(), .95, .6); p(pum(100, 42, .35, 700), .95, .6); p(pico(voz(230, 150, .6, 'ua', vib=.10, ronco=.6)), 1.38, .34); p(aspira(.3, 260, 330), 2.05, .2); p(fuu(.35, 700, 300), 2.45, .26); p(caida(), 2.75, .9); p(pum(80, 32, .6, 500), 2.75, .7); p(pico(voz(200, 170, .28, 'uo', vib=.08, ronco=.6)), 3.20, .26); p(paso_bajo(pum(110, 60, .16, 500), 600), 4.10, .4); p(pio(1, .95), 4.60, .22); p(pio(1, .80), 5.05, .2); p(triste()*.9, 4.98, .16, 0, .35); [p(pop(700 + 90*(k % 3), .05), 5.35 + .17*k, .08, .3*(-1)**k) for k in range(6)]; p(pio(1, .62), 5.80, .16)
def splash_(): return pico(mix(*[np.concatenate([np.zeros(int(.03*k*SR)), pop(520 + 130*(k*3 % 5), .06)*(1 - .12*k)]) for k in range(6)], soplido(.2, 1800, 600, .6, .2)*.4))
def ronroneo(seg): n, t = T(seg); x = paso_banda(ruido(n, 8), 60, 420)*(.5 + .5*np.sign(np.sin(2*np.pi*25*t)))*(.75 + .25*np.sin(2*np.pi*.9*t)); return pico(x*np.minimum(t/.15, 1)*np.minimum((seg - t)/.25, 1).clip(0, 1))

# ------------------------------------------------------------------------------ música: re menor, de película de acción
TEMA = [[('D5', 0, 1.4), ('A4', 1.5, .5), ('D5', 2, .5), ('E5', 2.5, .5), ('F5', 3, .95)], [('F5', 0, .9), ('D5', 1, .9), ('Bb4', 2, 1.8)], [('C5', 0, .9), ('E5', 1, .45), ('D5', 1.5, .45), ('C5', 2, .9), ('G4', 3, .9)], [('A4', 0, 2.8), ('A4', 3, .45), ('C5', 3.5, .45)],
        [('D5', 0, .9), ('F5', 1, .45), ('E5', 1.5, .45), ('D5', 2, .9), ('A5', 3, .9)], [('Bb5', 0, 1.4), ('A5', 1.5, .45), ('G5', 2, .9), ('F5', 3, .9)], [('G5', 0, .9), ('F5', 1, .45), ('D5', 1.5, .45), ('E5', 2, .9), ('G5', 3, .9)], [('A5', 0, 1.8), ('C#5', 2, .9), ('E5', 3, .9)]]
ACORDES = ['Dm', 'Bb', 'C', 'Dm', 'Dm', 'Bb', 'Gm', 'A']; BAJOS = [38, 34, 36, 38, 38, 34, 31, 33]
COMICO = [[('D4', 0), ('F4', 1), ('A4', 2), ('F4', 3)], [('Bb3', 0), ('D4', 1), ('F4', 2), ('D4', 2.5), ('E4', 3)], [('C4', 0), ('E4', 1), ('G4', 2), ('E4', 3)], [('D4', 0), ('A3', 1), ('D4', 2)], [('F4', 0), ('E4', .5), ('D4', 1), ('A4', 2), ('G#4', 3)], [('A4', 0), ('Bb4', .5), ('A4', 1), ('G4', 2), ('F4', 3)], [('G4', 0), ('F4', .5), ('E4', 1), ('D4', 2), ('E4', 3)], [('A3', 0), ('C#4', 1), ('E4', 2), ('A3', 3)]]
NANA = [('A5', 0, 1.4), ('F5', 1.5, .5), ('G5', 2, .9), ('F5', 0, .9), ('D5', 1, .9), ('F5', 2, .9)]
def musica(Z, t0, t1, tipo, vol):
    """tipo: pelea, sigilo, marcha, entrena, calma, nana, epica (final) o llanto."""
    P_ = dict(pelea=.40, sigilo=.42, marcha=.46, entrena=.42, calma=.60, nana=.56, epica=.46, llanto=.62)[tipo]; comp = 3 if tipo == 'nana' else 4; k = 0
    while t0 + k*comp*P_ < t1 - .05:
        b = t0 + k*comp*P_; c = k % 8
        def n(inst, m, a, d, v, lado=0.0, eco=.2, **q):
            if b + a*P_ < t1 - .02: Z.poner(inst(frec(m), min(d*P_, t1 - b - a*P_ + .05), .8, **q), b + a*P_, v*vol, lado, eco)
        def g(x, a, v, lado=0.0, eco=.12):
            if b + a*P_ < t1 - .02: Z.poner(x, b + a*P_, v*vol, lado, eco)
        A = voces(ACORDES[c], 57, 3)
        if tipo in ('pelea', 'epica'):
            for a in (0, 1, 2, 3): g(bombo(.9), a, .52)
            for a in (1, 3): g(caja(.9), a, .50, .1, .2); g(aplauso(.5), a, .18, -.1, .3)
            for a in np.arange(0, 4, .5): n(bajo, BAJOS[c] + (12 if a % 1 else 0), float(a), .46, .62, 0, .04); g(platillo_cerrado(.6), float(a), .22, .3)
            for a in np.arange(0, 4, .25): n(chip, A[int(a*4) % 3] + (12 if int(a*4) % 6 > 2 else 0), float(a), .22, .13, .35*math.sin(a*3), .2)
            for m in A: n(colchon, m, 0, 4, .34, 0, .3)
            if c % 4 == 3: [g(timbal(130 - 14*q, .9), 3 + .25*q, .46, -.3 + .2*q) for q in range(4)]
            if c in (0, 4): g(crash(.6), 0, .30, .2, .3)
            for q, a, d in TEMA[c]: m = nota(q); n(metal, m, a, d*1.02, .46, -.12, .3); n(metal, m - 12, a, d, .30, .15, .25); n(cuerdas, m + (12 if k >= 8 else 0), a, d, .32, .25, .35)
        elif tipo == 'sigilo':
            n(bajo, BAJOS[c] + 12, 0, .5, .42, 0, .1); n(bajo, BAJOS[c] + 12, 2.5, .4, .30, 0, .1)
            for a in (.5, 1.5, 2.5, 3.5): g(platillo_cerrado(.5), a, .20, .3)
            g(madera(900, .05), 1, .18, -.3, .3); g(madera(760, .05), 3, .18, -.3, .3)
            for q, a in COMICO[c]: n(pizz, nota(q) + 12, a, .5, .50, .1, .2)
        elif tipo == 'marcha':
            for a, v in ((0, 1), (1, .7), (1.5, .35), (1.75, .35), (2, .9), (3, .7), (3.25, .35), (3.5, .35), (3.75, .4)): g(caja(.7), a, .22*v, .1, .15)
            for a in (0, 2): g(bombo(.7), a, .34); n(bajo, BAJOS[c] + 12, a, .8, .42, 0, .05)
            for q, a in COMICO[c]: n(pizz, nota(q) + 12, a, .5, .48, -.1, .15); n(clarinete, nota(q) + 12, a, .42, .22, .2, .2)
            if c % 2 == 1:
                for q, a, d in TEMA[c][:3]: n(flauta, nota(q) + 12, a, d*.7, .16, -.25, .35)
        elif tipo == 'entrena':
            for a in (0, 1, 2, 3): g(bombo(.8), a, .48)
            for a in (1, 3): g(caja(.8), a, .40, .1, .25)
            for a in np.arange(0, 4, .5): n(bajo, BAJOS[c] + (12 if a % 1 else 0), float(a), .45, .56, 0, .04); g(platillo_cerrado(.6), float(a) + .0, .20, .3)
            for a in (0, .75, 1.5, 2.5, 3): [n(chip, m, a, .4, .17, .2, .2) for m in A]
            for q, a, d in TEMA[c]: n(chip, nota(q), a, d, .34, -.15, .3, ancho=.5); n(cuerdas, nota(q), a, d, .22, .2, .3)
        elif tipo == 'calma':
            for j, m in enumerate(voces(ACORDES[c], 50, 4)): n(punteo, m, j*.5, 2.5, .42, -.15 + .1*j, .3)
            n(punteo, A[1] + 12, 2.5, 1.2, .26, .2, .4); n(punteo, A[2], 3.25, 1, .24, .1, .4); n(bajo, BAJOS[c] + 12, 0, 2, .26, 0, .1)
            for m in A: n(cuerdas, m, 0, 4, .12, .1, .5)
        elif tipo == 'nana':
            for m, a in ((A[0], 0), (A[2], 1), (A[1], 2)): n(marimba, m + 12, a, 1.2, .40, .15, .4)
            n(pizz, BAJOS[c] + 24, 0, .8, .30, -.1, .2)
            for q, a, d in (NANA[:3] if c % 2 == 0 else NANA[3:]): m = nota(q); m = min((x for x in range(m - 3, m + 4) if x % 12 in [y % 12 for y in A]), key=lambda x: abs(x - m)); n(campana, m + 12, a, d, .14, .1, .5); n(flauta, m, a, d, .20, -.15, .5)
        elif tipo == 'llanto':
            for m in A: n(cuerdas, m, 0, 4, .34, .1, .5)
            n(cuerdas, BAJOS[c] + 24, 0, 4, .30, -.2, .4)
            for q, a, d in TEMA[c][:3]: n(clarinete, nota(q), a, d*1.1, .22, .15, .5)
        k += 1

def al_video(e):
    """Del segundo del clip al del video: en los golpes grandes la cámara lenta corre lo que viene después."""
    def f(t):
        v = t
        for a, d in sorted(e.get('lento', ()), reverse=True):
            if t > a: v = a + (t - a)/.18 if t < a + .18*d else v + .82*d
        return v
    return f
def pista(video):
    import comando_video as V
    G = V.guiones(V.tiempos())[video]; T_ = V.tiempos(); d = [V.cuadros_de(e)/V.FPS for e in G]; t0 = np.concatenate([[0], np.cumsum(d)]); total = float(t0[-1]); S, M = Mezcla(total + .4, False), Mezcla(total + .4, False)
    for i, e in enumerate(G):
        f = al_video(e)
        def p(x, t, v=.5, lado=0.0, eco=.16):
            a = f(t)
            if -.02 < a < d[i] - .03:
                a = max(0.0, a); q = int((d[i] - a + (.7 if i == len(G) - 1 or G[i + 1]['clip'] not in V_CALLA else .12))*SR); x = np.asarray(x)[:q].copy(); m = min(int(.05*SR), len(x)); x[-m:] *= np.linspace(1, 0, m); S.poner(x, float(t0[i]) + a, v, lado, eco)
        efectos(p, e['clip'], T_)
    j = {}; [j.setdefault(e['clip'], i) for i, e in enumerate(G)]; s = lambda c, x=0.0: float(t0[j[c]]) + x; z = lambda c: float(t0[j[c] + 1])
    if video == 'ataques':
        M.poner(redoble(1.9, .06, .7), s('Te_vio') - 1.95, .22); musica(M, 0, s('Te_vio'), 'marcha', .75); musica(M, s('Combo_de_combate'), s('Emboscada'), 'pelea', .50); musica(M, s('Emboscada', 2.40), s('Salto_de_lince'), 'pelea', .50); musica(M, s('Salto_de_lince'), s('Salto_de_lince', 1.0), 'pelea', .44); musica(M, s('Salto_de_lince') + 2.2, s('Furia_de_lince'), 'pelea', .50); musica(M, s('Furia_de_lince', 1.10), s('Saludo'), 'pelea', .52)
    else:
        musica(M, 0, z('Idle_loop'), 'marcha', .75); musica(M, s('Carta_de_mama', 3.7), s('Carta_de_mama', 5.5), 'llanto', .8); musica(M, s('Carta_de_mama', 7.0), z('Carta_de_mama'), 'marcha', .45); musica(M, s('Pasa_revista'), z('Pasa_revista'), 'marcha', .60); musica(M, s('Armonica', 1.08), s('Armonica', 6.0), 'calma', .42); musica(M, s('Flexiones'), s('Flexiones', 4.55), 'entrena', .48); musica(M, s('Sombra'), s('Sombra', 2.6), 'entrena', .50); musica(M, s('Sombra', 2.9), z('Sombra'), 'sigilo', .55)
        musica(M, s('Mariposa'), s('Mariposa', 2.5), 'sigilo', .70); musica(M, s('Mariposa', 3.3), s('Mariposa', 4.9), 'nana', .95); musica(M, s('Curita'), s('Curita', 3.75), 'sigilo', .62); musica(M, s('Curita', 5.1), s('Curita', 7.3), 'nana', .85); musica(M, s('Mantita'), z('Mantita'), 'nana', .80); musica(M, s('Correr_loop'), z('Correr_loop'), 'pelea', .46); musica(M, s('Acechar_loop'), z('Acechar_loop'), 'sigilo', .75); musica(M, s('Rodar'), z('Golpe_fuerte'), 'pelea', .42); musica(M, s('Victoria'), s('Victoria', 2.3), 'epica', .55); musica(M, s('Victoria', 2.5), s('Victoria', 4.5), 'nana', .8); musica(M, s('Muerte', .9), total, 'llanto', .85)
    ir = respuesta_sala(1.1, .5, 9); out = []
    for Z in (S, M): moj = np.array([signal.oaconvolve(Z.envio[c], ir[c])[:Z.n] for c in range(2)]); out.append(Z.seco + moj*.9)
    sfx, mus = out; e = paso_bajo(np.abs(sfx).max(0), 6); du = 1/(1 + np.clip(e, 0, 1)*2.2); x = sfx*.92 + mus*du*.95; n = int(total*SR); x = x[:, :n]; t = np.arange(n)/SR; x = x*np.minimum(1, (total - t)/.7).clip(0, 1); return dominar(paso_alto(x, 35), -17.0, .86)
V_CALLA = ('Emboscada', 'Armonica', 'Mantita')          # antes de estas escenas se corta el eco

def junta(video, salida, crf=21):
    import comando_video as V
    G = V.guiones(V.tiempos())[video]; l = f'{V.OUT}/{video}.txt'; open(l, 'w').writelines(f"file '{V.OUT}/{video}_{i:02d}.mp4'\n" for i in range(len(G))); w = f'{V.OUT}/{video}.wav'; x = pista(video); guardar(x, w); tmp = salida.replace('.mp4', '.tmp.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', l, '-i', w, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', str(crf), '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', tmp], check=True); os.replace(tmp, salida); print(salida, round(x.shape[1]/SR, 2), 's', round(os.path.getsize(salida)/1e6, 1), 'MB')

if __name__ == '__main__':
    if sys.argv[1] in ('ataques', 'vida'): guardar(pista(sys.argv[1]), sys.argv[2])
    else:
        import comando_video as V
        Z = Mezcla(11, False); efectos(lambda x, t, v=.5, lado=0.0, eco=.16: Z.poner(np.asarray(x), t, v, lado, eco), sys.argv[1], V.tiempos()); guardar(Z.seco, sys.argv[2])
