"""La voz y los ruiditos de los Beagle rastreadores, y lo que suena en sus tiros: bea_*.ogg (él y los tiros) y beaa_*.ogg (ella), y su volumen en indice.json.

    python3 herramientas/beagle_sonidos.py [--a=carpeta] [nombre ...]          (sin --a: juego/audio/efectos)

Cada sonido empieza en el segundo exacto de su gesto (SUENA, al final; beagle_juego.py lo guarda en datos.json). Son sabuesos: más agudos que el Labrador, hablan con la nariz y todo lo terminan en un
aullido largo que sube y se quiebra (arúuu). El instrumento de él es el cuerno de caza, en Fa; el de ella, una cajita de música de espinas y campanitas, también en Fa. Los balazos son de cuento:
un estampido redondo y corto, y cada arma con lo suyo: la escopeta retumba y hace cla-clac, las pistolas chasquean y el rifle se va lejos.
"""
import json, math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.join(AQUI, 'audio')]
import efectos as ef, labrador_sonidos as LS
from labrador_sonidos import Perro, N_, env, tin, tela, zum, resorte, suma, glup, tapa, pisoton, traga, habla, S, TAU, PON, NOTA, FUE, ulula, animas, hondo, alreves, cruje, bah, orejas, cola, _grune
from sinte import SR, ruido, paso_bajo, paso_alto, paso_banda, frec, nota, marimba, coro, timpani
J = {}
# ------------------------------------------------------------------ los instrumentos: el cuerno de caza, las campanitas, la madera y las hojas
def corno(n, seg=.34, v=1.0, pega=.035, sem=3):
    """El cuerno de caza: entra con un golpe de labio, abre los armónicos y los cierra."""
    f = NOTA(n) if isinstance(n, str) else n; k = N_(seg); t = np.arange(k)/SR; e = np.minimum(1, t/pega)*np.interp(t, [0, seg*.72, seg], [1, .86, 0]); br = np.interp(t, [0, pega*1.6, seg*.6, seg], [.35, 1.0, .72, .25]); ph = TAU*np.cumsum(f*(1 - .03*np.exp(-t*45))*(1 + .004*np.sin(TAU*5.4*t)*np.minimum(1, t/.25)))/SR
    x = sum(np.sin(h*ph + .3*h)*(br**(h - 1))*a for h, a in ((1, .50), (2, .42), (3, .30), (4, .20), (5, .13), (6, .09), (7, .05)) if f*h < 9000); return (np.tanh(x*.95)*.50 + paso_banda(ruido(k, sem), f*.9, f*4)*np.exp(-t*30)*.20)*e*v
def cornos(L, v=1.0, eco=.22): return bah(suma(*[(t, corno(n, d, 1, sem=3 + i), 1) for i, (t, n, d) in enumerate(L)]), eco)*v
def cajita(n, v=1.0, seg=.6): f = NOTA(n) if isinstance(n, str) else n; return ef.mix(tin(f, 7, seg, 3, .42), ef.golpe_seco(f*3.1, f*2.6, .008, .7, 9000)*.10)*v
def cajitas(ns, cada=.09, v=1.0): return suma(*[(i*cada, cajita(n, 1 - .03*i), 1) for i, n in enumerate(ns) if n])*v
def toc(f=420, v=1.0, sem=3): return ef.mix(ef.golpe_seco(f, f*.62, .030, .9, 4200)*.60, ef.golpe_seco(f*2.7, f*2.2, .010, .5, 7000)*.18)*v
def hojas(seg=.4, v=1.0, sem=4, den=42, f=(1600, 7200)):
    """Hojas secas: muchos crujiditos finos."""
    r = np.random.default_rng(sem); k = max(2, int(seg*den)); return suma(*[(r.uniform(0, seg*.92), paso_banda(ruido(N_(.022), sem + i), *f)*env(N_(.022), .001, .019)*r.uniform(.25, .9), 1) for i in range(k)], (0, tela(seg, sem, (900, 5200))*.45, 1))*v
def clac(f=2400, v=1.0, sem=4): return ef.mix(paso_alto(ruido(N_(.05), sem), 1500)*env(N_(.05), .001, .030)*.50, ef.golpe_seco(f*.24, f*.12, .03, 1.1, 5200)*.45, ef.metalico(f, .12, (1, 1.7, 2.6), 24)*.14)*v
def clacs(v=1.0, d=.125): return suma((0, clac(2100, 1, 4), 1), (d, clac(2700, 1.1, 5), 1))*v
def vaina(v=1.0, sem=3, f=3100): return suma(*[(t, ef.metalico(f*(1 + .05*i), .14, (1, 2.3, 3.9), 20)*.20, 1 - .28*i) for i, t in enumerate((0, .13, .21, .26))])*v
def tiro(cuerpo=.10, f0=120, f1=40, brillo=6000, grave=.35, v=1.0, sem=9, eco=.25, sala=.9, seco=.012):
    """El estampido: el chasquido, el cuerpo y el golpe en el pecho."""
    n = N_(max(.5, cuerpo*5)); t = np.arange(n)/SR; return ef.sala(ef.mix(paso_bajo(ruido(n, sem), brillo)*np.exp(-t/seco), paso_bajo(ruido(n, sem + 10), 1000)*np.exp(-t/cuerpo)*.95, ef.golpe_seco(f0, f1, grave, .5, 1900)*1.15), sala, eco, .55)[:n + N_(.5)]*v
