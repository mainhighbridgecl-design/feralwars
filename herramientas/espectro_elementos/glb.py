import json, struct, numpy as np
CT={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32}
NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def leer(f):
    d=open(f,'rb').read()
    jl,jt=struct.unpack('<II',d[12:20]); j=json.loads(d[20:20+jl])
    off=20+jl; bl,bt=struct.unpack('<II',d[off:off+8]); b=bytearray(d[off+8:off+8+bl])
    return j,b
def acc(j,b,i):
    a=j['accessors'][i]; bv=j['bufferViews'][a['bufferView']]
    dt=CT[a['componentType']]; n=NC[a['type']]
    o=bv.get('byteOffset',0)+a.get('byteOffset',0)
    st=bv.get('byteStride',0)
    if st and st!=np.dtype(dt).itemsize*n: raise Exception('stride')
    arr=np.frombuffer(bytes(b[o:o+a['count']*n*np.dtype(dt).itemsize]),dtype=dt).reshape(a['count'],n)
    return arr
