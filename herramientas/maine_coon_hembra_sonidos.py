"""La voz y los ruiditos de la Maine Coon jugable: juego/audio/efectos/mh_*.ogg y su volumen en indice.json.

    python3 herramientas/maine_coon_hembra_sonidos.py [nombre ...]

Los pone juego3d/jugador/personaje_vivo.gd (el SUENA de ella) en el segundo exacto de cada gesto: acá cada sonido empieza en ese segundo. Los ingredientes son los
del macho (maine_coon_sonidos.py); la voz, no: media octava más arriba, limpia y con aire. Él gruñe y ruge; ella bufa, gorjea y habla poco.
"""
import sys
from maine_coon_sonidos import *
import maine_coon_sonidos as EL
from buho_hechicero_sonidos import tapa, perla, silba

T_ = .84                                                        # la garganta: más chica que la de él
def dice(seg, f, vs, *a, **k): return EL.dice(seg, f, vs, *a, **{**dict(ronco=.10, aire=.14, talla=T_), **k})
def miau(seg, f, v=1.0, sem=2, fin='u', **k): return EL.miau(seg, f, v, sem, fin, **{**dict(ronco=.05, aire=.12, talla=.98), **k})
def gorjeo(seg=.24, f=300, v=1.0, sem=3, sube=1.5): return EL.prr(seg, f, v, sem, 30) if sube == 1.5 else habla(seg, [(0, f), (1, f*sube)], [(0, 'm'), (.5, 'r'), (1, 'i')], ((0, 0), (.1, 1), (.8, .9), (1, 0)), ronco=.1, aire=.12, talla=.95, sem=sem)*v
def hm(seg, f, v=1.0, sem=4, curva_=(1, 1.22, .92)): return dice(seg, [(0, f*curva_[0]), (.4, f*curva_[1]), (1, f*curva_[2])], [(0, 'm'), (1, 'm')], v=1.5*v, sem=sem)
def carton(v=1.0, sem=1): r = np.random.default_rng(sem); return ef.mix(ef.golpe_seco(r.uniform(210, 260), 120, .07, .8, 2600)*.55, paso_banda(ruido(N_(.10), sem), 350, 2600)*env(N_(.10), .002, .09)*.55, ef.golpe_seco(720, 420, .025, .6, 4200)*.22)*v
def bufa(seg=.6, v=1.0, sem=2):
    """El bufido de gata: aire a presión con la garganta detrás."""
    n = N_(seg); u = np.linspace(0, 1, n); a = np.minimum(1, u*22)*(1 - u)**.8; return (paso_banda(ruido(n, sem), 2200, 8800)*.85 + paso_banda(ruido(n, sem + 1), 800, 2200)*.45)*a*(.82 + .18*np.sin(TAU*31*np.arange(n)/SR))*.62*v
def castanetea(seg, v=1.0, sem=3):
    """Ese «ek-ek-ek» que hacen cuando ven volar algo."""
    r = np.random.default_rng(sem); return suma(*[(i*.092, habla(.055, [(0, 520 + 40*r.uniform(-1, 1)), (1, 430)], [(0, 'e'), (1, 'e')], ((0, 0), (.08, 1), (.6, .5), (1, 0)), ronco=.55, aire=.25, talla=.85, sem=sem + i, v=1.0), .55 + .45*math.sin(math.pi*(i + .5)/int(seg/.092))) for i in range(int(seg/.092))])*v
def gota_(v=1.0, sem=1): r = np.random.default_rng(sem); return ef.mix(ef.golpe_seco(r.uniform(520, 760), 300, .030, .7, 3600)*.34, paso_banda(ruido(N_(.03), sem), 1400, 5200)*env(N_(.03), .001, .025)*.22)*v
def uñas(v=1.0, sem=1): n = N_(.13); u = np.linspace(0, 1, n); return ef.mix(paso_banda(ruido(n, sem), 2600, 7800)*np.minimum(1, u*14)*(1 - u)*.42, np.pad(tin(4100 + 260*(sem % 4), 26, .32, sem, .10), (N_(.02), 0))[:n])*v

J = EL.J; J.clear()
def suena(n, que): return lambda f: J.__setitem__('mh_' + n, (f, que))
PON = lambda seg, *c: S.corto(seg, *c)

