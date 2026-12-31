"""La voz y los ruiditos del Bobtail japonés jugable: gb_*.ogg (él) y gba_*.ogg (ella), y su volumen en indice.json.

    python3 herramientas/bobtail_sonidos.py [--a=carpeta] [nombre ...]          (sin --a: juego/audio/efectos)

Cada sonido empieza en el segundo exacto de su gesto (SUENA, al final). Su voz es serena: habla poco y cantadito («nyaa» corto, «hm» para adentro), y cuando grita, grita de verdad.
Lo que lo distingue es la katana: un silbido largo y limpio, un «shiiin» al salir y un ¡clac! de madera y metal al volver a la vaina. Debajo, un tambor grande y cuerdas de shamisén.
"""
from mau_sonidos import *
import mau_sonidos as MS
from sinte import timbal as _timbal, punteo as _punteo, aplauso as _aplauso
J.clear()
def filo(v=1.0, sem=1, f=2900, seg=.26): return ef.mix(zum(seg, f*.40, f, .85, sem=sem), paso_banda(ruido(N_(seg), sem + 7), 2600, 8200)*env(N_(seg), .02, seg*.55)*.42, np.pad(tin(f*1.42, 7, .34, sem, .30), (N_(seg*.30), 0)))*v
def shin(v=1.0, sem=3, seg=.32): n = N_(seg); u = np.linspace(0, 1, n); return ef.mix(paso_banda(ruido(n, sem), 2200, 8600)*np.interp(u, [0, .1, .85, 1], [0, .45, 1, 0])*.40, np.pad(tin(3150, 4.5, .80, sem, .75), (N_(seg*.72), 0))*.65)*v
def clac(v=1.0, sem=4): return ef.mix(ef.golpe_seco(980, 520, .030, 1.0, 5200), ef.golpe_seco(420, 250, .05, .7, 2600)*.6, tin(2350, 14, .22, sem, .55)*.6)*v*.6
def guarda_(v=1.0, sem=4, seg=.30): n = N_(seg); u = np.linspace(0, 1, n); return suma((0, paso_banda(ruido(n, sem), 1500, 5600)*np.sin(math.pi*u)**.8*.32, 1), (seg - .01, clac(1.0, sem), 1))*v
def taiko(v=1.0, f=68): return ef.mix(_timbal(f, .9), ef.golpe_seco(f*3.2, f, .10, .9, 1400)*.6)*v
def sham(ns, C, v=.6): return suma(*[(C*i, _punteo(frec(nota(q)), max(.35, C*1.6), .8), a) for i, (q, a) in enumerate(ns) if q])*v
def cascab(v=1.0, sem=1): az = np.random.RandomState(sem); return suma(*[(t + az.uniform(0, .008), tin(f, 9, .22, sem + i, .6), 1) for i, (t, f) in enumerate(((0, 3300), (.045, 3700), (.10, 3400)))])*v
def petalos(seg=.6, v=1.0, sem=3): n = N_(seg); u = np.linspace(0, 1, n); return paso_banda(ruido(n, sem), 2400, 9000)*np.sin(math.pi*u)**1.5*(.65 + .35*np.sin(TAU*11*u*seg))*.26*v
class Bobtail(Voz):
    def nyaa(s, seg=.34, f=1.0, v=1.0, sem=3, fin=1.16): return s.dice(seg, [(0, f*1.02), (.30, f*fin), (.75, f*fin*.97), (1, f*.88)], [(0, 'n'), (.12, 'i'), (.30, 'a'), (1, 'a')], ASR(.10, .45), v=v, sem=sem)
    def grito(s, seg=.42, f=1.0, v=1.0, sem=6): return s.dice(seg, [(0, f*.95), (.14, f*1.62), (.6, f*1.52), (1, f*.95)], [(0, 'i'), (.22, 'a'), (.8, 'a'), (1, 'e')], ((0, 0), (.05, 1), (.65, .85), (1, 0)), sopla=.9, v=v, sem=sem, ronco=s.ro + .28)
    def ha(s, v=1.0, sem=4, f=1.0, seg=.16): return s.dice(seg, [(0, f*1.05), (.25, f*1.28), (1, f*.84)], [(0, 'e'), (.3, 'a'), (1, 'a')], sopla=.9, v=v, sem=sem)
