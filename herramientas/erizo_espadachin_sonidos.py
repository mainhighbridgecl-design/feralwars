"""Sonidos del Erizo Espadachín (107): uno por animación, sintetizados y puestos en los segundos exactos de cada gesto.

Tres sellos: el acero de la aguja (agudo y limpio), las espuelas en cada paso y las púas, que cuando se eriza repiquetean como castañuelas.
Habla en su idioma, una vocecita nasal y muy digna: «¡ja!», «¡ajá!», «¡olé!», «hmmm», «ejem».

Uso: python3 herramientas/erizo_espadachin_sonidos.py <carpeta de salida> [Clip ...]
"""
import math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.join(AQUI, 'audio')]
import efectos as ef
from sinte import SR, ruido, paso_bajo, paso_alto, paso_banda, campana as campanita, pizz, punteo, frec, nota
from raton_ladron_sonidos import N_, env, tin, tela, zum, filo, caida, resorte, Pista, escribir
from voces import habla
import erizo_espadachin_clips as ec

TAU = 2*math.pi
# ------------------------------------------------------------------ la voz
def ja(v=1.0, f=330, seg=.19, sem=1, letra='a'): return habla(seg, [(0, f*1.02), (.25, f*1.18), (1, f*.78)], [(0, letra), (1, letra)], sopla=.8, v=v, sem=sem)
def jajaja(k=4, f=350, cada=.15, v=1.0, sem=3, letra='a'):
    x = np.zeros(N_(k*cada + .2))
    for i in range(k): s = ja(1 - .12*i, f*(1 - .05*i), cada*.95, sem + i, letra); j = N_(i*cada); x[j:j + len(s)] += s
    return x*v
def aja(v=1.0, f=320, sem=2): a, b = habla(.10, [(0, f*.95), (1, f)], [(0, 'a'), (1, 'a')], v=.7, sem=sem), habla(.30, [(0, f*1.15), (.3, f*1.42), (1, f*1.05)], [(0, 'a'), (1, 'a')], sopla=.9, vib=.012, sem=sem + 1); return np.concatenate([a, np.zeros(N_(.015)), b])*v
def ole(v=1.0, f=300): return habla(.68, [(0, f), (.22, f*1.06), (.34, f*1.45), (.70, f*1.40), (1, f*1.0)], [(0, 'o'), (.22, 'o'), (.29, 'l'), (.36, 'e'), (1, 'e')], [(0, 0), (.04, .9), (.22, .9), (.28, .45), (.36, 1), (.78, .9), (1, 0)], vib=.022, v=v, sem=5)
def en_guardia(v=1.0, f=285): return habla(.66, [(0, f), (.14, f*1.04), (.32, f*1.50), (.52, f*1.42), (.66, f*1.12), (1, f*.92)], [(0, 'e'), (.09, 'e'), (.14, 'n'), (.19, 'u'), (.27, 'a'), (.47, 'a'), (.53, 'r'), (.61, 'i'), (.71, 'a'), (1, 'a')], [(0, 0), (.03, .8), (.12, .7), (.17, .12), (.21, .9), (.28, 1), (.50, .85), (.56, .22), (.60, .7), (.72, .9), (1, 0)], v=v, sem=6)
def hmm(seg=.55, f=(250, 285, 235), v=1.0, sem=7): return habla(seg, [(0, f[0]), (.45, f[1]), (1, f[2])], [(0, 'm'), (1, 'm')], [(0, 0), (.12, 1), (.8, .8), (1, 0)], v=1.6*v, sem=sem)
def ejem(v=1.0): a = habla(.11, [(0, 260), (1, 235)], [(0, 'e'), (1, 'e')], ronco=.5, sopla=.7, sem=11); b = habla(.17, [(0, 285), (1, 230)], [(0, 'e'), (.4, 'e'), (.6, 'm'), (1, 'm')], ronco=.35, sem=12); return np.concatenate([a, np.zeros(N_(.07)), b])*v
def uf(v=1.0, f=340, sem=13): x = habla(.20, [(0, f*1.25), (.2, f*1.35), (1, f*.70)], [(0, 'u'), (.4, 'o'), (1, 'u')], sopla=.5, ronco=.35, sem=sem); s = paso_banda(ruido(N_(.12), sem), 1500, 6500)*env(N_(.12), .01, .09)*.16; return ef.mix(x, np.pad(s, (N_(.13), 0)))*v
def grito(seg, f, vs, v=1.0, vib=.03, vh=7, ronco=.15, sem=15, sopla=.2): return habla(seg, f, vs, [(0, 0), (.04, 1), (.70, .9), (1, 0)], vib=vib, vib_hz=vh, ronco=ronco, sopla=sopla, v=v, sem=sem)


# ------------------------------------------------------------------ materiales
def acero(v=1.0, f=2650, sem=1, seg=.9, dec=6.0):
    """La aguja que suena: parciales de barra, limpios."""
    r = np.random.default_rng(sem); n = N_(seg); t = np.arange(n)/SR; x = sum(g*np.sin(TAU*f*q*r.uniform(.998, 1.002)*t + r.uniform(0, 6))*np.exp(-t*dec*k) for q, g, k in ((1, .8, 1), (1.74, .7, 1.3), (2.58, .5, 1.9), (3.53, .28, 2.8), (.52, .35, 1.5))); x[:90] += .8*r.standard_normal(90)*np.exp(-np.arange(90)/18); return x*.20*v
