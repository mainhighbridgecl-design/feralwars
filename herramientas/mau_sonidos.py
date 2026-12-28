"""La voz y los ruiditos de los Mau egipcios jugables: mau_*.ogg (él) y maua_*.ogg (ella), y su volumen en indice.json.

    python3 herramientas/mau_sonidos.py [--a=carpeta] [nombre ...]          (sin --a: juego/audio/efectos)

Cada sonido empieza en el segundo exacto de su gesto (SUENA, al final). El Mau de verdad casi no maúlla: gorjea y trina, como un pájaro. Por eso su voz es un «prrí» corto y claro,
más limpia que la del Maine Coon y menos nasal que la del Esfinge. Lo que los distingue: el arco. Cruje al tensarse, canta al soltarse y suena a madera cuando toca el piso.
"""
import json, math, os, sys
from esfinge_sonidos import *
J.clear()
def cuerda(v=1.0, f=196, sem=1, seg=.55, sorda=.0):
    """La cuerda del arco que canta: una cuerda pulsada con su golpe de madera."""
    n = N_(seg); p = max(2, int(SR/f)); r = np.random.RandomState(sem).uniform(-1, 1, p); r = (r + np.roll(r, 1))/2; y = np.zeros(n); y[:p] = r; k = .996 - .03*sorda
    for i in range(p, n, p): b = y[i - p:i]; m = k*(.5*b + .5*np.concatenate([[y[i - p - 1] if i > p else 0], b[:-1]])); y[i:i + p] = m[:max(0, min(p, n - i))]
    return ef.mix(y*env(n, .001, seg*.8)*.75, ef.golpe_seco(430, 210, .035, .7, 3200)*.45)*v
def suelta(v=1.0, sem=1, f=150): return ef.mix(cuerda(.9, f, sem, .34, .5), zum(.22, 3200, 700, .75, sem=sem + 3), paso_banda(ruido(N_(.05), sem), 900, 5200)*env(N_(.05), .001, .04)*.6)*v
def tensa(seg, v=1.0, sem=2):
    """La madera que cruje cada vez más seguido y la cuerda que sube de tono."""
    az = np.random.RandomState(sem); L = []; t = .02
    while t < seg - .02: u = t/seg; L.append((t, ef.golpe_seco(320 + 340*u + az.uniform(-40, 40), 210 + 160*u, .018, .5, 2600)*(.25 + .55*u), 1)); t += .085 - .050*u + az.uniform(-.008, .008)
    n = N_(seg); u = np.linspace(0, 1, n); f = 190*(1 + .9*u**1.4); L.append((0, np.sin(TAU*np.cumsum(f)/SR)*np.sin(math.pi*np.clip(u, 0, 1))**.6*.05, 1)); return suma(*L)*v
def palo(v=1.0, sem=3): return ef.mix(ef.golpe_seco(520, 290, .05, .9, 3000)*.8, ef.golpe_seco(1180, 800, .03, .5, 4600)*.35, cuerda(.18, 220, sem, .4))*v
def pluma(seg=.3, v=1.0, sem=3): n = N_(seg); u = np.linspace(0, 1, n); return paso_banda(ruido(n, sem), 1600, 6400)*np.sin(math.pi*u)**1.5*(.6 + .4*np.sin(TAU*31*np.arange(n)/SR))*.35*v
def arpa(ns, cada=.09, v=1.0, seg=.7): return suma(*[(i*cada, cuerda(.55, frec(nota(q)), 3 + i, seg), 1) for i, q in enumerate(ns)])*v
def zumbidito(seg, f=210, v=1.0, sem=4):
    n = N_(seg); t = np.arange(n)/SR; g = f*(1 + .08*np.sin(TAU*2.2*t) + .05*np.sin(TAU*5.1*t)); x = np.sign(np.sin(TAU*np.cumsum(g)/SR))*.5; return paso_banda(x + ruido(n, sem)*.15, 300, 3200)*np.sin(math.pi*np.linspace(0, 1, n))**.5*.30*v
