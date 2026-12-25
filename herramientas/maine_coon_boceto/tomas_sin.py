"""tomas_sin.py WxH modo prefijo a b c... : las tomas del Maine Coon sin nada puesto (y de a una pieza) en el mismo cerro del boceto. Usa las estatuas de maine_coon_estatua.py (/tmp/mcs) y deja las fotos en /tmp/mcs/<prefijo><toma>.png"""
import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tomas import AMB, MEDIA, D, T, luces
S = '/tmp/mcs/'
V = dict(
    nada=dict(glb='nada', luna=MEDIA, t=T(12, 0, 7.9, [.0, 1.10, 0])), corre=dict(glb='corre', gira=205, luna=MEDIA, t=T(12, 6, 8.3, [.16, 1.08, 0]), l=luces(-24)), zarpa=dict(glb='zarpa', luna=MEDIA, t=T(16, -2, 8.0, [.10, 1.10, 0])),
    cara=dict(glb='nada', t=T(2, 4, 2.7, [.0, 1.86, .05])), corazon=dict(glb='nada', t=T(6, 0, 1.75, [-.02, 1.10, .2])), lomo=dict(glb='nada', gira=196, t=T(12, 8, 3.3, [.08, 1.20, 0]), l=luces(-24)), patas=dict(glb='sentado0', t=T(12, 3, 3.0, [.06, .42, .4])),
    secreto=dict(glb='sentado0', luna=[-15.5, 8.2, -52], t=T(12, 3, 6.0, [-.95, .90, .1]), l=luces(-30, 1.0, 1.0, .9)),
    **{f'paso{i}': dict(glb=f'p{i}', luna=MEDIA, t=T(14, 0, 8.9, [.02, .86, 0], 22.4)) for i in range(6)})
def toma(sal, wh, var, modo='plus'):
    v = V[var]; mods = v.get('mods') or [dict(ruta=f"{S}{v['glb']}.glb", capa=2, giro=v.get('gira', 0))]
    json.dump(dict(ambiente=dict(AMB, luces=v.get('l') or luces()), tomas=[dict(v['t'], salida=sal, cuadros=8 if modo == 'plus' else 3)], modelos=[dict(ruta=D + 'M/Cerro.glb', mueve=dict(Luna=[*v.get('luna', [-9.6, 12.4, -52]), 0], Peldano=[0, -9, 0, 0]))] + mods), open(f'{S}h_{var}.json', 'w'))
    r = subprocess.run([D + 'escena.sh', f'{S}h_{var}.json', wh, modo], capture_output=True, text=True).stdout; print(var, ' '.join(l for l in r.splitlines() if 'status < 0' not in l)[-160:], flush=True)
if __name__ == '__main__': [toma(f'{S}{sys.argv[3]}{q}.png', sys.argv[1], q, sys.argv[2]) for q in sys.argv[4:]]
