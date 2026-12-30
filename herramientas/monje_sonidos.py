"""Los ruidos del gato negro monje: gn_m_*.ogg (él) y gna_m_*.ogg (ella). La voz es la misma del ladrón (negro_sonidos.py); lo que cambia es lo que suena: puños, palmas, viento, un cuenco de templo y un dragón.

    python3 herramientas/monje_sonidos.py [--a=carpeta] [nombre ...]          (sin --a: juego/audio/efectos)

El golpe es seco y corto, con el aire que corta la manga antes; el viento respira en vez de silbar; el chi es un cuenco que queda sonando. Cada sonido empieza en el segundo de su gesto (SUENA).
"""
from negro_sonidos import *
from negro_sonidos import EL_, ELLA_
J.clear()
def manga(v=1.0, sem=1, seg=.13): n = N_(seg); u = np.linspace(0, 1, n); return paso_banda(ruido(n, sem), 500, 4200)*np.sin(math.pi*u)**1.6*.55*v                          # el latigazo de la tela
def seco(v=1.0, sem=2, f=210): return ef.mix(ef.golpe_seco(f, f*.36, .07, .95, 1700), ef.golpe_seco(f*4.6, f*2.2, .018, .55, 5200)*.55, paso_banda(ruido(N_(.05), sem), 900, 3800)*env(N_(.05), .001, .035)*.45)*v
def palmazo(v=1.0, sem=3): return ef.mix(ef.golpe_seco(330, 150, .05, .7, 2600), paso_banda(ruido(N_(.09), sem), 700, 6200)*env(N_(.09), .001, .06)*.80)*v
def ventolera(seg, v=1.0, sem=4, ritmo=2.0, f0=220, f1=1700):
    """Viento que respira: sube y baja con las vueltas."""
    n = N_(seg); u = np.linspace(0, 1, n); a = .5 - .5*np.cos(TAU*ritmo*u*seg); x = paso_banda(ruido(n, sem), f0, f1*.6)*(.45 + .55*a) + paso_banda(ruido(n, sem + 1), f1*.6, f1*1.9)*(.10 + .42*a**2); return x*np.interp(u, [0, .10, .78, 1], [0, 1, .9, 0])*.62*v
def cuenco(f=262.0, seg=2.2, v=1.0):
    """El cuenco del templo: cuatro parciales que baten despacio."""
    n = N_(seg); t = np.arange(n)/SR; x = sum(a*np.sin(TAU*f*k*t + p)*np.exp(-t*d)*(1 + .18*np.sin(TAU*(1.7 + i)*t)) for i, (k, a, d, p) in enumerate(((1.0, .55, 1.1, 0), (2.76, .30, 1.9, 1), (5.4, .14, 3.4, 2), (1.004, .35, 1.0, .5)))); return x*np.minimum(1, t/.006)*np.minimum(1, (seg - t)/.15)*.42*v
def tronco(v=1.0, f=620): return ef.mix(ef.golpe_seco(f, f*.82, .06, .6, 3600), tin(f*1.5, 30, .05, 3, .2)*.5)*v                                                        # el pez de madera
def dragon(seg=1.15, v=1.0, sem=5):
    """Un rugido largo que pasa de largo: garganta grave, bufido y fuego detrás."""
    n = N_(seg); u = np.linspace(0, 1, n); f = np.interp(u, [0, .12, .45, 1], [92, 168, 128, 58])*(1 + .030*np.sin(TAU*31*u*seg)); fa = TAU*np.cumsum(f)/SR; x = np.tanh(2.2*(np.sin(fa) + .6*np.sin(2*fa + .4) + .42*np.sin(3*fa) + .25*np.sin(5*fa)))*(.62 + .38*np.sin(TAU*27*u*seg)); x = paso_banda(x, 70, 1500)*.55 + paso_banda(x, 1500, 3400)*.16 + paso_banda(ruido(n, sem), 160, 2600)*.40*np.interp(u, [0, .2, 1], [.3, 1, .4]) + paso_banda(ruido(n, sem + 1), 60, 220)*.5; return x*np.interp(u, [0, .05, .55, 1], [0, 1, .75, 0])*.95*v
