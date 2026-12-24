"""Sonido del video de la Cabra montañista: su voz (balidos y canto tirolés, por armónicos), sus ruidos y una música de montaña.

De fondo, el viento de las cumbres y cencerros lejanos. La música es un tema alpino con acordeón (en calma, paseo y baile) y cuerdas
cortas en la pelea; el tema salta como un canto tirolés.

Uso: python3 herramientas/cabra_sonido.py pista salida.wav          la pista entera del video
     python3 herramientas/cabra_sonido.py efecto salida.wav nombre [args]
     python3 herramientas/cabra_sonido.py --juego                     los del juego: juego/audio/efectos/cabra_*.ogg y su volumen en indice.json

En el juego los golpes normales van más rápido que en la animación suelta (el daño llega a los 0,2475 s del aviso, ver CONTACTO en
monstruo3d.gd): sus sonidos se corren igual que juego3d/combate/cabra_montanista.gd corre la animación, y no llevan el golpe que pega (lo
pone el juego cuando alcanza al jugador).
"""
import math, os, subprocess, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); sys.path.insert(0, os.path.join(AQUI, 'audio'))
from sinte import *
from scipy import signal
from efectos import mix, T, sen, barrido, soplido, golpe_seco, metalico, crepitar
import ardilla_sonido as AS
from ardilla_sonido import env, pico, fuu, ras, pop, madera, cachetada, pum, tin, tobogan, ronquido, pajaro, chillido
from voces import habla
JUEGO = False
TAU_ = 2*math.pi


# ------------------------------------------------------------------------------ su voz
def balido(f0=330, seg=.55, ronco=.30, v=1.0, sem=1, sube=1.0):
    """El "meeé-e-e" de cabra: vocal e con temblor de garganta (8 por segundo) y una caída al final. Más grave de lo que uno escribiría."""
    x = habla(seg, [(0, f0*.92*sube), (.20, f0*1.06*sube), (.75, f0), (1, f0*.86)], [(0, 'm'), (.08, 'e'), (.85, 'e'), (1, 'a')], amp=((0, 0), (.06, 1), (.80, .85), (1, 0)), aire=.07, ronco=ronco, vib=.05, vib_hz=8.0, talla=1.05, sem=sem)
    n = len(x); t = np.arange(n)/SR; return pico(x*(.62 + .38*np.abs(np.sin(np.pi*8.0*t))), v)
def beh(f=360, seg=.18, sem=3): return balido(f, seg, .45, 1.0, sem)
def tirolesa(notas, sem=10, vocal=('o', 'a', 'i', 'u')):
    """Canto tirolés: salta entre la voz de pecho y la de cabeza ("jo-la-ri-di"), con un quiebre en cada salto."""
    y = np.zeros(int((sum(d for _, d in notas) + .4)*SR)); a = 0.0
    for k, (f, d) in enumerate(notas):
        x = habla(d + .04, [(0, f*.97), (.12, f), (1, f*(1.0 if k < len(notas) - 1 else .94))], [(0, 'l' if k % 2 else 'u'), (.18, vocal[k % len(vocal)]), (1, vocal[k % len(vocal)])], amp=((0, 0), (.08, 1), (.85, .9), (1, 0)), aire=.05, ronco=.12, vib=.02 + .02*(k == len(notas) - 1), vib_hz=6.0, talla=1.0, sem=sem + k)
        i = int(a*SR); y[i:i + len(x)] += x[:len(y) - i]; a += d
    return pico(y)
JODEL = [(392, .16), (587, .16), (494, .16), (784, .34), (659, .16), (523, .16), (392, .50)]
def hmm(f=300, seg=.40): return pico(habla(seg, [(0, f*.9), (.6, f*1.15), (1, f*1.25)], [(0, 'm'), (1, 'm')], aire=.02, talla=1.0, sem=8))
def ajem(): return pico(habla(.34, [(0, 260), (.5, 300), (1, 240)], [(0, 'a'), (.4, 'e'), (1, 'm')], ronco=.3, talla=.95, sem=14))
def sopla(seg=.5): return pico(mix(soplido(seg, 300, 1600, .8, .35), habla(seg, [(0, 200), (1, 180)], [(0, 'u'), (1, 'u')], aire=.6, amp=((0, 0), (.2, .25), (1, 0)), sem=15)*.4))
def brr(seg=.6): n, t = T(seg); return pico(habla(seg, [(0, 240), (1, 220)], [(0, 'u'), (1, 'u')], ronco=.9, aire=.1, sem=16)*(.5 + .5*np.sign(np.sin(TAU_*26*t))))
def ip(f=2300, seg=.07): return chillido(f, f*1.2, seg)          # la pica: iip

