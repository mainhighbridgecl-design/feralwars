"""Construye el GLB de revisión con las pistas de nodos calculadas por Godot.
Python 3 + NumPy. Uso: python3 animaciones.py modelo.glb pistas.json salida.glb
"""
import sys,json,struct
from pathlib import Path
import numpy as np
inp,archivo,destino=map(Path,sys.argv[1:])
data=inp.read_bytes()
nj=struct.unpack_from('<I',data,12)[0]
D=json.loads(data[20:20+nj])
B=bytearray(data[nj+28:])
clips=json.loads(archivo.read_bytes())
nodos={o['name']:i for i,o in enumerate(D['nodes'])}
assert set(nodos)==set(clips['Carrera'])
D['animations']=[]
def datos(series):
    a=np.ascontiguousarray(series,dtype='<f4')
    assert np.isfinite(a).all()
    tipo=['','SCALAR','','VEC3','VEC4'][a.shape[1]]
    vista=dict(buffer=0,byteOffset=len(B),byteLength=a.nbytes)
    D["bufferViews"].append(vista)
    B.extend(a.tobytes())
    reg=dict(bufferView=len(D["bufferViews"])-1,componentType=5126,count=len(a),type=tipo)
    if tipo=='SCALAR':
        reg['min']=[float(a.min())]
        reg['max']=[float(a.max())]
    D['accessors'].append(reg)
    return len(D['accessors'])-1
canales=[('translation',slice(0,3)),('rotation',slice(3,7)),('scale',slice(7,10))]
for nombre,i in nodos.items():
    for tipo,indice in canales:
        arr=np.array(clips["Reposo"][nombre][0])[indice]
        if tipo=='rotation':arr/=np.linalg.norm(arr)
        D['nodes'][i][tipo]=arr.tolist()
def suave(t):
    t=np.clip(t,0,1)
    return t*t*(3.-2.*t)
def normaliza(q):
    q=q/np.linalg.norm(q,axis=1)[:,None]
    for j in range(1,len(q)):
        if q[j]@q[j-1]<0:q[j]*=-1.
    return q
for clip,lista in clips.items():
    s=[]; canales_g=[]
    n=len(lista["cuerpo"])
    corte=(n-1)//3 if clip in ('Carrera','Trote','Aleteo','Planeo') else 0
    reloj=datos((np.arange(n-corte)/60)[:,None])
    extremos=datos(np.array([[0.],[(n-corte-1)/60]]))
    for nom,frames in lista.items():
        o=nodos[nom]
        for tipo,indice in canales:
            q=np.array(frames)[:,indice].copy()
            if tipo=='rotation':q=normaliza(q)
            if corte:
                # El período es de 30, 40, 66 o 60 muestras. Cruza las señales secundarias
                # sobre la misma fase para conservar la posición de los apoyos.
                p=suave(np.arange(corte+1)/corte)[:,None]
                q[2*corte:]=q[2*corte:]*(1.-p)+q[:corte+1]*p
                q=q[corte:]
            else:
                p=suave((np.arange(n)-(n-29))/28)[:,None]
                q=q*(1.-p)+q[:1]*p
            if tipo=='rotation':q=normaliza(q)
            assert np.allclose(q[0],q[-1])
            fija=np.max(np.abs(q-q[0]))<.000003
            canales_g.append(dict(sampler=len(s),target=dict(node=o,path=tipo)))
            s.append(dict(input=extremos if fija else reloj,output=datos(q[[0,-1]] if fija else q),interpolation='LINEAR'))
    a=dict(name=clip,samplers=s,channels=canales_g)
    D['animations'].append(a)
    print(clip,len(s),round((n-corte-1)/60,3))
D['asset']['generator']=D['asset']['generator']+' | Godot 4.8'
D['buffers'][0]['byteLength']=len(B)
j=json.dumps(D,separators=(',',':')).encode();j+=b' '*(-len(j)%4)
destino.write_bytes(struct.pack('<4s4I',b'glTF',2,28+len(j)+len(B),len(j),0x4e4f534a)+j+struct.pack('<2I',len(B),0x004e4942)+B)