def gotas(ns, cada=.09, v=1.0): return perla(ns, cada, v)
def los_dos_m(z):
    hembra = z is ELLA_; P = z.p + 'm_'
    def suena(n, que): return lambda f: J.__setitem__(P + n, (f, que))
    kiai = lambda f0, f1, seg=.18, v=1.0, sem=4, vo='ia': z.dice(seg, [(0, f0), (.25, f1), (1, f0*.80)], [(0, vo[0]), (.35, vo[1]), (1, vo[1])], ((0, 0), (.05, 1), (.55, .85), (1, 0)), sopla=.7, v=v, sem=sem, ronco=z.ro + .22)
    @suena('puno', 'golpe_')
    def _(): return PON(.24, (0, manga(.9, 3), 1), (.055, seco(1.0, 3, 230 if hembra else 200), 1))
    @suena('puno2', 'golpe_')
    def _(): return PON(.24, (0, manga(.9, 5), 1), (.055, seco(1.0, 6, 260 if hembra else 232), 1))
    @suena('palma', 'golpe_')
    def _(): return PON(.30, (0, manga(1.0, 7, .15), 1), (.055, palmazo(1.0, 5), 1))
    @suena('remate', 'golpe_')
    def _(): return PON(.60, (0, manga(1.3, 8, .20), 1), (.06, seco(1.3, 5, 150), 1), (.06, ef.golpe_seco(92, 44, .20, .9, 700)*.8, 1), (.07, palmazo(.6, 8), .8))
    @suena('kiai', 'esfuerzo')
    def _(): return PON(.26, (0, kiai(1.05, 1.48, .16, .9, 4, 'ia'), 1))
    @suena('kiai2', 'esfuerzo')
    def _(): return PON(.50, (0, kiai(.95, 1.62, .34, 1.1, 6, 'ia'), 1), (.02, z.bufa(.16, .35, 5), .8))
    @suena('serie', 'esfuerzo')
    def _(): return PON(1.05, *[(.12*i, kiai(1.0 + .03*i, 1.26 + .03*i, .075, .75 + .03*i, 4 + i, 'aa'), 1) for i in range(7)], (.84, kiai(1.0, 1.70, .20, 1.15, 12, 'ia'), 1))
    @suena('dragon', 'rugido')
    def _(): return PON(1.70, (0, manga(1.3, 4, .2), .8), (.04, seco(1.2, 5, 130), 1), (.04, dragon(1.25, 1.0, 5 if hembra else 8), 1), (.10, kiai(.9, 1.40, .55, .7, 7, 'ia'), .8))
    @suena('vuela', 'habito')
    def _(): return PON(.62, (0, tela(.20, 4, (400, 3000)), 1), (.02, kiai(.9, 1.30, .18, .6, 5, 'ea'), .9), (.10, zum(.42, 320, 1900, .8), 1))
    @suena('torbellino', 'habito')
    def _(): return PON(2.2, (0, ventolera(2.1, 1.0, 5, 3.3), 1), *[(.28*i, manga(.55, 9 + i, .16), .8) for i in range(7)])
    @suena('remolino', 'habito')
    def _(): return PON(1.8, (0, paso_banda(ruido(N_(.34), 3), 260, 2200)*env(N_(.34), .05, .26)*.8, 1), (.10, ventolera(1.6, 1.0, 9, 2.4, 160, 1300), 1))
    @suena('tornado', 'habito')
    def _(): return PON(2.0, (0, ventolera(1.95, 1.2, 12, 5.0, 110, 1500), 1), (.02, paso_banda(ruido(N_(1.8), 14), 45, 160)*np.interp(np.linspace(0, 1, N_(1.8)), [0, .2, .7, 1], [0, 1, .8, 0])*.9, 1))
    @suena('paso', 'habito')
    def _(): return PON(.62, (0, zum(.36, 500, 3400, .9), 1), (.05, ventolera(.50, .7, 6, 2.0, 500, 3200), 1))
    @suena('soplo', 'golpe_')
    def _(): return PON(.62, (0, palmazo(.8, 4), 1), (.01, paso_banda(ruido(N_(.55), 6), 180, 2400)*env(N_(.55), .02, .42)*.95, 1), (.01, ef.golpe_seco(120, 50, .16, .8, 800)*.7, 1))
    @suena('om', 'habito')
    def _(): return PON(2.5, (0, cuenco(262 if hembra else 196, 2.4, 1.0), 1), (.22, z.dice(1.75, [(0, .62), (.5, .64), (1, .60)], [(0, 'o'), (.45, 'u'), (.62, 'm'), (1, 'm')], ((0, 0), (.14, .8), (.7, .7), (1, 0)), aire=.12, v=.62, sem=7, vib=.010, vib_hz=5), 1), *[(.55 + .42*i, tin(f, 5, .30, 4 + i, .35)*.35, .6) for i, f in enumerate((1568, 1976, 2349, 1976))])
    @suena('chi', 'golpe_')
    def _(): return PON(1.0, (0, manga(1.0, 4, .16), .9), (.05, palmazo(.75, 7), 1), (.05, cuenco(392 if hembra else 330, .92, .85), 1), (.06, ef.golpe_seco(110, 48, .20, .7, 700)*.7, 1))
    @suena('cura', 'habito')
    def _(): return PON(1.5, (0, tin(2349, 7, .30, 3, .4)*.6, .8), (.26, cuenco(523 if hembra else 392, 1.2, .6), 1), (.30, gotas(('G5', 'B5', 'D6', 'G6') if hembra else ('D5', 'G5', 'B5', 'D6'), .08, .7), .9))
    @suena('junta', 'habito')
    def _(): n = N_(.38); u = np.linspace(0, 1, n); f = 140*2**(2.6*u**1.6); return PON(.42, (0, np.sin(TAU*np.cumsum(f)/SR)*u**1.5*.40 + paso_banda(ruido(n, 4), 700, 5200)*u**2.4*.55, 1))
    @suena('estalla', 'golpe_')
    def _(): return PON(1.4, (0, ef.golpe_seco(150, 36, .42, 1.0, 900), 1), (0, palmazo(1.0, 4), 1), (.01, paso_banda(ruido(N_(.70), 7), 120, 2600)*env(N_(.70), .005, .5)*.8, 1), (.02, cuenco(330 if hembra else 262, 1.35, .9), 1))
    @suena('lluvia', 'golpe_')
    def _(): return PON(2.3, *[(.25*j + .023*i, ef.mix(palmazo(.42, 3 + i + 7*j), ef.golpe_seco(210 - 8*i, 80, .05, .4, 1200)*.5), 1) for j in range(5) for i in range(7)], (1.25, ef.golpe_seco(120, 32, .50, 1.1, 800), 1), (1.25, palmazo(1.2, 41), 1), (1.27, cuenco(262 if hembra else 196, 1.0, .9), 1))
    # ---------------- lo suyo cuando no pelea
    @suena('hola', 'voz')
    def _(): return PON(1.35, (0, palmazo(.35, 5), .8), (.02, z.mrr(.40, .95, .9, 3, 1.08), 1), (.86, z.hm(.22, .7, 6, (1.0, 1.20, .95)), 1))
    @suena('orgullo', 'habito')
    def _(): return PON(2.0, (0, tela(.30, 5, (300, 2600)), .9), (.18, ventolera(1.6, .55, 6, 1.0, 200, 1500), 1), (.95, z.hm(.30, .9, 4, (.92, 1.02, .86)), 1))
    @suena('victoria', 'voz')
    def _(): return PON(1.75, (0, tela(.16, 4, (400, 3000)), .8), (.10, kiai(1.0, 1.75, .40, 1.1, 6, 'ia'), 1), (.52, pisoton(.35, 4), .9), (.80, palmazo(.6, 5), 1), (.98, cuenco(523 if hembra else 392, .75, .5), .8), (1.05, z.hm(.30, .9, 8, (1.0, 1.15, .9)), 1))
    @suena('taichi', 'habito')
    def _(): return PON(4.0, *[(t, ventolera(.95, .45, 4 + i, 1.05, 200, 1300), 1) for i, t in enumerate((.05, 1.20, 2.35))], *[(t, tela(.40, 6 + i, (250, 1800))*.45, 1) for i, t in enumerate((.35, 1.55))], (2.60, z.dice(.90, [(0, .80), (1, .58)], [(0, 'a'), (1, 'u')], ((0, 0), (.2, .7), (.6, .5), (1, 0)), aire=1.0, v=.45, sem=9), 1))
    @suena('practica', 'voz')
    def _(): return PON(3.6, (0, ef.mix(manga(.9, 3), 0*manga(.1, 3)), 1), (.02, kiai(1.0, 1.35, .13, .7, 4, 'aa'), 1), (.36, manga(.9, 5), 1), (.38, kiai(1.02, 1.40, .13, .75, 5, 'aa'), 1), (.78, manga(1.3, 7, .24), 1), (.82, kiai(1.0, 1.65, .30, .95, 6, 'ia'), 1), (1.92, z.dice(.26, [(0, 1.0), (1, 1.35)], [(0, 'a'), (1, 'i')], ((0, 0), (.3, .6), (1, .4)), aire=.7, v=.5, sem=8), 1), (2.20, z.bufa(.16, 1.2, 5), 1), (2.21, z.dice(.16, [(0, 1.9), (1, 1.2)], [(0, 'i'), (1, 'u')], sopla=1.0, v=1.0, sem=9), 1), (2.75, z.hm(.22, .6, 10, (1.0, .92, 1.10)), 1))
    @suena('sienta', 'habito')
    def _(): return PON(.80, (0, tela(.30, 5, (300, 2600)), 1), (.36, pisoton(.18, 4), .7), (.40, z.hm(.22, .4, 5, (.9, .95, .8)), .8))
    @suena('para', 'habito')
    def _(): return PON(.60, (0, tela(.26, 5, (400, 3200)), 1), (.22, tela(.20, 7, (500, 3600))*.8, 1))
    @suena('cae', 'golpe_')
    def _(): return PON(1.15, (0, z.miau(.40, 1.10, .7, 5, 'u'), .8), (.46, pisoton(.45, 4), 1), (.48, tela(.24, 4, (300, 2600))*1.4, 1), (.62, tronco(.35, 520), .8), (.72, tronco(.25, 610), .8), (.80, tronco(.16, 560), .8))
    @suena('levanta', 'esfuerzo')
    def _(): return PON(.80, (0, tela(.20, 4, (400, 3200)), .9), (.22, kiai(.95, 1.45, .20, .9, 5, 'ea'), 1), (.24, zum(.22, 400, 1800, .5), .9), (.50, pisoton(.28, 5), 1))
