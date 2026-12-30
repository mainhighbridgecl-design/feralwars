"""La voz y los ruiditos de los Siameses jugables: si_*.ogg (él) y sia_*.ogg (ella), y su volumen en indice.json.

    python3 herramientas/siames_sonidos.py [--a=carpeta] [nombre ...]          (sin --a: juego/audio/efectos)

El siamés es el gato que más habla: su voz es fuerte, nasal y ronca, y los maullidos se le alargan y terminan bajando. Lo que lo rodea suena a templo: el gong, los címbalos de dedo, el
xilófono de madera de la pelea (ranat) y los elefantes, que barritan cuando pega con todo. Cada sonido empieza en el segundo de su gesto (SUENA).
"""
import negro_sonidos as NS, monje_sonidos as MO
from monje_sonidos import *
J.clear()
class Siames(NS.Negro):
    def mrau(s, seg=.55, f=1.0, v=1.0, sem=3, sube=1.35, baja=.72):
        """«¡Mraaaau!»: el maullido largo de siamés, ronco y con la nariz."""
        return s.dice(seg, [(0, f*.95), (.22, f*sube), (.55, f*sube*.97), (1, f*baja)], [(0, 'm'), (.10, 'e'), (.28, 'a'), (.72, 'a'), (1, 'u')], ASR(.10, .35), v=v, sem=sem, ronco=s.ro + .24, vib=.018, vib_hz=6.5)
    def charla(s, ps, v=1.0, sem=3):
        """Una conversación entera: [(segundo, largo, tono, sube, baja)]."""
        return suma(*[(t, s.mrau(l, f, v*(.8 + .05*(i % 3)), sem + 3*i, a, b), 1) for i, (t, l, f, a, b) in enumerate(ps)])
EL_, ELLA_ = Siames('si_', 232, .93, .10, .30), Siames('sia_', 352, .82, .06, .26)
def cimbalo(v=1.0, sem=1, f=3140): return ef.mix(tin(f, 5, .32, sem, .9), tin(f*1.507, 7, .16, sem + 1, .6), tin(f*2.01, 10, .08, sem + 2, .4))*v                       # el ching, dos platillos chiquitos
def gong(f=98.0, seg=2.4, v=1.0): n = N_(seg); t = np.arange(n)/SR; x = sum(a*np.sin(TAU*f*k*t*(1 + .004*np.exp(-t*5)) + p)*np.exp(-t*d) for k, a, d, p in ((1, .6, 1.2, 0), (1.52, .35, 1.6, 1), (2.03, .32, 2.0, 2), (2.74, .22, 2.8, .3), (3.76, .14, 3.8, 1.4), (5.1, .08, 5.2, .7))); return (x*np.minimum(1, t/.008) + paso_banda(ruido(n, 5), 200, 1400)*np.exp(-t*24)*.5)*np.minimum(1, (seg - t)/.2)*.7*v
def ranat(ns, cada=.10, v=1.0): return suma(*[(cada*i, ef.mix(ef.golpe_seco(frec(nota(q)), frec(nota(q))*.995, .10, .8, 5200), tin(frec(nota(q))*2.76, 26, .10, 3 + i, .12)), .9) for i, q in enumerate(ns) if q])*v
def barrito(seg=.75, v=1.0, sem=4, f0=420):
    """El elefante: arranca abajo, salta y tiembla, con bronce y aire."""
    n = N_(seg); u = np.linspace(0, 1, n); f = f0*np.interp(u, [0, .10, .22, .60, .82, 1], [.55, .95, 1.75, 1.95, 1.60, .85])*(1 + .035*np.sin(TAU*24*u*seg)); fa = TAU*np.cumsum(f)/SR; x = np.tanh(2.6*(np.sin(fa) + .75*np.sin(2*fa + .3) + .55*np.sin(3*fa + 1) + .35*np.sin(4*fa) + .22*np.sin(6*fa))); x = paso_banda(x, 260, 3800)*.62 + paso_banda(ruido(n, sem), 700, 5200)*.24*(.6 + .4*np.sin(TAU*31*u*seg)); return x*np.interp(u, [0, .05, .25, .75, 1], [0, .7, 1, .85, 0])*.85*v