def fuego(seg=1.2, v=1.0, sem=4, f=(140, 1900)): n = N_(seg); t = np.arange(n)/SR; r = paso_banda(ruido(n, sem), *f)*(.72 + .28*np.sin(TAU*np.cumsum(9 + 5*np.sin(TAU*1.3*t))/SR)); return ef.mix(r*.62, ef.crepitar(seg, 70, .32, sem))*v
def brillito(ns, cada=.05, v=1.0, seg=.5): return suma(*[(i*cada, tin(NOTA(n), 8, seg, 3 + i, .32), 1) for i, n in enumerate(ns)])*v

class Sabueso(Perro):
    def aru(s, seg=.9, v=1.0, sem=8, q=1.5, tope=2.15, eco=.28):
        """El aullido del sabueso: a…rú…uuu. Parte ronco, pega el salto y se queda arriba, y se quiebra al bajar."""
        a = lambda k, se, va, ta: s.dice(seg, [(0, q*k*.80), (.12, q*k*1.05), (.24, q*k*tope*.94), (.34, q*k*tope), (.72, q*k*tope*.97), (.80, q*k*1.35), (1, q*k*.90)], [(0, 'a'), (.16, 'a'), (.30, 'u'), (.70, 'u'), (.88, 'o'), (1, 'u')], ((0, 0), (.05, .9), (.30, 1), (.74, .85), (1, 0)), ronco=s.ro*.9, aire=.16, vib=.014, vib_hz=6, v=va, sem=se, talla=ta); return bah(ef.mix(a(1.0, sem, 1.15, s.ta), a(1.006, sem + 3, .4, s.ta*1.05)), eco)*v
    def jau(s, q=1.0, v=1.0, sem=3, seg=.24): return s.dice(seg, [(0, 1.0*q), (.20, 1.75*q), (.55, 1.70*q), (1, .95*q)], [(0, 'a'), (.3, 'a'), (.75, 'u'), (1, 'u')], ((0, 0), (.05, 1), (.55, .85), (1, 0)), v=1.05*v, sem=sem, ronco=s.ro + .25, sopla=.7)
EL_, ELLA_ = Sabueso('bea_', 176, 1.02, .20), Sabueso('beaa_', 246, 1.14, .12)