los_dos_m(EL_); los_dos_m(ELLA_)

# en qué segundo de cada animación entra cada uno: [nombre sin prefijo, segundo, cuántas veces de cada una]. Va igual a "suena" de la clase en personaje_vivo.gd
SUENA = {'Risa': [['risa', .22]], 'Enojo': [['grunido', .08], ['pisa', .50], ['pisa', .94], ['enojo', 1.24]], 'Tristeza': [['triste', 1.10]], 'Sorpresa': [['susto', .04]], 'Carino': [['ronroneo', .50]], 'Saludo': [['m_hola', .28]], 'Orgullo': [['m_orgullo', .24]],
    'Se_lame': [['lame', .58]], 'Taichi': [['m_taichi', .30]], 'Practica': [['m_practica', .54]], 'Se_estira': [['bostezo', .60]], 'Se_duerme': [['bostezo', .10, .5]], 'Se_sienta': [['m_sienta', .14]], 'Se_para': [['m_para', .20]], 'Victoria': [['m_victoria', .14]], 'Baile': [['baile', 0.0]],
    'Ataque1': [['m_puno', .09], ['m_puno2', .44], ['m_kiai', .42, .30]], 'Ataque2': [['m_puno2', .09], ['m_palma', .44], ['m_kiai', .08, .30]], 'Ataque3': [['m_puno', .09], ['m_remate', .43], ['m_kiai2', .38, .65]],
    'Rafaga_de_punos': [['m_puno' if i % 2 else 'm_puno2', round(.145 + .10*i, 3)] for i in range(5)] + [['m_kiai2', .52, .8]], 'Patada_voladora': [['m_vuela', .08], ['m_remate', .39], ['m_kiai2', .30]], 'Codazo': [['m_remate', .14], ['m_kiai', .12]],
    'Cien_golpes': [['m_puno' if i % 2 else 'm_puno2', round(.145 + .12*i, 3)] for i in range(7)] + [['m_remate', .98], ['m_serie', .18]], 'Puno_del_dragon': [['m_dragon', .15]], 'Torbellino': [['m_torbellino', .12]], 'Paso_del_viento': [['m_paso', .03]], 'Palmada_de_aire': [['m_soplo', .19], ['m_kiai', .16]],
    'Remolino': [['m_remolino', .12]], 'Tornado': [['m_tornado', .12], ['m_kiai2', .16]], 'Meditacion': [['m_om', .28]], 'Palma_interior': [['m_chi', .14], ['m_kiai', .16]], 'Toque_vital': [['m_cura', .18]], 'Explosion_de_chi': [['m_junta', .20], ['m_estalla', .60], ['m_kiai2', .58]], 'Mil_palmas': [['m_lluvia', .19], ['m_kiai2', 1.38]],
    'Salto': [['salto', .02, .35]], 'Aturdido': [['mareo', .10]], 'Cae': [['m_cae', .06]], 'Despierta': [['susto', .06]], 'Levanta': [['m_levanta', .08]]}
if __name__ == '__main__':
    S.FUERTE.update(voz=-28.0, habito=-34.0, golpe_=-29.0, esfuerzo=-31.5, rugido=-25.5); a = next((q[4:] for q in sys.argv[1:] if q.startswith('--a=')), None); so = [q for q in sys.argv[1:] if not q.startswith('--')]
    if a:
        S.BASE = a; os.makedirs(a, exist_ok=True)
        if not os.path.exists(a + '/indice.json'): json.dump({'volumen_db': {}}, open(a + '/indice.json', 'w'))
    S.guarda(J, so or None)
