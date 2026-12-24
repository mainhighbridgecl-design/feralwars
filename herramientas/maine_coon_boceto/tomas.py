"""tomas.py salida.png WxH variante [compat|plus] : las tomas del Maine Coon en el cerro (póster y lámina). Trabaja en /tmp/mc: M/<pose>.glb (maine_coon.py), M/Cerro.glb (cerro.py)."""
import json, math, os, subprocess, sys
D = '/tmp/mc/'; RAIZ = '/home/claude/gatos-vs-perros/'; CA = RAIZ + 'arte3d/caras/gato_maine_coon/'
P = lambda g, h, d: [d*math.sin(math.radians(g)), h, d*math.cos(math.radians(g))]
AMB = dict(cielo='1b1c52', horizonte='ff9d78', horizonte2='6a3a72', suelo='2a1b3e', curva=.16, ambiente='8f86e0', ambiente_e=.34, tono=2, expone=1.0, glow=.55, bloom=.02, umbral=1.0, satura=1.14, contraste=1.10, ssao_i=2.0, ssao_r=.35, sin_piso=True, sombra_lejos=22)
NOCHE = dict(cielo='0c0d30', horizonte='b8506a', horizonte2='3c2258', suelo='150e26', ambiente='6f6ad8', ambiente_e=.30, glow=.62)
def luces(frente=-30, k=1.0, contra=1.0, alto=1.4):
    return [dict(rot=[-24, 158], color='ffa05c', e=2.1*contra, sombra=True, espec=.15),                                  # el sol que se acaba de ir: enciende la melena por detrás
            dict(foco=P(frente, 5.2, 7.0), a=[0, alto, 0], color='fff0da', e=12.5*k, angulo=20, alcance=22, sombra=True, espec=.12),
            dict(foco=P(frente + 100, 2.2, 6.0), a=[0, 1.3, 0], color='9ab4ff', e=6*k, angulo=26, alcance=18, espec=.2, solo=2),
            dict(foco=P(206, 4.2, 5.5), a=[0, 1.5, 0], color='8fb0ff', e=20*contra, angulo=26, alcance=18, espec=.04, solo=2)]
FUEGO = [dict(en=[0, 2.15, .55], color='ff8a30', e=2.6, alcance=3.4, espec=.1), dict(en=[-1.0, 1.75, .75], color='ff7a24', e=2.4, alcance=2.8, espec=.1), dict(en=[0, .6, 1.3], color='ff9a4a', e=1.1, alcance=3.0, espec=.1)]
T = lambda g, a, d, m, f=26, ab=.045: dict(giro=g, alt=a, dist=d, mira=m, fov=f, **(dict(abre=ab) if ab else {}))
ALTA, MEDIA = [-9.6, 12.4, -52], [-9.6, 9.4, -52]
V = dict(
    poster=dict(glb='heroe', t=T(12, -4.0, 6.25, [.02, 1.40, 0], 29)), cara=dict(glb='heroe', t=T(12, -2, 3.3, [-.02, 1.70, .1])),
    quieto=dict(glb='quieto', luna=MEDIA, t=T(12, 0, 8.3, [.04, 1.19, 0])), espalda=dict(glb='quieto', gira=200, luna=MEDIA, t=T(12, 5, 8.3, [-.06, 1.19, 0]), l=luces(-24)),
    furia=dict(glb='rugido', luna=MEDIA, amb=NOCHE, t=T(12, -3, 8.9, [-.46, 1.22, 0]), l=luces(-30, .62, .8) + FUEGO), rugido=dict(glb='rugido', amb=NOCHE, t=T(8, -5, 2.8, [-.04, 1.76, .1]), l=luces(-30, .75, .8) + FUEGO),
    tierno=dict(glb='tierno', luna=[-15.5, 8.2, -52], t=T(12, 3, 6.2, [-.95, 1.02, .1]), l=luces(-30, 1.0, 1.0, .9)),
    leon=dict(glb='heroe', t=T(38, 3, 2.15, [.40, 1.26, .04])), mantita=dict(glb='quieto', gira=192, t=T(12, 4, 3.1, [0, 1.12, .3]), l=luces(-24)), mandoble=dict(glb='quieto', t=T(4, 3, 2.6, [-.44, 1.16, .2])),
    cascabel=dict(glb='heroe', t=T(2, 4, 1.6, [-.31, .74, .42])), ovillo=dict(glb='quieto', t=T(18, 6, 1.6, [.35, .70, .2])), patas=dict(glb='heroe', t=T(6, 15, 2.45, [.0, .24, .25])),
    trenza=dict(glb='heroe', t=T(-20, 2, 1.6, [-.17, 1.20, .3])), sardina=dict(glb='quieto', t=T(-28, 8, 1.7, [-.30, .82, .2])), cola=dict(glb='quieto', gira=150, t=T(12, 4, 4.0, [.25, 1.0, .2]), l=luces(-24)),
    hoy=dict(luna=[-12.5, 9.8, -58], t=T(0, 2, 15.5, [0, 1.28, 0], 12.6, None), l=[dict(rot=[-24, 158], color='ffa05c', e=1.5, sombra=True, espec=.3), dict(foco=P(-28, 7.4, 10.0), a=[0, .9, 0], color='fff0da', e=25, angulo=19, alcance=30, sombra=True, espec=.2), dict(rot=[-14, 70], color='9ab4ff', e=.30, espec=.1, solo=2), dict(rot=[-26, 200], color='8fb0ff', e=1.0, espec=.05, solo=2)],
             mods=[dict(ruta=r, x=-1.55, z=.3, giro=26, esc=1.285, capa=2, tono=.74) for r in ('/tmp/gallo/R/gato_quieto.glb', CA + 'vestida_ojos_0.glb', CA + 'vestida_boca_0.glb')] + [dict(ruta=D + 'M/quieto.glb', x=1.45, z=.3, giro=8, capa=2)]))
def toma(sal, wh, var, modo='plus'):
    v = V[var]; mods = v.get('mods') or [dict(ruta=f"{D}M/{v['glb']}.glb", capa=2, giro=v.get('gira', 0))]; mu = dict(Luna=[*v.get('luna', ALTA), 0]); mu.update({} if v.get('glb') == 'heroe' else dict(Peldano=[0, -9, 0, 0]))
    json.dump(dict(ambiente=dict(AMB, **v.get('amb', {}), luces=v.get('l') or luces()), tomas=[dict(v['t'], salida=sal, cuadros=8 if modo == 'plus' else 3)], modelos=[dict(ruta=D + 'M/Cerro.glb', mueve=mu)] + mods), open(f'{D}h_{var}.json', 'w'))
    r = subprocess.run([D + 'escena.sh', f'{D}h_{var}.json', wh, modo], capture_output=True, text=True).stdout; print(var, ' '.join(l for l in r.splitlines() if 'status < 0' not in l)[-160:])
if __name__ == '__main__':
    if sys.argv[1] == 'varias': [toma(f'{D}{sys.argv[4]}{q}.png', sys.argv[2], q, sys.argv[3]) for q in sys.argv[5:]]                          # tomas.py varias WxH modo prefijo a b c...
    else: toma(*sys.argv[1:5])