def choque(v=1.0, sem=2): return ef.mix(acero(1.0, 2150, sem, 1.0, 5.0), np.pad(acero(.8, 3080, sem + 1, .8, 7.0), (N_(.004), 0)), ef.golpe_seco(900, 420, .05, 1.8, 8000)*.35)*v
def desenvaina(v=1.0, sem=3): return ef.mix(zum(.20, 1800, 6800, .8, .5, .6, sem), np.pad(acero(.45, 3300, sem, .7, 7), (N_(.10), 0)))*v
def espuela(v=1.0, sem=1): r = np.random.default_rng(sem); return ef.mix(tin(r.uniform(5000, 5600), 26, .55, sem, .22), np.pad(tin(r.uniform(6300, 7200), 32, .45, sem + 9, .18), (N_(r.uniform(.012, .03)), 0)))*.62*v
def bota(v=1.0, sem=1): r = np.random.default_rng(sem); return ef.mix(ef.golpe_seco(r.uniform(165, 195), 82, .085, .55, 2300)*.42, np.pad(ef.golpe_seco(r.uniform(760, 900), 420, .022, .9, 5200)*.16, (N_(.004), 0)))*v
def zapatazo(v=1.0): return ef.mix(ef.golpe_seco(230, 62, .20, 1.1, 3000)*.75, ef.golpe_seco(950, 430, .03, 1.2, 6500)*.35, espuela(1.2, 7))*v
def castanuela(v=1.0, sem=1): r = np.random.default_rng(sem); n = N_(.05); t = np.arange(n)/SR; f = r.uniform(1750, 2300); return (np.sin(TAU*f*t)*np.exp(-t*150) + .7*np.sin(TAU*f*1.63*t + 1)*np.exp(-t*190) + .5*r.standard_normal(n)*np.exp(-t*900))*.30*v
def puas(seg, dens=60, v=1.0, sem=1, sube=0.0):
    """Las púas chocando entre sí. dens: golpecitos por segundo; sube: > 0 se acelera hacia el final."""
    r = np.random.default_rng(sem); x = np.zeros(N_(seg + .06)); k = int(seg*dens); ts = np.sort(r.uniform(0, 1, k))
    if sube: ts = ts**(1/(1 + sube))
    for i, q in enumerate(ts): s = castanuela(r.uniform(.25, .9)*(.45 + .55*q if sube else 1 - .55*q), sem + i); f = r.uniform(.8, 1.5); s = np.interp(np.arange(0, len(s), f), np.arange(len(s)), s); j = N_(q*seg); x[j:j + len(s)] += s
    return x*v
def capa(seg, v=1.0, sem=1): return tela(seg, sem, (300, 2600))*1.15*v
def hilo(seg=.20, v=1.0, f=(900, 2100)): n = N_(seg); t = np.arange(n)/SR; return paso_banda(ruido(n, 5), 1800, 7000)*(.4 + .6*np.sin(TAU*np.cumsum(np.linspace(*f, n)*.08)/SR)**2)*env(n, .02, .06)*.30*v
def olla(v=1.0): return ef.mix(ef.golpe_seco(300, 105, .20, 1.0, 3600)*.70, ef.metalico(392, .9, (1, 2.32, 3.86, 5.1), 6.0)*.42, ef.metalico(1180, .35, dec=13)*.16)*v
def rasgueo(acorde, v=1.0, seg=1.1, cada=.014):
    x = np.zeros(N_(seg + .2))
    for i, m in enumerate(acorde): s = punteo(frec(nota(m)), seg, .85); j = N_(i*cada); k = min(len(s), len(x) - j); x[j:j + k] += s[:k]
    return x*.30*v
def botecito(v=1.0, sem=1): return ef.mix(tin(3400 + 260*(sem % 4), 15, .7, sem, .4), ef.metalico(1650 + 130*(sem % 3), .3, dec=12)*.22)*v
def boing(v=1.0): n = N_(.95); t = np.arange(n)/SR; return (np.sin(TAU*118*t)*.6 + np.sin(TAU*236*t + 1)*.45 + np.sin(TAU*471*t)*.22)*(.55 + .45*np.sin(TAU*18*t))*np.exp(-t*4.6)*.50*v
def estrellas(v=1.0, n=5, sem=1, base='E7', cada=.07): x = np.zeros(N_(n*cada + .5)); [x.__iadd__(np.pad(campanita(frec(nota(base) + (0, 4, 7, 12, 16, 19)[i % 6]), .4)*.16, (N_(i*cada), 0))[:len(x)] if len(np.pad(campanita(frec(nota(base) + (0, 4, 7, 12, 16, 19)[i % 6]), .4), (N_(i*cada), 0))) >= len(x) else np.pad(np.pad(campanita(frec(nota(base) + (0, 4, 7, 12, 16, 19)[i % 6]), .4)*.16, (N_(i*cada), 0)), (0, len(x) - N_(i*cada) - len(campanita(440.0, .4))))) for i in range(n)]; return x*v