def los_dos(z):
    ella = z is ELLA_; P = z.p
    def suena(n, que): return lambda f: J.__setitem__(P + n, (f, que))
    son = (lambda ns, cada=.09, v=1.0: cajitas([n and n[:-1] + str(int(n[-1]) + 1) for n in ns], cada, v)) if ella else (lambda ns, cada=.09, v=1.0: cornos([(i*cada, n, max(.13, cada*1.5)) for i, n in enumerate(ns) if n], v*.9))
    # ---------------- emociones
    @suena('hola', 'voz')                                                                                             # .26 toma la oreja; .50 la levanta; la agita
    def _(): return PON(1.45, (0, z.mm(.20, .6, 4, (1.0, 1.2, 1.3)), 1), (.22, z.aru(.62, .9, 6, 1.35, 1.75, .2), 1), (.30, son(('F4', 'A4', 'C5'), .09, .7), 1), *[(.50 + .22*i, tela(.14, 4 + i, (700, 4200))*.8, 1) for i in range(4)])
    @suena('risa', 'voz')                                                                                             # .16 jau; .38 jau; .60 ¡JAU!… .84 se pega en la rodilla
    def _(): return PON(2.05, *[(t, z.jau(q, v, 3 + i, .20), 1) for i, (t, q, v) in enumerate(((0, .95, .8), (.22, 1.12, .9), (.44, 1.34, 1.0), (.66, 1.55, 1.1)))], *[(.90 + .13*i, z.ja(1.35 - .06*i, .75, 9 + i, .12), 1) for i in range(5)], (.84, tapa(.5, 240, 4), 1), (1.50, z.jadea(4, .13, .6, 5), 1), (.66, son(('F4', 'C5', 'F5'), .07, .6), 1))
    @suena('enojo', 'voz')                                                                                            # .06 gruñe; 1.05 y 1.36 ladra; el culatazo en el suelo
    def _(): return PON(1.95, (0, z.grune(.92, 1.0, 4, 30)*np.linspace(.5, 1, N_(.92)), 1), (.97, z.guau(1.05, 1.15, 5, .20), 1), (1.00, toc(170, .9, 3), 1), (1.28, z.guau(1.18, 1.25, 7, .22), 1), (1.31, toc(150, 1.1, 5), 1), (1.72, paso_banda(ruido(N_(.18), 5), 600, 3800)*env(N_(.18), .015, .15)*.5, 1))
    @suena('triste', 'voz')                                                                                           # .74 llora detrás de las orejas; 2.08 asoma un ojo
    def _(): return PON(2.75, (0, z.gime(.55, 1.05, .9, 5, .66), 1), (.52, z.gime(.42, 1.20, .8, 7, .62), 1), (.94, z.aru(.80, .55, 8, 1.55, 1.55, .35), 1), (.10, son(('C5', None, 'A4', None, 'G4', None, 'F4'), .24, .5), 1), (1.86, z.huele(2, .8, 4, .13), 1), (2.28, z.que(.5, 6, 1.0), 1))
    @suena('susto', 'voz')                                                                                            # .03; cae en .40; 1.06 silba como que nada
    def _(): return PON(1.45, (0, z.gime(.14, 1.7, 1.3, 4, .9), 1), (.04, z.jau(1.5, .9, 5, .15), 1), (.02, resorte(.45), 1), (.36, pisoton(.34, 4), 1), (.80, LS.silba_(.22, 1500, 1900, .30), 1), (1.06, LS.silba_(.26, 1900, 1450, .30), 1))
    @suena('carino', 'voz')                                                                                           # .56 un lado; 1.28 el otro; 2.12 se abraza con las orejas
    def _(): return PON(2.75, (0, z.gime(.46, 1.10, .75, 5, .98), 1), (.68, z.gime(.50, 1.24, .8, 7, 1.0), 1), (1.50, tela(.30, 4, (500, 3000))*.8, 1), (1.58, z.mm(.62, .9, 6, (1.05, 1.30, .95)), 1), (1.20, cola(1.45, 6.2, .5), 1), (.05, son(('A4', None, None, 'C5', None, None, 'F5', None, None, 'A5'), .20, .55), 1))
    @suena('orgullo', 'habito')                                                                                       # .26 la pose; .72 la lupa (o la veleta); 1.60 el brillo
    def _(): return PON(2.35, (0, (cornos([(0, 'C4', .16), (.16, 'F4', .16), (.32, 'A4', .16), (.48, 'C5', .55)], .8) if not ella else cajitas(('C5', 'F5', 'A5', 'C6', None, 'F6'), .13, .9)), 1), (.44, clac(3000, .35, 4) if not ella else zum(.30, 500, 1500, .4, .6, .5, 4), 1), (1.32, tin(NOTA('C7'), 6, .75, 2, .5), 1), (1.05, z.mm(.34, .7, 6, (.95, 1.15, .92)), 1), (.02, hojas(.34, .6, 5), 1))
    @suena('victoria', 'voz')
    def _(): return PON(2.05, (0, z.aru(.95, 1.0, 7, 1.45, 2.05, .3), 1), (.98, z.jau(1.35, 1.0, 4), 1), (1.22, z.jau(1.5, 1.0, 6), 1), (.02, son(('F4', 'F4', 'A4', 'C5', None, 'A4', 'C5', 'F5'), .11, .8), 1), (1.05, cola(.95, 6.4, .5), 1), (.90, hojas(.55, .6, 6), 1))
    @suena('baile', 'habito')                                                                                         # 0.0: cuatro tiempos de .5
    def _(): me = ('F4', 'A4', 'C5', 'A4', 'D5', 'C5', 'A4', 'G4'); return PON(2.0, *[(.25*i, cajita(n[:-1] + str(int(n[-1]) + 1), .9) if ella else corno(n, .17, .55), 1) for i, n in enumerate(me)], *[(.5*i, toc(190, .8, 3 + i), 1) for i in range(4)], *[(.5*i + .25, ef.mix(toc(520, .5, 5 + i), tela(.08, 6 + i, (900, 5200))*.8), 1) for i in range(4)], *[(t, z.bof(q, .5, 3 + i), 1) for i, (t, q) in enumerate(((.75, 1.2), (1.75, 1.4)))])
    @suena('capa', 'habito')                                                                                          # la capa de hojas (o las cintas) que se abre
    def _(): return PON(.55, (0, tela(.28, 4, (300, 2600))*1.1, 1), (.03, hojas(.42, .8, 5, 55), 1))
    # ---------------- cuando cree que nadie lo ve
    @suena('rasca', 'habito')                                                                                         # .36 a 2.46: cada vez más rico; la pata golpea sola desde .90
    def _(): return PON(2.15, *[(i*.105, tela(.08, 3 + i, (1100, 6200))*(.8 + .02*i), 1) for i in range(19)], *[(.56 + .125*i, toc(160 + 6*(i % 2), min(1, .35 + .07*i), 3 + i), 1) for i in range(12)], (.42, z.mm(.50, .6, 5, (1.0, 1.25, 1.1)), 1), (1.05, z.gime(.70, .95, .6, 8, 1.0), 1))
    @suena('sacude', 'habito')                                                                                        # .28 las orejas; .9 el cuerpo; 2.02 la punta de la cola
    def _(): return PON(2.30, (0, orejas(1.15, 10.5, 1.15, 3), 1), (.10, hojas(1.25, .9, 5, 46), 1), (.60, tela(.60, 6, (500, 3200))*.8, 1), (1.72, toc(620, .35, 4), 1), (1.55, z.bof(1.1, .6, 5), 1), (1.84, z.dice(.38, [(0, 1.2), (.4, 1.45), (1, .9)], [(0, 'u'), (.5, 'o'), (1, 'u')], v=.45, sem=6, vib=.04, vib_hz=7), 1))
    @suena('huele', 'habito')
    def _(): return PON(.62, (0, z.huele(4, 1.0, 3, .135), 1))
    @suena('rastro', 'voz')                                                                                           # 4.02: ¡por ahí!
    def _(): return PON(1.15, (0, z.aru(.70, 1.0, 5, 1.45, 1.95, .25), 1), (.02, son(('C5', 'F5'), .12, .8), 1), (.66, z.jau(1.35, .8, 7, .18), 1))
    @suena('huellita', 'habito')                                                                                      # se enciende una huella
    def _(): return PON(.50, (0, tin(NOTA('A6' if ella else 'F6'), 8, .45, 3, .45), 1), (.03, z.huele(2, .6, 5, .11), 1))
    @suena('galleta', 'voz')                                                                                          # .34 la saca; 1.14 la tira; 1.48 le rebota; 1.62; 2.27 ¡ñam!; 2.74 a 4.28 mastica
    def _(): return PON(4.35, (0, tela(.16, 4, (700, 4200)), 1), (.26, z.mm(.42, .8, 5, (1.05, 1.45, 1.2)), 1), (.80, zum(.18, 500, 1400, .5, .7, .5, 4), 1), (1.14, toc(880, .8, 4), 1), (1.18, z.que(.6, 4, .95), 1), (1.92, ef.mix(ef.golpe_seco(1400, 700, .022, 1.1, 6800)*.55, toc(300, .4)), 1), *[(2.40 + .24*i, ef.crepitar(.10, 190, .9, 5 + i), 1) for i in range(7)], (2.55, z.mm(1.2, .5, 7, (1.1, 1.3, 1.0)), 1), (4.05, glup(.5, 3, 2), 1))
    @suena('petalo', 'habito')                                                                                        # .45 cae; 1.50 se posa; 2.70 ah… 3.20 ¡achís!; 3.78 se ríe
    def _():
        es = z.dice(.16, [(0, 1.9), (.3, 1.6), (1, .9)], [(0, 'i'), (.5, 'i'), (1, 'u')], ((0, 0), (.06, 1), (1, 0)), v=1.2, sem=5, sopla=1.4); return PON(4.00, (0, cajitas(('F6', 'E6', 'C6', 'A5', 'G5', 'F5'), .17, .6), 1), (1.05, tin(NOTA('C7'), 9, .4, 3, .4), 1), *[(2.10 + .26*i, z.dice(.18, [(0, 1.1 + .15*i), (1, 1.4 + .2*i)], [(0, 'a'), (1, 'a')], ((0, 0), (.7, .8), (1, 0)), v=.55, sem=6 + i, aire=1.0), 1) for i in range(2)], (2.72, ef.mix(es, paso_banda(ruido(N_(.26), 5), 1500, 7200)*env(N_(.26), .008, .22)*.7), 1), *[(3.28 + .13*i, z.ja(1.35 - .05*i, .6, 8 + i, .11, 'e'), 1) for i in range(4)])
    @suena('bostezo', 'voz')                                                                                          # termina en un aullidito
    def _(): return PON(1.75, (0, z.dice(.80, [(0, .95), (.35, 1.45), (.7, 1.35), (1, 1.4)], [(0, 'a'), (.6, 'a'), (1, 'o')], ((0, 0), (.3, .9), (.8, .8), (1, 0)), v=.70, sem=5, aire=.55, ronco=.12), 1), (.66, z.gime(.50, 1.5, .8, 5, .70), 1), (1.28, glup(.45, 3, 2), 1))
    @suena('sienta', 'habito')
    def _(): return PON(.75, (0, ef.mix(pisoton(.45, 3), tela(.20, 4, (300, 2600))*1.0), 1), (.04, hojas(.26, .6, 4), 1), (.18, z.bof(.9, .45, 4), 1), (.34, cola(.38, 6.4, .5), 1))
    @suena('para', 'habito')
    def _(): return PON(.50, (0, tela(.26, 5, (400, 3200)), 1), (.10, hojas(.28, .6, 5), 1))
    @suena('duerme', 'habito')                                                                                        # dos respiraciones y un ladrido en sueños
    def _():
        def so(a, d, f0, f1, s): n = N_(d); u = np.linspace(0, 1, n); return (paso_banda(ruido(n, s), f0, f1)*.30 + np.sin(TAU*np.cumsum(z.f*(.55 + .08*u))/SR)*np.abs(np.sin(math.pi*17*u*d))*.06)*np.sin(math.pi*u**.8)*a
        return PON(3.75, (.08, so(1.0, .85, 380, 1700, 4), 1), (1.05, so(.8, .75, 700, 2900, 5), 1), (2.10, so(1.0, .80, 380, 1700, 6), 1), (2.60, z.jau(1.5, .28, 6, .13), 1), (2.84, z.jau(1.65, .22, 8, .12), 1), (3.02, so(.75, .60, 700, 2900, 7), 1))
    @suena('despierta', 'voz')
    def _(): return PON(.72, (0, orejas(.10, 11, .7, 4), 1), (.08, z.jau(1.25, 1.1, 4, .22), 1), (.44, z.que(.5, 5, .9), 1))
    # ---------------- la pelea
    @suena('esfuerzo1', 'esfuerzo')
    def _(): return PON(.20, (0, z.bof(1.15, 1.0, 4), 1))
    @suena('esfuerzo2', 'esfuerzo')
    def _(): return PON(.28, (0, z.jau(1.0, 1.0, 5, .22), 1))
    @suena('dientes', 'esfuerzo')                                                                                     # gruñe entre dientes mientras vacía los cargadores
    def _(): return PON(.85, (0, z.grune(.80, .9, 4, 34), 1))
    @suena('uy', 'voz')                                                                                               # Aliento de dragón: se asusta de lo que hizo, y le encanta
    def _(): return PON(.95, (0, z.gime(.16, 1.55, .9, 4, 1.1), 1), *[(.26 + .13*i, z.ja(1.3 - .05*i, .75, 5 + i, .11), 1) for i in range(4)])
    @suena('huele_aire', 'habito')
    def _(): return PON(.42, (0, z.huele(3, 1.0, 4, .115), 1))
    @suena('ahi', 'voz')                                                                                              # ¡ahí!
    def _(): return PON(.55, (0, z.aru(.46, .9, 5, 1.5, 1.8, .2), 1))
    @suena('busco', 'voz')                                                                                            # después del tiro perfecto
    def _(): return PON(.95, (0, z.mm(.30, .7, 4, (1.0, 1.4, 1.3)), 1), (.34, z.jau(1.35, .8, 6, .17), 1), (.10, son(('F4', 'C5'), .12, .5), 1))
    @suena('chis', 'voz')                                                                                             # se sopla el cañón
    def _(): return PON(.55, (0, paso_banda(ruido(N_(.34), 4), 900, 5200)*np.sin(math.pi*np.linspace(0, 1, N_(.34))**.7)*.42, 1), (.34, z.mm(.18, .5, 5, (1.1, 1.3, 1.1)), 1))
    @suena('mareo', 'voz')
    def _(): return PON(.95, (0, z.dice(.80, [(0, 1.1), (.25, 1.40), (.5, 1.08), (.75, 1.32), (1, .94)], [(0, 'u'), (.4, 'o'), (1, 'u')], v=.6, sem=5, ronco=.1, vib=.03, vib_hz=7), 1), (.05, brillito(('C7', 'A6', 'C7', 'A6'), .19, .45), 1))
    @suena('cae', 'golpe_')                                                                                           # .10 el ladrido; .42 al suelo; .70 rebota
    def _(): return PON(1.25, (0, z.gime(.28, 1.3, .9, 5, .60), 1), (.34, ef.mix(pisoton(.70, 6), tela(.24, 6, (300, 2400))*1.1), 1), (.38, clac(1700, .6, 4), 1), (.40, hojas(.45, .8, 7), 1), (.64, pisoton(.30, 7), 1), (.80, z.suspira(.36, .5, 5), 1))
    @suena('levanta', 'esfuerzo')
    def _(): return PON(1.05, (0, z.dice(.34, [(0, .95), (.5, 1.2), (1, .85)], [(0, 'u'), (1, 'm')], v=.9, sem=5, ronco=z.ro + .1), 1), (.34, clac(2200, .4, 3), 1), (.50, orejas(.40, 10.5, .9, 4), 1), (.52, hojas(.40, .6, 6), 1))
    if ella: return
    # ---------------- las armas
    @suena('bombea', 'golpe_')
    def _(): return PON(.40, (0, clacs(1.0), 1), (.20, vaina(.35, 3, 1900), 1))
    @suena('cerrojo', 'golpe_')
    def _(): return PON(.55, (0, clac(1900, .9, 4), 1), (.14, clac(2500, 1.0, 5), 1), (.26, vaina(.6, 4, 2900), 1))
    @suena('gira', 'golpe_')                                                                                          # las pistolas en los dedos
    def _(): return PON(.40, *[(.052*i, ef.mix(zum(.05, 900 + 140*i, 1500 + 160*i, .45, .6, .5, 3 + i), ef.metalico(2400 + 120*i, .05, (1, 1.6), 34)*.07), 1) for i in range(5)], (.28, clac(2300, .6, 6), 1))
    @suena('cambia', 'golpe_')                                                                                        # se rearma
    def _(): return PON(.42, (0, zum(.14, 500, 1700, .5, .7, .6, 4), 1), *[(.05 + .07*i, clac(1700 + 380*i, .7, 4 + i), 1) for i in range(3)])
    @suena('escopeta', 'ataque')
    def _(): return FUE(.75, (0, tiro(.085, 125, 42, 6000, .30, 1.0, 9), 1), (.02, hojas(.30, .35, 6), 1))
    @suena('pistola', 'ataque')
    def _(): return PON(.50, (0, tiro(.045, 175, 66, 7200, .18, .95, 41, .18, .6, .008), 1), (.08, clac(3100, .35, 5), 1), (.20, vaina(.22, 5, 3900), 1))
    @suena('rifle', 'ataque')
    def _(): return FUE(1.15, (0, tiro(.11, 105, 36, 8000, .42, 1.0, 51, .36, 1.5, .010), 1), (.01, zum(.34, 2600, 500, .5, .8, .2, 5), 1))
    @suena('escopetazo', 'grande')
    def _(): return FUE(1.05, (0, tiro(.12, 120, 36, 6400, .45, 1.1, 12, .30), 1), (0, hondo(52, .6, .9), 1), (.05, hojas(.55, .7, 6, 50), 1))
    @suena('doble', 'grande')
    def _(): return FUE(1.45, (0, tiro(.14, 115, 33, 6400, .50, 1.1, 14, .34), 1), (.035, tiro(.14, 105, 30, 6000, .50, 1.0, 17, .34), 1), (0, hondo(44, .9, 1.1), 1), (.10, zum(.40, 900, 160, .8, .9, .2, 5), 1), (.10, hojas(.75, .8, 8, 52), 1))
    @suena('perforante', 'grande')                                                                                    # el zumbido de la bala de bronce que se va
    def _(): return FUE(1.25, (0, tiro(.09, 130, 42, 7600, .36, 1.0, 21), 1), (.02, ef.metalico(880, .85, (1, 1.5, 2.25, 3.1), 4.5)*.30, 1), (.02, zum(.55, 1900, 520, .7, .9, .2, 6), 1), (.08, brillito(('F6', 'A6', 'C7', 'F7'), .045, .7), 1))
    @suena('aliento_carga', 'habito')                                                                                 # .30 s: la mecha
    def _(): return PON(.40, (0, paso_banda(ruido(N_(.34), 4), 2200, 8000)*np.linspace(.2, 1, N_(.34))*.40, 1), (0, ef.crepitar(.34, 120, .6, 5), 1), (.02, ulula(.34, 180, 420, .6, 5, .85), 1))
    @suena('aliento', 'grande')                                                                                       # 0.0 sale el sabueso de fuego; corre y aúlla; arde 1.5 s
    def _(): return FUE(2.35, (0, tiro(.16, 105, 32, 5200, .50, 1.1, 24, .34), 1), (0, hondo(42, 1.0, 1.0), 1), (.04, fuego(2.1, 1.0, 5)*np.interp(np.arange(N_(2.1))/SR, [0, .15, .9, 2.1], [0, 1, .7, 0]), 1), (.12, EL_.aru(.95, .85, 12, .95, 1.8, .5), 1), (.10, paso_banda(ruido(N_(.60), 6), 300, 2600)*np.sin(math.pi*np.linspace(0, 1, N_(.60)))*.55, 1))
    @suena('raices', 'golpe')                                                                                         # brotan y aprietan
    def _(): return FUE(.95, (0, cruje(.50, 1.2, 5, (160, 520)), 1), (0, hondo(62, .5, .8), 1), *[(.04 + .05*i, ef.mix(zum(.12, 240, 900, .5, .7, .5, 5 + i), toc(230 + 30*i, .6, 4 + i)), 1) for i in range(5)], (.10, hojas(.45, .8, 7), 1), (.16, brillito(('F5', 'C6'), .07, .5), 1))
    @suena('lluvia', 'golpe')                                                                                         # una salva que cae
    def _(): r = np.random.default_rng(5); return PON(.55, (0, zum(.14, 3600, 900, .6, .9, .3, 4), 1), *[(.03 + r.uniform(0, .16), ef.mix(ef.golpe_seco(r.uniform(300, 620), 120, .05, 1.1, 3600)*.5, paso_banda(ruido(N_(.05), 6 + i), 800, 5000)*env(N_(.05), .001, .045)*.35), r.uniform(.5, 1)) for i in range(11)], (.10, hojas(.30, .45, 8), 1))
    @suena('eagle', 'ataque')
    def _(): return FUE(.50, (0, tiro(.060, 150, 50, 7200, .24, 1.0, 46, .2, .7, .009), 1), (.07, clac(2700, .4, 6), 1))
    @suena('brujula', 'golpe')                                                                                        # la brújula se cierra: ¡clin!
    def _(): return PON(1.05, (0, ef.metalico(1046, .8, (1, 2.0, 3.01, 4.2), 5)*.45, 1), (0, toc(560, .6, 4), 1), (.02, brillito(('F6', 'A6', 'C7', 'F7'), .035, 1.0, .7), 1), (0, hondo(70, .35, .5), 1))
    @suena('destello', 'grande')                                                                                      # todo blanco, y el pito en los oídos
    def _(): n = N_(1.5); t = np.arange(n)/SR; return FUE(1.75, (0, paso_alto(ruido(N_(.5), 5), 1800)*np.exp(-np.arange(N_(.5))/SR*9)*.7, 1), (0, hondo(58, .6, .9), 1), (.02, np.sin(TAU*3520*t)*np.interp(t, [0, .05, .5, 1.5], [0, 1, .6, 0])*.08, 1), (0, brillito(('C6', 'F6', 'A6', 'C7', 'F7', 'A7'), .025, 1.1, 1.0), 1), (.04, animas(('F4', 'C5', 'F5'), 1.2, .6), 1))
    @suena('danza', 'habito')                                                                                         # 2.2 s: el remolino de hojas
    def _(): n = N_(2.3); t = np.arange(n)/SR; return PON(2.4, (0, paso_banda(ruido(n, 4), 260, 2200)*(.60 + .40*np.sin(TAU*np.cumsum(2.0 + 1.2*t)/SR))*np.interp(t, [0, .25, 1.8, 2.3], [0, 1, .9, 0])*.62, 1), (.05, hojas(2.1, .8, 6, 40), 1), *[(.25*i, corno(('F4', 'A4', 'C5', 'A4', 'F4', 'C5', 'D5', 'F5')[i], .15, .42), 1) for i in range(8)])
    @suena('mira', 'habito')                                                                                          # el láser se prende: un zumbidito que sube
    def _(): n = N_(.62); t = np.arange(n)/SR; f = np.interp(t, [0, .30, .62], [620, 1320, 1320]); return PON(.72, (0, np.sin(TAU*np.cumsum(f)/SR)*np.interp(t, [0, .03, .45, .62], [0, 1, .7, 0])*.16 + np.sin(TAU*np.cumsum(f*2.01)/SR)*np.interp(t, [0, .03, .45, .62], [0, 1, .5, 0])*.05, 1), (0, clac(3200, .3, 5), 1))
    @suena('clic', 'golpe')                                                                                           # marcado
    def _(): return PON(.70, (0, clac(2500, 1.0, 5), 1), (.01, toc(760, .7, 4), 1), (.02, ef.metalico(1400, .55, (1, 2.0, 3.0), 8)*.34, 1), (.10, brillito(('F6', 'C7'), .07, .7), 1))
    @suena('supresion', 'ataque')                                                                                     # un soplido seco
    def _(): return PON(.50, (0, paso_banda(ruido(N_(.16), 5), 500, 3800)*env(N_(.16), .002, .14)*.85, 1), (0, ef.golpe_seco(210, 90, .08, .6, 2400)*.55, 1), (.01, zum(.30, 3400, 900, .6, .8, .2, 4), 1), (.10, clac(2900, .3, 6), 1))
    @suena('campana', 'golpe')                                                                                        # le suena la cabeza como campana
    def _(): return PON(1.25, (0, ef.metalico(620, 1.1, (1, 2.0, 2.74, 4.1, 5.4), 3.2)*.62, 1), (0, toc(330, .9, 4), 1), (.20, brillito(('C7', 'A6', 'C7', 'A6', 'C7'), .15, .6), 1))
    @suena('culatazo', 'esfuerzo')
    def _(): return PON(.34, (0, zum(.22, 260, 1300, 1.0, .9, .55, 4), 1), (.05, hojas(.16, .4, 5), 1))
    @suena('madera', 'golpe')
    def _(): return FUE(.60, (0, toc(210, 1.5, 4), 1), (0, toc(520, .9, 6), 1), (0, hondo(74, .3, .8), 1), (.01, cruje(.16, .9, 6, (400, 900)), 1), (.05, hojas(.30, .5, 6), 1))
    @suena('calibre', 'grande')                                                                                       # el que se lleva el aire por delante
    def _(): return FUE(2.35, (0, tiro(.20, 95, 26, 7600, .70, 1.25, 61, .42, 1.9, .012), 1), (0, hondo(36, 1.3, 1.2), 1), *[(.05 + .045*i, zum(.20, 1500 - 110*i, 260, .6, .9, .25, 5 + i), 1 - .08*i) for i in range(8)], (.10, paso_banda(ruido(N_(1.3), 7), 120, 1100)*np.exp(-np.arange(N_(1.3))/SR*2.6)*.55, 1), (.15, hojas(1.0, .8, 9, 46), 1))
    @suena('apunta', 'habito')                                                                                        # 1.0 s: aguanta la respiración; los latidos y las estrellas
    def _(): return PON(1.15, *[(t, ef.mix(hondo(58, .16, .7), ), 1) for t in (.02, .16, .50, .64)], (0, alreves(ef.mix(animas(('F4', 'C5'), 1.0, .6), np.zeros(1))), 1), (.10, brillito(('F5', 'A5', 'C6', 'F6', 'A6', 'C7', 'F7'), .125, .55), 1), (.86, clac(2600, .6, 5), 1))
    @suena('cabeza', 'grande')
    def _(): return FUE(1.75, (0, tiro(.15, 100, 30, 8000, .55, 1.15, 71, .40, 1.7, .011), 1), (0, hondo(46, .9, 1.0), 1), (.01, zum(.50, 4200, 700, .7, .9, .2, 6), 1), (.03, brillito(('C7', 'A6', 'F6', 'C6'), .05, .8, .8), 1))
    @suena('ladrido', 'ataque')                                                                                       # el sabueso de estrellas, corriendo
    def _(): return PON(1.15, (0, bah(EL_.jau(1.35, .9, 5, .20), .6), 1), (.22, bah(EL_.jau(1.5, 1.0, 7, .20), .6), 1), (.02, animas(('F4', 'C5', 'F5'), .8, .6), 1))
    @suena('mordida', 'grande')
    def _(): return FUE(1.45, (0, ef.mix(ef.golpe_seco(1300, 560, .03, 1.2, 6800)*.8, toc(240, 1.2, 5)), 1), (0, hondo(48, .8, 1.1), 1), (.01, EL_.guau(.95, .9, 8, .24), 1), (.03, brillito(('F6', 'C7', 'A6', 'F7', 'C7', 'A7'), .045, 1.1, .9), 1), (.03, animas(('F4', 'A4', 'C5'), 1.1, .6), 1))
