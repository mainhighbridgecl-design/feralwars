"""La voz y los ruiditos de los gatos negros jugables: gn_*.ogg (él) y gna_*.ogg (ella), y su volumen en indice.json.

    python3 herramientas/negro_sonidos.py [--a=carpeta] [nombre ...]          (sin --a: juego/audio/efectos)

Cada sonido empieza en el segundo exacto de su gesto (SUENA, al final). Su voz es baja y pareja, casi un murmullo: ronronea al empezar las palabras y termina en «au» corto.
Lo que lo distingue son las dagas: silban finito al cortar, raspan al salir de la vaina y hacen clic al volver. Las sombras son un soplo grave que se va para adentro.
"""
from mau_sonidos import *
import mau_sonidos as MS
J.clear()
def filo(v=1.0, sem=1, f=4200, seg=.17): return ef.mix(zum(seg, f*.45, f, .75, sem=sem), tin(f*.92, 14, .16, sem, .22), paso_banda(ruido(N_(seg*.8), sem + 7), 3800, 9500)*env(N_(seg*.8), .012, seg*.5)*.35)*v
def choca(v=1.0, sem=2, f=3100): return ef.mix(tin(f, 9, .30, sem, .55), tin(f*1.52, 12, .18, sem + 1, .35), ef.golpe_seco(1500, 900, .02, .6, 6000)*.45)*v
def desenvaina(v=1.0, sem=3): n = N_(.22); u = np.linspace(0, 1, n); return ef.mix(paso_banda(ruido(n, sem), 2600, 8200)*np.interp(u, [0, .1, .8, 1], [0, .5, 1, 0])*.40, np.pad(tin(3600, 8, .40, sem, .55), (N_(.16), 0))*.6)*v
def envaina(v=1.0, sem=4): n = N_(.14); u = np.linspace(0, 1, n); return suma((0, paso_banda(ruido(n, sem), 1500, 5200)*np.sin(math.pi*u)*.34, 1), (.12, choca(.35, sem, 1500), 1), (.12, ef.golpe_seco(620, 380, .03, .7, 3000)*.6, 1))*v
def sombra(seg=.5, v=1.0, sem=5, vuelve=False):
    """Un soplo grave que se traga a sí mismo."""
    n = N_(seg); u = np.linspace(0, 1, n); f = np.interp(u, [0, .5, 1], [240, 120, 58] if not vuelve else [58, 120, 240]); x = np.sin(TAU*np.cumsum(f)/SR)*.42 + paso_banda(ruido(n, sem), 120, 900)*.55 + paso_banda(ruido(n, sem + 1), 900, 3400)*.13*(1 + np.sin(TAU*13*u*seg)); return x*np.interp(u, [0, .12, .6, 1], [0, 1, .6, 0])*v
def cascabelito(v=1.0, sem=1): az = np.random.RandomState(sem); return suma(*[(t + az.uniform(0, .008), tin(f, 11, .16, sem + i, .6), 1) for i, (t, f) in enumerate(((0, 4100), (.035, 4700), (.080, 4300)))])*v
def monedas(n=5, v=1.0, sem=2, cada=.07): az = np.random.RandomState(sem); return suma(*[(i*cada + az.uniform(0, .03), tin(az.choice((3520, 3950, 4430, 5270)), 8, .30, sem + i, .55), .9 - .08*min(i, 8)) for i in range(n)])*v
class Negro(Voz):
    def mrr(s, seg=.34, f=1.0, v=1.0, sem=3, fin=1.12):
        """«Mrrau»: el ronroneo que se abre."""
        return suma((0, s.prr(seg*.55, f*.92, .9, sem), 1), (seg*.40, s.dice(seg*.85, [(0, f*.95), (.35, f*fin), (1, f*.82)], [(0, 'm'), (.2, 'a'), (.7, 'a'), (1, 'u')], ASR(.15, .5), v=.9, sem=sem + 1), 1))*v
    def jeje(s, n=3, v=.8, sem=4, f=.92): return suma(*[(.13*i, s.ja(f - .04*i, (1, .85, .65, .5)[i], sem + i, 'e', .10), 1) for i in range(n)])*v