# ------------------------------------------------------------------ cada animación
def s_idle(P): P.pon(.50, capa(.35, .30, 2)).pon(1.70, hmm(.32, (240, 262, 232), .16)).pon(1.95, puas(.20, 40, .14, 3)); [P.pon(t, bota(.75, i)).pon(t + .008, espuela(.55, i + 3)) for i, t in enumerate((3.46, 3.74, 4.02))]; [P.pon(4.20 + .13*i, paso_banda(ruido(N_(.07), i), 1200, 4200)*env(N_(.07), .012, .04)*.22) for i in range(4)]
def s_guardia(P): [P.pon(.65*i + .30, bota(.40, i)).pon(.65*i + .31, espuela(.30, i + 2)).pon(.65*i + .05, capa(.22, .28, i)) for i in range(2)]
def s_vigilar(P): P.pon(.20, acero(.16, 3100, 4, .5, 9)).pon(.80, hmm(.70, (232, 262, 220), .34)).pon(2.20, capa(.40, .30, 3)).pon(2.72, hmm(.42, (245, 330, 372), .34, 9)); [P.pon(t, tela(.09, int(t*50), (1500, 5200)), .30) for t in (1.05, 1.32, 1.58, 2.95, 3.22, 3.48)]; P.pon(4.10, desenvaina(.22, 5))
def s_caminar(P): [P.pon((.76*i/2) % .76, bota(.95, 3 + i)).pon((.38*i + .012) % .76, espuela(.95, 5 + i)).pon((.38*i + .20) % .76, bota(.30, 7 + i)).pon((.38*i + .14) % .76, capa(.22, .26, i)) for i in range(2)]
def s_correr(P): [P.pon(.20*i, bota(1.1, 6 + i)).pon(.20*i + .008, espuela(1.0, 8 + i)).pon((.20*i + .09) % .40, capa(.16, .50, i + 3)) for i in range(2)]; P.pon(0, puas(.38, 26, .16, 4))
def s_sorpresa(P): P.pon(.15, grito(.26, [(0, 300), (.25, 520), (1, 450)], [(0, 'e'), (1, 'e')], .85, sem=3)).pon(.20, puas(.34, 90, .80, 5)).pon(.21, pizz(frec(nota('E5')), .25)*.42).pon(.27, campanita(frec(nota('B6')), .6)*.34).pon(.46, bota(1.3, 3)).pon(.465, espuela(1.1, 4)).pon(.44, desenvaina(.75, 4)).pon(.62, en_guardia(.72)).pon(.70, puas(.35, 34, .30, 8))
def s_saludo(P): P.pon(.12, desenvaina(.55, 2)).pon(.36, acero(.45, 2900, 3, 1.1, 4)).pon(.62, zum(.26, 3200, 900, .70)).pon(1.00, ef.golpe_seco(520, 300, .05, .8, 4000)*.32).pon(1.05, tin(2850, 14, .45, 4, .5)).pon(1.10, capa(.50, .60, 3)).pon(1.42, bota(.7, 3)).pon(1.48, hmm(.60, (262, 240, 205), .32, 4)).pon(2.04, capa(.45, .55, 5)).pon(2.62, ef.mix(ef.golpe_seco(430, 210, .06, .8, 4200)*.38, tin(2850, 13, .60, 5, .5))).pon(2.74, ja(.34, 300, .16, 4, 'o'))
def s_atusar(P): P.pon(.20, capa(.25, .30, 3)); [P.pon(.60 + .192*i, tela(.12, 20 + i, (2600, 8500)), .42) for i in range(6)]; P.pon(.70, hmm(.95, (250, 300, 262), .32, 3)).pon(1.84, campanita(frec(nota('B6')), .7)*.30).pon(1.86, campanita(frec(nota('E7')), .6)*.20).pon(1.96, aja(.46, 290))
def s_pulir(P):
    P.pon(.08, desenvaina(.40, 3)).pon(.60, habla(.40, [(0, 230), (1, 190)], [(0, 'a'), (1, 'a')], [(0, 0), (.2, .16), (.8, .12), (1, 0)], aire=.75, v=.80, sem=3))
    for i in range(6): P.pon(1.08 + .17*i, ef.mix(tela(.13, 30 + i, (2400, 8800))*.75, paso_banda(np.sin(TAU*np.cumsum(np.linspace(1500, 2300, N_(.10)) if i % 2 == 0 else np.linspace(2200, 1500, N_(.10)))/SR), 1000, 4000)*env(N_(.10), .02, .05)*.07))
    P.pon(2.24, zum(.18, 1500, 4500, .45)); [P.pon(2.44 + .08*i, campanita(frec(nota(m)), .7)*.24) for i, m in enumerate(('E6', 'G#6', 'B6', 'E7'))]; P.pon(2.46, acero(.40, 3150, 4, 1.1, 4)).pon(2.86, hmm(.36, (262, 330, 300), .34, 6))