def siseo(seg=1.1, v=1.0, sem=6): n = N_(seg); u = np.linspace(0, 1, n); return (paso_banda(ruido(n, sem), 2600, 9000)*.34*(.7 + .3*np.sin(TAU*17*u*seg)) + paso_banda(ruido(n, sem + 1), 260, 1500)*.42)*np.interp(u, [0, .08, .5, 1], [0, 1, .8, 0])*v
def coco_(v=1.0, sem=2): return ef.mix(ef.golpe_seco(720, 420, .05, 1.0, 4200), ef.golpe_seco(1240, 820, .03, .6, 5200), paso_banda(ruido(N_(.10), sem), 1200, 6000)*env(N_(.10), .001, .06)*.7)*v
def los_dos_s(z):
    hembra = z is ELLA_; P = z.p; NS.ELLA_, MO.ELLA_ = (z, z) if hembra else (None, None); NS.los_dos(z); MO.los_dos_m(z)
    def suena(n, que): return lambda f: J.__setitem__(P + n, (f, que))
    kiai = lambda f0, f1, seg=.18, v=1.0, sem=4, vo='ea': z.dice(seg, [(0, f0), (.25, f1), (1, f0*.80)], [(0, vo[0]), (.35, vo[1]), (1, vo[1])], ((0, 0), (.05, 1), (.55, .85), (1, 0)), sopla=.7, v=v, sem=sem, ronco=z.ro + .26)
    b = 2.0 if hembra else 1.0
    # ---------------- la voz de siempre
    @suena('m_hola', 'voz')
    def _(): return PON(1.40, (0, cimbalo(.5, 2), .8), (.02, z.mrau(.62, .98, .95, 3, 1.28, .80), 1), (.86, z.mrr(.26, 1.0, .8, 6, 1.2), 1))
    @suena('enojo', 'voz')
    def _(): return PON(1.25, (0, z.mrau(.62, 1.22, 1.15, 5, 1.30, .70), 1), (.62, z.bufa(.46, 1.0, 5), 1))
    @suena('reta', 'voz')
    def _(): return PON(1.12, (0, z.charla(((.00, .17, 1.05, 1.25, .95), (.26, .15, 1.15, 1.20, 1.0), (.52, .17, 1.05, 1.32, .92), (.78, .24, 1.20, 1.35, .85)), 1.0, 4), 1), *[(.26*i, pisoton(.18, 3 + i), .8) for i in range(4)])
    @suena('habla', 'voz')
    def _(): return PON(2.05, (0, z.charla(((.00, .20, .95, 1.22, .92), (.24, .16, 1.06, 1.18, .98), (.44, .30, .98, 1.40, .80), (.80, .15, 1.10, 1.20, 1.0), (.98, .15, 1.02, 1.15, .92), (1.28, .72, 1.05, 1.45, .62)), 1.0, 5), 1))
    @suena('suspira', 'voz')
    def _(): return PON(.80, (0, z.dice(.70, [(0, .90), (.3, .86), (1, .56)], [(0, 'a'), (.5, 'a'), (1, 'u')], ((0, 0), (.2, .8), (.6, .5), (1, 0)), aire=1.0, v=.6, sem=9), 1))
    @suena('charla', 'voz')
    def _(): return PON(1.55, (0, z.charla(((.00, .16, .92, 1.15, .95), (.37, .18, 1.0, 1.22, .90), (.74, .16, .95, 1.12, .95), (1.10, .34, 1.0, 1.36, 1.15)), .42, 7), 1))
    @suena('m_orgullo', 'habito')
    def _(): return PON(2.1, (0, tela(.30, 5, (300, 2600)), .8), (.22, gong(98*b**.5, 1.8, .55), 1), (.24, cimbalo(.5, 3), .8), (.95, z.mrr(.34, .95, .9, 4, 1.12), 1), (1.26, cimbalo(.4, 5), .8))
    @suena('m_victoria', 'voz')
    def _(): return PON(1.80, (0, tela(.16, 4, (400, 3000)), .8), (.14, barrito(.62, .75, 4, 440 if not hembra else 560), 1), (.16, kiai(1.0, 1.75, .40, .9, 6, 'ea'), 1), (.52, pisoton(.35, 4), .9), *[(t, cimbalo(.6, 4 + i), 1) for i, t in enumerate((.76, 1.00, 1.24))], (1.28, z.mrr(.34, 1.05, .9, 8, 1.2), 1))
    @suena('baile', 'habito')
    def _():
        C = .25; ns = (('A4', 1), ('C5', 1), ('D5', 1.3), (None, 1), ('E5', 1), ('D5', 1), ('C5', 1), ('A4', 1)) if hembra else (('A3', 1), ('C4', 1), ('D4', 1.3), (None, 1), ('E4', 1), ('D4', 1), ('C4', 1), ('A3', 1)); return PON(2.0, (0, tarareo(ns, C, .42), 1), (0, ranat(('A4', 'E4', 'C5', 'E4', 'D5', 'A4', 'E5', 'A4', 'G4', 'E4', 'D5', 'E4', 'C5', 'A4', 'E4', 'G4'), C/2, .42), 1), *[(2*C*i, cimbalo(.42 if i % 2 else .22, 3 + i), 1) for i in range(4)])
    @suena('wai_kru', 'habito')
    def _(): return PON(4.1, (0, cimbalo(.6, 2), 1), (.05, gong(110, 2.0, .35), 1), (.80, ranat(('D4', 'F4', 'G4', 'A4', None, 'C5', 'A4', 'G4', None, 'F4', 'G4', 'A4', None, 'D5', 'C5', 'A4'), .125, .55), 1), *[(.80 + .5*i, cimbalo(.4, 4 + i), .8) for i in range(5)], (3.02, tela(.30, 5, (300, 2600)), .8), (3.34, z.mrr(.30, .95, .7, 8), 1), (3.40, cimbalo(.6, 9), 1))
    @suena('coco', 'habito')
    def _(): return PON(4.0, (0, ef.golpe_seco(640, 480, .04, .6, 3600), .8), *[(.22 + .17*i, paso_banda(ruido(N_(.07), 4 + i), 900, 3200)*env(N_(.07), .01, .05)*.25, .7) for i in range(4)], (.96, zum(.30, 300, 1200, .6), .9), (1.36, kiai(1.0, 1.5, .16, .9, 5), 1), (1.40, coco_(1.1, 3), 1), (1.44, glup(.35, 6, 2), .7), *[(2.52 + .20*i, glup(.8, 4 + i, 1), 1) for i in range(3)], (3.24, z.dice(.42, [(0, 1.15), (1, .72)], [(0, 'a'), (1, 'a')], ((0, 0), (.1, .9), (1, 0)), aire=.8, v=.7, sem=8), 1))
    # ---------------- la pelea
    @suena('codo', 'golpe_')
    def _(): return PON(.24, (0, manga(.8, 4, .10), 1), (.055, ef.mix(seco(.9, 4, 290 if hembra else 260), tronco(.45, 880)), 1))
    @suena('rodilla', 'golpe_')
    def _(): return PON(.28, (0, manga(.7, 6, .12), 1), (.055, ef.mix(seco(1.05, 5, 170), ef.golpe_seco(110, 58, .10, .7, 800)), 1))
    @suena('m_remate', 'golpe_')
    def _(): return PON(.62, (0, manga(1.3, 8, .20), 1), (.06, seco(1.3, 5, 150), 1), (.06, ef.golpe_seco(92, 44, .20, .9, 700)*.8, 1), (.07, cimbalo(.35, 4, 2100), .8))
    @suena('elefante', 'rugido')
    def _(): return PON(.95, (0, barrito(.80, 1.0, 5, 430 if not hembra else 540), 1), (.10, barrito(.60, .30, 7, 610), .7))
    @suena('m_kiai', 'esfuerzo')
    def _(): return PON(.24, (0, kiai(1.05, 1.42, .15, .9, 4, 'oi'), 1))
    @suena('m_kiai2', 'esfuerzo')
    def _(): return PON(.50, (0, kiai(.95, 1.66, .34, 1.1, 6, 'ea'), 1), (.02, z.bufa(.16, .35, 5), .8))
    @suena('serie', 'golpe_')
    def _(): return PON(1.05, *[(.12*i, ef.mix(*q), 1) for i, q in enumerate(((manga(.6, 3, .1), seco(.9, 3, 220)), (seco(.9, 4, 240), manga(.6, 5, .1)), (seco(1.0, 5, 165), manga(.5, 5, .1)), (seco(.85, 6, 280), tronco(.4, 860)), (seco(.95, 7, 230), manga(.6, 8, .1)), (seco(1.0, 8, 170), manga(.5, 8, .1)), (seco(1.0, 9, 250), manga(.7, 9, .1))))], *[(.06*i, tronco(.16 + .01*i, 760 + 30*(i % 4)), .7) for i in range(14)])
    @suena('m_dragon', 'rugido')
    def _(): return PON(1.75, (0, manga(1.3, 4, .2), .8), (.04, gong(82, 1.5, .85), 1), (.04, seco(1.2, 5, 130), 1), (.06, siseo(1.15, 1.0, 5), 1), (.05, dragon(1.15, .62, 5 if hembra else 8), 1), (.10, kiai(.9, 1.40, .55, .7, 7, 'ea'), .8), (.90, cimbalo(.35, 6), .7))
    @suena('m_soplo', 'golpe_')
    def _(): return PON(.72, (0, palmazo(1.35, 4), 1), (.004, palmazo(.9, 9), 1), (.01, paso_banda(ruido(N_(.60), 6), 160, 2600)*env(N_(.60), .02, .46)*.95, 1), (.01, ef.golpe_seco(110, 46, .18, .9, 800)*.8, 1))
    @suena('m_paso', 'habito')
    def _(): return PON(.80, (0, zum(.36, 500, 3400, .9), 1), (.05, ventolera(.50, .8, 6, 2.0, 400, 3000), 1), (.12, z.dice(.40, [(0, 1.25), (.5, 1.70), (1, 1.35)], [(0, 'u'), (.4, 'i'), (1, 'a')], ASR(.1, .3), v=.75, sem=6), 1), (.52, tela(.16, 5, (900, 5000))*1.2, .9))
    @suena('m_om', 'habito')
    def _(): return PON(2.5, (0, cuenco(262 if hembra else 220, 2.4, 1.0), 1), (.10, paso_banda(np.sin(TAU*(524 if hembra else 440)*np.arange(N_(2.0))/SR)*(1 + .3*np.sin(TAU*2.5*np.arange(N_(2.0))/SR)), 200, 3000)*np.interp(np.linspace(0, 1, N_(2.0)), [0, .4, .85, 1], [0, 1, .8, 0])*.16, 1), (.40, ronroneo(1.7, .55, 6 if hembra else 4), 1), *[(.55 + .42*i, cimbalo(.16, 4 + i), .6) for i in range(4)])
    @suena('bup', 'habito')
    def _(): return PON(1.55, (0, ef.golpe_seco(880, 1320, .05, .6, 3000), 1), (.02, z.dice(.12, [(0, 1.3), (1, 1.7)], [(0, 'u'), (1, 'i')], v=.6, sem=4), 1), (.26, cuenco(523 if hembra else 392, 1.2, .6), 1), (.30, ranat(('D5', 'G5', 'A5', 'D6'), .09, .5), .9), (.62, cimbalo(.3, 5), .8))
    @suena('m_estalla', 'golpe_')
    def _(): return PON(1.6, (0, ef.golpe_seco(150, 36, .42, 1.0, 900), 1), (0, seco(1.2, 4, 120), 1), (.01, paso_banda(ruido(N_(.70), 7), 120, 2600)*env(N_(.70), .005, .5)*.8, 1), (.02, gong(110*b**.5, 1.5, .8), 1), (.10, ranat(('D5', 'F5', 'A5', 'C6', 'D6'), .06, .35), .8))
    @suena('m_cae', 'golpe_')
    def _(): return PON(1.15, (0, z.mrau(.44, 1.15, .8, 5, 1.1, .6), .9), (.46, pisoton(.45, 4), 1), (.48, tela(.24, 4, (300, 2600))*1.4, 1), *[(t, cimbalo(v, 5 + i, 2600), .8) for i, (t, v) in enumerate(((.62, .4), (.80, .25), (.94, .14)))])
