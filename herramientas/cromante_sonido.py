"""Los sonidos de Cromante, todos sintetizados: su vocecita, los colores que le corren por la piel (cada elemento con su timbre), los hechizos y a Chispa.

    python3 herramientas/cromante_sonido.py [nombre nombre...]          (en juego3d/mascotas/cromante/sonidos/*.ogg)
"""
import math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); sys.path.insert(0, os.path.join(AQUI, 'audio'))
from sinte import *
from efectos import mix, T, sen, barrido, soplido, golpe_seco, metalico, chispas, crepitar, voz, sala
import ardilla_sonido as A
from ardilla_sonido import pico, env, pop, glup, boing, tin, fuu, ras, pum, tobogan, zumbido, cachetada, globo
SAL = os.path.join(os.path.dirname(AQUI), 'juego3d/mascotas/cromante/sonidos'); S = {}
def en(*P):          # (sonido, segundo, volumen)...
    n = max(int(a*SR) + len(x) for x, a, _ in P); y = np.zeros(n)
    for x, a, v in P: i = int(a*SR); y[i:i + len(x)] += x*v
    return y
def son(f): S[f.__name__.strip('_')] = f; return f
def camp(q, d=.3, v=.7): return pico(campana(frec(nota(q)), d, v))
def mari(q, d=.25, v=.8): return pico(marimba(frec(nota(q)), d, v))
def fila(notas, paso, inst=camp, v=1.0, cae=0.0): return en(*[(inst(q), i*paso, v*(1 - cae*i/len(notas))) for i, q in enumerate(notas)])
def hab(f0, f1, seg, voc, vib=.0, ronco=.0, curva=1.0):          # su voz: chiquita, redonda y con un silbidito encima
    n, t = T(seg); x = pico(voz(f0, f1, seg, voc, vib, ronco, curva)); y = sen(barrido(seg, f0*2, f1*2, curva)*(1 + .012*np.sin(2*np.pi*6*t)))*np.clip(np.minimum(t/.02, 1)*np.minimum((seg - t)/.05, 1), 0, 1); return pico(x + .22*y)
def fuego(seg, a=.02, c=.5, bajo=1.0): n, t = T(seg); x = paso_banda(ruido(n), 90, 900)*1.6*bajo + paso_banda(ruido(n), 900, 5200)*.45; m = .7 + .3*np.interp(t, np.linspace(0, seg, max(4, int(seg*22))), np.random.default_rng(3).uniform(-1, 1, max(4, int(seg*22)))); return pico(x*m*np.minimum(t/a, 1)*np.exp(-t/c) + .5*crepitar(seg, 80, 1.0)[:n]*np.exp(-t/(c*1.4)))
def arco(seg, f=95, dens=1.0):          # zumbido de electricidad
    n, t = T(seg); r = np.random.default_rng(8); g = np.interp(t, np.linspace(0, seg, max(4, int(seg*60))), r.uniform(.2, 1, max(4, int(seg*60)))); s = np.sign(np.sin(2*np.pi*f*t))*.5 + sen(np.full(n, f*7.02))*.2; return pico((paso_banda(s, 200, 5000) + paso_banda(ruido(n), 1800, 9000)*.8*dens)*g)
def trueno(seg=.9, dur=.16):
    n, t = T(seg); r = np.random.default_rng(5); g = np.interp(t, np.linspace(0, seg, int(seg*110)), r.uniform(0, 1, int(seg*110))**2); a = paso_banda(ruido(n), 700, 12000)*np.exp(-t/.030)*2.2 + paso_banda(ruido(n), 400, 7000)*np.exp(-t/dur)*g*1.6 + paso_bajo(ruido(n), 240)*np.exp(-t/.30)*2.4; z = sen(barrido(seg, 2600, 120, .35))*np.exp(-t/.05)*.7; return pico(np.tanh((a + z)*1.5))
def giro_(seg, hz0, hz1, f0=900, f1=2600): n, t = T(seg); f = barrido(seg, hz0, hz1); w = (.5 + .5*np.sin(2*np.pi*np.cumsum(f)/SR))**2.2; return pico(paso_banda(ruido(n), f0, f1)*w + .25*sen(f0*.8*(1 + .12*w))*w)
def chapoteo(k=0): r = np.random.default_rng(20 + k); return pico(en((pop(260 + 60*k, .10), 0, .8), (pico(paso_banda(ruido(int(.12*SR), 30 + k), 500, 3800)*env(int(.12*SR), .002, .03)), .004, .7), *[(pop(r.uniform(500, 1300), .05), r.uniform(.03, .22), r.uniform(.12, .34)) for _ in range(6)]))

