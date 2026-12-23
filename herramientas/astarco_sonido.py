"""Los sonidos de Astarco y Saeta, todos sintetizados: la voz de él (de flauta, como braman los ciervos), los graznidos de ella, las alas, los cascos, el arco y las flores.

    python3 herramientas/astarco_sonido.py [nombre nombre...]          (en juego3d/mascotas/astarco/sonidos/*.ogg)
"""
import math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); sys.path.insert(0, os.path.join(AQUI, 'audio'))
from sinte import *
from efectos import mix, T, sen, barrido, soplido, golpe_seco, metalico, chispas, crepitar, voz, sala
from ardilla_sonido import pico, env, pop, glup, boing, tin, fuu, ras, pum, tobogan, globo
from ardilla_sonido import cachetada as palma
from cromante_sonido import en, camp, mari, fila
from zarpamiel_sonido import tierra
SAL = os.path.join(os.path.dirname(AQUI), 'juego3d/mascotas/astarco/sonidos'); S = {}
def son(f): S[f.__name__.strip('_')] = f; return f

# ------------------------------------------------------------------ él: una voz limpia y un poco teatral. El bramido es de flauta: silba arriba y le queda el pecho abajo
def ci(f0, f1, seg, voc='uo', vib=.02, curva=1.0, flauta=.35, aire=.12):
    n, t = T(seg); f = barrido(seg, f0, f1, curva)*(1 + vib*np.sin(2*np.pi*5.6*t)*np.clip(t/.15, 0, 1)); e = np.clip(np.minimum(t/.025, 1)*np.minimum((seg - t)/.07, 1), 0, 1)
    return pico(pico(voz(f0, f1, seg, voc, vib, .03, curva)) + flauta*(sen(f*2) + .35*sen(f*3))*e + aire*pico(paso_banda(ruido(n), 700, 3200))*e)
def bramido(seg, claves, fuerza=1.0):
    n, t = T(seg); f = np.interp(t, [k[0]*seg for k in claves], [k[1] for k in claves]); f = np.convolve(np.pad(f, 900, 'edge'), np.ones(1801)/1801, 'same')[900:-900][:n]; f = f*(1 + .012*np.sin(2*np.pi*6.1*t)*np.clip((t - .25)/.2, 0, 1)); fa = 2*np.pi*np.cumsum(f)/SR
    y = np.sin(fa) + .55*np.sin(2*fa + .4) + .30*np.sin(3*fa + 1.1) + .12*np.sin(4*fa); b = sum(np.sin(k*fa*.25 + k)/k**.8 for k in range(1, 12)); e = np.clip(np.minimum(t/.07, 1)*np.minimum((seg - t)/(.26*seg), 1), 0, 1)**1.1
    return pico((pico(y) + .30*fuerza*pico(paso_banda(b, 120, 1400)) + .16*pico(paso_banda(ruido(n), 900, 4200)))*e)
# ------------------------------------------------------------------ ella: áspera y cortante
def gz(f0, f1, seg, aspero=1.0, a=.008):
    n, t = T(seg); r = np.random.default_rng(int(f0)); te = np.interp(t, np.linspace(0, seg, max(4, int(seg*90))), r.uniform(-1, 1, max(4, int(seg*90)))); f = barrido(seg, f0, f1)*(1 + .06*te); fa = 2*np.pi*np.cumsum(f)/SR; s = sum(np.sin(k*fa + .9*k*k)/k**.55 for k in range(1, 26))*(1 - .55*aspero*(.5 + .5*np.sin(2*np.pi*74*t + 2*te)))
    y = paso_banda(s, 700, 1500)*1.2 + paso_banda(s, 1900, 3100)*1.0 + paso_banda(s, 250, 600)*.4; return pico(np.tanh((pico(y) + .22*pico(paso_banda(ruido(n), 1400, 5200))*(.5 + .5*np.sin(fa)))*1.6)*np.clip(np.minimum(t/a, 1)*np.minimum((seg - t)/(.35*seg), 1), 0, 1))
