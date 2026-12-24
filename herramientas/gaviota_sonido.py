"""Sonido del video de la Gaviota chillona: su voz (graznidos por armónicos, pasados por el cucurucho), sus ruidos y una música de muelle.

El cucurucho suena: todo lo que grita por él pasa por un filtro de bocina (banda angosta, resonancia corta y un poco de saturación).
De fondo, el mar del puerto y gaviotas lejanas.

Uso: python3 herramientas/gaviota_sonido.py pista salida.wav          la pista entera del video
     python3 herramientas/gaviota_sonido.py juego [nombre ...]          los del juego (juego/audio/efectos/gaviota_*.ogg y su volumen en indice.json)
     python3 herramientas/gaviota_sonido.py efecto salida.wav nombre [args]
"""
import math, os, subprocess, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); sys.path.insert(0, os.path.join(AQUI, 'audio'))
from sinte import *
from scipy import signal
from efectos import mix, T, sen, barrido, soplido, golpe_seco, metalico, crepitar
import ardilla_sonido as AS
from ardilla_sonido import env, pico, fuu, ras, pop, glup, madera, cachetada, pum, tin, tobogan, ronquido, tada, pajaro
from voces import habla
JUEGO = False
TAU_ = 2*math.pi


# ------------------------------------------------------------------------------ su voz
def graznido(f0=880, f1=620, seg=.32, ronco=.35, v=1.0, sem=1, vib=0.0):
    """El "kiiá-u" de gaviota: sube un poco, abre la vocal y cae."""
    return pico(habla(seg, [(0, f0*.88), (.22, f0*1.06), (.70, (f0 + f1)/2), (1, f1)], [(0, 'i'), (.28, 'a'), (.78, 'o'), (1, 'u')], amp=((0, 0), (.05, 1), (.70, .85), (1, 0)), aire=.08, ronco=ronco, vib=vib, vib_hz=7.5, talla=1.0, sem=sem), v)
def kek(f=1050, seg=.085, sem=3): return pico(habla(seg, [(0, f*1.05), (1, f*.86)], [(0, 'e'), (1, 'a')], amp=((0, 0), (.1, 1), (.6, .7), (1, 0)), aire=.10, ronco=.55, talla=1.05, sem=sem))
def ejem(): return pico(mix(habla(.20, [(0, 330), (1, 300)], [(0, 'e'), (.6, 'e'), (1, 'm')], ronco=.4, talla=.95, sem=5)*1.0, np.concatenate([np.zeros(int(.22*SR)), habla(.26, [(0, 360), (1, 280)], [(0, 'e'), (.5, 'm'), (1, 'm')], ronco=.3, talla=.95, sem=6)])))
def hmm(f=420, seg=.40): return pico(habla(seg, [(0, f*.9), (.6, f*1.18), (1, f*1.30)], [(0, 'm'), (1, 'm')], aire=.02, talla=1.0, sem=8))
def aspira(seg=.85): n = int(seg*SR); t = np.arange(n)/SR; x = paso_banda(ruido(n, 4), 600, 3400)*np.linspace(.05, 1, n)**1.6; return pico(mix(x, habla(seg, [(0, 300), (1, 520)], [(0, 'u'), (1, 'a')], aire=.35, amp=((0, 0), (.3, .2), (1, .5)), talla=1.0, sem=9)*.6))
def tos(): n, t = T(.16); return pico(mix(paso_banda(ruido(n, 7), 400, 2600)*np.exp(-t/.05)*np.minimum(t/.004, 1), habla(.16, [(0, 380), (1, 300)], [(0, 'a'), (1, 'o')], ronco=.7, amp=((0, 0), (.05, 1), (1, 0)), sem=10)*.8))

def bocina(x, fuerte=1.0):
    """El cucurucho: banda de bocina, resonancia de tubo corto y saturación; y un eco chico del muelle."""
    y = paso_banda(x, 480, 3600); d1, d2 = int(.0011*SR), int(.0024*SR); z = y.copy(); z[d1:] += .50*y[:-d1]; z[d2:] += .28*y[:-d2]; z = np.tanh(z/(np.abs(z).max() + 1e-9)*(1.8 + 1.6*fuerte))
    e = int(.095*SR); w = np.concatenate([z, np.zeros(e*3)]); w[e:e + len(z)] += .22*z; w[2*e:2*e + len(z)] += .08*z; return pico(w)