# ------------------------------------------------------------------------------ ruidos
def toc(k=0):
    """Pezuña en la roca: un golpe seco de madera dura con un clic arriba."""
    return pico(mix(madera(980 + 70*(k % 3), .06), golpe_seco(220 + 15*(k % 2), 110, .07, .5, 2600)*.7))
def cencerro(f=520, seg=1.4, sem=0): return pico(metalico(f, seg, (1, 1.48, 2.21, 2.98), 4.2))
def viento(seg, sem=2):
    """Viento de las cumbres: ruido que sopla y silba, con rachas."""
    n = int(seg*SR); t = np.arange(n)/SR; r = np.random.default_rng(sem); k = max(2, int(seg/1.8)); g = np.interp(t, np.linspace(0, seg, k), r.uniform(.25, 1, k))
    return pico(paso_banda(ruido(n, sem), 250, 1400)*g + .35*paso_banda(ruido(n, sem + 1), 1800, 4200)*g**3)
def silba(seg=.30, f0=500, f1=2400): return fuu(seg, f0, f1, .5)
def cuerda_vuelta(seg=.62, vueltas=4): n, t = T(seg); return pico(paso_banda(ruido(n, 21), 400, 2600)*(.25 + .75*np.abs(np.sin(np.pi*vueltas*t/seg))**3)*np.minimum(t/.05, 1))
def clin(f=2600): return tin(f, .35)
def clac(): return pico(mix(madera(1500, .05), tin(3100, .18)*.4))
def tirante(): n, t = T(.22); return pico(sen(barrido(.22, 120, 95, 1.0))*np.exp(-t/.08)*np.minimum(t/.003, 1) + .5*paso_banda(ruido(n, 22), 300, 1500)*np.exp(-t/.03))
def avalancha(seg=1.6):
    """La caída del salto: un golpe grave, piedras que ruedan y nieve que sopla."""
    n, t = T(seg); r = paso_bajo(ruido(n, 31), 180)*np.exp(-t/.55); return pico(mix(pum(110, 38, .9, 700), r*1.0, crepitar(seg*.8, 60, 1.0)*.5, soplido(seg, 300, 2200, .8, .15)*.35))
def piedrita(k=0): return pico(madera(1300 + 160*(k % 4), .05))
def clava(): return pico(mix(pum(170, 70, .22, 1800), ras(.10, 1100)*.6))
def flamea(seg=.6, f=11): n, t = T(seg); return pico(paso_banda(ruido(n, 40), 900, 4500)*(.3 + .7*np.abs(np.sin(np.pi*f*t))**2)*np.minimum(t/.03, 1)*np.minimum((seg - t)/.05, 1).clip(0, 1))
def frota(seg=1.2, f=8.8): n, t = T(seg); return pico(paso_banda(ruido(n, 41), 700, 3800)*(.25 + .75*np.abs(np.sin(np.pi*f*t)))*np.minimum(t/.05, 1)*np.minimum((seg - t)/.08, 1).clip(0, 1))
def corneta(notas=(('C5', 0, .14), ('F5', .16, .14), ('A5', .32, .14), ('C6', .48, .42))):
    y = np.zeros(int((max(a + d for _, a, d in notas) + .4)*SR))
    for q, a, d in notas: x = metal(frec(nota(q)), d, .7); i = int(a*SR); y[i:i + len(x)] += x[:len(y) - i]
    return pico(y)