EL_, ELLA_ = Negro('gn_', 186, .97, .12, .20), Negro('gna_', 322, .84, .05, .24)
def los_dos(z):
    hembra = z is ELLA_; P = z.p
    def suena(n, que): return lambda f: J.__setitem__(P + n, (f, que))
    # ---------------- emociones
    @suena('hola', 'voz')
    def _(): return PON(1.05, (0, z.mrr(.42, 1.0, 1.0, 3, 1.18), 1), (.42, filo(.45, 3, 3600), .6), (.56, z.hm(.22, .6, 6, (1.0, 1.15, .9)), 1))
    @suena('risa', 'voz')
    def _():
        if hembra: return PON(1.85, *[(.04 + .1786*i, z.hm(.10, .60, 3 + i, (1.05, 1.22, .9)), 1) for i in range(3)], *[(.04 + .1786*i, z.ja((1.12, 1.18, 1.08, 1.02, .96, .90)[i - 3], (1, .95, .9, .8, .65, .5)[i - 3], 3 + i, 'aiaeea'[i - 3]), 1) for i in range(3, 9)], (1.58, z.mrr(.24, .95, .45, 9), .9))
        return PON(2.0, *[(.02 + .1786*i, z.ja((1.0, .97, 1.05, 1.0, .95, 1.02, .94, .90, .84)[i], (.8, 1, .95, 1, .95, .85, .9, .75, .6)[i], 3 + i, 'aaeaaaeaa'[i]), 1) for i in range(9)], (1.66, z.hm(.26, .7, 12, (.9, .95, .75)), 1))
    @suena('grunido', 'voz')
    def _(): return PON(.72, (0, ef.mix(grune(.62, .75, 78 if not hembra else 112, 4, 27), z.hm(.50, .75, 6, (.78, .92, .70))), 1))
    @suena('pisa', 'golpe_')
    def _(): return PON(.34, (0, pisoton(.42, 3), 1), (.01, tela(.12, 4, (400, 3000))*.5, .8))
    @suena('enojo', 'voz')
    def _(): return PON(.80, (0, z.bufa(.46, 1.1, 5), 1), (.05, z.miau(.50, 1.18, .7, 5, 'a', ronco=.75), 1))
    @suena('triste', 'voz')
    def _(): return PON(2.30, (0, z.miau(.92, .98, .75, 7, 'u', vib=.028, vib_hz=4.8), 1), (1.04, paso_banda(ruido(N_(.10), 3), 1700, 6200)*env(N_(.10), .03, .05)*.32, 1), (1.40, choca(.12, 5, 1900), .6), (1.44, z.dice(.66, [(0, .88), (1, .56)], [(0, 'a'), (1, 'u')], ((0, 0), (.15, .8), (.6, .35), (1, 0)), aire=.9, v=.55, sem=9), 1))
    @suena('susto', 'voz')
    def _(): return PON(.85, (0, habla(.22, [(0, z.f*1.4), (.25, z.f*2.7), (1, z.f*2.0)], [(0, 'm'), (.15, 'i'), (.45, 'a'), (1, 'a')], ((0, 0), (.05, 1), (.7, .8), (1, 0)), ronco=.25, aire=.15, talla=z.ta*1.12, sem=4, v=1.1), 1), (.07, z.bufa(.42, .9, 3), .9))
    @suena('ronroneo', 'habito')
    def _(): return PON(2.6, (0, ronroneo(2.5, 1.0, 6 if hembra else 4), 1), (.70, z.mrr(.30, .9, .35, 5), 1), (1.75, z.hm(.26, .35, 7), 1))
    @suena('orgullo', 'voz')
    def _(): return PON(.85, (0, z.hm(.18, .9, 4, (.92, .98, .90)), 1), (.24, z.jeje(3, .9, 5), 1))
    @suena('destello', 'habito')
    def _(): return PON(.9, (0, choca(.55, 2, 3520), 1), (.03, tin(5270, 7, .7, 4, .4), .8), (.10, perla(('B5', 'E6') if hembra else ('A5', 'D6'), .06, .5), .7))
    @suena('victoria', 'voz')
    def _(): return PON(1.8, (0, filo(.8, 3), .8), (.16, filo(.8, 4, 4700), .8), (.30, z.dice(.62, [(0, .95), (.2, 1.50), (.7, 1.42), (1, 1.0)], [(0, 'm'), (.12, 'i'), (.3, 'a'), (.8, 'a'), (1, 'u')], v=1.0, sem=6, sopla=.4), 1), (.98, choca(.55, 5, 3300), .7), (1.08, z.jeje(4, .8, 7, 1.0), 1))
    @suena('baile', 'habito')
    def _():
        C = .25; ns = (('E5', 1), (None, 1), ('G5', 1), ('F#5', 1), ('F5', 1.3), (None, 1), ('E5', 1), ('B4', 1)) if hembra else (('E4', 1), (None, 1), ('G4', 1), ('F#4', 1), ('F4', 1.3), (None, 1), ('E4', 1), ('B3', 1)); chas = lambda i: ef.golpe_seco(2300, 1500, .025, .8, 6500)*.42
        return PON(2.0, (0, tarareo(ns, C, .50), 1), *[(2*C*i, cuerda(.55, frec(nota(q)), 4 + i, .34, .7), 1) for i, q in enumerate(('E2', 'G2', 'A2', 'B2'))], *[(C*(2*i + 1), chas(i), .8) for i in range(4)], *[(C*(i + .66), paso_banda(ruido(N_(.04), 8 + i), 4200, 9000)*env(N_(.04), .001, .03)*.18, .7) for i in range(8)])
    # ---------------- cuando cree que nadie lo ve
    @suena('lame', 'habito')
    def _(): return PON(2.75, *[(t, lamida(.8, 3 + i), 1) for i, t in enumerate((.02, .37, .72))], *[(t, tela(.18, 5 + i, (300, 1700))*.45, 1) for i, t in enumerate((1.16, 1.40, 1.64, 1.88))], (2.24, z.mrr(.28, .9, .5, 9), 1))
    @suena('moneda', 'habito')
    def _(): return PON(3.6, (0, tin(4430, 6, .55, 2, .6), 1), *[(t, tin(3950, 12, .12, 3 + i, .3), .7) for i, t in enumerate((.26, .47, .68))], (.98, tin(4430, 4, .80, 5, .9), 1), *[(1.02 + .06*i, tin(4700, 16, .06, 6 + i, .22), .6) for i in range(9)], (1.64, ef.mix(tela(.10, 4, (600, 3200))*.7, tin(3950, 14, .08, 4, .4)), 1), (2.06, z.hm(.18, .7, 5, (1.0, 1.25, 1.2)), 1), (2.74, tin(5270, 7, .40, 6, .6), 1), (2.86, z.jeje(3, .8, 8), 1))
    if hembra:
        @suena('cascabel', 'habito')
        def _(): return PON(3.3, (0, cascabelito(.6, 1), 1), (.62, cascabelito(1.0, 2), 1), (.86, cascabelito(.45, 3), 1), (1.14, cascabelito(1.0, 4), 1), (1.42, cascabelito(.45, 5), 1), (1.55, z.hm(.24, .6, 6, (1, 1.3, 1.15)), 1), (1.88, ef.mix(tela(.14, 4, (500, 3000)), cascabelito(.5, 6)), 1), (2.24, z.mrr(.36, 1.1, .8, 8, 1.3), 1), (2.35, cascabelito(.35, 7), 1), (2.60, cascabelito(.3, 8), 1))
    else:
        @suena('malabar', 'habito')
        def _(): return PON(3.3, *[(t, ef.mix(zum(.18, 900, 2600, .5, sem=3 + i), tin(3700 + 200*i, 14, .10, i, .25)), 1) for i, t in enumerate((0, .30, .70, 1.06, 1.54))], *[(t, choca(.40, 4 + i, 2300), .8) for i, t in enumerate((.55, .85, 1.36, 1.72))], (2.28, choca(.8, 9, 2700), 1), (2.30, z.dice(.20, [(0, 1.1), (.3, 1.6), (1, 1.2)], [(0, 'u'), (1, 'i')], v=.8, sem=9), 1), (2.84, z.hm(.24, .7, 10, (1, .95, .8)), 1))
    @suena('bostezo', 'voz')
    def _(): return PON(2.0, (0, z.dice(1.12, [(0, .74), (.3, 1.05), (.62, 1.12), (.85, 1.58), (1, .82)], [(0, 'a'), (.55, 'a'), (.8, 'i'), (1, 'u')], ((0, 0), (.18, .7), (.6, 1), (.85, .55), (1, 0)), aire=.55, v=.75, sem=5, vib=.012, vib_hz=8), 1), (1.46, glup(.6, 4, 2), .8))
    @suena('sienta', 'habito')
    def _(): return PON(.80, (0, envaina(.7, 4), 1), (.26, tela(.30, 5, (300, 2600)), 1), (.44, pisoton(.20, 4), .7))
    @suena('para', 'habito')
    def _(): return PON(.70, (0, tela(.26, 5, (400, 3200)), 1), (.34, desenvaina(.7, 5), 1))
    @suena('guarda', 'habito')
    def _(): return PON(.40, (0, envaina(1.0, 5), 1), (.03, envaina(.7, 7), .8))
    @suena('saca', 'habito')
    def _(): return PON(.62, (0, desenvaina(1.0, 3), 1), (.03, desenvaina(.6, 6), .8))
    # ---------------- la pelea
    @suena('filo', 'golpe_')
    def _(): return PON(.26, (0, filo(1.0, 3, 4500 if hembra else 4000), 1))
    @suena('filo2', 'golpe_')
    def _(): return PON(.26, (0, filo(1.0, 5, 5200 if hembra else 4700), 1))
    @suena('filo_fuerte', 'golpe_')
    def _(): return PON(.62, (0, filo(1.0, 4, 3600, .24), 1), (.02, filo(.9, 6, 5000, .22), .9), (.03, choca(.45, 4, 3100), .9), (0, ef.golpe_seco(180, 72, .12, .9, 1500)*.6, 1))
    @suena('tiro1', 'esfuerzo')
    def _(): return PON(.24, (0, z.dice(.15, [(0, 1.0), (.3, 1.22), (1, .86)], [(0, 'e'), (1, 'a')], sopla=.9, v=.85, sem=4), 1))
    @suena('tiro2', 'esfuerzo')
    def _(): return PON(.42, (0, z.dice(.31, [(0, .92), (.25, 1.42), (1, .82)], [(0, 'i'), (.3, 'a'), (1, 'a')], sopla=.8, v=1.0, sem=6, ronco=z.ro + .3), 1), (.01, z.bufa(.18, .35, 5), 1))
    @suena('sombra', 'habito')
    def _(): return PON(.70, (0, sombra(.62, 1.0, 5), 1), (.06, z.bufa(.24, .22, 6), .8))
    @suena('vuelve', 'habito')
    def _(): return PON(.45, (0, sombra(.34, 1.0, 7, True), 1), (.24, zum(.14, 500, 2400, .5), .8))
    @suena('muchas', 'voz')
    def _(): return PON(1.3, (0, sombra(.9, .8, 6), 1), *[(.10 + .13*i, z.palabra((('mi', f), ('a', f*1.06), ('u', f*.88)), .11, .65 - .10*i, 5 + i, .25), 1) for i, f in enumerate((.78, .96, .66))])
    @suena('jeje', 'voz')
    def _(): return PON(.60, (0, z.jeje(3, 1.0, 5), 1))
    @suena('aceite', 'habito')
    def _(): return PON(1.0, *[(t, ef.mix(desenvaina(.5, 4 + i), z.prr(.06, .5, .0, 3)), 1) for i, t in enumerate((0, .20))], (.42, glup(.8, 5, 3), .9), (.62, z.jeje(2, .6, 6, .84), 1))
    @suena('sopla', 'esfuerzo')
    def _(): return PON(.60, (0, paso_banda(ruido(N_(.42), 4), 500, 3200)*env(N_(.42), .04, .34)*.6, 1), (.02, z.dice(.24, [(0, 1.1), (1, .8)], [(0, 'u'), (1, 'u')], aire=.9, v=.4, sem=4), 1))
    @suena('dorado', 'habito')
    def _(): return PON(1.7, (0, perla(('E5', 'A5', 'C#6', 'E6') if hembra else ('D5', 'G5', 'B5', 'D6'), .06, .8), .9), (.28, monedas(11, 1.0, 3, .075), 1))
    @suena('salto', 'esfuerzo')
    def _(): return PON(.50, (0, z.dice(.16, [(0, 1.0), (1, 1.35)], [(0, 'e'), (1, 'a')], sopla=.8, v=.7, sem=4), 1), (.02, zum(.34, 400, 2000, .7), 1), (.05, tela(.24, 4, (500, 3600)), .8))
    @suena('mareo', 'voz')
    def _(): return PON(.95, (0, z.dice(.80, [(0, .95), (.25, 1.10), (.5, .90), (.75, 1.02), (1, .76)], [(0, 'u'), (.3, 'a'), (.6, 'u'), (1, 'm')], ASR(.1, .3), v=.7, sem=5, aire=.3, vib=.04, vib_hz=8), 1))
    @suena('cae', 'golpe_')
    def _(): return PON(1.15, (0, z.miau(.40, 1.10, .7, 5, 'u'), .8), (.46, pisoton(.45, 4), 1), (.48, tela(.24, 4, (300, 2600))*1.4, 1), (.62, choca(.8, 5, 2500), 1), (.80, choca(.45, 6, 2900), 1))
    @suena('levanta', 'esfuerzo')
    def _(): return PON(.95, (0, z.dice(.34, [(0, .78), (.5, .92), (1, .64)], [(0, 'u'), (1, 'm')], v=.85, sem=5), 1), (.40, tela(.26, 4, (500, 3600))*.9, 1), (.60, choca(.4, 4, 2700), .7))