try: Bobtail('x_', 160, .97, .12, .20).nyaa()
except Exception: Bobtail.nyaa = lambda s, seg=.34, f=1.0, v=1.0, sem=3, fin=1.16: s.dice(seg, [(0, f*1.02), (.30, f*fin), (.75, f*fin*.97), (1, f*.88)], [(0, 'm'), (.12, 'i'), (.30, 'a'), (1, 'a')], ASR(.10, .45), v=v, sem=sem)
EL_, ELLA_ = Bobtail('gb_', 204, .95, .08, .16), Bobtail('gba_', 352, .82, .03, .22)
def los_dos(z):
    hembra = z is ELLA_; P = z.p; k_ = 1.18 if hembra else 1.0
    def suena(n, que): return lambda f: J.__setitem__(P + n, (f, que))
    # ---------------- emociones
    @suena('hola', 'voz')
    def _(): return PON(1.35, (0, z.hm(.20, .7, 6, (1.0, .92, .84)), 1), (.36, z.nyaa(.50, 1.0, 1.0, 3, 1.24), 1), *[(.40 + .322*i, cascab(.5, 3 + i), .7) for i in range(3)])
    @suena('risa', 'voz')
    def _():
        if hembra: return PON(1.95, *[(.04 + .1786*i, z.hm(.10, .55, 3 + i, (1.05, 1.24, .95)), 1) for i in range(3)], *[(.04 + .1786*i, z.ja((1.14, 1.20, 1.10, 1.04, .98, .92)[i - 3], (1, .95, .9, .8, .65, .5)[i - 3], 3 + i, 'aiaaea'[i - 3]), 1) for i in range(3, 9)], (1.68, z.hm(.24, .5, 9, (1, 1.05, .85)), .9))
        return PON(2.0, *[(.02 + .1786*i, z.ja((.92, .90, .98, .94, .90, .96, .90, .86, .80)[i], (.9, 1, .95, 1, .95, .85, .9, .75, .6)[i], 3 + i, 'aaaoaaaoa'[i]), 1) for i in range(9)], (1.70, z.hm(.26, .7, 12, (.9, .95, .75)), 1))
    @suena('grunido', 'voz')
    def _(): return PON(.72, (0, ef.mix(grune(.62, .75, 82 if not hembra else 118, 4, 27), z.hm(.50, .75, 6, (.78, .92, .70))), 1), (.12, shin(.25, 4, .14), .6))
    @suena('pisa', 'golpe_')
    def _(): return PON(.40, (0, taiko(.7, 78), 1), (.01, tela(.12, 4, (400, 3000))*.5, .8))
    @suena('enojo', 'voz')
    def _(): return PON(.85, (0, z.bufa(.40, .8, 5), 1), (.03, z.grito(.46, .86, .8, 5), 1), (.555, clac(1.0, 4), 1))
    @suena('triste', 'voz')
    def _(): return PON(2.30, (0, z.miau(.92, .98, .72, 7, 'u', vib=.028, vib_hz=4.8), 1), (1.04, paso_banda(ruido(N_(.10), 3), 1700, 6200)*env(N_(.10), .03, .05)*.32, 1), (1.40, z.dice(.70, [(0, .90), (1, .58)], [(0, 'a'), (1, 'u')], ((0, 0), (.15, .8), (.6, .35), (1, 0)), aire=.9, v=.55, sem=9), 1), (1.30, sham((('A3', .7), ('F3', .6), ('E3', .8)), .24, .30), .8))
    @suena('susto', 'voz')
    def _(): return PON(1.05, (0, habla(.24, [(0, z.f*1.4), (.25, z.f*2.5), (1, z.f*1.9)], [(0, 'm'), (.12, 'i'), (.4, 'a'), (1, 'a')], ((0, 0), (.05, 1), (.7, .8), (1, 0)), ronco=.20, aire=.15, talla=z.ta*1.12, sem=4, v=1.1), 1), (.02, shin(.5, 5, .12), .8), (.90, clac(.8, 5), 1))
    @suena('ronroneo', 'habito')
    def _(): return PON(2.5, (0, ronroneo(2.4, 1.0, 6 if hembra else 4), 1), (.60, z.nyaa(.30, .92, .35, 5), 1), (1.60, z.hm(.26, .35, 7), 1))
    @suena('orgullo', 'voz')
    def _(): return PON(1.0, (0, z.hm(.26, .9, 4, (.90, .98, .86)), 1), (.30, taiko(.55, 62), .8), (.36, sham((('E4', .8), ('A4', .9), ('B4', 1)), .085, .4), .8))
    @suena('planta_espada', 'golpe_')
    def _(): return PON(.55, (0, ef.mix(ef.golpe_seco(700, 260, .04, .9, 3200), tin(2350, 6, .4, 3, .6)*.6), 1), (0, taiko(.4, 74), .7))
    @suena('destello', 'habito')
    def _(): return PON(.9, (0, tin(3520, 5, .7, 2, .5), 1), (.03, tin(5270, 7, .7, 4, .4), .8), (.10, perla(('B5', 'E6') if hembra else ('A5', 'E6'), .06, .5), .7))
    @suena('victoria', 'voz')
    def _(): return PON(2.0, (0, shin(.8, 3, .20), .9), (.26, filo(.8, 4), .8), (.40, z.grito(.66, .92, 1.0, 6), 1), (.42, taiko(.9, 62), .9), (1.44, clac(1.0, 5), 1), (1.50, z.nyaa(.26, 1.05, .7, 7), .9), *[(1.0 + .1*i, taiko(.35 + .1*i, 82), .5) for i in range(4)])
    @suena('baile', 'habito')
    def _():
        C = .25; o = 5 if hembra else 4; ns = tuple((f'{n}{o + d}' if n else None, 1) for n, d in (('E', 0), ('F', 0), ('A', 0), (None, 0), ('B', 0), ('A', 0), ('F', 0), ('E', 0)))                                                      # escala japonesa: mi fa la si do
        return PON(2.0, (0, tarareo(ns, C, .45), 1), (0, sham((('E3', 1), (None, 0), ('A3', .8), ('B3', .7), ('E3', 1), (None, 0), ('C4', .8), ('B3', .7)), C, .5), 1), *[(.5*i, ef.golpe_seco(1900, 1150, .022, .9, 6000)*.55, .9) for i in range(4)], *[(t, taiko(v, 74), .7) for t, v in ((0, .7), (.75, .4), (1.0, .7), (1.5, .4), (1.75, .4))])
    # ---------------- cuando cree que nadie lo ve
    @suena('lame', 'habito')
    def _(): return PON(2.75, *[(t, lamida(.8, 3 + i), 1) for i, t in enumerate((.02, .37, .72))], *[(t, tela(.18, 5 + i, (300, 1700))*.45, 1) for i, t in enumerate((1.16, 1.40, 1.64, 1.88))], (2.24, z.nyaa(.28, .92, .5, 9), 1))
    @suena('moneda', 'habito')
    def _(): return PON(2.8, (0, tin(4430, 4, .80, 5, .9), 1), *[(.04 + .058*i, tin(4700, 16, .06, 6 + i, .22), .6) for i in range(9)], (.58, ef.mix(tela(.10, 4, (600, 3200))*.7, ef.golpe_seco(900, 500, .03, .5, 3000)), 1), (1.22, z.hm(.20, .7, 5, (1.0, 1.22, 1.2)), 1), (1.86, z.nyaa(.40, 1.12, 1.0, 8, 1.32), 1), (1.92, perla(('E5', 'A5', 'B5', 'E6'), .06, .7), .8), (1.98, cascab(.5, 4), .7))
    @suena('pule', 'habito')
    def _(): return PON(4.2, (0, shin(.8, 3, .26), 1), *[(t, ef.mix(tela(.55, 5 + i, (900, 5200))*.45, np.pad(tin(3150, 3, .5, 4 + i, .25), (N_(.35), 0))*.4), 1) for i, t in enumerate((.42, 1.24))], (2.26, tin(4200, 4, .8, 6, .6), .9), (2.32, z.hm(.28, .7, 6, (.95, 1.1, 1.0)), 1), (3.32, guarda_(1.0, 5, .36), 1), (3.86, z.hm(.16, .5, 7, (.95, 1.0, .85)), .9))
    if hembra:
        @suena('te', 'habito')
        def _(): return PON(3.6, (0, ef.golpe_seco(1500, 1100, .03, .4, 5000), 1), (.60, paso_banda(ruido(N_(.50), 4), 700, 3600)*np.sin(math.pi*np.linspace(0, 1, N_(.50)))*.32, 1), (1.50, paso_banda(ruido(N_(.38), 6), 1200, 5200)*np.linspace(.1, 1, N_(.38))**2*.30, 1), (1.94, glup(.8, 4, 2), 1), (2.42, z.nyaa(.62, .92, .8, 8, 1.10), 1), (2.50, perla(('B5', 'E6'), .08, .4), .6))
    else:
        @suena('petalo', 'habito')
        def _(): return PON(3.4, (0, petalos(1.1, .9, 3), 1), (1.12, z.ha(.55, 5, .92), .8), (1.22, shin(.6, 3, .10), 1), (1.30, filo(1.0, 4, 3100, .30), 1), (1.92, ef.mix(paso_banda(ruido(N_(.50), 5), 1500, 5200)*.16*np.sin(math.pi*np.linspace(0, 1, N_(.50)))), 1), (2.52, clac(1.2, 5), 1), (2.54, petalos(.6, 1.0, 6), 1), (2.56, sham((('E4', 1), ('B4', .9)), .10, .45), .9), (2.92, z.hm(.24, .6, 7, (.95, 1.05, .9)), 1))
    @suena('bostezo', 'voz')
    def _(): return PON(2.0, (0, z.dice(1.12, [(0, .74), (.3, 1.05), (.62, 1.12), (.85, 1.58), (1, .82)], [(0, 'a'), (.55, 'a'), (.8, 'i'), (1, 'u')], ((0, 0), (.18, .7), (.6, 1), (.85, .55), (1, 0)), aire=.55, v=.75, sem=5, vib=.012, vib_hz=8), 1), (1.46, glup(.6, 4, 2), .8))
    @suena('sienta', 'habito')
    def _(): return PON(.90, (0, tela(.34, 5, (300, 2600)), 1), (.40, pisoton(.20, 4), .7), (.46, ef.golpe_seco(620, 380, .04, .5, 2600), .8))
    @suena('para', 'habito')
    def _(): return PON(.70, (0, tela(.30, 5, (400, 3200)), 1), (.40, cascab(.35, 5), .8))
    # ---------------- la pelea
    @suena('filo', 'golpe_')
    def _(): return PON(.36, (0, filo(1.0, 3, 3000*k_), 1))
    @suena('filo2', 'golpe_')
    def _(): return PON(.36, (0, filo(1.0, 5, 3500*k_), 1))
    @suena('filo_fuerte', 'golpe_')
    def _(): return PON(.70, (0, filo(1.0, 4, 2500*k_, .32), 1), (.02, filo(.8, 6, 3700*k_, .28), .9), (.04, taiko(.7, 66), .8))
    @suena('filo_petalos', 'golpe_')
    def _(): return PON(.95, (0, filo(1.0, 4, 2800*k_, .32), 1), (.10, petalos(.75, 1.4, 5), 1), (.06, sham((('E5', .8), ('B4', .6)), .07, .3), .8))
    @suena('saca', 'habito')
    def _(): return PON(.70, (0, shin(1.0, 3, .20), 1))
    @suena('clac', 'golpe_')
    def _(): return PON(.60, (0, clac(1.3, 5), 1), (0, tin(2350, 4, .5, 6, .5)*.5, 1))
    @suena('clac_final', 'golpe_')
    def _(): return PON(1.8, (0, clac(1.5, 5), 1), (.02, taiko(1.0, 56), .9), (.03, tin(3150, 2.6, 1.3, 6, .8)*.6, 1), (.06, petalos(1.2, 1.5, 7), 1), (.05, sham((('E4', 1), ('B4', .9), ('E5', .9)), .05, .5), .9))
    @suena('tormenta', 'habito')
    def _(): return PON(3.2, (0, petalos(3.1, 1.6, 4), 1), *[(.02 + .375*i, filo(.62, 3 + i, (2700 + 130*i)*k_, .30), .9) for i in range(8)], *[(.02 + .375*i, taiko(.45, 74 + 2*i), .7) for i in range(8)])
    @suena('tiro1', 'esfuerzo')
    def _(): return PON(.24, (0, z.ha(.85, 4), 1))
    @suena('tiro2', 'esfuerzo')
    def _(): return PON(.46, (0, z.grito(.32, .88, 1.0, 6), 1))
    @suena('guardia', 'habito')
    def _(): return PON(1.0, (0, tin(2350, 3, .9, 4, .8), 1), (.0, taiko(.6, 70), .8), (.05, perla(('A4', 'E5', 'A5'), .05, .6), .8), (.03, z.hm(.20, .6, 5, (.86, .92, .80)), .9))
    @suena('kiai', 'rugido')
    def _(): return PON(1.25, (0, z.grito(.95, .84 if hembra else .90, 1.3, 7), 1), (.02, taiko(1.2, 54), 1), (.16, taiko(.8, 62), .8), (.02, paso_banda(ruido(N_(.6), 5), 200, 1600)*env(N_(.6), .01, .4)*.35, 1))
    @suena('desvia', 'golpe_')
    def _(): return PON(.60, (0, ef.mix(tin(2700, 6, .5, 4, .8), tin(3900, 9, .3, 5, .5), ef.golpe_seco(1700, 900, .02, .9, 6000)), 1))
    @suena('grulla', 'habito')
    def _(): return PON(2.2, (0, suma(*[(.55*frec(nota('A4'))*0 + .32*i, _flauta(frec(nota(q)), .55, .6), a) for i, (q, a) in enumerate((('E5', .8), ('A5', .9), ('B5', 1), ('E6', .8)))])*.42, 1), *[(.30 + .43*i, tela(.18, 4 + i, (300, 2400))*.6, .8) for i in range(4)], (.10, z.hm(.30, .35, 5, (.9, 1.0, .95)), .8))
    @suena('voluntad', 'voz')
    def _(): return PON(1.7, (0, ef.mix(ef.golpe_seco(700, 260, .05, .9, 3200), taiko(.9, 58)), 1), (.10, z.dice(.80, [(0, .74), (.6, .90), (1, 1.25)], [(0, 'm'), (.5, 'u'), (1, 'a')], ((0, 0), (.3, .6), (.9, 1), (1, 0)), v=.8, sem=5, ronco=z.ro + .2), 1), (.36, z.grito(.46, .92, 1.0, 6), .9), (.38, taiko(1.0, 54), .9))
    @suena('paso', 'habito')
    def _(): return PON(.80, (0, zum(.24, 300, 3400, 1.0, sem=4), 1), (.04, petalos(.7, 1.4, 5), 1), (.24, pisoton(.18, 4), .6), (.02, sham((('B4', .8), ('E5', .9)), .06, .35), .8))
    @suena('carga', 'habito')
    def _(): return PON(.60, (0, paso_banda(ruido(N_(.42), 4), 300, 2600)*np.linspace(0, 1, N_(.42))**2*.42, 1), (0, tin(1760, 2, .5, 3, .6)*np.linspace(.2, 1, len(tin(1760, 2, .5, 3, .6))), .8))
    @suena('mil', 'habito')
    def _(): return PON(1.75, *[(.25*i + .045*j, filo(.55, 3 + 3*i + j, (3000 + 280*j + 90*i)*k_, .18), .9) for i in range(5) for j in range(3)], *[(.25*i, taiko(.45 + .1*i, 78), .7) for i in range(5)])
    @suena('duelo', 'voz')
    def _(): return PON(1.7, (0, taiko(.9, 58), 1), (.02, z.dice(.42, [(0, .86), (.4, 1.10), (1, .80)], [(0, 'm'), (.2, 'a'), (.7, 'o'), (1, 'o')], v=1.0, sem=5, ronco=z.ro + .12), 1), (.56, ef.mix(pisoton(.6, 4), taiko(1.0, 62)), 1), *[(.80 + d, taiko(.35 + .5*i/6, 84), .6) for i, d in enumerate((0, .16, .29, .40, .49, .56))], (.84, sham((('E4', 1), ('F4', .8), ('B4', 1)), .13, .5), .8))
    @suena('salto', 'esfuerzo')
    def _(): return PON(.50, (0, z.ha(.7, 4, 1.05), 1), (.02, zum(.34, 400, 2000, .7), 1), (.05, tela(.24, 4, (500, 3600)), .8), (.04, cascab(.3, 5), .7))
    @suena('mareo', 'voz')
    def _(): return PON(.95, (0, z.dice(.80, [(0, .95), (.25, 1.10), (.5, .90), (.75, 1.02), (1, .76)], [(0, 'u'), (.3, 'a'), (.6, 'u'), (1, 'm')], ASR(.1, .3), v=.7, sem=5, aire=.3, vib=.04, vib_hz=8), 1))
    @suena('cae', 'golpe_')
    def _(): return PON(1.20, (0, z.miau(.40, 1.05, .7, 5, 'u'), .8), (.46, pisoton(.45, 4), 1), (.48, tela(.24, 4, (300, 2600))*1.4, 1), (.52, cascab(.8, 5), .8), (.62, ef.mix(tin(2350, 6, .4, 5, .7), ef.golpe_seco(1500, 800, .03, .8, 5000)), 1), (.82, tin(2700, 8, .3, 6, .5)*.7, 1))
    @suena('levanta', 'esfuerzo')
    def _(): return PON(.95, (0, z.dice(.34, [(0, .78), (.5, .92), (1, .64)], [(0, 'u'), (1, 'm')], v=.85, sem=5), 1), (.40, tela(.26, 4, (500, 3600))*.9, 1), (.62, clac(.7, 4), .9))