def s_zurcir(P):
    P.pon(.30, grito(.34, [(0, 390), (.3, 420), (1, 270)], [(0, 'a'), (.55, 'a'), (1, 'i')], .46, sem=4)).pon(.60, tela(.16, 3, (600, 4200)), 1.0).pon(.80, capa(.35, .8, 4))
    for t in (1.28, 2.02): P.pon(t, ef.mix(ef.golpe_seco(1500, 900, .02, 1.2, 9000)*.28, tela(.05, int(t*9), (1800, 6500))*.6)).pon(t + .03, tin(4100, 30, .30, 3, .15)).pon(t + .16, hilo(.26, 1.0))
    P.pon(2.86, ef.golpe_seco(1900, 1200, .02, 1.6, 9500)*.42).pon(2.88, tin(3600, 40, .3, 6, .1)).pon(3.30, capa(.40, .85, 6)).pon(3.36, aja(.60, 310, 7)).pon(3.78, tela(.25, 8, (400, 3000)), .8)
def s_practicar(P):
    P.pon(.08, desenvaina(.5, 3)).pon(.34, zum(.12, 1400, 5400, .9)).pon(.36, ja(.80, 330, .16, 2)).pon(.42, bota(1.0, 2)).pon(.74, zum(.16, 900, 4600, .9, sem=4)).pon(.78, ja(.80, 350, .15, 3)).pon(1.00, zum(.15, 4600, 1200, .9, sem=5)).pon(1.03, ja(.85, 370, .16, 4)).pon(1.34, zum(.12, 1500, 5600, 1.0)).pon(1.36, ja(.95, 390, .16, 5)).pon(1.45, bota(1.2, 5))
    P.pon(1.55, habla(.62, [(0, 430), (.2, 340), (.4, 440), (.6, 330), (.8, 420), (1, 300)], [(0, 'u'), (.2, 'o'), (.4, 'u'), (.6, 'o'), (.8, 'u'), (1, 'o')], v=.70, sem=6)).pon(1.56, capa(.50, .8, 6)); [P.pon(1.62 + .13*i, bota(.55, 9 + i)).pon(1.63 + .13*i, espuela(.6, i)) for i in range(4)]
    P.pon(2.38, pizz(frec(nota('C6')), .10)*.18).pon(3.28, ejem(.62))
def golpe_de(P, t, v, f, sem, tono): P.pon(t - .075, zum(.12, 1300, 6000, v, sem=sem)).pon(t - .06, ja(.95*v, f, .17, sem)).pon(t - .005, ef.mix(acero(.75*v, tono, sem, .55, 9), ef.golpe_seco(420, 140, .10, 1.2, 6000)*.42*v)).pon(t, bota(1.2*v, sem)).pon(t + .01, espuela(.9*v, sem))
def s_estocada(P): P.pon(.03, capa(.18, .6, 3)).pon(.10, tela(.10, 4), .6); golpe_de(P, ec.G_EST, 1.0, 360, 3, 2750); P.pon(.42, puas(.22, 40, .35, 5)).pon(.66, bota(.6, 6)).pon(.67, espuela(.5, 7))
def s_triple(P): P.pon(.03, capa(.14, .5, 3)); [golpe_de(P, g, v, f, i + 3, a) for i, (g, v, f, a) in enumerate(((ec.G_TR1, .75, 330, 2500), (ec.G_TR2, .80, 350, 2720), (ec.G_TR3, 1.12, 400, 3000)))]; P.pon(.92, puas(.30, 40, .40, 5)).pon(1.22, bota(.6, 7)).pon(1.23, espuela(.5, 8))
def s_tajo(P): P.pon(.04, zum(.34, 500, 2200, .75, .9, .5, 2)).pon(.10, hmm(.18, (270, 300, 320), .35)).pon(ec.G_TA1 - .09, zum(.17, 1000, 5600, 1.15, sem=3)).pon(ec.G_TA1 - .06, ja(.95, 350, .18, 3)).pon(ec.G_TA1, ef.mix(acero(.6, 2600, 3, .5, 10), ef.golpe_seco(360, 120, .10, 1.2, 6000)*.42)).pon(ec.G_TA1 + .01, bota(1.1, 4)).pon(ec.G_TA2 - .10, zum(.19, 5200, 1000, 1.2, sem=5)).pon(ec.G_TA2 - .06, ja(1.05, 400, .20, 5)).pon(ec.G_TA2, ef.mix(acero(.75, 2950, 5, .7, 8), ef.golpe_seco(380, 120, .11, 1.2, 6000)*.46)).pon(.80, capa(.30, .7, 6)).pon(1.05, bota(.6, 7))
def s_giro(P): P.pon(.03, capa(.24, .8, 3)).pon(.12, hmm(.18, (262, 300, 330), .40)); [P.pon(t, zum(.23, 420, 1900, 1.15 - .15*i, .9, .5, i)).pon(t + .02, capa(.22, 1.1, 5 + i)).pon(t + .10, acero(.22, 2700 + 200*i, i, .35, 10)) for i, t in enumerate((.32, .50, .68))]; P.pon(.36, grito(.52, [(0, 330), (.3, 440), (.75, 430), (1, 350)], [(0, 'i'), (.18, 'a'), (1, 'a')], .85, sem=6)).pon(ec.G_GIR, ef.golpe_seco(230, 72, .18, 1.0, 2800)*.55).pon(.93, zapatazo(.62)).pon(1.00, capa(.40, .7, 9)).pon(1.10, aja(.40, 290, 8))
def s_boton(P): P.pon(.05, capa(.16, .6, 3)).pon(.12, hmm(.16, (240, 262, 290), .40)).pon(ec.G_BOT - .10, zum(.13, 500, 1900, 1.0)).pon(ec.G_BOT - .06, grito(.24, [(0, 300), (.3, 360), (1, 240)], [(0, 'o'), (1, 'a')], .85, ronco=.3, sem=4)).pon(ec.G_BOT, olla(1.15)).pon(ec.G_BOT + .01, bota(1.3, 4)).pon(ec.G_BOT + .02, puas(.26, 60, .45, 6)).pon(.82, bota(.6, 7)).pon(.83, espuela(.5, 8))
def s_parada(P): P.pon(.04, zum(.10, 1800, 6200, .9)).pon(ec.G_PAR, choque(1.1, 3)).pon(ec.G_PAR + .02, ja(.55, 340, .15, 4)).pon(.24, zum(.14, 3800, 1200, .5, sem=5)).pon(.27, acero(.30, 3300, 6, .6, 7)).pon(.30, bota(.6, 5))
def s_erizarse(P): P.pon(.05, tela(.16, 3), .7).pon(.16, puas(.44, 46, .55, 4, 1.2)).pon(.18, habla(.42, [(0, 215), (.8, 300), (1, 340)], [(0, 'n'), (1, 'n')], [(0, 0), (.3, .5), (.95, 1), (1, .4)], vib=.05, vib_hz=16, ronco=.4, v=1.15, sem=5)).pon(ec.G_ERI - .01, grito(.46, [(0, 380), (.15, 520), (.7, 480), (1, 330)], [(0, 'i'), (.12, 'a'), (1, 'a')], 1.0, ronco=.3, sem=6)).pon(ec.G_ERI, puas(.40, 150, 1.25, 7)).pon(ec.G_ERI, ef.mix(zum(.24, 900, 6400, 1.15), ef.golpe_seco(260, 70, .24, 1.2, 3400)*.62)); [P.pon(ec.G_ERI + .02 + .013*i, zum(.12, 2200 + 300*(i % 4), 6800, .30, .4, .3, i)) for i in range(8)]; P.pon(.83, zapatazo(.75)).pon(1.15, puas(.50, 30, .35, 9)).pon(1.30, hmm(.28, (262, 240, 215), .30, 9))
def s_hacerse(P): P.pon(.06, tela(.12, 3), .8).pon(.13, bota(1.0, 3)).pon(.14, zum(.26, 500, 2300, .95, .8, .5)).pon(.16, grito(.20, [(0, 330), (1, 480)], [(0, 'u'), (1, 'o')], .55, sem=4)).pon(.28, puas(.14, 110, .85, 5)).pon(.54, ef.golpe_seco(170, 62, .14, .9, 2200)*.60)
def s_rodar(P):
    n = N_(.40); t = np.arange(n)/SR; x = paso_banda(ruido(n, 4), 90, 700)*(.55 + .45*np.sin(TAU*2*t/.40))*.55; P.pon(0, x)
    for i in range(18): P.pon(.40*i/18, castanuela(.34 + .16*(i % 3 == 0), 30 + i))
    [P.pon(.20*i, ef.golpe_seco(150, 66, .10, .7, 1800)*.40) for i in range(2)]
