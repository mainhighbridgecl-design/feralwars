"""Los sonidos de Zarpamiel, todos sintetizados: su voz (ronca, chica y con mal genio), los siseos de Bufanda, las garras, la tierra y la miel.

    python3 herramientas/zarpamiel_sonido.py [nombre nombre...]          (en juego3d/mascotas/zarpamiel/sonidos/*.ogg)
"""
import math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); sys.path.insert(0, os.path.join(AQUI, 'audio'))
from sinte import *
from efectos import mix, T, sen, barrido, soplido, golpe_seco, metalico, chispas, crepitar, voz, sala
import ardilla_sonido as A
from ardilla_sonido import pico, env, pop, glup, boing, tin, fuu, ras, pum, tobogan, zumbido, globo
from ardilla_sonido import cachetada as palma
from cromante_sonido import en, camp, mari, fila, giro_, chapoteo
SAL = os.path.join(os.path.dirname(AQUI), 'juego3d/mascotas/zarpamiel/sonidos'); S = {}
def son(f): S[f.__name__.strip('_')] = f; return f

# ------------------------------------------------------------------ su voz: un gruñido chico pero con todo el pecho. Abajo, la misma nota a la mitad y picada
def gr(f0, f1, seg, voc='uoa', ronco=.6, curva=1.0, pica=27, fuerza=1.6, aire=.25, sube=.03, baja=.08):          # lo ronco sale de la nota de abajo y de lo picado, no de ruido: con ruido suena a lluvia
    n, t = T(seg); r = np.random.default_rng(int(f0*7 + f1)); te = np.interp(t, np.linspace(0, seg, max(4, int(seg*70))), r.uniform(-1, 1, max(4, int(seg*70))))
    a = pico(voz(f0, f1, seg, voc, .02, .035, curva)); b = pico(voz(f0*.5, f1*.5, seg, voc, .02, .05, curva)); p = 1 - .62*ronco*(.5 + .5*np.sin(2*np.pi*(pica*t + .35*np.sin(2*np.pi*3.3*t)) + 1.4*ronco*te))
    x = np.tanh((a*.72 + b*(.35 + .55*ronco))*p*fuerza*1.25) + .30*aire*ronco*pico(paso_banda(ruido(n), 600, 2600))*p; return pico(paso_bajo(x, 4600)*np.clip(np.minimum(t/sube, 1)*np.minimum((seg - t)/baja, 1), 0, 1))
def sis(seg, a=.04, c=.15, f0=3000, f1=9800, tiembla=0.0, hz=17):          # Bufanda
    n, t = T(seg); return pico(paso_banda(ruido(n), f0, f1)*np.minimum(t/a, 1)*np.clip((seg - t)/c, 0, 1)*(1 - tiembla*(.5 + .5*np.sin(2*np.pi*hz*t))))
def tierra(seg, dens=60, c=.5, bajo=1.0): n, t = T(seg); return pico((paso_banda(ruido(n), 120, 900)*1.2*bajo + paso_banda(ruido(n), 900, 4200)*.45)*np.exp(-t/c) + .55*crepitar(seg, dens, 1.4)[:n]*np.exp(-t/(c*1.5)))
def shing(f=2900, seg=.30, v=1.0): return pico(metalico(f, seg, (1, 1.34, 1.79, 2.41, 3.2), 5))*v
def zarpa(seg=.17, f0=600, f1=4600, brillo=.30): return en((fuu(seg, f0, f1, .35), 0, .9), (fuu(seg*.8, f0*.4, f1*.4, .4), .01, .5), (shing(3300, .16), .02, brillo))
def tajo(k): r = np.random.default_rng(40 + k); n = int(.16*SR); return en((pico(paso_banda(ruido(n, 50 + k), 1100, 7500)*env(n, .001, .028)), 0, .85), (pum(190 - 14*k, 74, .13, 1500), 0, .75), (shing(2500 + 420*k, .13), .004, .26), *[(pico(paso_banda(ruido(int(.05*SR), 60 + k + i), 2200, 8000)*env(int(.05*SR), .001, .012)), .018*(i + 1), .42) for i in range(2)], (pop(r.uniform(300, 420), .05), .01, .25))
def lamida(seg=.19, f=900): n, t = T(seg); return en((pico(paso_banda(ruido(n), f, 4200)*np.sin(np.pi*t/seg)**2*(.45 + .55*np.sin(2*np.pi*31*t))), 0, .8), (glup(), seg*.72, .35), (pop(560, .055), seg*.80, .40))
def pasito(f, k): return en((pum(f, f*.55, .075, 900), 0, .8), (pico(golpe_seco(f*1.4, f*.8, .05, .8, 1500)), 0, .35), *[(tin(2600 + 300*i + 90*k, .035), .008 + .009*i, .07) for i in range(3)])