def grito_largo(seg=1.15):
    """El gran grito: un graznido largo y temblado, con una segunda voz arriba, por el cucurucho."""
    a = habla(seg, [(0, 760), (.10, 980), (.55, 940), (.85, 820), (1, 600)], [(0, 'i'), (.12, 'a'), (.80, 'a'), (1, 'o')], amp=((0, 0), (.04, 1), (.82, .95), (1, 0)), aire=.10, ronco=.55, vib=.035, vib_hz=8.5, talla=1.0, sem=11)
    b = habla(seg, [(0, 1500), (.12, 1900), (.8, 1800), (1, 1250)], [(0, 'e'), (.2, 'a'), (1, 'a')], amp=((0, 0), (.06, .7), (.8, .6), (1, 0)), aire=.08, ronco=.40, vib=.04, vib_hz=9.1, talla=1.0, sem=12)
    return bocina(mix(a, b*.45), 1.4)

def risa(n_=14, paso_=.119, f=1000):
    y = np.zeros(int((n_*paso_ + .35)*SR))
    for i in range(n_): x = kek(f*(1 - .018*i)*(1.08 if i % 2 else 1), .090, 20 + i)*(1 - .035*i); a = int(i*paso_*SR); y[a:a + len(x)] += x
    return pico(y)

def lejanas(seg, n=5, sem=3):
    """Gaviotas lejanas del puerto."""
    r = np.random.default_rng(sem); y = np.zeros(int((seg + .6)*SR))
    for i in range(n): x = graznido(r.uniform(1000, 1400), r.uniform(700, 900), r.uniform(.22, .34), .3, 1.0, 30 + i + sem); x = paso_bajo(x, 3200)*.5; a = int(r.uniform(0, seg)*SR); y[a:a + len(x)] += x[:len(y) - a]
    return y


# ------------------------------------------------------------------------------ ruidos
def plaf(k=0):
    """Pisada palmeada: chancleteo húmedo."""
    n, t = T(.09); return pico(mix(paso_banda(ruido(n, 40 + k), 300, 2400)*np.exp(-t/.018)*np.minimum(t/.002, 1), golpe_seco(190 + 18*(k % 3), 95, .09, .3, 1300)*.8))
def aleteo(seg=.22, f0=260, f1=1100): n, t = T(seg); return pico(soplido(seg, f0, f1, .9, .45)*(.55 + .45*np.sin(np.pi*np.clip(t/seg, 0, 1))))
def plumas(seg=.6, f=13): n, t = T(seg); return pico(paso_banda(ruido(n, 50), 2200, 8000)*(.35 + .65*np.abs(np.sin(np.pi*f*t)))*np.minimum(t/.03, 1)*np.minimum((seg - t)/.08, 1).clip(0, 1))
def papel(seg=.25, dens=90): return pico(paso_alto(crepitar(seg, dens, 1.0), 1500))
def puf(): return pico(soplido(.18, 900, 3800, .8, .3))
def clic(f=3300): return madera(f, .03)
def chasquido(): return pico(mix(madera(1900, .05), madera(2600, .03)*.6))
def pito(seg=.5):
    """Pito de contramaestre: sube, trina y baja."""
    n, t = T(seg); f = np.interp(t, (0, .1*seg, .7*seg, seg), (1800, 2600, 2500, 2100))*(1 + .03*np.sin(TAU_*19*t)*(t > .15*seg)); return pico((sen(f) + .2*sen(2*f) + .05*paso_banda(ruido(n, 60), 2000, 7000))*np.minimum(t/.01, 1)*np.minimum((seg - t)/.03, 1).clip(0, 1))
def onda(seg=.6):
    """Golpe de aire del grito: un "uuum" grave que pasa, con soplido."""
    n, t = T(seg); w = sen(np.interp(t, (0, seg), (110, 70)))*np.exp(-t/(seg*.4))*np.minimum(t/.01, 1); return pico(mix(w, soplido(seg, 300, 2400, .8, .25)*.5))
def caida(seg=.40, f0=2600, f1=700): return tobogan(f0, f1, seg, .0)
def corneta(notas=(('G5', 0, .14), ('C6', .16, .14), ('E6', .32, .14), ('G6', .48, .40))):
    """La corneta del capitán al saludar."""
    y = np.zeros(int((max(a + d for _, a, d in notas) + .4)*SR))
    for q, a, d in notas: x = metal(frec(nota(q)), d, .7); i = int(a*SR); y[i:i + len(x)] += x[:len(y) - i]
    return pico(y)