from sinte import flauta as _flauta
los_dos(EL_); los_dos(ELLA_)

# en qué segundo de cada animación entra cada uno: [nombre sin prefijo, segundo, cuántas veces de cada una (1 = siempre)]. Va igual a PROPIO en personaje_vivo.gd
SUENA = {'Risa': [['risa', .22]], 'Enojo': [['grunido', .08], ['pisa', .50], ['pisa', .94], ['enojo', 1.24]], 'Tristeza': [['triste', 1.10]], 'Sorpresa': [['susto', .04]], 'Carino': [['ronroneo', .50]], 'Saludo': [['hola', .20]],
    'Orgullo': [['saca', .06], ['planta_espada', .40], ['orgullo', 1.30], ['destello', 1.58], ['clac', 2.76]], 'Se_lame': [['lame', .58]], 'Moneda': [['moneda', .82]], 'Pule': [['pule', .14]], 'Petalo': [['petalo', .30]], 'Te': [['te', .42]], 'Se_estira': [['bostezo', .60]], 'Se_duerme': [['bostezo', .10, .5]],
    'Se_sienta': [['sienta', .14]], 'Se_para': [['para', .20]], 'Victoria': [['victoria', .10]], 'Baile': [['baile', 0.0]],
    'Ataque1': [['filo', .24], ['tiro1', .20, .25]], 'Ataque2': [['filo2', .24], ['tiro1', .20, .25]], 'Ataque3': [['filo_fuerte', .23], ['tiro2', .16, .65]], 'Zarpazo1': [['tiro1', .24, .35]], 'Zarpazo2': [['tiro1', .24, .35]],
    'Tajo_del_cerezo': [['filo_petalos', .13], ['tiro1', .10, .6]], 'Corte_en_cruz': [['filo', .13], ['filo2', .38], ['tiro2', .34, .6]], 'Corte_ascendente': [['filo_petalos', .12], ['tiro2', .08, .6]], 'Hoja_de_luna': [['filo_fuerte', .12], ['filo_petalos', .20], ['tiro2', .06]],
    'Tormenta_de_cerezos': [['tormenta', .12], ['clac_final', 3.29]], 'Guardia_de_acero': [['guardia', .06]], 'Kiai': [['kiai', .16]], 'Contragolpe': [['desvia', .06], ['filo_fuerte', .14], ['tiro2', .12, .7]], 'Postura_de_la_grulla': [['grulla', .16]], 'Voluntad_inquebrantable': [['voluntad', .19]],
    'Paso_fugaz': [['paso', .03]], 'Onda_de_filo': [['carga', .04], ['filo_fuerte', .38], ['tiro2', .36, .7]], 'Filo_de_viento': [['filo2', .13], ['tiro1', .10, .5]], 'Mil_filos': [['mil', .17]], 'Duelo_de_honor': [['duelo', .18]], 'Salto': [['salto', .02, .35]],
    'Aturdido': [['mareo', .10]], 'Cae': [['cae', .06]], 'Despierta': [['susto', .06]], 'Levanta': [['levanta', .10]]}
if __name__ == '__main__':
    S.FUERTE.update(voz=-28.0, habito=-34.0, golpe_=-29.0, esfuerzo=-31.5, rugido=-23.5); a = next((q[4:] for q in sys.argv[1:] if q.startswith('--a=')), None); so = [q for q in sys.argv[1:] if not q.startswith('--')]
    falta = {x[0] for L in SUENA.values() for x in L} - {n.split('_', 1)[1] for n in J}; assert not falta, falta
    if a:
        S.BASE = a; os.makedirs(a, exist_ok=True)
        if not os.path.exists(a + '/indice.json'): json.dump({'volumen_db': {}}, open(a + '/indice.json', 'w'))
    S.guarda(J, so or None)