# ------------------------------------------------------------------------------ qué suena en cada escena
def efectos(Z, i, t0, dur):
    p = lambda x, t, v=.5, pan=0.0, rev=.16: Z.poner(x, t0 + t, v, pan, rev); g = (lambda *a: None) if JUEGO else p
    if i == 0: p(hmm(260, .5), 1.10, .14); [p(pop(240 + 30*(q % 2), .05), .2 + q*.48, .06) for q in range(8)]; p(ip(2400), .55, .07, .3); p(ip(2600), 3.75, .06, .3)
    if i == 1:
        p(ras(.10, 1400), .30, .14, .3); p(clac(), .52, .18, .2); p(madera(1100, .05), .78, .16, .2); p(clin(2900), .80, .10, .2)
        p(hmm(280, .7), 1.40, .14); p(beh(380, .20, 4), 2.66, .30); p(ip(2500), 2.70, .10, .3); p(clac(), 3.62, .24, .2); p(clin(3200), 3.64, .12, .2); p(ras(.10, 1400), 4.10, .12, .3)
    if i == 2:
        p(ras(.12, 1200), .30, .12, -.3); p(flamea(.5, 10), .60, .16, -.2); p(silba(.20, 600, 1800), 1.10, .14, -.2); p(clava(), 1.32, .50, -.2); p(ras(.20, 900), 1.34, .16, -.2)
        p(ajem(), 1.60, .22); p(tirolesa(JODEL, 20), 1.98, .55, 0, .28); p(flamea(1.2, 11), 2.2, .08, -.3); p(ip(2500), 3.10, .08, .3); p(ras(.14, 1000), 3.55, .16, -.2); p(ras(.10, 1400), 4.15, .10, -.3)
    if i == 3:
        p(frota(1.25, 8.8), .15, .24); p(sopla(.30), 1.80, .30); p(sopla(.30), 2.10, .28); p(brr(.80), 2.50, .26)
        for q in range(int(.8/.091)): p(toc(q), 2.50 + .091*q, .18, (-.12, .12)[q % 2])
    if i == 4:
        p(clin(2200), .30, .14, -.1); p(hmm(260, .45), .60, .16); [p(madera(1700, .04), a, .22) for a in (1.05, 1.30, 1.55)]; p(clin(3300), 1.06, .06)
        p(habla(.40, [(0, 260), (1, 200)], [(0, 'e'), (1, 'e')], ronco=.2, talla=1.0, sem=18), 1.90, .22); p(beh(360, .22, 6), 2.75, .26); p(silba(.18, 700, 1500), 2.60, .10)
    if i == 5: p(ronquido(), .30, .24, 0, .22); p(AS.tobogan(560, 280, 1.30, .03, 6), 2.25, .06, 0, .3); p(ip(3000, .05), 1.60, .04, .3); p(ip(2900, .05), 3.60, .04, .3)
    if i == 6:
        for q in range(6): p(toc(q), .42*q + .02, .30, (-.1, .1)[q % 2])
    if i == 7:
        for q in range(10): p(toc(q), .24*q + .02, .32, (-.1, .1)[q % 2])
        p(viento(2.4, 8), 0, .10, 0, .2); p(flamea(2.3, 13), .05, .07)
    if i == 8: [p(toc(q), .40*q + .02, .24, (-.15, .15)[q % 2]) for q in range(4)]
    if i == 9: p(fuu(.10, 900, 2600), .08, .16); p(tin(2400, .4), .10, .18); p(beh(420, .26, 7), .22, .40); p(ip(2800, .08), .14, .10, .3); p(pop(300, .07), .28, .14, .3); p(toc(0), 1.00, .32); p(ras(.18, 700), 1.01, .20)
    if i == 10:
        p(toc(1), .05, .20); p(silba(.24, 400, 2000), .36, .34); g(pum(160, 55, .32), .47, .60); g(cachetada(), .47, .40); g(clin(1900), .48, .16, 0, .3); p(beh(380, .20, 9), .60, .26)
    if i == 11:
        p(silba(.30, 500, 2600), .38, .36, .2); g(cachetada(), .54, .55, .3); g(clin(2600), .55, .30, .3); g(pum(170, 70, .22), .54, .40, .3); p(beh(400, .20, 10), .70, .22)
    if i == 12:
        p(cuerda_vuelta(.70, 4), .12, .32, .1); p(silba(.30, 600, 2200), .84, .36); p(fuu(.30, 2400, 800), .90, .20, .2)
        g(clin(2000), 1.12, .34, .4); g(madera(800, .08), 1.12, .24, .4); p(tirante(), 1.42, .42); g(pum(150, 60, .25), 1.45, .40, .3); p(tirante(), 1.87, .46); g(pum(150, 60, .25), 1.90, .45, .2); p(beh(360, .30, 11), 1.95, .30)
        p(cuerda_vuelta(.40, 3), 2.10, .18); p(clin(2700), 2.45, .14)
    if i == 13:
        p(toc(0), .20, .28); p(ras(.20, 800), .21, .18); p(clac(), .36, .18); p(clin(3000), .38, .10); p(fuu(.24, 300, 1800), .56, .30); p(beh(440, .22, 12), .58, .30)
        p(viento(.80, 3), .62, .26, 0, .2); p(fuu(.50, 2400, 500), .86, .30); g(avalancha(1.6), 1.38, 1.0, 0, .2); g(cachetada(), 1.38, .45)
        for k in range(6): g(piedrita(k), 1.70 + .12*k + .05*(k % 2), .12, (-.5, -.2, .1, .4, -.3, .3)[k])
        for q, a in enumerate((1.86, 2.13, 2.39)): p(toc(q), a, .26)
    if i == 14: g(cachetada(), 0, .70, -.2, .2); g(pum(180, 70, .20), 0, .40); p(beh(460, .20, 13), .03, .40); p(ip(2800, .06), .06, .08, .3)
    if i == 15: g(cachetada(), 0, .85, 0, .2); g(pum(190, 45, .5), 0, .80); g(clin(1320), .01, .18, 0, .35); p(balido(400, .45, .5, 1, 14, 1.15), .04, .50); p(ip(3000, .08), .14, .12, .3); [p(toc(q), a, .22) for q, a in enumerate((.25, .55, .85))]
    if i == 16: [p(pajaro(q % 3), .06 + .20*q, .08, .6*math.sin(2*np.pi*.83*(.06 + .2*q)), .3) for q in range(11)]; p(tobogan(320, 420, 2.2, .13, 1.25), .02, .05); p(hmm(240, .7), .5, .14); p(clin(3000), 1.3, .06, .2)
    if i == 17:
        p(tirolesa([(392, .14), (587, .14), (494, .14), (784, .30)], 30), .30, .45, 0, .28); p(tirolesa([(440, .14), (659, .14), (523, .14), (880, .30)], 34), 1.05, .45, 0, .28)
        p(tirolesa([(392, .14), (587, .14), (494, .14), (784, .30)], 38), 1.80, .45, 0, .28); p(tirolesa(JODEL, 42), 2.55, .55, 0, .3)
        for q in range(15): p(toc(q), .225*q + .02, .18, (-.1, .1)[q % 2])
        [p(ip(2600 + 200*(q % 2), .06), .4 + .44*q, .06, .3) for q in range(7)]
    if i == 18:
        p(balido(360, .70, .5, 1, 20, 1.0), .10, .45); p(fuu(.3, 600, 2400), .40, .26, .3); p(pum(130, 48, .40, 900), .90, .75); p(ras(.30, 700), .92, .26); p(clin(1700), .95, .12, .2)
        p(ip(2600), 1.10, .12, .3); p(flamea(.4, 12), 1.22, .14, -.2); p(clava(), 1.68, .40, -.1); p(ip(3000, .10), 1.80, .10, .3); p(AS.triste(), 1.20, .16, 0, .3); p(corneta(), 1.95, .20, -.2, .3)
    if i == 19: [p(toc(q), a, .08) for q, a in enumerate((.62, .80, .96))]; p(flamea(2.6, 9), .2, .05); p(corneta((('C5', 0, .30), ('A4', .34, .30), ('F4', .68, .60))), 1.0, .10, -.2, .4)