# --- de todos los días
@son
def cuello(): return en(*[(pico(golpe_seco(1500 - 240*i, 700, .018, .8, 6500)), a, v) for i, (a, v) in enumerate(((0, .9), (.035, .7), (.085, 1.0), (.115, .5)))])
@son
def grunie(): return gr(120, 150, .62, 'uou', .85, 1, 24, 1.8, .2, .08, .16)
@son
def olfatea_corto(): return en(*[(pico(soplido(.10, 700, 2600, .3)), a, v) for a, v in ((0, .7), (.13, 1.0))])
@son
def olfatea(): return en(*[(pico(soplido(d, 700, 2900, .3)), a, v) for a, d, v in ((0, .09, .7), (.13, .09, .8), (.26, .09, .8), (.44, .22, 1.0))], (gr(150, 190, .20, 'u', .5), .72, .35))
@son
def paso_1(): return pasito(150, 0)
@son
def paso_2(): return pasito(172, 1)
@son
def salta(): return en((fuu(.24, 400, 2300), 0, .5), (boing(150, 340, .15), 0, .40), (gr(230, 330, .15, 'uo', .5), .01, .65))
@son
def aterriza(): return en((pum(130, 48, .24, 1000), 0, 1.0), (tierra(.26, 40, .09), .01, .5), (ras(.10, 1400), .015, .22))
@son
def golpe_recibido(): return en((palma(), 0, .65), (pum(170, 60, .18), 0, .7), (gr(300, 190, .22, 'aou', .6), .03, .85))
@son
def ofendido(): return en((gr(170, 260, .22, 'uo', .55, 1.6), 0, .8), (gr(210, 140, .38, 'aou', .9), .25, .7))
@son
def ko(): return sala(en((gr(280, 90, .78, 'aouu', .55), .02, .85), (tobogan(620, 180, .80, .06, 6), .06, .20), (fila(('E4', 'C4', 'A3', 'E3'), .17, mari, 1, .3), .12, .42)), .7, .16)
@son
def cae(): return sala(en((pum(110, 34, .42, 900), 0, 1.0), (tierra(.6, 50, .16), .01, .6), (gr(140, 95, .20, 'uo', .5), .03, .35)), .5, .14)
@son
def levanta(): return sala(en((fila(('C4', 'E4', 'G4', 'C5'), .11, mari), .05, .50), (gr(130, 260, .55, 'uoa', .6, 1.5), .05, .7), (tobogan(200, 520, .5, .03), .05, .14)), .6, .16)
@son
def sacude(): n, t = T(.50); return en((pico(paso_banda(ruido(n), 350, 2900)*np.abs(np.sin(np.pi*15*t))**1.4*np.sin(np.pi*t/.50)), 0, .9), (gr(230, 210, .50, 'uouo', .5)*np.abs(np.sin(np.pi*15*t)), 0, .35), (tin(1900, .12), .30, .12))
@son
def aturdido_loop():
    n, t = T(1.6); y = pico(.5*sen(390*(1 + .16*np.sin(2*np.pi*t/1.6*2)))*(.6 + .4*np.sin(2*np.pi*t/1.6*2 + 1)))*.38
    for i in range(8): x = camp(('A5', 'C6', 'E6', 'C6', 'F6', 'C6', 'E6', 'C6')[i], .12, .5); a = int(i*.2*SR); x = x[:int(1.0*SR)]*np.exp(-np.arange(min(len(x), int(1.0*SR)))/SR/.16); idx = (a + np.arange(len(x))) % n; np.add.at(y, idx, x*.28)
    return y