los_dos(EL_); los_dos(ELLA_)

# en qué segundo de cada animación entra cada uno: [nombre sin prefijo, segundo, cuántas veces de cada una (1 = siempre)]. Va igual a PROPIO en personaje_vivo.gd
SUENA = {'Risa': [['risa', .22]], 'Enojo': [['grunido', .08], ['pisa', .50], ['pisa', .94], ['enojo', 1.24]], 'Tristeza': [['triste', 1.10]], 'Sorpresa': [['susto', .04]], 'Carino': [['guarda', .16], ['ronroneo', .50], ['saca', 3.10]], 'Saludo': [['hola', .24]],
    'Orgullo': [['orgullo', 1.36], ['destello', 1.58]], 'Se_lame': [['lame', .58]], 'Moneda': [['moneda', .46]], 'Malabar': [['malabar', .62]], 'Cascabel': [['guarda', .16], ['cascabel', .42], ['saca', 3.50]], 'Se_estira': [['bostezo', .60]], 'Se_duerme': [['bostezo', .10, .5]],
    'Se_sienta': [['sienta', .14]], 'Se_para': [['para', .20]], 'Victoria': [['victoria', .10]], 'Baile': [['baile', 0.0]], 'Planta': [['guarda', .16]], 'Recoge': [['saca', .16]],
    'Ataque1': [['filo', .09], ['filo2', .44], ['tiro1', .40, .25]], 'Ataque2': [['filo2', .09], ['filo', .44], ['tiro1', .06, .25]], 'Ataque3': [['filo', .09], ['filo_fuerte', .44], ['tiro2', .38, .65]], 'Zarpazo1': [['tiro1', .10, .35]], 'Zarpazo2': [['tiro1', .10, .35]],
    'Doble_punalada': [['filo', .15], ['filo2', .30], ['tiro2', .12, .5]], 'Abanico_de_dagas': [['filo_fuerte', .15], ['tiro2', .10, .6]], 'Corte_bajo': [['filo_fuerte', .14], ['tiro1', .10, .5]], 'Tormenta_de_acero': [['filo' if i % 2 else 'filo2', t] for i, t in enumerate((.16, .41, .66, .91))] + [['tiro2', .08]],
    'Danza_de_cuchillas': [['filo' if i % 2 else 'filo2', round(.16 + .30*i, 2)] for i in range(9)] + [['filo_fuerte', 2.86], ['muchas', .04], ['tiro2', 2.80]], 'Paso_sombrio': [['sombra', .0], ['vuelve', .10], ['filo', .16]], 'Invisible': [['sombra', .10], ['jeje', .52, .6]],
    'Garra_sombria': [['sombra', .02], ['tiro2', .14]], 'Emboscada': [['sombra', .0], ['filo_fuerte', .16], ['tiro2', .10]], 'Mil_sombras': [['muchas', .12]], 'Dagas_envenenadas': [['aceite', .14]], 'Bomba_de_humo': [['jeje', .45, .6], ['tiro1', .12]], 'Saco_de_pimienta': [['sopla', .16], ['jeje', .70, .6]],
    'Cascabel_trampa': [['guarda', .04, .0], ['jeje', .62]], 'Golpe_de_suerte': [['filo_fuerte', .15], ['dorado', .20], ['jeje', 1.10, .7]], 'Salto': [['salto', .02, .35]],
    'Aturdido': [['mareo', .10]], 'Cae': [['cae', .06]], 'Despierta': [['susto', .06]], 'Levanta': [['levanta', .10]]}
SUENA['Cascabel_trampa'] = [['jeje', .62]]
if __name__ == '__main__':
    S.FUERTE.update(voz=-28.0, habito=-34.0, golpe_=-29.0, esfuerzo=-31.5, rugido=-23.5); a = next((q[4:] for q in sys.argv[1:] if q.startswith('--a=')), None); so = [q for q in sys.argv[1:] if not q.startswith('--')]
    if a:
        S.BASE = a; os.makedirs(a, exist_ok=True)
        if not os.path.exists(a + '/indice.json'): json.dump({'volumen_db': {}}, open(a + '/indice.json', 'w'))
    S.guarda(J, so or None)