# ------------------------------------------------------------------ emociones
@suena('hola', 'voz')
def _(): return PON(1.0, (0, gorjeo(.24, 296, .85, 3), 1), (.24, miau(.40, 420, .85, 4, 'i'), 1), (.02, cascabel(.35, 3, 3), .5))
@suena('risa', 'voz')
def _(): return PON(1.95, *[(.02 + .125*i, hm(.095, 300 + 14*(i % 3), .55, 3 + i, (1.05, 1.2, .9)), 1) for i in range(5)], *[(.74 + .1786*i, EL.ja(292*(1.12, 1.08, 1.0, .94)[i], (1, .95, .85, .65)[i], 5 + i, 'iaei'[i], .13), 1) for i in range(4)], (1.50, dice(.36, [(0, 330), (.3, 350), (1, 212)], [(0, 'a'), (1, 'u')], aire=.6, v=.5, sem=15), 1), (.76, cascabel(.35, 6, 5), .4))
@suena('pisoton', 'golpe_')
def _(): return PON(.30, (0, pisoton(.55, 3), 1), (.01, ef.golpe_seco(330, 150, .05, .6, 2600)*.4, 1), (.02, cascabel(.5, 4, 2), .5))
@suena('hum', 'voz')
def _(): return PON(.60, (0, dice(.34, [(0, 262), (.25, 352), (1, 226)], [(0, 'm'), (.2, 'm'), (1, 'm')], v=1.7, sem=6, ronco=.2), 1), (.01, paso_banda(ruido(N_(.14), 5), 1800, 6400)*env(N_(.14), .01, .10)*.30, 1))
@suena('soplo', 'voz')
def _(): return PON(.55, (0, bufa(.34, .75, 4), 1))
@suena('triste', 'voz')
def _(): return PON(1.0, (0, miau(.86, 372, .75, 7, 'u', vib=.028, vib_hz=5.4), 1))
@suena('goteras', 'habito')
def _(): r = np.random.default_rng(8); return PON(1.70, *[(.02 + .085*i + r.uniform(0, .035), gota_(r.uniform(.6, 1), 3 + i), 1) for i in range(18)], (1.14, dice(.50, [(0, 292), (1, 178)], [(0, 'a'), (1, 'u')], ((0, 0), (.15, .8), (.6, .35), (1, 0)), aire=.9, v=.55, sem=9), 1))
@suena('carton', 'habito')
def _(): return PON(.42, (0, carton(1.0, 3), 1), (.07, tela(.20, 4, (300, 2600))*.8, 1), (.14, carton(.6, 5), 1))
@suena('susto', 'voz')
def _(): return PON(.80, (0, habla(.20, [(0, 420), (.25, 860), (1, 640)], [(0, 'm'), (.15, 'i'), (.4, 'a'), (1, 'i')], ((0, 0), (.05, 1), (.7, .8), (1, 0)), ronco=.2, aire=.15, talla=1.0, sem=4, v=1.1), 1), (.05, bufa(.36, .8, 3), .8), (.02, cascabel(.8, 7, 5), .6))
@suena('ronroneo', 'habito')
def _(): return PON(2.6, (0, ronroneo(2.5, 1.0, 9), 1), (1.36, gorjeo(.22, 318, .40, 6), 1))
@suena('capa', 'habito')
def _(): return PON(.62, (0, tela(.34, 5, (260, 2600))*1.3, 1), (.10, zum(.30, 300, 1300, .5), .7), (.16, cascabel(.4, 5, 3), .4))
@suena('destello', 'habito')
def _(): return PON(1.0, (0, tin(3130, 7, .8, 2, .8), 1), (.05, tin(4690, 9, .5, 3, .5), 1), (.02, perla(('B5', 'E6', 'G6'), .45, .05), .7), (.10, grune(.40, .35, 92, 4, 30), .6))
@suena('victoria', 'voz')
def _(): return PON(1.75, (0, zum(.30, 500, 2400, .7), .8), (.04, dice(.22, [(0, 300), (.4, 420), (1, 380)], [(0, 'e'), (1, 'a')], v=.8, sem=6, sopla=.6), 1), *[(.10 + .115*i, zum(.09, 1400, 600, .35, sem=3 + i), 1) for i in range(5)], (.67, clac_(), .9), (.98, gorjeo(.26, 330, .7, 5), 1), (1.06, ronroneo(.62, .7, 5), .8))
def clac_(): return ef.mix(ef.golpe_seco(520, 210, .07, 1.0, 5200)*.5, tin(2300, 14, .4, 4, .3))
@suena('baile', 'habito')
def _():
    C = .25; ns = (('A4', 1), ('C5', 1), ('D5', 1.6), (None, 1), ('E5', 1), ('D5', 1), ('C5', 1.8)); return PON(2.0, (0, tarareo(ns, C, .55), 1), *[(C*(2*i + 1), ef.mix(paso_banda(ruido(N_(.05), 8 + i), 1800, 6400)*env(N_(.05), .001, .045)*.42, ef.golpe_seco(1700, 1000, .02, 1, 6400)*.18), .7) for i in range(3)], *[(2*C*i, ef.golpe_seco(160, 70, .09, .6, 1500)*.50, .8) for i in range(4)], *[(C*i, marimba(frec(nota(m)), .22)*.20, .8) for i, m in enumerate(('A4', 'E5', 'A5', 'E5', 'C5', 'G5', 'D5', 'G5'))], (1.42, zum(.42, 500, 2100, .55, .9, .5, 6), 1), (1.72, cascabel(.6, 6, 5), .6))