los_dos(EL_); los_dos(ELLA_)
# ------------------------------------------------------------------ en qué segundo de cada gesto: [cuál, cuándo, probabilidad]
SUENA = {'Saludo': [['hola', .24]], 'Risa': [['risa', .16]], 'Enojo': [['enojo', .08]], 'Tristeza': [['triste', .74]], 'Sorpresa': [['susto', .03]], 'Carino': [['carino', .56]], 'Orgullo': [['orgullo', .26]], 'Victoria': [['victoria', .20], ['capa', .30]], 'Baile': [['baile', 0.0]],
    'Se_rasca': [['rasca', .36]], 'Se_sacude': [['sacude', .28]], 'Rastrea': [['huele', .68], ['huellita', 1.05], ['huellita', 1.45], ['huele', 1.70], ['huellita', 2.35], ['huele', 2.75], ['rastro', 4.02]], 'Galleta': [['galleta', .34]], 'Petalo': [['petalo', .45]], 'Se_estira': [['bostezo', .98]], 'Se_sienta': [['sienta', .38]], 'Se_para': [['para', .14]], 'Se_duerme': [['bostezo', .20, .6]],
    'Dormido': [['duerme', .02]], 'Despierta': [['despierta', .05]], 'Aturdido': [['mareo', .10]], 'Cae': [['cae', .08]], 'Levanta': [['levanta', .10]], 'Zarpazo1': [['esfuerzo1', .22, .35]], 'Zarpazo2': [['esfuerzo1', .22, .35]],
    'Escopetazo': [['esfuerzo2', .22, .5], ['bombea!', .49]], 'Rafaga': [['dientes', .25, .6], ['bombea!', 1.06]], 'Doble': [['esfuerzo2', .24], ['risa_', .70, .5]], 'Perforante': [['esfuerzo1', .22, .5], ['busco', .50, .5]], 'Aliento': [['uy', .98]],
    'Rodilla': [['esfuerzo1', .20, .5], ['gira!', .58]], 'Plomo': [['dientes', .20, .5], ['chis', 1.36]], 'Eagle': [['dientes', .14], ['chis', 1.06]], 'Cegadora': [['esfuerzo1', .20, .5]], 'Danza': [['mareo', 2.20]],
    'Mira': [['huele_aire', .03], ['ahi', .58]], 'Supresion': [['cerrojo!', .58]], 'Culatazo': [['esfuerzo2', .12]], 'Alto_calibre': [['esfuerzo2', .26], ['cerrojo!', .68]], 'Tiro_cabeza': [['busco', .62]],
    'Ataque1': [], 'Ataque2': [], 'Ataque3': [['gira!', .05, .6]], 'Ataque3_p': [['gira!', .05, .6]]}