def mar(seg, sem=2):
    """Olas del puerto: ruido grave que sube y baja."""
    n = int(seg*SR); t = np.arange(n)/SR; r = np.random.default_rng(sem); g = np.interp(t, np.linspace(0, seg, max(2, int(seg/2.2))), r.uniform(.25, 1, max(2, int(seg/2.2)))); return pico(paso_bajo(ruido(n, sem), 520)*g + .25*paso_banda(ruido(n, sem + 1), 1500, 5000)*g**3)
def gusano(seg=.5): return pico(AS.estira(seg, 600, 1200)*.6 + AS.globo(seg, 900, 1400)*.4)


# ------------------------------------------------------------------------------ qué suena en cada escena
def efectos(Z, i, t0, dur):
    p = lambda x, t, v=.5, pan=0.0, rev=.16: Z.poner(x, t0 + t, v, pan, rev); g = (lambda *a: None) if JUEGO else p; r = np.random.default_rng(100 + i)
    B = lambda x: bocina(x)
    if i == 0: p(kek(1150), 1.24, .14, .1); p(chasquido(), 2.75, .22); p(chasquido(), 2.92, .18); p(clic(), 3.4, .10, .2); p(clic(3600), 3.52, .08, .2)
    if i == 1:
        p(aleteo(.20), .32, .20); p(papel(.22), .40, .14); p(ejem(), .90, .30); p(madera(700, .09), 1.42, .30); p(papel(.12), 1.43, .18); p(fuu(.16, 500, 1600), 1.50, .12)
        for a, d, v in ((1.75, .32, .55), (2.25, .30, .50), (2.75, .62, .70)): p(B(graznido(900 + 60*(a > 2.6), 650, d + .05, .45, 1, int(a*10))), a, v); p(onda(.5), a + .05, .22)
        p(clic(), 1.78, .14, .2); p(AS.chillido(2000, 2400, .08), 1.80, .06, .2)
    if i == 2: p(aleteo(.24), .28, .22, -.3); p(plumas(1.7, 13), .62, .20, -.3); p(pop(500, .06), 2.40, .20, -.3); p(fuu(.22, 600, 2600), 2.92, .30, -.2); p(kek(1250), 3.40, .14)
    if i == 3:
        for q in range(int((1.55 - .15)/.091)): p(plaf(q), .15 + .091*q, .26, (-.12, .12)[q % 2])
        p(fuu(.12, 600, 1800), 1.82, .14); p(madera(600, .07), 1.92, .26); p(ras(.08, 900), 1.94, .18); p(gusano(.48), 2.02, .14); p(glup(), 2.92, .40); p(kek(1200, .07), 3.15, .14); p(kek(1300, .07), 3.27, .12)
    if i == 4: p(fuu(.10, 900, 2600), .14, .14, -.2); p(hmm(420, .42), .48, .22); p(fuu(.10, 900, 2600), 1.34, .14, .2); p(chasquido(), 2.05, .22); p(chasquido(), 2.20, .18)
    if i == 5: p(fuu(.14, 700, 2200), .12, .16); p(risa(15, .119, 1020), .28, .40, 0, .2); p(AS.tobogan(900, 700, .5, .02), 1.9, .05, .3)
    if i == 6: p(ronquido(), .30, .24, 0, .22); p(AS.tobogan(620, 300, 1.35, .03, 6), 2.25, .06, 0, .3); p(AS.chillido(2600, 2300, .06), 1.9, .04, .3); p(AS.chillido(2400, 2600, .06), 3.9, .04, .3)
    if i == 7:
        for q in range(6): p(plaf(q), .40*q + .01, .30, (-.1, .1)[q % 2]); p(papel(.06, 60), .40*q + .05, .04)
    if i == 8:
        for q in range(12): p(plaf(q), .22*q + .01, .30, (-.1, .1)[q % 2])
        for q in range(6): p(aleteo(.18, 300, 1300), .44*q + .10, .20)
    if i == 9: [p(plaf(q), .40*q + .01, .24, (-.15, .15)[q % 2]) for q in range(4)]
    if i == 10: [p(aleteo(.24, 240, 1000), .28 + .60*q, .34) for q in range(4)]; p(papel(.6, 40), .4, .06)
    if i == 11: p(puf(), .10, .20); p(tin(2400, .4), .12, .20); p(graznido(1100, 800, .30, .45, 1, 41), .30, .45); p(aleteo(.18), .70, .16); p(papel(.14), .75, .12)
    if i == 12:
        p(fuu(.20, 400, 1500), .06, .18); p(kek(1100, .10), .20, .24); p(fuu(.20, 700, 3400, .75), .38, .40); g(cachetada(), .47, .55); g(pum(170, 60, .30), .47, .55); g(tin(1760, .5), .48, .14, 0, .3); p(ras(.12, 1500), .80, .14); p(kek(1250, .07), .90, .12)
    if i == 13: p(aleteo(.24), .08, .24, -.3); p(aleteo(.30, 300, 1500), .42, .45, .2); g(cachetada(), .53, .50, .3); g(pum(160, 70, .22), .53, .40, .3); p(plumas(.5, 16), .55, .16, .3); p(kek(1150, .09), .60, .14)
    if i == 14:
        p(aspira(.85), .10, .40); p(clic(), .30, .16, .2); p(AS.chillido(2200, 2700, .09), .34, .08, .2); p(papel(.20), .75, .16); p(aleteo(.20), .25, .18, -.3)
        p(grito_largo(1.20), .98, 1.0, 0, .22)
        for q in range(4): p(onda(.7), 1.02 + .20*q, .45 - .06*q, .1*q)
        g(cachetada(), 1.20, .40, .3); g(pum(150, 55, .4), 1.20, .55, .3); g(madera(600, .1), 1.42, .18, .3); g(madera(640, .1), 1.64, .16, .3); p(papel(1.1, 140), 1.0, .14, -.2); p(plumas(.8, 20), 1.15, .14)
        p(tos(), 2.36, .30); p(tos(), 2.50, .26)
    if i == 15:
        p(aleteo(.20), .12, .16); p(papel(.14), .20, .10)
        p(B(graznido(950, 700, .60, .5, 1, 51)), .55, .70); p(onda(.6), .60, .25); p(B(graznido(1050, 720, .45, .5, 1, 52)), 1.25, .60); p(onda(.5), 1.30, .22)
        p(lejanas(1.0, 6, 7), 1.0, .30, .3, .3)
        for k in range(3):
            a = 1.30 + .26*k + .55*.85; p(caida(.42, 2800 - 150*k, 800), a - .44, .14, (-.4, 0, .4)[k]); p(aleteo(.16, 400, 1800), a - .05, .20, (-.4, 0, .4)[k]); g(pum(150, 60, .26), a, .45, (-.3, 0, .3)[k]); g(cachetada(), a, .30, (-.3, 0, .3)[k]); p(graznido(1300, 900, .20, .3, 1, 60 + k), a + .05, .16, (-.4, 0, .4)[k])
    if i == 16:
        [p(aleteo(.22, 260, 1100), a, .34) for a in (.18, .48, .78)]; p(fuu(.24, 2000, 600), .90, .30); p(caida(.30, 2600, 900), .92, .20); g(pum(190, 45, .55), 1.20, 1.0); g(cachetada(), 1.20, .45); g(tin(1480, .6), 1.21, .16, 0, .3); p(ras(.30, 900), 1.21, .30); p(graznido(1000, 760, .30, .4, 1, 70), 1.36, .30); [p(plaf(q), a, .26) for q, a in enumerate((1.66, 1.92))]
    if i == 17: g(cachetada(), .0, .70, -.2, .2); g(pum(180, 70, .20), .0, .40); p(graznido(1300, 900, .18, .5, 1, 80), .03, .36); p(puf(), .08, .18)
    if i == 18: g(cachetada(), 0, .85, 0, .2); g(pum(190, 45, .5), 0, .80); g(tin(1318, .7), .01, .18, 0, .35); p(graznido(1400, 760, .36, .55, 1, 81), .04, .45); p(papel(.20), .14, .18); [p(plaf(q), a, .22) for q, a in enumerate((.25, .55, .85))]; p(plumas(.8, 18), .10, .18)
    if i == 19: [p(pajaro(q % 3), .06 + .20*q, .08, .6*math.sin(2*np.pi*.83*(.06 + .2*q)), .3) for q in range(11)]; p(tobogan(420, 520, 2.2, .13, 1.25), .02, .05); p(hmm(300, .7), .5, .14); p(clic(), 1.3, .10, .2)
    if i == 20:
        for k, a in enumerate((.4, 1.2, 2.0, 2.8)): p(B(habla(.5 + .1*(k == 3), [(0, (520, 580, 650, 780)[k]), (1, (580, 650, 780, 880)[k])], [(0, 'l'), (.2, 'a'), (1, 'a')], ronco=.25, talla=1.0, sem=90 + k)), a, .40)
        for q in range(14): p(plaf(q), .225*q + .02, .16, (-.1, .1)[q % 2])
        [p(clic(3000 + 300*(q % 3)), .45*q + .2, .08, .2) for q in range(7)]
    if i == 21:
        p(graznido(1200, 500, .60, .5, 1, 95), .10, .50); p(fuu(.3, 600, 2400), .30, .26, .3); p(papel(.2), .32, .16, .4); p(pum(130, 48, .34, 900), .86, .70); p(plumas(.9, 14), .42, .16); p(papel(.12), .98, .14, .5); p(madera(700, .08), 1.05, .10, -.3); p(papel(.10), 1.20, .10, -.3)
        p(AS.triste(), 1.10, .16, 0, .3); p(corneta(), 1.72, .20, -.2, .3)
    if i == 22: [p(plaf(q), a, .08) for q, a in enumerate((.62, .80, .96))]; p(corneta((('G5', 0, .30), ('E5', .34, .30), ('C5', .68, .60))), 1.0, .10, -.2, .4)