# ------------------------------------------------------------------ cuando cree que nadie la ve
@suena('lame', 'habito')
def _(): return PON(2.45, *[(t, EL.lamida(.85, 3 + i), 1) for i, t in enumerate((.02, .38, .74))], *[(t, tela(.20, 5 + i, (800, 4200))*.5, 1) for i, t in enumerate((1.20, 1.44, 1.68, 1.92))], (2.18, hm(.24, 262, .7, 6, (1, 1.1, .85)), 1))
@suena('afila', 'habito')
def _(): return PON(1.55, *[(.02 + .165*i, uñas((1, .8, .9, .75)[i % 4], 3 + i), 1) for i in range(8)], (.1, ronroneo(1.2, .5, 6), .6))
@suena('mira', 'voz')
def _(): return PON(.60, (0, tin(3960, 9, .5, 3, .5), .8), (.06, hm(.34, 280, .85, 7, (.92, 1.24, 1.0)), 1))
@suena('bostezo', 'voz')
def _(): return PON(1.75, (0, dice(1.05, [(0, 214), (.3, 322), (.62, 350), (.85, 520), (1, 250)], [(0, 'a'), (.55, 'a'), (.8, 'i'), (1, 'u')], ((0, 0), (.18, .7), (.6, 1), (.85, .5), (1, 0)), aire=.55, v=.7, sem=5, vib=.012, vib_hz=8), 1), (1.30, glup(.6, 4, 2), .8), (1.10, dice(.40, [(0, 206), (1, 150)], [(0, 'a'), (1, 'm')], aire=.6, v=.35, sem=8), 1))
@suena('polilla', 'habito')
def _():
    n = N_(1.5); t = np.arange(n)/SR; r = np.random.default_rng(5); ale = paso_banda(ruido(n, 5), 1500, 5200)*(.5 + .5*np.sin(TAU*26*t))**2*np.interp(t, [0, .2, .6, 1.1, 1.5], [0, .8, .4, .7, 0])*.20; return PON(1.5, (0, ale, 1), *[(.05 + .17*i, tin(r.choice([3520, 3950, 4700, 5270]), 14, .28, 3 + i, .30), .8) for i in range(8)])
@suena('acecha', 'habito')
def _(): return PON(.95, (0, castanetea(.85, .8, 4), 1))
@suena('salta', 'esfuerzo')
def _(): return PON(.50, (0, gorjeo(.18, 380, .7, 5), 1), (.04, zum(.18, 700, 2600, .7), .9), (.20, tela(.16, 4, (500, 3600))*.8, 1))
@suena('estornudo', 'voz')
def _(): return PON(.60, (0, dice(.10, [(0, 430), (1, 560)], [(0, 'a'), (1, 'a')], aire=.8, v=.5, sem=4), 1), (.115, ef.mix(paso_banda(ruido(N_(.16), 6), 2400, 8200)*env(N_(.16), .003, .13)*.75, habla(.14, [(0, 760), (1, 420)], [(0, 'i'), (1, 'u')], ((0, 0), (.05, 1), (1, 0)), ronco=.3, aire=.4, talla=.9, sem=5, v=.8)), 1), (.20, cascabel(.6, 5, 3), .5))
@suena('caja', 'golpe_')
def _(): return PON(.62, (0, tapa(1.1, 230, 3), 1), (.02, carton(1.2, 4), 1), *[(.05 + .045*i, carton(.55, 6 + i), 1) for i in range(4)], (.23, ef.mix(ef.golpe_seco(150, 70, .14, .8, 1500)*.8, carton(.9, 12)), 1), (.27, gorjeo(.20, 340, .55, 7), 1))
@suena('ups', 'voz')
def _(): return PON(.55, (0, habla(.15, [(0, 440), (.3, 760), (1, 700)], [(0, 'm'), (.3, 'i'), (1, 'i')], ((0, 0), (.06, 1), (.7, .8), (1, 0)), ronco=.1, aire=.1, talla=.95, sem=4), 1), (.03, carton(.5, 5), 1), (.04, cascabel(.5, 7, 3), .5))
@suena('ejem', 'voz')
def _(): return PON(.62, (0, dice(.10, [(0, 262), (1, 230)], [(0, 'e'), (1, 'e')], ronco=.5, sopla=.7, sem=11), 1), (.19, dice(.20, [(0, 286), (1, 222)], [(0, 'e'), (.5, 'm'), (1, 'm')], ronco=.45, sopla=.5, sem=12), 1))

