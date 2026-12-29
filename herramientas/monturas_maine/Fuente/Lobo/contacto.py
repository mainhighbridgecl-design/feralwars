"""Compara triángulos de las extremidades con sus piezas vecinas en Blender."""
import bpy,sys,collections,json
from mathutils.bvhtree import BVHTree
esc=bpy.context.scene
objetos=bpy.data.objects
pref=sys.argv[-1]
extremos=['del'+s+'_'+p for s in 'DI' for p in ['brazo','ante','pie']]
def partes():
 for n in extremos+['tra'+s+'_'+p for s in 'DI' for p in ['brazo','ante','pie']]+['manta_d','manta_i']:
  yield n,n,0,100000
 yield 'vientre','cuerpo',0,192
 yield 'silla','cuerpo',192,100000
 yield 'pecho','pecho',0,1484
 yield 'placaI','pecho',1484,1774
 yield 'placaD','pecho',1974,2264
 yield 'cinchaI','cuerpo',452,646
 yield 'cinchaD','cuerpo',828,1022
 yield 'estriboI','cuerpo',646,828
 yield 'estriboD','cuerpo',1022,1204
 yield 'asiento','cuerpo',192,452
def impactos(fotogramas,modo):
 regiones=list(partes())
 for g in ('petral_d','petral_i','estribos','coraza'):
  if g in objetos:regiones.append((g,g,0,100000))
 deps=bpy.context.evaluated_depsgraph_get()
 caras={n:[tuple(t.vertices) for t in objetos[obj].data.polygons[a:b]] for n,obj,a,b in regiones}
 puntos={o:[v.co.copy() for v in objetos[o].data.vertices] for _,o,_,_ in regiones}
 datos=collections.defaultdict(list)
 for i in fotogramas:
  esc.frame_set(i)
  pts={}
  for obj,p in puntos.items():
   m=objetos[obj].matrix_world.copy()
   pts[obj]=[m@v for v in p]
  BV={n:BVHTree.FromPolygons(pts[o],caras[n],all_triangles=True) for n,o,_,_ in regiones}
  for delante in extremos:
   for tag in BV:
    if tag in extremos:continue
    x=BV[delante].overlap(BV[tag])
    if x:datos[delante+' '+tag].append([i,len(x)])
 print(modo)
 for clave,k in sorted(datos.items()):
  print(clave,len(k),max(k,key=lambda x:x[1]))
 return datos
todo={'carrera':impactos(range(1,31),'Galope'),'trote':impactos(range(61,101),'Trote')}
if 'fino' in pref:
 todo['ciclo']=impactos(range(141,381),'Transicion')
with open(pref+'.json','w') as fp:json.dump(todo,fp)