def corta(x, c): return x*np.exp(-np.arange(len(x))/SR/c)          # sin la cola larga de la campana: esto suena a cada rato
def toc(f=900, v=1.0): return pico(golpe_seco(f, f*.62, .030, .5, 4800))*v
def ala(seg=.13, f=1.0): n, t = T(seg); return pico((paso_banda(ruido(n), 130*f, 1100*f)*1.3 + paso_banda(ruido(n), 1100*f, 3600*f)*.35)*np.sin(np.pi*np.clip(t/seg, 0, 1))**1.6)
def casco(f, k): return en((pico(golpe_seco(f*2.6, f*1.7, .040, .35, 3200)), 0, .75), (pum(f, f*.55, .07, 800), 0, .65), (tin(1500 + 130*k, .03), .004, .07))
# ------------------------------------------------------------------ el arco: madera que cruje, cuerda que canta
def cuerda(f, seg=.45, brillo=.5, baja=.96):          # una cuerda pellizcada
    n = int(seg*SR); L = max(2, int(SR/f)); b = np.random.default_rng(int(f)).uniform(-1, 1, L); b = b*(1 - .5*(1 - brillo)); y = np.zeros(n); d = b.copy(); i = 0
    while i < n: m = min(L, n - i); y[i:i + m] = d[:m]; d = (d + np.roll(d, 1))*.5*(.995 - .02*(1 - brillo)); i += L
    t = np.arange(n)/SR; return pico(y*np.exp(-t/(seg*.38)))
def cruje(seg, f0=26, f1=78, tono=(520, 1180, 2300)):
    n, t = T(seg); fa = np.cumsum(barrido(seg, f0, f1, 1.4))/SR; imp = np.zeros(n); k = np.nonzero(np.diff(np.floor(fa)) > 0)[0]; r = np.random.default_rng(4); imp[k] = r.uniform(.5, 1, len(k)); y = np.zeros(n); te = np.arange(int(.02*SR))/SR
    for j, f in enumerate(tono): y += np.convolve(imp, np.sin(2*np.pi*f*te)*np.exp(-te/(.0045 - .0008*j)), 'full')[:n]*(1, .7, .35)[j]
    return pico(y*np.linspace(.35, 1, n))
def twang(gr=1.0, sem=0): return en((cuerda(150*(1 - .10*(gr - 1)), .42, .7), 0, .85), (cuerda(301, .20, .9), 0, .40), (pico(golpe_seco(420, 180, .035, .8, 5200)), 0, .70), (fuu(.20, 900 + 90*sem, 5200, .30), .005, .60*gr), (ala(.09, 1.6), .01, .30))
def silbo(seg, f0, f1, v=1.0): n, t = T(seg); e = np.sin(np.pi*t/seg)**1.5; return pico(paso_banda(ruido(n), min(f0, f1)*.7, max(f0, f1)*1.6)*.7 + sen(barrido(seg, f0, f1))*.35)*e*v