# ------------------------------------------------------------------------------ música de montaña: un tema que salta como canto tirolés
MEL = [[('C5', 0, .5), ('F5', .5, .5), ('A5', 1, .5), ('C6', 1.5, .5), ('A5', 2, .9), ('F5', 3, .9)], [('G5', 0, .5), ('A5', .5, .5), ('Bb5', 1, .5), ('G5', 1.5, .5), ('E5', 2, 1.4)],
       [('C5', 0, .5), ('E5', .5, .5), ('G5', 1, .5), ('C6', 1.5, .5), ('Bb5', 2, .9), ('G5', 3, .9)], [('A5', 0, .5), ('G5', .5, .5), ('F5', 1, .9), ('C5', 2, 1.4)],
       [('F5', 0, .5), ('A5', .5, .5), ('C6', 1, .9), ('D6', 2, .5), ('C6', 2.5, .5), ('A5', 3, .9)], [('Bb5', 0, .9), ('A5', 1, .5), ('G5', 1.5, .5), ('F5', 2, .9), ('D5', 3, .9)],
       [('C5', 0, .5), ('D5', .5, .5), ('E5', 1, .5), ('G5', 1.5, .5), ('C6', 2, .5), ('Bb5', 2.5, .5), ('G5', 3, .9)], [('F5', 0, .9), ('C5', 1, .5), ('A4', 1.5, .5), ('F4', 2, 1.4)]]