@son
def cachetada(): return sala(en((palma(), 0, 1.0), (pum(240, 90, .12), 0, .5), (gr(330, 260, .12, 'a', .5), .06, .45)), .25, .10)
@son
def zarpa_chica(): return zarpa(.12, 900, 5200, .35)
@son
def recoger(): return en((pop(360, .07), 0, .7), (fila(('E5', 'A5', 'C6'), .055), .02, .55), (gr(200, 270, .12, 'uo', .4), .05, .35))
@son
def victoria(): return sala(en((pum(120, 60, .3, 900), 0, .6), (fila(('C4', 'G4', 'C5', 'E5'), .095, mari), 0, .7), (en(*[(mari(q, .6), 0, .5) for q in ('C4', 'G4', 'C5', 'E5')]), .40, .95), (en(*[(camp(q, .5), 0, .5) for q in ('C5', 'G5', 'E6')]), .40, .5), (pum(110, 50, .4, 900), .40, .7), (gr(240, 380, .50, 'uaa', .7, .8), .20, .75)), .9, .20)
@son
def musculo(): return en((globo(.26, 260, 420), 0, .6), (globo(.20, 420, 330), .34, .5), (gr(180, 210, .16, 'u', .5), .02, .3))
@son
def alegria(): return sala(en(*[(gr(230 + 40*(i % 2), 330 + 60*(i % 2), .11, 'uo', .45), .20*i, .60) for i in range(6)], (fila(('C5', 'G4', 'E5', 'G4', 'C5', 'G5'), .20, mari), 0, .45)), .5, .14)
@son
def pisoton(): return en((pum(130, 45, .20, 900), 0, 1.0), (tierra(.22, 40, .07), 0, .5))
def rugido(seg, f0, f1, f2, ro=1.0):          # sube, se queda y se cae, con el pecho abajo
    n, t = T(seg); f = np.interp(t, (0, seg*.18, seg*.62, seg), (f0, f1, f1*.94, f2)); fa = 2*np.pi*np.cumsum(f*(1 + .035*np.sin(2*np.pi*31*t) + .02*np.sin(2*np.pi*7*t)))/SR; s = sum(np.sin(k*fa + .7*k*k)/k**.72 for k in range(1, 26)) + .9*sum(np.sin((k + .5)*fa)/(k + .5)**.7 for k in range(0, 14))
    fo = lambda c, w, v: v*paso_banda(s, c - w, c + w); y = fo(620, 230, 1.5) + fo(1250, 330, 1.0) + fo(2700, 600, .45) + paso_bajo(s, 320)*.55; aire = pico(paso_banda(ruido(n), 450, 3200))*.20*(.5 + .5*np.sin(fa)); pe = paso_bajo(ruido(n), 160)*2.2
    e = np.clip(np.minimum(t/(.09*seg + .02), 1), 0, 1)*np.clip((seg - t)/(.34*seg), 0, 1)**1.2; return pico(paso_bajo(np.tanh((pico(y)*1.3 + aire*ro + pe*.30)*1.7), 5200)*e*(.80 + .20*np.sin(2*np.pi*23*t)))
