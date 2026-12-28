"""Mide el apoyo por vértice de las cuatro patas del GLB del Lince en suelo plano."""
import numpy as np,struct,json,sys
from scipy.spatial.transform import Rotation
from pathlib import Path

def medir(f,clip,velocidad):
 b=Path(f).read_bytes()
 tam=struct.unpack_from('<I',b,12)[0]
 glb=json.loads(b[20:20+tam])
 def val(i):
  a=glb['accessors'][i]
  v=glb['bufferViews'][a['bufferView']]
  assert a['componentType']==5126
  canales={'SCALAR':1,'VEC3':3,'VEC4':4}[a['type']]
  return np.frombuffer(b,'<f4',count=canales*a['count'],offset=28+tam+v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(a['count'],canales).astype(float)
 anim=next(a for a in glb['animations'] if a['name']==clip)
 m=max(len(val(k['input'])) for k in anim['samplers'])
 nd=glb['nodes']
 padres={son:j for j,n in enumerate(nd) for son in n.get('children',[])}
 datos={}
 for ch in anim['channels']:
  path=ch['target']['path']
  a=val(anim['samplers'][ch['sampler']]['output'])
  datos[ch['target']['node'],path]=a if len(a)==m else np.repeat(a[:1],m,axis=0)
 matrices={}
 def globales(n):
  if n not in matrices:
   t=np.broadcast_to(np.eye(4),(m,4,4)).copy()
   t[:,:3,:3]=Rotation.from_quat(datos[n,'rotation']).as_matrix()*datos[n,'scale'][:,None,:]
   t[:,:3,3]=datos[n,'translation']
   if n in padres:t=globales(padres[n])@t
   matrices[n]=t
  return matrices[n]
 def nodo(nombre):return next(j for j,n in enumerate(nd) if n['name']==nombre)
 def globalp(nombre):return globales(nodo(nombre))[:,:3,3]
 print(Path(f).name,clip,'v',velocidad,'fps 60','muestras',m)
 for nombre in ['cuerpo','cabeza','grupa','pecho']:
  pos=globalp(nombre)
  print(nombre,'recorrido vertical',round(np.ptp(pos[:,1]),4),'longitudinal',round(np.ptp(pos[:,2]),4))
 apoyos=[]
 for parte in ['delD','delI','traD','traI']:
  n=nodo(parte+'_pie')
  mat=globales(n)
  assert np.max(np.abs(mat[0]-mat[-1]))<.0003
  pts=np.vstack([val(p['attributes']['POSITION']) for p in glb['meshes'][nd[n]['mesh']]['primitives']])
  xy=mat[:,:3,:3]@pts.T+mat[:,:3,3:4]
  xy[:,2,:]+=np.arange(m)[:,None]*velocidad/60
  ys=xy[:,1,:]
  suel=ys<=.004
  use=suel[1:]&suel[:-1]
  residual=np.linalg.norm(np.diff(xy[:,[0,2],:],axis=0),axis=1)[use]*60
  if not len(residual):raise ValueError('sin apoyos')
  apoyos.append(suel[:-1].any(axis=1))
  print(parte,'altura mín/máx (base)',np.round([ys.min(),ys.min(axis=1).max()],5),'residuo med p90',np.round(np.percentile(residual,[50,90]),5), 'apoyos', np.sum(apoyos[-1]),'luz codo',round(np.min(np.linalg.norm(globalp(parte+'_pie')-globalp(parte+'_brazo'),axis=1)),3))
 print('Sin contacto',np.sum(np.sum(apoyos,axis=0)==0),'/',m-1,'Distancia mínima misma banda',np.round([np.min(np.linalg.norm(globalp('del'+s+'_pie')-globalp('tra'+s+'_pie'),axis=1)) for s in ['D','I']],3))
if __name__=='__main__':
 for f in sys.argv[1:]:
  if 'V3' in f:medir(f,'Carrera',4.2)
  else:
   medir(f,'Carrera',7.2)
   medir(f,'Trote',2.4)