# --- de todos los días
@son
def casco_1(): return casco(150, 0)
@son
def casco_2(): return casco(176, 1)
@son
def cloqueo(): return en((toc(1050), 0, .7), (toc(930), .075, .8), (toc(1180), .17, 1.0))
@son
def graznido_corto(): return gz(330, 250, .17)
@son
def graznido(): return sala(en((gz(300, 360, .16), 0, .7), (gz(350, 230, .42), .15, 1.0)), .4, .12)
@son
def aleteo(): return en(*[(ala(.12), .105*i, 1.0 - .10*i) for i in range(6)])
@son
def aleteo_corto(): return en(*[(ala(.11, 1.2), .10*i, .9 - .12*i) for i in range(3)])
@son
def salta(): return en((fuu(.26, 380, 2100), 0, .55), (casco(140, 2), 0, .5), (cuerda(220, .14, .4), .01, .18))
@son
def aterriza(): return en((casco(150, 0), 0, .9), (casco(172, 1), .045, .8), (pum(120, 48, .20, 900), .01, .7), (tierra(.24, 36, .08), .015, .40))
@son
def cae(): return sala(en((pum(104, 34, .40, 900), 0, 1.0), (tierra(.55, 40, .15), .01, .50), (toc(620), .05, .4), (toc(540), .13, .3), (camp('E5', .3), .08, .16)), .5, .14)
@son
def golpe_recibido(): return en((palma(), 0, .60), (pum(170, 62, .17), 0, .65), (ci(520, 330, .24, 'aou', .03), .03, .80), (ala(.12), .06, .5), (ala(.11), .16, .35))
@son
def desmayo(): return sala(en((ci(430, 520, .22, 'ao', .02), 0, .7), (ci(560, 240, .86, 'aaauu', .045, .8), .22, .95), (fila(('A5', 'E5', 'C5', 'A4', 'E4'), .13, mari, 1, .35), .30, .40)), .8, .18)
@son
def levanta(): return sala(en((fila(('E4', 'A4', 'C5', 'E5'), .11, mari), .05, .50), (ci(260, 430, .46, 'uoa', .02, 1.4), .10, .60)), .6, .16)
@son
def sacude(): n, t = T(.46); return en((pico(paso_banda(ruido(n), 400, 3200)*np.abs(np.sin(np.pi*16*t))**1.4*np.sin(np.pi*t/.46)), 0, .85), *[(toc(700 + 60*(i % 3)), .03 + .062*i, .22) for i in range(6)])
@son
def aturdido_loop():
    n, t = T(1.6); y = pico(.5*sen(440*(1 + .16*np.sin(2*np.pi*t/1.6*2)))*(.6 + .4*np.sin(2*np.pi*t/1.6*2 + 1)))*.34
    for i in range(8): x = camp(('B5', 'D6', 'F#6', 'D6', 'G6', 'D6', 'F#6', 'D6')[i], .12, .5); a = int(i*.2*SR); x = x[:int(1.0*SR)]*np.exp(-np.arange(min(len(x), int(1.0*SR)))/SR/.17); idx = (a + np.arange(len(x))) % n; np.add.at(y, idx, x*.29)
    return y