def flauta_(ns, C, v=.6): return suma(*[(C*i, (lambda n: np.sin(TAU*frec(nota(q))*np.arange(n)/SR + .25*np.sin(TAU*5.5*np.arange(n)/SR))*np.interp(np.linspace(0, 1, n), [0, .12, .7, 1], [0, 1, .7, 0])*.24 + paso_banda(ruido(n, i), 1500, 5000)*.02)(N_(C*1.05)), 1) for i, q in enumerate(ns) if q])*v
class Mau(Voz):
    def trino(s, seg=.30, f=1.0, v=1.0, sem=3, sube=1.5):
        """El gorjeo del Mau: un «prr» que termina en «í»."""
        return suma((0, s.prr(seg*.6, f*1.05, .9, sem), 1), (seg*.42, s.dice(seg*.75, [(0, f*1.1), (.5, f*sube), (1, f*sube*.92)], [(0, 'i'), (1, 'i')], ASR(.2, .45), v=.85, sem=sem + 1, vib=.03, vib_hz=17), 1))*v
EL_, ELLA_ = Mau('mau_', 228, .92, .10, .10), Mau('maua_', 372, .80, .04, .14)
def los_dos(z):
    hembra = z is ELLA_; P = z.p
    def suena(n, que): return lambda f: J.__setitem__(P + n, (f, que))
    # ---------------- emociones
    @suena('hola', 'voz')
    def _(): return PON(1.10, (0, z.trino(.34, 1.0, 1.0, 3), 1), (.40, z.miau(.40, 1.18, .9, 5, 'u' if hembra else 'a'), 1), (.02, palo(.35, 3), .5))
    @suena('risa', 'voz')
    def _():
        if hembra: return PON(1.75, *[(.02 + .1786*i, z.hm(.10, .60, 3 + i, (1.05, 1.24, .9)), 1) for i in range(3)], *[(.02 + .1786*i, z.ja((1.10, 1.16, 1.06, 1.0, .95, .9)[i - 3], (1, .95, .9, .8, .65, .5)[i - 3], 3 + i, 'aiaiea'[i - 3]), 1) for i in range(3, 9)], (1.55, z.trino(.22, 1.0, .5, 9), .8))
        return PON(2.1, *[(.02 + .1786*i, z.ja((1.08, 1.04, .98, 1.10, 1.02, .96, 1.0, .92, .86)[i], (.8, 1, .95, 1, .95, .85, .9, .75, .6)[i], 3 + i, 'aaeaaeaae'[i]), 1) for i in range(9)], (1.72, z.trino(.30, .95, .7, 15), 1))
    @suena('grunido', 'voz')
    def _(): return PON(.70, (0, ef.mix(grune(.60, .65, 96 if not hembra else 132, 4, 29), z.hm(.50, .8, 6, (.8, .95, .72))), 1))
    @suena('pisa', 'golpe_')
    def _(): return PON(.34, (0, pisoton(.42, 3), 1), (.01, tela(.12, 4, (400, 3000))*.5, .8))
    @suena('enojo', 'voz')
    def _(): return PON(.78, (0, z.bufa(.42, 1.0, 5), 1), (.04, z.miau(.50, 1.24, .65, 5, 'a', ronco=.6), 1))
    @suena('triste', 'voz')
    def _(): return PON(2.30, (0, z.miau(.90, 1.02, .75, 7, 'u', vib=.03, vib_hz=5.0), 1), (1.04, paso_banda(ruido(N_(.10), 3), 1700, 6200)*env(N_(.10), .03, .05)*.32, 1), (1.44, z.dice(.66, [(0, .90), (1, .56)], [(0, 'i'), (1, 'u')], ((0, 0), (.15, .8), (.6, .35), (1, 0)), aire=.9, v=.55, sem=9), 1))
    @suena('susto', 'voz')
    def _(): return PON(.85, (0, habla(.20, [(0, z.f*1.3), (.25, z.f*2.3), (1, z.f*1.9)], [(0, 'm'), (.15, 'i'), (.5, 'i'), (1, 'a')], ((0, 0), (.05, 1), (.7, .8), (1, 0)), ronco=.2, aire=.15, talla=z.ta*1.12, sem=4, v=1.1), 1), (.06, z.bufa(.38, .75, 3), .8), (.05, cuerda(.5, 130, 6, .4, .6), .6))
    @suena('ronroneo', 'habito')
    def _(): return PON(2.6, (0, ronroneo(2.5, 1.0, 7 if hembra else 5), 1), (.50, z.trino(.26, .9, .35, 5), 1), (1.55, z.trino(.26, 1.0, .35, 7), 1))
    @suena('orgullo', 'voz')
    def _(): return PON(.70, (0, z.hm(.17, .9, 4, (1, 1.02, .95)), 1), (.22, z.trino(.36, 1.0, 1.0, 5, 1.35), 1))
    @suena('destello', 'habito')
    def _(): return PON(1.2, (0, arpa(('D4', 'F#4', 'A4', 'D5', 'F#5') if hembra else ('D3', 'A3', 'D4', 'F#4', 'A4'), .07, 1.0, .8), 1), (.12, tin(3520, 7, .7, 2, .5), 1))
    @suena('victoria', 'voz')
    def _(): return PON(1.8, (0, z.trino(.40, 1.15, 1.0, 4, 1.7), 1), (.36, z.dice(.60, [(0, 1.0), (.18, 1.55), (.7, 1.48), (1, 1.05)], [(0, 'i'), (.2, 'a'), (.8, 'a'), (1, 'u')], v=1.0, sem=6, sopla=.4), 1), (.42, arpa(('D4', 'A4', 'D5', 'F#5'), .08, .8), 1), (1.06, z.ja(1.12, .6, 7), 1), (1.24, z.ja(1.04, .5, 8, 'e'), 1))
    @suena('baile', 'habito')
    def _():
        C = .25; ns = (('D5', 1), ('Eb5', 1), ('F#5', 1), ('Eb5', 1), ('D5', 1.4), (None, 1), ('C5', 1), ('D5', 1)) if hembra else (('D4', 1), ('Eb4', 1), ('F#4', 1), ('G4', 1), ('F#4', 1.4), (None, 1), ('Eb4', 1), ('D4', 1)); fl = ('D5', 'D5', 'Eb5', 'F#5', 'G5', 'F#5', 'Eb5', 'C5')
        return PON(2.0, (0, tarareo(ns, C, .45), 1), (0, flauta_(fl, C, .55), 1), *[(2*C*i, ef.golpe_seco(150, 68, .10, .7, 1500)*.55, .8) for i in range(4)], *[(C*(2*i + 1), ef.golpe_seco(540, 400, .03, .6, 3200)*.32, .8) for i in range(4)], *[(C*(i + .5), paso_banda(ruido(N_(.04), 8 + i), 3200, 8200)*env(N_(.04), .001, .035)*.22, .7) for i in range(8)])
    # ---------------- cuando cree que nadie lo ve
    @suena('lame', 'habito')
    def _(): return PON(2.75, *[(t, lamida(.8, 3 + i), 1) for i, t in enumerate((.02, .36, .70))], *[(t, tela(.18, 5 + i, (300, 1700))*.45, 1) for i, t in enumerate((1.16, 1.38, 1.62, 1.84))], (2.22, z.trino(.28, .9, .5, 9), 1))
    @suena('afina', 'habito')
    def _(): return PON(3.2, (0, cuerda(.9, 185, 3, .8, .1), 1), (.05, cuerda(.5, 193, 4, .7, .1), 1), (.36, z.hm(.20, .7, 5, (1.0, .86, .82)), 1), (.80, tensa(.42, .9, 4), 1), (1.42, cuerda(1.0, 220, 5, 1.4, 0), 1), (1.44, cuerda(.35, 440, 6, 1.2, 0), 1), (2.10, z.trino(.36, 1.05, .9, 9), 1))
    if hembra:
        @suena('escarabajo', 'habito')
        def _(): return PON(3.3, (0, zumbidito(.62, 250, .9, 3), 1), (.66, tin(2600, 12, .2, 3, .3), 1), (.80, z.hm(.26, .7, 6, (1, 1.25, 1.1)), 1), (1.55, z.trino(.30, 1.05, .7, 8), 1), (2.20, zumbidito(.90, 280, .8, 6), 1), (2.75, z.dice(.34, [(0, 1.1), (1, .85)], [(0, 'i'), (1, 'u')], aire=.6, v=.5, sem=9), 1))
    else:
        @suena('pluma', 'habito')
        def _(): return PON(3.2, (0, pluma(.35, .9, 3), 1), *[(t, z.bufa(.24, .55, 4 + i), 1) for i, t in enumerate((.40, 1.42))], *[(t, pluma(.40, .6, 6 + i), 1) for i, t in enumerate((.66, 1.68))], (2.32, tela(.14, 5, (500, 3600))*.8, 1), (2.44, z.trino(.32, 1.05, .8, 9), 1))
    @suena('bostezo', 'voz')
    def _(): return PON(2.0, (0, z.dice(1.12, [(0, .74), (.3, 1.08), (.62, 1.16), (.85, 1.66), (1, .84)], [(0, 'a'), (.55, 'a'), (.8, 'i'), (1, 'u')], ((0, 0), (.18, .7), (.6, 1), (.85, .55), (1, 0)), aire=.55, v=.75, sem=5, vib=.012, vib_hz=8), 1), (1.46, glup(.6, 4, 2), .8))
    @suena('sienta', 'habito')
    def _(): return PON(.75, (0, palo(.5, 4), .8), (.24, tela(.30, 5, (300, 2600)), 1), (.42, pisoton(.22, 4), .7))
    @suena('para', 'habito')
    def _(): return PON(.70, (0, tela(.26, 5, (400, 3200)), 1), (.40, palo(.5, 5), .8))
    @suena('clava', 'golpe_')
    def _(): return PON(.50, (0, palo(1.0, 3), 1), (.01, pisoton(.18, 4), .7))
    @suena('toma', 'habito')
    def _(): return PON(.40, (0, zum(.14, 700, 1900, .6), 1), (.10, palo(.6, 5), 1))
    # ---------------- la pelea: el arco y su voz
    @suena('tensa', 'habito')
    def _(): return PON(.24, (0, tensa(.22, 1.0, 3), 1))
    @suena('tensa_larga', 'habito')
    def _(): return PON(1.35, (0, tensa(1.30, 1.0, 5), 1), (.30, zum(.95, 240, 900, .5), 1))
    @suena('suelta', 'golpe_')
    def _(): return PON(.42, (0, suelta(1.0, 3, 158 if hembra else 142), 1))
    @suena('suelta_fuerte', 'golpe_')
    def _(): return PON(.75, (0, suelta(1.0, 4, 104), 1), (0, ef.golpe_seco(190, 70, .12, 1.0, 1600)*.8, 1), (.02, zum(.45, 4200, 500, .9), 1))
    @suena('tiro1', 'esfuerzo')
    def _(): return PON(.24, (0, z.dice(.15, [(0, 1.05), (.3, 1.35), (1, .95)], [(0, 'i'), (1, 'a')], sopla=.7, v=.85, sem=4), 1))
    @suena('tiro2', 'esfuerzo')
    def _(): return PON(.40, (0, z.dice(.30, [(0, .95), (.25, 1.48), (1, .88)], [(0, 'i'), (.3, 'a'), (1, 'a')], sopla=.7, v=1.0, sem=6, ronco=z.ro + .2), 1), (.01, z.bufa(.16, .30, 5), 1))
    @suena('llama', 'voz')
    def _(): return PON(.95, (0, z.trino(.34, 1.1, .9, 5, 1.6), 1), (.38, z.dice(.42, [(0, 1.2), (.2, 1.75), (.8, 1.65), (1, 1.1)], [(0, 'i'), (.3, 'a'), (1, 'a')], v=1.0, sem=8, sopla=.5), 1))
    @suena('silbido', 'voz')
    def _(): return PON(1.0, (0, silba(.18, 1500, 2300, .8) if False else (lambda n: np.sin(TAU*np.cumsum(np.interp(np.linspace(0, 1, n), [0, .22, .30, .34, .75, 1], [1700, 2500, 2500, 1500, 2900, 2600]))/SR)*np.interp(np.linspace(0, 1, n), [0, .04, .27, .31, .36, .9, 1], [0, 1, .8, 0, 1, .8, 0])*.45 + paso_banda(ruido(n, 4), 1500, 4000)*.03)(N_(.62)), 1))
    @suena('salto', 'esfuerzo')
    def _(): return PON(.55, (0, z.trino(.24, 1.2, 1.0, 4, 1.5), 1), (.02, zum(.36, 500, 2400, .8), 1), (.05, tela(.24, 4, (500, 3600)), .8))
    @suena('mareo', 'voz')
    def _(): return PON(.95, (0, z.dice(.80, [(0, 1.0), (.25, 1.16), (.5, .94), (.75, 1.08), (1, .80)], [(0, 'u'), (.3, 'i'), (.6, 'u'), (1, 'm')], ASR(.1, .3), v=.7, sem=5, aire=.3, vib=.04, vib_hz=9), 1))
    @suena('cae', 'golpe_')
    def _(): return PON(1.10, (0, z.miau(.40, 1.18, .7, 5, 'u'), .8), (.46, pisoton(.45, 4), 1), (.48, tela(.24, 4, (300, 2600))*1.4, 1), (.62, palo(1.0, 5), 1), (.80, palo(.5, 6), 1))
    @suena('levanta', 'esfuerzo')
    def _(): return PON(.95, (0, z.dice(.34, [(0, .80), (.5, .94), (1, .66)], [(0, 'u'), (1, 'm')], v=.85, sem=5), 1), (.40, tela(.26, 4, (500, 3600))*.9, 1), (.62, palo(.6, 4), .7))