def s_salir(P): P.pon(.0, tela(.24, 4, (500, 3600)), 1.0).pon(.04, zum(.24, 700, 2600, .8)).pon(.24, puas(.16, 100, .85, 5)).pon(.27, ef.golpe_seco(700, 260, .07, .8, 5200)*.36).pon(.30, capa(.24, .8, 6)).pon(.52, zapatazo(.95)).pon(.60, aja(.85, 320, 6)).pon(.62, puas(.30, 34, .35, 8)).pon(.95, bota(.5, 6))
def s_aparecer(P):
    n = N_(.17); t = np.arange(n)/SR; P.pon(0, np.sin(TAU*np.cumsum(np.linspace(1900, 700, n))/SR)*env(n, .02, .03)*.22).pon(.165, ef.golpe_seco(170, 52, .20, 1.0, 2400)*.90).pon(.17, puas(.14, 110, .8, 3)).pon(.20, zum(.28, 500, 1500, .6)).pon(.48, puas(.10, 90, .5, 4)); Q = Pista(ec.T_SAB, False); s_salir(Q); P.pon(.50, Q.x)
def s_lanzar(P): P.pon(.16, ef.golpe_seco(900, 600, .03, .8, 5200)*.22); [P.pon(.19 + .022*i, tin(3900 + 330*i, 28, .42, i, .2)) for i in range(3)]; P.pon(.28, capa(.18, .6, 4)).pon(.42, ja(.85, 350, .17, 4)); [P.pon(ec.G_LAN - .02 + .018*i, zum(.24, 5600 - 500*i, 1900, .62, .35, .25, i + 3)) for i in range(3)]; [P.pon(ec.G_LAN + .34 + .03*i, ef.mix(ef.golpe_seco(1000, 500, .03, 1, 6000)*.20, tin(3300 + 260*i, 22, .30, 9 + i, .25))) for i in range(3)]; P.pon(.50, bota(1.0, 5)).pon(.51, espuela(.7, 6)).pon(1.02, bota(.5, 7))
def s_ole(P):
    P.pon(.05, capa(.16, .5, 3)).pon(.18, zum(.42, 450, 1700, .95, .9, .55)).pon(.22, capa(.34, 1.0, 5))
    for i in range(12): P.pon(.18 + .036*i, castanuela(.55 + .35*(i % 3 == 0), i))                                 # las púas, de castañuelas
    P.pon(.62, zapatazo(1.15)).pon(.62, castanuela(1.3, 20)).pon(.625, rasgueo(('E3', 'B3', 'E4', 'G#4', 'B4', 'E5'), .95)).pon(.70, ole(1.0)).pon(.76, campanita(frec(nota('E7')), .5)*.18)
    for i, t in enumerate((.92, .97, 1.02)): P.pon(t, castanuela(.7, 30 + i))
    P.pon(1.20, bota(.7, 5)).pon(1.21, espuela(.6, 6))