@son
def brama_corto(): return sala(rugido(.85, 150, 235, 120, .9), .5, .14)
@son
def siseo(): n, t = T(.62); return en((sis(.62, .05, .22), 0, .8), (gr(300, 260, .62, 'ae', .5), 0, .10))
@son
def siseo_miedo(): return en((sis(.24, .02, .06, 3600), 0, .9), (sis(1.6, .10, .6, 3800, 9000, .85, 15), .30, .45), (pico(voz(980, 1250, .20, 'ii', .06)), 0, .28))
@son
def siseo_corto(): return en((sis(.10, .01, .04, 3400), 0, .9), (sis(.16, .02, .09, 3800), .13, .7))
@son
def duda(): return gr(170, 250, .24, 'uo', .40, 1.8)
@son
def duda_2(): return en((gr(190, 170, .13, 'o', .40), 0, .7), (gr(180, 270, .22, 'uo', .40, 1.8), .17, .8))
@son
def tristeza(): return sala(en((gr(270, 170, .90, 'uuou', .30, 1, 9, 1.1), .05, .8), (gr(200, 140, .62, 'ouu', .35, 1, 9, 1.1), 1.00, .6), (soplido(.5, 300, 1200, .5), 1.15, .25), (fila(('E5', 'D5', 'B4'), .44, mari, 1, .3), .05, .30)), .8, .18)
@son
def sorpresa(): return en((gr(250, 470, .24, 'oa', .45), 0, .85), (boing(190, 620, .18), 0, .5), (camp('C6', .2), .03, .22), (sis(.12, .01, .05), .04, .3))
@son
def dormir_loop():          # ronca él, silba ella
    n, t = T(3.2); u = t/3.2; s = sum(np.sin(2*np.pi*50*k*t + k*1.3)/k**.8 for k in range(1, 18)); ro = pico(paso_banda(s, 90, 950)*(.45 + .55*np.sin(2*np.pi*18.75*t)))*np.clip(np.sin(2*np.pi*(u - .02)), 0, 1)**1.2*.62; ai = pico(paso_banda(np.tile(ruido(n//2 + 1, 6), 2)[:n], 260, 1100))*np.clip(np.sin(2*np.pi*(u - .02)), 0, 1)**2*.28
    si = pico(paso_banda(np.tile(ruido(n//2 + 1, 9), 2)[:n], 4200, 8200))*np.clip(np.sin(2*np.pi*(u - .52)), 0, 1)**2*.16 + pico(sen(np.full(n, 1960.)*(1 + .01*np.sin(2*np.pi*5*u))))*np.clip(np.sin(2*np.pi*(u - .54)), 0, 1)**3*.07; f = int(.04*SR); x = ro + ai + si; x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f); return x
@son
def bostezo(): return en((gr(170, 330, .50, 'uoa', .30, 1, 9, 1.1), 0, .8), (gr(330, 130, .62, 'aaou', .40, 1, 12, 1.2), .46, .85), (lamida(), 1.12, .4))
@son
def afecto(): n, t = T(1.6); return sala(en((pico(paso_banda(sum(np.sin(2*np.pi*64*k*t)/k for k in range(1, 14)), 90, 1200)*(.45 + .55*np.sin(2*np.pi*23*t))*np.sin(np.pi*t/1.6)**.6), 0, .60), (gr(200, 270, .30, 'uou', .30, 1, 12, 1.0), .15, .5), (gr(240, 180, .34, 'ouu', .30, 1, 12, 1.0), .80, .45), (fila(('C6', 'E6', 'G6'), .16, camp), .50, .16)), .5, .13)

# --- las garras
@son
def garras(): return en((shing(2700, .42), 0, .7), (shing(3450, .34), .035, .5), (ras(.12, 3200), 0, .25))
@son
def zarpa_1(): return zarpa(.17, 560, 4300, .30)
@son
def zarpa_2(): return zarpa(.17, 700, 5200, .30)
@son
def zarpa_3(): return en((zarpa(.22, 380, 3600, .35), 0, 1.0), (zarpa(.20, 520, 4600, .30), .025, .8))
@son
def tajo_1(): return tajo(0)
@son
def tajo_2(): return tajo(1)
@son
def tajo_3(): return tajo(2)
@son
def tajo_cruz(): return sala(en((tajo(0), 0, .9), (tajo(2), .022, .9), (pum(120, 36, .42, 1300), 0, 1.0), (shing(2100, .30), .01, .28)), .5, .14)
@son
def grunie_ataque(): return gr(210, 300, .28, 'uoa', .75, .8, 30, 2.0)

# --- salto zarpa
@son
def menea(): return en(*[(ras(.045, 1100 + 200*(i % 2)), .058*i, .6) for i in range(5)], (gr(120, 170, .26, 'u', .7), 0, .4))
@son
def grito_salto(): return sala(en((gr(230, 420, .50, 'uaaa', .70, .6, 29, 2.0), 0, 1.0), (fuu(.34, 400, 3000, .4), 0, .4)), .4, .12)
@son
def se_cuelga(): return en((palma(), 0, .5), (pum(160, 62, .18), 0, .9), (ras(.14, 900), .02, .45), (gr(260, 200, .12, 'a', .6), .02, .4))
@son
def muele(): n = int(.80*SR); r = np.random.default_rng(7); return en((gr(190, 260, .80, 'aoaoaoa', .95, 1, 33, 2.1), 0, .62), *[(ras(.055, r.uniform(1300, 2600)), .066*i, r.uniform(.30, .55)) for i in range(11)], *[(fuu(.09, 900, 4200), .12*i + .02, .30) for i in range(6)])
@son
def patada(): return en((pum(150, 46, .26, 1200), 0, 1.0), (pop(260, .10), 0, .6), (boing(210, 620, .20), .01, .45), (fuu(.40, 500, 2800, .25), .05, .4))

# --- molinete
@son
def molinete(): n, t = T(.90); return sala(en((giro_(.90, 6, 11, 420, 3000), 0, .9), (giro_(.90, 6, 11, 2400, 7000), .02, .30), (gr(190, 330, .84, 'uauauaua', .75, 1, 21, 2.0), .02, .62)), .4, .10)
@son
def frena(): n, t = T(.36); return en((pico(paso_banda(ruido(n), 700, 3600)*np.exp(-t/.13)), 0, .8), (globo(.24, 520, 260), 0, .28), (tierra(.36, 50, .10), .01, .5))
@son
def mareo(): return en(*[(camp(q, .15), .12*i, .5) for i, q in enumerate(('E6', 'A6', 'C6', 'F6', 'D6'))], (tobogan(520, 380, .6, .10, 6), 0, .25))

# --- excavada
@son
def cava(): r = np.random.default_rng(3); return en(*[(pico(paso_banda(ruido(int(.075*SR), 80 + i), 260, 2600 + 300*(i % 3))*env(int(.075*SR), .006, .022)), .042*i, r.uniform(.6, 1.0)) for i in range(11)], (tierra(.62, 90, .4), 0, .5), (gr(150, 210, .46, 'uoao', .8), 0, .35))
@son
def zambulle(): return en((pum(170, 40, .34, 900), 0, .9), (fuu(.26, 1600, 240, .3), 0, .5), (tierra(.7, 60, .20), .02, .75))
@son
def tunel(): n, t = T(.72); m = .6 + .4*np.sin(2*np.pi*13*t); return pico((paso_bajo(ruido(n), 190)*2.6 + paso_banda(ruido(n), 190, 900)*.7)*m*np.minimum(t/.08, 1)*np.clip((.72 - t)/.06, 0, 1)*np.linspace(.55, 1.15, n) + .5*crepitar(.72, 80, 1.5)[:n])
@son
def erupcion(): return sala(en((pum(130, 30, .75, 1300), 0, 1.0), (tierra(1.5, 110, .42), 0, .9), (pico(np.tanh(paso_banda(ruido(int(.5*SR)), 120, 2400)*env(int(.5*SR), .002, .10)*3)), 0, .6), (gr(200, 420, .48, 'uoaa', .85, .7, 30, 2.1), .03, .60), *[(pum(210 - 14*i, 90, .07, 1200), .62 + .085*i, .22) for i in range(6)]), .8, .18)

# --- provoca, siesta y miel
@son
def pecho(): return en((pum(125, 62, .22, 800), 0, 1.0), (pico(golpe_seco(240, 130, .08, .6, 1500)), 0, .4), (gr(190, 170, .10, 'o', .6), .01, .4))
@son
def provoca(): return en((gr(220, 200, .11, 'e', .55), 0, .8), (gr(210, 190, .11, 'e', .55), .15, .8), (gr(200, 185, .11, 'e', .55), .30, .75), (gr(180, 300, .30, 'uoe', .55, 1.7), .50, .85))
@son
def ronca():
    seg = 1.90; n, t = T(seg); r = .5 - .5*np.cos(2*np.pi*t/1.05); s = sum(np.sin(2*np.pi*54*k*t + k*1.3)/k**.8 for k in range(1, 18)); ro = pico(paso_banda(s, 90, 1000)*(.45 + .55*np.sin(2*np.pi*20*t)))*np.clip(np.sin(2*np.pi*t/1.05), 0, 1)**1.1; bu = pico(sen(300 + 330*r))*r*.22; return pico(ro*.9 + bu + pico(paso_banda(ruido(n), 260, 1300))*np.clip(np.sin(2*np.pi*t/1.05), 0, 1)**2*.25)*np.clip((seg - t)/.05, 0, 1)
@son
def pop_(): return en((pop(760, .05), 0, 1.0), (pico(paso_banda(ruido(int(.05*SR)), 1800, 8000)*env(int(.05*SR), .001, .010)), 0, .6), (glup(), .03, .30), (camp('E6', .15), .02, .2))
@son
def jarro(): return en((mari('E5', .15, .7), 0, .6), (tin(1480, .30), .0, .45), (pop(300, .08), .06, .5), (mari('A4', .12, .6), .13, .35))
@son
def lame(): return en((lamida(.24, 700), 0, .9), (gr(180, 230, .18, 'uo', .3, 1, 12, 1.0), .05, .35))
@son
def traga(): return en((glup(), 0, 1.0), (gr(190, 150, .30, 'ao', .35, 1, 12, 1.0), .22, .45))
@son
def queja(): return gr(300, 210, .46, 'eaeu', .35, 1, 14, 1.2)

# --- furia
@son
def hierve():
    seg = .95; n, t = T(seg); r = np.random.default_rng(12); y = np.zeros(n)
    for i in range(44): a = seg*(i/44)**.62; x = pop(r.uniform(180, 420) + 420*a, r.uniform(.03, .07)); k = int(a*SR); m = min(len(x), n - k); y[k:k + m] += x[:m]*r.uniform(.25, .8)
    return sala(en((pico(y), 0, .75), (pico(sen(barrido(seg, 70, 260, 1.4)) + .5*sen(barrido(seg, 105, 392, 1.4)))*np.linspace(.1, 1, n), 0, .40), (tierra(seg, 40, 2.0, .4)*np.linspace(.1, 1, n), 0, .30), (gr(100, 180, seg, 'uuuoo', .9, 1.4, 22, 1.8, .2, .3, .05), 0, .55)), .5, .12)
@son
def se_llena(): return sala(en((fila(('C5', 'E5', 'G5', 'C6'), .055, mari), 0, .7), (camp('C6', .6), .20, .5), (camp('G6', .5), .23, .35), (crepitar(.8, 50, 1.2), .10, .35), (gr(150, 260, .34, 'uoa', .8), .12, .6), *[(pop(280 + 70*i, .06), .05 + .06*i, .4) for i in range(6)]), .7, .18)
@son
def brama(): return sala(en((rugido(1.25, 130, 250, 95, 1.1), 0, 1.0), (rugido(1.15, 196, 372, 140, .8), .02, .42), (pum(70, 28, 1.0, 400), 0, .7), (pico(paso_bajo(ruido(int(1.2*SR)), 130))*np.linspace(1, 0, int(1.2*SR))**1.4, 0, .5)), 1.1, .22)
@son
def desata(): r = np.random.default_rng(5); return en((rugido(1.32, 170, 270, 250, .7)*.9, 0, .55), (gr(230, 330, 1.30, 'aoaoaoaoao', .95, 1, 31, 2.2), 0, .45), *[(zarpa(.13, r.uniform(500, 900), r.uniform(3800, 5600), .30), .128*i, .55) for i in range(10)])
@son
def remate(): return sala(en((pum(115, 26, 1.1, 1500), 0, 1.0), (tajo(0), 0, .7), (tajo(2), .02, .7), (shing(1900, .40), .005, .26), (tierra(1.2, 80, .30), 0, .6), *[(chapoteo(30 + i), .05 + .075*i, .62 - .06*i) for i in range(8)], (pico(np.tanh(paso_banda(ruido(int(.7*SR)), 200, 5000)*env(int(.7*SR), .002, .12)*2.5)), 0, .5), (en(*[(mari(q, .8), 0, .5) for q in ('C3', 'G3', 'C4')]), 0, .6)), 1.2, .24)
@son
def jadea(): return en(*[(pico(soplido(.18, 500, 2300, .4)), .30*i, .8 - .12*i) for i in range(3)], *[(gr(150, 120, .14, 'a', .5), .30*i, .35) for i in range(3)])


if __name__ == '__main__':
    os.makedirs(SAL, exist_ok=True); que = sys.argv[1:] or list(S)
    for q in que:
        try: x = np.asarray(S[q](), float)
        except Exception as e: print('\n!!', q, type(e).__name__, e); continue
        x = paso_alto(x, 40) if not q.endswith('_loop') else x
        if not q.endswith('_loop'):
            i = np.nonzero(np.abs(x) > np.abs(x).max()*10**(-50/20))[0]; x = x[:i[-1] + 1].copy(); f = min(int(.03*SR), len(x)); x[-f:] *= np.linspace(1, 0, f)
        x = np.tanh(x/np.abs(x).max()*1.35)/np.tanh(1.35)*.92; guardar(x, os.path.join(SAL, q + '.ogg')); print(f'{q} {len(x)/SR:.2f}', end='  ', flush=True)
    print(len(que), 'sonidos')