los_dos_s(EL_); los_dos_s(ELLA_)

# en qué segundo de cada animación entra cada uno: [nombre sin prefijo, segundo, cuántas veces de cada una (1 = siempre)]. Va igual a PROPIO en personaje_vivo.gd
SUENA = {'Risa': [['risa', .22]], 'Enojo': [['reta', .24], ['enojo', 1.34]], 'Tristeza': [['triste', 1.10]], 'Sorpresa': [['susto', .04]], 'Carino': [['ronroneo', .50]], 'Saludo': [['m_hola', .28]], 'Orgullo': [['m_orgullo', .24]],
    'Se_lame': [['lame', .58]], 'Coco': [['coco', .22]], 'Wai_kru': [['wai_kru', .30]], 'Habla': [['habla', .30], ['suspira', 3.22]], 'Se_estira': [['bostezo', .60]], 'Se_duerme': [['bostezo', .10, .5]], 'Se_sienta': [['m_sienta', .14]], 'Se_para': [['m_para', .20]], 'Victoria': [['m_victoria', .14]], 'Baile': [['baile', 0.0]],
    'Ataque1': [['codo', .09], ['m_puno', .44], ['m_kiai', .42, .30]], 'Ataque2': [['rodilla', .09], ['codo', .44], ['m_kiai', .08, .30]], 'Ataque3': [['m_puno2', .09], ['m_remate', .43], ['m_kiai2', .38, .65]],
    'Rafaga_de_punos': [[n, round(.145 + .10*i, 3)] for i, n in enumerate(('m_puno', 'codo', 'm_puno2', 'codo', 'rodilla'))] + [['m_kiai2', .52, .8]], 'Patada_voladora': [['m_vuela', .08], ['m_remate', .39], ['m_kiai2', .30]], 'Codazo': [['m_remate', .14], ['codo', .145], ['m_kiai', .12]],
    'Cien_golpes': [['serie', .145], ['m_remate', .98], ['elefante', .96]], 'Puno_del_dragon': [['m_dragon', .15]], 'Torbellino': [['m_torbellino', .12]], 'Paso_del_viento': [['m_paso', .03]], 'Palmada_de_aire': [['m_soplo', .19]],
    'Remolino': [['m_remolino', .12]], 'Tornado': [['m_tornado', .12], ['elefante', .18]], 'Meditacion': [['m_om', .28]], 'Palma_interior': [['m_chi', .14], ['m_kiai', .16]], 'Toque_vital': [['bup', .18]], 'Explosion_de_chi': [['m_junta', .16], ['m_kiai2', .44], ['m_estalla', .60]], 'Mil_palmas': [['m_lluvia', .19], ['m_kiai2', 1.38]],
    'Salto': [['salto', .02, .35]], 'Aturdido': [['mareo', .10]], 'Cae': [['m_cae', .06]], 'Despierta': [['susto', .06]], 'Levanta': [['m_levanta', .08]]}
USA = {q[0] for L in SUENA.values() for q in L}
for k in [k for k in J if k.split('_', 1)[1] not in USA]: J.pop(k)                                                      # lo de las dagas y lo que él no hace
assert not (USA - {k.split('_', 1)[1] for k in J}), USA - {k.split('_', 1)[1] for k in J}
if __name__ == '__main__':
    S.FUERTE.update(voz=-28.0, habito=-34.0, golpe_=-29.0, esfuerzo=-31.5, rugido=-25.5); a = next((q[4:] for q in sys.argv[1:] if q.startswith('--a=')), None); so = [q for q in sys.argv[1:] if not q.startswith('--')]
    if a:
        S.BASE = a; os.makedirs(a, exist_ok=True)
        if not os.path.exists(a + '/indice.json'): json.dump({'volumen_db': {}}, open(a + '/indice.json', 'w'))
    S.guarda(J, so or None)