def dano(P, v, t0, sem): P.pon(t0 - .04, ef.mix(ef.golpe_seco(260, 85, .15, 1.3, 4200)*.75, paso_banda(ruido(N_(.05), sem), 1200, 6500)*np.exp(-np.arange(N_(.05))/500)*.45), v).pon(t0 + .01, puas(.18, 80, .55*v, sem)).pon(t0, tin(2700, 20, .35*v, sem, .25))
def s_impacto(P): dano(P, .9, .05, 3); P.pon(.05, uf(1.05, 340)).pon(.32, bota(.6, 4)).pon(.33, espuela(.5, 5))
def s_fuerte(P):
    dano(P, 1.15, .07, 5); P.pon(.07, grito(.34, [(0, 430), (.2, 520), (1, 300)], [(0, 'u'), (.25, 'a'), (1, 'a')], 1.0, ronco=.35, sem=6)).pon(.31, caida(1.05, 115)).pon(.32, puas(.22, 110, .95, 7))
    for i in range(5): P.pon(.48 + .172*i, habla(.10, [(0, 330 - 12*i), (1, 270 - 12*i)], [(0, 'e'), (1, 'i')], sopla=.5, v=.46, sem=20 + i)).pon(.47 + .172*i, tela(.08, 40 + i, (400, 2400)), .7).pon(.50 + .172*i, espuela(.55, 30 + i))
    P.pon(1.36, hmm(.18, (240, 270, 300), .45)).pon(1.55, zum(.20, 500, 2300, .9)).pon(1.58, ja(.85, 380, .18, 9, 'o')).pon(1.83, zapatazo(.85)).pon(1.84, puas(.18, 40, .35, 9))
def s_aturdido(P): P.pon(.05, habla(.80, [(0, 262), (.3, 330), (.6, 240), (1, 290)], [(0, 'u'), (.5, 'o'), (1, 'u')], [(0, 0), (.2, 1), (.8, .8), (1, 0)], vib=.05, vib_hz=5, v=.55, sem=5)).pon(1.0, habla(.75, [(0, 285), (.4, 235), (1, 270)], [(0, 'o'), (.5, 'u'), (1, 'o')], [(0, 0), (.2, 1), (.8, .8), (1, 0)], vib=.05, vib_hz=5, v=.48, sem=6)); [P.pon(.1583*i, campanita(frec(nota('A6') + (0, 3, 7, 10, 7, 3)[i % 6]), .22)*.13) for i in range(12)]; [P.pon(.95*i + .4, paso_banda(ruido(N_(.30), i), 2500, 7000)*env(N_(.30), .08, .15)*.05) for i in range(2)]
def s_victoria(P):
    P.pon(.12, zum(.34, 700, 3600, .7, .7, .5)).pon(.24, acero(.25, 2900, 3, .5, 9)); PU = [(tz, u) for tz, n in enumerate((4, 3, 2, 3)) for u in [(k + .5)/n for k in range(n)]]
    for i, ((t0, t1), m) in enumerate(zip(ec.FIRMA_T, ('E4', 'G#4', 'B4', 'E5'))): P.pon(t0 - .02, zum(t1 - t0 + .08, 1500 + 300*i, 5600, .95, sem=i + 2)).pon(t0, ja(.60, 320 + 22*i, .13, i + 3))
    for i, (tz, u) in enumerate(PU): t0, t1 = ec.FIRMA_T[tz]; t = t0 + (t1 - t0)*u; P.pon(t, ef.mix(pizz(frec(nota('E5') + (0, 4, 7, 12, 11, 12, 16, 14, 16, 19, 23, 24)[i]), .22)*.40, ef.golpe_seco(1600, 900, .015, 1, 9000)*.10))
    P.pon(1.58, rasgueo(('E3', 'B3', 'E4', 'G#4', 'B4', 'E5'), .80)).pon(1.60, campanita(frec(nota('E7')), .9)*.28).pon(1.62, acero(.35, 3100, 7, 1.2, 4)); [P.pon(2.30 + .185*i, tela(.11, 50 + i, (2600, 8500)), .40) for i in range(4)]; P.pon(2.30, hmm(.66, (250, 310, 270), .38, 4))
    for i in range(12): P.pon(3.10 + .045*i, campanita(frec(nota('E7') + (24, 19, 16, 12, 11, 7, 4, 0, 4, 7, 12, 16)[i] - 12), .25)*.13)
    P.pon(3.38, desenvaina(.8, 6)).pon(3.42, jajaja(4, 380, .15, .95, 5)).pon(3.46, acero(.45, 3250, 9, 1.0, 4)).pon(4.10, bota(.6, 5)).pon(4.11, espuela(.5, 6))
