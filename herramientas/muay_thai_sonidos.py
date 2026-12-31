"""Los sonidos de la Pantera y del Tigre Muay Thai para el juego: juego/audio/efectos/pantera_muay_thai_*.ogg y tigre_muay_thai_*.ogg, y su volumen en indice.json.

    python3 herramientas/muay_thai_sonidos.py pantera|tigre [nombre...]

Son los mismos efectos de sus videos (muay_thai_sonido.py), sin música, sin el muñeco y sin el golpe contra el cuerpo: eso suena aparte, y solo si te alcanza. Los de ataque van al segundo del juego: leen los ritmos de juego/datos/ataques_*.json.
"""
import glob, json, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); RAIZ = os.path.dirname(AQUI); BASE = os.path.join(RAIZ, 'juego/audio/efectos')
import numpy as np
from scipy import signal
import pantera_sonido as PS
from ataques_monstruos import Reloj
from valkiria_sonido import _lufs, guardar, Mezcla, respuesta_sala, paso_alto, paso_bajo, SR
MU = 1.7
GESTOS = dict(pantera=dict(saluda='Saluda', espera='Espera', te_invita='Te_invita', se_venda='Se_venda', cruje='Cruje', sombra='Sombra', medita='Medita', prueba_la_chispa='Prueba_la_chispa'), tigre=dict(saludo='Saludo', wai_khru='Wai_khru', sombra='Sombra', cuenta_rayas='Cuenta_rayas', aprieta_soga='Aprieta_soga', respira_brasas='Respira_brasas', parate='Parate'))
def lista(q):
    """nombre -> (clip, segundos del archivo, de segundo del clip a segundo del juego, volumen en LUFS)"""
    k = q + '_muay_thai'; J = json.load(open(f'{RAIZ}/juego/datos/ataques_{k}.json', encoding='utf-8'))[k]; o = {}
    for i, a in J['ataques'].items(): r = Reloj([tuple(x) for x in a['ritmos']]); o[i] = (a['clip'], min(8.5, a['dura'] + .5), r.real, -20.5 if a.get('rabieta') else -21 if a['total'] >= 1.7 else -22)
    c = lambda v: (lambda t: t/v)
    o.update(te_vio=('Te_vio', 2.7, c(1.15), -23), victoria=('Victoria', 5.2, c(1), -25), muere=('Muerte', 6.2, c(MU), -22), desafio=('Desafio', 8.0, c(1), -22), duelo=('Duelo_loop', 6.0, c(1), -23), los_dos=('Los_dos', 2.1, c(1.25), -23))
    for g, x in GESTOS[q].items(): o['gesto_' + g] = (x, min(5.0, next(d for n, d in LARGO[q] if n == x)), c(1), -32)
    return o
LARGO = {}
def sueltos(q):
    """Los que no salen de una animación."""
    import muay_thai_sonido as S; m = S.mix
    if q == 'pantera': return dict(herido_1=(PS.garg([('u', .16, 118, 84)], 1.0, .9, .74), .30, -25.5), herido_2=(PS.jadeo(0), .60, -26), alerta=(PS.grr(.8, 62), .8, -25), pega=(m(PS.puno_s(1.0), S.chasca(1)*.7), .38, -23), golpazo=(m(PS.canilla_s(.9), S.rayo_g(1.2, 2)*.8), .60, -21))
    return dict(herido_1=(S.aguanta(0), .32, -25.5), herido_2=(S.bufa(.40, 1), .42, -26), alerta=(S.grunido(.9, 52), .9, -25), pega=(m(PS.puno_s(.96), S.llamarada(.28, 1)*.6), .38, -23), golpazo=(m(PS.canilla_s(.88), S.fuego_g(1.2, 2)*.8), .65, -21))
def recoge(q, clip, p):
    import muay_thai_sonido as S, muay_thai_video as V
    if q == 'pantera' and clip in ('Desafio', 'Duelo_loop', 'Los_dos'): return          # los dos suenan juntos una sola vez: va en el Tigre
    S.JUEGO = True; G = V.guion(); i = next((i for i, e in enumerate(G) if e['clip'] == clip and e['q'] in (q, 'duo') and clip not in ('Prueba_la_chispa', )), None)
    if i is None or (q, clip) == ('pantera', 'Te_vio'): return S.vida(p, q, clip)
    e = dict(G[i], t0=0.0); S.efectos(p, i, e, V.Rodaje(i, e))
def haz(q, solo=()):
    if q == 'pantera': import pantera_vivo as V
    else: import tigre_vivo as V
    LARGO[q] = [(n, d) for n, d, _ in V.todos()]; ir = respuesta_sala(1.0, .42, 9); vol = {}; k = q + '_muay_thai_'
    def sale(n, x, meta, seg):
        x = np.asarray(x, float)[:int(seg*SR)]; f = min(int(.12*SR), len(x)//3); x[-f:] *= np.linspace(1, 0, f)**1.5
        if np.abs(x).max() < 1e-5: print('MUDO', n); return
        if meta > -30 and seg > .7: r = np.sqrt(paso_bajo(x**2, .9).clip(1e-9)); x = x*np.clip((np.sqrt((x**2).mean())*.7/np.maximum(r, 1e-4))**.25, 1.0, 1.5)
        x = np.tanh(x/np.abs(x).max()*1.5)/np.tanh(1.5)*.89; ruta = os.path.join(BASE, k + n + '.ogg'); guardar(x, ruta, calidad=3); l = _lufs(ruta); vol[k + n] = max(-24.0, min(0.0, round((meta - l)*2)/2)); print(f'{k + n:40s} {len(x)/SR:5.2f} s {l:6.1f} LUFS {vol[k + n]:6.1f} dB', flush=True)
    for n, (clip, seg, va, meta) in lista(q).items():
        if solo and n not in solo: continue
        Z = Mezcla(seg + .6, False)
        def p(x, t, v=.5, lado=0.0, eco=.22):
            t = va(t)if t > 0 else t; x = np.asarray(x, float)
            if t < 0: x = x[int(-t*SR):]; t = 0.0
            if v > 0 and t < seg and len(x): Z.poner(x[:int((seg + .5 - t)*SR)], t, v, lado*.6, eco*.55)
        recoge(q, clip, p); x = (Z.seco + np.array([signal.oaconvolve(Z.envio[c], ir[c])[:Z.n] for c in range(2)])*.8).mean(0); sale(n, paso_alto(x, 38), meta, seg)
    for n, (x, seg, meta) in sueltos(q).items(): (not solo or n in solo) and sale(n, x, meta, seg)
    ind = os.path.join(BASE, 'indice.json'); d = json.load(open(ind, encoding='utf-8')); d['volumen_db'].update(vol)
    if not solo:
        for n in [n for n in d['volumen_db'] if n.startswith(k) and n not in vol]: d['volumen_db'].pop(n); f = os.path.join(BASE, n + '.ogg'); os.path.exists(f) and os.remove(f); print('sale', n)
    open(ind, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1))
if __name__ == '__main__': haz(sys.argv[1], sys.argv[2:])