for _c in ('Aturdido', 'Cae', 'Levanta'): SUENA[_c + '_p'] = SUENA[_c]
SUENA['Doble'][1][0] = 'capa'
COMUN = ('bombea', 'cerrojo', 'gira')                                                                                    # los del arma son de los dos: en SUENA llevan «!»
TIROS = ('cambia', 'escopeta', 'pistola', 'rifle', 'escopetazo', 'doble', 'perforante', 'aliento_carga', 'aliento', 'raices', 'lluvia', 'eagle', 'brujula', 'destello', 'danza', 'mira', 'clic', 'supresion', 'campana', 'culatazo', 'madera', 'calibre', 'apunta', 'cabeza', 'ladrido', 'mordida')
for k in [k for k in J if k in ('beaa_galleta', 'bea_petalo')]: J.pop(k)
def suena_de(ella): p = 'beaa_' if ella else 'bea_'; return {c: [[('bea_' + q[0][:-1]) if q[0].endswith('!') else p + q[0], *q[1:]] for q in L] for c, L in SUENA.items() if c != ('Galleta' if ella else 'Petalo')}
USA = {q[0] for e in (0, 1) for L in suena_de(e).values() for q in L}; _so = (USA | {'bea_' + t for t in TIROS}) ^ set(J); assert not _so, _so
if __name__ == '__main__':
    S.FUERTE.update(voz=-28.0, habito=-34.0, golpe_=-29.0, esfuerzo=-31.5, rugido=-24.0); a = next((q[4:] for q in sys.argv[1:] if q.startswith('--a=')), None); so = [q for q in sys.argv[1:] if not q.startswith('--')]
    if a:
        S.BASE = a; os.makedirs(a, exist_ok=True)
        if not os.path.exists(a + '/indice.json'): json.dump({'volumen_db': {}}, open(a + '/indice.json', 'w'))
    S.guarda(J, so or None)
