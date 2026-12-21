import sys; import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glb import *
def validar(ruta, ref=None):
    j,b=leer(ruta); errs=[]
    for i,a in enumerate(j['accessors']):
        bv=j['bufferViews'][a['bufferView']]
        n=NC[a['type']]*np.dtype(CT[a['componentType']]).itemsize*a['count']
        if bv['byteOffset']+bv['byteLength']>len(b) or n>bv['byteLength']: errs.append(('rango',i))
        if bv['byteOffset']%4: errs.append(('alineado',i))
    for mi,me in enumerate(j['meshes']):
        for p in me['primitives']:
            pa=j['accessors'][p['attributes']['POSITION']]
            if 'min' not in pa: errs.append(('minmax',mi))
            nv=pa['count']
            for k,v in p['attributes'].items():
                if j['accessors'][v]['count']!=nv: errs.append(('cuenta',mi,k))
            I=acc(j,b,p['indices'])
            if I.max()>=nv: errs.append(('indice',mi))
            if p.get('material',0)>=len(j['materials']): errs.append(('material',mi))
            P=acc(j,b,p['attributes']['POSITION'])
            if not np.isfinite(P).all(): errs.append(('nan',mi))
    for a in j['animations']:
        for s in a['samplers']:
            ci=j['accessors'][s['input']]['count']; co=j['accessors'][s['output']]['count']
            if ci!=co: errs.append(('anim',a['name']))
    if ref:
        jr,br=leer(ref)
        nr=len(jr['nodes'])
        assert [n['name'] for n in jr['nodes']]==[n['name'] for n in j['nodes'][:nr]], 'nodos distintos'
        for x,y in zip(jr['nodes'],j['nodes'][:nr]):
            for k in ('translation','rotation','scale','mesh'):
                if x.get(k)!=y.get(k): errs.append(('nodo',x['name'],k))
            if y.get('children',[])[:len(x.get('children',[]))]!=x.get('children',[]): errs.append(('hijos',x['name']))
        for y in j['nodes'][nr:]:
            if not (y['name'].startswith('Goteo_') or y['name'].startswith('Gota') or y['name']=='Suelo'): errs.append(('nodo-extra',y['name']))
        for a,b2 in zip(jr['animations'],j['animations']):
            if a['name']!=b2['name'] or len(a['channels'])!=len(b2['channels']): errs.append(('anim-dif',a['name']))
            for s1,s2 in zip(a['samplers'],b2['samplers']):
                X=acc(jr,br,s1['output']); Y=acc(j,b,s2['output'])
                if not np.array_equal(X,Y): errs.append(('anim-datos',a['name'])); break
    return errs
if __name__=='__main__':
    # uso: python3 validar.py <carpeta con los GLB originales> archivo.glb ...
    for r in sys.argv[2:]:
        ref=os.path.join(sys.argv[1], 'Demo.glb' if 'Demo' in os.path.basename(r) else 'Espectro.glb')
        e=validar(r,ref); print(r.split('/')[-1], 'OK' if not e else e[:10])