# --- los colores
@son
def tinte_fuego(): return sala(en((fila(('C4', 'E4', 'G4', 'C5', 'E5'), .075, mari), 0, .8), (fuego(.75, .25, .35), .05, .55), (fuu(.6, 260, 1500, .7), 0, .35)), .6, .15)
@son
def tinte_hielo(): return sala(en((fila(('G6', 'E6', 'C7', 'B6', 'G6', 'E7'), .070, camp, 1, .3), 0, .75), (chispas(.8, 16, 4500, 10000, .5), .05, .30), (fuu(.6, 2600, 5200, .5), 0, .22)), .9, .25)
@son
def tinte_rayo(): return sala(en((arco(.50, 120), 0, .45), (pico(chip(frec(nota('E5')), .06, .8)), .05, .4), (pico(chip(frec(nota('A5')), .06, .8)), .14, .45), (pico(chip(frec(nota('E6')), .10, .8)), .23, .5), (crepitar(.5, 60, 1.0), 0, .35)), .5, .12)

# --- gestos chicos
@son
def lamida(): n, t = T(.16); return en((pico(paso_banda(ruido(n), 900, 4200)*np.sin(np.pi*t/.16)**2*(.5 + .5*np.sin(2*np.pi*34*t))), 0, .8), (pop(620, .055), .10, .5))
@son
def ojos(): return en(*[(pico(golpe_seco(900 + 160*i, 620, .020, .5, 5000)), .030*i, .8 - .1*i) for i in range(5)], (tobogan(700, 1050, .15, .0), .0, .10))
@son
def paso_1(): return en((pop(230, .06), 0, .8), (pico(golpe_seco(150, 90, .06, .8, 1300)), 0, .5), (pop(520, .03), .055, .16))
@son
def paso_2(): return en((pop(265, .06), 0, .8), (pico(golpe_seco(165, 95, .06, .8, 1400)), 0, .5), (pop(560, .03), .05, .16))
@son
def salto(): return en((boing(230, 560, .16), 0, .7), (fuu(.26, 500, 2300), .02, .45), (hab(620, 860, .13, 'uo'), .03, .35))
@son
def aterriza(): return en((pum(140, 58, .20, 1000), 0, .9), (paso_1(), .015, .5), (ras(.10, 900), .02, .25))
@son
def golpe_recibido(): return en((cachetada(), 0, .7), (pum(180, 70, .16), 0, .5), (hab(900, 480, .20, 'aou', .05), .03, .8), (chapoteo(1), .04, .4))
@son
def ko(): return sala(en((hab(760, 300, .62, 'aouu', .06, .1), .02, .8), (tobogan(900, 260, .75, .06, 7), .05, .28), (fila(('E5', 'C5', 'A4', 'E4'), .15, mari, 1, .4), .10, .35)), .7, .16)
@son
def levantarse(): return sala(en((fila(('E4', 'A4', 'C5', 'E5', 'A5'), .090, mari), .05, .55), (glup(), .0, .5), (tobogan(300, 760, .5, .03), .05, .20), (hab(420, 640, .24, 'uao'), .52, .6)), .7, .18)
@son
def sacude(): n, t = T(.42); return pico(paso_banda(ruido(n), 500, 3600)*np.abs(np.sin(np.pi*17*t))**1.5*np.sin(np.pi*t/.42) + .25*paso_banda(voz(560, 520, .42, 'uouo', .10), 300, 2500))
@son
def aturdido_loop():
    n, t = T(1.6); y = .5*sen(520*(1 + .16*np.sin(2*np.pi*t/1.6*2)))*(.6 + .4*np.sin(2*np.pi*t/1.6*2 + 1)); y = pico(y)*.35
    for i in range(8): x = camp(('C6', 'E6', 'G6', 'E6', 'A6', 'E6', 'G6', 'E6')[i], .12, .5); a = int(i*.2*SR); x = x[:int(1.0*SR)]*np.exp(-np.arange(min(len(x), int(1.0*SR)))/SR/.18); idx = (a + np.arange(len(x))) % n; np.add.at(y, idx, x*.30)
    return y