los_dos(EL_); los_dos(ELLA_)

# en qué segundo de cada animación entra cada uno: [nombre sin prefijo, segundo, cuántas veces de cada una (1 = siempre)]. Va igual a PROPIO en personaje_vivo.gd
_T = lambda voz='tiro1', p=.35: [['tensa', .01], ['suelta', .20], [voz, .14, p]]
SUENA = {'Risa': [['risa', .22]], 'Enojo': [['grunido', .08], ['pisa', .50], ['pisa', .94], ['enojo', 1.24]], 'Tristeza': [['triste', 1.10]], 'Sorpresa': [['susto', .04]], 'Carino': [['clava', .16], ['ronroneo', .42]], 'Saludo': [['hola', .24]],
    'Orgullo': [['orgullo', 1.42], ['destello', 1.55]], 'Se_lame': [['lame', .44]], 'Afina': [['afina', .78]], 'Pluma': [['pluma', .36]], 'Escarabajo': [['escarabajo', .10]], 'Se_estira': [['bostezo', .60]], 'Se_duerme': [['bostezo', .10, .5]],
    'Se_sienta': [['sienta', .12]], 'Se_para': [['para', .18]], 'Victoria': [['victoria', .24]], 'Baile': [['baile', 0.0]], 'Planta': [['clava', .13]], 'Recoge': [['toma', .20]],
    'Ataque1': [['tensa', .12], ['suelta', .32], ['tiro1', .26, .25]], 'Ataque2': [['tensa', .12], ['suelta', .32], ['tiro1', .26, .25]], 'Ataque3': [['tensa', .12], ['suelta_fuerte', .32], ['tiro2', .24, .65]], 'Zarpazo1': [['tiro1', .10, .35]], 'Zarpazo2': [['tiro1', .10, .35]],
    'Disparo_cargado': [['tensa_larga', .15], ['suelta_fuerte', 1.50], ['tiro2', 1.44]], 'Flecha_perforante': _T('tiro2', .5), 'Tiro_rapido': _T(), 'Flecha_explosiva': _T('tiro2', .5), 'Ojo_del_halcon': [['destello', .20], ['orgullo', .55]], 'Flecha_multiple': _T('tiro2', .6),
    'Salto_atras': [['salto', .04], ['suelta', .20]], 'Disparo_de_retirada': _T('tiro2', .5), 'Tormenta_de_flechas': [['suelta', t] for t in (.20, .50, .80, 1.10, 1.40)] + [['llama', .02]], 'Lluvia_de_flechas': [['tensa', .01], ['suelta_fuerte', .20], ['llama', .24]],
    'Flecha_de_enredadera': _T('tiro2', .5), 'Trampa_de_espinas': [['tiro1', .10], ['clava', .20]], 'Flecha_de_savia': _T('hola', .6), 'Enjambre': [['llama', .06]], 'Halcon_companero': [['silbido', .12]],
    'Aturdido': [['mareo', .10]], 'Cae': [['cae', .06]], 'Despierta': [['susto', .06]], 'Levanta': [['levanta', .10]]}
if __name__ == '__main__':
    S.FUERTE.update(voz=-28.0, habito=-34.0, golpe_=-29.0, esfuerzo=-31.5, rugido=-23.5); a = next((q[4:] for q in sys.argv[1:] if q.startswith('--a=')), None); so = [q for q in sys.argv[1:] if not q.startswith('--')]
    if a:
        S.BASE = a; os.makedirs(a, exist_ok=True)
        if not os.path.exists(a + '/indice.json'): json.dump({'volumen_db': {}}, open(a + '/indice.json', 'w'))
    S.guarda(J, so or None)