# ------------------------------------------------------------------------------ música de muelle
MEL = [[('G4', 0, .5), ('C5', .5, .5), ('C5', 1, .5), ('C5', 1.5, .5), ('E5', 2, .9), ('C5', 3, .9)], [('D5', 0, .5), ('D5', .5, .5), ('D5', 1, .5), ('B4', 1.5, .5), ('G4', 2, 1.4)],
       [('C5', 0, .5), ('E5', .5, .5), ('G5', 1, .9), ('E5', 2, .5), ('C5', 2.5, .5), ('E5', 3, .9)], [('D5', 0, 1.4), ('B4', 1.5, .4), ('G4', 2, 1.4)],
       [('G4', 0, .5), ('C5', .5, .5), ('C5', 1, .5), ('C5', 1.5, .5), ('E5', 2, .9), ('G5', 3, .9)], [('A5', 0, .9), ('G5', 1, .5), ('E5', 1.5, .5), ('F5', 2, .9), ('D5', 3, .9)],
       [('E5', 0, .5), ('C5', .5, .5), ('D5', 1, .5), ('B4', 1.5, .5), ('C5', 2, .9), ('A4', 3, .9)], [('G4', 0, .9), ('B4', 1, .5), ('D5', 1.5, .5), ('C5', 2, 1.4)]]