@son
def recoger(): return en((pop(480, .07), 0, .7), (fila(('G5', 'C6', 'E6'), .055), .02, .6))
@son
def traga(): return en((glup(), 0, 1.0), (hab(520, 660, .10, 'mu'.replace('m', 'u')), .20, .22))
@son
def victoria(): return sala(en((fila(('C5', 'E5', 'G5'), .10, mari), 0, .7), (en(*[(camp(q, .5), 0, .5) for q in ('C6', 'E6', 'G6')]), .32, .8), (en(*[(mari(q, .5), 0, .5) for q in ('C5', 'G5')]), .32, .7), (hab(700, 1050, .30, 'ua', .04), .32, .5), (chispas(1.0, 22, 3500, 9500, .5), .30, .28)), 1.0, .22)
@son
def alegria(): return sala(en(*[(hab(720 + 90*(i % 2), 900 + 120*(i % 2), .10, 'ui'), .19*i, .55) for i in range(6)], (fila(('G5', 'C6', 'A5', 'C6', 'G5', 'E6'), .19, camp), .02, .35), (fila(('C5', 'G4', 'C5', 'G4', 'C5', 'G4'), .19, mari), 0, .35)), .6, .16)
@son
def enojo(): return en((hab(300, 420, .55, 'ueoe', .02, .5), 0, .75), (globo(.40, 300, 620), .05, .25), (arco(.5, 70, .3), .05, .12))
@son
def siseo(): n, t = T(.55); return pico(paso_banda(ruido(n), 2600, 9500)*np.minimum(t/.05, 1)*np.minimum((.55 - t)/.18, 1)*(.8 + .2*np.sin(2*np.pi*31*t)) + .30*paso_banda(voz(340, 300, .55, 'ae', .03, .8), 300, 3000))
@son
def miedo(): n, t = T(.9); return en((hab(1150, 1400, .20, 'ii', .06), 0, .7), (pico(paso_banda(voz(780, 700, .9, 'iuiu', .10), 300, 4000)*(.5 + .5*np.sign(np.sin(2*np.pi*19*t)))*np.exp(-t/.5)), .16, .38), *[(pop(900, .03), .30 + .052*i, .10) for i in range(12)])
@son
def tristeza(): return sala(en((hab(620, 400, .85, 'uuou', .05), .10, .8), (hab(470, 330, .60, 'ouu', .06), 1.05, .6), (fila(('A5', 'G5', 'E5'), .42, camp, 1, .3), .10, .22)), .9, .20)
@son
def curiosidad(): return en((hab(480, 780, .26, 'uuo', 0, 0, 1.8), 0, .8), (fila(('E5', 'B5'), .11, mari), .05, .30))
@son
def sorpresa(): return en((hab(620, 1200, .24, 'oa'), 0, .8), (boing(240, 760, .18), 0, .5), (camp('E6', .2), .03, .3), (camp('B6', .2), .09, .3))
@son
def dormir_loop():
    n, t = T(3.2); u = t/3.2; a = np.clip(np.sin(2*np.pi*u - np.pi/2)*.5 + .5, 0, 1); x = paso_banda(np.tile(ruido(n//2 + 1, 6), 2)[:n], 250, 900)*a**2*.5; s = sum(np.sin(2*np.pi*62*k*t + k)/k for k in range(1, 14)); x = pico(x)*.5 + pico(paso_banda(s, 120, 1100)*(.5 + .5*np.sin(2*np.pi*20*t)))*np.clip(np.sin(2*np.pi*(u - .18)), 0, 1)**1.5*.30; f = int(.05*SR); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f); return x
@son
def bostezo(): return en((hab(420, 700, .42, 'uao'), 0, .7), (hab(700, 330, .55, 'aaou', .03), .38, .8), (lamida(), 1.05, .4))
@son
def afecto(): n, t = T(1.5); return sala(en((pico(paso_banda(sum(np.sin(2*np.pi*88*k*t)/k for k in range(1, 12)), 120, 1500)*(.5 + .5*np.sin(2*np.pi*25*t))*np.sin(np.pi*t/1.5)**.6), 0, .45), (hab(560, 760, .30, 'uou'), .15, .55), (hab(640, 520, .34, 'ouu'), .75, .5), (fila(('E6', 'G6', 'C7'), .16, camp), .50, .20)), .6, .15)
@son
def zumbido_(): n, t = T(1.7); return pico(zumbido(1.7, 235)*(.35 + .65*np.sin(np.pi*t/1.7)))
@son
def cabezazo(): return en((tin(2637, .4), 0, .7), (pop(720, .05), 0, .6), (zumbido(.22, 330), .02, .30), (hab(700, 520, .13, 'uo'), .06, .5))
@son
def hipo(): return en((hab(620, 980, .07, 'ui'), 0, .8), (pop(300, .07), .05, .5), (fuu(.25, 900, 400), .08, .25))

# --- la lengua
@son
def apunta(): return en((ojos(), 0, .7), (globo(.12, 380, 520), .08, .22))
@son
def lengua_sale(): return en((fuu(.13, 800, 5200, .3), 0, .8), (pico(A.estira(.11, 240, 900)), 0, .35), (pop(420, .05), 0, .6))
@son
def lengua_pega(): return sala(en((cachetada(), 0, .8), (pop(300, .12), 0, .9), (chapoteo(2), .01, .8), (pum(170, 70, .16), 0, .5)), .3, .10)
@son
def lengua_vuelve(): return en((tobogan(320, 1500, .15, 0, 7, 1.6), 0, .55), (fuu(.16, 3600, 900, .6), 0, .5), (chapoteo(3), .02, .3))

# --- brasa
@son
def infla(): n, t = T(.58); return en((pico(paso_banda(ruido(n), 500, 2600)*np.linspace(.15, 1, n)), 0, .35), (globo(.56, 210, 560), .0, .45), (pico(paso_bajo(ruido(n), 260)*np.linspace(0, 1, n)**1.5*(.7 + .3*np.sin(2*np.pi*27*t))), 0, .55))
@son
def brasa_escupe(): return sala(en((pop(240, .11), 0, .8), (hab(520, 330, .12, 'uo', 0, .3), 0, .4), (fuego(.8, .01, .28), .0, .9), (fuu(.45, 500, 3200, .25), 0, .55)), .5, .12)
@son
def brasa_impacto(): return sala(en((pum(120, 34, .75, 1100), 0, 1.0), (fuego(1.3, .004, .34), 0, .95), (pico(np.tanh(paso_bajo(ruido(int(.5*SR)), 700)*env(int(.5*SR), .002, .10)*3)), 0, .6), (crepitar(1.3, 90, 1.0), .05, .40)), 1.0, .20)
@son
def brasa_arde(): n, t = T(2.5); return pico((paso_banda(ruido(n), 160, 1500)*.7*(.7 + .3*np.sin(2*np.pi*3.1*t + np.sin(2*np.pi*1.7*t))) + crepitar(2.5, 46, 1.4)[:n])*np.minimum(t/.1, 1)*np.minimum((2.5 - t)/1.1, 1).clip(0, 1))

# --- copo
@son
def copo_forma(): return sala(en((fila(('C6', 'G6', 'E7', 'C7', 'G7'), .085, camp), 0, .55), (chispas(.55, 30, 5000, 11000, .6), 0, .40), (giro_(.56, 3, 16, 1500, 5200), 0, .35), (pico(crepitar(.5, 110, 1.0)), 0, .22)), .8, .22)
@son
def copo_lanza(): return sala(en((giro_(.95, 17, 13, 1100, 4200)*np.concatenate([np.linspace(1, .25, int(.55*SR)), np.linspace(.25, .8, int(.95*SR) - int(.55*SR))]), 0, .8), (fuu(.25, 700, 4200, .3), 0, .6), (camp('B6', .4), .02, .25)), .6, .14)
@son
def copo_corta(): return sala(en((pico(metalico(2350, .5, (1, 1.52, 2.31, 3.6, 5.1), 9)), 0, .5), (pico(crepitar(.22, 260, 1.4)), 0, .6), (golpe_seco(420, 180, .10, .9, 7000), 0, .6), *[(tin(f, .4), .03 + .035*i, .16) for i, f in enumerate((3136, 4186, 3520, 4699))]), .7, .18)
@son
def copo_vuelve(): return sala(en((tin(2637, .8), 0, .7), (fila(('E7', 'C7', 'G6'), .10, camp, 1, .3), .10, .35), (hab(620, 800, .16, 'uo'), .10, .35), (chispas(.7, 14, 5000, 10000, .5), .30, .25)), .9, .25)

# --- centella
@son
def centella_carga(): n, t = T(.54); return en((arco(.54, 100)*np.linspace(.25, 1, n), 0, .7), (tobogan(260, 1500, .54, .02, 30, 1.6), 0, .20), (crepitar(.54, 90, 1.0), 0, .4))
@son
def centella(): return sala(en((trueno(.95), 0, 1.0), (arco(.38, 130), .02, .5), (pum(150, 40, .5, 1600), 0, .6), (pico(chip(frec(nota('E6')), .05, .8)), 0, .25)), 1.1, .22)
@son
def centella_salta(): return sala(en((trueno(.45, .08), 0, .9), (arco(.42, 150), .03, .6)), .5, .14)

# --- prisma
@son
def prisma_junta():
    n, t = T(1.0); r = pico(sum(sen(barrido(1.0, f, f*2, 1.3)*(1 + .004*k)) for k, f in enumerate((262, 330, 392, 264, 523))))*np.linspace(.05, 1, n)**1.6
    return sala(en((r, 0, .45), (fila(('C5', 'E5', 'G5', 'C6', 'E6', 'G6', 'C7'), .125, camp), 0, .45), (platillo_inverso(.95, .8), .02, .30), (chispas(1.0, 40, 3000, 10000, .5), 0, .25)), .8, .20)
@son
def prisma_rayo():
    n, t = T(1.42); r = np.random.default_rng(2); y = np.zeros(n)
    for m in ('C4', 'G4', 'C5', 'E5', 'G5', 'B5'):
        for k in range(4): f = frec(nota(m))*(1 + r.uniform(-.006, .006)); y += np.mod(f*t + r.uniform(), 1)*2 - 1
    y = paso_banda(y, 180, 6500)*(.80 + .20*np.sin(2*np.pi*13*t)); ar = np.zeros(n)
    for i in range(17): x = camp(('C6', 'E6', 'G6', 'B6', 'C7', 'E7', 'G6', 'D7')[i % 8], .10, .7)[:int(.5*SR)]; a = int(i*.081*SR); m_ = min(len(x), n - a); ar[a:a + m_] += x[:m_]
    e = np.minimum(t/.012, 1)*np.minimum((1.42 - t)/.10, 1).clip(0, 1); return sala(pico(np.tanh(pico(y)*1.5)*.62 + pico(ar)*.32 + pico(paso_banda(ruido(n), 1500, 9000))*.16)*e, .7, .16)
@son
def prisma_estalla(): return sala(en((pum(130, 32, .9, 1500), 0, .9), (pico(np.tanh(paso_banda(ruido(int(.7*SR)), 300, 8000)*env(int(.7*SR), .002, .11)*2)), 0, .55), (en(*[(camp(q, .9), 0, .5) for q in ('C5', 'G5', 'C6', 'E6', 'G6', 'C7')]), .01, .75), (chispas(1.6, 60, 3000, 11000, .6), .05, .35), *[(chapoteo(4 + i), .22 + .085*i, .55 - .05*i) for i in range(6)]), 1.4, .28)

# --- esconderse, volver, estornudar
@son
def camufla(): return sala(en((tobogan(1700, 320, .62, .03, 9), 0, .28), (fila(('E7', 'C7', 'A6', 'F6', 'D6', 'A5'), .075, camp, 1, .5), 0, .45), (pico(A.hojas(.75, 14)), 0, .22), (fuu(.6, 4200, 700, .4), 0, .30)), .8, .24)
@son
def reaparece(): return sala(en((pop(330, .12), 0, .8), (fuu(.25, 500, 3400, .3), 0, .4), (en((mari('G5', .2), 0, .6), (camp('G5', .2), 0, .4)), .04, .7), (en(*[(mari(q, .5), 0, .5) for q in ('C6', 'E6')], *[(camp(q, .5), 0, .4) for q in ('C6', 'E6', 'G6')]), .20, .9), (hab(640, 620, .10, 'aa'), .04, .5), (hab(840, 900, .26, 'aa', .03), .20, .7), (chispas(.8, 22, 3500, 9500, .5), .20, .30)), .8, .20)
def ah(f0, f1, seg): return pico(hab(f0, f1, seg, 'aa', 0, .15) + .6*pico(paso_banda(ruido(int(seg*SR)), 900, 4500)*np.linspace(.2, 1, int(seg*SR))))
@son
def ah_1(): return ah(430, 520, .17)
@son
def ah_2(): return ah(500, 640, .20)
@son
def ah_3(): return ah(580, 860, .24)
@son
def chis(): return sala(en((A.achis(), 0, 1.0), *[(chapoteo(10 + i), .16 + .055*i, .50 - .05*i) for i in range(6)], (fila(('C6', 'G6', 'E6'), .05, camp), .05, .18)), .5, .14)


if __name__ == '__main__':
    os.makedirs(SAL, exist_ok=True); que = sys.argv[1:] or list(S)
    for q in que:
        try: x = np.asarray(S[q](), float)
        except Exception as e: print('\n!!', q, e); continue
        x = x; x = paso_alto(x, 40) if not q.endswith('_loop') else x
        if not q.endswith('_loop'):
            i = np.nonzero(np.abs(x) > np.abs(x).max()*10**(-50/20))[0]; x = x[:i[-1] + 1].copy(); f = min(int(.03*SR), len(x)); x[-f:] *= np.linspace(1, 0, f)
        x = np.tanh(x/np.abs(x).max()*1.35)/np.tanh(1.35)*.92; guardar(x, os.path.join(SAL, q + '.ogg')); print(f'{q} {len(x)/SR:.2f}', end='  ', flush=True)
    print(len(que), 'sonidos')