def s_muerte(P):
    dano(P, 1.2, .05, 7); P.pon(.05, grito(.30, [(0, 420), (.2, 540), (1, 400)], [(0, 'a'), (1, 'a')], 1.0, ronco=.3, sem=8)).pon(.14, desenvaina(.8, 4)); [P.pon(.22 + .24*i, zum(.18, 900 + 160*i, 2600, .30 - .03*i, sem=i)) for i in range(5)]
    P.pon(.48, habla(.74, [(0, 330), (.15, 440), (.5, 385), (1, 285)], [(0, 'a'), (.55, 'a'), (.8, 'i'), (1, 'i')], [(0, 0), (.08, 1), (.7, .8), (1, 0)], vib=.045, vib_hz=6, v=.90, sem=9)).pon(.52, bota(.6, 3)).pon(.90, bota(.7, 4)).pon(.91, espuela(.6, 5)).pon(1.18, habla(.30, [(0, 300), (1, 205)], [(0, 'o'), (1, 'u')], aire=.30, v=.60, sem=10))
    P.pon(1.41, caida(1.2, 100)).pon(1.415, puas(.30, 130, 1.1, 9)).pon(1.62, caida(.40, 125)).pon(1.63, puas(.14, 70, .4, 11)); v = ec.Vuela(1.42, ec.np.array([-1.75, 5.0, 2.15]), ec.np.array([9, 2, 6]), .255, .40, x=ec.np.array([0, .62, -1.35])); k = 0
    for i in range(600):
        t = 1.42 + i/240; v(t)
        if v.st['n'] > k and k < 6: k = v.st['n']; P.pon(t, ef.mix(botecito(1.0/k**.6, k), ef.golpe_seco(420, 230, .05, .6, 3600)*.22/k))
    P.pon(1.74, zum(.24, 1300, 5200, .8)).pon(1.975, ef.mix(ef.golpe_seco(420, 120, .10, 1.4, 5200)*.70, acero(.75, 2300, 9, .9, 6))).pon(1.99, boing(1.0)); [P.pon(t, ef.mix(tela(.07, int(t*30), (500, 2500))*.6, espuela(.55, int(t*20)))) for t in (2.42, 2.66)]; P.pon(3.02, habla(.62, [(0, 230), (.3, 238), (1, 165)], [(0, 'a'), (1, 'a')], [(0, 0), (.2, .35), (1, 0)], aire=.75, v=.62, sem=12))
def s_derrotado(P): P.pon(.35, habla(.55, [(0, 185), (.5, 200), (1, 170)], [(0, 'o'), (1, 'u')], [(0, 0), (.4, .25), (1, 0)], aire=.8, v=.35, sem=6)).pon(1.70, habla(.55, [(0, 175), (1, 160)], [(0, 'u'), (1, 'u')], [(0, 0), (.4, .20), (1, 0)], aire=.8, v=.30, sem=7))

SON = dict(Idle=s_idle, Guardia=s_guardia, Vigilar=s_vigilar, Caminar=s_caminar, Correr=s_correr, Sorpresa=s_sorpresa, Saludo=s_saludo, Atusar_bigote=s_atusar, Pulir_aguja=s_pulir, Zurcir_capa=s_zurcir, Practicar=s_practicar, Estocada=s_estocada, Triple_estocada=s_triple, Tajo_doble=s_tajo, Giro_de_capa=s_giro, Golpe_de_boton=s_boton,
           Parada=s_parada, Erizarse=s_erizarse, Hacerse_bola=s_hacerse, Rodar=s_rodar, Salir_de_bola=s_salir, Lanzar_alfileres=s_lanzar, Ole=s_ole, Impacto=s_impacto, Impacto_fuerte=s_fuerte, Aturdido=s_aturdido, Victoria=s_victoria, Muerte=s_muerte, Derrotado=s_derrotado, Aparecer=s_aparecer)
DUR = dict(Idle=ec.T_IDLE, Guardia=ec.T_GUA, Vigilar=ec.T_VIG, Caminar=ec.T_CAM, Correr=ec.T_COR, Sorpresa=ec.T_SOR, Saludo=ec.T_SAL, Atusar_bigote=ec.T_ATU_B, Pulir_aguja=ec.T_PUL, Zurcir_capa=ec.T_ZUR, Practicar=ec.T_PRA, Estocada=ec.T_EST, Triple_estocada=ec.T_TRI, Tajo_doble=ec.T_TAJ, Giro_de_capa=ec.T_GIR, Golpe_de_boton=ec.T_BOT,
           Parada=ec.T_PAR, Erizarse=ec.T_ERI, Hacerse_bola=ec.T_HAC, Rodar=ec.T_ROD, Salir_de_bola=ec.T_SAB, Lanzar_alfileres=ec.T_LAN, Ole=ec.T_OLE, Impacto=ec.T_IMP, Impacto_fuerte=ec.T_FUE, Aturdido=ec.T_ATU, Victoria=ec.T_VIC, Muerte=ec.T_MUE, Derrotado=ec.T_DER, Aparecer=ec.T_APA)