@son
def picotazo(): return en((toc(1300), 0, 1.0), (pum(420, 210, .05, 1600), 0, .6), (corta(camp('E6', .12), .08), .01, .16))
@son
def olfatea(): return en(*[(pico(soplido(d, 900, 3400, .3)), a, v) for a, d, v in ((0, .08, .7), (.12, .08, .8), (.24, .08, .8), (.42, .20, 1.0))])
@son
def recoger(): return en((toc(1500), 0, .6), (pop(420, .07), .01, .6), (fila(('E5', 'A5', 'C#6'), .055), .03, .55))
@son
def brama(): return sala(en((bramido(1.35, ((0, 300), (.14, 340), (.32, 760), (.62, 800), (.80, 640), (1, 360))), 0, 1.0), (pum(90, 50, .5, 500), .02, .3)), 1.2, .26)
@son
def brama_suave(): return sala(bramido(.80, ((0, 330), (.30, 560), (.60, 540), (1, 380)), .6), .9, .22)
@son
def alegria(): return sala(en(*[(ci(420 + 70*(i % 2), 560 + 90*(i % 2), .11, 'ua', .01), .26*i, .55) for i in range(7)], (fila(('D5', 'A5', 'F#5', 'A5', 'D5', 'B5', 'A5'), .26, mari), 0, .50), (fila(('A5', 'D6', 'A5', 'F#6', 'A5', 'D6', 'F#6'), .26, camp), .13, .22)), .6, .16)
@son
def rasca(): n, t = T(.20); return en((pico(paso_banda(ruido(n), 300, 2600)*np.sin(np.pi*t/.20)**.8), 0, .8), (tierra(.24, 60, .09), .02, .6), (casco(140, 1), 0, .35))
@son
def bufa(): n, t = T(.42); return en((pico(paso_banda(ruido(n), 260, 2300)*np.exp(-t/.13)*(.55 + .45*np.sin(2*np.pi*31*t))), 0, 1.0), (ci(190, 140, .22, 'u', .0, 1, .1), 0, .4))
@son
def susto(): return en((ci(430, 760, .20, 'oa', .0, .7), 0, .85), (boing(230, 720, .16), 0, .30), (camp('D6', .2), .03, .20))
@son
def tiembla(): r = np.random.default_rng(2); return en(*[(toc(r.uniform(1300, 1900)), .042*i, r.uniform(.35, .7)) for i in range(26)], (ci(620, 600, 1.05, 'iiii', .06, 1, .2), .04, .22))
@son
def pena(): return sala(en((ci(420, 250, .92, 'uuou', .03, 1, .5), .05, .8), (ci(300, 210, .62, 'ouu', .03, 1, .5), 1.00, .55), (fila(('F#5', 'E5', 'C#5'), .44, mari, 1, .3), .05, .30)), .9, .20)
@son
def palmadita(): return en((ala(.09, 1.4), 0, .8), (pum(210, 130, .05, 900), .03, .45))
@son
def duda(): return ci(330, 480, .28, 'uo', .01, 1.8)
@son
def dormir_loop():          # él sopla suave; ella hace un clic con el pico cada tanto
    n, t = T(3.2); u = t/3.2; b = np.tile(ruido(n//2 + 1, 6), 2)[:n]; ai = pico(paso_banda(b, 240, 1500))*np.clip(np.sin(2*np.pi*(u - .02)), 0, 1)**1.4*.50 + pico(paso_banda(b, 700, 3000))*np.clip(np.sin(2*np.pi*(u - .52)), 0, 1)**2*.26
    fl = pico(sen(np.full(n, 392.)*(1 + .008*np.sin(2*np.pi*4*u))))*np.clip(np.sin(2*np.pi*(u - .54)), 0, 1)**3*.14; x = ai + fl; a = int(2.7*SR); k = toc(820, .22); x[a:a + len(k)] += k; f = int(.04*SR); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f); return x
@son
def bostezo(): return en((ci(300, 520, .50, 'uoa', .01), 0, .8), (ci(520, 230, .60, 'aaou', .03), .46, .85))
@son
def afecto(): return sala(en((ci(320, 400, .34, 'uou', .02, 1, .5), .10, .6), (ci(380, 290, .42, 'ouu', .02, 1, .5), .70, .55), (fila(('D6', 'F#6', 'A6'), .16, camp), .45, .20), (en(*[(mari(q, .6), 0, .4) for q in ('D4', 'A4')]), .05, .5)), .6, .16)

# --- el estornudo
@son
def ah_1(): return ci(380, 470, .24, 'a', .01, 1, .2, .3)
@son
def ah_2(): return ci(430, 580, .30, 'a', .01, 1, .2, .35)
@son
def ah_3(): return ci(480, 740, .30, 'a', .02, .8, .2, .4)
@son
def achis(): n, t = T(.34); return sala(en((pico(paso_banda(ruido(n), 1700, 9500)*np.exp(-t/.055)), 0, 1.0), (ci(820, 260, .30, 'iu', .0, .5, .2, .2), 0, .75), (pum(160, 60, .16), .0, .55), (pico(paso_banda(ruido(n), 300, 1500)*np.exp(-t/.10)), .02, .45)), .5, .14)

# --- el arco
@son
def tensa(): return en((cruje(.56), 0, .75), (pico(sen(barrido(.56, 150, 330, 1.2))*np.linspace(0, 1, int(.56*SR))), 0, .20), (fuu(.5, 300, 1500, .8), 0, .16))
@son
def tensa_corta(): return en((cruje(.26, 34, 92), 0, .8), (pico(sen(barrido(.26, 160, 330))*np.linspace(0, 1, int(.26*SR))), 0, .18))
@son
def suelta(): return twang()
@son
def suelta_triple(): return en((twang(1.2, 0), 0, .9), (twang(1.1, 3), .022, .65), (twang(1.0, 6), .048, .60))
@son
def clava(): return en((pum(230, 96, .11, 1500), 0, .85), (pico(paso_banda(ruido(int(.05*SR), 8), 1700, 7500)*env(int(.05*SR), .001, .012)), 0, .65), (toc(760), .002, .55), (corta(camp('A5', .16), .07), .004, .20), (ala(.10, 1.5), .02, .30))
@son
def clava_suelo(): n, t = T(.30); return en((pum(190, 84, .10, 1200), 0, .9), (toc(560), 0, .65), (tierra(.16, 40, .05), .004, .35), (pico(np.sin(2*np.pi*118*t)*(.5 + .5*np.sin(2*np.pi*23*t))*np.exp(-t/.085)), .01, .40))
@son
def lluvia(): r = np.random.default_rng(3); return sala(en((fuu(1.25, 2600, 700, .5), 0, .32), *[(silbo(.20, r.uniform(2100, 3000), r.uniform(800, 1200), 1), .05 + .088*i, r.uniform(.30, .60)) for i in range(13)]), .5, .12)
@son
def marca(): return sala(en((toc(1250), 0, .9), (pum(330, 160, .06, 1600), 0, .6), (camp('A6', .30), .03, .45), (camp('E7', .28), .11, .40), (gz(360, 300, .10), .02, .25)), .6, .18)

# --- las flores
@son
def florece(): return sala(en((pop(520, .05), 0, .55), (camp('D6', .30), .02, .55), (camp('A6', .26), .075, .40), (chispas(.35, 6, 5000, 10000, .5), .05, .20)), .7, .20)
@son
def se_llena(): return sala(en((fila(('D5', 'F#5', 'A5', 'D6', 'F#6', 'A6'), .055, mari), 0, .55), (fila(('A5', 'D6', 'F#6', 'A6', 'D7'), .060, camp), .05, .40), (en(*[(camp(q, .7), 0, .5) for q in ('D6', 'A6', 'E7')]), .36, .55), (chispas(1.0, 24, 4000, 10000, .5), .30, .30)), 1.1, .25)
@son
def carga():          # ocho campanadas que suben, una por flor, y el aire que se junta
    seg = 1.72; n, t = T(seg); no = ('D5', 'E5', 'F#5', 'A5', 'B5', 'D6', 'E6', 'F#6'); r = np.random.default_rng(9)
    return sala(en(*[(en((camp(q, .30), 0, .7), (mari(q, .3), 0, .6), (pop(420 + 60*i, .05), 0, .35)), .30 + .15*i, .50 + .05*i) for i, q in enumerate(no)], (pico((sen(barrido(seg, 73, 147, 1.6)) + .6*sen(barrido(seg, 110, 220, 1.6)))*np.linspace(.05, 1, n)**1.6), 0, .42), (pico(paso_banda(ruido(n), 500, 3800)*np.linspace(.05, 1, n)**2.4), 0, .34), (chispas(seg, 40, 4500, 10500, .5)*np.linspace(.1, 1, n)[:len(chispas(seg, 40, 4500, 10500, .5))] if False else chispas(seg, 30, 4500, 10500, .5), .1, .20)), .8, .18)
@son
def primavera(): return sala(en((twang(1.7, 0), 0, .9), (cuerda(75, .9, .6), 0, .8), (pum(120, 28, .85, 1300), 0, 1.0), (fuu(.65, 260, 5600, .22), 0, .65), (en(*[(camp(q, .8), 0, .5) for q in ('D5', 'A5', 'D6', 'F#6')]), .03, .50), (chispas(1.0, 30, 3500, 10000, .5), .05, .30)), 1.1, .22)
@son
def florota(): return sala(en((pum(96, 25, 1.15, 1100), 0, 1.0), (pico(np.tanh(paso_banda(ruido(int(.6*SR)), 180, 4600)*env(int(.6*SR), .002, .11)*2.2)), 0, .50), (tobogan(180, 760, .50, .0), .02, .22), (fila(('D4', 'A4', 'D5', 'F#5', 'A5', 'D6', 'F#6', 'A6'), .045, mari), .05, .55), (en(*[(camp(q, 1.1), 0, .45) for q in ('D5', 'F#5', 'A5', 'E6')]), .42, .60), (chispas(1.6, 46, 3500, 10500, .5), .25, .34), *[(ala(.10, 1.5), .30 + .09*i, .26 - .02*i) for i in range(9)]), 1.5, .28)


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