ACO = ['C', 'G', 'C', 'G', 'C', 'F', 'C', 'C']

def pista(ESC, FPS):
    AS.MEL, AS.ACO = MEL, ACO; AS.clarinete = acordeon          # el tema del muelle, con acordeón
    d = [round(e['dur']*FPS)/FPS for e in ESC]; t0 = np.concatenate([[0], np.cumsum(d)]); total = float(t0[-1]); S, M = Mezcla(total + .4, False), Mezcla(total + .4, False)
    for i in range(len(ESC)): efectos(S, i, float(t0[i]), d[i])
    S.poner(mar(total + .4), 0, .07, 0, .3); S.poner(lejanas(total*.9, int(total/6), 11), 0, .10, -.3, .4)
    s = lambda i, a=0.0: float(t0[i]) + a
    AS.tramo(M, 0, s(6, 0), 'calma', .74); AS.tramo(M, s(6, 0), s(7, 0), 'calma', .55); AS.tramo(M, s(7, 0), s(11, 0), 'paseo', .60); AS.tramo(M, s(11, 0), s(20, 0), 'pelea', .50); AS.tramo(M, s(20, 0), s(21, 0), 'baile', .90)
    ir = respuesta_sala(1.1, .5, 9); out = []
    for Z, q in ((S, 1.0), (M, 1.0)):
        moj = np.array([signal.oaconvolve(Z.envio[c], ir[c])[:Z.n] for c in range(2)]); out.append((Z.seco + moj*.9)*q)
    sfx, mus = out; e = paso_bajo(np.abs(sfx).max(0), 6); du = 1/(1 + np.clip(e, 0, 1)*2.2); x = sfx*.95 + mus*du*.88; n = int(total*SR); x = x[:, :n]; t = np.arange(n)/SR; x = x*np.minimum(1, (total - t)/.7).clip(0, 1); return dominar(paso_alto(x, 35), -17.0, .86)