ACO = ['F', 'C', 'C', 'F', 'F', 'Bb', 'C', 'F']
MEL2 = [[('D5', 0, .5), ('F5', .5, .5), ('A5', 1, .5), ('D6', 1.5, .9), ('C#6', 2.5, .5), ('D6', 3, .9)], [('A5', 0, .5), ('G5', .5, .5), ('F5', 1, .5), ('E5', 1.5, .5), ('D5', 2, .9), ('A4', 3, .9)],
        [('Bb4', 0, .5), ('D5', .5, .5), ('F5', 1, .5), ('Bb5', 1.5, .9), ('A5', 2.5, .5), ('G5', 3, .9)], [('A5', 0, .5), ('G5', .5, .5), ('E5', 1, .5), ('C#5', 1.5, .5), ('A4', 2, 1.4)],
        [('D5', 0, .5), ('A5', .5, .5), ('F5', 1, .5), ('D6', 1.5, .9), ('C6', 2.5, .5), ('Bb5', 3, .9)], [('G5', 0, .5), ('Bb5', .5, .5), ('D6', 1, .9), ('C6', 2, .5), ('Bb5', 2.5, .5), ('A5', 3, .9)],
        [('A5', 0, .5), ('E5', .5, .5), ('C#5', 1, .5), ('E5', 1.5, .5), ('A5', 2, .9), ('G5', 3, .9)], [('F5', 0, .5), ('E5', .5, .5), ('D5', 1, .9), ('A4', 2, 1.4)]]
ACO2 = ['Dm', 'Dm', 'Bb', 'A', 'Dm', 'Gm', 'A', 'Dm']

def pista(ESC, FPS):
    AS.MEL, AS.ACO, AS.MEL2, AS.ACO2 = MEL, ACO, MEL2, ACO2; AS.clarinete = acordeon          # el tema de la montaña, con acordeón
    d = [round(e['dur']*FPS)/FPS for e in ESC]; t0 = np.concatenate([[0], np.cumsum(d)]); total = float(t0[-1]); S, M = Mezcla(total + .4, False), Mezcla(total + .4, False)
    for i in range(len(ESC)): efectos(S, i, float(t0[i]), d[i])
    S.poner(viento(total + .4), 0, .08, 0, .3)
    r = np.random.default_rng(5)
    for k in range(int(total/5)): S.poner(cencerro(r.uniform(430, 640), 1.4), r.uniform(0, total - 1), .05, r.uniform(-.6, .6), .4)          # cencerros lejanos
    s = lambda i, a=0.0: float(t0[i]) + a
    AS.tramo(M, 0, s(5, 0), 'calma', .74); AS.tramo(M, s(5, 0), s(6, 0), 'calma', .55); AS.tramo(M, s(6, 0), s(9, 0), 'paseo', .60); AS.tramo(M, s(9, 0), s(17, 0), 'pelea', .50); AS.tramo(M, s(17, 0), s(18, 0), 'baile', .80)
    ir = respuesta_sala(1.3, .45, 9); out = []
    for Z, q in ((S, 1.0), (M, 1.0)):
        moj = np.array([signal.oaconvolve(Z.envio[c], ir[c])[:Z.n] for c in range(2)]); out.append((Z.seco + moj*.9)*q)
    sfx, mus = out; e = paso_bajo(np.abs(sfx).max(0), 6); du = 1/(1 + np.clip(e, 0, 1)*2.2); x = sfx*.95 + mus*du*.88; n = int(total*SR); x = x[:, :n]; t = np.arange(n)/SR; x = x*np.minimum(1, (total - t)/.7).clip(0, 1); return dominar(paso_alto(x, 35), -16.5, .86)

def junta(salida):
    import cabra_video as CV
    A = CV.AV; f = f'{A.OUT}/lista.txt'; open(f, 'w').writelines(f"file '{A.OUT}/escena_{i:02d}.mp4'\n" for i in range(len(CV.ESCENAS)))
    x = pista(CV.ESCENAS, A.FPS); w = f'{A.OUT}/sonido.wav'; guardar(x, w); tmp = salida.replace('.mp4', '.tmp.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f, '-i', w, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '23', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', tmp], check=True); os.replace(tmp, salida); print(salida, round(x.shape[1]/SR, 2), 's')


# ------------------------------------------------------------------------------ los del juego: un .ogg por clip, con los mismos sonidos del video
CONTACTO = .2475; DESPUES = 1.15
def golpe_en(c): return lambda t: t*CONTACTO/c if t <= c else CONTACTO + (t - c)/DESPUES
def a_(r): return lambda t: t/r
class _Corrida:
    """Una Mezcla que corre los tiempos con un reloj: lo que en el clip pasa en t suena en reloj(t)."""
    def __init__(s, Z, reloj): s.Z, s.reloj = Z, reloj
    def poner(s, x, t, v=.5, pan=0.0, rev=.16): s.Z.poner(x, s.reloj(t), v, pan, rev)

