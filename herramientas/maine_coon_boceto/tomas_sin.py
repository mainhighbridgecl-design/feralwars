"""tomas_sin.py WxH modo prefijo a b c... : las tomas del Maine Coon sin armadura en el mismo cerro del boceto. Usa las estatuas de maine_coon_estatua.py (/tmp/mcs) y deja las fotos en /tmp/mcs/<prefijo><toma>.png"""
import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tomas import AMB, MEDIA, D, T, luces
S = '/tmp/mcs/'
fila = lambda L, paso, z=.3, giro=8: [dict(ruta=f'{S}{n}.glb', x=(i - (len(L) - 1)/2)*paso, z=z, giro=giro, capa=2) for i, n in enumerate(L)]
def ancha(dist, frente=-28):
    from tomas import P
    return [dict(rot=[-24, 158], color='ffa05c', e=1.7, sombra=True, espec=.12), dict(foco=P(frente, 8.4, 12.0), a=[0, .9, 0], color='fff0da', e=33, angulo=24, alcance=34, sombra=True, espec=.12), dict(rot=[-14, 70], color='9ab4ff', e=.42, espec=.1, solo=2), dict(rot=[-26, 200], color='8fb0ff', e=.55, espec=.04, solo=2)]
V = dict(
    frente=dict(glb='frente', luna=MEDIA, t=T(12, 0, 8.3, [-.10, 1.17, 0])), espalda=dict(glb='espalda', gira=204, luna=MEDIA, t=T(12, 5, 8.6, [.20, 1.17, 0]), l=luces(-24)), ruge=dict(glb='ruge', luna=MEDIA, t=T(12, -3, 8.3, [.0, 1.08, 0])),
    corona=dict(glb='frente', t=T(10, 9, 2.5, [.02, 1.98, .05])), corazon=dict(glb='frente', t=T(6, 0, 1.62, [-.02, 1.09, .2])), collar=dict(glb='saluda', t=T(-16, 2, 1.5, [.60, 1.33, .15])), retazo=dict(glb='v0', t=T(10, 3, 1.75, [.03, .74, .25])),
    patas=dict(glb='sentado', t=T(12, 3, 3.0, [.06, .42, .4])), piernas=dict(glb='v0', t=T(-34, 4, 2.4, [-.06, .40, .05])), ovillo=dict(glb='frente', t=T(38, 5, 1.7, [.36, .74, .2])), sardina=dict(glb='guardia', t=T(-40, 8, 1.7, [-.34, .84, .15])),
    secreto=dict(glb='sentado', luna=[-15.5, 8.2, -52], t=T(12, 3, 6.0, [-.95, .90, .1]), l=luces(-30, 1.0, 1.0, .9)),
    **{f'paso{i}': dict(glb=f'v{i}', luna=MEDIA, t=T(14, 0, 8.9, [.02, .86, 0], 22.4)) for i in range(5)},
    antes=dict(luna=[-12.5, 9.8, -58], t=T(0, 2, 13.6, [0, 1.20, 0], 12.6, None), l=ancha(15), mods=fila(('viejo', 'v0'), 2.6)))
def toma(sal, wh, var, modo='plus'):
    v = V[var]; mods = v.get('mods') or [dict(ruta=f"{S}{v['glb']}.glb", capa=2, giro=v.get('gira', 0))]
    json.dump(dict(ambiente=dict(AMB, luces=v.get('l') or luces()), tomas=[dict(v['t'], salida=sal, cuadros=8 if modo == 'plus' else 3)], modelos=[dict(ruta=D + 'M/Cerro.glb', mueve=dict(Luna=[*v.get('luna', [-9.6, 12.4, -52]), 0], Peldano=[0, -9, 0, 0]))] + mods), open(f'{S}h_{var}.json', 'w'))
    r = subprocess.run([D + 'escena.sh', f'{S}h_{var}.json', wh, modo], capture_output=True, text=True).stdout; print(var, ' '.join(l for l in r.splitlines() if 'status < 0' not in l)[-160:], flush=True)
if __name__ == '__main__': [toma(f'{S}{sys.argv[3]}{q}.png', sys.argv[1], q, sys.argv[2]) for q in sys.argv[4:]]
