"""El sonido del Jabalí Rockero dentro del juego: juego/audio/efectos/jabali_rockero_<ataque o gesto>.ogg

    python3 herramientas/rockero_juego_sonido.py [nombre ...]          (correr antes rockero_juego.py: los tiempos salen de su tabla)

Cada ataque lleva los efectos y el pedazo de canción que tiene en su video (rockero_sonido.py), corridos a la velocidad con que lo hace el juego: la cuenta
de Fusa, la subida y el acorde que cae con el golpe. Salen sin lo que hacía el rival y sin el ruido del golpe: ese lo pone el juego solo si alcanzó, con
jabali_rockero_pega.ogg y jabali_rockero_golpazo.ogg. jabali_rockero_compas.ogg es el fondo de batería mientras pelea: dura un compás justo.
"""
import json, os, sys
os.environ['ROCKERO_JUEGO'] = '1'
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI); sys.path[:0] = [AQUI, os.path.join(AQUI, 'audio')]
import numpy as np
from sinte import SR, guardar, Mezcla
from ataques_monstruos import Reloj
import rockero_sonido as R, rockero_tecnicas as RT, rockero_video as V
SAL = os.path.join(RAIZ, 'juego/audio/efectos'); QUIEN = 'jabali_rockero'; T_ = V.tiempos(); P = R.P
nada = lambda *a, **k: np.zeros(SR//4)
porrazo, plaf = R.porrazo, R.plaf
def compas():
    """Cuatro tiempos: bombo, caja, bombo, caja, con el platillo cerrado de Fusa y la cuerda tapada debajo."""
    y = np.zeros(int(4*P*SR) + SR//5)
    def q(x, t, v): i = int(t*SR); x = np.asarray(x)[:len(y) - i]; y[i:i + len(x)] += x*v
    for k in range(4): q(R.bom() if k % 2 == 0 else R.taro(), k*P, .75 if k % 2 == 0 else .55); q(R.rif(R.RE, .18, True, k), k*P, .22); q(R.rif(R.RE, .18, True, k + 4), (k + .5)*P, .18)
    for k in range(8): q(R.charles(k == 7), k*P/2, .16)
    q(R.bom(), 2.5*P, .55); n = int(.2*SR); y[-n:] *= np.linspace(1, 0, n)**2; return R.pico(y)
def ampli(): return R.pico((lambda x: x[:int(.75*SR)]*np.minimum(1, (.75 - np.arange(len(x[:int(.75*SR)]))/SR)/.2))(R.mix(R.pum(85, 30, .45, 600), R.fuu(.3, 400, 2400, .25)*.35, R.rif(R.RE, .30, sem=3)*.55, R.bom()*.5)))
def se_rompe(): return R.pico(R.mix(R.crac_(), R.funda()*.8, R.acople_(.45, 2400, 700)*.30, R.crepitar(.9, 60, .8)*.35))
GOLPES = dict(pega=(lambda: R.pico(R.mix(porrazo(.6), R.rif(R.RE + 12, .10, True, 2)*.35)), -8), golpazo=(lambda: R.pico(R.mix(porrazo(1.1), R.crac_()*.45, R.rif(R.RE, .28, sem=5)*.40)), -5), herido1=(lambda: R.oinc(165, .20), -9), herido2=(lambda: R.ay_(255, .26), -9),
    alerta=(lambda: R.pico(R.mix(R.oinc(180, .16), R.oh_(205, .22, 1.4))), -8), ampli=(ampli, -9), se_rompe=(se_rompe, -7), compas=(compas, -19))
GESTOS = dict(te_vio=('Te_vio', -9), victoria=('Victoria', -10), muere=('Muerte', -8), **{'gesto_' + g.lower(): (g if g in T_ else g + '_loop', -14) for g in RT.ROCKERO['gestos']})

def sin_rival():
    for n in ('chilla', 'chilla_largo', 'trapo', 'caida', 'porrazo', 'cae'): setattr(R, n, nada)
def pista(clip, rel, desde, corta, ataque, cola=.5):
    """Todo lo que suena en un clip entre dos segundos suyos, a la velocidad de `rel`."""
    d0 = rel.real(desde); dura = rel.real(corta) - d0; Z = [Mezcla(dura + cola + .1, False) for _ in range(2)]; D = T_[clip]['dura']
    class A:                                                    # la mezcla del video, corrida al segundo del juego
        def __init__(s, z): s.z = z
        def poner(s, x, t, v=.5, lado=0.0, eco=.16):
            if desde - .03 <= t <= corta + .05 and v > 0 and not (ataque and s.z is Z[0] and lado > .19 and clip not in ('Platillazo', 'Barro_en_primera_fila')): s.z.poner(np.asarray(x, float), max(0.0, rel.real(max(t, desde)) - d0), v, 0.0, eco)
    R.efectos(A(Z[0]).poner, clip, T_); R.musica(A(Z[1]), 'ataques' if ataque else 'vida', [dict(clip=clip, _i=T_['_pega'].get(clip, []))], np.array([0.0, D]), [D])
    s, m = (q.seco.mean(0) for q in Z); y = s*.95 + m*(.55 if ataque else .75); y = y[:int((dura + cola)*SR)]; k = int(cola*SR); y[-k:] *= np.linspace(1, 0, k)**1.6; y = np.tanh(y*1.25)/1.25; return y*min(.85/max(np.abs(y).max(), 1e-6), 2.4)

if __name__ == '__main__':
    J = json.load(open(os.path.join(RAIZ, f'juego/datos/ataques_{QUIEN}.json'), encoding='utf-8'))[QUIEN]; D = RT.partes(); X = {n: (f()*.85, db) for n, (f, db) in GOLPES.items()}; sin_rival(); q = sys.argv[1:]
    for n, a in J['ataques'].items():
        if q and n not in q: continue
        p = D.get(a['clip'], 0.0); X[n] = (pista(a['clip'], Reloj([(0.0 if i == 0 else t + p, v) for i, (t, v) in enumerate(a['ritmos'])]), p, a['corta'] + p, True), -9)
    for n, (c, db) in GESTOS.items():
        if q and n not in q: continue
        X[n] = (pista(c, Reloj([(0.0, 1.15 if c == 'Muerte' else 1.0)]), 0.0, min(T_[c]['dura'], 5.0 if c == 'Muerte' else 8.0 if c == 'Victoria' else 99), False), db)
    ind = os.path.join(SAL, 'indice.json'); d = json.load(open(ind, encoding='utf-8'))
    for n, (x, db) in X.items():
        if q and n not in q: continue
        guardar(x, os.path.join(SAL, f'{QUIEN}_{n}.ogg')); d['volumen_db'][f'{QUIEN}_{n}'] = db; print(f'{QUIEN}_{n:26s} {len(x)/SR:5.2f} s  pico {np.abs(x).max():.2f}  rms {float(np.sqrt((x**2).mean())):.3f}  {db} dB')
    open(ind, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1))