def clip_juego(i, seg, reloj=lambda t: t, sin_golpe=False, bucle=False, tope=.88):
    global JUEGO
    Z = Mezcla(seg + .5, False); JUEGO = sin_golpe; efectos(_Corrida(Z, reloj), i, 0.0, seg); JUEGO = False
    ir = respuesta_sala(.8, .45, 9); x = Z.seco.mean(0) + .6*signal.oaconvolve(Z.envio.mean(0), ir[0])[:Z.n]
    n = int(round(seg*SR)); x = paso_alto(x[:n], 60); pk = np.abs(x).max() or 1.0; x = x*(tope/pk) if bucle or pk > tope else x*min(tope/pk, 1.6)
    k = int(.04*SR); x[-k:] *= np.linspace(1, 0, k)**1.5; return x
def corto(seg, *capas):
    Z = Mezcla(seg, False)
    for t, x, v in capas: Z.poner(x, t, v, 0, .05)
    x = Z.seco.mean(0); x = x*min(.85/(np.abs(x).max() or 1), 1.6); k = int(.03*SR); x[-k:] *= np.linspace(1, 0, k)**1.5; return x
JUEGO_SON = {                                                      # nombre: (cómo se hace, volumen en dB). i = escena de cabra_video.py, con su clip
    'cabra_catalejo': (lambda: clip_juego(1, 4.6), -15), 'cabra_cumbre': (lambda: clip_juego(2, 4.6), -13), 'cabra_frio': (lambda: clip_juego(3, 3.8), -15),
    'cabra_brujula': (lambda: clip_juego(4, 3.8), -15), 'cabra_alerta': (lambda: clip_juego(9, 1.6/1.3, a_(1.3)), -8),
    'cabra_cabezazo': (lambda: clip_juego(10, .47*CONTACTO/.47 + (1.0 - .47)/DESPUES, golpe_en(.47), True), -8),
    'cabra_gancho': (lambda: clip_juego(11, CONTACTO + (1.1 - .55)/DESPUES, golpe_en(.55), True), -8),
    'cabra_garfio': (lambda: clip_juego(12, 2.6), -6), 'cabra_salto': (lambda: clip_juego(13, 2.8), -5),
    'cabra_burla': (lambda: clip_juego(2, 4.6/1.2, a_(1.2)), -11), 'cabra_victoria': (lambda: clip_juego(17, 3.6), -9), 'cabra_muere': (lambda: clip_juego(18, 2.8), -6),
    'cabra_herido_1': (lambda: corto(.40, (0, beh(430, .24, 31), .9), (.02, toc(1), .3)), -11),
    'cabra_herido_2': (lambda: corto(.42, (0, beh(470, .26, 32), .9), (.03, cachetada(), .25)), -11),
    'cabra_herido_3': (lambda: corto(.46, (0, balido(410, .34, .45, 1, 33, 1.1), .9), (.01, ip(2800, .06), .25)), -11),
    'cabra_paso': (lambda: corto(.34, (0, toc(0), .9), (.17, toc(1), .8)), -19)}
def para_el_juego():
    import json
    base = os.path.join(os.path.dirname(AQUI), 'juego', 'audio', 'efectos'); ind = os.path.join(base, 'indice.json'); d = json.load(open(ind, encoding='utf-8'))
    for n, (f, db) in JUEGO_SON.items(): x = f(); guardar(x, os.path.join(base, n + '.ogg')); d['volumen_db'][n] = db; print('%-16s %.2f s  pico %.2f  %d dB' % (n, len(x)/SR, np.abs(x).max(), db))
    with open(ind, 'w', encoding='utf-8') as f: json.dump(d, f, ensure_ascii=False, indent=1)

if __name__ == '__main__':
    if sys.argv[1:2] == ['--juego']: para_el_juego(); sys.exit()
    if sys.argv[1:2] == ['pista']: import cabra_video as CV; guardar(pista(CV.ESCENAS, CV.AV.FPS), sys.argv[2])
    elif sys.argv[1:2] == ['efecto']: guardar(globals()[sys.argv[3]](*[float(q) for q in sys.argv[4:]])*.8, sys.argv[2])