BUCLES = ('Idle', 'Guardia', 'Vigilar', 'Caminar', 'Correr', 'Rodar', 'Aturdido', 'Derrotado')
BAJOS = dict(Idle=.34, Guardia=.20, Vigilar=.40, Caminar=.42, Correr=.52, Rodar=.58, Aturdido=.42, Derrotado=.12)          # tope de los bucles: acompañan, no molestan

# Sonoridad pareja: las gracias por debajo de los golpes (medido con ebur128; en dB). Lo que sube pasa por un tope suave: engorda el golpe sin recortar la punta.
GANA = dict(Atusar_bigote=-5.5, Vigilar=-5, Pulir_aguja=-3.5, Practicar=-2.5, Aturdido=-3.5, Victoria=-.5, Idle=1.5, Guardia=3, Caminar=1.5, Correr=2, Rodar=1, Estocada=3, Triple_estocada=3, Tajo_doble=1.5, Golpe_de_boton=5, Salir_de_bola=4, Lanzar_alfileres=2, Ole=3.5, Impacto=1, Impacto_fuerte=3, Muerte=2, Aparecer=2, Zurcir_capa=1.5)

def hacer(n, reloj=lambda t: t):
    b = n in BUCLES; P = Pista(DUR[n], b, reloj); SON[n](P); x = P.x; pico = np.abs(x).max(); tope = BAJOS.get(n, .88); x = x*(tope/pico) if b or pico > tope else x*min(tope/pico, 1.6)
    if not b: k = N_(.05); x[-k:] *= np.linspace(1, 0, k)**1.5
    g = GANA.get(n, 0); x = x*10**(g/20); return .88*np.tanh(x/.88) if g > 0 and not b else x

# ------------------------------------------------------------------ los del juego
def para_el_juego(solo=None):
    """juego/audio/efectos/erizo_*.ogg, con los relojes de juego3d/combate/erizo_espadachin.gd."""
    from sonidos_juego import golpe_en, a, corto, guarda
    h = lambda n, r=lambda t: t: (lambda: hacer(n, r)); G = .2475
    duele = lambda sem, f: (lambda: corto(.34, (0, ef.golpe_seco(260, 95, .07, 1.0, 3400), .40), (.01, uf(1.0, f, sem), 1.0), (.03, puas(.14, 60, .5, sem), .8)))
    rueda = lambda: corto(1.05, *[(.20*i, ef.golpe_seco(210 + 12*(i % 3), 92, .09, .8, 2600), .42) for i in range(5)], (0, puas(.98, 46, .75, 6), .9), (0, tela(1.0, 7, (300, 1900)), .8))
    guarda({'erizo_estocada': (h('Estocada', golpe_en(ec.G_EST, G)), 'chico'), 'erizo_triple': (h('Triple_estocada', golpe_en(ec.G_TR1, G)), 'chico'), 'erizo_tajo': (h('Tajo_doble', golpe_en(ec.G_TA1, G)), 'chico'),
            'erizo_boton': (h('Golpe_de_boton', golpe_en(ec.G_BOT, G)), 'chico'), 'erizo_giro': (h('Giro_de_capa', golpe_en(ec.G_GIR, G)), 'chico'),
            'erizo_lanza': (h('Lanzar_alfileres', a(.85)), 'chico'), 'erizo_bola': (h('Hacerse_bola'), 'chico'), 'erizo_rueda': (rueda, 'chico'), 'erizo_sale': (h('Salir_de_bola'), 'chico'), 'erizo_eriza': (h('Erizarse'), 'golpe'),
            'erizo_para': (h('Parada', a(1.1)), 'chico'), 'erizo_sorpresa': (h('Sorpresa', a(1.5)), 'sorpresa'), 'erizo_aparece': (h('Aparecer', a(1.1)), 'entrada'), 'erizo_victoria': (h('Victoria'), 'gana'), 'erizo_ole': (h('Ole'), 'burla'), 'erizo_muere': (h('Muerte', a(1.15)), 'muere'),
            **{'erizo_' + k: (h(n), 'gracia') for k, n in (('vigila', 'Vigilar'), ('bigote', 'Atusar_bigote'), ('saluda', 'Saludo'), ('pule', 'Pulir_aguja'), ('practica', 'Practicar'), ('zurce', 'Zurcir_capa'))},
            'erizo_herido_1': (duele(3, 330), 'herido'), 'erizo_herido_2': (duele(5, 300), 'herido'), 'erizo_herido_3': (duele(8, 362), 'herido'),
            'erizo_paso': (lambda: corto(.36, (0, bota(1.0, 6), .8), (.008, espuela(1.0, 8), .9), (.18, bota(1.0, 7), .7), (.188, espuela(1.0, 9), .8)), 'paso')}, solo)

if __name__ == '__main__':
    if sys.argv[1] == '--juego': para_el_juego(sys.argv[2:]); sys.exit()
    sal = sys.argv[1]; os.makedirs(sal, exist_ok=True)
    for n in sys.argv[2:] or SON: x = hacer(n); escribir(x, os.path.join(sal, n + '.wav')); print('%-18s %.2f s  pico %.2f  rms %.3f' % (n, len(x)/SR, np.abs(x).max(), float(np.sqrt((x**2).mean()))))