def junta(salida):
    import gaviota_video as GV
    A = GV.AV; f = f'{A.OUT}/lista.txt'; open(f, 'w').writelines(f"file '{A.OUT}/escena_{i:02d}.mp4'\n" for i in range(len(GV.ESCENAS)))
    x = pista(GV.ESCENAS, A.FPS); w = f'{A.OUT}/sonido.wav'; guardar(x, w); tmp = salida.replace('.mp4', '.tmp.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f, '-i', w, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '23', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', tmp], check=True); os.replace(tmp, salida); print(salida, round(x.shape[1]/SR, 2), 's')


# ------------------------------------------------------------------------------ los del juego: juego/audio/efectos/gaviota_*.ogg
CARPETA = os.path.join(os.path.dirname(AQUI), 'juego/audio/efectos')
# nombre del sonido -> (escena de efectos(), segundos, volumen en el juego): cada uno empieza junto con su animación
JUEGA = {'anuncia': (1, 4.4, -13.0), 'acicala': (2, 3.8, -15.0), 'pisotea': (3, 3.6, -14.0), 'ladea': (4, 2.8, -15.0), 'rie': (5, 2.6, -11.0),
         'te_vio': (11, 1.7, -8.0), 'picotazo': (12, 1.0, -8.0), 'aletazo': (13, 1.05, -8.0), 'grito': (14, 2.7, -5.0), 'bandada': (15, 3.4, -6.0),
         'picada': (16, 2.2, -6.0), 'baila': (20, 3.6, -9.0), 'muere': (21, 2.6, -6.0)}

PEGA = {'picotazo': .47, 'aletazo': .52}          # sus golpes normales: en el juego la animación corre hasta pegar a los 0,2475 s y sigue a 1,15

class Corrida(Mezcla):
    """Mezcla con el tiempo corrido como el golpe normal del juego (criatura_comun.gd: CONTACTO y DESPUES)."""
    def __init__(s, seg, pega): super().__init__(seg, False); s.pega = pega
    def poner(s, x, t, *a, **k):
        c = .2475; t = t*c/s.pega if t < s.pega else c + (t - s.pega)/1.15
        return super().poner(x, t, *a, **k)

def de_juego():
    """Uno por animación (sin los golpes que recibe el rival: esos los pone el juego cuando pega) y la voz cuando le duele."""
    global JUEGO
    JUEGO = True; S = {}
    for n, (i, T, db) in JUEGA.items():
        Z = Corrida(T + .6, PEGA[n]) if n in PEGA else Mezcla(T + .6, False); efectos(Z, i, 0.0, T); S[n] = Z
    for k, (f0, f1, r) in enumerate(((1350, 900, .5), (1450, 820, .6), (1250, 960, .45))): S[f'herido_{k + 1}'] = pico(mix(graznido(f0, f1, .22, r, 1, 120 + k), puf()*.25))
    S['paso'] = plaf(0)*.8
    return S

def juego(solo=()):
    import json
    ind = os.path.join(CARPETA, 'indice.json'); d = json.load(open(ind, encoding='utf-8')); ir = respuesta_sala(.45, .4, 9); largo = {}
    DB = {**{n: v[2] for n, v in JUEGA.items()}, 'herido_1': -10.0, 'herido_2': -10.0, 'herido_3': -10.0, 'paso': -20.0}
    for n, Z in de_juego().items():
        if solo and n not in solo: continue
        if isinstance(Z, Mezcla): y = (Z.seco + np.array([signal.oaconvolve(Z.envio[c], ir[c])[:Z.n] for c in range(2)])*.6).mean(0)
        else: y = np.asarray(Z, float)
        y = paso_alto(y, 42); u = np.nonzero(np.abs(y) > np.abs(y).max()*10**(-50/20))[0]; y = y[:u[-1] + 1].copy(); f = min(int(.03*SR), len(y)); y[-f:] *= np.linspace(1, 0, f)
        y = np.tanh(y/np.abs(y).max()*1.4)/np.tanh(1.4)*.90; guardar(y, os.path.join(CARPETA, f'gaviota_{n}.ogg'), calidad=3); largo[n] = round(len(y)/SR, 2); d['volumen_db'][f'gaviota_{n}'] = DB[n]
    open(ind, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1)); print(len(largo), 'sonidos', largo)

if __name__ == '__main__':
    if sys.argv[1:2] == ['pista']: import gaviota_video as GV; guardar(pista(GV.ESCENAS, GV.AV.FPS), sys.argv[2])
    elif sys.argv[1:2] == ['juego']: juego(sys.argv[2:])
    elif sys.argv[1:2] == ['efecto']: guardar(globals()[sys.argv[3]](*[float(q) for q in sys.argv[4:]])*.8, sys.argv[2])