# ------------------------------------------------------------------ la pelea
@suena('bufido', 'rugido')
def _(): return PON(1.35, (0, bufa(1.05, 1.15, 5), 1), (.02, grune(.95, .75, 104, 6, 34), .8), (.04, habla(.80, [(0, 330), (.12, 470), (.7, 430), (1, 280)], [(0, 'i'), (.3, 'a'), (1, 'a')], ((0, 0), (.05, .8), (.7, .6), (1, 0)), ronco=.95, aire=.5, talla=.92, sem=7, v=.75), .8), (.05, tin(2600, 6, .25, 4, .6), .5))
@suena('llamado', 'rugido')
def _(): return PON(1.30, (0, miau(.92, 392, 1.15, 5, 'o', vib=.016, vib_hz=5.6), 1), (.08, miau(.92, 588, .30, 8, 'o'), .8), (.30, retarda(miau(.80, 392, .28, 6, 'o'), .06), .8), (0, perla(('A4', 'E5', 'A5'), .5, .07, 1.0), .6))
@suena('furia', 'rugido')
def _(): return PON(2.1, (0, grune(.32, .9, 92, 6, 34), .9), (.30, ef.mix(bum(1.0, 74, 5), prende(1.5, 4)), 1), (.32, bufa(1.0, 1.1, 8), .9), (.33, habla(.95, [(0, 360), (.12, 620), (.7, 560), (1, 340)], [(0, 'a'), (.6, 'a'), (1, 'a')], ((0, 0), (.04, 1), (.72, .85), (1, 0)), ronco=.9, aire=.3, talla=.92, sem=9, v=1.0), 1), (.42, zum(.7, 400, 3200, .8, .9, .3, 5), .8))
@suena('aliento', 'voz')
def _(): return PON(1.35, (0, EL.lamida(1.0, 4), 1), (.42, tela(.40, 5, (400, 3600))*1.1, 1), (.44, cascabel(.8, 5, 7), .6), (.88, dice(.44, [(0, 320), (.2, 342), (1, 214)], [(0, 'a'), (1, 'u')], ((0, 0), (.1, .9), (.55, .4), (1, 0)), aire=.8, v=.65, sem=6), 1), (.70, estrellitas(8, .7, 4, .06, base='G5'), .6))
@suena('leona', 'golpe_')
def _(): return PON(1.05, (.0, ef.mix(ef.golpe_seco(240, 110, .07, .7, 2600)*.55, tin(1800, 12, .4, 5, .4)), 1), (.40, pisoton(.9, 4), .9), (.42, grune(.50, .9, 84, 5, 28), .9), (.44, tin(1320, 5, .4, 6, .8), .6))
@suena('esfuerzo1', 'esfuerzo')
def _(): return PON(.22, (0, dice(.16, [(0, 300), (.2, 372), (1, 250)], [(0, 'e'), (1, 'a')], sopla=1.0, v=.8, sem=4, ronco=.25), 1))
@suena('esfuerzo2', 'esfuerzo')
def _(): return PON(.38, (0, dice(.28, [(0, 280), (.25, 440), (1, 250)], [(0, 'i'), (.3, 'a'), (1, 'a')], sopla=.8, v=.95, sem=6, ronco=.4), 1), (.01, bufa(.18, .35, 5), 1))
@suena('levanta', 'esfuerzo')
def _(): return PON(.95, (0, dice(.30, [(0, 236), (.5, 270), (1, 196)], [(0, 'u'), (1, 'm')], v=.8, sem=5, ronco=.2), 1), (.52, tela(.26, 4, (500, 3600))*.9, 1), (.58, cascabel(.6, 4, 4), .7))

if __name__ == '__main__': S.FUERTE.update(voz=-28.0, habito=-34.0, golpe_=-29.0, esfuerzo=-31.5, rugido=-23.5); S.guarda(J, [n if n.startswith('mh_') else 'mh_' + n for n in sys.argv[1:]] or None)
